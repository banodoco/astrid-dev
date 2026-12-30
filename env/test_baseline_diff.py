"""Focused proof for env/baseline-diff.py gap 1 (Plan 91 AG-1d).

A test that runs pytest inside itself prints that inner run under pytest's "Captured stdout call" banner.
The inner run's final result line must not close the outer run, and its ids are not the job's ids.
Phase 0's evidence (plans/91-agent-main-green/evidence/release-18-f7efe996/README.md, "Gaps" 1) records the
failure on unit shard 7: tests/test_focused_proof.py prints an inner run whose first final line
("1 deselected in 0.01s") has no progress line, so the outer run was closed there; the job's own summary
section and final result line were never read, and the next inner id was counted as the job's.

Run: python3 -m pytest env/test_baseline_diff.py -q
"""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_loader = importlib.machinery.SourceFileLoader("baseline_diff", str(_HERE / "baseline-diff.py"))
_spec = importlib.util.spec_from_loader("baseline_diff", _loader)
bd = importlib.util.module_from_spec(_spec)
sys.modules["baseline_diff"] = bd
_spec.loader.exec_module(bd)

_STEP = "##[group]Run pytest\n"

# The outer run's real output: one passing and one failing test, read from its own summary section.
_OUTER = """\
===== test session starts =====
collected 2 items

tests/test_a.py .F                                                   [100%]

=================================== FAILURES ===================================
________________________ test_two ________________________

    def test_two():
>       assert False
E       assert False

=========================== short test summary info ============================
FAILED tests/test_a.py::test_two
PASSED tests/test_a.py::test_one
1 failed, 1 passed in 0.10s
"""

# The same run, with the failure printing an inner pytest run under the captured-output banner: the inner
# run's first final line has no progress line, and its second run prints a passing id.
_WITH_CAPTURE = """\
===== test session starts =====
collected 2 items

tests/test_a.py .F                                                   [100%]

=================================== FAILURES ===================================
________________________ test_two ________________________

    def test_two():
        run_inner()
>       assert False
E       assert False

------------------------------- Captured stdout call -------------------------------
1 deselected in 0.01s
tests/test_example.py::test_plain PASSED                             [100%]
1 passed, 3 deselected in 0.02s
=========================== short test summary info ============================
FAILED tests/test_a.py::test_two
PASSED tests/test_a.py::test_one
1 failed, 1 passed in 0.10s
"""


def _write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text)
    return path


def test_reads_the_outer_run_despite_a_captured_inner_run(tmp_path):
    got = bd.parse([str(_write(tmp_path, "captured.log", _WITH_CAPTURE))])
    assert got == {"tests/test_a.py::test_one": bd.PASS, "tests/test_a.py::test_two": bd.FAIL}
    assert "tests/test_example.py::test_plain" not in got


def test_github_step_path_reads_the_outer_run(tmp_path):
    # Phase 0's failure was on a GitHub job log, where a "##[group]Run" step marks the piece: pre-fix the inner
    # run was detected as top-level and its id counted as the job's (6,694 passes against 6,693).
    got = bd.parse([str(_write(tmp_path, "step.log", _STEP + _WITH_CAPTURE))])
    assert got == {"tests/test_a.py::test_one": bd.PASS, "tests/test_a.py::test_two": bd.FAIL}
    assert "tests/test_example.py::test_plain" not in got


def test_capture_does_not_create_a_spurious_bucket(tmp_path):
    base = _write(tmp_path, "base.log", _OUTER)
    cand = _write(tmp_path, "cand.log", _WITH_CAPTURE)
    buckets = bd.sort_results({"base": bd.parse([str(base)])}, bd.parse([str(cand)]))
    assert buckets["regression"] == []
    assert buckets["missing"] == []
    assert buckets["fixed"] == []


def test_identical_logs_exit_zero(tmp_path, capsys):
    base = _write(tmp_path, "base.log", _OUTER)
    cand = _write(tmp_path, "cand.log", _OUTER)
    rc = bd.main(["--baseline", f"base={base}", "--candidate", str(cand), "--strict"])
    assert rc == 0
    capsys.readouterr()


def test_captured_id_cannot_mask_a_real_failure(tmp_path, capsys):
    # The captured id must never appear as a baseline pass that then hides a real change on the candidate.
    base = _write(tmp_path, "base.log", _WITH_CAPTURE)
    cand = _write(tmp_path, "cand.log", _OUTER)
    rc = bd.main(["--baseline", f"base={base}", "--candidate", str(cand), "--strict"])
    assert rc == 0
    capsys.readouterr()

# Gap 2: a run is checked against its own result line. -q with no -rA prints no id line; the result line still
# reports the tests, so 0 ids against "3 passed" is bad input, not a silent pass.
_SILENT = """\
===== test session starts =====
collected 3 items

tests/test_a.py ...                                                  [100%]

3 passed in 0.05s
"""

# The installed-wheel shape: a job log whose second step reports tests but prints no id line (lanes.yml:515).
_SILENT_STEP = """\
##[group]Run pytest -q -rA tests/test_a.py
===== test session starts =====
collected 1 item

tests/test_a.py::test_one PASSED                                    [100%]

1 passed in 0.01s
##[group]Run pytest -q -m installed
===== test session starts =====
collected 3 items

....                                                                 [100%]

3 passed in 0.02s
"""

# A run whose id lines do not add up to its result line (1 row against "2 failed").
_UNDER = """\
===== test session starts =====
collected 2 items

tests/test_a.py .F                                                   [100%]

=========================== short test summary info ============================
FAILED tests/test_a.py::test_two
2 failed, 0 passed in 0.10s
"""

# A skipped test prints no id line and must not be counted, or the check would refuse a good run.
_WITH_SKIP = """\
===== test session starts =====
collected 3 items

tests/test_a.py .s.                                                  [100%]

=========================== short test summary info ============================
PASSED tests/test_a.py::test_one
PASSED tests/test_a.py::test_three
2 passed, 1 skipped in 0.10s
"""


def test_a_silent_zero_id_run_is_refused(tmp_path, capsys):
    silent = _write(tmp_path, "silent.log", _SILENT)
    rc = bd.main(["--baseline", f"base={silent}", "--candidate", str(silent), "--strict"])
    assert rc == 2
    assert "3 test(s)" in capsys.readouterr().err


def test_a_silent_step_inside_a_job_log_is_refused(tmp_path, capsys):
    step = _write(tmp_path, "silent_step.log", _SILENT_STEP)
    rc = bd.main(["--baseline", f"base={step}", "--candidate", str(step), "--strict"])
    assert rc == 2
    capsys.readouterr()


def test_ids_under_the_result_line_are_refused(tmp_path, capsys):
    under = _write(tmp_path, "under.log", _UNDER)
    rc = bd.main(["--baseline", f"base={under}", "--candidate", str(under), "--strict"])
    assert rc == 2
    capsys.readouterr()


def test_skipped_tests_are_not_counted(tmp_path, capsys):
    skip = _write(tmp_path, "skip.log", _WITH_SKIP)
    rc = bd.main(["--baseline", f"base={skip}", "--candidate", str(skip), "--strict"])
    assert rc == 0
    capsys.readouterr()


def test_a_run_matching_its_result_line_is_read(tmp_path):
    good = _write(tmp_path, "good.log", _OUTER)
    assert bd.parse([str(good)]) == {"tests/test_a.py::test_one": bd.PASS, "tests/test_a.py::test_two": bd.FAIL}

# One node that fails in call and errors in teardown prints two summary rows for one id, and the result line counts both.
_FAIL_AND_ERROR = """\
===== test session starts =====
collected 2 items

tests/test_a.py .FE                                                  [100%]

=========================== short test summary info ============================
PASSED tests/test_a.py::test_one
FAILED tests/test_a.py::test_two
ERROR tests/test_a.py::test_two
1 passed, 1 failed, 1 error in 0.10s
"""


def test_a_node_that_fails_and_errors_is_read_with_both_rows(tmp_path):
    log = _write(tmp_path, "fail_error.log", _FAIL_AND_ERROR)
    assert sorted(bd._result_lines(str(log))) == [
        ("ERROR", "tests/test_a.py::test_two"),
        ("FAILED", "tests/test_a.py::test_two"),
        ("PASSED", "tests/test_a.py::test_one"),
    ]
    assert bd.parse([str(log)]) == {"tests/test_a.py::test_one": bd.PASS, "tests/test_a.py::test_two": bd.FAIL}


def test_a_fail_and_error_log_missing_a_row_is_still_refused(tmp_path):
    short = _write(tmp_path, "short.log", _FAIL_AND_ERROR.replace("ERROR tests/test_a.py::test_two\n", ""))
    with pytest.raises(bd.TruncatedLog):
        list(bd._result_lines(str(short)))


# Gap 3/4: --ceiling reads Phase 0's sealed known reds (job_family, id) as a failed side, so a candidate failure
# not on the ceiling is a reintroduced red; --family keeps one platform's rows from excusing another's failure.
_BASE_NONE = """\
===== test session starts =====
collected 1 item

tests/test_a.py .                                                    [100%]

=========================== short test summary info ============================
PASSED tests/test_a.py::test_one
1 passed in 0.10s
"""

_CEIL_ON = ("job_family\tid\tkind\tcluster\tcause\tcard\n"
            "unit\ttests/test_a.py::test_two\tFAILED\tci:C1\tCA1\tAG-X\n")
_CEIL_OTHER = ("job_family\tid\tkind\tcluster\tcause\tcard\n"
               "darwin native\ttests/test_a.py::test_two\tFAILED\tci:C2\tCA25\tAG-C1\n")
_CEIL_EMPTY = "job_family\tid\tkind\tcluster\tcause\tcard\n"


def test_a_ceiling_id_that_fails_is_preexisting(tmp_path, capsys):
    cand = _write(tmp_path, "cand.log", _OUTER)
    ceil_on = _write(tmp_path, "ceil_on.tsv", _CEIL_ON)
    rc = bd.main(["--baseline", f"base={cand}", "--candidate", str(cand),
                  "--ceiling", str(ceil_on), "--family", "unit", "--strict"])
    assert rc == 0
    capsys.readouterr()


def test_a_reintroduced_red_blocks(tmp_path, capsys):
    # passed on the baseline, fails on the candidate, not on the ceiling -> regression (blocks).
    base = _write(tmp_path, "base.log", _BASE_NONE)
    cand = _write(tmp_path, "cand.log", _OUTER)
    ceil_empty = _write(tmp_path, "ceil_empty.tsv", _CEIL_EMPTY)
    rc = bd.main(["--baseline", f"base={base}", "--candidate", str(cand),
                  "--ceiling", str(ceil_empty), "--family", "unit", "--strict"])
    assert rc == 1
    capsys.readouterr()


def test_family_keeps_another_platforms_row_from_excusing(tmp_path, capsys):
    base = _write(tmp_path, "base.log", _BASE_NONE)
    cand = _write(tmp_path, "cand.log", _OUTER)
    ceil_other = _write(tmp_path, "ceil_other.tsv", _CEIL_OTHER)
    rc = bd.main(["--baseline", f"base={base}", "--candidate", str(cand),
                  "--ceiling", str(ceil_other), "--family", "unit", "--strict"])
    assert rc == 1
    capsys.readouterr()


def test_read_ceiling_filters_by_family_and_reads_the_id(tmp_path):
    whole = _write(tmp_path, "ceil_other.tsv", _CEIL_OTHER)
    assert bd.read_ceiling(str(whole), "unit") == {}
    assert bd.read_ceiling(str(whole)) == {"tests/test_a.py::test_two": bd.FAIL}


def test_windows_checkout_detects_a_different_tested_commit(tmp_path, capsys):
    # The Windows runner prints a quoted absolute path, including a space.
    def job(name, sha):
        header = (
            "Syncing repository: banodoco/astrid-agent\n"
            "##[group]Checking out the ref\n"
            '2026-12-27T00:31:51.9571858Z [command]"C:\\Program Files\\Git\\bin\\git.exe" log -1 --format=%H\n'
            f"2026-12-27T00:31:51.9847714Z {sha}\n"
        )
        return str(_write(tmp_path, name, header + _STEP + _OUTER))

    base = job("base.log", "a" * 40)
    candidate = job("candidate.log", "b" * 40)
    assert bd.tested_commit(candidate) == ("banodoco/astrid-agent", "b" * 40, False)
    args = ["--baseline", f"frozen={base}", "--candidate", candidate, "--strict"]
    assert bd.main(args) == 3
    assert "STALE BASE:" in capsys.readouterr().out
    assert bd.main(args + ["--allow-base-mismatch"]) == 0
    assert "STALE BASE:" in capsys.readouterr().out


@pytest.mark.parametrize("line", [
    r'[command]"C:\Program Files\Git\bin\notgit.exe" log -1 --format=%H',
    r'"C:\Program Files\Git\bin\git.exe" log -1 --format=%H',
])
def test_windows_checkout_does_not_trust_a_lookalike_command(tmp_path, line):
    path = _write(tmp_path, "job.log", "##[group]Checking out the ref\n" + line + "\n" + "a" * 40 + "\n")
    assert bd.tested_commit(path) is None
