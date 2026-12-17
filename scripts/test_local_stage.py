"""Private temporary clones and a simulated provider. No shared state, APIs or spend."""
import importlib.util
import hashlib
import json
import os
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
