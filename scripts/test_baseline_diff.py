"""A regression is a test that ran and passed on a baseline and fails on the candidate."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "baseline_diff", Path(__file__).resolve().parent.parent / "env" / "baseline-diff.py")
bd = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(bd)

BASE = """\
PASSED tests/a.py::test_ok
PASSED tests/a.py::test_broken_now
FAILED tests/a.py::test_old_red - AssertionError: x
PASSED tests/a.py::test_gone
FAILED tests/b.py::test_param[invalid0-missing inputs: request] - ValueError: a - b
XFAIL tests/b.py::test_known - reason
"""
CAND = """\
PASSED tests/a.py::test_ok
FAILED tests/a.py::test_broken_now - assert 3 == 1
FAILED tests/a.py::test_old_red - AssertionError: x
FAILED tests/c.py::test_new - boom
PASSED tests/b.py::test_param[invalid0-missing inputs: request]
XFAIL tests/b.py::test_known - reason
PASSED tests/d.py::TestX::test_teardown
ERROR tests/d.py::TestX::test_teardown - teardown failed
"""


class BaselineDiffTests(unittest.TestCase):
    def _run(self, base, cand, *extra):
        with tempfile.TemporaryDirectory() as t:
            b, c, out = Path(t, "b.log"), Path(t, "c.log"), Path(t, "out")
            b.write_text(base)
            c.write_text(cand)
            code = bd.main(["--baseline", f"served-11={b}", "--candidate", str(c), "--out", str(out), *extra])
            files = {p.stem: p.read_text().splitlines() for p in out.glob("*.txt")}
            return code, files

    def test_buckets(self):
        code, f = self._run(BASE, CAND)
        self.assertEqual(code, 1)
        self.assertEqual(f["regression"], ["tests/a.py::test_broken_now"])
        self.assertEqual(f["preexisting"], ["tests/a.py::test_old_red"])
        self.assertEqual(f["no-baseline"], ["tests/c.py::test_new", "tests/d.py::TestX::test_teardown"])
        self.assertEqual(f["fixed"], ["tests/b.py::test_param[invalid0-missing inputs: request]"])
        self.assertEqual(f["missing"], ["tests/a.py::test_gone"])

    def test_passing_on_any_baseline_makes_it_a_regression(self):
        with tempfile.TemporaryDirectory() as t:
            r10, main, cand = Path(t, "r10.log"), Path(t, "main.log"), Path(t, "c.log")
            r10.write_text("FAILED tests/a.py::test_x - e\n")
            main.write_text("PASSED tests/a.py::test_x\n")
            cand.write_text("FAILED tests/a.py::test_x - e\n")
            code = bd.main(["--baseline", f"r10={r10}", "--baseline", f"main={main}", "--candidate", str(cand)])
        self.assertEqual(code, 1)

    def test_clean_candidate_exits_zero(self):
        code, f = self._run("PASSED tests/a.py::test_ok\n", "PASSED tests/a.py::test_ok\n")
        self.assertEqual((code, f["regression"]), (0, []))

    def test_log_without_summary_lines_is_bad_input(self):
        code, _ = self._run("1 passed in 0.1s\n", "PASSED tests/a.py::test_ok\n")
        self.assertEqual(code, 2)

JOB = """\
2026-11-24T08:00:00.1Z tests/a.py::test_ok PASSED [ 50%]
2026-11-24T08:00:01.1Z tests/a.py::test_sub SUBFAILED(i=2) [ 90%]
2026-11-24T08:00:02.1Z =========== short test summary info ===========
2026-11-24T08:00:03.1Z PASSED tests/a.py::test_ok
2026-11-24T08:00:03.2Z PASSED tests/a.py::test_sub
2026-11-24T08:00:03.3Z FAILED tests/a.py::test_param[a b - c] - AssertionError: x
2026-11-24T08:00:04.1Z = 2 failed, 2 passed in 3.00s =
"""
INNER = """\
=========== short test summary info ===========
FAILED test_case.py::test_inner - printed by a test that runs pytest
= 1 failed in 0.1s =
=========== short test summary info ===========
PASSED tests/a.py::test_ok
FAILED tests/a.py::test_real - boom
= 1 failed, 1 passed in 9.00s =
"""


class SummarySectionTests(unittest.TestCase):
    def _parse(self, text):
        with tempfile.TemporaryDirectory() as t:
            log = Path(t, "j.log")
            log.write_text(text)
            return bd.parse([str(log)])

    def test_failed_subtests_are_counted_and_timestamps_ignored(self):
        got = self._parse(JOB)
        self.assertEqual(got["tests/a.py::test_sub SUBFAILED(i=2)"], "failed")
        self.assertEqual(got["tests/a.py::test_param[a b - c]"], "failed")
        self.assertEqual(got["tests/a.py::test_ok"], "passed")

    def test_leading_bom_preserves_github_summary_results(self):
        marked = JOB.replace("2026-11-24T08:00:03.", "\ufeff2026-11-24T08:00:03.")
        self.assertEqual(self._parse(marked), self._parse(JOB))

    def test_inner_pytest_output_is_not_read(self):
        got = self._parse(INNER)
        self.assertEqual(got, {"tests/a.py::test_ok": "passed", "tests/a.py::test_real": "failed"})

    def test_truncated_log_is_bad_input(self):
        code, _ = BaselineDiffTests._run(self, "PASSED tests/a.py::test_ok\n",
                                         "=== short test summary info ===\nPASSED tests/a.py::test_ok\n")
        self.assertEqual(code, 2)

    def test_new_failing_subtest_of_a_passing_test_is_a_regression(self):
        code, f = BaselineDiffTests._run(self, "PASSED tests/a.py::test_sub\n", JOB)
        self.assertEqual(code, 1)
        self.assertIn("tests/a.py::test_sub SUBFAILED(i=2)", f["regression"])


class FailOnMissingTests(unittest.TestCase):
    def test_missing_only_blocks_with_the_flag(self):
        run = BaselineDiffTests._run
        base, cand = "PASSED tests/a.py::test_ok\nPASSED tests/a.py::test_gone\n", "PASSED tests/a.py::test_ok\n"
        code, f = run(self, base, cand)
        self.assertEqual((code, f["missing"]), (0, ["tests/a.py::test_gone"]))
        code, f = run(self, base, cand, "--fail-on-missing")
        self.assertEqual((code, f["missing"]), (1, ["tests/a.py::test_gone"]))

    def test_nothing_missing_passes_with_the_flag(self):
        code, _ = BaselineDiffTests._run(self, "PASSED tests/a.py::test_ok\n", "PASSED tests/a.py::test_ok\n",
                                         "--fail-on-missing")
        self.assertEqual(code, 0)




class StrictGateTests(unittest.TestCase):
    """The gate blocks on a new failing test (no-baseline) and on a lost one (missing), not only on regressions."""

    def _code(self, base, cand, *extra):
        with tempfile.TemporaryDirectory() as t:
            b, c = Path(t, "b.log"), Path(t, "c.log")
            b.write_text(base)
            c.write_text(cand)
            return bd.main(["--baseline", f"base={b}", "--candidate", str(c), *extra])

    def test_a_new_failing_test_blocks_only_when_asked(self):
        base = "PASSED tests/a.py::test_ok\n"
        cand = "PASSED tests/a.py::test_ok\nFAILED tests/a.py::test_added - boom\n"
        self.assertEqual(self._code(base, cand), 0)
        self.assertEqual(self._code(base, cand, "--fail-on-no-baseline"), 1)
        self.assertEqual(self._code(base, cand, "--strict"), 1)

    def test_strict_blocks_a_lost_test(self):
        base = "PASSED tests/a.py::test_ok\nPASSED tests/a.py::test_gone\n"
        cand = "PASSED tests/a.py::test_ok\n"
        self.assertEqual(self._code(base, cand), 0)
        self.assertEqual(self._code(base, cand, "--strict"), 1)

    def test_an_unchanged_run_passes_strict(self):
        base = "PASSED tests/a.py::test_ok\nFAILED tests/a.py::test_red - x\n"
        self.assertEqual(self._code(base, base, "--strict"), 0)

    def test_an_id_with_spaces_outside_brackets_is_kept_whole(self):
        self.assertEqual(bd._node_id("tests/ui.spec.ts::chromium › opens the editor - Error: x"),
                         "tests/ui.spec.ts::chromium › opens the editor")
        self.assertEqual(bd._node_id("tests/ui.spec.ts::chromium › opens the editor"),
                         "tests/ui.spec.ts::chromium › opens the editor")
        self.assertEqual(bd._node_id("tests/a.py::test_ok"), "tests/a.py::test_ok")


class SequentialRunTests(unittest.TestCase):
    """A log with several sequential pytest runs has every run read (the Release 16 Lead's probe)."""

    HEAD = "============================= test session starts ==============================\n"
    SUM = "=========================== short test summary info ============================\n"

    def _parse(self, text):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t, "x.log")
            p.write_text(text)
            return bd.parse([str(p)])

    def test_the_first_runs_failure_still_counts(self):
        log = (self.HEAD + self.SUM + "PASSED tests/a.py::one\nFAILED tests/a.py::two - boom\n= 1 failed, 1 passed in 0.1s =\n"
               + self.HEAD + self.SUM + "PASSED tests/b.py::three\n= 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::one": "passed", "tests/a.py::two": "failed",
                                            "tests/b.py::three": "passed"})

    def test_github_steps_and_repeats_are_each_read(self):
        log = ("##[group]Run python -m pytest -q\n" + self.SUM + "FAILED tests/a.py::two - boom\n= 1 failed in 0.1s =\n"
               "##[group]Run set +e\n===== selection 1 of 2: tests='x' =====\n" + self.SUM
               + "FAILED tests/b.py::three - flaky\n= 1 failed in 0.1s =\n"
               "===== selection 2 of 2: tests='x' =====\n" + self.SUM + "PASSED tests/b.py::three\n= 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::two": "failed", "tests/b.py::three": "failed"})

    def test_an_inner_session_inside_the_outer_one_is_not_a_run(self):
        inner = self.HEAD + self.SUM + "FAILED tests/inner.py::printed - x\n= 1 failed in 0.01s =\n"
        log = self.HEAD + inner + self.SUM + "PASSED tests/a.py::one\n= 1 passed in 0.2s =\n"
        self.assertEqual(self._parse(log), {"tests/a.py::one": "passed"})

    def test_unmatched_sessions_or_a_cancel_line_are_truncated(self):
        for log in (self.HEAD + self.SUM + "PASSED tests/a.py::one\n= 1 passed in 0.1s =\n" + self.HEAD + "PASSED x\n",
                    "##[group]Run pytest\n" + self.SUM + "PASSED tests/a.py::one\n= 1 passed in 0.1s =\n"
                    "##[error]The operation was canceled.\n"):
            with tempfile.TemporaryDirectory() as t:
                p = Path(t, "x.log")
                p.write_text(log)
                with self.assertRaises(bd.TruncatedLog):
                    bd.parse([str(p)])


class VerboseProgressTests(unittest.TestCase):
    """A summary section without -rA lists only failures; passes come from the verbose progress lines."""

    HEAD = "============================= test session starts ==============================\n"
    SUM = "=========================== short test summary info ============================\n"
    STAMP = "2026-12-08T21:13:51.3428504Z "

    def _parse(self, text):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t, "x.log")
            p.write_text(text)
            return bd.parse([str(p)])

    def test_progress_lines_give_the_passes_next_to_a_failures_only_summary(self):
        log = (self.HEAD + "tests/a.py::test_ok PASSED [ 50%]\ntests/a.py::test_bad FAILED [100%]\n"
               + self.SUM + "FAILED tests/a.py::test_bad - assert 1\n= 1 failed, 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::test_ok": "passed", "tests/a.py::test_bad": "failed"})

    def test_timestamp_prefixes_and_padding_are_ignored(self):
        log = "".join(self.STAMP + line + "\n" for line in (
            "============================= test session starts ==============================",
            "tests/a.py::test_ok PASSED  [  2%]",
            "tests/a.py::T::test_p[a b] PASSED     [ 50%]",
            "tests/a.py::test_err ERROR [100%]",
            "=========================== short test summary info ============================",
            "ERROR tests/a.py::test_err - boom",
            "= 1 errors, 2 passed in 1.0s ="))
        self.assertEqual(self._parse(log), {"tests/a.py::test_ok": "passed", "tests/a.py::T::test_p[a b]": "passed",
                                            "tests/a.py::test_err": "failed"})

    def test_logging_lines_are_not_results(self):
        log = (self.HEAD + "tests/a.py::test_ok PASSED [100%]\n"
               "ERROR    astrid.core.execution.generic_host:generic_host.py:18190 exiting after failure\n"
               "FAILED   something that is not a test\n"
               + self.SUM + "ERROR    astrid.core.x:y.py:1 noise\n= 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::test_ok": "passed"})
        # and in a log with no summary section at all
        self.assertEqual(self._parse("ERROR    astrid.core.x:y.py:1 noise\nPASSED tests/a.py::t\n"), {"tests/a.py::t": "passed"})

    def test_bare_status_line_takes_the_id_from_the_line_before(self):
        log = (self.HEAD + "tests/a.py::test_noisy\nsome printed output\n"
               "tests/a.py::test_x\nPASSED [ 10%]\n" + self.SUM + "= 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::test_x": "passed"})

    def test_xdist_lines(self):
        log = (self.HEAD + "[gw0] [ 50%] PASSED tests/a.py::test_ok\n[gw1] [100%] FAILED tests/a.py::test_bad\n"
               + self.SUM + "FAILED tests/a.py::test_bad - x\n= 1 failed, 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::test_ok": "passed", "tests/a.py::test_bad": "failed"})

    def test_subtest_progress_lines_and_inner_output_after_the_failures_header_are_not_tests(self):
        log = (self.HEAD + "tests/a.py::T::test_s SUBPASSED(i=1) [ 50%]\ntests/a.py::T::test_s PASSED [100%]\n"
               "=================================== FAILURES ===================================\n"
               "tests/inner.py::test_printed FAILED [100%]\n"
               + self.SUM + "= 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::T::test_s": "passed"})

    def test_a_failing_test_with_a_failures_only_summary_is_a_regression(self):
        base = self.HEAD + "tests/a.py::test_x PASSED [100%]\n" + self.SUM + "= 1 passed in 0.1s =\n"
        cand = (self.HEAD + "tests/a.py::test_x FAILED [100%]\n" + self.SUM + "FAILED tests/a.py::test_x - e\n"
                "= 1 failed in 0.1s =\n")
        with tempfile.TemporaryDirectory() as t:
            b, c, out = Path(t, "b.log"), Path(t, "c.log"), Path(t, "out")
            b.write_text(base)
            c.write_text(cand)
            code = bd.main(["--baseline", f"main={b}", "--candidate", str(c), "--out", str(out)])
            self.assertEqual((out / "regression.txt").read_text(), "tests/a.py::test_x\n")
            self.assertEqual((out / "no-baseline.txt").read_text(), "")
        self.assertEqual(code, 1)

    def test_a_real_job_log_slice_with_rA_still_reads_the_same(self):
        log = (self.HEAD + "tests/a.py::test_ok PASSED [ 50%]\ntests/a.py::test_bad FAILED [100%]\n" + self.SUM
               + "PASSED tests/a.py::test_ok\nFAILED tests/a.py::test_bad - x\n= 1 failed, 1 passed in 0.1s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::test_ok": "passed", "tests/a.py::test_bad": "failed"})


if __name__ == "__main__":
    unittest.main()
