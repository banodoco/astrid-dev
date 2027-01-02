"""Dispatcher policy tests. No network or provider calls."""
import contextlib
import fcntl
import hashlib
import io
import json
import os
import re
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch
import venv

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import authority_fixture
import test_ember_runner as fixtures

DETACHED_PASS = "ASTRID_TEST_DETACHED_PASS"  # Names the config of the pass `detached_pass` runs.
# The board post a claim publishes: what a pass's `progress` and its receipts name.
authority_fixture_real_validate = d.validate_grant  # Captured before a fixture replaces it.
FINGERPRINT = "f" * 64  # The digest of the assignment a pass was admitted on.
RESERVATION = f"https://github.com/{d.runner.RECORDS_PROOF_REPO}/issues/2691#issuecomment-7750000001"


class TaskDispatchTests(unittest.TestCase):
    def setUp(self):
        self.live = authority_fixture.install(self, None)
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
                           candidates=[("125", "RS1.18", "EMBER")], holds=[], skipped=[])

        # A managed permit resolves its routes from the routing file. Point that source at a path
        # that is not there so the suite never reads the developer's real ~/.omp/agent table; the
        # managed-routing tests below opt in to a routing file of their own.
        routing = patch.dict(d.os.environ, {"OTTO_MODEL_ROUTING": str(home / "absent-model-routing.yaml")})
        routing.start()
        self.addCleanup(routing.stop)

    def stub(self, obj, name, value=None, **kwargs):
        p = patch.object(obj, name, return_value=value, **kwargs)
        self.addCleanup(p.stop)
        return p.start()

    def test_preview_prepared_is_read_only(self):
        self.args.execute = None
        self.stub(d, "current")
        self.stub(d, "scope", (Path("brief"), "", {"state": "prepared", "lane": "test", "go": "Pending"}))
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

    def test_capacity_no_cap_admits_every_candidate(self):
        lines = ["HELD [125] A by a-e1 chat: ember:1 base: x state: stale act-on: 3",
                 "ADMIT START [125] C1", "ADMIT START [125] C2", "ADMIT EMBER [125] RS1.18"]
        self.assertEqual(d.admissions(lines, None, None, None),
                         [("125", "C1", "START"), ("125", "C2", "START"), ("125", "RS1.18", "EMBER")])
        # A numeric per-tick limit or cap still bounds an otherwise uncapped lane.
        self.assertEqual(len(d.admissions(lines, None, None, 1)), 1)
        self.assertEqual(d.admissions(lines, None, 1, None), [])

    def test_limit_is_unbounded_and_defaults_to_every_eligible_card(self):
        import argparse
        self.assertEqual(d._positive_int("99"), 99)
        with self.assertRaises(argparse.ArgumentTypeError):
            d._positive_int("0")
        self.stub(d, "current")
        self.report["candidates"] = [("125", "RS1.18", "EMBER"), ("125", "R1.1", "START")]
        self.stub(d, "queue", self.report)
        jobs = iter((replace(self.job, holder="h-one", paths=("docs/one",)),
                     replace(self.job, holder="h-two", paths=("docs/two",),
                             spec=replace(self.spec, card="R1.1"))))
        self.stub(d, "claim", "progress-url")
        self.stub(d, "run_one")
        self.args.limit = None
        with patch.object(d, "prepare", side_effect=lambda *a: next(jobs)):
            report = d.tick(self.args)
        self.assertEqual(len(report["results"]), 2)

    def test_review_stops_author_until_verdict(self):
        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane="test", go="granted")))
        self.stub(d, "lane_dispatcher", dict(plans={121, 125}, session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", ([121, 125], 2, 2, ""))
        self.stub(d.dev, "_dev_split_active_plans", ([121, 125], []))
        self.stub(d, "load_workspace")
        self.stub(d, "landing_card", False)
        self.stub(d, "pushes_nothing_card", False)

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

    def test_landing_cards_stay_with_the_orchestrator(self):
        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane="test", go="granted")))
        self.stub(d, "lane_dispatcher", dict(plans={66, 90}, session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", ([66, 90], 2, 2, ""))
        self.stub(d.dev, "_dev_split_active_plans", ([66, 90], []))
        self.stub(d, "load_workspace")
        self.args.plan = None

        landings = {(66, "LAND-1"), (66, "90-LAND"), (66, "38-LAND"), (66, "LAND-09P")}
        self.stub(d, "landing_card", side_effect=lambda ws, number, card: (number, card) in landings)
        self.stub(d, "pushes_nothing_card", False)

        def ready(ws, args):
            for card in ("LAND-1", "90-LAND", "38-LAND", "LAND-09P"):
                self.assertFalse(args.dispatch_filter(66, card, "X"), card)
            for card in ("LAND-0b", "LAND-0", "WS-3d", "R1.1"):
                self.assertTrue(args.dispatch_filter(66, card, "X"), card)
            return ["ADMIT START [66] LAND-1"] if args.dispatch_filter(66, "LAND-1", "X") else []

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        report = d.queue(self.args)
        self.assertEqual(report["candidates"], [])
        self.assertIn("LANDING [66] LAND-1 stays with the orchestrator; the dispatcher never starts a landing card",
                      report["attention"])
        self.assertEqual(sum(a.startswith("LANDING [66] LAND-1 ") for a in report["attention"]), 1)

    def test_landing_card_reads_the_row_title_not_the_id(self):
        head = "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n| --- | --- | --- | --- | --- | --- |\n"
        table = head + "".join(f"| {c} | X | none | s | p | [ ] open |\n" for c in (
            "LAND-09P Partially land Plan 09's rows", "LAND-0b Fix Plan 116's own failing test before LAND",
            "LAND Land Plan 116", "90-LAND Land Plan 90's accepted rows", "WS-3T Testers run the apply beta"))
        self.assertTrue(d.landing_title(table, "LAND-09P"))
        self.assertFalse(d.landing_title(table, "LAND-0b"))
        self.assertTrue(d.landing_title(table, "LAND"))
        self.assertTrue(d.landing_title(table, "90-LAND"))
        self.assertFalse(d.landing_title(table, "WS-3T"))
        self.assertFalse(d.landing_title(table, "MISSING"))

    def test_read_only_pushes_nothing_cards_stay_with_the_orchestrator(self):
        head = "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n| --- | --- | --- | --- | --- | --- |\n"
        table = (
            head
            + "| AG-B15d Diagnose 25 failing ids. 0.25 | N | R18-0 | read-only (nothing is pushed) | diagnosis | [ ] open |\n"
            + "| AG-B15 Fix composition test. 1 | N | AG-B15d | astrid-agent tests/foo.py | pytest | [ ] open |\n"
        )
        self.assertTrue(d.pushes_nothing_row(table, "AG-B15d"))
        self.assertFalse(d.pushes_nothing_row(table, "AG-B15"))
        self.assertFalse(d.pushes_nothing_row(table, "MISSING"))

        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane="test", go="granted")))
        self.stub(d, "lane_dispatcher", dict(plans={91}, session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", ([91], 2, 2, ""))
        self.stub(d.dev, "_dev_split_active_plans", ([91], []))
        self.stub(d, "load_workspace")
        self.stub(d, "landing_card", False)
        self.stub(d, "pushes_nothing_card", side_effect=lambda ws, number, card: (int(number), card) == (91, "AG-B15d"))
        self.args.plan = None
        permit = dict(self.permit, grant_ready=True,
                      grant_defaults={"claims_left": "focused tests only", "paths": {"astrid-agent": ["tests/"]},
                                      "whole_repo": True},
                      cards={})

        def ready(ws, args):
            self.assertFalse(args.dispatch_filter(91, "AG-B15d", "N"))
            self.assertTrue(args.dispatch_filter(91, "AG-B15", "N"))
            return []

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        report = d.queue(self.args, permit)
        self.assertEqual(report["candidates"], [])
        self.assertIn("READ-ONLY [91] AG-B15d pushes nothing; stays with the orchestrator",
                      report["attention"])

        attention = []
        unstarted = "HELD [91] AG-B15d by agent-green-91-AG-B15d-1 chat: none base: none state: unstarted act-on: 99"
        self.assertEqual(d.reserved_starts(permit, [unstarted], None, True, 91, attention), [])
        self.assertIn("READ-ONLY [91] AG-B15d pushes nothing; stays with the orchestrator", attention)

    def test_proof_scope_blocks_authors_without_authorizing_receipt_closure(self):
        head = "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n| --- | --- | --- | --- | --- | --- |\n"
        permit = dict(self.permit, grant_ready=True, cards={},
                      grant_defaults={"claims_left": "tests only", "paths": {"astrid-agent": ["tests/"]},
                                      "whole_repo": True})
        for scope in ("Proof only, orchestrator. Use scripts/save-loop/start-isolated-linux.sh",
                      "proof only, no code; failures go to Plan 38's manager", "Proof-only.", "proof only"):
            with self.subTest(scope=scope):
                table = head + f"| 87-03 Smoke | N | none | {scope} | command | [ ] open |\n"
                row, = d.dev._dev_rows(table)
                self.assertTrue(d.pushes_nothing_row(table, "87-03"))
                self.assertFalse(d.dev._dev_pushes_nothing(row))
                with self.assertRaisesRegex(ValueError, "READ-ONLY"):
                    d.ready_grant(permit, "87", "87-03", SimpleNamespace(rows=[row]), start=True)
        for scope in ("", "astrid-agent", "Proof-only fixture repair", "tests/ (proof only, then fix)"):
            with self.subTest(scope=scope):
                table = head + f"| T1 Fix proof only fixture | X | none | {scope} | proof only | [ ] open |\n"
                self.assertFalse(d.pushes_nothing_row(table, "T1"))

    def test_proof_scope_needs_no_author_grant_even_under_an_existing_reservation(self):
        table = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                 "| --- | --- | --- | --- | --- | --- |\n"
                 "| 87-06 Render | N | none | proof only, orchestrator. A quiet Linux machine | proof | [ ] open |\n")
        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane="test", go="granted")))
        self.stub(d, "lane_dispatcher", dict(plans={87}, session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", ([87], 2, 2, ""))
        self.stub(d.dev, "_dev_split_active_plans", ([87], []))
        self.stub(d, "load_workspace")
        self.stub(d, "plan_tasks", table)
        self.args.plan = None

        def ready(ws, args):
            self.assertFalse(args.dispatch_filter(87, "87-06", "N"))
            return []

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        report = d.queue(self.args, dict(self.permit, cards={}))
        self.assertEqual(report["candidates"], [])
        self.assertTrue(any(note.startswith("READ-ONLY [87] 87-06") for note in report["attention"]))
        self.assertFalse(any("EMPTY PERMIT" in note for note in report["attention"]))
        holder = "agent-green-87-87-06-1"
        held = f"HELD [87] 87-06 by {holder} chat: none base: none state: unstarted act-on: 99"
        for permit in (dict(self.permit, cards={"87/87-06": {"holder": holder}}),
                       dict(self.permit, cards={}, grant_ready=True)):
            attention = []
            self.assertEqual(d.reserved_starts(permit, [held], None, True, 87, attention), [])
            self.assertTrue(any(note.startswith("READ-ONLY [87] 87-06") for note in attention))

    def test_explicit_grant_cannot_start_a_card_now_marked_proof_only(self):
        lookup = self.prepared("X")
        self.stub(d, "card_specs", [replace(self.spec, scope="proof only, orchestrator.")])
        with self.assertRaisesRegex(ValueError, "READ-ONLY"):
            d.prepare("125/RS1.18", "START", self.permit, self.args)
        lookup.assert_not_called()

    def test_card_timeout_is_bounded_and_optional(self):
        self.assertIsNone(d.card_timeout({}))
        self.assertEqual(d.card_timeout({"timeout_minutes": 120}), 7200)
        self.assertEqual(d.card_timeout({"timeout_minutes": 10}), 600)
        self.assertEqual(d.card_timeout({"timeout_minutes": 240}), 14400)
        for bad in (9, 241, 0, -5, 60.0, "120", True):
            with self.assertRaises(ValueError):
                d.card_timeout({"timeout_minutes": bad})

    def test_lane_dispatcher_reads_plans_after_a_parenthetical_note(self):
        text = ("# Lane\n\n## Roles\n\n- **Dispatcher:** `deploy`. Plans: 31, 124 (QJ-1 only; Lead, 13 Dec 2026)"
                " and 127 (DP-7 only; 14 Dec 2026). It follows the role.\n")
        self.assertEqual(d.lane_dispatcher(text), {"session": "deploy", "plans": {31, 124, 127}})

    def test_lane_dispatcher_accepts_both_role_labels(self):
        # New briefs say Dispatcher; briefs written before the rename say Deployer.
        for label in ("Dispatcher", "Deployer"):
            text = f"# Lane\n\n## Roles\n\n- **{label}:** `deploy`. Plans: 121, 125.\n"
            self.assertEqual(d.lane_dispatcher(text), {"session": "deploy", "plans": {121, 125}})
        self.assertIs(d.lane_deployer, d.lane_dispatcher)

    def test_a_wrong_dispatcher_or_a_refusing_live_check_prevents_claim(self):
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        claim = self.stub(d, "claim")
        self.args.execute.write_text(json.dumps(self.permit | dict(session="other")))
        with self.assertRaises(ValueError):
            d.tick(self.args)
        self.args.execute.write_text(json.dumps(self.permit))
        for code, text in (("changed", "the lane's rights changed since this pass was admitted"),
                           ("stop", "a RULING stops this lane"), ("identity", "this host is not the assigned principal"),
                           ("paused", "Release 19 is paused")):
            self.live.failure = d.AuthorityRefused(code, text)
            with self.assertRaisesRegex(d.AuthorityRefused, text):
                d.tick(self.args)
        claim.assert_not_called()

    def test_a_stop_posted_between_queue_and_claim_claims_nothing(self):
        self.stub(d, "current")
        claim = self.stub(d, "claim")
        run = self.stub(d, "run_one")

        def queue(*a, **k):
            self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
            return dict(self.report)

        self.stub(d, "queue", side_effect=queue)
        with self.assertRaisesRegex(d.AuthorityRefused, "stops this lane"):
            d.tick(self.args)
        claim.assert_not_called()
        run.assert_not_called()

    def empty_report(self, **extra):
        report = dict(lane=self.spec.lane, mode="programmatic", session="deploy",
                      brief_sha256="hash", candidates=[], holds=[], attention=[], lines=[])
        report.update(extra)
        return report

    def use_mode(self, mode):
        path = getattr(self.args, "execute", None) or getattr(self.args, "preflight", None)
        self.args.execute = path if mode == "execute" else None
        self.args.preflight = None if mode == "execute" else path
        return path

    def test_empty_queue_invalid_assignment_refuses_execute_and_preflight(self):
        self.stub(d, "current")
        self.stub(d, "queue", side_effect=lambda *a, **k: self.empty_report())
        claim = self.stub(d, "claim")
        prepare = self.stub(d, "prepare")
        run = self.stub(d, "run_one")
        for mode in ("execute", "preflight"):
            path = self.use_mode(mode)
            path.write_text(json.dumps(self.permit | dict(session="other")))
            with self.subTest(mode=mode, change="session"), self.assertRaises(ValueError):
                d.tick(self.args)
            path.write_text(json.dumps(self.permit))
            self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
            with self.subTest(mode=mode, change="stop"), self.assertRaises(d.AuthorityRefused):
                d.tick(self.args)
            self.live.failure = None
        claim.assert_not_called()
        prepare.assert_not_called()
        run.assert_not_called()

    def test_empty_queue_valid_permit_reports_checked_and_starts_nothing(self):
        self.stub(d, "current")
        self.stub(d, "queue", side_effect=lambda *a, **k: self.empty_report())
        claim = self.stub(d, "claim")
        prepare = self.stub(d, "prepare")
        run = self.stub(d, "run_one")
        for mode in ("execute", "preflight"):
            with self.subTest(mode=mode):
                path = self.use_mode(mode)
                path.write_text(json.dumps(self.permit))
                report = d.tick(self.args)
                self.assertEqual(report["permit"], "checked")
                self.assertEqual(report["preview"]["permit"], "checked")
                self.assertEqual(report["preview"]["workers_started"], 0)
                self.assertEqual(report["preview"]["handoffs"], [])
                self.assertEqual(report["candidates"], [])
                self.assertEqual(report["holds"], [])
        claim.assert_not_called()
        prepare.assert_not_called()
        run.assert_not_called()

    def test_empty_queue_paused_and_release_holds_unchanged(self):
        self.stub(d, "current")
        held = []
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(held[0], holds=list(held[0]["holds"])))
        claim = self.stub(d, "claim")
        run = self.stub(d, "run_one")
        holds = ("Release 18 paused. Check releases/18.md before resuming.", "lane has no current go")
        for hold in holds:
            report = self.empty_report(holds=[hold])
            del report["session"]  # queue returns a hold before any session exists
            held.append(report)
            for mode in ("execute", "preflight"):
                with self.subTest(hold=hold, mode=mode):
                    path = self.use_mode(mode)
                    path.write_text(json.dumps(self.permit))
                    result = d.tick(self.args)
                    self.assertEqual(result["holds"], [hold])
                    self.assertEqual(result["candidates"], [])
                    self.assertNotIn("session", result)
            held.pop()
        claim.assert_not_called()
        run.assert_not_called()

    def empty_lane(self, plans, ready_lines):
        """A running programmatic lane `sm` whose reader returns `ready_lines` for its one plan."""
        self.args.plan, self.args.lane = None, "sm"
        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane="sm", go="granted")))
        self.stub(d, "lane_dispatcher", dict(plans=set(plans), session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", (plans, None, None, ""))
        self.stub(d.dev, "_dev_split_active_plans", (plans, []))
        self.stub(d, "load_workspace")
        self.stub(d, "landing_card", False)
        self.stub(d, "pushes_nothing_card", False)

        def read(ws, args):
            item = ready_lines.pop(0)
            return item(ws, args) if callable(item) else list(item)

        return self.stub(d.dev, "_dev_task_ready_lines", side_effect=read)

    def test_empty_permit_with_ready_cards_warns_loudly_and_the_pass_still_succeeds(self):
        """Steerable Motion, 16 Dec: an empty permit while `task ready` listed READY cards (R70)."""
        seen = []

        def ready(ws, args):
            seen[:] = [args.dispatch_filter(142, card, "N") for card in ("PK-1", "PK-10", "PK-8")]
            return ["ADMIT RESUME [142] EX-1 to steerable-motion-141-EX-1-e1 reply: 5"]

        lines = self.empty_lane([142], [ready, [], []])
        permit = dict(self.permit, cards={})
        warning = ("EMPTY PERMIT: 3 READY cards not granted (R70): 142/PK-1, 142/PK-10, 142/PK-8"
                    "; execute proceeds, then grant these cards (R70)")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.queue(self.args, permit)
        self.assertEqual(seen, [False, False, False])
        self.assertEqual((report["candidates"], report["holds"]), ([], []))
        self.assertIn(warning, report["attention"])
        self.assertIn(warning + "; write a grant for every READY card\n", err.getvalue())
        # A permit that grants by `grant_ready`, or that grants cards, is not an empty permit.
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            for other in (dict(permit, grant_ready=True, grant_defaults=dict(
                              claims_left="none", paths={"astrid-dev": ["plans/142-steerable-motion/"]})),
                          dict(permit, cards={"142/PK-1": dict(paths=["docs/a"], claims_left="none")})):
                report = d.queue(self.args, other)
                self.assertNotIn("EMPTY PERMIT", report["attention"])
            self.assertEqual(err.getvalue(), "")
        # The warning is attention, not a hold: the pass exits 0 and its record keeps the warning.
        self.stub(d, "current")
        self.stub(d, "queue", side_effect=lambda *a, **k: self.empty_report(
            attention=[warning + "; write a grant for every READY card"], lines=[]))
        self.args.execute.write_text(json.dumps(permit))
        argv = ["task_dispatch.py", "--lane", "sm", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        saved = json.loads((self.args.state_dir / "passes" / "lane-sm.json").read_text())
        self.assertEqual((code, saved["exit"], out.getvalue().count("EMPTY PERMIT")), (0, 0, 1))

    def test_a_spent_delivery_is_not_ready_for_an_empty_permit_or_grant_ready(self):
        """Timeline Format 12/E1 and Steerable Motion EX-1/EX-2, 16 Dec: a READY card whose worker
        already ran (receipt RECONCILE, task head pushed, review pending) was listed as READY but
        not granted, and the lane held execute every pass."""
        seen = []

        def ready(ws, args):
            seen[:] = [args.dispatch_filter(142, card, "N") for card in ("EX-1", "EX-2", "PK-1")]
            return []

        self.empty_lane([142], [ready, ready, ready, ready])

        def attempt(holder, card):
            return replace(self.job, holder=holder, spec=replace(self.spec, plan="142", card=card, lane="sm"))

        state = self.args.state_dir
        d.record(state, attempt("steerable-motion-142-EX-1-e1", "EX-1"), "RECONCILE", head_sha="b" * 40)
        d.record(state, attempt("steerable-motion-142-EX-2-e1", "EX-2"), "BLOCKED")
        spent = ["SPENT [142] EX-1: spent delivery awaiting review/reconcile: not new work "
                 "(steerable-motion-142-EX-1-e1 RECONCILE)",
                 "SPENT [142] EX-2: spent delivery awaiting review/reconcile: not new work "
                 "(steerable-motion-142-EX-2-e1 BLOCKED)"]
        permit = dict(self.permit, cards={})
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.queue(self.args, permit)
        # Only the clean card is warned of, as advisory; each spent delivery is named as not new work.
        self.assertEqual(seen, [False, False, False])
        warning = ("EMPTY PERMIT: 1 READY cards not granted (R70): 142/PK-1"
                   "; execute proceeds, then grant these cards (R70)")
        self.assertEqual(report["attention"], [*spent, warning])
        self.assertEqual((report["candidates"], report["holds"]), ([], []))
        self.assertEqual(err.getvalue(), warning + "; write a grant for every READY card\n")
        # A later attempt that only claimed the card and expired unstarted is its latest receipt: new work.
        d.record(state, attempt("steerable-motion-142-EX-2-e2", "EX-2"), "CLAIMED")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.queue(self.args, permit)
        self.assertEqual(report["attention"], [spent[0], (
            "EMPTY PERMIT: 2 READY cards not granted (R70): 142/EX-2, 142/PK-1"
            "; execute proceeds, then grant these cards (R70)")])
        self.assertIn("write a grant for every READY card\n", err.getvalue())
        # `grant_ready` never grants a spent delivery, so none is rerun; the clean cards are granted.
        permit = self.grant_ready()
        d.record(self.args.state_dir, self.job, "RECONCILE")
        note = ("SPENT [125] RS1.18: spent delivery awaiting review/reconcile: not new work "
                "(dependable-125-RS1.18-e1 RECONCILE)")
        report = d.queue(self.args, permit)
        self.assertEqual((report["candidates"], report["attention"]),
                         ([("125", "RS1.19", "EMBER"), ("125", "RS1.22", "EMBER")], [note]))
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["auto_granted"], {"125/RS1.19": self.DERIVED["125/RS1.19"],
                                                 "125/RS1.22": self.DERIVED["125/RS1.18"]})
        self.assertEqual(sorted(p["card"] for p in report["prepared"]), ["RS1.19", "RS1.22"])
        self.assertEqual(report["skipped"], [])
        # An explicit grant, a retry's, still takes the card and is not called a spent delivery.
        retry = dict(self.DERIVED["125/RS1.18"], retry_after="dependable-125-RS1.18-e1")
        report = d.queue(self.args, dict(permit, cards={"125/RS1.18": retry}))
        self.assertEqual((report["candidates"], report["attention"]),
                         ([("125", "RS1.18", "EMBER"), ("125", "RS1.19", "EMBER"), ("125", "RS1.22", "EMBER")], []))
        # A receipt that only claimed a card is no spent delivery: that card is still granted.
        d.record(self.args.state_dir, replace(self.job, holder="dependable-125-RS1.19-e1",
                                              spec=replace(self.spec, card="RS1.19")), "CLAIMED")
        report = d.queue(self.args, permit)
        self.assertEqual((report["candidates"], report["attention"]),
                         ([("125", "RS1.19", "EMBER"), ("125", "RS1.22", "EMBER")], [note]))

    def test_a_short_retry_ruling_drives_the_real_queue_and_dispatch_to_exactly_one_successor(self):
        """The documented `{"retry_after": holder}` rides on the card's READY grant, so the card must clear the spent
        delivery fence on that explicit intent alone, and on nothing looser."""
        holder = "dependable-125-RS1.18-e1"
        self.retry_setup()
        permit = self.grant_ready()
        self.stub(d.dev, "_dev_holder_chain", [(holder, 1)])  # the board released the predecessor
        d.record(self.args.state_dir, self.job, "BLOCKED", head_sha="b" * 40)  # the released, spent predecessor
        note = f"SPENT [125] RS1.18: spent delivery awaiting review/reconcile: not new work ({holder} BLOCKED)"

        def queued(**overlays):
            report = d.queue(self.args, dict(permit, overlays=overlays))
            return [card for _, card, _ in report["candidates"]], report["attention"]

        # no ruling, an overlay of another holder, or one that is not a retry: the delivery stays spent
        for overlays in ({}, {"125/RS1.18": {"retry_after": "dependable-125-RS1.18-e9"}},
                         {"125/RS1.18": {"timeout_minutes": 30}}, {"125/RS1.19": {"retry_after": holder}}):
            with self.subTest(overlays=overlays):
                cards, attention = queued(**overlays)
                self.assertNotIn("RS1.18", cards)
                self.assertIn(note, attention)
        # the short retry that names the very holder that spent it
        cards, attention = queued(**{"125/RS1.18": {"retry_after": holder}})
        self.assertIn("RS1.18", cards)
        self.assertNotIn(note, attention)

        # dispatch: exactly one successor, started under the next holder number
        permit = dict(permit, overlays={"125/RS1.18": {"retry_after": holder}}, approvals={"125/RS1.18": "9300"},
                      oneoffs={"125/RS1.18": {"retry_after": holder}})
        job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        self.assertEqual((job.holder, job.approval, job.one_off), ("dependable-125-RS1.18-e2", "9300", {"retry_after": holder}))
        # an active predecessor refuses, and a withdrawn ruling leaves a plain READY grant that no retry can use
        d.record(self.args.state_dir, replace(self.job, holder="dependable-125-RS1.18-e2"), "RUNNING")
        with self.assertRaisesRegex(ValueError, "archive it before a retry"):
            d.prepare("125/RS1.18", "EMBER", permit, self.args)
        (self.args.state_dir / "dependable-125-RS1.18-e2.json").unlink()
        withdrawn = dict(permit, overlays={}, approvals={}, oneoffs={})
        self.assertNotIn("RS1.18", [c for _, c, _ in d.queue(self.args, withdrawn)["candidates"]])

    def test_a_retry_started_by_a_tick_is_continued_by_the_next_tick_after_its_ruling_is_gone(self):
        holder = "dependable-125-RS1.18-e1"
        self.retry_setup()
        base = self.grant_ready()
        self.stub(d.dev, "_dev_holder_chain", [(holder, 1)])
        d.record(self.args.state_dir, self.job, "BLOCKED", head_sha="b" * 40)
        self.args.plan = None
        ruling = dict(base, overlays={"125/RS1.18": {"retry_after": holder}}, approvals={"125/RS1.18": "9300"},
                      oneoffs={"125/RS1.18": {"retry_after": holder}})
        # tick 1: the real queue admits the short retry and the real dispatch claims exactly one successor
        claim = self.stub(d, "claim", "progress-url")
        run = self.stub(d, "run_one", side_effect=lambda job, *a, **k: dict(status="PROOF_PENDING", holder=job.holder))
        self.args.execute.write_text(json.dumps(ruling))
        self.args.limit = 1
        with contextlib.redirect_stderr(io.StringIO()):
            report = d.tick(self.args)
        claim.assert_called_once()
        started, = claim.call_args.args[0]
        self.assertEqual((started.holder, started.approval, started.one_off, report["skipped"]),
                         ("dependable-125-RS1.18-e2", "9300", {"retry_after": holder}, []))
        # that attempt reached PROOF_PENDING; its ruling is spent and gone from the board
        d.record(self.args.state_dir, started, "PROOF_PENDING", worker_base=started.expected_base, worker_sha="b" * 40,
                 base_sha=started.expected_base, head_sha="b" * 40, branch="task/125/RS1.18",
                 selectors="test_check_docs.py", workflow=".github/workflows/focused-proof.yml", run_attempt=1,
                 run_id=7, run_url=f"https://github.com/{started.spec.repo}/actions/runs/7",
                 proof_deadline="2099-01-01T00:00:00+00:00", authority=started.authority)
        poll = self.stub(d, "proof_step", dict(status="READY-PROOF", proof_state="success"))
        claim.reset_mock()
        self.args.execute.write_text(json.dumps(base))  # tick 2: no ruling, nothing overlaid
        with contextlib.redirect_stderr(io.StringIO()):
            report = d.tick(self.args)
        # only the recorded attempt continues, under exactly the grant it started with; nothing new starts
        poll.assert_called_once()
        self.assertEqual(poll.call_args.args[0].authority, started.authority)
        claim.assert_not_called()
        self.assertEqual(report["proofs"], [dict(status="READY-PROOF", proof_state="success")])
        # a receipt of another holder does not borrow it: its recorded grant names someone else's retry
        other = d.holder_receipt(self.args.state_dir, started)
        d.save(self.args.state_dir / (started.holder + ".json"), dict(other, one_off={"retry_after": "dependable-125-RS1.18-e9"}))
        poll.reset_mock()
        with contextlib.redirect_stderr(io.StringIO()):
            report = d.tick(self.args)
        poll.assert_not_called()
        self.assertTrue(any("original authority, card or proof scope changed" in hold for hold in report["holds"]), report["holds"])

    def test_empty_queue_changed_assignment_refuses(self):
        self.stub(d, "current")

        def changed_queue(*a, **k):
            self.live.failure = d.AuthorityRefused("changed", "the lane's rights changed since this pass was admitted")
            return self.empty_report()

        self.stub(d, "queue", side_effect=changed_queue)
        claim = self.stub(d, "claim")
        run = self.stub(d, "run_one")
        for mode in ("execute", "preflight"):
            with self.subTest(mode=mode):
                self.use_mode(mode)
                self.live.failure = None
                with self.assertRaisesRegex(ValueError, "rights changed"):
                    d.tick(self.args)
        claim.assert_not_called()
        run.assert_not_called()

    def test_an_unchanged_assignment_mid_pass_is_checked_and_never_expires(self):
        self.stub(d, "current")
        self.stub(d, "queue", side_effect=lambda *a, **k: self.empty_report())
        report = d.tick(self.args)
        self.assertEqual(report.get("permit"), "checked")
        self.assertGreater(len(self.live.checks), 0)

    def test_current_or_refresh_refuses_a_rerun_whose_assignment_changed(self):
        """The rerun carries the assignment's digest: the one the first process saw is honoured and any
        other refuses, so rights cannot change across a controller fast-forward."""
        self.stub(d, "current")
        with patch.dict(d.os.environ, {d.REFRESH_AUTHORITY_ENV: FINGERPRINT}):
            d.current_or_refresh(FINGERPRINT)
            with self.assertRaisesRegex(ValueError, "assignment changed while the controller refreshed"):
                d.current_or_refresh("0" * 64)

    def test_preview_stays_unchecked(self):
        self.args.execute = None
        self.args.preflight = None
        self.stub(d, "current")
        self.stub(d, "scope", (Path("brief"), "", dict(state="prepared", lane="test", go="Pending")))
        report = d.tick(self.args)
        self.assertEqual(report["preview"]["permit"], "not checked")
        self.assertEqual(report["preview"]["workers_started"], 0)

    def test_preview_refuses_a_checkout_that_is_not_current_main(self):
        """TOOL-FAULT #5476/8019093819: a `--lane` preview read plan records from a diverted
        checkout and admitted rows that had already landed, so it must refuse a tree that is not
        current main instead of reporting a successful-looking pass."""
        self.stub(d, "current", side_effect=ValueError(
            "run in a clean astrid-dev checkout at the current main SHA"))
        queue = self.stub(d, "queue", self.report)
        argv = ["task_dispatch.py", "--lane", "sm", "--state-dir", str(self.args.state_dir)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        self.assertEqual(code, 2)
        self.assertIn("run in a clean astrid-dev checkout at the current main SHA", out.getvalue())
        queue.assert_not_called()

    def test_active_shared_lock_prevents_second_pass(self):
        self.args.state_dir.mkdir()
        with (self.args.state_dir/"admission.lock").open("a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                d.tick(self.args)
            argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute),
                    "--state-dir", str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
            out = io.StringIO()
            with patch("sys.argv", argv), patch.object(d, "lock_holder", return_value=1234), \
                    contextlib.redirect_stdout(out):
                self.assertEqual(d.main(), 0)
            self.assertEqual(json.loads(out.getvalue()), dict(deferred="admission busy, retry next pass",
                                                             lock_holder_pid=1234))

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
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task="125/RS1.18", reason="prior receipt exists, reconcile before retry")])
        self.assertEqual(report["holds"], [])
        self.assertTrue(d.overlaps(("docs",), self.job.paths))
        self.assertFalse(d.overlaps(("docs/ab",), self.job.paths))
        claim.assert_called_once()
        run.assert_not_called()

    def test_file_reservations_preserve_real_collisions_and_explain_broad_grants(self):
        root = "astrid/packs/h3_av/shared/"
        verify = (root + "verify.py", "tests/packs/h3_av/test_hp_6.py")
        compile_paths = (root + "compile.py", root + "generation.py")
        job = replace(self.job, paths=verify)
        row = dict(repo=job.spec.repo, holder="steerable-motion-107-R1.13-1",
                   status="RUNNING", paths=compile_paths)
        self.assertIsNone(d.reservation_conflict(job, [row]))
        for requested, reserved, pair in (
                (verify, ("astrid/packs/h3_av/", "tests/"), (verify[0], "astrid/packs/h3_av/")),
                (("tests/",), verify, ("tests/", verify[1])),
                ((root + "windows.py", root + "compile.py"), compile_paths, (compile_paths[0], compile_paths[0])),
                ((), verify, (None, verify[0])), (verify, (), (verify[0], None)), ((), (), (None, None))):
            with self.subTest(requested=requested, reserved=reserved):
                conflict = d.reservation_conflict(replace(job, paths=requested), [dict(row, paths=reserved)])
                self.assertEqual((conflict["requested"], conflict["reserved"]), pair)
                self.assertTrue(d.overlaps(requested, reserved))
        self.assertIsNone(d.reservation_conflict(job, [dict(row, repo="other/repo", paths=[])]))

    def test_plan_files_refine_only_a_matching_directory_forecast(self):
        ctx = SimpleNamespace(path=self.args.base_dir)
        source = ctx.path / "file-reservations.json"
        def reserve(files):
            source.write_text(json.dumps(dict(repo=self.spec.repo, paths=["docs/"],
                                             cards={self.spec.card: files})))
        reserve(["docs/a.md"])
        self.assertEqual(d.plan_reservations(ctx, self.spec, ("docs/",)), ("docs/a.md",))
        for paths in ((), ("docs",), ("docs/b.md",), ("docs/", "src/")):
            self.assertEqual(d.plan_reservations(ctx, self.spec, paths), ())
        for spec in (replace(self.spec, repo="other/repo"), replace(self.spec, card="R1.8")):
            self.assertEqual(d.plan_reservations(ctx, spec, ("docs/",)), ())
        for files in ([], ["docs/"], ["docs/*"], ["docs/../other"], ["docstrings/a"], ["/docs/a"]):
            reserve(files)
            with self.subTest(files=files), self.assertRaises(ValueError):
                d.plan_reservations(ctx, self.spec, ("docs/",))

    def test_plan_file_forecast_survives_dispatch_without_changing_proof_authority(self):
        self.prepared("X")
        d.context.return_value.path = self.args.base_dir
        grant = self.permit["cards"]["125/RS1.18"]
        grant["paths"] = ["docs/"]
        self.args.execute.write_text(json.dumps(self.permit))
        source = self.args.base_dir / "file-reservations.json"
        source.write_text(json.dumps(dict(repo=self.spec.repo, paths=grant["paths"],
                                          cards={self.spec.card: ["docs/a.md"]})))
        self.args.native_astra = "gpt-6.3-astra"
        self.permit["astra_transport"] = "native"
        job = d.prepare("125/RS1.18", "START", self.permit, self.args)
        self.assertEqual(job.authority, d.proof_authority(self.permit, job.spec))
        self.assertEqual(d.prepared(job)["reservation_paths"], ["docs/a.md"])
        d.record(self.args.state_dir, job, "CLAIMED")
        d.record(self.args.state_dir, job, "RUNNING")
        receipt, = d.receipts(self.args.state_dir)
        self.assertEqual(receipt["paths"], ["docs/"])
        self.assertEqual(receipt["reservation_paths"], ["docs/a.md"])
        source.unlink()
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        other = replace(self.job, holder="other", paths=("docs/b.md",))
        self.stub(d, "prepare", other)
        self.args.preflight, self.args.execute = self.args.execute, None
        self.assertEqual(len(d.tick(self.args)["prepared"]), 1)
        self.stub(d, "prepare", replace(other, paths=("docs/a.md",)))
        report = d.tick(self.args)
        self.assertEqual(report["reservation_conflicts"]["125/RS1.18"]["reserved"], "docs/a.md")

    def skipping_pass(self, refusal):
        """A three-card pass whose middle card's prepare raises `refusal`; the other two prepare."""
        self.stub(d, "current")
        candidates = [("125", "R1.1", "START"), ("125", "RS1.18", "EMBER"), ("125", "R1.2", "START")]
        lines = [f"ADMIT {route} [125] {card}" for _, card, route in candidates]

        def queue(args, permit=None, *, snapshot=None):
            snapshot.limits = (args.plan, 4, 4, [], [])
            snapshot.select = lambda excluded: [line for line in lines if line.split()[-1] not in
                                                {key.split("/")[1] for key in excluded}]
            return dict(self.report, candidates=list(candidates), holds=[], skipped=[])

        jobs = {"125/R1.1": replace(self.job, spec=replace(self.spec, card="R1.1"), holder="skip-125-R1.1", paths=("docs/one",)),
                "125/R1.2": replace(self.job, spec=replace(self.spec, card="R1.2"), holder="skip-125-R1.2", paths=("docs/two",))}
        self.stub(d, "queue", side_effect=queue)

        def prepare(key, *a):
            if key == "125/RS1.18":
                raise refusal
            return jobs[key]
        self.stub(d, "prepare", side_effect=prepare)
        self.claim = self.stub(d, "claim", "progress-url")
        self.run = self.stub(d, "run_one", side_effect=lambda job, *a, **k: dict(status="READY-PROOF", card=job.spec.card))

    def test_one_cards_refusal_is_skipped_and_the_rest_start(self):
        self.skipping_pass(ValueError("missing focused proof workflow or repository access"))
        skipped = [dict(task="125/RS1.18", reason="missing focused proof workflow or repository access")]
        for mode in ("preflight", "execute"):
            with self.subTest(mode=mode):
                self.use_mode(mode).write_text(json.dumps(self.permit))
                report = d.tick(self.args)
                self.assertEqual(report["skipped"], skipped)
                self.assertEqual(report["holds"], [])
                self.assertEqual(report["candidates"], [("125", "R1.1", "START"), ("125", "R1.2", "START")])
        self.assertEqual([j.spec.card for j in self.claim.call_args.args[0]], ["R1.1", "R1.2"])
        self.assertEqual(self.run.call_count, 2)
        # An unexpected error is not a card's refusal: the pass still fails closed.
        self.stub(d, "prepare", side_effect=TypeError("bug"))
        with self.assertRaises(TypeError):
            d.tick(self.args)

    def test_a_refused_card_reports_its_record_to_fix_in_json_and_in_printed_text(self):
        self.skipping_pass(d.Refused("missing focused proof workflow or repository access",
                                     "releases/18/briefs/steerable-motion.md: add `Steerable-Motion` in backticks"))
        refused = dict(task="125/RS1.18", reason="missing focused proof workflow or repository access",
                       fix="releases/18/briefs/steerable-motion.md: add `Steerable-Motion` in backticks")
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = d.main()
        report = json.loads(out.getvalue())
        # The JSON, the printed text and the pass record each carry the card, its reason and the fix.
        self.assertEqual((code, report["skipped"]), (0, [refused]))
        self.assertEqual(err.getvalue().splitlines(), [
            "REFUSED 125/RS1.18: missing focused proof workflow or repository access Fix: "
            "releases/18/briefs/steerable-motion.md: add `Steerable-Motion` in backticks"])
        saved = json.loads((self.args.state_dir / "passes" / "plan-125.json").read_text())
        self.assertEqual((saved["exit"], saved["skipped"]), (0, [refused]))
        # A refusal that names no record keeps its reason alone.
        self.assertEqual(d.refusal("125/R1.2", ValueError("reserved path overlap")),
                         dict(task="125/R1.2", reason="reserved path overlap"))
        self.assertEqual(d.refusal_lines([refused, dict(task="125/R1.2", reason="reserved path overlap")]), [
            "REFUSED 125/RS1.18: missing focused proof workflow or repository access Fix: "
            "releases/18/briefs/steerable-motion.md: add `Steerable-Motion` in backticks",
            "REFUSED 125/R1.2: reserved path overlap"])

    def test_cli_exits_nonzero_only_for_a_pass_level_failure(self):
        self.skipping_pass(ValueError("missing focused proof workflow or repository access"))
        skipped = [dict(task="125/RS1.18", reason="missing focused proof workflow or repository access")]
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        receipt = self.args.state_dir / "passes" / "plan-125.json"

        def run_cli():
            out = io.StringIO()
            with patch("sys.argv", argv), contextlib.redirect_stdout(out):
                code = d.main()
            return code, json.loads(out.getvalue()), json.loads(receipt.read_text())

        code, out, saved = run_cli()
        self.assertEqual((code, out["skipped"], saved["exit"], saved["skipped"]), (0, skipped, 0, skipped))
        self.assertEqual([r["card"] for r in out["results"]], ["R1.1", "R1.2"])
        paused = dict(lane=self.spec.lane, mode="programmatic", candidates=[],
                      holds=["Release 18 paused. Check releases/18.md before resuming."])
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(paused))
        self.assertEqual(run_cli()[0], 1)
        self.assertEqual(json.loads(receipt.read_text())["holds"], paused["holds"])
        self.stub(d, "queue", side_effect=lambda *a, **k: self.empty_report())
        self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
        code, out, saved = run_cli()
        self.assertEqual((code, out["error"]), (2, "a RULING stops this lane"))
        self.assertEqual(saved["exit"], 2)

    def test_cli_exits_zero_for_routine_independent_review_holds(self):
        """A due independent review pauses only its own plan and is not a host/pass failure (#7924358970)."""
        self.stub(d, "current")
        self.stub(d, "check_live")
        receipt = self.args.state_dir / "passes" / f"lane-{self.spec.lane}.json"

        def run_cli(mode, holds, results=()):
            report = self.empty_report(holds=list(holds), results=list(results))
            self.stub(d, "tick", side_effect=lambda *a, **k: dict(report))
            argv = ["task_dispatch.py", "--lane", self.spec.lane, f"--{mode}", str(self.args.execute),
                    "--state-dir", str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
            out = io.StringIO()
            with patch("sys.argv", argv), contextlib.redirect_stdout(out):
                code = d.main()
            return code, json.loads(out.getvalue())

        for mode in ("execute", "preflight"):
            for hold in (
                "Plan 140 awaits independent review",
                "140/SM-5: independent review due",
                "140/SM-5: orchestrator: independent review due",
            ):
                code, out = run_cli(mode, [hold])
                self.assertEqual(code, 0, (mode, hold))
                self.assertEqual(out["holds"], [hold])
                if mode == "execute":
                    saved = json.loads(receipt.read_text())
                    self.assertEqual((saved["exit"], saved["holds"]), (0, [hold]))

        # Combining a review hold with a real pass-level hold or failed delivery still exits 1.
        code, out = run_cli("execute", [
            "Plan 140 awaits independent review",
            "Release 18 paused. Check releases/18.md before resuming.",
        ])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(receipt.read_text())["exit"], 1)

        code, out = run_cli(
            "execute",
            ["Plan 140 awaits independent review"],
            results=[{"card": "SM-5", "status": "RECONCILE"}],
        )
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(receipt.read_text())["exit"], 1)

    def test_cli_exits_zero_for_routine_blocked_deliveries(self):
        """A cleanly delivered BLOCKED result or proof is a normal card stop, not a host/pass failure (#7927658010)."""
        self.stub(d, "current")
        self.stub(d, "check_live")
        receipt = self.args.state_dir / "passes" / f"lane-{self.spec.lane}.json"

        def run_cli(holds=(), results=(), proofs=()):
            report = self.empty_report(holds=list(holds), results=list(results))
            if proofs:
                report["proofs"] = list(proofs)
            self.stub(d, "tick", side_effect=lambda *a, **k: dict(report))
            argv = ["task_dispatch.py", "--lane", self.spec.lane, "--execute", str(self.args.execute),
                    "--state-dir", str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
            out = io.StringIO()
            with patch("sys.argv", argv), contextlib.redirect_stdout(out):
                code = d.main()
            return code, json.loads(out.getvalue()), json.loads(receipt.read_text())

        blocked = {
            "holder": "steerable-motion-141-EX-5-1",
            "card": "EX-5",
            "status": "BLOCKED",
            "reason": "worker left no new commit or has uncommitted changes",
        }
        # Exact #7927658010 trigger: routine review hold + delivered BLOCKED result.
        code, out, saved = run_cli(holds=["Plan 140 awaits independent review"], results=[blocked])
        self.assertEqual((code, saved["exit"]), (0, 0))
        self.assertEqual(out["holds"], ["Plan 140 awaits independent review"])
        self.assertEqual(out["results"], [blocked])

        # Standalone BLOCKED and mixed normal delivery statuses exit 0.
        code, out, saved = run_cli(results=[
            blocked,
            {"card": "EX-6", "status": "READY-PROOF"},
            {"card": "EX-7", "status": "PROOF_PENDING"},
        ])
        self.assertEqual((code, saved["exit"]), (0, 0))

        # Combining BLOCKED with genuinely bad deliveries or a pass-level hold still exits 1.
        for bad_status in ("RECONCILE", "DIED", "PUBLISHING"):
            code, _, saved = run_cli(results=[blocked, {"card": "EX-8", "status": bad_status}])
            self.assertEqual((code, saved["exit"]), (1, 1), bad_status)
        code, _, saved = run_cli(
            holds=["Release 18 paused. Check releases/18.md before resuming."],
            results=[blocked],
        )
        self.assertEqual((code, saved["exit"]), (1, 1))

    def test_cli_exits_zero_for_resumed_blocked_proof(self):
        """A resumed hosted proof that cleanly publishes BLOCKED records in proofs and exits 0 (#7927658010)."""
        self.stub(d, "current")
        self.stub(d, "check_live")
        pending = replace(self.job, holder="dependable-125-RS1.18-e0")
        d.record(self.args.state_dir, pending, "PROOF_PENDING")
        self.args.execute.write_text(json.dumps(self.permit))
        base_report = dict(lane=self.spec.lane, mode="programmatic", session="deploy",
                           brief_sha256=self.permit["brief_sha256"], attention=[], holds=[], candidates=[])
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(base_report, holds=[], candidates=[]))
        argv = ["task_dispatch.py", "--lane", self.spec.lane, "--execute", str(self.args.execute),
                "--state-dir", str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        receipt = self.args.state_dir / "passes" / f"lane-{self.spec.lane}.json"

        def run_cli():
            out = io.StringIO()
            with patch("sys.argv", argv), contextlib.redirect_stdout(out):
                code = d.main()
            return code, json.loads(out.getvalue()), json.loads(receipt.read_text())

        self.stub(d, "resume_proof", {
            "holder": pending.holder,
            "status": "BLOCKED",
            "proof_state": "failure",
            "reason": "focused proof run 123 failed",
            "comment": "https://github.com/banodoco/astrid-dev/issues/1#issuecomment-2",
        })
        code, out, saved = run_cli()
        self.assertEqual((code, saved["exit"]), (0, 0))
        self.assertEqual(out["holds"], [])
        self.assertEqual(out["proofs"][0]["status"], "BLOCKED")
        self.assertEqual(saved["proofs"][0]["status"], "BLOCKED")

        # A resumed proof that fails delivery (RECONCILE) still raises a pass-failure hold and exits 1.
        self.stub(d, "resume_proof", {
            "holder": pending.holder,
            "status": "RECONCILE",
            "reason": "publication failed",
        })
        code, out, saved = run_cli()
        self.assertEqual((code, saved["exit"]), (1, 1))
        self.assertEqual(out["holds"], ["125/RS1.18: publication failed"])

    def test_detach_starts_the_same_command_again_in_a_session_of_its_own(self):
        """`--detach` only launches: the same command again with `--detached`, run from ROOT in a new session
        with its output in a log under the state directory. It returns before any pass runs, and a relative
        path reaches the pass as an absolute one. The native-parent execute pass launches the same way."""
        relative = os.path.relpath(self.args.state_dir)
        script = str(Path(d.__file__).resolve())
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir", relative,
                "--base-dir", str(self.args.base_dir), "--limit", "1", "--detach"]
        tick = self.stub(d, "tick")
        out = io.StringIO()
        with patch("sys.argv", argv), patch("sys.orig_argv", [sys.executable, "-BW", script, *argv[1:]]), \
                patch.object(d.modal, "seccomp_mode", return_value=0), \
                patch("subprocess.Popen") as popen, contextlib.redirect_stdout(out):
            popen.return_value.pid = 4242
            self.assertEqual(d.main(), 0)
        command, options = popen.call_args.args[0], popen.call_args.kwargs
        self.assertEqual(command, [sys.executable, "-BW", script, *argv[1:], "--state-dir",
                                    str(Path.cwd() / relative), "--detached"])
        self.assertEqual((options["cwd"], options["start_new_session"]), (d.ROOT, True))
        self.assertEqual((options["stdin"], options["stderr"]), (subprocess.DEVNULL, subprocess.STDOUT))
        log = Path(options["stdout"].name)
        self.assertEqual((log.parent.resolve(), log.read_text()), ((self.args.state_dir / "passes").resolve(), ""))
        self.assertEqual(out.getvalue(), json.dumps(dict(detached=True, pid=4242, log=str(log.resolve()))) + "\n")
        tick.assert_not_called()
        self.assertEqual(os.listdir(self.args.state_dir), ["passes"])  # No admission lock and no pass record.
        # Interpreter options are not the script: started as `python3 -W ignore scripts/task_dispatch.py` from
        # a directory other than the repository root, the pass runs the script by its absolute path.
        for name, flags, options in (("plan-125", ["--plan", "125", "--native-parent"], []),
                                     ("lane-tf", ["--lane", "tf", "--native-astra", "gpt-6.3-astra"], ["-B"]),
                                     ("plan-125", ["--plan", "125"], ["-W", "ignore"])):
            argv = ["scripts/task_dispatch.py", *flags, "--execute", str(self.args.execute), "--state-dir",
                    str(self.args.state_dir), "--detach"]
            with patch("sys.argv", argv), patch("sys.orig_argv", [sys.executable, *options, *argv]), \
                    patch.object(d.modal, "seccomp_mode", return_value=0), \
                    patch("subprocess.Popen") as popen, contextlib.redirect_stdout(io.StringIO()):
                popen.return_value.pid = 4243
                self.assertEqual(d.main(), 0)
            popen.assert_called_once()
            self.assertEqual(popen.call_args.args[0], [sys.executable, *options, script, *argv[1:], "--detached"])
            self.assertTrue(Path(popen.call_args.kwargs["stdout"].name).name.startswith(name + "-"))
        # Nothing but an execute pass detaches.
        err = io.StringIO()
        argv = ["task_dispatch.py", "--plan", "125", "--preflight", str(self.args.execute), "--detach"]
        with patch("sys.argv", argv), patch("subprocess.Popen") as popen, \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            d.main()
        self.assertIn("--detach belongs to an execute pass", err.getvalue())
        popen.assert_not_called()

    def test_detach_refuses_a_process_under_a_seccomp_filter(self):
        """`--detach` starts a session of its own, so it must not run under a seccomp filter a harness
        tool call installed: the child inherits the filter and loses the supervisor that answers it
        when that call exits (TOOL-FAULT RM#1/8053393916). It refuses with the operator's remedy and
        starts nothing."""
        script = str(Path(d.__file__).resolve())
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute),
                "--state-dir", str(self.args.state_dir), "--base-dir", str(self.args.base_dir), "--detach"]
        out = io.StringIO()
        with patch("sys.argv", argv), patch("sys.orig_argv", [sys.executable, "-BW", script, *argv[1:]]), \
                patch.object(d.modal, "seccomp_mode", return_value=2), \
                patch("subprocess.Popen") as popen, \
                contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as refused:
            d.main()
        popen.assert_not_called()
        self.assertEqual(out.getvalue(), "")
        self.assertIn("Seccomp: 2", str(refused.exception))
        self.assertIn("systemd-run --user --scope", str(refused.exception))

    def detached_config(self):
        """What a pass started with --detach under test reads from `detached_pass`: its stubbed queue, the
        holder it claims and the file that, once it exists, ends its worker."""
        release, config = self.args.base_dir / "release", self.args.base_dir / "detached.json"
        config.write_text(json.dumps(dict(state_dir=str(self.args.state_dir), base_dir=str(self.args.base_dir),
                                          release=str(release), report=self.report, holder=self.job.holder)))
        return release, config

    def detached_launcher(self, config):
        """A pass started with `--detach` through this file (`detached_pass`), from a directory other than
        ROOT and under interpreter options of its own. The launcher returns at once with one line naming the
        pass and its log; the pass then runs until the config's release appears. Returns its identity."""
        launcher = subprocess.run([sys.executable, "-W", "ignore", str(Path(__file__).resolve()), "--plan", "125",
                                   "--execute", str(self.args.execute), "--state-dir", str(self.args.state_dir),
                                   "--base-dir", str(self.args.base_dir), "--detach"],
                                  env=dict(os.environ, **{DETACHED_PASS: str(config),
                                                         d.modal.SECCOMP_OVERRIDE_ENV: "1"}),
                                  cwd=self.args.base_dir,
                                  capture_output=True, text=True, timeout=120)
        # The command has exited. Its one line names the pass it started and the log that pass writes to.
        self.assertEqual((launcher.returncode, launcher.stderr), (0, ""))
        launched, = [json.loads(line) for line in launcher.stdout.splitlines()]
        self.assertEqual((set(launched), launched["detached"], Path(launched["log"]).parent),
                         ({"detached", "pid", "log"}, True, self.args.state_dir / "passes"))
        child = d.modal.process_identity(launched["pid"])
        self.addCleanup(self.stop, child)
        # The pass runs the same interpreter options and this file by absolute path, wherever it was started from.
        command = Path(f"/proc/{child['pid']}/cmdline").read_bytes().rstrip(b"\0").split(b"\0")
        self.assertEqual(command[1:4], [b"-W", b"ignore", str(Path(__file__).resolve()).encode()])
        self.assertEqual(command[-1:], [b"--detached"])
        return child

    def test_a_detached_execute_returns_at_once_and_its_pass_completes_after_it_exits(self):
        """A harness ends a tool call by killing the process tree that ran it, and with it every worker a pass
        ran in its own process. `--detach` returns before any pass runs. The pass, in a session of its own, is
        then admitted, names itself in its pass record and completes once that command has exited."""
        release, config = self.detached_config()
        child = self.detached_launcher(config)
        record = self.args.state_dir / "passes" / "plan-125.json"
        self.wait_until(lambda: record.exists() and "detached" in json.loads(record.read_text()))
        running = json.loads(record.read_text())
        self.assertEqual((running["scope"], running["detached"]), ("plan-125", [child]))
        self.wait_until(lambda: [r["status"] for r in d.receipts(self.args.state_dir)] == ["CLAIMED"])
        receipt, = d.receipts(self.args.state_dir)
        self.assertEqual(receipt["runner"], child)  # Written by the detached pass itself, in its own session.
        self.assertEqual(self.status()["detached"], [dict(child, scope="plan-125", state="alive")])
        release.touch()
        self.wait_until(lambda: "finished" in json.loads(record.read_text()))
        finished = json.loads(record.read_text())
        self.assertEqual((finished["scope"], finished["exit"], "error" in finished), ("plan-125", 0, False))
        self.assertNotIn("detached", finished)  # The pass wrote its result: no detached pass is open any more.
        receipt, = d.receipts(self.args.state_dir)
        self.assertEqual((receipt["status"], receipt["runner"], receipt["head_sha"]), ("READY-PROOF", child, "b" * 40))
        # The pass records completion before its interpreter flushes redirected
        # stdout. Wait for the same child exit before consuming its final report.
        self.wait_until(lambda: d.modal.liveness(child) == d.modal.GONE)
        log, = (self.args.state_dir / "passes").glob("plan-125-*.log")
        report = json.loads(log.read_text())  # The pass's own output, where the launcher sent it.
        self.assertEqual(report["results"], [dict(status="READY-PROOF", card="RS1.18")])
        # A later --status lists no detached pass any more.
        self.assertEqual(self.status()["detached"], [])

    def test_a_later_detached_pass_leaves_a_running_one_in_the_status(self):
        """The admission lock is released once its claims end, so a second pass started with --detach on the
        same scope is admitted while the first still runs its workers. It refuses the first pass's holder and
        ends. Its result replaces the record's last one and keeps the pass that still runs: `--status` lists
        it as before."""
        release, config = self.detached_config()
        first = self.detached_launcher(config)
        self.wait_until(lambda: [r["status"] for r in d.receipts(self.args.state_dir)] == ["CLAIMED"])
        second = self.detached_launcher(config)
        self.wait_until(lambda: d.modal.liveness(second) == d.modal.GONE)
        record = self.args.state_dir / "passes" / "plan-125.json"
        later = json.loads(record.read_text())
        self.assertEqual((later["scope"], later["exit"], later["detached"]), ("plan-125", 0, [first]))
        self.assertIn("prior receipt exists", json.dumps(later["skipped"]))
        self.assertEqual(self.status()["detached"], [dict(first, scope="plan-125", state="alive")])
        release.touch()
        self.wait_until(lambda: d.modal.liveness(first) == d.modal.GONE)
        finished = json.loads(record.read_text())  # The first pass's own result, with nothing refused.
        self.assertEqual((finished["exit"], finished["skipped"], "detached" in finished), (0, [], False))

    def test_a_detached_pass_that_dies_stays_gone_until_a_later_pass_writes_a_result(self):
        """A detached pass killed where it ran writes no result, and `--status` reports it `gone` for whoever
        reads its log. Its entry leaves the record only with the result of a later pass on its scope, which
        was admitted after it died and so has reconciled its receipts."""
        _, config = self.detached_config()
        dead = self.detached_launcher(config)
        self.wait_until(lambda: [r["status"] for r in d.receipts(self.args.state_dir)] == ["CLAIMED"])
        self.stop(dead)
        self.wait_until(lambda: d.modal.liveness(dead) == d.modal.GONE)
        self.assertEqual(self.status()["detached"], [dict(dead, scope="plan-125", state="gone")])
        later = self.detached_launcher(config)
        self.wait_until(lambda: d.modal.liveness(later) == d.modal.GONE)
        self.assertEqual(self.status()["detached"], [])
        record = json.loads((self.args.state_dir / "passes" / "plan-125.json").read_text())
        self.assertEqual((record["exit"], "detached" in record), (0, False))

    # Gap: a detached pass that hangs in `futex_do_wait` never exits and never writes a result (#6467).

    def wedged(self, **identity):
        """A pass as its record names it (`glm_runner.process_state`'s `<boot id>:<start ticks>`), with the
        identity of the pass a test can judge here unless it says otherwise."""
        return dict(d.modal.runner_identity(), started="0" * 36 + ":1", **identity)

    def pass_record(self, detached):
        """`plan-125`'s record naming the detached passes `detached`, and the path of that record."""
        record = self.args.state_dir / "passes" / "plan-125.json"
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps(dict(scope="plan-125", finished="2026-12-16T19:16:00+00:00", exit=0,
                                          detached=detached)))
        return record

    def test_the_pass_ceiling_is_derived_from_the_cadence_and_an_operator_can_override_it(self):
        """The ceiling is the scheduler's cadence times the passes a pass may outlive it (#6467). No
        cadence reaches this script, so the default is the documented 30-minute check-in and
        `PASS_CEILING_ENV` sets it in whole minutes; anything else counts as the default, said plainly."""
        default = d.PASS_CADENCE_MINUTES * d.PASS_CEILING_CADENCES * 60
        with patch.dict(d.os.environ):
            d.os.environ.pop(d.PASS_CEILING_ENV, None)
            self.assertEqual(d.pass_ceiling(), default)
            d.os.environ[d.PASS_CEILING_ENV] = "90"
            self.assertEqual(d.pass_ceiling(), 90 * 60)
            err = io.StringIO()
            for bad in ("soon", "0", "-5", "1.5"):
                d.os.environ[d.PASS_CEILING_ENV] = bad
                with contextlib.redirect_stderr(err):
                    self.assertEqual(d.pass_ceiling(), default)
            self.assertEqual(err.getvalue().count("is not a number of minutes"),
                             len(err.getvalue().splitlines()))

    def test_a_pass_age_is_its_boot_clock_minus_its_recorded_start_and_is_never_guessed(self):
        """The age comes from the process's own start tick against this host's boot clock, so a pass on
        another host, a process that is gone and a start this platform does not record are all unjudged
        (`None`): nothing is ever killed on a guess (#6467)."""
        mine = d.modal.runner_identity()
        age = d.pass_age(mine)
        self.assertIsNotNone(age)
        self.assertGreaterEqual(age, 0)  # Read from the live process, and never negative.
        self.assertIsNone(d.pass_age(dict(mine, host="elsewhere")))  # Another host's process.
        self.assertIsNone(d.pass_age(dict(mine, pid=2 ** 22 + 11)))  # No such process.
        # For a process this host judges live (`liveness`), the recorded start decides: the age is the
        # boot clock minus that tick, and a token this platform does not write is refused, not guessed.
        self.stub(d.modal, "liveness", d.modal.ALIVE)
        self.assertIsNone(d.pass_age(dict(mine, started="Sat Dec 27 19:16:00 2026")))
        self.assertIsNone(d.pass_age(dict(mine, started="")))
        with patch.object(d.time, "clock_gettime", return_value=5000.0):
            self.assertEqual(d.pass_age(dict(mine, started=f"{'0' * 36}:{int(250 * os.sysconf('SC_CLK_TCK'))}")),
                             4750.0)

    def test_the_live_children_of_a_pass_are_read_from_this_host(self):
        """A worker is started from a pool thread, so `pass_children` reads every thread's children. A
        process whose table this host cannot read is unjudged (`None`), and the reap never guesses."""
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        self.wait_until(lambda: child.pid in (d.pass_children(os.getpid()) or []))
        self.assertIsNone(d.pass_children(2 ** 22 + 11))  # No such process, so no table to read.

    def test_a_pass_past_its_ceiling_is_reaped_and_leaves_the_pass_active_set(self):
        """#6467: a detached pass running past its ceiling with no worker of its own is killed, its name
        leaves the record's `detached` list, and `--status` no longer lists it. A later pass reconciles
        the receipts it wrote, since its runner is then verified gone."""
        wedged, early = self.wedged(pid=3982331), self.wedged(pid=1138754)
        record = self.pass_record([wedged, early])
        ages = {wedged["pid"]: 82 * 60, early["pid"]: 12 * 60}
        self.stub(d, "pass_age", None, side_effect=lambda entry: ages[entry["pid"]])
        self.stub(d, "pass_children", [])
        killed = self.stub(d, "kill_pass")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            reaped = d.reap_passes(self.args)
        self.assertEqual([row["pid"] for row in reaped], [wedged["pid"]])
        self.assertEqual((reaped[0]["ran_minutes"], reaped[0]["ceiling_minutes"]), (82, 60))
        killed.assert_called_once_with(wedged["pid"])
        self.assertEqual(json.loads(record.read_text())["detached"], [early])
        self.assertNotIn(wedged["pid"], [row["pid"] for row in d.detached_passes(record.parent)])
        self.assertEqual(err.getvalue().splitlines(), [
            "REAPED plan-125 pid 3982331: ran 82 min past its 60-minute ceiling with no worker running; "
            "its receipts reconcile here"])
        # A scope whose record names nothing reaps nothing, and writes nothing.
        record.unlink()
        self.assertEqual(d.reap_passes(self.args), [])

    def test_a_pass_inside_its_ceiling_or_still_running_a_worker_is_left_alone(self):
        """A pass inside its ceiling is untouched, and so is one past it that still runs the workers it was
        admitted for: the hang this bounds waited with none (#6467). A pass this host cannot judge — on
        another host, or with a start it cannot read — is never killed either."""
        inside, worker, unjudged = self.wedged(pid=1), self.wedged(pid=2), self.wedged(pid=3, host="elsewhere")
        record = self.pass_record([inside, worker, unjudged])
        ages = {1: 30 * 60, 2: 400 * 60, 3: None}
        self.stub(d, "pass_age", None, side_effect=lambda entry: ages[entry["pid"]])
        self.stub(d, "pass_children", None, side_effect=lambda pid: [4242] if pid == 2 else [])
        killed = self.stub(d, "kill_pass")
        self.assertEqual(d.reap_passes(self.args), [])
        killed.assert_not_called()
        self.assertEqual(json.loads(record.read_text())["detached"], [inside, worker, unjudged])
        # The pass supervising no worker at all is what the ceiling bounds: with none, it is reaped.
        self.stub(d, "pass_children", [])
        self.assertEqual([row["pid"] for row in d.reap_passes(self.args)], [2])
        self.assertEqual(killed.call_args_list, [call(2)])

    def native_receipt(self, holder, pid, *, deadline=None, **extra):
        """A receipt for a running native handoff, as `native_reply` writes one: the pass that owns the
        wait is its `dispatcher_pid`, and it records the wait's own outer deadline while it polls."""
        row = dict(holder=holder, status="RUNNING", transport="native", prompt=f"/tmp/{holder}.prompt",
                   dispatcher_pid=pid, **extra)
        if deadline is not None:
            row["native_deadline_monotonic"] = deadline
        (self.args.state_dir / (holder + ".json")).write_text(json.dumps(row))
        return row

    def test_a_waiting_native_handoff_keeps_its_pass_alive_past_the_ceiling(self):
        """#6479: a native wait polls a file for an author that runs in another session, so the pass that
        owns it has no child of its own and may outlive the ceiling by design (`R19-SM-X-NATIVE-BUDGET`
        grants 90–120 minutes). A wait inside its own deadline — or one this host cannot date — keeps the
        pass, named for reconciliation; only a wait provably past its deadline is reaped."""
        wedged = self.wedged(pid=4242)
        record = self.pass_record([wedged])
        self.stub(d, "pass_age", 61 * 60)
        self.stub(d, "pass_children", [])
        killed = self.stub(d, "kill_pass")
        # (a) An in-budget wait keeps the pass, and the reap says why it was left alone.
        self.native_receipt("sm-140", wedged["pid"], deadline=time.monotonic() + 30 * 60)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(d.reap_passes(self.args), [])
        killed.assert_not_called()
        self.assertEqual(json.loads(record.read_text())["detached"], [wedged])
        self.assertEqual(err.getvalue().splitlines(),
                         ["KEPT plan-125 pid 4242: waiting on 1 native handoff(s) inside their own "
                          "budget; the wait's deadline bounds it, not the pass ceiling"])
        # (b) A wait this platform cannot date is uncertain, so its pass is kept too.
        self.native_receipt("sm-140", wedged["pid"])
        self.assertEqual(d.reap_passes(self.args), [])
        killed.assert_not_called()
        # (c) The wait's own deadline has passed: the pass is provably done and is reaped.
        self.native_receipt("sm-140", wedged["pid"], deadline=time.monotonic() - 30 * 60)
        self.assertEqual([row["pid"] for row in d.reap_passes(self.args)], [4242])
        killed.assert_called_once_with(4242)

    def test_a_native_wait_kept_under_another_repository_row_still_guards_the_pass(self):
        """A holder writing several repositories keeps each other repository's row under `also`; a wait
        there still keeps its pass, and its own deadline still bounds it (#6479)."""
        wedged = self.wedged(pid=4444)
        self.pass_record([wedged])
        self.stub(d, "pass_age", 61 * 60 + 5)
        self.stub(d, "pass_children", [])
        killed = self.stub(d, "kill_pass")
        # The top row's own wait has expired, but the `also` row's wait is still inside its budget.
        self.native_receipt("mw", wedged["pid"], deadline=time.monotonic() - 120,
                            also={"astrid-app": dict(holder="mw", status="RUNNING", transport="native",
                                                     prompt="/tmp/other.prompt",
                                                     dispatcher_pid=wedged["pid"],
                                                     native_deadline_monotonic=time.monotonic() + 600)})
        self.assertEqual(d.reap_passes(self.args), [])
        killed.assert_not_called()

    def test_a_preflight_or_a_refused_assignment_never_reaps_a_running_pass(self):
        """#6479: reaping is destructive, so a read-only `--preflight` and a lane whose live assignment
        refuses both leave a running pass untouched; only an executing pass whose assignment verifies reaps one."""
        wedged = self.wedged(pid=1138754)
        record = self.pass_record([wedged])
        self.stub(d, "pass_age", 82 * 60)
        self.stub(d, "pass_children", [])
        killed = self.stub(d, "kill_pass")
        self.stub(d, "admit_or_defer", None)
        self.report["candidates"] = []
        self.stub(d, "queue", self.report)
        preflight = SimpleNamespace(**vars(self.args))
        preflight.preflight, preflight.execute = self.args.execute, None
        d.tick(preflight)
        self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
        with self.assertRaises(d.AuthorityRefused):
            d.tick(self.args)
        killed.assert_not_called()
        self.assertEqual(json.loads(record.read_text())["detached"], [wedged])
        # A verified assignment reaps it: the guard is the preflight and the live check, not the pass judged.
        self.live.failure = None
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            d.tick(self.args)
        killed.assert_called_once_with(1138754)
        self.assertEqual(json.loads(record.read_text()).get("detached"), None)
        self.assertEqual(err.getvalue().splitlines(),
                         ["REAPED plan-125 pid 1138754: ran 82 min past its 60-minute ceiling with no "
                          "worker running; its receipts reconcile here"])

    def test_a_tick_reaps_a_wedged_pass_before_it_admits_and_names_what_it_reaped(self):
        """#6467: the reap runs before the admission lock, so a pass wedged while holding it does not stop
        the tick that follows. The pass that runs carries what it reaped in its result."""
        wedged = self.wedged(pid=1138754)
        record = self.pass_record([wedged])
        self.stub(d, "pass_age", 82 * 60)
        self.stub(d, "pass_children", [])
        killed = self.stub(d, "kill_pass")
        self.stub(d, "current")
        self.report["candidates"] = []
        self.stub(d, "queue", self.report)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.tick(self.args)
        self.assertEqual([row["pid"] for row in report["reaped"]], [1138754])
        killed.assert_called_once_with(1138754)
        self.assertEqual(json.loads(record.read_text()).get("detached"), None)
        self.assertEqual(err.getvalue().splitlines(), [
            "REAPED plan-125 pid 1138754: ran 82 min past its 60-minute ceiling with no worker running; "
            "its receipts reconcile here"])

    def status(self):
        """What `--status` prints for the state directory, as one object."""
        out = io.StringIO()
        with patch.object(sys, "argv", ["task_dispatch.py", "--status", "--state-dir", str(self.args.state_dir)]), \
                contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        return json.loads(out.getvalue())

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
            take = d.relay(state, job.holder, "author")
            self.assertEqual(take["instructions"], "test prompt")
            attempt = take["native_attempt"]
            with self.assertRaises(FileExistsError):
                d.relay(state, job.holder, "second")
            with self.assertRaises(ValueError):
                d.relay(state, job.holder, "second", message, attempt=attempt)
            d.relay(state, job.holder, "author", message, attempt=attempt)
            with self.assertRaises(FileExistsError):
                d.relay(state, job.holder, "author", "duplicate", attempt=attempt)

        with patch.object(d.time, "sleep", side_effect=parent):
            result = d.native_reply(job, state, prompt, state.parent, d.time.monotonic() + 30)
        self.assertEqual(result, message)
        self.assertEqual(d.record(state, job, "READY-PROOF")["native_agent"], "author")
        with self.assertRaises(ValueError):
            d.relay(state, job.holder, "second")

    def native_job(self, **fields):
        job = replace(self.job, native=True, provider=d.PARENT, model="modal/zai-org/GLM-5.4",
                      effort="default", **fields)
        prompt = self.args.state_dir / "prompts" / "start.txt"
        prompt.parent.mkdir(parents=True, exist_ok=True)
        prompt.write_text("test prompt")
        d.record(self.args.state_dir, job, "RUNNING", prompt=str(prompt),
                 worktree=str(self.args.state_dir), dispatcher_pid=os.getpid())
        return job, prompt

    def test_relay_native_takes_runs_the_author_and_posts_its_final_message(self):
        """One process owns a handoff's whole relay: take, author, reply (#6437 item 3). The author
        writes its final message to `{final}`, and its stdout is not the reply."""
        job, prompt = self.native_job()
        author = [sys.executable, "-c",
                  "import pathlib,sys; pathlib.Path(sys.argv[1]).write_text('COMMIT docs/a\\nProof: test_a.py')",
                  "{final}"]
        report = d.relay_native(self.args.state_dir, job.holder, "worker", author)
        self.assertEqual((report["submitted"], report["exit"], report["native_agent"]), (True, 0, "worker"))
        self.assertEqual(prompt.with_name("author.txt").read_text(), "worker")
        self.assertEqual(prompt.with_name("answer.txt").read_text(), "COMMIT docs/a\nProof: test_a.py")
        # The take is recorded, so --status stops offering a handoff this relay now runs.
        self.assertEqual(d.waiting_native(d.receipts(self.args.state_dir)), [])

    def test_relay_native_leaves_the_handoff_open_when_the_author_writes_no_message(self):
        """An author that produces neither `{final}` nor stdout leaves the handoff for its pass to
        reconcile; it is never relayed as an empty reply."""
        job, prompt = self.native_job()
        with self.assertRaisesRegex(ValueError, "no final message"):
            d.relay_native(self.args.state_dir, job.holder, "worker",
                           [sys.executable, "-c", "raise SystemExit(1)"])
        self.assertEqual(prompt.with_name("author.txt").read_text(), "worker")
        self.assertFalse(prompt.with_name("answer.txt").exists())

    def test_a_waiting_pass_is_released_by_the_relay_without_an_orchestrator_turn(self):
        """The pass's `native_reply` wait is satisfied by the relay itself — take, author and reply
        all happen in one process, so no orchestrator turn is on the critical path (#6437 item 3)."""
        job, prompt = self.native_job()
        author = [sys.executable, "-c",
                  "import pathlib,sys; pathlib.Path(sys.argv[1]).write_text('COMMIT docs/a\\nProof: test_a.py')",
                  "{final}"]
        relayed = []

        def relay_once(_):
            if not relayed:
                relayed.append(d.relay_native(self.args.state_dir, job.holder, "worker", author))

        with patch.object(d.time, "sleep", side_effect=relay_once):
            message = d.native_reply(job, self.args.state_dir, prompt, self.args.state_dir,
                                     d.time.monotonic() + 120, worker_budget=60)
        self.assertEqual((message, relayed[0]["submitted"]), ("COMMIT docs/a\nProof: test_a.py", True))

    def test_author_command_fills_its_places_and_refuses_an_unknown_one(self):
        self.assertEqual(d.author_command(["run", "--prompt", "{prompt}", "{worktree}", "{holder}", "{final}"],
                                          prompt=Path("/p"), worktree=Path("/w"), holder="h", final=Path("/f")),
                         ["run", "--prompt", "/p", "/w", "h", "/f"])
        with self.assertRaisesRegex(ValueError, "unknown place"):
            d.author_command(["echo", "{wrong}"], prompt=Path("/p"), worktree=Path("/w"),
                             holder="h", final=Path("/f"))

    def test_author_command_resolves_a_controller_relative_path_from_its_checkout(self):
        """The author runs with `cwd={worktree}`, so the documented relative command is resolved
        against the controller checkout that holds it — while an absolute command and a relative
        path this checkout does not hold (the author's own worktree file) are passed through (#6491)."""
        self.assertEqual(
            d.author_command([sys.executable, "scripts/glm_runner.py", "run", "--worktree", "{worktree}",
                              "src/editor.test.tsx", "--prompt-file", "{prompt}", "{final}"],
                             prompt=Path("/p"), worktree=Path("/w"), holder="h", final=Path("/f")),
            [sys.executable, str(d.ROOT / "scripts/glm_runner.py"), "run", "--worktree", "/w",
             "src/editor.test.tsx", "--prompt-file", "/p", "/f"])
        absolute = [str(d.ROOT / "scripts/glm_runner.py"), "run", "/usr/bin/python3", str(d.ROOT)]
        self.assertEqual(d.author_command(absolute, prompt=Path("/p"), worktree=Path("/w"), holder="h",
                                          final=Path("/f")), absolute)

    def test_relay_native_runs_a_relative_author_command_from_the_controller_root(self):
        """The documented relative author command works: its own argument names a file of the
        controller checkout, so it is found even though the author's cwd is the worktree (#6491)."""
        job, prompt = self.native_job()
        author = [sys.executable, "-c",
                  "import pathlib,sys;pathlib.Path(sys.argv[1]).read_text();"
                  "print('COMMIT docs/a\\nProof: test_a.py')", "docs/task-dispatch.md"]
        report = d.relay_native(self.args.state_dir, job.holder, "worker", author)
        self.assertEqual(report["exit"], 0)
        self.assertEqual(prompt.with_name("answer.txt").read_text(), "COMMIT docs/a\nProof: test_a.py\n")

    def test_relay_native_command_runs_the_author_and_relays_its_stdout(self):
        job, prompt = self.native_job()
        author = shlex.join([sys.executable, "-c", "print('COMMIT docs/a\\nProof: test_a.py')"])
        argv = ["task_dispatch.py", "--relay-native", job.holder, "--agent", "worker",
                "--author", author, "--state-dir", str(self.args.state_dir)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        self.assertEqual((code, json.loads(out.getvalue())["submitted"]), (0, True))
        # The author's stdout is relayed verbatim, so its trailing newline is kept.
        self.assertEqual(prompt.with_name("answer.txt").read_text(), "COMMIT docs/a\nProof: test_a.py\n")

    def test_relay_native_command_exits_non_zero_when_the_author_step_fails(self):
        """An older producer polls answer.txt directly. Failed edits must never reach that file."""
        job, prompt = self.native_job()
        author = shlex.join([sys.executable, "-c",
                             "print('COMMIT docs/a\\nProof: test_a.py'); raise SystemExit(7)"])
        argv = ["task_dispatch.py", "--relay-native", job.holder, "--agent", "worker",
                "--author", author, "--state-dir", str(self.args.state_dir)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        payload = json.loads(out.getvalue())
        self.assertEqual((code, payload["submitted"], payload["exit"], payload["failed"]),
                         (1, False, 7, True))
        self.assertFalse(prompt.with_name("answer.txt").exists())
        self.assertEqual(d._journal(prompt)["exit"], 7)
        self.assertEqual(prompt.with_name("author.log").read_text(), "COMMIT docs/a\nProof: test_a.py\n")

    def test_native_reply_refuses_a_failed_authors_reply_before_the_commit_path(self):
        job, prompt = self.native_job()
        state = self.args.state_dir
        message = "COMMIT docs/a\nProof: test_a.py"

        def fail_with_output(_):
            result = d.relay_native(state, job.holder, "worker", [
                sys.executable, "-c", f"print({message!r}); raise SystemExit(7)"])
            self.assertFalse(result["submitted"])

        with patch.object(d.time, "sleep", side_effect=fail_with_output):
            with self.assertRaisesRegex(ValueError, "native author exited 7"):
                d.native_reply(job, state, prompt, state, d.time.monotonic() + 30)
        row = d.holder_row(state, job)
        self.assertEqual(row["native_terminal"], {"exit": 7, "reply": False})
        self.assertFalse(prompt.with_name("answer.txt").exists())
        self.assertEqual(prompt.with_name("author.log").read_text().strip(), message)
        self.assertEqual(d.native_handoff(row)["state"], "failed")
        prompt.with_name("relay.json").unlink()
        retained_receipt = d.record(state, job, "RECONCILE")
        self.assertEqual(d.native_handoffs([retained_receipt])[0]["state"], "failed")
        self.assertTrue(retained_receipt["native_terminal_at"])

    def test_native_reply_observes_silent_exit_at_second_27(self):
        for status in (1, 0):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                state = Path(tmp) / "state"
                prompt = Path(tmp) / "start.txt"
                prompt.write_text("test prompt")
                worktree = Path(tmp) / "worktree"
                worktree.mkdir()
                retained = worktree / "unfinished.txt"
                job = replace(self.job, native=True, provider=d.PARENT)
                clock = [0.]

                def advance(_):
                    clock[0] += 1
                    if clock[0] == 1:
                        d.relay(state, job.holder, "worker", process=True)
                        retained.write_text("unfinished work")
                    if clock[0] == 27:
                        with d.record_lock(prompt):
                            d.record_take(prompt, exit=status, reply=False, checkpoint="author exited")

                with patch.object(d.time, "monotonic", side_effect=lambda: clock[0]), \
                        patch.object(d.time, "sleep", side_effect=advance):
                    with self.assertRaisesRegex(ValueError, f"native author exited {status}"):
                        d.native_reply(job, state, prompt, worktree, 2700, worker_budget=2700)
                self.assertEqual(clock[0], 27)
                self.assertFalse(prompt.with_name("answer.txt").exists())
                self.assertEqual(retained.read_text(), "unfinished work")
                row = d.holder_row(state, job)
                self.assertEqual(row["native_terminal"], {"exit": status, "reply": False})
                self.assertEqual(d.native_handoff(row)["state"], "failed")

    def test_native_reply_waits_for_current_terminal_record_at_final_reply(self):
        job, prompt = self.native_job()
        state = self.args.state_dir
        clock = [0]
        journal = {}
        message = "COMMIT docs/a\nProof: test_a.py"

        def advance(_):
            clock[0] += 1
            if clock[0] == 1:
                d.relay(state, job.holder, "worker", process=True)
                journal.update(d._journal(prompt))
                d.record_take(prompt, native_attempt="stale", exit=11, reply=False)
            elif clock[0] == 2:
                d.save(d.handoff_journal(prompt), journal)
            elif clock[0] == 3:
                with d.record_lock(prompt):
                    d.record_take(prompt, exit=0, reply=True)
            elif clock[0] == 4:
                with d.record_lock(prompt):
                    d.link_message(prompt, "answer.txt", message)

        with patch.object(d.time, "monotonic", side_effect=lambda: clock[0]), \
                patch.object(d.time, "sleep", side_effect=advance):
            self.assertEqual(d.native_reply(job, state, prompt, state, 10, worker_budget=3), message)
        self.assertEqual(clock[0], 4)
        self.assertEqual(d.holder_row(state, job)["native_terminal"], {"exit": 0, "reply": True})

    def test_native_reply_requires_matching_take_for_an_identified_handoff(self):
        job, prompt = self.native_job()
        message = "COMMIT docs/a\nProof: test_a.py"
        state = self.args.state_dir

        def take_and_reply(_):
            handoff = d.relay(state, job.holder, "worker")
            for old in (None, "prior-attempt"):
                with self.assertRaisesRegex(ValueError, "another native attempt"):
                    d.relay(state, job.holder, "worker", message, attempt=old)
            d.relay(state, job.holder, "worker", message, attempt=handoff["native_attempt"])

        with patch.object(d.time, "sleep", side_effect=take_and_reply):
            self.assertEqual(d.native_reply(job, state, prompt, state, d.time.monotonic() + 30), message)

    def test_relay_native_command_requires_an_agent_and_an_author(self):
        for argv in (["task_dispatch.py", "--relay-native", "h"],
                     ["task_dispatch.py", "--relay-native", "h", "--agent", "a"],
                     ["task_dispatch.py", "--author", "echo", "--status"]):
            with self.subTest(argv=argv), patch("sys.argv", argv), \
                    contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    d.main()

    # --- the durable native handoff and its consumer (#6472) --------------------------------
    #
    # Two live counterexamples bind this behaviour (banodoco/astrid-dev#5141 comment 8152528983):
    # (a) Portable Generation R1.14 took a native card at 13:25:28 and its worker and short-session
    # parent were SIGTERM'd at 13:39:56; the dispatcher kept waiting and later passes deferred
    # behind its lock. (b) Motion R1.7 took its card at 13:45:50, had a first tool result at
    # 13:46:05 and 35 successes by 13:51:41. A quiet parent, a futex and absent child processes
    # cannot tell them apart; only the handoff's own output can.

    NOW = datetime(2026, 12, 28, 13, 5, tzinfo=timezone.utc)

    def handoff(self, holder="native-125-RS1.18-e1", **fields):
        """One native handoff receipt as a producer writes it, with the prompt directory beside it."""
        prompt = self.args.state_dir / "prompts" / f"{holder}.txt"
        prompt.parent.mkdir(parents=True, exist_ok=True)
        prompt.write_text("instructions", encoding="utf-8")
        row = dict(plan="125", card="RS1.18", lane="test", holder=holder, repo="banodoco/astrid-dev",
                   status="RUNNING", transport="native", provider="parent", model="example-parent-model",
                   prompt=str(prompt), dispatcher_pid=os.getpid(),
                   waiting_since="2026-12-28T13:00:00+00:00",
                   take_deadline="2026-12-28T13:10:00+00:00")
        row.update(fields)
        return row, prompt

    def save_handoff(self, row, prompt, **journal):
        """The on-disk receipt and take journal of one handoff, so `relay` sees what a reader does."""
        (self.args.state_dir / (row["holder"] + ".json")).write_text(json.dumps(row), encoding="utf-8")
        if journal:
            prompt.with_name("relay.json").write_text(json.dumps(journal), encoding="utf-8")
        return row

    def test_a_native_handoff_separates_its_reservation_its_take_and_its_reply(self):
        """#6472 item 2: a reservation, a wake, a take and a reply prove different things, so the
        durable handoff keeps the holder, the wait, the deadline, the claimed and observed models,
        the first output, the checkpoint and the terminal response apart instead of collapsing them
        into one RUNNING state."""
        row, prompt = self.handoff()
        waiting = d.native_handoff(row, now=self.NOW)
        self.assertEqual((waiting["state"], waiting["agent"], waiting["first_output"]), ("waiting", None, None))
        self.assertEqual((waiting["holder"], waiting["waited_minutes"], waiting["take_deadline"]),
                         (row["holder"], 5, "2026-12-28T13:10:00+00:00"))
        self.assertEqual((waiting["claimed_model"], waiting["observed_model"], waiting["terminal_response"]),
                         ("example-parent-model", None, "none recorded"))
        # A take records its own evidence: the named agent, the model it reports and its output.
        prompt.with_name("author.txt").write_text("author", encoding="utf-8")
        prompt.with_name("author.log").write_text("COMMIT docs/a\n", encoding="utf-8")
        prompt.with_name("relay.json").write_text(json.dumps(dict(
            native_agent="author", model="example-parent-model", identity=d.modal.runner_identity(),
            taken_at="2026-12-28T13:04:00+00:00", started_at="2026-12-28T13:04:01+00:00")), encoding="utf-8")
        taken = d.native_handoff(row, now=self.NOW)
        self.assertEqual((taken["state"], taken["agent"], taken["observed_model"]),
                         ("taken", "author", "example-parent-model"))
        self.assertTrue(taken["first_output"])
        self.assertIn("bytes of author output", taken["checkpoint"])
        # The reply is the only proof of delivery.
        prompt.with_name("answer.txt").write_text("COMMIT docs/a\nProof: test_a.py", encoding="utf-8")
        replied = d.native_handoff(row, now=self.NOW)
        self.assertEqual((replied["state"], replied["terminal_response"]), ("replied", "delivered"))

    def test_a_lost_notification_leaves_its_native_handoff_timed_out(self):
        """#6472 item 3: a wake that never reached the supervisor must read as timed-out with the
        next actor named, not as a handoff still waiting, and re-notifying it revives the window."""
        row, _ = self.handoff()
        late = datetime(2026, 12, 28, 13, 11, tzinfo=timezone.utc)
        timed_out = d.native_handoff(row, now=late)
        self.assertEqual(timed_out["state"], "timed-out")
        self.assertIn("take deadline passed with no take", timed_out["reason"])
        self.assertIn("supervisor missed the wake", timed_out["next_actor"])
        row["take_deadline"] = "2026-12-28T13:20:00+00:00"
        self.assertEqual(d.native_handoff(row, now=late)["state"], "waiting")

    def test_a_native_take_whose_taker_died_between_take_and_reply_is_unverified(self):
        """Portable Generation R1.14 (#6472): a card taken at 13:25:28 whose worker and short-session
        parent were SIGTERM'd at 13:39:56 left a RUNNING receipt later passes deferred behind. It is
        unverified — not waiting, not timed-out — and no second take replaces its one writer."""
        row, prompt = self.handoff(waiting_since="2026-12-28T13:25:00+00:00",
                                   take_deadline="2026-12-28T13:35:00+00:00",
                                   native_agent="codex-r19-motion", taken_at="2026-12-28T13:25:28.154000+00:00",
                                   model="gpt-6.3-astra", observed_model="aws/us.anthropic.claude-sonnet-5-5")
        prompt.with_name("author.txt").write_text("codex-r19-motion", encoding="utf-8")
        self.save_handoff(row, prompt, native_agent="codex-r19-motion", exit=-15, model="aws/us.anthropic.claude-sonnet-5-5",
                          identity=d.modal.process_identity(2 ** 22 + 7),
                          taken_at="2026-12-28T13:25:28.154000+00:00")
        handoff = d.native_handoff(row, now=datetime(2026, 12, 28, 13, 40, tzinfo=timezone.utc))
        self.assertEqual(handoff["state"], "unverified")
        self.assertIn("exited (code -15)", handoff["reason"])
        self.assertEqual((handoff["claimed_model"], handoff["observed_model"]),
                         ("gpt-6.3-astra", "aws/us.anthropic.claude-sonnet-5-5"))
        self.assertEqual(handoff["terminal_response"], "none recorded")
        with self.assertRaises(FileExistsError):
            d.relay(self.args.state_dir, row["holder"], "second")

    def test_a_live_native_take_is_named_by_its_output_not_its_elapsed_time(self):
        """Motion R1.7 (#6472): a confirmed 13:45:50 take with a first tool result at 13:46:05 and 35
        successes by 13:51:41 is working, however quiet the parent and however long the wait — its own
        output is the evidence, and elapsed time past the take grace is no licence to reassign it."""
        row, prompt = self.handoff(waiting_since="2026-12-28T13:45:00+00:00",
                                   take_deadline="2026-12-28T13:55:00+00:00",
                                   native_agent="glm-runner", taken_at="2026-12-28T13:45:50+00:00")
        prompt.with_name("author.txt").write_text("glm-runner", encoding="utf-8")
        prompt.with_name("author.log").write_text("35 successes\n", encoding="utf-8")
        self.save_handoff(row, prompt, native_agent="glm-runner", identity=d.modal.runner_identity(),
                          taken_at="2026-12-28T13:45:50+00:00", started_at="2026-12-28T13:45:51+00:00",
                          first_output="2026-12-28T13:46:05+00:00", checkpoint="35 successes by 13:51:41")
        handoff = d.native_handoff(row, now=datetime(2026, 12, 28, 14, 20, tzinfo=timezone.utc))
        self.assertEqual(handoff["state"], "taken")
        self.assertEqual((handoff["first_output"], handoff["checkpoint"]),
                         ("2026-12-28T13:46:05+00:00", "35 successes by 13:51:41"))
        # 35 quiet minutes past the take grace it is still one writer: no second take may replace it.
        with self.assertRaises(FileExistsError):
            d.relay(self.args.state_dir, row["holder"], "second")

    def test_a_native_handoff_shows_the_model_that_ran_beside_the_one_requested(self):
        """#6472 item 2: the permit names a requested model and the taker reports the one it ran;
        both are kept, because a requested model is not evidence of the one that ran."""
        row, prompt = self.handoff(model="gpt-6.3-astra", managed_profile="modal-v1")
        self.save_handoff(row, prompt, native_agent="author", model="aws/us.anthropic.claude-sonnet-5-5")
        handoff = d.native_handoff(row, now=self.NOW)
        self.assertEqual(handoff["claimed_model"], "gpt-6.3-astra (requested)")
        self.assertEqual(handoff["observed_model"], "aws/us.anthropic.claude-sonnet-5-5")

    def test_a_native_card_is_refused_before_any_claim_without_a_consumer(self):
        """#6472 item 1: with no fresh, eligible consumer the pass refuses the card, names the next
        actor and claims nothing — it never publishes work nobody can take."""
        self.args.state_dir.mkdir(parents=True, exist_ok=True)
        ready = d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")
        self.assertFalse(ready["ready"])
        self.assertIn("no native consumer announced", ready["reason"])
        self.assertIn("--supervise", ready["next_actor"])
        self.stub(d, "current")
        self.report["candidates"] = [("125", "RS1.18", "START")]
        self.stub(d, "queue", self.report)
        claim = self.stub(d, "claim", "progress-url")
        worker = self.stub(d, "run_one")
        job = replace(self.job, native=True, provider=d.PARENT, model="example-parent-model", effort="max")
        with patch.object(d, "prepare", return_value=job):
            report = d.tick(self.args)
        claim.assert_not_called()
        worker.assert_not_called()
        self.assertIsNone(report.get("results"))
        refused, = report["skipped"]
        self.assertEqual(refused["task"], "125/RS1.18")
        self.assertIn("no native consumer announced", refused["reason"])
        self.assertIn("--supervise", refused["fix"])
        # A fresh, eligible consumer announced first admits the same card.
        d.announce_consumer(self.args.state_dir, "supervisor", lane="test", model="example-parent-model")
        self.assertTrue(d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")["ready"])

    def test_a_stale_native_consumer_is_refused_and_names_the_restart(self):
        """#6472 item 1: a consumer whose process is gone cannot take the card — a restart between
        take and reply leaves a stale identity, and reserving behind it would publish orphaned work."""
        self.args.state_dir.mkdir(parents=True, exist_ok=True)
        with patch.object(d.modal, "runner_identity",
                          return_value=dict(pid=2 ** 22 + 7, started="0:1", host=d.modal._host())):
            d.announce_consumer(self.args.state_dir, "supervisor", lane="test", model="example-parent-model")
        ready = d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")
        self.assertFalse(ready["ready"])
        self.assertIn("is gone", ready["reason"])
        self.assertIn("restart the supervising session", ready["next_actor"])

    def test_a_native_consumer_busy_with_another_holder_is_refused(self):
        """#6472 item 1: a consumer already running another handoff is occupied; reserving a second
        card behind it would make a second writer."""
        self.args.state_dir.mkdir(parents=True, exist_ok=True)
        d.announce_consumer(self.args.state_dir, "supervisor", lane="test", model="example-parent-model",
                            holder="test-125-RS1.17-e1")
        ready = d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")
        self.assertFalse(ready["ready"])
        self.assertIn("is busy (test-125-RS1.17-e1)", ready["reason"])
        self.assertIn("second writer", ready["reason"])
        self.assertIn("wait for the busy consumer", ready["next_actor"])

    def test_a_native_consumer_of_another_model_is_refused(self):
        """#6472 item 1: a consumer that services another model is not eligible; the pass refuses the
        card rather than reserve a handoff the consumer cannot run."""
        self.args.state_dir.mkdir(parents=True, exist_ok=True)
        d.announce_consumer(self.args.state_dir, "supervisor", lane="test", model="gpt-6.3-astra")
        ready = d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")
        self.assertFalse(ready["ready"])
        self.assertIn("services the permitted model example-parent-model", ready["reason"])
        self.assertIn("gpt-6.3-astra", ready["reason"])
        # `*` is the supervising parent: it runs whatever model its lane's bindings name.
        d.announce_consumer(self.args.state_dir, "parent", lane="test", model=d.ANY_MODEL)
        self.assertTrue(d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")["ready"])

    def test_a_consumer_that_wakes_past_the_take_deadline_is_refused(self):
        """#6472 item 1/3: a 60-minute wake cadence cannot take a card the 10-minute take window
        bounds — the pass refuses it, and a consumer that wakes inside the window is admitted."""
        self.args.state_dir.mkdir(parents=True, exist_ok=True)
        d.announce_consumer(self.args.state_dir, "hourly", lane="test", model="example-parent-model",
                            next_wake=60)
        ready = d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")
        self.assertFalse(ready["ready"])
        self.assertIn("wakes inside the 10-minute take window", ready["reason"])
        d.announce_consumer(self.args.state_dir, "prompt", lane="test", model="example-parent-model",
                            next_wake=2)
        ready = d.native_readiness(self.args.state_dir, lane="test", model="example-parent-model")
        self.assertTrue(ready["ready"])
        self.assertEqual(ready["consumer"]["agent"], "prompt")

    def test_overlapping_native_wakes_leave_one_writer_and_one_delivery(self):
        """#6472 item 3: eight supervisors waking on one handoff take it once — `relay` links the
        author name into place atomically — and deliver once."""
        import threading

        job, _ = self.native_job()
        message = "COMMIT docs/a\nProof: test_a.py"
        d.announce_consumer(self.args.state_dir, "author", lane=self.spec.lane, model=job.model,
                            next_wake=30)
        writers, refused = [], []
        def take():
            try:
                writers.append(d.relay(self.args.state_dir, job.holder, "author"))
            except FileExistsError as exc:  # the loser of the atomic link
                refused.append(exc)
        threads = [threading.Thread(target=take) for _ in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual((len(writers), len(refused)), (1, 7))
        # While it works the consumer is busy with the card, so the next pass refuses a second one.
        busy = d.native_consumers(self.args.state_dir)["author"]
        self.assertEqual((busy["holder"], busy["next_wake"] is not None), (job.holder, True))
        d.relay(self.args.state_dir, job.holder, "author", message)
        self.assertNotIn("holder", d.native_consumers(self.args.state_dir)["author"])
        with self.assertRaises(FileExistsError):
            d.relay(self.args.state_dir, job.holder, "author", message)
        handoff, = d.native_handoffs(d.receipts(self.args.state_dir))
        self.assertEqual((handoff["state"], handoff["agent"]), ("replied", "author"))
        self.assertEqual(handoff["terminal_response"], "delivered")

    def test_a_take_that_wins_the_last_poll_before_the_deadline_is_honoured_once(self):
        """#6472 item 3: a take that wins just as the pre-take window closes is observed, not
        discarded — the wait re-reads the handoff under the take lock — and the handoff reads replied."""
        job = replace(self.job, native=True, provider="codex", model="gpt-6.3-astra", effort="high")
        state = self.args.state_dir
        prompt = state.parent / "late-take.txt"
        prompt.write_text("test prompt", encoding="utf-8")
        message = "COMMIT docs/a\nProof: test_a.py"
        take = {}

        def take_late(_):
            take.update(d.relay(state, job.holder, "author"))
            d.relay(state, job.holder, "author", message, attempt=take["native_attempt"])
        with patch.object(d.time, "sleep", side_effect=take_late):
            result = d.native_reply(job, state, prompt, state.parent, d.time.monotonic() + 30, worker_budget=0)
        self.assertEqual(result, message)
        handoff, = d.native_handoffs(d.receipts(state))
        self.assertEqual((handoff["state"], handoff["agent"]), ("replied", "author"))
        with self.assertRaises(FileExistsError):
            d.relay(state, job.holder, "author", message, attempt=take["native_attempt"])

    def test_supervise_announces_the_lane_consumer_and_refreshes_it_on_the_next_wake(self):
        """#6472 item 1: the command a supervising session runs to announce itself, so a producer can
        see a fresh, eligible consumer instead of guessing from elapsed time."""
        argv = ["task_dispatch.py", "--lane", "test", "--supervise", "example-parent-model",
                "--agent", "supervisor", "--next-wake", "5", "--state-dir", str(self.args.state_dir)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        entry = json.loads(out.getvalue())
        self.assertEqual((entry["lane"], entry["model"]), ("test", "example-parent-model"))
        self.assertTrue(entry["next_wake"])
        self.assertEqual(sorted(d.native_consumers(self.args.state_dir)), ["supervisor"])

    def test_a_grant_for_another_session_or_lane_is_named_for_its_owner(self):
        """#6472 item 3: a refusal must not be silent. The failed check names what moved for the authorized
        owner, and nothing on disk is rewritten to match."""
        permit = json.loads(json.dumps(self.permit)) | dict(authority=dict(digest="a" * 64, lane="other"))
        before = json.dumps(permit, sort_keys=True)
        report = dict(self.report, session="another-session", lane="alpha")
        err = io.StringIO()
        with patch.object(d, "validate_grant", authority_fixture_real_validate), contextlib.redirect_stderr(err):
            with self.assertRaisesRegex(ValueError, "need the lane's current approved assignment"):
                d.validate_grant(permit, report)
        said = err.getvalue()
        self.assertIn("session 'deploy' is not the dispatcher's 'another-session'", said)
        self.assertIn("assignment is for lane 'other', not 'alpha'", said)
        self.assertEqual(json.dumps(permit, sort_keys=True), before)

    def test_ledger_beside_receipts_is_not_an_attempt(self):
        """A lane's GLM ledger sits in the state root beside the receipts, whatever its file name."""
        job = replace(self.job, native=True, provider="codex", model="gpt-6.3-astra", effort="high")
        state = self.args.state_dir
        prompt = state.parent / "start.txt"
        prompt.write_text("test prompt")
        d.record(state, job, "RUNNING", prompt=str(prompt), dispatcher_pid=os.getpid())
        ledger = state / "plan-125-glm-ledger.json"
        attempt = d.modal.reserve(ledger, 10.0, 2.0, job.holder)
        d.modal.settle(ledger, attempt, 1.5, dict(input=1000, output=100))
        (state / "notes.json").write_text("[1, 2]")
        d.save(state / "passes" / "plan-125.json", dict(scope="plan-125", finished="2026-12-16T10:00:00+00:00", exit=0))
        self.assertEqual([r["holder"] for r in d.receipts(state)], [job.holder])
        argv = ["task_dispatch.py", "--status", "--state-dir", str(state)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        report = json.loads(out.getvalue())
        self.assertEqual((code, [r["holder"] for r in report["receipts"]], [p["scope"] for p in report["passes"]]),
                         (0, [job.holder], ["plan-125"]))
        self.assertEqual(d.relay(state, job.holder, "author")["instructions"], "test prompt")
        message = "COMMIT a\nProof: test_a.py"
        argv = ["task_dispatch.py", "--reply-native", job.holder, "--agent", "author", "--state-dir", str(state)]
        with patch("sys.argv", argv), patch("sys.stdin", io.StringIO(message)), \
                contextlib.redirect_stdout(io.StringIO()):
            code = d.main()
        self.assertEqual((code, prompt.with_name("answer.txt").read_text()), (0, message))

    def test_orchestrator_is_first_signature_and_not_a_lane_default(self):
        self.assertEqual(d.runner._extract_orchestrator(
            "**Orchestrator:** signing \x60first\x60. Dispatcher signing \x60second\x60."), "first")
        self.assertEqual(d.runner._extract_orchestrator(None), "all")

    def test_codex_preflight_binds_effort_and_claims(self):
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")]))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", {"session": "deploy"})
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

    def prepared(self, route):
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")]))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", {"session": "deploy"})
        self.stub(d.dev, "_dev_board")
        self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d, "remote_base", "a"*40)
        self.stub(d.runner, "load_card_spec", replace(self.spec, route=route))
        return self.stub(d, "command")

    def config(self, key="EXAMPLE_PROVIDER_KEY", **extra):
        path = self.args.base_dir / "codex-x.toml"
        body = ('model_provider = "example"\n[model_providers.example]\nbase_url = "http://127.0.0.1:9/v1"\n'
                f'env_key = "{key}"\n' + "".join(f'{k} = "{v}"\n' for k, v in extra.items()))
        path.write_text(body)
        path.chmod(0o600)
        return str(path)

    def test_native_routes_binding_is_exclusive_and_needs_no_astra(self):
        lookup = self.prepared("S")
        which = self.stub(d.shutil, "which")
        binding = {"transport": "native", "model": "example-parent-model", "effort": "max"}
        permit = dict(self.permit, routes={"S": binding})
        del permit["astra"]
        with self.assertRaisesRegex(ValueError, "--native-parent"):
            d.prepare("125/RS1.18", "START", permit, self.args)
        self.args.native_parent = True
        job = d.prepare("125/RS1.18", "START", permit, self.args)
        self.assertEqual((job.provider, job.model, job.effort, job.native),
                         (d.PARENT, "example-parent-model", "max", True))
        self.assertEqual(job.authority, d.proof_authority(permit, job.spec))
        self.assertNotEqual(job.authority, d.proof_authority(
            dict(permit, routes={"S": dict(binding, effort="high")}), job.spec))
        self.args.native_astra = "gpt-6.3-astra"
        with self.assertRaisesRegex(ValueError, "--native-parent"):
            d.prepare("125/RS1.18", "START", permit, self.args)
        which.assert_not_called()
        lookup.assert_not_called()
        for routes in ({"N": binding}, {"X": dict(binding, extra="x")}, {"S": dict(binding, model="a b")},
                       {"S": dict(binding, transport="other")}, {"X": dict(binding, transport="cli")}, []):
            with self.subTest(routes=routes), self.assertRaisesRegex(ValueError, "routes"):
                d.check_routes(dict(permit, routes=routes))
        with self.assertRaisesRegex(ValueError, "astra_transport"):
            d.check_routes(dict(permit, astra_transport={"N": "native"}))

    def test_cli_routes_binding_runs_codex_on_its_private_config_and_named_key(self):
        lookup = self.prepared("X")
        self.stub(d.shutil, "which", "/bin/codex")
        binding = {"transport": "cli", "model": "example-x-model", "effort": "high",
                   "codex_config": self.config(), "key_env": "EXAMPLE_PROVIDER_KEY"}
        permit = dict(self.permit, routes={"X": binding}, astra_transport="native")
        with patch.dict(d.os.environ, {"EXAMPLE_PROVIDER_KEY": ""}), \
                self.assertRaisesRegex(ValueError, "EXAMPLE_PROVIDER_KEY is not set"):
            d.prepare("125/RS1.18", "START", permit, self.args)
        with patch.dict(d.os.environ, {"EXAMPLE_PROVIDER_KEY": "sentinel"}):
            job = d.prepare("125/RS1.18", "START", permit, self.args)
            self.assertEqual((job.provider, job.model, job.effort, job.native, job.codex_config, job.key_env),
                             ("codex", "example-x-model", "high", False, binding["codex_config"],
                              "EXAMPLE_PROVIDER_KEY"))
            self.assertNotIn("sentinel", json.dumps(d.record(self.args.state_dir, job, "CLAIMED")))
            for bad in (dict(binding, codex_config=self.config(experimental_bearer_token="inline")),
                        dict(binding, key_env="OTHER_KEY"), dict(binding, codex_config="relative.toml")):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    d.prepare("125/RS1.18", "START", dict(permit, routes={"X": bad}), self.args)
            Path(self.config()).chmod(0o644)
            with self.assertRaisesRegex(ValueError, "private"):
                d.prepare("125/RS1.18", "START", permit, self.args)
        lookup.assert_not_called()

    def test_status_and_preview_name_waiting_native_handoffs(self):
        job = replace(self.job, native=True, provider=d.PARENT, model="example-parent-model", effort="max")
        state = self.args.state_dir
        d.record(state, job, "RUNNING", prompt=str(state / "start.txt"), dispatcher_pid=1)
        waiting, = d.waiting_native(d.receipts(state))
        self.assertEqual((waiting["holder"], waiting["provider"], waiting["effort"]), (job.holder, "parent", "max"))
        d.record(state, job, "RUNNING", native_agent="author")
        self.assertEqual(d.waiting_native(d.receipts(state)), [])

    def test_parent_acknowledgement_names_its_route_model_and_effort(self):
        posts = []
        self.stub(d, "reservation", (SimpleNamespace(workspace=None), None))
        self.stub(d.dev, "_dev_dispatcher", {"session": "deploy"})
        self.stub(d.dev, "_dev_reservation_message_id", "7")
        self.stub(d.dev, "_dev_post", side_effect=lambda *a, **kw: posts.append(a[5]) or
                  SimpleNamespace(needed=lambda: False))
        job = replace(self.job, provider=d.PARENT, model="example-parent-model", effort="max", native=True)
        d.acknowledge(job, "a"*40)
        d.acknowledge(replace(self.job, provider="codex", model="gpt-6.3-astra", native=True), "a"*40)
        self.assertEqual(posts[0], f"chat: parent-native:{job.holder}\nbase: {'a'*40}\n"
                                   "model: example-parent-model\neffort: max")
        self.assertTrue(posts[1].startswith(f"chat: astra-native:{job.holder}\n"))
        self.assertNotIn("effort", posts[1])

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

    def closed_producer(self, *, ancestor, merge=None):
        """Plan 66's board is closed (its plan completed) but still holds the MERGED evidence of CC-1, whose tick
        never reached main. The board reader behaves as the real one: open boards only, unless asked."""
        landed = "a" * 40
        dep = SimpleNamespace(task_id="CC-1", progress=f"[x] merged {landed}; READY-PROOF ready; proof run; claims left: none")
        ctx = self.upstream("Plan 66 CC-1", dep)

        def board(source, *, allow_closed=False, **_):
            if not allow_closed:
                raise ValueError("the plan board is closed")
            return {"state": "closed"}

        self.stub(d.dev, "_dev_board", side_effect=board)
        merged = self.stub(d.dev, "_dev_dependency_merge", side_effect=merge or (lambda *a: ((self.spec.repo, landed),)))
        self.stub(d.dev, "_dev_dependency_ancestor", ancestor)
        return ctx, landed, merged

    def test_a_closed_producer_board_is_still_the_evidence_of_a_landed_dependency(self):
        ctx, landed, merged = self.closed_producer(ancestor=True)
        d.check_upstream(ctx, self.spec, "b" * 40)  # ready, claim and prepare read the same closed board
        merged.assert_called_once()

    def test_a_closed_producer_board_never_waives_the_consumer_base_or_the_proof(self):
        ctx, landed, _ = self.closed_producer(ancestor=False)
        with self.assertRaisesRegex(ValueError, "Plan 66 CC-1: integrate"):
            d.check_upstream(ctx, self.spec, "c" * 40)  # the landing is not in the consumer's base
        ctx, _, _ = self.closed_producer(ancestor=True, merge=lambda *a: (_ for _ in ()).throw(
            ValueError("no commit, MERGED post or proof agrees")))
        with self.assertRaisesRegex(ValueError, "unverified dependency Plan 66 CC-1: no commit"):
            d.check_upstream(ctx, self.spec, "b" * 40)  # absent commit or invalid proof still refuses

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
                  f"(READY-PROOF ready), {also}claims left: none, branch retained at {merge}"], "test",
                  (None, None)))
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


    def test_remote_base_names_the_clone_and_base_dir_of_a_missing_base_clone(self):
        """A pass whose `--base-dir` holds no clone of the card's repository names the path it looked
        at and says to pass `--base-dir` (20 Dec 2026: a lane whose supervisor passed none stopped with
        no word of the directory it used)."""
        clone = self.args.base_dir / "base" / "astrid-dev"
        with self.assertRaises(ValueError) as raised:
            d.remote_base(clone, self.spec)
        self.assertEqual(d.reason(raised.exception),
                         f"missing or incorrect base clone for {self.spec.repo}: {clone}; "
                         "pass --base-dir <directory holding its clone>")
        # The runner's own refusal, which a receipt records in place of the exception's type, names
        # the path the same way.
        with self.assertRaises(ValueError) as raised:
            d.runner.check_base_repo(clone, self.spec.repo)
        self.assertEqual(d.reason(raised.exception),
                         f"base clone of {self.spec.repo} not found: {clone} does not exist; "
                         "pass --base-dir <directory holding a clone of astrid-dev>")
        # Retries and start_tip passes call remote_task_tip before remote_base; a missing base
        # clone must produce the same path-and-flag refusal instead of raw FileNotFoundError.
        with self.assertRaises(ValueError) as raised:
            d.remote_task_tip(clone, self.spec)
        self.assertEqual(d.reason(raised.exception),
                         f"missing or incorrect base clone for {self.spec.repo}: {clone}; "
                         "pass --base-dir <directory holding its clone>")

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

    def test_ember_route_switches_at_the_free_window_cutoff(self):
        clock = self.stub(d, "datetime")
        clock.side_effect = datetime
        clock.now.return_value = datetime(2026, 12, 16, 6, 30, tzinfo=timezone.utc)
        self.assertEqual(d.ember_route(3600), ("muse", d.runner.DEFAULT_MODEL, None))
        clock.now.return_value = datetime(2026, 12, 16, 7, 20, tzinfo=timezone.utc)
        self.assertEqual(d.ember_route(), (d.DEEPSEEK_FLASH_PROVIDER,
                                           d.modal.MANAGED_DEEPSEEK_MODEL, None))

    def test_managed_n_uses_versioned_omp_even_without_ember_and_refuses_substitution(self):
        self.prepared("N")
        self.stub(d.shutil, "which", "/bin/omp")
        self.stub(d, "ember_route", side_effect=AssertionError)
        n = dict(model=d.modal.MANAGED_DEEPSEEK_MODEL, effort="default", transport="cli")
        permit = dict(self.permit, managed_profile="modal-v1", deepseek_ceiling=50, routes={"N": n})
        del permit["astra"]
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "fixture"}):
            job = d.prepare("125/RS1.18", "START", permit, self.args)
            self.assertEqual((job.provider, job.model, job.modal_binding["ceiling"]),
                             ("deepseek-flash", n["model"], 50))
            self.assertFalse(job.native)
            row = d.record(self.args.state_dir, job, "CLAIMED")
            d.check_managed_receipt(permit, job.spec, row)
            for other in (dict(row, provider="muse"), dict(row, transport="native"),
                          dict(row, model="unversioned")):
                with self.assertRaisesRegex(ValueError, "managed route changed"):
                    d.check_managed_receipt(permit, job.spec, other)
            with self.assertRaisesRegex(ValueError, "profile changed"):
                d.check_managed_receipt(self.permit, job.spec, row)
            with self.assertRaisesRegex(ValueError, "unsupported managed"):
                d.route_binding(permit, "T")
            with self.assertRaisesRegex(ValueError, "deepseek_ceiling"):
                d.prepare("125/RS1.18", "START", dict(permit, deepseek_ceiling=None), self.args)
            for bad in (dict(permit, managed_profile="unknown"), dict(permit, managed_profile=None),
                        dict(permit, astra_transport="cli"), dict(permit, astra="gpt-6-astra"),
                        dict(permit, routes={"N": dict(n, model="unversioned")}),
                        dict(permit, routes={"S": dict(d.MANAGED_ASTRA, effort="xhigh")})):
                with self.assertRaises(ValueError):
                    d.prepare("125/RS1.18", "EMBER", bad, self.args)
            for card in ("R", "RS1", "RS2a"):
                with self.assertRaisesRegex(ValueError, "independent aws/us.openai.gpt-6.3-astra high"):
                    d.prepare("125/" + card, "START", permit, self.args)

    def test_managed_x_requires_supervisor_and_omp_on_the_host(self):
        self.prepared("X")
        binding = dict(d.MANAGED_XHARD, model="fixture-x")
        permit = dict(self.permit, managed_profile="modal-v1", routes={"X": binding})
        del permit["astra"]
        with self.assertRaisesRegex(ValueError, "managed routes must match"):
            d.prepare("125/RS1.18", "START", permit, self.args)
        binding["model"] = d.MANAGED_XHARD["model"]
        with self.assertRaisesRegex(ValueError, "--native-parent"):
            d.prepare("125/RS1.18", "START", permit, self.args)
        self.args.native_parent = True
        self.stub(d.shutil, "which")
        with self.assertRaisesRegex(ValueError, "requires omp"):
            d.prepare("125/RS1.18", "START", permit, self.args)

    def test_n_card_before_cutoff_prepares_muse_and_after_it_deepseek(self):
        self.prepared("N")
        self.stub(d.shutil, "which", "/bin/worker")
        self.stub(d, "free_window")  # Window open: Muse Ember.
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.provider, job.model, job.effort),
                         ("muse", d.runner.DEFAULT_MODEL, None))
        self.assertIsNone(job.modal_binding)
        self.stub(d, "free_window",
                  side_effect=ValueError("Ember free window exhausted, new owner decision required"))
        permit = dict(self.permit, deepseek_ceiling=50)
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        self.assertEqual((job.provider, job.model, job.effort),
                         (d.DEEPSEEK_FLASH_PROVIDER, d.modal.MANAGED_DEEPSEEK_MODEL, None))
        self.assertEqual(job.modal_binding["ceiling"], 50.0)
        self.assertTrue(job.modal_binding["ledger"].endswith("deepseek-flash-ledger.json"))
        self.assertNotIn("sentinel", json.dumps(job.modal_binding))

    def test_deepseek_override_is_card_scoped_and_requires_exact_authority_fields(self):
        self.prepared("N")
        self.stub(d.shutil, "which", "/bin/worker")
        self.stub(d, "free_window", side_effect=ValueError("window closed"))
        card = dict(self.permit["cards"]["125/RS1.18"])
        permit = dict(self.permit, deepseek_ceiling=50, cards={"125/RS1.18": card})
        valid = {"attempts": ["attempt-1", "attempt-2"], "authority": "owner-message-123"}
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            card["uncertain_override"] = valid
            job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
            self.assertEqual(job.modal_binding["uncertain_override"], valid)
            for invalid in ({"attempts": [], "authority": "owner"},
                            {"attempts": ["a", "a"], "authority": "owner"},
                            {"attempts": ["a"], "authority": " "},
                            {"attempts": ["a"], "authority": "owner", "extra": True}):
                with self.subTest(invalid=invalid):
                    card["uncertain_override"] = invalid
                    with self.assertRaisesRegex(ValueError, "uncertain_override"):
                        d.prepare("125/RS1.18", "EMBER", permit, self.args)

    def test_deepseek_route_without_token_or_ceiling_fails_closed(self):
        self.prepared("N")
        self.stub(d.shutil, "which", "/bin/omp")
        self.stub(d, "free_window",
                  side_effect=ValueError("Ember free window exhausted, new owner decision required"))
        permit = dict(self.permit, deepseek_ceiling=50)
        with patch.dict(d.os.environ):
            d.os.environ.pop("MODAL_PROXY_TOKEN", None)
            with self.assertRaisesRegex(ValueError, "MODAL_PROXY_TOKEN must be set for the DeepSeek Flash route"):
                d.prepare("125/RS1.18", "EMBER", permit, self.args)
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            with self.assertRaisesRegex(ValueError, "deepseek_ceiling"):
                d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_deepseek_non_finite_ceiling_or_reserve_fails_closed(self):
        self.prepared("N")
        self.stub(d.shutil, "which", "/bin/omp")
        self.stub(d, "free_window",
                  side_effect=ValueError("Ember free window exhausted, new owner decision required"))
        env = {"MODAL_PROXY_TOKEN": "sentinel"}
        # json.loads accepts NaN/Infinity, so a permit can carry them as floats.
        for permit in (dict(self.permit, deepseek_ceiling=float("nan")),
                       dict(self.permit, deepseek_ceiling=float("inf")),
                       dict(self.permit, deepseek_ceiling=json.loads("NaN")),
                       dict(self.permit, deepseek_ceiling=50, deepseek_reserve=float("nan")),
                       dict(self.permit, deepseek_ceiling=50, deepseek_reserve=float("-inf"))):
            with self.subTest(permit={k: permit[k] for k in permit if k.startswith("deepseek")}):
                with patch.dict(d.os.environ, env):
                    with self.assertRaisesRegex(ValueError, "finite"):
                        d.prepare("125/RS1.18", "EMBER", permit, self.args)

    def test_deepseek_route_without_endpoint_fails_in_prepare(self):
        self.prepared("N")
        self.stub(d.shutil, "which", "/bin/omp")
        self.stub(d, "free_window",
                  side_effect=ValueError("Ember free window exhausted, new owner decision required"))
        permit = dict(self.permit, deepseek_ceiling=50)
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            self.stub(d.modal, "default_base_url", None)
            with self.assertRaisesRegex(ValueError, "missing catalog endpoint for the DeepSeek Flash route"):
                d.prepare("125/RS1.18", "EMBER", permit, self.args)

    def test_deepseek_route_without_omp_names_omp(self):
        self.prepared("N")
        self.stub(d.shutil, "which", None)
        self.stub(d, "free_window",
                  side_effect=ValueError("Ember free window exhausted, new owner decision required"))
        permit = dict(self.permit, deepseek_ceiling=50)
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            with self.assertRaises(ValueError) as caught:
                d.prepare("125/RS1.18", "EMBER", permit, self.args)
        self.assertIn("omp is unavailable", str(caught.exception))
        self.assertNotIn("deepseek-flash is unavailable", str(caught.exception))

    def test_glm_bound_x_card_is_unchanged_after_the_cutoff(self):
        self.prepared("X")
        self.stub(d.shutil, "which", "/bin/codex")
        self.stub(d, "free_window",
                  side_effect=ValueError("Ember free window exhausted, new owner decision required"))
        binding = {"transport": "cli", "model": "example-x-model", "effort": "high",
                   "codex_config": self.config(), "key_env": "EXAMPLE_PROVIDER_KEY"}
        permit = dict(self.permit, routes={"X": binding}, astra_transport="native",
                      deepseek_ceiling=50)
        with patch.dict(d.os.environ, {"EXAMPLE_PROVIDER_KEY": "sentinel", "MODAL_PROXY_TOKEN": "s"}):
            job = d.prepare("125/RS1.18", "START", permit, self.args)
        self.assertEqual((job.provider, job.model, job.effort, job.codex_config),
                         ("codex", "example-x-model", "high", binding["codex_config"]))
        self.assertIsNone(job.modal_binding)

    def test_ember_budget_includes_worker_timeout(self):
        clock = self.stub(d, "datetime")
        clock.side_effect = datetime
        clock.now.return_value = datetime(2026, 12, 16, 7, 20, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "free window"):
            d.free_window()
        clock.now.return_value = datetime(2026, 12, 16, 6, 30, tzinfo=timezone.utc)
        d.free_window(3600)
        with self.assertRaisesRegex(ValueError, "free window"):
            d.free_window(7200)

    def test_preflight_then_one_pass_and_no_repeat_on_stale_queue(self):
        self.permit["brief_sha256"] = self.report["brief_sha256"] = hashlib.sha256(b"").hexdigest()
        self.args.execute.write_text(json.dumps(self.permit))
        self.stub(d, "rest", {"content": ""})
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d, "prepare", self.job)
        claim = self.stub(d, "claim", "progress-url")
        self.stub(d, "check_holder")
        worker = self.stub(d.runner, "run_card", {"status": "READY-PROOF", "run_id": 45})
        self.args.preflight, self.args.execute = self.args.execute, None
        entry = d.tick(self.args)["prepared"][0]
        self.assertEqual(entry["card"], "RS1.18")
        self.assertEqual(entry["paths"], list(self.job.paths))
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

    # Gap: a moved main between the lane's pull and its pass. Refresh only a clean dedicated main.

    def controller(self):
        """A dedicated controller clone of a bare origin, as the dispatcher reads it."""
        home = self.args.base_dir
        origin, ctl, other = home / "origin.git", home / "controller", home / "other"
        run = lambda *a, cwd=home: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True,
                                                  text=True).stdout.strip()
        run("init", "-q", "--bare", "-b", "main", str(origin))
        run("clone", "-q", str(origin), str(other))
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid")):
            run("config", key, value, cwd=other)
        run("commit", "-q", "--allow-empty", "-m", "start", cwd=other)
        run("push", "-q", "origin", "HEAD:main", cwd=other)
        run("clone", "-q", str(origin), str(ctl))
        for key, value in (("user.name", "Test"), ("user.email", "test@example.invalid")):
            run("config", key, value, cwd=ctl)
        root = patch.object(d, "ROOT", ctl)
        root.start()
        self.addCleanup(root.stop)
        self.stub(d, "repository_identity", d.runner.RECORDS_PROOF_REPO)
        self.stub(d.dev, "_dev_remote_tip", side_effect=lambda repo, branch: run("rev-parse", branch, cwd=origin))
        environ = patch.dict(d.os.environ)
        environ.start()
        self.addCleanup(environ.stop)
        d.os.environ.pop(d.REPOSITORY_ENV, None)
        d.os.environ.pop(d.REFRESH_ENV, None)
        d.os.environ.pop(d.REFRESH_AUTHORITY_ENV, None)
        execs = self.stub(d.os, "execve", side_effect=SystemExit("re-executed"))

        def land(message="landing"):
            run("commit", "-q", "--allow-empty", "-m", message, cwd=other)
            run("push", "-q", "origin", "HEAD:main", cwd=other)
            return run("rev-parse", "HEAD", cwd=other)

        return SimpleNamespace(ctl=ctl, run=run, land=land, execs=execs,
                               head=lambda: run("rev-parse", "HEAD", cwd=ctl))

    def test_a_failed_pin_install_stops_the_fast_forward_before_reexec(self):
        c = self.controller()
        c.land("pin bump")
        self.stub(d, "otto_pin_problem", "Otto stale")
        install = self.stub(d, "install_pinned_otto", "env/otto-setup.sh exited 23")
        with self.assertRaisesRegex(ValueError, "otto-setup.sh exited 23"), contextlib.redirect_stderr(io.StringIO()):
            d.current_or_refresh(FINGERPRINT)
        install.assert_called_once_with()
        c.execs.assert_not_called()

    def test_clean_controller_behind_main_fast_forwards_and_reruns_the_same_command(self):
        c = self.controller()
        c.land("sibling landing")
        tip = c.land("progress PR")
        with self.assertRaisesRegex(SystemExit, "re-executed"):
            d.current_or_refresh(FINGERPRINT)
        self.assertEqual(c.head(), tip)
        (path, argv, env), _ = c.execs.call_args
        self.assertEqual((path, argv[0]), (sys.executable, sys.executable))
        self.assertEqual(argv[1:], sys.orig_argv[1:])
        self.assertEqual(env[d.REFRESH_ENV], "1")
        # The rerun refuses an assignment whose rights changed in between.
        self.assertEqual(env[d.REFRESH_AUTHORITY_ENV], FINGERPRINT)
        d.current()  # The rerun finds the checkout at main.
        c.execs.reset_mock()
        d.current_or_refresh(FINGERPRINT)
        c.execs.assert_not_called()

    def test_refresh_is_bounded_across_reruns(self):
        c = self.controller()
        before = c.head()
        c.land()
        # The last refresh a command may make re-runs it once more, carrying the next count.
        d.os.environ[d.REFRESH_ENV] = str(d.REFRESH_LIMIT - 1)
        with self.assertRaises(SystemExit):
            d.current_or_refresh(FINGERPRINT)
        self.assertEqual(c.execs.call_args[0][2][d.REFRESH_ENV], str(d.REFRESH_LIMIT))
        c.run("reset", "-q", "--hard", before, cwd=c.ctl)
        c.execs.reset_mock()
        d.os.environ[d.REFRESH_ENV] = str(d.REFRESH_LIMIT)
        with self.assertRaisesRegex(d.RefreshDeferred, "kept moving across "
                                                      f"{d.REFRESH_LIMIT} controller refreshes, retry next pass"):
            d.current_or_refresh(FINGERPRINT)
        self.assertEqual(c.head(), before)
        c.execs.assert_not_called()
        # A count that is not a number counts as none: the checkout refreshes. A pass warns once,
        # where it first reads its count; this read, before a fast-forward, is quiet.
        d.os.environ[d.REFRESH_ENV] = "x"
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            d.current_or_refresh(FINGERPRINT)
        rerun, = err.getvalue().splitlines()
        self.assertTrue(rerun.endswith(f", rerunning (1/{d.REFRESH_LIMIT})"), rerun)
        self.assertEqual(c.execs.call_args[0][2][d.REFRESH_ENV], "1")
        d.current()  # The rerun finds the checkout at main.

    def test_a_pass_may_fast_forward_its_own_checkout_only_once(self):
        """A `--native-parent` pass that fast-forwarded twice wedged 14m50s and dispatched zero X rows,
        each rerun re-walking the board from scratch: the bound is one re-run, and the pass that would
        make a second defers to its scheduler instead (RM#22/8174339710)."""
        c = self.controller()
        before = c.head()
        c.land("main moved")
        d.os.environ.pop(d.REFRESH_ENV, None)
        with self.assertRaises(SystemExit):  # the first refresh re-runs the command, count 1
            d.current_or_refresh(FINGERPRINT)
        self.assertEqual(c.execs.call_args[0][2][d.REFRESH_ENV], "1")
        c.run("reset", "-q", "--hard", before, cwd=c.ctl)
        c.execs.reset_mock()
        d.os.environ[d.REFRESH_ENV] = "1"  # the rerun: this one defers instead of a second re-run
        with self.assertRaisesRegex(d.RefreshDeferred, "retry next pass"):
            d.current_or_refresh(FINGERPRINT)
        self.assertEqual(c.head(), before)
        c.execs.assert_not_called()

    def test_a_pass_that_cannot_catch_up_defers_to_the_next_pass(self):
        """Timeline Fit, 16 Dec 2026: a self fast-forward must never leave a lane paused. A main that
        kept moving through every refresh is no failed pass: nothing was claimed, and the pass exits
        0 as deferred, leaving the last complete pass record for the scheduler to read."""
        c = self.controller()
        before = c.head()
        c.land("first landing")
        c.land("second landing")
        d.os.environ[d.REFRESH_ENV] = str(d.REFRESH_LIMIT)
        d.os.environ[d.REFRESH_AUTHORITY_ENV] = self.live.grant(self.args)["authority"]["digest"]
        last = dict(scope="lane-tf", finished="2026-12-16T19:16:00+00:00", exit=0)
        receipt = self.args.state_dir / "passes" / "lane-tf.json"
        receipt.parent.mkdir(parents=True)
        receipt.write_text(json.dumps(last))
        argv = ["task_dispatch.py", "--lane", "tf", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        self.assertEqual((code, json.loads(out.getvalue())), (0, {
            "deferred": f"main kept moving across {d.REFRESH_LIMIT} controller refreshes, retry next pass",
            "controller": {"head": before, "refreshed": d.REFRESH_LIMIT}}))
        self.assertEqual(json.loads(receipt.read_text()), last)
        self.assertEqual(c.head(), before)
        c.execs.assert_not_called()
        # The scheduler's own pull clears it: the same command then passes its refresh check.
        c.run("fetch", "-q", "origin", cwd=c.ctl)
        c.run("merge", "-q", "--ff-only", "origin/main", cwd=c.ctl)
        d.os.environ.pop(d.REFRESH_ENV)
        d.current_or_refresh(self.live.grant(self.args)["authority"]["digest"])
        c.execs.assert_not_called()

    def test_a_detached_pass_that_defers_leaves_the_last_complete_pass_record(self):
        """A detached pass names itself in its pass record when it is admitted. One that then defers wrote no
        result: its name goes again, a pass the record already named stays, and `--status` does not report
        the deferring pass as if it had died."""
        c = self.controller()
        before = c.head()
        c.land("first landing")
        elsewhere = dict(d.modal.runner_identity(), host="elsewhere")
        last = dict(scope="lane-tf", finished="2026-12-16T19:16:00+00:00", exit=0, detached=[elsewhere])
        receipt = self.args.state_dir / "passes" / "lane-tf.json"
        receipt.parent.mkdir(parents=True)
        receipt.write_text(json.dumps(last))
        argv = ["task_dispatch.py", "--lane", "tf", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir), "--detached"]
        env = {d.REFRESH_ENV: str(d.REFRESH_LIMIT),
               d.REFRESH_AUTHORITY_ENV: self.live.grant(self.args)["authority"]["digest"]}
        out = io.StringIO()
        with patch.dict(d.os.environ, env), patch("sys.argv", argv), contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        self.assertIn("deferred", json.loads(out.getvalue()))
        self.assertEqual(json.loads(receipt.read_text()), last)
        self.assertEqual(d.detached_passes(receipt.parent), [dict(elsewhere, scope="lane-tf", state="unknown")])
        self.assertEqual(c.head(), before)

    def test_a_main_that_keeps_moving_defers_three_times_then_admits_on_the_last_good_base(self):
        """#6467: a command that spent its `REFRESH_LIMIT` refreshes defers. Its next pass starts counting
        again, so a main that outran every pass had nothing start for as long as it moved. `DEFER_LIMIT`
        passes may defer; the next admits on the checkout it has, naming that last-good base, and the run of
        deferrals starts over — so deferring is bounded and never unbounded."""
        c = self.controller()
        moved, before = c.land("first landing"), c.head()
        self.assertNotEqual(before, moved)  # The checkout the pass reads is behind main.
        d.os.environ[d.REFRESH_ENV] = str(d.REFRESH_LIMIT)
        target = d.pass_record(self.args)
        for count in (1, 2):
            with self.assertRaises(d.RefreshDeferred):
                d.admit_or_defer(self.args, FINGERPRINT)
            self.assertEqual(d.deferrals(target), count)
            self.assertIn(f"kept moving across {d.REFRESH_LIMIT} controller refreshes", json.loads(
                d.deferrals_path(target).read_text())["reason"])
        self.assertEqual(d.admit_or_defer(self.args, FINGERPRINT),
                         f"admitted on {before[:12]} after 3 deferred passes: "
                         f"main kept moving across {d.REFRESH_LIMIT} controller refreshes, retry next pass")
        self.assertEqual((d.deferrals(target), c.head(), c.execs.call_count), (0, before, 0))
        # The scheduler's own pull makes the checkout current, and a pass that runs clears the count.
        c.run("fetch", "-q", "origin", cwd=c.ctl)
        c.run("merge", "-q", "--ff-only", "origin/main", cwd=c.ctl)
        d.os.environ.pop(d.REFRESH_ENV)
        d.save(d.deferrals_path(target), dict(deferred=2, reason="", since=""))
        self.assertIsNone(d.admit_or_defer(self.args, FINGERPRINT))
        self.assertEqual(d.deferrals(target), 2)
        self.stub(d, "queue", dict(self.report, candidates=[]))
        d.tick(self.args)
        self.assertEqual(d.deferrals(target), 0)

    def test_late_main_moves_survive_early_success_native_preflight_and_contention(self):
        target = d.pass_record(self.args)
        check = self.stub(d, "current_or_refresh")
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(self.report))
        self.stub(d, "prepare", self.job)
        self.stub(d, "command", "a" * 40)
        claim = self.stub(d, "claim")

        def launch(*args, **kwargs):
            with (self.args.state_dir / "admission.lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return "started"

        self.stub(d, "run_one", side_effect=launch)
        for count in (1, 2):
            check.side_effect = [None, d.RefreshDeferred("moved after prepare")]
            with self.assertRaises(d.RefreshDeferred):
                d.tick(self.args)
            self.assertEqual(d.deferrals(target), count)
            claim.assert_not_called()
            check.side_effect = None
            with patch.object(d, "queue", return_value=dict(self.report, candidates=[])):
                d.tick(SimpleNamespace(**vars(self.args), native_parent=True))
                preview = SimpleNamespace(**dict(vars(self.args), preflight=self.args.execute, execute=None))
                with patch.object(d, "recover_runners") as recover:
                    d.tick(preview)
                    recover.assert_not_called()
                check.side_effect = d.RefreshDeferred("preflight")
                with self.assertRaises(d.RefreshDeferred):
                    d.tick(preview)
            with (self.args.state_dir / "admission.lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                with self.assertRaises(d.AdmissionBusy):
                    d.tick(self.args)
            self.assertEqual(d.deferrals(target), count)
        check.side_effect = [None, d.RefreshDeferred("moved after prepare")]
        report = d.tick(self.args)
        self.assertIn("after 3 deferred passes", report["stale_controller"])
        self.assertEqual(report["results"], ["started"])
        claim.assert_called_once()
        self.assertEqual(d.deferrals(target), 0)

    def test_last_good_never_crosses_a_divergence_or_changes_to_lane_authority(self):
        c = self.controller()
        c.land()
        c.run("commit", "-q", "--allow-empty", "-m", "diverged", cwd=c.ctl)
        d.os.environ[d.REFRESH_ENV] = str(d.REFRESH_LIMIT)
        with self.assertRaises(ValueError):
            d.current_or_refresh(FINGERPRINT)
        self.stub(d, "scope", (None, "brief", {}))
        self.stub(d.dev, "_dev_lane_limits", ([125, 91], None, None, None))
        self.stub(d, "load_workspace")
        self.stub(d.dev, "_dev_split_active_plans", ([125, 91], []))
        self.stub(d, "context", SimpleNamespace(release=18))
        roots = {"releases": Path("releases"), "projects": Path("plans")}
        self.stub(d, "get_workspace", SimpleNamespace(relative_path=roots.__getitem__))
        (c.ctl / "releases").mkdir()
        (c.ctl / "releases" / "18.md").write_text("")
        cap = self.stub(d.dev, "_dev_account_cap")
        self.assertTrue(d.unrelated_landings(self.args, ["plans/35-other/tasks.md"]))
        with patch.dict(roots, projects=Path("custom/records")):
            self.assertTrue(d.unrelated_landings(self.args, ["custom/records/35-other/tasks.md"]))
            self.assertFalse(d.unrelated_landings(self.args, ["plans/35-other/tasks.md"]))
        cap.return_value = 10
        self.assertFalse(d.unrelated_landings(self.args, ["plans/35-other/tasks.md"]))
        cap.return_value = None
        self.stub(d.dev, "_dev_task_row")
        self.stub(d.dev, "_dev_dependencies", side_effect=lambda *a, cross_plan: cross_plan.append((35, None)))
        self.assertFalse(d.unrelated_landings(self.args, ["plans/35-other/tasks.md"], [self.job]))
        for path in ("plans/91-sibling/tasks.md", "releases/18.md", "otto.toml", "scripts/task_dispatch.py"):
            with patch.object(d, "current_or_refresh", side_effect=d.RefreshDeferred("moving", [path])):
                with self.assertRaises(d.RefreshDeferred):
                    d.admit_or_defer(self.args, FINGERPRINT)
            self.assertEqual(d.deferrals(d.pass_record(self.args)), 0)

    def test_early_last_good_rechecks_before_claim_without_counting_twice(self):
        check = self.stub(d, "current_or_refresh")
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(self.report))
        self.stub(d, "prepare", self.job)
        self.stub(d, "command", "a" * 40)
        claim = self.stub(d, "claim")
        self.stub(d, "run_one", "started")
        target = d.pass_record(self.args)
        moved = d.RefreshDeferred("moving")
        for late in (d.RefreshDeferred("pause", ["releases/18.md"]), moved):
            d.save(d.deferrals_path(target), dict(deferred=2))
            check.side_effect = [moved, late]
            if late.changed:
                with self.assertRaises(d.RefreshDeferred):
                    d.tick(self.args)
                claim.assert_not_called()
            else:
                self.assertEqual(d.tick(self.args)["results"], ["started"])
                claim.assert_called_once()
            self.assertEqual(d.deferrals(target), 0)

    def test_last_good_never_publishes_an_acceptance(self):
        self.permit["cards"]["125/RS1.18"]["accept_sha"] = "c" * 40
        self.args.execute.write_text(json.dumps(self.permit))
        self.stub(d, "admit_or_defer", "last-good")
        self.stub(d, "queue", self.report)
        accept = self.stub(d, "integrate_ready")
        with self.assertRaisesRegex(d.RefreshDeferred, "current controller"):
            d.tick(self.args)
        accept.assert_not_called()

    def test_only_the_matching_kernel_flock_can_identify_a_busy_pass(self):
        with self.args.execute.open() as lock:
            stat = os.fstat(lock.fileno())
            dev = f"{os.major(stat.st_dev):02x}:{os.minor(stat.st_dev):02x}"
            rows = (f"1: FLOCK ADVISORY WRITE 123 {dev}:{stat.st_ino + 1} 0 EOF\n"
                    f"2: FLOCK ADVISORY WRITE 456 {dev}:{stat.st_ino} 0 EOF")
            with patch.object(Path, "read_text", return_value=rows), \
                    patch.object(d.fcntl, "flock", side_effect=BlockingIOError), \
                    self.assertRaises(d.AdmissionBusy) as caught:
                d.try_lock(lock)
            self.assertEqual(caught.exception.args, (456,))
            with patch.object(Path, "read_text", side_effect=FileNotFoundError):
                self.assertIsNone(d.lock_holder(lock))

    def test_a_pass_that_has_deferred_three_times_admits_and_names_its_last_good_base(self):
        """The pass itself admits once its scope has deferred `DEFER_LIMIT` times (#6467): it runs on the
        checkout it has and reports that base as `stale_controller`, in its result and its record. Every
        permit, brief, lane, review, cost and one-writer check is unchanged."""
        c = self.controller()
        moved, before = c.land("first landing"), c.head()
        self.assertNotEqual(before, moved)  # The checkout the pass runs on is behind main.
        d.os.environ[d.REFRESH_ENV] = str(d.REFRESH_LIMIT)
        d.os.environ[d.REFRESH_AUTHORITY_ENV] = self.live.grant(self.args)["authority"]["digest"]
        target = d.pass_record(self.args)
        d.save(d.deferrals_path(target), dict(deferred=2, reason="main kept moving", since="2026-12-27T00:00:00Z"))
        self.report["candidates"] = []
        self.stub(d, "queue", self.report)
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = d.main()
        report = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(report["stale_controller"],
                         f"admitted on {before[:12]} after 3 deferred passes: "
                         f"main kept moving across {d.REFRESH_LIMIT} controller refreshes, retry next pass")
        self.assertEqual(json.loads(target.read_text())["stale_controller"], report["stale_controller"])
        self.assertEqual(d.deferrals(target), 0)
        self.assertEqual(err.getvalue().splitlines()[0],
                         f"STALE plan-125: {report['stale_controller']}")
        self.assertEqual((c.head(), c.execs.call_count), (before, 0))

    def test_a_pass_that_writes_its_result_keeps_the_detached_passes_that_do_not_read_gone(self):
        """A result replaces a pass record's result and keeps naming each detached pass that still runs or
        cannot be judged from this host. One that reads `gone` goes with it: the writing pass was admitted
        after that pass died, so it has reconciled that pass's receipts."""
        alive = d.modal.runner_identity()
        gone, elsewhere = dict(alive, started="0"), dict(alive, host="elsewhere")
        record = self.args.state_dir / "passes" / "plan-125.json"
        record.parent.mkdir(parents=True)
        record.write_text(json.dumps(dict(scope="plan-125", finished="2026-12-16T19:16:00+00:00", exit=0,
                                          detached=[alive, gone, elsewhere])))
        self.assertEqual(d.detached_passes(record.parent),
                         [dict(alive, scope="plan-125", state="alive"), dict(gone, scope="plan-125", state="gone"),
                          dict(elsewhere, scope="plan-125", state="unknown")])
        self.stub(d, "tick", {"holds": [], "skipped": []})
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir)]
        with patch("sys.argv", argv), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(d.main(), 0)
        saved = json.loads(record.read_text())
        self.assertEqual((saved["exit"], saved["detached"]), (0, [alive, elsewhere]))
        self.assertGreater(saved["finished"], "2026-12-16T19:16:00+00:00")

    def test_a_refreshed_pass_reports_the_controller_it_ran_on(self):
        """Timeline Fit, 16 Dec 2026: the supervisor's controller-hash guard paused on the fast-forward
        the pass itself made. The rerun names the checkout it finished on, so that guard re-snapshots."""
        self.skipping_pass(ValueError("missing focused proof workflow or repository access"))
        command = self.stub(d, "command", "47786c5ec0de")
        receipt = self.args.state_dir / "passes" / "plan-125.json"
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]

        def run_cli():
            out = io.StringIO()
            with patch("sys.argv", argv), contextlib.redirect_stdout(out):
                return d.main(), json.loads(out.getvalue()), json.loads(receipt.read_text())

        with patch.dict(d.os.environ, {d.REFRESH_ENV: "1"}):
            code, out, saved = run_cli()
        controller = {"head": "47786c5ec0de", "refreshed": 1}
        self.assertEqual((code, out["controller"], saved["controller"]), (0, controller, controller))
        command.assert_called_once_with("git", "rev-parse", "HEAD")
        # A pass that moved nothing reports no controller.
        code, out, saved = run_cli()
        self.assertEqual((code, "controller" in out, "controller" in saved), (0, False, False))
        # A pass that moved nothing reports no controller.
        code, out, saved = run_cli()
        self.assertEqual((code, "controller" in out, "controller" in saved), (0, False, False))

    def test_a_failed_rerun_still_reports_the_controller_it_ran_on(self):
        """A rerun that fails after its fast-forward names the checkout it ran on in its JSON and pass
        record, as a complete pass does: the scheduler re-snapshots either and never pauses on the
        pass's own fast-forward."""
        self.stub(d, "current")
        command = self.stub(d, "command", "47786c5ec0de")
        self.stub(d, "queue", side_effect=ValueError("permit expired"))
        receipt = self.args.state_dir / "passes" / "plan-125.json"
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out = io.StringIO()
        with patch.dict(d.os.environ, {d.REFRESH_ENV: "1"}), patch("sys.argv", argv), \
                contextlib.redirect_stdout(out):
            code = d.main()
        controller = {"head": "47786c5ec0de", "refreshed": 1}
        self.assertEqual((code, json.loads(out.getvalue())), (2, {
            "error": "permit expired", "action": "reconcile before retry", "controller": controller}))
        failed = json.loads(receipt.read_text())
        self.assertEqual((failed["exit"], failed["error"], failed["controller"]), (2, "permit expired", controller))
        # A rerun that finds the admission busy keeps that record and still names the head.
        self.stub(d, "reap_passes", [])
        flock = self.stub(d.fcntl, "flock", side_effect=BlockingIOError)
        out = io.StringIO()
        with patch.dict(d.os.environ, {d.REFRESH_ENV: "1"}), patch("sys.argv", argv), \
                contextlib.redirect_stdout(out):
            code = d.main()
        self.assertEqual((code, json.loads(out.getvalue())), (0, {
            "deferred": "admission busy, retry next pass", "controller": controller}))
        flock.assert_called_once()
        self.assertEqual(json.loads(receipt.read_text()), failed)
        self.assertEqual(command.call_args_list, [call("git", "rev-parse", "HEAD")] * 2)

    def test_a_malformed_refresh_count_never_fails_a_pass_that_ran(self):
        """The count is read before the pass runs. A value that is not a number counts as none, with
        a warning: a pass that ran keeps its results, progress and exit code."""
        self.skipping_pass(ValueError("missing focused proof workflow or repository access"))
        receipt = self.args.state_dir / "passes" / "plan-125.json"
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(d.os.environ, {d.REFRESH_ENV: "x"}), patch("sys.argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = d.main()
        report, saved = json.loads(out.getvalue()), json.loads(receipt.read_text())
        self.assertEqual((code, [r["card"] for r in report["results"]], "error" in report, "controller" in report),
                         (0, ["R1.1", "R1.2"], False, False))
        self.assertEqual((saved["exit"], "error" in saved, "controller" in saved), (0, False, False))
        # The warning precedes the pass's own lines.
        self.assertEqual(err.getvalue().splitlines()[0],
                         "ASTRID_DISPATCH_REFRESHES='x' is not a number of refreshes, counting 0")

    def test_a_negative_refresh_count_is_malformed(self):
        """A count below 0 is malformed, like one that is not a number: it counts as none, with
        one warning per pass. It used to pass as a number, so the fast-forward re-executed with `0`
        and the rerun reported no controller although HEAD had moved."""
        c = self.controller()
        argv = ["task_dispatch.py", "--plan", "125", "--execute", str(self.args.execute), "--state-dir",
                str(self.args.state_dir), "--base-dir", str(self.args.base_dir)]
        for raw in ("-1", "x"):
            before, tip = c.head(), c.land()
            d.os.environ[d.REFRESH_ENV] = raw
            err = io.StringIO()
            with patch("sys.argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
                d.main()
            self.assertEqual(err.getvalue().splitlines(), [
                f"{d.REFRESH_ENV}={raw!r} is not a number of refreshes, counting 0",
                f"controller fast-forwarded {before[:12]}..{tip[:12]}, rerunning (1/{d.REFRESH_LIMIT})"])
            self.assertEqual((c.head(), c.execs.call_args[0][2][d.REFRESH_ENV]), (tip, "1"))
        # The rerun counts that fast-forward, so it reports the controller it ran on.
        self.skipping_pass(ValueError("missing focused proof workflow or repository access"))
        d.os.environ[d.REFRESH_ENV] = c.execs.call_args[0][2][d.REFRESH_ENV]
        out = io.StringIO()
        with patch("sys.argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        self.assertEqual((code, json.loads(out.getvalue())["controller"]), (0, dict(head=c.head(), refreshed=1)))

    def test_dirty_diverged_ahead_detached_or_operator_checkouts_still_refuse(self):
        c = self.controller()
        start = c.head()
        c.land()

        def refused(label):
            with self.subTest(label), self.assertRaisesRegex(ValueError, "current main SHA"):
                d.current_or_refresh(FINGERPRINT)
            c.execs.assert_not_called()

        (c.ctl / "scratch.txt").write_text("operator edit")
        refused("untracked file")
        c.run("add", "scratch.txt", cwd=c.ctl)
        refused("staged change")
        c.run("commit", "-qm", "local work", cwd=c.ctl)
        local = c.head()
        refused("diverged history")
        self.assertEqual(c.head(), local)
        c.run("reset", "-q", "--hard", start, cwd=c.ctl)
        c.run("checkout", "-q", "--detach", cwd=c.ctl)
        refused("detached head")
        c.run("checkout", "-q", "main", cwd=c.ctl)
        d.os.environ[d.REPOSITORY_ENV] = d.runner.RECORDS_PROOF_REPO
        refused("operator working directory")
        del d.os.environ[d.REPOSITORY_ENV]
        self.assertEqual(c.head(), start)
        c.run("fetch", "-q", "origin", cwd=c.ctl)
        c.run("merge", "-q", "--ff-only", "origin/main", cwd=c.ctl)
        c.run("commit", "-q", "--allow-empty", "-m", "ahead", cwd=c.ctl)
        refused("ahead of main")

    def test_refresh_only_before_side_effects(self):
        self.stub(d, "queue", self.report)
        self.stub(d, "prepare", self.job)
        self.stub(d, "claim", "progress-url")
        self.stub(d, "check_holder")
        self.stub(d.runner, "run_card", {"status": "READY-PROOF", "run_id": 45})
        refresh = self.stub(d, "current_or_refresh")
        strict = self.stub(d, "current")
        d.tick(self.args)
        self.assertEqual((refresh.call_count, strict.call_count), (2, 0))
        # A resumed proof may already have dispatched or posted: a moved main then refuses.
        refresh.reset_mock()
        pending = replace(self.job, holder="dependable-125-RS1.18-e0")
        d.record(self.args.state_dir, pending, "PROOF_PENDING")
        self.stub(d, "resume_proof", {"holder": pending.holder, "status": "PROOF_PENDING"})
        self.report.update(mode="programmatic", candidates=[("125", "RS1.18", "EMBER")], holds=[])
        self.stub(d, "prepare", replace(self.job, holder="dependable-125-RS1.18-e9", paths=("docs/b",)))
        d.tick(self.args)
        self.assertEqual((refresh.call_count, strict.call_count), (1, 1))

    # Gap: a supervised retry named by the permit, one attempt after a released holder.

    def retry_setup(self, route="N", chain=("dependable-125-RS1.18-e1",), open_holder=None, **grant):
        remote, base_dir = fixtures.EmberRunnerTests()._seed_remote(self.args.base_dir / "repos")
        self.args.base_dir = base_dir
        self.remote = remote
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")]))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", {"session": "deploy"})
        self.stub(d.dev, "_dev_board")
        self.chain = self.stub(d.dev, "_dev_holder_chain", [(h, i) for i, h in enumerate(chain, 1)])
        self.held = self.stub(d.dev, "_dev_open_reservation", open_holder)
        self.stub(d, "repository_identity", self.spec.repo)
        self.stub(d, "_origin_identity", self.spec.repo)
        self.stub(d, "free_window")
        self.stub(d.shutil, "which", "/bin/test")
        self.stub(d.runner, "load_card_spec", replace(self.spec, route=route))
        self.permit["cards"]["125/RS1.18"].update(grant)
        return self.git

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", str(cwd or self.remote), *args], check=True, capture_output=True,
                              text=True).stdout.strip()

    def preserve(self, start="origin/main", content="prior attempt"):
        seed = self.args.base_dir.parent / "seed"
        self.git("fetch", "-q", "origin", cwd=seed)
        self.git("checkout", "-q", "-B", "prior", start, cwd=seed)
        (seed / "inputs.md").write_text(content)
        self.git("commit", "-qam", content, cwd=seed)
        self.git("push", "-qf", "origin", "HEAD:refs/heads/task/125/RS1.18", cwd=seed)
        return self.git("rev-parse", "HEAD", cwd=seed)

    def advance_main(self):
        seed = self.args.base_dir.parent / "seed"
        self.git("fetch", "-q", "origin", cwd=seed)
        self.git("checkout", "-q", "-B", "landing", "origin/main", cwd=seed)
        self.git("commit", "-q", "--allow-empty", "-m", "sibling landing", cwd=seed)
        self.git("push", "-q", "origin", "HEAD:main", cwd=seed)
        return self.git("rev-parse", "main")

    def test_without_retry_grant_a_previous_attempt_still_refuses(self):
        self.retry_setup()
        with self.assertRaisesRegex(ValueError, "previous attempt exists, parent must reconcile retry"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.preserve()
        with self.assertRaisesRegex(ValueError, "remote task branch already exists"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_retry_continues_the_preserved_tip_with_the_next_holder(self):
        self.retry_setup(retry_after="dependable-125-RS1.18-e1")
        main = self.git("rev-parse", "main")
        tip = self.preserve()
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.expected_base, job.retry_tip, job.fork_base),
                         ("dependable-125-RS1.18-e2", main, tip, main))
        self.assertEqual(job.authority, d.proof_authority(self.permit, job.spec))
        # A released attempt that never pushed starts fresh from the destination.
        self.git("update-ref", "-d", "refs/heads/task/125/RS1.18")
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.expected_base, job.retry_tip, job.fork_base),
                         ("dependable-125-RS1.18-e2", main, "", ""))
        # A finished, terminal receipt of the earlier holder does not block its retry.
        d.record(self.args.state_dir, replace(self.job, holder="dependable-125-RS1.18-e1"), "BLOCKED")
        self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).holder,
                         "dependable-125-RS1.18-e2")

    def safe_retry_setup(self, **permit):
        """A card whose only holder was released on the board after its runner died, under a permit whose approved
        assignment delegates the one safe retry. No retry is granted by name."""
        self.retry_setup()
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")],
                                                number=125, workspace=object()))
        self.permit.update(safe_retry=1, authority=dict(lane=self.spec.lane, generation=1), **permit)
        release = dict(id="20", kind="RELEASE", sender="dependable-orchestrator",
                       body="RELEASE RS1.18 holder: dependable-125-RS1.18-e1")
        self.stub(d.dev, "_dev_holder_reservations", [({"id": 1}, "20")])
        self.stub(d.dev, "_dev_comments", [])
        self.stub(d.dev, "_dev_board_posts", [release])
        self.stub(d.dev, "_dev_board_closures", set())
        self.stub(d.dev, "_dev_release_role", "orchestrator")
        d.record(self.args.state_dir, self.job, "DIED")

    def test_the_approved_safe_retry_prepares_the_next_holder_after_a_cleanly_released_death(self):
        self.safe_retry_setup()
        main = self.git("rev-parse", "main")
        tip = self.preserve()
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.expected_base, job.retry_tip, job.fork_base),
                         ("dependable-125-RS1.18-e2", main, tip, main))
        plan = "safe-retry/dependable/1/125/RS1.18/dependable-125-RS1.18-e1"
        self.assertEqual((job.approval, job.one_off, job.safe_retry["prior"]),
                         (plan, {"retry_after": "dependable-125-RS1.18-e1"}, "dependable-125-RS1.18-e1"))
        # Preparing (a preview too) spends nothing: the retry is spent when a pass claims it.
        self.assertIsNone(d.safe_retry_spent(self.args.state_dir, job.safe_retry["authority"], "125/RS1.18"))
        # The lane that did not approve the delegation gets the refusal it always had.
        del self.permit["safe_retry"]
        with self.assertRaisesRegex(ValueError, "remote task branch already exists"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_a_safe_retry_is_refused_for_a_predecessor_that_is_not_cleanly_released_and_uncharged(self):
        self.safe_retry_setup()
        self.preserve()
        ledger = self.args.state_dir.parent / "ledger.json"
        ledger.write_text(json.dumps({"attempts": {"a1": dict(label="dependable-125-RS1.18-e1", state="uncertain",
                                                               reserve=5, charge=0)}}))
        d.record(self.args.state_dir, self.job, "DIED", ledger=str(ledger))
        with self.assertRaisesRegex(ValueError, "no safe retry: .*unsettled charge"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        d.record(self.args.state_dir, self.job, "DIED")
        self.held.return_value = "dependable-125-RS1.18-e1"
        with self.assertRaisesRegex(ValueError, "no safe retry: .*still holds"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.held.return_value = None
        self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).holder, "dependable-125-RS1.18-e2")
        # A retry the issuer named is that retry, whatever the delegation.
        self.permit["cards"]["125/RS1.18"]["retry_after"] = "dependable-125-RS1.18-e1"
        self.assertIsNone(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).safe_retry)

    def test_a_retry_naming_an_earlier_released_holder_heals_to_the_next_holder(self):
        """R18 steerable-motion 141/EX-3: the permit named `-6` while the board had already released `-7`."""
        self.retry_setup(chain=("dependable-125-RS1.18-e1", "dependable-125-RS1.18-e2"),
                         retry_after="dependable-125-RS1.18-e1")
        self.preserve()
        self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).holder,
                         "dependable-125-RS1.18-e3")
        # A later holder the board still holds is what must be released, not the stale name the permit carries.
        self.held.return_value = "dependable-125-RS1.18-e2"
        with self.assertRaisesRegex(ValueError, "release dependable-125-RS1.18-e2"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_retry_refuses_a_name_the_board_never_recorded_and_an_active_receipt(self):
        self.retry_setup(chain=("dependable-125-RS1.18-e1", "dependable-125-RS1.18-e2"),
                         retry_after="dependable-125-RS1.18-e1")
        self.preserve()
        self.permit["cards"]["125/RS1.18"]["retry_after"] = "dependable-125-RS1.18-e9"
        with self.assertRaisesRegex(ValueError, "a holder of the card"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.permit["cards"]["125/RS1.18"]["retry_after"] = "dependable-125-RS1.18-e2"
        prior = replace(self.job, holder="dependable-125-RS1.18-e2")
        for status in ("CLAIMING", "CLAIMED", "RUNNING", "RECONCILE", "PROOF_PENDING"):
            d.record(self.args.state_dir, prior, status)
            with self.subTest(status=status), self.assertRaisesRegex(ValueError, "archive it before a retry"):
                d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        (self.args.state_dir / (prior.holder + ".json")).unlink()  # Archived after reconciliation.
        self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).holder,
                         "dependable-125-RS1.18-e3")
        self.chain.return_value = []
        with self.assertRaisesRegex(ValueError, "a holder of the card"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_retry_refuses_a_retained_local_branch_or_a_stale_preserved_base(self):
        self.retry_setup(retry_after="dependable-125-RS1.18-e1")
        old = self.git("rev-parse", "main")
        tip = self.preserve()
        clone = self.args.base_dir / "astrid-dev"
        self.git("fetch", "-q", "origin", cwd=clone)
        self.git("branch", "task/125/RS1.18", "origin/task/125/RS1.18", cwd=clone)
        with self.assertRaisesRegex(ValueError, "local task branch is retained"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.git("branch", "-D", "task/125/RS1.18", cwd=clone)
        main = self.advance_main()
        with self.assertRaisesRegex(ValueError, "predates the destination"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.permit["cards"]["125/RS1.18"]["base_sha"] = main
        with self.assertRaisesRegex(ValueError, "predates the destination"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        del self.permit["cards"]["125/RS1.18"]["base_sha"]
        self.permit["cards"]["125/RS1.18"]["integration"] = "clean"
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.expected_base, job.retry_tip, job.fork_base, job.integrate), (main, tip, old, True))

    def test_start_tip_continues_pushed_merge_plumbing_as_the_first_holder(self):
        self.retry_setup(chain=())
        main = self.git("rev-parse", "main")
        tip = self.preserve(content="mechanical merge")
        with self.assertRaisesRegex(ValueError, "remote task branch already exists"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        for bad in ("abc", tip[:12], 7):
            self.permit["cards"]["125/RS1.18"]["start_tip"] = bad
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "full sha"):
                d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.permit["cards"]["125/RS1.18"]["start_tip"] = main
        with self.assertRaisesRegex(ValueError, "equal the pushed task branch head"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.permit["cards"]["125/RS1.18"]["start_tip"] = tip
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.expected_base, job.retry_tip, job.fork_base),
                         ("dependable-125-RS1.18-e1", main, tip, main))
        # Together they are a retry that pins the verified tip: the holder must still be released.
        self.permit["cards"]["125/RS1.18"]["retry_after"] = "dependable-125-RS1.18-e1"
        with self.assertRaisesRegex(ValueError, "a holder of the card"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        del self.permit["cards"]["125/RS1.18"]["retry_after"]
        self.chain.return_value = [("dependable-125-RS1.18-e1", 1)]
        with self.assertRaisesRegex(ValueError, "previous attempt exists"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.chain.return_value = []
        self.advance_main()
        with self.assertRaisesRegex(ValueError, "start_tip predates the destination"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_retry_with_start_tip_continues_the_verified_branch(self):
        """Timeline Format E1: the retry follows its released holder and still pins the preserved tip."""
        self.retry_setup(retry_after="dependable-125-RS1.18-e1")
        main = self.git("rev-parse", "main")
        tip = self.preserve()
        self.permit["cards"]["125/RS1.18"]["start_tip"] = tip
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.expected_base, job.retry_tip, job.fork_base),
                         ("dependable-125-RS1.18-e2", main, tip, main))
        # The Lead pushed merge plumbing onto that branch. The retry continues from its current
        # head, which still contains the verified tip.
        seed = self.args.base_dir.parent / "seed"
        self.git("checkout", "-q", "-B", "prior", tip, cwd=seed)
        self.git("commit", "-q", "--allow-empty", "-m", "merge plumbing", cwd=seed)
        moved = self.git("rev-parse", "HEAD", cwd=seed)
        self.git("push", "-qf", "origin", "HEAD:refs/heads/task/125/RS1.18", cwd=seed)
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.retry_tip, job.fork_base), ("dependable-125-RS1.18-e2", moved, main))
        # A tip the preserved branch no longer contains continues nothing.
        self.permit["cards"]["125/RS1.18"]["start_tip"] = self.git("rev-parse", "release/17/plan-125")
        with self.assertRaisesRegex(ValueError, "head or an ancestor of it"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        # Nor does a task branch that is gone.
        self.git("push", "-qf", "origin", ":refs/heads/task/125/RS1.18", cwd=seed)
        self.permit["cards"]["125/RS1.18"]["start_tip"] = moved
        with self.assertRaisesRegex(ValueError, "head or an ancestor of it"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.git("push", "-qf", "origin", f"{moved}:refs/heads/task/125/RS1.18", cwd=seed)
        self.permit["cards"]["125/RS1.18"]["start_tip"] = tip
        # Every retry guard stays: the last holder released, its receipt archived and the clone free.
        self.held.return_value = "dependable-125-RS1.18-e1"
        with self.assertRaisesRegex(ValueError, "release dependable-125-RS1.18-e1"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.held.return_value = None
        d.record(self.args.state_dir, replace(self.job, holder="dependable-125-RS1.18-e1"), "RECONCILE")
        with self.assertRaisesRegex(ValueError, "archive it before a retry"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        (self.args.state_dir / "dependable-125-RS1.18-e1.json").unlink()
        clone = self.args.base_dir / "astrid-dev"
        self.git("fetch", "-q", "origin", cwd=clone)
        self.git("branch", "task/125/RS1.18", "origin/task/125/RS1.18", cwd=clone)
        with self.assertRaisesRegex(ValueError, "local task branch is retained"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.git("branch", "-D", "task/125/RS1.18", cwd=clone)
        self.advance_main()
        with self.assertRaisesRegex(ValueError, "preserved task branch predates the destination"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.permit["cards"]["125/RS1.18"]["base_sha"] = main
        with self.assertRaisesRegex(ValueError, "approved base_sha is stale"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    # Gap: a card whose scope spans two repositories runs as one holder with one worker per repository.

    TWO_PROOF = ("astrid-agent `python -m pytest -q tests/test_a.py::test_one`; "
                 "astrid-app `npm run test:app -- src/b.test.ts`; joined hosted proof")

    def two_repositories(self, scope="astrid-agent `astrid/a.py`; astrid-app `src/b.ts`", proof=TWO_PROOF):
        self.retry_setup(route="N", chain=())
        # A base clone per granted repository, each with its own remote and plan branch.
        for name in ("astrid-agent", "astrid-app"):
            _, seeded = fixtures.EmberRunnerTests()._seed_remote(self.args.base_dir.parent / f"seed-{name}", name)
            (seeded / name).rename(self.args.base_dir / name)
        row = SimpleNamespace(task_id=self.spec.card, depends_on="—", outcome=self.spec.outcome,
                              scope=scope, proof=proof)
        self.stub(d, "context", SimpleNamespace(rows=[row]))
        pairs = {"banodoco/astrid-agent": "release/17/plan-125", "banodoco/astrid-app": "release/17/plan-125",
                 "banodoco/astrid-dev": "release/17/plan-125", "banodoco/astrid-runtime": "release/17/plan-125"}

        def load(root, plan, card, repo_override=None, multi_repository=False, **_):
            repo = d.runner.resolve_target(pairs, d.dev._dev_card_repositories(row), repo_override,
                                           many=multi_repository)
            return replace(self.spec, plan=plan, card=card, repo=repo, plan_branch=pairs[repo], proof=proof)

        self.stub(d.runner, "load_card_spec", side_effect=load)
        self.stub(d.runner, "proof_workflow_path", side_effect=lambda *a, **k: ".github/workflows/focused-proof.yml")
        self.mains = {f"banodoco/{name}": self.git("rev-parse", "origin/release/17/plan-125", cwd=self.args.base_dir / name)
                      for name in ("astrid-agent", "astrid-app")}
        self.stub(d, "remote_base", side_effect=lambda clone, spec, pushed_head=None: self.mains[spec.repo])
        self.permit["cards"]["125/RS1.18"].update(
            repo="banodoco/astrid-agent", paths=["astrid/a.py"], claims_left="joined proof",
            also={"astrid-app": {"paths": ["src/b.ts"]}})
        return self.permit["cards"]["125/RS1.18"]

    def test_two_repository_card_runs_as_one_holder_with_a_worker_per_repository(self):
        grant = self.two_repositories()
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        agent, app = job.repositories
        self.assertEqual((job.holder, job.provider), ("dependable-125-RS1.18-e1", "muse"))
        self.assertEqual([(c.spec.repo, c.paths, c.expected_base) for c in (agent, app)],
                         [("banodoco/astrid-agent", ("astrid/a.py",), self.mains["banodoco/astrid-agent"]),
                          ("banodoco/astrid-app", ("src/b.ts",), self.mains["banodoco/astrid-app"])])
        # Each worker proves only its own repository's labelled selectors; the rest of the Proof cell stays.
        self.assertEqual([d.runner.extract_proof_selectors("", c.spec.proof, c.spec.repo) for c in (agent, app)],
                         ["tests/test_a.py::test_one", "src/b.test.ts"])
        self.assertTrue(all(c.spec.proof.endswith("; joined hosted proof") for c in (agent, app)))
        self.assertEqual((app.holder, app.model, app.effort, app.timeout_seconds), (job.holder, job.model, None, None))
        self.assertEqual([d.proof_authority(self.permit, c.spec) for c in (agent, app)],
                         [agent.authority, app.authority])
        self.assertNotEqual(agent.authority, app.authority)
        self.assertEqual(d.prepared(job)["also"], [dict(repo="banodoco/astrid-app", destination="release/17/plan-125",
                                                       base=self.mains["banodoco/astrid-app"], paths=["src/b.ts"],
                                                       clean_refresh=False)])
        # The same card recorded with the plan's Agent and App aliases, as Plan 136 writes them.
        for scope in ("Agent `astrid/a.py`; App `src/b.ts`", "astrid-agent `astrid/a.py` and astrid-app `src/b.ts`"):
            self.two_repositories(scope=scope, proof="Agent `python -m pytest -q tests/test_a.py`; "
                                                     "App `npm run test:app -- src/b.test.ts`; joined proof")
            agent, app = d.prepare("125/RS1.18", "EMBER", self.permit, self.args).repositories
            self.assertEqual((agent.spec.repo, app.spec.repo), ("banodoco/astrid-agent", "banodoco/astrid-app"))
            self.assertEqual((agent.spec.proof, app.spec.proof), ("Agent `python -m pytest -q tests/test_a.py`; joined proof",
                                                                  "App `npm run test:app -- src/b.test.ts`; joined proof"))

    def test_explicit_repository_grants_need_no_exhaustive_file_lists(self):
        grant = self.two_repositories()
        del grant["paths"]
        grant["also"] = {"astrid-app": {"whole_repo": True}}
        grant["whole_repo"] = True
        agent, app = d.prepare("125/RS1.18", "EMBER", self.permit, self.args).repositories
        self.assertEqual((agent.paths, app.paths), ((), ()))
        self.assertTrue(d.overlaps(agent.paths, ["astrid/a.py"]))

    def test_two_repository_card_keeps_every_other_refusal(self):
        grant = self.two_repositories()
        # One grant still covers only one repository unless it names the card's others.
        del grant["also"]
        with self.assertRaisesRegex(ValueError, "multi-repository card requires the orchestrator"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        # Every repository the card names literally is granted: one more, or one fewer, refuses.
        self.two_repositories(scope="astrid-agent `astrid/a.py`; astrid-app `src/b.ts`; astrid-runtime `x.py`")
        with self.assertRaisesRegex(ValueError, "names exactly the repositories the card names: "
                                                 "astrid-agent, astrid-app, astrid-runtime"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        # One named by an alias that labels paths counts too: a grant never silently drops it.
        self.two_repositories(scope="Agent `astrid/a.py`; App `src/b.ts`; Runtime `runtime_protocol/x.py`",
                              proof="Agent `python -m pytest -q tests/test_a.py`; App `npm run test:app -- src/b.test.ts`")
        with self.assertRaisesRegex(ValueError, "names exactly the repositories the card names: "
                                                 "astrid-agent, astrid-app, astrid-runtime"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        grant = self.two_repositories()
        # A repository the plan records no plan branch for, the records repository and one already granted.
        for also in ({"astrid-runtime": {"paths": ["x"]}}, {"astrid-dev": {"paths": ["x"]}},
                     {"astrid-agent": {"paths": ["x"]}}):
            grant["also"] = also
            with self.subTest(also=also), self.assertRaises(ValueError):
                d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        grant["also"] = {"astrid-app": {"paths": ["src/b.ts"]}}
        # Paths are literal and repository-relative in every repository.
        for paths in (["../x"], "src", ["/abs"]):
            grant["also"]["astrid-app"]["paths"] = paths
            with self.subTest(paths=paths), self.assertRaisesRegex(ValueError, "literal repository-relative"):
                d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        grant["also"]["astrid-app"]["paths"] = ["src/b.ts"]
        # A selector under no repository's label cannot be proved in either one, and the grant
        # covers every repository the Proof cell labels.
        self.two_repositories(proof="python -m pytest -q tests/test_a.py; App `npm run test:app -- src/b.test.ts`")
        with self.assertRaisesRegex(ValueError, "label every proof selector"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.two_repositories(proof="astrid-agent `python -m pytest -q tests/test_a.py`; "
                                    "astrid-app `npm run test:app -- src/b.test.ts`; astrid-runtime `tests/test_c.py`")
        with self.assertRaisesRegex(ValueError, "proof names banodoco/astrid-runtime"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        # A single-repository grant never silently takes a card whose proof names a second one,
        # even when the card names it only by the plan's Agent and App aliases.
        grant = self.two_repositories(scope="Agent `astrid/a.py`; App `src/b.ts`",
                                      proof="Agent `python -m pytest -q tests/test_a.py`; App `npm run test:app -- src/b.test.ts`")
        del grant["also"]
        with self.assertRaisesRegex(ValueError, "proof names banodoco/astrid-app"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_other_repositorys_paths_reserve_their_own_scope(self):
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        app = replace(self.job, spec=replace(self.spec, repo="banodoco/astrid-app"), paths=("docs/app",))
        self.stub(d, "prepare", replace(self.job, paths=("docs/a",), also=(app,)))
        d.record(self.args.state_dir, replace(self.job, holder="dependable-125-R1.1-e1",
                                              spec=replace(self.spec, repo="banodoco/astrid-app"),
                                              paths=("docs/app/other.py",)), "RUNNING")
        claim = self.stub(d, "claim", "progress-url")
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task="125/RS1.18", reason="reserved path overlap")])
        conflict = dict(repo="banodoco/astrid-app", requested="docs/app", reserved="docs/app/other.py",
                        holder="dependable-125-R1.1-e1", status="RUNNING")
        self.assertEqual(report["reservation_conflicts"], {"125/RS1.18": conflict})
        line, = d.refusal_lines(report["skipped"], report["reservation_conflicts"])
        self.assertEqual(json.loads(line.split("overlap ")[1]), conflict)
        claim.assert_not_called()

    def test_a_two_repository_receipt_reserves_its_other_repositorys_paths(self):
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        app = replace(self.job, holder="dependable-125-RS1.18-e0", spec=replace(self.spec, repo="banodoco/astrid-app"),
                      paths=("docs/app/other.py",))
        holder = replace(app, spec=self.spec, paths=("docs/a",), also=(app,))
        # The first repository awaits its proof while the second repository's worker runs under `also`.
        d.record(self.args.state_dir, holder, "PROOF_PENDING")
        d.record(self.args.state_dir, holder, "RUNNING", child=app)
        # A single-repository App card overlapping that repository's paths starts no second writer;
        # one outside them is still admitted.
        self.stub(d, "prepare", replace(self.job, spec=replace(app.spec, card="R1.1"), holder="dependable-125-R1.1-e1",
                                        paths=("docs/app",)))
        claim = self.stub(d, "claim", "progress-url")
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task="125/RS1.18", reason="reserved path overlap")])
        claim.assert_not_called()
        self.stub(d, "prepare", replace(self.job, spec=replace(app.spec, card="R1.1"), holder="dependable-125-R1.1-e1",
                                        paths=("docs/other",)))
        d.tick(self.args)
        claim.assert_called_once()

    def test_other_repositorys_native_prompt_is_found_and_never_accepted_or_bound_alone(self):
        app = replace(self.job, spec=replace(self.spec, repo="banodoco/astrid-app"), paths=("docs/app",))
        prompt = self.args.state_dir / "prompt" / "start.txt"
        prompt.parent.mkdir(parents=True)
        prompt.write_text("instructions")
        row = dict(plan="125", card=self.spec.card, holder=self.job.holder, status="PROOF_PENDING", transport="cli",
                   also={app.spec.repo: dict(
                       holder=self.job.holder, repo=app.spec.repo, status="RUNNING", transport="native",
                       prompt=str(prompt), model="codex-bound", effort="high", provider="codex",
                       updated="2026-12-16T00:00:00+00:00", dispatcher_pid=os.getpid())})
        (self.args.state_dir / (self.job.holder + ".json")).write_text(json.dumps(row))
        waiting, = d.waiting_native(d.receipts(self.args.state_dir))
        self.assertEqual(waiting["holder"], self.job.holder)
        request = d.relay(self.args.state_dir, self.job.holder, "author")
        self.assertEqual((request["native_agent"], request["instructions"]), ("author", "instructions"))
        args = SimpleNamespace(state_dir=self.args.state_dir, base_dir=self.args.base_dir)
        with self.assertRaisesRegex(ValueError, "accepted by the orchestrator"):
            d.accept_product(args, self.permit, row, dict(self.permit["cards"]["125/RS1.18"], also={}), None)
        with self.assertRaisesRegex(ValueError, "bind no separate proof"):
            d.bind_step(args, self.permit, dict(row, status="RECONCILE"))

    def test_nested_native_handoff_cannot_borrow_a_new_attempt(self):
        prompt = self.args.state_dir / "handoff" / "start.txt"
        prompt.parent.mkdir(parents=True)
        prompt.write_text("instructions")
        repo = "banodoco/astrid-app"
        child = dict(holder=self.job.holder, repo=repo, status="RUNNING", transport="native",
                     prompt=str(prompt), dispatcher_pid=os.getpid())
        row = dict(plan="125", card=self.spec.card, holder=self.job.holder, status="PROOF_PENDING",
                   transport="cli", also={repo: child})
        receipt = self.args.state_dir / (self.job.holder + ".json")
        for bad in (dict(row, generation="new"),
                    dict(row, also={repo: dict(child, card="other")}),
                    dict(row, also={repo: dict(child, repo="other")})):
            d.save(receipt, bad)
            with self.assertRaisesRegex(ValueError, "different reservation"):
                d.relay(self.args.state_dir, self.job.holder, "author")
        d.save(receipt, row)
        d.save(d.attempt_path(self.args.state_dir, row["plan"], row["card"]), dict(generation="new"))
        with self.assertRaisesRegex(ValueError, "missing attempt generation"):
            d.relay(self.args.state_dir, self.job.holder, "author")
        self.assertFalse(prompt.with_name("author.txt").exists())

    def test_native_parent_retry_admits_the_same_way(self):
        binding = {"transport": "native", "model": "example-parent-model", "effort": "max"}
        self.retry_setup(route="S", chain=("dependable-125-RS1.18-1",), retry_after="dependable-125-RS1.18-1")
        permit = dict(self.permit, routes={"S": binding})
        self.args.native_parent = True
        tip = self.preserve()
        job = d.prepare("125/RS1.18", "START", permit, self.args)
        self.assertEqual((job.holder, job.provider, job.native, job.retry_tip),
                         ("dependable-125-RS1.18-2", d.PARENT, True, tip))
        d.record(self.args.state_dir, replace(job, holder="dependable-125-RS1.18-1"), "RUNNING")
        with self.assertRaisesRegex(ValueError, "archive it before a retry"):
            d.prepare("125/RS1.18", "START", permit, self.args)

    # Gap: a holder the orchestrator claimed by hand that never started (Timeline Fit SWN-5b, 16 Dec).

    HELD = "HELD [136] SWN-5b by timeline-fit-136-SWN-5b-e1 chat: none base: none state: unstarted act-on: 7766406779"
    SWN = dict(paths=["astrid/a.py"], repo="banodoco/astrid-agent", claims_left="joined proof",
               holder="timeline-fit-136-SWN-5b-e1")

    def test_a_reserved_first_start_takes_no_free_slot_but_a_per_tick_start(self):
        reserved = ("136", "SWN-5b", "EMBER")
        lines = [self.HELD, "ADMIT START [136] PG-5"]
        # The lane's one open writer is that holder: no fresh claim fits, the first start still does.
        self.assertEqual(d.admissions(lines, 136, 1, 2, [], [reserved]), [reserved])
        self.assertEqual(d.admissions(lines, 136, 2, 1, [], [reserved]), [reserved])
        self.assertEqual(d.admissions(lines, 136, 2, 2, [], [reserved]), [reserved, ("136", "PG-5", "START")])
        self.assertEqual(d.admissions(lines, None, None, None, [], [reserved, ("137", "R", "START")]),
                         [reserved, ("137", "R", "START"), ("136", "PG-5", "START")])
        self.assertEqual(d.admissions(lines, 137, None, None, [], [reserved]), [])
        self.assertEqual(d.admissions(["CHECK [136] SWN-5b: RESERVATION mismatch"] + lines, 136, None, None,
                                      [], [reserved]), [])
        # A held card admits nothing unless a grant names its holder.
        self.assertEqual(d.admissions(lines, 136, 2, 2), [("136", "PG-5", "START")])

    def test_reserved_starts_are_partitioned_before_the_tick_limit(self):
        routes = {"SWN-1": "X", "SWN-2": "S", "SWN-3": "N"}
        lines = [self.HELD.replace("SWN-5b", card) for card in routes]
        self.stub(d, "landing_card", False)
        self.stub(d, "pushes_nothing_card", False)
        self.stub(d, "card_route", side_effect=lambda ws, n, card: routes[card])
        permit = dict(self.permit, routes={"X": {"transport": "native"}}, astra_transport={"S": "native"},
                      cards={f"136/{card}": dict(self.SWN, holder=f"timeline-fit-136-{card}-e1") for card in routes})
        for flags, card in (({}, "SWN-3"), ({"native_astra": "model"}, "SWN-2"), ({"native_parent": True}, "SWN-1")):
            reserved = d.reserved_starts(permit, lines, None, False, 136, [], args=SimpleNamespace(**flags))
            self.assertEqual(d.admissions(lines, 136, None, 1, [], reserved), [("136", card, "START")])
        blocked = d.reserved_starts(permit, lines, None, False, 136, ["REVIEW [136] independent review due"],
                                    args=self.args)
        self.assertEqual(blocked, [])

    def test_reserved_batch_rechecks_the_board_once_after_preparation_and_again_next_time(self):
        ctx, board = SimpleNamespace(repository="owner/repo"), {"number": 4932}
        seen = []
        pages = self.stub(d.dev, "_dev_pages", side_effect=[["prepare"], ["admit"], ["changed"]])
        self.stub(d, "check_holder", side_effect=lambda job: seen.extend(d.dev._dev_comments(ctx, board)))
        jobs = [replace(self.job, reserved=True, holder=f"held-{i}", spec=replace(self.spec, card=f"C{i}"))
                for i in range(6)]
        with d.dev._dev_reads_once():
            d.dev._dev_comments(ctx, board)
        for _ in range(2):
            d.claim(jobs, "deploy", self.args.state_dir)
        self.assertEqual(pages.call_count, 3)
        self.assertEqual(seen, ["admit"] * 6 + ["changed"] * 6)

    def test_concurrent_board_readers_share_one_walk_and_retry_only_in_a_new_window(self):
        import threading

        ctx, board = SimpleNamespace(repository="owner/repo"), {"number": 4932}
        barrier = threading.Barrier(6)

        def read(_):
            barrier.wait(timeout=5)
            return d.dev._dev_comments(ctx, board)

        def walk(endpoint):
            time.sleep(.05)
            return ["initial"]

        pages = self.stub(d.dev, "_dev_pages", side_effect=walk)
        with d.dev._dev_reads_once(), d.ThreadPoolExecutor(max_workers=6) as pool:
            self.assertEqual(list(pool.map(read, range(6))), [("initial",)] * 6)
        pages.assert_called_once()
        pages.side_effect = [OSError("interrupted"), ["fresh"]]
        with d.dev._dev_reads_once():
            for _ in range(2):
                with self.assertRaisesRegex(OSError, "interrupted"):
                    d.dev._dev_comments(ctx, board)
        with d.dev._dev_reads_once():
            self.assertEqual(d.dev._dev_comments(ctx, board), ("fresh",))
        self.assertEqual(pages.call_count, 3)

    def test_queue_admits_only_the_unstarted_holder_its_grant_names(self):
        started = self.HELD.replace("chat: none base: none state: unstarted", "chat: ember:1 base: abcdef state: active")
        lines = self.empty_lane([136], [[self.HELD], [self.HELD], [started], [self.HELD], [self.HELD]])
        self.args.lane = "timeline-fit"
        table = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                 "| --- | --- | --- | --- | --- | --- |\n"
                 "| SWN-5b Shot windows | N | — | a.py | pytest | [ ] holder: timeline-fit-136-SWN-5b-e1 |\n")
        self.stub(d, "plan_tasks", table)
        permit = dict(self.permit, cards={"136/SWN-5b": dict(self.SWN)})
        self.assertEqual(d.queue(self.args, permit)["candidates"], [("136", "SWN-5b", "START")])
        self.stub(d.dev, "_dev_lane_ember", (True, None))
        self.assertEqual(d.queue(self.args, permit)["candidates"], [("136", "SWN-5b", "EMBER")])
        # A holder that already started, or a grant naming another holder, admits nothing.
        self.assertEqual(d.queue(self.args, permit)["candidates"], [])
        permit["cards"]["136/SWN-5b"]["holder"] = "timeline-fit-136-SWN-5b-e9"
        self.assertEqual(d.queue(self.args, permit)["candidates"], [])
        permit["cards"]["136/SWN-5b"]["holder"] = "timeline-fit-136-SWN-5b-e1"
        # An independent review due on the plan stops this author like any other.
        lines.side_effect = lambda ws, args: args.attention.append("REVIEW [136] RS due") or [self.HELD]
        report = d.queue(self.args, permit)
        self.assertEqual((report["candidates"], report["holds"]), ([], ["Plan 136 awaits independent review"]))

    def reserved_setup(self, **grant):
        holder = "dependable-125-RS1.18-e1"
        self.retry_setup(chain=(holder,))
        self.stub(d, "context", SimpleNamespace(rows=[SimpleNamespace(task_id=self.spec.card, depends_on="—")],
                                               number=125))
        self.permit["cards"]["125/RS1.18"].update(holder=holder, **grant)
        self.held.return_value = holder
        self.stub(d.dev, "_dev_comments", [])
        self.stub(d.dev, "_dev_board_posts", [])
        self.stub(d, "board_orchestrators", set())
        self.unstarted = self.stub(d.dev, "_dev_holder_states", [
            dict(card=self.spec.card, holder=holder, state="unstarted", chat=None, base=None)])
        return holder

    def test_first_start_under_the_reserved_holder_keeps_every_guard(self):
        holder = self.reserved_setup()
        main = self.git("rev-parse", "main")
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.reserved, job.expected_base, job.retry_tip), (holder, True, main, ""))
        self.assertEqual(job.authority, d.proof_authority(self.permit, job.spec))
        unstarted = list(self.unstarted.return_value)
        # The named holder is the board's last and open holder, and no worker of it ever started.
        self.chain.return_value = [(holder, 1), ("dependable-125-RS1.18-e2", 2)]
        with self.assertRaisesRegex(ValueError, "last holder"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.chain.return_value = [(holder, 1)]
        self.held.return_value = None
        with self.assertRaisesRegex(ValueError, "board no longer holds"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.held.return_value = holder
        self.unstarted.return_value = [dict(card=self.spec.card, holder=holder, state="active")]
        with self.assertRaisesRegex(ValueError, "already started"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.unstarted.return_value = unstarted
        # A receipt showing a started worker, or an earlier holder still active, refuses; a claim that never
        # started does not.
        state = self.args.state_dir
        prior = replace(self.job, holder=holder)
        d.record(state, prior, "RUNNING")
        with self.assertRaisesRegex(ValueError, f"{holder} receipt is RUNNING"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        (state / (holder + ".json")).unlink()
        d.record(state, replace(self.job, holder="dependable-125-RS1.18-e0"), "RECONCILE")
        with self.assertRaisesRegex(ValueError, "dependable-125-RS1.18-e0 receipt is RECONCILE"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        (state / "dependable-125-RS1.18-e0.json").unlink()
        d.record(state, prior, "CLAIMED", progress="progress-url")
        for state_of_runner in (d.modal.ALIVE, "unknown"):
            with patch.object(d.modal, "liveness", return_value=state_of_runner), \
                    self.assertRaisesRegex(ValueError, "still active or unverified"):
                d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        with patch.object(d.modal, "liveness", return_value=d.modal.GONE):
            self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).holder, holder)
        (state / (holder + ".json")).unlink()
        # A grant names either a released holder or a reserved one, by name; a task branch already pushed refuses.
        grant = self.permit["cards"]["125/RS1.18"]
        grant["retry_after"] = holder
        with self.assertRaisesRegex(ValueError, "not both"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        del grant["retry_after"]
        grant["holder"] = 1
        with self.assertRaisesRegex(ValueError, "must name the reserved holder"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        grant["holder"] = holder
        self.preserve()
        with self.assertRaisesRegex(ValueError, "remote task branch already exists"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_a_reserved_first_start_claims_nothing_and_reserves_no_path_against_itself(self):
        self.stub(d, "current")
        reserved = replace(self.job, holder="timeline-fit-125-RS1.18-e1", reserved=True)
        fresh = replace(self.job, holder="timeline-fit-125-R1.1-e1", paths=("docs/one",),
                        spec=replace(self.spec, card="R1.1"))
        # An earlier pass claimed the reserved holder and stopped before launching: its receipt is not a writer.
        d.record(self.args.state_dir, reserved, "CLAIMED", progress=RESERVATION)
        self.report.update(candidates=[("125", "RS1.18", "EMBER"), ("125", "R1.1", "EMBER")])
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(self.report))
        self.stub(d, "prepare", side_effect=lambda key, *a: reserved if key == "125/RS1.18" else fresh)
        check = self.stub(d, "check_holder")
        invoke = self.stub(d, "invoke", SimpleNamespace(ok=True, posted=[RESERVATION]))
        progress_pr = self.stub(d, "progress_pr")
        checkout = self.stub(d, "records_checkout", side_effect=lambda: contextlib.nullcontext(d.ROOT))
        run = self.stub(d, "run_one")
        report = d.tick(self.args)
        self.assertEqual((report["skipped"], report["progress"]), ([], RESERVATION))
        # Only the fresh claim is claimed, in one throwaway checkout, and no progress PR is opened.
        checkout.assert_called_once()
        progress_pr.assert_not_called()
        self.assertEqual([c.args[1:] for c in invoke.call_args_list], [("task-claim", [fresh.spec.plan, fresh.spec.card,
                                                                      "--session", "deploy", "--holder", fresh.holder])])
        self.assertEqual([c.args[0].holder for c in check.call_args_list], [reserved.holder, fresh.holder])
        self.assertEqual([c.args[0].holder for c in run.call_args_list], [reserved.holder, fresh.holder])
        rows = {r["holder"]: r["status"] for r in d.receipts(self.args.state_dir)}
        self.assertEqual(rows, {reserved.holder: "CLAIMED", fresh.holder: "CLAIMED"})
        # Each receipt names the board post the pass published, not a PR.
        self.assertEqual({r["progress"] for r in d.receipts(self.args.state_dir)}, {RESERVATION})
        # A pass of reserved starts alone claims nothing, opens nothing and writes nothing anywhere.
        self.report["candidates"] = [("125", "RS1.18", "EMBER")]
        checkout.reset_mock()
        report = d.tick(self.args)
        self.assertEqual((report["skipped"], "progress" in report), ([], False))
        checkout.assert_not_called()
        progress_pr.assert_not_called()

    def test_a_claim_posts_the_board_reservation_and_opens_no_records_pr(self):
        """The claim is the board's own RESERVATION post. A pass per lane used to push a
        `Record <lane> reservations` PR whose whole content was these transitory cells; a claim now
        clones locally, posts the reservation and stops there — no branch, commit, push or PR — and
        the pass reports the post it published (`progress`) for reconciliation."""
        reserved = replace(self.job, holder="timeline-fit-125-RS1.18-e1", reserved=True)
        fresh = replace(self.job, holder="timeline-fit-125-R1.1-e1", spec=replace(self.spec, card="R1.1"))
        calls = []
        origin = "https://github.com/banodoco/astrid-dev.git"
        self.stub(d, "command", side_effect=lambda *argv, **kw: calls.append(list(argv)) or (
            origin if argv[1:3] == ("config", "--get") else ""))
        self.stub(d, "load_workspace")
        invoke = self.stub(d, "invoke", SimpleNamespace(ok=True, posted=[RESERVATION]))
        check = self.stub(d, "check_holder")
        progress_pr = self.stub(d, "progress_pr")
        self.assertEqual(d.claim([reserved, fresh], "deploy", self.args.state_dir), RESERVATION)
        # Only the fresh holder is claimed; the reserved start is verified against the board.
        self.assertEqual([c.args[1:] for c in invoke.call_args_list],
                         [("task-claim", ["125", "R1.1", "--session", "deploy", "--holder", fresh.holder])])
        self.assertEqual([c.args[0].holder for c in check.call_args_list], [reserved.holder, fresh.holder])
        # One local clone to run the transition in, carrying ROOT's own origin URL onto it, and
        # nothing else: no push, no PR, no branch.
        self.assertEqual([argv[:2] for argv in calls
                          if argv[:2] not in (["git", "config"], ["git", "remote"])],
                         [["git", "clone"]])
        progress_pr.assert_not_called()
        # A pass of reserved starts alone claims nothing and writes nothing anywhere.
        calls.clear()
        self.assertIsNone(d.claim([reserved], "deploy", self.args.state_dir))
        self.assertEqual(calls, [])
        self.assertEqual(invoke.call_count, 1)

    def test_a_records_checkout_carries_the_checkout_origin_so_its_identity_resolves(self):
        """TOOL-FAULT dispatch-records-checkout-origin-identity, 21 Dec 2026: `git clone --local`
        pointed the throwaway clone's origin at ROOT's filesystem path, which
        `workspace.repository_identity()` refuses, so every programmatic claim died inside
        `task-claim` with "cannot determine repository identity from git origin". The clone carries
        ROOT's own origin URL, verbatim and with no ASTRID_DEV_REPOSITORY override, while a ROOT
        without one stays exactly as usable as it was."""
        home = Path(tempfile.mkdtemp(prefix="dispatch-origin-"))
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        source = home / "records"
        source.mkdir()

        def git(*argv):
            return subprocess.run(["git", "-C", str(source), "-c", "user.name=Test",
                                   "-c", "user.email=test@example.invalid", *argv],
                                  check=True, capture_output=True, text=True).stdout.strip()

        git("init", "--quiet", "--initial-branch", "main")
        (source / "records.md").write_text("records\n", encoding="utf-8")
        git("add", "records.md")
        git("commit", "--quiet", "-m", "records")
        commit = git("rev-parse", "HEAD")
        obj = Path(".git", "objects", commit[:2], commit[2:])
        overridden = patch.dict(os.environ)
        overridden.start()
        self.addCleanup(overridden.stop)
        os.environ.pop(d.REPOSITORY_ENV, None)
        with patch.object(d, "ROOT", source):
            # A ROOT with no origin of its own: the clone is left exactly as `git clone` made it.
            with d.records_checkout() as clone:
                self.assertTrue((clone / "records.md").is_file())
                # A claim must also work when ROOT and the temporary directory cannot share
                # hard links. Check the actual object store even on a single filesystem.
                self.assertEqual((clone / obj).read_bytes(), (source / obj).read_bytes())
                self.assertFalse((clone / obj).samefile(source / obj))
                self.assertEqual(d.command("git", "config", "--get", "remote.origin.url", cwd=clone),
                                 str(source))
            git("remote", "add", "origin", "https://github.com/banodoco/astrid-dev.git")
            with d.records_checkout() as clone:
                self.assertEqual(d.command("git", "config", "--get", "remote.origin.url", cwd=clone),
                                 "https://github.com/banodoco/astrid-dev.git")
                self.assertEqual(d.repository_identity(clone), "banodoco/astrid-dev")

    def progress_github(self):
        """A `command` stand-in for the real `progress_pr`: a tiny GitHub holding the lane's open
        PRs, and no real git (every non-`gh` command is a no-op string)."""
        repo = d.runner.RECORDS_PROOF_REPO
        github = {"open": [], "next": 900, "calls": []}

        def command(*argv, cwd=None):
            github["calls"].append(list(argv))
            if argv[:2] != ("gh", "api"):
                return ""
            if argv[2].startswith(f"repos/{repo}/pulls?"):
                # One plain REST page of the lane's open PRs, short of 100 rows.
                return json.dumps([dict(number=pr["number"], html_url=pr["url"], head={"ref": pr["ref"]})
                                   for pr in github["open"]])
            if argv[2] == f"repos/{repo}/pulls":
                github["next"] += 1
                head = next(a.split("=", 1)[1] for a in argv if a.startswith("head="))
                url = f"https://github.com/{repo}/pull/{github['next']}"
                github["open"].append({"number": github["next"], "ref": head, "url": url})
                return json.dumps({"html_url": url})
            self.fail(f"unexpected request {argv}")

        return github, command

    def progress_patches(self, command):
        """The stand-ins the real `progress_pr` needs: no workspace load, plan context or clone."""
        def clone_dir(**kw):
            path = tempfile.mkdtemp(prefix="dispatch-")
            self.addCleanup(shutil.rmtree, path, ignore_errors=True)
            return contextlib.nullcontext(path)

        return [
            patch.object(d, "command", side_effect=command), patch.object(d, "load_workspace"),
            patch.object(d, "context", return_value=SimpleNamespace(path=Path("plans/125"))),
            patch.object(d.tempfile, "TemporaryDirectory", clone_dir)]

    def test_repeated_progress_passes_keep_one_open_pr_per_lane(self):
        """Each claim pass used to open a fresh `progress/<lane>-<hex>` PR, so main advancing made the
        older ones dirty and they piled up. A lane's existing open progress PR is now reused: the
        pass bases its record on that PR's own head and advances it in place."""
        github, command = self.progress_github()
        with patch.object(d, "command", side_effect=command), \
                patch.object(d, "load_workspace"), \
                patch.object(d, "context", return_value=SimpleNamespace(path=Path("plans/125"))), \
                patch.object(d.tempfile, "TemporaryDirectory",
                             lambda **kw: contextlib.nullcontext(tempfile.mkdtemp())):
            first = d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
            branch = github["open"][0]["ref"]
            second = d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
        self.assertTrue(branch.startswith(f"progress/{self.spec.lane}-"))
        self.assertEqual([pr["ref"] for pr in github["open"]], [branch])
        self.assertEqual(first, second, "the second pass reuses the lane's one open PR")
        self.assertEqual(len(github["open"]), 1, "the lane keeps exactly one open progress PR")
        posts = [c for c in github["calls"] if c[:2] == ["gh", "api"] and c[2].endswith("/pulls")]
        self.assertEqual(len(posts), 1, "only the first pass opens a PR")
        # The second pass fetched and based its commit on the open PR's own branch, then pushed it.
        self.assertIn(["git", "fetch", "--quiet", "origin", f"refs/heads/{branch}"], github["calls"])
        self.assertIn(["git", "switch", "--quiet", "-c", branch, "FETCH_HEAD"], github["calls"])

    def test_a_lane_with_no_open_progress_pr_opens_one_branch_named_for_the_lane(self):
        github, command = self.progress_github()
        with contextlib.ExitStack() as stack:
            for patched in self.progress_patches(command):
                stack.enter_context(patched)
            url = d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
        self.assertEqual(url, github["open"][0]["url"])
        self.assertTrue(github["open"][0]["ref"].startswith(f"progress/{self.spec.lane}-"))
        self.assertIn(["git", "switch", "-c", github["open"][0]["ref"]], github["calls"])
        # Plain REST pages, decoded by the dispatcher: neither `--paginate` nor `--jq` is sent.
        self.assertEqual([c for c in github["calls"] if c[:2] == ["gh", "api"]][0][:4],
                         ["gh", "api", f"repos/{d.runner.RECORDS_PROOF_REPO}/pulls?state=open&base=main&per_page=100&page=1"
                          "&sort=created&direction=asc"])

    def test_a_refused_progress_pr_is_recorded_for_the_lead_and_the_reservations_are_pushed(self):
        """20 Dec 2026: on a host whose `gh` shim exits 4, or with an App that cannot open pull
        requests (HTTP 403), the claim step stopped every lane with "gh exited 4". The PR is only a
        record: the branch is pushed and the pass carries `PR to open: <repo> <head> -> <base>`,
        with the refused call and its stderr, in place of the PR's URL. A refused REST call is first
        tried once more through `gh pr create`; refused there too, the record names both calls."""
        repo = d.runner.RECORDS_PROOF_REPO
        for code, stderr in ((4, "gh: unserved call"), (1, "gh: Resource not accessible by integration (HTTP 403)")):
            github, command = self.progress_github()
            refusals = []

            def refusing(*argv, cwd=None):
                if (argv[:2] == ("gh", "api") and argv[2] == f"repos/{repo}/pulls") or argv[:3] == ("gh", "pr", "create"):
                    refusals.append(subprocess.CalledProcessError(code, list(argv), stderr=stderr))
                    raise refusals[-1]
                return command(*argv, cwd=cwd)

            with self.subTest(exit=code), contextlib.redirect_stderr(io.StringIO()) as err, \
                    contextlib.ExitStack() as stack:
                for patched in self.progress_patches(refusing):
                    stack.enter_context(patched)
                progress = d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
            branch = next(c[3].removeprefix("HEAD:refs/heads/") for c in github["calls"]
                          if c[:3] == ["git", "push", "origin"])
            self.assertTrue(branch.startswith(f"progress/{self.spec.lane}-"))
            # The `gh pr create` that followed the refused REST call, then that call: both are named.
            self.assertTrue(progress.startswith(f"PR to open: {repo} {branch} -> main (gh exited {code}: gh pr create "
                                                f"--repo {repo} --base main --head {branch} "), progress)
            self.assertIn(f" (after gh exited {code}: gh api repos/{repo}/pulls --method POST -f base=main "
                          f"-f head={branch} ", progress)
            self.assertTrue(progress.endswith(f"| stderr: {stderr}))"), progress)
            self.assertEqual(progress, f"PR to open: {repo} {branch} -> main "
                             f"({d.reason(refusals[1])} (after {d.reason(refusals[0])}))")
            self.assertNotIn("\n", progress)
            self.assertEqual(github["open"], [], "nothing claimed a PR exists")
            self.assertEqual(err.getvalue().count("progress PR refused: " + progress), 1)
            # The branch is remembered for the next pass that is refused again.
            self.assertEqual(json.loads((self.args.state_dir / f"progress-{self.spec.lane}.json").read_text()),
                             dict(lane=self.spec.lane, branch=branch))

    def progress_pass(self, command):
        """One `progress_pr` pass against a `command` stand-in: what it records in place of the PR's URL."""
        with contextlib.ExitStack() as stack:
            for patched in self.progress_patches(command):
                stack.enter_context(patched)
            return d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)

    def pushed(self, github):
        """The branch each `git push` of the stand-in was asked to push to."""
        return [c[3].removeprefix("HEAD:refs/heads/") for c in github["calls"] if c[:3] == ["git", "push", "origin"]]

    def test_a_refused_progress_pr_lookup_pushes_the_branch_and_creates_no_pr(self):
        """A shim that refuses the listing (exit 4) hides the lane's open PRs, so whether one exists is
        unknown: no PR is created. The branch is pushed and the pass carries `PR to open: <repo> <head>
        -> main` with the refused call, in place of the URL."""
        repo = d.runner.RECORDS_PROOF_REPO
        unserved = subprocess.CalledProcessError(
            4, ["gh", "api", f"repos/{repo}/pulls?state=open&base=main&per_page=100&page=1&sort=created&direction=asc"],
            stderr="gh: unserved call")
        github, command = self.progress_github()
        hidden = f"progress/{self.spec.lane}-existing"
        github["open"].append({"number": 7, "ref": hidden, "url": "https://github.com/x/pull/7"})

        def refusing(*argv, cwd=None):
            if argv[:2] == ("gh", "api") and argv[2].startswith(f"repos/{repo}/pulls?"):
                raise unserved
            return command(*argv, cwd=cwd)

        with contextlib.redirect_stderr(io.StringIO()) as err:
            progress = self.progress_pass(refusing)
        branch, = self.pushed(github)
        self.assertTrue(branch.startswith(f"progress/{self.spec.lane}-"))
        self.assertEqual(progress, f"PR to open: {repo} {branch} -> main ({d.reason(unserved)})")
        self.assertEqual(err.getvalue(), "progress PR refused: " + progress + "\n")
        self.assertEqual([pr["number"] for pr in github["open"]], [7], "no PR was created beside the hidden one")
        # The hidden open PR is neither fetched nor based on: its rows are unknown to this pass.
        self.assertNotIn(["git", "fetch", "--quiet", "origin", f"refs/heads/{hidden}"], github["calls"])
        # The branch is remembered for the next pass that is refused again.
        self.assertEqual(json.loads((self.args.state_dir / f"progress-{self.spec.lane}.json").read_text()),
                         dict(lane=self.spec.lane, branch=branch))

    def test_a_gh_call_that_may_have_created_a_pr_still_stops_the_pass(self):
        """Only an outright refusal is tolerated. An HTTP 502 answer or a timeout may have created a PR,
        on the listing, on the REST creation or on the `gh pr create` that follows a refused one, so
        each stops the pass with the call named, is tried no further and records no PR to open."""
        repo = d.runner.RECORDS_PROOF_REPO
        failures = (subprocess.CalledProcessError(1, ["gh", "api", f"repos/{repo}/pulls"],
                                                  stderr="gh: HTTP 502: Bad Gateway (HTTP 502)"),
                    subprocess.TimeoutExpired(["gh", "api", f"repos/{repo}/pulls"], 120))
        for stage in ("listing", "creation", "fallback"):
            for failure in failures:
                github, command = self.progress_github()
                creates = []

                def failing(*argv, cwd=None):
                    if argv[:3] == ("gh", "pr", "create"):
                        creates.append(list(argv))
                        if stage == "fallback":
                            raise failure
                    if argv[:2] != ("gh", "api"):
                        return command(*argv, cwd=cwd)
                    if stage == "fallback" and argv[2] == f"repos/{repo}/pulls":
                        raise subprocess.CalledProcessError(4, list(argv), stderr="gh: unserved call")
                    if stage == "listing" and argv[2].startswith(f"repos/{repo}/pulls?") \
                            or stage == "creation" and argv[2] == f"repos/{repo}/pulls":
                        raise failure
                    return command(*argv, cwd=cwd)

                with self.subTest(call=stage, failure=type(failure).__name__), contextlib.ExitStack() as stack:
                    for patched in self.progress_patches(failing):
                        stack.enter_context(patched)
                    with self.assertRaises(type(failure)) as raised:
                        d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
                    self.assertIs(raised.exception, failure)
                    self.assertEqual(github["open"], [], "nothing claimed a PR exists")
                    self.assertFalse((self.args.state_dir / f"progress-{self.spec.lane}.json").exists())
                    self.assertEqual(len(creates), 1 if stage == "fallback" else 0, "a failed creation is not tried again")
        self.assertEqual(d.reason(failures[1]), "external command timed out")

    def test_a_failed_listing_of_closed_pull_requests_still_stops_the_pass(self):
        """A remembered branch is read as landed by the closed pull requests GitHub lists for its head.
        That listing is read like the open one: refused outright, it leaves the patch IDs to decide; an
        HTTP 502 answer or a timeout, which may hide a landing, stops the pass with the call named, the
        record kept and nothing pushed."""
        repo, lane = d.runner.RECORDS_PROOF_REPO, self.spec.lane
        old = f"progress/{lane}-0123456789ab"
        remembered = self.args.state_dir / f"progress-{lane}.json"
        for failure in (subprocess.CalledProcessError(
                1, ["gh", "api", f"repos/{repo}/pulls?state=closed"], stderr="gh: HTTP 502: Bad Gateway (HTTP 502)"),
                subprocess.TimeoutExpired(["gh", "api", f"repos/{repo}/pulls?state=closed"], 120)):
            with self.subTest(failure=type(failure).__name__):
                d.save(remembered, dict(lane=lane, branch=old))
                github, hosted = self.progress_github()

                def origin(*argv, cwd=None):
                    if argv[:2] == ("git", "ls-remote"):
                        return f"{'a' * 40}\trefs/heads/{old}"
                    if argv[:2] == ("gh", "api") and "state=closed" in argv[2]:
                        raise failure
                    if argv[:3] == ("git", "merge-tree", "--write-tree"):
                        return "b" * 40
                    return "c" * 40 if argv[:2] == ("git", "rev-parse") else hosted(*argv, cwd=cwd)

                with self.assertRaises(type(failure)) as raised:
                    self.progress_pass(origin)
                self.assertIs(raised.exception, failure)
                self.assertEqual(self.pushed(github), [], "nothing is pushed for an unknown listing")
                self.assertEqual(json.loads(remembered.read_text()), dict(lane=lane, branch=old))

    def test_passes_refused_a_progress_pr_again_and_again_leave_one_branch_and_one_pr_to_open(self):
        """A host whose `gh` is refused on every pass used to cut a new `progress/<lane>-<hex>` branch
        each time, so the Lead had a PR to open for each of them. The branch a pass pushed without
        opening its PR is kept in the lane's state directory: a later pass that is refused again, on
        the listing or on the creation, records on that branch and names the same PR to open."""
        repo = d.runner.RECORDS_PROOF_REPO
        for stage in ("listing", "creation"):
            with self.subTest(refused_at=stage):
                github, hosted = self.progress_github()

                def refused_call(endpoint):
                    return (endpoint.startswith(f"repos/{repo}/pulls?") if stage == "listing"
                            else endpoint == f"repos/{repo}/pulls")

                def refusing(*argv, cwd=None):
                    # Refused on the REST call and on the `gh pr create` that follows it.
                    if argv[:2] == ("gh", "api") and refused_call(argv[2]) or argv[:3] == ("gh", "pr", "create"):
                        github["calls"].append(list(argv))
                        raise subprocess.CalledProcessError(4, list(argv), stderr="gh: unserved call")
                    return hosted(*argv, cwd=cwd)

                with contextlib.redirect_stderr(io.StringIO()):
                    first = self.progress_pass(refusing)
                branch, = self.pushed(github)

                def origin(*argv, cwd=None):
                    # The first pass's branch is still on origin, with records of its own to land.
                    if argv[:2] == ("git", "ls-remote"):
                        return f"{'a' * 40}\trefs/heads/{branch}"
                    if argv[:3] == ("git", "merge-tree", "--write-tree"):
                        return "b" * 40
                    return "c" * 40 if argv[:2] == ("git", "rev-parse") else refusing(*argv, cwd=cwd)

                with contextlib.redirect_stderr(io.StringIO()):
                    second = self.progress_pass(origin)
                self.assertEqual(second, first)
                self.assertEqual(self.pushed(github), [branch, branch], "the second pass records on the first's branch")
                self.assertIn(["git", "switch", "--quiet", "-c", branch, "FETCH_HEAD"], github["calls"])
                posts = [c for c in github["calls"] if c[:2] == ["gh", "api"] and c[2] == f"repos/{repo}/pulls"]
                self.assertEqual(len(posts), 2 if stage == "creation" else 0, "a refused listing creates nothing")
                self.assertEqual(github["open"], [])
                self.assertEqual(json.loads((self.args.state_dir / f"progress-{self.spec.lane}.json").read_text()),
                                 dict(lane=self.spec.lane, branch=branch))

    def test_a_remembered_progress_branch_is_reused_only_while_it_still_has_records_to_land(self):
        """The branch is reused while it is on origin, merges cleanly into main and still holds records of
        its own. This repository lands pull requests by squash commit, which leaves the branch on origin
        outside main's history, so what landed is read as a merge: a branch whose records are all on main,
        one that no longer merges cleanly and one that is gone are each left for a fresh branch. Once a PR
        is opened or found, no branch needs remembering."""
        repo, lane = d.runner.RECORDS_PROOF_REPO, self.spec.lane
        remembered = self.args.state_dir / f"progress-{lane}.json"
        old = f"progress/{lane}-0123456789ab"
        listed = {"number": 7, "ref": f"progress/{lane}-existing", "url": "https://github.com/x/pull/7"}
        there, conflict = f"{'a' * 40}\trefs/heads/{old}", subprocess.CalledProcessError(1, ["git", "merge-tree"])
        for name, ref, merge, open_, expected in (
                ("gone", "", "b" * 40, [], None),
                ("landed", there, "c" * 40, [], None),
                ("conflicting", there, conflict, [], None),
                ("unlanded", there, "b" * 40, [], old),
                ("listed", there, "b" * 40, [listed], listed["ref"])):
            with self.subTest(origin=name):
                d.save(remembered, dict(lane=lane, branch=old))
                github, hosted = self.progress_github()
                github["open"].extend(open_)

                def origin(*argv, cwd=None):
                    if argv[:2] == ("git", "ls-remote"):
                        return ref
                    if argv[:3] == ("git", "merge-tree", "--write-tree"):
                        if merge is conflict:
                            raise conflict
                        return merge
                    return "c" * 40 if argv[:2] == ("git", "rev-parse") else hosted(*argv, cwd=cwd)

                with contextlib.redirect_stderr(io.StringIO()):
                    url = self.progress_pass(origin)
                branch, = self.pushed(github)
                self.assertEqual(url, github["open"][0]["url"], "the pass opened, or reused, the lane's one PR")
                if expected is None:  # A fresh branch from main; the remembered one is not based on.
                    self.assertNotEqual(branch, old)
                    self.assertTrue(branch.startswith(f"progress/{lane}-"))
                    self.assertIn(["git", "switch", "-c", branch], github["calls"])
                    self.assertNotIn(["git", "switch", "--quiet", "-c", old, "FETCH_HEAD"], github["calls"])
                else:
                    self.assertEqual(branch, expected)
                self.assertFalse(remembered.exists())

    TASKS = "\n".join(["| Card | Route | Depends | Paths | Proof | Status |", "| --- | --- | --- | --- | --- | --- |"]
                      + [f"| {card} record | N | — | `docs/a` | test | [ ] |"
                         for card in ("RS1.20", "RS1.19", "RS1.18", "RS1.17", "R1.1", "R1.2")])

    @staticmethod
    def row(card, holder=None):
        return f"| {card} record | N | — | `docs/a` | test | [ ]{' ' + holder if holder else ''} |"

    def progress_origin(self, refused):
        """A real origin for the real `progress_pr`: a bare repository and the dispatcher's checkout of
        its `main`, holding one plan's `tasks.md`. The clone's `origin` is the records repository's
        GitHub URL, rewritten to the bare repository, so every git call runs for real; only `gh` is
        answered here. Exit 4 refuses the pull request listing (`open`), the creation (`create`) or
        nothing (None). `self.closed` is GitHub's listing of closed pull requests: `(number, head)`."""
        home = Path(tempfile.mkdtemp(prefix="dispatch-origin-"))
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        self.remote, self.root, self.closed = home / "records.git", home / "records", []
        repo = d.runner.RECORDS_PROOF_REPO
        config = {"init.defaultBranch": "main", "user.name": "Test", "user.email": "test@example.invalid",
                  f"url.{self.remote}.insteadOf": f"https://github.com/{repo}.git"}
        env = {"GIT_CONFIG_COUNT": str(len(config))}
        for i, (key, value) in enumerate(config.items()):
            env[f"GIT_CONFIG_KEY_{i}"], env[f"GIT_CONFIG_VALUE_{i}"] = key, value
        for patcher in (patch.dict(os.environ, env), patch.object(d, "ROOT", self.root)):
            patcher.start()
            self.addCleanup(patcher.stop)
        real = d.command
        unserved = {"open": lambda endpoint: endpoint.startswith(f"repos/{repo}/pulls?"),
                    "create": lambda endpoint: endpoint == f"repos/{repo}/pulls"}.get(refused)

        def command(*argv, cwd=None):
            if argv[:3] == ("gh", "pr", "create"):
                # The fallback after a refused REST creation: a host that refuses one refuses both.
                if refused == "create":
                    raise subprocess.CalledProcessError(4, list(argv), stderr="gh: unserved call")
                self.fail(f"unexpected request {argv}")
            if argv[:2] != ("gh", "api"):
                return real(*argv, cwd=cwd)
            if unserved and unserved(argv[2]):
                raise subprocess.CalledProcessError(4, list(argv), stderr="gh: unserved call")
            if "state=closed" in argv[2]:
                return json.dumps([dict(number=number, head={"ref": ref}) for number, ref in self.closed])
            if argv[2].startswith(f"repos/{repo}/pulls?"):
                return "[]"  # The lane has no open progress PR.
            self.fail(f"unexpected request {argv}")

        self.stub(d, "command", side_effect=command)
        self.stub(d, "load_workspace", side_effect=lambda path, **_: Path(path))  # The clone itself.
        self.stub(d, "context", SimpleNamespace(path=Path("plans/125")))
        self.git("init", "--bare", str(self.remote), cwd=home)
        self.git("clone", "--quiet", str(self.remote), str(self.root), cwd=home)
        (self.root / "plans/125").mkdir(parents=True)
        (self.root / "plans/125/tasks.md").write_text(self.TASKS)
        self.git("add", "-A", cwd=self.root)
        self.git("commit", "-qm", "Plan 125 board", cwd=self.root)
        self.git("push", "-q", "-u", "origin", "main", cwd=self.root)

    def real_pass(self, *claims):
        """One `progress_pr` pass on the real origin, refused its PR; its transition claims each
        `(card, holder)` row in the clone. What it records in place of the PR's URL, and the branch it
        pushed: the head that line names."""
        def transition(ws, branch):
            path = ws / "plans/125/tasks.md"
            text = path.read_text()
            for card, holder in claims:
                text = text.replace(self.row(card), self.row(card, holder))
            path.write_text(text)

        with contextlib.redirect_stderr(io.StringIO()):
            line = d.progress_pr([self.job], "reservations", transition, self.args.state_dir)
        return line, line.split()[4]

    def remembered(self):
        return json.loads((self.args.state_dir / f"progress-{self.spec.lane}.json").read_text())["branch"]

    def land_by_squash(self, branch, number, *released):
        """The Lead opens the PR of `branch` and it lands by squash commit; a release then restores the
        rows of the `(card, holder)` pairs to their unclaimed text. The dispatcher's checkout
        fast-forwards to `main`, as it does before a pass."""
        self.git("fetch", "-q", "origin", f"refs/heads/{branch}", cwd=self.root)
        self.git("merge", "--squash", "FETCH_HEAD", cwd=self.root)
        self.git("commit", "-qm", f"Record {self.spec.lane} task reservations (#{number})", cwd=self.root)
        path = self.root / "plans/125/tasks.md"
        text = path.read_text()
        for card, holder in released:
            text = text.replace(self.row(card, holder), self.row(card))
        path.write_text(text)
        self.git("commit", "-qam", "Release 18: release the holders", cwd=self.root)
        self.git("push", "-q", "origin", "main", cwd=self.root)
        self.git("pull", "-q", "--ff-only", "origin", "main", cwd=self.root)

    def test_a_remembered_branch_that_landed_by_squash_is_left_for_a_fresh_one(self):
        """Real git against a real origin. This repository lands pull requests by squash commit, which
        leaves the branch on origin outside main's history: once a release restored its row on main, the
        trial merge read the old claim as records still to land, and the next refused pass recorded on
        that branch again, re-adding a holder main had released. A commit on origin's main since the
        merge-base with the stable patch ID of the branch's diff now marks it landed: its record is
        dropped and the pass cuts a fresh branch from main. Until then the branch is reused."""
        self.progress_origin("open")
        first, branch = self.real_pass(("RS1.18", "dependable-125-RS1.18-e1"))
        self.assertEqual(self.remembered(), branch)
        # Unlanded: the next refused pass records on the same branch and keeps its claim.
        second, again = self.real_pass(("RS1.17", "dependable-125-RS1.17-e1"))
        self.assertEqual((second, again, self.remembered()), (first, branch, branch))
        self.assertIn(self.row("RS1.18", "dependable-125-RS1.18-e1"), self.git("show", f"{branch}:plans/125/tasks.md"))
        self.land_by_squash(branch, 7, ("RS1.18", "dependable-125-RS1.18-e1"), ("RS1.17", "dependable-125-RS1.17-e1"))
        landed = self.git("rev-parse", branch)
        _, fresh = self.real_pass(("R1.1", "dependable-125-R1.1-e1"))
        self.assertNotEqual(fresh, branch)
        self.assertTrue(fresh.startswith(f"progress/{self.spec.lane}-"))
        self.assertEqual(self.remembered(), fresh)
        self.assertEqual(self.git("rev-parse", branch), landed, "nothing more is recorded on the landed branch")
        # Cut from main: its parent is main's tip, and its rows are main's plus this pass's own claim.
        self.assertEqual(self.git("rev-parse", f"{fresh}^"), self.git("rev-parse", "main"))
        self.assertEqual(self.git("show", f"{fresh}:plans/125/tasks.md"),
                         self.TASKS.replace(self.row("R1.1"), self.row("R1.1", "dependable-125-R1.1-e1")))

    def test_a_remembered_branch_with_a_closed_pull_request_is_left_for_a_fresh_one(self):
        """A squash landing keeps a branch's lines but not their context: with a neighbouring row on main
        changed first, the squash commit's patch ID differs from the branch's. GitHub's listing of closed
        pull requests for that head then marks the branch landed, where the host serves it; one for
        another head leaves the branch reusable."""
        self.progress_origin("create")
        _, branch = self.real_pass(("RS1.18", "dependable-125-RS1.18-e1"))
        self.closed = [(5, f"progress/{self.spec.lane}-0123456789ab")]
        _, again = self.real_pass(("RS1.17", "dependable-125-RS1.17-e1"))
        self.assertEqual((again, self.remembered()), (branch, branch))
        # Another lane's claim lands two rows away first, so the squash commit's context differs.
        path = self.root / "plans/125/tasks.md"
        path.write_text(path.read_text().replace(self.row("RS1.20"), self.row("RS1.20", "other-125-RS1.20-e1")))
        self.git("commit", "-qam", "Another lane claims a neighbouring row", cwd=self.root)
        self.git("push", "-q", "origin", "main", cwd=self.root)
        self.land_by_squash(branch, 8, ("RS1.18", "dependable-125-RS1.18-e1"), ("RS1.17", "dependable-125-RS1.17-e1"))

        def ids(*argv):
            """The stable patch IDs of a patch read on the origin, where every commit is."""
            done = subprocess.run(["git", "-C", str(self.remote), "patch-id", "--stable"], input=self.git(*argv),
                                  check=True, capture_output=True, text=True)
            return {line.split()[0] for line in done.stdout.splitlines()}

        base = self.git("merge-base", "main", branch)
        self.assertFalse(ids("diff", base, branch) & ids("log", "--no-merges", "--patch", f"{base}..main", "--",
                                                       "plans/125/tasks.md"),
                         "no commit on main carries the branch's patch ID")
        # The trial merge alone would reuse the branch: it is clean and reads the old claims as records.
        self.assertNotEqual(self.git("merge-tree", "--write-tree", "main", branch).split()[0],
                            self.git("rev-parse", "main^{tree}"))
        self.closed = [(8, branch)]
        _, fresh = self.real_pass(("R1.1", "dependable-125-R1.1-e1"))
        self.assertNotEqual(fresh, branch)
        self.assertEqual(self.remembered(), fresh)
        self.assertEqual(self.git("show", f"{fresh}:plans/125/tasks.md"),
                         self.git("show", "main:plans/125/tasks.md").replace(
                             self.row("R1.1"), self.row("R1.1", "dependable-125-R1.1-e1")))

    def test_a_remembered_branch_that_is_not_the_lanes_progress_branch_is_dropped(self):
        """The record names the branch a refused pass records on and pushes to. One that is not this
        lane's `progress/<lane>-…` — `main`, a task branch, another lane's — is never recorded on: the
        record is dropped and a fresh branch is cut from main."""
        self.progress_origin("open")
        main = self.git("rev-parse", "main")
        for foreign in ("main", f"task/125/{self.spec.card}", f"progress/{self.spec.lane}",
                        f"progress/{self.spec.lane}x-0123456789ab", "progress/other-0123456789ab"):
            with self.subTest(branch=foreign):
                d.save(self.args.state_dir / f"progress-{self.spec.lane}.json", dict(lane=self.spec.lane, branch=foreign))
                _, fresh = self.real_pass(("RS1.18", "dependable-125-RS1.18-e1"))
                self.assertNotEqual(fresh, foreign)
                self.assertEqual(self.remembered(), fresh)
                self.assertEqual(self.git("rev-parse", "main"), main)
                heads = self.git("for-each-ref", "--format=%(refname)").splitlines()
                self.assertEqual(f"refs/heads/{fresh}" in heads, True)
                self.assertEqual(f"refs/heads/{foreign}" in heads, foreign == "main")

    def test_the_progress_pr_listing_reads_every_page_and_never_stops_at_a_full_hundredth(self):
        """The listing is paged oldest first until a short page. The lane's PR on the second page is
        found behind a full first one; a repository whose open pull requests to main fill a hundred
        pages is refused rather than read as holding none of the lane's."""
        repo = d.runner.RECORDS_PROOF_REPO
        listed = {"number": 7, "ref": f"progress/{self.spec.lane}-existing", "url": "https://github.com/x/pull/7"}
        full = [dict(number=1000 - i, html_url=f"https://github.com/x/pull/{1000 - i}", head={"ref": f"feature/{i}"})
                for i in range(100)]
        github, command = self.progress_github()

        def paged(github, hosted, lane_pr_second):
            """Pages of 100 other pull requests; with `lane_pr_second`, the lane's PR alone on page 2."""
            def run(*argv, cwd=None):
                if argv[:2] == ("gh", "api") and argv[2].startswith(f"repos/{repo}/pulls?"):
                    github["calls"].append(list(argv))
                    page = int(argv[2].rsplit("page=", 1)[1].split("&")[0])
                    return json.dumps([dict(listed, html_url=listed["url"], head={"ref": listed["ref"]})]
                                      if lane_pr_second and page == 2 else full)
                return hosted(*argv, cwd=cwd)
            return run

        pages = f"repos/{repo}/pulls?state=open&base=main&per_page=100&page="
        listed_calls = [pages + "1&sort=created&direction=asc", pages + "2&sort=created&direction=asc"]
        github, command = self.progress_github()
        url = self.progress_pass(paged(github, command, True))
        self.assertEqual(url, listed["url"])
        self.assertEqual(self.pushed(github), [listed["ref"]], "the lane's PR behind the full first page is reused")
        self.assertEqual([c[2] for c in github["calls"] if c[:2] == ["gh", "api"] and c[2].startswith(pages)],
                         listed_calls)
        # A hundred full pages: the lane's PR may be on the hundred-and-first, so the listing is refused.
        github, command = self.progress_github()
        with contextlib.ExitStack() as stack:
            for patched in self.progress_patches(paged(github, command, False)):
                stack.enter_context(patched)
            with self.assertRaisesRegex(ValueError, "100 pages of 100"):
                d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
        self.assertEqual([c[2] for c in github["calls"] if c[:2] == ["gh", "api"] and c[2].startswith(pages)],
                         [pages + f"{page}&sort=created&direction=asc" for page in range(1, 101)])
        self.assertEqual(self.pushed(github), [], "nothing was pushed for an unknown listing")

    def test_a_failed_push_or_refused_claim_still_stops_the_pass(self):
        """Only a refused PR lookup or creation is tolerated. A progress branch that could not be
        pushed, or a claim the board refused, stops the pass and names the call."""
        github, command = self.progress_github()

        def unpushable(*argv, cwd=None):
            if argv[:3] == ("git", "push", "origin"):
                raise subprocess.CalledProcessError(128, list(argv), stderr="fatal: remote error: denied")
            return command(*argv, cwd=cwd)

        with contextlib.ExitStack() as stack:
            for patched in self.progress_patches(unpushable):
                stack.enter_context(patched)
            with self.assertRaises(subprocess.CalledProcessError) as raised:
                d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
        # The reason names the push that failed and GitHub's last stderr line.
        self.assertEqual(d.reason(raised.exception), "git exited 128: " + shlex.join(raised.exception.cmd)
                         + " | stderr: fatal: remote error: denied")
        self.assertEqual(d.reason(subprocess.CalledProcessError(2, ["codex", "exec", "--model", "x"], stderr="private")),
                         "codex exited 2", "a worker command's arguments stay out of a recorded reason")
        def refused(ws, branch):
            raise ValueError("claim refused for 125/RS1.18: held")

        with contextlib.ExitStack() as stack:
            for patched in self.progress_patches(command):
                stack.enter_context(patched)
            with self.assertRaisesRegex(ValueError, "claim refused"):
                d.progress_pr([self.job], "reservations", refused, self.args.state_dir)
        self.assertEqual(github["open"], [], "a refused claim opens no PR")

    def test_a_claim_pass_reaches_no_github_pull_request_at_all(self):
        """The pass itself, 20 Dec 2026: card 141/EX-12 was admitted and then recorded RECONCILE with
        "gh exited 4" and no head, and no worker started — the claim could not open the PR that
        carried its transitory cells. A claim opens no PR at all now: it posts the board's
        RESERVATION — the holder `task ready --held` and admission already read — starts the worker
        and calls no GitHub command, so no GitHub answer can stop a lane from starting."""
        self.stub(d, "current")
        self.stub(d, "queue", self.report)
        self.stub(d, "prepare", self.job)
        self.stub(d, "check_holder")
        self.stub(d, "invoke", SimpleNamespace(ok=True, posted=[RESERVATION]))
        run = self.stub(d, "run_one", dict(status="PROOF_PENDING"))
        real = d.command
        calls = []

        def unserved(*argv, **kwargs):
            calls.append(list(argv))
            if argv[0] == "gh":
                raise subprocess.CalledProcessError(4, list(argv), stderr="gh: unserved call")
            return real(*argv, **kwargs)

        with patch.object(d, "command", side_effect=unserved), contextlib.redirect_stderr(io.StringIO()):
            report = d.tick(self.args)
        run.assert_called_once()
        running = run.call_args.args[0]
        self.assertEqual(replace(running, generation=""), self.job)
        receipt, = d.receipts(self.args.state_dir)
        self.assertEqual(receipt["generation"], running.generation)
        self.assertEqual((receipt["status"], receipt["holder"], receipt["progress"]),
                         ("CLAIMED", self.job.holder, RESERVATION))
        self.assertEqual((report["progress"], report["results"]), (RESERVATION, [dict(status="PROOF_PENDING")]))
        self.assertNotIn("error", report)
        self.assertEqual([argv for argv in calls if argv[0] == "gh"], [], "a claim asks GitHub for nothing")
        self.assertEqual([argv[:2] for argv in calls
                          if argv[:2] not in (["git", "config"], ["git", "remote"])],
                         [["git", "clone"]],
                         "one throwaway local clone to claim in, carrying ROOT's own origin URL, "
                         "and no branch or push")

    def test_refused_claim_in_batch_writes_no_phantom_reconcile_for_unclaimed_jobs(self):
        """TOOL-FAULT dispatch-phantom-reconcile-on-abort: when a batch's task-claim refuses one
        card without posting, neither the refused card nor later unreached cards leave phantom
        RECONCILE receipts on disk; only cards whose claim actually posted (or failed uncertainly)
        record RECONCILE."""
        first = replace(self.job, holder="dependable-125-R1.1-e1",
                        spec=replace(self.spec, card="R1.1"), paths=("docs/a",))
        refused = replace(self.job, holder="dependable-125-R1.2-e1",
                          spec=replace(self.spec, card="R1.2"), paths=("docs/b",))
        later = replace(self.job, holder="dependable-125-R1.3-e1",
                        spec=replace(self.spec, card="R1.3"), paths=("docs/c",))
        by_key = {"125/R1.1": first, "125/R1.2": refused, "125/R1.3": later}
        self.stub(d, "current")
        self.stub(d, "queue", dict(self.report, candidates=[
            ("125", "R1.1", "START"), ("125", "R1.2", "START"), ("125", "R1.3", "START"),
        ]))
        self.stub(d, "prepare", side_effect=lambda key, *a, **k: by_key[key])
        self.stub(d, "check_holder")
        self.stub(d, "run_one")

        def fake_invoke(ws, transition, argv):
            if argv[1] == "R1.1":
                return SimpleNamespace(ok=True, posted=[RESERVATION], render=lambda: "ok")
            return SimpleNamespace(ok=False, posted=[], render=lambda: "guard refused R1.2")

        self.stub(d, "invoke", side_effect=fake_invoke)
        with self.assertRaisesRegex(ValueError, "claim refused for 125/R1.2"):
            d.tick(self.args)
        rows = d.receipts(self.args.state_dir)
        self.assertEqual([(r["holder"], r["status"]) for r in rows],
                         [(first.holder, "RECONCILE")],
                         "only the already-claimed card records RECONCILE; refused and unreached cards write nothing")
        self.assertFalse((self.args.state_dir / f"{refused.holder}.json").exists())
        self.assertFalse((self.args.state_dir / f"{later.holder}.json").exists())

    def test_cli_pass_surfaces_native_only_x_card_in_attention(self):
        """An ordinary CLI pass that skips a READY X/S card bound to a native transport records
        an explicit TRANSPORT attention note rather than silently dropping the card."""
        self.args.plan = None
        permit = dict(self.permit, managed_profile="modal-v1",
                      routes={"N": dict(transport="cli", model=d.modal.MANAGED_DEEPSEEK_MODEL, effort="default"),
                              "X": dict(d.MANAGED_XHARD), "S": dict(d.MANAGED_SHARD)})
        del permit["astra"]
        brief = dict(lane="portable-generation", state="running", go="go",
                     plans=[("133", "Modal")], branches=[], role="dispatcher")
        self.stub(d, "scope", (Path("releases/18/briefs/portable-generation.md"), "Programmatic dispatch: on\nEmber: on", brief))
        self.stub(d, "lane_dispatcher", {"name": "disp", "session": "s", "plans": ["133"]})
        self.stub(d, "dispatch_mode", "programmatic")
        self.stub(d.dev, "_dev_lane_limits", (["133"], 4, 4, None))
        self.stub(d.dev, "_dev_split_active_plans", (["133"], []))
        self.stub(d.dev, "_dev_lane_ember", (True, None))
        self.stub(d.dev, "_dev_reads_once", side_effect=contextlib.nullcontext)
        self.stub(d, "load_workspace", SimpleNamespace())

        def fake_ready(ws, opts):
            self.assertFalse(opts.dispatch_filter("133", "M9", "X"))
            return []

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=fake_ready)
        report = d.queue(self.args, permit)
        self.assertTrue(any("TRANSPORT [133] M9" in line and "--native-parent" in line for line in report["attention"]),
                        report["attention"])

    def test_progress_pr_falls_back_to_gh_pr_create_when_broker_declines_write_api(self):
        repo = d.runner.RECORDS_PROOF_REPO
        calls = []

        def broker_command(*argv, cwd=None):
            calls.append(list(argv))
            if argv[:2] == ("gh", "api") and argv[2].startswith(f"repos/{repo}/pulls?"):
                return "[]"  # The lane's open progress PRs, as one plain REST page: none.
            if argv[:2] == ("gh", "api") and argv[2] == f"repos/{repo}/pulls":
                raise subprocess.CalledProcessError(4, list(argv), stderr="gh: To use GitHub CLI in automation")
            if argv[:3] == ("gh", "pr", "create"):
                return f"https://github.com/{repo}/pull/9123"
            return ""

        with patch.object(d, "command", side_effect=broker_command), \
                patch.object(d, "load_workspace"), \
                patch.object(d, "context", return_value=SimpleNamespace(path=Path("plans/125"))), \
                patch.object(d.tempfile, "TemporaryDirectory",
                             lambda **kw: contextlib.nullcontext(tempfile.mkdtemp())):
            url = d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
        self.assertEqual(url, f"https://github.com/{repo}/pull/9123")
        pr_creates = [c for c in calls if c[:3] == ["gh", "pr", "create"]]
        self.assertEqual(len(pr_creates), 1)
        self.assertIn("--repo", pr_creates[0])
        self.assertIn(repo, pr_creates[0])
        self.assertIn("--base", pr_creates[0])
        self.assertIn("main", pr_creates[0])

    def test_progress_pr_rejects_unexpected_gh_pr_create_output(self):
        repo = d.runner.RECORDS_PROOF_REPO

        calls = []

        def bad_broker(*argv, cwd=None):
            calls.append(list(argv))
            if argv[:2] == ("gh", "api") and argv[2].startswith(f"repos/{repo}/pulls?"):
                return "[]"
            if argv[:2] == ("gh", "api") and argv[2] == f"repos/{repo}/pulls":
                raise subprocess.CalledProcessError(4, list(argv))
            if argv[:3] == ("gh", "pr", "create"):
                return "not-a-pr-url"
            return ""

        with patch.object(d, "command", side_effect=bad_broker), \
                patch.object(d, "load_workspace"), \
                patch.object(d, "context", return_value=SimpleNamespace(path=Path("plans/125"))), \
                patch.object(d.tempfile, "TemporaryDirectory",
                             lambda **kw: contextlib.nullcontext(tempfile.mkdtemp())):
            with self.assertRaisesRegex(ValueError, "unexpected gh pr create output"):
                d.progress_pr([self.job], "reservations", lambda ws, branch: None, self.args.state_dir)
        # The PR may exist: nothing is tried after it and no PR to open is recorded.
        self.assertEqual(sum(c[:3] == ["gh", "pr", "create"] for c in calls), 1)
        self.assertFalse((self.args.state_dir / f"progress-{self.spec.lane}.json").exists())

    def test_several_reserved_starts_run_in_one_pass(self):
        """Two claimed holders that never started both run in one pass. A third whose start is
        refused is skipped once, and the paths the first two reserve still hold for what follows."""
        self.stub(d, "current")
        first = replace(self.job, holder="timeline-fit-125-RS1.18-e1", reserved=True)
        second = replace(self.job, holder="timeline-fit-125-R1.1-e1", paths=("docs/two",),
                         spec=replace(self.spec, card="R1.1"), reserved=True)
        refused = replace(self.job, holder="timeline-fit-125-R1.2-e1", spec=replace(self.spec, card="R1.2"))
        overlap = replace(second, holder="timeline-fit-125-R1.3-e1", spec=replace(self.spec, card="R1.3"))
        candidates = [("125", "RS1.18", "EMBER"), ("125", "R1.1", "EMBER"), ("125", "R1.2", "EMBER"),
                     ("125", "R1.3", "EMBER")]

        def queue(args, permit=None, *, snapshot=None):
            snapshot.limits = (args.plan, 4, 4, [], candidates)
            snapshot.select = lambda excluded: []
            return dict(self.report, candidates=list(candidates), holds=[], skipped=[])

        jobs = {"125/RS1.18": first, "125/R1.1": second, "125/R1.2": refused, "125/R1.3": overlap}

        def prepare(key, *a):
            if key == "125/R1.2":
                raise ValueError("remote task branch already exists")
            return jobs[key]

        self.stub(d, "queue", side_effect=queue)
        self.stub(d, "prepare", side_effect=prepare)
        self.stub(d, "check_holder")
        progress_pr = self.stub(d, "progress_pr")
        run = self.stub(d, "run_one")
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task="125/R1.2", reason="remote task branch already exists"),
                                             dict(task="125/R1.3", reason="reserved path overlap")])
        self.assertEqual([c.args[0].holder for c in run.call_args_list], [first.holder, second.holder])
        # A pass of reserved starts alone claims nothing and opens no progress PR.
        progress_pr.assert_not_called()
        self.assertEqual(sorted(r["holder"] for r in d.receipts(self.args.state_dir)),
                         sorted([first.holder, second.holder]))

    def test_an_auto_granted_card_starts_under_the_reservation_the_board_holds(self):
        """A `grant_ready` card claimed by hand, HELD and never started: no grant names its holder."""
        permit = self.grant_ready()
        holder = "dependable-125-RS1.18-e1"
        held = f"HELD [125] RS1.18 by {holder} chat: none base: none state: unstarted act-on: 7766406779"
        self.stub(d, "plan_tasks", (
            "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| RS1.18 Record | N | — | astrid-dev records | test_check_docs.py | [ ] holder: {holder} |\n"))
        reserved = ("125", "RS1.18", "EMBER")
        # The reader admits it as a reserved start, ahead of any other candidate and without a free slot.
        lines = [held, "ADMIT START [125] RS1.22"]
        self.assertEqual(d.reserved_starts(permit, lines, None, True, 125, []), [reserved])
        self.assertEqual(d.admissions(lines, 125, 1, 1, [], [reserved]), [reserved])
        # A holder that already started admits nothing.
        started = held.replace("chat: none base: none state: unstarted", "chat: ember:1 base: abcdef state: active")
        self.assertEqual(d.reserved_starts(permit, [started], None, True, 125, []), [])
        self.stub(d, "context", SimpleNamespace(rows=self.rows, number=125))
        self.chain = self.stub(d.dev, "_dev_holder_chain", [(holder, 1)])
        self.held = self.stub(d.dev, "_dev_open_reservation", holder)
        self.stub(d.dev, "_dev_comments", [])
        self.stub(d.dev, "_dev_board_posts", [])
        self.stub(d, "board_orchestrators", set())
        self.unstarted = self.stub(d.dev, "_dev_holder_states", [
            dict(card="RS1.18", holder=holder, state="unstarted", chat=None, base=None)])
        job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        grant = dict(self.DERIVED["125/RS1.18"], holder=holder)
        self.assertEqual((job.holder, job.reserved, job.retry_tip), (holder, True, ""))
        # The derived grant binds the reservation like a written one: the same guards and proof authority.
        self.assertEqual(job.authority, d.proof_authority(permit, job.spec, grant))
        d.record(self.args.state_dir, job, "PROOF_PENDING", worker_base=job.expected_base, worker_sha="b" * 40,
                 base_sha=job.expected_base, head_sha="b" * 40, branch=f"task/125/{job.spec.card}",
                 selectors="test_check_docs.py", workflow=".github/workflows/focused-proof.yml", run_attempt=1,
                 run_id=7, run_url=f"https://github.com/{job.spec.repo}/actions/runs/7",
                 proof_deadline="2099-01-01T00:00:00+00:00", authority=job.authority)
        poll = self.stub(d, "proof_step", dict(status="READY-PROOF", proof_state="success"))
        d.resume_proof(self.args, permit, holder)
        self.assertEqual(poll.call_args.args[0].authority, job.authority)
        # A holder that already started, or one the board released, is no first start: it needs a retry grant.
        self.unstarted.return_value = [dict(card="RS1.18", holder=holder, state="active")]
        with self.assertRaisesRegex(ValueError, "already started"):
            d.prepare("125/RS1.18", "EMBER", permit, self.args)
        self.held.return_value = None
        with self.assertRaisesRegex(ValueError, "previous attempt exists"):
            d.prepare("125/RS1.18", "EMBER", permit, self.args)
        # A card the permit grants itself still names its holder to start a reserved one.
        permit["cards"]["125/RS1.18"] = dict(self.DERIVED["125/RS1.18"])
        self.held.return_value = holder
        self.unstarted.return_value = [dict(card="RS1.18", holder=holder, state="unstarted")]
        with self.assertRaisesRegex(ValueError, "previous attempt exists"):
            d.prepare("125/RS1.18", "EMBER", permit, self.args)
        lines = ["HELD [125] RS1.22 by dependable-125-RS1.22-e1 chat: none base: none state: unstarted act-on: 1"]
        self.assertEqual(d.reserved_starts(permit, lines, None, True, 125, []), [])

    def test_an_auto_granted_card_leaves_another_sessions_reservation_unstarted(self):
        """A card claimed by hand for another session's own chat: the pass skips it and says why."""
        permit = self.grant_ready()
        holder = "h3-orchestrator"
        claimed = {"RS1.18": holder}
        self.stub(d.dev, "_dev_open_reservation", side_effect=lambda ctx, board, card: claimed.get(card))
        self.stub(d.dev, "_dev_holder_chain", side_effect=lambda ctx, board, card: [(claimed[card], 1)] if card in claimed else [])
        self.stub(d.dev, "_dev_holder_states", side_effect=lambda posts, *a: [
            dict(card=card, holder=name, state="unstarted") for card, name in claimed.items()])
        self.stub(d, "plan_tasks", (
            "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| RS1.18 Record | N | — | astrid-dev records | test_check_docs.py | [ ] holder: {holder} |\n"))
        self.stub(d.dev, "_dev_lane_ember", (True, None))
        self.stub(d.dev, "_dev_comments", [])
        self.stub(d, "context", SimpleNamespace(rows=self.rows, number=125))
        self.stub(d, "board_orchestrators", set())

        def reservation(session):
            """The board's open RESERVATION of RS1.18, posted by `session` under the claimed name."""
            name = claimed["RS1.18"]
            body = (f"from_session: {session}\ntype: STATUS\n\nRESERVATION RS1.18 holder: {name}\n\n"
                    f"<!-- otto:plan:125:task:RS1.18:holder:{name} -->\n")
            self.stub(d.dev, "_dev_board_posts", [dict(id="1", kind="STATUS", sender=session, body=body)])

        reservation("h3-orchestrator")
        with self.assertRaisesRegex(ValueError, "reserved by another session"):
            d.prepare("125/RS1.18", "EMBER", permit, self.args)
        # The pass skips the card with that reason and still grants the cards beside it.
        held = f"HELD [125] RS1.18 by {holder} chat: none base: none state: unstarted act-on: 7766406779"

        def ready(ws, args):
            lines = [held] + [f"ADMIT EMBER [125] {row.task_id}" for row in self.rows[1:]]
            if getattr(args, "dispatch_snapshot", None) is not None:
                args.dispatch_snapshot.select = lambda excluded: [
                    line for line in lines if line.split()[-1] not in {key.split("/")[1] for key in excluded}]
            return lines

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task="125/RS1.18", reason="reserved by another session")])
        self.assertEqual(sorted(report["auto_granted"]), ["125/RS1.19", "125/RS1.22"])
        self.assertEqual(sorted(p["card"] for p in report["prepared"]), ["RS1.19", "RS1.22"])
        # The permit's own session's claim, or a name the dispatcher mints for the card, is started.
        reservation("deploy")
        job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        self.assertEqual((job.holder, job.reserved), (holder, True))
        minted = "dependable-125-RS1.18-e1"
        claimed["RS1.18"] = minted
        reservation("h3-orchestrator")
        job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        self.assertEqual((job.holder, job.reserved), (minted, True))

    # Gap: a worker's pass that died left a RUNNING receipt, its paths reserved and its ledger open.

    def dead_running(self, job, ledger=None, **fields):
        """`job`'s RUNNING receipt, written by a process that has since exited: its runner is gone and
        it wrote nothing terminal. With `ledger`, its open reservation names a worker that exited as
        well: a verified death. Without one, a Muse or Codex CLI worker that no ledger names."""
        code = ("import dataclasses, json, subprocess, sys; from pathlib import Path; sys.path.insert(0, %r)\n"
                "import test_ember_runner as fixtures, glm_runner, task_dispatch as d\n"
                "job, ledger, state, fields = json.loads(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), json.loads(sys.argv[4])\n"
                "spec = dataclasses.replace(fixtures.EmberRunnerTests()._spec(), claims_left=job.pop('claims_left'),\n"
                "                          plan=job.pop('plan'), card=job.pop('card'))\n"
                "if ledger:\n"
                "    attempt = glm_runner.reserve_attempt(Path(ledger), 50, 10, job['holder'], route='deepseek-flash')\n"
                "    worker = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)'],\n"
                "                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
                "    glm_runner.name_worker(Path(ledger), attempt, glm_runner.process_identity(worker.pid))\n"
                "    worker.kill()\n"
                "    worker.wait()\n"
                "d.record(state, d.Job(spec, job['holder'], 'deepseek-flash' if ledger else job['provider'],\n"
                "                      d.runner.DEFAULT_MODEL, None, tuple(job['paths']),\n"
                "                      recovery=job['recovery'],\n"
                "                      modal_binding={'ledger': ledger, 'ceiling': 50, 'reserve': 10} if ledger else None),\n"
                "         'RUNNING', **dict({'base_sha': 'a' * 40}, **fields))\n"
                ) % str(Path(__file__).resolve().parent)
        subprocess.run([sys.executable, "-c", code,
                        json.dumps(dict(holder=job.holder, provider=job.provider, paths=job.paths, plan=job.spec.plan,
                                        card=job.spec.card, recovery=job.recovery, claims_left=job.spec.claims_left)),
                        str(ledger or ""), str(self.args.state_dir),
                        json.dumps(dict(fields, **({"ledger": str(ledger)} if ledger else {})))],
                       check=True, capture_output=True, env=dict(os.environ, MODAL_PROXY_TOKEN="fixture"))

    def test_a_dead_runner_is_recorded_died_its_ledger_settled_and_its_paths_freed(self):
        """Steerable Motion PK-1 and Fixes S35-2dL (16 Dec): a DeepSeek worker's pass died, its
        receipt stayed RUNNING and blocked the next card by reserved path overlap, and its ledger
        reservation stayed open. The next pass records DIED before it admits anything."""
        state = self.args.state_dir
        ledger = state.parent / "deepseek-flash-ledger.json"
        holder = "dependable-125-RS1.18-e1"
        self.dead_running(replace(self.job, holder=holder), ledger)
        live = replace(self.job, holder="dependable-125-R1.2-e1", spec=replace(self.spec, card="R1.2"),
                       paths=("docs/other",))
        d.record(state, live, "RUNNING")
        self.assertIn(d.receipts(state)[0]["status"], d.ACTIVE)
        self.assertEqual(d.modal.ledger_totals(json.loads(ledger.read_text())),
                         dict(settled=0.0, reserved=10.0, uncertain=[]))
        self.stub(d, "current")
        # The next card writes the same path: it starts once the dead holder's receipt is terminal.
        other = replace(self.job, holder="dependable-125-R1.1-e1", spec=replace(self.spec, card="R1.1"))
        self.report["candidates"] = [("125", "R1.1", "EMBER")]
        self.stub(d, "queue", self.report)
        self.stub(d, "prepare", other)
        self.stub(d, "claim", "progress-url")
        run = self.stub(d, "run_one", side_effect=lambda job, *a, **k: dict(status="BLOCKED", card=job.spec.card))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.tick(self.args)
        self.assertEqual(err.getvalue().splitlines(), ["RECOVERED 125/RS1.18"])
        self.assertEqual((report["recovered"], report["skipped"]), (["125/RS1.18"], []))
        run.assert_called_once()
        rows = {r["holder"]: r for r in d.receipts(state)}
        died, running = rows[holder], rows[live.holder]
        self.assertEqual((died["status"], running["status"]), ("DIED", "RUNNING"))  # A live runner is left alone.
        self.assertEqual(rows[other.holder]["status"], "CLAIMED")  # The next card was admitted.
        self.assertRegex(died["reason"], r"^runner \d+ is gone and left no terminal receipt$")
        self.assertIn(f"Grant holder {holder} for one recovery under its open reservation", died["action"])
        attempt, = json.loads(ledger.read_text())["attempts"]
        self.assertEqual(died["ledger_settled"], [dict(attempt=attempt, label=holder, charge=10.0)])
        self.assertEqual(d.modal.ledger_totals(json.loads(ledger.read_text())),
                         dict(settled=10.0, reserved=0.0, uncertain=[]))
        record = json.loads(d.modal.exit_record(ledger, attempt).read_text())
        self.assertEqual((record["status"], record["exit"]), ("DIED", None))
        self.assertNotIn("DIED", d.ACTIVE)
        self.assertEqual(d.recover_runners(state, self.args.base_dir), [])  # Nothing is recovered twice.

    def test_the_same_holder_recovers_once_under_its_open_reservation(self):
        """A DIED receipt admits one more start under the same holder, never a new delivery; the dead
        worker's checkout keeps its unpushed work but no longer holds the task branch."""
        holder = self.reserved_setup()
        state, clone = self.args.state_dir, self.args.base_dir / "astrid-dev"
        main = self.git("rev-parse", "main")
        ledger = state.parent / "deepseek-flash-ledger.json"
        self.dead_running(replace(self.job, holder=holder), ledger, base_sha=main)
        self.git("fetch", "-q", "origin", cwd=clone)
        retained = state / "worktrees" / "dead"
        self.git("worktree", "add", "--no-track", "-b", "task/125/RS1.18", str(retained.resolve()), "origin/main",
                 cwd=clone)
        (retained / "inputs.md").write_text("unpushed work\n")
        self.assertEqual(d.recover_runners(state, self.args.base_dir), ["125/RS1.18"])
        died, = d.receipts(state)
        self.assertEqual(died["worktree"], str(retained.resolve()))
        self.assertIn(f"Unpushed work is kept in {retained.resolve()}.", died["action"])
        self.assertEqual((retained / "inputs.md").read_text(), "unpushed work\n")
        for cwd, args in ((clone, ("rev-parse", "--verify", "-q", "refs/heads/task/125/RS1.18")),
                          (retained, ("symbolic-ref", "-q", "HEAD"))):
            with self.subTest(cwd=cwd), self.assertRaises(subprocess.CalledProcessError):
                self.git(*args, cwd=cwd)
        # The board shows the holder as started: its grant admits it once, with the DIED receipt.
        self.stub(d, "landing_card", False)
        self.stub(d, "plan_tasks", (
            "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| RS1.18 Record | N | — | astrid-dev records | test_check_docs.py | [ ] holder: x |\n"))
        started = f"HELD [125] RS1.18 by {holder} chat: ember:{holder} base: {main} state: stale act-on: 99"
        self.assertEqual(d.reserved_starts(self.permit, [started], None, True, 125, [], d.receipts(state)),
                         [("125", "RS1.18", "EMBER")])
        self.assertEqual(d.reserved_starts(self.permit, [started], None, True, 125, [], []), [])
        self.unstarted.return_value = [dict(card=self.spec.card, holder=holder, state="stale",
                                            chat=f"ember:{holder}", base=main)]
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.reserved, job.recovery, job.expected_base), (holder, True, 1, main))
        # A retry under the next holder is not held by the DIED receipt either.
        self.held.return_value = None  # Once the board has released the holder.
        retry = d.prepare("125/RS1.18", "EMBER", dict(self.permit, cards={
            "125/RS1.18": dict(paths=["docs/a"], repo=self.spec.repo, claims_left="joined playback",
                               retry_after=holder)}), self.args)
        self.assertEqual((retry.holder, retry.reserved, retry.recovery), ("dependable-125-RS1.18-e2", False, 0))
        self.held.return_value = holder
        self.assertEqual(d.record(state, job, "CLAIMED")["recovery"], 1)
        # The recovery dies too: the same holder recovers no further.
        self.dead_running(replace(self.job, holder=holder, recovery=1), ledger, base_sha=main)
        self.assertEqual(d.recover_runners(state, self.args.base_dir), ["125/RS1.18"])
        self.assertIn(f"{holder} died again after its recovery; release it on the board and grant retry_after",
                      d.receipts(state)[0]["action"])
        self.assertEqual(d.reserved_starts(self.permit, [started], None, True, 125, [], d.receipts(state)), [])
        with self.assertRaisesRegex(ValueError, "died again after its recovery"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_died_holder_recovery_continues_from_pushed_task_branch(self):
        """A DIED holder that pushed task/<plan>/<card> before dying recovers from that pushed tip
        under its open reservation, while a first start or retained local branch still refuses."""
        holder = self.reserved_setup()
        state, clone = self.args.state_dir, self.args.base_dir / "astrid-dev"
        main = self.git("rev-parse", "main")
        ledger = state.parent / "deepseek-flash-ledger.json"
        self.git("fetch", "-q", "origin", cwd=clone)
        work = state / "worktrees" / "pushed"
        self.git("worktree", "add", "--no-track", "-b", "task/125/RS1.18", str(work.resolve()), "origin/main",
                 cwd=clone)
        (work / "inputs.md").write_text("wip commit\n")
        self.git("add", "inputs.md", cwd=work)
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "wip", cwd=work)
        pushed = self.git("rev-parse", "HEAD", cwd=work)
        self.git("push", "-q", "origin", "HEAD:refs/heads/task/125/RS1.18", cwd=work)
        # Before DIED: a first start under an open reservation still refuses an existing remote branch.
        with self.assertRaisesRegex(ValueError, "base missing or remote task branch already exists"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        # Record DIED while a local branch is still retained (e.g. recover_runners ran with another base_dir).
        self.dead_running(replace(self.job, holder=holder), ledger, base_sha=main)
        self.assertEqual(d.recover_runners(state, self.args.state_dir / "missing-base"), ["125/RS1.18"])
        self.unstarted.return_value = [dict(card=self.spec.card, holder=holder, state="stale",
                                            chat=f"ember:{holder}", base=main)]
        with self.assertRaisesRegex(ValueError, "a local task branch is retained in the base clone"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        # Once the dead worktree is detached from the task branch, recovery continues from the pushed tip.
        self.assertEqual(d.release_dead_worktree(clone, "task/125/RS1.18", main), str(work.resolve()))
        job = d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.reserved, job.recovery, job.expected_base, job.retry_tip, job.fork_base),
                         (holder, True, 1, main, pushed, main))

    def test_died_holder_recovery_reuses_fork_base_for_ack_and_handoff(self):
        """A same-holder recovery continuing from a pushed tip keeps the original fork_base for
        its board ACK marker and handoff ack_base, while a new-holder retry acknowledges retry_tip."""
        state = self.args.state_dir
        fork = "a" * 40
        pushed = "b" * 40
        head = "c" * 40
        acked = []
        handed = []
        self.stub(d, "check_holder")
        self.stub(d, "remote_base", fork)
        self.stub(d, "free_window")
        self.stub(d, "acknowledge", side_effect=lambda j, sha: acked.append((j.holder, sha)))
        self.stub(d, "proof_step", side_effect=lambda j, sd, cl, row, auth, **kw: handed.append(dict(row)) or {"status": "READY-PROOF", "base_sha": row["base_sha"], "head_sha": row["head_sha"]})

        def fake_run_card(**kw):
            kw["on_start"](pushed)
            return kw["focused_handoff"](pushed, head, ["tests/test_a.py"], state / "wt")

        self.stub(d.runner, "run_card", side_effect=fake_run_card)

        rec_job = replace(self.job, holder="lane-125-RS1.18-1", reserved=True, recovery=1,
                          expected_base=fork, retry_tip=pushed, fork_base=fork)
        d.run_child(rec_job, state, self.args.base_dir, muse_cli_login=None, authorize=None)
        self.assertEqual(acked[-1], ("lane-125-RS1.18-1", fork))
        self.assertEqual(handed[-1]["ack_base"], fork)
        self.assertEqual(handed[-1]["worker_base"], pushed)
        self.assertEqual(handed[-1]["base_sha"], fork)

        retry_job = replace(self.job, holder="lane-125-RS1.18-e2", reserved=False, recovery=0,
                            expected_base=fork, retry_tip=pushed, fork_base=fork)
        d.run_child(retry_job, state, self.args.base_dir, muse_cli_login=None, authorize=None)
        self.assertEqual(acked[-1], ("lane-125-RS1.18-e2", pushed))
        self.assertEqual(handed[-1]["ack_base"], pushed)

    def test_a_clean_checkout_of_a_dead_worker_is_removed_and_one_with_work_is_kept(self):
        self.retry_setup()
        state, clone = self.args.state_dir, self.args.base_dir / "astrid-dev"
        self.git("fetch", "-q", "origin", cwd=clone)
        main = self.git("rev-parse", "origin/main", cwd=clone)
        self.assertEqual(d.release_dead_worktree(clone, "task/125/RS1.18", main), "")
        clean = state / "worktrees" / "clean"
        self.git("worktree", "add", "--no-track", "-b", "task/125/RS1.18", str(clean.resolve()), "origin/main", cwd=clone)
        self.assertEqual(d.release_dead_worktree(clone, "task/125/RS1.18", main), "")
        self.assertFalse(clean.exists())
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("rev-parse", "--verify", "-q", "refs/heads/task/125/RS1.18", cwd=clone)
        kept = state / "worktrees" / "kept"
        self.git("worktree", "add", "--no-track", "-b", "task/125/RS1.18", str(kept.resolve()), "origin/main", cwd=clone)
        (kept / "inputs.md").write_text("half done\n")
        self.assertEqual(d.release_dead_worktree(clone, "task/125/RS1.18", main), str(kept.resolve()))
        self.assertEqual((kept / "inputs.md").read_text(), "half done\n")
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=kept), main)
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("symbolic-ref", "-q", "HEAD", cwd=kept)

    def test_a_runner_that_died_after_its_proof_handoff_has_its_proof_resumed(self):
        """The work is pushed and the handoff is recorded, but no proof was dispatched: the next
        execution pass polls that proof instead of recording DIED or sending another author."""
        permit = self.grant_ready()
        job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        base, head = "a" * 40, "b" * 40
        fields = dict(worker_base=base, worker_sha=head, base_sha=base, ack_base=base, head_sha=head,
                      branch="task/125/RS1.18", selectors="test_check_docs.py",
                      workflow=".github/workflows/focused-proof.yml", run_attempt=1,
                      proof_deadline="2099-01-01T00:00:00+00:00", authority=job.authority)
        holder = "dependable-125-RS1.18-e1"
        poll = self.stub(d, "proof_step", dict(status="PROOF_PENDING", proof_state="active"))
        # A live runner polls its own proof: nothing resumes under it.
        d.record(self.args.state_dir, job, "RUNNING", **fields)
        self.assertIsNone(d.resume_proof(self.args, permit, holder))
        poll.assert_not_called()
        self.dead_running(job, **fields)
        self.use_mode("execute").write_text(json.dumps(permit))
        self.stub(d, "claim", "progress-url")
        self.stub(d, "run_one")
        report = d.tick(self.args)
        self.assertEqual(report["proofs"], [dict(status="PROOF_PENDING", proof_state="active")])
        self.assertTrue(poll.call_args.kwargs["initial"])
        self.assertEqual((poll.call_args.args[0].holder, poll.call_args.args[3]["status"]), (holder, "RUNNING"))
        self.assertEqual(report["recovered"], [])

    def test_status_and_preview_name_a_receipt_whose_runner_is_gone(self):
        state = self.args.state_dir
        self.dead_running(replace(self.job, holder="dependable-125-RS1.18-e1"), state.parent / "deepseek-flash-ledger.json")
        live = replace(self.job, holder="dependable-125-R1.1-e1", spec=replace(self.spec, card="R1.1"))
        d.record(state, live, "RUNNING")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), patch.object(sys, "argv", ["task_dispatch.py", "--status",
                                                                         "--state-dir", str(state)]):
            self.assertEqual(d.main(), 0)
        rows = {r["holder"]: r for r in json.loads(out.getvalue())["receipts"]}
        self.assertEqual(rows["dependable-125-RS1.18-e1"]["runner"], "gone")
        self.assertEqual(rows[live.holder]["runner"]["pid"], os.getpid())
        self.empty_lane([125], [[]])
        self.assertIn("DEAD [125] RS1.18: the runner of dependable-125-RS1.18-e1 is gone; the next pass "
                      "records DIED and frees its paths", d.queue(self.args)["attention"])

    def test_a_muse_or_codex_worker_no_ledger_names_is_unverified_never_died(self):
        """A Muse or Codex CLI worker is named in no ledger. `kill -9` of its pass left it running, yet
        the next pass read its receipt as gone, recorded DIED, freed its paths and admitted a recovery
        beside that worker. Its death cannot be verified: the receipt stays RUNNING and its paths
        reserved until it is reconciled by hand."""
        state, base = self.args.state_dir, self.args.base_dir
        muse = replace(self.job, holder="dependable-125-RS1.18-e1")
        codex = replace(self.job, provider="codex", holder="dependable-125-R1.1-e1", spec=replace(self.spec, card="R1.1"))
        for job in (muse, codex):
            self.dead_running(job)
        rows = {r["holder"]: r for r in d.receipts(state)}
        self.assertEqual({holder: d.runner_state(row) for holder, row in rows.items()},
                         {muse.holder: d.UNVERIFIED, codex.holder: d.UNVERIFIED})
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertFalse(d.recoverable(d.receipts(state), muse.holder))
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED, "125/R1.1": d.UNVERIFIED})
        self.empty_lane([125], [[]])
        self.assertEqual(sorted(n for n in d.queue(self.args)["attention"] if n.startswith("UNVERIFIED")), sorted(
            f"UNVERIFIED [125] {card}: the runner of {holder} is gone and no readable ledger shows that its worker "
            "is gone too; its paths stay reserved until it is reconciled by hand"
            for holder, card in ((muse.holder, "RS1.18"), (codex.holder, "R1.1"))))
        # A pass recovers nothing and names each one.
        self.stub(d, "current")
        self.report["candidates"] = []
        self.stub(d, "queue", self.report)
        self.stub(d, "run_one")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.tick(self.args)
        self.assertEqual((report["recovered"], err.getvalue().splitlines()), ([], [
            "UNVERIFIED 125/R1.1: its paths stay reserved; check that nothing of it runs, then reconcile it by hand",
            "UNVERIFIED 125/RS1.18: its paths stay reserved; check that nothing of it runs, then reconcile it by hand"]))
        self.assertEqual({r["status"] for r in d.receipts(state)}, {"RUNNING"})
        out = io.StringIO()
        with patch.object(sys, "argv", ["task_dispatch.py", "--status", "--state-dir", str(state)]), \
                contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        self.assertEqual(sorted(r["runner"] for r in json.loads(out.getvalue())["receipts"]), ["unverified"] * 2)

    # Gap: a pass killed where it stood can leave its worker running: omp, or an X handoff's GLM runner.

    def wait_until(self, check, timeout=20):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and not check():
            time.sleep(0.02)
        self.assertTrue(check(), "not reached in time")

    def stop(self, identity):
        try:
            os.kill(identity["pid"], signal.SIGKILL)
        except ProcessLookupError:
            pass

    def in_subprocess(self, code, *args):
        return subprocess.run([sys.executable, "-c", code, *args], check=True, capture_output=True, text=True,
                              env=dict(os.environ, MODAL_PROXY_TOKEN="fixture"))

    def orphaned_running(self, job, ledger, **fields):
        """`job`'s RUNNING receipt and open ledger reservation, written by a pass that launched omp,
        named it in the reservation and then died: the worker outlived it."""
        code = ("import dataclasses, json, subprocess, sys; from pathlib import Path; sys.path.insert(0, %r)\n"
                "import test_ember_runner as fixtures, glm_runner, task_dispatch as d\n"
                "job, ledger, state, fields = json.loads(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), json.loads(sys.argv[4])\n"
                "spec = dataclasses.replace(fixtures.EmberRunnerTests()._spec(), claims_left=job.pop('claims_left'))\n"
                "attempt = glm_runner.reserve_attempt(Path(ledger), 50, 10, job['holder'], route='deepseek-flash')\n"
                "d.record(state, d.Job(spec, job['holder'], 'muse', d.runner.DEFAULT_MODEL, None, tuple(job['paths']),\n"
                "                      modal_binding={'ledger': ledger, 'ceiling': 50, 'reserve': 10}),\n"
                "         'RUNNING', **dict({'base_sha': 'a' * 40, 'ledger': str(ledger)}, **fields))\n"
                "worker = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)'],\n"
                "                          stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
                "glm_runner.name_worker(Path(ledger), attempt, glm_runner.process_identity(worker.pid))\n"
                ) % str(Path(__file__).resolve().parent)
        self.in_subprocess(code, json.dumps(dict(holder=job.holder, paths=job.paths, claims_left=job.spec.claims_left)),
                           str(ledger), str(self.args.state_dir), json.dumps(fields))
        attempt, = json.loads(Path(ledger).read_text())["attempts"].values()
        self.addCleanup(self.stop, attempt["worker"])

    def dead_identity(self):
        """The runner identity of a process that has since exited."""
        code = ("import json, sys; sys.path.insert(0, %r); import glm_runner; "
                "print(json.dumps(glm_runner.runner_identity()))") % str(Path(d.__file__).resolve().parent)
        return json.loads(self.in_subprocess(code).stdout)

    def dead_receipt(self, job, **fields):
        """`job`'s RUNNING receipt, written as a pass that has since exited wrote it."""
        with patch.object(d.modal, "runner_identity", return_value=self.dead_identity()):
            return d.record(self.args.state_dir, job, "RUNNING", **fields)

    def live_runner(self, ledger, label):
        """A process that reserved `label` in `ledger`, launched and named a worker and runs until the
        test stops it: an X handoff's GLM runner. Returns its identity."""
        code = ("import subprocess, sys, time; from pathlib import Path; sys.path.insert(0, %r); import glm_runner\n"
                "attempt = glm_runner.reserve(Path(sys.argv[1]), 100, 10, sys.argv[2])\n"
                "worker = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)'])\n"
                "glm_runner.name_worker(Path(sys.argv[1]), attempt, glm_runner.process_identity(worker.pid))\n"
                "time.sleep(600)\n") % str(Path(d.__file__).resolve().parent)
        runner = subprocess.Popen([sys.executable, "-c", code, str(ledger), label], stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(runner.wait)
        self.addCleanup(runner.kill)
        # A ledger may hold earlier attempts under other labels, or under this one: wait for this runner's.
        named = lambda: [a for a in json.loads(ledger.read_text()).get("attempts", {}).values()
                         if a.get("label") == label and a.get("worker")] if ledger.exists() else []
        self.wait_until(lambda: named())
        attempt, = named()
        self.addCleanup(self.stop, attempt["worker"])
        return attempt["runner"]

    def take_native(self, holder, ledger):
        """Take `holder`'s waiting handoff for an author, naming `ledger` as the one its GLM runner
        reserves in."""
        argv = ["task_dispatch.py", "--take-native", holder, "--agent", "author", "--native-ledger", str(ledger),
                "--state-dir", str(self.args.state_dir)]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        return json.loads(out.getvalue())

    def dead_handoff(self, holder, prompt):
        """A native handoff whose supervising pass has since exited, its prompt waiting at `prompt`."""
        prompt.parent.mkdir(parents=True, exist_ok=True)
        prompt.write_text("do the X card")
        self.dead_receipt(replace(self.job, holder=holder, native=True, provider=d.PARENT),
                          prompt=str(prompt), dispatcher_pid=os.getpid())

    def test_an_orphaned_worker_keeps_its_receipt_running_its_paths_and_its_charge(self):
        """A DeepSeek pass killed where it stood left omp running. The next pass recorded DIED, freed
        the paths, settled the ledger at its reserve and admitted a recovery beside that live worker."""
        state, base = self.args.state_dir, self.args.base_dir
        ledger = state.parent / "deepseek-flash-ledger.json"
        holder = "dependable-125-RS1.18-e1"
        self.orphaned_running(replace(self.job, holder=holder), ledger)
        attempt_id, = json.loads(ledger.read_text())["attempts"]
        attempt = json.loads(ledger.read_text())["attempts"][attempt_id]
        self.assertEqual(d.modal.liveness(attempt["worker"]), d.modal.ALIVE)  # omp outlived its pass.
        self.assertEqual(d.recover_runners(state, base), [])
        row, = d.receipts(state)
        self.assertEqual((row["status"], d.runner_state(row), "worktree" in row), ("RUNNING", d.ORPHAN, False))
        self.assertEqual(d.modal.ledger_totals(json.loads(ledger.read_text())),
                         dict(settled=0.0, reserved=10.0, uncertain=[]))
        self.assertFalse(d.recoverable(d.receipts(state), holder))  # Nothing is admitted under the holder.
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.ORPHAN})
        self.empty_lane([125], [[]])
        self.assertIn(f"ORPHAN [125] RS1.18: the runner of {holder} is gone but its worker still runs; its paths "
                      "stay reserved and its holder does not recover: stop the worker, then reconcile its charge "
                      "and receipt by hand", d.queue(self.args)["attention"])
        argv = ["task_dispatch.py", "--status", "--state-dir", str(state)]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        self.assertEqual(json.loads(out.getvalue())["receipts"][0]["runner"], "orphan")
        # A pass names it and recovers nothing.
        self.stub(d, "current")
        self.report["candidates"] = []
        self.stub(d, "queue", self.report)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            report = d.tick(self.args)
        self.assertEqual((report["recovered"], err.getvalue().splitlines()), ([], [
            "ORPHAN 125/RS1.18: its paths stay reserved; stop the worker and reconcile it by hand"]))
        self.assertEqual(d.receipts(state)[0]["status"], "RUNNING")
        # The worker stopped, the attempt is dead: DIED, its paths free and its reservation settled.
        self.stop(attempt["worker"])
        self.wait_until(lambda: d.modal.liveness(attempt["worker"]) == d.modal.GONE)
        self.assertEqual(d.recover_runners(state, base), ["125/RS1.18"])
        died, = d.receipts(state)
        self.assertEqual(died["ledger_settled"], [dict(attempt=attempt_id, label=holder, charge=10.0)])
        self.assertEqual((died["status"], d.recoverable(d.receipts(state), holder)), (d.DIED, True))

    def test_a_taken_x_handoff_is_an_orphan_while_its_glm_runner_lives(self):
        """Only the supervising pass died while the orchestrator's GLM runner still worked an X
        handoff: its paths were released and the same holder recovered beside it. The taker names the
        ledger that runner reserves in, so a later pass can check it."""
        state, base = self.args.state_dir, self.args.base_dir
        ledger = state.parent / "glm-ledger.json"
        holder = "timeline-fit-136-SWN-5b-e1"
        prompt = state.parent / "handoff" / "start.txt"
        prompt.parent.mkdir()
        prompt.write_text("do the X card")
        # The supervising pass is gone; its handoff waits to be taken.
        self.dead_receipt(replace(self.job, holder=holder, native=True, provider=d.PARENT),
                          prompt=str(prompt), dispatcher_pid=os.getpid())
        argv = ["task_dispatch.py", "--take-native", holder, "--agent", "author", "--native-ledger", str(ledger),
                "--state-dir", str(state)]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        self.assertEqual((json.loads(out.getvalue())["instructions"], prompt.with_name("ledger.txt").read_text()),
                         ("do the X card", str(ledger)))
        with patch.object(sys, "argv", argv[:1] + ["--reply-native", holder, "--agent", "author",
                                                   "--native-ledger", str(ledger), "--state-dir", str(state)]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                d.main()  # A ledger belongs to the take alone.
        runner = self.live_runner(ledger, holder)
        self.assertEqual(d.modal.liveness(runner), d.modal.ALIVE)
        self.assertEqual(d.recover_runners(state, base), [])
        row, = d.receipts(state)
        self.assertEqual((row["status"], d.runner_state(row)), ("RUNNING", d.ORPHAN))
        self.assertFalse(d.recoverable(d.receipts(state), holder))
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.ORPHAN})
        self.empty_lane([125], [[]])
        self.assertEqual(d.queue(self.args)["attention"], [
            f"ORPHAN [125] RS1.18: the runner of {holder} is gone but its worker still runs; its paths stay reserved "
            "and its holder does not recover: stop the worker, then reconcile its charge and receipt by hand"])
        # Its runner killed where it stood, the worker it launched keeps the handoff an orphan.
        self.stop(runner)
        self.wait_until(lambda: d.modal.liveness(runner) == d.modal.GONE)
        attempt, reservation = next(iter(json.loads(ledger.read_text())["attempts"].items()))
        self.assertEqual((d.runner_state(row), d.recover_runners(state, base)), (d.ORPHAN, []))
        # The worker stopped as well: nothing of the handoff runs, so its death is verified.
        self.stop(reservation["worker"])
        self.wait_until(lambda: d.modal.liveness(reservation["worker"]) == d.modal.GONE)
        self.assertEqual(d.recover_runners(state, base), ["125/RS1.18"])
        died, = d.receipts(state)
        self.assertEqual((died["status"], died["ledger_settled"]),
                         (d.DIED, [dict(attempt=attempt, label=holder, charge=10.0)]))
        self.assertEqual(d.modal.ledger_totals(json.loads(ledger.read_text())),
                         dict(settled=10.0, reserved=0.0, uncertain=[]))

    def test_a_taken_handoff_whose_named_ledger_is_missing_or_relative_is_unverified(self):
        """`--take-native H --agent a --native-ledger /typo/ledger.json`: the pass died and the GLM runner
        still worked under H, but the next pass read the missing ledger as a dead handoff and admitted a
        recovery beside it. A ledger that is missing, or relative to a directory no later pass knows,
        verifies nothing."""
        state, base = self.args.state_dir, self.args.base_dir
        holder = "timeline-fit-136-SWN-5b-e1"
        prompt = state.parent / "handoff" / "start.txt"
        ledger = state.parent / "glm-ledger.json"
        self.dead_handoff(holder, prompt)
        self.take_native(holder, "/typo/ledger.json")
        runner = self.live_runner(ledger, holder)  # The GLM runner works under the handoff.
        row = next(r for r in d.receipts(state) if r["holder"] == holder)
        named = prompt.with_name("ledger.txt")
        cwd = os.getcwd()
        os.chdir(state.parent)
        try:
            for path in ("/typo/ledger.json", "glm-ledger.json"):  # Missing; then relative to a directory no pass knows.
                named.write_text(path)
                self.assertEqual(d.runner_state(row), d.UNVERIFIED)
                self.assertEqual(d.recover_runners(state, base), [])
                self.assertFalse(d.recoverable(d.receipts(state), holder))
                self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED})
            # Named absolutely, the ledger shows the runner still working: an orphan.
            named.write_text(str(ledger))
            self.assertEqual((d.runner_state(row), d.recover_runners(state, base)), (d.ORPHAN, []))
        finally:
            os.chdir(cwd)
        # Runner and worker stopped, the death is verified.
        self.stop(runner)
        self.wait_until(lambda: d.modal.liveness(runner) == d.modal.GONE)
        worker = next(iter(json.loads(ledger.read_text())["attempts"].values()))["worker"]
        self.stop(worker)
        self.wait_until(lambda: d.modal.liveness(worker) == d.modal.GONE)
        self.assertEqual(d.recover_runners(state, base), ["125/RS1.18"])
        # `relay` keeps the ledger as an absolute path, so a later pass finds it from any directory.
        second = "timeline-fit-136-SWN-5b-e2"
        other = state.parent / "second" / "start.txt"
        self.dead_handoff(second, other)
        os.chdir(state.parent)
        try:
            self.take_native(second, "glm-ledger.json")
        finally:
            os.chdir(cwd)
        taken = next(r for r in d.receipts(state) if r["holder"] == second)
        self.assertEqual(other.with_name("ledger.txt").read_text(), str(ledger.resolve()))
        # Found from any directory, the ledger shows the GLM runner working under the second handoff.
        self.live_runner(ledger, second)
        self.assertEqual(d.runner_state(taken), d.ORPHAN)
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertEqual(next(r for r in d.receipts(state) if r["holder"] == second)["status"], "RUNNING")

    def test_a_taken_handoff_whose_ledger_holds_no_open_attempt_is_unverified_never_died(self):
        """`--take-native H --agent a --native-ledger L`, with L on disk: the supervising pass stopped
        before the taker's GLM runner reserved. No record names that runner, which may be about to
        run, yet the next pass read the handoff as gone, recorded DIED and admitted a recovery under
        a holder whose runner then reserved and launched omp."""
        state, base = self.args.state_dir, self.args.base_dir
        ledger, holder = state.parent / "glm-ledger.json", "timeline-fit-136-SWN-5b-e1"
        self.dead_handoff(holder, state.parent / "handoff" / "start.txt")
        ledger.write_text(json.dumps({"attempts": {}}))
        self.take_native(holder, ledger)
        row = next(r for r in d.receipts(state) if r["holder"] == holder)
        self.assertEqual((row["status"], d.runner_state(row)), ("RUNNING", d.UNVERIFIED))
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertFalse(d.recoverable(d.receipts(state), holder))
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED})
        self.empty_lane([125], [[]])
        self.assertEqual(d.queue(self.args)["attention"], [
            f"UNVERIFIED [125] RS1.18: the runner of {holder} is gone and no readable ledger shows that its "
            "worker is gone too; its paths stay reserved until it is reconciled by hand"])
        # The taker's GLM runner then reserves and launches omp: an orphan, and still nothing recovers.
        self.live_runner(ledger, holder)
        self.assertEqual(d.runner_state(row), d.ORPHAN)
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertFalse(d.recoverable(d.receipts(state), holder))
        self.assertEqual(d.receipts(state)[0]["status"], "RUNNING")

    def test_a_handoff_whose_glm_runner_died_before_naming_its_worker_is_unverified(self):
        """The taker's GLM runner reserved under the handoff and was killed before it named omp, which
        may still run under that reservation. Nothing is recovered until the charge is reconciled by
        hand; the handoff then names its taker nowhere and stays unverified until its receipt is
        archived by hand."""
        state, base = self.args.state_dir, self.args.base_dir
        holder = "timeline-fit-136-SWN-5b-e1"
        ledger = state.parent / "glm-ledger.json"
        self.dead_handoff(holder, state.parent / "handoff" / "start.txt")
        self.take_native(holder, ledger)
        code = ("import sys; from pathlib import Path; sys.path.insert(0, %r); import glm_runner\n"
                "glm_runner.reserve(Path(sys.argv[1]), 100, 10, sys.argv[2])\n") % str(Path(d.__file__).resolve().parent)
        self.in_subprocess(code, str(ledger), holder)
        attempt, = json.loads(ledger.read_text())["attempts"]
        self.assertEqual(d.runner_state(d.receipts(state)[0]), d.UNVERIFIED)
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertFalse(d.recoverable(d.receipts(state), holder))
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED})
        # By hand, once omp is checked stopped, the charge is settled: no attempt is then open under the
        # holder, so nothing names the taker's runner and no pass records the handoff DIED.
        d.modal.reconcile(ledger, attempt, 10.0, "omp stopped; booked at the reserve")
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertFalse(d.recoverable(d.receipts(state), holder))
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED})
        self.assertEqual(d.receipts(state)[0]["status"], "RUNNING")

    def test_a_taken_handoff_no_ledger_names_is_unverified_and_an_untaken_one_is_dead(self):
        """An S author, or a taker that named no ledger, is no process this host can check: its
        handoff is never recorded DIED. A handoff no author took yet is dead."""
        state, base = self.args.state_dir, self.args.base_dir
        untaken = replace(self.job, holder="dependable-125-RS1.18-e1", native=True, provider="codex")
        offered = state / "prompts" / "one.txt"
        offered.parent.mkdir(parents=True)
        offered.write_text("test prompt")
        d.record_take(offered, native_attempt="intact", holder=untaken.holder, repo=untaken.spec.repo,
                      take_state="offered")
        self.dead_receipt(untaken, prompt=str(offered), dispatcher_pid=1, native_attempt="intact")
        self.assertEqual(d.recover_runners(state, base), ["125/RS1.18"])
        self.assertEqual(offered.with_name("author.txt").read_text(), d.UNTAKEN_AUTHOR)
        taken = replace(untaken, holder="dependable-125-R1.1-e1", spec=replace(self.spec, card="R1.1"))
        prompt = state.parent / "handoff" / "start.txt"
        prompt.parent.mkdir()
        prompt.write_text("do the S card")
        self.dead_receipt(taken, prompt=str(prompt), dispatcher_pid=os.getpid())
        d.relay(state, taken.holder, "author")
        row = next(r for r in d.receipts(state) if r["holder"] == taken.holder)
        self.assertEqual((row["status"], d.runner_state(row)), ("RUNNING", d.UNVERIFIED))
        self.assertEqual(d.recover_runners(state, base), [])
        self.assertFalse(d.recoverable(d.receipts(state), taken.holder))
        self.assertEqual(d.stranded_runners(state), {"125/R1.1": d.UNVERIFIED})
        self.empty_lane([125], [[]])
        self.assertIn("UNVERIFIED [125] R1.1: the runner of dependable-125-R1.1-e1 is gone and no readable ledger shows "
                      "that its worker is gone too; its paths stay reserved until it is reconciled by hand",
                      d.queue(self.args)["attention"])

    def test_a_receipt_from_another_host_or_one_this_host_cannot_read_is_unverified_never_died(self):
        """A runner on another host, alive there, and an unreadable process table both read as gone:
        the admission lock was all that kept a live runner from being recorded DIED."""
        state, base = self.args.state_dir, self.args.base_dir
        far = replace(self.job, holder="far-125-RS1.18-e1")
        local = replace(self.job, holder="local-125-R1.2-e1", spec=replace(self.spec, card="R1.2"))
        self.dead_running(far)
        self.dead_running(local, state.parent / "deepseek-flash-ledger.json")
        target = state / (far.holder + ".json")
        row = json.loads(target.read_text())
        row["runner"]["host"] = "far-host pid:[4026531836]"
        d.save(target, row)
        self.assertEqual(d.runner_state(row), d.UNVERIFIED)
        with patch.object(d.modal, "process_state", side_effect=PermissionError("denied")):
            self.assertEqual(d.recover_runners(state, base), [])
            self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED, "125/R1.2": d.UNVERIFIED})
        # Readable again, the local pass is dead; the far one is left to its own host.
        self.assertEqual(d.recover_runners(state, base), ["125/R1.2"])
        self.assertEqual(d.stranded_runners(state), {"125/RS1.18": d.UNVERIFIED})
        rows = {r["holder"]: r for r in d.receipts(state)}
        self.assertEqual((rows[far.holder]["status"], rows[far.holder]["runner"]["host"]),
                         ("RUNNING", "far-host pid:[4026531836]"))
        self.assertEqual(rows[local.holder]["status"], d.DIED)
        out = io.StringIO()
        with patch.object(sys, "argv", ["task_dispatch.py", "--status", "--state-dir", str(state)]), \
                contextlib.redirect_stdout(out):
            self.assertEqual(d.main(), 0)
        self.assertEqual({r["holder"]: r["runner"] for r in json.loads(out.getvalue())["receipts"]},
                         {far.holder: "unverified", local.holder: rows[local.holder]["runner"]})

    def test_a_rerun_refuses_a_changed_assignment(self):
        environ = patch.dict(d.os.environ, {d.REFRESH_ENV: "1"})
        environ.start()
        self.addCleanup(environ.stop)
        self.stub(d, "current")
        queue = self.stub(d, "queue", self.report)
        self.stub(d, "prepare", self.job)
        self.stub(d, "check_holder")
        self.stub(d.runner, "run_card", {"status": "READY-PROOF", "run_id": 45})
        claim = self.stub(d, "claim", "progress-url")
        digest = self.live.grant(self.args)["authority"]["digest"]
        # The first process admitted another assignment: the rerun refuses before it reads the lane.
        d.os.environ[d.REFRESH_AUTHORITY_ENV] = digest[:-1] + ("0" if digest[-1] != "0" else "1")
        with self.assertRaisesRegex(ValueError, "assignment changed"):
            d.tick(self.args)
        queue.assert_not_called()
        # The same assignment on the new main reruns and claims.
        d.os.environ[d.REFRESH_AUTHORITY_ENV] = digest
        d.tick(self.args)
        claim.assert_called_once()

    def test_a_main_move_after_proof_steps_defers_new_admissions(self):
        self.stub(d, "queue", side_effect=lambda *a, **k: dict(self.report, holds=[], attention=[],
                                                                         mode="programmatic"))
        self.stub(d, "prepare", replace(self.job, holder="dependable-125-RS1.18-e9", paths=("docs/b",)))
        claim = self.stub(d, "claim", "progress-url")
        run = self.stub(d, "run_one")
        self.stub(d, "current_or_refresh")
        self.stub(d, "current", side_effect=ValueError("run in a clean astrid-dev checkout at the current main SHA"))
        pending = replace(self.job, holder="dependable-125-RS1.18-e0")
        d.record(self.args.state_dir, pending, "PROOF_PENDING")
        self.stub(d, "resume_proof", {"holder": pending.holder, "status": "PROOF_PENDING"})
        report = d.tick(self.args)
        self.assertEqual(report["proofs"], [{"holder": pending.holder, "status": "PROOF_PENDING"}])
        self.assertIn("new admissions wait for the next pass: run in a clean", report["holds"][-1])
        claim.assert_not_called()
        run.assert_not_called()

    def test_a_rate_limited_ref_read_is_surfaced_not_read_as_a_gone_branch(self):
        """#30/rowA: `dev._dev_remote_tip` read every Dev API failure as "the branch is gone", so a
        transient REST 403 — a rate limit, or a transport blip the cache retried and gave up on — gave
        `current` a `None` tip and it reported its clean-checkout text while the real refusal went unread.
        Only GitHub's own no-such-ref (404) or unprocessable reference (422) mean the branch is missing
        (`dev._dev_commit_missing`); every other failure is re-raised verbatim. The typed status is the
        production signal (`otto.effects._ApiStatus`); `gh_cache` reports the same refusal as a
        `ValueError` naming the rate limit."""
        from otto.effects import _ApiStatus

        environ = patch.dict(d.os.environ)
        environ.start()
        self.addCleanup(environ.stop)
        d.os.environ.pop(d.REPOSITORY_ENV, None)
        self.stub(d, "repository_identity", d.runner.RECORDS_PROOF_REPO)
        self.stub(d, "command", side_effect=lambda *a, **k: "a" * 40 if "rev-parse" in a else "")
        # A typed 403 is the transport's refusal, not a missing branch: `current` surfaces it, and its
        # clean-checkout text never stands in for it.
        with patch.object(d.dev, "_dev_api", side_effect=_ApiStatus(403)):
            with self.assertRaises(ValueError) as refusal:
                d.current()
            self.assertEqual(getattr(refusal.exception, "status", None), 403)
            self.assertNotIn("clean astrid-dev checkout", str(refusal.exception))
        # `gh_cache` exhausting its retry against a rate limit is the same refusal in prose.
        with patch.object(d.dev, "_dev_api", side_effect=ValueError(
                "gh api GET /repos/banodoco/astrid-dev/git/ref/heads/main failed http=403 exit=1 "
                "rate limited reset=1798000000 wait=2s attempt=2 elapsed=0.4s")):
            with self.assertRaisesRegex(ValueError, "rate limited"):
                d.current()
        # A ref GitHub really does not hold is still a gone branch: the caller keeps its own text.
        with patch.object(d.dev, "_dev_api", side_effect=_ApiStatus(404)):
            self.assertIsNone(d.dev._dev_remote_tip(d.runner.RECORDS_PROOF_REPO, "main"))
            with self.assertRaisesRegex(ValueError, "clean astrid-dev checkout"):
                d.current()

    def test_retry_after_must_name_a_holder(self):
        self.retry_setup(retry_after=1)
        with self.assertRaisesRegex(ValueError, "a holder of the card"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    # Gap: a plan with no lane of its own, listed on one lane brief's Dispatcher line (Plan 124).

    def outside(self, *listings):
        """A lane-less plan 124 and lane briefs whose Dispatcher lines list `listings`."""
        from test_lane_briefs import brief

        root = self.args.base_dir / "records"
        for lane, release, session, plans in listings:
            text = brief(lane=lane, releases=str(release), state="running", go="granted").replace(
                "## Standing rulings", f"- **Dispatcher:** `{session}`. Plans: {plans}.\n"
                "- **Programmatic dispatch:** on\n\n## Standing rulings", 1)
            path = root / "releases" / str(release) / "briefs" / f"{lane}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        ctx = SimpleNamespace(workspace=SimpleNamespace(root=root), lane=None, lane_text="", lane_path=None,
                              number=124, release=17, fields={"Status": "active"},
                              rows=[SimpleNamespace(task_id="QJ-2", depends_on="—")])
        self.stub(d, "context", ctx)
        spec = replace(self.spec, plan="124", card="QJ-2", brief_path="", lane="", orchestrator="all")
        self.stub(d.runner, "load_card_spec", spec)
        self.stub(d.dev, "_dev_board", dict(number=spec.board_number))
        self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d, "remote_base", "a" * 40)
        self.stub(d, "check_upstream")
        self.stub(d, "free_window")
        self.stub(d.shutil, "which", "/bin/test")
        self.permit["cards"] = {"124/QJ-2": dict(paths=["docs/a"], repo=self.spec.repo, claims_left="joined playback")}
        return root, ctx

    def test_lane_less_plan_takes_the_one_lane_brief_that_lists_it(self):
        root, ctx = self.outside(("dependable", 16, "deploy", "125, 124"), ("h3", 17, "h3-orchestrator", "66"))
        self.assertEqual(d.plan_dispatcher(ctx), {"session": "deploy", "plans": {124, 125}})
        self.assertTrue(d.plan_dispatched(ctx))
        self.assertEqual(d.dispatch_brief(ctx)[0], "releases/16/briefs/dependable.md")
        job = d.prepare("124/QJ-2", "EMBER", self.permit, self.args)
        self.assertEqual((job.holder, job.spec.lane, job.spec.brief_path, job.spec.orchestrator),
                         ("dependable-124-QJ-2-e1", "dependable", "releases/16/briefs/dependable.md",
                          "dependable-orchestrator"))
        self.assertEqual(job.authority, d.proof_authority(self.permit, job.spec))
        # The reservation reads that lane's state, and the board counts the plan's manager.
        self.stub(d.dev, "_dev_open_reservation", job.holder)
        self.assertIs(d.reservation(job)[0], ctx)
        roles = self.stub(d.dev, "_dev_role_ids", side_effect=lambda ws, ctx, role: {f"{role}-session"})
        self.assertEqual(d.board_orchestrators(ctx), {"orchestrator-session", "manager-session"})
        roles.assert_any_call(ctx.workspace, ctx, "manager")
        # --plan 124 reads the same brief.
        (root / "releases/16.md").touch()
        with patch.object(d, "ROOT", root):
            path, _, found = d.scope(SimpleNamespace(plan=124, lane=None))
        self.assertEqual((path.as_posix(), found["lane"]), ("releases/16/briefs/dependable.md", "dependable"))
        # Another session is still a different dispatcher.
        with self.assertRaisesRegex(ValueError, "different plan dispatcher"):
            d.prepare("124/QJ-2", "EMBER", dict(self.permit, session="other"), self.args)

    def test_lane_less_plan_listed_twice_or_nowhere_still_refuses(self):
        _, ctx = self.outside(("dependable", 16, "deploy", "125, 124"), ("core", 17, "core-orchestrator", "9, 124"))
        for call in (lambda: d.prepare("124/QJ-2", "EMBER", self.permit, self.args), lambda: d.plan_dispatched(ctx),
                     lambda: d.reservation(replace(self.job, spec=replace(self.spec, plan="124", card="QJ-2")))):
            with self.assertRaisesRegex(ValueError, "ambiguous dispatcher for plan 124"):
                call()
        _, ctx = self.outside()
        for path in (ctx.workspace.root / "releases").glob("*/briefs/*.md"):
            path.unlink()
        self.assertIsNone(d.plan_dispatcher(ctx))
        with self.assertRaisesRegex(ValueError, "different plan dispatcher"):
            d.prepare("124/QJ-2", "EMBER", self.permit, self.args)
        with self.assertRaisesRegex(ValueError, "no lane dispatcher"):
            d.scope(SimpleNamespace(plan=124, lane=None))
        # A plan whose own lane does not list it gains nothing from another brief.
        ctx.lane = dict(lane="own", state="running")
        self.stub(d.dev, "_dev_dispatcher_plan", False)
        self.assertIsNone(d.plan_dispatcher(ctx))
        self.assertFalse(d.plan_dispatched(ctx))

    # Gap: a waiting native handoff names its age, so a Lead can see a missed take before expiry.

    def test_waiting_native_handoffs_show_their_age(self):
        job = replace(self.job, native=True, provider=d.PARENT, model="example-parent-model", effort="max")
        state = self.args.state_dir
        now = datetime.now(timezone.utc)
        d.record(state, job, "RUNNING", prompt=str(state / "start.txt"), dispatcher_pid=1,
                 waiting_since=(now - d.timedelta(minutes=20)).isoformat())
        other = replace(job, holder="dependable-125-RS1.19-1")
        d.record(state, other, "RUNNING", prompt=str(state / "other.txt"), dispatcher_pid=1,
                 waiting_since=now.isoformat())
        late, fresh = d.waiting_native(d.receipts(state))
        self.assertEqual((late["holder"], late["age_minutes"], late["overdue"]), (job.holder, 20, True))
        self.assertEqual((fresh["holder"], fresh["age_minutes"], fresh["overdue"]), (other.holder, 0, False))
        # A receipt from before `waiting_since` dates the handoff by its last update.
        row = json.loads((state / (other.holder + ".json")).read_text())
        del row["waiting_since"]
        row["updated"] = (now - d.timedelta(minutes=16)).isoformat()
        d.save(state / (other.holder + ".json"), row)
        self.assertEqual([w["overdue"] for w in d.waiting_native(d.receipts(state))], [True, True])

    def test_idle_native_releases_inside_one_pass_and_refuses_a_late_take(self):
        job = replace(self.job, native=True, provider=d.PARENT)
        state = self.args.state_dir
        prompt = state.parent / "start.txt"
        prompt.write_text("test prompt")
        clock = [1000.0]

        def advance(_):
            clock[0] += 60

        with patch.object(d.time, "monotonic", side_effect=lambda: clock[0]), \
                patch.object(d.time, "sleep", side_effect=advance):
            with self.assertRaisesRegex(ValueError, "native handoff expired before take"):
                d.native_reply(job, state, prompt, state.parent, 3700.0, worker_budget=2700)
            self.assertEqual(clock[0], 1600.0)
            # Even in the gap before the runner records RECONCILE, a cached
            # RUNNING receipt must never grant the expired workspace.
            with self.assertRaisesRegex(ValueError, "expired"):
                d.relay(state, job.holder, "late-worker")
            self.assertFalse(prompt.with_name("author.txt").exists())

    def test_native_alert_precedes_take_expiry(self):
        job = replace(self.job, native=True, provider=d.PARENT)
        state = self.args.state_dir
        d.record(state, job, "RUNNING", prompt=str(state / "start.txt"), dispatcher_pid=1,
                 waiting_since=(datetime.now(timezone.utc) - d.timedelta(minutes=6)).isoformat())
        waiting, = d.waiting_native(d.receipts(state))
        self.assertTrue(waiting["overdue"])

    def test_native_take_at_last_poll_gets_full_work_window(self):
        job = replace(self.job, native=True, provider=d.PARENT)
        state = self.args.state_dir
        prompt = state.parent / "start.txt"
        prompt.write_text("test prompt")
        clock = [100.0]
        message = "COMMIT docs/a\nProof: test_a.py"
        take = {}

        def advance(_):
            if clock[0] == 100.0:
                clock[0] = 699.9
                take.update(d.relay(state, job.holder, "worker"))
                clock[0] = 700.1
            elif clock[0] == 700.1:
                clock[0] = 3200.0
                d.relay(state, job.holder, "worker", message, attempt=take["native_attempt"])
            else:
                self.fail("the accepted reply was ignored")

        with patch.object(d.time, "monotonic", side_effect=lambda: clock[0]), \
                patch.object(d.time, "sleep", side_effect=advance):
            self.assertEqual(d.native_reply(job, state, prompt, state.parent, 2800.0,
                                            worker_budget=2700), message)
        self.assertEqual(d.receipts(state)[0]["native_agent"], "worker")

    def test_native_take_honours_a_shorter_dispatch_deadline(self):
        job = replace(self.job, native=True, provider=d.PARENT)
        state = self.args.state_dir
        prompt = state.parent / "start.txt"
        prompt.write_text("test prompt")
        clock = [100.0]

        def advance(_):
            clock[0] += 1
            if clock[0] == 103.0:
                with self.assertRaisesRegex(ValueError, "expired"):
                    d.relay(state, job.holder, "late")

        with patch.object(d.time, "monotonic", side_effect=lambda: clock[0]), \
                patch.object(d.time, "sleep", side_effect=advance):
            with self.assertRaisesRegex(ValueError, "native handoff expired before take"):
                d.native_reply(job, state, prompt, state.parent, 103.0, worker_budget=2700)
        self.assertEqual(clock[0], 103.0)

    def test_native_reply_dates_its_waiting_handoff(self):
        job = replace(self.job, native=True, provider=d.PARENT, model="example-parent-model", effort="max")
        prompt = self.args.state_dir / "prompts" / "start.txt"
        prompt.parent.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "native handoff expired"):
            d.native_reply(job, self.args.state_dir, prompt, self.args.base_dir, 0)
        waiting, = d.waiting_native(d.receipts(self.args.state_dir))
        self.assertEqual((waiting["age_minutes"], waiting["overdue"]), (0, False))
        self.assertIsNotNone(waiting["waiting_since"])

    # A plan whose cards land by their own PR directly on release/<N>/main (Plan 124, #4696).

    def direct_ctx(self, landing, record="** Qualification records by astrid-dev PR to `main`"):
        inputs = (f"**Run start:** **Go:** Owner. **Release and landing:** {landing} **May do alone:** "
                  "evidence. **Advisor:** None.\n")
        row = SimpleNamespace(task_id="QG-8", outcome="Stabilise an astrid-agent test", scope="a fix PR",
                              depends_on="—", progress="[ ]")
        return SimpleNamespace(release=17, number=124, repository="banodoco/astrid-dev", branch_record=record,
                               inputs=inputs, rows=[row], path=Path("plans/124-x"),
                               workspace=SimpleNamespace(root=self.args.base_dir))

    def test_direct_landing_needs_no_plan_branch_and_the_releases_own_main(self):
        plan124 = ("Qualification records by astrid-dev PR to `main`; product release branches "
                   "`release/17/main`, Lead controls landing.")
        self.assertEqual(d.direct_landing(self.direct_ctx(plan124)), "release/17/main")
        for landing in ("astrid-dev PR to `main`.", "product release branch `release/18/main`.",
                        "product branch `release/17/main-next`.", "Lead controls landing."):
            with self.subTest(landing=landing):
                self.assertIsNone(d.direct_landing(self.direct_ctx(landing)))
        # A recorded plan branch keeps its plan-branch route; a faulty record still refuses.
        self.assertIsNone(d.direct_landing(self.direct_ctx(plan124, "astrid-agent: `release/17/plan-124`")))
        with self.assertRaisesRegex(ValueError, "different release or plan"):
            d.direct_landing(self.direct_ctx(plan124, "astrid-agent: `release/17/plan-99`"))

    def test_direct_landing_card_spec_targets_release_main(self):
        landing = "product release branches `release/17/main`, Lead controls landing."
        ctx = self.direct_ctx(landing)
        self.stub(d, "context", ctx)

        def load(root, plan, card, repo_override=None, pairs=None, **_):
            if pairs is None:
                raise ValueError("plan branch is not explicitly recorded in Plans and order / Run start")
            repo = d.runner.resolve_target(pairs, d.dev._dev_card_repositories(ctx.rows[0]), repo_override)
            return replace(self.spec, plan=plan, card=card, repo=repo, plan_branch=pairs[repo])

        self.stub(d.runner, "load_card_spec", side_effect=load)
        spec = d.card_spec("124", "QG-8", "banodoco/astrid-agent")
        self.assertEqual((spec.repo, spec.plan_branch), ("banodoco/astrid-agent", "release/17/main"))
        self.assertTrue(d.direct_main(spec))
        self.assertFalse(d.direct_main(self.spec))
        # Every other refusal stays: another repository, a records card, two repositories.
        for repo in ("banodoco/astrid-app", "banodoco/astrid-dev"):
            with self.subTest(repo=repo), self.assertRaisesRegex(ValueError, "target disagrees"):
                d.card_spec("124", "QG-8", repo)
        ctx.rows[0].scope = "astrid-agent and astrid-app"
        with self.assertRaisesRegex(ValueError, "multi-repository"):
            d.card_spec("124", "QG-8", "banodoco/astrid-agent")
        ctx.inputs = ctx.inputs.replace("release/17/main", "release/18/main")
        with self.assertRaisesRegex(ValueError, "not explicitly recorded"):
            d.card_spec("124", "QG-8", "banodoco/astrid-agent")

    # A card in a repository the plan records no plan branch for, reached by pack PR (Plan 141 EX-2).

    PACK_PIN = "1b18a647f70528076156d6b9867d4684bab0e148"

    def pack_ctx(self):
        record = ("`banodoco/astrid-agent: release/18/plan-141`; "
                  "`banodoco/astrid-dev: release/18/plan-141`, Steerable-Motion and poms_packs by pack PR")
        inputs = (f"**Run start:** Lane steerable-motion.\n[Steerable Motion]"
                  f"(https://github.com/banodoco/Steerable-Motion/tree/{self.PACK_PIN}) is the original package.\n")
        row = SimpleNamespace(task_id="EX-2", outcome="Draft legacy recovery",
                              scope="Steerable-Motion transition checklist", depends_on="R18-0",
                              progress="[ ]", proof="p", route="N")
        return SimpleNamespace(release=18, number=141, repository="banodoco/astrid-dev",
                               branch_record=record, inputs=inputs, plan="", lane_text="",
                               rows=[row], path=Path("plans/141-x"),
                               workspace=SimpleNamespace(root=self.args.base_dir))

    def test_pack_pr_card_spec_uses_recorded_pin_and_draft_landing(self):
        ctx = self.pack_ctx()
        self.stub(d, "context", ctx)
        recorded = {"banodoco/astrid-agent": "release/18/plan-141",
                    "banodoco/astrid-dev": "release/18/plan-141"}

        def load(root, plan, card, repo_override=None, pairs=None, **_):
            pairs = recorded if pairs is None else pairs
            repo = d.runner.resolve_target(pairs, d.dev._dev_card_repositories(ctx.rows[0]), repo_override)
            return replace(self.spec, plan=plan, card=card, repo=repo, plan_branch=pairs[repo])

        self.stub(d.runner, "load_card_spec", side_effect=load)
        spec = d.card_spec("141", "EX-2", "banodoco/Steerable-Motion")
        self.assertEqual((spec.repo, spec.plan_branch, spec.pinned_sha, spec.landing),
                         ("banodoco/steerable-motion", self.PACK_PIN, self.PACK_PIN, "pack-pr"))
        self.assertTrue(d.pack_pr(spec))
        self.assertTrue(spec.pack_pr)
        self.assertEqual(spec.task_branch, "task/141/EX-2")
        self.assertEqual(d.runner.records_start_ref(spec.repo, spec.plan_branch), self.PACK_PIN)
        # Agent and Dev cards keep their recorded plan branch, with no pack landing.
        for repo in ("banodoco/astrid-agent", "banodoco/astrid-dev"):
            unchanged = d.card_spec("141", "EX-2", repo)
            self.assertEqual((unchanged.repo, unchanged.plan_branch, unchanged.pinned_sha, unchanged.landing),
                             (repo, "release/18/plan-141", "", ""))
            self.assertFalse(d.pack_pr(unchanged))
        # An unrecorded repository, and a pack-PR name with no recorded pin, still refuse.
        for repo in ("banodoco/astrid-app", "banodoco/poms_packs", "banodoco/unknown-pack"):
            with self.subTest(repo=repo), self.assertRaisesRegex(ValueError, "target disagrees"):
                d.card_spec("141", "EX-2", repo)
        ctx.inputs = "No pin is recorded for Steerable-Motion.\n"
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            d.card_spec("141", "EX-2", "banodoco/Steerable-Motion")
        # A table-row pin records the same single pin, so the pack landing is accepted from it.
        ctx.inputs = f"| Steerable-Motion | `{self.PACK_PIN}` |\n"
        spec = d.card_spec("141", "EX-2", "banodoco/Steerable-Motion")
        self.assertEqual((spec.repo, spec.plan_branch, spec.pinned_sha, spec.landing),
                         ("banodoco/steerable-motion", self.PACK_PIN, self.PACK_PIN, "pack-pr"))
        # Two distinct pins for one repository are not a single recorded pin, so it refuses.
        ctx.inputs = (f"[one](https://github.com/banodoco/Steerable-Motion/tree/{self.PACK_PIN})\n"
                      f"[two](https://github.com/banodoco/Steerable-Motion/tree/{'b' * 40})\n")
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            d.card_spec("141", "EX-2", "banodoco/Steerable-Motion")

    def test_pack_pr_card_spec_for_plan_141_ex2(self):
        # The board read is the only live read on this path; stub it so the real
        # Plan 141 records drive the rest offline (no gh auth needed).
        self.stub(d.dev, "_dev_board", {"number": 4870, "title": "board", "state": "open"})
        spec = d.card_spec("141", "EX-2", "banodoco/Steerable-Motion")
        # The pin is the plan's own record, never a literal here: read the Steerable-Motion pin
        # Plan 141 declares in its inputs, in either form the runner reads, so that a
        # Steerable-Motion merge which moves the recorded pin (inputs.md updated, no code change)
        # can never break this test. The card must resolve exactly that one declared pin.
        declared = {m.group(1).casefold() for m in re.finditer(
            r"github\.com/banodoco/Steerable-Motion/(?:tree|blob)/([0-9a-f]{40})\b",
            (d.ROOT / "plans/141-steerable-motion-extraction/inputs.md").read_text(), re.I)}
        declared |= {m.group(1).casefold() for m in re.finditer(
            r"\|\s*`?Steerable-Motion`?\s*\|\s*`([0-9a-f]{40})`",
            (d.ROOT / "plans/141-steerable-motion-extraction/inputs.md").read_text(), re.I)}
        self.assertEqual(len(declared), 1, f"Plan 141 inputs.md must record one Steerable-Motion pin, found {sorted(declared)}")
        r18_pack_pin = declared.pop()
        self.assertRegex(r18_pack_pin, r"^[0-9a-f]{40}$")
        self.assertEqual((spec.repo, spec.plan_branch, spec.pinned_sha, spec.landing),
                         ("banodoco/steerable-motion", r18_pack_pin, r18_pack_pin, "pack-pr"))
        self.assertEqual(spec.task_branch, "task/141/EX-2")
        brief_text = (d.ROOT / "releases/18/briefs/steerable-motion.md").read_text()
        p141_rows = [line for line in brief_text.splitlines()
                     if line.lstrip().startswith("|") and "plans/141-steerable-motion-extraction/plan.md" in line]
        self.assertEqual(len(p141_rows), 1, f"steerable-motion.md must record one Plan 141 row, found {len(p141_rows)}")
        branches_cell = [cell.strip() for cell in p141_rows[0].strip("|").split("|")][-1]
        declared_agent_branches = re.findall(r"astrid-agent:\s*`?(release/\d+/plan-141)`?", branches_cell)
        self.assertEqual(len(declared_agent_branches), 1,
                         f"steerable-motion.md Plan 141 Branches must declare one astrid-agent branch, found {declared_agent_branches}")
        agent = d.card_spec("141", "EX-1", "banodoco/astrid-agent")
        self.assertEqual((agent.repo, agent.plan_branch, agent.pinned_sha, agent.landing),
                         ("banodoco/astrid-agent", declared_agent_branches[0], "", ""))
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            d.card_spec("141", "EX-2", "banodoco/astrid-app")

    def pack_spec(self):
        return replace(self.spec, plan="141", card="EX-2", repo="banodoco/steerable-motion",
                       plan_branch=self.PACK_PIN, pinned_sha=self.PACK_PIN, landing="pack-pr")

    def test_pack_pr_remote_base_is_the_recorded_pin(self):
        pack = self.pack_spec()
        self.stub(d, "repository_identity", pack.repo)
        self.stub(d, "_origin_identity", pack.repo)
        seen = []

        def fake_command(*argv, **kw):
            seen.append(argv)
            return ""

        self.stub(d, "command", side_effect=fake_command)
        self.assertEqual(d.remote_base(self.args.base_dir, pack), self.PACK_PIN)
        self.assertIn("refs/heads/task/141/EX-2", seen[-1])
        self.assertNotIn(f"refs/heads/{self.PACK_PIN}", seen[-1])

    def test_pack_pr_retry_fork_does_not_fetch_pin_as_branch(self):
        """A pack-PR retry's destination is a recorded commit pin, not a branch under refs/heads/."""
        pack = self.pack_spec()
        tip = "b" * 40
        seen = []

        def fake_command(*argv, **kw):
            seen.append(argv)
            if argv[:2] == ("git", "rev-parse"):
                return tip
            if argv[:2] == ("git", "merge-base"):
                return self.PACK_PIN
            return ""

        self.stub(d, "command", side_effect=fake_command)
        self.stub(d.subprocess, "run", SimpleNamespace(returncode=0))
        self.assertEqual(d.retry_fork(self.args.base_dir, pack, tip, self.PACK_PIN), self.PACK_PIN)
        fetch_args = seen[0]
        self.assertEqual(fetch_args[:5], ("git", "fetch", "--quiet", "--no-tags", "origin"))
        self.assertIn("+refs/heads/task/141/EX-2:refs/remotes/origin/task/141/EX-2", fetch_args)
        self.assertNotIn(f"+refs/heads/{self.PACK_PIN}:refs/remotes/origin/{self.PACK_PIN}", fetch_args)
        # When the pin commit is not yet in the base clone, retry_fork falls back to a plain fetch.
        seen.clear()
        self.stub(d.subprocess, "run", SimpleNamespace(returncode=1))
        self.assertEqual(d.retry_fork(self.args.base_dir, pack, tip, self.PACK_PIN), self.PACK_PIN)
        self.assertEqual(seen[1], ("git", "fetch", "--quiet", "--no-tags", "origin"))

    def test_pack_pr_card_is_never_accepted(self):
        self.stub(d, "card_spec", self.pack_spec())
        reservation = self.stub(d, "reservation")
        row = dict(plan="141", card="EX-2", head_sha="b" * 40)
        with self.assertRaisesRegex(ValueError, "draft PR only.*never task accept"):
            d.accept_product(self.args, self.permit, row, dict(repo="banodoco/steerable-motion",
                                                               accept_sha="b" * 40), None)
        reservation.assert_not_called()

    def test_pack_pr_venue_replaces_the_focused_proof_workflow_only_when_recorded(self):
        grant = dict(repo="banodoco/steerable-motion", paths=["README.md"], claims_left="runtime check")
        # Without focused-proof.yml and without a recorded venue, the refusal stays and names the
        # record to fix: the venue line of the lane brief deploying the card.
        permit = self.pack_venue(grant)
        with self.assertRaisesRegex(ValueError, "missing focused proof workflow or repository access") as refused:
            d.prepare("141/EX-2", "EMBER", permit, self.args)
        self.assertEqual(refused.exception.fix,
                         "releases/18/briefs/steerable-motion.md: no **Pack-PR proof venue:** Roles line names "
                         "`Steerable-Motion` in a form the dispatcher reads; add it in backticks on that line, "
                         "e.g. - **Pack-PR proof venue:** `Steerable-Motion`, each proving on its own PR checks.")
        self.lookup.assert_called_once_with("banodoco/steerable-motion", "focused-proof.yml")
        # The grant records the venue: no workflow is looked up and the job carries it.
        job = d.prepare("141/EX-2", "EMBER", self.pack_venue(dict(grant, proof_venue="pack-pr")), self.args)
        self.assertEqual((job.proof_venue, d.prepared(job)["proof_venue"]), ("pack-pr", "pack-pr"))
        # So does the lane brief deploying the card, for any of its pack cards in that repository.
        permit = self.pack_venue(dict(grant))
        self.ctx.lane_text = ("## Roles\n\n- **Pack-PR proof venue:** `Steerable-Motion` and `poms_packs` "
                              "prove on their own PR checks.\n")
        job = d.prepare("141/EX-2", "EMBER", permit, self.args)
        self.assertEqual(job.proof_venue, "pack-pr")
        self.assertEqual(job.authority, d.proof_authority(permit, job.spec, grant))
        self.assertEqual(d.pack_pr_venues(self.ctx.lane_text),
                         {"banodoco/steerable-motion", "banodoco/poms_packs"})
        self.assertEqual(d.pack_pr_venues("## Roles\n\n- **Pack-PR proof venue:** Steerable-Motion, no backticks\n"), set())
        # Only backticks record a venue: a plain name the workspace knows records none either, so a
        # pass's grants never rest on prose. `plain_venues` names each for the check to refuse.
        prose = "## Roles\n\n- **Pack-PR proof venue:** `Steerable-Motion`; Dev, App and Runtime keep the " \
                "dispatched focused proof, and astrid-pinokio proves on its own.\n"
        self.assertEqual(d.pack_pr_venues(prose), {"banodoco/steerable-motion"})
        self.assertEqual(d.plain_venues(prose), ["Dev", "App", "Runtime", "astrid-pinokio"])
        self.assertEqual(d.plain_venues("## Roles\n\n- **Pack-PR proof venue:** `poms_packs`; every app proves on its checks.\n"), [])
        self.assertEqual(d.plain_venues("## How it runs\n\n- **Pack-PR proof venue:** App\n"), [])
        # Another pack repository on that line, or a brief without the line, grants nothing.
        for brief in ("## Roles\n\n- **Pack-PR proof venue:** `poms_packs`\n",
                      "## Roles\n\n- **Reviewer:** `lead`\n"):
            self.ctx.lane_text = brief
            with self.assertRaisesRegex(ValueError, "missing focused proof workflow"):
                d.prepare("141/EX-2", "EMBER", permit, self.args)
        # A venue card still needs its focused selectors on the card.
        permit = self.pack_venue(dict(grant, proof_venue="pack-pr"))
        self.stub(d.runner, "load_card_spec", replace(self.pack_spec(), proof=""))
        with self.assertRaisesRegex(ValueError, "record focused test selectors"):
            d.prepare("141/EX-2", "EMBER", permit, self.args)
        # An unknown venue, or the venue on a card that does not land by pack PR, refuses.
        with self.assertRaisesRegex(ValueError, 'proof_venue is "pack-pr" or absent'):
            d.prepare("141/EX-2", "EMBER", self.pack_venue(dict(grant, proof_venue="pr")), self.args)
        permit = self.pack_venue(dict(grant, proof_venue="pack-pr"))
        self.stub(d.runner, "load_card_spec", self.spec)
        with self.assertRaisesRegex(ValueError, "lands by pack PR"):
            d.prepare("141/EX-2", "EMBER", permit, self.args)

    def pack_venue(self, grant):
        """`prepare`'s offline stubs for a pack-PR card at its recorded pin; the pack has no workflow."""
        pack = self.pack_spec()
        row = SimpleNamespace(task_id="EX-2", depends_on="—", outcome=pack.outcome, scope=pack.scope,
                              proof=pack.proof, route="N")
        self.ctx = SimpleNamespace(rows=[row], lane=True, lane_text="",
                                  lane_path=Path("releases/18/briefs/steerable-motion.md"))
        self.stub(d, "context", self.ctx)
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", {"session": "deploy"})
        self.stub(d.dev, "_dev_board")
        self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d.runner, "pack_pr_route", {"banodoco/steerable-motion": "Steerable-Motion"})
        self.stub(d, "remote_base", self.PACK_PIN)
        self.stub(d.shutil, "which", "/bin/worker")
        self.stub(d, "free_window")
        self.stub(d.runner, "load_card_spec", pack)
        self.lookup = self.stub(d.runner, "proof_workflow_path", None)
        self.permit = dict(self.permit, cards={"141/EX-2": grant})
        return self.permit

    def grant_ready(self, cards=None, **changes):
        """A `grant_ready` permit whose ready reader admits two unlisted N cards in the records
        repository, with `prepare` reading each card's row; `rows` can take more."""
        rows = [SimpleNamespace(task_id=card, depends_on="—", outcome=f"Record {card}",
                                scope=f"{repo} records: {card}", proof="test_check_docs.py", route="N")
                for card, repo in (("RS1.18", "astrid-dev"), ("RS1.19", "astrid-agent"),
                                                   ("RS1.22", "astrid-dev"))]
        self.rows = rows
        self.stub(d, "current")
        self.stub(d, "scope", (Path("brief"), "## Roles\n\n- **Programmatic dispatch:** on",
                               dict(state="running", lane=self.spec.lane, go="granted")))
        self.stub(d, "lane_dispatcher", dict(plans={125}, session="deploy"))
        self.stub(d.dev, "_dev_lane_limits", ([125], 4, 4, ""))
        self.stub(d.dev, "_dev_split_active_plans", ([125], []))
        self.stub(d, "load_workspace")
        self.stub(d, "landing_card", False)
        self.stub(d, "pushes_nothing_card", False)

        def ready(ws, args):
            lines = [f"ADMIT EMBER [125] {row.task_id}" for row in rows
                     if args.dispatch_filter(125, row.task_id, "N")]
            if getattr(args, "dispatch_snapshot", None) is not None:
                args.dispatch_snapshot.select = lambda excluded: [
                    line for line in lines if line.split()[-1] not in {key.split("/")[1] for key in excluded}]
            return lines

        self.stub(d.dev, "_dev_task_ready_lines", side_effect=ready)
        self.stub(d, "context", SimpleNamespace(rows=rows, workspace=object()))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", {"session": "deploy"})
        self.stub(d.dev, "_dev_board", {"number": self.spec.board_number})
        self.stub(d.dev, "_dev_board_run", self.spec.run_id)
        self.stub(d.dev, "_dev_holder_chain", [])
        self.stub(d, "remote_base", "a" * 40)
        self.stub(d.shutil, "which", "/bin/worker")
        self.stub(d, "free_window")
        self.stub(d.runner, "proof_workflow_path", ".github/workflows/focused-proof.yml")
        self.stub(d.runner, "load_card_spec", side_effect=lambda root, plan, card, repo_override=None, **_:
                  replace(self.spec, card=card, route="N", repo=repo_override or self.spec.repo))
        self.stub(d.dev, "_dev_open_reservation", None)  # No hand claim holds a card of this lane.
        permit = dict(self.permit, brief_sha256=hashlib.sha256(b"## Roles\n\n- **Programmatic dispatch:** on").hexdigest(),
                      cards=cards or {}, grant_ready=True, grant_defaults=dict(
                          claims_left="independent inspection of the records", whole_repo=True,
                          paths={"astrid-dev": ["plans/125-element-runtime-adapters/"],
                                 "astrid-agent": ["astrid/", "tests/"]}))
        permit.update(changes)
        return permit

    DERIVED = {"125/RS1.18": dict(repo="banodoco/astrid-dev", paths=["plans/125-element-runtime-adapters/"],
                                  claims_left="independent inspection of the records"),
               "125/RS1.19": dict(repo="banodoco/astrid-agent", paths=["astrid/", "tests/"],
                                 claims_left="independent inspection of the records")}

    def test_grant_ready_grants_every_ready_card_and_preflight_prints_which(self):
        permit = self.grant_ready()
        self.assertEqual(d.queue(self.args, permit)["candidates"],
                         [("125", "RS1.18", "EMBER"), ("125", "RS1.19", "EMBER"), ("125", "RS1.22", "EMBER")])
        # The same ready reader admits only what an ordinary permit lists.
        self.assertEqual(d.queue(self.args, dict(self.permit))["candidates"], [("125", "RS1.18", "EMBER")])
        self.assertEqual(d.queue(self.args, dict(self.permit, cards={}))["candidates"], [])
        granted = self.DERIVED
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["auto_granted"], granted)
        self.assertEqual([p["card"] for p in report["prepared"]], ["RS1.18", "RS1.19"])
        self.assertEqual({p["model"] for p in report["prepared"]}, {d.runner.DEFAULT_MODEL})
        # Two derived grants of one repository share its default paths, so one reserves them per pass.
        self.assertEqual(report["skipped"], [dict(task="125/RS1.22", reason="reserved path overlap")])
        match = report["reservation_conflicts"]["125/RS1.22"]
        self.assertEqual(match["status"], "PREPARED")
        self.assertIn("RS1.18", match["holder"])
        self.assertEqual(match["reserved"], granted["125/RS1.18"]["paths"][0])
        # After the Muse window the same derived grant takes the permit's DeepSeek ceiling and reserve.
        self.stub(d, "free_window", side_effect=ValueError("Ember free window exhausted"))
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            self.use_mode("preflight").write_text(json.dumps(dict(permit, deepseek_ceiling=50)))
            report = d.tick(self.args)
        self.assertEqual(report["auto_granted"], granted)
        self.assertEqual({p["model"] for p in report["prepared"]}, {d.modal.MANAGED_DEEPSEEK_MODEL})
        # Execution claims and runs every granted card.
        claim = self.stub(d, "claim", "progress-url")
        run = self.stub(d, "run_one", side_effect=lambda job, *a, **k: dict(status="READY-PROOF"))
        self.use_mode("execute").write_text(json.dumps(dict(permit, deepseek_ceiling=50)))
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            self.assertEqual(d.tick(self.args)["auto_granted"], granted)
        self.assertEqual([j.spec.card for j in claim.call_args.args[0]], ["RS1.18", "RS1.19"])
        self.assertEqual({call.args[0].provider for call in run.call_args_list}, {"deepseek-flash"})
        self.assertEqual(run.call_count, 2)

    def test_grant_ready_carries_a_default_worker_budget(self):
        """A permit's `grant_defaults.timeout_minutes` reaches every derived grant's worker budget
        (`job.timeout_seconds`), and a malformed one fails the pass before any start (fix
        `RM#1/8066574970`: a `grant_ready` X/S handoff took the runner default of 2700s)."""
        permit = self.grant_ready()
        permit["grant_defaults"]["timeout_minutes"] = 90
        self.use_mode("preflight").write_text(json.dumps(permit))
        d.tick(self.args)
        claim = self.stub(d, "claim", "progress-url")
        self.stub(d, "run_one", side_effect=lambda job, *a, **k: dict(status="READY-PROOF"))
        self.stub(d, "free_window", side_effect=ValueError("Ember free window exhausted"))
        self.use_mode("execute").write_text(json.dumps(dict(permit, deepseek_ceiling=50)))
        with patch.dict(d.os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            d.tick(self.args)
        self.assertEqual({j.spec.card: j.timeout_seconds for j in claim.call_args.args[0]},
                         {"RS1.18": 5400, "RS1.19": 5400})
        # A malformed default budget is a pass-level refusal, not a per-card skip.
        for bad in (0, 241, True, "90"):
            permit["grant_defaults"]["timeout_minutes"] = bad
            self.use_mode("preflight").write_text(json.dumps(permit))
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "grant_defaults: timeout_minutes"):
                d.tick(self.args)

    def test_grant_ready_explicit_grants_override_and_ungoverned_cards_are_skipped(self):
        explicit = dict(repo="banodoco/astrid-dev", paths=["plans/125-x/only.md"], claims_left="named in the permit")
        permit = self.grant_ready({"125/RS1.19": explicit})
        # A card spanning two repositories keeps their guards (a selector under no label proves in
        # neither), and a prose-only forecast reserves its repository.
        for card, scope in (("RS1.20", "astrid-agent `a.py`; astrid-app `b.ts`"), ("RS1.21", "astrid-runtime records")):
            self.rows.append(SimpleNamespace(task_id=card, depends_on="—", outcome=card, scope=scope,
                                             proof="test_check_docs.py", route="N"))
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["auto_granted"], {
            "125/RS1.18": self.DERIVED["125/RS1.18"],
            "125/RS1.21": dict(repo="banodoco/astrid-runtime", paths=[],
                               claims_left=permit["grant_defaults"]["claims_left"])})
        self.assertEqual(report["skipped"], [
            dict(task="125/RS1.22", reason="reserved path overlap"),
            dict(task="125/RS1.20", reason="multi-repository card: label every proof selector with its repository"),
        ])
        self.assertTrue(d.overlaps([], ["src/run.py"]))
        self.assertTrue(d.overlaps(["src/run.py"], []))
        prepared = {p["card"]: p for p in report["prepared"]}
        self.assertEqual(sorted(prepared), ["RS1.18", "RS1.19", "RS1.21"])
        self.assertEqual((prepared["RS1.19"]["repo"], prepared["RS1.19"]["base"]), ("banodoco/astrid-dev", "a" * 40))

    def test_malformed_grant_ready_fails_the_pass_before_any_start(self):
        permit = self.grant_ready()
        claim = self.stub(d, "claim", "progress-url")
        prepare = self.stub(d, "prepare")
        defaults = permit["grant_defaults"]
        for bad in (dict(grant_ready="yes"), dict(grant_ready=True, grant_defaults=None),
                    dict(grant_defaults=dict(defaults, claims_left=" ")),
                    dict(grant_defaults=dict(defaults, paths={"banodoco/astrid-dev": ["plans/"]})),
                    dict(grant_defaults=dict(defaults, paths={"astrid-dev": ["../x"]})),
                    dict(grant_defaults=dict(defaults, paths={"astrid-dev": "plans/"}))):
            path = self.use_mode("preflight")
            path.write_text(json.dumps(dict(permit, **bad)))
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "grant_ready|grant_defaults"):
                d.tick(self.args)
        claim.assert_not_called()
        prepare.assert_not_called()

    def test_grant_ready_permit_may_omit_cards_and_non_grant_ready_refuses_cleanly(self):
        """Fixes 20 Dec 2026: a `grant_ready: true` permit without a `cards` key raised opaque
        `KeyError` instead of deriving every READY card cleanly (while keeping the permit file
        unmutated for `check_permit`)."""
        permit = {k: v for k, v in self.grant_ready().items() if k != "cards"}
        self.assertNotIn("cards", permit)
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["permit"], "checked")
        self.assertEqual(sorted(report["auto_granted"]), ["125/RS1.18", "125/RS1.19"])
        self.assertEqual([p["card"] for p in report["prepared"]], ["RS1.18", "RS1.19"])
        self.assertEqual(report["skipped"], [dict(task="125/RS1.22", reason="reserved path overlap")])
        # Execution keeps `check_permit` intact (no in-place mutation of `permit`).
        self.stub(d, "claim", "progress-url")
        self.stub(d, "run_one", lambda job, *_args, **_kw: {"holder": job.holder, "status": "READY-PROOF"})
        self.use_mode("execute").write_text(json.dumps(permit))
        executed = d.tick(self.args)
        self.assertEqual(len(executed["results"]), 2)
        # Without `grant_ready: true`, a missing or non-mapping `cards` fails with ValueError, not KeyError.
        for bad in ({k: v for k, v in permit.items() if k != "grant_ready"},
                    dict(permit, cards=["125/RS1.18"])):
            self.use_mode("preflight").write_text(json.dumps(bad))
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "permit cards must be a mapping"):
                d.tick(self.args)

    def test_a_grant_that_reserves_a_whole_repository_must_say_so(self):
        """Live receipt #4869/8213565931: omitted or bare top-level paths reserved all of `astrid/` and idled
        independent plans on the lane. A new start names files or subdirectories, or opts in."""
        grant = self.two_repositories()
        grant["also"] = {"astrid-app": {"paths": ["src/b.ts"]}}
        for paths in ([], ["astrid/"], ["astrid"], ["astrid/a.py", "tests/"]):
            with self.subTest(paths=paths):
                grant.update(paths=paths)
                grant.pop("whole_repo", None)
                with self.assertRaisesRegex(ValueError, "banodoco/astrid-agent: the grant reserves the whole "
                                                        "repository.*whole_repo true"):
                    d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
                grant["whole_repo"] = True
                self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).paths, tuple(paths))
        grant.pop("whole_repo")
        for paths in (["astrid/a.py"], ["astrid/core/"], ["README.md"]):
            with self.subTest(paths=paths):
                grant.update(paths=paths)
                self.assertEqual(d.prepare("125/RS1.18", "EMBER", self.permit, self.args).paths, tuple(paths))
        # Each other repository of the card is held to the same rule, with its own opt-in.
        grant.update(paths=["astrid/a.py"], also={"astrid-app": {}})
        with self.assertRaisesRegex(ValueError, "banodoco/astrid-app: the grant reserves the whole repository"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        grant["also"] = {"astrid-app": {"whole_repo": True}}
        d.prepare("125/RS1.18", "EMBER", self.permit, self.args)
        grant["whole_repo"] = "yes"
        with self.assertRaisesRegex(ValueError, "whole_repo is true or false"):
            d.prepare("125/RS1.18", "EMBER", self.permit, self.args)

    def test_scoped_sibling_plans_reserve_side_by_side_and_a_catch_all_idles_them(self):
        def holds(*paths):
            return SimpleNamespace(repositories=[SimpleNamespace(
                spec=SimpleNamespace(repo="banodoco/astrid-agent"), forecast=tuple(paths))])

        def active(*paths):
            return [dict(repo="banodoco/astrid-agent", paths=list(paths), holder="h", status="RUNNING")]

        running = active("astrid/packs/h3_av/shared/compile.py")
        self.assertIsNone(d.reservation_conflict(holds("astrid/core/timeline/"), running))
        self.assertIsNone(d.reservation_conflict(holds("astrid/packs/h3_av/shared/generation.py"), running))
        self.assertEqual(d.reservation_conflict(holds("astrid/packs/h3_av/"), running)["reserved"],
                         "astrid/packs/h3_av/shared/compile.py")
        # The reservation the guard refuses unless opted in: it blocks every sibling.
        self.assertIsNotNone(d.reservation_conflict(holds("astrid/"), running))
        self.assertTrue(d.catch_all(["astrid/"]) and d.catch_all([]) and not d.catch_all(["astrid/core/"]))

    def test_a_native_parent_pass_drains_disjoint_handoffs_and_serializes_overlapping_ones(self):
        """Without --limit one `--native-parent` pass admits every disjoint ready X and S handoff; a
        handoff whose paths another holds waits for it, and `--limit 1` stays the supervised first pass."""
        self.stub(d, "current")
        self.use_mode("preflight")
        self.stub(d, "native_readiness", dict(ready=True, reason=None, next_actor=""))

        def native(card, route, *paths):
            return replace(self.job, holder=f"timeline-fit-125-{card}-1", paths=tuple(paths), native=True,
                           provider=d.PARENT, spec=replace(self.spec, card=card, route=route))

        jobs = {"125/R1.1": native("R1.1", "X", "docs/one"), "125/R1.2": native("R1.2", "S", "docs/two"),
                "125/R1.3": native("R1.3", "X", "docs/one/sub")}
        candidates = [("125", card.split("/")[1], "EMBER") for card in jobs]

        def queue(args, permit=None, *, snapshot=None):
            snapshot.limits = (args.plan, None, None, [], candidates)
            snapshot.select = lambda excluded: []
            return dict(self.report, candidates=list(candidates), holds=[], skipped=[])

        self.stub(d, "queue", side_effect=queue)
        self.stub(d, "prepare", side_effect=lambda key, *a: jobs[key])
        self.args.limit = None
        report = d.tick(self.args)
        self.assertEqual([p["card"] for p in report["prepared"]], ["R1.1", "R1.2"])
        self.assertEqual([p["transport"] for p in report["prepared"]], ["native", "native"])
        self.assertEqual(report["skipped"], [dict(task="125/R1.3", reason="reserved path overlap")])
        self.assertEqual(report["reservation_conflicts"]["125/R1.3"]["holder"], jobs["125/R1.1"].holder)
        self.args.limit = 1
        report = d.tick(self.args)
        self.assertEqual([p["card"] for p in report["prepared"]], ["R1.1"])

    def test_tick_prepare_reads_each_plan_board_once_across_candidates(self):
        """Agent Green 20 Dec 2026: preparing many READY cards on one plan re-read the same board
        and comments endpoint once per card because `tick` ran `prepare` outside `_dev_reads_once`."""
        permit = self.grant_ready()
        endpoints = []
        board = {"number": 4932, "title": "board: lane dependable plan 125", "state": "open", "comments": 0, "body": ""}

        def fake_api_send(method, endpoint, payload=None):
            endpoints.append((method, endpoint))
            if endpoint.endswith("/comments?per_page=100&page=1"):
                return []
            return board

        self.stub(d.dev, "_dev_api_send", side_effect=fake_api_send)
        self.stub(d.dev, "_dev_board", side_effect=lambda ctx, **kw: d.dev._dev_api("GET", "/repos/banodoco/astrid-dev/issues/4932"))
        self.stub(d.dev, "_dev_holder_chain", side_effect=lambda ctx, b, card: (
            d.dev._dev_api("GET", f"/repos/banodoco/astrid-dev/issues/{b['number']}/comments?per_page=100&page=1"), [])[1])
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        # All three candidates ran `prepare()` (RS1.22 was skipped after preparation on path overlap).
        self.assertEqual([p["card"] for p in report["prepared"]], ["RS1.18", "RS1.19"])
        self.assertEqual(report["skipped"], [dict(task="125/RS1.22", reason="reserved path overlap")])
        self.assertEqual(endpoints.count(("GET", "/repos/banodoco/astrid-dev/issues/4932")), 1)
        self.assertEqual(endpoints.count(("GET", "/repos/banodoco/astrid-dev/issues/4932/comments?per_page=100&page=1")), 1)

    def test_pending_proof_of_an_auto_granted_card_resumes_and_its_holder_guard_stays(self):
        permit = self.grant_ready()
        job = d.prepare("125/RS1.18", "EMBER", permit, self.args)
        d.record(self.args.state_dir, job, "PROOF_PENDING", worker_base=job.expected_base, worker_sha="b" * 40,
                 base_sha=job.expected_base, head_sha="b" * 40, branch=f"task/125/{job.spec.card}",
                 selectors="test_check_docs.py", workflow=".github/workflows/focused-proof.yml", run_attempt=1,
                 run_id=7, run_url=f"https://github.com/{job.spec.repo}/actions/runs/7",
                 proof_deadline="2099-01-01T00:00:00+00:00", authority=job.authority)
        poll = self.stub(d, "proof_step", dict(status="READY-PROOF", proof_state="success"))
        self.stub(d, "claim", "progress-url")
        self.stub(d, "run_one")
        self.use_mode("execute").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["proofs"], [dict(status="READY-PROOF", proof_state="success")])
        self.assertEqual(poll.call_args.args[0].authority, job.authority)
        # The card's delivery is spent: a later pass never grants it again, which needs an explicit
        # retry. Its paths stay reserved against later writers.
        self.assertEqual(report["auto_granted"], {"125/RS1.19": self.DERIVED["125/RS1.19"]})
        self.assertEqual(report["skipped"], [dict(task="125/RS1.22", reason="reserved path overlap")])
        self.assertIn("SPENT [125] RS1.18: spent delivery awaiting review/reconcile: not new work "
                      "(dependable-125-RS1.18-e1 PROOF_PENDING)", report["attention"])
        # An ordinary permit does not list the card, so it resumes nothing.
        poll.reset_mock()
        self.args.execute.write_text(json.dumps({k: v for k, v in permit.items() if k != "grant_ready"}))
        d.tick(self.args)
        poll.assert_not_called()

    def test_auto_granted_native_proof_resumes_after_its_own_claim_only(self):
        # Motion 142/R1.3a: the first pass computes authority before its board claim.
        binding = dict(transport="native", model="example-parent-model", effort="max")
        permit = self.grant_ready(routes={"X": binding})
        self.args.native_parent = True
        self.stub(d.runner, "load_card_spec", replace(self.spec, card="RS1.19", route="X",
                  repo="banodoco/astrid-agent", proof="tests/test_inputs.py"))
        job = d.prepare("125/RS1.19", "START", permit, self.args)
        self.assertTrue(job.native)
        self.assertFalse(job.reserved)
        d.record(self.args.state_dir, job, "PROOF_PENDING", worker_base=job.expected_base,
                 worker_sha="b" * 40, base_sha=job.expected_base, head_sha="b" * 40,
                 branch="task/125/RS1.19", selectors=job.spec.proof, run_attempt=1,
                 workflow=".github/workflows/focused-proof.yml", run_id=7,
                 run_url=f"https://github.com/{job.spec.repo}/actions/runs/7",
                 proof_deadline="2099-01-01T00:00:00+00:00", authority=job.authority)
        poll = self.stub(d, "proof_step")
        reservation = self.stub(d.dev, "_dev_open_reservation", job.holder)
        d.resume_proof(self.args, permit, job.holder)
        resumed = poll.call_args.args[0]
        self.assertEqual((resumed.holder, resumed.authority), (job.holder, job.authority))
        poll.reset_mock()
        reservation.return_value = "another-holder"
        with self.assertRaisesRegex(ValueError, "reservation|authority"):
            d.resume_proof(self.args, permit, job.holder)
        reservation.return_value = job.holder
        # Explicit holder grants still bind exactly. A changed route, scope, session or activation
        # still refuses. The lane brief digest no longer binds the authority (D-A1), so it is not a
        # refusal here.
        for change in (dict(cards={"125/RS1.19": dict(self.DERIVED["125/RS1.19"], holder=job.holder)}),
                       dict(routes={"X": dict(binding, effort="high")}),
                       dict(grant_defaults=dict(permit["grant_defaults"], paths={"astrid-agent": ["tests/"]})),
                       dict(session="other"), dict(activation="other")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "authority"):
                d.resume_proof(self.args, dict(permit, **change), job.holder)
        poll.assert_not_called()
        # D-A1: a permit restamped onto a new brief still resumes the same receipt, so an in-flight
        # receipt survives the brief edit that killed its authority before.
        d.resume_proof(self.args, dict(permit, brief_sha256="changed"), job.holder)
        self.assertEqual(poll.call_args.args[0].authority, job.authority)

    def test_grant_ready_takes_each_cards_paths_from_its_own_scope(self):
        permit = self.grant_ready()
        # Two cards of one repository name paths of their own: neither reserves the other's.
        scopes = {"RS1.18": "astrid-dev `plans/125-element-runtime-adapters/inputs.md` and `evidence/run.md`",
                  "RS1.22": "astrid-dev `plans/125-element-runtime-adapters/evidence/`"}
        for row in self.rows:
            row.scope = scopes.get(row.task_id, row.scope)
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        claims = permit["grant_defaults"]["claims_left"]
        self.assertEqual(report["skipped"], [])
        self.assertEqual(report["auto_granted"], {
            "125/RS1.18": dict(repo="banodoco/astrid-dev", claims_left=claims, paths=[
                "plans/125-element-runtime-adapters/inputs.md", "evidence/run.md"]),
            # A row naming no path keeps its repository's default paths.
            "125/RS1.19": self.DERIVED["125/RS1.19"],
            "125/RS1.22": dict(repo="banodoco/astrid-dev", claims_left=claims,
                               paths=["plans/125-element-runtime-adapters/evidence"])})
        self.assertEqual(sorted(p["card"] for p in report["prepared"]), ["RS1.18", "RS1.19", "RS1.22"])
        # A card naming a path another holds still reserves it.
        self.rows[2].scope = "astrid-dev `evidence/run.md` and `plans/125-element-runtime-adapters/inputs.md`"
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [dict(task="125/RS1.22", reason="reserved path overlap")])
        # A Scope's paths belong to the repository it names before them.
        scope = ("astrid-agent `.github/workflows/ci.yml`, `.github/workflows/lanes.yml` (the `on:` blocks "
                 "and `-rA` only), `ci/agent-ceiling.tsv`; astrid-dev `env/x.py`")
        self.assertEqual(d.card_paths(SimpleNamespace(scope=scope), "banodoco/astrid-agent"),
                         [".github/workflows/ci.yml", ".github/workflows/lanes.yml", "ci/agent-ceiling.tsv"])
        self.assertEqual(d.card_paths(SimpleNamespace(scope=scope), "banodoco/astrid-dev"), ["env/x.py"])
        self.assertEqual(d.card_paths(SimpleNamespace(scope="read-only"), "banodoco/astrid-agent"), [])

    def test_grant_ready_counts_neither_a_link_nor_a_glob_and_a_pack_document_names_no_repository(self):
        permit = self.grant_ready()
        document = "[identity map](../../releases/18/evidence/scoping/steerable-motion-subpacks.md#upgrades)"
        for row, scope in zip(self.rows, (f"astrid-dev records per {document} and `tests/**/test_all.py`",
                                          f"astrid-agent `astrid/core/pack/` projection; {document}",
                                          f"Agent pack transactions; apply {document}")):
            row.scope = scope
        # A pack repository the plan records by pack PR, named as such, is where such a card writes.
        self.rows.append(SimpleNamespace(task_id="RS1.23", depends_on="—", outcome="Stage NKD",
                                         scope=f"Steerable-Motion `subpacks/nkd/`; {document}",
                                         proof="test_check_docs.py", route="N"))
        self.stub(d.runner, "pack_pr_route", {"banodoco/steerable-motion": "Steerable-Motion"})
        self.stub(d.runner, "pack_pr_pins", {"banodoco/steerable-motion": "c" * 40})
        self.stub(d.dev, "_dev_branch_pairs", {})
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["auto_granted"], {
            # A link's target and a glob name no path: the repository's default paths stand in.
            "125/RS1.18": self.DERIVED["125/RS1.18"],
            "125/RS1.19": dict(self.DERIVED["125/RS1.19"], paths=["astrid/core/pack"]),
            "125/RS1.23": dict(repo="banodoco/steerable-motion", paths=["subpacks/nkd"],
                               claims_left=permit["grant_defaults"]["claims_left"])})
        # A link into a pack repository's documents is evidence, not a write there.
        self.assertEqual(report["skipped"], [dict(
            task="125/RS1.22", reason="grant_ready cannot name one repository for the card; grant it explicitly",
            fix="the card's outcome and Scope name no repository the plan records a branch or a pack pin for; "
                "grant 125/RS1.22 explicitly in the permit's cards with repo and paths, or name one recorded "
                "repository in its Scope")])

    def test_an_unpinned_pack_card_is_refused_with_the_record_to_fix(self):
        """Steerable Motion, 16 Dec 2026: Plans 140 and 143 recorded no pack pin, so every card
        naming a pack repository was refused and the lane could not tell which record to fix."""
        permit = self.grant_ready()
        self.rows.append(SimpleNamespace(task_id="RS1.23", depends_on="—", outcome="Stage NKD",
                                         scope="Steerable-Motion `subpacks/nkd/`", proof="test_check_docs.py", route="N"))
        self.stub(d, "context", SimpleNamespace(rows=self.rows, path=Path("plans/125-x"), number=125))
        self.stub(d.runner, "pack_pr_route", {"banodoco/steerable-motion": "Steerable-Motion"})
        self.stub(d.runner, "pack_pr_pins", {})
        self.stub(d.dev, "_dev_branch_pairs", {})
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual([s for s in report["skipped"] if s["task"] == "125/RS1.23"], [dict(
            task="125/RS1.23", reason="grant_ready cannot name one repository for the card; grant it explicitly",
            fix="plans/125-x/inputs.md records no single pinned revision for `Steerable-Motion`, which the card "
                "names and the plan routes by pack PR; record one there: a link such as "
                "https://github.com/banodoco/steerable-motion/tree/<40-character commit>, or a table row "
                "| Steerable-Motion | `<40-character commit>` |")])
        self.assertNotIn("125/RS1.23", report["auto_granted"])
        # The same card is granted once the plan records the pin.
        self.stub(d.runner, "pack_pr_pins", {"banodoco/steerable-motion": "c" * 40})
        permit["grant_defaults"]["paths"]["steerable-motion"] = ["subpacks/nkd"]
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertNotIn("125/RS1.23", [s["task"] for s in report["skipped"]])
        self.assertEqual(report["auto_granted"]["125/RS1.23"],
                         dict(repo="banodoco/steerable-motion", paths=["subpacks/nkd"],
                              claims_left=permit["grant_defaults"]["claims_left"]))

    def test_grant_ready_resolves_aliases_and_grants_a_card_spanning_two_repositories(self):
        permit = self.grant_ready()
        claims = permit["grant_defaults"]["claims_left"]
        self.rows[:] = [SimpleNamespace(task_id=card, depends_on="—", outcome=card, scope=scope, proof=proof, route="N")
                        for card, scope, proof in (
                            # An alias labels the paths after it; one in prose names no repository.
                            ("RS1.18", "Agent `astrid/core/pack/` projection; Dev evidence",
                             "Agent `python -m pytest -q tests/core/pack/test_relationships.py`"),
                            # A Scope naming two repositories is one holder's grant: `repo` then `also`.
                            ("RS1.19", "Runtime `runtime_protocol/door.py`; App `src/integrations/runtime/client.ts`. "
                                       "Reuse Agent receipts on retries",
                             "Runtime `python -m pytest -q tests/test_door.py`; App `npm run test:app -- src/b.test.ts`"),
                            # A bare path after an alias belongs to it.
                            ("RS1.22", "App src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx and SchemaForm",
                             "`npm run test:app -- src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.test.tsx`"),
                            # A pack repository does not join a product repository under `also`.
                            ("RS1.24", "Agent `astrid/sdk/shot_plan.py` and Steerable-Motion `docs/recipes/references.json`",
                             "Agent `python -m pytest -q tests/sdk/test_shot_plan.py`"))]
        self.stub(d.runner, "pack_pr_route", {"banodoco/steerable-motion": "Steerable-Motion"})
        self.stub(d.runner, "pack_pr_pins", {"banodoco/steerable-motion": "c" * 40})
        permit["grant_defaults"]["paths"]["steerable-motion"] = ["docs/recipes"]

        def load(root, plan, card, repo_override=None, pairs=None, **_):
            if repo_override == "banodoco/steerable-motion" and pairs is None:
                raise ValueError("target disagrees with the card or its recorded plan branches")
            return replace(self.spec, card=card, route="N", repo=repo_override or self.spec.repo,
                           proof=next(row.proof for row in self.rows if row.task_id == card))

        self.stub(d.runner, "load_card_spec", side_effect=load)
        self.args.limit = 4
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["auto_granted"], {
            "125/RS1.18": dict(repo="banodoco/astrid-agent", paths=["astrid/core/pack"], claims_left=claims),
            "125/RS1.19": dict(repo="banodoco/astrid-runtime", paths=["runtime_protocol/door.py"], claims_left=claims,
                               also={"astrid-app": dict(paths=["src/integrations/runtime/client.ts"])}),
            "125/RS1.22": dict(repo="banodoco/astrid-app",
                               paths=["src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx"],
                               claims_left=claims)})
        self.assertEqual(report["skipped"], [dict(
            task="125/RS1.24",
            reason="a card spanning several repositories runs in product repositories on recorded plan branches")])
        runtime, = [p for p in report["prepared"] if p["card"] == "RS1.19"]
        self.assertEqual([(a["repo"], a["paths"]) for a in runtime["also"]],
                         [("banodoco/astrid-app", ["src/integrations/runtime/client.ts"])])
        self.assertEqual([p["card"] for p in report["prepared"]], ["RS1.18", "RS1.19", "RS1.22"])
        # A pack repository the plan routes by pack PR but records no single pin for names none of
        # the card's repositories: the rest is never granted alone.
        row = SimpleNamespace(task_id="RS1.25", depends_on="—", outcome="Stage", route="N",
                              scope="Agent `astrid/sdk/shot_plan.py` and Steerable-Motion `docs/recipes/references.json`",
                              proof="Agent `python -m pytest -q tests/sdk/test_shot_plan.py`")
        ctx = SimpleNamespace(rows=[row], path=Path("plans/125-x"))
        self.assertEqual(d.card_repositories(ctx, row), ["banodoco/astrid-agent", "banodoco/steerable-motion"])
        self.stub(d.runner, "pack_pr_pins", {})
        with self.assertRaisesRegex(ValueError, "cannot name one repository") as refused:
            d.ready_grant(permit, "125", "RS1.25", ctx)
        self.assertEqual(refused.exception.fix,
                         "plans/125-x/inputs.md records no single pinned revision for `Steerable-Motion`, which the "
                         "card names and the plan routes by pack PR; record one there: a link such as "
                         "https://github.com/banodoco/steerable-motion/tree/<40-character commit>, or a table row "
                         "| Steerable-Motion | `<40-character commit>` |")

    def test_grant_ready_scopes_paths_after_vibecomfy_as_landing_scope_spells_it(self):
        permit = self.grant_ready()
        claims = permit["grant_defaults"]["claims_left"]
        # `landing_scope.scope_paths` recognises a repository only as `landing_scope.REPOSITORIES` spells it.
        self.rows[:] = [SimpleNamespace(task_id=card, depends_on="—", outcome=card, scope=scope, proof=proof, route="N")
                        for card, scope, proof in (
                            ("RS1.18", "VibeComfy `src/y.py` and `docs/z.md`", "test_check_docs.py"),
                            ("RS1.19", "Agent `astrid/a.py`; VibeComfy `src/v/y.tsx`",
                             "Agent `python -m pytest -q tests/core/pack/test_relationships.py`; "
                             "VibeComfy `npm run test -- src/v/y.test.ts`"))]
        permit["grant_defaults"]["paths"]["vibecomfy"] = ["config/"]

        def load(root, plan, card, repo_override=None, **_):
            return replace(self.spec, card=card, route="N", repo=repo_override or self.spec.repo,
                           proof=next(row.proof for row in self.rows if row.task_id == card))

        self.stub(d.runner, "load_card_spec", side_effect=load)
        self.use_mode("preflight").write_text(json.dumps(permit))
        report = d.tick(self.args)
        self.assertEqual(report["skipped"], [])
        self.assertEqual(report["auto_granted"], {
            "125/RS1.18": dict(repo="banodoco/vibecomfy", paths=["src/y.py", "docs/z.md"], claims_left=claims),
            # The paths after `VibeComfy` are granted to it alone: neither to the repository named before
            # it nor as its default paths.
            "125/RS1.19": dict(repo="banodoco/astrid-agent", paths=["astrid/a.py"], claims_left=claims,
                               also={"vibecomfy": dict(paths=["src/v/y.tsx"])})})
        agent, = [p for p in report["prepared"] if p["card"] == "RS1.19"]
        self.assertEqual([(a["repo"], a["paths"]) for a in agent["also"]], [("banodoco/vibecomfy", ["src/v/y.tsx"])])

    def test_direct_landing_is_closed_by_pr_never_accepted(self):
        self.stub(d, "card_spec", replace(self.spec, plan="124", card="QG-8", plan_branch="release/17/main"))
        reservation = self.stub(d, "reservation")
        row = dict(plan="124", card="QG-8", head_sha="b" * 40)
        with self.assertRaisesRegex(ValueError, "task close --pr, never task accept"):
            d.accept_product(self.args, self.permit, row, dict(repo=self.spec.repo, accept_sha="b" * 40), None)
        reservation.assert_not_called()

    def test_a_pass_record_holding_two_json_objects_refuses_naming_the_file(self):
        """A pass reads its own record through `read_record`. Two concatenated JSON objects in one
        `*.json` is a fault the reader names, not a bare `json.loads` "Extra data" traceback."""
        target = self.args.state_dir / "passes" / "scope.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('{"a": 1}{"b": 2}')
        with self.assertRaisesRegex(ValueError, re.escape(f"{target}: not a readable JSON record")):
            d.read_record(target)


class DispatchScopeReaderTests(unittest.TestCase):
    """Use the real target reader, since a stub returning the requested repo hides disagreement."""

    def setUp(self):
        self.row = SimpleNamespace(
            task_id="R1.5", route="X", outcome="Preview a selection", depends_on="—",
            scope=("astrid-agent astrid/core/pack/pack_management.py; "
                   "Runtime astrid_runtime/update.py; App `src/integrations/runtime/client.ts`"),
            proof=("Agent `tests/core/pack/test_pack_management.py`; "
                   "Runtime `tests/test_pack_management.py`; App `src/client.test.ts`"),
        )
        self.ctx = SimpleNamespace(rows=[self.row], lane=None, release=19, run_id=None,
                                   lane_path="releases/18/briefs/steerable-motion.md",
                                   lane_text="**Lane:** steerable-motion\n**Orchestrator:** signing `motion`\n",
                                   path=Path("plans/142-pack-relationships"), inputs="", plan="",
                                   repository="banodoco/astrid-dev", branch_record="")
        self.pairs = {"banodoco/" + name: "release/19/plan-142" for name in
                      ("astrid-app", "astrid-agent", "astrid-runtime", "vibecomfy")}
        for obj, attr, result in [
            ("otto.config", "load_workspace", SimpleNamespace()),
            ("records", "source_repository", self.ctx.repository),
            ("otto_dev", "_dev_context", self.ctx),
            ("otto_dev", "_dev_board", {"number": 4871}),
            ("otto_dev", "_dev_branch_pairs", self.pairs),
        ]:
            patcher = patch(f"{obj}.{attr}", return_value=result)
            patcher.start()
            self.addCleanup(patcher.stop)

    def specs(self, *repos):
        grant = {"repo": repos[0], "also": {repo: {"paths": ["src"]} for repo in repos[1:]}}
        return d.card_specs("142", "R1.5", grant, self.ctx)

    def test_literal_and_alias_targets_use_the_same_reader_and_per_repo_proof(self):
        repos = d.card_repositories(self.ctx, self.row)
        self.assertEqual(repos, ["banodoco/astrid-agent", "banodoco/astrid-runtime", "banodoco/astrid-app"])
        specs = self.specs(*repos)
        self.assertEqual([s.repo for s in specs], repos)
        self.assertTrue(all(s.plan_branch == "release/19/plan-142" for s in specs))
        self.assertEqual([d.runner.extract_proof_selectors("", s.proof, s.repo) for s in specs],
                         ["tests/core/pack/test_pack_management.py", "tests/test_pack_management.py",
                          "src/client.test.ts"])
        d.require_focused_selectors(specs)

    def test_a_single_grant_cannot_drop_aliases_or_choose_an_unlisted_branch(self):
        with self.assertRaisesRegex(ValueError, "multi-repository"):
            self.specs("astrid-agent")
        with self.assertRaisesRegex(ValueError, "names exactly"):
            self.specs("astrid-agent", "astrid-app")
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            self.specs("astrid-agent", "astrid-app", "astrid-runtime", "vibecomfy")
        del self.pairs["banodoco/astrid-runtime"]
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            self.specs("astrid-agent", "astrid-runtime", "astrid-app")

    def test_alias_prose_links_and_proof_mentions_cannot_authorize_a_target(self):
        self.row.scope = ("astrid-app src/view.ts; compare Agent receipts with Runtime and Dev "
                          "[evidence](https://github.com/banodoco/astrid-runtime/blob/main/a.py)")
        self.assertEqual(d.named_repositories(self.row), ["banodoco/astrid-app"])
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            self.specs("astrid-app", "astrid-agent")

    def test_every_missing_repository_is_named_before_workflow_lookup(self):
        self.row.proof = "Agent `tests/core/pack/test_pack_management.py`"
        specs = self.specs("astrid-agent", "astrid-runtime", "astrid-app")
        with self.assertRaisesRegex(ValueError, r"missing for banodoco/astrid-runtime, banodoco/astrid-app"):
            d.require_focused_selectors(specs)

    def test_vibecomfy_label_and_override_agree_without_accepting_other_targets(self):
        self.row.scope = "VibeComfy `src/y.py` and `docs/z.md`"
        self.row.proof = "test_check_docs.py"
        self.assertEqual(d.card_repositories(self.ctx, self.row), ["banodoco/vibecomfy"])
        self.assertEqual(self.specs("VibeComfy")[0].repo, "banodoco/vibecomfy")
        self.assertEqual(d.runner.resolve_target(self.pairs, {"vibecomfy"}, "VibeComfy"),
                         "banodoco/vibecomfy")
        for other in ("astrid-app", "unknown/VibeComfy", "vibecomfy-extra"):
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, "target disagrees"):
                self.specs(other)

    def test_config_filenames_and_evidence_links_dont_expand_the_grant(self):
        self.row.scope = ("App `config/astrid-runtime.json` see "
                          "[evidence](../astrid-agent/notes.md) and astrid-dev#123")
        self.assertEqual(d.named_repositories(self.row), ["banodoco/astrid-app"])

    def test_proof_selectors_still_need_labels(self):
        self.row.proof = "`tests/core/pack/test_pack_management.py`"
        with self.assertRaisesRegex(ValueError, "label every proof selector"):
            self.specs("astrid-agent", "astrid-runtime", "astrid-app")


class ManagedRoutingOverrideTests(unittest.TestCase):
    """`managed_routes` reads the routing file when one is configured and its static MANAGED_*
    defaults when none is, so a managed model change is one line in one file, never a Python edit."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.permit = dict(managed_profile="modal-v1", session="deploy", brief_sha256="hash",
                           activation="approved", cards={})

    def routing_file(self, text):
        """Write a routing table and make it the one `OTTO_MODEL_ROUTING` names."""
        path = self.home / "model-routing.yaml"
        path.write_text(text)
        env = patch.dict(d.os.environ, {"OTTO_MODEL_ROUTING": str(path)})
        env.start()
        self.addCleanup(env.stop)
        return path

    def test_routing_file_switches_managed_routes_with_no_code_change(self):
        self.routing_file(
            "default_route: N\n"
            "defaults_by_role:\n  worker: N\n  reviewer: review\n"
            "aliases:\n  sonnet: aws/us.anthropic.claude-sonnet-5-5\n"
            "routes:\n"
            "  N:\n    model: deepseek-flash\n    effort: default\n    transport: cli\n"
            "  X:\n    model: sonnet\n    effort: default\n    transport: native\n"
            "  S:\n    model: codex-astra\n    effort: high\n    transport: native\n"
            "  review:\n    model: codex-astra\n    effort: high\n    transport: native\n"
            "  plan_judgment:\n    model: codex-astra\n    effort: high\n    transport: native\n")
        bindings = d.managed_routes(self.permit)
        # `codex-astra` is a Codex CLI worker: its declared `native` transport is corrected to cli.
        self.assertEqual(bindings["S"], {"transport": "cli", "model": "codex-astra", "effort": "high"})
        # An alias is expanded to the concrete model id the file names, with transport preserved.
        self.assertEqual(bindings["X"], {"transport": "native",
                                         "model": "aws/us.anthropic.claude-sonnet-5-5",
                                         "effort": "default"})
        self.assertEqual(bindings["N"], {"transport": "cli", "model": "deepseek-flash", "effort": "default"})
        # The review roles read the same file rather than a second hard-coded id.
        self.assertEqual(d._load_routing_overrides()["plan_judgment"],
                         {"transport": "cli", "model": "codex-astra", "effort": "high"})
        self.assertEqual(d.managed_review(),
                         {"transport": "cli", "model": "codex-astra", "effort": "high",
                          "independent": True, "launch": False})

    def test_a_permit_that_pins_a_stale_model_is_refused(self):
        self.routing_file(
            "default_route: S\n"
            "defaults_by_role:\n  worker: S\n"
            "routes:\n"
            "  N:\n    model: codex-astra\n    effort: high\n    transport: native\n"
            "  X:\n    model: codex-astra\n    effort: high\n    transport: native\n"
            "  S:\n    model: codex-astra\n    effort: high\n    transport: native\n")
        with self.assertRaisesRegex(ValueError, "managed routes must match"):
            d.managed_routes(dict(self.permit, routes={"S": dict(d.MANAGED_SHARD)}))
        bound = d.managed_routes(dict(self.permit, routes={
            "S": {"transport": "cli", "model": "codex-astra", "effort": "high"}}))
        self.assertEqual(bound["S"], {"transport": "cli", "model": "codex-astra", "effort": "high"})

    def test_no_routing_file_falls_back_to_the_static_managed_defaults(self):
        with patch.dict(d.os.environ), patch.object(Path, "home", return_value=self.home):
            d.os.environ.pop("OTTO_MODEL_ROUTING", None)
            bindings = d.managed_routes(self.permit)
            review = d.managed_review()
        self.assertEqual(bindings["N"], {"transport": "cli", "model": d.modal.MANAGED_DEEPSEEK_MODEL,
                                         "effort": "default"})
        self.assertEqual(bindings["X"], d.MANAGED_XHARD)
        self.assertEqual(bindings["S"], d.MANAGED_SHARD)
        self.assertEqual(review, dict(**d.MANAGED_ASTRA, independent=True, launch=False))


class CleanForwardTests(unittest.TestCase):
    """`clean_forward` on real Git: a worker's task branch integrated onto a destination that moved."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.remote = home / "remote.git"
        self.clone = home / "clone"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remote)], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.clone)], check=True)
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "core.hooksPath", "/dev/null")
        self.git("remote", "add", "origin", str(self.remote))
        self.base = self.commit(dict(a="one\ntwo\nthree\nfour\n", b="base\n", c="base\n"), "base", start=None)
        self.spec = fixtures.EmberRunnerTests()._spec()
        self.branch = f"refs/heads/task/{self.spec.plan}/{self.spec.card}"
        patches = [patch.object(d.runner, name, value) for name, value in (
            ("_fetch_origin", lambda *a: None), ("automatic_focus", lambda *a: False),
            ("records_proof_route", lambda *a: False))]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", str(cwd or self.clone), *args], check=True, capture_output=True,
                              text=True).stdout.strip()

    def commit(self, files, message, start="main"):
        """A commit that changes `files` (a path to text, or None to delete) on top of `start`."""
        if start:
            self.git("checkout", "-q", "--detach", start)
        for path, text in files.items():
            if text is None:
                (self.clone / path).unlink()
            else:
                (self.clone / path).write_text(text)
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def integrate(self, worker, target):
        """Push the worker's `head` and the destination's `target`, then integrate the former onto the latter."""
        head, landed = self.commit(worker, "worker", self.base), self.commit(target, "landing", self.base)
        self.git("push", "-q", "--force", "origin", f"{head}:{self.branch}", f"{landed}:refs/heads/main")
        self.stub_remote = patch.object(d, "remote_base", lambda *a: landed)
        self.stub_remote.start()
        self.addCleanup(self.stub_remote.stop)
        merge, _ = d.clean_forward(self.clone, self.spec, self.base, head, landed, lambda: None)
        self.assertEqual(self.git("ls-remote", "origin", self.branch).split()[0], merge)
        return merge, head, landed

    def test_the_merge_adds_exactly_the_workers_change_to_the_moved_destination(self):
        merge, head, landed = self.integrate(dict(a="ONE\ntwo\n"), dict(b="landed\n"))
        self.assertEqual([self.git("show", f"{merge}:{p}") for p in ("a", "b")],
                         [self.git("show", f"{head}:a"), self.git("show", f"{landed}:b")])
        raw = ("diff", "--raw", "--no-abbrev")
        self.assertEqual(self.git(*raw, landed, merge), self.git(*raw, self.base, head))

    def test_a_path_both_sides_changed_identically_does_not_refuse(self):
        """Timeline Format E1 (16 Dec): five files the destination already carried in the same form."""
        merge, head, landed = self.integrate(dict(a="same\n", b="worker\n"), dict(a="same\n", c="landed\n"))
        # `a` is already on the destination exactly as the worker wrote it: the merge adds only `b`.
        self.assertEqual(self.git("diff", "--name-only", landed, merge), "b")
        self.assertEqual(self.git("show", f"{merge}:a"), self.git("show", f"{head}:a"))
        merge, _, landed = self.integrate(dict(c=None), dict(c=None, b="landed\n"))  # both deleted it
        self.assertEqual(self.git("diff", "--name-only", landed, merge), "")

    def test_a_true_overlap_still_refuses_even_when_the_text_merges_cleanly(self):
        """The worker changed the first line and the destination the last: Git merges the text, the
        guard still refuses the shared path."""
        head = self.commit(dict(a="ONE\ntwo\nthree\nfour\n", b="worker\n"), "worker", self.base)
        landed = self.commit(dict(a="one\ntwo\nthree\nFOUR\n"), "landing", self.base)
        # Git itself merges the two edits cleanly: only the guard stands between the branches.
        self.assertRegex(self.git("merge-tree", "--write-tree", landed, head), r"^[0-9a-f]{40}$")
        self.git("push", "-q", "--force", "origin", f"{head}:{self.branch}", f"{landed}:refs/heads/main")
        with patch.object(d, "remote_base", lambda *a: landed), self.assertRaisesRegex(
                ValueError, "both sides changed a, inspect the shared paths"):
            d.clean_forward(self.clone, self.spec, self.base, head, landed, lambda: None)
        self.assertEqual(self.git("ls-remote", "origin", self.branch).split()[0], head)

    def test_nothing_to_integrate_refuses(self):
        self.git("push", "-q", "--force", "origin", f"{self.base}:{self.branch}")
        with patch.object(d, "remote_base", lambda *a: self.base), self.assertRaisesRegex(
                ValueError, "integration changes the worker delta"):
            d.clean_forward(self.clone, self.spec, self.base, self.base, self.base, lambda: None)


class ClaimRefusalSummaryTests(unittest.TestCase):
    def test_refusal_summary_surfaces_cause_instead_of_rule_urls(self):
        receipt = SimpleNamespace(
            ok=False,
            missing=(
                "dependencies-and-holder: unverified dependency Plan 141 EX-1: record the exact merge — "
                "governing rule: https://github.com/banodoco/astrid-dev/blob/deadbeef/agent/shared/workstreams/close-task.md#the-closed-line; "
                "https://github.com/banodoco/astrid-dev/blob/deadbeef/agent/roles/manager/review.md#steps",
            ),
            errors=(),
            render=lambda: "transition task-claim: refused\n" + "x" * 300 + "close-task.md#the-closed-line",
        )
        summary = d._claim_refusal_summary(receipt)
        self.assertIn("unverified dependency Plan 141 EX-1", summary)
        self.assertNotIn("close-task.md#the-closed-line", summary)

class NativeBudgetAndAppSelectorTests(unittest.TestCase):
    def test_native_reply_grants_full_worker_budget_after_author_takes_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state"
            state.mkdir()
            prompt = Path(tmp) / "prompts" / "start.txt"
            prompt.parent.mkdir()
            prompt.write_text("prompt body", encoding="utf-8")
            job = d.Job(fixtures.EmberRunnerTests()._spec(), "lane-141-EX-5-3", d.PARENT,
                        "modal/zai-org/GLM-5.4", "default", ("docs/a",), native=True)
            # Initial deadline is 100 + 100 = 200; author takes at t=195 (only 5s left on pre-take clock)
            # and replies at t=260, well past the original 200 deadline but within its 100s worker_budget.
            clock = [100.0]
            step = [0]

            def fake_monotonic():
                return clock[0]
            taken_snapshot = {}
            take = {}

            def fake_sleep(_):
                step[0] += 1
                if step[0] == 1:
                    clock[0] = 195.0
                    take.update(d.relay(state, job.holder, "sm-ex5-x3"))
                elif step[0] == 2:
                    taken_snapshot.update(json.loads((state / f"{job.holder}.json").read_text()))
                    clock[0] = 260.0
                    d.relay(state, job.holder, "sm-ex5-x3", "COMMIT docs/a\nProof: test_a.py",
                            attempt=take["native_attempt"])
                else:
                    clock[0] += 500.0

            with patch.object(d.time, "monotonic", side_effect=fake_monotonic), \
                    patch.object(d.time, "sleep", side_effect=fake_sleep):
                reply = d.native_reply(job, state, prompt, Path(tmp), 200.0, worker_budget=100.0)
            self.assertEqual(reply, "COMMIT docs/a\nProof: test_a.py")
            self.assertEqual(taken_snapshot["native_agent"], "sm-ex5-x3")
            self.assertIn("taken_at", taken_snapshot)

    def test_app_node_test_only_card_reports_non_vitest_selector_cause(self):
        spec = replace(
            fixtures.EmberRunnerTests()._spec(),
            repo="banodoco/astrid-app",
            proof="Local: `node --test scripts/installer/release-sync.test.mjs` passes.",
        )
        ctx = SimpleNamespace(number="31", lane="fixes", brief_path="releases/18/briefs/fixes.md")
        permit = {
            "session": "disp-1",
            "cards": {"31/RS1.18": {"paths": ["scripts/installer/release-sync.mjs"],
                                    "claims_left": "local node --test only"}},
            "astra": "gpt-6.3-astra",
            "astra_transport": "cli",
        }
        args = SimpleNamespace(native_parent=False, native_astra=None, muse_cli_login=False)
        with patch.object(d, "context", return_value=ctx), \
                patch.object(d, "plan_dispatcher", return_value={"session": "disp-1"}), \
                patch.object(d, "card_specs", return_value=[spec]), \
                patch.object(d, "pack_pr_venue", return_value=""):
            with self.assertRaisesRegex(ValueError,
                                        r"record focused test selectors.*focused-proof\.py.*release-sync\.test\.mjs"):
                d.prepare("31/RS1.18", "START", permit, args)


def detached_pass(config_path):
    """One execute pass under the stubs a real child process cannot inherit, for the tests that start a pass
    with --detach, and the launcher that starts it: both run this file with the config in `DETACHED_PASS`.
    This file stands in for task_dispatch.py on the pass's command line, so the launcher names it as the
    script it starts again."""
    config = json.loads(Path(config_path).read_text())
    d.__file__ = __file__
    authority_fixture.serve()
    job = d.Job(fixtures.EmberRunnerTests()._spec(), config["holder"], "muse", d.runner.DEFAULT_MODEL, None, ("docs/a",))
    for name, value in (("current", None), ("queue", config["report"]), ("prepare", job), ("claim", "progress-url")):
        patch.object(d, name, return_value=value).start()
    release = Path(config["release"])

    def run_one(job, state_dir, base_dir, **_):
        deadline = time.monotonic() + 300
        while not release.exists() and time.monotonic() < deadline:
            time.sleep(0.05)
        d.record(state_dir, job, "READY-PROOF", head_sha="b" * 40, run_id=45)
        return dict(status="READY-PROOF", card=job.spec.card)

    patch.object(d, "run_one", side_effect=run_one).start()
    return d.main()


class _Direct:
    """A `direct_url.json` body for one install, as `importlib.metadata` returns it."""

    def __init__(self, direct):
        self.direct = direct

    def read_text(self, name):
        return json.dumps(self.direct) if name == "direct_url.json" and self.direct is not None else None


class _Ran:
    def __init__(self, stdout=""):
        self.stdout = stdout
        self.returncode = 0


class OttoPinRefreshTests(unittest.TestCase):
    """`task_dispatch.py` names the fix when the installed Otto is not the commit otto.toml pins,
    and a fast-forward installs that pin before it reruns, instead of dying on a bare `ImportError`
    once a pin bump lands under a stale Otto (RM#1/8093570591)."""
    PIN = "c" * 40

    def declaration(self, root, commit=None):
        (Path(root) / "otto.toml").write_text(
            f'version = 1\n\n[otto]\ncommit = "{commit or self.PIN}"\n', encoding="utf-8")
        return Path(root)

    def test_a_git_install_of_another_commit_names_the_setup_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.declaration(tmp)
            direct = {"url": "https://github.com/banodoco/otto", "vcs_info": {"commit_id": "a" * 40}}
            with patch("importlib.metadata.distribution", return_value=_Direct(direct)):
                problem = d.otto_pin_problem(root)
        self.assertIn("bash env/otto-setup.sh", problem)
        self.assertIn("a" * 12, problem)
        self.assertIn(self.PIN[:12], problem)

    def test_the_pinned_commit_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.declaration(tmp)
            with patch("importlib.metadata.distribution", return_value=_Direct({"vcs_info": {"commit_id": self.PIN}})):
                self.assertIsNone(d.otto_pin_problem(root))

    def test_editable_and_non_git_installs_are_left_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.declaration(tmp)
            for direct in ({"url": "file:///src/otto", "dir_info": {"editable": True}}, None):
                with patch("importlib.metadata.distribution", return_value=_Direct(direct)):
                    self.assertIsNone(d.otto_pin_problem(root))

    def test_a_checkout_without_a_pinned_otto_toml_is_left_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("importlib.metadata.distribution", return_value=_Direct({"vcs_info": {"commit_id": "a" * 40}})):
                self.assertIsNone(d.otto_pin_problem(Path(tmp)))

    def test_install_pinned_otto_runs_the_setup_script_and_rechecks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.declaration(tmp)
            with patch.dict(os.environ, {"PIP_TARGET": "/lane", "PIP_PYTHON": "/lane/bin/python"}), \
                 patch.object(d.subprocess, "run", return_value=_Ran()) as run, \
                 patch.object(d, "otto_pin_problem", return_value="still stale") as check:
                self.assertEqual(d.install_pinned_otto(root), "still stale")
            self.assertEqual(run.call_args.args[0],
                             ["bash", str(root / "env/otto-setup.sh"), "--python", sys.executable])
            self.assertEqual(run.call_args.kwargs.get("cwd"), root)
            self.assertNotIn("PIP_TARGET", run.call_args.kwargs["env"])
            self.assertNotIn("PIP_PYTHON", run.call_args.kwargs["env"])
            check.assert_called_once_with(root, require_pin=True)

    def test_setup_failure_stops_even_if_the_pin_appears_correct(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.declaration(tmp)
            (root / "env").mkdir()
            (root / "env/otto-setup.sh").write_text("exit 23\n")
            with patch("importlib.metadata.distribution", return_value=_Direct({"vcs_info": {"commit_id": self.PIN}})):
                self.assertIn("otto-setup.sh exited 23", d.install_pinned_otto(root))

    def test_a_repair_must_verify_the_git_pin_even_after_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.declaration(tmp)
            for direct in (None, {"dir_info": {"editable": True}}, {}):
                with self.subTest(direct=direct), patch.object(d.subprocess, "run", return_value=_Ran()), \
                     patch("importlib.metadata.distribution", return_value=_Direct(direct)):
                    self.assertIn("cannot verify", d.install_pinned_otto(root))

    def test_controller_repairs_its_own_venv_under_a_different_lane_activation(self):
        """Real setup and metadata reads. Only pip is a local stub, including its stale-cache retry."""
        with tempfile.TemporaryDirectory(prefix="pin test ") as tmp:
            root = self.declaration(tmp)
            (root / "env").mkdir()
            shutil.copyfile(d.ROOT / "env/otto-setup.sh", root / "env/otto-setup.sh")
            controller, lane = root / "controller env", root / "lane env"
            old = tomllib.loads((d.ROOT / "otto.toml").read_text())["otto"]["commit"]
            pins = {}
            for path, commit in ((controller, old), (lane, "d" * 40)):
                venv.EnvBuilder(with_pip=False, symlinks=True).create(path)
                site = subprocess.check_output([str(path / "bin/python"), "-I", "-c",
                                                "import sysconfig; print(sysconfig.get_path('purelib'))"], text=True)
                metadata = Path(site.strip()) / "banodoco_otto-1.dist-info"
                self.assertTrue(metadata.is_relative_to(path))
                metadata.mkdir()
                (metadata / "METADATA").write_text("Name: banodoco-otto\nVersion: 1\n")
                pins[path] = metadata / "direct_url.json"
                pins[path].write_text(json.dumps({"vcs_info": {"commit_id": commit}}))
            python = controller / "bin/python"
            # `python -m pip` sees this file in setup's cwd. It cannot touch either real installation.
            (root / "pip.py").write_text("""
import json, os, sys, sysconfig
from pathlib import Path
prefix = Path(sys.prefix)
if prefix.parent != Path.cwd() or sys.argv[1] != "install":
    raise SystemExit(51)
with (prefix / "calls").open("a") as log:
    print(json.dumps([sys.executable, os.environ.get("VIRTUAL_ENV"), os.environ["PATH"].split(os.pathsep)[0],
                      "--force-reinstall" in sys.argv]), file=log)
if "--force-reinstall" in sys.argv:
    metadata = Path(sysconfig.get_path("purelib")) / "banodoco_otto-1.dist-info"
    (metadata / "direct_url.json").write_text(json.dumps({"vcs_info": {"commit_id": sys.argv[-1].split("@")[-1]}}))
""")
            # Locate the same Dev/Otto modules as this suite, after the new venv's site-packages.
            program = """
import json, os, sys
from pathlib import Path
sys.path.extend(json.loads(sys.argv[1]))
import task_dispatch
before = dict(os.environ)
problem = task_dispatch.install_pinned_otto(Path.cwd())
if problem:
    raise SystemExit(problem)
assert before == dict(os.environ)
"""
            env = dict(PATH=str(lane / "bin") + os.pathsep + os.defpath, VIRTUAL_ENV=str(lane),
                       HOME=tmp, PIP_NO_INDEX="1", GIT_ALLOW_PROTOCOL="file", PYTHONDONTWRITEBYTECODE="1")
            result = subprocess.run([str(python), "-c", program, json.dumps(sys.path)], cwd=root, env=env,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(self.PIN, result.stdout)
            self.assertFalse((lane / "calls").exists())
            self.assertEqual(json.loads(pins[lane].read_text())["vcs_info"]["commit_id"], "d" * 40)
            self.assertEqual(json.loads(pins[controller].read_text())["vcs_info"]["commit_id"], self.PIN)
            self.assertEqual([json.loads(line) for line in (controller / "calls").read_text().splitlines()],
                             [[str(python), str(controller), str(controller / "bin"), retry]
                              for retry in (False, True)])

    def test_a_fast_forward_installs_the_pins_otto_before_it_reruns(self):
        """The pass fast-forwards onto code pinning another Otto: it installs that pin and only then
        execs the rerun, so the rerun's imports find the code the pin moved."""
        head = {"sha": "a" * 40}

        def command(*argv, cwd=None):
            if argv == ("git", "rev-parse", "HEAD"):
                return head["sha"]
            if argv == ("git", "rev-parse", "refs/remotes/origin/main"):
                return "b" * 40
            if argv[:2] == ("git", "merge"):
                head["sha"] = "b" * 40
            return ""

        def run(argv, **kwargs):
            return _Ran("refs/heads/main" if argv[1:2] == ["symbolic-ref"] else "")

        stderr = io.StringIO()
        with patch.object(d, "command", side_effect=command), \
             patch.object(d.subprocess, "run", side_effect=run), \
             patch.object(d, "repository_identity", return_value=d.runner.RECORDS_PROOF_REPO), \
             patch.object(d.dev, "_dev_remote_tip", return_value="b" * 40), \
             patch.object(d, "otto_pin_problem", side_effect=["Otto stale", None]), \
             patch.object(d, "install_pinned_otto", return_value=None) as install, \
             patch.object(d.os, "execve") as execve, contextlib.redirect_stderr(stderr):
            d.fast_forward("digest")
        install.assert_called_once_with()
        execve.assert_called_once()
        self.assertIn("Otto stale", stderr.getvalue())
        self.assertIn("installing otto.toml's pin", stderr.getvalue())

    def test_a_stale_pin_repairs_itself_once_then_reruns(self):
        """D-A2: a scheduled pass on a checkout whose committed pin is not installed installs that
        pin and re-runs the same command, carrying a one-shot guard so the repair cannot loop."""
        with patch.dict(d.os.environ):
            d.os.environ.pop(d.BOOTSTRAP_PIN_REPAIR_ENV, None)
            stderr = io.StringIO()
            with patch.object(d, "otto_pin_problem", return_value="Otto stale"), \
                 patch.object(d, "install_pinned_otto", return_value=None) as install, \
                 patch.object(d.os, "execve") as execve, contextlib.redirect_stderr(stderr):
                d.bootstrap_pin_guard()
        install.assert_called_once_with()
        execve.assert_called_once()
        argv, exec_env = execve.call_args.args[1], execve.call_args.args[2]
        self.assertEqual(argv[0], sys.executable)
        self.assertEqual(exec_env[d.BOOTSTRAP_PIN_REPAIR_ENV], "1")
        self.assertIn("Otto stale", stderr.getvalue())
        self.assertIn("installing otto.toml's pin", stderr.getvalue())

    def test_a_matching_bootstrap_pin_is_left_alone(self):
        with patch.object(d, "otto_pin_problem", return_value=None), \
             patch.object(d, "install_pinned_otto") as install, \
             patch.object(d.os, "execve") as execve:
            d.bootstrap_pin_guard()
        install.assert_not_called()
        execve.assert_not_called()

    def test_a_repaired_pin_still_stale_exits_loud_without_reinstalling(self):
        with patch.dict(d.os.environ, {d.BOOTSTRAP_PIN_REPAIR_ENV: "1"}), \
             patch.object(d, "otto_pin_problem", return_value="Otto stale"), \
             patch.object(d, "install_pinned_otto") as install, \
             patch.object(d.os, "execve") as execve:
            with self.assertRaises(SystemExit) as caught:
                d.bootstrap_pin_guard()
        self.assertEqual(str(caught.exception), "Otto stale")
        install.assert_not_called()
        execve.assert_not_called()

    def test_a_failed_bootstrap_repair_exits_loud_with_the_installers_reason(self):
        with patch.dict(d.os.environ):
            d.os.environ.pop(d.BOOTSTRAP_PIN_REPAIR_ENV, None)
            with patch.object(d, "otto_pin_problem", return_value="Otto stale"), \
                 patch.object(d, "install_pinned_otto", return_value="otto-setup.sh exited 23"), \
                 patch.object(d.os, "execve") as execve:
                with self.assertRaises(SystemExit) as caught:
                    d.bootstrap_pin_guard()
        self.assertIn("Otto stale", str(caught.exception))
        self.assertIn("otto-setup.sh exited 23", str(caught.exception))
        execve.assert_not_called()


if __name__ == "__main__":
    if os.environ.get(DETACHED_PASS):
        raise SystemExit(detached_pass(os.environ[DETACHED_PASS]))
    unittest.main()
