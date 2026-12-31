"""Offline native-parent pickup. All authors are temporary local Bash scripts."""
import contextlib
from dataclasses import replace
import io
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import authority_fixture
import test_ember_runner as fixtures


class NativePickupTests(unittest.TestCase):
    def setUp(self):
        self.live = authority_fixture.install(self, None)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.state = home / "state"
        self.worktree = home / "author's tree"
        self.worktree.mkdir()
        self.prompt = home / "prompt files" / "start.txt"
        self.prompt.parent.mkdir()
        self.prompt.write_text("test prompt $(touch BAD)")
        self.wrapper = home / "author {script} $(touch BAD).sh"
        self.wrapper.write_text(
            'set -eu\n'
            'test "$PWD" = "$3"\n'
            'test "$(cat)" = "$(cat "$2")"\n'
            'printf "%s\\n" "$@" >> calls\n'
            'printf "COMMIT docs/a\\nProof: test_a.py" > "$5"\n')
        self.agent = "sm-native-relay"
        spec = replace(fixtures.EmberRunnerTests()._spec(), route="X")
        self.job = d.Job(spec, "test-125-RS1.18-1", d.PARENT, "example/native", "high", ("docs/a",),
                         native=True, native_pickup=(self.agent, self.wrapper))
        d.announce_consumer(self.state, self.agent, lane=spec.lane, model="*", next_wake=5)

    def publish(self, job=None, **options):
        return d.native_reply(job or self.job, self.state, self.prompt, self.worktree,
                              time.monotonic() + 15, worker_budget=15, **options)

    def test_published_prompt_runs_the_bound_model_once_without_a_timer(self):
        message = self.publish()
        self.assertEqual(message, "COMMIT docs/a\nProof: test_a.py")
        self.assertEqual((self.worktree / "calls").read_text().splitlines(),
                         [self.job.model, str(self.prompt), str(self.worktree), self.job.holder,
                          str(self.prompt.with_name("final.txt"))])
        self.assertFalse((self.worktree / "BAD").exists())
        self.assertEqual(self.prompt.with_name("author.txt").read_text(), self.agent)
        evidence, = d.native_handoffs(d.receipts(self.state))
        self.assertEqual((evidence["state"], evidence["observed_model"]), ("replied", self.job.model))
        self.assertEqual(d.native_consumers(self.state)[self.agent]["identity"]["pid"], os.getpid())

    def test_another_owner_can_win_before_the_child_takes(self):
        def manual_first(job, state, prompt):
            take = d.relay(state, job.holder, "manual")
            with patch.object(d.subprocess, "Popen") as author:
                result = d.relay_native(state, job.holder, self.agent, ["unused"],
                                        model=job.model, pickup_prompt=prompt)
            author.assert_not_called()
            self.assertTrue(result["already_taken"])
            d.relay(state, job.holder, "manual", "already answered", attempt=take["native_attempt"])
        with patch.object(d, "start_native_pickup", side_effect=manual_first):
            self.assertEqual(self.publish(), "already answered")
        self.assertEqual(d.receipts(self.state)[0]["native_agent"], "manual")

    def test_pickup_never_switches_prompt_model_or_consumer(self):
        d.announce_consumer(self.state, "another", lane=self.job.spec.lane, model=self.job.model)
        d.record(self.state, self.job, "RUNNING", prompt=str(self.prompt),
                 worktree=str(self.worktree), dispatcher_pid=os.getpid())
        for prompt, model, agent in ((self.prompt.with_name("old.txt"), self.job.model, self.agent),
                                     (self.prompt, "changed", self.agent),
                                     (self.prompt, self.job.model, "another")):
            with self.subTest(prompt=prompt, model=model, agent=agent), self.assertRaises(ValueError):
                d.relay_native(self.state, self.job.holder, agent, ["unused"],
                               model=model, pickup_prompt=prompt)
        self.assertFalse(self.prompt.with_name("author.txt").exists())

    def test_eligibility_and_single_slot_survive_a_keeper_wake(self):
        lane, model = self.job.spec.lane, self.job.model
        d.announce_consumer(self.state, "other", lane=lane, model=model)
        for args in (dict(lane="other", model=model), dict(lane=lane, model="another"),
                     dict(lane=lane, model=model, next_wake=15), dict(lane=lane, model=model, holder="busy")):
            d.announce_consumer(self.state, self.agent, **args)
            with self.subTest(args=args):
                self.assertFalse(d.native_readiness(self.state, lane=lane, model=model, agent=self.agent)["ready"])
        for status in ("CLAIMED", "RUNNING", "PROOF_PENDING"):
            d.record(self.state, self.job, status)
            d.announce_consumer(self.state, self.agent, lane=lane, model=model)
            ready = d.native_readiness(self.state, lane=lane, model=model, agent=self.agent)
            self.assertEqual(ready["ready"], status == "PROOF_PENDING")

    def test_missing_launcher_fails_at_publication_without_waiting(self):
        with patch.object(d.subprocess, "Popen", side_effect=OSError(2, "missing launcher")), \
                patch.object(d.time, "sleep") as sleep, self.assertRaisesRegex(ValueError, "missing launcher"):
            self.publish()
        sleep.assert_not_called()
        self.assertFalse(self.prompt.with_name("author.txt").exists())
        with self.assertRaisesRegex(ValueError, "pickup failed before take"):
            d.relay(self.state, self.job.holder, "late-timer")

    def test_child_failure_before_take_closes_the_prompt_to_a_delayed_timer(self):
        with patch.object(d, "start_native_pickup") as start, self.assertRaisesRegex(ValueError, "relay exited 2"):
            start.return_value.returncode = 2
            self.publish()
        with self.assertRaisesRegex(ValueError, "pickup failed before take"):
            d.relay(self.state, self.job.holder, "late-timer")

    def test_relay_is_reaped_even_if_the_parent_observes_an_immediate_reply(self):
        reaped = threading.Event()
        with patch.object(d.subprocess, "Popen") as start:
            start.return_value.wait.side_effect = reaped.set
            d.start_native_pickup(self.job, self.state, self.prompt)
            self.assertTrue(reaped.wait(2))
            self.assertTrue(start.call_args.kwargs["start_new_session"])

    def test_empty_author_is_reported_without_waiting_for_the_budget(self):
        self.wrapper.write_text("exit 7\n")
        with self.assertRaisesRegex(ValueError, "native author exited 7"):
            self.publish()
        self.assertEqual(d._journal(self.prompt)["exit"], 7)
        self.assertIn("no final message", self.prompt.with_name("pickup.log").read_text())

    def test_nonzero_exit_with_a_reply_still_refuses_edits(self):
        self.wrapper.write_text("echo partial; exit 3\n")
        with self.assertRaisesRegex(ValueError, "native author exited 3"):
            self.publish()

    def test_second_repository_preserves_the_parent_proof(self):
        sibling = replace(self.job, spec=replace(self.job.spec, repo="banodoco/astrid-app", route="S"))
        parent = replace(self.job, spec=replace(self.job.spec, route="S"), also=(sibling,))
        d.record(self.state, parent, "PROOF_PENDING", head_sha="parent proof")
        self.publish(parent, child=sibling)
        receipt = d.holder_row(self.state, parent)
        self.assertEqual(receipt["head_sha"], "parent proof")
        self.assertEqual(receipt["also"][sibling.spec.repo]["native_agent"], self.agent)

    def test_a_manual_reply_cannot_follow_its_holder_to_the_next_repository(self):
        sibling = replace(self.job, spec=replace(self.job.spec, repo="banodoco/astrid-app"), native_pickup=None)
        parent = replace(self.job, also=(sibling,), native_pickup=None)
        initial = {}

        def first(_):
            initial.update(d.relay(self.state, parent.holder, "author"))
            d.relay(self.state, parent.holder, "author", "first",
                    attempt=initial["native_attempt"])

        with patch.object(d.time, "sleep", side_effect=first):
            self.assertEqual(self.publish(parent), "first")
        d.record(self.state, parent, "PROOF_PENDING", head_sha="parent proof")
        self.prompt = self.prompt.parent / "second" / "start.txt"
        self.prompt.parent.mkdir()
        self.prompt.write_text("second repo prompt")

        def second(_):
            current = d.relay(self.state, parent.holder, "author")
            for old in (None, initial["native_attempt"]):
                with self.assertRaisesRegex(ValueError, "another native attempt"):
                    d.relay(self.state, parent.holder, "author", "first", attempt=old)
            d.relay(self.state, parent.holder, "author", "second", attempt=current["native_attempt"])

        with patch.object(d.time, "sleep", side_effect=second):
            self.assertEqual(self.publish(parent, child=sibling), "second")
        self.assertEqual(d.holder_row(self.state, parent)["head_sha"], "parent proof")

    def test_expired_take_never_launches(self):
        with patch.object(d, "start_native_pickup") as start, self.assertRaisesRegex(ValueError, "expired"):
            d.native_reply(self.job, self.state, self.prompt, self.worktree, 0)
        start.assert_not_called()

    def test_cli_requires_explicit_paired_host_options_on_a_native_parent_pass(self):
        base = ["task_dispatch.py", "--lane", "test", "--preflight", "permit"]
        name = ["--native-relay-agent", self.agent]
        script = ["--native-relay-wrapper", str(self.wrapper)]
        parent = ["--native-parent"]
        with patch.object(d, "tick", return_value={}) as tick, contextlib.redirect_stderr(io.StringIO()):
            for flags in (name + script, parent + name, parent + script,
                          parent + name + ["--native-relay-wrapper", "relative.sh"]):
                with self.subTest(flags=flags), patch("sys.argv", base + flags), self.assertRaises(SystemExit):
                    d.main()
            tick.assert_not_called()
            with patch("sys.argv", base + parent + name + script), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(d.main(), 0)
            self.assertEqual(tick.call_args.args[0].native_relay_wrapper, self.wrapper)


if __name__ == "__main__":
    unittest.main()
