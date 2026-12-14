#!/usr/bin/env python3
"""Tests for scripts/unit_helper.py, with fake muse and codex on PATH."""
from __future__ import annotations

import json
import os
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
import unit_helper  # noqa: E402

META_KEY = "meta-secret-value"
GLM_KEY = "glm-secret-value"
KEY_ENV = "UNIT_HELPER_TEST_KEY"

FAKE_MUSE = f'''#!{sys.executable}
import json, os, sys
args = sys.argv[1:]
workspace = args[args.index("--workspace") + 1]
prompt_file = args[args.index("--prompt-file") + 1]
with open(os.environ["FAKE_RECORD"], "w") as record:
    json.dump({{"argv": args, "stdin": sys.stdin.read() if "--api-key-stdin" in args else "",
               "prompt": open(prompt_file).read(), "cwd": os.getcwd(), "env_names": sorted(os.environ)}}, record)
edits = json.loads(os.environ["FAKE_EDITS"])
for name, text in edits.items():
    target = os.path.join(workspace, name)
    os.makedirs(os.path.dirname(target) or workspace, exist_ok=True)
    with open(target, "a") as handle:
        handle.write(text)
print(json.dumps({{"payload_type": "runtime.session",
                  "payload": {{"kind": "event", "event": {{"kind": "assistant_message_committed",
                                                         "text": "Added the helper text."}}}}}}))
print(json.dumps({{"type": "step_start", "step": 1}}))
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
'''

FAKE_CODEX = f'''#!{sys.executable}
import json, os, sys
args = sys.argv[1:]
prompt = sys.stdin.read()
response = args[args.index("--output-last-message") + 1]
with open(response, "w") as handle:
    handle.write("Added the GLM text.\\n")
with open(os.environ["FAKE_RECORD"], "w") as record:
    json.dump({{"argv": args, "prompt": prompt, "cwd": os.getcwd(),
               "codex_home": os.environ.get("CODEX_HOME"), "env_names": sorted(os.environ),
               "home": os.environ.get("HOME")}}, record)
edits = json.loads(os.environ["FAKE_EDITS"])
for name, text in edits.items():
    with open(os.path.join(os.getcwd(), name), "a") as handle:
        handle.write(text)
'''


class UnitHelperTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.cache = self.tmp / "cache"
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.record = self.tmp / "record.json"
        self._fake("muse", FAKE_MUSE)
        self._fake("codex", FAKE_CODEX)
        self.caller = self._repo()
        self.prompt = self.tmp / "prompt.txt"
        self.prompt.write_text("Add the helper.\n", encoding="utf-8")
        self.output = self.tmp / "out" / "result.md"
        self.output.parent.mkdir()
        real_worker_env = ember_runner._worker_env

        def worker_env(provider, cache_dir, **kwargs):
            # The worker environment is minimal; the fakes need their own control variables.
            env = real_worker_env(provider, cache_dir, **kwargs)
            env.update({key: value for key, value in os.environ.items() if key.startswith("FAKE_")})
            return env

        patchers = [
            mock.patch.dict(os.environ, {"PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
                                         "META_API_KEY": META_KEY, KEY_ENV: GLM_KEY,
                                         "FAKE_RECORD": str(self.record)}),
            mock.patch.object(unit_helper, "CACHE_DIR", self.cache),
            mock.patch.object(unit_helper.ember_runner, "_worker_env", side_effect=worker_env),
        ]
        for patcher in patchers:
            patcher.start()
            self.addCleanup(patcher.stop)

    def _fake(self, name, body):
        path = self.bin / name
        path.write_text(body, encoding="utf-8")
        path.chmod(0o755)

    def _edits(self, **edits):
        os.environ["FAKE_EDITS"] = json.dumps(edits)

    def _repo(self) -> Path:
        repo = self.tmp / "caller"
        repo.mkdir()
        git = ["git", "-C", str(repo), "-c", "user.email=t@example.com", "-c", "user.name=T"]
        subprocess.run([*git, "init", "-q"], check=True)
        (repo / "scripts").mkdir()
        (repo / "scripts" / "a.py").write_text("a = 1\n", encoding="utf-8")
        (repo / "scripts" / "dirty.py").write_text("dirty = 0\n", encoding="utf-8")
        (repo / "other.py").write_text("other = 0\n", encoding="utf-8")
        subprocess.run([*git, "add", "."], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
        # Uncommitted changes the scratch must carry.
        (repo / "scripts" / "dirty.py").write_text("dirty = 1\n", encoding="utf-8")
        (repo / "notes").mkdir()
        (repo / "notes" / "new.txt").write_text("untracked note\n", encoding="utf-8")
        return repo

    def _snapshot(self) -> dict:
        state = {}
        for path in sorted(self.caller.rglob("*")):
            if ".git" in path.relative_to(self.caller).parts:
                continue
            state[str(path.relative_to(self.caller))] = (
                os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None)
        index = self.caller / ".git" / "index"
        state[".git/index"] = index.read_bytes() if index.exists() else None
        state["HEAD"] = subprocess.run(["git", "-C", str(self.caller), "rev-parse", "HEAD"],
                                       check=True, capture_output=True, text=True).stdout
        return state

    def _worktrees(self) -> list[str]:
        return subprocess.run(["git", "-C", str(self.caller), "worktree", "list", "--porcelain"],
                               check=True, capture_output=True, text=True).stdout.split("worktree ")[1:]

    def _permit(self) -> Path:
        config = self.tmp / "codex-glm.toml"
        config.write_text(
            'model = "glm-5.4"\nmodel_provider = "modal-glm"\n\n[model_providers.modal-glm]\n'
            'name = "GLM on Modal"\nbase_url = "https://example.invalid/v1"\n'
            f'env_key = "{KEY_ENV}"\nwire_api = "responses"\n', encoding="utf-8")
        config.chmod(0o600)
        permit = self.tmp / "permit.json"
        permit.write_text(json.dumps({"routes": {"X": {
            "transport": "cli", "model": "glm-5.4", "effort": "high",
            "codex_config": str(config), "key_env": KEY_ENV}}}), encoding="utf-8")
        return permit

    def _run(self, *extra, route="N") -> int:
        argv = ["run", "--route", route, "--worktree", str(self.caller),
                "--prompt-file", str(self.prompt), "--output", str(self.output), *extra]
        try:
            return unit_helper.main(argv)
        except SystemExit as exc:
            return int(exc.code or 0)

    def test_n_runs_muse_with_the_key_by_stdin_and_returns_the_diff(self):
        self._edits(**{"scripts/a.py": "helper = True\n"})
        before = self._snapshot()
        self.assertEqual(self._run("--paths", "scripts/a.py"), 0)
        seen = json.loads(self.record.read_text())
        argv = seen["argv"]
        self.assertEqual(argv[:2], ["exec", "--provider"])
        self.assertIn("--api-key-stdin", argv)
        self.assertEqual(argv[argv.index("--model") + 1], "muse-ember-1.1")
        self.assertEqual(argv[argv.index("--workspace") + 1], seen["cwd"])
        self.assertNotEqual(seen["cwd"], str(self.caller))
        self.assertEqual(seen["stdin"], META_KEY + "\n")
        prompt = seen["prompt"]
        self.assertTrue(prompt.startswith("Add the helper.\n"))
        self.assertIn("never commit, push, post or retry", prompt)
        self.assertIn("Writable paths only: scripts/a.py", prompt)
        result = self.output.read_text(encoding="utf-8")
        self.assertIn("Added the helper text.", result)
        self.assertIn("+helper = True", result)
        self.assertNotIn("dirty = 1", result)
        self.assertEqual(self._snapshot(), before)
        self.assertEqual(len(self._worktrees()), 1)
        self.assertFalse(any("secret" in part for part in argv))

    def test_scratch_carries_uncommitted_changes_to_the_worker(self):
        self._edits(**{"scripts/seen.txt": "", "notes/copied.txt": ""})
        # The fake appends to those files; make it copy what it sees instead.
        (self.bin / "muse").write_text(FAKE_MUSE.replace(
            'with open(target, "a") as handle:\n        handle.write(text)',
            'with open(target, "w") as handle:\n'
            '        handle.write(open(os.path.join(workspace, "scripts/dirty.py")).read()'
            ' + open(os.path.join(workspace, "notes/new.txt")).read())'), encoding="utf-8")
        self.assertEqual(self._run("--paths", "scripts/seen.txt,notes/copied.txt"), 0)
        result = self.output.read_text(encoding="utf-8")
        self.assertIn("+dirty = 1", result)
        self.assertIn("+untracked note", result)
        self.assertNotIn("dirty = 0", result.split("helper diff")[1])

    def test_x_runs_codex_with_a_private_home_and_the_key_by_name(self):
        self._edits(**{"scripts/a.py": "glm = True\n"})
        before = self._snapshot()
        self.assertEqual(self._run("--permit", str(self._permit()), route="X"), 0)
        seen = json.loads(self.record.read_text())
        argv = seen["argv"]
        self.assertEqual(argv[:2], ["exec", "--json"])
        self.assertEqual(argv[argv.index("--model") + 1], "glm-5.4")
        self.assertIn('model_reasoning_effort="high"', argv)
        self.assertEqual(argv[argv.index("--sandbox") + 1], "workspace-write")
        self.assertNotIn(GLM_KEY, " ".join(argv))
        self.assertNotIn(KEY_ENV, " ".join(argv))
        include = next(arg for arg in argv if "shell_environment_policy.include_only" in arg)
        self.assertIn('"PATH"', include)
        self.assertIn('"HOME"', include)
        self.assertNotIn(KEY_ENV, include)
        self.assertIn("shell_environment_policy.ignore_default_excludes=true", argv)
        self.assertEqual(seen["codex_home"], str(Path(seen["home"]) / ".codex"))
        self.assertNotEqual(seen["codex_home"], os.environ.get("CODEX_HOME"))
        self.assertIn(KEY_ENV, seen["env_names"])
        config = Path(seen["codex_home"]) / "config.toml"
        self.assertFalse(config.exists())  # removed with the fresh HOME
        result = self.output.read_text(encoding="utf-8")
        self.assertIn("Added the GLM text.", result)
        self.assertIn("+glm = True", result)
        self.assertNotIn(GLM_KEY, result)
        self.assertEqual(self._snapshot(), before)
        self.assertEqual(len(self._worktrees()), 1)
        for path in self.tmp.rglob("*"):
            if path.is_file() and self.record not in path.parents and path != self.record:
                self.assertNotIn(GLM_KEY.encode(), path.read_bytes(), str(path))

    def test_diff_is_limited_to_paths(self):
        self._edits(**{"scripts/a.py": "kept = 1\n", "other.py": "dropped = 1\n"})
        self.assertEqual(self._run("--paths", "scripts/a.py"), 0)
        result = self.output.read_text(encoding="utf-8")
        self.assertIn("paths: scripts/a.py", result)
        self.assertIn("+kept = 1", result)
        self.assertNotIn("dropped", result)

    def test_timeout_gives_exit_3_and_leaves_the_caller_alone(self):
        before = self._snapshot()
        real_run = subprocess.run

        def fake_run(cmd, **kwargs):
            if cmd[0] == "muse":
                raise subprocess.TimeoutExpired(cmd, kwargs.get("timeout") or 1)
            return real_run(cmd, **kwargs)

        with mock.patch.object(ember_runner.subprocess, "run", side_effect=fake_run):
            self.assertEqual(self._run(), 3)
        self.assertFalse(self.output.exists())
        self.assertEqual(self._snapshot(), before)
        self.assertEqual(len(self._worktrees()), 1)

    def test_worker_failure_gives_exit_3(self):
        os.environ["FAKE_EXIT"] = "1"
        self.assertEqual(self._run(), 3)
        self.assertFalse(self.output.exists())
        self.assertEqual(len(self._worktrees()), 1)

    def test_bad_route_or_path_is_refused_before_anything_runs(self):
        before = self._snapshot()
        self.assertEqual(self._run(route="Y"), 2)
        self.assertEqual(self._run("--paths", "../outside.py"), 2)
        self.assertEqual(self._run("--paths", "/etc/passwd"), 2)
        self.assertEqual(self._run("--paths", ".git/config"), 2)
        self.assertEqual(self._run("--timeout-minutes", "5"), 2)
        self.assertEqual(self._run("--timeout-minutes", "121"), 2)
        self.assertEqual(self._run("--permit", str(self._permit())), 2)  # N takes no permit
        self.assertEqual(self._run(route="X"), 2)  # X needs the permit's binding
        self.assertEqual(unit_helper.main(["run", "--route", "N", "--worktree", str(self.tmp / "missing"),
                                          "--prompt-file", str(self.prompt), "--output", str(self.output)]), 2)
        self.assertFalse(self.record.exists())
        self.assertEqual(self._snapshot(), before)
        self.assertEqual(len(self._worktrees()), 1)

    def test_unusable_permit_is_refused(self):
        permit = self._permit()
        data = json.loads(permit.read_text())
        data["routes"]["X"]["key_env"] = "META_API_KEY"
        permit.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self._run("--permit", str(permit), route="X"), 2)
        self.assertFalse(self.record.exists())

    def test_read_only_git_metadata_falls_back_to_a_clone(self):
        self._edits(**{"scripts/a.py": "cloned = 1\n"})
        real_run = ember_runner._run

        def fake_run(cmd, **kwargs):
            if cmd[:4] == ["git", "-C", str(self.caller), "worktree"] and "add" in cmd:
                return subprocess.CompletedProcess(cmd, 128, stdout="", stderr="read-only file system")
            return real_run(cmd, **kwargs)

        with mock.patch.object(unit_helper.ember_runner, "_run", side_effect=fake_run):
            self.assertEqual(self._run(), 0)
        self.assertIn("+cloned = 1", self.output.read_text(encoding="utf-8"))
        self.assertEqual(len(self._worktrees()), 1)


if __name__ == "__main__":
    unittest.main()
