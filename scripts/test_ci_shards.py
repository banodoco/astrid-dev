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


if __name__ == "__main__":
    unittest.main()
