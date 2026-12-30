"""Offline tests for the dispatcher's durable retry breaker."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest

import dispatch_breaker as breaker


class RetryBreakerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / "state"

    def fail(self, key, reason, route="muse/model"):
        breaker.observe(self.state, key, route, "BLOCKED", reason)

    def test_deterministic_provider_400_quarantines_the_route_for_every_card(self):
        self.fail("1/A", "provider returned HTTP 400 invalid_request_error")
        with self.assertRaisesRegex(breaker.Tripped, "route muse/model is quarantined"):
            breaker.check(self.state, "2/B", "muse/model")
        breaker.check(self.state, "2/B", "native/other")  # Another route keeps dispatching.

    def test_a_line_or_port_number_is_not_a_provider_400(self):
        for reason in ("exec failed at line 400", "listening on port 4000", "exit 400", None):
            self.fail("1/A", reason)
        self.assertEqual(breaker.snapshot(self.state)["routes"], {})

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
        self.fail("1/A", "HTTP 400 bad request")
        self.fail("1/A", "HTTP 400 bad request")
        stored = (self.state / breaker.NAME).read_text()
        self.assertNotIn("bad request", stored)  # A fingerprint, never the provider's text.
        with self.assertRaises(breaker.Tripped):
            breaker.check(self.state, "1/A", "muse/model")
        self.assertTrue(breaker.clear(self.state, "1/A"))
        self.assertTrue(breaker.clear(self.state, "muse/model"))
        self.assertFalse(breaker.clear(self.state, "muse/model"))
        breaker.check(self.state, "1/A", "muse/model")

    def test_an_unreadable_record_refuses_rather_than_reading_as_clear(self):
        self.state.mkdir()
        (self.state / breaker.NAME).write_text("{not json")
        with self.assertRaisesRegex(breaker.Tripped, "unreadable"):
            breaker.check(self.state, "1/A", "muse/model")

    def test_a_running_or_unjudged_status_changes_nothing(self):
        breaker.observe(self.state, "1/A", "muse/model", "RUNNING", "HTTP 400", now=datetime.now(timezone.utc))
        self.assertFalse((self.state / breaker.NAME).exists())


if __name__ == "__main__":
    unittest.main()
