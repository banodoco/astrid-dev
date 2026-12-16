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

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import glm_runner  # noqa: E402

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
sys.exit(2 if mode == "fail" else 0)
"""

FAKE_OMP_DEEPSEEK = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
agent = Path(os.environ["PI_CODING_AGENT_DIR"])
cfg = json.loads((agent / "models.yml").read_text())
provider = cfg["providers"]["modal-deepseek"]
assert provider["apiKey"] == "MODAL_PROXY_TOKEN"
assert provider["models"][0]["name"] == "DeepSeek V4.1 Flash 1214 (Modal)"
assert provider["models"][0]["id"] == "deepseek-ai/DeepSeek-V4.1-Flash-1214"
Path(os.environ["FAKE_SEEN"]).write_text(json.dumps({
    "config": cfg, "argv": sys.argv[1:], "home": os.environ["HOME"], "keys": sorted(os.environ)}))
usage = {"input": 1000, "output": 2000, "cacheRead": 4000, "cacheWrite": 0}
msg = {"role": "assistant", "model": provider["models"][0]["id"],
       "content": [{"type": "text", "text": "OK"}], "usage": usage}
print(json.dumps({"type": "message_end", "message": msg}))
"""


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
        events = self.tmp / "events.jsonl"
        outcome = []
        def run():
            outcome.append(self.run_cli("--timeout", "2", "--events", str(events), mode="sleep"))
        worker = threading.Thread(target=run)
        worker.start()
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline and (not events.exists() or not events.read_text()):
            time.sleep(0.02)
        self.assertTrue(worker.is_alive(), "the event must be visible while the child is still running")
        self.assertEqual(json.loads(events.read_text())["id"], "partial")
        worker.join(timeout=5)
        self.assertFalse(worker.is_alive())
        self.assertEqual(outcome, [4])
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

    def test_deepseek_route_settles_at_provisional_glm_rates(self):
        self.assertEqual(self.run_cli(route="deepseek-flash"), 0)
        # One message: (1000+4000) input at the provisional 1.40/M + 2000 output at 4.40/M.
        self.assertAlmostEqual(self.totals()["settled"], 0.0158, places=6)
        seen = json.loads(self.seen.read_text())
        self.assertIn(f"modal-deepseek/{glm_runner.MANAGED_DEEPSEEK_MODEL}", seen["argv"])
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


if __name__ == "__main__":
    unittest.main()
