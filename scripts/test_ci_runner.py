"""The runner's receipt must cover the shard exactly once, in every case.

These exercise the merge directly with synthetic worker output, so a missing,
duplicated, extra or failed worker is refused without spawning a real suite.
"""
import json
import tempfile
import unittest
from pathlib import Path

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
        """Force `_run_worker` to return, in order, the given values per group.

        Each value is either ``(returncode, stdout)`` or ``(returncode, stdout,
        channel)``; the two-tuple form is the empty-channel fallback.
        """
        sequence = iter(outputs)
        original = ci_runner._run_worker

        def worker(index, group):
            try:
                value = next(sequence)
            except StopIteration:
                # The split is an implementation detail under test; report every
                # ID in this group as passing so only the merge is exercised.
                return 0, "".join(f"x ({i}) ... ok\n" for i in group), ""
            if len(value) == 2:
                return value[0], value[1], ""
            return value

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

    def test_the_channel_is_authoritative_over_a_torn_stdout_line(self):
        # A test that prints to stdout can split unittest's ``... status`` line
        # across a flush, so parsing stdout drops that ID while the worker still
        # exits 0 (the shard-6 regression). The verdict channel records every
        # verdict regardless, so the receipt must come from it.
        ids = ["m.C.test_a", "m.C.test_b"]
        channel = ("[\"m.C.test_a\", \"m.C.test_a\", \"pass\", \"\"]\n"
                   "[\"m.C.test_b\", \"m.C.test_b\", \"pass\", \"\"]\n")
        torn = "test_a (m.C.test_a) ... ok\ntest_b (m.C.test_b) ... \nok\n"
        self.fake_workers([(0, torn, channel)])
        receipt = ci_runner.run("0", ids, model())
        self.assertTrue(receipt["ok"])
        self.assertEqual(receipt["started"], ids)

    def test_an_empty_channel_falls_back_to_stdout(self):
        # A worker that never reached the channel (import failure) is still read
        # from stdout so its verdicts are not lost.
        self.fake_workers([(0, "a (m.C.test_a) ... ok\n", "")])
        receipt = ci_runner.run("0", ["m.C.test_a"], model())
        self.assertTrue(receipt["ok"])

    def test_the_channel_keeps_skips_and_failures(self):
        ids = ["m.C.test_a", "m.C.test_b"]
        channel = ("[\"m.C.test_a\", \"m.C.test_a\", \"skip\", \"why\"]\n"
                   "[\"m.C.test_b\", \"m.C.test_b\", \"fail\", \"\"]\n")
        self.fake_workers([(1, "test_a (m.C.test_a) ... skipped 'why'\n", channel)])
        receipt = ci_runner.run("0", ids, model())
        self.assertFalse(receipt["ok"])
        self.assertEqual(receipt["verdicts"]["m.C.test_a"], [["skip", "m.C.test_a", ""]])
        self.assertEqual(receipt["verdicts"]["m.C.test_b"], [["fail", "m.C.test_b", ""]])

    def test_a_missing_channel_row_fails_the_shard(self):
        # The channel is written only by our result class, so a shard whose
        # channel omits an ID must be refused, not silently completed.
        ids = ["m.C.test_a", "m.C.test_b"]
        channel = "[\"m.C.test_a\", \"m.C.test_a\", \"pass\", \"\"]\n"
        self.fake_workers([(0, "test_a (m.C.test_a) ... ok\n", channel)])
        receipt = ci_runner.run("0", ids, model())
        self.assertFalse(receipt["ok"])

    def test_the_receipt_carries_the_identity_the_census_reads(self):
        # The aggregate census keys off commit/tree/run/attempt and requires
        # three-field verdict rows whose first field is the event name.
        self.fake_workers([(0, "a (m.C.test_a) ... ok\n",
                            "[\"m.C.test_a\", \"m.C.test_a\", \"pass\", \"\"]\n")])
        receipt = ci_runner.run("0", ["m.C.test_a"], model())
        for key in ("commit", "tree", "run", "attempt"):
            self.assertIn(key, receipt)
        self.assertRegex(receipt["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(receipt["verdicts"]["m.C.test_a"], [["pass", "m.C.test_a", ""]])


class ChannelTests(unittest.TestCase):
    def test_large_verdict_stream_cannot_block_a_worker_before_exit(self):
        # A full pipe would leave the parent and child waiting on each other.
        # Bound the probe itself so a regression fails instead of hanging CI.
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "zz_large_probe.py").write_text(
                "import signal, unittest\n"
                "signal.alarm(10)\n"
                "class Probe(unittest.TestCase):\n"
                "    @unittest.skip('x' * 262144)\n"
                "    def test_large(self): pass\n"
                "    def test_after(self): pass\n", encoding="utf-8")
            original = ci_runner.ROOT
            ci_runner.ROOT = Path(directory)
            self.addCleanup(setattr, ci_runner, "ROOT", original)
            ids = ["zz_large_probe.Probe.test_large", "zz_large_probe.Probe.test_after"]
            rc, _, channel = ci_runner._run_worker(0, ids)
        self.assertEqual(rc, 0)
        self.assertGreater(len(channel), 262144)
        self.assertEqual(ci_runner._verdict_channel(channel), [(ids[0], "skip"), (ids[1], "pass")])

    def test_the_worker_command_is_a_valid_program(self):
        # A typo in WORKER only shows up when a real subprocess runs it, so drive
        # one against a throwaway module and read its channel back. The module
        # has one passing test and one skipped test, so both channel paths run.
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "zz_channel_probe.py").write_text(
                "import unittest\n\n\n"
                "class Probe(unittest.TestCase):\n"
                "    def test_ok(self):\n        pass\n\n"
                "    @unittest.skip('why')\n"
                "    def test_skip(self):\n        pass\n",
                encoding="utf-8")
            original = ci_runner.ROOT
            ci_runner.ROOT = Path(directory)
            self.addCleanup(setattr, ci_runner, "ROOT", original)
            rc, _out, channel = ci_runner._run_worker(
                0, ["zz_channel_probe.Probe.test_ok", "zz_channel_probe.Probe.test_skip"])
        self.assertEqual(rc, 0)
        self.assertEqual(
            ci_runner._verdict_channel(channel),
            [("zz_channel_probe.Probe.test_ok", "pass"),
             ("zz_channel_probe.Probe.test_skip", "skip")])


if __name__ == "__main__":
    unittest.main()
