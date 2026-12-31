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
from unittest.mock import Mock, patch
from urllib.parse import urlencode

import task_dispatch as d
import authority_fixture
import test_ember_runner



class TwoRepositoryResumeTests(unittest.TestCase):
    """A holder that wrote two repositories, resumed by a fresh pass: the child's proof is settled and green, only its
    destination moved, and the primary finishes green. `proof` is permitted throughout; `push` is what varies."""

    ACTIONS = ["claim", "reserve", "spawn", "relay", "push", "pr", "proof", "reap"]

    def stub(self, obj, name, value=None, **options):
        mock = patch.object(obj, name, return_value=value, **options)
        self.addCleanup(mock.stop)
        return mock.start()

    def setUp(self):
        self.live = authority_fixture.install(self, None)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=home / "state", execute=home / "permit", plan=125, lane=None,
                                    base_dir=home, limit=1, muse_cli_login=True)
        fixture = test_ember_runner.EmberRunnerTests()
        self.primary = fixture._spec(repo="banodoco/astrid-agent", proof="tests/test_inputs.py")
        self.child = replace(self.primary, repo="banodoco/astrid-app")
        s = self.primary
        self.key, self.holder = f"{s.plan}/{s.card}", f"{s.lane}-{s.plan}-{s.card}-e1"
        self.grant = dict(repo=s.repo, paths=["src"], claims_left="none", integration="clean",
                          also={"astrid-app": {"paths": ["ui"]}})
        self.permit = dict(session="deploy", brief_sha256="x", activation="approved", cards={self.key: self.grant},
                           actions=self.ACTIONS)
        self.write_permit()
        branch = f"task/{self.key}"

        def row(spec, base, head, **over):
            return dict(dict(plan=s.plan, card=s.card, lane=s.lane, holder=self.holder, repo=spec.repo, branch=branch,
                        base_sha=base, head_sha=head, worker_sha=head, worker_base=base, selectors=s.proof, run_id=5,
                        run_url=f"https://github.com/{spec.repo}/actions/runs/5", run_attempt=1,
                        workflow=".github/workflows/focused-proof.yml", claims_left="none", status="PROOF_PENDING",
                        proof_state="success", proof_deadline="2099-01-01T00:00:00+00:00", paths=["src"],
                        model=d.runner.DEFAULT_MODEL, effort=None, transport="cli", authority="x"), **over)

        self.receipt_path = self.args.state_dir / (self.holder + ".json")
        self.args.state_dir.mkdir(parents=True)
        d.save(self.receipt_path, row(self.primary, "a" * 40, "b" * 40, proof_state="active",
                                      also={self.child.repo: row(self.child, "1" * 40, "2" * 40)}))
        self.pushes, self.posts, self.dispatches = [], [], []
        self.child_green = False
        self.stub(d, "context")
        self.stub(d, "card_specs", [replace(self.primary, claims_left="none"), replace(self.child, claims_left="none")])
        self.stub(d, "proof_job", side_effect=lambda permit, holder, row_, part, spec, grant=None: d.Job(
            spec, holder, "muse", d.runner.DEFAULT_MODEL, None, ("src",), row_["worker_base"], False, True, "x"))
        self.stub(d, "check_attempt_row")
        self.stub(d, "guard_recorded_attempt")
        self.stub(d, "check_holder")
        self.stub(d, "remote_base", side_effect=lambda clone, spec, head=None: "a" * 40 if spec.repo == self.primary.repo else "c" * 40)
        self.stub(d.runner, "automatic_focus", False)
        self.stub(d.runner, "dispatch_focus", side_effect=lambda *a, **k: self.dispatches.append(a) or 77)
        self.stub(d.runner, "focus_green", side_effect=lambda repo, branch, head, selectors, run_id, deadline, workflow, **k: (
            repo == self.primary.repo or run_id != 77 or self.child_green))
        self.stub(d.runner, "focus_result", side_effect=lambda spec, holder, *a, **k: dict(
            status="READY-PROOF", post=f"READY-PROOF {spec.repo}"))
        self.stub(d.runner, "note_scope", side_effect=lambda result, *a, **k: result)
        self.stub(d.runner, "format_board_post", side_effect=lambda spec, holder, kind, body: body)
        self.stub(d.runner, "publish_result", side_effect=lambda spec, result, flag, before_post: (
            before_post(None), self.posts.append(result["post"]), dict(status="READY-PROOF", comment="https://x/#issuecomment-3"))[2])

        def forward(clone, spec, base, head, target, guard, **kwargs):
            guard()  # the real clean_forward checks before it pushes
            self.pushes.append((spec.repo, target))
            return "e" * 40, None

        self.stub(d, "clean_forward", side_effect=forward)

    def write_permit(self, *omitted):
        self.permit["actions"] = [a for a in self.ACTIONS if a not in omitted]
        self.args.execute.write_text(json.dumps(self.permit))

    def resume(self):
        return d.resume_proof(self.args, d.pass_grant(self.args), self.holder)

    def test_a_refused_child_push_leaves_the_whole_receipt_whole(self):
        self.write_permit("push")
        before = self.receipt_path.read_bytes()
        self.resume()
        self.assertEqual((self.pushes, self.posts, self.dispatches), ([], [], []))   # zero pushes, zero posts
        self.assertEqual(self.receipt_path.read_bytes(), before)                     # byte-identical: not RECONCILE
        self.assertEqual(d.receipts(self.args.state_dir)[0]["status"], "PROOF_PENDING")

    def test_the_authorized_child_refresh_is_proved_and_published_once_with_the_primary(self):
        self.write_permit()
        self.resume()                                           # the child's one refresh push and proof dispatch
        self.assertEqual((self.pushes, len(self.dispatches), self.posts), ([(self.child.repo, "c" * 40)], 1, []))
        row = d.receipts(self.args.state_dir)[0]
        self.assertEqual((row["status"], row["also"][self.child.repo]["head_sha"], row["also"][self.child.repo]["base_sha"]),
                         ("PROOF_PENDING", "e" * 40, "c" * 40))
        self.child_green = True                                 # its new head proved: one combined publication
        self.resume()
        self.assertEqual(len(self.pushes), 1)                   # no second push
        self.assertEqual(len(self.posts), 1)
        self.assertEqual(d.receipts(self.args.state_dir)[0]["status"], "READY-PROOF")

    def test_a_settled_child_on_an_unchanged_base_publishes_without_push(self):
        self.write_permit("push")
        d.save(self.receipt_path, dict(json.loads(self.receipt_path.read_text()), also={
            self.child.repo: dict(json.loads(self.receipt_path.read_text())["also"][self.child.repo], base_sha="c" * 40)}))
        self.resume()
        self.assertEqual((self.pushes, len(self.posts)), ([], 1))

class HostedProofTests(unittest.TestCase):
    def stub(self, obj, name, value=None, **options):
        mock = patch.object(obj, name, return_value=value, **options)
        self.addCleanup(mock.stop)
        return mock.start()

    def setUp(self):
        self.live = authority_fixture.install(self, None)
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
                         authority=d.proof_authority(self.permit, s),
                         brief_sha256=self.permit["brief_sha256"])
        self.report = dict(lane=s.lane, mode="programmatic", session="deploy",
                           brief_sha256=self.permit["brief_sha256"], attention=[], holds=[], candidates=[])
        self.stub(d, "current")
        # An empty brief contents read (plain REST): its hash is the permit's.
        self.command = self.stub(d, "command", side_effect=lambda *argv, **kw: (
            json.dumps({"content": ""}) if argv[:2] == ("gh", "api") else ""))
        self.claim = self.stub(d, "claim", side_effect=self.claim_job)
        self.ack = self.stub(d, "acknowledge")
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(self.report, holds=[], candidates=(
            [] if self.claim.called else [(s.plan, s.card, "EMBER")])))
        self.stub(d, "prepare", side_effect=lambda *a: self.job)
        self.stub(d, "free_window")
        self.remote = self.stub(d, "remote_base", self.base)
        self.load = self.stub(d.runner, "load_card_spec", s)
        self.stub(d, "reservation", (SimpleNamespace(workspace=None, number=125), {}))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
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
        self.run = fixture._push_run(self.head, status="queued", conclusion=None)
        self.listings = 0
        self.job_data = dict(run_id=self.run["id"], name="proof", run_attempt=1, head_sha=self.head,
                             status="completed", conclusion="success")
        self.dispatches = []
        self.api = self.stub(d.runner, "_proof_api", side_effect=self.hosted)
        self.post = Mock(side_effect=self.comment)
        run = d.runner._run
        self.stub(d.runner, "_run", side_effect=lambda cmd, **kw: (
            run(cmd, **kw) if cmd[0] == "git" else self.post(cmd, **kw)))

    def claim_job(self, jobs, _session, state):
        for job in jobs:
            d.check_attempt_board(state, job, *d.reservation(job), bind=True)
        return "progress"

    def receipt(self):
        return d.receipts(self.args.state_dir)[0]

    def author(self, on_start, before_push, focused_handoff, **kwargs):
        on_start(self.base)
        self.now += timedelta(minutes=36)
        before_push()
        return focused_handoff(self.base, self.head, self.spec.proof, self.args.base_dir/"worktree")

    def hosted(self, repo, endpoint, deadline, *, payload=None):
        row = self.receipt()
        if "/runs?" in endpoint:
            self.assertIsNone(payload)
            self.assertEqual((row["status"], row["proof_event"], row["proof_state"], row["run_id"]),
                             ("PROOF_PENDING", "push", "listing", None))
            self.listings += 1
            return {"total_count": 1, "workflow_runs": [self.run]}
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

    def _stop(self, code="stop", reason="a RULING stops this lane"):
        """The lane's live assignment refuses from now on: a stop, a pause, a handover or a change of rights."""
        self.live.failure = d.AuthorityRefused(code, reason)

    def test_a_stop_after_claim_stops_the_first_worker(self):
        self.claim.side_effect = lambda *args, **kwargs: self._stop()
        result, = d.tick(self.args)["results"]
        self.claim.assert_called_once()
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("stops this lane", result["reason"])
        for action in (self.ack, self.worker, self.api, self.post):
            action.assert_not_called()

    def test_a_stop_during_start_acknowledgement_stops_launch(self):
        launched = []
        self.ack.side_effect = lambda *args: self._stop()

        def run(on_start, **kwargs):
            on_start(self.base)
            launched.append(self.holder)
            return dict(status="BLOCKED")

        self.worker.side_effect = run
        result, = d.tick(self.args)["results"]
        self.ack.assert_called_once()
        self.assertEqual(launched, [])
        self.assertIn("stops this lane", result["reason"])
        self.post.assert_not_called()

    def test_a_generation_transfer_during_the_before_push_read_stops_the_write(self):
        writes = []

        def run(on_start, before_push, **kwargs):
            on_start(self.base)
            self.remote.side_effect = lambda *args: self._stop(
                "generation", "generation 1 is superseded by the assigned generation 2") or self.base
            before_push()
            writes.append(self.head)
            return dict(status="PROOF_PENDING")

        self.worker.side_effect = run
        result, = d.tick(self.args)["results"]
        self.ack.assert_called_once()
        self.assertEqual(writes, [])
        self.assertIn("superseded", result["reason"])
        self.assertEqual(result["status"], "RECONCILE")
        self.post.assert_not_called()

    def test_a_pause_during_the_final_read_prevents_a_blocked_post(self):
        writes = []

        def run(on_start, before_post, **kwargs):
            on_start(self.base)
            self._stop("paused", "Release 19 is paused")
            before_post(dict(status="BLOCKED"))
            writes.append("BLOCKED")
            return dict(status="BLOCKED")

        self.worker.side_effect = run
        result, = d.tick(self.args)["results"]
        self.assertEqual(writes, [])
        self.assertIn("is paused", result["reason"])

    def test_a_stop_after_a_native_take_stops_the_process_relay(self):
        self.job = replace(self.job, native=True, provider=d.PARENT, model="example/native", effort="high")
        self.ack.return_value = "reservation"
        d.announce_consumer(self.args.state_dir, "supervisor", lane=self.spec.lane, model=self.job.model)
        prompt = self.args.base_dir / "start.txt"
        prompt.write_text("test prompt")

        def take(_):
            d.relay_native(self.args.state_dir, self.holder, "author", ["author", "{prompt}"])

        def run(on_start, native_handoff, **kwargs):
            on_start(self.base)
            with patch.object(d, "time", SimpleNamespace(monotonic=lambda: 0, sleep=take)):
                native_handoff(prompt, self.args.base_dir, 60)
            return dict(status="BLOCKED")

        self.worker.side_effect = run
        # The taking process verifies the offer's own admitted tuple, not the pass's grant.
        env = self.stub(d, "native_author_env", side_effect=lambda model: self._stop() or {})
        with patch.object(d.subprocess, "run") as process:
            result, = d.tick(self.args)["results"]
        env.assert_called_once()
        process.assert_not_called()
        self.assertIn("stops this lane", result["reason"])

    def test_a_change_of_rights_after_the_claim_prevents_launch(self):
        self.claim.side_effect = lambda *a, **k: self._stop("changed", "the lane's rights changed since this pass was admitted")
        result, = d.tick(self.args)["results"]
        self.assertIn("rights changed", result["reason"])
        self.worker.assert_not_called()

    def test_an_unchanged_assignment_needs_no_renewal_during_a_long_worker(self):
        """The worker runs 36 minutes; a day could pass. Nothing is restamped, nothing expires."""
        def run(on_start, before_push, focused_handoff, **kwargs):
            on_start(self.base)
            self.now += timedelta(hours=30)
            before_push()
            return focused_handoff(self.base, self.head, self.spec.proof, self.args.base_dir/"worktree")

        self.worker.side_effect = run
        self.start()
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.post.assert_called_once()
        self.assertGreater(len(self.live.checks), 3)

    def test_delayed_proof_preserves_review_evidence_and_claims(self):
        def author(on_start, before_push, focused_handoff, **kwargs):
            on_start(self.base)
            before_push()
            return focused_handoff(self.base, self.head, self.spec.proof, self.args.base_dir/"worktree",
                                   d.runner._scope_review(["src/run.py", "src/run.py"], ("run.py",)))

        self.worker.side_effect = author
        self.start()
        self.assertEqual(self.receipt()["scope_review"]["unexpected"], ["src/run.py"])
        d.tick(self.args)
        d.tick(self.args)
        self.post.assert_called_once()
        body = self.comments[-1]["body"]
        self.assertIn("Scope advisory", body)
        self.assertIn("src/run.py", body)
        self.assertEqual(d.dev._DEV_READY_PROOF_ONE_LINE.search(body)[5], self.spec.claims_left)

    def test_multi_repository_advisories_keep_both_proofs_readable(self):
        def subject(repo, name):
            return dict(repo=repo, branch="task/125/A", head_sha=self.head, selectors="test.py", run_id=123,
                        scope_review=d.runner._scope_review([name], []))
        primary = subject("banodoco/astrid-agent", "agent.py")
        other = subject("banodoco/astrid-app", "app.ts")
        body = d.holder_result(self.job, primary, [{"row": other}])["post"]
        self.assertIn("agent.py", body)
        self.assertIn("app.ts", body)
        for skip, repo in (([], primary["repo"]), ([primary["repo"]], other["repo"])):
            document = d.dev._dev_ready_bulleted(body, skip)
            self.assertIn(repo, document)
            self.assertTrue(document.endswith("claims left: " + self.spec.claims_left), document)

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
        self.assertEqual(self.dispatches, [])
        self.assertEqual(self.listings, 1)
        for action in (self.worker, self.claim, self.ack, self.post):
            action.assert_called_once()

    def test_a_native_card_is_refused_before_proof_dispatch_without_a_consumer(self):
        """#6472 item 1: a native card is never reserved, claimed or pushed for proof while no fresh,
        eligible consumer can take it; announcing one admits the same card on the next pass."""
        self.job = replace(self.job, native=True, provider=d.PARENT, model="example-parent-model",
                           effort="max")
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(
            self.report, holds=[], skipped=[], candidates=([] if self.claim.called else
                                                          [(self.spec.plan, self.spec.card, "EMBER")])))
        refused = d.tick(self.args)
        self.assertIsNone(refused.get("results"))
        self.assertEqual([entry["task"] for entry in refused["skipped"]], [self.key])
        self.assertIn("no native consumer announced", refused["skipped"][0]["reason"])
        for action in (self.worker, self.claim, self.ack, self.post):
            action.assert_not_called()
        self.assertEqual(self.dispatches, [])
        d.announce_consumer(self.args.state_dir, "supervisor", lane=self.spec.lane,
                            model="example-parent-model")
        result, = d.tick(self.args)["results"]
        self.assertEqual(result["status"], "PROOF_PENDING")
        self.claim.assert_called_once()

    def use_app_route(self):
        self.use_product_route("banodoco/astrid-app", "src/editor.test.tsx src/save.test.ts")
        self.run.update(event="push", head_commit=dict(id=self.head, message=f"Update\n\nProof: {self.spec.proof}"))

    def test_app_waits_for_its_push_across_restart_without_dispatch(self):
        self.use_app_route()
        self.api.side_effect = [{"total_count": 0, "workflow_runs": []}]
        initial = self.start()
        self.assertEqual((initial["proof_event"], initial["proof_state"], initial["run_id"]),
                         ("push", "listing", None))
        self.api.side_effect = self.hosted
        d.tick(self.args)
        row = self.receipt()
        self.assertEqual((row["status"], row["run_id"], row["selectors"], row["attempt"]),
                         ("READY-PROOF", self.run["id"], self.spec.proof, initial["attempt"]))
        self.assertEqual(self.dispatches, [])
        self.worker.assert_called_once()
        self.post.assert_called_once()

    def test_app_preserves_existing_dispatch_receipt(self):
        self.use_app_route()
        self.run.update(event="workflow_dispatch")
        with patch.object(d.runner, "automatic_focus", return_value=False):
            initial = self.start()
        d.tick(self.args)
        self.assertEqual((self.receipt()["status"], self.receipt()["run_id"], self.receipt()["proof_event"]),
                         ("READY-PROOF", initial["run_id"], "workflow_dispatch"))
        self.assertEqual(len(self.dispatches), 1)
        self.assertEqual(self.listings, 0)
        self.post.assert_called_once()

    def use_product_route(self, repo="banodoco/manual-product", proof="tests/test_inputs.py"):
        spec = self.spec = replace(self.spec, repo=repo, proof=proof)
        self.load.return_value = spec
        self.permit["cards"][self.key]["repo"] = spec.repo
        self.args.execute.write_text(json.dumps(self.permit))
        self.job = replace(self.job, spec=spec, authority=d.proof_authority(self.permit, spec))
        self.run.update(repository={"full_name": spec.repo}, event="workflow_dispatch")

    def test_runtime_task_waits_for_exact_push_and_resumes_without_dispatch(self):
        self.use_product_route("banodoco/astrid-runtime", "tests/test_element_preview_tasks.py")
        self.run.update(event="push", head_commit=dict(id=self.head, message=f"Update\n\nProof: {self.spec.proof}"))
        self.api.side_effect = [{"total_count": 0, "workflow_runs": []}]
        initial = self.start()
        self.assertEqual((initial["proof_event"], initial["proof_state"]), ("push", "listing"))
        self.api.side_effect = self.hosted
        d.tick(self.args)
        row = self.receipt()
        self.assertEqual((row["status"], row["run_id"], row["attempt"]),
                         ("READY-PROOF", self.run["id"], initial["attempt"]))
        self.assertEqual(self.dispatches, [])
        self.worker.assert_called_once()
        self.post.assert_called_once()

    def test_runtime_keeps_the_event_of_an_existing_manual_run(self):
        self.use_product_route("banodoco/astrid-runtime")
        with patch.object(d.runner, "automatic_focus", return_value=False):
            initial = self.start()
        d.tick(self.args)
        row = self.receipt()
        self.assertEqual((row["status"], row["run_id"], row["proof_event"]),
                         ("READY-PROOF", initial["run_id"], "workflow_dispatch"))
        self.assertEqual(len(self.dispatches), 1)
        self.assertEqual(self.listings, 0)
        self.post.assert_called_once()

    def refused_post(self, listed):
        """`_proof_api` as a host that cannot POST a dispatch answers it (`GH_TOKEN` unset, `gh`
        exit 4), and returns `listed` for the automatic-proof lookup that follows."""
        calls = []

        def api(repo, endpoint, deadline, *, payload=None):
            calls.append(endpoint)
            if endpoint.endswith("/dispatches"):
                raise d.runner.ProofRefused(
                    f"gh exited 4 for repos/{repo}/actions/workflows/focused-proof.yml/dispatches")
            self.assertIn("/runs?", endpoint)
            return listed
        self.api.side_effect = api
        return calls

    def test_a_refused_dispatch_waits_on_the_push_run_the_push_queued(self):
        """A refused manual POST need not reconcile the card: the `task/**` push has already queued
        focused-proof.yml for this exact head, so the receipt waits on that run (#6492)."""
        self.use_product_route("banodoco/astrid-runtime", "tests/test_element_preview_tasks.py")
        self.run.update(event="push", head_commit=dict(id=self.head, message=f"Update\n\nProof: {self.spec.proof}"))
        calls = self.refused_post({"total_count": 1, "workflow_runs": [self.run]})
        # The deployed dispatcher POSTed for this repository (its automatic-proof set lagged the
        # workflow's push trigger); the run the lookup finds is a genuine automatic push proof, so
        # only the manual POST is refused here.
        automatic = self.stub(d.runner, "automatic_focus", side_effect=[False] + [True] * 8)
        self.stub(d.runner, "focus_green", True)
        result, = d.tick(self.args)["results"]
        self.assertEqual((result["status"], result["run_id"], result["proof_event"]),
                         ("READY-PROOF", self.run["id"], "push"))
        self.assertNotIn("reason", result)
        self.assertEqual([e.split("?")[0] for e in calls],
                         ["actions/workflows/focused-proof.yml/dispatches",
                          "actions/workflows/focused-proof.yml/runs"])
        self.assertIn(urlencode({"event": "push", "branch": f"task/{self.key}", "head_sha": self.head}), calls[1])
        self.assertEqual(automatic.call_count, 2)

    def test_a_refused_dispatch_without_a_push_run_reconciles_as_before(self):
        """Nothing was dispatched and the pushed head has no automatic proof run: the receipt
        reconciles, exactly as before the fix (#6492)."""
        self.use_product_route()
        calls = self.refused_post({"total_count": 0, "workflow_runs": []})
        result, = d.tick(self.args)["results"]
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("dispatch outcome unknown", result["reason"])
        self.assertIn("gh exited 4", result["reason"])
        self.assertEqual(len(calls), 2)
        self.assertIsNone(self.receipt().get("run_id"))

    def test_manual_product_keeps_one_dispatch_and_polls_its_receipt(self):
        self.use_product_route()
        self.start()
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF", self.receipt())
        self.assertEqual(self.dispatches, [dict(ref=f"task/{self.key}", inputs={"selectors": self.spec.proof},
                                               return_run_details=True)])
        self.assertEqual(self.listings, 0)
        self.post.assert_called_once()

    def use_pack_venue(self):
        """The same writer in a pack repository at its recorded pin, proving on its draft PR's checks."""
        pack = replace(self.spec, repo="banodoco/steerable-motion", plan_branch=self.base,
                       pinned_sha=self.base, landing="pack-pr", release="18")
        grant = dict(self.permit["cards"][self.key], repo=pack.repo, proof_venue="pack-pr")
        self.permit["cards"][self.key] = grant
        self.args.execute.write_text(json.dumps(self.permit))
        self.job = replace(self.job, spec=pack, authority=d.proof_authority(self.permit, pack, grant),
                           proof_venue="pack-pr")
        self.load.return_value = pack
        # GitHub spells the repository as its name is cased; the card's repository is casefolded.
        self.pr = {"number": 98, "state": "open", "draft": True, "html_url": "https://github.com/banodoco/Steerable-Motion/pull/98",
                   "head": {"repo": {"full_name": "banodoco/Steerable-Motion"}, "ref": f"task/{self.key}",
                            "sha": self.head}}
        self.pulls, self.checks, self.listed = [], [], []

        def hosted(repo, endpoint, deadline, *, payload=None):
            if endpoint == "":
                return {"default_branch": "main"}
            if endpoint == f"compare/release/18/main...{self.base}":
                return {"status": "behind"}  # The pin sits on the release branch.
            if endpoint == "pulls":
                self.pulls.append(payload)
                self.listed.append(self.pr)  # GitHub lists the draft once it exists.
                return self.pr
            if endpoint.startswith("pulls?"):
                return self.listed
            self.assertEqual(endpoint, f"commits/{self.head}/check-runs?per_page=100")
            return {"total_count": len(self.checks), "check_runs": self.checks}

        self.pack_hosted, self.api.side_effect = hosted, hosted

    def test_pack_pr_venue_opens_one_draft_pr_polls_its_checks_and_never_dispatches(self):
        self.use_pack_venue()
        self.checks = [dict(name="lint", status="completed", conclusion="success"),
                       dict(name="tests", status="in_progress", conclusion=None)]
        result = self.start()
        self.assertEqual((result["status"], result["pack_pr"], result["run_url"], result["workflow"],
                          result["proof_venue"]), ("PROOF_PENDING", 98, self.pr["html_url"], "", "pack-pr"))
        self.assertEqual(self.pulls, [dict(head=f"task/{self.key}", base="release/18/main", draft=True,
                                           title="RS1.18 pack proof", body=f"{self.job.spec.board_url}\n\nHead: {self.head}")])
        self.checks[1].update(status="completed", conclusion="success")
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual((self.receipt()["status"], len(self.pulls)), ("READY-PROOF", 1))
        self.assertIn(f"READY-PROOF banodoco/steerable-motion task/{self.key} {self.head} tests/test_inputs.py "
                      f"(pack PR checks: {self.pr['html_url']}) claims left: none", self.comments[-1]["body"])
        self.assertEqual((self.dispatches, self.listings), ([], 0))
        self.post.assert_called_once()

    def test_pack_pr_venue_polls_and_publishes_reordered_subpack_selectors(self):
        self.use_pack_venue()
        pack = replace(
            self.job.spec,
            scope="Steerable-Motion `providers/reference_contract.py`, `subpacks/context_smashing` fixtures",
            proof=("From the Steerable-Motion root run `python -m pytest -q "
                   "tests/packs/steerable_motion/test_reference_contract.py`, then from the subpack run "
                   "`python -m pytest -q tests/test_omni_blend.py`."),
        )
        grant = self.permit["cards"][self.key]
        self.job = replace(self.job, spec=pack, authority=d.proof_authority(self.permit, pack, grant))
        self.load.return_value = pack
        trailer = "subpacks/context_smashing/tests/test_omni_blend.py tests/packs/steerable_motion/test_reference_contract.py"
        self.worker.side_effect = lambda on_start, before_push, focused_handoff, **kw: (
            on_start(self.base), before_push(), focused_handoff(self.base, self.head, trailer, self.args.base_dir/"worktree")
        )[-1]
        self.checks = [dict(name="lint", status="completed", conclusion="success"),
                       dict(name="tests", status="in_progress", conclusion=None)]
        result = self.start()
        self.assertEqual((result["status"], result["selectors"]), ("PROOF_PENDING", trailer))
        self.checks[1].update(status="completed", conclusion="success")
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.assertIn(f"READY-PROOF banodoco/steerable-motion task/{self.key} {self.head} {trailer} "
                      f"(pack PR checks: {self.pr['html_url']}) claims left: none", self.comments[-1]["body"])

    def test_pack_pr_venue_publishes_one_block_for_a_failed_check(self):
        self.use_pack_venue()
        self.checks = [dict(name="lint", status="completed", conclusion="success"),
                       dict(name="tests", status="completed", conclusion="failure")]
        result, = d.tick(self.args)["results"]
        self.assertEqual((result["status"], result["reason"]), ("BLOCKED", "pack PR #98 check tests failure"))
        self.assertEqual(self.receipt()["status"], "BLOCKED")
        self.assertIn(f"recommendation: inspect {self.pr['html_url']} before retrying", self.comments[-1]["body"])
        self.post.assert_called_once()

    def test_pack_pr_venue_refuses_a_pr_marked_ready_for_review(self):
        self.use_pack_venue()
        # An open PR at the exact head that someone marked ready for review is not the dispatcher's draft.
        self.listed = [dict(self.pr, draft=False)]
        self.checks = [dict(name="lint", status="completed", conclusion="success")]
        result, = d.tick(self.args)["results"]
        self.assertEqual((result["status"], result["reason"]), (
            "RECONCILE", "pack PR outcome unknown: pack PR does not match "
                         f"task/{self.key} at {self.head} as a draft"))
        self.assertEqual((self.receipt()["status"], self.pulls), ("RECONCILE", []))
        self.post.assert_not_called()

    def test_a_pack_pr_draft_github_refused_to_open_waits_for_the_lead_and_proves_on_theirs(self):
        """Card 141/EX-12's route (20 Dec 2026): the worker pushed its task branch and the receipt
        then stopped RECONCILE because the host could not open the draft PR it proves on. A draft
        GitHub refuses to create now leaves the receipt proof pending with `PR to open: <repo> <head>
        -> <base>`; the draft the Lead opens is found and proved on a later pass."""
        self.use_pack_venue()
        refused = d.runner.ProofRefused(
            "GitHub request refused at pulls: gh exited 1: gh api repos/banodoco/steerable-motion/pulls"
            " --method POST --input - | stderr: gh: Resource not accessible by integration (HTTP 403)")
        line = f"PR to open: banodoco/steerable-motion task/{self.key} -> release/18/main (draft at {self.head}) ({refused})"

        def no_creation(repo, endpoint, deadline, *, payload=None):
            # A host whose gh reads the repository and lists its PRs, but cannot create one.
            if endpoint == "pulls":
                self.pulls.append(payload)
                raise refused
            return self.pack_hosted(repo, endpoint, deadline, payload=payload)

        self.api.side_effect = no_creation
        result, = d.tick(self.args)["results"]
        self.assertEqual((result["status"], result["proof_state"], result["pr_to_open"]), ("PROOF_PENDING", d.PR_TO_OPEN, line))
        row = self.receipt()
        self.assertEqual((row["status"], row["proof_state"], row["pr_to_open"]), ("PROOF_PENDING", d.PR_TO_OPEN, line))
        self.assertEqual([k for k in ("pack_pr", "worktree", "reason") if k in row], [])
        self.post.assert_not_called()
        # Still refused on the next pass: still waiting, and the pass reports the PR to open.
        report = d.tick(self.args)
        self.assertEqual([(p["status"], p["proof_state"], p["pr_to_open"]) for p in report["proofs"]],
                         [("PROOF_PENDING", d.PR_TO_OPEN, line)])
        self.assertEqual((self.receipt()["status"], len(self.pulls)), ("PROOF_PENDING", 2))
        self.post.assert_not_called()
        # The Lead opens a draft at the pushed head: the next pass finds it and polls its checks.
        self.api.side_effect, self.listed = self.pack_hosted, [self.pr]
        self.checks = [dict(name="lint", status="completed", conclusion="success"),
                       dict(name="tests", status="in_progress", conclusion=None)]
        report = d.tick(self.args)
        self.assertEqual(report["proofs"], [dict(holder=self.holder, status="PROOF_PENDING", proof_state="active",
                                                 run_url=self.pr["html_url"])])
        self.assertEqual((self.receipt()["status"], self.receipt()["pack_pr"], len(self.pulls)), ("PROOF_PENDING", 98, 2))
        self.checks[1].update(status="completed", conclusion="success")
        d.tick(self.args)
        self.assertEqual((self.receipt()["status"], self.post.call_count), ("READY-PROOF", 1))

    def test_a_pack_pr_host_refusing_every_gh_read_names_the_base_from_the_clone(self):
        """A `gh` shim that exits 4 for each of these calls hides even the repository's default
        branch. It is read from the base clone instead, so the PR to open still names its base; the
        proof deadline still ends the wait."""
        self.use_pack_venue()
        refused = d.runner.ProofRefused("GitHub request refused at repos/banodoco/steerable-motion: gh exited 4: "
                                         "gh api repos/banodoco/steerable-motion | stderr: gh: unserved")
        self.api.side_effect = refused
        self.command.side_effect = lambda *argv, **kw: (
            f"ref: refs/heads/develop\tHEAD\n{'a' * 40}\tHEAD" if "--symref" in argv
            else json.dumps({"content": ""}) if argv[:2] == ("gh", "api") else "")
        result, = d.tick(self.args)["results"]
        line = f"PR to open: banodoco/steerable-motion task/{self.key} -> develop (draft at {self.head}) ({refused})"
        self.assertEqual(result["pr_to_open"], line)
        self.command.assert_any_call("git", "ls-remote", "--symref", "origin", "HEAD", cwd=self.args.base_dir / "steerable-motion")
        self.post.assert_not_called()
        # The wait is still a proof: past its deadline the receipt stops for reconciliation.
        self.now += timedelta(minutes=4 * 60)
        report = d.tick(self.args)
        # The reason names the PR to open: there is no run or workflow to inspect.
        self.assertEqual((self.receipt()["status"], self.receipt()["reason"]), ("RECONCILE", "hosted proof overdue, inspect " + line))
        self.assertEqual(report["proofs"][0]["status"], "RECONCILE")
        self.post.assert_not_called()

    def test_lost_response_or_interrupted_dispatch_never_repeats(self):
        self.use_product_route()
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

    def test_empty_then_unavailable_listing_resumes_only_the_same_push(self):
        self.api.side_effect = [{"total_count": 0, "workflow_runs": []}, d.runner.ProofUnavailable("offline")]
        initial = self.start()
        self.assertEqual((initial["proof_state"], initial["run_id"]), ("listing", None))
        d.tick(self.args)
        self.assertEqual(self.receipt()["attempt"], initial["attempt"])
        self.assertEqual(self.receipt()["proof_deadline"], initial["proof_deadline"])
        self.api.side_effect = self.hosted
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF", self.receipt())
        self.assertEqual(self.receipt()["run_id"], self.run["id"])
        self.assertEqual(self.dispatches, [])
        self.worker.assert_called_once()
        self.post.assert_called_once()

    def test_lost_listing_read_recovers_without_redispatch_or_deadline_reset(self):
        self.api.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            d.tick(self.args)
        row = self.receipt()
        self.assertEqual((row["status"], row["proof_state"]), ("PROOF_PENDING", "listing"))
        self.api.side_effect = self.hosted
        self.run.update(status="completed", conclusion="success")
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.assertEqual(self.receipt()["proof_deadline"], row["proof_deadline"])
        self.assertEqual(self.dispatches, [])
        self.worker.assert_called_once()
        self.post.assert_called_once()

    def test_ambiguous_push_listing_and_missing_pinned_id_never_dispatch(self):
        self.api.side_effect = [{"total_count": 2, "workflow_runs": [self.run, dict(self.run, id=1)]}]
        d.tick(self.args)
        row = self.receipt()
        self.assertEqual(row["status"], "RECONCILE")
        d.save(self.args.state_dir/(self.holder + ".json"),
               dict(row, status="PROOF_PENDING", proof_state="active", run_id=None))
        self.assertIn("receipt", d.tick(self.args)["holds"][0])
        self.api.assert_called_once()
        self.post.assert_not_called()

    def test_legacy_dispatch_receipt_keeps_exact_manual_run_without_lookup(self):
        initial = self.start()
        initial.pop("proof_event")
        d.save(self.args.state_dir/(self.holder + ".json"), initial)
        self.run["event"] = "workflow_dispatch"
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.assertEqual(self.listings, 1)
        self.assertEqual(self.dispatches, [])
        self.post.assert_called_once()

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

    def test_a_brief_free_authority_from_the_6684_window_still_resumes(self):
        """#6684 one-release bridge: a receipt minted during its brief-free window (`[1]`) still
        resumes rather than reconciling."""
        self.start()
        _, brief_free = d.proof_authorities(self.permit, self.spec, None)
        self.assertNotEqual(brief_free, d.proof_authority(self.permit, self.spec))
        d.save(self.args.state_dir/(self.holder + ".json"), dict(self.receipt(), authority=brief_free))
        self.run.update(status="completed", conclusion="success")
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.post.assert_called_once()

    def test_a_permit_restamped_onto_an_amended_brief_does_not_orphan_the_receipt(self):
        """D-A4: the proof authority binds the lane-brief digest the receipt recorded at mint, not
        the permit's current one, so a permit re-stamped to track an amended brief (`validate_permit`)
        cannot orphan a receipt already in flight (receipt `portable-generation-125-R1.4-app-5.json`,
        run 52649287591, whose permit moved `abe92300…`→`0dc1c0cd…` between mint and resume)."""
        import base64
        self.start()
        row = self.receipt()
        self.assertEqual(row["brief_sha256"], self.permit["brief_sha256"])  # recorded at mint
        minted = row["brief_sha256"]
        amended_text = b"amended lane brief\n"
        amended = hashlib.sha256(amended_text).hexdigest()
        self.assertNotEqual(amended, minted)
        # The amended brief is the lane's now, and the permit tracks it (so `validate_permit` passes).
        self.permit["brief_sha256"] = self.report["brief_sha256"] = amended
        self.args.execute.write_text(json.dumps(self.permit))
        self.command.side_effect = lambda *argv, **kw: (
            json.dumps({"content": base64.b64encode(amended_text).decode()})
            if argv[:2] == ("gh", "api") else "")
        # The moved permit alone cannot reproduce the receipt's authority...
        self.assertFalse(d.proof_authority_matches(row["authority"], self.permit, self.spec))
        # ...but the receipt's own mint-time digest does, so its proof still resumes.
        self.assertTrue(d.proof_authority_matches(row["authority"], self.permit, self.spec, brief=minted))
        self.run.update(status="completed", conclusion="success")
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.assertEqual(self.receipt()["brief_sha256"], minted)
        self.post.assert_called_once()

    def test_a_receipt_authority_refuses_a_changed_session_activation_grant_or_route(self):
        """Session, activation, grant and route bind the receipt under either accepted format — only
        the lane-brief digest moved, and it is taken from the receipt, never the permit."""
        spec, grant = self.spec, self.permit["cards"][self.key]
        bound, brief_free = d.proof_authorities(self.permit, spec, grant)
        for stored in (bound, brief_free):
            self.assertTrue(d.proof_authority_matches(stored, self.permit, spec, grant))
        self.assertFalse(d.proof_authority_matches("0" * 64, self.permit, spec, grant))
        for changed in (dict(self.permit, session="other"), dict(self.permit, activation="other")):
            for stored in (bound, brief_free):
                self.assertFalse(d.proof_authority_matches(stored, changed, spec, grant))
        self.assertFalse(d.proof_authority_matches(brief_free, self.permit, spec, dict(grant, paths=["other"])))
        binding = {"transport": "cli", "model": "example-x", "effort": "high"}
        routed, routed_spec = dict(self.permit, routes={"X": binding}), replace(spec, route="X")
        minted = d.proof_authority(routed, routed_spec, grant)
        self.assertTrue(d.proof_authority_matches(minted, routed, routed_spec, grant))
        self.assertFalse(d.proof_authority_matches(
            minted, dict(routed, routes={"X": dict(binding, effort="low")}), routed_spec, grant))

    def test_a_different_grant_or_a_stop_writes_nothing(self):
        initial = self.start()
        for change in (dict(cards={}), dict(activation="other")):
            self.args.execute.write_text(json.dumps(self.permit | change))
            report = d.tick(self.args)
            self.assertEqual(bool(report["holds"]), "activation" in change)
        self.args.execute.write_text(json.dumps(self.permit))
        self._stop()
        with self.assertRaisesRegex(ValueError, "stops this lane"):
            d.tick(self.args)
        self.live.failure = None
        self.report["mode"] = "chat dispatcher"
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
        self.assertEqual(self.dispatches, [])
        self.assertEqual(self.listings, 1)
        self.post.assert_not_called()

    ALL_ACTIONS = ["claim", "reserve", "spawn", "relay", "push", "pr", "proof", "reap"]

    def narrow(self, *omitted):
        """A fresh pass whose live assignment no longer permits `omitted`, with every right the receipt was minted under."""
        self.permit["actions"] = [a for a in self.ALL_ACTIONS if a not in omitted]
        self.args.execute.write_text(json.dumps(self.permit))

    def forward_started(self):
        """A clean-integration proof, started and then green after its destination moved: the next fresh pass
        forward-merges the task branch through `clean_forward`, whose guard runs before each push."""
        self.permit["cards"][self.key]["integration"] = "clean"
        self.permit["actions"] = self.ALL_ACTIONS
        self.args.execute.write_text(json.dumps(self.permit))
        self.job = replace(self.job, integrate=True, authority=d.proof_authority(self.permit, self.spec))
        self.start()
        pushes = []

        def forward(clone, spec, base, head, target, guard, **kwargs):
            guard()  # the real clean_forward checks before it pushes
            pushes.append(target)
            return "d" * 40, None

        self.stub(d, "clean_forward", side_effect=forward)
        self.remote.return_value = "c" * 40
        return pushes

    def test_a_green_proof_on_a_moved_base_pushes_once_with_push_and_never_without_it(self):
        pushes = self.forward_started()
        self.narrow("reap")                       # unchanged rights for this effect
        d.tick(self.args)
        self.assertEqual(pushes, ["c" * 40])      # exactly one forward push
        self.assertEqual(self.receipt()["base_sha"], "c" * 40)

    def test_a_green_proof_on_a_moved_base_without_push_pushes_nothing_and_keeps_its_receipt(self):
        pushes = self.forward_started()
        before = self.receipt()
        self.narrow("push")
        d.tick(self.args)
        self.assertEqual(pushes, [])              # zero pushes
        after = self.receipt()
        self.assertEqual((after["status"], after["base_sha"], after["head_sha"]),
                         (before["status"], before["base_sha"], before["head_sha"]))
        self.assertNotEqual(after["status"], "RECONCILE")  # custody kept, not lost to a known no-write refusal
        self.post.assert_not_called()
        # the same fresh pass under the full list pushes once: the refusal was the only thing in the way
        self.narrow()
        d.tick(self.args)
        self.assertEqual(pushes, ["c" * 40])

    def test_polling_an_unchanged_base_needs_no_push(self):
        self.permit["actions"] = self.ALL_ACTIONS
        self.args.execute.write_text(json.dumps(self.permit))
        self.start()
        self.narrow("push")                       # the destination has not moved: nothing here pushes
        d.tick(self.args)
        self.assertEqual(self.receipt()["status"], "READY-PROOF")
        self.post.assert_called_once()

    def test_changed_destination(self):
        self.start()
        self.remote.return_value = "c"*40
        d.tick(self.args)
        self.assertIn("base advanced", self.receipt()["reason"])
        self.post.assert_not_called()

    def test_a_changed_assignment_blocks_the_post(self):
        initial = self.start()
        self._stop("changed", "the lane's rights changed since this pass was admitted")
        with self.assertRaisesRegex(d.AuthorityRefused, "rights changed"):
            d.tick(self.args)
        self.assertEqual(self.receipt()["status"], initial["status"])   # retained, never discarded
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
        for run, job in [(dict(event="workflow_dispatch"), {}), (dict(run_attempt=2), {}), (dict(conclusion="cancelled"), {}),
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
