"""Bounded integration on a later pass, including the actual Otto acceptance transition."""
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
