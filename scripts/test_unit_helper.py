#!/usr/bin/env python3
"""Tests for scripts/unit_helper.py (no network: muse and codex are local fakes)."""
from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ember_runner  # noqa: E402
import glm_runner  # noqa: E402
import unit_helper  # noqa: E402
import otto  # noqa: E402  (imported via ember_runner -> workspace; the pinned package)

# The helper runs in a subprocess with a private HOME (see `setUp`). CI installs
# Otto into the real user site (`~/.local/...`), which a private HOME hides, so the
# subprocess must import it identically: pin the resolved package root and any
# inherited PYTHONPATH rather than relying on HOME-derived site discovery.
OTTO_PYTHONPATH = os.pathsep.join(
    [str(Path(otto.__file__).resolve().parents[1])]
    + ([os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else []))

HELPER = SCRIPTS_DIR / "unit_helper.py"
META_KEY = "fake-meta-key-7f3a"
MODAL_KEY = "fake-modal-token-9b1c"

# A fake `muse` or `codex`: it records its call (never a key value), makes the task's edits from
# `work.py` in its workspace, answers, and exits with the code in `exit` (0 unless set).
FAKE = '''#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
TOOL, LOG, STATE = {tool!r}, Path({log!r}), Path({state!r})
argv, stdin = sys.argv[1:], sys.stdin.read()
ws = Path.cwd()


def read(name):
    path = ws / name
    return path.read_text() if path.is_file() else None


entry = dict(tool=TOOL, argv=argv, cwd=str(ws), home=os.environ.get("HOME"),
             codex_home=os.environ.get("CODEX_HOME"), env=sorted(os.environ),
             token_set=bool(os.environ.get("MODAL_PROXY_TOKEN")),
             stdin_sha256=hashlib.sha256(stdin.encode()).hexdigest(), prompt=stdin if TOOL == "codex" else "",
             git_is_file=(ws / ".git").is_file(),
             head=subprocess.run(["git", "rev-parse", "HEAD"], cwd=ws, capture_output=True,
                                 text=True).stdout.strip(),
             tracked=read("tracked.txt"), local=read("local.txt"))
config = Path(entry["codex_home"]) / "config.toml" if entry["codex_home"] else None
if config is not None and config.is_file():
    entry["config"] = config.read_text()
    entry["config_mode"] = oct(config.stat().st_mode & 0o777)
with LOG.open("a") as out:
    out.write(json.dumps(entry) + "\\n")
if (STATE / "work.py").is_file():
    subprocess.run([sys.executable, str(STATE / "work.py")], cwd=ws, check=True)
if (STATE / "hang").exists():
    time.sleep(120)
reply = (STATE / "reply").read_text() if (STATE / "reply").is_file() else "helper done\\n"
if TOOL == "muse":
    if (STATE / "fail").exists():
        print(json.dumps({{"payload_type": "run.terminal.failed", "payload": {{"reason": "provider_error"}}}}))
    else:
        print(json.dumps({{"payload_type": "run.usage", "payload": {{"completed_calls": 3}}}}))
        print(json.dumps({{"payload_type": "run.output.delta", "payload": {{"text": "partial answer"}}}}))
        print(json.dumps({{"payload_type": "run.terminal.completed", "payload": {{"text": reply}}}}))
    with LOG.open("a") as out:
        out.write(json.dumps({{"prompt_file": Path(argv[argv.index("--prompt-file") + 1]).read_text()}}) + "\\n")
else:
    Path(argv[argv.index("--output-last-message") + 1]).write_text(reply)
    print(json.dumps({{"type": "turn.completed"}}))
sys.exit(int((STATE / "exit").read_text()) if (STATE / "exit").is_file() else 0)
'''

# The task's edits, made in the scratch worktree: one tracked file, one new file, one file in a folder.
WORK = """from pathlib import Path
Path("tracked.txt").write_text(Path("tracked.txt").read_text() + "worker line\\n")
Path("made.py").write_text("x = 1\\n")
Path("sub/keep.txt").write_text("keep\\nworker\\n")
Path("scratch.pyc").write_text("ignored by .gitignore\\n")
"""


class UnitHelperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="unit-helper-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # The caller's worktree: one commit, then an edited tracked file and an untracked file.
        self.caller = self.tmp / "caller"
        self.caller.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "Test")
        (self.caller / "sub").mkdir()
        (self.caller / "tracked.txt").write_text("base\n")
        (self.caller / "sub" / "keep.txt").write_text("keep\n")
        (self.caller / ".gitignore").write_text("*.pyc\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")
        (self.caller / "tracked.txt").write_text("base\nlocal edit\n")
        (self.caller / "local.txt").write_text("local only\n")
        self.head = self.git("rev-parse", "HEAD").strip()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.state = self.tmp / "state"
        self.state.mkdir()
        (self.state / "work.py").write_text(WORK)
        self.log = self.tmp / "calls.log"
        for tool in ("muse", "codex"):
            self.fake(tool)
        self.prompt = self.tmp / "prompt.md"
        self.prompt.write_text("Add one function.\n")
        self.out = self.tmp / "out"
        self.out.mkdir()
        self.output = self.out / "result.md"
        home = self.tmp / "home"
        home.mkdir()
        self.env = {key: value for key, value in os.environ.items()
                    if key not in {"CODEX_HOME", "MUSE_HOME", "PI_CODING_AGENT_DIR", "GIT_DIR", "GIT_INDEX_FILE"}}
        self.env.update(PATH=f"{self.bin}:{os.environ['PATH']}", HOME=str(home),
                        META_API_KEY=META_KEY, MODAL_PROXY_TOKEN=MODAL_KEY,
                        PYTHONPATH=OTTO_PYTHONPATH)

    def fake(self, tool):
        path = self.bin / tool
        path.write_text(FAKE.format(tool=tool, log=str(self.log), state=str(self.state)))
        path.chmod(0o755)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", str(cwd or self.caller), *args], check=True, text=True,
                              capture_output=True).stdout

    def helper(self, *args, env=None):
        return subprocess.run([sys.executable, str(HELPER), "run", *args], env=env or self.env, text=True,
                              capture_output=True, timeout=180)

    def default(self, route, *args):
        return self.helper("--route", route, "--worktree", str(self.caller), "--prompt-file", str(self.prompt),
                           "--output", str(self.output), *args)

    def entries(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def calls(self, tool=None):
        return [entry for entry in self.entries() if "argv" in entry and (tool is None or entry["tool"] == tool)]

    def files(self):
        """The bytes of every regular file under the test directory."""
        return [path.read_bytes() for path in sorted(self.tmp.rglob("*"))
                if path.is_file() and not path.is_symlink()]

    def assert_no_key(self, *keys, text=""):
        seen = b"\0".join(self.files()) + text.encode()
        for key in keys:
            self.assertNotIn(key.encode(), seen)

    def snapshot(self):
        """Every path of the caller worktree, `.git` included: its type, mode and content."""
        items = {}
        for path in sorted(self.caller.rglob("*")):
            mode = oct(path.lstat().st_mode)
            if path.is_symlink():
                items[str(path.relative_to(self.caller))] = ("link", mode, os.readlink(path))
            elif path.is_dir():
                items[str(path.relative_to(self.caller))] = ("dir", mode)
            else:
                items[str(path.relative_to(self.caller))] = ("file", mode, hashlib.sha256(path.read_bytes()).hexdigest())
        return items

    def assert_scratch_removed(self):
        listed = [line.splitlines()[0] for line in self.git("worktree", "list", "--porcelain").split("\n\n") if line]
        self.assertEqual(listed, [f"worktree {self.caller.resolve()}"])

    def test_route_n_runs_muse_in_a_scratch_worktree_with_its_key_on_stdin_only(self):
        proc = self.default("N")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""), proc.stdout)
        [call] = self.calls("muse")
        workspace = Path(call["argv"][call["argv"].index("--workspace") + 1])
        self.assertEqual(call["argv"], [
            "exec", "--provider", "meta", "--model", "muse-ember-1.1", "--contributor-mode", "off",
            "--prompt-file", str(self.prompt), "--max-model-steps", str(ember_runner.DEFAULT_MAX_STEPS),
            "--workspace", str(workspace), "--json", "--yolo", "--api-key-stdin"])
        # A detached worktree that carried the caller's uncommitted changes, removed afterwards.
        self.assertNotEqual(workspace, self.caller)
        self.assertTrue(call["git_is_file"])
        self.assertEqual(call["head"], self.head)
        self.assertEqual((call["tracked"], call["local"]), ("base\nlocal edit\n", "local only\n"))
        self.assertFalse(workspace.exists())
        self.assert_scratch_removed()
        # The key reached Muse by stdin only: never in argv or its environment.
        self.assertEqual(call["stdin_sha256"], hashlib.sha256((META_KEY + "\n").encode()).hexdigest())
        self.assertNotIn(META_KEY, " ".join(call["argv"]))
        self.assertNotIn("META_API_KEY", call["env"])
        self.assertEqual([entry["prompt_file"] for entry in self.entries() if "prompt_file" in entry],
                         ["Add one function.\n"])
        # The diff holds the worker's changes only, on the caller's changes, with the final message.
        text = self.output.read_text()
        for line in ("+worker line", "diff --git a/made.py b/made.py", "diff --git a/sub/keep.txt b/sub/keep.txt",
                     "+worker", "helper done", "route N", "muse-ember-1.1", self.head):
            self.assertIn(line, text)
        for line in ("+local edit", "local only", "diff --git a/local.txt", "scratch.pyc", "partial answer", META_KEY):
            self.assertNotIn(line, text)
        self.assert_no_key(META_KEY, text=proc.stdout + proc.stderr)

    def test_route_x_runs_codex_on_glm_with_a_private_home_and_its_key_by_name(self):
        proc = self.default("X")
        self.assertEqual((proc.returncode, proc.stderr), (0, ""), proc.stdout)
        [call] = self.calls("codex")
        argv = call["argv"]
        self.assertEqual(argv[0], "exec")
        self.assertIn("--json", argv)
        self.assertEqual(argv[argv.index("--model") + 1], "zai-org/GLM-5.4")
        self.assertEqual(argv[argv.index("--sandbox") + 1], "workspace-write")
        self.assertIn('model_reasoning_effort="high"', argv)
        self.assertEqual(argv[-1], "-")
        self.assertEqual(call["prompt"], "Add one function.\n")
        policy = next(c for c in argv if c.startswith("shell_environment_policy.include_only="))
        for name in ember_runner.CODEX_COMMAND_ENV:
            self.assertIn(f'"{name}"', policy)
        self.assertNotIn("MODAL_PROXY_TOKEN", policy)
        self.assertIn("shell_environment_policy.ignore_default_excludes=true", argv)
        response = Path(argv[argv.index("--output-last-message") + 1])
        self.assertFalse(response.is_relative_to(Path(call["cwd"])))
        self.assertNotEqual(Path(call["cwd"]), self.caller)
        self.assertFalse(Path(call["cwd"]).exists())
        self.assert_scratch_removed()
        # The private CODEX_HOME held a copy of the GLM binding; the key went by its name only.
        home, codex_home = Path(call["home"]), Path(call["codex_home"])
        self.assertTrue(codex_home.is_relative_to(home))
        self.assertFalse(home.exists())
        self.assertEqual(call["config_mode"], "0o600")
        catalog = glm_runner.CATALOG["modal"]
        self.assertEqual([line for line in call["config"].splitlines() if line.startswith(("base_url", "env_key"))],
                         [f'base_url = "{catalog["baseUrl"]}"', 'env_key = "MODAL_PROXY_TOKEN"'])
        self.assertTrue(call["token_set"])
        self.assertIn("MODAL_PROXY_TOKEN", call["env"])
        self.assertNotIn(MODAL_KEY, " ".join(argv) + call["config"])
        text = self.output.read_text()
        for line in ("+worker line", "diff --git a/made.py b/made.py", "helper done", "route X", "zai-org/GLM-5.4"):
            self.assertIn(line, text)
        self.assertNotIn("+local edit", text)
        self.assert_no_key(MODAL_KEY, text=proc.stdout + proc.stderr)

    def test_diff_is_limited_to_paths(self):
        proc = self.default("N", "--paths", "tracked.txt,sub/")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = self.output.read_text()
        for line in ("diff --git a/tracked.txt b/tracked.txt", "diff --git a/sub/keep.txt b/sub/keep.txt"):
            self.assertIn(line, text)
        self.assertNotIn("made.py", text)
        self.default("X", "--paths", "made.py")
        self.assertIn("diff --git a/made.py b/made.py", self.output.read_text())
        for line in ("tracked.txt", "keep.txt"):
            self.assertNotIn(line, self.output.read_text())

    def test_caller_worktree_is_byte_identical_after_the_run(self):
        before = self.snapshot()
        for route in ("N", "X"):
            with self.subTest(route=route):
                self.assertEqual(self.default(route).returncode, 0)
                self.assertEqual(self.snapshot(), before)

    def test_timeout_gives_exit_3_and_no_output(self):
        (self.state / "hang").touch()
        # The allowed range is widened so the test does not wait ten minutes; the CLI still checks it.
        with mock.patch.object(unit_helper, "TIMEOUT_MINUTES", (0, 120)), \
                mock.patch.dict(os.environ, self.env, clear=True), \
                mock.patch("sys.stdout", new=io.StringIO()), mock.patch("sys.stderr", new=io.StringIO()):
            code = unit_helper.main(["run", "--route", "N", "--worktree", str(self.caller), "--prompt-file",
                                     str(self.prompt), "--output", str(self.output), "--timeout-minutes", "0"])
        self.assertEqual(self.calls("muse"), [])  # stopped before it could record its call
        self.assertFalse(self.output.exists())
        self.assert_scratch_removed()

    def test_bad_route_or_path_is_refused_and_nothing_runs(self):
        missing = self.tmp / "missing"
        base = ["--worktree", str(self.caller), "--prompt-file", str(self.prompt), "--output", str(self.output)]
        for args in (["--route", "Q", *base],
                     ["--route", "N", *base, "--paths", "../outside"],
                     ["--route", "N", *base, "--paths", "/etc/passwd"],
                     ["--route", "N", *base, "--paths", "a,,b"],
                     ["--route", "N", *base, "--paths", ".git/config"],
                     ["--route", "N", *base, "--paths", ""],
                     ["--route", "N", "--worktree", str(missing), *base[1:]],
                     ["--route", "N", "--worktree", str(self.caller / "sub"), *base[1:]],
                     ["--route", "N", *base[:2], str(missing / "prompt.md"), *base[3:]],
                     ["--route", "N", *base[:3], str(self.caller / "result.md")],
                     ["--route", "N", *base[:3], str(missing / "result.md")],
                     ["--route", "N", *base, "--timeout-minutes", "9"],
                     ["--route", "N", *base, "--timeout-minutes", "121"],
                     ["--route", "N", *base, "--timeout-minutes", "ten"]):
            with self.subTest(args=args):
                proc = self.helper(*args)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertNotEqual(proc.stderr.strip(), "")
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.output.exists())
        self.assert_scratch_removed()

    def test_missing_key_or_worker_command_is_refused_before_anything_runs(self):
        for route, key in (("N", "META_API_KEY"), ("X", "MODAL_PROXY_TOKEN")):
            with self.subTest(route=route):
                env = dict(self.env)
                env.pop(key)
                proc = subprocess.run([sys.executable, str(HELPER), "run", "--route", route, "--worktree",
                                       str(self.caller), "--prompt-file", str(self.prompt), "--output",
                                       str(self.output)], env=env, text=True, capture_output=True, timeout=60)
                self.assertEqual(proc.returncode, 2)
                self.assertIn(key, proc.stderr)
        # A PATH holding git and python3 only: no worker command is anywhere on it.
        clean = dict(self.env, PATH=":".join(sorted({str(Path(shutil.which(name)).parent)
                                                     for name in ("git", "python3")})))
        for route, tool in (("N", "muse"), ("X", "codex")):
            with self.subTest(route=route, missing=tool):
                proc = self.helper("--route", route, "--worktree", str(self.caller), "--prompt-file",
                                   str(self.prompt), "--output", str(self.output), env=clean)
                self.assertEqual(proc.returncode, 2)
                self.assertIn(tool, proc.stderr)
        self.assertEqual(self.calls(), [])
        self.assert_scratch_removed()

    def test_failed_worker_gives_exit_3_and_no_output(self):
        (self.state / "fail").touch()
        proc = self.default("N")
        self.assertEqual((proc.returncode, self.output.exists()), (3, False))
        self.assertIn("muse", proc.stderr)
        (self.state / "fail").unlink()
        (self.state / "exit").write_text("1")
        proc = self.default("X")
        self.assertEqual((proc.returncode, self.output.exists()), (3, False))
        self.assertIn("codex", proc.stderr)
        self.assert_scratch_removed()

    def test_caller_without_a_commit_is_refused(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        self.git("init", "-q", cwd=empty)
        proc = self.helper("--route", "N", "--worktree", str(empty), "--prompt-file", str(self.prompt),
                           "--output", str(self.output))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
