"""Scheduled admission with real competing interpreters. No live boards, workers or providers."""
import contextlib
from dataclasses import replace
import fcntl
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
from test_dispatch_permit import repeat_permit
import test_ember_runner as fixtures


def until(predicate):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if result := predicate():
            return result
        time.sleep(0.02)
    raise TimeoutError("disposable timer failed to make progress")


def timer():
    """Run the actual CLI and tick against a disposable controller in the test directory."""
    root = Path.cwd()
    d.ADMISSION_POLL = 0.02
    spec = replace(fixtures.EmberRunnerTests()._spec(), lane="sm", plan="142", card="R1.12", route="X")
    job = d.Job(spec, "sm-142-R1.12-2", d.PARENT, "test-model", "high", ("evidence.md",), native=True)

    def scan(args, permit, **kwargs):
        with (root / "scans").open("a") as out:
            print(d.pass_transport(args), file=out)
        until(lambda: not (root / "hold-scan").exists())
        if (root / "refresh").exists() and not d.refresh_count():
            # A fast-forward replaces this interpreter and drops the open flocks.
            digest = d.permit_identity_digest(d.permit_identity(permit))
            os.execve(sys.executable, [sys.executable, *sys.orig_argv[1:]],
                      dict(os.environ, **{d.REFRESH_ENV: "1", d.REFRESH_PERMIT_ENV: digest}))
        candidates = [("142", "R1.12", "START")] if args.native_parent else []
        return dict(lane="sm", session="dispatcher", brief_sha256="hash", holds=[], skipped=[],
                    candidates=candidates)

    def claim(*args):
        with (root / "claims").open("a") as out:
            print(job.holder, file=out)

    def worker(*args, **kwargs):
        (root / "running").touch()
        until(lambda: not (root / "hold-worker").exists())
        return dict(status="READY-PROOF")

    d.current = lambda: (root / "checked").touch()
    d.refreshed = lambda done: {"controller": {"refreshed": done}} if done else {}
    d.queue = scan
    d.prepare = lambda *a: job
    d.native_readiness = lambda *a, **k: dict(ready=not (root / "offline").exists(),
                                            reason="consumer offline", next_actor="supervisor")
    d.claim = claim
    d.run_one = worker
    return d.main()


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        self.state.mkdir()
        self.lock = (self.state / "admission.lock").open("a")
        self.addCleanup(self.lock.close)
        fcntl.flock(self.lock, fcntl.LOCK_EX)
        self.permit = self.root / "private-permit"
        self.grant = dict(session="dispatcher", activation="private-reference", brief_sha256="hash",
                          expires="2099-01-01T00:00:00Z", cards={"142/R1.12": {"paths": ["evidence.md"]}})
        d.save(self.permit, self.grant)
        self.argv = ["--lane", "sm", "--execute", str(self.permit), "--state-dir", str(self.state)]
        self.last = self.state / "passes" / "lane-sm.json"
        self.old = {"scope": "lane-sm", "finished": "2026-12-29T19:54:57Z", "exit": 0}
        d.save(self.last, self.old)

    def start(self, *args):
        # --detached is the child side of --detach. Retain the process handle for cleanup.
        process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--timer",
                                    *self.argv, *args], cwd=self.root, text=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        def finish():
            if process.poll() is None:
                process.terminate()
            process.communicate(timeout=10)

        self.addCleanup(finish)
        return process

    def result(self, process, code=0):
        out, err = process.communicate(timeout=20)
        self.assertEqual(process.returncode, code, (out, err))
        return json.loads(out)

    def waiting(self, process):
        def find():
            for row in d.admission_queue(self.state):
                if row.get("pid") == process.pid:
                    return row
            if process.poll() is not None:
                self.fail(process.communicate())
        return until(find)

    def release(self):
        fcntl.flock(self.lock, fcntl.LOCK_UN)

    def local(self, args):
        out = io.StringIO()
        with patch.object(sys, "argv", ["task_dispatch.py", *args]), contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        return json.loads(out.getvalue())

    def test_native_loser_runs_before_new_cli_wake_without_a_second_tick(self):
        native = self.start("--detached", "--native-parent")
        first = self.waiting(native)
        ordinary = self.start("--queue-admission")
        second = self.waiting(ordinary)
        duplicate = self.result(self.start("--detached", "--native-parent"))
        self.assertEqual(duplicate["admission_turn"]["waiter_pid"], native.pid)
        status = self.local(["--status", "--state-dir", str(self.state)])
        self.assertEqual(status["admission_queue"], [first, second])
        self.assertEqual((status["passes"], status["waiting_native"]), ([self.old], []))
        self.assertFalse((self.root / "checked").exists())
        self.assertFalse((self.root / "claims").exists())
        self.assertNotRegex(json.dumps(d.admission_turns(self.state)), "private|evidence.md|--execute")
        self.release()
        self.assertEqual(self.result(native)["admission_turn"]["since"], first["since"])
        self.assertEqual(self.result(ordinary)["admission_turn"]["transport"], "cli")
        self.assertEqual((self.root / "scans").read_text().splitlines(), ["parent", "cli"])
        self.assertEqual((self.root / "claims").read_text().splitlines(), ["sm-142-R1.12-2"])
        self.assertEqual(d.admission_queue(self.state), [])

    def test_arrival_during_scan_queues_one_more_scan_without_a_second_author(self):
        scan, worker = self.root / "hold-scan", self.root / "hold-worker"
        scan.touch()
        worker.touch()
        self.release()
        first = self.start("--detached", "--native-parent")
        until((self.root / "scans").exists)
        next_pass = self.start("--detached", "--native-parent")
        self.waiting(next_pass)
        duplicate = self.result(self.start("--detached", "--native-parent"))
        self.assertEqual(duplicate["admission_turn"]["waiter_pid"], next_pass.pid)
        scan.unlink()
        until((self.root / "running").exists)
        self.assertIn("prior receipt exists", self.result(next_pass)["skipped"][0]["reason"])
        self.assertIsNone(first.poll())
        self.assertEqual((self.root / "claims").read_text().splitlines(), ["sm-142-R1.12-2"])
        worker.unlink()
        self.result(first)

    def test_gone_waiter_keeps_age_but_never_blocks_a_live_one(self):
        native = self.start("--detached", "--native-parent")
        first = self.waiting(native)
        native.terminate()
        native.communicate(timeout=10)
        self.assertEqual(d.admission_queue(self.state)[0]["state"], "pending")
        self.release()
        self.result(self.start("--queue-admission"))
        self.assertFalse((self.root / "claims").exists())
        fcntl.flock(self.lock, fcntl.LOCK_EX)
        another = self.start("--detached")
        self.waiting(another)
        replacement = self.start("--detached", "--native-parent")
        self.assertEqual(self.waiting(replacement)["since"], first["since"])
        self.release()
        self.result(replacement)
        self.result(another)
        self.assertEqual((self.root / "scans").read_text().splitlines(), ["cli", "parent", "cli"])

    def test_expired_lease_is_skipped_even_with_a_live_pid(self):
        path = self.state / "passes" / "admission.queue"
        d.save(path, [dict(scope="lane-sm", transport="parent", token="parked",
                           since="2026-12-29T20:16:04Z", owner=d.modal.runner_identity(),
                           heartbeat=time.monotonic() - 2 * d.ADMISSION_LEASE)])
        self.release()
        self.result(self.start("--detached"))
        pending, = d.admission_queue(self.state)
        self.assertEqual(pending["state"], "pending")
        native = self.result(self.start("--detached", "--native-parent"))
        self.assertEqual(native["admission_turn"]["since"], pending["since"])

    def test_metadata_lock_is_bounded_too(self):
        with d.turn_lock(self.state / "passes" / "admission.queue", time.monotonic() + 1):
            with patch.object(d, "ADMISSION_WAIT", 0.05), patch.object(d, "ADMISSION_POLL", 0.01), \
                    patch.object(sys, "argv", ["task_dispatch.py", *self.argv, "--queue-admission"]), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(d.main(), 2)
            self.assertIn("admission queue lock unavailable", json.loads(out.getvalue())["error"])
        self.assertEqual(d.admission_queue(self.state), [])

    def test_timeout_keeps_position_not_authority_and_foreground_remains_nonblocking(self):
        with patch.object(d, "ADMISSION_WAIT", 0.06), patch.object(d, "ADMISSION_POLL", 0.01):
            timeout = self.local([*self.argv, "--queue-admission"])
        self.assertEqual(timeout["deferred"], "admission busy, retry next pass")
        self.assertTrue(timeout["admission_turn"]["wait_expired"])
        pending, = d.admission_queue(self.state)
        self.assertEqual(pending["state"], "pending")
        for flag in ("--execute", "--preflight"):
            result = self.local([flag if a == "--execute" else a for a in self.argv])
            self.assertEqual(result["deferred"], "admission busy, retry next pass")
        self.assertEqual(d.admission_queue(self.state), [pending])
        self.assertEqual(d.read_record(self.last), self.old)
        self.release()
        self.assertEqual(self.result(self.start("--detached"))["admission_turn"]["since"], pending["since"])

    def test_expired_or_replaced_permission_cannot_start_a_queued_turn(self):
        for changes in (dict(expires="2000-01-01T00:00:00Z"), dict(cards={})):
            with self.subTest(changes=changes):
                d.save(self.permit, self.grant)
                waiter = self.start("--detached", "--native-parent")
                self.waiting(waiter)
                d.save(self.permit, dict(self.grant, **changes))
                self.assertIn("permission changed or expired", self.result(waiter, 2)["error"])
                self.assertFalse((self.root / "checked").exists())
                self.assertFalse((self.root / "claims").exists())

    def test_revocation_stops_a_queued_turn_even_when_its_permit_file_is_unchanged(self):
        repeat_permit(self.state, self.permit, "sm", self.grant)
        waiter = self.start("--detached", "--native-parent")
        self.waiting(waiter)
        self.local(["--state-dir", str(self.state), "--lane", "sm", "--revoke-renewal",
                    "--custody", "gp-sess-lead-2", "2"])
        self.release()
        self.assertIn("no active renewable grant", self.result(waiter, 2)["error"])
        self.assertFalse((self.root / "claims").exists())

    def test_restamp_allowed_but_consumer_checked_after_admission(self):
        _, restamped = repeat_permit(self.state, self.permit, "sm", self.grant)
        waiter = self.start("--detached", "--native-parent")
        self.waiting(waiter)
        d.save(self.permit, restamped)
        (self.root / "offline").touch()
        self.release()
        self.assertIn("consumer offline", self.result(waiter)["skipped"][0]["reason"])
        self.assertFalse((self.root / "claims").exists())

    def test_refresh_rejoins_and_only_one_holder_claims(self):
        (self.root / "refresh").touch()
        native = self.start("--detached", "--native-parent")
        self.waiting(native)
        other = self.start("--detached")
        self.waiting(other)
        self.release()
        for process in (native, other):
            self.assertEqual(self.result(process)["controller"]["refreshed"], 1)
        self.assertEqual((self.root / "claims").read_text().splitlines(), ["sm-142-R1.12-2"])
        self.assertNotIn("detached", d.read_record(self.last))
        self.assertEqual(d.admission_queue(self.state), [])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--timer"]:
        sys.argv.pop(1)
        raise SystemExit(timer())
    unittest.main()
