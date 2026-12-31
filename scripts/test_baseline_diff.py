"""A regression is a test that ran and passed on a baseline and fails on the candidate."""
import contextlib
import importlib.util
import io
import os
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
=========== FAILURES ===========
------- Captured stdout call -------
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

    def test_a_quiet_inner_run_printed_in_captured_output_is_not_the_outer_runs_result(self):
        # astrid-agent unit shard 11/32: tests print `pytest -q` runs under "Captured stdout call"; the inner `=== PASSES ===`
        # rule ends the captured block early and the inner "1 passed, 2 deselected" line looked like the outer's result.
        outer = ("##[group]Run python scripts/ci/run_shard.py\n" + self.HEAD
                 + "tests/a.py::one PASSED [ 50%]\ntests/a.py::two FAILED [100%]\n"
                 "=================================== FAILURES ===================================\n"
                 "____________________________ test_mixed_run ____________________________\n"
                 "----------------------------- Captured stdout call -----------------------------\n"
                 "Running tests/test_plain_example.py\n.   [100%]\n"
                 "==================================== PASSES ====================================\n" + self.SUM
                 + "PASSED tests/test_plain_example.py::test_plain\n1 passed, 2 deselected in 0.01s\n"
                 "_____________________ test_after ______________________\n"
                 + self.SUM + "PASSED tests/a.py::one\nFAILED tests/a.py::two - boom\n= 1 failed, 1 passed in 1.2s =\n")
        self.assertEqual(self._parse(outer), {"tests/a.py::one": "passed", "tests/a.py::two": "failed"})

    def test_a_headed_inner_session_without_ids_inside_the_outer_one_closes_only_itself(self):
        # astrid-agent unit shards 5/8/17/24/25/27/28/30/32: an inner `test session starts` run that prints no -rA rows
        # must not leave the outer session open and swallow its result line.
        log = (self.HEAD + "tests/a.py::one PASSED [100%]\n" + self.HEAD + "============ 2 passed in 0.01s ============\n"
               + self.SUM + "PASSED tests/a.py::one\n= 1 passed in 0.2s =\n")
        self.assertEqual(self._parse(log), {"tests/a.py::one": "passed"})

    def test_a_result_line_that_does_not_match_its_ids_stays_bad_input_when_nothing_follows(self):
        log = ("##[group]Run pytest\n" + self.HEAD + "tests/a.py::one PASSED [ 50%]\ntests/a.py::two PASSED [100%]\n"
               + self.SUM + "= 1 passed in 0.1s =\n")
        with tempfile.TemporaryDirectory() as t:
            p = Path(t, "x.log")
            p.write_text(log)
            with self.assertRaises(bd.TruncatedLog):
                bd.parse([str(p)])

    def test_unmatched_sessions_or_a_cancel_line_are_truncated(self):
        for log in (self.HEAD + self.SUM + "PASSED tests/a.py::one\n= 1 passed in 0.1s =\n" + self.HEAD + "PASSED x\n",
                    "##[group]Run pytest\n" + self.SUM + "PASSED tests/a.py::one\n= 1 passed in 0.1s =\n"
                    "##[error]The operation was canceled.\n"):
            with tempfile.TemporaryDirectory() as t:
                p = Path(t, "x.log")
                p.write_text(log)
                with self.assertRaises(bd.TruncatedLog):
                    bd.parse([str(p)])

    # The Astrid #5476 reader fault: one GitHub step ("focused-proof") ran three pytest sessions and printed no
    # "test session starts" header and no progress lines, so the reader fell back to one run and read only the last
    # summary: a red session before it was reported as 0 failures.
    STEP = "##[group]Run python3 .github/focused-proof.py\n"

    def _session(self, passed=(), failed=()):
        rows = [self.SUM] + [f"PASSED {t}\n" for t in passed] + [f"FAILED {t} - boom\n" for t in failed]
        counts = ", ".join(([f"{len(failed)} failed"] if failed else []) + ([f"{len(passed)} passed"] if passed else []))
        return "".join(rows) + f"= {counts} in 0.1s =\n"

    def test_every_headerless_session_in_one_step_is_read(self):
        log = (self.STEP + self._session(["tests/a.py::ok"], ["tests/a.py::first"])
               + self._session(["tests/b.py::ok"], ["tests/b.py::second"]) + self._session(["tests/c.py::ok"]))
        got = self._parse(log)
        self.assertEqual([t for t, s in sorted(got.items()) if s == "failed"],
                         ["tests/a.py::first", "tests/b.py::second"])
        self.assertEqual(len(got), 5)

    def test_every_session_is_read_when_each_prints_many_progress_lines(self):
        def session(label, failed):
            ids = [f"tests/{label}.py::t{i}" for i in range(3)]
            rows = [self.HEAD] + [f"{t} {'FAILED' if t == failed else 'PASSED'} [ {33 * (i + 1)}%]\n"
                                  for i, t in enumerate(ids)]
            rows += [self.SUM] + [f"{'FAILED' if t == failed else 'PASSED'} {t}\n" for t in ids]
            return "".join(rows) + f"= {'1 failed, 2 passed' if failed else '3 passed'} in 0.1s =\n"
        got = self._parse(self.STEP + session("a", "tests/a.py::t1") + session("b", None) + session("c", "tests/c.py::t2"))
        self.assertEqual([t for t, s in sorted(got.items()) if s == "failed"], ["tests/a.py::t1", "tests/c.py::t2"])
        self.assertEqual(len(got), 9)

    def test_a_later_session_that_never_finishes_is_truncated_not_dropped(self):
        for tail in (self.HEAD + "tests/b.py::two PASSED [ 50%]\n",
                     self.SUM + "PASSED tests/b.py::two\n"):
            log = self.STEP + self._session(["tests/a.py::one"]) + tail
            with tempfile.TemporaryDirectory() as t:
                p = Path(t, "x.log")
                p.write_text(log)
                with self.assertRaises(bd.TruncatedLog):
                    bd.parse([str(p)])

    def test_an_earlier_session_with_no_ids_is_refused_not_collapsed_into_the_last(self):
        quiet = "tests/a.py ...   [100%]\n= 3 passed in 0.1s =\n"
        log = self.STEP + quiet + self._session(["tests/b.py::one"])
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


OLD, NEW, HEAD_SHA, MERGE = "6887d5ffa3791ea2751a3b3cac453f561c82bd47", "2bd818db75f9a580d73e9eb28106c2aee914c0c5", \
    "d8d3ea1c89bfba55fb640cb7a4843b43aa61fb77", "6e51a192bba8fff4c4fd24898d9cfe213c6b8772"
# Optional: a directory holding astrid-runtime PR #164 job logs (b-unit-ubuntu.log on 2bd818db, c-unit-ubuntu.log
# merged into 6887d5ff, n-unit--ubuntu-latest--.log merged into 2bd818db); the test that reads them skips otherwise.
_SAMPLES = Path(os.environ.get("BASELINE_DIFF_PR164_LOGS", "/nonexistent"))


def _job(checkout, results, repo="org/repo"):
    """A GitHub job log: an actions/checkout of `repo`, then a pytest step."""
    stamp = "2026-12-12T23:16:28.8097677Z "
    lines = [f"Syncing repository: {repo}", "##[group]Fetching the repository", "##[endgroup]",
             "##[group]Checking out the ref", *checkout, "##[endgroup]", "##[group]Run python -m pytest -rA",
             "============================= test session starts ==============================",
             "tests/a.py::test_ok PASSED [100%]",
             "=========================== short test summary info ============================",
             *results, "= 1 passed in 0.1s ="]
    return "".join(stamp + line + "\n" for line in lines)


def _pr(base):
    merge = f"HEAD is now at {MERGE[:8]} Merge {HEAD_SHA} into {base}"
    return ["[command]/usr/bin/git checkout --progress --force refs/remotes/pull/164/merge", merge, "##[endgroup]",
            "[command]/usr/bin/git log -1 --format=%H", MERGE]


def _push(sha):
    return ["[command]/usr/bin/git checkout --progress --force -B main refs/remotes/origin/main",
            "Switched to a new branch 'main'", "##[endgroup]", "[command]/usr/bin/git log -1 --format=%H", sha]


class StaleBaseTests(unittest.TestCase):
    """A PR job merged into an older base than the baseline ran on is not comparable (astrid-runtime PR #164)."""

    RESULTS = ["PASSED tests/a.py::test_ok"]

    def _main(self, base, cand, *extra):
        with tempfile.TemporaryDirectory() as t:
            b, c, out = Path(t, "b.log"), Path(t, "c.log"), Path(t, "out")
            b.write_text(base)
            c.write_text(cand)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = bd.main(["--baseline", f"main={b}", "--candidate", str(c), "--out", str(out), *extra])
            return code, buf.getvalue(), (out / "summary.md").read_text()

    def _tested(self, text):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t, "x.log")
            p.write_text(text)
            return bd.tested_commit(str(p))

    def test_tested_commit_is_the_merge_base_or_the_checked_out_sha(self):
        self.assertEqual(self._tested(_job(_pr(OLD), self.RESULTS)), ("org/repo", OLD, True))
        self.assertEqual(self._tested(_job(_push(NEW), self.RESULTS)), ("org/repo", NEW, False))
        short = ["[command]/usr/bin/git checkout --progress --force abc", "HEAD is now at 2bd818db Fix things"]
        self.assertEqual(self._tested(_job(short, self.RESULTS)), ("org/repo", "2bd818db", False))
        self.assertIsNone(self._tested("PASSED tests/a.py::test_ok\n"))

    def test_the_pr_merge_checkout_wins_over_a_dependency_checkout(self):
        dep = _job(_push("f9e0e964ce1fa75f409dee79749586076f0c64cc"), [], repo="org/dep")
        dep = dep[:dep.index("##[group]Run")].rsplit("\n", 1)[0] + "\n"  # the checkout step only
        self.assertEqual(self._tested(dep + _job(_pr(OLD), self.RESULTS)), ("org/repo", OLD, True))
        self.assertEqual(self._tested(_job(_pr(OLD), self.RESULTS) + dep), ("org/repo", OLD, True))
        # A baseline that checked out the dependency first is read at its checkout of the PR's repository.
        code, out, _ = self._main(dep + _job(_push(NEW), self.RESULTS), _job(_pr(NEW), self.RESULTS), "--strict")
        self.assertNotIn("STALE", out)
        self.assertEqual(code, 0)

    def test_a_pr_merged_into_an_older_base_is_stale_and_exits_3_under_strict(self):
        code, out, summary = self._main(_job(_push(NEW), self.RESULTS), _job(_pr(OLD), self.RESULTS), "--strict")
        line = (f"STALE BASE: candidate merged into {OLD[:12]}, baseline ran on {NEW[:12]}; results are not comparable"
                f" — update the PR branch or compare against a baseline run on {OLD[:12]}")
        self.assertEqual(out.splitlines()[0], line)
        self.assertEqual(summary.splitlines()[0], line)
        self.assertEqual(code, 3)

    def test_stale_base_does_not_list_regressions_under_strict(self):
        bad = ["FAILED tests/a.py::test_ok - expired xfail"]
        code, out, _ = self._main(_job(_push(NEW), self.RESULTS), _job(_pr(OLD), bad), "--strict")
        self.assertEqual(code, 3)
        self.assertNotIn("REGRESSION", out)

    def test_without_strict_it_warns_and_compares_as_before(self):
        bad = ["FAILED tests/a.py::test_ok - expired xfail"]
        code, out, _ = self._main(_job(_push(NEW), self.RESULTS), _job(_pr(OLD), bad))
        self.assertTrue(out.startswith("STALE BASE:"))
        self.assertIn("REGRESSION tests/a.py::test_ok", out)
        self.assertEqual(code, 1)

    def test_allow_base_mismatch_compares_anyway(self):
        code, out, _ = self._main(_job(_push(NEW), self.RESULTS), _job(_pr(OLD), self.RESULTS),
                                  "--strict", "--allow-base-mismatch")
        self.assertTrue(out.startswith("STALE BASE:"))
        self.assertIn("--allow-base-mismatch", out.splitlines()[0])
        self.assertEqual(code, 0)

    def test_a_pr_merged_into_the_baselines_commit_is_not_stale(self):
        code, out, _ = self._main(_job(_push(NEW), self.RESULTS), _job(_pr(NEW), self.RESULTS), "--strict")
        self.assertNotIn("STALE", out)
        self.assertEqual(code, 0)
        short = ["[command]/usr/bin/git checkout --progress --force x", "HEAD is now at 2bd818db Fix things"]
        code, out, _ = self._main(_job(short, self.RESULTS), _job(_pr(NEW), self.RESULTS), "--strict")
        self.assertNotIn("STALE", out)
        self.assertEqual(code, 0)

    def test_an_unknown_base_is_said_and_compared_as_before(self):
        no_checkout = "".join(line + "\n" for line in _job([], self.RESULTS).splitlines()
                              if "Checking out the ref" not in line)
        code, out, _ = self._main(_job(_push(NEW), self.RESULTS), no_checkout, "--strict")
        self.assertIn("base unknown: candidate", out)
        self.assertNotIn("STALE", out)
        self.assertEqual(code, 0)

    def test_plain_pytest_logs_print_no_base_lines(self):
        code, out, _ = self._main("PASSED tests/a.py::test_ok\n", "PASSED tests/a.py::test_ok\n", "--strict")
        self.assertTrue(out.startswith("| Side |"))
        self.assertEqual(code, 0)

    @unittest.skipUnless((_SAMPLES / "c-unit-ubuntu.log").exists(), "PR #164 sample logs not present")
    def test_pr_164_job_logs(self):
        def run(cand):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = bd.main(["--baseline", f"main={_SAMPLES / 'b-unit-ubuntu.log'}",
                                "--candidate", str(_SAMPLES / cand), "--strict"])
            return code, buf.getvalue()
        code, out = run("c-unit-ubuntu.log")
        self.assertTrue(out.startswith(f"STALE BASE: candidate merged into {OLD[:12]}, baseline ran on {NEW[:12]};"))
        self.assertEqual(code, 3)
        code, out = run("n-unit--ubuntu-latest--.log")
        self.assertNotIn("STALE", out)
        self.assertNotEqual(code, 3)


if __name__ == "__main__":
    unittest.main()
