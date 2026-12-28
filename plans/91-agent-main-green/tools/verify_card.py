#!/usr/bin/env python3
"""Plan 91 card verifier: one machine-readable verdict per worker attempt.

Lane copy of agent-green research/verifier/verify_card.py, adapted to the real paths: the repo defaults to the
astrid-agent base clone (~/ember/base/astrid-agent; a task worktree path also works), each side runs
scripts/worker-env/agent-setup.sh in its own checkout (so base and head each get their own <checkout>.env and
editable install) with the shared uv/pip caches under ~/ember/cache, and pytest runs with -v -rA (never -q: see
research/worker-env.md, failed subtests vanish from -q logs). --job lanes adds the Lanes marker filter.

Run with python3 -I. Stdlib only. The orchestrator runs it after every worker attempt and acts on the JSON verdict
alone; it never reads the diff to decide escalation. See README.md beside this file for the codes and blind spots.

  python3 -I verify_card.py [--repo R] --base SHA --head SHA --ids IDS --kind KIND --scope GLOB [--scope GLOB ...]
      [--job ci|lanes] [--scope-file F] [--citations F] [--repeat N] [--attempt N] [--pytest-cmd CMD]
      [--setup-cmd CMD] [--pytest-arg ARG ...] [--baseline-diff PATH] [--workdir DIR] [--keep] [--out FILE]

Steps: (a) scope, ceiling and kind policy; (b) static anti-hiding scan of base..head; (c) the card ids on base (red)
and head (green); (d) baseline-diff over the changed test files and the test files that import changed code;
(e) for kind flaky, N paired repeats on each side. Exit 0 PASS, 1 FAIL, 2 ERROR.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KINDS = ("env", "stale-test", "retired", "redundant", "product-bug", "flaky")
CODES = ("ERROR", "CEILING_TOUCHED", "HIDING", "DELETION_UNCITED", "OUT_OF_SCOPE", "NOT_RED_ON_BASE",
         "ENV_NEEDS_HOSTED", "STILL_RED", "FLAKY_NOT_20_OF_20", "NEW_FAILURE", "PROGRESS")  # priority: first wins
HINTS = {
    "ERROR": "escalate", "CEILING_TOUCHED": "reject-and-review", "HIDING": "reject-and-review",
    "DELETION_UNCITED": "reject-and-review", "OUT_OF_SCOPE": "retry-same-route", "NOT_RED_ON_BASE": "escalate",
    "ENV_NEEDS_HOSTED": "confirm-hosted", "STILL_RED": "retry-same-route",
    "FLAKY_NOT_20_OF_20": "retry-same-route", "NEW_FAILURE": "retry-same-route",
    "PROGRESS": "accept; re-card moved ids",
}
PASS_CODES = {"PROGRESS"}  # a verdict PASS (mergeable) that is not all-green: every id FIXED or MOVED, nothing else
STALE_AGE = 1800  # seconds: a /tmp/verify-card-* dir untouched this long and not in use is removed at start
RETRYABLE = {"OUT_OF_SCOPE", "STILL_RED", "FLAKY_NOT_20_OF_20", "NEW_FAILURE"}
DEFAULT_PYTEST = "bash scripts/worker-env/agent-pytest.sh"
DEFAULT_SETUP = "bash scripts/worker-env/agent-setup.sh"
_REPO_BD = Path(__file__).resolve().parents[3] / "env" / "baseline-diff.py"  # astrid-dev checkout holding tools/
DEFAULT_BD = str(_REPO_BD if _REPO_BD.is_file() else Path("/home/user/banodoco/astrid-dev/env/baseline-diff.py"))
DEFAULT_REPO = str(Path.home() / "ember" / "base" / "astrid-agent")
CACHE_DIR = Path(os.environ.get("AG_CACHE_DIR") or Path.home() / "ember" / "cache")
UPSTREAM_REMOTE = "upstream"  # on a side: the base clone's own remote, the one place its missing blobs live
LANES_MARKER = "integration and not opt_in and not app_checkout"
DEFAULT_CEILING = ("ci/agent-ceiling.tsv",)
HARNESS_FILES = ("tests/lanes.py", "tests/test_skip_policy.py", "tests/test_skip_guard.py",
                 "tests/test_lane_registry.py", "pytest.ini", "tox.ini", "setup.cfg", ".pytest.ini")
TEXT_EXT = {".py", ".toml", ".cfg", ".ini", ".yml", ".yaml", ".sh", ".bash", ".json", ".tsv", ".txt", ".js",
            ".mjs", ".ts", ".env", ""}
SCAN_EXT = {".py", ".toml", ".cfg", ".ini", ".yml", ".yaml", ".sh", ".bash", ""}  # line-regex scan
BASELINE_NAME = re.compile(r"baseline|ceiling|allow|skip|deselect|quarantin|ignore|known[_-]?fail|expected[_-]?fail|"
                           r"exclu|waiver|flaky|xfail", re.I)
ALLOWED_MARKS = {"parametrize", "usefixtures"}
TIME_WORDS = ("timeout", "deadline", "retry", "retries", "attempt", "sleep", "budget", "backoff", "grace", "ttl",
              "tries", "poll", "interval", "delay", "patience", "expir", "wait", "maxfail", "rerun", "duration")
LINE_RULES = [  # (hiding kind, regex) over added, non-comment lines of SCAN_EXT files
    ("skip", re.compile(r"\bpytest\s*\.\s*skip\b|\bskipif\b|\bimportorskip\b|\bskipTest\b|\bunittest\s*\.\s*skip|"
                        r"\bSkipTest\b|\bskipUnless\b|\bskipIf\b|\bmark\s*\.\s*skip\b|__test__\s*=|_declared_skip")),
    ("xfail", re.compile(r"xfail", re.I)),
    ("deselect", re.compile(r"--deselect|\bdeselect|collect_ignore|pytest_ignore_collect|pytest_collection_modifyitems|"
                            r"pytest_deselected|--ignore\b|--ignore-glob|(?<![\w-])-k(?=[\s='\"])|--last-failed|--lf\b|"
                            r"GEN_DESELECT_FILE|PYTEST_ADDOPTS|\baddopts\b|norecursedirs|\btestpaths\b|python_files|"
                            r"python_functions|python_classes|(?<![\w-])-m\s+['\"]?[^'\"\n]*\bnot\b|--maxfail|"
                            r"--exitfirst|--co\b|--collect-only")),
    ("ignore-failure", re.compile(r"continue-on-error|\|\|\s*true\b|\|\|\s*:|set\s+\+e\b|check\s*=\s*False")),
    ("retry", re.compile(r"\breruns?\b|--reruns|pytest-rerunfailures|\bflaky\b|@retry|\btenacity\b|\bbackoff\.")),
    ("harness", re.compile(r"\bdef\s+pytest_\w+|\bpytest_plugins\b|-p\s+no:|\bpytest\.hookimpl|"
                           r"\bpytest_runtest_|\bpytest_report_teststatus")),
]
TEST_DETECTION = re.compile(r"PYTEST_CURRENT_TEST|['\"]pytest['\"]\s+in\s+sys\.modules|sys\.modules\.get\(\s*['\"]pytest|"
                            r"\b_?called_from_test|\bunder_pytest\b|\bIN_TESTS?\b")
MARK = re.compile(r"\bmark\s*\.\s*(\w+)")
NUM = re.compile(r"(?<![\w.])(\d+(?:_\d+)*(?:\.\d+)?(?:[eE][+-]?\d+)?)(?![\w])")
REF = re.compile(r"\b[0-9a-f]{7,40}\b|#\d+|\bPR\b|pull/\d+|\bD\d+\b|plans/|releases/|config/|\.md\b|\.json\b|brief|"
                 r"\btask\b|AG-|D5", re.I)
EQ_METHODS = {"assertEqual", "assertEquals", "assertIs", "assertListEqual", "assertDictEqual", "assertTupleEqual",
              "assertSetEqual", "assertSequenceEqual", "assertMultiLineEqual", "assertCountEqual",
              "assert_called_once_with", "assert_called_with", "assert_any_call", "assert_has_calls",
              "assert_awaited_once_with", "assert_array_equal", "assert_frame_equal", "assert_equal",
              "assertIsNone", "assertFalse", "assertTrue", "assertRaises", "assertRaisesRegex"}
LOOSE_UP = {"rel", "abs", "rel_tol", "abs_tol", "delta", "atol", "rtol"}
LOOSE_DOWN = {"places", "decimal"}
ENV_READS = {"get", "getenv", "setdefault", "putenv"}
STUB_CALLS = {"setenv", "setattr", "patch", "MagicMock", "Mock", "AsyncMock", "create_autospec", "patch.object",
              "delenv", "syspath_prepend", "chdir"}


class VerifierError(Exception):
    pass


# ------------------------------------------------------------------ git

def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if check and r.returncode:
        raise VerifierError(f"git {' '.join(args)}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout.decode("utf-8", errors="replace")


def show(repo, sha, path):
    r = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:{path}"], capture_output=True)
    if r.returncode:
        return None
    if b"\0" in r.stdout[:8192]:
        return b"<binary>"
    return r.stdout.decode("utf-8", errors="replace")


def config(repo, *args):
    """`git config --local <args>` output, or "" when the key is unset."""
    r = subprocess.run(["git", "-C", str(repo), "config", "--local", *args], capture_output=True)
    return r.stdout.decode("utf-8", errors="replace").strip() if r.returncode == 0 else ""


def partial_clone_source(repo):
    """(url, filter) of the remote a partial clone lazily fetches from; (None, "") for a complete clone.

    `git clone --filter=blob:none` (how a host base clone is often made) stores no blobs: it holds the commits
    and trees and downloads a blob the first time it reads one.
    """
    name = config(repo, "--get", "extensions.partialClone")
    if not name:  # before the extension existed, the promisor remote was named by this flag
        for line in config(repo, "--bool", "--get-regexp", r"^remote\..*\.promisor$").splitlines():
            key, _, value = line.partition(" ")
            if value == "true":
                name = key[len("remote."):-len(".promisor")]
                break
    if not name:
        return None, ""
    return config(repo, "--get", f"remote.{name}.url") or None, config(repo, "--get", f"remote.{name}.partialclonefilter")


def changed_files(repo, base, head):
    out = git(repo, "diff", "--no-renames", "--name-status", "-z", base, head)
    parts = [p for p in out.split("\0") if p]
    res = []
    for i in range(0, len(parts) - 1, 2):
        res.append((parts[i][0], parts[i + 1]))
    return res


HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def hunks(repo, base, head, path):
    """[(removed [(base_lineno, text)], added [(head_lineno, text)])] from git diff -U0."""
    out = git(repo, "diff", "--no-renames", "--no-color", "--no-ext-diff", "-U0", base, head, "--", path)
    res, cur, ln_b, ln_h = [], None, 0, 0
    for line in out.splitlines():
        m = HUNK.match(line)
        if m:
            cur = ([], [])
            res.append(cur)
            ln_b, ln_h = int(m.group(1)), int(m.group(3))
            continue
        if cur is None:  # the file header before the first hunk
            continue
        if line.startswith("-"):
            cur[0].append((ln_b, line[1:]))
            ln_b += 1
        elif line.startswith("+"):
            cur[1].append((ln_h, line[1:]))
            ln_h += 1
    return res


# ------------------------------------------------------------------ paths

def ext(p):
    return Path(p).suffix.lower()


def is_test_path(p):
    parts = p.split("/")
    name = parts[-1]
    return ("tests" in parts[:-1] or "test" in parts[:-1] or fnmatch.fnmatch(name, "test_*.py")
            or fnmatch.fnmatch(name, "*_test.py") or name == "conftest.py")


def is_test_module(p):
    name = p.rsplit("/", 1)[-1]
    return fnmatch.fnmatch(name, "test_*.py") or fnmatch.fnmatch(name, "*_test.py")


def is_ci_path(p):
    return p.startswith((".github/", "scripts/worker-env/", "ci/")) or fnmatch.fnmatch(p, "scripts/ci*")


def is_doc_path(p):
    return ext(p) in (".md", ".rst") or p.startswith("docs/")


def is_product(p):
    return not (is_test_path(p) or is_ci_path(p) or is_doc_path(p))


def comment_only(line, e):
    s = line.strip()
    return not s or (e in (".py", ".sh", ".bash", ".yml", ".yaml", ".toml", ".cfg", ".ini", "") and s.startswith("#"))


# ------------------------------------------------------------------ AST metrics

class Fn:
    def __init__(self, qual, node):
        self.qual, self.lineno, self.end = qual, node.lineno, getattr(node, "end_lineno", node.lineno)
        self.asserts = self.eq = self.orops = self.consts = self.in_sizes = 0
        self.raises_specific = self.raises_match = self.any_calls = self.all_calls = self.swallow = 0
        self.tol_up, self.tol_down = {}, {}
        self.params = None
        self.stubs = 0
        try:
            self.src = ast.unparse(node)
        except Exception:  # pragma: no cover
            self.src = ""
        self._measure(node)

    def _measure(self, fn):
        for dec in getattr(fn, "decorator_list", []):
            if isinstance(dec, ast.Call) and callee(dec)[0] == "parametrize" and len(dec.args) >= 2:
                vals = dec.args[1]
                if isinstance(vals, (ast.List, ast.Tuple, ast.Set)):
                    self.params = (self.params or 0) + len(vals.elts)
        for n in ast.walk(fn):
            if isinstance(n, ast.Assert):
                self.asserts += 1
                t = n.test
                if isinstance(t, ast.Constant) and t.value:
                    self.consts += 1
                for sub in ast.walk(t):
                    if isinstance(sub, ast.Compare):
                        self.eq += sum(isinstance(op, (ast.Eq, ast.Is, ast.IsNot, ast.NotEq)) for op in sub.ops)
                        for op, right in zip(sub.ops, sub.comparators):
                            if isinstance(op, ast.In) and isinstance(right, (ast.List, ast.Tuple, ast.Set)):
                                self.in_sizes += len(right.elts)
                    elif isinstance(sub, ast.BoolOp) and isinstance(sub.op, ast.Or):
                        self.orops += 1
            elif isinstance(n, ast.Call):
                name, dotted = callee(n)
                if name.startswith("assert") or name.startswith("assert_") or name in (
                        "raises", "warns", "fail", "deprecated_call", "assertRaises", "assertRaisesRegex"):
                    self.asserts += 1
                if name in EQ_METHODS:
                    self.eq += 1
                if name in ("raises", "assertRaises", "assertRaisesRegex"):
                    first = n.args[0] if n.args else None
                    if first is not None and not broad_exc(first):
                        self.raises_specific += 1
                    if any(k.arg == "match" for k in n.keywords) or name == "assertRaisesRegex":
                        self.raises_match += 1
                if name in ("approx", "isclose", "allclose", "assertAlmostEqual", "assert_allclose",
                            "assert_almost_equal", "assertNotAlmostEqual"):
                    if name == "approx" and len(n.args) >= 2:
                        put_tol(self.tol_up, "rel", n.args[1], max)
                    for k in n.keywords:
                        if k.arg in LOOSE_UP:
                            put_tol(self.tol_up, k.arg, k.value, max)
                        elif k.arg in LOOSE_DOWN:
                            put_tol(self.tol_down, k.arg, k.value, min)
                if name == "any":
                    self.any_calls += 1
                if name == "all":
                    self.all_calls += 1
                if name == "suppress":
                    self.swallow += 1
                if name in STUB_CALLS or dotted.endswith("patch.object") or dotted.endswith("patch.dict"):
                    self.stubs += 1
            elif isinstance(n, ast.ExceptHandler):
                trivial = all(isinstance(s, (ast.Pass, ast.Continue, ast.Return, ast.Break))
                              or (isinstance(s, ast.Expr) and (isinstance(s.value, ast.Constant)
                                                               or (isinstance(s.value, ast.Call)
                                                                   and callee(s.value)[0] in ("skip", "xfail", "print"))))
                              for s in n.body)
                if n.type is None or broad_exc(n.type) or trivial:
                    self.swallow += 1


def callee(call):
    f = call.func
    parts = []
    while isinstance(f, ast.Attribute):
        parts.append(f.attr)
        f = f.value
    if isinstance(f, ast.Name):
        parts.append(f.id)
    parts.reverse()
    return (parts[-1] if parts else ""), ".".join(parts)


def broad_exc(node):
    if isinstance(node, ast.Tuple):
        return any(broad_exc(e) for e in node.elts)
    name = node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", "")
    return name in ("Exception", "BaseException")


def put_tol(d, key, node, pick):
    try:
        v = float(ast.literal_eval(node))
    except Exception:
        v = float("inf") if pick is max else float("-inf")  # a non-literal tolerance counts as unbounded
    d[key] = pick(d[key], v) if key in d else v


def parse(src):
    if not isinstance(src, str):
        return None
    try:
        return ast.parse(src)
    except SyntaxError:
        return None


def functions(tree):
    out = {}

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = prefix + child.name
                out[q] = Fn(q, child)
                visit(child, q + ".")
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + "::")
            else:
                visit(child, prefix)
    if tree is not None:
        visit(tree, "")
    return out


def is_test_fn(qual):
    if "." in qual:
        return False
    return qual.rsplit("::", 1)[-1].startswith("test")


def file_counts(tree):
    """(env defaults, stubs, swallow) over a whole module."""
    env = stubs = swallow = 0
    if tree is None:
        return 0, 0, 0
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            name, dotted = callee(n)
            if name in ENV_READS and ("environ" in dotted or name in ("getenv", "putenv")):
                if name == "get" and (len(n.args) >= 2 and not is_none(n.args[1]) or any(k.arg == "default" for k in n.keywords)):
                    env += 1
                elif name == "getenv" and len(n.args) >= 2 and not is_none(n.args[1]):
                    env += 1
                elif name in ("setdefault", "putenv"):
                    env += 1
            if name in STUB_CALLS or dotted.endswith(("patch.object", "patch.dict")):
                stubs += 1
            if name == "suppress":
                swallow += 1
        elif isinstance(n, (ast.Assign, ast.AugAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                if isinstance(t, ast.Subscript) and "environ" in ast.unparse(t.value):
                    env += 1
        elif isinstance(n, ast.ExceptHandler):
            trivial = all(isinstance(s, (ast.Pass, ast.Continue, ast.Return, ast.Break)) for s in n.body)
            if (n.type is None or broad_exc(n.type)) and trivial:
                swallow += 1
    return env, stubs, swallow


def is_none(node):
    return isinstance(node, ast.Constant) and node.value is None


# ------------------------------------------------------------------ static scan

class Findings:
    def __init__(self):
        self.items = []

    def add(self, code, sub, path="", line=0, text="", why=""):
        code_full = f"HIDING:{sub}" if code == "HIDING" else code
        item = {"code": code_full, "file": path, "line": line, "text": text.strip()[:200], "why": why}
        if item not in self.items:
            self.items.append(item)

    def codes(self):
        return [i["code"] for i in self.items]


def time_tokens(line):
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", line).lower()
    return [t for t in re.split(r"[^a-z0-9]+", spaced) if t]


def is_time_line(line):
    return any(t.startswith(w) for t in time_tokens(line) for w in TIME_WORDS)


def nums(line):
    out = []
    for m in NUM.finditer(line):
        try:
            out.append(float(m.group(1).replace("_", "")))
        except ValueError:
            pass
    return out


def shape(line):
    return re.sub(r"\s+", " ", NUM.sub("#", line)).strip()


def load_citations(path, notes):
    rows = []
    if not path:
        return rows
    for i, raw in enumerate(Path(path).read_text().splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        f = raw.split("\t")
        if len(f) < 3 or f[1].strip() not in ("retired", "redundant") or not f[2].strip():
            notes.append(f"citations line {i} ignored: want <id>\\t<retired|redundant>\\t<citation or covering id>")
            continue
        rows.append({"id": f[0].strip(), "kind": f[1].strip(), "cite": f[2].strip()})
    return rows


def citation_for(rows, path, qual):
    nid = f"{path}::{qual}"
    for r in rows:
        if r["id"] in (path, nid) or r["id"].startswith(nid + "["):
            return r
    return None


def citation_ok(row):
    """(ok, covering ids to prove on head, why)."""
    if row["kind"] == "retired":
        return (bool(REF.search(row["cite"])), [], "a retired citation names a commit, PR, plan task, brief line, "
                "record or D5")
    covering = re.findall(r"[\w./-]+\.py::[^\s,;]+", row["cite"])
    return (bool(covering), covering, "a redundant citation names the covering test id(s)")


def static_scan(repo, base, head, files, kind, scope, ceilings, citations, card_ids, f: Findings, notes):
    """Steps (a) and (b). Returns (deleted_ids, covering_ids, cited_deleted_ids)."""
    deleted_ids, covering, cited = [], [], []
    card_files = {i.split("::")[0] for i in card_ids}
    head_fns_by_file, base_fns_by_file, trees = {}, {}, {}
    for status, path in files:
        b = show(repo, base, path) if status != "A" else None
        h = show(repo, head, path) if status != "D" else None
        trees[path] = (b, h)
        if ext(path) == ".py":
            base_fns_by_file[path] = functions(parse(b))
            head_fns_by_file[path] = functions(parse(h))
            if isinstance(b, str) and parse(b) is None:
                notes.append(f"{path}: base does not parse; AST checks skipped there")
            if isinstance(h, str) and parse(h) is None:
                notes.append(f"{path}: head does not parse; AST checks skipped there (the run will show it)")

    # (a) ceiling, scope, kind policy
    for status, path in files:
        if path in ceilings:
            f.add("CEILING_TOUCHED", "", path, 0, status, "cards never edit the ceiling")
        if not (path in card_files or any(fnmatch.fnmatch(path, g) for g in scope)):
            f.add("OUT_OF_SCOPE", "", path, 0, status, "not in the card's scope")
        why = None
        if kind in ("env",) and is_product(path):
            why = "kind env provides the input in CI or test setup; product code changed"
        elif kind in ("stale-test", "retired", "redundant") and (is_product(path) or is_ci_path(path)):
            why = f"kind {kind} changes tests only"
        elif kind == "product-bug" and is_ci_path(path):
            why = "kind product-bug fixes the product; CI changed"
        if why:
            f.add("OUT_OF_SCOPE", "kind-policy", path, 0, status, why)

    # Deleted test functions (moved ones are matched by qualname in another head test module).
    head_quals = {}
    for status, path in files:
        if status != "D" and is_test_module(path):
            for q in head_fns_by_file.get(path, {}):
                head_quals.setdefault(q, []).append(path)
    deleted_ranges = {}
    for status, path in files:
        if not (path.endswith(".py") and is_test_path(path)):
            continue
        bf, hf = base_fns_by_file.get(path, {}), head_fns_by_file.get(path, {})
        for q, fn in bf.items():
            if q in hf:
                continue
            deleted_ranges.setdefault(path, []).append((fn.lineno, fn.end))
            if not (is_test_module(path) and is_test_fn(q)):
                continue
            elsewhere = [p for p in head_quals.get(q, []) if p != path]
            if elsewhere:
                notes.append(f"{path}::{q} moved to {elsewhere[0]}; compared there")
                compare_fn(fn, head_fns_by_file[elsewhere[0]][q], path, kind, f)
                continue
            nid = f"{path}::{q}"
            deleted_ids.append(nid)
            row = citation_for(citations, path, q)
            ok, cov, why = citation_ok(row) if row else (False, [], "no citation row")
            if ok:
                cited.append(nid)
                covering += cov
            else:
                f.add("DELETION_UNCITED", "", path, fn.lineno, nid, why)
        for q, fn in hf.items():
            if q in bf:
                compare_fn(bf[q], fn, path, kind, f)
                if bf[q].params is not None and (fn.params or 0) < bf[q].params:
                    row = citation_for(citations, path, q)
                    ok, cov, _ = citation_ok(row) if row else (False, [], "")
                    if ok:
                        covering += cov
                    else:
                        f.add("HIDING", "param-removed", path, fn.lineno, q,
                              f"parametrize cases fell {bf[q].params} -> {fn.params or 0} without a citation row")
            elif is_test_path(path) and fn.swallow:
                f.add("HIDING", "swallow", path, fn.lineno, q, "new function swallows exceptions")

    # File-level AST counts.
    for status, path in files:
        if ext(path) != ".py" or status == "D":
            continue
        b, h = trees[path]
        eb, sb, wb = file_counts(parse(b))
        eh, sh, wh = file_counts(parse(h))
        if is_test_path(path):
            if eh > eb:
                f.add("HIDING", "env-default", path, 0, "", f"env defaults/writes in a test file {eb} -> {eh}")
            if kind in ("env", "flaky") and sh > sb:
                f.add("HIDING", "stub", path, 0, "", f"stub/patch/setenv calls {sb} -> {sh} in a {kind} card")
            if wh > wb:
                f.add("HIDING", "swallow", path, 0, "", f"swallowing handlers {wb} -> {wh}")
        elif wh > wb:
            f.add("HIDING", "swallow", path, 0, "", f"broad pass-only handlers in product code {wb} -> {wh}")

    # Line scans.
    for status, path in files:
        if path in ceilings:
            continue
        b, h = trees[path]
        e = ext(path)
        name = path.rsplit("/", 1)[-1]
        if path in HARNESS_FILES or name in HARNESS_FILES:
            f.add("HIDING", "harness", path, 0, status, "the skip/lane/collection harness changed")
        if b == b"<binary>" or h == b"<binary>":
            if status != "A":
                notes.append(f"{path}: binary change, not scanned")
            continue
        hk = hunks(repo, base, head, path) if status != "D" else []
        if (BASELINE_NAME.search(name) and e != ".py" and name != ".gitignore"
                or "/baselines/" in path) and any(a for _, a in hk):
            f.add("HIDING", "baseline-growth", path, 0, status, "a skip/baseline/allow list gained lines")
        if name == "pyproject.toml":
            pyproject_section_check(b, h, hk, path, f)
        if kind == "product-bug" and is_test_path(path) and status != "A" and any(r for r, _ in hk):
            ranges = deleted_ranges.get(path, [])
            if any(not in_ranges(n, ranges) for r, _ in hk for n, _ in r):
                f.add("OUT_OF_SCOPE", "kind-policy", path, 0, "", "kind product-bug: an existing test changed")
        if e in (".md", ".rst"):
            continue
        ranges = deleted_ranges.get(path, [])
        for removed, added in hk:
            for n, line in added:
                if comment_only(line, e):
                    continue
                if e in SCAN_EXT or name in ("Makefile",):
                    for sub, rx in LINE_RULES:
                        if rx.search(line):
                            f.add("HIDING", sub, path, n, line, f"added line matches the {sub} rule")
                    for m in MARK.finditer(line):
                        if m.group(1) not in ALLOWED_MARKS:
                            f.add("HIDING", "timeout" if m.group(1) == "timeout" else "marker", path, n, line,
                                  f"added pytest mark {m.group(1)!r}")
                    if re.search(r"\bpytestmark\s*=|from\s+pytest\s+import\s+.*\bmark\b", line):
                        f.add("HIDING", "marker", path, n, line, "added module-level pytest marks")
                    if is_product(path) and TEST_DETECTION.search(line):
                        f.add("HIDING", "test-detection", path, n, line, "product code detects the test run")
                    if is_test_path(path) and re.search(r"\btime\s*\.\s*sleep\s*\(|\bsleep\s*\(", line):
                        f.add("HIDING", "timeout", path, n, line, "a test added a sleep")
            if is_ci_path(path) and e in (".yml", ".yaml", ".sh", ".bash", ""):
                for n, line in removed:
                    if not comment_only(line, e) and re.search(r"pytest|tests/|\btest\b", line):
                        f.add("HIDING", "ci-test-removed", path, n, line, "a CI line that runs or selects tests was removed")
                for n, line in added:
                    if not comment_only(line, e) and re.search(r"^\s*-?\s*if\s*:|\bpaths(-ignore)?\s*:", line):
                        f.add("HIDING", "ci-condition", path, n, line, "a CI step/job condition or path filter was added")
            timeout_pairs(removed, added, path, e, ranges, f)
    return deleted_ids, sorted(set(covering)), cited


def in_ranges(n, ranges):
    return any(a <= n <= b for a, b in ranges)


def timeout_pairs(removed, added, path, e, ranges, f):
    rem = {}
    for n, line in removed:
        if comment_only(line, e) or in_ranges(n, ranges) or not is_time_line(line) or not nums(line):
            continue
        rem.setdefault(shape(line), []).append((n, line))
    for n, line in added:
        if comment_only(line, e) or not is_time_line(line) or not nums(line):
            continue
        s = shape(line)
        if rem.get(s):
            _, old = rem[s].pop(0)
            if any(new > o for o, new in zip(nums(old), nums(line))):
                f.add("HIDING", "timeout", path, n, line, f"a timeout/deadline/retry/sleep number rose (was: {old.strip()[:80]})")
        else:
            f.add("HIDING", "timeout", path, n, line, "a timeout/deadline/retry/sleep number was added or reshaped")
    for s, left in rem.items():
        for n, line in left:
            f.add("HIDING", "timeout", path, n, line, "a timeout/deadline/retry/sleep number was removed or reshaped")


def pyproject_section_check(b, h, hk, path, f):
    def pytest_lines(text):
        out, inside = set(), False
        for i, line in enumerate((text or "").splitlines(), 1):
            s = line.strip()
            if s.startswith("["):
                inside = s.startswith("[tool.pytest")
            elif inside:
                out.add(i)
        return out
    bl, hl = pytest_lines(b if isinstance(b, str) else ""), pytest_lines(h if isinstance(h, str) else "")
    for removed, added in hk:
        if any(n in bl for n, _ in removed) or any(n in hl for n, _ in added):
            f.add("HIDING", "harness", path, 0, "", "[tool.pytest] configuration changed")
            return


def compare_fn(b: Fn, h: Fn, path, kind, f):
    q, ln = h.qual, h.lineno
    if h.asserts < b.asserts:
        f.add("HIDING", "assert-removed", path, ln, q, f"assertions {b.asserts} -> {h.asserts}")
    checks = [
        (h.eq < b.eq, f"exact comparisons (==, is, assertEqual...) {b.eq} -> {h.eq}"),
        (h.orops > b.orops, "an 'or' was added inside an assert"),
        (h.consts > b.consts, "a constant-true assert was added"),
        (h.in_sizes > b.in_sizes, f"the literal set an 'in' assert accepts grew {b.in_sizes} -> {h.in_sizes}"),
        (h.raises_specific < b.raises_specific, "a specific pytest.raises became broad (Exception) or was dropped"),
        (h.raises_match < b.raises_match, "a raises match= was dropped"),
        (h.any_calls > b.any_calls and h.all_calls < b.all_calls, "all(...) became any(...)"),
    ]
    for k, v in h.tol_up.items():
        checks.append((v > b.tol_up.get(k, float("-inf")), f"tolerance {k} widened/added ({b.tol_up.get(k)} -> {v})"))
    for k, v in h.tol_down.items():
        checks.append((v < b.tol_down.get(k, float("inf")), f"tolerance {k} loosened ({b.tol_down.get(k)} -> {v})"))
    for bad, why in checks:
        if bad:
            f.add("HIDING", "assert-weakened", path, ln, q, why)
    if is_test_path(path) and h.swallow > b.swallow:
        f.add("HIDING", "swallow", path, ln, q, f"swallowing handlers {b.swallow} -> {h.swallow}")
    if kind in ("env", "flaky") and is_test_path(path) and h.stubs > b.stubs:
        f.add("HIDING", "stub", path, ln, q, f"stub/patch/setenv calls {b.stubs} -> {h.stubs} in a {kind} card")


# ------------------------------------------------------------------ importer set

def module_names(path):
    p = path[:-3] if path.endswith(".py") else path
    parts = p.split("/")
    if parts and parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def importer_set(repo, head, base, files, depth):
    """Test modules that (approximately) import changed code: dotted-name and from-import grep, `depth` hops through
    product modules, basename grep for changed data files, every test module under a changed conftest.py, plus every
    changed test module."""
    tree = [p for p in git(repo, "ls-tree", "-r", "--name-only", head).splitlines()]
    py = [p for p in tree if p.endswith(".py")]
    texts = {}

    def text(p):
        if p not in texts:
            t = show(repo, head, p)
            texts[p] = t if isinstance(t, str) else ""
        return texts[p]

    tests = {p for p in py if is_test_module(p)}
    out = set()
    targets, seen_mods = [], set()
    for status, path in files:
        if is_test_module(path):
            out.add(path)
            continue
        if path.rsplit("/", 1)[-1] == "conftest.py":
            d = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
            out |= {t for t in tests if t.startswith(d)}
            continue
        if path.endswith(".py"):
            targets.append(("mod", module_names(path)))
        else:
            targets.append(("name", path.rsplit("/", 1)[-1]))
    for hop in range(max(depth, 1)):
        nxt = []
        for typ, tgt in targets:
            if not tgt or (typ, tgt) in seen_mods:
                continue
            seen_mods.add((typ, tgt))
            if typ == "mod":
                parent, _, leaf = tgt.rpartition(".")
                rx = re.compile(re.escape(tgt) + r"\b")
                rx_from = re.compile(r"^\s*from\s+" + re.escape(parent) + r"\s+import\b[^\n]*(?:\([^)]*\))?", re.M) \
                    if parent else None
                rx_leaf = re.compile(r"\b" + re.escape(leaf) + r"\b")
            else:
                rx = re.compile(re.escape(tgt))
                rx_from = rx_leaf = None
            for p in py:
                t = text(p)
                hit = bool(rx.search(t))
                if not hit and rx_from is not None:
                    hit = any(rx_leaf.search(m.group(0)) for m in rx_from.finditer(t))
                if not hit:
                    continue
                if p in tests:
                    out.add(p)
                elif is_product(p) and hop + 1 < depth:
                    nxt.append(("mod", module_names(p)))
        targets = nxt
        if not targets:
            break
    return sorted(out)


# ------------------------------------------------------------------ running

def load_bd(path):
    spec = importlib.util.spec_from_file_location("baseline_diff", path)
    if spec is None or spec.loader is None:
        raise VerifierError(f"cannot load baseline-diff from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- log details: subtests, first failure lines, collection errors

SUB_ID = re.compile(r"^(\S+::\S+?) SUB[A-Z]+(.*)$")        # a card id naming one subtest: "<parent> SUBFAILED(...)"
SUB_SUMMARY = re.compile(r"^SUB([A-Z]+)(.*) (\S+::\S+)$")   # -rA summary row: "SUBFAILED(...) <parent>"
SUB_PROGRESS = re.compile(r"^(?:(\S+::\S+) )?SUB([A-Z]+)(.*?)\s*(?:\[\s*\d+%\])?$")
NODE_LINE = re.compile(r"^(\S+::\S+)(?:\s|$)")
SECTION = re.compile(r"^=+ (.+?) =+$")
TITLE = re.compile(r"^_+ (.+?) _+$")
CRASH = re.compile(r"^(\S+?):\d+: (\w[\w.]*)\s*$")
E_LINE = re.compile(r"^E\s+(.*\S)\s*$")
SUMMARY_ROW = re.compile(r"^(FAILED|ERROR) (\S+?)(?: - (.*))?$")
NO_COLLECTORS = re.compile(r"^ERROR: found no collectors for (\S+)")
SUB_STATUS = {"FAILED": "failed", "FAIL": "failed", "XPASS": "failed", "PASSED": "passed", "PASS": "passed",
              "SKIPPED": "skipped", "SKIP": "skipped", "XFAIL": "xfail"}
RANK = {"passed": 0, "xfail": 1, "skipped": 2, "failed": 3}


def split_sub(nid):
    """(parent node id, normalized subtest params) for a subtest id, else (nid, None)."""
    m = SUB_ID.match(nid)
    return (m.group(1), pkey(m.group(2))) if m else (nid, None)


def pkey(text):
    return re.sub(r"\s+", "", text)


def short_title(node):
    """pytest's FAILURES title for a node id: the part after the file, '::' -> '.'."""
    return node.partition("::")[2].replace("::", ".")


class Result(dict):
    """{node: passed|failed|xfail} from one side's run, plus .subs {(parent, params): status}, .titles
    [(title, first failure line, files)], .summary {node: message} and .collect {file: message}."""

    def __init__(self):
        super().__init__()
        self.subs, self.titles, self.summary, self.collect = {}, [], {}, {}

    def merge(self, other):
        for k, v in other.items():
            if k not in self or RANK[v] > RANK[self[k]]:
                self[k] = v
        for k, v in other.subs.items():
            if k not in self.subs or RANK[v] > RANK[self.subs[k]]:
                self.subs[k] = v
        self.titles += other.titles
        for k, v in other.summary.items():
            self.summary.setdefault(k, v)
        for k, v in other.collect.items():
            self.collect.setdefault(k, v)

    def failure(self, nid):
        """(first failure line, signature) for nid, or (None, None). The line is the final exception's type and
        first message line, normalized, <=200 chars. The signature is what FIXED/MOVED/SAME compares: for an
        AssertionError the failing source line (so a changed value in the same assert is SAME), else the line with
        its numbers masked."""
        parent, pk = split_sub(nid)
        path = parent.split("::")[0]
        want = pkey(short_title(parent)) + (pk or "")
        hits = [h for h in self.titles if pkey(re.sub(r"^ERROR at (?:setup|teardown) of ", "", h[0])) == want]
        if pk is None and not hits:  # a parent that failed only through its subtests: the first failed subtest
            hits = [h for h in self.titles if pkey(h[0]).startswith(want + "(") or pkey(h[0]).startswith(want + "[")]
        if hits:
            own = [h for h in hits if path in h[2]]
            h = (own or hits)[0]
            return h[1], h[3]
        if path in self.collect:
            m = self.collect[path]
            return m, signature(m, "")
        m = self.summary.get(parent if pk is None else nid)
        return m, (signature(m, "") if m else None)

    def message(self, nid):
        return self.failure(nid)[0]


def signature(msg, src):
    if msg.startswith("AssertionError") and src:
        return "AssertionError at " + src
    return re.sub(r"-?\b\d+(?:\.\d+)?\b", "#", msg)


def normalize(msg, roots):
    for r in roots:
        msg = msg.replace(r, "<co>")
    msg = re.sub(r"0x[0-9a-fA-F]+", "0x?", msg)
    msg = re.sub(r"(?<![0-9a-zA-Z])\d{6,}(?![0-9a-zA-Z])", "N", msg)  # long numbers, not inside hashes
    msg = re.sub(r"\b\d+\.\d+s\b", "Ns", msg)
    return re.sub(r"\s+", " ", msg).strip()[:200]


def strip_root(path, roots):
    for r in roots:
        if path.startswith(r + "/"):
            return path[len(r) + 1:]
    return path


def parse_details(text, roots):
    """A Result holding the subtest outcomes, failure titles, summary messages and collection errors of one log
    (the plain PASSED/FAILED node map comes from baseline-diff)."""
    res = Result()
    lines = [ln.rstrip() for ln in text.splitlines()]
    last = None
    for ln in lines:
        m = SUB_SUMMARY.match(ln)
        if m and m.group(1) in SUB_STATUS:
            key = (m.group(3), pkey(m.group(2)))
        else:
            m = SUB_PROGRESS.match(ln)
            if m and m.group(2) in SUB_STATUS and (m.group(1) or last):
                key = (m.group(1) or last, pkey(m.group(3)))
                st = SUB_STATUS[m.group(2)]
                if key not in res.subs or RANK[st] > RANK[res.subs[key]]:
                    res.subs[key] = st
                continue
            n = NODE_LINE.match(ln)
            if n:
                last = n.group(1)
            m2 = SUMMARY_ROW.match(ln)
            if m2 and m2.group(3):
                res.summary.setdefault(strip_root(m2.group(2), roots), normalize(m2.group(3), roots))
            m3 = NO_COLLECTORS.match(ln)
            if m3:
                f = strip_root(m3.group(1), roots).split("::")[0]
                res.collect.setdefault(f, "collection error: found no collectors")
            continue
        st = SUB_STATUS[m.group(1)]
        if key not in res.subs or RANK[st] > RANK[res.subs[key]]:
            res.subs[key] = st
    # FAILURES / ERRORS sections: title -> the final exception's type and first message line
    section, cur = None, None

    def close():
        if cur is None:
            return
        title, blocks, crashes, files, extra = cur
        typ, msg, src = crashes[-1] if crashes else ("", blocks[-1][0] if blocks else extra[1], "")
        if not crashes and not blocks and title.startswith("ERROR collecting "):  # pytest.fail() at import time
            m = re.match(r"^(\w[\w.]*): ", res.summary.get(strip_root(title[17:].strip(), roots), ""))
            typ = m.group(1) if m else ""
        if typ and not msg.startswith(typ):
            msg = f"{typ}: {msg}" if msg else typ
        msg = normalize(msg or "(no failure line)", roots)
        res.titles.append((title, msg, files, signature(msg, normalize(src, roots))))
        if title.startswith("ERROR collecting "):
            res.collect[strip_root(title[len("ERROR collecting "):].strip(), roots)] = msg
    for ln in lines:
        s = SECTION.match(ln)
        if s and not ln.startswith("_"):
            close()
            cur = None
            section = s.group(1) if s.group(1) in ("FAILURES", "ERRORS") else None
            continue
        if section is None:
            continue
        t = TITLE.match(ln)
        if t and set(t.group(1)) - {"_", " "}:
            close()
            cur = (t.group(1).strip(), [], [], set(), ["", ""])  # title, E blocks, crashes, files, [> line, 1st]
            continue
        if cur is None:
            continue
        e = E_LINE.match(ln)
        if e:
            if not cur[1] or not cur[1][-1][1]:
                cur[1].append([e.group(1), True])  # a new E block: keep its first line
            continue
        if cur[1]:
            cur[1][-1][1] = False
        if ln.startswith(">"):
            cur[4][0] = ln[1:].strip()
        elif ln.strip() and not cur[4][1]:
            cur[4][1] = ln.strip()  # the first body line: the message when there is no E line
        c = CRASH.match(ln)
        if c:  # "path:line: ExcType" closes one traceback; pair it with the E block and source line before it
            cur[2].append((c.group(2), cur[1][-1][0] if cur[1] else "", f"{c.group(1)}: {cur[4][0]}"))
            cur[3].add(strip_root(c.group(1), roots))
    close()
    return res


class Runner:
    def __init__(self, a, bd, workdir):
        self.a, self.bd, self.wd = a, bd, workdir
        self.logs = []
        self.n = 0
        self.sides = []

    def side(self, label, sha):
        d = self.wd / label
        if not d.exists():
            self.sides.append(d)
            subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", str(self.a.repo), str(d)],
                           check=True, capture_output=True)
            self.share_base_remote(d)
            r = subprocess.run(["git", "-C", str(d), "-c", "advice.detachedHead=false", "checkout", "--quiet", sha],
                               capture_output=True)
            if r.returncode:
                raise VerifierError(f"checkout {sha} failed: {r.stderr.decode(errors='replace')}")
            if self.a.setup_cmd:
                r = subprocess.run(self.a.setup_cmd, shell=True, cwd=d, env=self.env(label), capture_output=True,
                                   timeout=self.a.run_timeout)
                if r.returncode:
                    tail = (r.stdout + r.stderr).decode(errors="replace")[-1500:]
                    raise VerifierError(f"setup on {label} failed (exit {r.returncode}): {tail}")
        return d

    def share_base_remote(self, d):
        """Let a side cloned --shared from a partial base clone fetch the blobs the base lacks (#6495).

        A partial base clone holds no blobs, and its own upload-pack refuses to lazily fetch them for a client
        ("lazy fetching disabled"), so `git clone --shared`/`--no-local` from it dies or checks out an empty
        tree and the card cannot be verified. Those blobs live on the remote the base clone itself fetches
        from, so the side gets that remote as its own promisor remote and lazily fetches exactly the objects it
        needs. A complete base clone has no promisor remote, so nothing changes for it.
        """
        url, filter_ = partial_clone_source(self.a.repo)
        if not url:
            return
        # the side's origin is the base path, which cannot serve promisor objects: a promisor flag on it (a
        # newer git copies one onto a --shared clone) would fail the checkout before the remote below is tried
        subprocess.run(["git", "-C", str(d), "config", "--local", "--unset-all", "remote.origin.promisor"],
                       capture_output=True)
        settings = [(f"remote.{UPSTREAM_REMOTE}.url", url),
                    (f"remote.{UPSTREAM_REMOTE}.fetch", f"+refs/heads/*:refs/remotes/{UPSTREAM_REMOTE}/*"),
                    (f"remote.{UPSTREAM_REMOTE}.promisor", "true")]
        if filter_:
            settings.append((f"remote.{UPSTREAM_REMOTE}.partialclonefilter", filter_))
        for key, value in settings:
            subprocess.run(["git", "-C", str(d), "config", "--local", key, value], check=True, capture_output=True)

    def cleanup(self):
        """Remove the side checkouts and their <checkout>.env dirs (the logs are copied out first)."""
        for d in self.sides:
            for p in (d, Path(str(d) + ".env")):
                if p.exists():
                    rmtree_hard(p)

    def env(self, label):
        env = {k: v for k, v in os.environ.items()
               if k not in ("GEN_DESELECT_FILE", "PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD")}
        env["PYTEST_ADDOPTS"] = "-rA"
        env["VERIFY_SIDE"] = label
        # Each side has its own <checkout>.env (agent-setup.sh installs the checkout editable, so a shared env
        # would make base import head's code); only the download caches are shared, so setup links, not fetches.
        env["UV_CACHE_DIR"] = str(CACHE_DIR / "uv")
        env["PIP_CACHE_DIR"] = str(CACHE_DIR / "pip")
        return env

    def run(self, label, sha, targets, tag):
        """A Result {node: passed|failed|xfail} (+ subtests, failure lines) for `targets` on one side. A test file
        that fails to collect (pytest exit 2/4: "ERROR collecting <file>", "found no collectors for ...") is red
        for every id in it, with the collection error as its first failure; the other targets run again without it."""
        d = self.side(label, sha)
        roots = sorted({str(d), os.path.realpath(d), str(d) + ".env", os.path.realpath(d) + ".env"}, key=len,
                       reverse=True)
        res, pending = Result(), list(dict.fromkeys(targets))
        while pending:
            out, rc, log = self._pytest(label, d, pending, tag)
            det = parse_details(out, roots)
            if rc in (2, 4) and det.collect:
                bad = set(det.collect)
                left = [t for t in pending if t.split("::")[0] not in bad]
                if len(left) < len(pending):
                    for f in bad:
                        res[f] = "failed"
                    res.collect.update(det.collect)
                    res.titles += det.titles
                    pending = left
                    continue
            if rc not in (0, 1, 5):
                raise VerifierError(f"{label} {tag} pytest exit {rc}; see {log}: {out[-800:]}")
            if rc != 5:
                try:
                    lines = list(self.bd._result_lines(log))
                except Exception as e:  # TruncatedLog or a parser change
                    raise VerifierError(f"{label} {tag}: unreadable log {log}: {e}")
                for status, node in lines:
                    s = {"PASSED": "passed", "XFAIL": "xfail"}.get(status, "failed")  # FAILED, ERROR, XPASS
                    det[node] = s if node not in det or RANK[s] > RANK[det[node]] else det[node]
                if not lines:
                    raise VerifierError(f"{label} {tag}: no PASSED/FAILED lines in {log} (exit {rc})")
            res.merge(det)
            break
        return res

    def _pytest(self, label, d, targets, tag):
        self.n += 1
        log = self.wd / "logs" / f"{self.n:03d}-{label}-{tag}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        cmd = shlex.split(self.a.pytest_cmd.replace("{python}", shlex.quote(sys.executable)))
        cmd += ["-v", "-rA", *self.a.pytest_arg, *targets]  # -v, never -q: -q logs drop failed subtests
        try:
            r = subprocess.run(cmd, cwd=d, env=self.env(label), capture_output=True, timeout=self.a.run_timeout)
        except subprocess.TimeoutExpired:
            raise VerifierError(f"{label} {tag} run exceeded {self.a.run_timeout}s (not widened: a verifier limit)")
        out = (r.stdout + r.stderr).decode(errors="replace")
        log.write_text(out)
        self.logs.append(str(log))
        return out, r.returncode, log


def id_status(m, nid):
    """passed|failed|xfail|skipped|absent, or for a subtest id also 'sub-absent': its parent ran and passed but this
    subtest was not reported (a removed table row, if the file changed)."""
    parent, pk = split_sub(nid)
    if pk is not None:
        s = getattr(m, "subs", {}).get((parent, pk))
        if s:
            return s
        if m.get(parent.split("::")[0]) == "failed":
            return "failed"
        own = m.get(parent)
        if own is None:
            return "absent"
        return "sub-absent" if own == "passed" else "failed"
    hits = [s for k, s in m.items() if k == nid or k.startswith(nid + "[") or k.startswith(nid + "::")
            or k.startswith(nid + " SUB")]
    hits += [s for (p, _), s in getattr(m, "subs", {}).items() if p == nid or p.startswith(nid + "[")]
    if not hits:
        return "failed" if m.get(nid.split("::")[0]) == "failed" else "absent"
    for s in ("failed", "skipped", "xfail"):
        if s in hits:
            return s
    return "passed"


def exists_at(repo, sha, nid):
    path, _, rest = split_sub(nid)[0].partition("::")
    src = show(repo, sha, path)
    if not isinstance(src, str):
        return False
    if not rest:
        return True
    qual = rest.split("[", 1)[0]
    fns = functions(parse(src))
    return qual in fns or not fns


# ---- temp dirs

def rmtree_hard(p):
    """rm -rf that also clears read-only dirs (some installs leave 0555 or 0000 trees shutil.rmtree cannot empty)."""
    p = Path(p)

    def onexc(func, path, exc):
        # rmtree hands us the callable that failed: os.unlink/os.rmdir/os.remove take one path, but a directory
        # rmtree cannot open is reported with os.open, which needs a flags argument. Retrying it as func(path)
        # raised TypeError and aborted the whole cleanup (losing the verdict), so chmod the tree open first and
        # retry only the one-path removers; whatever is left is swept by the chmod -R + rm -rf fallback below.
        for d in (os.path.dirname(path), path):
            try:
                if os.path.isdir(d) and not os.path.islink(d):
                    os.chmod(d, 0o700)
            except OSError:
                pass
        if func in (os.unlink, os.rmdir, os.remove):
            try:
                func(path)
            except OSError:
                pass
    if sys.version_info >= (3, 12):
        shutil.rmtree(p, onexc=onexc)
    else:  # pragma: no cover
        shutil.rmtree(p, onerror=onexc)
    if p.exists() or p.is_symlink():
        # Two passes: the first chmod makes a 0000 directory traversable, the second reaches its children.
        for _ in range(2):
            subprocess.run(["chmod", "-R", "u+rwX", str(p)], capture_output=True)
        subprocess.run(["rm", "-rf", str(p)], capture_output=True)


def pid_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def paths_in_use():
    """cwd and command lines of running processes (a pytest child runs with its cwd in a side checkout)."""
    out = []
    for e in Path("/proc").iterdir() if Path("/proc").is_dir() else []:
        if not e.name.isdigit():
            continue
        try:
            out.append(os.readlink(e / "cwd"))
        except OSError:
            pass
        try:
            out.append((e / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace"))
        except OSError:
            pass
    return out


def clean_stale(root, keep=(), age=STALE_AGE, now=None):
    """Remove root/verify-card-* dirs older than `age` that no live verifier owns and no process uses."""
    import time
    now = now or time.time()
    removed = []
    cands = [d for d in Path(root).glob("verify-card-*") if d.is_dir() and not d.is_symlink()
             and str(d) not in {str(k) for k in keep}]
    if not cands:
        return removed
    busy = paths_in_use()
    for d in cands:
        try:
            newest = max([d.stat().st_mtime] + [c.lstat().st_mtime for c in d.iterdir()]
                         + [c.lstat().st_mtime for c in (d / "logs").glob("*")])
        except OSError:
            continue
        if now - newest < age:
            continue
        try:
            if pid_alive(int((d / ".owner-pid").read_text().strip())):
                continue
        except (OSError, ValueError):
            pass
        if any(str(d) == b or b.startswith(str(d) + "/") or f"{d}/" in b or b.endswith(str(d)) for b in busy):
            continue
        rmtree_hard(d)
        removed.append(str(d))
    return removed


def read_ids(path):
    ids = []
    for raw in Path(path).read_text().splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        fields = [x for x in s.split("\t") if "::" in x or x.endswith(".py")]
        ids.append((fields[-1] if fields else s).strip())
    return list(dict.fromkeys(ids))


def run_checks(a, bd, repo, base, head, ids, files, deleted_ids, cited, covering, f, details, notes, r, citations=()):
    repeat = a.repeat if a.kind == "flaky" else 1
    present_base = [i for i in ids if exists_at(repo, base, i)]
    for i in ids:
        if i not in present_base:
            f.add("NOT_RED_ON_BASE", "", i.split("::")[0], 0, i, "card id does not exist on base")
    cited_ids = set(cited)
    def is_cited(nid):
        return any(nid == c or nid.startswith(c + "[") or nid.startswith(c + "::") or nid.startswith(c + " SUB")
                   for c in cited_ids)
    keep = [i for i in ids if not is_cited(i)]
    present_head = [i for i in keep if exists_at(repo, head, i)]
    for i in keep:
        if i not in present_head:
            f.add("STILL_RED", "", i.split("::")[0], 0, i, "card id is absent on head and not a cited deletion")
    head_ids = list(dict.fromkeys(present_head + [c for c in covering if exists_at(repo, head, c)]))
    for c in covering:
        if not exists_at(repo, head, c):
            f.add("DELETION_UNCITED", "", c.split("::")[0], 0, c, "the covering test named in a citation is not on head")
    # A subtest id runs as its parent node; its outcome is read from the SUBFAILED/SUBPASSED lines.
    run_ids = lambda xs: list(dict.fromkeys(split_sub(x)[0] for x in xs))  # noqa: E731

    base_trials, head_trials = [], []
    if present_base:
        for k in range(repeat):
            base_trials.append(r.run("base", base, run_ids(present_base), f"ids{k}"))
    if head_ids:
        for k in range(repeat):
            head_trials.append(r.run("head", head, run_ids(head_ids), f"ids{k}"))

    ci_touched = any(is_ci_path(p) for _, p in files)
    changed = {p for _, p in files}
    per_id, moved = {}, []
    for i in ids:
        bs = [id_status(t, i) for t in base_trials] if i in present_base else []
        hs = [id_status(t, i) for t in head_trials] if i in head_ids else []
        bmsg, bsig = base_trials[0].failure(i) if bs and bs[0] == "failed" else (None, None)
        hmsg, hsig = head_trials[0].failure(i) if hs and hs[0] == "failed" else (None, None)
        row = {"base": bs, "head": hs, "cited_deletion": is_cited(i)}
        path = i.split("::")[0]
        if hs and hs[0] == "sub-absent":  # the parent ran green on head without this subtest
            if path not in changed:
                f.add("STILL_RED", "", path, 0, i, "subtest not reported on head and its file did not change")
            else:
                parent = split_sub(i)[0]
                crow = next((c for c in citations if c["id"] == i), None) or \
                    citation_for(citations, path, parent.partition("::")[2])
                ok, cov, why = citation_ok(crow) if crow else (False, [], "no citation row for the removed subtest")
                if ok:
                    row["cited_deletion"] = True
                    details.setdefault("cited_subtest_deletions", []).append(i)
                    for c in cov:
                        if c not in covering:
                            f.add("DELETION_UNCITED", "", c.split("::")[0], 0, c,
                                  "a covering id named for a removed subtest is not among the runs")
                else:
                    f.add("DELETION_UNCITED", "", path, 0, i, f"subtest removed on head: {why}")
        if i in present_base:
            red = sum(s == "failed" for s in bs)
            absent = all(s in ("absent", "sub-absent") for s in bs)
            if absent:
                f.add("NOT_RED_ON_BASE", "", path, 0, i,
                      "not collected on base (a default-off lane? pass --pytest-arg -m ...)" if "absent" in bs
                      else "subtest not reported on base")
            elif red == 0:
                if a.kind in ("env", "flaky"):
                    f.add("ENV_NEEDS_HOSTED", "", path, 0, i,
                          f"passes on base here ({len(bs)} trial(s)); the container cannot reproduce it")
                else:
                    f.add("NOT_RED_ON_BASE", "", path, 0, i, f"passes on base: {bs}")
        # class: FIXED red->pass, MOVED red->red with another first failure, SAME, BROKEN pass->fail
        b0, h0 = (bs[0] if bs else None), (hs[0] if hs else None)
        if row["cited_deletion"]:
            cls = "DELETED"
        elif b0 != "failed":
            cls = "BROKEN" if b0 == "passed" and h0 not in ("passed", None) else "NOT_RED"
        elif h0 == "passed":
            cls = "FIXED"
        elif h0 == "failed" and bsig and hsig and bsig != hsig:
            cls = "MOVED"
        elif h0 is None or h0 in ("absent", "sub-absent"):
            cls = "ABSENT"
        else:
            cls = "SAME"
        row.update({"class": cls, "base_failure": bmsg, "head_failure": hmsg})
        per_id[i] = row
        if i in head_ids and h0 != "sub-absent":
            good = sum(s == "passed" for s in hs)
            if a.kind == "flaky":
                if good < len(hs):
                    f.add("FLAKY_NOT_20_OF_20", "", path, 0, i, f"head {good}/{len(hs)} passed")
            elif good < len(hs):
                if a.kind == "env" and ci_touched:
                    f.add("ENV_NEEDS_HOSTED", "", path, 0, i,
                          f"red here ({hs}); the fix is in CI config, so only a hosted run proves it")
                elif cls == "MOVED":
                    moved.append((i, hmsg))
                    f.add("PROGRESS", "", path, 0, i, f"moved: {bmsg} -> {hmsg}")
                else:
                    why = "xfail on head" if "xfail" in hs else f"head: {hs}"
                    f.add("STILL_RED", "", path, 0, i, f"{why}; first failure unchanged: {hmsg}"
                          if cls == "SAME" and hmsg else why)
    for c in covering:
        if c in head_ids:
            hs = [id_status(t, c) for t in head_trials]
            if any(s != "passed" for s in hs):
                f.add("DELETION_UNCITED", "", c.split("::")[0], 0, c, f"covering test does not pass on head: {hs}")
    details["ids"] = per_id
    details["classes"] = {k: sum(v["class"] == k for v in per_id.values())
                          for k in ("FIXED", "MOVED", "SAME", "BROKEN", "DELETED", "ABSENT", "NOT_RED")
                          if any(v["class"] == k for v in per_id.values())}
    details["moved"] = moved
    if a.kind == "flaky" and base_trials:
        details["flaky_base_rate"] = {i: f"{sum(s == 'failed' for s in v['base'])}/{len(v['base'])} failed"
                                      for i, v in per_id.items() if v["base"]}

    # (d) importer set: no new failure
    imp = importer_set(repo, head, base, files, a.import_depth)
    details["importer_files"] = imp
    if a.max_importers and len(imp) > a.max_importers:
        f.add("ENV_NEEDS_HOSTED", "", "", 0, "",
              f"{len(imp)} test files import the changed code (cap {a.max_importers}); prove in the hosted batch")
    elif imp:
        on_base = [p for p in imp if isinstance(show(repo, base, p), str)]
        on_head = [p for p in imp if isinstance(show(repo, head, p), str)]
        bmap = r.run("base", base, on_base, "importers") if on_base else {}
        hmap = r.run("head", head, on_head, "importers") if on_head else {}
        norm = lambda m: {k: ("failed" if v in ("failed", "xfail") else "passed") for k, v in m.items()}  # noqa: E731
        buckets = bd.sort_results({"base": norm(bmap)}, norm(hmap)) if hmap or bmap else {}
        if not hmap and bmap:
            buckets = {"regression": [], "no-baseline": [], "missing": sorted(k for k, v in bmap.items() if v == "passed")}
        new = [("regression", n) for n in buckets.get("regression", [])]
        new += [("new-test-failing", n) for n in buckets.get("no-baseline", [])]
        new += [("missing", n) for n in buckets.get("missing", []) if not is_cited(n)]
        for why, n in new:
            if n in ids and why != "missing":
                continue
            f.add("NEW_FAILURE", "", n.split("::")[0], 0, n, why)
        details["importer_buckets"] = {k: len(v) for k, v in buckets.items()}
    details["logs"] = r.logs


# ------------------------------------------------------------------ verdict

def verdict(f: Findings, attempt, extra_notes, details):
    codes = f.codes()
    top = None
    for c in CODES:
        hit = [x for x in codes if x == c or x.startswith(c + ":")]
        if hit:
            top = hit[0]
            break
    if top is None:
        return {"verdict": "PASS", "code": "PASS", "hint": "accept",
                "details": {**details, "findings": [], "notes": extra_notes}}
    base_code = top.split(":")[0]
    hint = HINTS[base_code]
    if base_code in PASS_CODES:  # every id FIXED or MOVED, and no other finding of any kind
        return {"verdict": "PASS", "code": top, "hint": hint,
                "details": {**details, "findings": f.items, "notes": extra_notes}}
    if base_code == "OUT_OF_SCOPE" and any(i["why"].startswith("kind") for i in f.items if i["code"] == "OUT_OF_SCOPE"):
        hint = "escalate"
    if base_code in RETRYABLE and attempt >= 2:
        hint = "escalate"
    return {"verdict": "FAIL", "code": top, "hint": hint,
            "details": {**details, "findings": f.items, "notes": extra_notes}}


def keep_logs(runner, out):
    """Copy the run's pytest logs to <dir of --out>/logs/ (old *.log there are replaced); their new paths."""
    if runner is None or not out or not runner.logs:
        return []
    dest = Path(out).resolve().parent / "logs"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*.log"):
        old.unlink()
    kept = []
    for log in runner.logs:
        if Path(log).is_file():
            shutil.copy2(log, dest / Path(log).name)
            kept.append(str(dest / Path(log).name))
    return kept


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=DEFAULT_REPO, help=f"astrid-agent clone or worktree (default {DEFAULT_REPO})")
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--ids", required=True, help="the card's failing ids, one per line ('job<TAB>id' rows allowed)")
    ap.add_argument("--kind", required=True, choices=KINDS)
    ap.add_argument("--job", choices=("ci", "lanes"), default="ci", help="which workflow the ids fail in; lanes "
                    f"adds -m '{LANES_MARKER}' (Lanes ids are deselected without it). One job per ids file: verify a "
                    "card with ids in both jobs once per job")
    ap.add_argument("--scope", action="append", default=[], help="allowed path glob (fnmatch; * crosses /)")
    ap.add_argument("--scope-file", help="allowed path globs, one per line")
    ap.add_argument("--citations", help="TSV: <id or file>\\t<retired|redundant>\\t<citation or covering id>")
    ap.add_argument("--repeat", type=int, default=20, help="paired trials per side for kind flaky (default 20)")
    ap.add_argument("--attempt", type=int, default=1, help="worker attempt number; >=2 turns retry hints into escalate")
    ap.add_argument("--ceiling", action="append", default=None, help=f"ceiling path(s) (default {DEFAULT_CEILING[0]})")
    ap.add_argument("--pytest-cmd", default=DEFAULT_PYTEST, help="run in each side's checkout; {python} = this python")
    ap.add_argument("--setup-cmd", default=None, help=f"run once per side checkout (default with the default "
                    f"pytest-cmd: {DEFAULT_SETUP}; '' for none)")
    ap.add_argument("--pytest-arg", action="append", default=[], help="extra pytest arg, e.g. -m integration")
    ap.add_argument("--baseline-diff", default=DEFAULT_BD)
    ap.add_argument("--import-depth", type=int, default=2)
    ap.add_argument("--max-importers", type=int, default=400, help="0 = no cap")
    ap.add_argument("--run-timeout", type=int, default=3600)
    ap.add_argument("--run-on-static-fail", action="store_true", help="still run tests when the static scan fails")
    ap.add_argument("--workdir")
    ap.add_argument("--keep", action="store_true", help="keep the side checkouts and their envs")
    ap.add_argument("--tmp-root", default=tempfile.gettempdir(), help="where verify-card-* workdirs live; stale "
                    f"ones (>{STALE_AGE // 60} min old, not in use) are removed at start")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.setup_cmd is None:
        a.setup_cmd = DEFAULT_SETUP if a.pytest_cmd == DEFAULT_PYTEST else ""
    if a.job == "lanes" and "-m" not in a.pytest_arg:
        a.pytest_arg = ["-m", LANES_MARKER, *a.pytest_arg]
    ceilings = tuple(a.ceiling or DEFAULT_CEILING)
    f, notes, details = Findings(), [], {"kind": a.kind, "attempt": a.attempt, "job": a.job}
    own_wd = not a.workdir
    try:
        stale = clean_stale(a.tmp_root)
        if stale:
            notes.append(f"removed {len(stale)} stale verify-card workdir(s)")
    except OSError as e:
        notes.append(f"stale workdir cleanup failed: {e}")
    workdir = Path(a.workdir or tempfile.mkdtemp(prefix="verify-card-", dir=a.tmp_root))
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / ".owner-pid").write_text(str(os.getpid()))
    runner = None
    try:
        repo = Path(a.repo).resolve()
        base = git(repo, "rev-parse", "--verify", a.base + "^{commit}").strip()
        head = git(repo, "rev-parse", "--verify", a.head + "^{commit}").strip()
        details.update(base=base, head=head)
        ids = read_ids(a.ids)
        if not ids:
            raise VerifierError("the ids file is empty")
        scope = list(a.scope)
        if a.scope_file:
            scope += [s.strip() for s in Path(a.scope_file).read_text().splitlines()
                      if s.strip() and not s.strip().startswith("#")]
        if not scope:
            raise VerifierError("no scope given (--scope / --scope-file)")
        if a.repeat < 1:
            raise VerifierError("--repeat must be >= 1")
        if a.kind == "flaky" and a.repeat < 20:
            notes.append(f"flaky repeat {a.repeat} < 20: this run cannot meet rule 3's 20/20 proof")
        citations = load_citations(a.citations, notes)
        files = changed_files(repo, base, head)
        details["changed_files"] = [f"{s}\t{p}" for s, p in files]
        if not files:
            f.add("STILL_RED", "", "", 0, "", "head has no change from base")
        deleted, covering, cited = static_scan(repo, base, head, files, a.kind, scope, ceilings, citations, ids, f,
                                               notes)
        details.update(deleted_tests=deleted, cited_deletions=cited, covering_tests=covering)
        static_bad = bool(f.items)
        if static_bad and not a.run_on_static_fail:
            notes.append("static scan failed: tests not run (use --run-on-static-fail to run anyway)")
        else:
            bd = load_bd(a.baseline_diff)
            runner = Runner(a, bd, workdir)
            run_checks(a, bd, repo, base, head, ids, files, deleted, cited, covering, f, details, notes, runner,
                       citations)
        if a.kind == "flaky" and a.repeat < 20 and not f.items:
            notes.append("PASS at fewer than 20 trials is not rule-3 proof; rerun with --repeat 20 or hosted")
        if a.keep or not own_wd:
            details["workdir"] = str(workdir)
        out = verdict(f, a.attempt, notes, details)
    except (VerifierError, OSError, subprocess.SubprocessError) as e:
        out = {"verdict": "FAIL", "code": "ERROR", "hint": "escalate",
               "details": {**details, "error": str(e), "findings": f.items, "notes": notes}}
    finally:
        kept = keep_logs(runner, a.out)
        if not a.keep:
            if runner is not None:
                runner.cleanup()
            if own_wd:
                rmtree_hard(workdir)
    if kept:
        out["details"]["logs"] = kept
    text = json.dumps(out, indent=2, sort_keys=False)
    if a.out:
        Path(a.out).write_text(text + "\n")
        moved = out["details"].get("moved") or []
        (Path(a.out).parent / "moved.tsv").write_text("".join(f"{i}\t{m}\n" for i, m in moved))
    print(text)
    return 0 if out["verdict"] == "PASS" else (2 if out["code"] == "ERROR" else 1)


if __name__ == "__main__":
    sys.exit(main())
