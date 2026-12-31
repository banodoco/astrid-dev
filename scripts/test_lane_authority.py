"""The non-expiring lane assignment: one canonical envelope in the brief, approved once by an authenticated
issuer, checked live at use. Everything is offline; GitHub, main, the board and the host identity are fakes."""
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

from otto.boards import BoardMessage, format_message

import auto_merge
import records
import task_dispatch as d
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
                                       approval="banodoco/astrid-dev#4869/9001", stopped_plans=[]))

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


if __name__ == "__main__":
    unittest.main()
