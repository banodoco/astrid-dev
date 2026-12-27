"""The runner's receipt must cover the shard exactly once, in every case.

These exercise the merge directly with synthetic worker output, so a missing,
duplicated, extra or failed worker is refused without spawning a real suite.
"""
import unittest

import ci_runner
import ci_shards


def model(classes=None, tests=None, split=(), default_class=1.0, default_test=1.0):
    return {
        "split_classes": frozenset(split),
        "class_weights": dict(classes or {}),
        "test_weights": dict(tests or {}),
        "default_class_weight": default_class,
        "default_test_weight": default_test,
    }


class MergeTests(unittest.TestCase):
    def fake_workers(self, outputs):
        """Force `_run_worker` to return, in order, the given output per group."""
        sequence = iter(outputs)
        original = ci_runner._run_worker

        def worker(index, group):
            try:
                return next(sequence)
            except StopIteration:
                # The split is an implementation detail under test; report every
                # ID in this group as passing so only the merge is exercised.
                return 0, "".join(f"x ({i}) ... ok\n" for i in group)

        ci_runner._run_worker = worker
        self.addCleanup(setattr, ci_runner, "_run_worker", original)

    def test_parses_every_unittest_verbose_status(self):
        output = (
            "test_a (m.C.test_a) ... ok\n"
            "test_b (m.C.test_b) ... skipped 'reason here'\n"
            "test_c (m.C.test_c) ... expected failure\n"
            "test_d (m.C.test_d) ... unexpected success\n"
            "test_e (m.C.test_e) ... FAIL\n"
            "test_f (m.C.test_f) ... ERROR\n"
        )
        self.assertEqual(
            ci_runner._verdict_lines(output),
            {"m.C.test_a": ["pass"], "m.C.test_b": ["skip"],
             "m.C.test_c": ["expected-failure"], "m.C.test_d": ["unexpected-success"],
             "m.C.test_e": ["fail"], "m.C.test_f": ["error"]},
        )

    def test_a_complete_shard_is_ok_and_restores_discovery_order(self):
        # Both IDs are one grouped class, so they stay on one worker and their
        # verbose lines are emitted out of discovery order on purpose: the
        # receipt must still restore the shard's own `assign` order because the
        # aggregate census compares `started` to it exactly.
        self.fake_workers([(0, "b (m.C.test_b) ... ok\na (m.C.test_a) ... ok\n")])
        receipt = ci_runner.run("0", ["m.C.test_a", "m.C.test_b"], model({"m.C": 2.0}))
        self.assertTrue(receipt["ok"])
        self.assertEqual(receipt["started"], ["m.C.test_a", "m.C.test_b"])
        self.assertEqual(set(receipt["verdicts"]), {"m.C.test_a", "m.C.test_b"})

    def test_workers_that_interleave_still_restore_discovery_order(self):
        # Two classes land on two workers; the merged list is the shard's own
        # order, not the order the workers happened to finish in.
        ids = ["m.A.test_a", "m.B.test_b"]
        self.fake_workers([(0, "z (m.A.test_a) ... ok\n"), (0, "y (m.B.test_b) ... ok\n")])
        receipt = ci_runner.run("0", ids, model({"m.A": 5.0, "m.B": 5.0}))
        self.assertTrue(receipt["ok"])
        self.assertEqual(receipt["started"], ids)

    def test_a_missing_id_fails_the_shard(self):
        self.fake_workers([(0, "a (m.C.test_a) ... ok\n"), (0, "")])
        receipt = ci_runner.run("0", ["m.C.test_a", "m.C.test_b"], model())
        self.assertFalse(receipt["ok"])

    def test_a_duplicate_id_across_workers_fails_the_shard(self):
        self.fake_workers([
            (0, "a (m.C.test_a) ... ok\n"),
            (0, "a (m.C.test_a) ... ok\n"),
        ])
        receipt = ci_runner.run("0", ["m.C.test_a", "m.C.test_b"], model())
        self.assertFalse(receipt["ok"])

    def test_an_unexpected_extra_id_fails_the_shard(self):
        self.fake_workers([(0, "a (m.C.test_a) ... ok\nz (m.C.test_z) ... ok\n")])
        receipt = ci_runner.run("0", ["m.C.test_a"], model())
        self.assertFalse(receipt["ok"])

    def test_a_nonzero_worker_fails_even_with_every_id_present(self):
        self.fake_workers([(1, "a (m.C.test_a) ... FAIL\n")])
        receipt = ci_runner.run("0", ["m.C.test_a"], model())
        self.assertFalse(receipt["ok"])
        self.assertEqual(receipt["verdicts"]["m.C.test_a"], [["fail", "m.C.test_a", ""]])

    def test_a_shard_with_no_recorded_weights_still_covers_every_id(self):
        ids = [f"m.C{n}.test_a" for n in range(8)]
        self.fake_workers([(0, "".join(f"x ({i}) ... ok\n" for i in group))
                           for group in ci_shards.partition(ids, model()).values()])
        receipt = ci_runner.run("0", ids, model())
        self.assertTrue(receipt["ok"])
        self.assertEqual(sorted(receipt["started"]), sorted(ids))


if __name__ == "__main__":
    unittest.main()
