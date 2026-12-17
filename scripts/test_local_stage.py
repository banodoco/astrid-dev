"""Private temporary clones and a simulated provider. No shared state, APIs or spend."""
import importlib.util
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import local_stage as stage
import task_dispatch as d
import test_ember_runner as fixtures


class LocalStageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.remote, base = fixtures.EmberRunnerTests()._seed_remote(home, "product")
        self.clone = base / "product"
        stage.git(self.clone, "config", "user.email", "worker@example.com")
        stage.git(self.clone, "config", "user.name", "Worker")
        self.sha = stage.git(self.clone, "rev-parse", "origin/release/17/plan-125")
        self.args = SimpleNamespace(execute=home / "permit", state_dir=home / "state",
                                    base_dir=base, local_stage=True, plan=None, lane=stage.LANE)
        self.folder = self.args.state_dir
        self.ledger = self.folder / d.DEEPSEEK_LEDGER
        self.spec = replace(fixtures.EmberRunnerTests()._spec("banodoco/product", "A", "tests/test_cpu.py"),
                            lane=stage.LANE, claims_left="hosted proof")
        self.job = d.Job(self.spec, "holder-A", "deepseek-flash", d.modal.MANAGED_DEEPSEEK_MODEL, None,
                         ("pack/tests",), expected_base=self.sha, reserved=True,
                         modal_binding=dict(ledger=str(self.ledger), ceiling=10, reserve=1, base_url="stub"))
        self.grant = dict(base_sha=self.sha, holder=self.job.holder, local_cwd="pack",
                          local_tests=["tests/test_cpu.py"])
        self.permit = dict(session="deploy", brief_sha256="hash", activation="approved",
                           expires="2099-01-01T00:00:00Z", local_stage=True, cards={"125/A": self.grant})
        self.args.execute.write_text(json.dumps(self.permit))
        self.report = dict(lane=stage.LANE, session="deploy", brief_sha256="hash", mode="programmatic",
                           candidates=[("125", "A", "EMBER")], holds=[], skipped=[])
        self.test_text = "def test_cpu():\n    assert True\n"
        self.stub(d, "current")
        self.stub(stage, "pytest_version", "test")
        self.read_queue = d.queue
        self.stub(d, "queue", self.report)
        self.prepare = self.stub(d, "prepare", self.job)
        self.authority = self.stub(d, "local_authority", "reservation-1")
        self.worker = self.stub(d.modal, "run_omp", side_effect=self.deliver)
        self.forbidden = [self.stub(obj, name, side_effect=AssertionError(name))
                          for obj, name in [(d, "progress_pr"), (d, "claim"), (d, "acknowledge"),
                                            (d, "resume_proof"), (d, "integrate_ready"), (d, "recover_runners"),
                                            (d.runner, "publish_result"), (d.runner, "open_pack_pr"),
                                            (d.runner, "dispatch_focus")]]
        self.enterContext(patch.dict(os.environ, {d.modal.KEY_ENV: "test-local-key"}))

    def stub(self, obj, name, result=None, **kw):
        return self.enterContext(patch.object(obj, name, return_value=result, **kw))

    def deliver(self, worktree, prompt, url, model, timeout, **kwargs):
        self.assertIn("Local CPU staging only", prompt)
        self.assertNotIn("runner pushes", prompt)
        row = d.receipts(self.folder)[0]
        self.assertEqual(row["status"], "LOCAL_RUNNING")
        self.assertIn(row["ledger_attempt"], json.loads(self.ledger.read_text())["attempts"])
        tests = worktree / "pack/tests"
        tests.mkdir(parents=True)
        (tests / "test_cpu.py").write_text(self.test_text)
        return d.modal.RunResult(0, "COMMIT pack/tests/test_cpu.py\nProof: tests/test_cpu.py",
                                 {"input": 1}, 0.1, [model], False)

    @unittest.skipUnless(importlib.util.find_spec("pytest"), "requires pytest installed in the controller venv")
    def test_local_pass_runs_real_pytest_and_pins_chain_without_publishing(self):
        original = stage.git(self.remote, "show-ref")
        row, = d.tick(self.args)["results"]
        self.assertEqual(row["status"], "LOCAL_TESTED", row)
        self.assertEqual(row["local_results"][0]["passed"], 1)
        self.assertEqual(stage.git(self.clone, "rev-parse", row["head_sha"] + "^{tree}"), row["tree"])
        self.assertEqual(stage.git(self.remote, "show-ref"), original)
        for forbidden in self.forbidden:
            forbidden.assert_not_called()
        self.assertIn("already has a receipt", d.tick(self.args)["skipped"][0]["reason"])
        self.worker.assert_called_once()
        consumer = replace(self.job, spec=replace(self.spec, card="B"), holder="holder-B")
        path = self.folder / "holder-A.json"
        pin = dict(holder="holder-A", head_sha=row["head_sha"],
                   receipt_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(stage.lineage(self.folder, self.clone, consumer, pin), row["head_sha"])
        grant = dict(self.grant, holder="holder-B", stage_input=pin, provisional_dependency="A")
        provisional = stage.prepare(consumer, grant, self.folder, self.clone)
        self.assertEqual(provisional["worker_base"], row["head_sha"])
        self.assertEqual(provisional["provisional_dependency"],
                         dict(card="A", holder="holder-A", reservation_id="reservation-1"))
        with self.assertRaisesRegex(ValueError, "direct tested input"):
            stage.prepare(consumer, dict(grant, provisional_dependency="other"), self.folder, self.clone)
        with self.assertRaisesRegex(ValueError, "without a holder"):
            stage.mode(self.args, dict(self.permit, cards={"125/B": dict(grant, reserve_on_board=True)}))
        with self.assertRaisesRegex(ValueError, "foreign"):
            stage.lineage(self.folder, self.clone, replace(consumer, expected_base="a" * 40), pin)
        path.write_text(path.read_text() + "\n")
        with self.assertRaisesRegex(ValueError, "stale"):
            stage.lineage(self.folder, self.clone, consumer, pin)

    @unittest.skipUnless(importlib.util.find_spec("pytest"), "requires pytest installed in the controller venv")
    def test_failed_or_skipped_local_tests_do_not_grant_an_input(self):
        self.test_text = "import pytest\ndef test_cpu():\n    pytest.skip('no hardware')\n"
        row, = d.tick(self.args)["results"]
        self.assertEqual(row["status"], "LOCAL_HELD", row)
        self.assertIn("skipped", row["reason"])
        self.assertEqual(row["hold_scope"], "focused_check")
        self.assertEqual(stage.capacity([], [row], self.ledger), (4, 4))
        self.assertFalse(stage.isolated_failure(row, {}))
        self.assertTrue(Path(row["worktree"]).is_dir())
        with self.assertRaisesRegex(ValueError, "failed"):
            stage.validate(self.clone, row["head_sha"], dict(local_cwd="pack",
                           local_tests=["tests/test_cpu.py::test_missing"]))

    @unittest.skipUnless(importlib.util.find_spec("pytest"), "requires pytest installed in the controller venv")
    def test_pinned_local_controller_executes_then_refuses_drift_and_authority_edits(self):
        controller = self.folder.parent / "controller"
        controller.mkdir()
        git = lambda *a: stage.git(controller, *a)
        git("init", "-b", "main")
        git("config", "user.email", "test@example.com")
        git("config", "user.name", "Operator")
        git("remote", "add", "origin", "https://github.com/banodoco/astrid-dev.git")
        git("commit", "--allow-empty", "-m", "canonical")
        base = git("rev-parse", "HEAD")
        git("switch", "-c", "staging")
        (controller / "scripts").mkdir()
        (controller / "scripts/local_stage.py").write_text("# local-only")
        git("add", "scripts/local_stage.py")
        git("commit", "-m", "staging only")
        head = git("rev-parse", "HEAD")
        self.permit["local_controller"] = dict(base_sha=base, head_sha=head)
        self.args.execute.write_text(json.dumps(self.permit))
        self.enterContext(patch.object(d, "ROOT", controller))
        self.stub(d.runner, "get_workspace", SimpleNamespace(paths={"projects": controller}))
        self.enterContext(patch.dict(os.environ))
        os.environ.pop(d.REPOSITORY_ENV, None)
        tip = self.stub(d.dev, "_dev_remote_tip", base)
        self.args.preflight, self.args.execute = self.args.execute, None
        self.assertEqual(d.tick(self.args)["prepared"][0]["local_stage"]["controller_sha"], head)
        self.args.execute, self.args.preflight = self.args.preflight, None
        row, = d.tick(self.args)["results"]
        self.assertEqual(row["status"], "LOCAL_TESTED", row)
        self.assertEqual(row["controller_base"], base)
        tip.return_value = "c" * 40
        with self.assertRaisesRegex(ValueError, "current main base"):
            d.tick(self.args)
        tip.return_value = base
        (controller / "tasks.md").write_text("changed authority")
        with self.assertRaisesRegex(ValueError, "clean local"):
            d.tick(self.args)
        git("add", "tasks.md")
        git("commit", "-m", "invalid authority")
        with self.assertRaisesRegex(ValueError, "approved head"):
            d.tick(self.args)
        self.permit["local_controller"]["head_sha"] = git("rev-parse", "HEAD")
        self.args.execute.write_text(json.dumps(self.permit))
        with self.assertRaisesRegex(ValueError, "outside the dispatcher"):
            d.tick(self.args)
        self.worker.assert_called_once()
        d.current.assert_not_called()

    def test_permit_and_mode_are_bidirectional_and_narrow(self):
        with self.assertRaises(ValueError):
            stage.mode(SimpleNamespace(), self.permit)
        with self.assertRaises(ValueError):
            stage.mode(self.args, dict(self.permit, local_stage=False))
        for key in ("accept_sha", "retry_after", "also", "integration"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                stage.mode(self.args, dict(self.permit, cards={"125/A": dict(self.grant, **{key: "x"})}))
        for changes in (dict(local_cwd="../bad"), dict(local_tests=["-h"])):
            with self.assertRaises(ValueError):
                stage.focused(self.job, dict(self.grant, **changes))
        for changes in (dict(reserved=False), dict(recovery=1), dict(provider="codex")):
            with self.assertRaises(ValueError):
                stage.prepare(replace(self.job, **changes), self.grant, self.folder, self.clone)

    def test_existing_unrelated_hosted_work_is_untouched(self):
        self.report["candidates"] = []
        self.folder.mkdir()
        path = self.folder / "pending.json"
        path.write_text(json.dumps(dict(plan="125", card="A", lane=stage.LANE, status="PROOF_PENDING",
                                        holder="another", repo=self.spec.repo, paths=["pack/tests"])))
        before = path.read_bytes()
        self.assertTrue(d.tick(self.args)["local_stage"])
        self.assertEqual(before, path.read_bytes())
        self.worker.assert_not_called()
        for forbidden in self.forbidden:
            forbidden.assert_not_called()

    def test_capacity_counts_each_live_writer_once_and_respects_retained_paths(self):
        lines = ["HELD [125] A by a chat: worker base: x state: active act-on: later"]
        rows = [dict(holder=h, status=s) for h, s in (("a", "RUNNING"), ("b", "LOCAL_RUNNING"),
                                                       ("c", "LOCAL_TESTED"), ("d", "LOCAL_HELD"))]
        self.assertEqual(stage.capacity(lines, rows, self.ledger)[0], 1)
        d.modal.reserve(self.ledger, 5, 1, "b")
        self.assertEqual(stage.capacity(lines, rows, self.ledger)[0], 1)
        d.modal.reserve(self.ledger, 5, 1, "helper")
        self.assertEqual(stage.capacity(lines, rows, self.ledger)[0], 0)
        self.assertTrue(stage.STATES.issubset(d.ACTIVE))
        d.record(self.folder, replace(self.job, holder="other"), "LOCAL_TESTED")
        self.assertIn("reserved path overlap", d.tick(self.args)["skipped"][0]["reason"])
        self.worker.assert_not_called()

    def test_completed_reconciliation_frees_compute_but_never_owned_paths(self):
        self.folder.mkdir()
        stage.git(self.clone, 'checkout', '--detach', self.sha)
        attempt = 'deepseek-20261217T000000Z-12345678'
        runner = {'host': 'original', 'pid': 12, 'started': 'boot:1'}
        worker = {'host': 'original', 'pid': 13, 'started': 'boot:2'}
        row = dict(holder='finished', status='RECONCILE', ledger_attempt=attempt,
                   runner=runner, worktree=str(self.clone), head_sha=stage.git(self.clone, 'rev-parse', 'HEAD'))
        self.ledger.write_text(json.dumps({'attempts': {attempt: dict(label='finished', state='settled',
            charge=1, runner=runner, worker=worker)}}))
        exitfile = stage.modal.exit_record(self.ledger, attempt)
        exitfile.parent.mkdir()
        exitfile.write_text(json.dumps(dict(attempt=attempt, exit=0, timed_out=False)))
        lines = ['HELD [125] A by finished chat: worker base: x state: stale act-on: later']
        with patch.object(stage.modal, 'liveness', return_value=stage.modal.GONE):
            self.assertEqual(stage.capacity(lines, [row], self.ledger)[0], 4)
            without_attempt = dict(row)
            del without_attempt['ledger_attempt']
            self.assertEqual(stage.capacity(lines, [without_attempt], self.ledger)[0], 4)
            ambiguous = json.loads(self.ledger.read_text())
            ambiguous['attempts']['different-attempt'] = dict(ambiguous['attempts'][attempt])
            self.ledger.write_text(json.dumps(ambiguous))
            self.assertEqual(stage.capacity(lines, [without_attempt], self.ledger)[0], 3)
            del ambiguous['attempts']['different-attempt']
            self.ledger.write_text(json.dumps(ambiguous))
            exitfile.unlink()
            self.assertEqual(stage.capacity(lines, [row], self.ledger)[0], 3)
            exitfile.write_text(json.dumps(dict(attempt=attempt, exit=0, timed_out=False)))
        with patch.object(stage.modal, 'liveness', return_value=stage.modal.UNKNOWN):
            self.assertEqual(stage.capacity(lines, [row], self.ledger)[0], 3)
        self.assertIn('RECONCILE', d.ACTIVE)

    def test_exact_pinned_stop_evidence_unblocks_unknown_without_settling_it(self):
        self.folder.mkdir()
        old = 'deepseek-20261216T000000Z-12345678'
        oldrow = dict(label='old-holder', state='uncertain', reserve=10, started=1234.0)
        self.ledger.write_text(json.dumps({'attempts': {old: oldrow}}))
        with self.assertRaises(stage.modal.LedgerRefused):
            stage.modal.reserve(self.ledger, 100, 1, 'new-holder', allow_uncertain=(old,),
                                owner_authority='owner', first_delivery=True)
        folder = self.folder / 'stopped-evidence'
        folder.mkdir()
        proof_file = folder / 'reviewed.json'
        proof_doc = dict(version=1, host=stage.modal._host(), boot_id=stage.modal._boot_id(),
                         checked_at=time.time(), no_live_omp_observed=True,
                         attempts={old: dict(label='old-holder', started=1234.0,
                           pids=[99999999], evidence=['history'],
                           release='https://github.com/banodoco/astrid-dev/issues/1#issuecomment-2')})
        proof_file.write_text(json.dumps(proof_doc))
        proof = dict(path=str(proof_file), sha256=hashlib.sha256(proof_file.read_bytes()).hexdigest())
        self.stub(stage.modal, 'reviewed_release', True)
        self.stub(stage.modal, 'reviewed_history', True)
        attempt = stage.modal.reserve(self.ledger, 100, 1, 'new-holder', allow_uncertain=(old,),
                                      owner_authority='owner', first_delivery=True, stopped_evidence=proof)
        saved = json.loads(self.ledger.read_text())['attempts']
        self.assertEqual(saved[old], oldrow)
        self.assertEqual(saved[attempt]['owner_override']['stopped_evidence_sha256'], proof['sha256'])
        proof_file.write_text(json.dumps(dict(proof_doc, boot_id='wrong')))
        with self.assertRaises(stage.modal.LedgerRefused):
            stage.modal.reserve(self.ledger, 100, 1, 'another', allow_uncertain=(old,),
                                owner_authority='owner', first_delivery=True, stopped_evidence=proof)
        proof_doc['attempts'][old]['pids'] = [os.getpid()]
        proof_file.write_text(json.dumps(proof_doc))
        proof['sha256'] = hashlib.sha256(proof_file.read_bytes()).hexdigest()
        with self.assertRaises(stage.modal.LedgerRefused):
            stage.modal.reserve(self.ledger, 100, 1, 'another', allow_uncertain=(old,),
                                owner_authority='owner', first_delivery=True, stopped_evidence=proof)

    def test_release_evidence_requires_the_matching_owner_and_holder(self):
        def result(body, user='owner'):
            return SimpleNamespace(stdout=json.dumps(dict(issue_url='https://api.github.com/repos/banodoco/astrid-dev/issues/1',
                                                           user={'login': user}, body=body)))
        url = 'https://github.com/banodoco/astrid-dev/issues/1#issuecomment-2'
        body = 'type: RELEASE\nRELEASE A holder: holder-a\nreason: worker stopped\n<!-- otto:plan:1:task:A:release:holder-a -->'
        login = SimpleNamespace(stdout=json.dumps({'login': 'owner'}))
        with patch.object(stage.modal.subprocess, 'run', side_effect=[login, result(body)]):
            self.assertTrue(stage.modal.reviewed_release(url, 'holder-a'))
        with patch.object(stage.modal.subprocess, 'run', side_effect=[login, result(body, 'other')]):
            self.assertFalse(stage.modal.reviewed_release(url, 'holder-a'))
        with patch.object(stage.modal.subprocess, 'run', side_effect=[login, result(body)]):
            self.assertFalse(stage.modal.reviewed_release(url, 'holder-b'))

    def test_historical_process_evidence_must_match_holder_pid_and_hash(self):
        workspace = self.folder.parent
        logs = workspace / 'logs'
        logs.mkdir()
        source = logs / 'history.json'
        source.write_text('holder-a original process 12345')
        record = dict(kind='file', path=str(source), sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        self.assertTrue(stage.modal.reviewed_history([record], 'holder-a', [12345], workspace))
        self.assertFalse(stage.modal.reviewed_history([record], 'holder-b', [12345], workspace))
        self.assertFalse(stage.modal.reviewed_history([record], 'holder-a', [1234], workspace))
        source.write_text('holder-a original process 12346')
        self.assertFalse(stage.modal.reviewed_history([record], 'holder-a', [12345], workspace))
    def test_four_waiting_holders_start_once_despite_concurrent_pass(self):
        keys = "ABCD"
        self.report["lines"] = [f"HELD [125] {c} by holder-{c} chat: none base: none state: unstarted act-on: later"
                                for c in keys]
        self.report["candidates"] = [("125", c, "EMBER") for c in keys]
        self.permit["cards"] = {f"125/{c}": dict(self.grant, holder=f"holder-{c}") for c in keys}
        self.args.execute.write_text(json.dumps(self.permit))
        self.prepare.side_effect = lambda key, *_: replace(
            self.job, holder="holder-" + key[-1], paths=(key[-1],), spec=replace(self.spec, card=key[-1]))
        running, release = threading.Event(), threading.Event()

        def run(job, args, permit):
            running.set()
            release.wait(5)
            return job.holder

        start = self.stub(d, "run_local", side_effect=run)
        with ThreadPoolExecutor(1) as pool:
            first = pool.submit(d.tick, self.args)
            try:
                self.assertTrue(running.wait(5))
                self.assertEqual(len(d.receipts(self.folder)), 4)
                second = d.tick(self.args)
                self.assertEqual(second["writer_slots"], 0)
                self.assertEqual(second["prepared"], [])
            finally:
                release.set()
            self.assertEqual(first.result()["results"], ["holder-" + c for c in keys])
        self.assertEqual(start.call_count, 4)
        self.assertEqual(stage.capacity(self.report["lines"], [], self.ledger), (4, 0))

    def test_queue_rechecks_provisional_receipt_and_isolates_a_stale_consumer(self):
        self.args.reserve_on_board = True
        self.stub(d, "scope", ("brief", "", dict(lane=stage.LANE, state="running", go="approved")))
        self.stub(d, "lane_dispatcher", dict(plans=[125], session="deploy"))
        self.stub(d, "dispatch_mode", "programmatic")
        self.stub(d, "load_workspace")
        self.stub(d.dev, "_dev_lane_limits", ([125], None, None, None))
        self.stub(d.dev, "_dev_split_active_plans", ([125], []))
        self.stub(d.dev, "_dev_lane_ember", (True, None))
        self.stub(d, "landing_card", False)
        seen = []
        def ready(ws, args):
            seen.append(set(args.local_inputs))
            return [f"ADMIT EMBER [125] {c}" for c in "BC" if args.dispatch_filter(125, c, "N")]
        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        d.record(self.folder, self.job, "LOCAL_TESTED", base_sha=self.sha, head_sha="c" * 40,
                 local_results=[{"passed": 1}], reservation_id="reservation-1")
        path = self.folder / "holder-A.json"
        pin = dict(holder="holder-A", head_sha="c" * 40, receipt_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        fresh = dict(self.grant, reserve_on_board=True)
        del fresh["holder"]
        self.permit["cards"] = {"125/B": dict(fresh, provisional_dependency="A", stage_input=pin), "125/C": fresh}
        self.assertEqual(len(self.read_queue(self.args, self.permit)["candidates"]), 2)
        path.write_text(path.read_text() + "\n")
        report = self.read_queue(self.args, self.permit)
        self.assertEqual(seen, [{"125/B"}, set()])
        self.assertEqual(report["candidates"], [("125", "C", "EMBER")])
        self.assertEqual(report["skipped"][0]["task"], "125/B")

    def supervisor_queue(self, keys="ABCDE"):
        self.args.supervise_local = True
        self.permit["supervise_local"] = True
        self.permit["cards"] = {f"125/{c}": dict(self.grant, holder=f"holder-{c}") for c in keys}
        self.args.execute.write_text(json.dumps(self.permit))
        self.prepare.side_effect = lambda key, *_: replace(
            self.job, holder="holder-" + key[-1], paths=(key[-1],), spec=replace(self.spec, card=key[-1]))

        def queue(args, permit, snapshot):
            lines = [f"HELD [125] {c} by holder-{c} chat: none base: none state: unstarted act-on: later"
                     for c in keys]
            reserved = [("125", c, "EMBER") for c in keys]
            snapshot.limits = (None, None, 4, (), reserved)
            snapshot.select = lambda excluded: lines
            return dict(self.report, lines=lines, candidates=d.admissions(lines, *snapshot.limits), skipped=[], holds=[])

        d.queue.side_effect = queue

    def existing_writer(self):
        d.record(self.folder, replace(self.job, spec=replace(self.spec, card="Y"),
                                     holder="existing", paths=("Y",)), "LOCAL_RUNNING")

    def test_refill_starts_a_fourth_only_after_one_finishes_under_one_scheduler_lock(self):
        self.supervisor_queue()
        self.existing_writer()
        first_three = threading.Barrier(3)
        refilled, release = threading.Event(), threading.Event()

        def run(job, args, permit):
            if job.spec.card in "ABC":
                first_three.wait(5)
            if job.spec.card == "D":
                refilled.set()
            if job.spec.card != "A":
                self.assertTrue(release.wait(10))
            return d.record(self.folder, job, "LOCAL_TESTED")

        start = self.stub(d, "run_local", side_effect=run)
        with ThreadPoolExecutor(1) as pool:
            supervisor = pool.submit(d.supervise_local, self.args)
            try:
                self.assertTrue(refilled.wait(8))
                self.assertFalse(supervisor.done())
                self.assertEqual(sorted(row["status"] for row in d.receipts(self.folder)),
                                 ["LOCAL_RESERVED"] * 3 + ["LOCAL_RUNNING", "LOCAL_TESTED"])
                with self.assertRaises(BlockingIOError):
                    d.supervise_local(self.args)
            finally:
                release.set()
            report = supervisor.result()
        self.assertEqual((report["passes"], report["starts"], len(report["results"])), (2, 4, 4))
        self.assertEqual(start.call_count, 4)
        self.assertEqual(d.supervisor_status(self.folder)["state"], "finished")
        self.assertEqual(d.supervise_local(self.args)["starts"], 1)
        self.assertEqual(d.supervise_local(self.args)["starts"], 0)
        self.assertEqual(start.call_count, 5)
        for forbidden in self.forbidden:
            forbidden.assert_not_called()

    def test_refill_requires_explicit_paired_permission_and_respects_total_limit(self):
        self.args.supervise_local = True
        with self.assertRaisesRegex(ValueError, "supervise_local"):
            d.supervise_local(self.args)
        self.supervisor_queue()
        with self.assertRaisesRegex(ValueError, "supervise_local"):
            stage.mode(SimpleNamespace(local_stage=True), self.permit)
        self.args.limit = 1
        self.stub(d, "run_local", side_effect=lambda job, *_: d.record(self.folder, job, "LOCAL_TESTED"))
        self.assertEqual(d.supervise_local(self.args)["starts"], 1)
        self.assertEqual(d.queue.call_count, 1)
        self.assertEqual(len(d.receipts(self.folder)), 1)

    def test_supervisor_does_not_exceed_four_starts_even_with_a_larger_flag(self):
        self.supervisor_queue()
        self.args.limit = 12
        self.stub(d, "run_local", side_effect=lambda job, *_: d.record(self.folder, job, "LOCAL_TESTED"))
        self.assertEqual(d.supervise_local(self.args)["starts"], 4)
        self.assertEqual(d.queue.call_count, 1)
        self.assertEqual(len(d.receipts(self.folder)), 4)

    def test_settled_failure_retains_paths_and_allows_only_disjoint_refill(self):
        self.supervisor_queue()
        self.existing_writer()
        original = self.prepare.side_effect
        def prepare(key, *args):
            job = original(key, *args)
            return replace(job, paths=("A",)) if key == "125/D" else job
        self.prepare.side_effect = prepare
        refilled = threading.Event()

        def run(job, args, permit):
            if job.spec.card == "A":
                attempt = d.modal.reserve(self.ledger, 10, 1, job.holder)
                d.modal.settle(self.ledger, attempt, 0.1, {"input": 1})
                return d.record(self.folder, job, "LOCAL_HELD", hold_scope="focused_check", ledger_attempt=attempt)
            if job.spec.card == "E":
                refilled.set()
            self.assertTrue(refilled.wait(5))
            return d.record(self.folder, job, "LOCAL_TESTED")

        self.stub(d, "run_local", side_effect=run)
        report = d.supervise_local(self.args)
        self.assertEqual(report["starts"], 4)
        self.assertFalse(report["holds"])
        self.assertEqual(report["isolated_failures"], ["holder-A"])
        self.assertFalse((self.folder / "holder-D.json").exists())
        self.assertTrue((self.folder / "holder-E.json").exists())
        self.assertEqual(d.supervisor_status(self.folder)["isolated_failures"], ["holder-A"])

    def test_changed_permit_aborts_refill_without_new_admission(self):
        self.supervisor_queue()
        self.existing_writer()
        changed = threading.Event()

        def run(job, args, permit):
            if job.spec.card == "A":
                args.execute.write_text(json.dumps(dict(self.permit, session="changed")))
                changed.set()
            self.assertTrue(changed.wait(5))
            return d.record(self.folder, job, "LOCAL_TESTED")

        start = self.stub(d, "run_local", side_effect=run)
        with self.assertRaisesRegex(ValueError, "permit changed"):
            d.supervise_local(self.args)
        self.assertEqual(start.call_count, 3)
        self.assertEqual(d.supervisor_status(self.folder)["state"], "failed")

    def test_hold_drains_without_new_admission(self):
        self.supervisor_queue()
        self.existing_writer()
        self.stub(d, "run_local", side_effect=lambda job, *_: d.record(
            self.folder, job, "LOCAL_HELD", hold_scope="focused_check", ledger_attempt="missing"))
        report = d.supervise_local(self.args)
        self.assertTrue(report["holds"])
        self.assertEqual((report["starts"], len(report["results"])), (3, 3))
        self.assertEqual(d.supervisor_status(self.folder)["state"], "held")

    def test_interrupted_supervisor_cannot_overwrite_a_checkpoint_or_replay(self):
        self.supervisor_queue()
        path = self.folder / "supervisor" / "local.json"
        d.save(path, dict(runner={}, state="admitting", pending=["holder-A"]))
        previous = path.read_bytes()
        with self.assertRaisesRegex(ValueError, "reconcile the previous supervisor"):
            d.supervise_local(self.args)
        self.assertEqual(path.read_bytes(), previous)
        d.queue.assert_not_called()
        self.worker.assert_not_called()

    def test_incoming_lane_hold_prevents_refill(self):
        self.supervisor_queue()
        self.existing_writer()
        normal = d.queue.side_effect
        def hold(*args, **kwargs):
            report = normal(*args, **kwargs)
            if d.queue.call_count > 1:
                report["holds"].append("release paused")
            return report
        d.queue.side_effect = hold
        self.stub(d, "run_local", side_effect=lambda job, *_: d.record(self.folder, job, "LOCAL_TESTED"))
        report = d.supervise_local(self.args)
        self.assertEqual(report["starts"], 3)
        self.assertEqual(report["holds"], ["release paused"])

    def test_detached_supervisor_can_progress_after_launching_parent_exits(self):
        self.supervisor_queue("A")
        # A standalone child harness blocks on a private sentinel until the parent
        # has returned. It never reaches product, board, provider or controller code.
        harness = self.folder.parent / "harness.py"
        harness.write_text("""
import sys, time
sys.path.insert(0, %r)
import task_dispatch as d
d.__file__ = __file__
def empty(args, *, refill):
    assert refill is not None
    for _ in range(200):
        if (args.state_dir / 'continue').exists():
            return dict(holds=[])
        time.sleep(0.05)
    raise RuntimeError('parent still running')
d.tick = empty
raise SystemExit(d.main())
""" % str(Path(d.__file__).resolve().parent))
        launched = subprocess.run([sys.executable, str(harness), "--detach", "--supervise-local",
                                   "--local-stage", "--lane", stage.LANE, "--execute", str(self.args.execute),
                                   "--state-dir", str(self.folder), "--base-dir", str(self.args.base_dir)],
                                  text=True, capture_output=True, check=True, timeout=10)
        child = json.loads(launched.stdout)
        (self.folder / "continue").touch()
        for _ in range(150):
            row = d.supervisor_status(self.folder)
            if row and row["state"] == "finished" and d.pass_record(self.args).exists():
                break
            time.sleep(0.05)
        else:
            self.fail(Path(child["log"]).read_text())
        self.assertEqual(row["runner"]["pid"], child["pid"])
        self.assertEqual((row["passes"], row["starts"]), (1, 0))

    def test_ledger_fences_lost_receipt_and_uncertain_charge(self):
        attempt = d.modal.reserve(self.ledger, 10, 1, "holder-A", first_delivery=True)
        d.modal.settle(self.ledger, attempt, 0.1, {})
        with self.assertRaisesRegex(d.modal.LedgerRefused, "already has a delivery"):
            d.modal.reserve(self.ledger, 10, 1, "holder-A", first_delivery=True)
        other = d.modal.reserve(self.ledger, 10, 1, "other")
        d.modal.settle(self.ledger, other, None, {})
        with self.assertRaises(d.modal.LedgerRefused):
            d.modal.reserve(self.ledger, 10, 1, "new", first_delivery=True)
        self.assertIn("already has a delivery", d.tick(self.args)["skipped"][0]["reason"])
        self.worker.assert_not_called()

    def test_override_requires_exact_ids_and_preserves_every_uncertain_reserve(self):
        old = d.modal.reserve(self.ledger, 10, 1, "other")
        d.modal.settle(self.ledger, old, None, {})
        d.modal.write_exit(self.ledger, old, exit=1)
        with self.assertRaisesRegex(ValueError, "uncertain charge"):
            stage.prepare(self.job, self.grant, self.folder, self.clone)
        override = dict(attempts=[old], authority="explicit approval for holder-A")
        job = replace(self.job, modal_binding=dict(self.job.modal_binding, uncertain_override=override))
        stage.prepare(job, self.grant, self.folder, self.clone)
        with self.assertRaisesRegex(d.modal.LedgerRefused, "ceiling"):
            d.modal.reserve(self.ledger, 1, 1, "holder-A", allow_uncertain=[old],
                            owner_authority=override["authority"], first_delivery=True)
        changed = d.modal.reserve(self.ledger, 10, 1, "another", allow_uncertain=[old],
                                  owner_authority="prior grant")
        d.modal.settle(self.ledger, changed, None, {})
        d.modal.write_exit(self.ledger, changed, exit=1)
        with self.assertRaisesRegex(d.runner._StartRefused, "uncertain charge"):
            d.runner._reserve_deepseek_flash(job.holder, dict(job.modal_binding, first_delivery=True))
        override["attempts"].append(changed)
        attempt = d.runner._reserve_deepseek_flash(job.holder, dict(job.modal_binding, first_delivery=True))
        rows = json.loads(self.ledger.read_text())["attempts"]
        self.assertEqual(rows[attempt]["owner_override"]["uncertain"], sorted([old, changed]))
        self.assertEqual(rows[old]["state"], "uncertain")
        self.assertEqual(rows[changed]["state"], "uncertain")

    def test_changed_reservation_before_start_holds_without_launch(self):
        self.authority.side_effect = ["id", "id", "new"]
        row, = d.tick(self.args)["results"]
        self.assertEqual(row["status"], "LOCAL_HELD")
        self.assertIn("authority", row["reason"])
        self.worker.assert_not_called()
        self.assertEqual(json.loads(self.ledger.read_text())["attempts"][row["ledger_attempt"]]["charge"], 0)

    def test_preflight_has_no_delivery_or_reconciliation(self):
        self.args.preflight, self.args.execute = self.args.execute, None
        report = d.tick(self.args)
        self.assertEqual(report["prepared"][0]["local_stage"]["worker_base"], self.sha)
        self.assertFalse(self.ledger.exists())
        self.assertEqual(d.receipts(self.folder), [])
        self.worker.assert_not_called()
        for forbidden in self.forbidden:
            forbidden.assert_not_called()

    def test_fresh_reservation_needs_both_switches_and_does_not_run_on_preflight(self):
        grant = dict(self.grant, reserve_on_board=True)
        self.permit["cards"]["125/A"] = grant
        with self.assertRaisesRegex(ValueError, "without a holder"):
            stage.mode(self.args, self.permit)
        del grant["holder"]
        with self.assertRaisesRegex(ValueError, "reserve-on-board"):
            stage.mode(self.args, self.permit)
        self.args.reserve_on_board = True
        self.args.execute.write_text(json.dumps(self.permit))
        self.args.preflight, self.args.execute = self.args.execute, None
        self.prepare.return_value = replace(self.job, reserved=False)
        reserve = self.stub(d, "reserve_local")
        report = d.tick(self.args)
        preview = report["prepared"][0]["local_stage"]
        self.assertIsNone(preview["reservation_id"])
        self.assertTrue(preview["reserve_on_board"])
        reserve.assert_not_called()
        self.assertEqual(d.receipts(self.folder), [])
        self.worker.assert_not_called()

    def test_uncertain_board_claim_stays_held_and_cannot_replay(self):
        self.grant.pop("holder")
        self.grant["reserve_on_board"] = self.args.reserve_on_board = True
        self.args.execute.write_text(json.dumps(self.permit))
        self.prepare.return_value = replace(self.job, reserved=False)
        self.stub(d, "context")
        self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d.dev, "_dev_board")
        self.stub(d, "check_upstream")
        self.stub(d, "remote_base", self.sha)
        invoke = self.stub(d, "invoke", side_effect=ValueError("board reply lost"))
        self.assertIn("board reply lost", d.tick(self.args)["holds"][0])
        self.assertEqual(d.receipts(self.folder)[0]["status"], "LOCAL_HELD")
        self.assertIn("prior receipt", d.tick(self.args)["skipped"][0]["reason"])
        invoke.assert_called_once()
        self.worker.assert_not_called()
        self.assertFalse(self.ledger.exists())


class LocalBoardTests(unittest.TestCase):
    def test_real_otto_claim_in_scratch_clone_only_posts_one_fake_reservation(self):
        from test_dev_transitions import DevWorkflowTransitionsTests
        fixture = DevWorkflowTransitionsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()  # isolated repository and a file-backed gh replacement
        fixture.define(two_tasks=True)
        fixture.lane(plans=f"{fixture.plan}. At most 4 open writers and 4 new starts per tick.\n"
                           "- **Programmatic dispatch:** on\n- **Ember:** on")
        old = fixture.releases / "17/briefs/dp.md"
        new = old.with_name("steerable-motion.md")
        old.rename(new)
        new.write_text(new.read_text().replace("**Lane:** dp", "**Lane:** steerable-motion").replace("briefs/dp.md", "briefs/steerable-motion.md"))
        fixture.inputs.write_text(fixture.inputs.read_text().replace("[dp]", "[steerable-motion]").replace("briefs/dp.md", "briefs/steerable-motion.md"))
        fixture.invoke("plan-ready", fixture.plan)
        fixture.accepted("plan-claim", fixture.plan, "--session", fixture.ORCHESTRATOR)
        fixture.git("add", "-A")
        fixture.git("commit", "-qm", "Activate lane")
        home = fixture.root.parent
        self.enterContext(patch.dict(os.environ, {"GIT_ALLOW_PROTOCOL": "file"}))
        self.enterContext(patch.object(d, "ROOT", fixture.root))
        self.enterContext(patch.object(d, "current"))
        self.enterContext(patch.object(d, "remote_base", return_value="1" * 40))
        progress = self.enterContext(patch.object(d, "progress_pr", side_effect=AssertionError))
        spec = d.runner.load_card_spec(fixture.root, fixture.plan, "D-1")
        job = d.Job(spec, "dp-D-1-e1", "deepseek-flash", d.modal.MANAGED_DEEPSEEK_MODEL, None,
                    ("demo.py",), expected_base="1" * 40, stage=dict(stage_input=None,
                    controller_sha=fixture.git("rev-parse", "HEAD"), worker_base="1" * 40))
        grant = dict(reserve_on_board=True, base_sha=job.expected_base, local_tests=["tests/test_cpu.py"])
        permit = dict(session=fixture.DISPATCHER, expires="2099-01-01T00:00:00Z",
                      local_stage=True, cards={f"{fixture.plan}/D-1": grant})
        args = SimpleNamespace(execute=home / "permit", base_dir=home, state_dir=home / "state",
                               local_stage=True, reserve_on_board=True)
        args.execute.write_text(json.dumps(permit))
        original = fixture.tasks.read_bytes()
        held = d.reserve_local(job, args, permit)
        self.assertTrue(held.reserved)
        self.assertTrue(held.stage["reservation_id"])
        self.assertEqual(original, fixture.tasks.read_bytes())
        self.assertEqual(fixture.git("status", "--porcelain"), "")
        with self.assertRaisesRegex(ValueError, "reconcile"):
            d.reserve_local(job, args, permit)
        comments = fixture.state()["comments"][str(spec.board_number)]
        self.assertEqual(sum(f"RESERVATION D-1 holder: {job.holder}" in c["body"] for c in comments), 1)
        self.assertFalse(fixture.state()["pulls"])
        progress.assert_not_called()

        # The registered claim still refuses an open dependency. A local grant
        # can reserve its consumer only against this exact producer receipt.
        key = f"{fixture.plan}/D-2"
        clone = home / "astrid-dev"
        fixture.git("clone", "--local", ".", str(clone))
        fixture.git("-C", str(clone), "switch", "-c", f"task/{fixture.plan}/D-1")
        fixture.git("-C", str(clone), "-c", "user.name=Test", "-c", "user.email=t@example.com",
                    "commit", "--allow-empty", "-m", "simulated author")
        base, sha = stage.git(clone, "rev-parse", "HEAD^"), stage.git(clone, "rev-parse", "HEAD")
        d.remote_base.return_value = base
        d.record(args.state_dir, held, "LOCAL_TESTED", base_sha=base, head_sha=sha,
                 worker_base=base, tree=stage.git(clone, "rev-parse", "HEAD^{tree}"),
                 local_results=[{"passed": 1}], reservation_id=held.stage["reservation_id"])
        pin = dict(holder=held.holder, head_sha=sha, receipt_sha256=hashlib.sha256(
                   d.receipt_path(args.state_dir, held).read_bytes()).hexdigest())
        consumer_grant = dict(grant, base_sha=base, stage_input=pin, provisional_dependency="D-1")
        permit["cards"] = {key: consumer_grant}
        args.execute.write_text(json.dumps(permit))
        dependency = stage.dependency(args.state_dir, fixture.plan, consumer_grant)
        plain = SimpleNamespace(plan=fixture.plan)
        self.assertIn("WAITING D-2 on D-1", d.dev._dev_task_ready_lines(fixture.workspace, plain))
        self.assertFalse(fixture.invoke("task-claim", fixture.plan, "D-2", "--session", fixture.DISPATCHER,
                                        "--holder", "dp-D-2-e1", dry_run=True).ok)
        named = SimpleNamespace(plan=fixture.plan, local_inputs={key: dependency})
        self.assertIn("READY D-2", d.dev._dev_task_ready_lines(fixture.workspace, named))
        consumer = replace(job, spec=replace(spec, card="D-2"), holder="dp-D-2-e1", paths=("consumer.py",),
                           expected_base=base, stage=dict(job.stage, stage_input=pin,
                           provisional_dependency=dependency, worker_base=sha))
        child = d.reserve_local(consumer, args, permit)
        self.assertTrue(child.reserved)
        self.assertEqual(original, fixture.tasks.read_bytes())
        comments = fixture.state()["comments"][str(spec.board_number)]
        self.assertEqual(sum(f"RESERVATION D-2 holder: {child.holder}" in c["body"] for c in comments), 1)
        self.assertIn(f"Provisional CPU input: D-1 at {sha}", comments[-1]["body"])
        self.assertFalse(fixture.state()["pulls"])
        progress.assert_not_called()

    def test_provisional_edge_is_local_and_preserves_every_other_dependency(self):
        rows = d.dev._dev_rows("""| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| SM-1 Producer | N | — | tests/a | check | [ ] |
| SM-2 Consumer | N | SM-1 | tests/b | check | [ ] |
| SM-3 Other | N | — | tests/c | check | [ ] |
| RS1 Review | S | SM-1 | read only | review | [ ] |
""")
        ctx = SimpleNamespace(fields={"Status": "active"}, rows=rows, number=140, release=18, workspace=None,
                              repository="banodoco/astrid-dev", lane={"lane": "steerable-motion"})
        holders = {"SM-1": "producer", "SM-2": "consumer"}
        source = dict(card="SM-1", holder="producer", reservation_id="original")
        args = SimpleNamespace(holder="consumer", card="SM-2")
        self.enterContext(patch.object(d.dev, "_dev_context", return_value=ctx))
        self.enterContext(patch.object(d.dev, "_dev_board", return_value={}))
        self.enterContext(patch.object(d.dev, "_dev_plan_closures", return_value={}))
        self.enterContext(patch.object(d.dev, "_dev_plan_posts", return_value=[]))
        self.enterContext(patch.object(d.dev, "_dev_holder_states", return_value=[
            dict(card="SM-1", holder="producer", state="unstarted")]))
        self.enterContext(patch.object(d.dev, "_dev_open_reservation", side_effect=lambda _, b, c: holders[c]))
        self.enterContext(patch.object(d.dev, "_dev_reservation_message_id", return_value="original"))
        guard = d.dev._dev_task_claim_guard
        with self.assertRaisesRegex(ValueError, "unmerged dependencies SM-1"):
            guard(None, args)
        self.assertEqual(guard(None, args, local_input=source), [])
        self.assertEqual(rows[1].depends_on, "SM-1")
        with self.assertRaisesRegex(ValueError, "unmerged dependencies SM-1"):
            guard(None, args)
        for other in ("SM-3", "RS1"):
            ctx.rows = [rows[0], replace(rows[1], depends_on=f"SM-1, {other}"), *rows[2:]]
            with self.assertRaisesRegex(ValueError, f"unmerged dependencies {other}"):
                guard(None, args, local_input=source)
        ctx.rows = [rows[0], replace(rows[1], progress="[ ] waiting on an installed worker"), *rows[2:]]
        with self.assertRaisesRegex(ValueError, "recorded wait"):
            guard(None, args, local_input=source)
        ctx.rows = rows
        with self.assertRaisesRegex(ValueError, "unchanged reservations"):
            guard(None, args, local_input=dict(source, reservation_id="stale"))
        holders["SM-1"] = "replacement"
        with self.assertRaisesRegex(ValueError, "unchanged reservations"):
            guard(None, args, local_input=source)
