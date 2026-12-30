"""Offline tests for the dispatcher's durable retry breaker."""
from datetime import datetime, timezone
import json
import multiprocessing
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import dispatch_breaker as breaker
import ember_runner


class RetryBreakerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / "state"

    def fail(self, key, reason, route="muse/model", error_class=None):
        breaker.observe(self.state, key, route, "BLOCKED", reason, error_class=error_class)

    def test_the_runner_and_the_breaker_agree_on_the_class_name(self):
        self.assertEqual(breaker.PROVIDER_400, ember_runner.PROVIDER_400)

    def test_a_provider_400_class_quarantines_the_route_for_every_card(self):
        self.fail("1/A", "codex exec failed (exit 1, steps=0)", error_class=breaker.PROVIDER_400)
        with self.assertRaisesRegex(breaker.Tripped, "route muse/model is quarantined"):
            breaker.check(self.state, "2/B", "muse/model")
        breaker.check(self.state, "2/B", "native/other")  # Another route keeps dispatching.

    def test_failure_text_alone_never_quarantines_a_route(self):
        # A GitHub 400 is worded like a provider's, but it carries no provider class.
        self.fail("1/A", "records proof failed (gh api exited 1: HTTP 400 Bad Request)")
        self.assertEqual(breaker.snapshot(self.state)["routes"], {})
        breaker.check(self.state, "2/B", "muse/model")

    def test_repeated_identical_failures_stop_the_card_and_only_the_card(self):
        self.fail("1/A", "worker 4411 exited 1 in /tmp/run-77/work")
        breaker.check(self.state, "1/A", "muse/model")
        self.fail("1/A", "worker 5530 exited 1 in /tmp/run-91/work")  # Same fault, different ids.
        with self.assertRaisesRegex(breaker.Tripped, "1/A stopped after 2 identical failures"):
            breaker.check(self.state, "1/A", "muse/model")
        breaker.check(self.state, "1/B", "muse/model")

    def test_a_different_failure_or_a_delivered_result_restarts_the_streak(self):
        self.fail("1/A", "worker exited 1")
        self.fail("1/A", "proof refused: selector missing")
        breaker.check(self.state, "1/A", "muse/model")
        self.fail("1/A", "proof refused: selector missing")
        breaker.observe(self.state, "1/A", "muse/model", "READY-PROOF", None)
        breaker.check(self.state, "1/A", "muse/model")
        self.fail("1/A", "proof refused: selector missing")
        breaker.check(self.state, "1/A", "muse/model")

    def test_the_breaker_survives_a_restart_and_lifts_only_when_cleared(self):
        self.fail("1/A", "provider said: bad request body", error_class=breaker.PROVIDER_400)
        self.fail("1/A", "provider said: bad request body", error_class=breaker.PROVIDER_400)
        self.assertNotIn("bad request body", breaker.path(self.state).read_text())  # A fingerprint only.
        with self.assertRaises(breaker.Tripped):
            breaker.check(self.state, "1/A", "muse/model")
        self.assertTrue(breaker.clear(self.state, "1/A"))
        self.assertTrue(breaker.clear(self.state, "muse/model"))
        self.assertFalse(breaker.clear(self.state, "muse/model"))
        breaker.check(self.state, "1/A", "muse/model")

    def test_an_unreadable_record_refuses_rather_than_reading_as_clear(self):
        breaker.path(self.state).parent.mkdir(parents=True)
        breaker.path(self.state).write_text("{not json")
        with self.assertRaisesRegex(breaker.Tripped, "unreadable"):
            breaker.check(self.state, "1/A", "muse/model")

    def test_a_running_or_unjudged_status_changes_nothing(self):
        breaker.observe(self.state, "1/A", "muse/model", "RUNNING", "HTTP 400", now=datetime.now(timezone.utc))
        self.assertFalse(breaker.path(self.state).exists())


def hammer(state, number):
    for _ in range(25):
        breaker.observe(Path(state), f"1/C{number}", "muse/model", "BLOCKED", "worker exited 1")


class AuxiliaryStateTests(unittest.TestCase):
    """The dispatcher reads every `*.json` in its state root as a receipt: auxiliary files stay out of it."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / "state"

    def test_breaker_state_and_its_temporary_files_never_appear_in_the_receipt_directory(self):
        import task_dispatch as d
        d.save(self.state / "holder-1.json", dict(holder="holder-1", status="RUNNING"))
        breaker.observe(self.state, "1/A", "muse/model", "BLOCKED", "worker exited 1", error_class=breaker.PROVIDER_400)
        self.assertEqual([p.name for p in self.state.glob("*.json")], ["holder-1.json"])
        self.assertEqual([r["holder"] for r in d.receipts(self.state)], ["holder-1"])

    def test_an_interrupted_write_leaves_the_old_record_and_no_receipt_poison(self):
        import task_dispatch as d
        breaker.observe(self.state, "1/A", "muse/model", "BLOCKED", "worker exited 1")
        before = breaker.path(self.state).read_text()
        with patch.object(breaker.os, "replace", side_effect=InterruptedError("killed mid-write")):
            with self.assertRaises(InterruptedError):
                breaker.observe(self.state, "1/A", "muse/model", "BLOCKED", "worker exited 1")
        self.assertEqual(breaker.path(self.state).read_text(), before)
        self.assertEqual(list(breaker.aux_dir(self.state).glob("*.tmp")), [])
        self.assertEqual(d.receipts(self.state), [])
        self.assertEqual(breaker.snapshot(self.state)["cards"]["1/A"]["count"], 1)

    def test_a_crash_that_left_a_temporary_file_poisons_nothing(self):
        import task_dispatch as d
        breaker.observe(self.state, "1/A", "muse/model", "BLOCKED", "worker exited 1")
        (breaker.aux_dir(self.state) / ".breakers.json.partial.tmp").write_text('{"cards": ')
        self.assertEqual(d.receipts(self.state), [])
        breaker.check(self.state, "2/B", "muse/model")

    def test_concurrent_writers_keep_every_record_whole_while_receipts_are_scanned(self):
        import task_dispatch as d
        context = multiprocessing.get_context("spawn")
        workers = [context.Process(target=hammer, args=(str(self.state), n)) for n in range(4)]
        for worker in workers:
            worker.start()
        while any(worker.is_alive() for worker in workers):
            self.assertEqual(d.receipts(self.state), [])  # A scan never trips over a half-written file.
        for worker in workers:
            worker.join(30)
            self.assertEqual(worker.exitcode, 0)
        cards = json.loads(breaker.path(self.state).read_text())["cards"]
        self.assertEqual({key: value["count"] for key, value in cards.items()}, {f"1/C{n}": 25 for n in range(4)})


if __name__ == "__main__":
    unittest.main()
