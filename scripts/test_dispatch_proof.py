"""One product writer, disposable receipts, a simulated board and Actions."""
import hashlib
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch

import task_dispatch as d
import test_ember_runner


class HostedProofTests(unittest.TestCase):
    def stub(self, obj, name, value=None, **options):
        mock = patch.object(obj, name, return_value=value, **options)
        self.addCleanup(mock.stop)
        return mock.start()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=home/"state", execute=home/"permit", plan=125, lane=None,
                                    base_dir=home, limit=1, muse_cli_login=True)
        self.now = datetime(2026, 12, 12, 14, 31, tzinfo=timezone.utc)
        clock = self.stub(d, "datetime")
        clock.now.side_effect = lambda tz: self.now
        clock.fromisoformat = datetime.fromisoformat
        fixture = test_ember_runner.EmberRunnerTests()
        s = self.spec = fixture._spec(repo="banodoco/astrid-agent", proof="tests/test_inputs.py")
        self.base, self.head = "a"*40, "b"*40
        self.key = f"{s.plan}/{s.card}"
        self.holder = f"{s.lane}-{s.plan}-{s.card}-e1"
        grant = dict(repo=s.repo, paths=["src"], claims_left="none")
        self.permit = dict(session="deploy", brief_sha256=hashlib.sha256(b"").hexdigest(), activation="approved",
                           expires="2099-01-01T00:00:00Z", cards={self.key: grant})
        self.args.execute.write_text(json.dumps(self.permit))
        self.job = d.Job(s, self.holder, "muse", d.runner.DEFAULT_MODEL, None, ("src",), self.base,
                         authority=d.proof_authority(self.permit, s))
        self.report = dict(lane=s.lane, mode="programmatic", session="deploy",
                           brief_sha256=self.permit["brief_sha256"], attention=[], holds=[], candidates=[])
        self.stub(d, "current")
        self.command = self.stub(d, "command", "")
        self.claim = self.stub(d, "claim", "progress")
        self.ack = self.stub(d, "acknowledge")
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(self.report, holds=[], candidates=(
            [] if self.claim.called else [(s.plan, s.card, "EMBER")])))
        self.stub(d, "prepare", side_effect=lambda *a: self.job)
        self.stub(d, "free_window")
        self.remote = self.stub(d, "remote_base", self.base)
        self.stub(d.runner, "load_card_spec", s)
        self.stub(d, "reservation", (SimpleNamespace(workspace=None, number=125), {}))
        self.stub(d.dev, "_dev_deployer_plan", True)
        self.task = SimpleNamespace(progress="holder: " + self.holder)
        self.stub(d.dev, "_dev_task_row", self.task)
        self.stub(d.dev, "_dev_board_run", s.run_id)
        self.stub(d.dev, "_dev_done_cards", set())
        self.stub(d.dev, "_dev_role_ids", {s.orchestrator})
        self.stub(d.dev, "_dev_check_dependencies")
        self.comments = [
            dict(id=1, body=f"type: STATUS\n\n<!-- otto:plan:125:task:{s.card}:holder:{self.holder} -->"),
            dict(id=2, body=f"type: ACK\nreply_to: 1\n\nchat: ember:{self.holder}\nbase: {self.base}"),
        ]
        self.stub(d.dev, "_dev_comments", self.comments)
        self.worker = self.stub(d.runner, "run_card", side_effect=self.author)
        self.run = fixture._product_run(self.head, run_attempt=1, status="queued", conclusion=None)
        self.job_data = dict(run_id=self.run["id"], name="proof", run_attempt=1, head_sha=self.head,
                             status="completed", conclusion="success")
        self.dispatches = []
        self.api = self.stub(d.runner, "_proof_api", side_effect=self.hosted)
        self.post = self.stub(d.runner, "_run", side_effect=self.comment)

    def receipt(self):
        return d.receipts(self.args.state_dir)[0]

    def author(self, on_start, before_push, focused_handoff, **kwargs):
        on_start(self.base)
        self.now += timedelta(minutes=36)
        before_push()
        return focused_handoff(self.base, self.head, self.spec.proof, self.args.base_dir/"worktree")

    def hosted(self, repo, endpoint, deadline, *, payload=None):
        row = self.receipt()
        if endpoint.endswith("/dispatches"):
            self.assertEqual((row["status"], row["head_sha"], row["holder"]),
                             ("DISPATCHING", self.head, self.holder))
            self.dispatches.append(payload)
            return {"workflow_run_id": self.run["id"]}
        self.assertEqual((row["status"], row["run_id"]), ("PROOF_PENDING", self.run["id"]))
        if endpoint == "actions/runs/99901":
            return self.run
        self.assertEqual(endpoint, "actions/runs/99901/attempts/1/jobs?per_page=100")
        return {"total_count": 1, "jobs": [self.job_data]}

    def comment(self, cmd, input_text, **kwargs):
        self.assertEqual(self.receipt()["status"], "PUBLISHING")
        self.assertEqual(cmd[:3], ["gh", "issue", "comment"])
        self.comments.append(dict(id=3, body=input_text))
        return SimpleNamespace(stdout=self.spec.board_url + "#issuecomment-3")

    def start(self):
        result, = d.tick(self.args)["results"]
        self.assertEqual(result["status"], "PROOF_PENDING", result)
        self.run.update(status="completed", conclusion="success")
        return result

    def test_minute_36_dispatch_minute_45_active_minute_53_success(self):
        result = self.start()
        self.assertEqual(datetime.fromisoformat(result["proof_deadline"]), self.now + d.PROOF_WINDOW)
        self.now += timedelta(minutes=9)
        self.run.update(status="in_progress", conclusion=None)
        self.assertEqual(d.tick(self.args)["proofs"][0]["proof_state"], "active")
        self.post.assert_not_called()
        self.now += timedelta(minutes=8)
        self.run.update(status="completed", conclusion="success")
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual((self.receipt()["status"], self.receipt()["holder"]), ("READY-PROOF", self.holder))
        self.assertIn("type: READY-PROOF", self.comments[-1]["body"])
        self.assertEqual(self.dispatches, [dict(ref=f"task/{self.key}", inputs={"selectors": self.spec.proof},
                                               return_run_details=True)])
        for action in (self.worker, self.claim, self.ack, self.post):
            action.assert_called_once()

    def test_lost_response_or_interrupted_dispatch_never_repeats(self):
        self.api.side_effect = d.runner.ProofUnavailable("lost response")
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "RECONCILE")
        # A process killed during dispatch leaves the last atomic intent.
        row = dict(self.receipt(), status="DISPATCHING")
        d.save(self.args.state_dir/(self.holder + ".json"), row)
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "RECONCILE")
        self.api.assert_called_once()
        self.post.assert_not_called()

    def test_unavailable_then_overdue_preserves_url_without_worker_block(self):
        initial = self.start()
        self.api.side_effect = d.runner.ProofUnavailable("offline")
        d.tick(self.args)
        self.assertEqual(self.receipt()["proof_state"], "unavailable")
        self.now += d.PROOF_WINDOW
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "RECONCILE")
        self.assertIn(initial["run_url"], self.receipt()["reason"])
        self.post.assert_not_called()

    def test_different_permit_expired_changed_or_paused_no_writes(self):
        initial = self.start()
        for change in (dict(cards={}), dict(activation="other"), dict(expires="2020-01-01T00:00:00Z")):
            self.args.execute.write_text(json.dumps(self.permit | change))
            if "expires" in change:
                with self.assertRaisesRegex(ValueError, "unexpired"):
                    d.tick(self.args)
            else:
                report = d.tick(self.args)
                self.assertEqual(bool(report["holds"]), "activation" in change)
        self.args.execute.write_text(json.dumps(self.permit))
        self.report["mode"] = "chat deployer"
        d.tick(self.args)
        self.report["mode"] = "programmatic"
        self.report["attention"] = ["REVIEW [125] due"]
        d.tick(self.args)
        self.assertEqual(self.receipt()["attempt"], initial["attempt"])
        self.assertEqual(self.api.call_count, 2)
        self.post.assert_not_called()

    def test_board_hold_overrides_open_reservation(self):
        self.start()
        self.comments.extend([
            dict(id=3, body=f"type: BLOCKED\nfrom_session: {self.holder}\n\nBLOCKED"),
            dict(id=4, body=f"type: RULING\nfrom_session: {self.spec.orchestrator}\n"
                            f"to_session: {self.holder}\nreply_to: 3\n\ndisposition: HOLD"),
        ])
        d.tick(self.args)
        self.assertIn("hold", self.receipt()["reason"])
        self.post.assert_not_called()

    def test_recorded_hold_stops_proof_despite_active_board(self):
        self.start()
        self.task.progress = "[ ] waiting on owner"
        d.tick(self.args)
        self.assertIn("recorded task hold", self.receipt()["reason"])
        self.post.assert_not_called()

    def test_review_verdict_allows_repair_proof(self):
        self.start()
        self.report["attention"] = ["REVIEW [125] RS1 verdict: HOLD"]
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")

    def test_clean_grant_preserves_original_failure_after_destination_moves(self):
        self.permit["cards"][self.key]["integration"] = "clean"
        self.args.execute.write_text(json.dumps(self.permit))
        self.job = replace(self.job, integrate=True, authority=d.proof_authority(self.permit, self.spec))
        self.start()
        self.remote.return_value = "c"*40
        clean = self.stub(d, "clean_forward")
        self.run.update(status="in_progress", conclusion=None)
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "PROOF_PENDING")
        self.run.update(status="completed", conclusion="failure")
        d.tick(self.args)
        clean.assert_not_called()
        self.assertEqual(self.receipt()["proof_state"], "failure")
        self.assertIn("failure", self.receipt()["reason"])
        self.assertEqual(len(self.dispatches), 1)
        self.post.assert_not_called()

    def test_changed_destination(self):
        self.start()
        self.remote.return_value = "c"*40
        d.tick(self.args)
        self.assertIn("base advanced", self.receipt()["reason"])
        self.post.assert_not_called()

    def test_changed_brief(self):
        self.start()
        self.command.return_value = "bmV3"
        d.tick(self.args)
        self.assertIn("brief changed", self.receipt()["reason"])
        self.post.assert_not_called()

    def test_failure_is_a_single_real_block(self):
        self.start()
        self.run["conclusion"] = "failure"
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "BLOCKED")
        self.assertIn("type: BLOCKED", self.comments[-1]["body"])
        self.post.assert_called_once()

    def test_changed_attempt_cancelled_or_wrong_job_cannot_publish(self):
        initial = self.start()
        for run, job in [(dict(run_attempt=2), {}), (dict(conclusion="cancelled"), {}),
                         (dict(inputs={"selectors": "other"}), {}), ({}, dict(name="unrelated")),
                         ({}, dict(conclusion="skipped")), ({}, dict(head_sha="stale"))]:
            with self.subTest(run=run, job=job), patch.dict(self.run, run), patch.dict(self.job_data, job):
                d.save(self.args.state_dir/(self.holder + ".json"), initial)
                d.tick(self.args)
                self.assertEqual(self.receipt()["status"], "RECONCILE")
        self.post.assert_not_called()

    def test_interrupted_receipt_after_post_reads_back_original_once(self):
        self.start()
        save = d.save

        def interrupted(path, row):
            if row["status"] == "READY-PROOF":
                raise OSError("disk unavailable")
            save(path, row)

        with patch.object(d, "save", interrupted):
            d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "PUBLISHING")
        d.tick(self.args)
        self.assertEqual(self.receipt()["comment"], self.spec.board_url + "#issuecomment-3")
        self.post.assert_called_once()

    def test_concurrent_passes_only_poll_once(self):
        self.start()
        entered, release = Event(), Event()

        def poll(*args, **kwargs):
            entered.set()
            self.assertTrue(release.wait(5))
            return self.hosted(*args, **kwargs)

        self.api.side_effect = poll
        with ThreadPoolExecutor(1) as pool:
            future = pool.submit(d.tick, self.args)
            try:
                self.assertTrue(entered.wait(5))
                with self.assertRaises(BlockingIOError):
                    d.tick(self.args)
            finally:
                release.set()
            future.result()
        self.post.assert_called_once()
