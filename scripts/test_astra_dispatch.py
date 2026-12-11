"""Offline checks for a dispatcher lane. No worker, network or live board."""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import otto_dev as dev
from records import lane_astra, lane_brief


LANE = """**Lane:** demo
**Releases:** 18
**State:** running
**Go:** Owner, recorded in the release ruling

## How it runs

**Option:** dispatcher. Use the assigned workers.

## Roles

- **Deployer:** `demo-deployer`. Plans: 32. At most 2 open writers and 2 new starts.
- **Ember:** on
- **Astra:** X, S
"""
BRIEF = "releases/18/briefs/demo.md"
CARDS = [(32, "C1", "N"), (32, "C2", "X"), (32, "C3", "S")]


class AstraDispatchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.workspace = SimpleNamespace(root=Path(folder.name))
        self.path = self.workspace.root / BRIEF
        self.path.parent.mkdir(parents=True)
        self.path.write_text(LANE)
        (self.workspace.root / "releases/18.md").write_text("- **ChatGPT account:** At most 0 open writers")
        self.ctx = SimpleNamespace(number=32, repository="demo/dev", fields={"Status": "active"}, release=18, lane={"lane": "demo"},
                                   lane_text=LANE, rows=[SimpleNamespace(task_id=card, route=route, progress="[ ]")
                                                         for _, card, route in CARDS])

    def report(self, *, states=(), by_plan=False, free=2):
        args = SimpleNamespace(lane=None if by_plan else BRIEF, plan=32, free=free)
        with patch.object(dev, "_dev_context", return_value=self.ctx), \
                patch.object(dev, "_dev_plan_holders", return_value=(self.ctx, list(states))), \
                patch.object(dev, "_dev_task_ready_lines", return_value=[f"READY {c}" for _, c, _ in CARDS]), \
                patch.object(dev, "_dev_card_repositories", return_value=["demo/agent"]), \
                patch.object(dev, "_dev_board", return_value="board"), \
                patch.object(dev, "_dev_open_reservation", return_value=False):
            return dev._dev_task_holder_lines(self.workspace, args)

    def test_explicit_and_unambiguous_binding(self):
        self.assertTrue(lane_astra(LANE))
        self.assertFalse(lane_astra("**Option:** chatgpt\n- **Ember:** on"))
        for bad in (LANE.replace("- **Astra:** X, S", ""), LANE.replace("X, S", "X, T"),
                    LANE.replace("dispatcher", "chatgpt"), LANE.replace("on\n", "off\n"),
                    LANE + "- **Ember:** off\n", LANE + "- **Astra:** X, S\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError) as failure:
                lane_astra(bad)
            self.assertIn(str(failure.exception), lane_brief(bad, BRIEF)["errors"])

    def test_even_staffed_prepared_paused_and_pending_briefs_hold_claims_and_admissions(self):
        for brief in (LANE.replace("running", "prepared"), LANE.replace("running", "paused"),
                      LANE.replace("Owner,", "Pending")):
            self.path.write_text(brief)
            self.ctx.lane_text = brief
            with self.assertRaisesRegex(ValueError, "dispatcher held"):
                self.report()
            with self.assertRaisesRegex(ValueError, "dispatcher held"):
                self.report(by_plan=True)
            with patch.object(dev, "_dev_context", return_value=self.ctx), \
                    self.assertRaisesRegex(ValueError, "dispatcher held"):
                dev._dev_task_claim_guard(self.workspace, SimpleNamespace(card="C1", holder="demo-C1-e1"))

    def test_chatgpt_account_is_separate_and_no_generic_starts(self):
        for by_plan in (True, False):
            lines = self.report(by_plan=by_plan)
            self.assertEqual(lines[:-1], ["ADMIT EMBER [32] C1", "ADMIT ASTRA [32] C2", "ADMIT ASTRA [32] C3"])
            self.assertIn("astra open 0 of 2", lines[-1])
            self.assertEqual(self.report(by_plan=by_plan, free=0)[:-1], ["ADMIT EMBER [32] C1"])
        with patch.object(dev, "_dev_plan_holders", side_effect=AssertionError("read an Astra lane")):
            self.assertEqual(dev._dev_account_open(self.workspace, 18, None, {}), 0)

    def test_only_supported_routes_and_worker_cards(self):
        for card, route in (("T1", "T"), ("C1", ""), ("RS1", "S"), ("R", "S")):
            with self.assertRaisesRegex(ValueError, "unsupported dispatcher"):
                dev._dev_admissions([], 3, 3, 3, [(32, card, route)], ember=True, astra=True)
        with self.assertRaisesRegex(ValueError, "requires Ember"):
            dev._dev_admissions([], 3, 3, 3, CARDS, astra=True)
        self.assertEqual(dev._dev_admissions([], 2, 2, 2, CARDS, ember=True),
                         ["ADMIT EMBER [32] C1", "ADMIT START [32] C2", "ADMIT START [32] C3"])

    def test_replies_match_original_worker_and_take_priority(self):
        state = dict(card="C2", state="resume waiting", holder="demo-C2-a1", chat="astra:5",
                     base="f" * 40, ref="7", resume="7", deliver=None)
        lines = self.report(states=[state], free=1)
        self.assertIn("ADMIT RESUME [32] C2 to demo-C2-a1 reply: 7", lines)
        self.assertIn("ADMIT EMBER [32] C1", lines)
        self.assertNotIn("ADMIT ASTRA [32] C3", lines)
        for bad in (dict(chat=None), dict(chat="ember:5"), dict(holder="demo-C2-e1"), dict(chat="chatgpt:5"),
                    dict(chat="ember:5", deliver="7", state="active")):
            with self.assertRaisesRegex(ValueError, "start ACK"):
                self.report(states=[{**state, **bad}])
        ember = dict(state, card="C1", holder="demo-C1-e1", chat="ember:4")
        self.assertIn("ADMIT RESUME [32] C1 to demo-C1-e1 reply: 7", self.report(states=[ember], free=0))

    def test_holder_route_matches_before_claim(self):
        with patch.object(dev, "_dev_context", return_value=self.ctx):
            for card, holder in (("C1", "demo-C1-a1"), ("C2", "demo-C2-e1"), ("C3", "ordinary-chat")):
                args = SimpleNamespace(card=card, holder=holder)
                self.assertIn("matching Ember or Astra holder", dev._dev_task_claim_guard(self.workspace, args)[0])

    def test_only_the_dispatcher_can_take_the_plan_queue(self):
        args = SimpleNamespace(manager=None)
        self.assertIsNone(dev._dev_claim_manager(self.ctx, args))
        with self.assertRaisesRegex(ValueError, "no --manager"):
            dev._dev_claim_manager(self.ctx, SimpleNamespace(manager="another-manager"))
        self.ctx.lane_text = LANE.replace("Plans: 32", "Plans: 64")
        with self.assertRaisesRegex(ValueError, "assigned deployer"):
            dev._dev_claim_manager(self.ctx, args)
        self.ctx.lane_text = LANE.replace("running", "prepared")
        with self.assertRaisesRegex(ValueError, "dispatcher held"):
            dev._dev_claim_manager(self.ctx, args)

    def test_ember_follows_declared_repo_and_mailbox_only_after_go(self):
        import ember_runner
        import otto.config
        from contextlib import ExitStack
        ctx = self.ctx
        ctx.lane["path"] = BRIEF
        ctx.lane_text = LANE.replace("## Roles", "## Roles\n- **Orchestrator:** signing `demo-orchestrator`")
        ctx.branch_record = "astrid-agent: release/18/plan-32; astrid-dev: release/18/plan-32"
        ctx.path = "plans/32-demo"
        for row in ctx.rows:
            row.outcome, row.scope, row.proof = "audit", "astrid-dev inputs.md", "inspect astrid-agent"
        with ExitStack() as stack:
            stack.enter_context(patch.object(otto.config, "load_workspace", return_value=self.workspace))
            stack.enter_context(patch.object(dev, "_dev_context", return_value=ctx))
            stack.enter_context(patch("records.source_repository", return_value="demo/dev"))
            stack.enter_context(patch.object(dev, "_dev_board", return_value={"number": 123}))
            spec = ember_runner.load_card_spec(self.workspace.root, "32", "C1")
            self.assertEqual((spec.repo, spec.orchestrator, spec.dispatcher),
                             ("demo/astrid-dev", "demo-orchestrator", "demo-deployer"))
            self.assertEqual(spec.brief_path, BRIEF)
            for card in ("C2", "C3"):
                with self.assertRaisesRegex(ValueError, "N worker"):
                    ember_runner.load_card_spec(self.workspace.root, "32", card)
            with self.assertRaisesRegex(ValueError, "recorded repository"):
                ember_runner.load_card_spec(self.workspace.root, "32", "C1", repo_override="astrid-agent")
            ctx.lane_text = LANE
            with self.assertRaisesRegex(ValueError, "mailbox"):
                ember_runner.load_card_spec(self.workspace.root, "32", "C1")
            ctx.lane_text = LANE.replace("running", "prepared")
            with self.assertRaisesRegex(ValueError, "dispatcher held"):
                ember_runner.load_card_spec(self.workspace.root, "32", "C1")

    def test_pulse_keeps_astra_out_of_chatgpt_account_count(self):
        from datetime import datetime, timezone
        from task_flow import render_pulse, PULSE_KEYS
        lane = dict.fromkeys(PULSE_KEYS, 0)
        lane.update(name="demo", astra=True, open=2, cap=2, ready=0, free=0, states=[],
                    plans={}, proof_waits=[], proof_to_merge=[])
        lines = render_pulse([lane], datetime.now(timezone.utc), 1, cap=1)
        self.assertIn("open 0 of 1, astra open 2", lines[1])
        self.assertNotIn("over the account cap", "\n".join(lines))

    def test_review_request_cannot_run_ahead_of_approval(self):
        with patch.object(dev, "_dev_context", return_value=self.ctx), \
                patch.object(dev, "_dev_review_row", return_value=(SimpleNamespace(route="S"), 0, 1)):
            self.ctx.lane_text = LANE.replace("running", "prepared")
            with self.assertRaisesRegex(ValueError, "dispatcher held"):
                dev._dev_review_start_state(self.workspace, SimpleNamespace(card="R"))
            self.ctx.lane_text = LANE
            self.ctx.fields["Status"] = "paused"
            with self.assertRaisesRegex(ValueError, "active assigned plan"):
                dev._dev_review_start_state(self.workspace, SimpleNamespace(card="R"))
