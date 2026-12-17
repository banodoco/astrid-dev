"""Focused coverage for the stopped-evidence operator tool. No network, spend or shared state."""
import contextlib
import fcntl
import hashlib
import io
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import glm_runner
import stopped_evidence as evidence

# Captured before any test patches it, so a test can exercise the real helper.
REAL_REVIEWED_HISTORY = glm_runner.reviewed_history


class StoppedEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        self.state.mkdir()
        self.ledger = self.state / "deepseek-flash-ledger.json"
        self.logs = self.root / "logs"
        self.logs.mkdir()
        self.attempt = "deepseek-20261216T000000Z-12345678"
        self.holder = "old-holder"
        self.started = 1234.0
        self.pid = 99999999  # No process has this number, so it reads absent.
        self.ledger.write_text(json.dumps({"attempts": {self.attempt: {
            "label": self.holder, "state": "uncertain", "reserve": 10, "started": self.started}}}))
        self.source = self.logs / "history.json"
        self.source.write_text(f"{self.holder} original process {self.pid}\n")
        self.release = "https://github.com/banodoco/astrid-dev/issues/1#issuecomment-2"
        # A receipt fixture the tool must never touch.
        self.receipt = self.state / "holder-A.json"
        self.receipt.write_text(json.dumps({"holder": "holder-A", "status": "RECONCILE"}))
        self.spec = {
            "version": 1,
            "ledger": str(self.ledger),
            "output": "reviewed.json",
            "attempts": [{
                "attempt": self.attempt,
                "holder": self.holder,
                "started": self.started,
                "pids": [self.pid],
                "evidence": [{"kind": "file", "path": str(self.source),
                              "sha256": hashlib.sha256(self.source.read_bytes()).hexdigest()}],
                "release": self.release,
            }],
        }
        self.spec_path = self.root / "spec.json"
        self.write_spec()
        self.stub(glm_runner, "reviewed_release", True)
        self.stub(glm_runner, "reviewed_history", True)
        self.stub(evidence, "live_omp_processes", [])

    def stub(self, obj, name, result=None, **kw):
        return self.enterContext(patch.object(obj, name, return_value=result, **kw))

    def write_spec(self, spec=None):
        self.spec_path.write_text(json.dumps(self.spec if spec is None else spec))

    def attempt_spec(self, **overrides):
        item = dict(self.spec["attempts"][0], **overrides)
        return dict(self.spec, attempts=[item])

    def destination(self):
        return self.state / "stopped-evidence" / "reviewed.json"

    def test_success_writes_one_digestible_record(self):
        result = evidence.establish(self.spec_path)
        path = Path(result["path"])
        self.assertTrue(path.is_file())
        self.assertEqual(path.parent.resolve(), (self.state / "stopped-evidence").resolve())
        self.assertEqual(result["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(result["attempts"], [self.attempt])
        self.assertEqual(oct(path.stat().st_mode & 0o777), oct(0o600))
        raw = path.read_bytes()
        self.assertLessEqual(len(raw), evidence.MAX_RECORD)
        doc = json.loads(raw)
        self.assertEqual(doc["version"], 1)
        self.assertEqual(doc["host"], glm_runner._host())
        self.assertEqual(doc["boot_id"], glm_runner._boot_id())
        self.assertTrue(doc["no_live_omp_observed"])
        self.assertIsInstance(doc["checked_at"], float)
        self.assertEqual(doc["provenance"]["spec_sha256"], hashlib.sha256(self.spec_path.read_bytes()).hexdigest())
        entry = doc["attempts"][self.attempt]
        self.assertEqual(entry["label"], self.holder)
        self.assertEqual(entry["started"], self.started)
        self.assertEqual(entry["pids"], [self.pid])
        self.assertEqual(entry["release"], self.release)
        self.assertEqual(entry["evidence"], self.spec["attempts"][0]["evidence"])

    def test_default_output_name_is_stable_and_a_second_run_refuses(self):
        spec = {k: v for k, v in self.spec.items() if k != "output"}
        self.write_spec(spec)
        first = evidence.establish(self.spec_path)
        self.assertTrue(Path(first["path"]).name.startswith("stopped-evidence-"))
        with self.assertRaises(evidence.EvidenceRefused):
            evidence.establish(self.spec_path)

    def test_wrong_holder_is_refused(self):
        self.write_spec(self.attempt_spec(holder="someone-else"))
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("held by", str(caught.exception))
        self.assertFalse(self.destination().exists())

    def test_wrong_source_is_refused(self):
        self.stub(glm_runner, "reviewed_history", False)
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("pinned history", str(caught.exception))
        self.assertFalse(self.destination().exists())

    def test_wrong_hash_is_refused_by_the_real_history_check(self):
        # The real helper compares the pinned digest against the bytes on disk.
        self.enterContext(patch.object(glm_runner, "reviewed_history", REAL_REVIEWED_HISTORY))
        item = dict(self.spec["attempts"][0])
        item["evidence"] = [dict(item["evidence"][0], sha256="0" * 64)]
        self.write_spec(dict(self.spec, attempts=[item]))
        with self.assertRaises(evidence.EvidenceRefused):
            evidence.establish(self.spec_path)
        self.assertFalse(self.destination().exists())
        # The same specification with the true digest is accepted.
        self.write_spec(self.spec)
        self.assertTrue(Path(evidence.establish(self.spec_path)["path"]).is_file())

    def test_missing_or_active_pid_is_refused(self):
        self.write_spec(self.attempt_spec(pids=[]))
        with self.assertRaises(evidence.EvidenceRefused):
            evidence.establish(self.spec_path)
        self.write_spec(self.attempt_spec(pids=[os.getpid()]))
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("is live", str(caught.exception))
        self.assertFalse(self.destination().exists())

    def test_live_orphan_is_refused(self):
        # The runner is gone but the worker it launched still runs: not a historical stop.
        row = {"label": self.holder, "state": "uncertain", "reserve": 10, "started": self.started,
               "runner": {"pid": self.pid, "started": "boot:1", "host": glm_runner._host()},
               "worker": glm_runner.process_identity(os.getpid())}
        self.ledger.write_text(json.dumps({"attempts": {self.attempt: row}}))
        self.assertEqual(glm_runner.open_attempts(json.loads(self.ledger.read_text()), self.ledger),
                         {self.attempt: glm_runner.ORPHAN})
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("orphan", str(caught.exception))
        self.assertFalse(self.destination().exists())

    def test_wrong_or_changed_ledger_is_refused(self):
        self.write_spec(self.attempt_spec(started=9999.0))
        with self.assertRaises(evidence.EvidenceRefused):
            evidence.establish(self.spec_path)
        self.write_spec(self.attempt_spec(attempt="deepseek-other"))
        with self.assertRaises(evidence.EvidenceRefused):
            evidence.establish(self.spec_path)
        settled = json.loads(self.ledger.read_text())
        settled["attempts"][self.attempt]["state"] = "settled"
        self.ledger.write_text(json.dumps(settled))
        self.write_spec()
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("not an uncertain charge", str(caught.exception))
        self.assertFalse(self.destination().exists())

    def test_uncertain_charge_and_receipt_are_preserved(self):
        before_ledger = self.ledger.read_bytes()
        before_receipt = self.receipt.read_bytes()
        evidence.establish(self.spec_path)
        self.assertEqual(self.ledger.read_bytes(), before_ledger)
        self.assertEqual(self.receipt.read_bytes(), before_receipt)
        self.assertFalse((self.state / "deepseek-flash-ledger.json.exits").exists())
        self.assertEqual(json.loads(self.ledger.read_text())["attempts"][self.attempt]["state"], "uncertain")
        self.assertFalse((self.state / "deepseek-flash-ledger.json.tmp").exists())

    def test_pre_existing_destination_is_refused_and_kept(self):
        self.destination().parent.mkdir(parents=True)
        self.destination().write_text("keep me")
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("overwrite", str(caught.exception))
        self.assertEqual(self.destination().read_text(), "keep me")

    def test_lock_contention_is_refused_in_order(self):
        for name in ("scheduler.lock", "admission.lock", "deepseek-flash-ledger.json.lock"):
            with (self.state / name).open("a") as handle:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with self.assertRaises(evidence.EvidenceRefused) as caught:
                    evidence.establish(self.spec_path)
                self.assertIn(name, str(caught.exception))
                self.assertFalse(self.destination().exists())
                fcntl.flock(handle, fcntl.LOCK_UN)

    def test_partial_write_leaves_no_destination_or_temporary(self):
        with patch.object(evidence.os, "fsync", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                evidence.establish(self.spec_path)
        directory = self.state / "stopped-evidence"
        self.assertFalse(self.destination().exists())
        self.assertEqual([p.name for p in directory.iterdir()], [])

    def test_live_omp_client_or_daemon_is_refused(self):
        self.stub(evidence, "live_omp_processes", [4242])
        with self.assertRaises(evidence.EvidenceRefused) as caught:
            evidence.establish(self.spec_path)
        self.assertIn("live omp", str(caught.exception))
        self.assertFalse(self.destination().exists())

    def test_verified_historical_stop_accepts_the_record_and_rejects_tampering(self):
        result = evidence.establish(self.spec_path)
        row = json.loads(self.ledger.read_text())["attempts"][self.attempt]
        proof = {"path": result["path"], "sha256": result["sha256"]}
        self.assertTrue(glm_runner.verified_historical_stop(self.ledger, self.attempt, row, proof))
        # A changed digest, a changed boot, and a live recorded pid are each rejected.
        self.assertFalse(glm_runner.verified_historical_stop(
            self.ledger, self.attempt, row, {"path": result["path"], "sha256": "0" * 64}))
        with patch.object(glm_runner, "_boot_id", return_value="other-boot"):
            self.assertFalse(glm_runner.verified_historical_stop(self.ledger, self.attempt, row, proof))
        with patch.object(glm_runner, "process_state", return_value=("boot:1", "R")):
            self.assertFalse(glm_runner.verified_historical_stop(self.ledger, self.attempt, row, proof))

    def test_specification_shape_is_validated(self):
        for bad in ({"version": 2, "ledger": str(self.ledger), "attempts": [{}]},
                    {"version": 1, "ledger": "relative.json", "attempts": [{}]},
                    {"version": 1, "ledger": str(self.ledger), "attempts": []},
                    {"version": 1, "ledger": str(self.ledger), "attempts": [], "extra": 1},
                    {"version": 1, "ledger": str(self.ledger), "output": "../escape.json",
                     "attempts": [self.spec["attempts"][0]]},
                    {"version": 1, "ledger": str(self.ledger),
                     "attempts": [dict(self.spec["attempts"][0], pids=[True])]}):
            self.write_spec(bad)
            with self.assertRaises(evidence.EvidenceRefused):
                evidence.establish(self.spec_path)
        self.assertFalse(self.destination().exists())

    def test_cli_reports_the_override_and_refuses_cleanly(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(evidence.main(["--spec", str(self.spec_path)]), 0)
        printed = json.loads(out.getvalue())
        self.assertEqual(printed["sha256"], hashlib.sha256(self.destination().read_bytes()).hexdigest())
        self.assertEqual(printed["path"], str(self.destination()))
        self.write_spec(self.attempt_spec(holder="someone-else"))
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(evidence.main(["--spec", str(self.spec_path)]), 1)
        self.assertIn("refused", err.getvalue())


class ProcessScanTests(unittest.TestCase):
    def test_ignores_zombies_but_detects_client_and_bun_daemon(self):
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp)
            for pid, comm, argv in [(101, 'omp', b'omp\0'),
                                    (102, 'omp', b'omp\0-p\0'),
                                    (103, 'bun', b'bun\0/path/cli.js\0__omp_worker_daemon\0'),
                                    (104, 'python', b'python\0other.py\0')]:
                folder = table / str(pid)
                folder.mkdir()
                (folder / 'comm').write_text(comm)
                (folder / 'cmdline').write_bytes(argv)
            states = {101: ('old', 'Z'), 102: ('new', 'S'), 103: ('new', 'S'), 104: ('new', 'S')}
            with patch.object(glm_runner, 'process_state', side_effect=lambda pid: states[pid]):
                self.assertEqual(evidence.live_omp_processes(table), [102, 103])


if __name__ == "__main__":
    unittest.main()
