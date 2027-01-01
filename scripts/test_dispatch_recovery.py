"""Offline attempt ownership checks for independent dispatcher processes."""
import base64
import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import json
import multiprocessing
import os
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import task_dispatch as d
import authority_fixture
import test_ember_runner as fixtures


REAL_RUN_ONE = d.run_one


def job_for(card="RS1.18"):
    spec = replace(fixtures.EmberRunnerTests()._spec(), card=card)
    return d.Job(spec, f"writer-125-{card}-1", "muse", d.runner.DEFAULT_MODEL,
                 None, (f"work/{card}",), reserved=True)


def run_pass(root, lane, started, release, duplicate=False):
    """Run real tick, lock and receipt code with a disposable board and author."""
    authority_fixture.serve()  # A spawned interpreter keeps none of the parent's patches.
    first = job_for()
    cards = [first.spec.card, "R1.19"] if lane else [first.spec.card]
    args = SimpleNamespace(state_dir=root / "state", execute=root / "permit.json", base_dir=root,
                           lane=first.spec.lane if lane else None, plan=None if lane else 125,
                           limit=None, muse_cli_login=False)
    candidates = [("125", card, "START") for card in cards]

    def queue(args, permit, *, snapshot):
        snapshot.limits = (args.plan, None, None, [], [])
        snapshot.select = lambda excluded: [f"ADMIT START [125] {card}" for card in cards
                                            if f"125/{card}" not in excluded]
        return dict(lane=first.spec.lane, session="dispatcher", mode="programmatic",
                    candidates=list(candidates), holds=[], skipped=[])

    def run(job, state, _base, **_kwargs):
        d.check_attempt(state, job, require_active=True, require_receipt=True)
        if not lane:
            started.set()
            if not release.wait(20):
                raise RuntimeError("parent did not release first writer")
        d.record(state, job, "READY-PROOF")
        return {"holder": job.holder, "generation": job.generation}

    def prepare(key, *_):
        job = job_for(key.split("/")[1])
        return replace(job, holder=first.holder) if duplicate else job

    with patch.object(d, "check_live"), patch.object(d, "admit_or_defer", return_value=None), \
            patch.object(d, "validate_grant"), patch.object(d, "queue", side_effect=queue), \
            patch.object(d, "prepare", side_effect=prepare), \
            patch.object(d, "check_holder", return_value=None), patch.object(d, "run_one", side_effect=run):
        report = d.tick(args)
    d.save(root / ("lane.json" if lane else "plan.json"), report)


def crash_in_claim(root):
    state = root / "state"
    job = job_for()
    with d.attempt_claim(state, job) as owned:
        d.activate_attempt(state, owned)
        target = d.attempt_path(state, job.spec.plan, job.spec.card)
        d.save(target, dict(d.read_record(target), claim_intent=True))
        d.record(state, owned, "CLAIMING")
        os._exit(17)


class DispatchRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.live = authority_fixture.install(self, None)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = self.root / "state"
        self.job = job_for()
        self.processes = multiprocessing.get_context("spawn")
        self.target = d.attempt_path(self.state, self.job.spec.plan, self.job.spec.card)

    def start(self, target, *args):
        process = self.processes.Process(target=target, args=args)
        process.start()
        self.addCleanup(process.close)
        self.addCleanup(self.stop, process)
        return process

    @staticmethod
    def stop(process):
        if process.is_alive():
            process.terminate()
        process.join(10)

    def test_parent_update_never_temporarily_replaces_a_retained_child(self):
        job = job_for()
        child = replace(job, spec=replace(job.spec, repo="acme/second"))
        job = replace(job, native=True, also=(child,))
        state = self.root / "shared"
        with patch.object(d, "save", wraps=d.save) as persist:
            initial = d.record(state, job, "CLAIMED")
        self.assertEqual(persist.call_count, 1)
        self.assertEqual(initial["also"][child.spec.repo]["status"], "CLAIMED")
        d.record(state, job, "RUNNING", child=child, prompt="child-prompt",
                 native_offer={"id": "retained"})
        target = d.receipt_path(state, job)
        before = d.read_record(target)
        observed = []

        def interrupt(path, row):
            observed.append(row)
            raise OSError("publish interrupted")

        with patch.object(d, "save", side_effect=interrupt), self.assertRaises(OSError):
            d.record(state, job, "RECONCILE")
        self.assertEqual(d.read_record(target), before)
        self.assertEqual(observed[0]["also"], before["also"])
        d.record(state, job, "RECONCILE")
        self.assertEqual(d.read_record(target)["also"], before["also"])

    def test_race_plan_and_lane_passes_start_each_card_once(self):
        (self.root / "permit.json").write_text(json.dumps({"cards": {}}))
        started, release = self.processes.Event(), self.processes.Event()
        first = self.start(run_pass, self.root, False, started, release)
        self.addCleanup(release.set)
        self.assertTrue(started.wait(10), "the plan pass did not reach its author")
        first_generation = d.read_record(self.target)["generation"]
        second = self.start(run_pass, self.root, True, started, release)
        second.join(10)
        self.assertEqual(second.exitcode, 0)
        self.assertTrue(first.is_alive(), "the sibling must finish before the first author can return")
        report = d.read_record(self.root / "lane.json")
        self.assertEqual([x["holder"] for x in report["results"]], [job_for("R1.19").holder])
        self.assertEqual(report["skipped"], [
            {"task": "125/RS1.18", "reason": "125/RS1.18: attempt already owns the card"}])
        self.assertEqual(d.read_record(self.target)["generation"], first_generation)
        release.set()
        first.join(10)
        self.assertEqual(first.exitcode, 0)
        self.assertEqual(d.read_record(self.root / "plan.json")["results"],
                         [{"holder": self.job.holder, "generation": first_generation}])

    def test_race_crashed_claim_can_only_resume_under_a_new_generation(self):
        crashed = self.start(crash_in_claim, self.root)
        crashed.join(10)
        self.assertEqual(crashed.exitcode, 17)
        old = d.read_record(self.target)
        predecessor = replace(self.job, generation=old["generation"])
        self.assertEqual(d.holder_row(self.state, predecessor)["status"], "CLAIMING")
        with d.attempt_claim(self.state, self.job) as current:
            self.assertNotEqual(current.generation, predecessor.generation)
            d.activate_attempt(self.state, current)
            d.record(self.state, current, "CLAIMED")
            with self.assertRaisesRegex(ValueError, "stale attempt generation"):
                d.record(self.state, predecessor, "READY-PROOF")
            row = d.holder_row(self.state, current)
            self.assertEqual(row["generation"], current.generation)
            row.pop("generation")
            with self.assertRaisesRegex(ValueError, "missing attempt generation"):
                d.check_attempt_row(self.state, row)

    def test_race_cross_host_unverified_owner_holds_even_after_lock_release(self):
        crashed = self.start(crash_in_claim, self.root)
        crashed.join(10)
        self.assertEqual(crashed.exitcode, 17)
        remote = d.read_record(self.target)
        remote["runner"]["host"] += "-remote"
        d.save(self.target, remote)
        with self.assertRaisesRegex(ValueError, "ownership is active or unverified"):
            with d.attempt_claim(self.state, self.job):
                self.fail("unverified ownership permitted a replacement")
        self.assertEqual(d.read_record(self.target), remote)

    def test_race_current_holder_name_cannot_rebind_replaced_board_generation(self):
        with d.attempt_claim(self.state, self.job) as owned:
            d.activate_attempt(self.state, owned)
            ctx = SimpleNamespace(workspace=object())
            board = {"number": owned.spec.board_number}
            with patch.object(d.dev, "_dev_board_run", return_value=owned.spec.run_id) as run, \
                    patch.object(d.dev, "_dev_holder_reservations", return_value=[({"id": 101}, None)]) as chain:
                d.check_attempt_board(self.state, owned, ctx, board, bind=True)
                row = d.record(self.state, owned, "CLAIMED")
                d.guard_recorded_attempt(self.state, row, owned, (ctx, board))
                chain.return_value = [({"id": 101}, "102"), ({"id": 103}, None)]
                with self.assertRaisesRegex(ValueError, "stale board reservation generation"):
                    d.guard_recorded_attempt(self.state, row, owned, (ctx, board))
                run.return_value = "replacement-run"
                refreshed = replace(owned, spec=replace(owned.spec, run_id=run.return_value))
                with self.assertRaisesRegex(ValueError, "canonical board run changed"):
                    d.guard_recorded_attempt(self.state, row, refreshed, (ctx, board))

    def test_race_duplicate_holder_in_a_batch_leaves_the_first_receipt_intact(self):
        (self.root / "permit.json").write_text(json.dumps({"cards": {}}))
        started, release = self.processes.Event(), self.processes.Event()
        child = self.start(run_pass, self.root, True, started, release, True)
        child.join(10)
        self.assertEqual(child.exitcode, 0)
        report = d.read_record(self.root / "lane.json")
        self.assertEqual([x["holder"] for x in report["results"]], [self.job.holder])
        self.assertIn("holder already prepared for another card", report["skipped"][0]["reason"])
        self.assertEqual(d.holder_row(self.state, self.job)["card"], self.job.spec.card)

    def test_race_ownerless_reservation_is_held_even_if_the_holder_name_is_reused(self):
        job = replace(self.job, board_chain_tip=(self.job.holder, 101), board_reservation="101")
        ctx = SimpleNamespace(workspace=object())
        board = {"number": job.spec.board_number}
        with patch.object(d, "context", return_value=ctx), \
                patch.object(d.dev, "_dev_board", return_value=board), \
                patch.object(d.dev, "_dev_board_run", return_value=job.spec.run_id), \
                patch.object(d.dev, "_dev_open_reservation", return_value=job.holder), \
                patch.object(d.dev, "_dev_holder_chain", return_value=[job.board_chain_tip]) as chain, \
                patch.object(d.dev, "_dev_holder_reservations", return_value=[({"id": 101}, None)]):
            with self.assertRaisesRegex(ValueError, "ownerless or its local custody is unverified"):
                d.check_claim_basis(self.state, job)
            chain.return_value = [job.board_chain_tip, (job.holder, 103)]
            with self.assertRaisesRegex(ValueError, "generation changed before claim"):
                d.check_claim_basis(self.state, job)

    def test_race_missing_or_contradictory_native_evidence_keeps_the_charge(self):
        job = replace(self.job, native=True, provider=d.PARENT)
        prompt = self.root / "prompts" / "start.txt"
        ledger = self.root / "ledger.json"
        d.modal.reserve(ledger, 10.0, 3.0, job.holder)
        before = ledger.read_bytes()
        row = d.record(self.state, job, "RUNNING", prompt=str(prompt), ledger=str(ledger),
                       native_attempt="current")
        with patch.object(d.modal, "liveness", return_value=d.modal.GONE), \
                patch.object(d.modal, "recover_dead") as settle:
            self.assertEqual(d.runner_state(row), d.UNVERIFIED)
            self.assertEqual(d.recover_runners(self.state, self.root), [])
            prompt.parent.mkdir()
            prompt.write_text("test prompt")
            d.record_take(prompt, native_attempt="current", holder=job.holder, repo=job.spec.repo,
                          take_state="claimed", native_agent="author")
            self.assertEqual(d.runner_state(row), d.UNVERIFIED)
            self.assertEqual(d.recover_runners(self.state, self.root), [])
            settle.assert_not_called()
        self.assertEqual(ledger.read_bytes(), before)


class TimedOutAttemptRecoveryTests(unittest.TestCase):
    """`recover` settles an attempt whose exit record reports a wall-clock timeout.

    A timeout prices the attempt no charge, so its runner settles it `uncertain` and records that it
    timed out. A `recover` that could not see that record left the row open for good: nothing could
    settle it, and `reserve` refused every later attempt on the ledger with `uncertain charge on ...`
    until a human reconciled it by hand."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.ledger = Path(temporary.name) / "ledger.json"

    def exited(self):
        """The identity (`process_identity`) of a process that has exited, from its `pid` while it is
        still a zombie."""
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        identity = d.modal.process_identity(child.pid)
        child.wait()
        self.assertEqual(d.modal.liveness(identity), d.modal.GONE)
        return identity

    def reserved(self, label="holder"):
        """One attempt reserved on a clean ledger, naming a worker that has stopped, as a runner that
        spawns omp leaves it: its runner is this live test process until `killed`."""
        attempt = d.modal.reserve(self.ledger, 100.0, 3.0, label)
        d.modal.name_worker(self.ledger, attempt, self.exited())
        return attempt

    def killed(self, attempt):
        """Make `attempt`'s runner a process that has exited too, and check the row now reads as a
        verified death."""
        data = json.loads(self.ledger.read_text())
        data["attempts"][attempt]["runner"] = self.exited()
        d.save(self.ledger, data)
        self.assertEqual(d.modal.attempt_liveness(data["attempts"][attempt]), d.modal.GONE)

    def data(self):
        return json.loads(self.ledger.read_text())

    def rows(self):
        return self.data()["attempts"]

    def states(self):
        return d.modal.open_attempts(self.data(), self.ledger)

    def timed_out(self, label="holder"):
        """A timed-out attempt whose runner has exited: reserved, settled with no charge and its
        timeout exit record written, as `run_attempt` leaves one."""
        attempt = self.reserved(label)
        d.modal.settle(self.ledger, attempt, None, {"input": 1000}, note="timeout")
        d.modal.write_exit(self.ledger, attempt, exit=None, timed_out=True,
                           usage={"input": 1000}, charge=None)
        self.killed(attempt)
        return attempt

    def test_recover_settles_a_timed_out_attempt_at_its_reserve_and_frees_the_ledger(self):
        attempt = self.timed_out()
        self.assertEqual(d.modal.ledger_totals(self.data()),
                         dict(settled=0.0, reserved=3.0, uncertain=[attempt]))
        self.assertEqual(self.states(), {attempt: d.modal.GONE})
        self.assertEqual(d.modal.recover_dead(self.ledger), [dict(attempt=attempt, label="holder", charge=3.0)])
        row = self.rows()[attempt]
        self.assertEqual((row["state"], row["charge"]), ("settled", 3.0))
        self.assertIn("timed out", row["note"])
        self.assertEqual(d.modal.ledger_totals(self.data()), dict(settled=3.0, reserved=0.0, uncertain=[]))
        self.assertTrue(d.modal.reserve(self.ledger, 100.0, 3.0, "holder"))

    def test_a_timed_out_attempt_whose_runner_still_runs_is_left_alone(self):
        """The runner that timed the attempt out may still run: its row is open, and nothing settles
        it at the reserve while that runner may yet act on it."""
        attempt = self.reserved()
        d.modal.settle(self.ledger, attempt, None, {"input": 1000}, note="timeout")
        d.modal.write_exit(self.ledger, attempt, exit=None, timed_out=True,
                           usage={"input": 1000}, charge=None)
        self.assertEqual(self.states(), {attempt: d.modal.ALIVE})  # Its worker has stopped; its runner has not.
        self.assertEqual(d.modal.recover_dead(self.ledger), [])
        self.assertEqual(self.rows()[attempt]["state"], "uncertain")

    def test_recover_leaves_an_uncertain_attempt_with_an_ordinary_exit_record_alone(self):
        """An attempt that ended for any other reason keeps its charge for the provider's bill."""
        attempt = self.reserved()
        d.modal.settle(self.ledger, attempt, None, {"input": 1000}, note="runner error: SystemExit")
        record = d.modal.write_exit(self.ledger, attempt, status="DIED")
        before = record.read_bytes()
        self.assertEqual(self.states(), {})
        self.assertEqual(d.modal.recover_dead(self.ledger), [])
        self.assertEqual(record.read_bytes(), before)
        row = self.rows()[attempt]
        self.assertEqual(row["state"], "uncertain")
        self.assertNotIn("reconciled", row)

    def test_recover_leaves_a_live_runners_reservation_alone(self):
        """No exit record, and a runner this host can see running: nothing is booked at the reserve
        while it may still be spending."""
        attempt = self.reserved()
        row = self.rows()[attempt]
        self.assertEqual((row["state"], d.modal.attempt_liveness(row)), ("reserved", d.modal.ALIVE))
        self.assertEqual(self.states(), {attempt: d.modal.ALIVE})
        self.assertEqual(d.modal.recover_dead(self.ledger), [])
        self.assertEqual(self.rows()[attempt]["state"], "reserved")
        self.assertFalse(d.modal.exit_record(self.ledger, attempt).exists())


class InterruptedRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.live = authority_fixture.install(self, None)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = self.root / "state"
        self.job = replace(job_for(), holder="dependable-125-RS1.18-e1", board_reservation="101")
        self.spec = self.job.spec
        self.key = f"{self.spec.plan}/{self.spec.card}"
        self.predecessor = d.receipt_path(self.state, self.job)
        self.ownership = d.attempt_path(self.state, self.spec.plan, self.spec.card)
        self.journal = d.recovery_path(self.state, self.spec.plan, self.spec.card)
        self.base = "a" * 40
        self.ledger = self.root / "ledger.json"
        d.save(self.ledger, {"attempts": {}})
        # The attempt's own spend record, settled with a charge: the proof a dead worker spent no more.
        spent = d.modal.reserve(self.ledger, 10.0, 3.0, self.job.holder)
        d.modal.settle(self.ledger, spent, 0.5, {"input": 1}, note="the attempt before it died")
        with d.attempt_claim(self.state, self.job) as owned:
            d.activate_attempt(self.state, owned)
            row = d.record(self.state, owned, "RUNNING", base_sha=self.base, ledger=str(self.ledger),
                           ledger_attempt=spent)
        runner = dict(row["runner"], started="departed")
        d.save(self.predecessor, dict(row, runner=runner))
        d.save(self.ownership, dict(d.read_record(self.ownership), runner=runner))
        self.board = {"number": self.spec.board_number}
        self.comments = []
        self.post_reservation(self.job.holder)
        brief = b"disposable lane brief"
        permit_file = self.root / "permit.json"
        self.permit = dict(session="deploy", brief_sha256=hashlib.sha256(brief).hexdigest(),
                           activation="approved", expires=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
                           cards={self.key: {"claims_left": "No remote provider exercised", "retry_after": self.job.holder,
                                             "paths": ["inputs.md"],
                                             "reconcile_recovery": {name: row[name] for name in
                                                                    ("generation", "board_run", "board_generation")}}})
        self.grant = self.permit["cards"][self.key]
        self.args = SimpleNamespace(state_dir=self.state, execute=permit_file, base_dir=self.root, lane=None,
                                    plan=int(self.spec.plan), limit=None, muse_cli_login=True)
        self.ctx = SimpleNamespace(number=int(self.spec.plan), workspace=object(), fields={"Status": "active"},
                                   lane={"lane": self.spec.lane, "state": "running"})
        self.stub(d, "admit_or_defer", return_value=None)
        self.stub(d, "queue", side_effect=self.queue)
        self.stub(d, "context", return_value=self.ctx)
        self.stub(d, "plan_dispatcher", return_value={"session": "deploy"})
        self.stub(d, "card_specs", return_value=[self.spec])
        self.stub(d, "board_orchestrators", return_value=())
        self.stub(d.dev, "_dev_board", return_value=self.board)
        self.stub(d.dev, "_dev_board_run", return_value=self.spec.run_id)
        self.stub(d.dev, "_dev_release_role", side_effect=lambda _ws, _ctx, sender: "dispatcher" if sender == "deploy" else None)
        self.stub(d.dev, "_dev_comments", side_effect=lambda *_: list(self.comments))
        self.stub(d, "remote_task_tip", return_value="")
        self.stub(d, "remote_base", return_value=self.base)
        self.stub(d, "retained", return_value=False)
        self.real_retained_work = d.retained_work
        self.stub(d, "retained_work", return_value="")
        self.stub(d, "check_upstream")
        self.stub(d, "resume_proof", return_value=None)
        self.stub(d, "rest", return_value={"content": base64.b64encode(brief).decode()})
        self.stub(d, "records_checkout", side_effect=lambda: contextlib.nullcontext(self.root))
        self.stub(d, "load_workspace", return_value=self.ctx.workspace)
        self.stub(d.shutil, "which", return_value="/mock/muse")
        self.stub(d.runner, "records_proof_route", return_value=True)
        self.stub(d, "ember_route", return_value=("muse", d.runner.DEFAULT_MODEL, None))
        self.claim = self.stub(d, "invoke", side_effect=self.claim_effect)
        self.launch = self.stub(d, "run_one", side_effect=self.launch_effect)

    def stub(self, obj, name, **kwargs):
        patcher = patch.object(obj, name, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def post(self, kind, body, *, reply_to="none"):
        comment = 101 + len(self.comments)
        self.comments.append({"id": comment, "body": (f"run: {self.spec.run_id}\ntype: {kind}\n"
                                                       f"from_session: deploy\nreply_to: {reply_to}\n\n{body}")})
        return f"{self.spec.board_url}#issuecomment-{comment}"

    def post_reservation(self, holder):
        return self.post("STATUS", f"RESERVATION {self.spec.card} holder: {holder}\n\n"
                                   f"<!-- otto:plan:{self.spec.plan}:task:{self.spec.card}:holder:{holder} -->")

    def release(self, holder=None, reply_to="101"):
        self.post("RELEASE", f"RELEASE {self.spec.card} holder: {holder or self.job.holder}", reply_to=reply_to)

    def queue(self, _args, _permit, *, snapshot):
        holder = d.dev._dev_open_reservation(self.ctx, self.board, self.spec.card)
        admitted = [] if holder and holder != self.grant.get("holder") else [
            (self.spec.plan, self.spec.card, "EMBER")]
        return dict(lane=self.spec.lane, session="deploy", mode="programmatic", candidates=admitted,
                    attention=[], holds=[], skipped=[], brief_sha256=self.permit["brief_sha256"])

    def claim_effect(self, _workspace, transition, argv):
        self.assertEqual(transition, "task-claim")
        self.assertEqual(d.read_record(self.journal)["phase"], "start_pending")
        self.assertEqual(d.read_record(self.predecessor)["status"], d.DIED)
        return SimpleNamespace(ok=True, posted=[self.post_reservation(argv[-1])])

    def launch_effect(self, job, folder, _base, **_kwargs):
        d.check_attempt(folder, job, require_active=True, require_receipt=True)
        d.check_attempt_board(folder, job, self.ctx, self.board)
        return d.record(folder, job, "READY-PROOF")

    def run_tick(self):
        d.save(self.args.execute, self.permit)
        return d.tick(self.args)

    def assert_one_replacement(self, report):
        self.claim.assert_called_once()
        self.launch.assert_called_once()
        successor = report["results"][0]
        self.assertEqual(successor["holder"], "dependable-125-RS1.18-e2")
        self.assertEqual(successor["board_generation"], "103")
        self.assertNotEqual(successor["generation"], d.read_record(self.predecessor)["generation"])
        self.assertEqual(d.read_record(self.journal)["predecessor"]["status"], "RUNNING")
        self.run_tick()
        self.claim.assert_called_once()
        self.launch.assert_called_once()

    def test_local_archive_then_exact_board_release(self):
        first = self.run_tick()
        self.assertEqual(first["recovered"], [self.key])
        self.assertIn("verify the exact board RELEASE", first["holds"][0])
        self.assertEqual(d.read_record(self.journal)["phase"], "awaiting_release")
        self.claim.assert_not_called()
        self.launch.assert_not_called()
        self.release()
        self.assert_one_replacement(self.run_tick())

    def test_board_release_then_interrupted_local_archive(self):
        self.release()
        save = d.save

        def interrupt(target, data):
            if target == self.predecessor and data["status"] == d.DIED:
                self.assertEqual(d.read_record(self.journal)["release"], "102")
                self.assertEqual(d.read_record(self.journal)["phase"], "archiving")
                raise InterruptedError("local receipt write interrupted")
            save(target, data)

        with patch.object(d, "save", side_effect=interrupt):
            held = self.run_tick()["holds"]
        # OS exception text can include operator paths. Persist only the class.
        self.assertEqual(held[0], f"{self.key}: InterruptedError")
        self.assertNotIn("local receipt write interrupted", str(held))
        self.launch.assert_not_called()
        self.assertEqual(d.read_record(self.journal)["phase"], "archiving")
        self.assertEqual(d.read_record(self.journal)["release"], "102")
        self.assertEqual(d.read_record(self.predecessor)["status"], "RUNNING")
        self.claim.assert_not_called()
        self.assert_one_replacement(self.run_tick())

    def test_same_holder_restart_without_a_start_ack(self):
        self.grant["holder"] = self.grant.pop("retry_after")
        result = self.run_tick()["results"][0]
        self.assertEqual((result["holder"], result["recovery"], result["board_generation"]),
                         (self.job.holder, 1, "101"))
        self.assertNotEqual(result["generation"], self.grant["reconcile_recovery"]["generation"])
        self.run_tick()
        self.claim.assert_not_called()
        self.launch.assert_called_once()

    def test_lost_replacement_claim_ack_leaves_one_successor_intent(self):
        self.release()

        def lose_reply(*args):
            self.claim_effect(*args)
            raise OSError("board acknowledgement lost")

        self.claim.side_effect = lose_reply
        with self.assertRaisesRegex(OSError, "board acknowledgement lost"):
            self.run_tick()
        observed = d.dev._dev_open_reservation(self.ctx, self.board, self.spec.card)
        self.assertEqual(observed, "dependable-125-RS1.18-e2")
        self.assertEqual(d.read_record(self.journal)["successor"]["holder"], observed)
        self.assertIn("verify its start", self.run_tick()["holds"][0])
        self.claim.assert_called_once()
        self.launch.assert_not_called()

    def test_other_holder_and_missing_generation_preserve_receipt(self):
        self.release()
        self.post_reservation("other-holder")
        before = self.predecessor.read_bytes()
        self.assertIn("expected holder or board reservation", self.run_tick()["holds"][0])
        self.assertEqual(self.predecessor.read_bytes(), before)
        del self.grant["reconcile_recovery"]["generation"]
        self.assertIn("requires the exact attempt and board generations", self.run_tick()["holds"][0])
        self.assertEqual(self.predecessor.read_bytes(), before)
        self.assertFalse(self.journal.exists())
        self.claim.assert_not_called()

    def test_mismatched_release_reply_is_held(self):
        self.release(reply_to="99")
        self.assertIn("missing exact board RELEASE", self.run_tick()["holds"][0])
        self.assertFalse(self.journal.exists())
        self.claim.assert_not_called()

    def test_dirty_work_pending_proof_and_foreign_live_runner_are_held(self):
        self.release()
        original = d.read_record(self.predecessor)
        foreign = dict(original["runner"], host="foreign-worker")
        cases = [
            ({"status": "PROOF_PENDING", "head_sha": "b" * 40}, "inspect existing work and proof"),
            ({"runner": foreign}, "live or unverified"),
        ]
        for fields, reason in cases:
            with self.subTest(fields=fields):
                d.save(self.predecessor, dict(original, **fields))
                before = self.predecessor.read_bytes()
                self.assertTrue(any(reason in hold for hold in self.run_tick()["holds"]))
                self.assertEqual(self.predecessor.read_bytes(), before)
                self.assertFalse(self.journal.exists())
        self.claim.assert_not_called()
        self.launch.assert_not_called()

    def test_uncertain_charge_with_exit_evidence_stays_unresolved(self):
        self.release()
        attempt = d.modal.reserve(self.ledger, 10.0, 3.0, self.job.holder)
        d.modal.settle(self.ledger, attempt, None, None)
        d.modal.write_exit(self.ledger, attempt, status="DIED")
        before = self.ledger.read_bytes()
        self.assertIn("charge is unresolved", self.run_tick()["holds"][0])
        self.assertEqual(self.ledger.read_bytes(), before)
        self.assertEqual(d.read_record(self.predecessor)["status"], "RUNNING")
        self.claim.assert_not_called()

    def git(self, *args, cwd):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.test",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.test")
        return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True,
                              text=True).stdout.strip()

    def real_checkout(self):
        """A real clone of the card's repository with the card's task branch checked out beside it."""
        clone = self.root / self.spec.repo.split("/")[1]
        clone.mkdir()
        self.git("init", "-q", "-b", "main", cwd=clone)
        for name in ("kept-1.md", "kept-2.md"):
            (clone / name).write_text("base\n")
        self.git("add", ".", cwd=clone)
        self.git("commit", "-qm", "base", cwd=clone)
        base = self.git("rev-parse", "HEAD", cwd=clone)
        worktree = self.root / "state" / "worktrees" / "attempt"
        self.git("worktree", "add", "-q", "-b", f"task/{self.spec.plan}/{self.spec.card}", str(worktree), cwd=clone)
        self.stub(d, "retained_work", side_effect=self.real_retained_work)
        d.save(self.predecessor, dict(d.read_record(self.predecessor), base_sha=base))
        self.stub(d, "remote_base", return_value=base)
        return worktree

    def test_dirty_zero_commit_worktree_is_held_across_staged_unstaged_and_untracked_paths(self):
        """A worker killed with no commit can still have written six files, 98 lines: nothing retires it."""
        self.release()
        worktree = self.real_checkout()
        (worktree / "staged-1.md").write_text("line\n" * 30)
        (worktree / "staged-2.md").write_text("line\n" * 30)
        self.git("add", "staged-1.md", "staged-2.md", cwd=worktree)
        (worktree / "kept-1.md").write_text("base\n" + "edit\n" * 19)
        (worktree / "kept-2.md").write_text("base\n" + "edit\n" * 9)
        (worktree / "new-1.md").write_text("line\n" * 5)
        (worktree / "new-2.md").write_text("line\n" * 5)
        before = self.predecessor.read_bytes()
        hold = self.run_tick()["holds"][0]
        self.assertIn("worktree is retained", hold)
        self.assertIn("6 changed paths and 0 local-only commits", hold)
        self.assertEqual(self.predecessor.read_bytes(), before)
        self.assertFalse(self.journal.exists())
        self.assertEqual((worktree / "new-2.md").read_text(), "line\n" * 5)
        self.assertEqual(len((worktree / "staged-1.md").read_text().splitlines()), 30)
        self.claim.assert_not_called()
        self.launch.assert_not_called()

    def test_local_only_commit_and_unreleased_clean_checkout_are_held(self):
        self.release()
        worktree = self.real_checkout()
        before = self.predecessor.read_bytes()
        self.assertIn("clean checkout still registered", self.run_tick()["holds"][0])
        (worktree / "kept-1.md").write_text("done\n")
        self.git("commit", "-qam", "unpushed", cwd=worktree)
        self.assertIn("0 changed paths and 1 local-only commits", self.run_tick()["holds"][0])
        self.assertEqual(self.predecessor.read_bytes(), before)
        self.assertFalse(self.journal.exists())
        self.claim.assert_not_called()

    def test_unreadable_checkout_is_retained_work_not_an_empty_one(self):
        self.release()
        self.real_checkout()
        with patch.object(d.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 120)):
            self.assertIn("checkout unreadable", self.real_retained_work(
                self.root / "missing", self.spec, dict(d.read_record(self.predecessor), worktree=str(self.root))))

    def test_live_orphan_worker_at_fifty_minutes_blocks_retirement_and_settlement(self):
        """The pass is gone but the worker it launched still runs: nothing is archived, settled or replaced."""
        self.release()
        old = (datetime.now(timezone.utc) - timedelta(minutes=50)).isoformat()
        d.save(self.predecessor, dict(d.read_record(self.predecessor), updated=old))
        before, ledger = self.predecessor.read_bytes(), self.ledger.read_bytes()
        with patch.object(d.modal, "open_attempts", return_value={"worker": d.modal.ALIVE}), \
                patch.object(d.modal, "recover_dead") as settle:
            held = self.run_tick()["holds"]
        self.assertIn("runner or native take is live or unverified", held[0])
        settle.assert_not_called()
        self.assertEqual(self.predecessor.read_bytes(), before)
        self.assertEqual(self.ledger.read_bytes(), ledger)
        self.assertFalse(self.journal.exists())
        self.claim.assert_not_called()
        self.launch.assert_not_called()

    def test_stale_generation_never_authorizes_recovery(self):
        self.release()
        original = d.read_record(self.ownership)
        before = self.predecessor.read_bytes()
        for label, change in (("local ownership", lambda: d.save(self.ownership, dict(original, generation="newer"))),
                              ("grant", lambda: self.grant["reconcile_recovery"].update(generation="older"))):
            with self.subTest(label):
                change()
                held = self.run_tick()["holds"]
                self.assertTrue(any("generation" in hold for hold in held), held)
                self.assertEqual(self.predecessor.read_bytes(), before)
                self.assertFalse(self.journal.exists())
                d.save(self.ownership, original)
                self.grant["reconcile_recovery"]["generation"] = d.read_record(self.predecessor)["generation"]
        self.claim.assert_not_called()

    def test_one_continuation_or_one_replacement_never_both(self):
        self.release()
        self.grant["holder"] = self.job.holder  # A continuation and a replacement in one grant.
        self.assertIn("one named holder", self.run_tick()["holds"][0])
        self.assertFalse(self.journal.exists())
        self.claim.assert_not_called()
        self.launch.assert_not_called()

    def test_a_ledger_that_does_not_show_the_attempts_settled_spend_never_retires_it(self):
        """Missing, empty, unrelated or half-written: none of them is evidence that nothing is owed."""
        self.release()
        before = self.predecessor.read_bytes()
        other = d.modal.reserve(self.ledger, 10.0, 3.0, "someone-else")
        d.modal.settle(self.ledger, other, 1.0, None)
        settled = d.read_record(self.ledger)
        mine = d.read_record(self.predecessor)["ledger_attempt"]
        cases = {
            "empty": ({"attempts": {}}, "holds no settled record"),
            "unrelated": ({"attempts": {k: v for k, v in settled["attempts"].items() if k != mine}},
                          "holds no settled record"),
            "no charge": ({"attempts": dict(settled["attempts"], **{mine: {
                k: v for k, v in settled["attempts"][mine].items() if k != "charge"}})},
                          "holds no settled record"),
            "negative charge": ({"attempts": dict(settled["attempts"], **{mine: dict(
                settled["attempts"][mine], charge=-1.0)})}, "holds no settled record"),
            # An older settled attempt under the same holder name is not this attempt's own record.
            "only an older attempt": ({"attempts": dict(
                {k: v for k, v in settled["attempts"].items() if k != mine},
                **{"older-attempt": dict(settled["attempts"][mine], started=1.0)})}, "holds no settled record"),
            "still reserved": ({"attempts": dict(settled["attempts"], **{mine: dict(
                settled["attempts"][mine], state="reserved")})}, "charge is unresolved"),
        }
        for label, (ledger, message) in cases.items():
            with self.subTest(label):
                d.save(self.ledger, ledger)
                if label == "still reserved":
                    d.modal.write_exit(self.ledger, mine, status="DIED")  # Closed, but never settled.
                held = self.run_tick()["holds"]
                self.assertTrue(any(message in hold for hold in held), held)
                self.assertEqual(self.predecessor.read_bytes(), before)
                self.assertFalse(self.journal.exists())
        self.ledger.unlink()
        self.assertTrue(any("unverified" in hold for hold in self.run_tick()["holds"]))
        self.claim.assert_not_called()
        self.launch.assert_not_called()

    def ready_unstarted(self, *, replace=False):
        """Leave a recovery journal `ready` with its successor not yet started, as an interrupted pass would."""
        if replace:
            self.release()
        else:
            self.grant["holder"] = self.grant.pop("retry_after")
        report = dict(lane=self.spec.lane, attention=[])
        d.save(self.args.execute, self.permit)
        with patch.object(d, "check_live"):
            self.assertEqual(d.recover_interrupted_attempt(self.args, self.permit, report, self.key, self.grant),
                             (True, False))
        self.assertEqual(d.read_record(self.journal)["phase"], "ready")

    def test_fresh_evidence_that_rejects_a_ready_recovery_leaves_the_card_unadmitted(self):
        for replace_holder in (False, True):
            for label in ("unresolved charge", "changed ownership"):
                with self.subTest(replace=replace_holder, rejection=label):
                    self.tearDown_state()
                    self.ready_unstarted(replace=replace_holder)
                    if label == "unresolved charge":
                        attempt = d.modal.reserve(self.ledger, 10.0, 3.0, self.job.holder)
                        d.modal.settle(self.ledger, attempt, None, None)
                    else:
                        d.save(self.ownership, dict(d.read_record(self.ownership), generation="newer"))
                    report = self.run_tick()
                    self.assertTrue(any(self.key in hold for hold in report["holds"]), report["holds"])
                    self.assertTrue(any("guarded recovery was rejected" in s["reason"] for s in report["skipped"]),
                                    report["skipped"])
                    self.claim.assert_not_called()
                    self.launch.assert_not_called()

    def tearDown_state(self):
        """Return the fixture's receipts, journal and ledger to their first state for the next subtest."""
        self.journal.unlink(missing_ok=True)
        d.save(self.ledger, {"attempts": {}})
        spent = d.modal.reserve(self.ledger, 10.0, 3.0, self.job.holder)
        d.modal.settle(self.ledger, spent, 0.5, {"input": 1})
        d.save(self.predecessor, dict(d.read_record(self.predecessor), status="RUNNING", ledger_attempt=spent))
        self.grant.pop("holder", None)
        self.grant["retry_after"] = self.job.holder
        self.comments[1:] = []
        d.save(self.ownership, dict(d.read_record(self.ownership), generation=d.read_record(self.predecessor)["generation"]))
        self.claim.reset_mock()
        self.launch.reset_mock()

    def start_through_the_real_runner(self, acknowledge):
        """A same-holder restart whose worker, board ACK and launch run through `run_one`/`run_child`."""
        self.grant["holder"] = self.grant.pop("retry_after")
        self.launch.side_effect = REAL_RUN_ONE
        spawned = []

        def run_card(*, on_start, **kwargs):
            on_start(self.base)
            spawned.append(kwargs["holder"])
            return dict(status="READY-PROOF")

        self.stub(d.runner, "run_card", side_effect=run_card)
        self.stub(d, "acknowledge", side_effect=acknowledge)
        self.stub(d, "free_window")
        return self.run_tick()["results"][0], spawned

    def reclaim_under_the_same_name(self):
        """The holder's reservation is released and the same name reserves again: a new generation."""
        self.release()
        self.post_reservation(self.job.holder)

    def test_an_ack_and_a_launch_stay_bound_to_the_original_reservation(self):
        posted = []

        def intact(job, sha):
            d.dispatch_guard.check()
            posted.append(job.holder)
            return "101"

        result, spawned = self.start_through_the_real_runner(intact)
        self.assertEqual((result["status"], posted, spawned), ("READY-PROOF", [self.job.holder], [self.job.holder]))

    def test_a_reservation_replaced_before_the_ack_gets_no_ack_and_no_worker(self):
        posted = []

        def replaced_first(job, sha):
            self.reclaim_under_the_same_name()
            d.dispatch_guard.check()  # The ACK's own post-time check.
            posted.append(job.holder)
            return "103"

        result, spawned = self.start_through_the_real_runner(replaced_first)
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("stale board reservation generation", result["reason"])
        self.assertEqual((posted, spawned), ([], []))

    def test_a_reservation_replaced_after_the_ack_still_starts_no_worker(self):
        posted = []

        def replaced_after(job, sha):
            d.dispatch_guard.check()
            posted.append(job.holder)
            self.reclaim_under_the_same_name()
            return "101"

        result, spawned = self.start_through_the_real_runner(replaced_after)
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("stale board reservation generation", result["reason"])
        self.assertEqual((posted, spawned), ([self.job.holder], []))

    def spawn_after_replacement(self, spawn):
        """A worker whose process start comes after `on_start` returned and the reservation was replaced."""
        self.grant["holder"] = self.grant.pop("retry_after")
        self.launch.side_effect = REAL_RUN_ONE
        outcome = {}

        def run_card(*, on_start, **kwargs):
            on_start(self.base)
            self.reclaim_under_the_same_name()  # After the ACK and the pre-launch guard, before the exec.
            try:
                spawn()
            except d.dispatch_guard.Refused as exc:
                outcome["refused"] = str(exc)
                raise
            outcome["started"] = True
            return dict(status="READY-PROOF")

        self.stub(d.runner, "run_card", side_effect=run_card)
        self.stub(d, "acknowledge", side_effect=lambda job, sha: "101")
        self.stub(d, "free_window")
        result = self.run_tick()["results"][0]
        return result, outcome

    def test_a_replaced_reservation_stops_the_cli_worker_at_its_exec(self):
        with patch.object(d.runner.subprocess, "run") as execute:
            result, outcome = self.spawn_after_replacement(lambda: d.runner.run_worker(
                ["codex", "exec"], "prompt", self.root, provider="codex", cache_dir=self.root / "cache",
                timeout_seconds=5))
        execute.assert_not_called()
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("stale board reservation generation", outcome["refused"])
        self.assertNotIn("started", outcome)

    def test_a_replaced_reservation_stops_the_omp_worker_at_its_exec(self):
        real, started = subprocess.Popen, []

        def popen(cmd, *args, **kwargs):
            if cmd[0] == "omp":
                started.append(cmd)
            return real(cmd, *args, **kwargs)  # Liveness probes (`ps`) still run.

        with patch.object(d.modal.subprocess, "Popen", side_effect=popen), \
                patch.dict(os.environ, {d.modal.KEY_ENV: "sentinel"}), \
                patch.object(d.modal, "require_token"):
            result, outcome = self.spawn_after_replacement(lambda: d.modal.run_omp(
                self.root, "prompt", "https://example.invalid", "model", 5))
        self.assertEqual(started, [])
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("stale board reservation generation", outcome["refused"])

    def test_an_unreplaced_reservation_lets_the_cli_worker_exec(self):
        self.grant["holder"] = self.grant.pop("retry_after")
        self.launch.side_effect = REAL_RUN_ONE
        ran = []

        def run_card(*, on_start, **kwargs):
            on_start(self.base)
            d.runner.run_worker(["codex", "exec"], "prompt", self.root, provider="codex",
                                cache_dir=self.root / "cache", timeout_seconds=5)
            return dict(status="READY-PROOF")

        self.stub(d.runner, "run_card", side_effect=run_card)
        self.stub(d, "acknowledge", side_effect=lambda job, sha: "101")
        self.stub(d, "free_window")
        with patch.object(d.runner.subprocess, "run", side_effect=lambda *a, **k: ran.append(a)):
            self.assertEqual(self.run_tick()["results"][0]["status"], "READY-PROOF")
        self.assertEqual(len(ran), 1)

    def test_late_native_take_is_held_before_archive(self):
        self.release()
        row = d.read_record(self.predecessor)
        prompt = self.root / "prompt.txt"
        prompt.write_text("test prompt")
        row.update(transport="native", prompt=str(prompt), native_attempt="current")
        d.save(self.predecessor, row)
        d.record_take(prompt, native_attempt="current", holder=self.job.holder, repo=self.spec.repo,
                      take_state="offered")
        inspect = d.native_custody

        def late_take(row, *, seal=False):
            if seal:
                d.record_take(prompt, take_state="claimed", native_agent="late")
                d.link_message(prompt, "author.txt", "late")
            return inspect(row, seal=seal)

        with patch.object(d, "native_custody", side_effect=late_take):
            self.assertIn("native handoff was taken", self.run_tick()["holds"][0])
        self.assertEqual(d.read_record(self.predecessor)["status"], "RUNNING")
        self.assertEqual(prompt.with_name("author.txt").read_text(), "late")
        self.claim.assert_not_called()

    def test_a_stopped_lane_does_not_mutate_a_guarded_receipt(self):
        self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
        before = self.predecessor.read_bytes()
        with self.assertRaisesRegex(ValueError, "stops this lane"):
            self.run_tick()
        self.assertEqual(self.predecessor.read_bytes(), before)
        self.assertFalse(self.journal.exists())


class ResumeOneShotAdmissionTests(unittest.TestCase):
    """Local receipts identify programmatic one-shot workers, not live chats."""

    @staticmethod
    def row(card, holder, state="resume waiting", reply="101"):
        return {"plan": 66, "card": card, "holder": holder, "state": state,
                "reservation": "99", "resume": reply}

    def test_resume_six_one_shots_do_not_take_reply_admissions(self):
        rows = [self.row(f"A-{i}", f"worker-{i}-e1", reply=str(100 + i)) for i in range(1, 7)]
        identities = {(str(row["plan"]), row["card"], row["holder"], "99") for row in rows}
        self.assertEqual(d.dev._dev_admissions(rows, 6, 6, 6, [(66, "B-1", "X")],
                                               one_shots=identities), ["ADMIT START [66] B-1"])
        self.assertEqual(len(rows), 6)  # Board custody remains visible to the caller.

    def test_resume_one_shot_identity_is_exact(self):
        rows = [self.row("A-1", "worker", reply="101"), self.row("A-2", "worker", reply="102")]
        admits = d.dev._dev_admissions(rows, 6, 6, 6, [], one_shots={("66", "A-1", "worker", "99")})
        self.assertEqual(admits, ["ADMIT RESUME [66] A-2 to worker reply: 102"])

    def test_resume_old_receipt_does_not_identify_a_new_reservation(self):
        rows = [self.row("A-1", "worker")]
        past = {("66", "A-1", "worker", "98")}
        self.assertEqual(d.dev._dev_admissions(rows, 1, 1, 1, [], one_shots=past),
                         ["ADMIT RESUME [66] A-1 to worker reply: 101"])

    def test_resume_already_admitted_remains_counted_when_uncertain(self):
        rows = [self.row("A-1", "worker", "resume admitted")]
        admits = d.dev._dev_admissions(rows, 1, 1, 1, [(66, "B-1", "X")],
                                        one_shots={("66", "A-1", "worker", "99")})
        self.assertEqual(admits, [])


class AdmittedResumeTests(unittest.TestCase):
    """Replay parent and worker records without starting a worker or contacting a board."""

    start = datetime(2026, 12, 29, 15, tzinfo=timezone.utc)
    chat = "https://chatgpt.com/c/exact-session"
    head = "a" * 40

    def setUp(self):
        self.live = authority_fixture.install(self, None)
        self.comments = []
        self.reserve = self.post("STATUS", "parent", text="<!-- otto:plan:66:task:A-1:holder:worker -->")
        self.post("ACK", "parent", self.reserve, f"chat: {self.chat}\nbase: {'b' * 40}")
        self.stop = self.post("BLOCKED", "worker", text="BLOCKED A-1")
        self.reply = self.post("RESUME", "orchestrator", self.stop, to="worker",
                               text="Continue.\ncheckpoint: 2026-12-29T15:13:00Z", at=1)

    def post(self, kind, actor, reply_to="none", text="", *, to="all", run="plan-66", at=0):
        number = str(len(self.comments) + 100)
        body = (f"run: {run}\nmessage_id: m{number}\nfrom_session: {actor}\n"
                f"to_session: {to}\ntype: {kind}\nreply_to: {reply_to}\n\n{text}")
        self.comments.append(dict(id=int(number), body=body,
                                  created_at=(self.start + timedelta(minutes=at)).isoformat()))
        return number

    def ack(self, phase, at, due="", *, actor="parent", run="plan-66", chat=None, reply=None):
        return self.post("ACK", actor, reply or self.reply, at=at, run=run,
                         text=f"{phase}: observed\nchat: {chat or self.chat}\nreservation: {self.reserve}\n{due}")

    def states(self, minute, head=None):
        return d.dev._dev_holder_states(
            d.dev._dev_board_posts(self.comments), 66, {"orchestrator"},
            self.start + timedelta(minutes=minute), resume_dispatcher="parent", resume_run="plan-66",
            resume_head=lambda repo, branch: head if (repo, branch) == ("example/repo", "task/66/A-1") else None)

    def current(self, minute, head=None):
        return dict(self.states(minute, head)[0], plan=66)

    def test_resume_delivery_deadline_is_stable_and_capacity_stays_held(self):
        self.ack("admitted", 2, "delivery-due: 2026-12-29T15:05:00Z")
        row = self.current(4)
        self.assertEqual((row["state"], row["deliver"]), ("resume admitted", self.reply))
        self.ack("admitted", 4, "delivery-due: 2026-12-29T15:20:00Z")
        for minute in (5, 6):
            row = self.current(minute)
            resume, = row["resume_observations"]
            self.assertEqual((row["deliver"], resume["stage"], resume["delivery_due"]),
                             (None, "delivery overdue", "2026-12-29T15:05:00+00:00"))
            self.assertEqual(d.dev._dev_admissions([row], 1, 1, 1, [(66, "B-1", "X")]), [])

    def test_resume_delivery_is_once_and_ack_does_not_prove_progress(self):
        self.ack("admitted", 2, "delivery-due: 2026-12-29T15:05:00Z")
        delivered = self.ack("delivered", 4, "progress-due: 2026-12-29T15:17:00Z")
        self.ack("delivered", 5, "progress-due: 2026-12-29T15:30:00Z")
        self.post("STATUS", "worker", self.reply, "Still working", at=7)
        self.post("READY-PROOF", "another-worker", self.reply, "READY-PROOF A-1", at=8)
        row = self.current(13)
        resume, = row["resume_observations"]
        self.assertEqual((row["state"], row["deliver"], resume["delivered"], resume["stage"]),
                         ("active", None, delivered, "progress overdue"))
        self.assertEqual(resume["progress_due"], "2026-12-29T15:13:00+00:00")

    def test_resume_checks_the_exact_worker_proof_and_branch_head(self):
        self.ack("admitted", 2, "delivery-due: 2026-12-29T15:05:00Z")
        delivered = self.ack("delivered", 4, "progress-due: 2026-12-29T15:08:00Z")
        proof = self.post("READY-PROOF", "worker", f"m{delivered}", at=6, text=(
            f"READY-PROOF A-1 example/repo task/66/A-1 {self.head} CI run 1\n"
            f"claims left: none\nchat: {self.chat}\nreservation: {self.reserve}"))
        uncertain = self.current(9)
        self.assertEqual(uncertain["resume_observations"][0]["stage"], "progress overdue")
        self.assertEqual(uncertain["state"], "resume admitted")
        verified = self.current(9, self.head)
        observation, = verified["resume_observations"]
        self.assertEqual((verified["state"], observation["stage"], observation["progress"]),
                         ("proof", "progress confirmed", proof))

    def test_resume_hold_supersedes_the_admission_and_late_ack(self):
        self.ack("admitted", 2, "delivery-due: 2026-12-29T15:05:00Z")
        self.post("RULING", "orchestrator", self.stop, to="worker", text="disposition: HOLD", at=3)
        self.ack("delivered", 4, "progress-due: 2026-12-29T15:08:00Z")
        row = self.current(9)
        self.assertEqual((row["state"], row["ref"], row["deliver"], row["resume_observations"]),
                         ("blocked", self.stop, None, []))

    def test_resume_requires_the_original_session_and_parent_ack(self):
        self.ack("admitted", 2, "delivery-due: 2026-12-29T15:05:00Z", run="another-board")
        self.ack("delivered", 3, actor="unrelated")
        self.assertEqual(self.current(4)["resume_observations"][0]["stage"], "awaiting admission")
        self.ack("admitted", 4, chat="https://chatgpt.com/c/stale-session")
        row = self.current(5)
        self.assertEqual((row["state"], row["deliver"], row["resume_observations"][0]["stage"]),
                         ("resume admitted", None, "unbound"))
        self.assertEqual(d.dev._dev_admissions([row], 1, 1, 1, [(66, "B-1", "X")]), [])

    def test_resume_unbound_reply_gets_no_admission(self):
        self.post("RESUME", "orchestrator", "99999", to="worker", text="Go", at=2)
        row = self.current(3)
        self.assertEqual(row["resume_observations"][0]["stage"], "unbound")
        self.assertEqual(d.dev._dev_admissions([row], 1, 1, 1, [(66, "B-1", "X")]),
                         ["ADMIT START [66] B-1"])

    def test_resume_missing_timing_keeps_the_allocation(self):
        self.ack("admitted", 2)
        row = self.current(30)
        self.assertEqual((row["state"], row["deliver"], row["resume_observations"][0]["stage"]),
                         ("resume admitted", None, "timing gap"))

    def test_resume_finished_work_does_not_suggest_delivery_or_replacement(self):
        self.ack("admitted", 2, "delivery-due: 2026-12-29T15:05:00Z")
        self.post("MERGED", "parent", self.reserve, "MERGED A-1", at=3)
        self.assertEqual(self.states(8), [])
