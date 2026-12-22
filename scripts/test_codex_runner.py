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
HOLD = TOOLS / "codex-hold.sh"
WATCH = TOOLS / "unit-watch.sh"
SID = "11111111-2222-3333-4444-555555555555"

# Records each call, prints a session id on a fresh start, optionally hangs once, runs
# $FAKE_DIR/work.sh (the unit's edits) when present, then writes its last message to the -o file and exits with the code in $FAKE_DIR/exitcode (default 0).
FAKE_CODEX = f"""#!/usr/bin/env bash
echo "ARGS $*" >> "$FAKE_DIR/calls"
echo "ENV HOME=$HOME CODEX_HOME=${{CODEX_HOME:-}} KEY=${{MODAL_PROXY_TOKEN:+set}}" >> "$FAKE_DIR/calls"
out=""; prev=""
for a in "$@"; do [ "$prev" = -o ] && out=$a; prev=$a; done
[ "$2" = resume ] || echo "session id: {SID}" >&2
if [ -f "$FAKE_DIR/hang" ]; then rm -f "$FAKE_DIR/hang"; sleep 60; fi
[ -x "$FAKE_DIR/work.sh" ] && "$FAKE_DIR/work.sh"  # the unit's edits, run in the workdir
[ -n "$out" ] && cat "$FAKE_DIR/reply" > "$out"
exit "$(cat "$FAKE_DIR/exitcode" 2>/dev/null || echo 0)"
"""


@unittest.skipUnless(shutil.which("bash") and shutil.which("flock") and shutil.which("setsid"),
                     "needs bash, flock and setsid")
class RunnerCase(unittest.TestCase):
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


class CodexRunnerTests(RunnerCase):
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

    def test_hold_with_no_hold_seconds_keeps_the_session_busy_for_70_minutes(self):
        # A stub clock: `date +%s` reads a file the test moves, and counts its reads.
        clock = self.fake / "clock"
        clock.write_text("1700000000\n")
        date = self.fake / "bin" / "date"
        date.write_text('#!/usr/bin/env bash\necho x >> "$FAKE_DIR/clock-reads"\n'
                        '[ "$1" = +%s ] && cat "$FAKE_DIR/clock" || echo 1970-01-01T00:00:00Z\n')
        date.chmod(0o755)

        def reads():
            path = self.fake / "clock-reads"
            return len(path.read_text().splitlines()) if path.exists() else 0

        run = self.tmp / "hold-run"
        run.mkdir()
        (run / "status").write_text("running\n")
        env = dict(self.env, HOLD_TICK="1")
        env.pop("HOLD_SECONDS", None)
        out = self.tmp / "hold.out"
        with out.open("w") as sink:
            hold = subprocess.Popen(["bash", str(HOLD), str(run)], env=env, start_new_session=True,
                                   stdout=sink, stderr=subprocess.DEVNULL)
        def stop():
            if hold.poll() is None:
                os.killpg(hold.pid, signal.SIGKILL)
            hold.wait()
        self.addCleanup(stop)
        self.assertTrue(self.wait_for(lambda: reads() >= 2))  # the deadline is set, and the first check ran
        clock.write_text(f"{1700000000 + 4199}\n")  # one second short of 70 minutes
        seen = reads()
        self.wait_for(lambda: hold.poll() is not None or reads() >= seen + 2)
        self.assertIsNone(hold.poll())  # it kept holding through the next tick
        clock.write_text(f"{1700000000 + 4200}\n")  # the default deadline
        self.assertTrue(self.wait_for(lambda: hold.poll() is not None))
        self.assertEqual((hold.returncode, out.read_text().strip()), (0, "STILL RUNNING (re-arm codex-hold.sh)"))


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


@unittest.skipUnless(shutil.which("git"), "needs git")
class UnitCommitTests(RunnerCase):
    """The runner commits an X unit's work outside the workspace-write sandbox."""

    BRANCH = "task/plan-1/x-1"
    GIT_ID = {"GIT_AUTHOR_NAME": "Unit Test", "GIT_AUTHOR_EMAIL": "unit@example.invalid",
              "GIT_COMMITTER_NAME": "Unit Test", "GIT_COMMITTER_EMAIL": "unit@example.invalid",
              "GIT_CONFIG_NOSYSTEM": "1"}

    def setUp(self):
        super().setUp()
        self.env.update(self.GIT_ID)
        git(self.work, "init", "-q", "-b", self.BRANCH)
        (self.work / "a.txt").write_text("one\n")
        (self.work / "gone.txt").write_text("delete me\n")
        (self.work / ".gitignore").write_text("*.log\n")
        subprocess.run(["git", "-C", str(self.work), "add", "-A"], check=True, env=dict(os.environ, **self.GIT_ID))
        subprocess.run(["git", "-C", str(self.work), "commit", "-q", "-m", "base"], check=True,
                       env=dict(os.environ, **self.GIT_ID))
        self.base = git(self.work, "rev-parse", "HEAD")
        hooks = self.work / ".git" / "hooks"
        for hook in ("pre-commit", "commit-msg", "post-commit"):
            (hooks / hook).write_text(f"#!/bin/sh\ntouch {self.tmp}/hook-ran\n")
            (hooks / hook).chmod(0o755)

    def unit_does(self, script):
        work = self.fake / "work.sh"
        work.write_text("#!/usr/bin/env bash\nset -e\n" + script)
        work.chmod(0o755)

    def commit_only(self, *extra, env=None, run_dir=None):
        return subprocess.run(["bash", str(RUNNER), "--commit-only", str(self.work), str(run_dir or self.run_dir), *extra],
                              env=env or self.env, capture_output=True, text=True, timeout=60)

    def commits(self):
        return int(git(self.work, "rev-list", "--count", "HEAD"))

    EDITS = ("echo two >> a.txt; rm gone.txt; echo new > b.txt; echo noise > debug.log\n")
    MESSAGE = ("mkdir -p .codex-unit; printf 'X-1: add b\\n\\nBody line.\\n' > .codex-unit/COMMIT_MSG\n")

    def test_runner_commits_the_unit_once_with_its_message_and_trailers(self):
        self.unit_does(self.EDITS + self.MESSAGE)
        self.env["CODEX_UNIT_TRAILERS"] = "Proof: tests/test_b.py"
        self.runner()
        self.assertEqual(self.read("status"), "done")
        sha = git(self.work, "rev-parse", "HEAD")
        self.assertNotEqual(sha, self.base)
        self.assertEqual(git(self.work, "rev-parse", "HEAD^"), self.base)
        self.assertEqual((self.read("commit"), self.read("branch"), self.read("base")), (sha, self.BRANCH, self.base))
        self.assertEqual(git(self.work, "symbolic-ref", "--short", "HEAD"), self.BRANCH)
        self.assertEqual(git(self.work, "log", "-1", "--format=%B"), "X-1: add b\n\nBody line.\n\nProof: tests/test_b.py")
        self.assertEqual(sorted(git(self.work, "show", "--name-status", "--format=", "HEAD").splitlines()),
                         ["A\tb.txt", "D\tgone.txt", "M\ta.txt"])
        self.assertEqual(git(self.work, "status", "--porcelain"), "")  # debug.log ignored, message file excluded
        self.assertIn("/.codex-unit/", (self.work / ".git" / "info" / "exclude").read_text())
        self.assertFalse((self.work / ".codex-unit" / "COMMIT_MSG").exists())
        self.assertFalse((self.tmp / "hook-ran").exists())
        self.assertEqual(self.read("result.md"), f"all done\n\nRUNNER-COMMIT: committed {sha} on {self.BRANCH}; new files: 1")
        self.assertEqual(self.read("commit-status"), f"committed {sha} on {self.BRANCH}; new files: 1")
        self.assertEqual(self.read("commit-files"), "b.txt")
        prompt = (self.fake / "calls").read_text()
        self.assertIn(f"{self.work.resolve()}/.codex-unit/COMMIT_MSG", prompt)
        self.assertIn("make no git call that writes", prompt)
        # Run again, and commit-only on the same run: no second commit.
        self.runner()
        self.assertIn("never started again", self.read("hold.log"))
        again = self.commit_only()
        self.assertEqual((again.returncode, again.stdout.strip()), (0, f"committed {sha} on {self.BRANCH}; new files: 1"))
        self.assertEqual((self.commits(), len(self.calls())), (2, 1))
        self.assertEqual(self.read("result.md").count("RUNNER-COMMIT"), 1)

    def test_unit_reports_and_files_already_there_are_not_committed(self):
        (self.work / "notes.txt").write_text("the orchestrator's, untracked before the unit\n")
        self.unit_does(self.MESSAGE + "printf 'report\\n' > REPORT.md; printf 'X-1: msg\\n' > COMMIT_MSG.txt\n"
                       "mkdir -p src; echo 'print(1)' > src/new.py; echo more >> notes.txt\n")
        self.runner()
        sha = git(self.work, "rev-parse", "HEAD")
        self.assertNotEqual(sha, self.base)
        self.assertEqual(git(self.work, "show", "--name-status", "--format=", "HEAD"), "A\tsrc/new.py")
        self.assertEqual(self.read("commit-files"), "src/new.py")
        self.assertEqual(self.read("commit-status"), f"committed {sha} on {self.BRANCH}; new files: 1")
        self.assertIn(f"RUNNER-COMMIT: committed {sha} on {self.BRANCH}; new files: 1", self.read("result.md"))
        self.assertEqual(self.read("untracked-before").split("\0"), ["notes.txt", ""])
        self.assertEqual(sorted(git(self.work, "status", "--porcelain").splitlines()),
                         ["?? COMMIT_MSG.txt", "?? REPORT.md", "?? notes.txt"])  # left in place, uncommitted
        self.assertIn("leaves out unit artifacts", self.read("hold.log"))
        self.assertIn(f"{self.work.resolve()}/.codex-unit/REPORT.md, not the worktree root",
                      (self.fake / "calls").read_text())

    def test_no_message_file_commits_nothing(self):
        self.unit_does(self.EDITS)
        self.runner()
        self.assertEqual(self.read("status"), "done")
        self.assertEqual(git(self.work, "rev-parse", "HEAD"), self.base)
        self.assertTrue(self.read("commit-status").startswith("none: no commit message file"))
        self.assertIn("RUNNER-COMMIT: none: no commit message file", self.read("result.md"))
        self.assertEqual(self.read("commit"), "")

    def test_message_without_changes_commits_nothing(self):
        self.unit_does(self.MESSAGE)
        self.runner()
        self.assertEqual((self.read("status"), self.read("commit-status")), ("done", "none: no changes to commit"))
        self.assertEqual(git(self.work, "rev-parse", "HEAD"), self.base)

    def test_wrong_branch_and_nested_repository_are_refused(self):
        self.unit_does("git checkout -q -b elsewhere\n" + self.EDITS + self.MESSAGE)
        self.runner()
        self.assertEqual(self.read("commit-status"), f"REFUSED: the worktree is on elsewhere, not {self.BRANCH}")
        self.assertIn("RUNNER-COMMIT: REFUSED", self.read("result.md"))
        self.assertEqual(git(self.work, "rev-parse", "HEAD", self.BRANCH).splitlines(), [self.base, self.base])

        git(self.work, "checkout", "-q", self.BRANCH)
        (self.work / "inner").mkdir()
        git(self.work / "inner", "init", "-q")
        (self.work / "inner" / "f").write_text("x\n")
        done = self.commit_only()
        self.assertEqual((done.returncode, done.stdout.strip()), (1, "REFUSED: inner/ is a nested git repository"))
        self.assertEqual(git(self.work, "diff", "--cached", "--name-only"), "")  # nothing staged
        self.assertEqual(self.commits(), 1)

    def test_wrong_branch_at_the_start_blocks_before_codex(self):
        self.env["CODEX_UNIT_BRANCH"] = "task/other"
        self.runner()
        self.assertEqual(self.read("status"), "blocked")
        self.assertIn(f"the worktree is on {self.BRANCH}, not task/other", self.read("result.md"))
        self.assertEqual(self.calls(), [])

    def test_commit_only_commits_an_already_finished_tree_once(self):
        subprocess.run(["bash", "-c", self.EDITS], cwd=self.work, check=True)
        message = self.tmp / "msg.txt"
        message.write_text("X-2: finished tree\n")
        self.run_dir.mkdir()
        (self.run_dir / "status").write_text("running\n")
        busy = self.commit_only(str(message))
        self.assertEqual(busy.returncode, 1)
        self.assertIn("still running", busy.stderr)
        (self.run_dir / "status").write_text("done\n")
        nobranch = self.commit_only(str(message))
        self.assertEqual((nobranch.returncode, nobranch.stdout.strip()),
                         (1, f"REFUSED: no expected branch recorded in {self.run_dir}/branch; set CODEX_UNIT_BRANCH"))
        env = dict(self.env, CODEX_UNIT_BRANCH=self.BRANCH)
        done = self.commit_only(str(message), env=env)
        sha = git(self.work, "rev-parse", "HEAD")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, f"committed {sha} on {self.BRANCH}; new files: 1"))
        self.assertEqual(git(self.work, "log", "-1", "--format=%s"), "X-2: finished tree")
        # A runner that died after its commit but before recording it: the commit is found, not repeated.
        (self.run_dir / "commit").unlink()
        again = self.commit_only(str(message), env=env)
        self.assertEqual((again.returncode, again.stdout.strip(), self.commits()),
                         (0, f"committed {sha} on {self.BRANCH}; new files: 1", 2))
        self.assertEqual(self.read("commit"), sha)
        self.assertFalse((self.tmp / "hook-ran").exists())


if __name__ == "__main__":
    unittest.main()
