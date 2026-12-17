"""Bounded integration on a later pass, including the actual Otto acceptance transition."""
import contextlib
import hashlib
import io
import json
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import test_ember_runner


class DispatchAcceptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=home/"state", execute=home/"permit", plan=125, lane=None,
                                    base_dir=home, limit=3, muse_cli_login=True)
        self.spec = test_ember_runner.EmberRunnerTests()._spec(repo="banodoco/astrid-agent",
                                                               proof="tests/test_something.py")
        self.install("deploy", "worker", "a"*40, "b"*40, self.spec.board_url + "#issuecomment-7")

    def install(self, session, worker, base, head, comment):
        spec = self.spec
        self.args.plan = int(spec.plan)
        self.report = dict(lane=spec.lane, mode="programmatic", session=session, brief_sha256="hash",
                           candidates=[], attention=[], holds=[])
        self.grant = dict(repo=spec.repo, paths=["demo.py"], claims_left="none",
                          integration="clean", accept_sha=head)
        self.permit = dict(session=session, brief_sha256="hash", activation="approved",
                           expires="2099-01-01T00:00:00Z", cards={f"{spec.plan}/{spec.card}": self.grant})
        self.args.execute.write_text(json.dumps(self.permit))
        job = d.Job(spec, worker, "muse", d.runner.DEFAULT_MODEL, None, ("demo.py",))
        self.run_url = f"https://github.com/{spec.repo}/actions/runs/9"
        d.record(self.args.state_dir, job, "READY-PROOF", base_sha=base, head_sha=head, run_id=9,
                 selectors=spec.proof, run_url=self.run_url, comment=comment)

    def stub(self, obj, name, value=None, **options):
        patch = mock.patch.object(obj, name, return_value=value, **options)
        self.addCleanup(patch.stop)
        return patch.start()

    def synthetic(self, *, real_proof=False):
        spec = self.spec
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d.runner, "load_card_spec", spec)
        self.stub(d, "reservation", (SimpleNamespace(workspace=None, number=125), {}))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", dict(session="deploy"))
        self.stub(d.dev, "_dev_comments", [])
        self.stub(d.dev, "_dev_role_ids", set())
        self.holders = self.stub(d.dev, "_dev_holder_states", [dict(card=spec.card, holder="worker",
                                                                   state="proof", ref="7")])
        self.stub(d.dev, "_dev_task_row", SimpleNamespace(progress="holder: worker"))
        self.stub(d.dev, "_dev_check_dependencies")
        self.stub(d, "check_upstream")
        self.stub(d.dev, "_dev_worker_ready", (None, SimpleNamespace(from_role="worker", from_session="worker"),
                  (None, spec.repo, "task/125/" + spec.card, "b"*40, f"{spec.proof} ({self.run_url})", "none")))
        self.base = self.stub(d, "remote_base", "c"*40)
        self.clean = self.stub(d, "clean_forward", ("d"*40, None))
        self.dispatch = self.stub(d.runner, "dispatch_focus", 11)
        if not real_proof:
            self.lookup = self.stub(d.runner, "push_focus", 11)
            self.green = self.stub(d.runner, "focus_green", True)
        self.invoke = self.stub(d, "invoke", SimpleNamespace(ok=True))
        self.pr = self.stub(d, "progress_pr", side_effect=lambda jobs, title, do: do(None, "branch") or "pr")

    def status(self):
        return d.receipts(self.args.state_dir)[0]

    def test_deferred_push_proof_recovers_listing_lag_and_pins_one_run(self):
        self.synthetic()
        self.lookup.side_effect = [None, 11]
        self.green.side_effect = [True, True, True, False, True, True]
        for _ in range(3):
            d.tick(self.args)
            self.assertEqual(self.status()["status"], "PROVING", self.status())
            self.invoke.assert_not_called()
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.status()["status"], "ACCEPTED", self.status())
        self.assertEqual(self.status()["closure_pr"], "pr")
        self.dispatch.assert_not_called()
        self.assertEqual(self.lookup.call_count, 2)
        self.assertFalse(self.lookup.call_args.kwargs["wait"])
        self.assertEqual(self.green.call_args.kwargs["event"], "push")
        self.assertEqual(self.green.call_args_list[0].kwargs["event"], "workflow_dispatch")
        self.clean.assert_called_once()
        self.invoke.assert_called_once()
        self.assertEqual(self.invoke.call_args.args[2][-4:], ["--forward-merge", "d"*40, "--forward-run", "11"])

    def test_acceptance_revalidates_push_receipt_and_forward_trailer(self):
        self.synthetic(real_proof=True)
        fixture = test_ember_runner.EmberRunnerTests()
        original = fixture._push_run("b"*40, self.spec.proof, id=9)
        merged = fixture._push_run("d"*40, self.spec.proof, id=11)
        for changed in ({"event": "workflow_dispatch"}, {"head_commit": {"id": "d"*40, "message": "no proof"}}, {}):
            with self.subTest(changed=changed), mock.patch.object(d.runner, "_proof_api") as api:
                self.install("deploy", "worker", "a"*40, "b"*40, self.spec.board_url + "#issuecomment-7")
                d.save(self.args.state_dir / "worker.json", dict(self.status(), proof_event="push"))
                def jobs(run):
                    return {"total_count": 1, "jobs": [dict(name="proof", run_id=run["id"], run_attempt=1,
                                                           head_sha=run["head_sha"], status="completed",
                                                           conclusion="success")]}

                api.side_effect = [original, jobs(original), original, jobs(original),
                                   {"total_count": 1, "workflow_runs": [merged]},
                                   dict(merged, **changed), jobs(merged)]
                d.tick(self.args)
                d.tick(self.args)
                self.assertEqual(self.status()["status"], "RECONCILE" if changed else "ACCEPTED", self.status())
                self.assertEqual(self.status()["forward_run"], 11)
                if changed:
                    self.invoke.assert_not_called()
        self.invoke.assert_called_once()
        self.dispatch.assert_not_called()

    def test_red_or_changed_proof_does_not_repeat(self):
        self.synthetic()
        d.tick(self.args)
        self.green.side_effect = d.runner.ProofError("red")
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.status()["status"], "RECONCILE")
        self.assertEqual(self.status()["escalate_to"], "orchestrator")
        self.dispatch.assert_not_called()
        self.clean.assert_called_once()
        self.invoke.assert_not_called()

    def test_new_resume_displaces_proof(self):
        self.synthetic()
        self.holders.return_value[0].update(state="resume waiting")
        d.tick(self.args)
        self.assertIn("board", self.status()["reason"])
        self.clean.assert_not_called()

    def test_pinned_or_wrong_approval_and_wrong_claims_stop_before_writes(self):
        self.synthetic()
        for change in (dict(base_sha="a"*40), dict(accept_sha="x"*40), dict(claims_left="visual")):
            with self.subTest(change=change):
                self.install("deploy", "worker", "a"*40, "b"*40, self.spec.board_url + "#issuecomment-7")
                self.grant.update(change)
                self.args.execute.write_text(json.dumps(self.permit))
                d.tick(self.args)
                self.assertEqual(self.status()["status"], "RECONCILE")
        self.clean.assert_not_called()
        self.invoke.assert_not_called()

    def test_preflight_review_and_other_plan_never_accept(self):
        self.synthetic()
        self.args.preflight, self.args.execute = self.args.execute, None
        self.assertIn("proposed", d.tick(self.args)["integrations"][0])
        self.args.execute, self.args.preflight = self.args.preflight, None
        self.args.plan = 126
        d.tick(self.args)
        self.args.plan = 125
        self.report["attention"] = ["REVIEW [125] RS1 due"]
        self.assertTrue(d.tick(self.args)["holds"])
        self.clean.assert_not_called()
        self.invoke.assert_not_called()

    def test_withdrawn_permit_and_changed_brief_disable_refresh(self):
        self.stub(d, "command", "ZGlmZmVyZW50")
        with self.assertRaisesRegex(ValueError, "brief changed"):
            d.authorize_refresh(self.args, self.permit, self.spec)
        self.args.execute.write_text("{}")
        with self.assertRaisesRegex(ValueError, "permission changed"):
            d.authorize_refresh(self.args, self.permit, self.spec)

    def test_uncertain_progress_is_not_replayed(self):
        self.synthetic()
        self.base.return_value = "a"*40
        self.pr.side_effect = TimeoutError
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.status()["status"], "RECONCILE")
        self.pr.assert_called_once()

    def test_otto_accept_closes_once_on_the_exact_worker_proof(self):
        from test_dev_transitions import DevWorkflowTransitionsTests
        f = DevWorkflowTransitionsTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.ACCEPT_REPLY = f"test_demo.py (https://github.com/{f.REPOSITORY}/actions/runs/9)"
        f.accept_setup()
        self.args.state_dir = f.root.parent / "accept-state"
        root = mock.patch.object(d, "ROOT", f.root)
        root.start()
        self.addCleanup(root.stop)
        self.spec = replace(d.runner.load_card_spec(f.root, f.plan, "D-1"), proof="test_demo.py")
        self.install(f.DISPATCHER, f.WORKER, f.base, f.head, f.ready)
        # The Otto scratch repository stands in for a product venue.
        self.stub(d.runner, "records_proof_route", False)
        self.stub(d.runner, "load_card_spec", self.spec)
        self.stub(d.runner, "focus_green", True)
        self.stub(d, "remote_base", f.base)
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        pr = self.stub(d, "progress_pr", side_effect=lambda jobs, title, do: do(f.workspace, "branch") or "pr")
        d.tick(self.args)
        d.tick(self.args)
        self.assertEqual(self.status()["status"], "ACCEPTED", self.status())
        self.assertEqual(f.plan_ref(), f.head)
        self.assertIn(f"[x] merged {f.head}; READY-PROOF {f.ready};", f.tasks.read_text())
        self.assertIn("type: MERGED", f.state()["comments"][str(f.board)][-1]["body"])
        pr.assert_called_once()


class ReviewedDeliveryTests(unittest.TestCase):
    """A RECONCILE receipt that recorded no head is accepted on its reviewed joined head: the
    Timeline Format 12/E1 delivery of 16 December 2026."""
    RUN = 49820952563
    HEAD = "82d4e8a5ad4376e6fc93b89bac74c4a4126c96cd"  # task/12/E1, joined onto the plan branch
    JOIN = "80db47616970bd25cbb59a22537118db19776d47"  # Where that head joins release/18/plan-12
    OLD_BASE = "7488101504f317d35bb6d35169e17a67bc75959e"  # What the receipt alone recorded
    REVIEW_ID = "7788334912"
    REVIEW = f"https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-{REVIEW_ID}"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=home / "state", execute=home / "permit", preflight=None,
                                    plan=None, lane=None, base_dir=home, limit=3, muse_cli_login=True)
        self.spec = test_ember_runner.EmberRunnerTests()._spec(repo="banodoco/astrid-agent",
                                                               proof="tests/test_inputs.py")
        self.args.plan = int(self.spec.plan)
        self.key = f"{self.spec.plan}/{self.spec.card}"
        self.branch = f"task/{self.key}"
        self.holder = f"{self.spec.lane}-{self.spec.plan}-{self.spec.card}-1"
        self.run_url = f"https://github.com/{self.spec.repo}/actions/runs/{self.RUN}"
        self.comment_url = self.spec.board_url + "#issuecomment-3"
        self.grant = dict(repo=self.spec.repo, paths=["src"], claims_left="none", integration="clean",
                          accept_sha=self.HEAD, proof_run=self.RUN, review=self.REVIEW)
        self.permit = dict(session="deploy", brief_sha256="hash", activation="approved",
                           expires="2099-01-01T00:00:00Z", cards={self.key: self.grant})
        self.args.execute.write_text(json.dumps(self.permit))
        # The delivery as E1 left it: RECONCILE on the parked base, no head and no proof of its own.
        job = d.Job(self.spec, self.holder, "codex", "gpt-6.3-astra", "high", ("src",))
        d.record(self.args.state_dir, job, "RECONCILE", reason="Proof trailer differs from the card",
                 base_sha=self.OLD_BASE)
        self.receipt = self.args.state_dir / (self.holder + ".json")
        self.original = self.receipt.read_bytes()
        self.binding = d.binding_path(self.args.state_dir, self.holder)
        self.report = dict(lane=self.spec.lane, mode="programmatic", session="deploy", brief_sha256="hash",
                           candidates=[], attention=[], holds=[])
        self.run = test_ember_runner.EmberRunnerTests()._push_run(self.HEAD, self.spec.proof, id=self.RUN)
        self.jobs = {"total_count": 1, "jobs": [dict(name="proof", run_id=self.RUN, run_attempt=1,
                                                     head_sha=self.HEAD, status="completed",
                                                     conclusion="success")]}
        self.review_body = (
            "run: release-18-lead\nmessage_id: r18-lead-opus-e1\nfrom: release-18-lead\n"
            "from_session: session_lead\nto: orchestrator, owner\nto_session: all\ntype: REVIEW\n"
            "reply_to: 7774493950\n\n"
            f"**Independent Opus review of Plan {self.spec.plan} {self.spec.card}, joined head "
            f"`{self.HEAD[:8]}`.** Read-only throughout.\n\nACCEPT\n\n**Reviewed.** "
            f"{self.spec.repo} `{self.branch}` at joined head {self.HEAD}. Run {self.RUN} used "
            f"`focused-proof.yml` on a push to `{self.branch}`.\n")
        self.board = []
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d.runner, "load_card_spec", self.spec)
        self.stub(d.runner, "_fetch_origin")
        self.stub(d, "check_upstream")
        self.stub(d, "authorize_refresh")
        self.holder_check = self.stub(d, "check_holder")
        self.stub(d, "reservation", (SimpleNamespace(workspace=None, number=self.spec.plan), {}))
        self.dispatcher = self.stub(d.dev, "_dev_dispatcher", dict(session="deploy"))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_comments", [])
        self.stub(d.dev, "_dev_role_ids", set())
        self.stub(d.dev, "_dev_task_row", SimpleNamespace(progress="holder: " + self.holder))
        self.stub(d.dev, "_dev_check_dependencies")
        self.states = self.stub(d.dev, "_dev_holder_states", side_effect=lambda *a, **k: [
            dict(card=self.spec.card, holder=self.holder, state="proof", ref="3")] if self.board else [])
        self.stub(d.dev, "_dev_worker_ready", (None, SimpleNamespace(from_role="worker", from_session=self.holder),
                  (None, self.spec.repo, self.branch, self.HEAD, f"{self.spec.proof} ({self.run_url})", "none")))
        self.stub(d, "remote_base", side_effect=self.destination)
        self.stub(d, "command", side_effect=lambda *a, **k: self.JOIN if a[:2] == ("git", "merge-base") else "")
        self.api = self.stub(d.runner, "_proof_api", side_effect=self.hosted)
        run = d.runner._run
        self.post = mock.Mock(side_effect=self.comment)
        self.stub(d.runner, "_run", side_effect=lambda cmd, **kw: (
            run(cmd, **kw) if cmd[0] == "git" else self.post(cmd, **kw)))
        self.invoke = self.stub(d, "invoke", SimpleNamespace(ok=True))
        self.stub(d, "progress_pr", side_effect=lambda jobs, title, do: do(None, "branch") or "pr")

    def stub(self, obj, name, value=None, **options):
        patch = mock.patch.object(obj, name, return_value=value, **options)
        self.addCleanup(patch.stop)
        return patch.start()

    def destination(self, clone, spec, head):
        """What `remote_base` reads: the destination tip, once the task branch holds `head`."""
        if head != self.HEAD:
            raise ValueError("remote task head changed during proof")
        return self.JOIN

    def hosted(self, repo, endpoint, deadline, *, payload=None):
        if endpoint == f"actions/runs/{self.RUN}":
            return self.run
        if endpoint == f"actions/runs/{self.RUN}/attempts/1/jobs?per_page=100":
            return self.jobs
        self.assertEqual((repo, endpoint), (d.runner.RECORDS_PROOF_REPO, f"issues/comments/{self.REVIEW_ID}"))
        if self.review_body is None:
            raise d.runner.ProofUnavailable(f"GitHub request failed at {endpoint}")
        return dict(id=self.REVIEW_ID, body=self.review_body)

    def comment(self, cmd, input_text, **kwargs):
        self.assertEqual(json.loads(self.binding.read_text())["status"], "PUBLISHING")
        self.assertEqual(cmd[:3], ["gh", "issue", "comment"])
        self.board.append(dict(id=3, body=input_text))
        return SimpleNamespace(stdout=self.comment_url)

    def binding_record(self):
        return json.loads(self.binding.read_text())

    def refused(self, message, **change):
        """One unmet condition: a `REFUSED` line naming it, and no binding, post or acceptance."""
        run, review, grant = self.run, self.review_body, dict(self.grant)
        self.run, self.review_body = change.get("run", run), change.get("review", review)
        self.grant.update(change.get("grant", {}))
        for name in ("proof_run", "review"):
            if self.grant.get(name) is None:
                self.grant.pop(name)
        self.args.execute.write_text(json.dumps(self.permit))
        self.dispatcher.return_value = dict(session=change.get("dispatcher", "deploy"))
        for name in ("skipped", "integrations"):
            self.report.pop(name, None)
        report = d.tick(self.args)
        try:
            self.assertEqual(report["skipped"], [dict(task=self.key, reason=mock.ANY)])
            self.assertRegex(report["skipped"][0]["reason"], message)
            self.assertEqual(d.refusal_lines(report["skipped"]),
                             [f"REFUSED {self.key}: {report['skipped'][0]['reason']}"])
        finally:
            self.run, self.review_body = run, review
            self.grant.clear()
            self.grant.update(grant)
            self.dispatcher.return_value = dict(session="deploy")
        self.assertFalse(self.binding.exists())
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.assertEqual(self.report.get("integrations", []), [])
        self.post.assert_not_called()
        self.invoke.assert_not_called()

    def test_e1_delivery_binds_publishes_once_and_is_accepted_without_rewriting_its_receipt(self):
        d.tick(self.args)
        binding = self.binding_record()
        self.assertEqual(binding["status"], "ACCEPTED", binding.get("reason"))
        self.assertEqual({k: binding[k] for k in ("kind", "head_sha", "base_sha", "run_id", "run_url",
                                                  "proof_event", "review", "comment", "closure_pr")},
                         dict(kind="reviewed-delivery", head_sha=self.HEAD, base_sha=self.JOIN, run_id=self.RUN,
                              run_url=self.run_url, proof_event="push", review=self.REVIEW,
                              comment=self.comment_url, closure_pr="pr"))
        self.assertEqual(binding["receipt_sha256"], hashlib.sha256(self.original).hexdigest())
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.assertEqual(d.receipts(self.args.state_dir), [json.loads(self.original)])
        self.assertEqual(self.report["integrations"], [f"{self.key}: accepted, confirm closure PR lands"])
        self.assertNotIn("skipped", self.report)  # Nothing was refused on the way to ACCEPTED.
        # One READY-PROOF as the holder, naming the joined head, the card's selectors and the push run.
        self.post.assert_called_once()
        self.assertIn(f"READY-PROOF {self.spec.repo} {self.branch} {self.HEAD} {self.spec.proof} "
                      f"({self.run_url}) claims left: none", self.board[0]["body"])
        self.assertIn(f"from_session: {self.holder}\n", self.board[0]["body"])
        self.invoke.assert_called_once()
        self.assertEqual(self.invoke.call_args.args[2][-2:], ["--ready-proof", self.comment_url])
        # The existing read path read the run, its jobs and the review comment, then acceptance
        # revalidated the same run. Nothing was dispatched.
        bound = [f"actions/runs/{self.RUN}", f"actions/runs/{self.RUN}/attempts/1/jobs?per_page=100"]
        read = bound[:1] + bound + [f"issues/comments/{self.REVIEW_ID}"]
        self.assertEqual([call.args[1] for call in self.api.call_args_list], read + bound)
        self.assertTrue(all(call.kwargs.get("payload") is None for call in self.api.call_args_list))
        # A later pass accepts and posts nothing more.
        d.tick(self.args)
        self.assertEqual((self.post.call_count, self.invoke.call_count), (1, 1))
        self.assertNotIn("skipped", self.report)

    def test_refuses_a_moved_head_another_heads_run_a_failed_run_and_a_missing_or_negative_review(self):
        other = "c" * 40
        plan, card = self.spec.plan, self.spec.card
        self.refused(f"accept_sha {other} is not the head of {self.branch}", grant=dict(accept_sha=other))
        self.refused("does not match expected workflow and head",
                     run=dict(self.run, head_sha=other, head_commit=dict(id=other)))
        self.refused("hosted proof failure", run=dict(self.run, conclusion="failure"))
        self.refused("was triggered by schedule", run=dict(self.run, event="schedule"))
        self.refused("is a push of .github/workflows/other.yml", run=dict(self.run, path=".github/workflows/other.yml"))
        self.refused("does not say ACCEPT", review=self.review_body.replace("\nACCEPT\n", "\nHOLD\n"))
        self.refused(f"does not name head {self.HEAD}", review=self.review_body.replace(self.HEAD, other))
        self.refused(f"does not name card {self.key}", review=self.review_body.replace(f"{plan}/{card}", "12/E1"))
        self.refused("is a STATUS, not a REVIEW", review=self.review_body.replace("type: REVIEW", "type: STATUS"))
        self.refused("is not a board message", review="Accepted after a look.")
        self.refused("is the holder's own, not an independent review",
                     review=self.review_body.replace("from_session: session_lead", f"from_session: {self.holder}"))
        self.refused("GitHub request failed at issues/comments/", review=None)
        self.refused("grant review beside accept_sha", grant=dict(review=None))
        self.refused("grant proof_run and review beside accept_sha", grant=dict(proof_run=None, review=None))
        self.refused("accept_sha must be the full 40-character SHA", grant=dict(accept_sha=self.HEAD[:12]))
        self.refused("proof_run must be the id", grant=dict(proof_run=str(self.RUN)))
        self.refused("review must be the URL of the review comment", grant=dict(review=self.REVIEW_ID))
        self.refused('the grant needs "integration": "clean"', grant={"integration": None})
        self.refused("grant claims_left 'visual' differs from the receipt's 'none'", grant=dict(claims_left="visual"))
        self.refused("wrong dispatcher for binding a reviewed delivery", dispatcher="other")

    def test_the_receipt_leaving_claims_unproved_is_refused_as_before(self):
        row = json.loads(self.original)
        d.save(self.receipt, dict(row, claims_left="visual"))
        self.grant["claims_left"] = "visual"
        self.args.execute.write_text(json.dumps(self.permit))
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(
            task=self.key, reason="the receipt leaves claims unproved (visual): acceptance needs claims_left none")])
        self.assertFalse(self.binding.exists())
        self.post.assert_not_called()
        self.invoke.assert_not_called()

    def test_an_explicit_grant_that_cannot_act_is_refused_by_name_never_skipped(self):
        row = json.loads(self.original)
        ready = dict(row, status="READY-PROOF", head_sha=self.HEAD, run_id=9, selectors=self.spec.proof,
                     run_url=self.run_url, comment=self.comment_url)
        alone = dict(self.grant)
        for name in ("proof_run", "review"):
            alone.pop(name)
        for status, grant, reason in (
                ("RECONCILE", alone, "RECONCILE receipt has no published proof: grant proof_run and review "
                                    "beside accept_sha to accept its reviewed joined head, or bind a dispatched "
                                    "proof with --bind-proof"),
                ("READY-PROOF", dict(self.grant), "proof_run and review bind a RECONCILE delivery, but this "
                                                  "receipt is READY-PROOF: accept its own proof with accept_sha alone"),
                ("CLAIMED", alone, "receipt is CLAIMED: accept_sha accepts a READY-PROOF or PROVING receipt, "
                                   "or a RECONCILE receipt with proof_run and review"),
                ("ACCEPTED", dict(self.grant), None)):
            with self.subTest(status=status):
                d.save(self.receipt, dict(ready if status != "RECONCILE" else row, status=status))
                self.grant.clear()
                self.grant.update(grant)
                self.args.execute.write_text(json.dumps(self.permit))
                self.report["skipped"] = []
                d.tick(self.args)
                self.assertEqual(self.report["skipped"], [dict(task=self.key, reason=reason)] if reason else [])

    def test_the_pass_prints_each_refused_grant_and_records_it(self):
        d.save(self.receipt, dict(json.loads(self.original), status="CLAIMED"))
        refused = dict(task=self.key, reason="receipt is CLAIMED: accept_sha accepts a READY-PROOF or PROVING "
                                            "receipt, or a RECONCILE receipt with proof_run and review")
        argv = ["task_dispatch.py", "--plan", self.spec.plan, "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", argv), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = d.main()
        # The JSON, the printed line and the pass record each carry the card and its unmet condition.
        self.assertEqual((code, json.loads(out.getvalue())["skipped"]), (0, [refused]))
        self.assertEqual(err.getvalue().splitlines(), [f"REFUSED {self.key}: {refused['reason']}"])
        saved = json.loads((self.args.state_dir / "passes" / f"plan-{self.spec.plan}.json").read_text())
        self.assertEqual((saved["exit"], saved["skipped"]), (0, [refused]))

    def test_preflight_proposes_the_acceptance_and_writes_nothing(self):
        self.args.preflight, self.args.execute = self.args.execute, None
        report = d.tick(self.args)
        self.assertEqual(report["integrations"],
                         [f"{self.key}: proposed acceptance of reviewed head {self.HEAD}, revalidate at execution"])
        self.assertFalse(self.binding.exists())
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.post.assert_not_called()
        self.invoke.assert_not_called()
        self.assertEqual([call.args[1] for call in self.api.call_args_list][-1],
                         f"issues/comments/{self.REVIEW_ID}")

    def test_a_crash_around_the_post_publishes_once_then_reads_back_the_original(self):
        with mock.patch.object(d.runner, "focus_result", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "BOUND")
        self.post.assert_not_called()
        save = d.save

        def interrupted(target, entry):
            if target == self.binding and entry.get("status") == "READY-PROOF":
                raise OSError("disk unavailable")
            save(target, entry)

        with mock.patch.object(d, "save", interrupted):
            with self.assertRaises(OSError):
                d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "PUBLISHING")
        self.assertEqual(len(self.board), 1)
        # The next pass reads the posted READY-PROOF back through the holder check. Never a resend.
        self.holder_check.side_effect = lambda job, proof=None: (
            self.comment_url if proof and proof["status"] == "PUBLISHING" else None)
        d.tick(self.args)
        self.assertEqual((self.binding_record()["status"], self.binding_record()["comment"]),
                         ("ACCEPTED", self.comment_url), self.binding_record().get("reason"))
        self.assertEqual(len(self.board), 1)
        self.invoke.assert_called_once()
        self.assertEqual(self.receipt.read_bytes(), self.original)

    def test_a_refused_acceptance_is_recorded_in_the_binding_and_named_on_later_passes(self):
        self.states.side_effect = lambda *a, **k: []  # The board no longer awaits this proof.
        d.tick(self.args)
        binding = self.binding_record()
        self.assertEqual((binding["status"], binding["reason"]),
                         ("RECONCILE", "the board no longer awaits this exact proof"))
        self.assertEqual(self.report["integrations"], [f"{self.key}: orchestrator: reconcile holder, remote "
                         "heads, proof and progress before retry (the board no longer awaits this exact proof)"])
        self.assertEqual(self.report["holds"], self.report["integrations"])
        self.invoke.assert_not_called()
        self.assertEqual(len(self.board), 1)
        d.tick(self.args)
        self.assertEqual(self.report["skipped"], [dict(
            task=self.key, reason="binding already RECONCILE: the board no longer awaits this exact proof")])
        self.assertEqual(len(self.board), 1)
        self.invoke.assert_not_called()
        self.assertEqual(self.receipt.read_bytes(), self.original)
