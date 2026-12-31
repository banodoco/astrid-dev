"""Late native replies, real process lifetimes and an offline Git origin."""
from dataclasses import replace
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import authority_fixture
import test_ember_runner as fixtures


class NativeResultTests(unittest.TestCase):
    def stub(self, obj, name, value=None, **options):
        mock = patch.object(obj, name, return_value=value, **options)
        self.addCleanup(mock.stop)
        return mock.start()

    def setUp(self):
        self.live = authority_fixture.install(self, None)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = self.home = Path(tmp.name).resolve()
        self.state = home / "state"
        self.clone = home / "astrid-agent"
        self.remote = home / "remote"
        self.tree = self.state / "worktrees" / "author"
        self.spec = s = replace(fixtures.EmberRunnerTests()._spec(
            repo="banodoco/astrid-agent", proof="tests/test_inputs.py"), route="X", claims_left="none")
        self.branch = f"task/{s.plan}/{s.card}"
        self.key = f"{s.plan}/{s.card}"
        self.permit = dict(session="deploy", brief_sha256=hashlib.sha256(b"").hexdigest(), activation="approved",
                           expires="2099-01-01T00:00:00Z",
                           routes=dict(X=dict(transport="native", model="example/native", effort="high")),
                           cards={self.key: dict(repo=s.repo, paths=["forecast"], claims_left="none")})
        self.args = SimpleNamespace(state_dir=self.state, execute=home/"permit", plan=125, lane=None,
                                    native_parent=True, base_dir=home, limit=1, muse_cli_login=False)
        self.args.execute.write_text(json.dumps(self.permit))
        d.command("git", "init", "--bare", "-q", str(self.remote))
        d.command("git", "init", "-q", "-b", s.plan_branch, str(self.clone))
        for name, value in (("user.name", "Fixture"), ("user.email", "test@example.invalid"),
                            ("commit.gpgsign", "false")):
            d.command("git", "config", name, value, cwd=self.clone)
        d.command("git", "remote", "add", "origin", str(self.remote), cwd=self.clone)
        d.command("git", "commit", "-qm", "base", "--allow-empty", cwd=self.clone)
        d.command("git", "push", "-q", "origin", s.plan_branch, cwd=self.clone)
        d.command("git", "worktree", "add", "-qb", self.branch, str(self.tree), cwd=self.clone)
        self.base = d.command("git", "rev-parse", "HEAD", cwd=self.clone)
        self.job = d.Job(s, "test-125-RS1.18-1", d.PARENT, "example/native", "high", ("forecast",),
                         self.base, native=True, authority=d.proof_authority(self.permit, s))
        self.holder = self.job.holder
        self.target = self.state / (self.holder + ".json")
        self.stub(d, "current")
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(
            lane=s.lane, mode="programmatic", session="deploy", brief_sha256=self.permit["brief_sha256"],
            attention=[], holds=[], skipped=[], candidates=[]))
        self.stub(d, "context", SimpleNamespace(workspace=None))
        self.stub(d, "card_specs", [s])
        self.stub(d, "reservation", (SimpleNamespace(workspace=None), {}))
        self.reservation = self.stub(d.dev, "_dev_reservation_message_id", "original")
        self.stub(d, "check_upstream")
        self.check_holder = self.stub(d, "check_holder")
        self.stub(d, "rest", {"content": ""})
        self.stub(d, "_check_base_clone")
        self.proof = self.stub(d, "proof_step", side_effect=self.prove)
        self.author = self.stub(d.runner, "run_card", side_effect=AssertionError("second author"))

    def prove(self, job, folder, clone, row, *args, **kwargs):
        self.assertEqual(self.tip(), row["head_sha"])
        self.assertEqual(row["selectors"], self.spec.proof)
        self.assertEqual(row["scope_review"]["unexpected"], ["work.txt"])
        self.assertIn("resumed_native", row)
        row.update(status="READY-PROOF", comment="verified")
        d.save(self.target, row)
        return row

    def tip(self):
        return d.remote_task_tip(self.clone, self.spec)

    def complete(self, *, status=0, message="COMMIT work.txt\nProof: tests/test_inputs.py", ledger=None,
                 live=False, cleanup=False, with_take_id=False):
        source = self.home / "temp" / "start.txt"
        source.parent.mkdir()
        source.write_text("test prompt")
        self.prompt, offer = d.native_results.publish(self.state, source, self.job, "original")
        self.directory = self.prompt.parent
        with subprocess.Popen([sys.executable, "-c", "input()"], stdin=subprocess.PIPE, text=True) as publisher:
            row = d.record(self.state, self.job, "RUNNING", prompt=str(self.prompt), worktree=str(self.tree),
                           base_sha=self.base, native_offer=offer, dispatcher_pid=publisher.pid)
            if with_take_id:
                # The relay can take this offer before the parent sees the agent.
                row["native_attempt"] = "a" * 32
                d.save(d.handoff_journal(self.prompt), dict(
                    native_attempt=row["native_attempt"], holder=self.holder, repo=row["repo"],
                    take_state="offered"))
            row["runner"] = d.modal.process_identity(publisher.pid)
            d.save(self.target, row)
            relay = """
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
import task_dispatch as d
import authority_fixture
authority_fixture.serve()
author = '''import pathlib, time, sys
p=pathlib.Path
p('work.txt').write_text('original')
while not p('../release').exists():
    time.sleep(.01)
p(sys.argv[1]).write_text(sys.argv[2])
sys.exit(int(sys.argv[3]))'''
d.relay_native(Path(sys.argv[2]), sys.argv[3], 'author',
               [sys.executable,'-c',author,'{final}',sys.argv[4],sys.argv[5]],
               model='example/native', ledger=sys.argv[6] or None)
"""
            with subprocess.Popen([sys.executable, "-B", "-c", relay, str(Path(d.__file__).parent),
                                   str(self.state), self.holder, message, str(status), str(ledger or "")]) as proc:
                try:
                    deadline = time.monotonic() + 10
                    while not (self.tree / "work.txt").exists() and proc.poll() is None and time.monotonic() < deadline:
                        time.sleep(.01)
                    self.assertTrue((self.tree / "work.txt").exists())
                    if cleanup:
                        shutil.rmtree(source.parent)
                        self.assertTrue(self.prompt.is_file())
                    if not live:
                        publisher.communicate("\n", timeout=5)
                finally:
                    (self.tree.parent / "release").touch()
                self.assertEqual(proc.wait(timeout=10), 0)
            if live:
                publisher.communicate("\n", timeout=5)
        return d.read_record(self.target)

    def test_dead_publisher_retains_bound_take_before_agent_reaches_receipt(self):
        row = self.complete(with_take_id=True)
        self.assertIsNone(row.get("native_agent"))
        self.assertEqual(d.native_handoff(row)["outcome"], dict(saved=True, delivered=False, consumed=False))
        d.tick(self.args)
        d.tick(self.args)
        self.proof.assert_called_once()
        self.author.assert_not_called()
        self.assertEqual(d.read_record(self.target)["status"], "READY-PROOF")

    def test_late_result_with_replaced_take_cannot_enter_proof(self):
        row = self.complete(with_take_id=True)
        d.save(self.target, dict(row, native_attempt="b" * 32))
        d.tick(self.args)
        self.proof.assert_not_called()
        self.author.assert_not_called()
        self.assertTrue(self.tree.is_dir())
        self.assertFalse(self.tip())

    def test_dead_publisher_late_worker_next_native_tick_proves_once(self):
        row = self.complete(cleanup=True)
        self.assertFalse((self.directory / "answer.txt").exists())
        self.assertEqual(d.native_handoff(row)["outcome"], dict(saved=True, delivered=False, consumed=False))
        self.assertNotIn("COMMIT", json.dumps(d.native_handoff(row)))
        self.args.native_parent = False
        d.tick(self.args)
        self.assertEqual(d.read_record(self.target)["status"], "RECONCILE")
        self.assertTrue(self.tree.is_dir())
        self.assertFalse(self.tip())
        self.args.native_parent = True
        report = d.tick(self.args)
        self.assertEqual(report.get("proofs", [{}])[0].get("status"), "READY-PROOF", report)
        self.assertIn("Proof: tests/test_inputs.py", d.command("git", "log", "-1", "--format=%B", cwd=self.tree))
        d.tick(self.args)
        self.proof.assert_called_once()
        self.author.assert_not_called()

    def test_answer_delivered_is_not_consumed(self):
        row = self.complete(live=True)
        self.assertTrue((self.directory / "answer.txt").is_file())
        self.assertEqual(d.native_handoff(row)["outcome"], dict(saved=True, delivered=True, consumed=False))
        d.tick(self.args)
        self.proof.assert_called_once()

    def test_original_reader_dies_after_consuming_before_commit(self):
        row = self.complete(live=True)
        d.native_results.write(self.directory / "consumed.json", {"by": "original"})
        d.tick(self.args)
        self.proof.assert_called_once()
        self.assertTrue(self.tip())

    def test_retained_signal_names_owner_and_only_affected_tasks(self):
        self.complete(message="")
        d.tick(self.args)
        rows = d.receipts(self.state)
        conflicts = {"125/a": {"holder": self.holder}, "125/b": {"holder": "other"}}
        alert, = d.native_recovery_report(rows, conflicts)
        self.assertEqual(alert["owner"], self.spec.orchestrator)
        self.assertEqual(alert["holder"], self.holder)
        self.assertTrue(alert["outcome"]["invalid"])
        self.assertEqual(alert["blocked"], ["125/a"])
        self.assertEqual(rows[0]["status"], "RECONCILE")

    def test_original_result_is_exclusive_and_other_generation_cannot_take_it(self):
        row = self.complete()
        with self.assertRaises(FileExistsError):
            d.native_results.write(self.directory/"result.json", {})
        row["native_offer"]["id"] = "0"*32
        d.save(self.target, row)
        d.tick(self.args)
        self.assertFalse(self.tip())

    def test_edited_files_or_changed_grant_or_board_never_push(self):
        row = self.complete()
        self.reservation.return_value = "replacement"
        with self.assertRaisesRegex(ValueError, "reservation changed"):
            d.resume_native(self.args, self.permit, row)
        self.reservation.return_value = "original"
        self.permit["activation"] = "another"
        with self.assertRaisesRegex(ValueError, "authority"):
            d.resume_native(self.args, self.permit, row)
        self.permit["activation"] = "approved"
        (self.tree / "work.txt").write_text("intervening edit")
        with self.assertRaisesRegex(ValueError, "changed"):
            d.resume_native(self.args, self.permit, row)
        self.assertFalse(self.tip())

    def test_uncertain_charge_holds(self):
        ledger = self.home / "ledger.json"
        d.save(ledger, dict(attempts=dict(a=dict(label=self.holder, state="uncertain"))))
        row = self.complete(ledger=ledger)
        with self.assertRaisesRegex(ValueError, "charge"):
            d.resume_native(self.args, self.permit, row)
        self.assertFalse(self.tip())

    def test_failed_author_or_empty_answer_never_continues(self):
        row = self.complete(status=1)
        self.assertTrue(d.native_handoff(row)["outcome"]["invalid"])
        d.tick(self.args)
        self.assertEqual(d.read_record(self.target)["status"], "RECONCILE")
        self.assertFalse(self.tip())

    def test_blank_reply_does_not_commit_dirty_tree(self):
        self.complete(message="")
        d.tick(self.args)
        self.assertFalse(self.tip())

    def test_locked_proof_or_duplicate_reader_does_not_take(self):
        row = self.complete()
        with (self.state / (self.holder + ".proof.lock")).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIsNone(d.resume_native(self.args, self.permit, row))
            self.assertFalse(self.tip())
        self.assertTrue(d.resume_native(self.args, self.permit, row))
        self.assertIsNone(d.resume_native(self.args, self.permit, row))
        self.proof.assert_called_once()

    def test_remote_ack_lost_rechecks_exact_head_without_second_push(self):
        row = self.complete()
        calls = []
        real = d.command
        def lost(*args, **kwargs):
            result = real(*args, **kwargs)
            if args[:2] == ("git", "push"):
                calls.append(args)
                raise TimeoutError("lost response")
            return result
        with patch.object(d, "command", side_effect=lost):
            with self.assertRaises(TimeoutError):
                d.resume_native(self.args, self.permit, row)
            self.assertTrue(self.tip())
            self.assertTrue(d.resume_native(self.args, self.permit, row))
        self.assertEqual(len(calls), 1)
        self.proof.assert_called_once()

    def test_live_reader_uses_its_own_saved_answer_and_retires_private_output(self):
        start = self.home / "start.txt"
        start.write_text("test prompt")
        d.record(self.state, self.job, "RUNNING", base_sha=self.base)
        message = "COMMIT work.txt\nProof: tests/test_inputs.py"
        def relay(_):
            result = d.relay_native(self.state, self.holder, "author",
                                    [sys.executable, "-c", "import sys; sys.stdout.write(sys.argv[1])",
                                     message], model=self.job.model)
            self.assertTrue(result["submitted"])
        with patch.object(d.time, "sleep", side_effect=relay):
            self.assertEqual(d.native_reply(self.job, self.state, start, self.tree, time.monotonic() + 10,
                                            reservation="original"), message)
        row = d.read_record(self.target)
        self.assertEqual(d.native_handoff(row)["outcome"], dict(saved=True, delivered=True, consumed=True))
        self.assertNotIn(message, json.dumps(row))
        self.assertFalse(d.native_stranded(row))
        path = d.native_results.directory(self.state, row)
        receipt = d.record(self.state, self.job, "RUNNING", head_sha="a"*40, proof_deadline="later")
        self.assertEqual(receipt["native_result_id"], row["native_offer"]["id"])
        self.assertFalse(path.exists())

    def test_saved_without_answer_link_never_reports_delivery(self):
        row = self.complete(live=True)
        (self.directory / "answer.txt").unlink()
        observation = d.native_handoff(row)
        self.assertEqual(observation["state"], "unverified")
        self.assertEqual(observation["terminal_response"], "saved, unconsumed")
        self.assertFalse(observation["outcome"]["delivered"])

    def test_derived_grant_matches_original_before_its_own_claim(self):
        row = self.complete()
        grant = self.permit["cards"].pop(self.key)
        self.permit["grant_ready"] = True
        self.stub(d, "ready_grant", dict(grant, holder=self.holder))
        self.args.execute.write_text(json.dumps(self.permit))
        self.assertTrue(d.resume_native(self.args, self.permit, row))
        self.proof.assert_called_once()

    def test_multi_repository_recovery_stays_held(self):
        row = self.complete()
        self.assertFalse(self.tip())
        row["also"] = {"other/repo": {"status": "RUNNING"}}
        d.save(self.target, row)
        with self.assertRaisesRegex(ValueError, "multi-repository"):
            d.resume_native(self.args, self.permit, row)
        self.assertFalse(self.tip())

    def test_an_intervening_board_stop_and_a_lane_stop_keep_work(self):
        row = self.complete()
        self.check_holder.side_effect = ValueError("board stop")
        with self.assertRaisesRegex(ValueError, "board stop"):
            d.resume_native(self.args, self.permit, row)
        self.check_holder.side_effect = None
        self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
        with self.assertRaisesRegex(ValueError, "stops this lane"):
            d.resume_native(self.args, self.permit, row)
        self.assertFalse(self.tip())
        self.assertFalse((self.directory / "consumed.json").exists())
