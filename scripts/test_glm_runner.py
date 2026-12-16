#!/usr/bin/env python3
"""Tests for scripts/glm_runner.py (no network: omp is a local fake)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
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
assert cfg["providers"]["modal-glm"]["apiKey"] == "MODAL_PROXY_TOKEN"
Path(os.environ["FAKE_SEEN"]).write_text(json.dumps({
    "argv": sys.argv[1:], "home": os.environ["HOME"], "keys": sorted(os.environ)}))
if mode == "sleep":
    time.sleep(30)
usage = {"input": 1000, "output": 2000, "cacheRead": 4000, "cacheWrite": 0}
def end(text, usage):
    msg = {"role": "assistant", "model": "glm-test", "content": [{"type": "text", "text": text}]}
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
provider = cfg["providers"]["modal-deepseek-flash"]
assert provider["apiKey"] == "MODAL_PROXY_TOKEN"
assert provider["models"][0]["name"] == "DeepSeek V4.1 Flash via Modal"
assert provider["models"][0]["id"] == "peteromallet--ep-deepseek-v4-1-flash-server.us-west.modal.direct"
Path(os.environ["FAKE_SEEN"]).write_text(json.dumps({
    "argv": sys.argv[1:], "home": os.environ["HOME"], "keys": sorted(os.environ)}))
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
        model = "glm-test" if route == "glm" else glm_runner.DEEPSEEK_FLASH_MODEL_ID
        omp = self.omp if route == "glm" else self.omp_ds
        return glm_runner.main([
            "run", "--worktree", str(self.worktree), "--prompt-file", str(self.prompt),
            "--ledger", str(self.ledger), "--ceiling", str(ceiling), "--label", "card-x1",
            "--output", str(self.tmp / "final.txt"), "--base-url", "https://example.invalid/v1",
            "--route", route, "--model", model, "--omp", str(omp), *extra])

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
        self.assertIn("modal-glm/glm-test", seen["argv"])
        self.assertFalse(Path(seen["home"]).exists(), "isolated HOME is removed")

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
        self.assertIn(f"modal-deepseek-flash/{glm_runner.DEEPSEEK_FLASH_MODEL_ID}", seen["argv"])
        attempt, = json.loads(self.ledger.read_text())["attempts"]
        self.assertTrue(attempt.startswith("deepseek-"), attempt)
        self.assertEqual((self.tmp / "final.txt").read_text(), "OK")

    def test_missing_token_fails_closed_before_launch(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("MODAL_PROXY_TOKEN", None)
            with self.assertRaisesRegex(RuntimeError, "MODAL_PROXY_TOKEN must be set"):
                glm_runner.run_omp(self.worktree, "reply OK", "https://example.invalid/v1",
                                   glm_runner.DEEPSEEK_FLASH_MODEL_ID, 10,
                                   omp=str(self.omp_ds), route="deepseek-flash")
        self.assertFalse(self.seen.exists())

    def test_missing_token_reserves_nothing_and_next_attempt_runs(self):
        def attempt():
            return glm_runner.run_with_ledger(
                self.worktree, "reply OK", "https://example.invalid/v1",
                glm_runner.DEEPSEEK_FLASH_MODEL_ID, 10, self.ledger, 100.0, 10.0, "card-x1",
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
