import json
import unittest
from pathlib import Path

import ci_shards


def model(classes=None, tests=None, split=(), default_class=1.0, default_test=1.0):
    return {
        "split_classes": frozenset(split),
        "class_weights": dict(classes or {}),
        "test_weights": dict(tests or {}),
        "default_class_weight": default_class,
        "default_test_weight": default_test,
    }


def flat(parts):
    return [i for part in parts.values() for i in part]


class ShardAssignmentTests(unittest.TestCase):
    def test_every_id_runs_exactly_once_in_discovery_order(self):
        ids = [f"m.C{n % 9}.test_{n:03}" for n in range(60)]
        parts = ci_shards.assign(ids, model({f"m.C{k}": float(k) for k in range(9)}))
        self.assertEqual(sorted(parts, key=int), [str(s) for s in range(ci_shards.SHARDS)])
        self.assertEqual(sorted(flat(parts)), sorted(ids))
        self.assertEqual(len(flat(parts)), len(set(flat(parts))))
        for part in parts.values():
            self.assertEqual(part, [i for i in ids if i in part])

    def test_a_grouped_class_stays_on_one_shard(self):
        ids = [f"m.Golden.test_{n}" for n in range(5)] + [f"m.Small{n}.test_a" for n in range(10)]
        parts = ci_shards.assign(ids, model({"m.Golden": 115.0}))
        holders = {s for s, part in parts.items() for i in part if i.startswith("m.Golden.")}
        self.assertEqual(len(holders), 1)

    def test_a_split_class_is_spread_test_by_test(self):
        ids = [f"m.Heavy.test_{n}" for n in range(2 * ci_shards.SHARDS)]
        weights = {i: 100.0 for i in ids}
        parts = ci_shards.assign(ids, model(tests=weights, split={"m.Heavy"}))
        self.assertEqual([len(part) for part in parts.values()],
                         [2] * ci_shards.SHARDS)

    def test_assignment_is_deterministic(self):
        ids = [f"m.C{n % 7}.test_{n}" for n in range(40)]
        weights = {f"m.C{k}": float(k % 3) for k in range(7)}
        first = ci_shards.assign(ids, model(weights))
        self.assertEqual(first, ci_shards.assign(list(ids), model(dict(reversed(list(weights.items()))))))

    def test_unknown_class_and_unknown_split_test_get_defaults_and_are_kept(self):
        ids = ["m.Known.test_a", "m.Brand.test_new", "m.Heavy.test_known", "m.Heavy.test_new"]
        parts = ci_shards.assign(ids, model({"m.Known": 5.0}, {"m.Heavy.test_known": 50.0},
                                            split={"m.Heavy"}, default_class=2.0, default_test=30.0))
        self.assertEqual(sorted(flat(parts)), sorted(ids))

    def test_empty_and_degenerate_inventories(self):
        self.assertEqual(ci_shards.assign([], model()), {str(s): [] for s in range(ci_shards.SHARDS)})
        self.assertEqual(ci_shards.assign(["m.C.test_only"], model(default_class=0.0))["0"], ["m.C.test_only"])
        self.assertEqual(ci_shards.assign(["m.A.test_a", "m.B.test_b"], model(), shards=1),
                         {"0": ["m.A.test_a", "m.B.test_b"]})
        with self.assertRaises(ValueError):
            ci_shards.assign(["m.C.test_a", "m.C.test_a"], model())
        with self.assertRaises(ValueError):
            ci_shards.assign(["m.C.test_a"], model(), shards=0)

    def test_workflow_matrix_enumerates_exactly_the_declared_shards(self):
        workflow = (Path(__file__).resolve().parents[1] /
                    ".github/workflows/docs.yml").read_text(encoding="utf-8")
        shards = [str(s) for s in range(ci_shards.SHARDS)]
        self.assertIn(json.dumps(shards, separators=(",", ":")), workflow)
        self.assertIn(json.dumps([*shards, "serial"], separators=(",", ":")), workflow)

    def test_recorded_weight_file_is_valid_and_sourced(self):
        loaded = ci_shards.load_model()
        self.assertTrue(loaded["class_weights"])
        self.assertTrue(loaded["split_classes"])
        for cls in loaded["split_classes"]:
            self.assertNotIn(cls, loaded["class_weights"])
        data = json.loads(ci_shards.WEIGHTS.read_text(encoding="utf-8"))
        self.assertTrue(all("Actions run" in run for run in data["source"]["runs"]))
        for bad in (-1, True, "1"):
            with self.assertRaises(ValueError):
                ci_shards._number(bad)


class WorkerPartitionTests(unittest.TestCase):
    """The intra-shard split must be exact-once and stay in discovery order."""

    def test_every_id_goes_to_exactly_one_worker(self):
        ids = [f"m.C{n % 11}.test_{n:03}" for n in range(70)]
        parts = ci_shards.partition(ids, model({f"m.C{k}": float(k + 1) for k in range(11)}))
        self.assertEqual(sorted(parts), list(range(ci_shards.WORKERS)))
        self.assertEqual(sorted(flat(parts)), sorted(ids))
        self.assertEqual(len(flat(parts)), len(set(flat(parts))))

    def test_each_worker_keeps_discovery_order_within_hardware(self):
        ids = [f"m.C{n}.test_a" for n in range(30)] + [f"m.H.test_{n}" for n in range(30)]
        weights = {f"m.H.test_{n}": float(30 - n) for n in range(30)}
        parts = ci_shards.partition(ids, model({f"m.C{n}": 1.0 for n in range(30)}, weights, {"m.H"}))
        order = {i: k for k, i in enumerate(ids)}
        for group in parts.values():
            self.assertEqual(group, sorted(group, key=lambda i: order[i]))

    def test_a_grouped_class_stays_on_one_worker(self):
        ids = [f"m.Split.test_{n}" for n in range(20)] + [f"m.Grouped.test_{n}" for n in range(4)]
        parts = ci_shards.partition(ids, model({"m.Grouped": 40.0}, default_class=40.0,
                                               split={"m.Split"}))
        holders = {w for w, group in parts.items() for i in group if i.startswith("m.Grouped.")}
        self.assertEqual(len(holders), 1)

    def test_one_worker_is_the_whole_shard_in_order(self):
        ids = ["m.B.test_b", "m.A.test_a", "m.C.test_c"]
        self.assertEqual(ci_shards.partition(ids, model(), workers=1), {0: ids})

    def test_duplicate_ids_and_zero_workers_are_refused(self):
        with self.assertRaises(ValueError):
            ci_shards.partition(["m.C.test_a", "m.C.test_a"], model())
        with self.assertRaises(ValueError):
            ci_shards.partition(["m.C.test_a"], model(), workers=0)

    def test_balanced_load_is_within_one_heavy_unit(self):
        # Heaviest-first placement keeps the busiest worker at most one unit
        # heavier than the lightest, which is the whole point of the split.
        ids = [f"m.C{n}.test_{n}" for n in range(24)]
        parts = ci_shards.partition(ids, model({f"m.C{n}": float(n + 1) for n in range(24)}))
        loads = {w: sum(n + 1 for n in range(24) if f"m.C{n}.test_{n}" in g)
                 for w, g in parts.items()}
        self.assertLessEqual(max(loads.values()) - min(loads.values()), 24)


if __name__ == "__main__":
    unittest.main()
