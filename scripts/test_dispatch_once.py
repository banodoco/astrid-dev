"""Offline tests: a failing scheduled pass is reported, never used to disable the schedule."""
import fcntl
import json
from pathlib import Path
import sys
import tempfile
import unittest

import dispatch_once as once


class OnePassTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / "state"
        self.script = Path(temporary.name) / "fake_dispatcher.py"
        self.script.write_text("import sys; sys.exit(int(open(sys.argv[-1]).read()))\n")
        self.exit_file = Path(temporary.name) / "exit"

    def tick(self, code):
        self.exit_file.write_text(str(code))
        return once.run_once("alpha", self.state, [str(self.exit_file)], command=[sys.executable, str(self.script)])

    def streak(self):
        target = once.failures_path(self.state, "alpha")
        return json.loads(target.read_text())["consecutive"] if target.exists() else 0

    def test_failed_passes_keep_running_and_a_success_clears_the_evidence(self):
        # Three failures in a row: the old guard stopped after two. Every tick still runs the dispatcher
        # and returns its own status, so the scheduler and its owner see each failure.
        self.assertEqual([self.tick(2) for _ in range(3)], [2, 2, 2])
        self.assertEqual(self.streak(), 3)
        self.assertEqual(self.tick(0), 0)
        self.assertEqual(self.streak(), 0)

    def test_the_failure_count_stays_out_of_the_receipt_directory(self):
        self.tick(2)
        self.assertEqual(list(self.state.glob("*.json")), [])
        self.assertEqual(self.streak(), 1)

    def test_a_detached_submission_says_nothing_of_the_pass(self):
        self.tick(2)
        self.exit_file.write_text("0")
        code = once.run_once("alpha", self.state, ["--detach", str(self.exit_file)],
                             command=[sys.executable, str(self.script)])
        self.assertEqual(code, 0)
        self.assertEqual(self.streak(), 1)  # Neither cleared by the submission nor raised.

    def test_a_pass_still_running_makes_this_tick_a_skip_not_a_failure(self):
        once.aux_dir(self.state).mkdir(parents=True)
        with (once.aux_dir(self.state) / "alpha.once.lock").open("a") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            self.assertEqual(self.tick(2), 0)
        self.assertEqual(self.streak(), 0)


if __name__ == "__main__":
    unittest.main()
