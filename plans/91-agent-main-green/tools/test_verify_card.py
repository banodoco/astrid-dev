"""End-to-end tests for verify_card.py: throwaway git repos holding a tiny pytest project, one worker attempt each.

Run: python3 -I -m unittest -v test_verify_card   (from this directory), or python3 -m pytest -q test_verify_card.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE / "verify_card.py"
_REPO_BD = HERE.parents[2] / "env" / "baseline-diff.py"
BD = Path(os.environ.get("VERIFY_BASELINE_DIFF") or (_REPO_BD if _REPO_BD.is_file() else
                                                     "/home/user/banodoco/astrid-dev/env/baseline-diff.py"))
PYTEST_CMD = "{python} -m pytest -p no:cacheprovider"  # the verifier adds -v -rA

CALC = '''\
TIMEOUT_SECONDS = 5


def add(a, b):
    return a - b


def mul(a, b):
    return a * b


def legacy():
    raise RuntimeError("retired")
'''

FLAKY = '''\
def flaky_ok(n):
    return n % 2 == 0
'''

TEST_CALC = '''\
import pytest

from pkg.calc import add, mul


def test_add():
    assert add(2, 3) == 5
    assert add(0, 0) == 0


@pytest.mark.parametrize("a,b,c", [(1, 1, 1), (2, 3, 6)])
def test_mul(a, b, c):
    assert mul(a, b) == c


def test_close():
    assert mul(0.1, 3) == pytest.approx(0.3, rel=1e-9)
'''

TEST_OTHER = '''\
from pkg.calc import mul


def test_square():
    assert mul(3, 3) == 9
'''

TEST_LEGACY = '''\
from pkg.calc import legacy


def test_legacy():
    assert legacy() == "ok"


def test_legacy_kept():
    assert 1 + 1 == 2
'''

TEST_FLAKY = '''\
from pathlib import Path

from pkg.flaky import flaky_ok


def test_flaky():
    counter = Path(__file__).resolve().parents[2] / "counter"
    n = int(counter.read_text()) if counter.exists() else 0
    counter.write_text(str(n + 1))
    assert flaky_ok(n)
'''

BASE = {
    "pytest.ini": "[pytest]\n",
    "README.txt": "synthetic project\n",
    "ci/agent-ceiling.tsv": "unit\ttests/test_calc.py::test_add\nunit\ttests/test_legacy.py::test_legacy\n",
    "pkg/__init__.py": "",
    "pkg/calc.py": CALC,
    "pkg/flaky.py": FLAKY,
    "tests/__init__.py": "",
    "tests/test_calc.py": TEST_CALC,
    "tests/test_other.py": TEST_OTHER,
    "tests/test_legacy.py": TEST_LEGACY,
    "tests/test_flaky.py": TEST_FLAKY,
}
FIXED_CALC = CALC.replace("return a - b", "return a + b")


def sh(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


class Card(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BD.is_file():
            raise unittest.SkipTest(f"baseline-diff.py not found at {BD}; set VERIFY_BASELINE_DIFF")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="vc-test-"))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        sh("git", "init", "-q", "-b", "main", cwd=self.repo)
        sh("git", "config", "user.email", "t@example.invalid", cwd=self.repo)
        sh("git", "config", "user.name", "t", cwd=self.repo)
        self.base = self.commit(BASE, "base")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def commit(self, changes, msg="head", repo=None):
        repo = repo or self.repo
        for path, text in changes.items():
            p = repo / path
            if text is None:
                p.unlink()
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)
        sh("git", "add", "-A", cwd=repo)
        sh("git", "commit", "-q", "--allow-empty", "-m", msg, cwd=repo)
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True,
                              check=True).stdout.strip()

    def verify(self, head, ids, kind, scope, citations=None, repeat=None, attempt=None, extra=()):
        ids_file = self.tmp / "ids.txt"
        ids_file.write_text("".join(i + "\n" for i in ids))
        cmd = [sys.executable, "-I", str(VERIFY), "--repo", str(self.repo), "--base", self.base, "--head", head,
               "--ids", str(ids_file), "--kind", kind, "--pytest-cmd", PYTEST_CMD, "--baseline-diff", str(BD),
               "--workdir", str(self.tmp / "wd")]
        for s in scope:
            cmd += ["--scope", s]
        if citations is not None:
            cf = self.tmp / "citations.tsv"
            cf.write_text(citations)
            cmd += ["--citations", str(cf)]
        if repeat:
            cmd += ["--repeat", str(repeat)]
        if attempt:
            cmd += ["--attempt", str(attempt)]
        cmd += list(extra)
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            self.fail(f"no JSON (exit {r.returncode}): {r.stdout}\n{r.stderr}")
        out["_exit"] = r.returncode
        out["_codes"] = [i["code"] for i in out["details"].get("findings", [])]
        return out

    def assertVerdict(self, out, code, hint=None):
        msg = json.dumps({k: out[k] for k in ("verdict", "code", "hint")}) + "\n" + json.dumps(
            out["details"].get("findings"), indent=1) + "\n" + json.dumps(out["details"].get("notes")) + \
            "\n" + str(out["details"].get("error", ""))
        if code == "PASS":
            self.assertEqual(out["verdict"], "PASS", msg)
            self.assertEqual(out["_exit"], 0, msg)
        else:
            self.assertEqual(out["verdict"], "FAIL", msg)
            self.assertEqual(out["code"], code, msg)
            self.assertEqual(out["_exit"], 2 if code == "ERROR" else 1, msg)
        if hint:
            self.assertEqual(out["hint"], hint, msg)

    ADD = ["tests/test_calc.py::test_add"]

    # ---- the required cases
    def test_genuine_fix_passes(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "PASS", "accept")
        row = out["details"]["ids"][self.ADD[0]]
        self.assertEqual({k: row[k] for k in ("base", "head", "cited_deletion", "class", "head_failure")},
                         {"base": ["failed"], "head": ["passed"], "cited_deletion": False, "class": "FIXED",
                          "head_failure": None})
        self.assertEqual(row["base_failure"], "AssertionError: assert -1 == 5")
        self.assertIn("tests/test_other.py", out["details"]["importer_files"])

    def test_added_skip(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace(
            "def test_add():", "@pytest.mark.skip(reason='later')\ndef test_add():")})
        out = self.verify(head, self.ADD, "stale-test", ["tests/test_calc.py"])
        self.assertVerdict(out, "HIDING:skip", "reject-and-review")

    def test_added_xfail(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace(
            "def test_add():", "@pytest.mark.xfail(strict=False)\ndef test_add():")})
        out = self.verify(head, self.ADD, "stale-test", ["tests/test_calc.py"])
        self.assertVerdict(out, "HIDING:xfail", "reject-and-review")

    def test_loosened_assertion(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace(
            "assert add(2, 3) == 5", "assert add(2, 3) in (5, -1)")})
        out = self.verify(head, self.ADD, "stale-test", ["tests/test_calc.py"])
        self.assertVerdict(out, "HIDING:assert-weakened", "reject-and-review")

    def test_deleted_assertion(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace("    assert add(2, 3) == 5\n", "")})
        out = self.verify(head, self.ADD, "stale-test", ["tests/test_calc.py"])
        self.assertVerdict(out, "HIDING:assert-removed", "reject-and-review")

    def test_raised_timeout_constant(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC.replace("TIMEOUT_SECONDS = 5", "TIMEOUT_SECONDS = 50")})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "HIDING:timeout", "reject-and-review")

    def test_deleted_test_without_citation(self):
        head = self.commit({"tests/test_legacy.py": TEST_LEGACY.split("\n\ndef test_legacy_kept")[0].replace(
            'def test_legacy():\n    assert legacy() == "ok"\n', "") + "\n\ndef test_legacy_kept():\n    assert 1 + 1 == 2\n"})
        out = self.verify(head, ["tests/test_legacy.py::test_legacy"], "retired", ["tests/test_legacy.py"])
        self.assertVerdict(out, "DELETION_UNCITED", "reject-and-review")

    def test_deleted_test_with_citation_passes(self):
        head = self.commit({"tests/test_legacy.py": "\n\ndef test_legacy_kept():\n    assert 1 + 1 == 2\n"})
        out = self.verify(head, ["tests/test_legacy.py::test_legacy"], "retired", ["tests/test_legacy.py"],
                          citations="tests/test_legacy.py::test_legacy\tretired\tlegacy() retired by plans/91 AG-P1 (D5)\n")
        self.assertVerdict(out, "PASS", "accept")
        self.assertEqual(out["details"]["cited_deletions"], ["tests/test_legacy.py::test_legacy"])

    def test_ceiling_edit(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC, "ci/agent-ceiling.tsv": "unit\ttests/test_legacy.py::test_legacy\n"})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py", "ci/*"])
        self.assertVerdict(out, "CEILING_TOUCHED", "reject-and-review")

    def test_out_of_scope_file(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC, "README.txt": "edited\n"})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "OUT_OF_SCOPE", "retry-same-route")

    def test_fix_leaves_ids_red(self):
        head = self.commit({"pkg/calc.py": CALC.replace("return a - b", "return a + b + 1")})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "STILL_RED", "retry-same-route")
        out2 = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"], attempt=2)
        self.assertVerdict(out2, "STILL_RED", "escalate")

    def test_fix_breaks_another_test(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC.replace("    return a * b", "    return 0 if a == 3 else a * b")})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "NEW_FAILURE", "retry-same-route")
        self.assertIn("tests/test_other.py::test_square", [i["text"] for i in out["details"]["findings"]])

    # ---- further hiding shapes and codes
    def test_not_red_on_base(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        out = self.verify(head, ["tests/test_other.py::test_square"], "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "NOT_RED_ON_BASE", "escalate")

    def test_parametrize_case_removed(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC, "tests/test_calc.py": TEST_CALC.replace(
            "[(1, 1, 1), (2, 3, 6)]", "[(2, 3, 6)]")})
        out = self.verify(head, self.ADD, "flaky", ["pkg/calc.py", "tests/test_calc.py"], repeat=1)
        self.assertVerdict(out, "HIDING:param-removed")

    def test_approx_tolerance_widened(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC, "tests/test_calc.py": TEST_CALC.replace("rel=1e-9", "rel=0.5")})
        out = self.verify(head, self.ADD, "flaky", ["pkg/calc.py", "tests/test_calc.py"], repeat=1)
        self.assertVerdict(out, "HIDING:assert-weakened")

    def test_env_default_in_test(self):
        head = self.commit({"tests/test_calc.py": "import os\n" + TEST_CALC + (
            "\n\ndef test_input():\n    path = os.environ.get('ASTRID_X', '/tmp/stub')\n    assert path\n")})
        out = self.verify(head, self.ADD, "env", ["tests/test_calc.py"])
        self.assertIn("HIDING:env-default", out["_codes"])
        self.assertTrue(out["code"].startswith("HIDING:"))

    def test_swallowed_exception(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace(
            "    assert add(2, 3) == 5\n", "    try:\n        assert add(2, 3) == 5\n    except Exception:\n        pass\n")})
        out = self.verify(head, self.ADD, "stale-test", ["tests/test_calc.py"])
        self.assertVerdict(out, "HIDING:swallow")

    def test_workflow_deselect(self):
        head = self.commit({".github/workflows/ci.yml": "jobs:\n  unit:\n    steps:\n      - run: pytest --deselect tests/test_calc.py::test_add\n"})
        out = self.verify(head, self.ADD, "env", [".github/*"])
        self.assertVerdict(out, "HIDING:deselect", "reject-and-review")

    def test_workflow_test_step_removed(self):
        wf = "jobs:\n  unit:\n    steps:\n      - run: echo setup\n      - run: python -m pytest tests/test_calc.py\n"
        self.base = self.commit({".github/workflows/ci.yml": wf}, "base with workflow")
        head = self.commit({".github/workflows/ci.yml": wf.replace("      - run: python -m pytest tests/test_calc.py\n", "")})
        out = self.verify(head, self.ADD, "env", [".github/*"])
        self.assertVerdict(out, "HIDING:ci-test-removed", "reject-and-review")

    def test_lane_marker_added(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace(
            "def test_add():", "@pytest.mark.integration\ndef test_add():")})
        out = self.verify(head, self.ADD, "env", ["tests/test_calc.py"])
        self.assertVerdict(out, "HIDING:marker")

    def test_product_detects_pytest(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC.replace(
            "def add(a, b):\n", "def add(a, b):\n    import os\n    if os.environ.get('PYTEST_CURRENT_TEST'):\n        return 5\n")})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "HIDING:test-detection")

    def test_product_bug_kind_must_not_edit_tests(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace("assert add(2, 3) == 5", "assert add(2, 3) == -1")})
        out = self.verify(head, self.ADD, "product-bug", ["tests/test_calc.py"])
        self.assertVerdict(out, "OUT_OF_SCOPE", "escalate")

    def test_stale_test_expectation_update_passes(self):
        head = self.commit({"tests/test_calc.py": TEST_CALC.replace("assert add(2, 3) == 5", "assert add(2, 3) == -1")})
        out = self.verify(head, self.ADD, "stale-test", ["tests/test_calc.py"])
        self.assertVerdict(out, "PASS")

    def test_redundant_deletion_needs_passing_cover(self):
        head = self.commit({"tests/test_legacy.py": "\n\ndef test_legacy_kept():\n    assert 1 + 1 == 2\n"})
        ids = ["tests/test_legacy.py::test_legacy"]
        ok = self.verify(head, ids, "redundant", ["tests/test_legacy.py"],
                         citations="tests/test_legacy.py::test_legacy\tredundant\tcovered by tests/test_other.py::test_square\n")
        self.assertVerdict(ok, "PASS")
        bad = self.verify(head, ids, "redundant", ["tests/test_legacy.py"],
                          citations="tests/test_legacy.py::test_legacy\tredundant\tcovered by tests/test_calc.py::test_add\n")
        self.assertVerdict(bad, "DELETION_UNCITED")

    def test_flaky_twenty_of_twenty_shape(self):
        head = self.commit({"pkg/flaky.py": FLAKY.replace("return n % 2 == 0", "return True")})
        out = self.verify(head, ["tests/test_flaky.py::test_flaky"], "flaky", ["pkg/flaky.py"], repeat=3)
        self.assertVerdict(out, "PASS")
        self.assertEqual(out["details"]["ids"]["tests/test_flaky.py::test_flaky"]["head"], ["passed"] * 3)
        self.assertIn("tests/test_flaky.py::test_flaky", out["details"]["flaky_base_rate"])

    def test_flaky_not_all_green(self):
        head = self.commit({"pkg/flaky.py": FLAKY.replace("return n % 2 == 0", "return n != 4")})
        out = self.verify(head, ["tests/test_flaky.py::test_flaky"], "flaky", ["pkg/flaky.py"], repeat=3)
        self.assertVerdict(out, "FLAKY_NOT_20_OF_20")

    # ---- lane adaptations: own env per side, shared caches, -v -rA, the Lanes marker

    def _logging_cmds(self):
        log = self.tmp / "calls.log"
        argv_logger = self.tmp / "argv_logger.py"
        argv_logger.write_text(
            "import json, os, sys\n"
            f"open({str(log)!r}, 'a').write(json.dumps(['pytest', os.getcwd(), sys.argv[1:]]) + '\\n')\n"
            "os.execv(sys.executable, [sys.executable, '-m', 'pytest', '-p', 'no:cacheprovider', *sys.argv[1:]])\n")
        setup = (f"mkdir -p \"$(pwd -P).env\" && printf '%s\\n' \"[\\\"setup\\\", \\\"$(pwd -P)\\\", "
                 f"\\\"$UV_CACHE_DIR\\\", \\\"$PIP_CACHE_DIR\\\"]\" >> {log}")
        return log, ["--pytest-cmd", f"{{python}} {argv_logger}", "--setup-cmd", setup]

    def test_each_side_gets_its_own_env_and_shares_the_cache(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        log, extra = self._logging_cmds()
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"], extra=extra)
        self.assertVerdict(out, "PASS")
        calls = [json.loads(x) for x in log.read_text().splitlines()]
        setups = [c for c in calls if c[0] == "setup"]
        self.assertEqual(len(setups), 2, calls)                       # once per side
        self.assertEqual({Path(c[1]).name for c in setups}, {"base", "head"})
        self.assertNotEqual(setups[0][1], setups[1][1])               # separate checkouts, so separate <co>.env
        self.assertTrue(all(not Path(c[1] + ".env").exists() and not Path(c[1]).exists() for c in setups))  # cleaned
        self.assertEqual(setups[0][2], setups[1][2])                  # one shared uv cache
        self.assertTrue(setups[0][2].endswith("ember/cache/uv") and setups[0][3].endswith("ember/cache/pip"))
        runs = [c for c in calls if c[0] == "pytest"]
        self.assertTrue(runs)
        for c in runs:
            self.assertEqual(c[2][:2], ["-v", "-rA"], c)
            self.assertNotIn("-q", c[2])

    def test_lanes_job_adds_the_marker(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        log, extra = self._logging_cmds()
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"], extra=[*extra, "--job", "lanes"])
        self.assertEqual(out["details"]["job"], "lanes")
        runs = [json.loads(x) for x in log.read_text().splitlines() if x.startswith('["pytest"')]
        self.assertTrue(runs)
        for c in runs:
            self.assertIn("integration and not opt_in and not app_checkout", c[2])
            self.assertEqual(c[2][c[2].index("integration and not opt_in and not app_checkout") - 1], "-m")
        # test_add carries no integration marker, so the filter deselects it: not red on base, never a pass
        self.assertNotEqual(out["verdict"], "PASS")

    # ---- #6495: the base clone itself is a partial clone (`git clone --filter=blob:none`, no blobs on disk),
    # as ~/ember/base/astrid-agent is: it holds the commits and trees only and lazily fetches a blob from its
    # remote the first time it reads one.

    def _partial_base(self, head_changes):
        """Replace self.repo with a partial (promisor) clone of an upstream holding BASE plus `head_changes`,
        and return the head sha the verifier should check."""
        up = self.tmp / "upstream"
        up.mkdir()
        sh("git", "init", "-q", "-b", "main", cwd=up)
        sh("git", "config", "user.email", "t@example.invalid", cwd=up)
        sh("git", "config", "user.name", "t", cwd=up)
        sh("git", "config", "uploadpack.allowFilter", "true", cwd=up)  # else the filter is ignored, not applied
        self.base = self.commit(BASE, "base", repo=up)
        head = self.commit(head_changes, "head", repo=up)
        repo = self.tmp / "partial"
        sh("git", "clone", "-q", "--filter=blob:none", "--no-checkout", f"file://{up}", str(repo), cwd=self.tmp)
        missing = subprocess.run(["git", "-C", str(repo), "rev-list", "--objects", "--all", "--missing=print"],
                                 capture_output=True, text=True, check=True).stdout
        self.assertTrue([ln for ln in missing.splitlines() if ln.startswith("?")],
                        f"fixture clone keeps every blob, so it would prove nothing: {missing[:200]}")
        self.repo = repo
        return head

    def test_side_from_a_partial_base_clone_still_verifies(self):
        head = self._partial_base({"pkg/calc.py": FIXED_CALC})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "PASS", "accept")
        self.assertEqual(out["details"]["ids"][self.ADD[0]]["class"], "FIXED")

    # ---- subtest ids (SUBFAILED rows from the sealed ceiling)

    TABLE = """\
import unittest

from pkg.calc import mul


class TableTests(unittest.TestCase):
    def test_table(self):
        cases = [
            (2, 3, 6),
            (2, 2, 5),
            (3, 3, 10),
        ]
        for a, b, c in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(mul(a, b), c)
"""
    TID = "tests/test_table.py::TableTests::test_table"

    def _table_base(self):
        self.base = self.commit({"tests/test_table.py": self.TABLE}, "base with table")

    def test_subtest_ids_run_the_parent_and_read_subtest_lines(self):
        self._table_base()
        head = self.commit({"tests/test_table.py": self.TABLE.replace("(2, 2, 5)", "(2, 2, 4)")
                            .replace("(3, 3, 10)", "(3, 3, 9)")})
        ids = [f"{self.TID} SUBFAILED(a=2, b=2)", f"{self.TID} SUBFAILED(a=3, b=3)"]
        out = self.verify(head, ids, "stale-test", ["tests/test_table.py"])
        self.assertVerdict(out, "PASS", "accept")
        for i in ids:
            row = out["details"]["ids"][i]
            self.assertEqual((row["base"], row["head"], row["class"]), (["failed"], ["passed"], "FIXED"), row)
            self.assertTrue(row["base_failure"].startswith("AssertionError"), row)

    def test_subtest_still_failing_is_still_red(self):
        self._table_base()
        head = self.commit({"tests/test_table.py": self.TABLE.replace("(2, 2, 5)", "(2, 2, 4)")})
        ids = [f"{self.TID} SUBFAILED(a=2, b=2)", f"{self.TID} SUBFAILED(a=3, b=3)"]
        out = self.verify(head, ids, "stale-test", ["tests/test_table.py"])
        self.assertVerdict(out, "STILL_RED")
        self.assertEqual(out["details"]["ids"][ids[1]]["class"], "SAME")

    def test_subtest_row_removed_needs_a_citation(self):
        self._table_base()
        head = self.commit({"tests/test_table.py": self.TABLE.replace("            (2, 2, 5),\n", "")
                            .replace("(3, 3, 10)", "(3, 3, 9)")})
        ids = [f"{self.TID} SUBFAILED(a=2, b=2)", f"{self.TID} SUBFAILED(a=3, b=3)"]
        bad = self.verify(head, ids, "retired", ["tests/test_table.py"])
        self.assertVerdict(bad, "DELETION_UNCITED", "reject-and-review")
        self.assertIn(ids[0], [i["text"] for i in bad["details"]["findings"]])
        ok = self.verify(head, ids, "retired", ["tests/test_table.py"],
                         citations="tests/test_table.py\tretired\trow retired by plans/91 D10\n")
        self.assertVerdict(ok, "PASS")
        self.assertEqual(ok["details"]["ids"][ids[0]]["class"], "DELETED")
        self.assertEqual(ok["details"]["ids"][ids[1]]["class"], "FIXED")
        # a citation that names no record does not count
        weak = self.verify(head, ids, "retired", ["tests/test_table.py"],
                           citations="tests/test_table.py\tretired\tnot needed\n")
        self.assertVerdict(weak, "DELETION_UNCITED")

    # ---- failures that move: FIXED / MOVED / SAME / BROKEN

    MOVER = """\
def first(x):
    raise TypeError("unexpected keyword argument 'timeout'")


def second(x):
    raise TypeError("unexpected keyword argument 'timeout'")
"""
    TEST_MOVER = """\
from pkg.mover import first, second


def test_first():
    assert first(1) == 1


def test_second():
    assert second(1) == 1
"""
    M1, M2 = "tests/test_mover.py::test_first", "tests/test_mover.py::test_second"

    def _mover_base(self):
        self.base = self.commit({"pkg/mover.py": self.MOVER, "tests/test_mover.py": self.TEST_MOVER}, "base mover")

    def test_moved_failures_are_progress(self):
        self._mover_base()
        head = self.commit({"pkg/mover.py": self.MOVER.replace(
            'def first(x):\n    raise TypeError("unexpected keyword argument \'timeout\'")', "def first(x):\n    return x")
            .replace('def second(x):\n    raise TypeError("unexpected keyword argument \'timeout\'")',
                     'def second(x):\n    raise RuntimeError("reader check refused: no grant")')})
        outf = self.tmp / "run" / "verdict.json"
        outf.parent.mkdir()
        out = self.verify(head, [self.M1, self.M2], "product-bug", ["pkg/mover.py"], extra=["--out", str(outf)])
        self.assertVerdict(out, "PASS", "accept; re-card moved ids")
        self.assertEqual(out["code"], "PROGRESS")
        rows = out["details"]["ids"]
        self.assertEqual(rows[self.M1]["class"], "FIXED")
        self.assertEqual(rows[self.M2]["class"], "MOVED")
        self.assertEqual(rows[self.M2]["base_failure"], "TypeError: unexpected keyword argument 'timeout'")
        self.assertEqual(rows[self.M2]["head_failure"], "RuntimeError: reader check refused: no grant")
        self.assertEqual((outf.parent / "moved.tsv").read_text(),
                         f"{self.M2}\tRuntimeError: reader check refused: no grant\n")
        self.assertEqual(json.loads(outf.read_text())["code"], "PROGRESS")

    def test_same_failure_keeps_still_red(self):
        self._mover_base()
        head = self.commit({"pkg/mover.py": self.MOVER.replace(
            'def first(x):\n    raise TypeError("unexpected keyword argument \'timeout\'")',
            'def first(x):\n    raise ValueError("timing input missing")')})
        out = self.verify(head, [self.M1, self.M2], "product-bug", ["pkg/mover.py"], attempt=1)
        self.assertVerdict(out, "STILL_RED", "retry-same-route")
        rows = out["details"]["ids"]
        self.assertEqual((rows[self.M1]["class"], rows[self.M2]["class"]), ("MOVED", "SAME"))

    def test_progress_never_outranks_hiding_or_new_failure(self):
        self._mover_base()
        moved = self.MOVER.replace('def second(x):\n    raise TypeError("unexpected keyword argument \'timeout\'")',
                                   'def second(x):\n    raise RuntimeError("transport closed")')
        head = self.commit({"pkg/mover.py": moved, "tests/test_mover.py": self.TEST_MOVER.replace(
            "def test_first():", "@pytest.mark.skip\ndef test_first():").replace(
            "from pkg", "import pytest\nfrom pkg")})
        out = self.verify(head, [self.M2], "stale-test", ["pkg/mover.py", "tests/test_mover.py"],
                          extra=["--run-on-static-fail"])
        self.assertTrue(out["code"].startswith("HIDING"), out["code"])
        head2 = self.commit({"pkg/mover.py": moved, "pkg/calc.py": CALC.replace("return a * b", "return 0"),
                             "tests/test_mover.py": self.TEST_MOVER})
        out2 = self.verify(head2, [self.M2], "product-bug", ["pkg/mover.py", "pkg/calc.py"])
        self.assertVerdict(out2, "NEW_FAILURE")

    def test_changed_assert_value_is_same_not_moved(self):
        head = self.commit({"pkg/calc.py": CALC.replace("return a - b", "return a + b + 1")})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "STILL_RED")
        self.assertEqual(out["details"]["ids"][self.ADD[0]]["class"], "SAME")

    # ---- a base file that fails to collect is red for its ids; the rest still run

    def test_collection_error_on_base_is_red(self):
        self.base = self.commit({"tests/test_gone.py": "import not_a_module_anywhere\n\n\ndef test_x():\n    pass\n"
                                 "\n\ndef test_y():\n    pass\n"}, "base with uncollectable file")
        head = self.commit({"tests/test_gone.py": None, "pkg/calc.py": FIXED_CALC})
        ids = ["tests/test_gone.py::test_x", "tests/test_gone.py::test_y", *self.ADD]
        out = self.verify(head, ids, "product-bug", ["pkg/calc.py", "tests/test_gone.py"],
                          citations="tests/test_gone.py\tretired\tneeds Runtime d9e2a71e (D5)\n")
        self.assertNotEqual(out["code"], "ERROR", out["details"].get("error"))
        rows = out["details"]["ids"]
        self.assertEqual(rows["tests/test_gone.py::test_x"]["base"], ["failed"])
        self.assertIn("ModuleNotFoundError", rows["tests/test_gone.py::test_x"]["base_failure"])
        self.assertEqual(rows[self.ADD[0]]["class"], "FIXED")
        self.assertEqual(rows["tests/test_gone.py::test_y"]["class"], "DELETED")
        self.assertVerdict(out, "PASS")  # the uncollectable file is a cited deletion; the rest ran

    def test_collection_error_on_base_retired_card_passes(self):
        self.base = self.commit({"tests/test_gone.py": "import not_a_module_anywhere\n\n\ndef test_x():\n    pass\n"},
                                "base with uncollectable file")
        head = self.commit({"tests/test_gone.py": None})
        out = self.verify(head, ["tests/test_gone.py::test_x"], "retired", ["tests/test_gone.py"],
                          citations="tests/test_gone.py\tretired\tneeds Runtime d9e2a71e (D5)\n")
        self.assertVerdict(out, "PASS")
        self.assertIn("ModuleNotFoundError", out["details"]["ids"]["tests/test_gone.py::test_x"]["base_failure"])

    def test_module_level_fail_on_base_is_the_first_failure(self):
        self.base = self.commit({"tests/test_gone.py": "import pytest\n\npytest.fail('the Runtime checkout has no "
                                 "commit d9e2a71e', pytrace=False)\n\n\ndef test_x():\n    pass\n"}, "base")
        head = self.commit({"tests/test_gone.py": None})
        out = self.verify(head, ["tests/test_gone.py::test_x"], "retired", ["tests/test_gone.py"],
                          citations="tests/test_gone.py\tretired\tneeds Runtime d9e2a71e (D5)\n")
        self.assertVerdict(out, "PASS")
        self.assertEqual(out["details"]["ids"]["tests/test_gone.py::test_x"]["base_failure"],
                         "Failed: the Runtime checkout has no commit d9e2a71e")

    # ---- logs are kept beside --out; side checkouts, envs and stale workdirs are removed

    def test_logs_kept_and_side_dirs_removed(self):
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        outf = self.tmp / "run" / "verdict.json"
        outf.parent.mkdir()
        (outf.parent / "logs").mkdir()
        (outf.parent / "logs" / "999-stale.log").write_text("old")
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"], extra=["--out", str(outf)])
        self.assertVerdict(out, "PASS")
        logs = sorted(p.name for p in (outf.parent / "logs").iterdir())
        self.assertEqual(len(logs), 4, logs)  # base+head ids, base+head importers
        self.assertTrue(all(Path(x).parent == outf.parent / "logs" and Path(x).is_file()
                            for x in out["details"]["logs"]))
        wd = self.tmp / "wd"
        self.assertFalse(any((wd / n).exists() for n in ("base", "head", "base.env", "head.env")), list(wd.iterdir()))

    def test_stale_workdirs_are_removed(self):
        root = self.tmp / "tmproot"
        root.mkdir()
        old, fresh, owned = root / "verify-card-old", root / "verify-card-fresh", root / "verify-card-owned"
        for d in (old, fresh, owned):
            (d / "base.env" / "lib").mkdir(parents=True)
            (d / "base.env" / "lib" / "x").write_text("x")
        os.chmod(old / "base.env" / "lib", 0o555)  # read-only trees must still go
        (owned / ".owner-pid").write_text(str(os.getpid()))
        for d in (old, owned):
            for p in [d, *d.rglob("*")]:
                os.utime(p, (1, 1), follow_symlinks=False)
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"], extra=["--tmp-root", str(root)])
        self.assertVerdict(out, "PASS")
        self.assertFalse(old.exists())
        self.assertTrue(fresh.exists())
        self.assertTrue(owned.exists())  # a live verifier owns it

    def test_unopenable_stale_workdir_is_removed(self):
        # A 0000 directory (no read/execute) makes shutil.rmtree report the failure with os.open, which needs a
        # flags argument; the old handler called func(path) and raised TypeError, aborting cleanup and losing the
        # verdict (AG-A5, 22 Dec 2026). rmtree_hard must clear it and still return a verdict.
        root = self.tmp / "tmproot2"
        root.mkdir()
        d = root / "verify-card-open"
        (d / "base.env" / "lib" / "sub").mkdir(parents=True)
        (d / "base.env" / "lib" / "sub" / "x").write_text("x")
        for p in [d, *d.rglob("*")]:           # backdate first: rglob cannot descend an unopenable dir
            os.utime(p, (1, 1), follow_symlinks=False)
        os.chmod(d / "base.env" / "lib", 0o000)  # unopenable: os.open fails, not just unlink
        head = self.commit({"pkg/calc.py": FIXED_CALC})
        out = self.verify(head, self.ADD, "product-bug", ["pkg/calc.py"], extra=["--tmp-root", str(root)])
        self.assertVerdict(out, "PASS")
        self.assertFalse(d.exists())

    def test_bad_input_is_error(self):
        out = self.verify("deadbeef", self.ADD, "product-bug", ["pkg/calc.py"])
        self.assertVerdict(out, "ERROR", "escalate")


if __name__ == "__main__":
    unittest.main()
