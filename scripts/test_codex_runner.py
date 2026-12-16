#!/usr/bin/env python3
"""Tests for the Codex keep-alive scripts in agent/shared/workstreams/codex-in-claude-cloud/
(no network: codex is a local fake)."""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "agent" / "shared" / "workstreams" / "codex-in-claude-cloud"
RUNNER = TOOLS / "codex-runner.sh"
DAEMON = TOOLS / "codex-hold-daemon.sh"
WATCH = TOOLS / "unit-watch.sh"
SID = "11111111-2222-3333-4444-555555555555"

# Records each call, prints a session id on a fresh start, optionally hangs once, then writes its
# last message to the -o file and exits with the code in $FAKE_DIR/exitcode (default 0).
FAKE_CODEX = f"""#!/usr/bin/env bash
echo "ARGS $*" >> "$FAKE_DIR/calls"
echo "ENV HOME=$HOME CODEX_HOME=${{CODEX_HOME:-}} KEY=${{MODAL_PROXY_TOKEN:+set}}" >> "$FAKE_DIR/calls"
out=""; prev=""
for a in "$@"; do [ "$prev" = -o ] && out=$a; prev=$a; done
[ "$2" = resume ] || echo "session id: {SID}" >&2
if [ -f "$FAKE_DIR/hang" ]; then rm -f "$FAKE_DIR/hang"; sleep 60; fi
[ -n "$out" ] && cat "$FAKE_DIR/reply" > "$out"
exit "$(cat "$FAKE_DIR/exitcode" 2>/dev/null || echo 0)"
"""


@unittest.skipUnless(shutil.which("bash") and shutil.which("flock") and shutil.which("setsid"),
                     "needs bash, flock and setsid")
class CodexRunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="codex-runner-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.fake = self.tmp / "fake"
        (self.fake / "bin").mkdir(parents=True)
        codex = self.fake / "bin" / "codex"
        codex.write_text(FAKE_CODEX)
        codex.chmod(0o755)
        (self.fake / "reply").write_text("all done\n")
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.work = self.tmp / "work"
        self.work.mkdir()
        self.prompt = self.tmp / "prompt.md"
        self.prompt.write_text("Do the unit.\n")
        self.config = self.tmp / "glm.toml"
        self.config.write_text('model_provider = "modal-glm"\n')
        self.run_dir = self.tmp / "out"
        self.env = {
            "PATH": f"{self.fake / 'bin'}:{os.environ['PATH']}", "HOME": str(self.home),
            "FAKE_DIR": str(self.fake), "CODEX_RESUME_PAUSE": "0",
            "CODEX_UNIT": "ts19-x1", "CODEX_SANDBOX": "workspace-write",
            "CODEX_UNIT_CONFIG": str(self.config), "CODEX_KEY_ENV": "MODAL_PROXY_TOKEN",
            "MODAL_PROXY_TOKEN": "test-placeholder",
        }

    def runner(self, *, env=None, max_resumes="0"):
        return subprocess.run(["bash", str(RUNNER), str(self.work), str(self.prompt), str(self.run_dir), max_resumes],
                              env=env or self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=60)  # the heartbeat outlives the runner, so no pipes

    def read(self, name):
        path = self.run_dir / name
        return path.read_text().strip() if path.exists() else ""

    def calls(self):
        path = self.fake / "calls"
        return [line for line in path.read_text().splitlines() if line.startswith("ARGS ")] if path.exists() else []

    def wait_for(self, check, timeout=30):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if check():
                return True
            time.sleep(0.2)
        return False

    def test_unit_runs_once_in_its_sandbox_with_private_homes(self):
        self.runner()
        self.assertEqual(self.read("status"), "done")
        self.assertEqual(self.read("result.md"), "all done")
        self.assertEqual((self.read("unit"), self.read("resumed"), self.read("exit")), ("ts19-x1", "0", "0"))
        [call] = self.calls()
        self.assertTrue(call.startswith("ARGS exec -C "))
        self.assertIn("-s workspace-write", call)
        env_line = (self.fake / "calls").read_text().splitlines()[1]
        self.assertIn(f"HOME={self.run_dir / 'home'} CODEX_HOME={self.run_dir / 'codex-home'} KEY=set", env_line)
        self.assertEqual((self.run_dir / "codex-home" / "config.toml").read_text(), self.config.read_text())
        self.assertIn(str(self.run_dir), (self.home / "codex" / "runs.txt").read_text().splitlines())
        for name in ("runner.env", "runner.args", "codex.log"):
            self.assertNotIn("test-placeholder", self.read(name))
        self.assertNotIn("MODAL_PROXY_TOKEN", call)

    def test_finished_unit_is_never_started_again(self):
        self.runner()
        self.runner()
        self.assertEqual(len(self.calls()), 1)
        self.assertIn("never started again", self.read("hold.log"))

    def test_restart_resumes_same_session_through_the_daemon(self):
        (self.fake / "hang").touch()
        first = subprocess.Popen(["bash", str(RUNNER), str(self.work), str(self.prompt), str(self.run_dir), "0"],
                                 env=self.env, start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.assertTrue(self.wait_for(lambda: SID in self.read("codex.log")))
        os.killpg(first.pid, signal.SIGKILL)  # what a container restart does
        first.wait()
        self.assertEqual(self.read("status"), "running")
        daemon_env = dict(self.env, HOLD_TICK="1", CODEX_DAEMON_LOCK=str(self.tmp / "daemon.lock"))
        for key in ("CODEX_UNIT", "CODEX_SANDBOX", "CODEX_UNIT_CONFIG", "CODEX_KEY_ENV"):
            daemon_env.pop(key)  # the daemon restores them from runner.env
        daemon = subprocess.Popen(["bash", str(DAEMON)], env=daemon_env, start_new_session=True,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            self.assertTrue(self.wait_for(lambda: self.read("status") == "done"), self.read("hold.log"))
        finally:
            os.killpg(daemon.pid, signal.SIGKILL)
            daemon.wait()
        calls = self.calls()
        self.assertEqual(len(calls), 2)
        self.assertTrue(calls[1].startswith("ARGS exec resume -c sandbox_mode=\"workspace-write\""))
        self.assertIn(SID, calls[1])
        self.assertEqual(self.read("resumed"), "1")

    def test_death_before_session_id_is_uncertain_not_resent(self):
        self.run_dir.mkdir()
        (self.run_dir / "status").write_text("running\n")
        (self.run_dir / "codex.log").write_text("=== start 2026-12-13T07:15:00Z\n")
        self.runner()
        self.assertEqual(self.read("status"), "uncertain")
        self.assertIn("not sent again", self.read("uncertain"))
        self.assertEqual(self.calls(), [])

    def test_fourth_restart_is_uncertain(self):
        self.run_dir.mkdir()
        (self.run_dir / "status").write_text("running\n")
        (self.run_dir / "resumed").write_text("3\n")
        (self.run_dir / "codex.log").write_text(f"=== start\nsession id: {SID}\n")
        self.runner()
        self.assertEqual((self.read("status"), self.read("resumed")), ("uncertain", "3"))
        self.assertEqual(self.calls(), [])

    def test_missing_key_blocks_before_any_call(self):
        env = dict(self.env)
        env.pop("MODAL_PROXY_TOKEN")
        self.runner(env=env)
        self.assertEqual(self.read("status"), "blocked")
        self.assertIn("MODAL_PROXY_TOKEN is not set", self.read("result.md"))
        self.assertEqual(self.calls(), [])

    def test_failed_unit_gives_up_without_resuming(self):
        (self.fake / "exitcode").write_text("1\n")
        self.runner()
        self.assertEqual(self.read("status"), "gave-up")
        self.assertEqual(len(self.calls()), 1)

    def test_board_run_still_needs_its_board(self):
        env = {k: v for k, v in self.env.items() if not k.startswith("CODEX_") or k == "CODEX_RESUME_PAUSE"}
        self.runner(env=env)
        self.assertEqual(self.read("status"), "blocked")
        self.assertIn("set CODEX_BOARD", self.read("result.md"))
        env.update(CODEX_BOARD="banodoco/astrid-dev#1", CODEX_ME="m", CODEX_HOST="h")
        (self.fake / "reply").write_text("RUN-STATUS: DONE\n")
        (self.run_dir / "status").unlink()
        self.runner(env=env, max_resumes="6")
        self.assertEqual(self.read("status"), "done")
        self.assertEqual(self.read("board"), "banodoco/astrid-dev 1 h m")
        [call] = self.calls()
        self.assertIn("-s danger-full-access", call)
        self.assertIn("## The run board", (self.fake / "calls").read_text())

    def test_watched_unit_runs_once_and_is_marked_uncertain_when_it_dies(self):
        done = subprocess.run(["bash", str(WATCH), "ts19-n1", str(self.run_dir), "--", "true"],
                              env=self.env, capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, self.read("status")), (0, "done"))
        again = subprocess.run(["bash", str(WATCH), "ts19-n1", str(self.run_dir), "--", "true"],
                               env=self.env, capture_output=True, text=True, timeout=30)
        self.assertEqual(again.returncode, 3)
        self.assertIn("never run twice", again.stderr)

        dead = self.tmp / "dead"
        watch = subprocess.Popen(["bash", str(WATCH), "ts19-n7", str(dead), "--", "sleep", "60"],
                                 env=self.env, start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.assertTrue(self.wait_for(lambda: (dead / "status").exists()))
        os.killpg(watch.pid, signal.SIGKILL)
        watch.wait()
        daemon = subprocess.Popen(["bash", str(DAEMON)], env=dict(self.env, HOLD_TICK="1",
                                  CODEX_DAEMON_LOCK=str(self.tmp / "daemon.lock")),
                                  start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            self.assertTrue(self.wait_for(lambda: (dead / "status").read_text().strip() == "uncertain"))
        finally:
            os.killpg(daemon.pid, signal.SIGKILL)
            daemon.wait()
        self.assertIn("UNCERTAIN unit ts19-n7", (self.home / "codex" / "alerts.log").read_text())
        self.assertEqual(self.read("status"), "done")  # the finished unit is left alone


if __name__ == "__main__":
    unittest.main()
