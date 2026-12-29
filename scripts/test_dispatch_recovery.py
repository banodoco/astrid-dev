"""Offline attempt ownership checks for independent dispatcher processes."""
import json
import multiprocessing
import os
from dataclasses import replace
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import task_dispatch as d
import test_ember_runner as fixtures


def job_for(card="RS1.18"):
    spec = replace(fixtures.EmberRunnerTests()._spec(), card=card)
    return d.Job(spec, f"writer-125-{card}-1", "muse", d.runner.DEFAULT_MODEL,
                 None, (f"work/{card}",), reserved=True)


def run_pass(root, lane, started, release, duplicate=False):
    """Run real tick, lock and receipt code with a disposable board and author."""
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

    with patch.object(d, "check_permit"), patch.object(d, "admit_or_defer", return_value=None), \
            patch.object(d, "validate_permit"), patch.object(d, "queue", side_effect=queue), \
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
