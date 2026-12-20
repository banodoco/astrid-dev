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
