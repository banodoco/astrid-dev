"""Offline renewal and live-holder fences. Custody examples: Otto gp-loop-1, gp-12/14/15."""
import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import task_dispatch as d
from test_lane_briefs import brief


def repeat_permit(state, path, lane, permit, *, now=None):
    """Install the operator's original grant separately from the supervisor's working copy."""
    now = now or datetime.now(timezone.utc)
    original = dict(permit, renewal=dict(lane=lane, session="gp-sess-lead-2", generation=2),
                    expires=(now + timedelta(minutes=10)).isoformat())
    d.save(state / "permit-grants" / f"{lane}.json",
           dict(status="active", renewable=True, issued_at=now.isoformat(),
                renew_until=(now + timedelta(hours=1)).isoformat(), permit=original))
    d.save(path, original)
    return original, dict(original, expires=(now + timedelta(minutes=30)).isoformat())


class PermitRenewalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.state = root / "state"
        self.path = self.state / "permit-alpha.json"
        self.target = self.state / "permit-grants/alpha.json"
        self.brief = root / "releases/16/briefs/alpha.md"
        self.brief.parent.mkdir(parents=True)
        self.release = root / "releases/16.md"
        self.release.touch()
        text = brief(state="running", go="granted").replace(
            "## Roles", "## Roles\n\n- **Dispatcher:** `deploy`. Plans: 66.\n- **Programmatic dispatch:** on")
        self.brief.write_text(text)
        self.now = datetime(2026, 12, 30, 21, 0, tzinfo=timezone.utc)
        self.fixed = dict(session="deploy", brief_sha256=hashlib.sha256(text.encode()).hexdigest(),
                          activation="gp-12", cards={"66/C-1": {"repo": "banodoco/astrid-dev"}})
        self.original, self.renewed = repeat_permit(self.state, self.path, "alpha", self.fixed, now=self.now)
        self.grant = d.read_record(self.target)
        self.args = SimpleNamespace(lane="alpha", plan=None, execute=self.path, state_dir=self.state)
        self.enterContext(patch.object(d, "ROOT", root))
        self.enterContext(patch.object(d, "current"))  # No remote main probe in the fixture.
        self.clock = self.enterContext(patch.object(d, "datetime", wraps=datetime))
        self.clock.now.return_value = self.now

    def cli(self, *, minutes=30, path=None, session="gp-sess-lead-2", generation=2, revoke=False, error=None):
        argv = ["task_dispatch.py", "--lane", "alpha", "--state-dir", str(self.state),
                "--custody", session, str(generation)]
        argv += ["--revoke-renewal"] if revoke else ["--renew-permit", str(path or self.path),
                                                    "--renew-minutes", str(minutes)]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = d.main()
        report = json.loads(out.getvalue())
        self.assertEqual(code, 2 if error else 0, report)
        if error:
            self.assertIn(error, report["error"])
        return report

    def test_only_expiry_moves_and_a_live_reader_adopts_it(self):
        self.assertFalse(self.cli()["recovered"])
        self.assertEqual(d.read_record(self.path), self.renewed)
        d.check_permit(self.args, self.original)
        self.assertEqual(self.original, self.renewed)
        self.clock.now.return_value += timedelta(minutes=20)
        self.cli()
        self.assertEqual(d.read_record(self.path)["expires"], (self.now + timedelta(minutes=50)).isoformat())
        self.assertEqual(d.read_record(self.target), self.grant)

    def test_changed_lane_brief_is_not_rewritten_into_a_permit(self):
        self.brief.write_text(self.brief.read_text() + "\nDifferent scope.\n")
        self.cli(error="brief")
        self.assertEqual(d.read_record(self.path), self.original)
        # Even a local restamp to the new digest cannot change the approved identity.
        changed = dict(self.original, brief_sha256=hashlib.sha256(self.brief.read_bytes()).hexdigest())
        d.save(self.path, changed)
        self.cli(error="authority differs")
        with self.assertRaisesRegex(ValueError, "permission changed"):
            d.check_permit(self.args, self.original)
        self.assertEqual(d.read_record(self.path), changed)

    def test_paused_release_never_renews_a_matching_brief(self):
        self.release.write_text("**Paused:** operator stop\n")
        self.cli(error="current go")
        self.assertEqual(d.read_record(self.path), self.original)

    def test_ceiling_is_exclusive_never_clamped_or_rolled(self):
        for minutes in (60, 61, 361, 5):
            with self.subTest(minutes=minutes):
                self.cli(minutes=minutes, error="window")
                self.assertEqual(d.read_record(self.path), self.original)
        self.cli(minutes=10, error="does not extend")
        self.cli(minutes=59)
        before = self.path.read_bytes()
        for elapsed in (30, 60, 61):
            self.clock.now.return_value = self.now + timedelta(minutes=elapsed)
            self.cli(error="window")
            self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(d.read_record(self.target), self.grant)

    def test_quarantined_expiry_recovers_only_the_newest_copy_within_its_original_grant(self):
        self.clock.now.return_value += timedelta(minutes=15)
        self.path.rename(self.state / "permit-alpha.json.expired.10")
        d.save(self.state / "permit-alpha.json.expired.9", dict(self.original, cards={}))
        self.assertTrue(self.cli()["recovered"])
        self.assertEqual(d.read_record(self.path), dict(self.original, expires=(self.now + timedelta(minutes=45)).isoformat()))
        self.path.unlink()
        d.save(self.state / "permit-alpha.json.expired.11", dict(self.original, expires="2000-01-01T00:00:00Z"))
        self.cli(error="window")
        self.assertFalse(self.path.exists())

    def test_arbitrary_age_invalid_time_and_spent_window_cannot_be_restamped(self):
        for expires in ("2000-01-01T00:00:00Z", "2026-12-30T21:10:00", "bad", None):
            with self.subTest(expires=expires):
                stale = dict(self.original, expires=expires)
                d.save(self.path, stale)
                self.cli(error="window")
                self.assertEqual(d.read_record(self.path), stale)
                d.save(self.path, self.renewed)
                with self.assertRaisesRegex(ValueError, "window"):
                    d.check_permit(self.args, stale)
        d.save(self.path, self.original)
        for changes in (dict(issued_at="2000-01-01T00:00:00Z"), dict(issued_at="2026-12-30T21:01:00Z"),
                        dict(renew_until=None), dict(renew_until="2099-01-01T00:00:00Z")):
            with self.subTest(changes=changes):
                d.save(self.target, dict(self.grant, **changes))
                self.cli(error="window")
        self.assertEqual(d.read_record(self.path), self.original)

    def test_missing_inactive_spent_and_nonrenewable_grants_refuse(self):
        self.target.unlink()
        self.cli(error="permit-grants")
        for changes in (dict(status="inactive"), dict(status="spent"), dict(renewable=False), dict(renewable="yes")):
            with self.subTest(changes=changes):
                d.save(self.target, dict(self.grant, **changes))
                self.cli(error="no active renewable grant")
                with self.assertRaisesRegex(ValueError, "no active renewable grant"):
                    d.check_permit(self.args, self.original)
        self.assertEqual(d.read_record(self.path), self.original)

    def test_activation_or_existing_permission_alone_never_allows_an_expiry_change(self):
        self.target.unlink()
        fixed = dict(self.fixed, expires=self.original["expires"], activation="active renewable grant")
        stamped = dict(fixed, expires=self.renewed["expires"])
        d.save(self.path, stamped)
        with self.assertRaisesRegex(ValueError, "permission changed"):
            d.check_permit(self.args, fixed)
        self.assertEqual(fixed["expires"], self.original["expires"])
        digest = d.permit_identity_digest(d.permit_identity(fixed))
        with patch.dict(d.os.environ, {d.REFRESH_PERMIT_ENV: digest}), self.assertRaisesRegex(ValueError, "permission changed"):
            d.current_or_refresh(self.path.read_bytes(), state_dir=self.state)
        self.cli(error="permit-grants")

    def test_changed_scope_or_dispatcher_cannot_inherit_the_grant(self):
        for changes in (dict(cards={}), dict(activation="other"), dict(session="other"), dict(grant_ready=True)):
            with self.subTest(changes=changes):
                permit = dict(self.original, **changes)
                d.save(self.path, permit)
                self.cli(error="authority differs")
                self.assertEqual(d.read_record(self.path), permit)
        other = dict(self.original, renewal=dict(self.original["renewal"], lane="other"))
        d.save(self.target, dict(self.grant, permit=other))
        d.save(self.path, other)
        self.cli(error="not for this lane")

    def test_revocation_during_the_main_probe_wins_before_quarantine_restore(self):
        self.clock.now.return_value += timedelta(minutes=15)
        self.path.rename(self.state / "permit-alpha.json.expired.10")
        with patch.object(d, "current", side_effect=lambda: self.cli(revoke=True)):
            self.cli(error="no active renewable grant")
        self.assertFalse(self.path.exists())

    def test_revocation_reaches_every_copy_and_a_refresh_without_rewriting_them(self):
        other = self.state / "another-permit.json"
        d.save(other, self.original)
        self.cli()
        self.cli(path=other)
        self.assertEqual(self.cli(revoke=True)["renewal"], "revoked")
        for path in (self.path, other):
            with self.subTest(path=path):
                self.cli(path=path, minutes=40, error="no active renewable grant")
                self.args.execute = path
                with self.assertRaisesRegex(ValueError, "no active renewable grant"):
                    d.check_permit(self.args, self.original)
                with self.assertRaisesRegex(ValueError, "no active renewable grant"):
                    d.current_or_refresh(path.read_bytes(), state_dir=self.state)
                self.assertEqual(d.read_record(path), self.renewed)
        stripped = {k: v for k, v in self.renewed.items() if k != "renewal"}
        d.save(other, stripped)
        with self.assertRaisesRegex(ValueError, "current renewal grant"):
            d.check_permit(self.args, stripped)

    def test_stale_caller_or_stale_copy_cannot_use_the_successors_grant(self):
        for session, generation in (("gp-sess-orch-1", 1), ("gp-sess-lead-1", 2), ("gp-sess-lead-2", 1)):
            with self.subTest(session=session, generation=generation):
                d.save(self.path, self.original)
                self.cli(session=session, generation=generation, error="stale renewal holder")
                stale = dict(self.original, renewal=dict(lane="alpha", session=session, generation=generation))
                d.save(self.path, stale)
                self.cli(error="stale renewal holder")
                with self.assertRaisesRegex(ValueError, "stale renewal holder"):
                    d.check_permit(self.args, stale)
                self.assertEqual(d.read_record(self.path), stale)
        self.assertEqual(d.read_record(self.target), self.grant)
