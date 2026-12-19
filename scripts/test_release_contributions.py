"""`release contributions`, `release contribution-request` and the Lead's CONTRIBUTION pulse flags.

The 2084 miscellaneous release contribution REQUEST (#2696 7484286673) sat unplaced for nine hours:
nothing listed contributions or said whose step was next. These cases derive each state from a synthetic Lead board and stubbed
GitHub reads."""
import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import release_contributions as bi

NOW = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
LEAD = "release-17-lead"


def post(id, minutes_ago, sender, kind, body, reply_to="none", message_id=""):
    head = (f"run: r\nmessage_id: {message_id or f'm-{id}'}\nfrom: {sender}\nfrom_session: s\nto: x\n"
            f"to_session: all\ntype: {kind}\nreply_to: {reply_to}")
    return bi.parse_post({"id": id, "created_at": (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                          "body": f"{head}\n\n{body}"})


def block(branch, sha="1a2b3c4d", repo="astrid-agent", issues="#3264 #3265", key="contribution"):
    return f"{key}: {repo} {branch} {sha} issues: {issues}"


class Stub:
    """GitHub reads: pushed branches, PRs into release/17/main per repository, finished CI."""

    def __init__(self, branches=(), pulls=None, finished=(), contained=()):
        self.branches, self.finished, self.in_main = set(branches), set(finished), set(contained)
        self.by_repo = pulls or {}

    def branch_exists(self, repo, branch):
        return (repo, branch) in self.branches

    def pulls(self, repo):
        return self.by_repo.get(repo, [])

    def pull(self, repo, number):
        return next((p for p in self.by_repo.get(repo, []) if p["number"] == number), None)

    def ci_finished(self, repo, sha):
        return (repo, sha) in self.finished

    def contained(self, repo, branch):
        return (repo, branch) in self.in_main


def pr(number, branch, state="open", merged=False, sha="feed01", body=""):
    return {"number": number, "state": "closed" if merged else state, "merged_at": "2026-12-08T10:00:00Z" if merged else None,
            "head": {"ref": branch, "sha": sha}, "base": {"ref": "release/17/main"}, "body": body}


def derive(posts, github):
    return bi.derive(sorted(posts, key=lambda p: (p.at, p.id)), 17, (LEAD,), github, NOW)


class ContributionStateTests(unittest.TestCase):
    def one(self, posts, github=None):
        found = derive(posts, github or Stub())
        self.assertEqual(len(found), 1)
        return found[0]

    def test_each_state_names_its_next_step_and_who_owes_it(self):
        ask = post(10, 300, "fix-session", "REQUEST", "Place this.\n\n" + block("release/17/topic"))
        ruling = post(11, 200, LEAD, "RULING", "Placed in Release 17.", reply_to="m-10")
        branch = ("astrid-agent", "release/17/topic")
        cases = [
            ("requested", [ask], Stub(), "Lead"),
            ("placed", [ask, ruling], Stub(), "lead (fixes lane)"),
            ("pushed", [ask, ruling], Stub([branch]), "lead (fixes lane)"),
            ("PR open", [ask, ruling], Stub([branch], {"astrid-agent": [pr(5, "release/17/topic")]}),
             "lead (fixes lane)"),
            ("PR open", [ask, ruling], Stub([branch], {"astrid-agent": [pr(5, "release/17/topic")]},
                                             [("astrid-agent", "feed01")]), "Lead"),
            # A squash merge closes the PR with merged_at set: landed.
            ("landed", [ask, ruling], Stub([branch], {"astrid-agent": [pr(5, "release/17/topic", merged=True)]}), "-"),
        ]
        for state, posts, github, owner in cases:
            with self.subTest(state=state, owner=owner):
                request = self.one(posts, github)
                self.assertEqual((request.state, request.owner), (state, owner))
        self.assertEqual(self.one([ask], Stub()).issues, ["3264", "3265"])

    def test_an_ack_is_not_a_ruling_and_a_lead_status_reply_is(self):
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic"))
        self.assertEqual(self.one([ask, post(11, 200, LEAD, "ACK", "read", reply_to="m-10")]).state, "requested")
        self.assertEqual(self.one([ask, post(11, 200, LEAD, "STATUS", "placed", reply_to="10")]).state, "placed")

    def test_another_sessions_reply_does_not_place_it(self):
        # Plan 122's manager answered the 2084 REQUEST; the Lead had not ruled.
        ask = post(10, 300, "2084-frictions-bring-in", "REQUEST", block("release/17/2084-frictions"))
        other = post(11, 200, "r17-p122-manager", "ANSWER", "I take #3274", reply_to="m-10")
        self.assertEqual(self.one([ask, other]).state, "requested")

    def test_declined_carried_and_handed_to_a_plan(self):
        ask = post(10, 300, "fix-session", "REQUEST", "Release contribution request.\n\n" + block("release/17/topic"))
        self.assertEqual(self.one([ask, post(11, 100, LEAD, "RULING", "DECLINED: an idea, not a fix", reply_to="m-10")]).state,
                         "declined")
        self.assertEqual(self.one([ask, post(11, 100, LEAD, "RULING", "CARRIED to Release 18", reply_to="m-10")]).state,
                         "carried to Release 18")
        prose = post(20, 300, "app-intro-mockup", "REQUEST", "Bring-in request: #3292 and #3294 for Plan 122.")
        handed = post(21, 200, LEAD, "RULING", "These belong to Plan 122, so its manager decides. Hand them to r17-p122-manager.",
                      reply_to="m-20")
        request = self.one([prose, handed])
        self.assertEqual((request.state, request.owner), ("handed to Plan 122", "orchestrator"))

    def test_a_request_written_before_the_rename_is_still_read(self):
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic", key="bring-in"))
        self.assertEqual(self.one([ask]).branches, {("astrid-agent", "release/17/topic"): "1a2b3c4d"})

    def test_a_legacy_prose_request_is_read_and_a_lanes_own_request_is_not_a_contribution(self):
        legacy = post(10, 300, "app-intro-mockup", "REQUEST",
                      "Bring-in request ([bring-in workstream](bring-in.md)): fixes.\n"
                      "- #3288: shots. App `release/17/shots-panel`.\n"
                      "- #3290: chat. Agent and App `release/17/acp-dev-local`.\n"
                      "Lands on `release/17/main`.")
        lane = post(11, 290, "r17-p122-manager", "REQUEST", "REQUEST: place the 2084 bring-in items #3274 in Plan 122")
        ruling = post(12, 200, LEAD, "RULING", "Placed.", reply_to="m-10")
        pulls = {"astrid-app": [pr(438, "release/17/shots-panel", merged=True), pr(440, "release/17/acp-dev-local", merged=True)],
                 "astrid-agent": [pr(755, "release/17/acp-dev-local", merged=True)]}
        pushed = [("astrid-app", "release/17/shots-panel"), ("astrid-app", "release/17/acp-dev-local"),
                  ("astrid-agent", "release/17/acp-dev-local")]
        request = self.one([legacy, lane, ruling], Stub(pushed, pulls))
        self.assertEqual(set(request.branches), set(pushed))
        self.assertEqual(request.state, "landed")

    def test_a_branch_already_in_the_release_main_has_landed_and_one_with_its_own_commits_has_not(self):
        # The 2084 bring-in (#2696 7484286673) read "pushed" after agent#760 and runtime#158 merged: its
        # session and helper branches were already in release/17/main, and one docs branch had a commit of its own.
        ask = post(7484286673, 300, "2084-frictions-bring-in", "REQUEST", block("release/17/2084-frictions"))
        ruling = post(11, 200, LEAD, "ANSWER", "Placed.", reply_to="7484286673")
        helper = post(12, 190, "2084-frictions-bring-in", "STATUS", block("release/17/docs-2084-frictions") + "\n"
                      + block("claude/nifty-lamport-1fbr9h"))
        pulls = {"astrid-agent": [pr(760, "release/17/2084-frictions", merged=True),
                                  pr(759, "claude/nifty-lamport-1fbr9h", state="closed")]}
        pushed = [("astrid-agent", b) for b in ("release/17/2084-frictions", "claude/nifty-lamport-1fbr9h",
                                                "release/17/docs-2084-frictions")]
        request = self.one([ask, ruling, helper], Stub(pushed, pulls, contained=[pushed[1]]))
        self.assertEqual(request.state, "pushed")
        self.assertIn("not yet landed: astrid-agent release/17/docs-2084-frictions)", request.next_action)
        self.assertNotIn("nifty-lamport", request.next_action)
        request = self.one([ask, ruling, helper], Stub(pushed, pulls, contained=pushed[1:]))
        self.assertEqual(request.state, "landed")

    def test_a_merged_replacement_pr_lands_the_original_branch_it_names(self):
        # agent#769 closed unmerged; its replacement agent#771 squash-merged the same 2084 docs
        # change from a forward-merged branch, so commit containment cannot see the original head.
        original = "release/17/docs-2084-frictions"
        replacement = "release/17/docs-2084-frictions-fm"
        ask = post(7484286673, 300, "2084-frictions-bring-in", "REQUEST", block(original))
        ruling = post(11, 200, LEAD, "ANSWER", "Placed.", reply_to="7484286673")
        body = f"Carries the existing contribution on `{original}` (commit ee928f10). Replaces #769."
        pulls = {"astrid-agent": [pr(769, original, state="closed", body=body),
                                  pr(771, replacement, merged=True, body=body)]}
        pushed = [("astrid-agent", original), ("astrid-agent", replacement)]
        request = self.one([ask, ruling], Stub(pushed, pulls))
        self.assertEqual((request.state, request.next_action, request.owner), ("landed", "none", "-"))
        self.assertIn(("astrid-agent", original), request.contained)
        self.assertIn(("astrid-agent", 771), request.prs)
        rendered = "\n".join(bi.render([request], NOW))
        self.assertIn(f"{original} 1a2b3c4d: in the release main branch", rendered)
        self.assertIn("astrid-agent#771 -> release/17/main: merged", rendered)

    def test_a_topic_only_ruling_closes_the_remaining_branch_when_the_rest_landed(self):
        # #2696 comment 7559573691: agent#760 landed the request's work and the Lead ruled the remaining
        # docs branch a topic branch only. The reader called it "pushed" and asked for another PR.
        ask = post(7484286673, 300, "2084-frictions-bring-in", "REQUEST",
                   block("release/17/2084-frictions") + "\n" + block("release/17/docs-2084-frictions"))
        ruling = post(11, 200, LEAD, "RULING",
                      "Open no PR and add no Branches row for this branch; preserve it as a topic branch only. "
                      "The rest of REQUEST 7484286673 landed through the combined trees.", reply_to="7484286673")
        pulls = {"astrid-agent": [pr(760, "release/17/2084-frictions", merged=True)]}
        pushed = [("astrid-agent", "release/17/2084-frictions"), ("astrid-agent", "release/17/docs-2084-frictions")]
        request = self.one([ask, ruling], Stub(pushed, pulls))
        self.assertEqual((request.state, request.next_action, request.owner), ("landed (remainder declined)", "none", "-"))
        self.assertIn("REQUEST 7484286673: landed (remainder declined); next: none (-)", "\n".join(bi.render([request], NOW)))

    def test_a_pr_that_names_the_request_is_its_pr_even_from_another_branch(self):
        ask = post(7484286673, 300, "2084-frictions-bring-in", "REQUEST", block("release/17/2084-frictions"))
        ruling = post(11, 200, LEAD, "ANSWER", "Placed.", reply_to="7484286673")
        pulls = {"astrid-agent": [pr(760, "claude/nifty-lamport-1fbr9h", body="Bring-in REQUEST #2696 7484286673")]}
        request = self.one([ask, ruling], Stub([("astrid-agent", "claude/nifty-lamport-1fbr9h")], pulls))
        self.assertEqual(request.state, "PR open")
        self.assertIn(("astrid-agent", 760), request.prs)

    def test_a_vibecomfy_contribution_tracks_its_pr_into_the_release(self):
        # VibeComfy ships with the release through its pin, so its contributions are tracked like the
        # product repositories': a `contribution:` block line and a PR (VibeComfy #241) into
        # release/17/main. VibeComfy was missing from REPOSITORIES, so its PR was silently dropped.
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic", repo="VibeComfy"))
        ruling = post(11, 200, LEAD, "RULING", "Placed.", reply_to="m-10")
        branch = ("VibeComfy", "release/17/topic")
        request = self.one([ask, ruling], Stub([branch], {"VibeComfy": [pr(241, "release/17/topic")]}))
        self.assertEqual(set(request.branches), {branch})
        self.assertEqual(request.unknown, set())
        self.assertEqual((request.state, request.owner), ("PR open", "lead (fixes lane)"))
        self.assertIn(("VibeComfy", 241), request.prs)
        rendered = "\n".join(bi.render([request], NOW))
        self.assertIn("VibeComfy release/17/topic 1a2b3c4d: pushed, no Branches row", rendered)
        self.assertIn("VibeComfy#241 -> release/17/main: open", rendered)

    def test_a_vibecomfy_pr_link_and_prose_name_read_as_the_same_repository(self):
        # `banodoco/VibeComfy/pull/241` and the prose "VibeComfy `release/17/topic`" both name the
        # repository, spelled as REPOSITORIES spells it, so the PR is looked for in VibeComfy.
        ask = post(10, 300, "fix-session", "REQUEST",
                   "Release contribution: VibeComfy `release/17/topic`, PR banodoco/VibeComfy/pull/241.")
        request = self.one([ask], Stub([("VibeComfy", "release/17/topic")],
                                       {"VibeComfy": [pr(241, "release/17/topic")]}))
        self.assertIn(("VibeComfy", "release/17/topic"), request.branches)
        self.assertIn(("VibeComfy", 241), request.prs)

    def test_an_unknown_repository_is_reported_loudly_never_silently_dropped(self):
        # astrid-pinokio is a workspace repository this script does not track. A contribution naming it
        # is reported in the list and flagged for the Lead, and its branch is still shown, not dropped.
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic", repo="astrid-pinokio"))
        request = self.one([ask])
        self.assertEqual(request.unknown, {"astrid-pinokio"})
        self.assertIn(("astrid-pinokio", "release/17/topic"), request.branches)
        self.assertIn("  UNKNOWN REPOSITORY astrid-pinokio: not one of astrid-agent, astrid-runtime, "
                      "astrid-app, VibeComfy; its PRs are not looked for (add it to release_contributions.py)",
                      "\n".join(bi.render([request], NOW)))
        self.assertEqual(bi.flags([request], NOW),
                         ["CONTRIBUTION UNPLACED: fix-session REQUEST 10, 5.0 h with no Lead ruling",
                          "CONTRIBUTION UNKNOWN REPOSITORY: astrid-pinokio (REQUEST 10) is not one of "
                          "astrid-agent, astrid-runtime, astrid-app, VibeComfy; its PRs are not looked for"])

    def test_a_direct_pr_into_the_release_carrying_the_block_is_the_requests_pr(self):
        # The landing pull request may be opened from a fresh integration branch, not from the branch
        # the REQUEST recorded; its own `contribution:` block is then the only link back to the request.
        ask = post(7484286673, 300, "fix-session", "REQUEST", block("release/17/topic"))
        ruling = post(11, 200, LEAD, "RULING", "Placed.", reply_to="7484286673")
        pulls = {"astrid-agent": [pr(770, "release/17/integrate-topic",
                                     body="Integrates the contribution.\n\n" + block("release/17/topic"))]}
        request = self.one([ask, ruling], Stub([("astrid-agent", "release/17/integrate-topic")], pulls))
        self.assertEqual((request.state, request.owner), ("PR open", "lead (fixes lane)"))
        self.assertIn(("astrid-agent", 770), request.prs)

    def test_only_landed_carried_declined_or_handed_requests_are_resolved(self):
        # `unresolved()` is the publish gate's rule: everything else still owes the release a step.
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic"))
        request = bi.read_request(ask, 17)
        for state, expected in (("requested", False), ("placed", False), ("pushed", False),
                                ("PR open", False), ("pushed (part handed to Plan 122)", False),
                                ("landed", True), ("landed (remainder declined)", True),
                                ("carried to Release 18", True), ("declined", True),
                                ("handed to Plan 122", True)):
            with self.subTest(state=state):
                request.state = state
                self.assertEqual(bi.resolved(request), expected)

    def test_a_request_that_names_an_unknown_repository_is_never_resolved(self):
        # Its pull requests are never looked for, so the release cannot claim it landed: it stays
        # unresolved until the repository is added to REPOSITORIES or the block is fixed.
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic", repo="astrid-pinokio"))
        request = self.one([ask, post(11, 200, LEAD, "RULING", "Placed.", reply_to="m-10")])
        self.assertEqual(request.state, "placed")
        self.assertFalse(bi.resolved(request))
        with patch("release_contributions.collect", return_value=[request]):
            self.assertEqual(bi.unresolved(17), [request])

    def test_unresolved_lists_every_request_the_release_still_owes(self):
        ask = post(10, 300, "fix-session", "REQUEST", block("release/17/topic"))
        ruling = post(11, 200, LEAD, "RULING", "Placed.", reply_to="m-10")
        landed = post(12, 200, "fix-landed", "REQUEST", block("release/17/landed"))
        landed_ruling = post(13, 100, LEAD, "RULING", "Placed.", reply_to="m-12")
        declined = post(14, 200, "fix-declined", "REQUEST", block("release/17/no"))
        declined_ruling = post(15, 100, LEAD, "RULING", "DECLINED: an idea, not a fix", reply_to="m-14")
        github = Stub([("astrid-agent", "release/17/landed")],
                      {"astrid-agent": [pr(7, "release/17/landed", merged=True)]})
        requests = derive([ask, ruling, landed, landed_ruling, declined, declined_ruling], github)
        self.assertEqual(sorted(r.state for r in requests), ["declined", "landed", "placed"])
        with patch("release_contributions.collect", return_value=requests):
            self.assertEqual([r.post.id for r in bi.unresolved(17)], [10])

    def test_a_handed_request_is_the_plans_and_not_the_releases(self):
        prose = post(20, 300, "app-intro-mockup", "REQUEST", "Bring-in request: #3292 and #3294 for Plan 122.")
        handed = post(21, 200, LEAD, "RULING", "These belong to Plan 122, so its manager decides. Hand them to r17-p122-manager.",
                      reply_to="m-20")
        request = self.one([prose, handed])
        self.assertEqual((request.state, request.owner), ("handed to Plan 122", "orchestrator"))
        self.assertTrue(bi.resolved(request))

    def test_lead_flags_unplaced_after_an_hour_and_ready_when_ci_finished(self):
        early = post(10, 50, "fix-a", "REQUEST", block("release/17/a"))
        late = post(11, 120, "fix-b", "REQUEST", block("release/17/b"))
        placed = post(12, 100, "fix-c", "REQUEST", block("release/17/c"))
        ruling = post(13, 90, LEAD, "RULING", "Placed.", reply_to="m-12")
        github = Stub([("astrid-agent", "release/17/c")], {"astrid-agent": [pr(9, "release/17/c")]}, [("astrid-agent", "feed01")])
        flags = bi.flags(derive([early, late, placed, ruling], github), NOW)
        self.assertEqual(flags, ["CONTRIBUTION UNPLACED: fix-b REQUEST 11, 2.0 h with no Lead ruling",
                                 "CONTRIBUTION READY: astrid-agent#9 (REQUEST 12) CI finished; run the by-id gate"])

    def test_pulse_shows_the_lead_flags_at_release_level(self):
        from task_flow import render_pulse
        text = "\n".join(render_pulse([], NOW, 3, cap=9, lead_flags=["CONTRIBUTION UNPLACED: x REQUEST 1, 2.0 h"]))
        self.assertIn("  FLAG Lead: CONTRIBUTION UNPLACED: x REQUEST 1, 2.0 h", text)


class ContributionRequestTests(unittest.TestCase):
    def test_the_request_carries_one_block_line_per_branch(self):
        body = bi.request_body(17, ["astrid-agent:release/17/topic:1a2b3c4d:#3264,#3265",
                                    "runtime:release/17/topic:abcdef0:3267"], "Proof: red then green.")
        self.assertIn("contribution: astrid-agent release/17/topic 1a2b3c4d issues: #3264 #3265\n"
                      "contribution: astrid-runtime release/17/topic abcdef0 issues: #3267\n\nProof: red then green.", body)
        self.assertEqual([m[1] for m in bi.BLOCK.findall(body)], ["release/17/topic", "release/17/topic"])
        for bad, why in (("astrid-agent:claude/x:1a2b3c4:#1", "release/17/<topic>"), ("astrid-agent:release/17/x:zz:#1", "SHA"),
                         ("astrid-agent:release/17/x:1a2b3c4:", "names no issue"), ("other:release/17/x:1a2b3c4:#1", "unknown")):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, why):
                bi.request_body(17, [bad], "x")

    def test_the_command_posts_a_mailbox_request_to_the_lead(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            text = Path(folder) / "body.md"
            text.write_text("Proof: red then green. Label: release:17.", encoding="utf-8")
            identity = {"name": "fix-session", "session": "session_x", "run": "release-17"}
            out = io.StringIO()
            with patch("boards.load_identity", return_value=identity), patch.object(bi, "lead_board", return_value=2696), \
                    patch("boards.create_comment", return_value=99) as create, redirect_stdout(out):
                code = bi.main_request(Path(folder), ["17", "--branch", "astrid-agent:release/17/topic:1a2b3c4d:#3264",
                                                      "--body", str(text), "--as", "fix-session"])
        self.assertEqual(code, 0)
        board, body = create.call_args[0]
        self.assertEqual(board, 2696)
        self.assertIn("from: fix-session\n", body)
        self.assertIn("to: release-17-lead\n", body)
        self.assertIn("type: REQUEST\n", body)
        self.assertIn("contribution: astrid-agent release/17/topic 1a2b3c4d issues: #3264", body)
        self.assertTrue(bi.is_contribution(bi.parse_post({"id": 1, "created_at": "2026-12-08T10:00:00Z", "body": body})))


if __name__ == "__main__":
    unittest.main()
