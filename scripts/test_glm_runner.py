#!/usr/bin/env python3
"""Tests for scripts/glm_runner.py (no network: omp is a local fake)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import threading
import unittest
from pathlib import Path
from unittest import mock
import contextlib
import io
from signal import SIGHUP, SIGKILL, SIGTERM

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import glm_runner  # noqa: E402


def detach_env():
    """The env a `--detach` command under test runs with: the host's, plus the escape from the seccomp
    guard. A host whose interpreter carries a filter (a harness tool call, or a container) would
    otherwise refuse every `--detach` and the launcher tests could not exercise it."""
    return dict(os.environ, **{glm_runner.SECCOMP_OVERRIDE_ENV: "1"})


class SeccompGuardTests(unittest.TestCase):
    def test_seccomp_mode_and_detach_guard(self):
        """`seccomp_mode` reads `Seccomp:` from `/proc/self/status`; `refuse_detach_under_seccomp`
        refuses mode 2 with the host-started remedy and allows 0/1 or an unreadable file, so a pass
        started from a harness tool call fails fast instead of spawning a doomed child
        (TOOL-FAULT RM#1/8053393916)."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "status"
            for text, expected in (("Seccomp:\t0\n", 0), ("Seccomp:\t2\nSeccomp_filters:\t1\n", 2),
                                   ("Name:\tompy\n", None)):
                path.write_text(text)
                with mock.patch.object(glm_runner, "SECCOMP_STATUS", path):
                    self.assertEqual(glm_runner.seccomp_mode(), expected)
            with mock.patch.object(glm_runner, "SECCOMP_STATUS", path):
                path.write_text("Seccomp:\t2\n")
                with self.assertRaises(SystemExit) as refused:
                    glm_runner.refuse_detach_under_seccomp()
                self.assertIn("Seccomp: 2", str(refused.exception))
                self.assertIn("systemd-run --user --scope", str(refused.exception))
                path.write_text("Seccomp:\t0\n")
                self.assertIsNone(glm_runner.refuse_detach_under_seccomp())
                # The escape is for a filter whose supervisor outlives the child (a container runtime).
                path.write_text("Seccomp:\t2\n")
                with mock.patch.dict(os.environ, {glm_runner.SECCOMP_OVERRIDE_ENV: "1"}):
                    self.assertIsNone(glm_runner.refuse_detach_under_seccomp())
            with mock.patch.object(glm_runner, "SECCOMP_STATUS", Path(folder) / "absent"):
                self.assertIsNone(glm_runner.seccomp_mode())
                self.assertIsNone(glm_runner.refuse_detach_under_seccomp())

FAKE_OMP = """#!/usr/bin/env python3
import json, os, sys, time
from pathlib import Path
mode = os.environ.get("FAKE_MODE", "ok")
assert not sys.stdin.isatty()
agent = Path(os.environ["PI_CODING_AGENT_DIR"])
cfg = json.loads((agent / "models.yml").read_text())
provider, = cfg["providers"].values()
assert provider["apiKey"] == "MODAL_PROXY_TOKEN"
model, = provider["models"]
Path(os.environ["FAKE_SEEN"]).write_text(json.dumps({
    "config": cfg, "argv": sys.argv[1:], "home": os.environ["HOME"], "keys": sorted(os.environ)}))
if mode == "sleep":
    print(json.dumps({"type": "session", "id": "partial"}), flush=True)
    time.sleep(30)
usage = {"input": 1000, "output": 2000, "cacheRead": 4000, "cacheWrite": 0}
def end(text, usage):
    msg = {"role": "assistant", "model": "unexpected" if mode == "mismatch" else model["id"], "content": [{"type": "text", "text": text}]}
    if usage: msg["usage"] = usage
    print(json.dumps({"type": "message_end", "message": msg}))
print(json.dumps({"type": "session", "id": "s"}))
end("working", usage if mode != "nousage" else None)
end("COMMIT a.txt\\nProof: tests/x.py", usage if mode != "nousage" else None)
if mode == "proto_error":
    print(json.dumps({"type": "turn_end", "stopReason": "error", "errorStatus": 400}), flush=True)
sys.exit(2 if mode == "fail" else 0)
"""

FAKE_OMP_DEEPSEEK = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
agent = Path(os.environ["PI_CODING_AGENT_DIR"])
cfg = json.loads((agent / "models.yml").read_text())
provider = cfg["providers"]["modal-deepseek-nf"]
assert provider["apiKey"] == "MODAL_PROXY_TOKEN"
assert provider["models"][0]["name"] == "DeepSeek V4.1 1216 (Modal)"
assert provider["models"][0]["id"] == "deepseek-ai/DeepSeek-V4.1-1216"
Path(os.environ["FAKE_SEEN"]).write_text(json.dumps({
    "config": cfg, "argv": sys.argv[1:], "home": os.environ["HOME"], "keys": sorted(os.environ)}))
usage = {"input": 1000, "output": 2000, "cacheRead": 4000, "cacheWrite": 0}
msg = {"role": "assistant", "model": provider["models"][0]["id"],
       "content": [{"type": "text", "text": "OK"}], "usage": usage}
print(json.dumps({"type": "message_end", "message": msg}))
"""


# Statements for `reserve_elsewhere`: the runner names a worker that has exited, so its attempt is a verified death.
NAMED_GONE_WORKER = ("worker = subprocess.Popen([sys.executable, '-c', 'pass'])\n"
                     "glm_runner.name_worker(ledger, attempt, glm_runner.process_identity(worker.pid))\n"
                     "worker.wait()\n")


class GlmRunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.omp = self.tmp / "omp"
        self.omp.write_text(FAKE_OMP)
        self.omp.chmod(0o755)
        self.omp_ds = self.tmp / "omp-ds"
        self.omp_ds.write_text(FAKE_OMP_DEEPSEEK)
        self.omp_ds.chmod(0o755)
        self.worktree = self.tmp / "wt"
        self.worktree.mkdir()
        self.prompt = self.tmp / "prompt.md"
        self.prompt.write_text("do the card")
        self.ledger = self.tmp / "ledger.json"
        self.seen = self.tmp / "seen.json"
        self.env = mock.patch.dict(os.environ, {"MODAL_PROXY_TOKEN": "wk-test.ws-test",
                                                "FAKE_SEEN": str(self.seen),
                                                "UNRELATED_SECRET": "x"})
        self.env.start()
        self.addCleanup(self.env.stop)
        passthrough = mock.patch.object(glm_runner, "PASSTHROUGH_ENV",
                                        glm_runner.PASSTHROUGH_ENV + ("FAKE_MODE", "FAKE_SEEN"))
        passthrough.start()
        self.addCleanup(passthrough.stop)

    def run_cli(self, *extra, mode="ok", ceiling=100.0, route="glm"):
        os.environ["FAKE_MODE"] = mode
        omp = self.omp if route == "glm" else self.omp_ds
        return glm_runner.main([
            "run", "--worktree", str(self.worktree), "--prompt-file", str(self.prompt),
            "--ledger", str(self.ledger), "--ceiling", str(ceiling), "--label", "card-x1",
            "--output", str(self.tmp / "final.txt"), "--omp", str(omp),
            *([] if route == "glm" else ["--route", route]), *extra])

    def totals(self):
        return glm_runner.ledger_totals(json.loads(self.ledger.read_text()))

    def attempts(self):
        return json.loads(self.ledger.read_text())["attempts"]

    def sleeping_omp(self, seen=None):
        """A fake omp that reports its pid and model, then runs until something stops it."""
        script = self.tmp / ("omp-sleep-" + Path(seen).name if seen else "omp-sleep")
        script.write_text("#!/usr/bin/env python3\nimport json, os, time\nfrom pathlib import Path\n"
                          "agent = Path(os.environ['PI_CODING_AGENT_DIR'])\n"
                          "model, = json.loads((agent / 'models.yml').read_text())['providers']['modal']['models']\n"
                          f"Path({str(seen or self.seen)!r}).write_text(json.dumps({{'pid': os.getpid(), 'model': model['id']}}))\n"
                          "time.sleep(600)\n")
        script.chmod(0o755)
        return script

    def start_runner(self, omp, label="card-x1", prefix=(), script=None, timeout="600", extra=()):
        """A runner in its own process, started through `prefix` (`nohup`), running `omp` until stopped.
        `script` stands in for glm_runner.py and takes the runner's arguments."""
        return subprocess.Popen([*prefix, sys.executable, str(script or SCRIPTS_DIR / "glm_runner.py"), "run",
                                  "--worktree", str(self.worktree), "--prompt-file", str(self.prompt),
                                  "--ledger", str(self.ledger), "--ceiling", "100", "--label", label,
                                  "--output", str(self.tmp / f"final-{label}.txt"), "--omp", str(omp),
                                  "--timeout", str(timeout), *extra], env=os.environ.copy(), stdout=subprocess.DEVNULL,
                                 stderr=subprocess.PIPE, text=True)

    def wait_for(self, check, message, timeout=20):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and not check():
            time.sleep(0.02)
        if not check():
            self.fail(message)

    def stopped(self, runner):
        """End a runner under test, and return what it wrote to stderr."""
        if runner.poll() is None:
            runner.kill()
            runner.wait(timeout=10)
        err = runner.stderr.read()
        runner.stderr.close()
        return err

    def gone(self, identity):
        """Whether `identity` names no running process; a process this test does not own may stay a zombie."""
        return glm_runner.liveness(identity) == glm_runner.GONE

    def test_success_settles_from_usage_and_isolates_env(self):
        self.assertEqual(self.run_cli(), 0)
        # 2*(1000+4000) input at 1.40/M + 2*2000 output at 4.40/M
        self.assertAlmostEqual(self.totals()["settled"], 0.0316, places=6)
        self.assertEqual(self.totals()["reserved"], 0)
        self.assertEqual((self.tmp / "final.txt").read_text(), "COMMIT a.txt\nProof: tests/x.py")
        seen = json.loads(self.seen.read_text())
        self.assertNotIn("UNRELATED_SECRET", seen["keys"])
        self.assertIn("MODAL_PROXY_TOKEN", seen["keys"])
        self.assertIn("modal/zai-org/GLM-5.4", seen["argv"])
        self.assertFalse(Path(seen["home"]).exists(), "isolated HOME is removed")

    def test_exact_catalog_selectors_use_matching_provider_and_cost(self):
        for selector, expected in (("modal-qwen4/Qwen/Qwen4-35B-A3B", .001584),
                                   ("modal-kimi/moonshotai/Kimi-K3.1-Pro", .0456)):
            with self.subTest(selector=selector):
                before = self.totals()["settled"] if self.ledger.exists() else 0
                self.assertEqual(self.run_cli("--model", selector), 0)
                seen = json.loads(self.seen.read_text())
                self.assertIn(selector, seen["argv"])
                name = selector.split("/", 1)[0]
                self.assertEqual(seen["config"]["providers"], {name: glm_runner.CATALOG[name]})
                self.assertAlmostEqual(self.totals()["settled"] - before, expected, places=6)

    def test_unknown_selector_fails_before_reservation(self):
        with self.assertRaises(SystemExit):
            self.run_cli("--model", "modal-qwen4/unknown")
        self.assertFalse(self.ledger.exists())
        self.assertFalse(self.seen.exists())

    def test_mismatch_holds_ledger(self):
        self.assertEqual(self.run_cli(mode="mismatch"), 4)
        self.assertEqual(len(self.totals()["uncertain"]), 1)

    def test_ceiling_refuses_before_launch(self):
        self.assertEqual(self.run_cli("--reserve", "10", ceiling=5.0), 3)
        self.assertFalse(self.seen.exists())

    def test_missing_usage_marks_uncertain_and_holds_next_attempt(self):
        self.assertEqual(self.run_cli(mode="nousage"), 4)
        self.assertEqual(len(self.totals()["uncertain"]), 1)
        self.seen.unlink()
        self.assertEqual(self.run_cli(), 3)
        self.assertFalse(self.seen.exists())
        attempt = self.totals()["uncertain"][0]
        glm_runner.main(["reconcile", "--ledger", str(self.ledger), "--attempt", attempt,
                         "--charge", "0.5", "--note", "Modal bill"])
        self.assertEqual(self.totals()["uncertain"], [])
        self.assertEqual(self.run_cli(), 0)

    def test_events_are_durable_before_timeout_and_remain_after(self):
        # A process of its own: `main` installs the runner's signal handlers, which only its main thread can.
        events = self.tmp / "events.jsonl"
        fake = self.tmp / "omp-print-then-sleep"
        fake.write_text("#!/usr/bin/env python3\nimport json, time\n"
                        "print(json.dumps({'type': 'session', 'id': 'partial'}), flush=True)\ntime.sleep(30)\n")
        fake.chmod(0o755)
        runner = self.start_runner(fake, timeout="2", extra=("--events", str(events)))
        try:
            deadline = time.monotonic() + 1.5
            while time.monotonic() < deadline and (not events.exists() or not events.read_text()):
                time.sleep(0.02)
            self.assertIsNone(runner.poll(), "the event must be visible while the child is still running")
            self.assertEqual(json.loads(events.read_text())["id"], "partial")
            self.assertEqual(runner.wait(timeout=5), 4)
        finally:
            self.stopped(runner)
        self.assertEqual(json.loads(events.read_text())["id"], "partial")
        self.assertEqual(len(self.totals()["uncertain"]), 1)

    def test_events_survive_unexpected_parent_death(self):
        events = self.tmp / "crash-events.jsonl"
        fake = self.tmp / "crash-omp"
        fake.write_text("#!/usr/bin/env python3\nimport json,time\nprint(json.dumps({'type':'session','id':'before-death'}),flush=True)\ntime.sleep(1)\n")
        fake.chmod(0o755)
        code = ("import sys; from pathlib import Path; "
                f"sys.path.insert(0, {str(SCRIPTS_DIR)!r}); import glm_runner; "
                f"glm_runner.run_omp(Path({str(self.worktree)!r}), 'x', 'https://example.invalid/v1', "
                f"'zai-org/GLM-5.4', 10, omp={str(fake)!r}, events_path=Path({str(events)!r}))")
        parent = subprocess.Popen([sys.executable, "-c", code], env=os.environ.copy())
        try:
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline and (not events.exists() or not events.read_text()):
                time.sleep(0.02)
            self.assertIsNone(parent.poll())
            self.assertEqual(json.loads(events.read_text())["id"], "before-death")
            parent.kill()
            parent.wait(timeout=5)
            self.assertEqual(json.loads(events.read_text())["id"], "before-death")
        finally:
            if parent.poll() is None:
                parent.kill()
                parent.wait(timeout=5)

    def test_owner_override_keeps_uncertain_reserve_and_checks_exact_ids(self):
        first = glm_runner.reserve(self.ledger, 30, 10, "original")
        glm_runner.settle(self.ledger, first, None, None)
        with self.assertRaises(glm_runner.LedgerRefused):
            glm_runner.reserve(self.ledger, 30, 10, "other", allow_uncertain=(first,))
        with self.assertRaises(glm_runner.LedgerRefused):
            glm_runner.reserve(self.ledger, 30, 10, "other", allow_uncertain=("wrong",), owner_authority="owner")
        second = glm_runner.reserve(self.ledger, 30, 10, "other", allow_uncertain=(first,), owner_authority="owner-message")
        data = json.loads(self.ledger.read_text())
        self.assertEqual(data["attempts"][first]["state"], "uncertain")
        self.assertEqual(data["attempts"][second]["owner_override"], {"authority": "owner-message", "uncertain": [first]})
        self.assertEqual(glm_runner.ledger_totals(data)["reserved"], 20)
        with self.assertRaises(glm_runner.LedgerRefused):
            glm_runner.reserve(self.ledger, 25, 10, "third", allow_uncertain=(first,), owner_authority="owner")

    def test_stale_owner_override_fails_closed_after_reconciliation(self):
        with self.assertRaises(glm_runner.LedgerRefused):
            glm_runner.reserve(self.ledger, 30, 10, "new", allow_uncertain=("old",),
                               owner_authority="owner-123")

    def test_clean_ledger_accepts_owner_authority_without_uncertain_override(self):
        attempt = glm_runner.reserve(self.ledger, 30, 10, "clean-with-authority",
                                     owner_authority="#1/7903096840")
        data = json.loads(self.ledger.read_text())
        self.assertEqual(data["attempts"][attempt]["owner_authority"], "#1/7903096840")
        self.assertNotIn("owner_override", data["attempts"][attempt])
        self.assertEqual(self.run_cli("--owner-authority", "#1/7903096840"), 0)

    def test_dispatcher_reservation_preserves_uncertain_accounting(self):
        import ember_runner
        first = glm_runner.reserve(self.ledger, 30, 10, "old", route="deepseek-flash")
        glm_runner.settle(self.ledger, first, None, None)
        binding = {"ledger": str(self.ledger), "ceiling": 30, "reserve": 10}
        with self.assertRaises(ember_runner._StartRefused):
            ember_runner._reserve_deepseek_flash("new", binding)
        binding["uncertain_override"] = {"attempts": ["wrong"], "authority": "owner-123"}
        with self.assertRaises(ember_runner._StartRefused):
            ember_runner._reserve_deepseek_flash("new", binding)
        binding["uncertain_override"]["attempts"] = [first]
        second = ember_runner._reserve_deepseek_flash("new", binding)
        data = json.loads(self.ledger.read_text())
        self.assertEqual(data["attempts"][first]["state"], "uncertain")
        self.assertEqual(data["attempts"][second]["owner_override"],
                         {"authority": "owner-123", "uncertain": [first]})
        self.assertEqual(self.totals()["reserved"], 20)
        binding["ceiling"] = 25
        with self.assertRaises(ember_runner._StartRefused):
            ember_runner._reserve_deepseek_flash("over-ceiling", binding)

    def test_timeout_is_uncertain(self):
        self.assertEqual(self.run_cli("--timeout", "1", mode="sleep"), 4)
        self.assertEqual(len(self.totals()["uncertain"]), 1)

    def test_failed_run_still_settles_its_charge(self):
        self.assertEqual(self.run_cli(mode="fail"), 1)
        self.assertGreater(self.totals()["settled"], 0)

    def test_provider_error_turn_fails_even_when_omp_exits_0(self):
        # omp exits 0 after a turn whose provider call failed (a Modal-proxy 400); the runner must
        # still report the attempt as failed, not as a spent author.
        self.assertEqual(self.run_cli(mode="proto_error"), 1)
        self.assertGreater(self.totals()["settled"], 0)
        attempt, = json.loads(self.ledger.read_text())["attempts"]
        record = json.loads(glm_runner.exit_record(self.ledger, attempt).read_text())
        self.assertEqual(record["exit"], 1)
        self.assertEqual(record["error"]["errorStatus"], 400)

    def test_error_stop_reads_the_event_and_message_shapes(self):
        line = lambda event: json.dumps(event)
        self.assertIsNone(glm_runner.error_stop([line({"type": "message_end", "message": {"role": "assistant"}})]))
        self.assertIsNone(glm_runner.error_stop([line({"type": "turn_end", "stopReason": "stop"})]))
        self.assertEqual(
            glm_runner.error_stop([line({"type": "turn_end", "stopReason": "error", "errorStatus": 400})]),
            {"event": "turn_end", "stopReason": "error", "errorStatus": 400})
        self.assertEqual(
            glm_runner.error_stop([line({"type": "message_end",
                                         "message": {"role": "assistant", "stopReason": "error"}})]),
            {"event": "message_end", "stopReason": "error", "errorStatus": None})

    def test_deepseek_route_settles_at_provisional_glm_rates(self):
        self.assertEqual(self.run_cli(route="deepseek-flash"), 0)
        # One message: (1000+4000) input at the provisional 1.40/M + 2000 output at 4.40/M.
        self.assertAlmostEqual(self.totals()["settled"], 0.0158, places=6)
        seen = json.loads(self.seen.read_text())
        self.assertIn(f"modal-deepseek-nf/{glm_runner.MANAGED_DEEPSEEK_MODEL}", seen["argv"])
        attempt, = json.loads(self.ledger.read_text())["attempts"]
        self.assertTrue(attempt.startswith("deepseek-"), attempt)
        self.assertEqual((self.tmp / "final.txt").read_text(), "OK")

    def test_missing_token_fails_closed_before_launch(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("MODAL_PROXY_TOKEN", None)
            with self.assertRaisesRegex(RuntimeError, "MODAL_PROXY_TOKEN must be set"):
                glm_runner.run_omp(self.worktree, "reply OK", "https://example.invalid/v1",
                                   glm_runner.MANAGED_DEEPSEEK_MODEL, 10,
                                   omp=str(self.omp_ds), route="deepseek-flash")
        self.assertFalse(self.seen.exists())

    def test_relative_worktree_is_absolute_for_omp(self):
        self.omp.write_text(FAKE_OMP.replace(
            'mode = os.environ.get("FAKE_MODE", "ok")',
            'assert Path(sys.argv[sys.argv.index("--cwd") + 1]).is_absolute()\n'
            'mode = os.environ.get("FAKE_MODE", "ok")'))
        relative = Path(os.path.relpath(self.worktree, Path.cwd()))
        result = glm_runner.run_omp(relative, "reply OK", "https://example.invalid/v1",
                                    "zai-org/GLM-5.4", 10, omp=str(self.omp))
        self.assertEqual(result.exit_code, 0)

    def test_missing_token_reserves_nothing_and_next_attempt_runs(self):
        def attempt():
            return glm_runner.run_with_ledger(
                self.worktree, "reply OK", "https://example.invalid/v1",
                glm_runner.MANAGED_DEEPSEEK_MODEL, 10, self.ledger, 100.0, 10.0, "card-x1",
                route="deepseek-flash", omp=str(self.omp_ds))

        with mock.patch.dict(os.environ):
            os.environ.pop("MODAL_PROXY_TOKEN", None)
            with self.assertRaisesRegex(RuntimeError, "MODAL_PROXY_TOKEN must be set"):
                attempt()
        self.assertFalse(self.ledger.exists())
        self.assertFalse(self.seen.exists())
        _, result = attempt()
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(self.totals()["uncertain"], [])
        self.assertGreater(self.totals()["settled"], 0)

    def exits(self):
        """Every attempt's exit record, in ledger order."""
        return [json.loads(glm_runner.exit_record(self.ledger, attempt).read_text())
                for attempt in json.loads(self.ledger.read_text())["attempts"]]

    def test_every_exit_writes_its_record_beside_the_ledger(self):
        self.assertEqual(self.run_cli(), 0)
        record, = self.exits()
        self.assertEqual((record["exit"], record["timed_out"], record["charge"]), (0, False, 0.0316))
        self.assertEqual(record["usage"], {"input": 2000, "output": 4000, "cacheRead": 8000, "cacheWrite": 0})
        self.assertEqual(record["models"], [glm_runner.default_model("glm")])
        self.assertRegex(record["ended"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(record["attempt"], next(iter(json.loads(self.ledger.read_text())["attempts"])))
        # An agent that fails, a timeout and a runner error each record how they ended.
        self.assertEqual(self.run_cli(mode="fail"), 1)
        self.assertEqual(self.run_cli("--timeout", "1", mode="sleep"), 4)
        timed_out_attempt = self.totals()["uncertain"][0]
        glm_runner.reconcile(self.ledger, timed_out_attempt, 0.5, "billed")
        with mock.patch.object(glm_runner, "run_omp", side_effect=RuntimeError("launch")):
            with self.assertRaisesRegex(RuntimeError, "launch"):
                glm_runner.run_with_ledger(self.worktree, "reply OK", "https://example.invalid/v1",
                                           glm_runner.default_model("glm"), 10, self.ledger, 100.0, 10.0, "card-x1",
                                           omp=str(self.omp))
        rows = json.loads(self.ledger.read_text())["attempts"]
        error, = self.totals()["uncertain"]
        self.assertEqual(rows[error]["note"], "runner error: RuntimeError")
        failed = next(a for a in rows if rows[a]["note"] == "exit 2")
        failed, timed_out, error = (json.loads(glm_runner.exit_record(self.ledger, a).read_text())
                                    for a in (failed, timed_out_attempt, error))
        self.assertEqual((failed["exit"], failed["timed_out"]), (2, False))
        self.assertEqual((timed_out["exit"], timed_out["timed_out"], timed_out["usage"]), (None, True, None))
        self.assertEqual((error["exit"], error["error"], error["signal"], error["usage"]), (None, "RuntimeError", None, None))
        self.assertEqual(self.totals(), dict(settled=0.5632, reserved=10.0, uncertain=[error["attempt"]]))

    def test_a_stop_signal_ends_the_attempt_through_the_runner(self):
        """SIGTERM once killed the runner where it stood: omp kept running and the reservation stayed
        open. It now ends the attempt, which stops omp, settles the reservation and records the signal."""
        runner = self.start_runner(self.sleeping_omp())
        try:
            self.wait_for(self.seen.exists, "omp never started")
            worker = glm_runner.process_identity(json.loads(self.seen.read_text())["pid"])
            self.assertEqual(self.totals()["reserved"], 10.0)
            runner.send_signal(SIGTERM)
            self.assertEqual(runner.wait(timeout=20), 128 + SIGTERM)
        finally:
            stopped = self.stopped(runner)
        self.assertIn("STOPPED: SIGTERM", stopped)
        self.wait_for(lambda: self.gone(worker), "omp outlived the runner")  # Nothing keeps spending.
        attempt, = self.attempts()
        self.assertEqual(self.attempts()[attempt]["worker"], worker)  # omp was named while it ran.
        self.assertEqual(self.totals(), dict(settled=0.0, reserved=10.0, uncertain=[attempt]))
        self.assertIn("runner stopped by SIGTERM", self.attempts()[attempt]["note"])
        record, = self.exits()
        self.assertEqual((record["signal"], record["error"], record["exit"], record["usage"]),
                         ("SIGTERM", "RunnerStopped", None, None))
        self.assertFalse((self.tmp / "final.txt").exists())

    def test_a_stopped_attempt_settles_with_the_usage_its_events_reported(self):
        """A stop signal once discarded every event omp had written, so the attempt settled with no usage
        to check the provider's bill against. omp writes the event file itself while it runs: the usage
        it reported before the stop settles with the attempt and its exit record."""
        events = self.tmp / "events.jsonl"
        usage = {"input": 1000, "output": 2000, "cacheRead": 4000, "cacheWrite": 0}
        script = self.tmp / "omp-report-then-sleep"
        event = json.dumps({"type": "message_end", "message": {"role": "assistant", "model": "m", "usage": usage}})
        script.write_text("#!/usr/bin/env python3\nimport json, os, time\nfrom pathlib import Path\n"
                          f"print({event!r}, flush=True)\n"
                          f"Path({str(self.seen)!r}).write_text(json.dumps({{'pid': os.getpid()}}))\n"
                          "time.sleep(600)\n")
        script.chmod(0o755)
        runner, worker = self.start_runner(script, extra=("--events", str(events))), None
        try:
            self.wait_for(self.seen.exists, "omp never reported its usage")
            worker = glm_runner.process_identity(json.loads(self.seen.read_text())["pid"])
            runner.send_signal(SIGTERM)
            self.assertEqual(runner.wait(timeout=20), 128 + SIGTERM)
        finally:
            stopped = self.stopped(runner)
            if worker and glm_runner.liveness(worker) == glm_runner.ALIVE:
                os.kill(worker["pid"], SIGKILL)
        self.assertIn("STOPPED: SIGTERM", stopped)
        self.wait_for(lambda: self.gone(worker), "omp outlived the runner")  # Nothing keeps spending.
        attempt, = self.attempts()
        row = self.attempts()[attempt]
        self.assertEqual((row["state"], row["usage"], row["note"]), ("uncertain", usage, "runner stopped by SIGTERM"))
        record, = self.exits()
        self.assertEqual((record["signal"], record["exit"], record["usage"]), ("SIGTERM", None, usage))

    def reserve_elsewhere(self, ledger, label, *statements):
        """Reserve `label` in another process, run `statements` there (with its `attempt` in scope) and
        exit: its runner is then gone."""
        code = ("import subprocess, sys; from pathlib import Path; sys.path.insert(0, %r); import glm_runner\n"
                "ledger, attempt = Path(sys.argv[1]), glm_runner.reserve(Path(sys.argv[1]), 100, 10, sys.argv[2])\n"
                + "".join(statements)
                + "print(attempt)\n") % str(SCRIPTS_DIR)
        return subprocess.run([sys.executable, "-c", code, str(ledger), label], capture_output=True,
                              text=True, check=True).stdout.strip()

    def test_recover_settles_a_dead_runner_at_its_reserve_and_records_died(self):
        """A runner killed where it stood left its reservation open for good: the ceiling counted it
        and nothing could settle it. `recover` books an unknown charge at the reserve (R61/R68) once
        its runner and the worker it named are both gone."""
        dead = self.reserve_elsewhere(self.ledger, "dead-holder", NAMED_GONE_WORKER)
        # A runner that settled its attempt as uncertain and died before writing its exit record.
        live = glm_runner.reserve(self.ledger, 100, 10, "live-holder")
        unfinished = self.reserve_elsewhere(
            self.ledger, "unfinished-holder",
            "glm_runner.settle(ledger, attempt, None, None, note='runner error: SystemExit')\n", NAMED_GONE_WORKER)
        self.assertEqual(self.totals(), dict(settled=0.0, reserved=30.0, uncertain=[unfinished]))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(glm_runner.main(["recover", "--ledger", str(self.ledger)]), 0)
        self.assertEqual(sorted(out.getvalue().splitlines()), sorted([
            f"RECOVERED dead-holder ({dead}) settled at its reserve, USD 10.00",
            f"RECOVERED unfinished-holder ({unfinished}) settled at its reserve, USD 10.00"]))
        rows = json.loads(self.ledger.read_text())["attempts"]
        for attempt in (dead, unfinished):
            self.assertEqual((rows[attempt]["state"], rows[attempt]["charge"]), ("settled", 10.0))
            self.assertIn("reconciled at the reserve (R61/R68)", rows[attempt]["note"])
            record = json.loads(glm_runner.exit_record(self.ledger, attempt).read_text())
            self.assertEqual((record["status"], record["exit"], record["usage"]), ("DIED", None, None))
        # A live runner's reservation is untouched, here and under its own label.
        self.assertEqual(rows[live]["state"], "reserved")
        self.assertEqual(glm_runner.recover_dead(self.ledger, "live-holder"), [])
        self.assertEqual(self.totals(), dict(settled=20.0, reserved=10.0, uncertain=[]))
        self.assertEqual(glm_runner.recover_dead(self.ledger), [])  # Nothing is recovered twice.
        # An attempt that ended as uncertain and said so keeps its charge for the provider's bill.
        self.assertEqual(self.run_cli("--timeout", "1", mode="sleep"), 4)
        timed_out = self.totals()["uncertain"]
        self.assertEqual(glm_runner.recover_dead(self.ledger), [])
        self.assertEqual(self.totals()["uncertain"], timed_out)

    def test_a_killed_runner_leaves_an_orphan_that_recover_never_settles(self):
        """`kill -9` of a runner left omp running, yet `recover` settled its attempt at the reserve and
        the ledger then admitted another attempt beside that live worker."""
        runner, worker = self.start_runner(self.sleeping_omp()), None
        try:
            named = lambda: self.seen.exists() and [a for a in self.attempts().values() if a.get("worker")]
            self.wait_for(named, "omp was never named")
            attempt, row = next((a, r) for a, r in self.attempts().items() if r.get("worker"))
            worker = row["worker"]
            self.assertEqual(worker["pid"], json.loads(self.seen.read_text())["pid"])
            runner.kill()
            self.assertEqual(runner.wait(timeout=5), -SIGKILL)
            self.assertEqual(glm_runner.liveness(worker), glm_runner.ALIVE)  # omp outlived its runner.
            self.assertEqual(glm_runner.attempt_liveness(row), glm_runner.ORPHAN)
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(glm_runner.main(["recover", "--ledger", str(self.ledger)]), 0)
            self.assertEqual(glm_runner.recover_dead(self.ledger), [])
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(err.getvalue().splitlines(), [
                f"ORPHAN card-x1 ({attempt}): runner {row['runner']['pid']} is gone but its worker {worker['pid']} "
                "still runs; stop it, then reconcile it by hand: "
                f"reconcile --attempt {attempt} --charge <USD> --note <bill>"])
            self.assertEqual(self.totals(), dict(settled=0.0, reserved=10.0, uncertain=[]))
            self.assertFalse(glm_runner.exit_record(self.ledger, attempt).exists())
        finally:
            self.stopped(runner)
            if worker and glm_runner.liveness(worker) == glm_runner.ALIVE:
                os.kill(worker["pid"], SIGKILL)
        # The worker gone too, the attempt is dead: settled at its reserve and recorded DIED.
        self.wait_for(lambda: self.gone(worker), "the worker never stopped")
        self.assertEqual(glm_runner.recover_dead(self.ledger), [dict(attempt=attempt, label="card-x1", charge=10.0)])
        record = json.loads(glm_runner.exit_record(self.ledger, attempt).read_text())
        self.assertEqual((record["status"], record["exit"]), ("DIED", None))
        self.assertEqual(self.totals(), dict(settled=10.0, reserved=0.0, uncertain=[]))

    def test_a_runner_killed_before_naming_its_worker_is_unverified_never_recovered(self):
        """`name_worker` commits only after omp is spawned, so a runner killed in that window, as under
        ledger-lock contention, left omp running unnamed and `recover` settled its attempt beside that
        live worker. An unnamed worker cannot be verified gone: the attempt is reported `UNVERIFIED`,
        left open and settled by hand."""
        script = self.tmp / "late-namer.py"
        script.write_text("import sys, time\n"
                          f"sys.path.insert(0, {str(SCRIPTS_DIR)!r})\n"
                          "import glm_runner\n"
                          "name = glm_runner.name_worker\n"
                          "def late(ledger, attempt, worker):\n"
                          "    time.sleep(600)\n"
                          "    name(ledger, attempt, worker)\n"
                          "glm_runner.name_worker = late\n"
                          "sys.exit(glm_runner.main(sys.argv[1:]))\n")
        runner, worker = self.start_runner(self.sleeping_omp(), script=script), None
        try:
            self.wait_for(self.seen.exists, "omp never started")
            worker = glm_runner.process_identity(json.loads(self.seen.read_text())["pid"])
            runner.kill()
            self.assertEqual(runner.wait(timeout=5), -SIGKILL)
            self.assertEqual(glm_runner.liveness(worker), glm_runner.ALIVE)  # omp outlived its runner, unnamed.
            attempt, row = next((a, r) for a, r in self.attempts().items() if r["runner"]["pid"] == runner.pid)
            self.assertNotIn("worker", row)
            self.assertEqual(glm_runner.attempt_liveness(row), glm_runner.UNKNOWN)
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(glm_runner.main(["recover", "--ledger", str(self.ledger)]), 0)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(err.getvalue().splitlines(), [
                f"UNVERIFIED card-x1 ({attempt}): open reserved charge whose runner died before it named its "
                f"worker; reconcile it by hand: reconcile --attempt {attempt} --charge <USD> --note <bill>"])
            self.assertEqual(glm_runner.recover_dead(self.ledger), [])
            self.assertEqual(self.totals(), dict(settled=0.0, reserved=10.0, uncertain=[]))
            # omp stopped later, the attempt stays unnamed: nothing verifies it dead, so it is settled by hand.
            os.kill(worker["pid"], SIGKILL)
            self.wait_for(lambda: self.gone(worker), "omp never stopped")
            self.assertEqual(glm_runner.recover_dead(self.ledger), [])
            glm_runner.reconcile(self.ledger, attempt, 10.0, "omp stopped; booked at the reserve")
            self.assertEqual(self.totals(), dict(settled=10.0, reserved=0.0, uncertain=[]))
        finally:
            self.stopped(runner)
            if worker and glm_runner.liveness(worker) == glm_runner.ALIVE:
                os.kill(worker["pid"], SIGKILL)
        # A runner that reached its exit record without naming a worker launched none that outlived it:
        # the record is written once omp has stopped, so the attempt is not open and is left as it is.
        unlaunched = self.reserve_elsewhere(
            self.ledger, "unlaunched",
            "glm_runner.settle(ledger, attempt, None, None, note='runner error: RuntimeError')\n"
            "glm_runner.write_exit(ledger, attempt, exit=None, error='RuntimeError')\n")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(glm_runner.main(["recover", "--ledger", str(self.ledger)]), 0)
        self.assertEqual((out.getvalue(), err.getvalue()), ("", ""))
        self.assertEqual(self.attempts()[unlaunched]["state"], "uncertain")

    def test_an_unreadable_process_or_one_from_another_host_is_unverified_never_dead(self):
        """A /proc read error once read as a dead runner, and so did a runner from another host
        whose process was alive there. Both are unknown: never settled, named for a hand reconcile."""
        denied = self.reserve_elsewhere(self.ledger, "denied-holder", NAMED_GONE_WORKER)
        elsewhere = self.reserve_elsewhere(self.ledger, "far-holder")
        legacy = self.reserve_elsewhere(self.ledger, "legacy-holder")
        rows = self.attempts()
        rows[elsewhere]["runner"]["host"] = "far-host pid:[4026531836]"
        del rows[legacy]["runner"]["host"]  # A reservation from before a runner named its host.
        self.ledger.write_text(json.dumps({"attempts": rows}))
        hand = "reconcile --attempt {} --charge <USD> --note <bill>"
        with mock.patch.object(glm_runner, "process_state", side_effect=PermissionError("denied")):
            self.assertEqual(glm_runner.liveness(glm_runner.runner_identity()), glm_runner.UNKNOWN)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(glm_runner.recover_command(self.ledger), 0)
        self.assertEqual(sorted(err.getvalue().splitlines()), sorted([
            f"UNVERIFIED denied-holder ({denied}): open reserved charge whose runner or worker cannot be read "
            f"on this host; reconcile it by hand: " + hand.format(denied),
            f"UNVERIFIED far-holder ({elsewhere}): open reserved charge whose runner is on far-host pid:[4026531836]; "
            f"reconcile it by hand: " + hand.format(elsewhere),
            f"UNVERIFIED legacy-holder ({legacy}): open reserved charge with no runner identity; "
            f"reconcile it by hand: " + hand.format(legacy)]))
        self.assertEqual(self.totals()["reserved"], 30.0)  # None was settled, here or on the far host.
        # Readable again, the local one is dead; the far one stays for its own host.
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(glm_runner.recover_command(self.ledger), 0)
        self.assertEqual(out.getvalue(), f"RECOVERED denied-holder ({denied}) settled at its reserve, USD 10.00\n")
        self.assertIn(f"UNVERIFIED far-holder ({elsewhere})", err.getvalue())
        self.assertEqual([self.attempts()[a]["state"] for a in (elsewhere, legacy)], ["reserved", "reserved"])

    def test_a_zombie_is_gone_and_a_later_process_with_the_same_number_is_not_the_runner(self):
        me = glm_runner.runner_identity()
        for other in (dict(me, host="elsewhere"), {"pid": me["pid"], "started": me["started"]},  # Before hosts were named.
                      dict(me, pid=True), dict(me, started=""), {"pid": me["pid"], "host": me["host"]}, None):
            with self.subTest(other=other):
                self.assertEqual(glm_runner.liveness(other), glm_runner.UNKNOWN)
        # Another process with the same number: its start time differs, so it is not the named one.
        later = me["started"][:-1] + ("0" if me["started"][-1] != "0" else "1")
        self.assertEqual(glm_runner.liveness(dict(me, started=later)), glm_runner.GONE)
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        self.addCleanup(child.wait)
        zombie = glm_runner.process_identity(child.pid)
        self.wait_for(lambda: glm_runner.process_state(child.pid)[1] == "Z", "the child was never a zombie")
        self.assertEqual(glm_runner.liveness(zombie), glm_runner.GONE)  # Exited, not yet reaped.
        child.wait()
        self.assertEqual(glm_runner.liveness(zombie), glm_runner.GONE)

    def test_a_no_hup_runner_keeps_its_attempt_through_a_hangup(self):
        """Under `nohup` the runner replaced the inherited SIGHUP ignore with its stop handler: a
        hangup ended the attempt with exit 129 and an uncertain charge. A runner started as usual
        still ends the attempt through a hangup, omp included."""
        hung = self.tmp / "seen-nohup"
        plain_seen = self.tmp / "seen-plain"
        nohup = self.start_runner(self.sleeping_omp(hung), label="card-nohup", prefix=("nohup",))
        ordinary = self.start_runner(self.sleeping_omp(plain_seen), label="card-plain")
        workers = set()
        try:
            self.wait_for(lambda: hung.exists() and plain_seen.exists(), "omp never started")
            workers = [glm_runner.process_identity(json.loads(seen.read_text())["pid"]) for seen in (hung, plain_seen)]
            nohup.send_signal(SIGHUP)
            time.sleep(1)
            self.assertIsNone(nohup.poll())  # The attempt outlived the hangup.
            nohup.send_signal(SIGTERM)
            self.assertEqual(nohup.wait(timeout=20), 128 + SIGTERM)
            ordinary.send_signal(SIGHUP)
            self.assertEqual(ordinary.wait(timeout=20), 128 + SIGHUP)
        finally:
            nohup_err, plain_err = self.stopped(nohup), self.stopped(ordinary)
            for worker in workers:
                if glm_runner.liveness(worker) == glm_runner.ALIVE:
                    os.kill(worker["pid"], SIGKILL)
        self.assertIn("STOPPED: SIGTERM", nohup_err)
        self.assertIn("STOPPED: SIGHUP", plain_err)
        self.wait_for(lambda: all(self.gone(w) for w in workers), "omp outlived a stopped runner")
        self.assertEqual({json.loads(glm_runner.exit_record(self.ledger, a).read_text())["signal"]
                          for a in self.attempts()}, {"SIGTERM", "SIGHUP"})
        self.assertEqual(self.totals(), dict(settled=0.0, reserved=20.0, uncertain=sorted(self.attempts())))

    def gated_omp(self, gate, worker):
        """A fake omp that needs nothing from this test's process, for a runner started as a real child
        process (which inherits none of the patches): it names its PID in `worker`, waits for `gate`
        and then succeeds."""
        script = self.tmp / "omp-gated"
        script.write_text("#!/usr/bin/env python3\nimport json, os, time\nfrom pathlib import Path\n"
                          "agent = Path(os.environ['PI_CODING_AGENT_DIR'])\n"
                          "provider, = json.loads((agent / 'models.yml').read_text())['providers'].values()\n"
                          f"Path({str(worker)!r}).write_text(str(os.getpid()))\n"
                          f"while not Path({str(gate)!r}).exists():\n"
                          "    time.sleep(0.05)\n"
                          "usage = {'input': 1000, 'output': 2000, 'cacheRead': 4000, 'cacheWrite': 0}\n"
                          "msg = {'role': 'assistant', 'model': provider['models'][0]['id'],\n"
                          "       'content': [{'type': 'text', 'text': 'COMMIT a.txt'}], 'usage': usage}\n"
                          "print(json.dumps({'type': 'session', 'id': 's'}))\n"
                          "print(json.dumps({'type': 'message_end', 'message': msg}))\n")
        script.chmod(0o755)
        return script

    def detached(self, omp, label):
        """The arguments of one `run ... --detach` of the fake `omp`, and the files its gate and worker name."""
        gate, worker = self.tmp / f"gate-{label}", self.tmp / f"worker-{label}.json"
        return gate, worker, ["run", "--worktree", str(self.worktree), "--prompt-file", str(self.prompt),
                              "--ledger", str(self.ledger), "--ceiling", "100", "--label", label,
                              "--output", str(self.tmp / f"final-{label}.txt"), "--omp", str(omp),
                              "--timeout", "60", "--detach"]

    def stop_detached(self, pid, worker):
        """End a detached runner under test and its worker when a failed assertion left them running."""
        def stop():
            pids = [pid] + ([int(worker.read_text())] if worker.exists() else [])
            for p in pids:
                if p and glm_runner.liveness(glm_runner.process_identity(p)) == glm_runner.ALIVE:
                    os.kill(p, SIGKILL)
        self.addCleanup(stop)

    def assert_detached(self, line, label):
        """The one line a `--detach` command prints: the runner's PID and its log beside the ledger."""
        launched = json.loads(line)
        self.assertEqual(set(launched), {"detached", "pid", "log"})
        self.assertIs(launched["detached"], True)
        self.assertEqual(Path(launched["log"]).parent,
                         (self.ledger.with_name(self.ledger.name + ".logs")).resolve())
        self.stop_detached(launched["pid"], self.tmp / f"worker-{label}.json")
        return launched

    def settled_detached(self, launched, label):
        """Wait for the detached attempt to end, and check it left what any attempt leaves: a settled charge,
        an exit record, its final message and the run's summary in its log."""
        attempt, = [a for a, row in self.attempts().items() if row["label"] == label]
        self.wait_for(lambda: glm_runner.exit_record(self.ledger, attempt).exists(), "no exit record")
        row = self.attempts()[attempt]
        self.assertEqual((row["state"], row["charge"]), ("settled", 0.0158))
        record = json.loads(glm_runner.exit_record(self.ledger, attempt).read_text())
        self.assertEqual((record["attempt"], record["exit"], record["timed_out"]), (attempt, 0, False))
        self.assertEqual((self.tmp / f"final-{label}.txt").read_text(), "COMMIT a.txt")
        summary, = [line for line in Path(launched["log"]).read_text().splitlines() if line.startswith("{")]
        self.assertEqual(json.loads(summary)["exit_record"], str(glm_runner.exit_record(self.ledger, attempt)))

    def test_a_detached_run_returns_at_once_and_then_ends_like_any_other_run(self):
        """`--detach` is the launchers' way out of the orchestrator's process tree: the command prints its
        runner's PID and log and exits 0 while the attempt has hardly begun. The run itself then reserves,
        settles and writes its exit record exactly as a foreground one does."""
        gate, worker, argv = self.detached(self.gated_omp(self.tmp / "gate-first", self.tmp / "worker-first.json"),
                                           "first")
        out = subprocess.run([sys.executable, str(SCRIPTS_DIR / "glm_runner.py"), *argv],
                             env=detach_env(), capture_output=True, text=True, timeout=120)
        self.assertEqual((out.returncode, out.stderr), (0, ""))
        self.assertEqual(out.stdout.count("\n"), 1)  # One line, while omp still waits for its gate.
        launched = self.assert_detached(out.stdout, "first")
        self.wait_for(worker.exists, "omp never started under the detached runner")
        attempt, = [a for a, row in self.attempts().items() if row["label"] == "first"]
        row = self.attempts()[attempt]
        self.assertEqual(row["state"], "reserved")
        self.assertEqual(row["runner"]["pid"], launched["pid"])
        self.assertEqual(row["worker"], glm_runner.process_identity(int(worker.read_text())))
        self.assertEqual(glm_runner.liveness(row["runner"]), glm_runner.ALIVE)
        self.assertFalse(glm_runner.exit_record(self.ledger, attempt).exists())
        self.assertFalse((self.tmp / "final-first.txt").exists())
        gate.touch()
        self.settled_detached(launched, "first")
        self.wait_for(lambda: self.gone(row["runner"]), "the detached runner outlived its attempt")

    def test_a_detached_run_starts_its_runner_under_the_interpreters_options(self):
        """A run started as `python3 -B -W ignore glm_runner.py … --detach` from the script's own directory
        starts its runner under the same interpreter options and the script by absolute path, so the runner
        holds from any working directory. Read from the runner's own command line while it runs."""
        gate, worker, argv = self.detached(self.gated_omp(self.tmp / "gate-options", self.tmp / "worker-options.json"),
                                           "options")
        out = subprocess.run([sys.executable, "-B", "-W", "ignore", "glm_runner.py", *argv],
                             cwd=SCRIPTS_DIR, env=detach_env(), capture_output=True, text=True, timeout=120)
        self.assertEqual((out.returncode, out.stderr), (0, ""))
        launched = self.assert_detached(out.stdout, "options")
        self.wait_for(worker.exists, "omp never started under the detached runner")
        command = Path(f"/proc/{launched['pid']}/cmdline").read_bytes().rstrip(b"\0").split(b"\0")
        self.assertEqual(command[1:4], [b"-B", b"-W", b"ignore"])
        self.assertEqual(command[4:], [str(SCRIPTS_DIR / "glm_runner.py").encode(),
                                       *(arg.encode() for arg in argv), b"--detached"])
        gate.touch()
        self.settled_detached(launched, "options")
        runner = next(row["runner"] for row in self.attempts().values() if row["label"] == "options")
        self.wait_for(lambda: self.gone(runner), "the detached runner outlived its attempt")

    def test_a_detached_runner_survives_its_parents_process_group_being_killed(self):
        """A harness ends a tool call by killing the process group that ran it. A runner started with
        `--detach` is in a session of its own: killing that group, with the command that started the
        runner in it, leaves the attempt running, and it settles and records its exit as usual."""
        gate, worker, argv = self.detached(self.gated_omp(self.tmp / "gate-group", self.tmp / "worker-group.json"),
                                           "group")
        # The session leader stands for the orchestrator's shell: it runs the --detach command in its
        # own process group and stays in it afterwards.
        leader = subprocess.Popen([sys.executable, "-c", (
            "import subprocess, sys, time\n"
            f"out = subprocess.run([sys.executable, {str(SCRIPTS_DIR / 'glm_runner.py')!r}, *{argv!r}],\n"
            "                       capture_output=True, text=True)\n"
            "print(out.returncode, out.stdout.strip(), out.stderr.strip(), sep='\\n', flush=True)\n"
            "time.sleep(120)\n")], stdout=subprocess.PIPE, text=True, env=detach_env(),
            start_new_session=True)
        self.addCleanup(leader.kill)
        code, line, err = [leader.stdout.readline().strip() for _ in range(3)]
        self.assertEqual((code, err), ("0", ""))
        launched = self.assert_detached(line, "group")
        self.wait_for(worker.exists, "omp never started under the detached runner")
        self.assertEqual(os.getpgid(leader.pid), leader.pid)
        os.killpg(leader.pid, SIGKILL)
        self.assertEqual(leader.wait(timeout=20), -SIGKILL)
        runner = next(row["runner"] for row in self.attempts().values() if row["label"] == "group")
        self.assertEqual(glm_runner.liveness(runner), glm_runner.ALIVE)
        gate.touch()
        self.settled_detached(launched, "group")
        self.wait_for(lambda: self.gone(runner), "the detached runner outlived its attempt")

    def test_an_open_reservation_without_a_runner_is_left_for_a_hand_reconcile(self):
        """Attempts reserved before a reservation named its runner cannot be judged: `recover`
        settles none of them and names each with the command that settles it by hand."""
        data = {"attempts": {"glm-old": {"label": "old-holder", "state": "reserved", "reserve": 6.0, "started": 1.0}}}
        self.ledger.write_text(json.dumps(data))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(glm_runner.main(["recover", "--ledger", str(self.ledger)]), 0)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue().splitlines(), [
            "UNVERIFIED old-holder (glm-old): open reserved charge with no runner identity; reconcile it by hand: "
            "reconcile --attempt glm-old --charge <USD> --note <bill>"])
        self.assertEqual(json.loads(self.ledger.read_text()), data)
        # `reconcile` now settles a reservation as well as an uncertain charge.
        glm_runner.reconcile(self.ledger, "glm-old", 6.0, "runner died; booked at the reserve")
        self.assertEqual(self.totals(), dict(settled=6.0, reserved=0.0, uncertain=[]))
        with self.assertRaisesRegex(glm_runner.LedgerRefused, "glm-old is settled, not an open charge"):
            glm_runner.reconcile(self.ledger, "glm-old", 0.0, "again")

    def test_concurrent_reservations_never_exceed_ceiling(self):
        admitted, refused = [], []

        def take():
            try:
                admitted.append(glm_runner.reserve(self.ledger, 25.0, 10.0, "c"))
            except glm_runner.LedgerRefused:
                refused.append(1)

        threads = [threading.Thread(target=take) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(len(admitted), 2)
        self.assertEqual(len(refused), 6)
        self.assertEqual(self.totals()["reserved"], 20.0)

    def test_timeout_terminates_worker_process_group_sigterm_then_sigkill(self):
        """TOOL-FAULT #7931478388: timeout must run omp in its own process group and killpg
        (SIGTERM -> grace -> SIGKILL) so child/grandchild processes like pytest never outlive it."""
        pids_path = self.tmp / "pgroup-pids.json"
        graceful_ready = self.tmp / "graceful-ready"
        stubborn_ready = self.tmp / "stubborn-ready"
        graceful_marker = self.tmp / "graceful-sigterm.txt"
        omp = self.tmp / "omp-pgroup-timeout"
        omp.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "graceful_code = (\n"
            "    'import signal, sys, time; from pathlib import Path\\n'\n"
            f"    'def h(_s, _f): Path({json.dumps(str(graceful_marker))}).write_text(\"sigterm\"); sys.exit(0)\\n'\n"
            "    'signal.signal(signal.SIGTERM, h)\\n'\n"
            f"    'Path({json.dumps(str(graceful_ready))}).touch()\\n'\n"
            "    'time.sleep(600)\\n'\n"
            ")\n"
            "stubborn_code = (\n"
            "    'import signal, time; from pathlib import Path\\n'\n"
            "    'signal.signal(signal.SIGTERM, signal.SIG_IGN)\\n'\n"
            f"    'Path({json.dumps(str(stubborn_ready))}).touch()\\n'\n"
            "    'time.sleep(600)\\n'\n"
            ")\n"
            "graceful = subprocess.Popen([sys.executable, '-c', graceful_code], stdin=subprocess.DEVNULL)\n"
            "stubborn = subprocess.Popen([sys.executable, '-c', stubborn_code], stdin=subprocess.DEVNULL)\n"
            f"while not (Path({str(graceful_ready)!r}).exists() and Path({str(stubborn_ready)!r}).exists()):\n"
            "    time.sleep(0.01)\n"
            f"Path({str(pids_path)!r}).write_text(json.dumps({{\n"
            "    'worker': os.getpid(), 'pgid': os.getpgid(0),\n"
            "    'graceful': graceful.pid, 'stubborn': stubborn.pid,\n"
            "}))\n"
            "time.sleep(600)\n"
        )
        omp.chmod(0o755)

        def cleanup():
            if not pids_path.exists():
                return
            info = json.loads(pids_path.read_text())
            for key in ("worker", "graceful", "stubborn"):
                with contextlib.suppress(ProcessLookupError):
                    os.kill(info[key], SIGKILL)

        self.addCleanup(cleanup)
        with mock.patch.object(glm_runner, "DEFAULT_TERMINATE_GRACE", 0.3):
            result = glm_runner.run_omp(
                self.worktree, "do the card", "https://example.invalid/v1",
                "zai-org/GLM-5.4", timeout=2, omp=str(omp))
        self.assertTrue(result.timed_out)
        self.assertIsNone(result.exit_code)
        self.assertIsNone(result.charge)
        info = json.loads(pids_path.read_text())
        self.assertEqual(info["pgid"], info["worker"])
        self.assertNotEqual(info["pgid"], os.getpgid(0))
        self.assertTrue(graceful_marker.exists(), "SIGTERM must be delivered before SIGKILL escalation")
        self.assertEqual(graceful_marker.read_text(), "sigterm")
        with self.assertRaises(ProcessLookupError):
            os.killpg(info["pgid"], 0)

    def test_normal_exit_reaps_surviving_grandchild_in_worker_process_group(self):
        """A worker that exits normally while leaving a background grandchild in its process group
        must still have that process group reaped before run_omp returns."""
        child_path = self.tmp / "exit-grandchild.json"
        child_ready = self.tmp / "exit-grandchild-ready"
        omp = self.tmp / "omp-exit-leaks-child"
        omp.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "agent = Path(os.environ['PI_CODING_AGENT_DIR'])\n"
            "provider, = json.loads((agent / 'models.yml').read_text())['providers'].values()\n"
            "model, = provider['models']\n"
            "child_code = (\n"
            "    'import signal, time; from pathlib import Path\\n'\n"
            "    'signal.signal(signal.SIGTERM, signal.SIG_IGN)\\n'\n"
            f"    'Path({json.dumps(str(child_ready))}).touch()\\n'\n"
            "    'time.sleep(600)\\n'\n"
            ")\n"
            "child = subprocess.Popen([sys.executable, '-c', child_code],\n"
            "    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
            f"while not Path({str(child_ready)!r}).exists():\n"
            "    time.sleep(0.01)\n"
            f"Path({str(child_path)!r}).write_text(json.dumps({{'pid': child.pid, 'pgid': os.getpgid(0)}}))\n"
            "usage = {'input': 1000, 'output': 2000, 'cacheRead': 4000, 'cacheWrite': 0}\n"
            "msg = {'role': 'assistant', 'model': model['id'],\n"
            "       'content': [{'type': 'text', 'text': 'OK'}], 'usage': usage}\n"
            "print(json.dumps({'type': 'message_end', 'message': msg}))\n"
        )
        omp.chmod(0o755)

        def cleanup():
            if child_path.exists():
                info = json.loads(child_path.read_text())
                with contextlib.suppress(ProcessLookupError):
                    os.kill(info["pid"], SIGKILL)

        self.addCleanup(cleanup)
        with mock.patch.object(glm_runner, "DEFAULT_TERMINATE_GRACE", 0.2):
            result = glm_runner.run_omp(
                self.worktree, "do the card", "https://example.invalid/v1",
                "zai-org/GLM-5.4", timeout=10, omp=str(omp))
        self.assertEqual((result.exit_code, result.timed_out), (0, False))
        self.assertAlmostEqual(result.charge, 0.0158, places=6)
        info = json.loads(child_path.read_text())
        with self.assertRaises(ProcessLookupError):
            os.killpg(info["pgid"], 0)

    def test_stop_signal_terminates_worker_process_group(self):
        """Stopping the runner with SIGTERM tears down omp and its child processes."""
        pids_path = self.tmp / "stop-pgroup-pids.json"
        omp = self.tmp / "omp-stop-child"
        omp.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)'],\n"
            "    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
            f"Path({str(pids_path)!r}).write_text(json.dumps({{'worker': os.getpid(), 'child': child.pid, 'pgid': os.getpgid(0)}}))\n"
            "time.sleep(600)\n"
        )
        omp.chmod(0o755)
        runner = self.start_runner(omp)
        worker_id = child_id = None
        try:
            self.wait_for(pids_path.exists, "omp and child never started")
            info = json.loads(pids_path.read_text())
            worker_id = glm_runner.process_identity(info["worker"])
            child_id = glm_runner.process_identity(info["child"])
            runner.send_signal(SIGTERM)
            self.assertEqual(runner.wait(timeout=20), 128 + SIGTERM)
        finally:
            self.stopped(runner)
            for identity in (worker_id, child_id):
                if identity and glm_runner.liveness(identity) == glm_runner.ALIVE:
                    with contextlib.suppress(ProcessLookupError):
                        os.kill(identity["pid"], SIGKILL)
        self.wait_for(lambda: self.gone(worker_id) and self.gone(child_id),
                      "worker or child process outlived stopped runner")


if __name__ == "__main__":
    unittest.main()
