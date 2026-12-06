import unittest

import ci_shards


class ShardAssignmentTests(unittest.TestCase):
    def test_every_id_runs_exactly_once_in_discovery_order(self):
        ids = [f"m.T.test_{n:03}" for n in range(50)]
        weights = {i: float(n % 7) for n, i in enumerate(ids)}
        parts = ci_shards.assign(ids, weights, 1.0)
        self.assertEqual(sorted(parts), [str(s) for s in range(6)])
        flat = [i for part in parts.values() for i in part]
        self.assertEqual(sorted(flat), sorted(ids))
        self.assertEqual(len(flat), len(set(flat)))
        for part in parts.values():
            self.assertEqual(part, [i for i in ids if i in part])

    def test_assignment_is_deterministic(self):
        ids = [f"m.T.test_{n}" for n in range(40)]
        weights = {i: float(n % 5) for n, i in enumerate(ids)}
        first = ci_shards.assign(ids, weights, 0.5)
        self.assertEqual(first, ci_shards.assign(list(ids), dict(weights), 0.5))
        self.assertEqual(first, ci_shards.assign(ids, dict(reversed(list(weights.items()))), 0.5))

    def test_heavy_ids_are_spread_and_balance_beats_round_robin(self):
        ids = [f"m.T.test_{n:02}" for n in range(24)]
        weights = {i: (100.0 if n % 4 == 2 else 1.0) for n, i in enumerate(ids)}
        parts = ci_shards.assign(ids, weights, 1.0)
        loads = [sum(weights[i] for i in part) for part in parts.values()]
        round_robin = [sum(weights[i] for i in ids[s::6]) for s in range(6)]
        self.assertLess(max(loads), max(round_robin))
        self.assertTrue(all(sum(weights[i] >= 100 for i in part) == 1 for part in parts.values()))

    def test_unknown_id_gets_default_weight_and_is_never_dropped(self):
        ids = ["m.T.known_a", "m.T.brand_new", "m.T.known_b"]
        parts = ci_shards.assign(ids, {"m.T.known_a": 5.0, "m.T.known_b": 5.0}, 3.0)
        flat = [i for part in parts.values() for i in part]
        self.assertIn("m.T.brand_new", flat)
        self.assertEqual(sorted(flat), sorted(ids))

    def test_empty_and_degenerate_inventories(self):
        self.assertEqual(ci_shards.assign([], {}, 1.0), {str(s): [] for s in range(6)})
        self.assertEqual(ci_shards.assign(["m.T.only"], {}, 0.0)["0"], ["m.T.only"])
        self.assertEqual(ci_shards.assign(["a", "b"], {}, 1.0, shards=1), {"0": ["a", "b"]})
        with self.assertRaises(ValueError):
            ci_shards.assign(["a", "a"], {}, 1.0)
        with self.assertRaises(ValueError):
            ci_shards.assign(["a"], {}, 1.0, shards=0)

    def test_recorded_weight_file_is_valid_and_sourced(self):
        weights, default = ci_shards.load_weights()
        self.assertGreater(len(weights), 1000)
        self.assertGreater(default, 0)
        data = __import__("json").loads(ci_shards.WEIGHTS.read_text(encoding="utf-8"))
        self.assertIn("fd67bac8e11bbd86c956c76037a4fd33067edbc5", data["source"]["census"])
        self.assertEqual(data["source"]["ids"], len(weights))


if __name__ == "__main__":
    unittest.main()
