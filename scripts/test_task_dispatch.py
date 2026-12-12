"""Dispatcher policy tests. No network or provider calls."""
import fcntl
import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import test_ember_runner as fixtures


class TaskDispatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=home/"state", execute=home/"permit", plan=125, lane=None,
                                    base_dir=home, limit=3, muse_cli_login=True)
        self.spec = fixtures.EmberRunnerTests()._spec()
        self.job = d.Job(self.spec, "dependable-125-RS1.18-e1", "muse", d.runner.DEFAULT_MODEL,
                         None, ("docs/a",))
        self.permit = dict(session="deploy", brief_sha256="hash", activation="approved",
                           astra="gpt-6.3-astra", expires="2099-01-01T00:00:00Z",
                           cards={"125/RS1.18": dict(paths=["docs/a"], repo=self.spec.repo,
                                                      claims_left="joined playback")})
        self.args.execute.write_text(json.dumps(self.permit))
        self.report = dict(lane=self.spec.lane, session="deploy", brief_sha256="hash",
                           candidates=[("125", "RS1.18", "EMBER")], holds=[])

    def stub(self, obj, name, value=None, **kwargs):
        p = patch.object(obj, name, return_value=value, **kwargs)
        self.addCleanup(p.stop)
        return p.start()

    def test_preview_prepared_is_read_only(self):
        self.args.execute = None
        self.stub(d, "scope", (None, "", {"state": "prepared", "lane": "test", "go": "Pending"}))
        claim = self.stub(d, "claim")
        self.assertIn("lane has no current go", d.tick(self.args)["holds"])
        self.assertFalse(self.args.state_dir.exists())
        claim.assert_not_called()

    def test_lane_glob_is_not_an_identity(self):
        with self.assertRaises(ValueError):
            d.scope(SimpleNamespace(plan=None, lane="*"))

    def test_capacity_includes_sibling_plans_and_resumes(self):
        lines = ["HELD [125] A by a-e1 chat: ember:1 base: x state: stale act-on: 3",
                 "ADMIT RESUME [121] B to b reply: 5", "ADMIT START [121] C",
                 "ADMIT EMBER [125] RS1.18", "ADMIT START [125] R1.1"]
        self.assertEqual(d.admissions(lines, 125, 3, 3), [("125", "RS1.18", "EMBER")])
        self.assertEqual(d.admissions(lines, None, 2, 2), [])
        self.assertEqual(d.admissions(["CHECK RESERVATION mismatch"] + lines, None, 4, 4), [])

    def test_review_stops_author_until_verdict(self):
        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane="test", go="granted")))
        self.stub(d, "lane_deployer", dict(plans={121, 125}, session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", ([121, 125], 2, 2, ""))
        self.stub(d.dev, "_dev_split_active_plans", ([121, 125], []))
        self.stub(d, "load_workspace")

        def ready(ws, args):
            self.assertFalse(args.dispatch_filter(121, "RS1.18", "N"))
            self.assertFalse(args.dispatch_filter(125, "unlisted", "N"))
            self.assertTrue(args.dispatch_filter(125, "RS1.18", "N"))
            args.attention.append("REVIEW [125] RS1 due")
            return ["ADMIT EMBER [125] RS1.18"]

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        report = d.queue(self.args, self.permit)
        self.assertEqual(report["candidates"], [])
        self.assertIn("independent review", report["holds"][0])

    def test_wrong_deployer_stale_brief_and_expiry_prevent_claim(self):
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        claim = self.stub(d, "claim")
        for change in (dict(session="other"), dict(brief_sha256="stale"), dict(activation=""),
                       dict(expires="2020-04-01T00:00:00Z")):
            self.args.execute.write_text(json.dumps(self.permit | change))
            with self.assertRaises(ValueError):
                d.tick(self.args)
        claim.assert_not_called()

    def test_active_shared_lock_prevents_second_pass(self):
        self.args.state_dir.mkdir()
        with (self.args.state_dir/"admission.lock").open("a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                d.tick(self.args)

    def test_path_overlap_and_uncertain_claim_prevent_replay(self):
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d, "prepare", self.job)
        claim = self.stub(d, "claim", side_effect=TimeoutError)
        run = self.stub(d, "run_one")
        with self.assertRaises(TimeoutError):
            d.tick(self.args)
        receipt, = d.receipts(self.args.state_dir)
        self.assertEqual(receipt["status"], "RECONCILE")
        d.tick(self.args)
        self.assertIn("prior receipt", self.report["holds"][-1])
        self.assertTrue(d.overlaps(("docs",), self.job.paths))
        self.assertFalse(d.overlaps(("docs/ab",), self.job.paths))
        claim.assert_called_once()
        run.assert_not_called()

    def test_failed_board_delivery_preserves_proof_for_parent(self):
        self.stub(d, "check_holder")
        self.stub(d.runner, "run_card", {"status": "READY-PROOF", "post_failed": True, "run_id": 45})
        d.record(self.args.state_dir, self.job, "CLAIMED", progress="progress-url")
        result = d.run_one(self.job, self.args.state_dir, self.args.base_dir)
        self.assertEqual((result["status"], result["run_id"], result["progress"]),
                         ("RECONCILE", 45, "progress-url"))

    def test_native_single_consumer_and_exact_reply(self):
        job = replace(self.job, native=True, provider="codex", model="gpt-6.3-astra", effort="high")
        state = self.args.state_dir
        prompt = state.parent / "start.txt"
        prompt.write_text("test prompt")
        message = "COMMIT a\nProof: test_a.py"

        def parent(_):
            self.assertEqual(d.relay(state, job.holder, "author")["instructions"], "test prompt")
            with self.assertRaises(FileExistsError):
                d.relay(state, job.holder, "second")
            with self.assertRaises(ValueError):
                d.relay(state, job.holder, "second", message)
            d.relay(state, job.holder, "author", message)
            with self.assertRaises(FileExistsError):
                d.relay(state, job.holder, "author", "duplicate")

        with patch.object(d.time, "sleep", side_effect=parent):
            result = d.native_reply(job, state, prompt, state.parent, d.time.monotonic() + 30)
        self.assertEqual(result, message)
        self.assertEqual(d.record(state, job, "READY-PROOF")["native_agent"], "author")
        with self.assertRaises(ValueError):
            d.relay(state, job.holder, "second")

    def test_orchestrator_is_first_signature_and_not_a_lane_default(self):
        self.assertEqual(d.runner._extract_orchestrator(
            "**Orchestrator:** signing \x60first\x60. Dispatcher signing \x60second\x60."), "first")
        self.assertEqual(d.runner._extract_orchestrator(None), "all")

    def test_codex_preflight_binds_effort_and_claims(self):
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")]))
        self.stub(d.dev, "_dev_deployer_plan", True)
        self.stub(d.dev, "_dev_deployer", {"session": "deploy"})
        self.stub(d.dev, "_dev_board")
        self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d, "remote_base", "a"*40)
        self.stub(d.shutil, "which", "/bin/test")
        self.stub(d.runner, "load_card_spec", replace(self.spec, route="S"))
        self.stub(d, "command", json.dumps({"models": [{"slug": "gpt-6.3-astra",
                  "supported_reasoning_levels": [{"effort": "xhigh"}]}]}))
        job = d.prepare("125/RS1.18", "START", self.permit, self.args)
        self.assertEqual((job.effort, job.spec.claims_left), ("xhigh", "joined playback"))
        self.permit["astra"] = "gpt-6-astra"
        with self.assertRaisesRegex(ValueError, "does not advertise"):
            d.prepare("125/RS1.18", "START", self.permit, self.args)

    def test_r17_preparation_uses_native_low_and_preserves_prior_holder(self):
        session = "dependable-deployer-manager"
        self.permit.update(session=session, astra_transport="native")
        self.args.native_astra = self.permit["astra"]
        key = "125/RS1.18"
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")]))
        self.stub(d.dev, "_dev_deployer_plan", True)
        self.stub(d.dev, "_dev_deployer", {"session": session})
        self.stub(d.dev, "_dev_board")
        chain = self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d, "remote_base", "a"*40)
        self.stub(d.runner, "load_card_spec", replace(self.spec, route="X"))
        self.stub(d, "check_space")
        with self.assertRaisesRegex(ValueError, "approved base"):
            d.prepare(key, "START", self.permit, self.args)
        self.permit["cards"][key]["base_sha"] = "a"*40
        job = d.prepare(key, "START", self.permit, self.args)
        self.assertEqual((job.supervised, job.native, job.effort), (True, True, "low"))
        chain.return_value = [("original", "proof")]
        with self.assertRaisesRegex(ValueError, "previous attempt"):
            d.prepare(key, "START", self.permit, self.args)

    def upstream(self, depends, *rows):
        source = SimpleNamespace(workspace=None, number=66, repository=self.spec.repo, rows=rows)
        self.stub(d, "context", source)
        self.stub(d.dev, "_dev_project", Path("plans/66-demo"))
        self.stub(d.dev, "_dev_read", "**Status:** done")
        self.stub(d.dev, "_dev_rows", rows)
        self.stub(d.dev, "_dev_board", {})
        self.stub(d.dev, "_dev_board_run", "test")
        return SimpleNamespace(workspace=None, rows=[SimpleNamespace(task_id=self.spec.card, depends_on=depends)])

    def test_cross_plan_card_requires_landing_in_consumer_tree(self):
        remote, _ = fixtures.EmberRunnerTests()._seed_remote(self.args.base_dir)
        git = ["git", "-C", str(remote)]
        old = d.command(*git, "rev-parse", "main")
        landed = d.command(*git, "rev-parse", self.spec.plan_branch)
        dep = SimpleNamespace(task_id="CC-1", progress=f"[x] landed {self.spec.repo}@{landed} on main; "
                              "proof run; accepted receipt ruling; READY-PROOF ready; claims left: none")
        ctx = self.upstream("Plan 66 CC-1", dep)
        # A squash landing must be checked by its landed commit, not the original PR head.
        self.stub(d.dev, "_dev_records_landed_dependency", old)
        self.stub(d.dev, "_dev_dependency_ancestor", side_effect=lambda repo, sha, base:
                  subprocess.run([*git, "merge-base", "--is-ancestor", sha, base]).returncode == 0)
        with self.assertRaisesRegex(ValueError, "Plan 66 CC-1: integrate"):
            d.check_upstream(ctx, self.spec, old)
        d.check_upstream(ctx, self.spec, landed)
        dep.progress = "[x] done"
        with self.assertRaisesRegex(ValueError, "unverified dependency"):
            d.check_upstream(ctx, self.spec, landed)

    def test_external_proof_only_and_other_repository_require_no_local_merge(self):
        proof = SimpleNamespace(task_id="CC-1", progress="[x] proof-only, nothing pushed; "
                                "accepted receipt ruling; READY-PROOF ready; claims left: none")
        other = SimpleNamespace(task_id="CC-2", progress="[x] landed banodoco/astrid-app@" + "a"*40 +
                                " on release/17/main; accepted receipt ruling; READY-PROOF ready; claims left: none")
        ctx = self.upstream("Plan 66 CC-1, CC-2", proof, other)
        proof_check = self.stub(d.dev, "_dev_proof_only_dependency")
        other_check = self.stub(d.dev, "_dev_landed_dependency")
        ancestor = self.stub(d.dev, "_dev_dependency_ancestor")
        d.check_upstream(ctx, self.spec, "b"*40)
        proof_check.assert_called_once()
        other_check.assert_called_once()
        ancestor.assert_not_called()

    def test_whole_plan_requires_recorded_project_branch_in_base(self):
        ctx = self.upstream("Plan 66")
        self.stub(d.dev, "_dev_branch_pairs", {self.spec.repo: "project/custom"})
        tip = self.stub(d.dev, "_dev_remote_tip", "a"*40)
        ancestor = self.stub(d.dev, "_dev_dependency_ancestor", False)
        with self.assertRaisesRegex(ValueError, "Plan 66: integrate"):
            d.check_upstream(ctx, self.spec, "b"*40)
        tip.assert_called_once_with(self.spec.repo, "project/custom")
        ancestor.assert_called_once_with(self.spec.repo, "a"*40, "b"*40)

    def test_multi_repository_dependency_checks_the_matching_landing(self):
        primary, secondary = "banodoco/astrid-agent", "banodoco/astrid-app"
        merge, other, tip, base = (digit * 40 for digit in "abcd")
        also = f"also {secondary}@{other} READY-PROOF #2 run test; "
        dep = SimpleNamespace(task_id="CC-1", progress=f"[x] merged {merge}; READY-PROOF ready; "
                              f"proof run; {also}claims left: none")
        ctx = self.upstream("Plan 66 CC-1", dep)
        message = SimpleNamespace(run="test", from_role="manager", body=f"MERGED CC-1 {merge}\nREADY-PROOF ready")
        self.stub(d.dev, "_dev_merged_closure", (message, ["closed: accepted by fast-forward, proof run "
                  f"(READY-PROOF ready), {also}claims left: none, branch retained at {merge}"]))
        self.stub(d.dev, "_dev_merge_repository", (primary, "release/17/plan-66"))
        self.stub(d.dev, "_dev_branch_pairs", {secondary: "release/17/plan-66"})
        self.stub(d.dev, "_dev_remote_tip", tip)
        self.stub(d.dev, "_dev_close_run", side_effect=lambda ctx, repo, sha, link, warnings: link)
        ancestor = self.stub(d.dev, "_dev_dependency_ancestor", side_effect=lambda repo, sha, dest: dest == tip)
        with self.assertRaisesRegex(ValueError, "integrate banodoco/astrid-app"):
            d.check_upstream(ctx, replace(self.spec, repo=secondary), base)
        ancestor.assert_called_with(secondary, other, base)

    def test_remote_leftover_stops_fresh_claim(self):
        self.stub(d, "repository_identity", self.spec.repo)
        self.stub(d, "command", side_effect=[f"https://github.com/{self.spec.repo}.git",
                  "a"*40 + "\trefs/heads/main\n" + "b"*40 + "\trefs/heads/task/125/RS1.18"])
        with self.assertRaisesRegex(ValueError, "already exists"):
            d.remote_base(self.args.base_dir, self.spec)

    def test_moving_base_before_launch_push_or_proof_stops_publication(self):
        base = "a" * 40
        self.stub(d, "check_holder")
        ack = self.stub(d, "acknowledge")
        self.stub(d, "free_window")
        remote = self.stub(d, "remote_base")

        def worker(on_start, before_push, before_post, **kwargs):
            on_start(base)
            before_push()
            before_post({"status": "READY-PROOF", "head_sha": "e" * 40})
            self.fail("stale proof published")

        self.stub(d.runner, "run_card", side_effect=worker)
        for i in range(3):
            remote.side_effect = [base] * i + ["b" * 40]
            result = d.run_one(replace(self.job, expected_base=base), self.args.state_dir, self.args.base_dir)
            self.assertEqual(result["status"], "RECONCILE")
            self.assertIn("base", result["reason"])
        self.assertEqual(ack.call_count, 2)

    def test_exact_pushed_head_required_during_proof(self):
        self.stub(d, "repository_identity", self.spec.repo)
        self.stub(d, "command", side_effect=[f"https://github.com/{self.spec.repo}.git",
                  "a"*40 + "\trefs/heads/main\n" + "b"*40 + "\trefs/heads/task/125/RS1.18"])
        with self.assertRaisesRegex(ValueError, "task head changed"):
            d.remote_base(self.args.base_dir, self.spec, "c"*40)

    def test_ember_budget_includes_worker_timeout(self):
        clock = self.stub(d, "datetime")
        clock.side_effect = datetime
        clock.now.return_value = datetime(2026, 12, 16, 7, 20, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "free window"):
            d.free_window()

    def test_preflight_then_one_pass_and_no_repeat_on_stale_queue(self):
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d, "prepare", self.job)
        claim = self.stub(d, "claim", "progress-url")
        self.stub(d, "check_holder")
        worker = self.stub(d.runner, "run_card", {"status": "READY-PROOF", "run_id": 45})
        self.args.preflight, self.args.execute = self.args.execute, None
        self.assertEqual(d.tick(self.args)["prepared"][0]["card"], "RS1.18")
        claim.assert_not_called()
        worker.assert_not_called()
        self.args.execute, self.args.preflight = self.args.preflight, None
        self.assertEqual(d.tick(self.args)["results"][0]["progress"], "progress-url")
        d.tick(self.args)
        worker.assert_called_once()
        claim.assert_called_once()

    def test_post_timeout_does_not_send_second_comment(self):
        send = self.stub(d.runner, "_run", side_effect=subprocess.TimeoutExpired("gh", 30))
        result = d.runner.publish_result(self.spec, {"post": "ready"}, False, None)
        self.assertTrue(result["post_failed"])
        send.assert_called_once()


class SupervisedDispatchTests(unittest.TestCase):
    def setUp(self):
        self.spec = replace(fixtures.EmberRunnerTests()._spec(), lane="h3", plan="70", card="EDGE-1",
                            route="X", orchestrator="h3-orchestrator")
        self.name = "h3-deployer-manager"
        self.model = "gpt-6.3-astra"

    def test_native_routes_and_disk_boundary(self):
        for session, lane in d.R17_PARENTS.items():
            for route, effort in (("X", "low"), ("S", "high")):
                spec = replace(self.spec, lane=lane, route=route)
                self.assertEqual(d.supervised_route(spec, session, True, self.model), effort)
                for native, model in ((False, self.model), (True, "gpt-6-astra")):
                    with self.assertRaises(ValueError):
                        d.supervised_route(spec, session, native, model)
            n = replace(spec, route="N")
            self.assertIsNone(d.supervised_route(n, session, False, d.runner.DEFAULT_MODEL))
            with self.assertRaises(ValueError):
                d.supervised_route(n, session, True, self.model)
        with patch.object(d.shutil, "disk_usage") as usage:
            usage.return_value.free = 6 * 1024**3 - 1
            with self.assertRaisesRegex(ValueError, "6 GiB"):
                d.check_space(Path("."))
            usage.return_value.free += 1
            d.check_space(Path("."))

    def test_confirm_native_binds_one_agent_before_ack(self):
        job = d.Job(self.spec, "h3-70-EDGE-1-1", "codex", self.model, "low",
                    ("test.py",), "a"*40, native=True, supervised=True)
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state"
            prompt = Path(tmp) / "prompt"
            prompt.write_text("test prompt")
            calls = []
            def parent(_):
                d.relay(state, job.holder, "author")
                self.assertEqual(calls, [])
                with self.assertRaisesRegex(ValueError, "confirm actual"):
                    d.relay(state, job.holder, "author", "reply")
                with self.assertRaises(ValueError):
                    d.relay(state, job.holder, "other", started="a1")
                d.relay(state, job.holder, "author", started="a1")
                with self.assertRaises(FileExistsError):
                    d.relay(state, job.holder, "author", started="a2")
                d.relay(state, job.holder, "author", "reply")
            with patch.object(d.time, "sleep", side_effect=parent), patch.object(
                    d, "acknowledge", side_effect=lambda *args: calls.append(args)):
                result = d.native_reply(job, state, prompt, Path(tmp), d.time.monotonic() + 10)
            self.assertEqual((result, calls), ("reply", [(job, job.expected_base, "a1")]))
            self.assertEqual(d.receipts(state)[0]["native_id"], "a1")

    def test_no_plan_125_acceptance_and_no_negative_or_shifted_approval(self):
        head, base = "b"*40, "a"*40
        row = dict(base_sha=base, head_sha=head)
        grant = dict(base_sha=base, approved="url")
        def verify(spec, tip=head):
            d.check_supervised_approval(dict(session=self.name), grant, row, spec,
                                        SimpleNamespace(workspace=None), {}, None, None, base, tip)
        with self.assertRaisesRegex(ValueError, "orchestrator"):
            verify(replace(self.spec, plan="125", lane="dependable"))
        with self.assertRaisesRegex(ValueError, "original pinned"):
            verify(self.spec, "c"*40)
        with patch.object(d.dev, "_dev_accept_ruling", return_value=False) as ruling, \
                patch.object(d.dev, "_dev_linked_comment", return_value={"body": "signed"}), \
                patch.object(d.dev, "_dev_role_ids", return_value={self.spec.orchestrator, "a"*36}), \
                patch.object(d.dev, "_dev_parse_message") as parse:
            with self.assertRaisesRegex(ValueError, "original READY"):
                verify(self.spec)
            ruling.return_value = True
            parse.return_value.from_role = self.spec.orchestrator
            parse.return_value.from_session = "a"*36
            for body in ("HOLD " + head, "APPROVED " + "c"*40, "APPROVED " + "c"*40 + " replaces " + head):
                parse.return_value.body = body
                with self.assertRaisesRegex(ValueError, "APPROVED"):
                    verify(self.spec)
            parse.return_value.body = "APPROVED " + head
            verify(self.spec)
            parse.return_value.from_session = "b"*36
            with self.assertRaisesRegex(ValueError, "decision maker"):
                verify(self.spec)
            parse.return_value.from_session = "a"*36
            parse.return_value.from_role = self.name
            with self.assertRaisesRegex(ValueError, "decision maker"):
                verify(self.spec)

    def test_scoped_activation_rejects_chat_or_different_parent_and_scope(self):
        link = "https://github.com/banodoco/astrid-dev/issues/3149#issuecomment-99"
        grant = dict(paths=["one"], base_sha="b"*40)
        permit = dict(session=self.name, activation=link, brief_sha256="hash", cards={"70/EDGE-1": grant})
        brief = "**Dispatcher:** local Codex session `abc`, signing `h3-deployer-manager`."
        release = "**Release lead:** `release-17-lead`, Codex session `def`"
        digest = d.hashlib.sha256(json.dumps(grant, sort_keys=True).encode()).hexdigest()
        msg = SimpleNamespace(run="release-17", message_type="RULING", from_role="release-17-lead",
                              from_session="def", to_session="abc", to_role=self.name, body="ACTIVATE")
        def verify():
            d.check_activation(permit, brief, release)
        with patch.object(d, "command", return_value=json.dumps(dict(html_url=link, body="text"))), \
                patch.object(d, "load_workspace"), patch.object(d.dev, "_dev_parse_message", return_value=msg):
            with self.assertRaisesRegex(ValueError, "ACTIVATE"):
                verify()
            msg.body = "ACTIVATE programmatic 70/EDGE-1 hash " + digest
            verify()
            grant.update(approved="approval", accept_sha="c"*40)
            verify()
            msg.to_session = "another"
            with self.assertRaisesRegex(ValueError, "ACTIVATE"):
                verify()
            msg.to_session = "abc"
            grant["paths"] = ["other"]
            with self.assertRaisesRegex(ValueError, "ACTIVATE"):
                verify()

    def test_lead_role_alone_cannot_approve_core(self):
        actor = "release-17-lead"
        with patch.object(d.dev, "_dev_role_ids", return_value={actor, "a"*36}):
            for session in [actor, "b"*36]:
                with self.assertRaisesRegex(ValueError, "unique recorded session"):
                    d.check_decision_maker(SimpleNamespace(workspace=None), actor,
                                           SimpleNamespace(from_role=actor, from_session=session))

    def test_core_lead_proof_recipient(self):
        spec = replace(self.spec, lane="core", orchestrator="release-17-lead")
        result = d.runner.format_board_post(spec, "worker", "READY-PROOF", "body")
        self.assertIn("to: release-17-lead\nto_session: release-17-lead\n", result)


if __name__ == "__main__":
    unittest.main()
