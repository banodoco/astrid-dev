"""Bounded integration on a later pass, including the actual Otto acceptance transition."""
import contextlib
import hashlib
import io
import json
from dataclasses import replace
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import zipfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import authority_fixture
import test_ember_runner

PROGRESS_PR = d.progress_pr  # The real one, for the tests that run it inside an acceptance.

STAMP = "2026-12-15T10:00:00.1234567Z "  # Each line of a GitHub Actions job log carries a timestamp.
PASSED_CASE = '<testcase classname="tests.test_inputs" name="test_one" time="0.1"/>'
SKIPPED_CASE = '<testcase classname="tests.test_inputs" name="test_two"><skipped type="pytest.skip"/></testcase>'
PROOF_XML = f'<testsuites><testsuite name="tests/test_inputs.py" tests="1">{PASSED_CASE}</testsuite></testsuites>'
PROOF_LOG = (f"{STAMP}PASSED tests/test_inputs.py::test_one\n"
             f"{STAMP}========== 1 passed in 0.10s ==========\n")


class DispatchAcceptTests(unittest.TestCase):
    def setUp(self):
        self.live = authority_fixture.install(self, None)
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
        self.report = dict(lane=spec.lane, mode="programmatic", session=session, brief_sha256=hashlib.sha256(b"").hexdigest(),
                           candidates=[], attention=[], holds=[])
        self.grant = dict(repo=spec.repo, paths=["demo.py"], claims_left="none",
                          integration="clean", accept_sha=head)
        self.permit = dict(session=session, brief_sha256=self.report["brief_sha256"], activation="approved",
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
        self.stub(d, "command", json.dumps({"content": ""}))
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
        # What GitHub says of the accepted tip against the destination's head.
        self.compare, self.compared = dict(status="ahead", ahead_by=2, behind_by=0), []
        self.stub(d.dev, "_dev_api", side_effect=lambda method, endpoint, payload=None: (
            self.compared.append(endpoint), self.compare)[1])
        self.clean = self.stub(d, "clean_forward", ("d"*40, None))
        self.dispatch = self.stub(d.runner, "dispatch_focus", 11)
        if not real_proof:
            self.lookup = self.stub(d.runner, "push_focus", 11)
            self.green = self.stub(d.runner, "focus_green", True)
        self.invoke = self.stub(d, "invoke", SimpleNamespace(ok=True))
        self.pr = self.stub(d, "progress_pr", side_effect=lambda jobs, title, do, state_dir: do(None, "branch") or "pr")

    def closure_host(self, failure):
        """The real `progress_pr` inside the acceptance, on a host whose progress PR listing fails as
        `failure`."""
        d.progress_pr.side_effect = PROGRESS_PR

        def command(*argv, cwd=None):
            if argv[:2] == ("gh", "api") and "/contents/" in argv[2]:
                return json.dumps({"content": ""})
            if argv[:2] == ("gh", "api") and argv[2].startswith(f"repos/{d.runner.RECORDS_PROOF_REPO}/pulls?"):
                raise failure
            return ""  # No real git: the clone, branch, commit and push are no-ops.

        self.stub(d, "command", side_effect=command)
        self.stub(d, "load_workspace")
        self.stub(d, "context", SimpleNamespace(path=Path("plans/125")))
        scratch = tempfile.mkdtemp(prefix="dispatch-")
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        self.stub(d.tempfile, "TemporaryDirectory", side_effect=lambda **kw: contextlib.nullcontext(scratch))

    def test_a_closure_pr_refused_by_github_is_recorded_and_any_other_failed_call_stops_the_acceptance(self):
        """The closure PR of an acceptance is a record too. A listing GitHub refused outright (exit 4)
        leaves the acceptance ACCEPTED with `PR to open: …` as its closure PR and creates nothing, since
        a PR may already be open; an HTTP 502 answer, which may have changed something, stops the
        acceptance before `task accept` and names the call."""
        key = f"{self.spec.plan}/{self.spec.card}"
        listing = f"repos/{d.runner.RECORDS_PROOF_REPO}/pulls?state=open&base=main&per_page=100&page=1&sort=created&direction=asc"
        refused = subprocess.CalledProcessError(4, ["gh", "api", listing], stderr="gh: unserved call")
        failed = subprocess.CalledProcessError(1, ["gh", "api", listing], stderr="gh: HTTP 502: Bad Gateway (HTTP 502)")
        for failure, status in ((refused, "ACCEPTED"), (failed, "RECONCILE")):
            with self.subTest(exit=failure.returncode):
                self.install("deploy", "worker", "a"*40, "b"*40, self.spec.board_url + "#issuecomment-7")
                self.synthetic()
                self.closure_host(failure)
                with contextlib.redirect_stderr(io.StringIO()):
                    d.tick(self.args)  # The forward merge's push proof is polled first.
                    report = d.tick(self.args)
                row = self.status()
                self.assertEqual(row["status"], status, row)
                if status == "ACCEPTED":
                    self.invoke.assert_called_once()
                    self.assertEqual(row["closure_pr"], f"PR to open: {d.runner.RECORDS_PROOF_REPO} "
                                    f"{row['closure_branch']} -> main ({d.reason(refused)})")
                    self.assertEqual(report["integrations"], [f"{key}: accepted, confirm closure PR lands"])
                else:
                    self.invoke.assert_not_called()  # The acceptance never reached `task accept`.
                    self.assertEqual(row["reason"], d.reason(failed))
                    self.assertEqual(report["integrations"], [f"{key}: orchestrator: reconcile holder, remote heads, "
                                                               f"proof and progress before retry ({d.reason(failed)})"])

    def test_a_head_the_destination_does_not_contain_is_never_closed(self):
        """`107/R1.13` was closed on `9fee650a8` while one commit ahead and three behind the plan branch.
        Acceptance closes only on a head that holds the destination's tip."""
        key = f"{self.spec.plan}/{self.spec.card}"
        self.synthetic()
        self.base.return_value = "a" * 40  # The destination is where the proof joined it: no forward merge.
        self.compare = dict(status="diverged", ahead_by=1, behind_by=3)
        report = d.tick(self.args)
        self.invoke.assert_not_called()
        row = self.status()
        self.assertEqual(row["status"], "RECONCILE")
        self.assertIn("does not contain release/17/plan-125@aaaaaaaaaaaa (diverged: 1 ahead, 3 behind)",
                      row["reason"])
        self.assertEqual(self.compared, [f"/repos/{self.spec.repo}/compare/{'a' * 40}...{'b' * 40}?per_page=1"])
        self.assertIn(key, report["integrations"][0])
        # The same head on a destination it holds is accepted.
        self.install("deploy", "worker", "a"*40, "b"*40, self.spec.board_url + "#issuecomment-7")
        self.compare = dict(status="ahead", ahead_by=1, behind_by=0)
        d.tick(self.args)
        self.invoke.assert_called_once()
        self.assertEqual(self.status()["status"], "ACCEPTED")

    def status(self):
        return d.receipts(self.args.state_dir)[0]

    def spent(self, **fields):
        """The holder's receipt as an earlier retry left it: its ruling `9300` already consumed."""
        target = self.args.state_dir / "worker.json"
        row = json.loads(target.read_text())
        d.save(target, dict(row, approval="9300", consumed=["9300"], **fields))

    def ruling(self, approval):
        """This pass's admitted acceptance ruling (`approvals`/`oneoffs`) beside its whole grant, or none at all."""
        key = f"{self.spec.plan}/{self.spec.card}"
        self.permit.update(cards={key: self.grant} if approval else {}, approvals={key: approval} if approval else {},
                           oneoffs={key: self.grant} if approval else {})
        self.args.execute.write_text(json.dumps(self.permit))

    def test_an_acceptance_records_its_ruling_through_persist_and_a_fresh_tick_finishes_the_forward_proof(self):
        """The real `integrate_ready -> accept_product -> persist` path for an ordinary receipt: forward merge on one
        tick, acceptance on the next, the retry's id and the acceptance's both kept, nothing written twice."""
        self.synthetic()
        self.spent()
        self.ruling("9301")
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)                       # the forward merge is pushed and its proof requested
        row = self.status()
        self.assertEqual((row["status"], row["consumed"], row["accept_grant"]), ("PROVING", ["9300", "9301"], self.grant))
        self.assertEqual(self.clean.call_count, 1)
        # a fresh tick: the ruling is spent and gone from the board, so no pass admits it, yet the proof is finished
        self.ruling(None)
        with contextlib.redirect_stderr(io.StringIO()):
            report = d.tick(self.args)
        row = self.status()
        self.assertEqual((row["status"], row["consumed"]), ("ACCEPTED", ["9300", "9301"]))
        self.assertEqual((self.clean.call_count, self.invoke.call_count), (1, 1))  # the forward merge and accept once each
        self.assertEqual(report["integrations"], [f"{self.spec.plan}/{self.spec.card}: accepted, confirm closure PR lands"])
        self.assertEqual(d.consumed_approvals(self.args.state_dir), {"9300", "9301"})
        # nothing repeats afterwards
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        self.assertEqual((self.clean.call_count, self.invoke.call_count), (1, 1))

    def test_a_continuation_stays_inside_the_lane_and_a_fresh_acceptance_is_not_a_continuation(self):
        self.synthetic()
        self.ruling("9301")
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        self.assertEqual(self.status()["status"], "PROVING")
        # the lane no longer holds the attempt's repository: the recorded grant is not continued
        self.ruling(None)
        self.permit["allowed_repos"] = ["banodoco/astrid-app"]
        self.args.execute.write_text(json.dumps(self.permit))
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        self.assertEqual((self.status()["status"], self.invoke.call_count), ("PROVING", 0))
        # a receipt that never started an acceptance has no grant to continue
        self.assertEqual(d.continued_acceptance(self.permit, dict(status="READY-PROOF")), {})
        self.assertEqual(d.continued_acceptance(dict(self.permit, allowed_repos=[self.spec.repo]), self.status()), self.grant)

    def unrelated(self, kind):
        """A new, valid ruling B for the same card, arriving while A's acceptance is still proving."""
        key = f"{self.spec.plan}/{self.spec.card}"
        if kind == "short":  # `{"retry_after": holder}` enters overlays and approvals, never cards
            self.permit.update(cards={}, overlays={key: {"retry_after": "worker"}}, approvals={key: "9302"},
                               oneoffs={key: {"retry_after": "worker"}})
        else:                # a whole B that would win the card lookup ahead of A's saved grant
            other = dict(self.grant, accept_sha="e" * 40)
            self.permit.update(cards={key: other}, overlays={}, approvals={key: "9302"}, oneoffs={key: other})
        self.args.execute.write_text(json.dumps(self.permit))

    def test_a_proving_acceptance_finishes_under_its_own_grant_beside_an_unrelated_fresh_ruling(self):
        for kind in ("short", "whole"):
            with self.subTest(kind=kind):
                self.setUp()
                self.synthetic()
                self.spent()
                self.ruling("9301")
                with contextlib.redirect_stderr(io.StringIO()):
                    d.tick(self.args)
                before = self.status()
                self.assertEqual((before["status"], before["consumed"], before["accept_grant"]),
                                 ("PROVING", ["9300", "9301"], self.grant))
                self.unrelated(kind)
                with contextlib.redirect_stderr(io.StringIO()):
                    d.tick(self.args)
                row = self.status()
                self.assertEqual((row["status"], row["consumed"], row["accept_grant"]),
                                 ("ACCEPTED", ["9300", "9301"], self.grant))     # A's, and only A's, ids
                self.assertEqual((self.clean.call_count, self.invoke.call_count), (1, 1))   # nothing pushed or accepted twice
                self.assertEqual(d.consumed_approvals(self.args.state_dir), {"9300", "9301"})  # B is still unspent
                self.assertEqual(self.invoke.call_args.args[2][:2], [self.spec.plan, self.spec.card])
                self.assertNotIn("e" * 40, json.dumps(self.invoke.call_args.args[2]))        # never B's head

    def test_a_bound_proving_acceptance_finishes_under_its_own_grant_with_its_receipt_bytes_untouched(self):
        for kind in ("short", "whole"):
            with self.subTest(kind=kind):
                self.setUp()
                self.synthetic()
                folder, holder = self.args.state_dir, "worker"
                target = folder / "worker.json"
                row = json.loads(target.read_text())
                d.save(target, dict(row, status="RECONCILE", approval="9300", consumed=["9300"]))
                original = target.read_bytes()
                sidecar = d.binding_path(folder, holder)
                d.save(sidecar, dict(kind="external-proof", receipt=holder + ".json", receipt_sha256=hashlib.sha256(original).hexdigest(),
                                     plan=row["plan"], card=row["card"], lane=row["lane"], holder=holder, repo=row["repo"],
                                     branch=f"task/{row['plan']}/{row['card']}", base_sha=row["base_sha"], head_sha=row["head_sha"],
                                     selectors=row["selectors"], run_id=9, run_attempt=1, run_url=self.run_url,
                                     proof_event="workflow_dispatch", status="READY-PROOF", comment=row["comment"]))
                self.ruling("9301")
                with contextlib.redirect_stderr(io.StringIO()):
                    d.tick(self.args)
                self.unrelated(kind)
                with contextlib.redirect_stderr(io.StringIO()):
                    d.tick(self.args)
                bound = json.loads(sidecar.read_text())
                self.assertEqual((bound["status"], bound["consumed"], bound["accept_grant"]),
                                 ("ACCEPTED", ["9300", "9301"], self.grant))
                self.assertEqual((self.clean.call_count, self.invoke.call_count), (1, 1))
                self.assertEqual(target.read_bytes(), original)
                self.assertIsNotNone(d.read_binding(folder, d.receipts(folder)[0]))
                self.assertEqual(d.consumed_approvals(folder), {"9300", "9301"})

    def test_an_integrating_acceptance_stays_blocked_beside_any_fresh_ruling(self):
        """An acceptance cut short may have written: it waits for a readback and is never replayed or re-admitted."""
        self.synthetic()
        self.spent(status="INTEGRATING", accept_grant=self.grant)
        self.ruling("9301")
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        self.assertEqual((self.status()["status"], self.clean.call_count, self.invoke.call_count), ("INTEGRATING", 0, 0))
        self.unrelated("whole")
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        self.assertEqual((self.status()["status"], self.clean.call_count, self.invoke.call_count), ("INTEGRATING", 0, 0))
        self.assertEqual(d.consumed_approvals(self.args.state_dir), {"9300"})
        self.assertEqual(d.continued_acceptance(self.permit, self.status()), {})

    def test_an_external_binding_keeps_its_receipt_bytes_and_carries_the_consumed_ids_in_its_sidecar(self):
        self.synthetic()
        holder, folder = "worker", self.args.state_dir
        target = folder / "worker.json"
        row = json.loads(target.read_text())
        d.save(target, dict(row, status="RECONCILE", approval="9300", consumed=["9300"]))
        original = target.read_bytes()
        digest = hashlib.sha256(original).hexdigest()
        sidecar = d.binding_path(folder, holder)
        base = dict(kind="external-proof", receipt=holder + ".json", receipt_sha256=digest, plan=row["plan"], card=row["card"],
                    lane=row["lane"], holder=holder, repo=row["repo"], branch=f"task/{row['plan']}/{row['card']}",
                    base_sha=row["base_sha"], head_sha=row["head_sha"], selectors=row["selectors"], run_id=9, run_attempt=1,
                    run_url=self.run_url, proof_event="workflow_dispatch", status="READY-PROOF", comment=row["comment"])
        d.save(sidecar, base)
        self.ruling("9301")
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        bound = json.loads(sidecar.read_text())
        self.assertEqual((bound["status"], bound["consumed"], bound["accept_grant"]), ("PROVING", ["9300", "9301"], self.grant))
        self.assertEqual(target.read_bytes(), original)          # the digest-bound receipt is never rewritten
        self.assertIsNotNone(d.read_binding(folder, d.receipts(folder)[0]))  # and the sidecar still describes it
        self.ruling(None)
        with contextlib.redirect_stderr(io.StringIO()):
            d.tick(self.args)
        bound = json.loads(sidecar.read_text())
        self.assertEqual((bound["status"], self.invoke.call_count, self.clean.call_count), ("ACCEPTED", 1, 1))
        self.assertEqual(target.read_bytes(), original)
        self.assertIsNotNone(d.read_binding(folder, d.receipts(folder)[0]))
        # both ids read back, from the receipt that spent the retry and the sidecar that spent the acceptance
        self.assertEqual(d.consumed_approvals(folder), {"9300", "9301"})
        self.assertEqual(d.consumed_of(folder, holder), {"9300", "9301"})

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
        self.stub(d, "require_destination_reached")  # The scratch repository has no GitHub compare.
        self.stub(d, "current")
        self.stub(d, "rest", {"content": ""})
        self.stub(d, "queue", self.report)
        pr = self.stub(d, "progress_pr", side_effect=lambda jobs, title, do, state_dir: do(f.workspace, "branch") or "pr")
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
        self.live = authority_fixture.install(self, None)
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
        self.review_url, self.tip = self.REVIEW, self.JOIN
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
        self.jobs = {"total_count": 1, "jobs": [dict(id=5, name="proof", run_id=self.RUN, run_attempt=1,
                                                     head_sha=self.HEAD, status="completed",
                                                     conclusion="success")]}
        # The proof's own record: its artifact's `source-binding.json` names the head and the selectors
        # it ran, its JUnit report holds the one test passed and its job log holds no pytest command.
        self.source_binding = dict(head_sha=self.HEAD, selectors=[self.spec.proof])
        self.xml, self.log, self.head_message = PROOF_XML, PROOF_LOG, ""
        self.review_body = (
            "run: release-18-lead\nmessage_id: r18-lead-opus-e1\nfrom: release-18-lead\n"
            "from_session: session_lead\nto: orchestrator, owner\nto_session: all\ntype: REVIEW\n"
            "reply_to: 7774493950\n\n"
            f"ACCEPT\n\n**Independent Opus review of Plan {self.spec.plan} {self.spec.card}, joined head "
            f"`{self.HEAD[:8]}`.** Read-only throughout.\n\n**Reviewed.** "
            f"{self.spec.repo} `{self.branch}` at joined head {self.HEAD}. Run {self.RUN} used "
            f"`focused-proof.yml` on a push to `{self.branch}`.\n")
        self.board = []
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d.runner, "load_card_spec", self.spec)
        self.stub(d.runner, "_fetch_origin")
        self.stub(d, "check_upstream")
        self.stub(d, "check_live")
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
        self.stub(d, "command", side_effect=lambda *a, **k: (
            self.JOIN if a[:2] == ("git", "merge-base") else self.head_message if a[:2] == ("git", "show") else ""))
        self.api = self.stub(d.runner, "_proof_api", side_effect=self.hosted)
        self.stub(d.runner, "_proof_download", side_effect=self.download)
        run = d.runner._run
        self.post = mock.Mock(side_effect=self.comment)
        self.stub(d.runner, "_run", side_effect=lambda cmd, **kw: (
            run(cmd, **kw) if cmd[0] == "git" else self.post(cmd, **kw)))
        self.invoke = self.stub(d, "invoke", SimpleNamespace(ok=True))
        self.stub(d, "progress_pr", side_effect=lambda jobs, title, do, state_dir: do(None, "branch") or "pr")

    def stub(self, obj, name, value=None, **options):
        patch = mock.patch.object(obj, name, return_value=value, **options)
        self.addCleanup(patch.stop)
        return patch.start()

    def destination(self, clone, spec, head):
        """What `remote_base` reads: the destination tip, once the task branch holds `head`."""
        if head != self.HEAD:
            raise ValueError("remote task head changed during proof")
        return self.tip

    def hosted(self, repo, endpoint, deadline, *, payload=None):
        if endpoint == f"actions/runs/{self.RUN}":
            return self.run
        if endpoint == f"actions/runs/{self.RUN}/attempts/1/jobs?per_page=100":
            return self.jobs
        if endpoint == f"actions/runs/{self.RUN}/artifacts?per_page=100":
            return dict(total_count=1, artifacts=[dict(id=7, name=f"focused-proof-{self.RUN}-1", expired=False)])
        self.assertEqual((repo, endpoint), (d.runner.RECORDS_PROOF_REPO, f"issues/comments/{self.REVIEW_ID}"))
        if self.review_body is None:
            raise d.runner.ProofUnavailable(f"GitHub request failed at {endpoint}")
        return dict(id=self.REVIEW_ID, html_url=self.review_url, body=self.review_body)

    def download(self, repo, endpoint, deadline):
        if endpoint == "actions/artifacts/7/zip":
            archive = io.BytesIO()
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("proof-1.xml", self.xml)
                z.writestr("reports/source-binding.json", json.dumps(self.source_binding))
            return archive.getvalue()
        self.assertEqual(endpoint, "actions/jobs/5/logs")
        return self.log.encode()

    def comment(self, cmd, input_text, **kwargs):
        self.assertEqual(json.loads(self.binding.read_text())["status"], "PUBLISHING")
        self.assertEqual(cmd[:3], ["gh", "issue", "comment"])
        self.board.append(dict(id=3, body=input_text))
        return SimpleNamespace(stdout=self.comment_url)

    def binding_record(self):
        return json.loads(self.binding.read_text())

    def unbind(self):
        """Back to the delivery before its binding, for another binding of the same receipt."""
        self.binding.unlink()
        self.board.clear()
        self.invoke.reset_mock()
        self.post.reset_mock(side_effect=True)
        self.post.side_effect = self.comment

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
        # The binding read the run, its jobs, the proof's own artifact and log and the review comment;
        # acceptance then revalidated the same run. Nothing was dispatched.
        bound = [f"actions/runs/{self.RUN}", f"actions/runs/{self.RUN}/attempts/1/jobs?per_page=100"]
        read = bound[:1] * 2 + bound[1:] * 2 + [f"actions/runs/{self.RUN}/artifacts?per_page=100",
                                               f"issues/comments/{self.REVIEW_ID}"]
        self.assertEqual([call.args[1] for call in self.api.call_args_list], read + bound)
        self.assertTrue(all(call.kwargs.get("payload") is None for call in self.api.call_args_list))
        # A later pass accepts and posts nothing more.
        d.tick(self.args)
        self.assertEqual((self.post.call_count, self.invoke.call_count), (1, 1))
        self.assertNotIn("skipped", self.report)

    ACTIONS = ["claim", "reserve", "spawn", "relay", "push", "pr", "proof", "reap"]

    def test_a_reviewed_delivery_posts_its_proof_once_and_only_while_proof_is_permitted(self):
        self.permit["actions"] = [a for a in self.ACTIONS if a != "proof"]
        self.args.execute.write_text(json.dumps(self.permit))
        report = d.tick(self.args)
        self.assertRegex(report["skipped"][0]["reason"], "does not permit proof")
        self.post.assert_not_called()               # zero proof posts, before acceptance could evaluate anything
        self.invoke.assert_not_called()
        self.assertFalse(self.binding.exists())
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.permit["actions"] = self.ACTIONS
        self.args.execute.write_text(json.dumps(self.permit))
        self.report.pop("skipped", None)
        d.tick(self.args)
        self.post.assert_called_once()              # exactly one READY-PROOF with `proof`

    def test_a_reviewed_acceptance_records_its_ruling_in_the_sidecar_and_never_in_the_receipt(self):
        self.permit.update(approvals={self.key: "9301"}, oneoffs={self.key: self.grant})
        self.args.execute.write_text(json.dumps(self.permit))
        d.tick(self.args)
        binding = self.binding_record()
        self.assertEqual((binding["status"], binding["consumed"]), ("ACCEPTED", ["9301"]))
        self.assertEqual(binding["accept_grant"], self.grant)
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.assertEqual(binding["receipt_sha256"], hashlib.sha256(self.original).hexdigest())
        self.assertIsNotNone(d.read_binding(self.args.state_dir, d.receipts(self.args.state_dir)[0]))
        self.assertEqual(d.consumed_approvals(self.args.state_dir), {"9301"})
        # the ruling is gone on a fresh tick: nothing is written twice
        self.permit.update(approvals={}, oneoffs={})
        self.args.execute.write_text(json.dumps(self.permit))
        d.tick(self.args)
        self.assertEqual((self.post.call_count, self.invoke.call_count), (1, 1))

    def test_refuses_a_moved_head_another_heads_run_a_failed_run_and_a_missing_or_negative_review(self):
        other = "c" * 40
        plan, card = self.spec.plan, self.spec.card
        self.refused(f"accept_sha {other} is not the head of {self.branch}", grant=dict(accept_sha=other))
        self.refused("does not match expected workflow and head",
                     run=dict(self.run, head_sha=other, head_commit=dict(id=other)))
        self.refused("hosted proof failure", run=dict(self.run, conclusion="failure"))
        self.refused("was triggered by schedule", run=dict(self.run, event="schedule"))
        self.refused("is a push of .github/workflows/other.yml", run=dict(self.run, path=".github/workflows/other.yml"))
        self.refused("does not open with ACCEPT or state Verdict: ACCEPT",
                     review=self.review_body.replace("\nACCEPT\n", "\nHOLD\n"))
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

    def test_a_push_or_dispatch_run_must_prove_the_cards_selectors_from_its_own_record(self):
        """The run object omits `inputs`: a green run of other selectors, or one recording none, binds nothing."""
        other, none = dict(head_sha=self.HEAD, selectors=["tests/test_other.py"]), dict(head_sha=self.HEAD)
        dispatch = test_ember_runner.EmberRunnerTests()._product_run(self.HEAD, id=self.RUN, run_attempt=1)
        for run in (self.run, dispatch):
            for record in (other, none):
                with self.subTest(event=run["event"], record=record):
                    self.run, self.source_binding = run, record
                    self.refused("proof selector is not proven as")
        self.post.assert_not_called()
        # Each event's own record of exactly the card's selectors is the proof.
        for run in (self.run, dispatch):
            with self.subTest(event=run["event"]):
                self.run, self.source_binding = run, dict(head_sha=self.HEAD, selectors=[self.spec.proof])
                d.tick(self.args)
                self.assertEqual((self.binding_record()["status"], self.binding_record()["proof_event"]),
                                 ("ACCEPTED", run["event"]), self.binding_record().get("reason"))
                self.unbind()

    def test_the_review_comment_must_be_the_granted_one_on_the_cards_or_the_leads_board(self):
        records = f"https://github.com/{d.runner.RECORDS_PROOF_REPO}/issues/"
        card = f"{records}{self.spec.board_number}#issuecomment-{self.REVIEW_ID}"
        other = f"{records}1#issuecomment-{self.REVIEW_ID}"
        # A comment is fetched by id alone: a URL on another board, a comment that is not at the granted
        # URL, or one that reports no URL of its own, is refused before anything is written.
        self.refused(f"review comment {self.REVIEW_ID} is at {self.REVIEW}, not at {other} on the card's board",
                     grant=dict(review=other))
        self.review_url = other
        self.refused(f"review comment {self.REVIEW_ID} is at {other}, not at {card} on the card's board",
                     grant=dict(review=card))
        self.review_url = None
        self.refused(f"review comment {self.REVIEW_ID} is at None, not at {card} on the card's board",
                     grant=dict(review=card))
        self.review_url = card
        d.tick(self.args)
        self.assertEqual((self.binding_record()["status"], self.binding_record()["review"]),
                         ("ACCEPTED", card), self.binding_record().get("reason"))
        self.unbind()

    def test_a_destination_that_moved_is_refused_never_forward_merged_into_new_ci(self):
        clean = self.stub(d, "clean_forward", ("d" * 40, None))
        dispatch = self.stub(d.runner, "dispatch_focus", 11)
        push = self.stub(d.runner, "push_focus", 11)
        self.tip = "c" * 40  # The plan branch moved on from the commit the head joined.
        self.refused("destination moved: join and prove first")
        # A preflight refuses the same way: it proposes no integration and focused rerun.
        self.args.preflight, self.args.execute = self.args.execute, None
        for name in ("skipped", "integrations"):
            self.report.pop(name, None)
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task=self.key, reason="destination moved: join and prove first")])
        self.assertNotIn("integrations", report)
        # Published, then the destination moved before acceptance: refused again and recorded, with no
        # merge, push, dispatch or acceptance.
        self.args.execute, self.args.preflight = self.args.preflight, None
        self.tip = self.JOIN
        with mock.patch.object(d, "accept_product", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "READY-PROOF")
        self.tip = "c" * 40
        report = d.tick(self.args)
        self.assertEqual((self.binding_record()["status"], self.binding_record()["reason"]),
                         ("RECONCILE", "destination moved: join and prove first"))
        self.assertEqual(report["integrations"], [f"{self.key}: orchestrator: reconcile holder, remote heads, "
                         "proof and progress before retry (destination moved: join and prove first)"])
        for called in (clean, dispatch, push):
            called.assert_not_called()
        self.invoke.assert_not_called()
        self.assertEqual(len(self.board), 1)

    def test_the_verdict_is_the_first_line_or_an_explicit_verdict_line_never_a_later_accept(self):
        plan, card, head = self.spec.plan, self.spec.card, self.HEAD[:8]
        header, body = self.review_body.split("\n\n", 1)
        title = f"**Independent Opus review of Plan {plan} {card}, joined head `{head}`.** Read-only throughout."
        reviewed = body.split("\n\n", 2)[2]  # "**Reviewed.** ..." closing lines
        hold = f"HOLD\n\n{title}\n\nACCEPT criteria: none open.\n\n{reviewed}"
        for refused in (hold, f"{title}\n\nACCEPT\n\n{reviewed}", f"Verdict: HOLD\n\n{title}\n\n{reviewed}"):
            with self.subTest(body=refused.splitlines()[0]):
                self.refused("does not open with ACCEPT or state Verdict: ACCEPT", review=f"{header}\n\n{refused}")
        # The body's first line opens with ACCEPT, or an explicit Verdict: ACCEPT line stands anywhere.
        for accepted in (body, f"{title}\n\nVerdict: ACCEPT\n\n{reviewed}",
                         f"ACCEPT R round 1 of 1 by session_lead {self.HEAD}\n\n{title} task/{plan}/{card}"):
            with self.subTest(body=accepted.splitlines()[0]):
                self.review_body = self.review_body.replace(body, accepted)
                d.tick(self.args)
                self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))
                self.unbind()
                self.review_body = self.review_body.replace(accepted, body)

    def test_a_stale_sidecar_is_refused_never_overwritten_and_never_posted_twice(self):
        digest = hashlib.sha256(self.original).hexdigest()
        stale = dict(kind="reviewed-delivery", receipt=self.holder + ".json", receipt_sha256=digest,
                     plan=self.spec.plan, card=self.spec.card, lane=self.spec.lane, holder=self.holder,
                     repo=self.spec.repo, branch=self.branch, base_sha=self.JOIN, head_sha=self.HEAD,
                     selectors=self.spec.proof, status="READY-PROOF", run_id=self.RUN, run_url=self.run_url,
                     proof_event="push", review=self.REVIEW, comment=self.comment_url)
        other_head = "c" * 40
        for change, reason in ((dict(receipt_sha256="0" * 64),
                                "a binding for another run, review or receipt state already exists for this attempt"),
                               (dict(head_sha=other_head), f"grant accept_sha {self.HEAD!r} (binding: {other_head}) "
                                "differs from the published binding")):
            with self.subTest(change=change):
                d.save(self.binding, dict(stale, **change))
                before = self.binding.read_bytes()
                self.report["skipped"] = []
                d.tick(self.args)
                self.assertEqual(self.report["skipped"], [dict(task=self.key, reason=reason)])
                self.assertEqual(self.binding.read_bytes(), before)
        self.post.assert_not_called()
        self.invoke.assert_not_called()

    def test_a_preflight_over_a_publishing_binding_writes_nothing(self):
        save = d.save

        def interrupted(target, entry):
            if target == self.binding and entry.get("status") == "READY-PROOF":
                raise OSError("disk unavailable")
            save(target, entry)

        with mock.patch.object(d, "save", interrupted):
            with self.assertRaises(OSError):
                d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "PUBLISHING")
        before = self.binding.read_bytes()
        self.holder_check.side_effect = lambda job, proof=None: (
            self.comment_url if proof and proof["status"] == "PUBLISHING" else None)
        self.args.preflight, self.args.execute = self.args.execute, None
        for name in ("skipped", "integrations"):
            self.report.pop(name, None)
        report = d.tick(self.args)
        self.assertEqual(report["integrations"], [f"{self.key}: proposed confirmation of the READY-PROOF posted "
                                                   f"for reviewed head {self.HEAD}, revalidate at execution"])
        self.assertNotIn("skipped", report)
        self.assertEqual(self.binding.read_bytes(), before)
        self.assertEqual(len(self.board), 1)
        self.invoke.assert_not_called()
        # The next executing pass reads the original post back and accepts on it.
        self.args.execute, self.args.preflight = self.args.preflight, None
        d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))
        self.assertEqual(len(self.board), 1)
        self.invoke.assert_called_once()

    def test_a_published_binding_is_accepted_only_while_the_grant_still_names_its_run_and_review(self):
        with mock.patch.object(d, "accept_product", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "READY-PROOF")
        before = self.binding.read_bytes()
        other_review = f"https://github.com/{d.runner.RECORDS_PROOF_REPO}/issues/{d.LEAD_BOARD}#issuecomment-1"
        for change, reason in ((dict(proof_run=self.RUN + 1), f"grant proof_run {self.RUN + 1!r} (binding: {self.RUN})"),
                              (dict(review=other_review), f"grant review {other_review!r} (binding: {self.REVIEW})")):
            with self.subTest(change=change):
                self.grant.update(change)
                self.args.execute.write_text(json.dumps(self.permit))
                self.report["skipped"] = []
                d.tick(self.args)
                self.assertEqual(self.report["skipped"], [dict(
                    task=self.key, reason=reason + " differs from the published binding")])
                self.assertEqual(self.binding.read_bytes(), before)
                self.grant.update(proof_run=self.RUN, review=self.REVIEW)
        self.args.execute.write_text(json.dumps(self.permit))
        self.assertEqual(len(self.board), 1)
        d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))
        self.assertEqual(len(self.board), 1)

    def test_the_proof_must_have_passed_exactly_the_cards_selectors_as_bind_proof_requires(self):
        """A green run with a skipped case, a deselected count or a trailer test it did not pass binds nothing."""
        self.xml = PROOF_XML.replace("</testsuite>", SKIPPED_CASE + "</testsuite>")
        self.refused("proof job has skipped, failed or unreported tests")
        self.xml = PROOF_XML
        self.log = PROOF_LOG.replace("1 passed in", "1 passed, 5 deselected in")
        self.refused(r"proof job summaries are not passes only: \['1 passed, 5 deselected")
        self.log = PROOF_LOG
        # The joined head's `Proof:` trailer names a test the proof never passed, then one its log
        # claims but its JUnit report cannot confirm.
        self.head_message = f"Update\n\nProof: tests/test_inputs.py::test_one tests/test_inputs.py::test_two\n"
        self.refused("proof job did not pass the pushed trailer's tests/test_inputs.py::test_two")
        other = PASSED_CASE.replace("test_one", "test_other")
        self.xml = PROOF_XML.replace("</testsuite>", other + "</testsuite>")
        self.log = (f"{STAMP}PASSED tests/test_inputs.py::test_one\n{STAMP}PASSED tests/test_inputs.py::test_two\n"
                    f"{STAMP}========== 2 passed in 0.10s ==========\n")
        self.refused("proof report lacks the pushed trailer's tests/test_inputs.py::test_two")
        # A proof that passed and reported exactly the trailer's tests binds and is accepted.
        self.head_message = "Update\n\nProof: tests/test_inputs.py::test_one\n"
        self.xml, self.log = PROOF_XML, PROOF_LOG
        d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))
        self.assertEqual(len(self.board), 1)

    def test_an_explicit_verdict_line_states_the_verdict_alone_never_a_condition(self):
        header, body = self.review_body.split("\n\n", 1)
        title, reviewed = body.split("\n\n", 1)[1], body.split("\n\n", 2)[2]
        for verdict in ("Verdict: ACCEPT once the trailer is fixed.", "**Verdict: ACCEPT.** The base must be rebuilt.",
                        "Verdict: ACCEPT if the base is rebuilt", "Verdict: ACCEPTED", "- Verdict: ACCEPT"):
            with self.subTest(verdict=verdict):
                self.review_body = f"{header}\n\nHOLD\n\n{title}\n\n{verdict}\n\n{reviewed}"
                self.refused("does not open with ACCEPT or state Verdict: ACCEPT")
        # The verdict alone, bold or not, followed by nothing but punctuation, stands on any line.
        for verdict in ("**Verdict: ACCEPT.**", "Verdict: ACCEPT", "Verdict: ACCEPT!", "**Verdict: ACCEPT**"):
            with self.subTest(verdict=verdict):
                self.review_body = f"{header}\n\n{title}\n\n{verdict}\n\n{reviewed}"
                d.tick(self.args)
                self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))
                self.unbind()

    def test_a_malformed_sidecar_is_refused_never_raised_on_or_overwritten(self):
        """Not a JSON object naming its status and base, or a PUBLISHING one without its post: REFUSED."""
        named = dict(kind="reviewed-delivery", receipt=self.holder + ".json",
                     receipt_sha256=hashlib.sha256(self.original).hexdigest(), run_id=self.RUN,
                     head_sha=self.HEAD, review=self.REVIEW)
        for content in ("[]", "null", '"text"', "{", "{}", json.dumps(named), json.dumps(dict(named, status=5)),
                        json.dumps(dict(named, status="PUBLISHING")),
                        json.dumps(dict(named, status="PUBLISHING", base_sha=self.JOIN))):
            with self.subTest(content=content):
                self.binding.write_text(content)
                for name in ("skipped", "integrations"):
                    self.report.pop(name, None)
                report = d.tick(self.args)
                self.assertEqual(report["skipped"], [dict(task=self.key, reason=mock.ANY)])
                self.assertRegex(report["skipped"][0]["reason"], r"binding .*binding\.json is malformed")
                self.assertEqual(self.binding.read_text(), content)
                self.assertEqual(self.receipt.read_bytes(), self.original)
                self.assertNotIn("integrations", report)
        self.post.assert_not_called()
        self.invoke.assert_not_called()
        # A BOUND sidecar at another base is refused by name; removed, the same grant binds and accepts.
        d.save(self.binding, dict(named, status="BOUND", base_sha="c" * 40))
        self.report.pop("skipped", None)
        d.tick(self.args)
        self.assertEqual(self.report["skipped"], [dict(task=self.key, reason="the joined head's base changed, "
                                                         "inspect the board")])
        self.assertEqual(self.binding_record()["base_sha"], "c" * 40)
        self.binding.unlink()
        self.report.pop("skipped", None)
        d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))

    def test_acceptance_reads_the_holder_from_the_board_not_from_main_s_progress(self):
        """A claim opens no records PR (TD-5b/HB-9), so a claimed card's Progress cell on `main` is
        usually still the open one while the board holds the holder. Acceptance reads its authority —
        the open RESERVATION `reservation` returned and the guards otto's `task-accept` runs — never
        that cell, which alone once held a delivered card with "waiting for reservation progress on
        main"."""
        self.stub(d.dev, "_dev_task_row", SimpleNamespace(progress="[ ]"))
        d.tick(self.args)
        self.assertEqual(self.binding_record()["status"], "ACCEPTED", self.binding_record().get("reason"))
        self.assertNotIn("skipped", self.report)
        self.post.assert_called_once()
        self.invoke.assert_called_once()
