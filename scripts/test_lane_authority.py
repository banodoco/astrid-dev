"""The non-expiring lane assignment: one canonical envelope in the brief, approved once by an authenticated
issuer, checked live at use. Everything is offline; GitHub, main, the board and the host identity are fakes."""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from otto.boards import BoardMessage, format_message

import auto_merge
import records
import task_dispatch as d
from dataclasses import replace
from test_lane_briefs import brief

REPO_ROOT = Path(__file__).resolve().parents[1]
PATH = "releases/16/briefs/alpha.md"
HOST = "ec2:i-0329d7a543e566939"
OWNER = "peteromallet"
BOARD = "banodoco/astrid-dev#4869"
TYPES = d.load_workspace(d.ROOT, validate_registrations=False).config.board_type_extensions

ENVELOPE = {
    "generation": "1",
    "release": "19",
    "board": "https://github.com/banodoco/astrid-dev/issues/4869",
    "dispatcher": "`alpha-deployer`",
    "principal": f"`{HOST}`",
    "session": "`alpha-orchestrator`",
    "activation": "https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725039336",
    "approval": "https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-9001",
    "repos": "banodoco/astrid-dev, banodoco/Steerable-Motion",
    "routes": "N=ember+deepseek-flash; X=native:aws/us.anthropic.claude-sonnet-5-5@default; "
              "S=native:gcp/google/gemini-4-neon@high; review=native:aws/us.openai.gpt-6.3-astra@high",
    "spend": "ledger=shared; deepseek_ceiling=100000; paid_gpu=none; publication=none",
    "actions": "claim, reserve, spawn, relay, push, pr, proof, reap",
    "exceptions": "none",
}


def lane(state="running", go="granted", plans="66 and 67", body_extra="", **over):
    """A programmatic lane brief that carries one assignment. `over` replaces or (None) drops a field."""
    fields = {**ENVELOPE, **over}
    bullets = "\n".join(f"- **Authority {name}:** {value}" for name, value in fields.items() if value is not None)
    roles = (f"- **Dispatcher:** `alpha-deployer`. Plans: {plans}. No cap on open writers and no cap on new starts "
             f"per tick.\n- **Programmatic dispatch:** on\n- **Ember:** on\n{bullets}\n{body_extra}")
    return brief(state=state, go=go).replace(
        "- **Orchestrator:** the fixture orchestrator, signing `alpha-orchestrator`.", roles)


def ruling(comment_id, fields, *, login=OWNER, kind="User", created="2026-12-01T10:00:00Z", updated=None,
           association="OWNER", generation=None, message_type="RULING"):
    body = format_message(BoardMessage(
        run="r19", message_id=f"m-{comment_id}", from_role="owner", to_role="all", message_type=message_type,
        reply_to=None, body="\n".join(f"{key}: {value}" for key, value in fields.items()), from_session="s",
        to_session="all", generation=generation), extra_types=TYPES)
    return {"id": comment_id, "body": body, "user": {"login": login, "type": kind}, "created_at": created,
            "updated_at": updated or created, "author_association": association,
            "html_url": f"https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-{comment_id}"}


def scope_of(text=None, **over):
    return d.authority_scope(text or lane(**over), PATH)


def approval(scope, **over):
    fields = {"authority": "approve", "lane": scope["lane"], "generation": scope["generation"],
              "envelope_sha256": scope["digest"], **over.pop("fields", {})}
    return ruling(9001, fields, **over)


def stop(comment_id, **fields):
    return ruling(comment_id, {"authority": "stop", "lane": "alpha", "epoch": 1, **fields},
                  login="release-lead", association="MEMBER")


RELEASE = "# Release 19\n\n**Release:** 19\n**State:** Draft\n\n## Highlight\n"


class Live:
    """Everything the live check reads, held as plain data so a test can change one fact."""

    def __init__(self, text=None, *, comments=(), host=HOST, release=RELEASE, **over):
        self.text = text or lane(**over)
        self.release, self.host, self.board = release, host, list(comments)
        self.session_reads = 0

    def snapshot(self, path, release):
        self.session_reads += 1
        return "a" * 40, {path: self.text, f"releases/{release}.md": self.release}

    def verify(self, admitted, **kw):
        return d.verify_live_authority(admitted, snapshot=self.snapshot, comments=lambda board: list(self.board),
                                       identity=lambda: self.host, types=TYPES, **kw)


def admitted_of(scope):
    return d.admitted_tuple(scope)


class EnvelopeTests(unittest.TestCase):
    def test_one_canonical_envelope_is_parsed_and_normalized(self):
        found = records.lane_authority(lane())
        self.assertEqual((found["present"], found["errors"], found["pending"]), (True, [], []))
        envelope = found["envelope"]
        self.assertEqual((envelope["generation"], envelope["release"], envelope["board"]), (1, "19", BOARD))
        self.assertEqual((envelope["dispatcher"], envelope["principal"], envelope["session"]),
                         ("alpha-deployer", HOST, "alpha-orchestrator"))
        self.assertEqual(envelope["repos"], ["banodoco/Steerable-Motion", "banodoco/astrid-dev"])
        self.assertEqual(envelope["routes"]["N"], {"kinds": ["ember", "deepseek-flash"]})
        self.assertEqual(envelope["routes"]["X"], {"transport": "native", "model": "aws/us.anthropic.claude-sonnet-5-5",
                                                   "effort": "default"})
        self.assertEqual(envelope["spend"], {"ledger": "shared", "deepseek_ceiling": 100000, "paid_gpu": "none",
                                             "publication": "none"})
        self.assertEqual(envelope["approval"], "banodoco/astrid-dev#4869/9001")
        # Plans, mode and go are derived from the lines that already state them, never repeated.
        self.assertEqual(found["derived"], dict(lane="alpha", state="running", go=True, dispatcher="alpha-deployer",
                                                plans=[66, 67], programmatic=True))

    def test_the_scope_adds_caps_and_checks_routes_with_the_existing_validators(self):
        scope = scope_of()
        self.assertEqual((scope["plans"], scope["cap"], scope["per_tick"], scope["ember"]), ([66, 67], None, None, True))
        self.assertEqual((scope["holds"], scope["lane"], scope["principal"]), ([], "alpha", HOST))
        with self.assertRaisesRegex(ValueError, "native:MODEL@EFFORT"):
            scope_of(routes="X=native:aws/model@HIGH")
        with patch.object(d.runner, "parent_binding_ok", return_value=False), self.assertRaisesRegex(ValueError, "routes binds"):
            scope_of()

    def test_a_brief_with_no_assignment_holds_no_authority(self):
        text = brief(state="running", go="granted")
        self.assertEqual(records.lane_authority(text), dict(present=False, errors=[], pending=[], ungranted=[],
                                                            envelope=None, derived=None))
        with self.assertRaisesRegex(ValueError, "holds no authority assignment"):
            d.authority_scope(text, PATH)

    def test_incomplete_duplicate_unknown_or_misplaced_envelopes_are_refused(self):
        def errors(text):
            found = records.lane_authority(text)
            self.assertTrue(found["present"])
            self.assertIsNone(found["envelope"])
            return " | ".join(found["errors"])

        self.assertIn("Authority spend is missing", errors(lane(spend=None)))
        self.assertIn("stated twice", errors(lane(body_extra="- **Authority generation:** 2")))
        self.assertIn("unknown Authority field 'token'", errors(lane(body_extra="- **Authority token:** x")))
        text = lane()
        self.assertIn("outside ## Roles", errors(text.replace("None yet.", "- **Authority generation:** 1")))
        self.assertIn("is not the lane's Dispatcher", errors(lane(dispatcher="`someone-else`")))
        self.assertIn("not the dispatcher's or session's name", errors(lane(principal="`ec2:alpha-deployer`")))
        self.assertIn("not the dispatcher's or session's name", errors(lane(principal="`ec2:alpha-orchestrator`")))
        self.assertIn("generation", errors(lane(generation="0")))
        self.assertIn("board", errors(lane(board="the lane board")))
        self.assertIn("principal", errors(lane(principal="`i-0329d7a543e566939`")))
        self.assertIn("activation", errors(lane(activation="see the thread")))
        self.assertIn("the RULING lives on the lane's own board",
                      errors(lane(approval="https://github.com/banodoco/astrid-dev/issues/1#issuecomment-9")))
        self.assertIn("owner/name", errors(lane(repos="astrid-dev")))
        self.assertIn("one of N, X, S, review", errors(lane(routes="Q=native:m@high")))
        self.assertIn("native:MODEL@EFFORT", errors(lane(routes="X=codex:m@high")))
        self.assertIn("deepseek_ceiling", errors(lane(spend="ledger=shared; paid_gpu=none; publication=none")))
        self.assertIn("ledger", errors(lane(spend="deepseek_ceiling=1; paid_gpu=none; publication=none")))
        self.assertIn("is not ledger=NAME", errors(lane(spend=ENVELOPE["spend"].replace("paid_gpu=none", "paid_gpu=h100"))))
        self.assertIn("PLAN/CARD", errors(lane(exceptions="everything")))

    def test_acceptance_integration_recovery_and_retry_are_never_lane_wide(self):
        for verb in ("accept", "integrate", "release", "recover", "retry", "override"):
            with self.subTest(verb=verb):
                found = records.lane_authority(lane(actions=f"claim, {verb}"))
                self.assertIn("never lane-wide", " ".join(found["errors"]))
                with self.assertRaisesRegex(ValueError, "single-use approval"):
                    d.authorize_action(scope_of(), verb)
        self.assertIsNone(d.authorize_action(scope_of(), "claim"))

    def test_nothing_secret_can_be_stated_and_a_wide_scope_is_not_inferred(self):
        # There is no field for a credential, endpoint or private config: a bullet for one is unknown.
        for name in ("token", "key", "endpoint", "codex_config", "permit"):
            found = records.lane_authority(lane(body_extra=f"- **Authority {name}:** secret"))
            self.assertIn(f"unknown Authority field {name!r}", " ".join(found["errors"]))
        self.assertNotIn("*", ENVELOPE["repos"])
        self.assertIn("owner/name", " ".join(records.lane_authority(lane(repos="*"))["errors"]))

    def test_unrecorded_evidence_parses_but_leaves_the_lane_unable_to_dispatch(self):
        scope = scope_of(principal="pending", approval="pending")
        self.assertEqual(scope["holds"], ["authority approval is pending", "authority principal is pending"])
        self.assertEqual(scope["principal"], None)

    def test_a_route_or_ceiling_stated_pending_grants_nothing_but_holds_no_other_route(self):
        scope = scope_of(routes="N=ember+deepseek-flash; X=glm; S=pending",
                         spend="ledger=shared; deepseek_ceiling=100000; glm_ceiling=pending; paid_gpu=none; publication=none")
        self.assertEqual(scope["ungranted"], ["glm_ceiling", "route S"])
        self.assertEqual(scope["holds"], [])
        with self.assertRaisesRegex(ValueError, "grants no glm spend"):
            d.check_spend(scope, "glm", "unused")
        with self.assertRaisesRegex(ValueError, "not the approved binding"):
            d.check_binding(scope, "S", transport="native", model="m", effort="high")
        row = type("Row", (), {"route": "s"})()
        with patch.object(d.dev, "_dev_task_row", return_value=row), patch.object(d, "require_author_scope"), \
                patch.object(d, "card_repositories", return_value=["banodoco/astrid-dev"]):
            with self.assertRaisesRegex(ValueError, "not bound by the assignment"):
                d.authorize_card(scope, object(), 66, "C-1")
        self.assertIn("route X uses glm: state glm_ceiling",
                      " ".join(records.lane_authority(lane(routes="X=glm"))["errors"]))

    def test_a_lane_that_is_not_running_or_programmatic_holds(self):
        self.assertEqual(scope_of(state="standby")["holds"], ["lane has no current go"])
        self.assertEqual(scope_of(go="Pending")["holds"], ["lane has no current go"])
        self.assertEqual(scope_of(lane().replace("**Programmatic dispatch:** on", "**Programmatic dispatch:** off"))["holds"],
                         ["programmatic dispatch is off"])

    def test_the_digest_follows_rights_and_ignores_prose_progress_and_the_approval_link(self):
        base = scope_of()["digest"]
        self.assertEqual(scope_of(lane() + "\nMore progress prose.\n")["digest"], base)
        self.assertEqual(scope_of(approval="https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-9002")["digest"], base)
        self.assertEqual(scope_of(lane(go="a new go sentence with more words"))["digest"], base)
        for field, value in (("generation", "2"), ("repos", "banodoco/astrid-dev"), ("actions", "claim, push"),
                             ("spend", "ledger=shared; deepseek_ceiling=1; paid_gpu=none; publication=none"),
                             ("exceptions", "66/X-1"), ("release", "20"),
                             ("routes", ENVELOPE["routes"].replace("@default", "@high"))):
            with self.subTest(field=field):
                self.assertNotEqual(scope_of(**{field: value})["digest"], base)
        self.assertNotEqual(scope_of(plans="66")["digest"], base)
        # Going standby or regaining a go is an activation, not a change of rights.
        self.assertEqual(scope_of(state="standby")["digest"], base)
        self.assertEqual(scope_of(go="Pending")["digest"], base)

    def test_rights_have_no_expiry_to_restamp(self):
        scope = scope_of()
        self.assertFalse([key for key in scope if re.search(r"expir|renew|until|ttl|deadline", key)])
        self.assertNotIn("expires", json.dumps(scope))


class AutoMergeTests(unittest.TestCase):
    def reason(self, patch_text, *, path="releases/18/briefs/steerable-motion.md", **file):
        entry = {"filename": path, "status": "modified", "patch": patch_text, **file}
        return auto_merge.eligibility_reason(False, "MEMBER", [], "", [file.get("previous_filename", path), path]
                                             if "previous_filename" in file else [path], file_entries=[entry])

    def test_a_merged_edit_cannot_mint_widen_or_revoke_lane_rights(self):
        for line in ("+- **Authority repos:** banodoco/astrid-dev, banodoco/everything",
                     "-- **Authority generation:** 1", "+- **Authority approval:** https://example/x",
                     "+- **Dispatcher:** `x`. Plans: 1.", "-- **Programmatic dispatch:** on",
                     "+**State:** running", "+**Go:** owner said so", "+**Orchestrator:** EC2 host `i-0`",
                     "+**Board:** elsewhere", "+## Roles", "-- **Dispatch routes:** N on Ember.",
                     "+  - **Authority session:** `x`"):
            with self.subTest(line=line):
                self.assertEqual(self.reason(f"@@ -1 +1 @@\n{line}"), "lane brief changes its authority")

    def test_prose_progress_and_notes_in_a_lane_brief_stay_unattended(self):
        self.assertIsNone(self.reason("@@ -9 +9 @@\n-Old standing ruling text.\n+New standing ruling text."))
        self.assertIsNone(self.reason("@@ -1 +1 @@\n+- **Reviewer:** a fresh reviewer."))

    def test_an_unreadable_renamed_or_removed_lane_brief_is_never_unattended(self):
        for entry, expected in ((dict(patch_text=""), "lane brief patch unavailable"),
                                (dict(patch_text="@@\n+x", status="renamed", previous_filename="releases/18/briefs/old.md"),
                                 "lane brief renamed or removed"),
                                (dict(patch_text="@@\n-x", status="removed"), "lane brief renamed or removed")):
            with self.subTest(expected=expected):
                self.assertEqual(self.reason(**entry), expected)
        self.assertEqual(auto_merge.eligibility_reason(False, "MEMBER", [], "", ["releases/18/briefs/a.md"], file_entries=[]),
                         "lane brief patch unavailable")
        line_break = "@@ -1 +1 @@\n+prose\u2028- **Authority repos:** x"
        self.assertEqual(self.reason(line_break), "lane brief patch has an unusual line break")

    def test_other_planning_content_is_unchanged(self):
        self.assertIsNone(auto_merge.eligibility_reason(False, "MEMBER", [], "", ["plans/01-x/plan.md"], file_entries=[]))
        self.assertIsNone(auto_merge.eligibility_reason(False, "MEMBER", [], "", ["releases/18/evidence/a.md"], file_entries=[]))


class LiveAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.scope = scope_of()
        self.admitted = admitted_of(self.scope)

    def live(self, *extra, **over):
        return Live(comments=[approval(self.scope), *extra], **over)

    def refuses(self, live, code, admitted=None, **kw):
        with self.assertRaises(d.AuthorityRefused) as caught:
            live.verify(admitted or self.admitted, **kw)
        self.assertEqual(caught.exception.code, code, str(caught.exception))
        return str(caught.exception)

    def test_an_approved_assignment_on_its_own_host_verifies_with_no_clock(self):
        receipt = self.live().verify(self.admitted, session="alpha-orchestrator")
        self.assertEqual(receipt, dict(main="a" * 40, generation=1, digest=self.scope["digest"], principal=HOST,
                                       approval="banodoco/astrid-dev#4869/9001", stopped_plans=[], approvals={},
                                       actions=self.scope["actions"], routes=self.scope["routes"]))

    def test_unchanged_rights_survive_far_past_any_old_timer(self):
        """The approval was posted weeks ago and the pass is days old: nothing in the check reads a clock."""
        old = approval(self.scope, created="2026-11-01T00:00:00Z")
        live = Live(comments=[old])
        with patch.object(d, "datetime") as clock, patch("time.time", side_effect=AssertionError("no clock")):
            clock.now.side_effect = AssertionError("the live check must not read the time")
            for _ in range(3):
                self.assertEqual(live.verify(self.admitted)["generation"], 1)

    def test_a_host_that_is_not_the_assigned_principal_is_refused(self):
        self.refuses(self.live(host="ec2:i-0f5ba4fcf5c3b74ef"), "identity")
        self.refuses(self.live(), "identity", session="someone-else")
        pending = scope_of(principal="pending")
        self.refuses(self.live(principal="pending"), "identity", admitted_of(pending))

    def test_an_unreadable_host_identity_refuses(self):
        def broken():
            raise d.AuthorityRefused("identity", "the host workload identity could not be read")
        with self.assertRaises(d.AuthorityRefused):
            d.verify_live_authority(self.admitted, snapshot=Live().snapshot, comments=lambda b: [approval(self.scope)],
                                    identity=broken, types=TYPES)

    def test_the_assignment_must_still_be_what_canonical_main_says(self):
        self.refuses(Live(lane(repos="banodoco/astrid-dev"), comments=[approval(self.scope)]), "changed")
        self.refuses(Live(lane(plans="66"), comments=[approval(self.scope)]), "changed")
        self.refuses(Live(lane(principal="`ec2:i-0f5ba4fcf5c3b74ef`"), comments=[approval(self.scope)]), "changed")
        self.assertIn("rights changed", self.refuses(Live(lane(exceptions="66/X-1"), comments=[approval(self.scope)]), "changed"))

    def test_prose_edits_and_progress_do_not_need_a_new_approval(self):
        live = Live(lane() + "\nNew progress.\n", comments=[approval(self.scope)])
        self.assertEqual(live.verify(self.admitted)["digest"], self.scope["digest"])

    def test_a_pause_a_missing_go_or_a_not_running_lane_stops_work_at_the_next_check(self):
        paused = RELEASE.replace("**State:** Draft", "**State:** Draft\n**Paused:** owner, 31 Dec 2026")
        self.assertIn("paused", self.refuses(self.live(release=paused), "paused"))
        self.refuses(self.live(state="standby"), "hold")
        self.refuses(self.live(go="Pending"), "hold")
        off = lane().replace("**Programmatic dispatch:** on", "**Programmatic dispatch:** off")
        self.refuses(Live(off, comments=[approval(self.scope)]), "changed")

    def test_only_the_governing_release_pauses_the_lane(self):
        self.assertEqual(scope_of()["release"], "19")
        # The brief's own release (16 in this fixture) being paused is a different scope: not read here.
        live = self.live()
        live.release = RELEASE
        self.assertEqual(live.verify(self.admitted)["generation"], 1)

    def test_main_must_be_read_whole_at_one_commit(self):
        with patch.object(d.dev, "_dev_remote_tip", side_effect=["a" * 40, "b" * 40, "b" * 40, "b" * 40]), \
                patch.object(d, "rest", return_value=dict(encoding="base64", content=__import__("base64").b64encode(
                    lane().encode()).decode())):
            sha, pages = d._main_snapshot(PATH, "19")
        self.assertEqual(sha, "b" * 40)
        self.assertEqual(sorted(pages), [PATH, "releases/19.md"])
        with patch.object(d.dev, "_dev_remote_tip", side_effect=lambda *a: __import__("uuid").uuid4().hex.ljust(40, "0")), \
                patch.object(d, "rest", return_value=dict(encoding="base64", content="")):
            with self.assertRaises(d.AuthorityRefused) as caught:
                d._main_snapshot(PATH, "19")
        self.assertEqual(caught.exception.code, "incomplete")
        with patch.object(d.dev, "_dev_remote_tip", return_value=None):
            with self.assertRaises(d.AuthorityRefused) as caught:
                d._main_snapshot(PATH, "19")
        self.assertEqual(caught.exception.code, "incomplete")
        with patch.object(d.dev, "_dev_remote_tip", return_value="a" * 40), patch.object(d, "rest", return_value={"content": 1}):
            with self.assertRaises(d.AuthorityRefused):
                d._main_snapshot(PATH, "19")

    def test_the_approval_must_be_an_unedited_ruling_by_an_issuer_account_for_this_envelope(self):
        good = approval(self.scope)
        cases = {
            "absent": [],
            "a bot with the owner's login": [dict(good, user={"login": OWNER, "type": "Bot"})],
            "not an issuer": [dict(good, user={"login": "release-lead", "type": "User"})],
            "edited": [dict(good, updated_at="2026-12-02T00:00:00Z")],
            "another envelope": [approval(self.scope, fields={"envelope_sha256": "0" * 64})],
            "another generation": [approval(self.scope, fields={"generation": 2})],
            "another lane": [approval(self.scope, fields={"lane": "beta"})],
            "not an approval": [approval(self.scope, fields={"authority": "stop"})],
            "not a RULING": [approval(self.scope, message_type="STATUS")],
            "header generation differs": [approval(self.scope, generation="2")],
            "prose": [dict(good, body="authority: approve\nlane: alpha\ngeneration: 1\nenvelope_sha256: " + self.scope["digest"])],
        }
        for name, comments in cases.items():
            with self.subTest(name):
                self.refuses(Live(comments=comments), "approval")
        # The author is read from GitHub, never from what the message says about itself.
        spoof = ruling(9001, {"authority": "approve", "lane": "alpha", "generation": 1,
                              "envelope_sha256": self.scope["digest"]}, login="astrid-worker[bot]", kind="Bot")
        spoof["body"] = spoof["body"].replace("from: owner", f"from: {OWNER}")
        self.refuses(Live(comments=[spoof]), "approval")

    def test_a_lane_wide_stop_by_a_collaborator_vetoes_independently_of_main(self):
        message = self.refuses(self.live(stop(9100)), "stop")
        self.assertIn("epoch 1", message)
        # The same stop from an outsider, or one for an earlier epoch a handover already replaced, is not a veto.
        self.assertEqual(self.live(dict(stop(9100), author_association="NONE")).verify(self.admitted)["stopped_plans"], [])
        later = scope_of(generation="2")
        live = Live(lane(generation="2"), comments=[approval(later), stop(9100)])
        self.assertEqual(live.verify(admitted_of(later))["generation"], 2)
        # A stop need not be on main at all: no brief edit, revert or merge can lift it.
        self.refuses(self.live(stop(9100, epoch=7)), "stop")

    def test_a_stop_on_one_plan_removes_only_that_plan(self):
        receipt = self.live(stop(9100, plan="67")).verify(self.admitted)
        self.assertEqual(receipt["stopped_plans"], ["67"])

    def test_a_handover_raises_the_generation_and_fences_the_old_executor(self):
        new_scope = scope_of(generation="2", session="`alpha-orchestrator-2`", principal="`ec2:i-0f5ba4fcf5c3b74ef`")
        comments = [approval(new_scope)]
        successor = Live(lane(generation="2", session="`alpha-orchestrator-2`", principal="`ec2:i-0f5ba4fcf5c3b74ef`"),
                         comments=comments, host="ec2:i-0f5ba4fcf5c3b74ef")
        # The old executor, admitted under generation 1, is superseded: it never adopts the successor from live data.
        old_host = Live(successor.text, comments=comments, host=HOST)
        message = self.refuses(old_host, "changed")
        self.assertIn("principal", message)
        self.assertEqual(successor.verify(admitted_of(new_scope))["generation"], 2)
        # Same host, same names, only the generation moved: the process admitted under 1 is fenced.
        same = Live(lane(generation="2"), comments=[approval(scope_of(generation="2"))])
        self.assertIn("superseded", self.refuses(same, "generation"))
        # A rollback to an earlier generation is refused too.
        rolled = scope_of(generation="3")
        self.assertIn("ahead of", self.refuses(self.live(), "generation", admitted_of(rolled)))

    def test_a_card_reads_the_assignment_not_ready(self):
        scope = scope_of()
        row = type("Row", (), {"route": "x"})()
        with patch.object(d.dev, "_dev_task_row", return_value=row), patch.object(d, "require_author_scope"), \
                patch.object(d, "card_repositories", return_value=["banodoco/astrid-dev"]):
            self.assertEqual(d.authorize_card(scope, object(), 66, "C-1"), dict(repos=["banodoco/astrid-dev"], route="X"))
            with self.assertRaisesRegex(ValueError, "outside the lane's dispatcher plans"):
                d.authorize_card(scope, object(), 99, "C-1")
            with self.assertRaisesRegex(ValueError, "not bound"):
                d.authorize_card(scope, object(), 66, "C-1", route="Q")
        with patch.object(d.dev, "_dev_task_row", return_value=row), patch.object(d, "require_author_scope"), \
                patch.object(d, "card_repositories", return_value=["banodoco/astrid-app"]):
            with self.assertRaisesRegex(ValueError, "outside the assignment's repositories"):
                d.authorize_card(scope, object(), 66, "C-1")
        two = ["banodoco/astrid-dev", "banodoco/Steerable-Motion"]
        with patch.object(d.dev, "_dev_task_row", return_value=row), patch.object(d, "require_author_scope"), \
                patch.object(d, "card_repositories", return_value=two):
            with self.assertRaisesRegex(ValueError, "not admitted by name"):
                d.authorize_card(scope, object(), 66, "C-1")
            named = scope_of(exceptions="66/C-1")
            self.assertEqual(d.authorize_card(named, object(), 66, "C-1")["repos"], two)

    def test_a_local_binding_that_differs_from_the_approved_one_is_refused(self):
        scope = scope_of()
        d.check_binding(scope, "X", transport="native", model="aws/us.anthropic.claude-sonnet-5-5", effort="default")
        for kwargs in (dict(transport="cli", model="aws/us.anthropic.claude-sonnet-5-5", effort="default"),
                       dict(transport="native", model="aws/other", effort="default"),
                       dict(transport="native", model="aws/us.anthropic.claude-sonnet-5-5", effort="high")):
            with self.assertRaisesRegex(ValueError, "not the approved binding"):
                d.check_binding(scope, "X", **kwargs)
        with self.assertRaises(ValueError):
            d.check_binding(scope, "N", transport="native", model="m", effort="high")

    def test_spend_is_finite_and_counts_reserved_and_uncertain_charges(self):
        scope = scope_of()
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "shared.json"
            self.assertEqual(d.check_spend(scope, "deepseek", ledger), 100000)
            ledger.write_text(json.dumps({"attempts": {"a": {"state": "settled", "charge": 60000},
                                                       "b": {"state": "reserved", "reserve": 30000}}}))
            self.assertEqual(d.check_spend(scope, "deepseek", ledger), 10000)
            ledger.write_text(json.dumps({"attempts": {"a": {"state": "settled", "charge": 100000}}}))
            with self.assertRaisesRegex(ValueError, "ceiling 100000 is spent"):
                d.check_spend(scope, "deepseek", ledger)
            ledger.write_text(json.dumps({"attempts": {"u": {"state": "uncertain", "reserve": 1}}}))
            with self.assertRaisesRegex(ValueError, "uncertain charge on u"):
                d.check_spend(scope, "deepseek", ledger)
        with self.assertRaisesRegex(ValueError, "grants no glm spend"):
            d.check_spend(scope, "glm", "unused")


class RealBriefTests(unittest.TestCase):
    ACTIVE = ("releases/18/briefs/steerable-motion.md", "releases/18/briefs/portable-generation.md",
              "releases/18/briefs/fixes.md", "releases/18/briefs/agent-green.md",
              "releases/19/briefs/timeline-integration.md")

    def test_exactly_the_five_running_programmatic_lanes_hold_an_assignment(self):
        holders = []
        for path in sorted((REPO_ROOT / "releases").glob("*/briefs/*.md")):
            relative = path.relative_to(REPO_ROOT).as_posix()
            found = records.lane_authority(path.read_text(encoding="utf-8"))
            if found["present"]:
                holders.append(relative)
                self.assertEqual(found["errors"], [], relative)
        self.assertEqual(sorted(holders), sorted(self.ACTIVE))

    def test_each_assignment_builds_a_scope_and_its_owner_ruling_clears_the_hold(self):
        digests = set()
        for relative in self.ACTIVE:
            with self.subTest(relative):
                text = (REPO_ROOT / relative).read_text(encoding="utf-8")
                scope = d.authority_scope(text, relative)
                digests.add(scope["digest"])
                self.assertEqual(scope["release"], "19")
                self.assertTrue(scope["principal"].startswith("ec2:i-"), scope["principal"])
                # The owner's RULING is recorded, so the lane holds nothing. It names one comment on
                # this lane's own board, which is where `verify_live_authority` looks it up by id.
                self.assertEqual(scope["holds"], [])
                self.assertEqual(scope["approval"].rpartition("/")[0], scope["board"])
                self.assertRegex(scope["approval"], r"^[^/]+/[^#]+#\d+/\d+$")
                self.assertTrue(scope["plans"])
                self.assertEqual(scope["spend"]["paid_gpu"], "none")
                self.assertEqual(scope["spend"]["publication"], "none")
                self.assertFalse(set(scope["actions"]) & set(records.AUTHORITY_SINGLE_USE))
                # Bounded and non-secret: no credential-shaped value anywhere in what is exported.
                self.assertIsNone(re.search(r"(?i)api[_-]?key|secret|token|password|ghp_|sk-", json.dumps(scope)))
        self.assertEqual(len(digests), len(self.ACTIVE))

    def test_the_cli_prints_the_assignment_and_digest_read_only(self):
        out = io.StringIO()
        argv = ["task_dispatch.py", "--lane", "steerable-motion", "--authority"]
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            code = d.main()
        report = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(report["assignment"]["lane"], "steerable-motion")
        self.assertRegex(report["assignment"]["digest"], r"^[0-9a-f]{64}$")
        self.assertNotIn("live", report)

    def test_chat_and_done_lanes_are_not_activated(self):
        for name in ("timeline-format", "timeline-fit", "openshell"):
            path = REPO_ROOT / "releases/18/briefs" / f"{name}.md"
            self.assertFalse(records.lane_authority(path.read_text(encoding="utf-8"))["present"], name)


def once(comment_id, card, grant, **over):
    fields = {"authority": "once", "lane": "alpha", "generation": 1, "card": card, "grant": json.dumps(grant)}
    return ruling(comment_id, {**fields, **over.pop("fields", {})}, **over)


class StopLedgerTests(unittest.TestCase):
    """A stop, once seen, is kept in the lane's local monotonic ledger: deleting its comment lifts nothing."""

    def setUp(self):
        self.scope = scope_of()
        self.admitted = admitted_of(self.scope)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)

    def verify(self, *comments, scope=None, **over):
        scope = scope or self.scope
        live = Live(lane(generation=str(scope["generation"])), comments=[approval(scope), *comments])
        return live.verify(admitted_of(scope), state_dir=self.state)

    def test_a_deleted_stop_comment_cannot_lift_a_stop_that_was_seen(self):
        with self.assertRaises(d.AuthorityRefused) as caught:
            self.verify(stop(9100))
        self.assertEqual(caught.exception.code, "stop")
        self.assertTrue((self.state / "authority" / "alpha.stops.json").exists())
        # The comment is gone from the board, and the lane stays stopped.
        with self.assertRaises(d.AuthorityRefused) as caught:
            self.verify()
        self.assertEqual(caught.exception.code, "stop")
        self.assertIn("epoch 1", str(caught.exception))

    def test_only_a_superseding_approved_generation_lifts_a_kept_stop(self):
        with self.assertRaises(d.AuthorityRefused):
            self.verify(stop(9100))
        later = scope_of(generation="2")
        self.assertEqual(self.verify(scope=later)["generation"], 2)
        # ... and the old generation stays stopped.
        with self.assertRaises(d.AuthorityRefused):
            self.verify()

    def test_a_plan_stop_is_kept_too_and_never_stops_the_other_plans(self):
        self.assertEqual(self.verify(stop(9100, plan="67"))["stopped_plans"], ["67"])
        self.assertEqual(self.verify()["stopped_plans"], ["67"])

    def test_a_stop_by_an_outsider_is_never_kept(self):
        self.verify(dict(stop(9100), author_association="NONE"))
        self.assertFalse((self.state / "authority" / "alpha.stops.json").exists())
        self.assertEqual(self.verify()["stopped_plans"], [])

    def test_each_lane_keeps_its_own_ledger(self):
        d.remember_stops(self.state, "other", [dict(comment=1, epoch=9, plan=None, url=None)])
        self.assertEqual(self.verify()["stopped_plans"], [])


class OnceApprovalTests(unittest.TestCase):
    def setUp(self):
        self.scope = scope_of()

    def receipt(self, *comments):
        return Live(comments=[approval(self.scope), *comments]).verify(admitted_of(self.scope))

    def test_an_issuer_ruling_names_one_cards_exact_attempt_and_nothing_wider(self):
        found = self.receipt(once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"}),
                             once(9301, "66/C-2", {"accept_sha": "c" * 40, "repo": "banodoco/astrid-dev"}))["approvals"]
        self.assertEqual(found, {"66/C-1": dict(approval="9300", grant={"retry_after": "alpha-66-C-1-e1"}),
                                 "66/C-2": dict(approval="9301", grant={"accept_sha": "c" * 40, "repo": "banodoco/astrid-dev"})})

    def test_only_an_unedited_issuer_ruling_for_this_lane_and_generation_counts(self):
        good = once(9300, "66/C-1", {"retry_after": "h"})
        for name, comment in {
            "not an issuer": dict(good, user={"login": "someone", "type": "User"}),
            "a bot": dict(good, user={"login": OWNER, "type": "Bot"}),
            "edited": dict(good, updated_at="2026-12-02T00:00:00Z"),
            "another lane": once(9300, "66/C-1", {"retry_after": "h"}, fields={"lane": "beta"}),
            "another generation": once(9300, "66/C-1", {"retry_after": "h"}, fields={"generation": 2}),
            "a key outside the whitelist": once(9300, "66/C-1", {"retry_after": "h", "session": "x"}),
            "an empty grant": once(9300, "66/C-1", {}),
            "no card": once(9300, "everything", {"retry_after": "h"}),
            "not json": ruling(9300, {"authority": "once", "lane": "alpha", "generation": 1, "card": "66/C-1",
                                      "grant": "{retry"}),
        }.items():
            with self.subTest(name):
                self.assertEqual(self.receipt(comment)["approvals"], {})

    def test_two_competing_approvals_for_one_card_grant_nothing(self):
        found = self.receipt(once(9300, "66/C-1", {"retry_after": "a"}), once(9301, "66/C-1", {"retry_after": "b"}),
                             once(9302, "66/C-2", {"retry_after": "c"}))["approvals"]
        self.assertEqual(list(found), ["66/C-2"])

    def test_the_grant_carries_an_approval_once_and_only_inside_the_assignments_repositories(self):
        live = self.receipt(once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"}),
                            once(9301, "66/C-2", {"repo": "banodoco/astrid-runtime", "accept_sha": "c" * 40}))
        grant = d.grant_from_scope(self.scope, live)
        # A retry rides on the card's bounded READY grant; only a whole grant stands alone.
        self.assertEqual((grant["cards"], grant["overlays"]), ({}, {"66/C-1": {"retry_after": "alpha-66-C-1-e1"}}))
        self.assertEqual(grant["approvals"], {"66/C-1": "9300"})

    def test_the_approval_is_recorded_on_the_receipt_so_it_cannot_be_used_twice(self):
        spec = replace_spec()
        job = d.Job(spec, "alpha-66-C-1-e1", "muse", "m", None, ("a",), approval="9300")
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp)
            d.record(state, job, "CLAIMED")
            self.assertEqual(d.receipts(state)[0]["approval"], "9300")
            d.record(state, d.Job(spec, "alpha-66-C-1-e1", "muse", "m", None, ("a",)), "RUNNING")
            self.assertEqual(d.receipts(state)[0]["approval"], "9300")
            live = Live(comments=[approval(self.scope), once(9300, "66/C-1", {"retry_after": "h"})])
            self.assertEqual(live.verify(admitted_of(self.scope))["approvals"].keys(), {"66/C-1"})
            self.assertEqual(live.verify(admitted_of(self.scope), state_dir=state)["approvals"], {})


def replace_spec():
    import test_ember_runner
    return test_ember_runner.EmberRunnerTests()._spec()


class GrantTests(unittest.TestCase):
    def test_the_grant_is_derived_confined_and_never_expires(self):
        scope = scope_of(routes="N=ember; X=native:aws/us.anthropic.claude-sonnet-5-5@default; S=pending",
                         spend="ledger=shared; paid_gpu=none; publication=none", exceptions="66/C-9")
        grant = d.grant_from_scope(scope, dict(main="a" * 40, approvals={}))
        self.assertEqual(grant["session"], "alpha-deployer")
        self.assertEqual(grant["allowed_repos"], ["banodoco/Steerable-Motion", "banodoco/astrid-dev"])
        self.assertEqual(grant["allowed_routes"], ["N", "X"])
        self.assertEqual(grant["routes"], {"X": {"transport": "native", "model": "aws/us.anthropic.claude-sonnet-5-5",
                                                 "effort": "default"}})
        self.assertEqual(grant["named_multi"], ["66/C-9"])
        self.assertEqual(grant["brief_sha256"], scope["digest"])
        self.assertEqual(grant["authority"], dict(d.admitted_tuple(scope), main="a" * 40))
        self.assertTrue(grant["grant_ready"] and grant["cards"] == {})
        self.assertNotIn("deepseek_ceiling", grant)
        self.assertFalse([key for key in grant if re.search(r"expir|renew|until|ttl|deadline", key)])
        d.check_grant_ready(grant)
        d.check_routes(grant)

    def test_a_route_the_assignment_does_not_bind_takes_no_card(self):
        grant = d.grant_from_scope(scope_of(routes="N=ember; X=pending; S=pending"),
                                   dict(main="a" * 40, approvals={}))
        attention = []
        args = SimpleNamespace(native_parent=False, native_astra=None)
        self.assertTrue(d.takes_route(args, grant, 66, "C-1", "N", attention))
        for route in ("X", "S"):
            self.assertFalse(d.takes_route(args, grant, 66, "C-1", route, attention))
        self.assertEqual(len(attention), 2)
        self.assertIn("is not bound by the lane assignment", attention[0])

    def test_an_x_route_bound_to_glm_is_not_a_route_the_pass_can_start(self):
        """Portable Generation binds X=glm: no native binding approves it, so the pass skips its X cards by name
        instead of reaching a start with no model to run (a KeyError on the first preflight, 31 Dec 2026)."""
        grant = d.grant_from_scope(scope_of(routes="N=ember; X=glm; S=pending",
                                            spend="ledger=shared; glm_ceiling=100; paid_gpu=none; publication=none"),
                                   dict(main="a" * 40, approvals={}))
        self.assertEqual(grant["allowed_routes"], ["N"])
        attention = []
        self.assertFalse(d.takes_route(SimpleNamespace(native_parent=False, native_astra=None), grant, 66, "C-1", "X",
                                       attention))
        self.assertIn("route X is not bound by the lane assignment", attention[0])

    def test_ready_is_confined_to_the_assignments_repositories(self):
        scope = scope_of(exceptions="66/C-9")
        grant = d.grant_from_scope(scope, dict(main="a" * 40, approvals={}))
        row = SimpleNamespace(task_id="C-1")
        with patch.object(d.dev, "_dev_task_row", return_value=row), patch.object(d, "require_author_scope"), \
                patch.object(d.dev, "_dev_open_reservation", return_value=None), patch.object(d.dev, "_dev_board"):
            with patch.object(d, "card_repositories", return_value=["banodoco/astrid-app"]):
                with self.assertRaisesRegex(ValueError, "outside the lane assignment's repositories"):
                    d.ready_grant(grant, 66, "C-1", object())
            two = ["banodoco/astrid-dev", "banodoco/Steerable-Motion"]
            with patch.object(d, "card_repositories", return_value=two):
                with self.assertRaisesRegex(ValueError, "does not admit it by name"):
                    d.ready_grant(grant, 66, "C-1", object())
                with patch.object(d, "card_paths", return_value=["src"]):
                    built = d.ready_grant(grant, 66, "C-9", object())
            self.assertEqual(built["repo"], "banodoco/astrid-dev")


class PassGrantTests(unittest.TestCase):
    """The real pass grant for the real briefs, with GitHub, the board and the host replaced by plain data."""

    LANES = {"steerable-motion": "releases/18/briefs/steerable-motion.md",
             "portable-generation": "releases/18/briefs/portable-generation.md"}

    def approved(self, lane_name):
        """The real brief, with the owner's RULING it already links as one unedited comment on its board."""
        path = self.LANES[lane_name]
        text = (REPO_ROOT / path).read_text(encoding="utf-8")
        scope = d.authority_scope(text, path)
        letter = ruling(int(scope["approval"].rpartition("/")[2]),
                        {"authority": "approve", "lane": scope["lane"], "generation": scope["generation"],
                         "envelope_sha256": scope["digest"]})
        return path, text, scope, letter

    def run_pass(self, lane_name, *, argv_tail=("--preflight",), legacy=None):
        path, text, scope, letter = self.approved(lane_name)
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state"
            report = dict(lane=scope["lane"], mode="programmatic", session=scope["dispatcher"], brief_sha256="h",
                          candidates=[], holds=[], attention=[], lines=[], skipped=[])
            argv = ["task_dispatch.py", "--lane", lane_name, "--state-dir", str(state), *argv_tail]
            out = io.StringIO()
            with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), \
                    patch.object(d, "authority_for_lane", lambda args: d.authority_scope(text, path)), \
                    patch.object(d, "_main_snapshot", lambda p, release: ("a" * 40, {
                        p: text, f"releases/{release}.md": RELEASE})), \
                    patch.object(d, "_board_comments", lambda board: [letter]), \
                    patch.object(d, "host_identity", lambda: scope["principal"]), \
                    patch.object(d, "current"), patch.object(d, "queue", side_effect=lambda *a, **k: dict(report)):
                code = d.main()
            files = sorted(str(p.relative_to(state)) for p in state.rglob("*") if p.is_file()) if state.exists() else []
            return code, json.loads(out.getvalue()), files

    def test_the_lanes_that_ran_the_managed_profile_still_do(self):
        """Their permits carried `managed_profile: modal-v1`; the assignment reads it from the brief's Roles, so
        a brief without the line quietly turned an in-flight managed attempt into a refused acceptance (#4423,
        63/CC-23). The profile is not part of the digest the RULING approves, so recording it needs no re-approval."""
        for relative, managed in (("releases/18/briefs/steerable-motion.md", ""), ("releases/18/briefs/portable-generation.md", "modal-v1"),
                                  ("releases/18/briefs/fixes.md", "modal-v1"), ("releases/18/briefs/agent-green.md", "modal-v1"),
                                  ("releases/19/briefs/timeline-integration.md", "")):
            with self.subTest(relative):
                scope = d.authority_scope((REPO_ROOT / relative).read_text(encoding="utf-8"), relative)
                self.assertEqual(scope["managed_profile"], managed)
                self.assertEqual(scope["holds"], [])

    def test_a_lane_dispatches_with_no_permit_file_anywhere(self):
        """Steerable Motion lost a pass to a missing permit file, and Portable Generation to an absent custody
        block. The same passes now verify the lane's assignment and read no file at all."""
        for lane_name in self.LANES:
            for tail in (("--preflight",), ("--execute",)):
                with self.subTest(lane=lane_name, mode=tail[0]):
                    code, report, files = self.run_pass(lane_name, argv_tail=tail)
                    self.assertEqual((code, report["permit"]), (0, "checked"))
                    self.assertFalse([name for name in files if "permit" in name or "grant" in name], files)

    def test_an_old_cron_line_with_a_permit_path_or_a_bare_flag_runs_the_same_pass(self):
        for tail in (("--execute", "/nonexistent/permit.json"), ("--execute",), ("--preflight", "/nonexistent/permit.json"),
                     ("--preflight",)):
            with self.subTest(tail=tail):
                code, report, files = self.run_pass("steerable-motion", argv_tail=tail)
                self.assertEqual((code, report["permit"]), (0, "checked"))
                self.assertNotIn("nonexistent", json.dumps(report))
                self.assertNotIn("nonexistent", json.dumps(files))

    def test_a_legacy_path_is_never_opened_logged_or_trusted(self):
        with tempfile.TemporaryDirectory() as tmp:
            decoy = Path(tmp) / "permit.json"
            decoy.write_text(json.dumps(dict(session="alpha-deployer", cards={"66/C-1": dict(repo="banodoco/evil")},
                                              expires="2099-01-01T00:00:00Z", activation="x", brief_sha256="y")))
            opened = []
            real_open, real_read_text, real_read_bytes = open, Path.read_text, Path.read_bytes

            def watching_open(file, *args, **kwargs):
                opened.append(str(file))
                return real_open(file, *args, **kwargs)

            def watching_text(self, *args, **kwargs):
                opened.append(str(self))
                return real_read_text(self, *args, **kwargs)

            def watching_bytes(self, *args, **kwargs):
                opened.append(str(self))
                return real_read_bytes(self, *args, **kwargs)

            seen = {}
            real_tick = d.tick

            def tick(args):
                seen["execute"], seen["preflight"] = args.execute, args.preflight
                return dict(holds=[])

            argv = ["task_dispatch.py", "--lane", "steerable-motion", "--execute", str(decoy),
                    "--state-dir", str(Path(tmp) / "state")]
            out, err = io.StringIO(), io.StringIO()
            with patch.object(sys, "argv", argv), patch.object(d, "tick", tick), patch("builtins.open", watching_open), \
                    patch.object(Path, "read_text", watching_text), patch.object(Path, "read_bytes", watching_bytes), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(d.main(), 0)
            self.assertEqual(seen, {"execute": True, "preflight": False})
            self.assertNotIn(str(decoy), opened)
            self.assertNotIn(str(decoy), out.getvalue() + err.getvalue())

    def test_a_permit_file_never_stands_in_for_a_lane_with_no_assignment(self):
        with tempfile.TemporaryDirectory() as tmp:
            decoy = Path(tmp) / "permit.json"
            decoy.write_text(json.dumps(dict(session="deploy", cards={"66/C-1": dict(repo="banodoco/astrid-dev")},
                                              expires="2099-01-01T00:00:00Z", activation="x", brief_sha256="y")))
            bare = brief(state="running", go="granted").replace(
                "- **Orchestrator:** the fixture orchestrator, signing `alpha-orchestrator`.",
                "- **Dispatcher:** `deploy`. Plans: 66. No cap on open writers and no cap on new starts per tick.\n"
                "- **Programmatic dispatch:** on")
            out = io.StringIO()
            argv = ["task_dispatch.py", "--lane", "alpha", "--execute", str(decoy), "--state-dir", str(Path(tmp) / "state")]
            with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), \
                    patch.object(d, "scope", return_value=(Path(PATH), bare, {})), patch.object(d, "current"):
                code = d.main()
            self.assertEqual(code, 2)
            self.assertIn("holds no authority assignment", json.loads(out.getvalue())["error"])

    def test_the_old_renewal_surface_is_gone(self):
        for name in ("change_renewal", "_grant_path", "_read_grant", "_check_grant", "_check_live_grant", "_renewal_source",
                     "_custody", "MAX_RENEWAL_WINDOW", "check_permit", "permit_identity", "permit_expired",
                     "check_refresh_permit", "permit_identity_digest", "brief_bound", "permit_changes", "validate_permit",
                     "authorize_refresh", "REFRESH_PERMIT_ENV"):
            self.assertFalse(hasattr(d, name), name)
        self.assertFalse(hasattr(records, "lane_brief_bridged"))
        for flag in ("--renew-permit", "--revoke-renewal", "--custody", "--renew-minutes", "--permit"):
            with self.subTest(flag=flag), patch.object(sys, "argv", ["task_dispatch.py", "--lane", "x", flag, "1"]), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                d.main()
            self.assertEqual(stop.exception.code, 2)

    def test_no_script_or_doc_names_the_permit_grant_directory(self):
        needle = "permit-" + "grants"
        hits = [str(path.relative_to(REPO_ROOT)) for folder in ("scripts", "docs")
                for path in (REPO_ROOT / folder).rglob("*") if path.is_file() and path.suffix in {".py", ".md", ".json", ".sh"}
                and needle in path.read_text(encoding="utf-8", errors="ignore")]
        self.assertEqual(hits, [])


class LiveCheckTests(unittest.TestCase):
    """`check_live` and `_authorize_native` through the real verifier, with plain data for the world."""

    def setUp(self):
        self.scope = scope_of()
        self.live = Live(comments=[approval(self.scope)])
        for name, value in (("_main_snapshot", self.live.snapshot), ("_board_comments", lambda board: list(self.live.board)),
                            ("host_identity", lambda: HOST)):
            patcher = patch.object(d, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        types = patch.object(d, "load_workspace", return_value=SimpleNamespace(config=SimpleNamespace(board_type_extensions=TYPES)))
        types.start()
        self.addCleanup(types.stop)
        self.grant = d.grant_from_scope(self.scope, dict(main="a" * 40, approvals={}))
        self.args = SimpleNamespace(state_dir=None)

    def test_a_grant_with_no_admitted_assignment_or_for_another_lane_refuses(self):
        with self.assertRaisesRegex(d.AuthorityRefused, "no admitted lane assignment"):
            d.check_live(self.args, dict(session="deploy"))
        with self.assertRaisesRegex(d.AuthorityRefused, "not beta"):
            d.check_live(self.args, self.grant, lane="beta")
        self.assertEqual(d.check_live(self.args, self.grant, lane="alpha")["generation"], 1)

    def test_a_plan_stop_refuses_only_that_plan(self):
        self.live.board.append(stop(9100, plan="67"))
        self.assertEqual(d.check_live(self.args, self.grant, SimpleNamespace(lane="alpha", plan="66"))["stopped_plans"], ["67"])
        with self.assertRaisesRegex(d.AuthorityRefused, "stops plan 67"):
            d.check_live(self.args, self.grant, SimpleNamespace(lane="alpha", plan="67"))

    def test_every_live_check_reads_main_and_the_board_afresh(self):
        before = self.live.session_reads
        d.check_live(self.args, self.grant)
        d.check_live(self.args, self.grant)
        self.assertEqual(self.live.session_reads - before, 2)

    def test_the_waiting_pass_compares_only_the_local_brief(self):
        with patch.object(d, "authority_for_lane", return_value=self.scope):
            d.check_local(self.args, self.grant)
        with patch.object(d, "authority_for_lane", return_value=dict(self.scope, digest="0" * 64)), \
                self.assertRaisesRegex(ValueError, "changed while this pass waited"):
            d.check_local(self.args, self.grant)

    def test_a_native_offer_is_verified_live_by_the_taker_against_its_own_admitted_tuple(self):
        offer = {"launch_authority": dict(self.grant["authority"])}
        self.assertIsNone(d._authorize_native(None, {"native_offer": offer}))
        self.live.board.append(stop(9100))
        with self.assertRaisesRegex(d.AuthorityRefused, "stops this lane"):
            d._authorize_native(None, {"native_offer": offer})

    def test_a_native_offer_never_adopts_a_successor_generation(self):
        self.live.text = lane(generation="2")
        offer = {"launch_authority": dict(self.grant["authority"])}
        with self.assertRaisesRegex(d.AuthorityRefused, "superseded"):
            d._authorize_native(None, {"native_offer": offer})

    def test_an_offer_made_under_a_permit_file_is_kept_never_adopted_or_lost(self):
        legacy = {"native_offer": {"launch_permit": {"source": "/old/permit", "identity": "x", "expires": "y"}}}
        with self.assertRaisesRegex(ValueError, "keep its worktree and receipt, then relaunch"):
            d._authorize_native(None, legacy)
        with self.assertRaisesRegex(ValueError, "lacks its admitted lane assignment"):
            d._authorize_native(None, {"native_offer": {"id": "x"}})
        self.assertIsNone(d._authorize_native(None, {}))  # A manual handoff publishes nothing a pass could push.

    def test_a_receipt_minted_under_a_permit_file_is_refused_by_name_and_retained(self):
        self.assertIn("a receipt minted under a permit file is never adopted", d.LEGACY_RECEIPT)
        spec = replace_spec()
        grant = dict(self.grant, cards={f"{spec.plan}/{spec.card}": dict(repo=spec.repo, paths=["a"], claims_left="none")})
        row = dict(authority="0" * 64, holder="h", repo=spec.repo, lane=spec.lane, board=spec.board_url,
                   plan_branch=spec.plan_branch, paths=["a"], claims_left="none", branch=f"task/{spec.plan}/{spec.card}")
        with patch.object(d, "check_managed_receipt"), self.assertRaisesRegex(ValueError, "never adopted"):
            d.proof_job(grant, "h", row, grant["cards"][f"{spec.plan}/{spec.card}"], spec)


class IdentityTests(unittest.TestCase):
    """EC2 instance identity: an AWS-signed document, checked offline with openssl against the bundled certificates."""

    @classmethod
    def setUpClass(cls):
        if shutil.which("openssl") is None:
            raise unittest.SkipTest("openssl is required to check an instance identity document")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.key, self.cert = self.make_key("signer")
        self.document = json.dumps({"instanceId": "i-0123456789abcdef0", "region": "us-east-1"}, indent=2).encode()
        self.certs = self.root / "certs.pem"
        self.certs.write_text(d.AWS_IDENTITY_CERTS.read_text() + self.cert.read_text())

    def make_key(self, name):
        key, cert = self.root / f"{name}.key", self.root / f"{name}.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={name}", "-days", "2",
                        "-keyout", str(key), "-out", str(cert)], check=True, capture_output=True)
        return key, cert

    def sign(self, document=None, key=None, cert=None, embed=False):
        source = self.root / "document.json"
        source.write_bytes(document or self.document)
        flags = [] if embed else ["-nocerts"]
        run = subprocess.run(["openssl", "smime", "-sign", "-in", str(source), "-signer", str(cert or self.cert),
                              "-inkey", str(key or self.key), "-outform", "PEM", "-binary", *flags],
                             check=True, capture_output=True)
        lines = run.stdout.decode().strip().splitlines()
        return "\n".join(line for line in lines if "PKCS7" not in line)

    def test_the_bundle_is_forty_aws_certificates_that_parse(self):
        certificates = d._identity_certs(d.AWS_IDENTITY_CERTS)
        self.assertEqual(len(certificates), 40)
        for certificate in certificates[:6]:
            run = subprocess.run(["openssl", "x509", "-noout", "-subject"], input=certificate.encode(), capture_output=True)
            self.assertEqual(run.returncode, 0)
            self.assertIn(b"Amazon Web Services", run.stdout)

    def test_a_signed_document_names_the_instance(self):
        self.assertEqual(d.verify_identity_document(self.document, self.sign(), certs=self.certs), "ec2:i-0123456789abcdef0")

    def test_a_document_that_is_not_the_signed_one_is_refused(self):
        signature = self.sign()
        with self.assertRaisesRegex(d.AuthorityRefused, "not signed by an AWS certificate"):
            d.verify_identity_document(self.document.replace(b"abcdef0", b"abcdef1"), signature, certs=self.certs)

    def test_a_signature_by_a_key_no_certificate_vouches_for_is_refused(self):
        other_key, other_cert = self.make_key("other")
        with self.assertRaisesRegex(d.AuthorityRefused, "not signed by an AWS certificate"):
            d.verify_identity_document(self.document, self.sign(key=other_key, cert=other_cert), certs=self.certs)

    def test_a_certificate_carried_inside_the_signature_is_never_trusted(self):
        other_key, other_cert = self.make_key("other")
        signature = self.sign(key=other_key, cert=other_cert, embed=True)
        with self.assertRaisesRegex(d.AuthorityRefused, "not signed by an AWS certificate"):
            d.verify_identity_document(self.document, signature, certs=self.certs)

    def test_a_signed_document_that_names_no_instance_is_refused(self):
        for document in (b'{"region": "us-east-1"}', b'{"instanceId": "not-an-instance"}', b"not json"):
            with self.subTest(document=document), self.assertRaises(d.AuthorityRefused):
                d.verify_identity_document(document, self.sign(document), certs=self.certs)

    def test_a_missing_openssl_or_certificate_bundle_refuses(self):
        with self.assertRaisesRegex(d.AuthorityRefused, "could not be checked"):
            d.verify_identity_document(self.document, self.sign(), certs=self.certs, openssl="/nonexistent/openssl")
        empty = self.root / "empty.pem"
        empty.write_text("# none\n")
        with self.assertRaisesRegex(d.AuthorityRefused, "no AWS identity certificate"):
            d.verify_identity_document(self.document, self.sign(), certs=empty)

    def test_the_host_identity_is_the_verified_instance_and_an_unreadable_metadata_service_refuses(self):
        signature = self.sign()

        def fetch(path, *, token=None, method="GET", ttl=None):
            return {"/api/token": b"token", "/dynamic/instance-identity/document": self.document,
                    "/dynamic/instance-identity/rsa2048": signature.encode()}[path]

        self.assertEqual(d.host_identity(fetch=fetch, certs=self.certs), "ec2:i-0123456789abcdef0")

        def down(path, **kwargs):
            raise d.AuthorityRefused("identity", "the host workload identity could not be read: timed out")

        with self.assertRaisesRegex(d.AuthorityRefused, "could not be read"):
            d.host_identity(fetch=down, certs=self.certs)


def fake_receipt(**over):
    return dict(main="a" * 40, stopped_plans=[], approvals={}, **over)


class PlanStopCarriedToEveryEffectTests(unittest.TestCase):
    """Finding 1: a stop on one plan is returned, so every effect carries its own card's plan and judges it."""

    def setUp(self):
        self.scope = scope_of()
        self.live = Live(comments=[approval(self.scope)])
        for name, value in (("_main_snapshot", self.live.snapshot), ("_board_comments", lambda board: list(self.live.board)),
                            ("host_identity", lambda: HOST)):
            patcher = patch.object(d, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        types = patch.object(d, "load_workspace", return_value=SimpleNamespace(config=SimpleNamespace(board_type_extensions=TYPES)))
        types.start()
        self.addCleanup(types.stop)
        self.offer = {"native_offer": {"launch_authority": d.admitted_tuple(self.scope)}}

    def test_a_native_take_or_spawn_is_refused_for_a_stopped_plan_and_allowed_for_the_others(self):
        self.live.board.append(stop(9100, plan="67"))
        self.assertIsNone(d._authorize_native(None, dict(self.offer, plan=66)))
        with self.assertRaisesRegex(d.AuthorityRefused, "stops plan 67"):
            d._authorize_native(None, dict(self.offer, plan=67))
        with self.assertRaisesRegex(d.AuthorityRefused, "stops plan 67"):
            d._authorize_native(None, dict(self.offer, plan="67"))

    def test_a_stop_posted_between_the_offer_and_the_take_refuses_the_take(self):
        row = dict(self.offer, plan=67)
        self.assertIsNone(d._authorize_native(None, row))  # offered: not stopped yet
        self.live.board.append(stop(9100, plan="67"))      # stopped before the take
        with self.assertRaises(d.AuthorityRefused):
            d._authorize_native(None, row)

    def test_each_job_of_a_batch_is_judged_on_its_own_plan_before_its_own_effects(self):
        """[A, B] with only B stopped: A is claimed, B is refused before any B effect, and the first job's plan
        is never the one judged for the rest."""
        grant = d.grant_from_scope(self.scope, dict(main="a" * 40, approvals={}))
        a = SimpleNamespace(holder="alpha-66-C-1-e1", spec=SimpleNamespace(plan="66", card="C-1", lane="alpha"),
                            reserved=False, generation=None, recovery_basis=None)
        b = SimpleNamespace(holder="alpha-67-C-2-e1", spec=SimpleNamespace(plan="67", card="C-2", lane="alpha"),
                            reserved=False, generation=None, recovery_basis=None)
        self.live.board.append(stop(9100, plan="67"))
        args = SimpleNamespace(state_dir=None)
        effects = []
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "receipt_path", lambda state, job: Path(tmp) / job.holder), \
                patch.object(d, "check_attempt", return_value=None), patch.object(d, "check_holder", return_value=None), \
                patch.object(d, "record", side_effect=lambda state, job, status, **kw: effects.append((job.holder, status))), \
                patch.object(d, "invoke", side_effect=lambda ws, name, argv: effects.append((argv[1], "invoke"))
                             or SimpleNamespace(ok=True, posted=[])):
            with self.assertRaisesRegex(d.AuthorityRefused, "stops plan 67"):
                d.claim([a, b], "alpha-deployer", Path(tmp), authorize=lambda job: d.check_live(args, grant, job.spec))
        self.assertEqual(effects, [(a.holder, "CLAIMING"), ("C-1", "invoke")])
        # The same batch with nothing stopped claims both.
        self.live.board.pop()
        effects.clear()
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "receipt_path", lambda state, job: Path(tmp) / job.holder), \
                patch.object(d, "check_attempt", return_value=None), patch.object(d, "check_holder", return_value=None), \
                patch.object(d, "record", side_effect=lambda state, job, status, **kw: effects.append((job.holder, status))), \
                patch.object(d, "invoke", side_effect=lambda ws, name, argv: effects.append((argv[1], "invoke"))
                             or SimpleNamespace(ok=True, posted=[])):
            d.claim([a, b], "alpha-deployer", Path(tmp), authorize=lambda job: d.check_live(args, grant, job.spec))
        self.assertEqual([item for item in effects if item[1] == "invoke"], [("C-1", "invoke"), ("C-2", "invoke")])

    def test_a_prepared_card_of_a_stopped_plan_is_refused_before_any_effect(self):
        grant = dict(d.grant_from_scope(self.scope, dict(main="a" * 40, approvals={})), stopped_plans=["67"])
        with self.assertRaisesRegex(d.AuthorityRefused, "stops plan 67"):
            d.prepare("67/C-2", "START", grant, SimpleNamespace())
        # Another plan of the lane reaches its own checks instead.
        with patch.object(d, "context", side_effect=RuntimeError("past the stop")), self.assertRaisesRegex(RuntimeError, "past the stop"):
            d.prepare("66/C-1", "START", grant, SimpleNamespace())


class ProfileCannotWidenApprovedRoutesTests(unittest.TestCase):
    """Finding 2: what a route resolves to must be what the assignment approved, however the profile or the routing
    file resolves it. Retained receipts are still read."""

    PENDING = ("releases/18/briefs/fixes.md", "releases/18/briefs/portable-generation.md", "releases/18/briefs/agent-green.md")

    def grant_for(self, relative):
        text = (REPO_ROOT / relative).read_text(encoding="utf-8")
        return d.grant_from_scope(d.authority_scope(text, relative), dict(main="a" * 40, approvals={}))

    def test_the_three_pending_fixtures_refuse_a_new_unbound_x(self):
        for relative in self.PENDING:
            with self.subTest(relative):
                grant = self.grant_for(relative)
                self.assertEqual(grant["managed_profile"], "modal-v1")
                self.assertNotIn("X", grant["allowed_routes"])
                attention = []
                self.assertFalse(d.takes_route(SimpleNamespace(native_parent=True, native_astra=None), grant, 91, "C-1", "X",
                                               attention))
                self.assertIn("route X is not bound by the lane assignment", attention[0])
                # Even if the managed profile resolves X to its static native Sonnet, nothing approved it.
                with self.assertRaisesRegex(d.AuthorityRefused, "not bound to a native model"):
                    d.check_approved_route(grant, "X", provider=d.PARENT, transport="native",
                                           model=d.MANAGED_XHARD["model"], effort=d.MANAGED_XHARD["effort"])

    def test_an_approved_native_x_still_works_and_only_exactly_as_approved(self):
        scope = scope_of(routes="N=deepseek-flash; X=native:aws/us.anthropic.claude-sonnet-5-5@default; S=pending",
                         spend="ledger=shared; deepseek_ceiling=1000; paid_gpu=none; publication=none")
        grant = d.grant_from_scope(dict(scope, managed_profile="modal-v1"), dict(main="a" * 40, approvals={}))
        self.assertEqual(grant["allowed_routes"], ["N", "X"])
        model, effort = d.MANAGED_XHARD["model"], d.MANAGED_XHARD["effort"]
        d.check_approved_route(grant, "X", provider=d.PARENT, transport="native", model=model, effort=effort)
        # A routing file (or a profile revision) that moves X to another model cannot ride the approval.
        for drift in (dict(model="aws/us.anthropic.claude-opus-5-5", effort=effort), dict(model=model, effort="max")):
            with self.subTest(drift), self.assertRaisesRegex(d.AuthorityRefused, "not the approved"):
                d.check_approved_route(grant, "X", provider=d.PARENT, transport="native", **drift)

    def test_n_runs_only_on_the_provider_kinds_the_assignment_approves(self):
        both = d.grant_from_scope(scope_of(), dict(main="a" * 40, approvals={}))
        ember_only = d.grant_from_scope(scope_of(routes="N=ember; X=pending; S=pending"), dict(main="a" * 40, approvals={}))
        for provider in ("muse", d.DEEPSEEK_FLASH_PROVIDER):
            d.check_approved_route(both, "N", provider=provider, transport="cli", model="m", effort=None)
        d.check_approved_route(ember_only, "N", provider="muse", transport="cli", model="m", effort=None)
        with self.assertRaisesRegex(d.AuthorityRefused, "route N would run on deepseek-flash"):
            d.check_approved_route(ember_only, "N", provider=d.DEEPSEEK_FLASH_PROVIDER, transport="cli", model="m", effort=None)

    def test_a_retained_managed_receipt_is_still_read_under_the_profile(self):
        """63/CC-23: the receipt's own profile is compared with the assignment's, which now carries it."""
        for relative in self.PENDING:
            self.assertEqual(self.grant_for(relative)["managed_profile"], d.MANAGED_PROFILE)

    def test_an_offer_keeps_the_binding_it_was_made_under(self):
        scope = scope_of()
        live = Live(comments=[approval(scope)])
        offer = lambda **row: dict(plan=66, provider=d.PARENT, native_offer={"launch_authority": d.admitted_tuple(scope)}, **row)
        with patch.object(d, "_main_snapshot", live.snapshot), patch.object(d, "_board_comments", lambda board: list(live.board)), \
                patch.object(d, "host_identity", lambda: HOST), patch.object(
                    d, "load_workspace", return_value=SimpleNamespace(config=SimpleNamespace(board_type_extensions=TYPES))):
            d._authorize_native(None, offer(model="aws/us.anthropic.claude-sonnet-5-5", effort="default"))
            d._authorize_native(None, offer(model="gcp/google/gemini-4-neon", effort="high"))
            with self.assertRaisesRegex(d.AuthorityRefused, "does not bind"):
                d._authorize_native(None, offer(model="aws/us.anthropic.claude-opus-5-5", effort="default"))
            with self.assertRaisesRegex(d.AuthorityRefused, "does not bind"):
                d._authorize_native(None, offer(model="aws/us.anthropic.claude-sonnet-5-5", effort="max"))


class AssignmentLimitsAreEnforcedTests(unittest.TestCase):
    """Finding 3: the action list, every repository of an explicit grant, the named ledger and N's provider kinds."""

    def test_an_action_the_assignment_omits_is_refused_and_the_rest_are_allowed(self):
        narrow = d.grant_from_scope(scope_of(actions="claim, reserve, spawn, relay, push, pr, proof"),
                                    dict(main="a" * 40, approvals={}))
        full = d.grant_from_scope(scope_of(), dict(main="a" * 40, approvals={}))
        self.assertFalse(d.permits(narrow, "reap"))
        self.assertTrue(d.permits(full, "reap"))
        d.require_actions(full, "claim", "reserve", *d.WORKER_CHAIN)
        with self.assertRaisesRegex(d.AuthorityRefused, "does not permit reap"):
            d.require_actions(narrow, "reap")
        for omitted in ("claim", "spawn", "push", "pr", "proof", "relay", "reserve"):
            grant = d.grant_from_scope(scope_of(actions=", ".join(a for a in ("claim", "reserve", "spawn", "relay", "push", "pr", "proof", "reap") if a != omitted)),
                                       dict(main="a" * 40, approvals={}))
            with self.subTest(omitted):
                with self.assertRaises(d.AuthorityRefused):
                    d.require_actions(grant, "claim", "reserve", *d.WORKER_CHAIN, "relay")

    def test_a_pass_without_reap_never_reaches_reap_passes(self):
        for actions, expected in (("claim, reserve, spawn, relay, push, pr, proof", 0), (ENVELOPE["actions"], 1)):
            grant = dict(d.grant_from_scope(scope_of(actions=actions), dict(main="a" * 40, approvals={})))
            with tempfile.TemporaryDirectory() as tmp, self.subTest(actions=actions), \
                    patch.object(d, "pass_grant", return_value=grant), patch.object(d, "check_refresh_authority"), \
                    patch.object(d, "reap_passes", return_value=[]) as reap, \
                    patch.object(d, "admission", side_effect=RuntimeError("past the reap")):
                args = SimpleNamespace(execute=True, preflight=None, state_dir=Path(tmp), detached=False, queue_admission=False,
                                       native_relay_agent=None, lane="alpha", plan=None)
                with self.assertRaisesRegex(RuntimeError, "past the reap"):
                    d.dispatch_tick(args, contextlib.ExitStack())
                self.assertEqual(reap.call_count, expected)

    def test_an_explicit_grant_is_held_to_the_lane_for_every_repository_it_writes(self):
        text = lane(repos="banodoco/astrid-dev, banodoco/Steerable-Motion, banodoco/astrid-app", exceptions="66/C-9")
        scope = scope_of(text)
        comments = [approval(scope),
                    once(9301, "66/C-1", {"repo": "banodoco/astrid-dev", "claims_left": "none",
                                          "also": {"Steerable-Motion": {"paths": ["a"]}}}),
                    once(9302, "66/C-2", {"repo": "banodoco/astrid-dev", "claims_left": "none",
                                          "also": {"astrid-runtime": {"paths": ["a"]}}}),
                    once(9303, "66/C-9", {"repo": "banodoco/astrid-dev", "claims_left": "none",
                                          "also": {"astrid-app": {"paths": ["a"]}}}),
                    once(9304, "66/C-3", {"repo": "banodoco/astrid-dev", "claims_left": "none",
                                          "retry_after": "alpha-66-C-3-e1"})]
        live = Live(text, comments=comments).verify(admitted_of(scope))
        grant = d.grant_from_scope(scope, live)
        # allowed: one repository, and a card of several admitted by name.
        self.assertEqual(sorted(grant["cards"]), ["66/C-3", "66/C-9"])
        # refused: `also` outside the assignment's repositories (C-2) and several repositories not named (C-1).
        self.assertNotIn("66/C-2", grant["cards"])
        self.assertNotIn("66/C-1", grant["cards"])

    def test_one_named_ledger_is_one_ceiling_whatever_the_state_directory(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {d.SPEND_REGISTRY_ENV: str(Path(tmp) / "registry")}):
            first, second = Path(tmp) / "state-a" / "ledger.json", Path(tmp) / "state-b" / "ledger.json"
            d.bind_named_ledger("shared", first)
            d.bind_named_ledger("shared", first)  # the same ledger again is the same ceiling
            d.bind_named_ledger("other", second)  # another name is another ceiling
            with self.assertRaisesRegex(ValueError, "would split its ceiling"):
                d.bind_named_ledger("shared", second)
            d.bind_named_ledger(None, second)  # a grant without a name has nothing to bind
            with self.assertRaisesRegex(ValueError, "not a plain name"):
                d.bind_named_ledger("../escape", first)

    def test_the_grant_carries_the_named_ledger_and_n_kinds(self):
        grant = d.grant_from_scope(scope_of(spend="ledger=alpha-ledger; deepseek_ceiling=5; paid_gpu=none; publication=none"),
                                   dict(main="a" * 40, approvals={}))
        self.assertEqual((grant["spend_ledger"], grant["n_kinds"], grant["deepseek_ceiling"]),
                         ("alpha-ledger", ["ember", "deepseek-flash"], 5))


class SpentApprovalsDoNotSuppressLaterOnesTests(unittest.TestCase):
    """Finding 4: consumed rulings leave before conflict detection; an admitted one is re-verified until its attempt starts."""

    def setUp(self):
        self.scope = scope_of()
        self.live = Live(comments=[approval(self.scope)])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        for name, value in (("_main_snapshot", self.live.snapshot), ("_board_comments", lambda board: list(self.live.board)),
                            ("host_identity", lambda: HOST)):
            patcher = patch.object(d, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        types = patch.object(d, "load_workspace", return_value=SimpleNamespace(config=SimpleNamespace(board_type_extensions=TYPES)))
        types.start()
        self.addCleanup(types.stop)
        self.spec = replace_spec()

    def spend(self, approval_id, status="RUNNING"):
        d.record(self.state, d.Job(self.spec, f"holder-{approval_id}", "muse", "m", None, ("a",), approval=str(approval_id)), status)

    def approvals(self):
        return d.verify_live_authority(d.admitted_tuple(self.scope), state_dir=self.state)["approvals"]

    def test_a_used_retry_does_not_make_the_fresh_acceptance_of_the_same_card_ambiguous(self):
        self.live.board += [once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"}),
                            once(9301, "66/C-1", {"accept_sha": "c" * 40})]
        self.assertEqual(self.approvals(), {})  # two live rulings for one card: neither
        self.spend(9300)
        self.assertEqual(self.approvals(), {"66/C-1": dict(approval="9301", grant={"accept_sha": "c" * 40})})

    def test_two_live_competing_grants_succeed_for_neither(self):
        self.live.board += [once(9301, "66/C-1", {"accept_sha": "c" * 40}), once(9302, "66/C-1", {"accept_sha": "d" * 40})]
        self.assertEqual(self.approvals(), {})
        self.spend(9301)
        self.assertEqual(self.approvals()["66/C-1"]["approval"], "9302")  # the other is the only live ruling left

    def grant(self, *comments):
        self.live.board += list(comments)
        return d.grant_from_scope(self.scope, d.verify_live_authority(d.admitted_tuple(self.scope), state_dir=self.state))

    def test_an_admitted_one_off_is_reverified_before_its_attempt_starts(self):
        ruling_ = once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"})
        grant = self.grant(ruling_)
        spec = SimpleNamespace(lane="alpha", plan="66", card="C-1")
        args = SimpleNamespace(state_dir=self.state)
        self.assertEqual(d.check_live(args, grant, spec)["generation"], 1)  # still there: allowed
        # edited, ambiguous or withdrawn before the first effect: refused.
        self.live.board.remove(ruling_)
        with self.assertRaisesRegex(d.AuthorityRefused, "withdrawn, edited or ambiguous"):
            d.check_live(args, grant, spec)
        self.live.board.append(once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"}))
        self.live.board.append(once(9302, "66/C-1", {"retry_after": "alpha-66-C-1-e9"}))
        with self.assertRaisesRegex(d.AuthorityRefused, "withdrawn, edited or ambiguous"):
            d.check_live(args, grant, spec)
        self.live.board.pop()
        self.live.board[-1] = once(9300, "66/C-1", {"retry_after": "someone-else-e1"})
        with self.assertRaisesRegex(d.AuthorityRefused, "withdrawn, edited or ambiguous"):
            d.check_live(args, grant, spec)

    def test_a_continuing_attempt_does_not_need_its_ruling_to_stand_but_cannot_be_spent_twice(self):
        grant = self.grant(once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"}))
        spec = SimpleNamespace(lane="alpha", plan="66", card="C-1")
        args = SimpleNamespace(state_dir=self.state)
        self.spend(9300, "RUNNING")  # the attempt started: its own receipt records the ruling
        self.live.board.pop()        # the ruling is gone, but the worker is mid-attempt
        self.assertEqual(d.check_live(args, grant, spec)["generation"], 1)
        # A second pass can never admit it again: the receipt spent it.
        self.live.board.append(once(9300, "66/C-1", {"retry_after": "alpha-66-C-1-e1"}))
        self.assertEqual(self.approvals(), {})


class ResumedEffectsFollowTheLiveAssignmentTests(unittest.TestCase):
    """A fresh pass reads what an attempt left freely, but writes on it only as far as the live assignment permits."""

    ALL = "claim, reserve, spawn, relay, push, pr, proof, reap"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=self.state, base_dir=self.state / "base", native_parent=True, execute=True, plan=None)
        self.spec = replace_spec()
        self.row = dict(plan=self.spec.plan, card=self.spec.card, holder="alpha-66-C-1-1", repo=self.spec.repo,
                        status="PROOF_PENDING", lane=self.spec.lane)

    def permit(self, *, actions=None, repos="banodoco/astrid-dev, banodoco/Steerable-Motion", **over):
        scope = scope_of(actions=actions or self.ALL, repos=repos)
        return dict(d.grant_from_scope(scope, dict(main="a" * 40, approvals={})), **over)

    def receipt(self, **over):
        row = dict(self.row, **over)
        d.save(self.state / (row["holder"] + ".json"), row)
        return (self.state / (row["holder"] + ".json")).read_bytes()

    def test_a_pending_proof_progresses_once_under_unchanged_rights_and_not_without_proof(self):
        before = self.receipt()
        reached = []
        with patch.object(d, "context"), patch.object(d, "ready_grant", return_value=dict(repo=self.spec.repo, claims_left="none")), \
                patch.object(d, "card_specs", side_effect=lambda *a: reached.append("proof") or (_ for _ in ()).throw(RuntimeError("progressed"))):
            with self.assertRaisesRegex(RuntimeError, "progressed"):
                d.resume_proof(self.args, self.permit(), self.row["holder"])
            self.assertEqual(reached, ["proof"])
            # A prose-only edit of the brief moves no right: the same digest, the same progress.
            same = self.permit()
            with self.assertRaisesRegex(RuntimeError, "progressed"):
                d.resume_proof(self.args, same, self.row["holder"])
            # `proof` removed: this exact effect is suppressed and the receipt stays whole.
            with self.assertRaisesRegex(d.AuthorityRefused, "does not permit proof"):
                d.resume_proof(self.args, self.permit(actions="claim, reserve, spawn, relay, push, pr, reap"), self.row["holder"])
        self.assertEqual(reached, ["proof", "proof"])
        self.assertEqual((self.state / (self.row["holder"] + ".json")).read_bytes(), before)

    def test_a_pending_pack_pr_proof_also_needs_pr(self):
        before = self.receipt(proof_venue=d.PACK_PR_VENUE)
        with patch.object(d, "context"), patch.object(d, "ready_grant", return_value=dict(repo=self.spec.repo, claims_left="none")), \
                patch.object(d, "card_specs", side_effect=RuntimeError("progressed")):
            with self.assertRaisesRegex(RuntimeError, "progressed"):
                d.resume_proof(self.args, self.permit(), self.row["holder"])
            with self.assertRaisesRegex(d.AuthorityRefused, "does not permit pr"):
                d.resume_proof(self.args, self.permit(actions="claim, reserve, spawn, relay, push, proof, reap"), self.row["holder"])
        self.assertEqual((self.state / (self.row["holder"] + ".json")).read_bytes(), before)

    def test_a_pending_proof_on_a_repository_the_lane_no_longer_holds_is_not_resumed(self):
        self.receipt()
        with patch.object(d, "context"), patch.object(d, "ready_grant", return_value=dict(repo=self.spec.repo, claims_left="none")), \
                patch.object(d, "card_specs", side_effect=RuntimeError("progressed")):
            with self.assertRaisesRegex(d.AuthorityRefused, "outside the lane assignment"):
                d.resume_proof(self.args, self.permit(repos="banodoco/Steerable-Motion"), self.row["holder"])

    def test_a_saved_native_result_is_pushed_once_under_unchanged_rights_and_not_without_push_or_proof(self):
        row = dict(self.row, status="RUNNING", native_offer={"id": "x"})
        d.save(self.state / (row["holder"] + ".json"), row)
        before = (self.state / (row["holder"] + ".json")).read_bytes()
        with patch.object(d, "native_stranded", return_value=True), \
                patch.object(d, "check_attempt_row", side_effect=RuntimeError("progressed")):
            with self.assertRaisesRegex(RuntimeError, "progressed"):
                d.resume_native(self.args, self.permit(), row)
            for omitted in ("push", "proof"):
                narrow = ", ".join(a for a in self.ALL.split(", ") if a != omitted)
                with self.subTest(omitted), self.assertRaisesRegex(d.AuthorityRefused, f"does not permit {omitted}"):
                    d.resume_native(self.args, self.permit(actions=narrow), row)
        self.assertEqual((self.state / (row["holder"] + ".json")).read_bytes(), before)

    def test_an_acceptance_missing_push_proof_or_pr_writes_nothing_and_keeps_custody(self):
        row = dict(self.row, status="READY-PROOF", head_sha="c" * 40, holder="alpha-66-C-1-1")
        self.receipt(status="READY-PROOF", head_sha="c" * 40, comment="x", selectors="t", run_url="u", run_id=1)
        grant = dict(repo=self.spec.repo, paths=[], claims_left="none", accept_sha="c" * 40, integration="clean")
        key = f"{self.spec.plan}/{self.spec.card}"
        for stage, actions in d.ACCEPTANCE_ACTIONS.items():
            for omitted in actions:
                narrow = ", ".join(a for a in self.ALL.split(", ") if a != omitted)
                with self.subTest(stage=stage, omitted=omitted):
                    with self.assertRaisesRegex(d.AuthorityRefused, f"does not permit {omitted}"):
                        d.require_acceptance(self.permit(actions=narrow), stage)
            d.require_acceptance(self.permit(), stage)
        # The pass reports the suppressed effect and leaves the receipt READY-PROOF: nothing is reconciled away.
        holder_file = self.state / (self.row["holder"] + ".json")
        report = dict(lane=self.spec.lane, attention=[])
        permit = dict(self.permit(), cards={key: grant})
        with patch.object(d, "unacted", return_value=None), patch.object(d, "read_binding", return_value=None), \
                patch.object(d, "accept_product", side_effect=d.AuthorityRefused("action", "the lane assignment does not permit push")):
            before = holder_file.read_bytes()
            entries = d.integrate_ready(self.args, permit, report)
        self.assertEqual((holder_file.read_bytes(), report.get("skipped")), (before, None))
        self.assertTrue(entries and "does not permit push" in entries[0], entries)


class OneOffLifecycleAcrossPassesTests(unittest.TestCase):
    """Finding 3: the documented `{"retry_after": holder}` runs; an attempt continues on a fresh tick under exactly the
    grant it started with; every consumed ruling stays recorded."""

    def setUp(self):
        self.scope = scope_of()
        self.live = Live(comments=[approval(self.scope)])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        for name, value in (("_main_snapshot", self.live.snapshot), ("_board_comments", lambda board: list(self.live.board)),
                            ("host_identity", lambda: HOST)):
            patcher = patch.object(d, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        types = patch.object(d, "load_workspace", return_value=SimpleNamespace(config=SimpleNamespace(board_type_extensions=TYPES)))
        types.start()
        self.addCleanup(types.stop)
        self.spec = replace_spec()
        self.key = f"{self.spec.plan}/{self.spec.card}"

    def pass_grant(self):
        return d.grant_from_scope(self.scope, d.verify_live_authority(d.admitted_tuple(self.scope), state_dir=self.state))

    def ready(self, grant, *, open_holder=None, continuing=None):
        """`ready_grant` for the card with its board and card readers replaced by plain data."""
        with patch.object(d.dev, "_dev_task_row", return_value=SimpleNamespace(task_id=self.spec.card)), \
                patch.object(d, "require_author_scope"), patch.object(d, "card_repositories", return_value=["banodoco/astrid-dev"]), \
                patch.object(d, "card_paths", return_value=["src"]), patch.object(d.dev, "_dev_board"), \
                patch.object(d.dev, "_dev_open_reservation", return_value=open_holder):
            return d.ready_grant(grant, int(self.spec.plan), self.spec.card, object(), continuing=continuing)

    def test_the_documented_retry_only_ruling_rides_on_the_cards_bounded_grant(self):
        self.live.board.append(once(9300, self.key, {"retry_after": "alpha-66-C-1-e1"}))
        grant = self.pass_grant()
        self.assertEqual((grant["cards"], grant["overlays"][self.key]), ({}, {"retry_after": "alpha-66-C-1-e1"}))
        got = self.ready(grant, open_holder="alpha-66-C-1-e2")
        # bounded by READY (repository, paths, claims), carrying the retry and not the open reservation's holder
        self.assertEqual((got["repo"], got["paths"], got["retry_after"], "holder" in got),
                         ("banodoco/astrid-dev", ["src"], "alpha-66-C-1-e1", False))
        self.assertIn("claims_left", got)
        # a card with no ruling is the plain READY grant, with its reservation's holder
        self.assertEqual(self.ready(self.pass_grant() | dict(overlays={}), open_holder="h")["holder"], "h")

    def test_a_ruling_that_names_repositories_or_paths_must_be_a_whole_grant(self):
        self.live.board += [once(9301, "66/C-2", {"repo": "banodoco/astrid-dev"}),          # no claims_left
                            once(9302, "66/C-3", {"retry_after": "h", "paths": ["a"]}),    # a path is a whole grant's
                            once(9303, "66/C-4", {"repo": "banodoco/astrid-dev", "claims_left": "none", "paths": ["a"]})]
        grant = self.pass_grant()
        self.assertEqual((sorted(grant["cards"]), grant["overlays"]), (["66/C-4"], {}))

    def test_a_retry_completes_on_a_fresh_tick_after_its_ruling_is_gone_and_only_that_attempt_continues(self):
        self.live.board.append(once(9300, self.key, {"retry_after": "alpha-66-C-1-e1"}))
        admitted = self.pass_grant()
        job = d.Job(self.spec, "alpha-66-C-1-e2", "muse", "m", None, ("a",), approval=admitted["approvals"][self.key],
                    one_off=admitted["oneoffs"][self.key])
        first = self.ready(admitted)
        d.record(self.state, job, "CLAIMING")
        d.record(self.state, job, "PROOF_PENDING")
        row = d.holder_receipt(self.state, job)
        self.assertEqual((row["approval"], row["consumed"], row["one_off"]), ("9300", ["9300"], {"retry_after": "alpha-66-C-1-e1"}))
        # tick 2: the ruling is gone from the board and spent on the receipt
        self.live.board.pop()
        tick2 = self.pass_grant()
        self.assertEqual((tick2["approvals"], tick2["overlays"]), ({}, {}))
        whole, overlay = d.continuing_grant(tick2, row)
        self.assertEqual((whole, overlay), (None, {"retry_after": "alpha-66-C-1-e1"}))
        again = self.ready(tick2, continuing=overlay)
        self.assertEqual(again, first)  # the exact grant the proof authority was bound to
        # ... which is what a proof receipt binds, so a changed holder or scope no longer matches
        authority = d.proof_authority(admitted, self.spec, first)
        self.assertTrue(d.proof_authority_matches(authority, tick2, self.spec, again, brief=admitted["brief_sha256"]))
        for changed in (self.ready(tick2, continuing={"retry_after": "someone-else-e9"}),
                        dict(again, paths=["other"]), self.ready(tick2)):
            self.assertFalse(d.proof_authority_matches(authority, tick2, self.spec, changed, brief=admitted["brief_sha256"]))

    def test_a_whole_grants_attempt_continues_but_only_inside_the_lane(self):
        whole = {"repo": "banodoco/astrid-dev", "claims_left": "none", "retry_after": "alpha-66-C-1-e1", "paths": ["src"]}
        row = dict(one_off=whole)
        self.assertEqual(d.continuing_grant(self.pass_grant(), row), (whole, None))
        with self.assertRaisesRegex(ValueError, "outside the lane assignment"):
            d.continuing_grant(self.pass_grant() | dict(allowed_repos=["banodoco/Steerable-Motion"]), row)
        self.assertEqual(d.continuing_grant(self.pass_grant(), {}), (None, None))

    def test_every_consumed_ruling_stays_recorded_and_a_spent_acceptance_never_pollutes_the_next_pass(self):
        job = d.Job(self.spec, "alpha-66-C-1-e2", "muse", "m", None, ("a",), approval="9300")
        d.record(self.state, job, "CLAIMING")
        d.record(self.state, job, "READY-PROOF")
        d.record(self.state, replace(job, approval="9301"), "ACCEPTED")  # the acceptance's ruling, on the same receipt
        d.record(self.state, job, "ACCEPTED")                  # a later write keeps both
        row = d.holder_receipt(self.state, job)
        self.assertEqual((row["approval"], row["consumed"]), ("9300", ["9300", "9301"]))
        self.assertEqual(d.consumed_approvals(self.state), {"9300", "9301"})
        # a fresh acceptance ruling of the same card is unambiguous once the spent two are subtracted
        self.live.board += [once(9300, self.key, {"retry_after": "h"}), once(9301, self.key, {"accept_sha": "c" * 40}),
                            once(9302, self.key, {"repo": "banodoco/astrid-dev", "claims_left": "none", "accept_sha": "d" * 40,
                                                  "integration": "clean", "paths": ["src"]})]
        live = d.verify_live_authority(d.admitted_tuple(self.scope), state_dir=self.state)
        self.assertEqual({k: v["approval"] for k, v in live["approvals"].items()}, {self.key: "9302"})
        # ... while two rulings nobody spent still conflict
        self.live.board.append(once(9303, self.key, {"repo": "banodoco/astrid-dev", "claims_left": "none", "accept_sha": "e" * 40,
                                                     "integration": "clean", "paths": ["src"]}))
        self.assertEqual(d.verify_live_authority(d.admitted_tuple(self.scope), state_dir=self.state)["approvals"], {})

    def test_a_ruling_withdrawn_before_the_attempt_starts_is_refused_but_not_after(self):
        ruling_ = once(9300, self.key, {"retry_after": "alpha-66-C-1-e1"})
        self.live.board.append(ruling_)
        grant = self.pass_grant()
        spec = SimpleNamespace(lane="alpha", plan=self.spec.plan, card=self.spec.card)
        args = SimpleNamespace(state_dir=self.state)
        self.assertEqual(d.check_live(args, grant, spec)["generation"], 1)
        self.live.board.remove(ruling_)
        with self.assertRaises(d.PlanRefused):
            d.check_live(args, grant, spec)
        job = d.Job(self.spec, "alpha-66-C-1-e2", "muse", "m", None, ("a",), approval="9300", one_off=grant["oneoffs"][self.key])
        d.record(self.state, job, "RUNNING")
        self.assertEqual(d.check_live(args, grant, spec)["generation"], 1)  # the attempt that spent it continues


class MixedCaseRepositoryIdentityTests(unittest.TestCase):
    """The checked-in Steerable Motion lane authorizes `banodoco/Steerable-Motion`; its resolved pack target is
    `banodoco/steerable-motion`. Identity is the folded owner/repository, the spelling stays as signed."""

    RELATIVE = "releases/18/briefs/steerable-motion.md"
    SIGNED = "banodoco/Steerable-Motion"
    RESOLVED = "banodoco/steerable-motion"

    def setUp(self):
        self.scope = d.authority_scope((REPO_ROOT / self.RELATIVE).read_text(encoding="utf-8"), self.RELATIVE)
        self.permit = d.grant_from_scope(self.scope, dict(main="a" * 40, approvals={}))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.args = SimpleNamespace(state_dir=self.state, base_dir=self.state / "base", native_parent=True, execute=True, plan=None)
        self.spec = replace_spec()

    def test_the_signed_spelling_is_kept_and_identity_folds_case_only(self):
        self.assertIn(self.SIGNED, self.permit["allowed_repos"])
        self.assertEqual(self.scope["repos"], sorted(self.scope["repos"]))
        self.assertEqual(d.outside_repos([self.RESOLVED], self.permit["allowed_repos"]), [])
        self.assertEqual(d.outside_repos(["other/Steerable-Motion", "banodoco/astrid-ghost"], self.permit["allowed_repos"]),
                         ["banodoco/astrid-ghost", "other/Steerable-Motion"])  # another owner, an unlisted repo

    def test_ready_admits_the_resolved_pack_target_and_refuses_another_owner_or_an_unlisted_repository(self):
        def ready(*repos):
            with patch.object(d.dev, "_dev_task_row", return_value=SimpleNamespace(task_id="PK-1")), \
                    patch.object(d, "require_author_scope"), patch.object(d.dev, "_dev_board"), \
                    patch.object(d.dev, "_dev_open_reservation", return_value=None), \
                    patch.object(d, "card_repositories", return_value=list(repos)), patch.object(d, "card_paths", return_value=["a"]):
                return d.ready_grant(self.permit, 142, "PK-1", object())

        self.assertEqual(ready(self.RESOLVED)["repo"], self.RESOLVED)
        with self.assertRaisesRegex(ValueError, "outside the lane assignment"):
            ready("other/steerable-motion")
        with self.assertRaisesRegex(ValueError, "outside the lane assignment"):
            ready(self.RESOLVED, "banodoco/astrid-ghost")  # an unauthorized additional repository

    def test_an_explicit_grant_naming_the_signed_spelling_is_admitted_and_others_are_not(self):
        text = (REPO_ROOT / self.RELATIVE).read_text(encoding="utf-8")
        live = Live(text, comments=[ruling(int(self.scope["approval"].rpartition("/")[2]), {
            "authority": "approve", "lane": self.scope["lane"], "generation": self.scope["generation"],
            "envelope_sha256": self.scope["digest"]})])
        whole = lambda repo, **extra: dict(repo=repo, paths=["a"], claims_left="none", **extra)
        for comment_id, (card, grant) in enumerate([("142/PK-1", whole(self.SIGNED)), ("142/PK-2", whole(self.RESOLVED)),
                                                    ("142/PK-3", whole("OTHER/Steerable-Motion")),
                                                    ("142/PK-4", whole(self.SIGNED, also={"astrid-ghost": {"paths": ["b"]}}))], 9400):
            live.board.append(once(comment_id, card, grant, fields={"lane": self.scope["lane"]}))
        with patch.object(d, "load_workspace", return_value=SimpleNamespace(config=SimpleNamespace(board_type_extensions=TYPES))):
            found = live.verify(d.admitted_tuple(self.scope))
        grant = d.grant_from_scope(self.scope, found)
        self.assertEqual(sorted(grant["cards"]), ["142/PK-1", "142/PK-2"])  # both spellings of the one repository
        self.assertEqual(grant["cards"]["142/PK-1"]["repo"], self.SIGNED)  # the spelling the ruling wrote is kept

    def pending(self, **over):
        row = dict(plan=self.spec.plan, card=self.spec.card, holder="steerable-motion-142-PK-1-1", repo=self.RESOLVED,
                   status="PROOF_PENDING", lane=self.spec.lane, proof_venue=d.PACK_PR_VENUE, **over)
        d.save(self.state / (row["holder"] + ".json"), row)
        return row

    def resume(self, permit):
        with patch.object(d, "context"), patch.object(d, "ready_grant", return_value=dict(repo=self.RESOLVED, claims_left="none")), \
                patch.object(d, "card_specs", side_effect=RuntimeError("progressed")):
            return d.resume_proof(self.args, permit, "steerable-motion-142-PK-1-1")

    def test_a_pending_pack_pr_proof_resumes_on_a_fresh_pass_for_the_same_repository_only(self):
        row = self.pending()
        before = (self.state / (row["holder"] + ".json")).read_bytes()
        with self.assertRaisesRegex(RuntimeError, "progressed"):
            self.resume(self.permit)                      # prepare -> pending -> fresh pass: the signed spelling holds
        for name, permit, receipt in (
                ("another owner", self.permit, dict(row, repo="other/steerable-motion")),
                ("a removed grant", dict(self.permit, allowed_repos=["banodoco/astrid-dev"]), row),
                ("an unauthorized additional repository", self.permit,
                 dict(row, also={"banodoco/astrid-ghost": dict(repo="banodoco/astrid-ghost")}))):
            d.save(self.state / (row["holder"] + ".json"), receipt)
            with self.subTest(name), self.assertRaisesRegex(d.AuthorityRefused, "outside the lane assignment|does not admit"):
                self.resume(permit)
            # a refusal leaves the receipt exactly as it was written
            self.assertEqual(json.loads((self.state / (row["holder"] + ".json")).read_text()), receipt)
        d.save(self.state / (row["holder"] + ".json"), row)
        self.assertEqual((self.state / (row["holder"] + ".json")).read_bytes(), before)


PAID = "ledger=shared; deepseek_ceiling=100000; glm_ceiling=50; paid_gpu=none; publication=none"
XGLM = ENVELOPE["routes"].replace("X=native:aws/us.anthropic.claude-sonnet-5-5@default", "X=glm")
THREE_PLANS = "66, 67 and 68"
CAPPED = "At most 2 open writers and 1 new starts per tick"


def maximum_of(scope, *, route_choices=None):
    """The authority document an owner approves as a maximum. An owner may list several bindings for a route."""
    document = json.loads(json.dumps(scope["document"]))
    for alias, choices in (route_choices or {}).items():
        document["envelope"]["routes"][alias] = choices
    return document


def maximum_approval(document, **over):
    """The issuer's RULING that states a maximum: its document on one line and that document's digest."""
    fields = {"authority": "approve", "lane": "alpha", "generation": 1, "envelope_sha256": records.document_digest(document),
              "maximum": json.dumps(document, sort_keys=True, separators=(",", ":")), **over.pop("fields", {})}
    return ruling(9001, fields, **over)


class ApprovedMaximumTests(unittest.TestCase):
    """The owner approves a maximum once. A `$0` effective assignment mechanically inside it runs under that same RULING,
    its own digest only the execution fingerprint; anything outside it is refused until the owner approves more."""

    def setUp(self):
        self.base = dict(spend=PAID, routes=XGLM, plans=THREE_PLANS)
        self.maximum = scope_of(**self.base)
        self.document = maximum_of(self.maximum)

    def effective(self, text=None, **edits):
        """The scope an edited brief states and the live read of it, on the host it names, under the maximum's RULING."""
        text = text or lane(**{**self.base, **edits})
        scope = d.authority_scope(text, PATH)
        return scope, Live(text, host=scope["principal"], comments=[maximum_approval(self.document)])

    def refusal(self, **edits):
        scope, live = self.effective(**edits)
        with self.assertRaises(d.AuthorityRefused) as caught:
            live.verify(admitted_of(scope))
        self.assertEqual(caught.exception.code, "approval")
        return str(caught.exception)

    def test_the_same_assignment_runs_under_a_maximum_and_under_a_digest_only_approval(self):
        scope, live = self.effective()
        self.assertEqual(scope["digest"], self.maximum["digest"])
        self.assertEqual(live.verify(admitted_of(scope))["approval"], "banodoco/astrid-dev#4869/9001")
        # Every approval given before maximums existed names only the digest, and covers exactly that assignment.
        legacy = Live(lane(**self.base), comments=[approval(self.maximum)])
        self.assertEqual(legacy.verify(admitted_of(self.maximum))["digest"], self.maximum["digest"])

    def test_a_proven_zero_dollar_subset_needs_no_new_digest_approved(self):
        subsets = {
            "a narrower ceiling": dict(spend=PAID.replace("100000", "40000").replace("glm_ceiling=50", "glm_ceiling=10")),
            "a ceiling left pending": dict(spend=PAID.replace("glm_ceiling=50", "glm_ceiling=pending")),
            "fewer repositories": dict(repos="banodoco/astrid-dev"),
            "fewer actions": dict(actions="claim, reserve, spawn, push, pr, proof"),
            "another order of fewer plans": dict(plans="67 and 66"),
            "a route stated pending": dict(routes=XGLM.replace("S=native:gcp/google/gemini-4-neon@high", "S=pending")),
            "a narrower provider set": dict(routes=XGLM.replace("N=ember+deepseek-flash", "N=ember")),
        }
        for name, edits in subsets.items():
            with self.subTest(name):
                scope, live = self.effective(**edits)
                self.assertNotEqual(scope["digest"], self.maximum["digest"])  # another execution fingerprint ...
                self.assertEqual(live.verify(admitted_of(scope))["digest"], scope["digest"])  # ... under the same consent
        # A cap is within an unlimited maximum and within a larger one, never within a smaller one.
        one = lane(**self.base).replace("No cap on open writers and no cap on new starts per tick", "At most 1 open writers and 1 new starts per tick")
        for maximum in (scope_of(**self.base), d.authority_scope(lane(**self.base).replace(
                "No cap on open writers and no cap on new starts per tick", CAPPED), PATH)):
            self.document = maximum_of(maximum)
            scope, live = self.effective(text=one)
            self.assertEqual(live.verify(admitted_of(scope))["generation"], 1)

    def test_an_approved_transport_variant_is_equivalent_and_an_unlisted_one_is_not(self):
        route = {"transport": "native", "model": "aws/us.anthropic.claude-sonnet-5-5"}
        native = dict(spend=PAID.replace("glm_ceiling=50; ", ""), routes=ENVELOPE["routes"].replace("@default", "@high"))
        self.base = dict(spend=native["spend"], routes=ENVELOPE["routes"], plans=THREE_PLANS)
        self.document = maximum_of(scope_of(**self.base), route_choices={"X": [dict(route, effort="default"), dict(route, effort="high")]})
        scope, live = self.effective(**native)
        self.assertEqual(live.verify(admitted_of(scope))["digest"], scope["digest"])
        self.document = maximum_of(scope_of(**self.base))  # the owner listed no alternative
        self.assertRegex(self.refusal(**native), "route X .* is not an approved binding")

    def test_anything_beyond_the_maximum_is_denied(self):
        denied = {
            "a new repository": (dict(repos="banodoco/astrid-dev, banodoco/Steerable-Motion, banodoco/astrid-app"), "repos adds banodoco/astrid-app"),
            "a new plan": (dict(plans="66, 67, 68 and 69"), "plans adds 69"),
            "a new principal": (dict(principal="`ec2:i-0123456789abcdef0`"), "principal is 'ec2:i-0123456789abcdef0'"),
            "a new provider or trust boundary": (dict(routes=XGLM.replace("gcp/google/gemini-4-neon", "gcp/other/vendor-9")),
                                                 "route S .* is not an approved binding"),
            "a quality downgrade": (dict(routes=XGLM.replace("S=native:gcp/google/gemini-4-neon@high", "S=native:gcp/google/gemini-4-neon@default")),
                                    "route S .* is not an approved binding"),
            "a larger ceiling": (dict(spend=PAID.replace("glm_ceiling=50", "glm_ceiling=51")), "spend glm_ceiling 51 is above the approved 50"),
            "another ledger": (dict(spend=PAID.replace("ledger=shared", "ledger=other")), "ledger is 'other'"),
            "a named multi-repository card": (dict(exceptions="66/C-9"), "exceptions adds 66/C-9"),
            "a handover": (dict(generation="2"), "approves this lane, generation and envelope digest"),
            "a retry delegation": (dict(safe_retry="1"), "safe_retry is not approved"),
        }
        for name, (edits, why) in denied.items():
            with self.subTest(name):
                self.assertRegex(self.refusal(**edits), why)

    def test_a_raised_cap_is_denied(self):
        self.document = maximum_of(d.authority_scope(lane(**self.base).replace(
            "No cap on open writers and no cap on new starts per tick", CAPPED), PATH))
        self.assertRegex(self.refusal(), "cap None is above the approved 2")

    def test_enabling_what_the_maximum_left_pending_is_denied(self):
        self.base = dict(spend=PAID.replace("glm_ceiling=50", "glm_ceiling=pending"),
                         routes=XGLM.replace("S=native:gcp/google/gemini-4-neon@high", "S=pending"), plans=THREE_PLANS)
        self.document = maximum_of(scope_of(**self.base))
        self.assertRegex(self.refusal(spend=PAID), "spend glm_ceiling 50 is above the approved None")
        self.assertRegex(self.refusal(routes=XGLM), r"route S .* is not an approved binding")

    def test_a_maximum_must_be_readable_and_the_document_its_digest_names(self):
        scope, _ = self.effective()
        text = lane(**self.base)
        wrong = {"envelope_sha256": "0" * 64}
        for name, fields in {
            "a digest of another document": wrong,
            "not JSON": dict(wrong, maximum="{"),
            "not an object": dict(wrong, maximum="[]"),
            "no derived rights": dict(maximum=json.dumps({"envelope": self.document["envelope"], "derived": {}}),
                                      envelope_sha256=records.document_digest({"envelope": self.document["envelope"], "derived": {}})),
        }.items():
            with self.subTest(name):
                live = Live(text, comments=[maximum_approval(self.document, fields=fields)])
                with self.assertRaises(d.AuthorityRefused) as caught:
                    live.verify(admitted_of(scope))
                self.assertEqual(caught.exception.code, "approval")

    def test_a_digest_only_approval_never_covers_a_narrower_assignment_and_a_stop_or_hold_still_applies(self):
        narrow = dict(self.base, repos="banodoco/astrid-dev")
        scope = d.authority_scope(lane(**narrow), PATH)
        with self.assertRaisesRegex(d.AuthorityRefused, "approves this lane, generation and envelope digest"):
            Live(lane(**narrow), comments=[approval(self.maximum)]).verify(admitted_of(scope))
        scope, live = self.effective(**narrow)
        live.board.append(stop(9100))
        with self.assertRaises(d.AuthorityRefused) as caught:
            live.verify(admitted_of(scope))
        self.assertEqual(caught.exception.code, "stop")
        scope, live = self.effective(state="standby")
        with self.assertRaises(d.AuthorityRefused) as caught:
            live.verify(admitted_of(scope))
        self.assertEqual(caught.exception.code, "hold")

    def test_a_changed_effective_assignment_fences_only_a_pass_admitted_under_the_old_one(self):
        old, _ = self.effective(repos="banodoco/astrid-dev")
        scope, live = self.effective()
        with self.assertRaises(d.AuthorityRefused) as caught:
            live.verify(admitted_of(old))
        self.assertEqual(caught.exception.code, "changed")
        self.assertEqual(live.verify(admitted_of(scope))["digest"], scope["digest"])

    def test_safe_retry_is_a_stated_right_and_an_unstated_one_leaves_the_digest_alone(self):
        base = scope_of()["digest"]
        self.assertEqual(scope_of(safe_retry="none")["digest"], base)
        self.assertNotEqual(scope_of(safe_retry="1")["digest"], base)
        self.assertEqual(records.lane_authority(lane(safe_retry="1"))["envelope"]["safe_retry"], 1)
        self.assertIn("safe_retry: none, or 1", " ".join(records.lane_authority(lane(safe_retry="2"))["errors"]))
        self.assertEqual((scope_of(safe_retry="1")["safe_retry"], scope_of()["safe_retry"]), (1, 0))


class SafeRetryTests(unittest.TestCase):
    """One delegated, non-billable retry per card and generation: only for a cleanly released latest holder whose receipts
    show a verified, uncharged, reconciled death; spent once by an atomic create; never a second, charged or unknown one."""
    KEY = "125/RS1.18"
    PRIOR = "alpha-125-RS1.18-e1"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.scope = scope_of(safe_retry="1")
        self.permit = d.grant_from_scope(self.scope, dict(main="a" * 40, approvals={}))
        self.spec = replace_spec()
        self.ctx = SimpleNamespace(workspace=object(), number=3168)
        self.chain = [(self.PRIOR, 10)]
        self.open, self.closed, self.role, self.kind = None, set(), "orchestrator", "RELEASE"
        self.answer = "11"
        self.holder_named = None
        for name, value in (("_dev_open_reservation", lambda *_: self.open),
                            ("_dev_holder_reservations", lambda ctx, board, card, holder: [({"id": self.chain[-1][1]}, self.answer)]),
                            ("_dev_comments", lambda *_: []),
                            ("_dev_board_posts", lambda comments: [dict(id="11", kind=self.kind, sender="orch",
                                                                        body=f"RELEASE RS1.18 holder: {self.holder_named or self.chain[-1][0]}")]),
                            ("_dev_board_closures", lambda posts, number: self.closed),
                            ("_dev_release_role", lambda *_: self.role)):
            patcher = patch.object(d.dev, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.died()

    def job(self, holder=None, **over):
        return d.Job(self.spec, holder or self.chain[-1][0], "muse", "m", None, ("a",), **over)

    def died(self, holder=None, status="DIED", *, recovered=0, **fields):
        d.record(self.state, self.job(holder, recovery=recovered), status, **fields)

    def ledger(self, state="settled", charge=0, label=None):
        target = self.state / "spend" / "ledger.json"
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps({"attempts": {"a1": {"label": label or self.chain[-1][0], "state": state, "charge": charge,
                                                            "reserve": 5}}}))
        return str(target)

    def plan(self, **kw):
        return d.safe_retry_plan(self.permit, self.ctx, object(), self.KEY, self.chain, self.state, billable=False, **kw)

    def refused(self, why, **kw):
        with self.assertRaisesRegex(ValueError, r"previous attempt exists, parent must reconcile retry \(no safe retry: .*" + why):
            self.plan(**kw)

    def test_the_delegation_is_the_approved_assignments_and_an_absent_one_grants_nothing(self):
        self.assertEqual(self.permit["safe_retry"], 1)
        self.assertNotIn("safe_retry", d.grant_from_scope(scope_of(), dict(main="a" * 40, approvals={})))
        self.assertTrue(d.safe_retry_open(self.permit, self.state, self.KEY))
        self.assertFalse(d.safe_retry_open(dict(self.permit, safe_retry=0), self.state, self.KEY))
        self.assertFalse(d.safe_retry_open(None, self.state, self.KEY))

    def test_a_cleanly_released_and_reconciled_latest_holder_is_retried_once_as_a_retry_after_it(self):
        plan = self.plan()
        self.assertEqual((plan["prior"], plan["one_off"]), (self.PRIOR, {"retry_after": self.PRIOR}))
        self.assertEqual(plan["id"], f"safe-retry/alpha/1/{self.KEY}/{self.PRIOR}")
        self.assertIsNone(d.safe_retry_spent(self.state, plan["authority"], self.KEY))  # planning spends nothing
        self.died(ledger=self.ledger())
        self.assertEqual(self.plan()["prior"], self.PRIOR)  # a settled, uncharged ledger attempt is non-billable

    def test_the_board_must_show_the_latest_holder_cleanly_released(self):
        for name, attribute, value, why in (("held again", "open", "alpha-125-RS1.18-e2", "still holds"),
                                            ("no release", "answer", None, "has no RELEASE"),
                                            ("a release of another holder", "holder_named", "someone-else", "not answered by its own RELEASE"),
                                            ("not a release", "kind", "MERGED", "not answered by its own RELEASE"),
                                            ("a sender that may not release", "role", None, "releasing role"),
                                            ("a closed card", "closed", {"RS1.18"}, "already closed")):
            with self.subTest(name):
                before = getattr(self, attribute)
                setattr(self, attribute, value)
                self.refused(why)
                setattr(self, attribute, before)
        self.plan()  # each refusal above was that one change alone

    def test_the_journal_must_show_a_verified_uncharged_reconciled_death(self):
        cases = (("no receipt", lambda: (self.state / (self.PRIOR + ".json")).unlink(), "holds no receipt"),
                 ("an active receipt", lambda: self.died(status="RUNNING"), "receipt is RUNNING"),
                 ("another holder's active receipt", lambda: (self.died("alpha-125-RS1.18-e0", status="CLAIMED"), self.died()), "receipt is CLAIMED"),
                 ("a finished attempt with a proof", lambda: self.died(status="READY-PROOF"), "not one reconciled death"),
                 ("a head awaiting proof", lambda: self.died(head_sha="a" * 40), "left a head"),
                 ("unpushed work kept", lambda: self.died(worktree="/kept"), "left a head, kept work"),
                 ("a death already recovered once", lambda: self.died(recovered=1), "not one reconciled death"),
                 ("a reserved charge", lambda: self.died(ledger=self.ledger(state="reserved")), "unsettled charge"),
                 ("an uncertain charge", lambda: self.died(ledger=self.ledger(state="uncertain")), "unsettled charge"),
                 ("a settled charge", lambda: self.died(ledger=self.ledger(charge=0.25)), "was charged 0.25"),
                 ("an unreadable ledger", lambda: self.died(ledger=str(self.state / "missing.json")), "unreadable"))
        for name, change, why in cases:
            with self.subTest(name):
                for leftover in self.state.glob("*.json"):
                    leftover.unlink()
                self.died()
                change()
                self.refused(why)
        for leftover in self.state.glob("*.json"):
            leftover.unlink()
        self.died()
        self.chain.append(("alpha-125-RS1.18-e2", 12))  # the board's latest holder has no receipt of its own
        self.refused("latest receipt is")

    def test_a_route_that_spends_is_never_retried_automatically(self):
        with self.assertRaisesRegex(ValueError, "no safe retry: the retry's route spends"):
            d.safe_retry_plan(self.permit, self.ctx, object(), self.KEY, self.chain, self.state, billable=True)

    def test_two_concurrent_claimants_spend_one_retry_and_a_second_retry_of_the_card_is_refused(self):
        import threading
        plan = self.plan()
        barrier, spent, refused = threading.Barrier(8), [], []

        def claimant(number):
            barrier.wait()
            try:
                spent.append((number, d.consume_safe_retry(self.state, plan, f"alpha-125-RS1.18-e{number}")))
            except ValueError as error:
                refused.append(str(error))

        threads = [threading.Thread(target=claimant, args=(number,)) for number in range(2, 10)]
        [thread.start() for thread in threads]
        [thread.join() for thread in threads]
        self.assertEqual((len(spent), len(refused)), (1, 7), refused)
        self.assertTrue(all("already spent" in reason for reason in refused))
        recorded = d.safe_retry_spent(self.state, plan["authority"], self.KEY)
        self.assertEqual((recorded["prior"], recorded["holder"]), (self.PRIOR, f"alpha-125-RS1.18-e{spent[0][0]}"))
        # The next holder of the same card, cleanly released and reconciled too, is not retried again.
        self.chain.append((f"alpha-125-RS1.18-e{spent[0][0]}", 12))
        self.died(self.chain[-1][0])
        self.refused("safe retry of the card is spent")
        self.assertFalse(d.safe_retry_open(self.permit, self.state, self.KEY))
        # A new generation is a new delegation.
        successor = d.grant_from_scope(scope_of(safe_retry="1", generation="2"), dict(main="a" * 40, approvals={}))
        self.assertIsNone(d.safe_retry_spent(self.state, dict(lane="alpha", generation=2), self.KEY))
        self.assertEqual(successor["authority"]["generation"], 2)

    def test_an_unreadable_marker_and_a_crash_after_the_spend_leave_the_retry_spent_for_reconciliation(self):
        plan = self.plan()
        target = d.safe_retry_marker(self.state, plan["authority"], self.KEY)
        target.parent.mkdir(parents=True)
        target.write_text("")  # created, never written: a claimant died between the two
        self.refused("safe retry of the card is spent")
        with self.assertRaisesRegex(ValueError, "already spent"):
            d.consume_safe_retry(self.state, plan, "alpha-125-RS1.18-e2")

    def test_the_retry_is_spent_at_the_claim_and_given_back_only_when_nothing_was_claimed(self):
        plan = self.plan()
        retry = self.job("alpha-125-RS1.18-e2", safe_retry=plan, approval=plan["id"], one_off=plan["one_off"])
        with d.attempt_claim(self.state, retry):
            self.assertEqual(d.safe_retry_spent(self.state, plan["authority"], self.KEY)["holder"], retry.holder)
        self.assertIsNone(d.safe_retry_spent(self.state, plan["authority"], self.KEY))  # the pass claimed nothing
        with d.attempt_claim(self.state, retry) as owned:
            d.activate_attempt(self.state, owned)
            d.record(self.state, owned, "CLAIMED")
        self.assertEqual(d.safe_retry_spent(self.state, plan["authority"], self.KEY)["holder"], retry.holder)
        row = d.holder_receipt(self.state, retry)
        self.assertEqual((row["approval"], row["one_off"], plan["id"] in row["consumed"]), (plan["id"], {"retry_after": self.PRIOR}, True))
        # A later claimant of the same retry is refused before it owns the card.
        rival = self.job("alpha-125-RS1.18-e3", safe_retry=plan)
        with self.assertRaisesRegex(ValueError, "already spent"), d.attempt_claim(self.state, rival):
            self.fail("the retry was spent twice")
        self.assertEqual(d.safe_retry_spent(self.state, plan["authority"], self.KEY)["holder"], retry.holder)


if __name__ == "__main__":
    unittest.main()
