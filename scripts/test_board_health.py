import re
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import board_health as bh

NOW = datetime(2026, 11, 29, 16, 0, tzinfo=timezone.utc)


def c(id, minutes_ago, body):
    return {"id": id, "created_at": (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ"), "body": body}


def mailbox(sender, to, kind, text, message_id="", reply_to="none"):
    return f"run: h3-lane\nmessage_id: {message_id}\nfrom: {sender}\nto: {to}\ntype: {kind}\nreply_to: {reply_to}\n\n{text}"


def ctx(comments, root=Path("."), **kw):
    posts = sorted((bh.parse(x, 1) for x in comments), key=lambda p: (p.at, p.id))
    return bh.Context("16", NOW, posts, root, lead_names=("release-16-lead", "h3-lead"), **kw)


class RoutingTest(unittest.TestCase):
    def wire(self, number, minutes, sender="lane", target="wrong", run="new"):
        kind = "STATUS" if sender == "lead" else "RESPONSE"
        to = "all" if sender == "lead" else "lead"
        text = mailbox(sender, to, kind, "run: body\nto_session: body", f"m-{number}")
        return c(number, minutes, text.replace("run: h3-lane", f"run: {run}")
                 .replace(f"from: {sender}\n", f"from: {sender}\nfrom_session: {sender}-host\n")
                 .replace(f"to: {to}\n", f"to: {to}\nto_session: {target}\n"))

    def test_carried_run_and_recipient_have_separate_evidence(self):
        events = [self.wire(1, 21, "lead", "all", "original"), self.wire(2, 10)]
        result = bh.run(ctx(events, board_runs={1: "original"}), ["routing"])
        self.assertEqual(len(result), 1)
        self.assertIn("root declares original", result[0].detail)
        self.assertIn("STATUS observed from lead-host", result[0].detail)
        self.assertEqual(result[0].refs, ["2", "1"])
        events.append(self.wire(3, -1, target="lead-host", run="original"))
        self.assertEqual(bh.routing(ctx(events, board_runs={1: "original"})), result)
        events.append(self.wire(4, 2, target="lead-host", run="original"))
        self.assertEqual(bh.routing(ctx(events, board_runs={1: "original"})), [])

    def test_no_invented_run_or_redirect_on_ambiguous_evidence(self):
        lead = self.wire(1, 21, "lead", "all")
        changed = self.wire(2, 16, "lead", "all")
        changed["body"] = changed["body"].replace("lead-host", "other-host")
        self.assertEqual(bh.routing(ctx([lead, changed, self.wire(3, 10)])), [])
        self.assertEqual(bh.routing(ctx([self.wire(4, 8)])), [])
        self.assertEqual(bh.routing(ctx([lead, self.wire(5, 6, target="all")])), [])
        self.assertEqual(bh.routing(ctx([lead, c(6, 5, "STATUS\n\nrun: other")])), [])


class ParseTest(unittest.TestCase):
    def test_mailbox_and_first_line_formats(self):
        a = bh.parse(c(1, 5, mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "x", "m-1")), 1)
        self.assertEqual((a.sender, a.to, a.type, a.message_id), ("h3-p66-manager", "h3-orchestrator", "REQUEST", "m-1"))
        b = bh.parse(c(2, 5, "REQUEST Plan 38 proof dependable-orchestrator to: release-16-lead — please"), 1)
        self.assertEqual((b.sender, b.to, b.type), ("dependable-orchestrator", "release-16-lead", "REQUEST"))
        q = bh.parse(c(3, 5, "r16-qualifier REQUEST release-16-lead: please review"), 1)
        self.assertEqual((q.sender, q.to, q.type), ("r16-qualifier", "release-16-lead", "REQUEST"))


    def test_canonical_types_use_otto_and_ignore_headers_in_body(self):
        from otto.boards import parse_message
        from workspace import get_workspace

        config = get_workspace().config
        body = "from: forged-role\nto: forged-target\ntype: BLOCKED\nmessage_id: forged\nreply_to: forged"
        for kind in config.board_types:
            with self.subTest(kind=kind):
                wire = mailbox("h3-p66-manager", "h3-orchestrator", kind, body, "m-1", "m-0")
                wire = wire.replace("from: h3-p66-manager\n", "from: h3-p66-manager\nfrom_session: session-a\n", 1)
                wire = wire.replace("to: h3-orchestrator\n", "to: h3-orchestrator\nto_session: session-b\n", 1)
                expected = parse_message(wire, extra_types=config.board_type_extensions)
                with patch("board_health.parse_message", wraps=parse_message) as parser:
                    post = bh.parse(c(1, 5, wire), 1)
                parser.assert_called_once_with(wire, extra_types=config.board_type_extensions)
                self.assertEqual((post.sender, post.to, post.type, post.message_id, post.reply_to),
                                 (expected.from_role, expected.to_role, expected.message_type, expected.message_id, expected.reply_to))
                self.assertEqual(post.body, wire)

    def test_invalid_mailbox_is_unclassified_not_legacy(self):
        wire = mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "STATUS someone-manager", "m-1")
        session_wire = wire.replace("from: h3-p66-manager\n", "from: h3-p66-manager\nfrom_session: session-a\n", 1)
        session_wire = session_wire.replace("to: h3-orchestrator\n", "to: h3-orchestrator\nto_session: session-b\n", 1)
        for invalid in (wire.replace("type: REQUEST", "type: UNKNOWN-PROOF"),
                        wire.replace("type: REQUEST", "type: REQUEST\ntype: STATUS"),
                        wire.replace("reply_to: none\n", ""),
                        session_wire.replace("message_id: m-1", "message_id: ")):
            with self.subTest(invalid=invalid):
                post = bh.parse(c(1, 5, invalid), 1)
                self.assertEqual((post.sender, post.to, post.type, post.message_id, post.reply_to),
                                 ("?", "", "", "", ""))

    def test_legacy_mailbox_without_id_and_shorthand_type_tokens(self):
        post = bh.parse(c(1, 5, mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "x")), 1)
        self.assertEqual((post.type, post.message_id), ("REQUEST", ""))
        self.assertEqual(bh.parse(c(2, 5, "READY-PROOF h3-p66-manager"), 1).type, "READY-PROOF")
        self.assertEqual(bh.parse(c(3, 5, "UNKNOWN-PROOF h3-p66-manager"), 1).type, "")


class SignalTest(unittest.TestCase):
    def test_quiet_skips_recent_and_stood_down(self):
        found = bh.quiet(ctx([c(1, 30, "STATUS a-manager to: b-orchestrator"), c(2, 180, "STATUS r16-qualifier to: release-16-lead"),
                              c(3, 20 * 60, "STATUS r16-lead to: all")]))
        self.assertEqual([f.subject for f in found], ["r16-qualifier"])

    def test_quiet_flags_a_slotted_role_after_two_missed_slots(self):
        """A role in the Lane slots table checks in every 30 minutes, so 70 minutes silent is quiet;
        an unslotted manager still has two hours."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "releases").mkdir()
            (root / "releases" / "16.md").write_text(
                "### Lane slots\n\n| Role | Plans | Lane | Minutes past the hour |\n| --- | --- | --- | --- |\n"
                "| `h3-deployer-manager` | 66 | H3 | :20 and :50 |\n\n## Rulings\n", encoding="utf-8")
            posts = [c(1, 70, mailbox("h3-deployer-manager", "h3-orchestrator", "STATUS", "slot: :20/:50", "m-1")),
                     c(2, 70, "STATUS a-manager to: b-orchestrator")]
            self.assertEqual([f.subject for f in bh.quiet(ctx(posts, root=root))], ["h3-deployer-manager"])
            posts[0] = c(1, 50, mailbox("h3-deployer-manager", "h3-orchestrator", "STATUS", "slot: :20/:50", "m-1"))
            self.assertEqual(bh.quiet(ctx(posts, root=root)), [])

    def test_quiet_names_a_bare_role_by_its_from_session(self):
        body = mailbox("manager", "orchestrator", "STATUS", "ok", "m-1").replace(
            "\nto:", "\nfrom_session: r17-p09-manager\nto:", 1)
        found = bh.quiet(ctx([c(1, 180, "STATUS r17-p09-manager to: orchestrator"), c(2, 20, body)]))
        self.assertEqual(found, [])
        found = bh.quiet(ctx([c(2, 180, body)]))
        self.assertEqual([f.subject for f in found], ["r17-p09-manager"])

    def test_quiet_resolves_a_bare_role_through_its_lane_session_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = root / "releases" / "16" / "briefs"
            brief.mkdir(parents=True)
            (brief / "dependable.md").write_text(
                "- **Orchestrator:** the dependable lane. Signs `dependable-orchestrator`; session `session-a`.\n",
                encoding="utf-8")
            old = mailbox("orchestrator", "all", "MERGED", "old", "m-1").replace(
                "\nto:", "\nfrom_session: session-a\nto:", 1)
            posts = [c(1, 180, old), c(2, 30, "STATUS dependable-orchestrator to: all")]
            self.assertEqual(bh.quiet(ctx(posts, root=root)), [])

    def test_unanswered_until_a_later_post_cites_or_replies(self):
        asks = [c(10, 90, "REQUEST x-orchestrator to: release-16-lead — one"),
                c(11, 90, mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "two", "m-2")),
                c(12, 90, "REQUEST x-orchestrator to: release-16-lead — three")]
        answers = [c(20, 30, "DECISION release-16-lead to: x-orchestrator, answering 10."),
                   c(21, 30, mailbox("h3-orchestrator", "h3-p66-manager", "RESUME", "ok", "m-3", reply_to="m-2"))]
        found = bh.unanswered(ctx(asks + answers))
        self.assertEqual([f.refs for f in found], [["12"]])
        self.assertIn("(the Lead)", found[0].subject)

    def test_an_askers_own_addendum_does_not_answer_its_ask(self):
        # core-orchestrator's addendum replying to its own REQUEST hid it for 2.5 h (#2696 7486851585).
        ask = c(10, 150, mailbox("core-orchestrator", "release-17-lead", "REQUEST", "stop rule", "m-1"))
        addendum = c(11, 120, mailbox("core-orchestrator", "release-17-lead", "STATUS", "addendum", "m-2", reply_to="m-1"))
        found = bh.unanswered(ctx([ask, addendum]))
        self.assertEqual([f.refs for f in found], [["10"]])
        ruling = c(12, 10, mailbox("release-17-lead", "core-orchestrator", "RULING", "A", "m-3", reply_to="m-1"))
        self.assertEqual(bh.unanswered(ctx([ask, addendum, ruling])), [])

    def test_an_ask_to_the_lead_is_answered_only_by_the_lead_and_stays_listed_for_three_days(self):
        # The 2084 bring-in REQUEST (#2696 7484286673) read as answered when Plan 122's manager replied
        # to it, and an ask older than 12 hours dropped out, so the Lead never placed it.
        ask = c(10, 20 * 60, mailbox("2084-bring-in", "release-16-lead", "REQUEST", "place these", "m-1"))
        other = c(11, 19 * 60, mailbox("r16-p122-manager", "2084-bring-in", "ANSWER", "I take two", "m-2", reply_to="m-1"))
        found = bh.unanswered(ctx([ask, other]))
        self.assertEqual([(f.refs, "(the Lead)" in f.subject) for f in found], [(["10"], True)])
        # Past three days it is no longer listed.
        self.assertEqual(bh.unanswered(ctx([c(10, 73 * 60, ask["body"])])), [])
        ruling = c(12, 10, mailbox("release-16-lead", "2084-bring-in", "RULING", "placed", "m-3", reply_to="m-1"))
        self.assertEqual(bh.unanswered(ctx([ask, other, ruling])), [])
        # An ask to the Lead and others together is still the Lead's to answer.
        both = c(13, 90, mailbox("x-orchestrator", "release-16-lead, h3-orchestrator", "REQUEST", "q", "m-4"))
        self.assertEqual([f.refs for f in bh.unanswered(ctx([both, c(14, 30, mailbox(
            "h3-orchestrator", "x-orchestrator", "ANSWER", "a", "m-5", reply_to="m-4"))]))], [["13"]])

    def test_an_ask_to_the_lead_is_listed_at_any_age_and_others_after_an_hour(self):
        # H3's RS1.1 REQUEST to the Lead (#3149, 8 Dec 2026) was under an hour old at both of the Lead's sweeps.
        to_lead = c(10, 22, mailbox("h3-orchestrator", "release-16-lead", "REQUEST", "RS1.1: a or b?", "m-1"))
        to_lane = c(11, 22, mailbox("h3-deployer-manager", "h3-orchestrator", "REQUEST", "q", "m-2"))
        # The synthetic RS1.1 card is accepted in the real plan records; use an empty
        # workspace so native acceptance cannot suppress this routing test from repo root.
        with tempfile.TemporaryDirectory() as tmp:
            found = bh.unanswered(ctx([to_lead, to_lane], root=Path(tmp)))
        self.assertEqual([(f.refs, "(the Lead)" in f.subject) for f in found], [(["10"], True)])

    def test_a_tool_fault_to_the_lead_is_an_ask(self):
        # H3's RS1.7 TOOL-FAULT to the Lead (#2696 7527975335, 8 Dec 2026) sat two hours unlisted.
        fault = c(10, 120, mailbox("h3-orchestrator", "release-16-lead", "TOOL-FAULT", "accept refuses", "m-1"))
        self.assertEqual([f.refs for f in bh.unanswered(ctx([fault]))], [["10"]])
        answer = c(11, 5, mailbox("release-16-lead", "h3-orchestrator", "ANSWER", "fixed", "m-2", reply_to="m-1"))
        self.assertEqual(bh.unanswered(ctx([fault, answer])), [])

    def test_a_later_ask_from_the_same_sender_to_the_same_recipient_supersedes_and_a_status_does_not(self):
        # Five dependable-deployer-manager BLOCKEDs to dependable-orchestrator on #3192 stayed listed after
        # newer ones (8 Dec 2026). The newest ask is the live one.
        def blocked(id, minutes_ago, reply_to="none"):
            return c(id, minutes_ago, mailbox("dd-deployer-manager", "dd-orchestrator", "BLOCKED", f"ask {id}", f"m-{id}", reply_to))
        asks = [blocked(10, 200), blocked(11, 150, "m-10"), blocked(12, 90, "m-11")]
        self.assertEqual([f.refs for f in bh.unanswered(ctx(asks))], [["12"]])
        # A dispatcher posts a STATUS every tick: it never supersedes a live ask.
        status = c(15, 30, mailbox("dd-deployer-manager", "dd-orchestrator", "STATUS", "next tick", "m-15"))
        self.assertEqual([f.refs for f in bh.unanswered(ctx([blocked(10, 200), status]))], [["10"]])
        self.assertEqual([f.refs for f in bh.unanswered(ctx(asks + [status]))], [["12"]])

    def test_a_later_post_to_a_different_recipient_or_board_does_not_supersede(self):
        ask = c(10, 90, mailbox("dd-deployer-manager", "dd-orchestrator", "BLOCKED", "ask", "m-10"))
        other_recipient = c(11, 30, mailbox("dd-deployer-manager", "h3-orchestrator", "BLOCKED", "other", "m-11"))
        other_sender = c(12, 30, mailbox("dd-p35-manager", "dd-orchestrator", "BLOCKED", "other", "m-12"))
        other_board = ctx([ask, c(13, 30, mailbox("dd-deployer-manager", "dd-orchestrator", "BLOCKED", "s", "m-13"))])
        other_board.posts[1].board = 2
        self.assertEqual([f.refs for f in bh.unanswered(ctx([ask, other_recipient, other_sender]))], [["10"]])
        self.assertEqual([f.refs for f in bh.unanswered(other_board)], [["10"]])

    def test_an_ask_is_answered_once_every_card_it_names_is_closed_or_released(self):
        ask = c(10, 90, mailbox("dd-deployer-manager", "dd-orchestrator", "BLOCKED",
                                "CR-3b and S35-2dR are not admitted; task ready admits 0.", "m-10"))
        before = c(9, 120, mailbox("dd-orchestrator", "all", "RELEASE",
                                   "RELEASE CR-3b holder: x\n<!-- otto:plan:128:task:CR-3b:release:x -->", "m-9"))
        merged = c(11, 40, mailbox("dd-orchestrator", "all", "MERGED",
                                   "MERGED CR-3b abc\n<!-- otto:plan:128:task:CR-3b:merge:abc -->", "m-11"))
        released = c(12, 30, mailbox("dd-orchestrator", "all", "RELEASE",
                                     "RELEASE S35-2dR holder: y\n<!-- otto:plan:35:task:S35-2dR:release:y -->", "m-12"))
        # Card ids come from tasks.md when the plan is at hand, else from the board's markers.
        held = c(8, 180, mailbox("dd-orchestrator", "all", "RESERVATION",
                                 "<!-- otto:plan:35:task:S35-2dR:holder:y -->", "m-8"))
        # A card closed before the ask, or only one of the two named, leaves it open.
        with patch("board_health.included_plans", return_value=[]):
            self.assertEqual([f.refs for f in bh.unanswered(ctx([held, before, ask]))], [["10"]])
            self.assertEqual([f.refs for f in bh.unanswered(ctx([held, ask, merged]))], [["10"]])
            self.assertEqual(bh.unanswered(ctx([held, ask, merged, released])), [])

    def test_lead_names_accept_each_spelling_of_the_release(self):
        for release in ("17", "release-17", "r17"):
            self.assertEqual(bh.lead_names(release)[0], "release-17-lead")
            self.assertEqual(bh.release_number(release), "17")

    def test_health_that_finds_no_board_refuses_instead_of_reporting_no_findings(self):
        import io
        from contextlib import redirect_stdout
        from types import SimpleNamespace
        from unittest.mock import patch
        args = SimpleNamespace(release="release-99", only="unanswered", flags_since=None, closed_since=None,
                               hours=2.0, json=False)
        out = io.StringIO()
        with patch.object(bh, "health_boards", return_value=[]) as boards, redirect_stdout(out):
            self.assertEqual(bh.main(args), 1)
        boards.assert_called_with("99")
        self.assertIn("no boards found for release 99; nothing was checked", out.getvalue())

    def test_health_discovers_once_and_propagates_a_failed_walk(self):
        from types import SimpleNamespace
        args = SimpleNamespace(release="17", only="load", flags_since=None, hours=2.0, json=False)
        with patch.object(bh, "health_boards", return_value=[{"number": 2822}]) as discover, \
                patch("boards.planning_repository", return_value="example/repo"), \
                patch("boards.api_pages", side_effect=ValueError("walk unavailable")) as walk, \
                patch.object(bh, "run") as run, self.assertRaisesRegex(ValueError, "walk unavailable"):
            bh.main(args)
        discover.assert_called_once_with("17")
        self.assertIn("/issues/2822/comments?since=", walk.call_args_list[0].args[0])
        run.assert_not_called()

    def test_load_counts_asks_per_sender_hour(self):
        many = [c(i, 10 + i, mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "q")) for i in range(1, 9)]
        self.assertEqual(len(bh.load(ctx(many, hours=2))), 1)
        self.assertEqual(bh.load(ctx(many[:7], hours=2)), [])

    def test_flags_line_only_after_the_rule_began(self):
        posts = [c(1, 100, "STATUS a-manager to: b"), c(2, 10, "STATUS a-manager to: b"), c(3, 5, "STATUS c-manager to: b\nflags: raised 0")]
        found = bh.flags_line(ctx(posts, flags_since=NOW - timedelta(minutes=60)))
        self.assertEqual([(f.subject, f.refs) for f in found], [("a-manager", ["2"])])
        self.assertEqual(bh.flags_line(ctx(posts)), [])

    def test_flags_line_ignores_only_machine_reservation_receipts(self):
        # Real autogenerated receipt from comment 7571462458. It is not an hourly STATUS.
        receipt = c(7571462458, 10,
                    "run: release-17-plan-125\n"
                    "message_id: 09316172-3dbf-5276-9a6a-bd4f88ca8351\n"
                    "from: manager\n"
                    "from_session: dependable-deployer-manager\n"
                    "to: all\n"
                    "to_session: all\n"
                    "type: STATUS\n"
                    "reply_to: none\n\n"
                    "RESERVATION EA-3a holder: dependable-EA-3a-e1\n\n"
                    "<!-- otto:plan:125:task:EA-3a:holder:dependable-EA-3a-e1 -->")

        def status(id, text):
            wire = mailbox("manager", "all", "STATUS", text, f"m-{id}").replace(
                "\nto:", "\nfrom_session: dependable-deployer-manager\nto:", 1).replace(
                "\ntype:", "\nto_session: all\ntype:", 1)
            return c(id, 10, wire)

        posts = [receipt, status(2, "Worked the queue"), status(3, "Worked the queue\nflags: raised 0"),
                 status(4, "Worked the queue | flags: raised 0"),
                 status(5, "RESERVATION EA-3a holder: dependable-EA-3a-e1\n\n"
                            "<!-- otto:plan:125:task:EA-3a:holder:dependable-EA-3a-e1 -->\n\n"
                            "Still working the queue")]
        found = bh.flags_line(ctx(posts, flags_since=NOW - timedelta(hours=1)))
        self.assertEqual([(f.subject, f.detail, f.refs) for f in found],
                         [("manager", "3 STATUS without a flags: line", ["2", "4", "5"])])


class MalformedHeaderTest(unittest.TestCase):
    def test_one_finding_per_sender_with_count_and_reasons(self):
        good = mailbox("h3-p66-manager", "h3-orchestrator", "STATUS", "fine", "m-1")
        literal = "run: h3-lane\\nmessage_id: m-2\\nfrom: manager\\nfrom_session: r17-p87-manager-1\\nto: all\\n\\nhi"
        no_reply = mailbox("manager", "all", "STATUS", "text\n\nSigned: r17-p87-manager-1", "m-3").replace("reply_to: none\n", "")
        slot = mailbox("r17-p87-manager-1", "all", "STATUS", "x", "m-4").replace("type:", "slot: 11\ntype:")
        unknown = mailbox("r17-audit", "all", "NOPE", "x", "m-5")
        session = mailbox("r17-p90-manager-2", "all", "STATUS", "x", "m-6").replace("from: r17-p90-manager-2\n",
                                                                                       "from: r17-p90-manager-2\nfrom_session: s-1\n")
        multi = mailbox("r17-p90-manager-2", "all", "STATUS", "x", "m-7", reply_to="").replace("reply_to: \n", "reply_to:\nmore\n")
        old = c(8, 60 * 5, mailbox("h3-a-manager", "all", "NOPE", "x", "m-8"))
        legacy = c(9, 5, "STATUS h3-p66-manager to: all — fine")
        posts = [c(1, 5, good), c(2, 6, literal), c(3, 5, no_reply), c(4, 4, slot), c(5, 5, unknown),
                 c(6, 5, session), c(7, 4, multi), old, legacy]
        found = bh.malformed_header(ctx(posts))
        self.assertEqual([(f.subject, f.detail, f.refs) for f in found], [
            ("r17-p87-manager-1", "3 on #1: extra field slot: x1; literal \\n x1; missing reply_to x1", ["2", "3"]),
            ("r17-p90-manager-2", "2 on #1: missing to_session x1; non-header line in header x1", ["6", "7"]),
            ("r17-audit", "1 on #1: undeclared type NOPE x1", ["5"]),
        ])
        self.assertEqual(bh.parse(c(1, 5, good), 1).malformed, "")
        self.assertEqual(bh.parse(legacy, 1).malformed, "")

    def test_listed_as_a_board_signal(self):
        self.assertIn("malformed-header", bh.SIGNALS)
        self.assertIn("malformed-header", bh.BOARD_SIGNALS)
        text = bh.render(bh.malformed_header(ctx([c(1, 5, "from: manager\nhi")])))
        self.assertTrue(text.startswith("malformed-header (1): Senders of posts in the window"))

    def test_declared_dev_types_parse(self):
        for kind in ("ANSWER", "CORRECTION", "FINDING", "FLAG", "RESPONSE", "MESSAGE", "PROGRESS", "ESCALATION", "RULING", "NOTE"):
            with self.subTest(kind=kind):
                self.assertEqual(bh.parse(c(1, 5, mailbox("r17-lead", "all", kind, "x", "m-1")), 1).type, kind)


class ClosedLineTest(unittest.TestCase):
    def test_merged_without_closed_line_after_the_rule(self):
        posts = [c(1, 90, "MERGED 66-U2 old"), c(2, 20, "MERGED 66-U3 sha\nclosed: proof 1, review 2, tree matches, claims left: none, branch deleted, worktree removed"),
                 c(3, 10, "MERGED 66-U5 sha")]
        found = bh.closed_line(ctx(posts, closed_since=NOW - timedelta(minutes=60)))
        self.assertEqual([f.refs for f in found], [["3"]])
        self.assertEqual(bh.closed_line(ctx(posts)), [])


class RecordsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "releases").mkdir()
        (root / "releases" / "16.md").write_text("- [Plan 38](../plans/38-x/plan.md) — x\n", encoding="utf-8")
        plan = root / "plans" / "38-x"
        plan.mkdir(parents=True)
        (plan / "plan.md").write_text("x\n", encoding="utf-8")
        (plan / "tasks.md").write_text(
            "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| 38-01 Provider | S | none | a | b | [x] merged |\n"
            "| 38-02 Darwin | S | 38-01 | a | b | Release 17 (owner, 28 Nov 2026) — not started |\n"
            "| 38-RS Review | S | 38-01, 38-02 | a | b | [ ] |\n"
            "| 38-07 Pin | X | 38-RS | a | b | [ ] |\n"
            "| 38-09 Guards | N | 38-01 | a | b | [ ] |\n", encoding="utf-8")
        self.root = root

    def tearDown(self):
        self.tmp.cleanup()

    def test_included_plans_uses_renamed_release_link_root(self):
        import release_carry
        from test_workspace import DECLARATION, PATHS
        from workspace import get_workspace

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = PATHS | {"projects": "catalog/work", "releases": "catalog/editions"}
            declaration = DECLARATION.replace('projects = "plans"', 'projects = "catalog/work"')
            declaration = declaration.replace('releases = "releases"', 'releases = "catalog/editions"')
            (root / "otto.toml").write_text(declaration, encoding="utf-8")
            for path in paths.values():
                (root / path).mkdir(parents=True, exist_ok=True)
            tasks = root / paths["projects"] / "38-x" / "tasks.md"
            decoy = root / paths["projects"] / "99-decoy" / "tasks.md"
            for path in (tasks, decoy):
                path.parent.mkdir(parents=True)
                path.write_text("fixture", encoding="utf-8")
            text = ("## Included plans\n\n"
                    "- [Plan 38](../work/38-x/plan.md) — x\n"
                    "- [Plan 38](../work/38-x/plan.md) — duplicate\n"
                    "- [Plan 99](../plans/99-decoy/plan.md) — old root\n")
            (root / paths["releases"] / "16.md").write_text(text, encoding="utf-8")
            settings = get_workspace(root)
            with patch.object(bh, "get_workspace", return_value=settings), \
                    patch.object(release_carry, "get_workspace", return_value=settings):
                self.assertEqual(release_carry.plan_folders(text), ["38-x"])
                self.assertEqual(bh.included_plans(root, "16"), [tasks])
                self.assertEqual(release_carry.plan_folders("[Plan 38](../work/38-x/plan.md)"), ["38-x"])

    def test_task_readers_keep_legacy_columns_and_use_otto_ids(self):
        path = self.root / "plans" / "38-x" / "tasks.md"
        path.write_text(
            "| Task / outcome | Route | Depends | Progress |\n"
            "| --- | --- | --- | --- |\n"
            "| **38-01** First | S | none | Release 17 |\n"
            "| `38-02` Second | X | 38-01 | [ ] |\n\n"
            "| Unit | Route | Progress |\n"
            "| --- | --- | --- |\n"
            "| 38-01 Duplicate | N | [x] |\n\n"
            "| Unit | Route |\n"
            "| --- | --- |\n"
            "| U4 Route-only | N |\n\n"
            "| Finding | Depends on | Progress |\n"
            "| --- | --- | --- |\n"
            "| F-1 Progress-only | 38-02 | [ ] |\n\n"
            "```md\n"
            "| Task / outcome | Route | Depends on | Progress |\n"
            "| --- | --- | --- | --- |\n"
            "| FAKE Fenced | S | none | [ ] |\n"
            "```\n", encoding="utf-8")
        self.assertEqual(bh.routes(self.root, "16"), {
            "38-01": "S", "38-38-01": "S", "38-02": "X", "38-38-02": "X",
            "U4": "N", "38-U4": "N",
        })
        self.assertEqual(bh.plan_rows(path), {
            "38-01": ("none", "Release 17"),
            "38-02": ("38-01", "[ ]"),
            "F-1": ("38-02", "[ ]"),
        })

    def test_moved_dependency_direct_and_through_another_row(self):
        found = bh.moved_dependency(ctx([], self.root))
        self.assertEqual(sorted(f.subject for f in found), ["38-x 38-07", "38-x 38-RS"])
        self.assertIn("via 38-RS", next(f.detail for f in found if f.subject.endswith("38-07")))

    def test_moved_dependency_ignores_closed_later_release_rows(self):
        path = self.root / "plans" / "38-x" / "tasks.md"
        with path.open("a", encoding="utf-8") as tasks:
            tasks.write(
                "| 38-10 Merged move | S | none | a | b | [x] Release 17 (Lead, 6 Dec 2026; continue fresh) — merged |\n"
                "| 38-11 Direct closed dependency | S | 38-10 | a | b | [ ] |\n"
                "| 38-12 Closed intermediate | S | 38-10 | a | b | [ ] |\n"
                "| 38-13 Transitive closed dependency | S | 38-12 | a | b | [ ] |\n")

        found = bh.moved_dependency(ctx([], self.root))

        self.assertEqual(sorted(f.subject for f in found), ["38-x 38-07", "38-x 38-RS"])

    def test_merged_without_accept_only_for_review_stops(self):
        # A unit's route never calls for a review: only a review stop (38-RS) needs an ACCEPT post.
        posts = [c(5, 45, "MERGED 38-02 on plan-38"), c(3, 30, "MERGED 38-01 on plan-38"), c(4, 20, "MERGED 38-07 on plan-38")]
        self.assertEqual(bh.merged_without_accept(ctx(posts, self.root)), [])
        posts = [c(2, 40, "MERGED 38-RS on plan-38")]
        found = bh.merged_without_accept(ctx(posts, self.root))
        self.assertEqual([f.subject for f in found], ["38-RS"])
        posts = [c(1, 50, "ACCEPT — 38-RS reviewed"), c(2, 40, "MERGED 38-RS on plan-38")]
        self.assertEqual(bh.merged_without_accept(ctx(posts, self.root)), [])
        # A review-fix row such as R16-31-R1.10 is its own row, not the review stop 31-R1.
        posts = [c(2, 40, "MERGED R16-31-R1.10 e18a8412"), c(2, 30, "MERGED R16-31-R1.3 a9b97bc9")]
        self.assertEqual(bh.merged_without_accept(ctx(posts, self.root)), [])
        self.assertEqual(bh.UNIT.findall("MERGED R16-31-R1.10 and 38-RS"), ["R1.10", "38-RS"])


class SilenceTest(unittest.TestCase):
    def test_past_gaps_and_one_host(self):
        # Three sessions stop around 12 h ago and resume about 1 h ago; one keeps posting hourly.
        posts = []
        for n, name in enumerate(("a-manager", "b-manager", "c-orchestrator")):
            posts += [c(10 * n + 1, 13 * 60 + n, f"STATUS {name} to: x"), c(10 * n + 2, 60 - n, f"STATUS {name} to: x")]
        posts += [c(100 + h, h * 60, "STATUS d-manager to: x") for h in range(1, 14)]
        found = bh.silence(ctx(posts))
        gaps = [f for f in found if not f.subject.endswith("at once")]
        self.assertEqual(sorted(f.subject for f in gaps), ["a-manager", "b-manager", "c-orchestrator"])
        self.assertIn("silent 12.0 h", next(f.detail for f in gaps if f.subject == "a-manager"))
        host = [f for f in found if f.subject.endswith("at once")]
        self.assertEqual([(f.subject, f.refs) for f in host], [("3 sessions at once", ["a-manager", "b-manager", "c-orchestrator"])])

    def test_two_gaps_are_not_one_host(self):
        posts = [c(1, 600, "STATUS a-manager to: x"), c(2, 60, "STATUS a-manager to: x"),
                 c(3, 600, "STATUS b-manager to: x"), c(4, 60, "STATUS b-manager to: x"),
                 c(5, 120, "STATUS c-manager to: x"), c(6, 30, "STATUS c-manager to: x")]
        found = bh.silence(ctx(posts))
        self.assertEqual(sorted(f.subject for f in found), ["a-manager", "b-manager"])


    def test_bare_role_and_signed_posts_name_their_session(self):
        # A manager posting "from: manager" with its from_session, or a post whose header does not parse but
        # is signed, keeps its own session's posting record: no false silence between them.
        withsession = "run: r\nmessage_id: m{n}\nfrom: manager\nfrom_session: a-manager\nto: all\nto_session: all\ntype: STATUS\nreply_to: none\n\nok"
        posts = [c(1, 600, "STATUS a-manager to: x")]
        posts += [c(10 + h, h * 60, withsession.format(n=h)) for h in range(2, 10)]
        posts += [c(30, 90, "progress only\nSigned: a-manager"), c(31, 30, "STATUS a-manager to: x")]
        self.assertEqual(bh.silence(ctx(posts)), [])


class NoOutputTest(unittest.TestCase):
    TABLE = "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n| --- | --- | --- | --- | --- | --- |\n"

    def setUp(self):
        import subprocess
        self.tmp = tempfile.TemporaryDirectory()
        root = self.root = Path(self.tmp.name)
        (root / "releases").mkdir()
        (root / "releases" / "16.md").write_text("- [Plan 38](../plans/38-x/plan.md) — x\n- [Plan 66](../plans/66-y/plan.md) — y\n", encoding="utf-8")
        for name in ("38-x", "66-y", "70-z"):
            (root / "plans" / name).mkdir(parents=True)
            (root / "plans" / name / "plan.md").write_text("**Status:** queued\n" if name == "70-z" else "**Status:** active\n", encoding="utf-8")
        (root / "releases" / "16.md").write_text("- [Plan 38](../plans/38-x/plan.md) — x\n- [Plan 66](../plans/66-y/plan.md) — y\n"
                                                 "- [Plan 70](../plans/70-z/plan.md) — z\n", encoding="utf-8")
        self.write("70-z", "| CC-9 A | S | none | a | b | [ ] |\n")
        self.write("38-x", "| 38-01 A | S | none | a | b | Release 16 (owner) — [ ] in flight |\n| 38-02 B | S | none | a | b | Release 17 (owner) — moved |\n")
        self.write("66-y", "| CC-1 A | S | none | a | b | [ ] |\n| CC-2 B | S | none | a | b | [x] merged |\n")
        self.git = lambda *a, when: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, env={
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
            "GIT_AUTHOR_DATE": when.isoformat(), "GIT_COMMITTER_DATE": when.isoformat(), "PATH": __import__("os").environ["PATH"]})
        self.git("init", "-q", when=NOW)
        self.git("add", ".", when=NOW)
        self.git("commit", "-qm", "old", when=NOW - timedelta(hours=30))

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, rows):
        (self.root / "plans" / name / "tasks.md").write_text(self.TABLE + rows, encoding="utf-8")

    def test_plan_without_a_new_tick_is_flagged(self):
        # Plan 66 ticks CC-1 within the window; Plan 38 only rewrites its open row's Progress.
        self.write("66-y", "| CC-1 A | S | none | a | b | [x] merged abc |\n| CC-2 B | S | none | a | b | [x] merged |\n| CC-3 C | S | none | a | b | [ ] |\n")
        self.write("38-x", "| 38-01 A | S | none | a | b | Release 16 (owner) — [ ] in flight; re-proved |\n| 38-02 B | S | none | a | b | Release 17 (owner) — moved |\n")
        self.git("commit", "-qam", "new", when=NOW - timedelta(hours=1))
        found = bh.no_output(ctx([], self.root))
        self.assertEqual([(f.subject, f.detail) for f in found], [("38-x", "no row ticked done in 24 h; 1 open")])

    def test_carried_prefix_counts_as_done(self):
        self.write("38-x", "| 38-01 A | S | none | a | b | Release 16 (owner) — [x] merged def |\n| 38-02 B | S | none | a | b | Release 17 (owner) — moved |\n")
        self.git("commit", "-qam", "new", when=NOW - timedelta(hours=1))
        self.assertEqual([f.subject for f in bh.no_output(ctx([], self.root))], ["66-y"])

    def test_output_lists_ticked_cards_in_the_window(self):
        self.write("66-y", "| CC-1 A | S | none | a | b | [x] merged abc |\n| CC-2 B | S | none | a | b | [x] merged |\n| CC-3 C | S | none | a | b | [ ] |\n")
        self.git("commit", "-qam", "new", when=NOW - timedelta(hours=1))
        c = ctx([], self.root)
        c.hours = 6
        self.assertEqual([(f.subject, f.detail) for f in bh.output(c)], [
            ("38-x", "none done; 1 open"), ("66-y", "done CC-1; 1 open"),
            ("total", "1 cards done in 6 h across 2 active plans; 1 plans moved")])


class AnswerSignalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        brief = self.root / "releases" / "16" / "briefs"
        brief.mkdir(parents=True)
        (brief / "h3.md").write_text(
            "**Lane:** h3\n\n- **Dispatcher:** `h3-deployer-manager` (pilot)\n"
            "- **Stopped plan managers:** h3-p66-chat-manager, h3-p67-manager and h3-p116-manager hand over by "
            "[switch a lane](../../../agent/shared/workstreams/switch-to-dispatcher.md) and stop on 6 Dec 2026.\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def ctx(self, comments):
        posts = sorted((bh.parse(x, 1) for x in comments), key=lambda p: (p.at, p.id))
        return bh.Context("16", NOW, posts, self.root, lead_names=("release-16-lead",))

    def proof(self, id, minutes_ago, sender="h3-p70-manager"):
        return c(id, minutes_ago, mailbox(sender, "h3-orchestrator", "READY-PROOF", "card DP-5, head abc", f"m-{id}"))

    def test_ready_proof_is_an_ask_and_only_a_resume_answers_it(self):
        flag = c(21, 30, mailbox("h3-orchestrator", "h3-p70-manager", "FLAG", "noted", "m-21", reply_to="m-10"))
        found = bh.unanswered(self.ctx([self.proof(10, 90), flag]))
        self.assertEqual([f.refs for f in found], [["10"]])
        resume = c(22, 30, mailbox("h3-orchestrator", "h3-p70-manager", "RESUME", "ok", "m-22", reply_to="m-10"))
        self.assertEqual(bh.unanswered(self.ctx([self.proof(10, 90), resume])), [])

    def test_ready_proof_status_citing_it_does_not_answer(self):
        status = c(21, 30, mailbox("h3-orchestrator", "h3-p70-manager", "STATUS", "seen", "m-21", reply_to="m-10"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([self.proof(10, 90), status]))], [["10"]])

    def test_ready_proof_answer_must_come_from_orchestrator_manager_or_lead(self):
        from_qualifier = c(21, 30, mailbox("r16-qualifier", "h3-p70-manager", "RESUME", "ok", "m-21", reply_to="m-10"))
        from_lead = c(22, 30, "RULING release-16-lead to: h3-p70-manager, answering 10.")
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([self.proof(10, 90), from_qualifier]))], [["10"]])
        self.assertEqual(bh.unanswered(self.ctx([self.proof(10, 90), from_lead])), [])

    def test_dispatcher_answers_a_ready_proof_only_with_merged(self):
        resume = c(21, 30, mailbox("h3-deployer-manager", "h3-p70-manager", "RESUME", "ok", "m-21", reply_to="m-10"))
        merged = c(22, 30, mailbox("h3-deployer-manager", "all", "MERGED", "accepted", "m-22", reply_to="m-10"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([self.proof(10, 90), resume]))], [["10"]])
        self.assertEqual(bh.unanswered(self.ctx([self.proof(10, 90), merged])), [])

    def test_a_merged_close_of_the_same_card_answers_its_proof(self):
        proof = c(10, 90, mailbox("h3-p70-author", "h3-p70-manager", "READY-PROOF",
                                  "READY-PROOF banodoco/astrid-agent task/70/DP-5 abc", "m-10"))
        close = c(22, 30, mailbox("h3-p70-manager", "all", "MERGED",
                                  "MERGED DP-5 def\n<!-- otto:plan:70:task:DP-5:merge:def -->\nclosed: READY-PROOF none",
                                  "m-22"))
        self.assertEqual(bh.unanswered(self.ctx([proof, close])), [])
        other_card = c(23, 30, mailbox("h3-p70-manager", "all", "MERGED",
                                       "MERGED DP-5.1 def\n<!-- otto:plan:70:task:DP-5.1:merge:def -->", "m-23"))
        other_plan = c(24, 30, mailbox("h3-p70-manager", "all", "MERGED",
                                       "MERGED DP-5 def\n<!-- otto:plan:71:task:DP-5:merge:def -->", "m-24"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([proof, other_card, other_plan]))], [["10"]])

    def test_an_orchestrators_own_merged_answers_the_proof_of_a_card_it_held_itself(self):
        # H3 CS-J: the orchestrator held the card itself (#3455), posted its READY-PROOF and closed it.
        proof = c(10, 90, mailbox("h3-orchestrator", "h3-orchestrator", "READY-PROOF",
                                  "READY-PROOF banodoco/astrid-agent task/67/CS-J abc", "m-10"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([proof]))], [["10"]])
        status = c(21, 40, mailbox("h3-orchestrator", "all", "STATUS", "working", "m-21", reply_to="m-10"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([proof, status]))], [["10"]])
        close = c(22, 30, mailbox("h3-orchestrator", "all", "MERGED",
                                  "MERGED CS-J abc\n<!-- otto:plan:67:task:CS-J:merge:abc -->", "m-22"))
        self.assertEqual(bh.unanswered(self.ctx([proof, close])), [])

    def test_a_leads_own_ruling_answers_its_own_ready_proof(self):
        # #3176: the Lead's RULING on its own READY-PROOF is a disposition, so it answers the proof.
        proof = self.proof(10, 90, sender="release-16-lead")
        ruling = c(21, 30, mailbox("release-16-lead", "h3-orchestrator", "RULING", "accepted", "m-21", reply_to="m-10"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([proof]))], [["10"]])
        self.assertEqual(bh.unanswered(self.ctx([proof, ruling])), [])

    def test_a_leads_own_addendum_does_not_answer_its_own_ready_proof(self):
        proof = self.proof(10, 90, sender="release-16-lead")
        addendum = c(21, 30, mailbox("release-16-lead", "h3-orchestrator", "STATUS", "addendum", "m-21", reply_to="m-10"))
        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([proof, addendum]))], [["10"]])

    def test_a_merged_close_answers_a_proof_that_spells_the_card_in_lower_case(self):
        # Plan 94's 94-L2 proof named `task/94/94-l2`; its MERGED marker names 94-L2.
        proof = c(10, 90, mailbox("r17-p94-l2-author", "r17-p94-manager", "READY-PROOF",
                                  "READY-PROOF banodoco/astrid-agent task/94/94-l2 abc", "m-10"))
        close = c(22, 30, mailbox("r17-p94-manager", "all", "MERGED",
                                  "MERGED 94-L2 abc\n<!-- otto:plan:94:task:94-L2:merge:abc -->", "m-22"))
        self.assertEqual(bh.unanswered(self.ctx([proof, close])), [])

    def test_native_task_acceptance_answers_a_ready_proof_without_a_board_close(self):
        # TS-26 and RS1.7 were accepted by `task accept`, which ticks the task record without a MERGED post.
        for card in ("TS-26", "RS1.7"):
            with self.subTest(card=card):
                proof = c(10, 90, mailbox(
                    "h3-deployer-manager", "h3-orchestrator", "READY-PROOF",
                    f"READY-PROOF banodoco/astrid-agent task/126/{card} 10096a4", "m-10"))
                path = Path("plans/126-timeline-statuses/tasks.md")
                with patch("board_health.included_plans", return_value=[path]), patch(
                        "board_health.plan_rows", return_value={card: ("", "[x] merged 10096a4")}):
                    self.assertEqual(bh.unanswered(self.ctx([proof])), [])
                with patch("board_health.included_plans", return_value=[path]), patch(
                        "board_health.plan_rows", return_value={card: ("", "[ ] proving")}):
                    self.assertEqual([f.refs for f in bh.unanswered(self.ctx([proof]))], [["10"]])

    def test_request_and_blocked_keep_their_answer_rule(self):
        decision = c(21, 30, "DECISION release-16-lead to: x-orchestrator, answering 10.")
        found = bh.unanswered(self.ctx([c(10, 90, "REQUEST x-orchestrator to: release-16-lead — one"), decision]))
        self.assertEqual(found, [])

    def test_stopped_manager_is_not_quiet_and_a_running_one_is(self):
        stopped = self.ctx([c(1, 180, "STATUS h3-p67-manager to: h3-orchestrator")])
        self.assertEqual(bh.quiet(stopped), [])
        running = self.ctx([c(2, 180, "STATUS h3-p68-manager to: h3-orchestrator")])
        self.assertEqual([f.subject for f in bh.quiet(running)], ["h3-p68-manager"])

    def test_standby_dispatcher_with_its_hourly_heartbeat_is_not_quiet(self):
        """Health reads the lane's dispatcher board, where a standby dispatcher posts its hourly `standby` STATUS."""
        ack = c(1, 180, mailbox("h3-deployer-manager", "h3-orchestrator", "ACK", "chat: https://chatgpt.com/c/x", "m-1"))
        heartbeat = c(2, 50, mailbox("h3-deployer-manager", "h3-orchestrator", "STATUS", "standby\nquiet: 4", "m-2"))
        boards = {2821: ("board: lane h3 plan 66", [ack]), 3149: ("board: lane h3 dispatcher", [heartbeat]),
                  3150: ("board: lane h3 deployers", [])}

        def search(title, pattern, *, root=None):
            return [{"number": n, "title": name} for n, (name, _) in boards.items() if pattern.match(name)]

        def api_pages(path):
            return boards[int(re.search(r"/issues/(\d+)/comments", path)[1])][1]

        with patch("boards.find_boards", return_value=[{"number": 2821, "title": "board: lane h3 plan 66"}]), \
                patch("boards.lane_names", return_value=["h3"]), patch("boards.search_boards", side_effect=search), \
                patch("boards.planning_repository", return_value="banodoco/astrid-dev"), \
                patch("boards.api_pages", side_effect=api_pages):
            self.assertEqual([b["number"] for b in bh.health_boards("16", self.root)], [2821, 3149])
            posts = bh.collect("16", self.root)
        self.assertEqual([(p.board, p.type) for p in posts], [(2821, "ACK"), (3149, "STATUS")])
        self.assertEqual(bh.quiet(bh.Context("16", NOW, posts, self.root)), [])
        plan_boards_only = [p for p in posts if p.board != 3149]
        self.assertEqual([f.subject for f in bh.quiet(bh.Context("16", NOW, plan_boards_only, self.root))],
                         ["h3-deployer-manager"])

    def test_brief_lines_name_stopped_managers_and_the_dispatcher(self):
        self.assertEqual(bh.stopped_managers(self.root, "16"), {"h3-p66-chat-manager", "h3-p67-manager", "h3-p116-manager"})
        self.assertEqual(bh.dispatchers(self.root, "16"), {"h3-deployer-manager"})
        self.assertEqual(bh.stopped_managers(self.root, "17"), set())

    def test_stopped_and_dispatcher_lines_come_from_briefs_the_release_links(self):
        (self.root / "releases" / "17.md").write_text(
            "| H3 | 66 | [Release 16 H3 brief](16/briefs/h3.md) |\n", encoding="utf-8")
        self.assertEqual(bh.stopped_managers(self.root, "17"), {"h3-p66-chat-manager", "h3-p67-manager", "h3-p116-manager"})
        self.assertEqual(bh.dispatchers(self.root, "17"), {"h3-deployer-manager"})
        posts = [bh.parse(c(1, 180, "STATUS h3-p67-manager to: h3-orchestrator"), 1)]
        self.assertEqual(bh.quiet(bh.Context("17", NOW, posts, self.root)), [])
        self.assertEqual(bh.stopped_managers(self.root, "18"), set())

    def test_old_deployer_brief_line_still_names_the_dispatcher(self):
        # Briefs written before the rename keep the Deployer label; readers accept both.
        brief = self.root / "releases" / "16" / "briefs" / "h3.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "- **Dispatcher:**", "- **Deployer:**", 1), encoding="utf-8")
        self.assertEqual(bh.dispatchers(self.root, "16"), {"h3-deployer-manager"})
        self.assertEqual(bh.deployers(self.root, "16"), {"h3-deployer-manager"})

    def test_old_deployer_board_title_still_found(self):
        boards = {3149: "board: lane h3 deployer", 3150: "board: lane h3 deployers"}

        def search(title, pattern, *, root=None):
            return [{"number": n, "title": name} for n, name in boards.items() if pattern.match(name)]

        with patch("boards.find_boards", return_value=[]), \
                patch("boards.lane_names", return_value=["h3"]), patch("boards.search_boards", side_effect=search):
            self.assertEqual([b["number"] for b in bh.health_boards("16", self.root)], [3149])

    def test_post_from_deployer_role_still_answers_only_with_merged(self):
        # A pre-rename post carries `from: deployer` with its session in from_session.
        def posted(kind, message_id):
            return c(21 if kind == "RESUME" else 22, 30, mailbox(
                "deployer", "all", kind, "accepted", message_id, reply_to="m-10").replace(
                "\nto:", "\nfrom_session: h3-deployer-manager\nto:", 1).replace(
                "\ntype:", "\nto_session: all\ntype:", 1))

        self.assertEqual([f.refs for f in bh.unanswered(self.ctx([self.proof(10, 90), posted("RESUME", "m-21")]))], [["10"]])
        self.assertEqual(bh.unanswered(self.ctx([self.proof(10, 90), posted("MERGED", "m-22")])), [])



class UntriagedTest(unittest.TestCase):
    def _issue(self, number, hours_ago, labels=(), title="bug: sample", **extra):
        created = (NOW - timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
        item = {"number": number, "title": title, "created_at": created,
                "labels": [{"name": name} for name in labels]}
        item.update(extra)
        return item

    def test_separates_untriaged_issues_and_pending_ideas_over_24h(self):
        issues = [
            self._issue(101, 48, ["bug"]),
            self._issue(102, 25, ["observation"]),
            self._issue(103, 24, ["bug"]),  # boundary: not >24h
            self._issue(104, 12, ["bug"]),  # fresh: <24h
            self._issue(105, 72, ["bug", "backlog"]),
            self._issue(106, 72, ["bug", "planned"]),
            self._issue(107, 72, ["bug", "claimed"]),
            self._issue(108, 72, ["idea"]),
            self._issue(109, 30, ["idea", "observation"]),
            self._issue(110, 72, ["idea", "backlog"]),
            self._issue(111, 72, [], title="board: initiative lead — Astrid Programme & Cross-Release Intake"),
            self._issue(112, 72, ["bug"], pull_request={"url": "https://example/pr/112"}),
        ]
        found = bh.untriaged(ctx([], issues=issues))
        self.assertEqual([(f.signal, f.subject, f.refs) for f in found], [
            ("untriaged", "issues", ["#102", "#101"]),
            ("untriaged", "pending-ideas", ["#109", "#108"]),
        ])
        self.assertIn("2 open issue(s) >24 h", found[0].detail)
        self.assertIn("2 open idea(s) >24 h", found[1].detail)

    def test_clean_when_every_old_issue_is_triaged(self):
        issues = [
            self._issue(201, 48, ["bug", "planned"]),
            self._issue(202, 48, ["idea", "backlog"]),
            self._issue(203, 5, ["bug"]),
        ]
        self.assertEqual(bh.untriaged(ctx([], issues=issues)), [])

    def test_failed_read_reports_unknown_and_main_exits_nonzero(self):
        import io
        from contextlib import redirect_stdout
        from types import SimpleNamespace
        with patch("boards.planning_repository", return_value="example/repo"), \
                patch("boards.api_pages", side_effect=OSError("broker 502")):
            found = bh.untriaged(ctx([]))
        self.assertEqual([(f.signal, f.subject) for f in found], [("untriaged", "unknown")])
        self.assertIn("broker 502", found[0].detail)

        args = SimpleNamespace(release="initiative", only="untriaged", flags_since=None, closed_since=None,
                               hours=2.0, json=False)
        out = io.StringIO()
        with patch("boards.planning_repository", return_value="example/repo"), \
                patch("boards.api_pages", side_effect=ValueError("rate limited")), \
                redirect_stdout(out):
            self.assertEqual(bh.main(args), 1)
        self.assertIn("unknown: failed to read open issues: rate limited", out.getvalue())

    def test_open_issues_filters_prs_and_boards_in_one_read(self):
        page1 = [self._issue(i, 48, ["bug"]) for i in range(1, 99)] + [
            self._issue(99, 48, [], title="board: release 18 lead"),
            self._issue(100, 48, ["bug"], pull_request={"url": "x"}),
        ]
        page2 = [self._issue(101, 48, ["idea"])]
        with patch("boards.planning_repository", return_value="example/repo"), \
                patch("boards.api_pages", side_effect=[page1 + page2]) as walk:
            got = bh.open_issues(Path("."))
        self.assertEqual(len(got), 99)
        self.assertEqual(got[-1]["number"], 101)
        self.assertEqual(walk.call_count, 1)
        self.assertIn("/issues?state=open&per_page=100", walk.call_args.args[0])

    def test_initiative_health_boards_and_lead_names(self):
        init_board = {"number": 5476, "title": "board: initiative lead — Astrid Programme & Cross-Release Intake"}
        r18_board = {"number": 4341, "title": "board: release 18 lead"}
        with patch("boards.find_boards", return_value=[r18_board, init_board]), \
                patch("boards.lane_names", return_value=[]):
            self.assertEqual([b["number"] for b in bh.health_boards("18")], [4341])
        with patch("boards.find_boards", return_value=[init_board]), \
                patch("boards.lane_names", return_value=[]):
            self.assertEqual([b["number"] for b in bh.health_boards("initiative")], [5476])
        self.assertEqual(bh.lead_names("initiative"), ("astrid-initiative-lead",))
        self.assertIn("untriaged", bh.SIGNALS)
        self.assertNotIn("untriaged", bh.BOARD_SIGNALS)


class DeliveryTest(unittest.TestCase):
    def scheduled(self, number, minutes, slot="14:00", due="15:00", role="motion-orchestrator", prefix="slot:"):
        next_at = "none" if due is None else f"2026-11-29T{due}Z"
        body = (f"check-in: ok | slot={prefix}{role}@2026-11-29T{slot}Z | did=0 | blocked=0 "
                f"| ack=none | next={next_at}\n")
        return c(number, minutes, mailbox(role, "all", "STATUS", body, f"m{number}"))

    def read(self, *rows):
        return bh.run(ctx(rows), ["delivery"])

    def test_no_calendar_or_only_events_is_unverified(self):
        for rows in [[], [self.scheduled(1, 4, "15:30", None, prefix="event:")]]:
            result, = self.read(*rows)
            self.assertEqual(result.subject, "unknown")

    def test_silence_is_visible_before_another_report_arrives(self):
        a = self.scheduled(1, 115)
        ack = c(2, 1, mailbox("motion-orchestrator", "all", "ACK", "seen", "m2"))
        self.assertIn("delivery", bh.BOARD_SIGNALS)
        self.assertEqual(len(self.read(a, ack)), 1)
        finding, = self.read(a, ack)
        self.assertEqual(finding.refs, ["1"])
        self.assertIn("15:00", finding.detail)
        self.assertIn("motion-orchestrator", finding.subject)

    def test_replay_backfill_and_an_event_cannot_clear_a_due_slot(self):
        rows = [self.scheduled(1, 115), self.scheduled(2, 6, "14:00:00", "18:00"),
                self.scheduled(3, 5, "13:45", None), self.scheduled(4, 4, "15:20", None, prefix="event:")]
        finding, = self.read(*rows)
        self.assertIn("15:00", finding.detail)
        self.assertEqual(finding.refs[0], "1")
        self.assertIn("2", finding.refs)
        self.assertEqual(self.read(*rows, self.scheduled(5, 2, "15:00:00", "17:00", prefix="")), [])

    def test_same_run_board_and_role_only(self):
        a, b = self.scheduled(1, 115), self.scheduled(2, 4, "15:00", "17:00")
        a_ctx = ctx([a, b])
        a_ctx.posts[-1].board = 2
        self.assertEqual(bh.delivery(a_ctx)[0].refs, ["1"])
        a_ctx.posts[-1].board = 1
        a_ctx.posts[-1].run = "archive"
        self.assertEqual(bh.delivery(a_ctx)[0].refs, ["1"])
        a_ctx.board_runs[1] = "archive"
        self.assertEqual(bh.delivery(a_ctx), [])
        different = self.scheduled(3, 3, "15:00", "17:00", role="other-lead")
        self.assertEqual(self.read(a, different)[0].refs, ["1"])

    def test_early_wrong_role_malformed_ambiguous_and_future_post_do_not_clear(self):
        a = self.scheduled(1, 115)
        wrong = self.scheduled(2, 3, "15:00", None)
        wrong["body"] = wrong["body"].replace("slot:motion-", "slot:other-")
        cc = self.scheduled(3, 2, "15:00", None)
        cc["body"] = cc["body"].replace("type: STATUS", "cc: other\ntype: STATUS")
        dup = self.scheduled(4, 1, "15:00", None)
        dup["body"] += dup["body"].split("\n\n")[1]
        early = self.scheduled(5, 80, "15:00", "17:00")
        future = self.scheduled(6, -1, "15:00", "17:00")
        invalid = self.scheduled(7, 5, "25:00", "17:00")
        finding, = self.read(a, wrong, cc, dup, early, future, invalid)
        self.assertIn("15:00", finding.detail)
        self.assertEqual(finding.refs[0], "1")

    def test_unreadable_post_and_seconds_prompt_inspection_without_establishing_delivery(self):
        a = self.scheduled(1, 115)
        b = self.scheduled(2, 40, "15:00:00", "16:30:00")
        cc = self.scheduled(3, 10, "15:30", "16:00")
        cc["body"] = cc["body"].replace("type: STATUS", "cc: other\ntype: STATUS")
        result, = self.read(a, b, cc)
        self.assertEqual(result.refs, ["1", "2", "3"])
        self.assertIn("noncanonical next", result.detail)
        self.assertIn("sender unknown", result.detail)
        self.assertEqual(self.read(a, b, cc, self.scheduled(4, 3, "15:45", "17:00")), [])

    def test_invalid_prior_time_and_uncertain_records_before_the_source_are_not_followups(self):
        rows = [self.scheduled(1, 162, "12:00", "11:00"),
                self.scheduled(2, 136, "13:40", "25:00"), self.scheduled(3, 100)]
        result, = self.read(*rows)
        self.assertEqual(result.refs, ["3"])
        self.assertNotIn("Inspect later", result.detail)

    def test_scheduled_end_stops_obligation_and_handover_can_receive(self):
        a = self.scheduled(1, 115)
        b = self.scheduled(2, 9, "15:00", None)
        for row, name in [(a, "old"), (b, "new")]:
            row["body"] = row["body"].replace("to: all", f"from_session: {name}\nto: all\nto_session: all")
        self.assertEqual(self.read(a, b), [])
        self.assertEqual(self.read(self.scheduled(3, 100, due=None)), [])

    def test_one_role_counted_once_and_sample_cites_distinct_misses(self):
        rows = [self.scheduled(i, 110, role=f"r{i}-lead") for i in [1, 2, 3]]
        two = ctx(rows[:2])
        mirror = bh.parse(rows[0], 4)
        two.posts.append(mirror)
        self.assertFalse(any(f.subject == "shared delivery" for f in bh.delivery(two)))
        summary, *individual = self.read(*rows)
        self.assertEqual(summary.subject, "shared delivery")
        self.assertEqual(summary.refs, ["1", "2", "3"])
        self.assertEqual(len(individual), 3)
        self.assertIn("3 roles", summary.detail)

    def test_preserve_earliest_due_on_a_scheduled_update_before_due(self):
        a = self.scheduled(1, 115)
        b = self.scheduled(2, 75, "14:30", "17:00")
        self.assertIn("15:00", self.read(a, b)[0].detail)
        self.assertEqual(self.read(a, b, self.scheduled(3, 20, "15:05", "17:00")), [])

    def test_no_due_before_end_of_promised_minute_and_no_twelve_hour_cutoff(self):
        self.assertEqual(self.read(self.scheduled(1, 100, due="16:00")), [])
        self.assertEqual(self.read(self.scheduled(2, 100, due="17:00")), [])
        old = self.scheduled(3, 840, "01:00", "02:00")
        self.assertIn("02:00", self.read(old)[0].detail)


class ProgressTest(unittest.TestCase):
    def report(self, number, minutes, body):
        header = "check-in: ok | slot=x | did=0 | blocked=0 | ack=none | next=2026-11-29T18:00Z\n"
        return c(number, minutes, mailbox("release-19-lead", "all", "STATUS", header + body, f"m{number}"))

    def promise(self, due, link=1, state="PENDING"):
        return (f"LOOP: dev#1:test | {state} | owner=lane | receipt=https://github.com/x/y/pull/{link} "
                f"| expect=worker start@2026-11-29T{due}Z")

    def test_deadlines_and_reused_evidence(self):
        a = self.report(1, 180, self.promise("14:00"))
        b = self.report(2, 100, self.promise("15:00", state="VERIFIED_MOVING"))
        d = self.report(3, 10, self.promise("17:00", state="VERIFIED_MOVING"))
        findings = bh.run(ctx([a, b, d]), ["progress"])
        rendered = bh.render(findings)
        for expected in ["escalate one level", "reused movement", "14:00", "2 missed"]:
            self.assertIn(expected, rendered)
        self.assertIn("change method or holder", bh.render(bh.progress(ctx([a, self.report(4, 1, self.promise("14:00"))]))))

    def test_drop_resolution_and_revised_due(self):
        a = self.report(1, 45, self.promise("16:30"))
        b = self.report(2, 30, "no updates")
        self.assertIn("dropped", bh.render(bh.progress(ctx([a, b]))))
        change = self.report(3, 20, self.promise("18:00") + "\nrevised: dev#1:test 2026-11-29T16:30Z dependency")
        self.assertEqual(bh.progress(ctx([a, change])), [])
        done = self.report(4, 10, "resolved: dev#1:test https://github.com/x/y/pull/2\n"
                                 "did-ref: dev#1:test started https://github.com/x/y/pull/2")
        done["body"] = done["body"].replace("did=0", "did=1")
        self.assertEqual(bh.progress(ctx([a, b, done])), [])
        # A comment anchor is a downstream artifact, not the initiating subject,
        # so citing it again unchanged is still a self-echo.
        anchor = "https://github.com/x/y/pull/1#issuecomment-7"
        loop = self.report(5, 30, self.promise("16:30").replace("/pull/1", "/pull/1#issuecomment-7"))
        echo = self.report(6, 20, f"resolved: dev#1:test {anchor}\ndid-ref: dev#1:test started {anchor}")
        echo["body"] = echo["body"].replace("did=0", "did=1")
        self.assertIn("lacks new", bh.render(bh.progress(ctx([loop, echo]))))

    def test_carry_survives_session_change(self):
        from board_progress import check_continuity
        from types import SimpleNamespace
        first = self.promise("16:15")
        later = self.promise("17:00")
        old = SimpleNamespace(message_id="checkin:dev:lead:1", body=self.report(1, 20, first)["body"],
                              from_role="lead", message_type="STATUS")
        records = [(old, NOW)]
        with self.assertRaisesRegex(ValueError, "carry or resolve"):
            check_continuity(records, "lead", "unrelated")
        with self.assertRaisesRegex(ValueError, "preserve deadline"):
            check_continuity(records, "lead", later)
        check_continuity(records, "lead", later + "\nrevised: dev#1:test 2026-11-29T16:15Z test")
        check_continuity(records, "other", "")
        with self.assertRaisesRegex(ValueError, "movement receipt"):
            check_continuity(records, "lead", self.promise("16:15", state="VERIFIED_MOVING"))

    def test_closed_subject_resolves_its_own_receipt(self):
        from board_progress import check_continuity
        from types import SimpleNamespace
        # A subject closed without a merge or comment has no artifact distinct
        # from its own URL, so the receipt is the closure.
        subject = "https://github.com/x/y/pull/1"
        prior = self.report(1, 45, f"LOOP: dev#1:test | PENDING | owner=lane | receipt={subject} "
                                   f"| expect=worker start@2026-11-29T16:30Z")
        closed = self.report(2, 10, f"resolved: dev#1:test {subject}\n"
                                    f"did-ref: dev#1:test shipped {subject}")
        closed["body"] = closed["body"].replace("did=0", "did=1")
        self.assertEqual(bh.progress(ctx([prior, closed])), [])
        old = SimpleNamespace(message_id="checkin:dev:lead:1", body=prior["body"],
                              from_role="release-19-lead", message_type="STATUS")
        check_continuity([(old, NOW)], "release-19-lead", closed["body"])

    def test_unchanged_artifact_receipt_still_needs_downstream_evidence(self):
        from board_progress import check_continuity
        from types import SimpleNamespace
        anchor = "https://github.com/x/y/pull/1#issuecomment-7"
        prior = self.report(1, 45, f"LOOP: dev#1:test | PENDING | owner=lane | receipt={anchor} "
                                   f"| expect=worker start@2026-11-29T16:30Z")
        same = self.report(2, 10, f"resolved: dev#1:test {anchor}\n"
                                  f"did-ref: dev#1:test started {anchor}")
        same["body"] = same["body"].replace("did=0", "did=1")
        self.assertIn("lacks new", bh.render(bh.progress(ctx([prior, same]))))
        old = SimpleNamespace(message_id="checkin:dev:lead:1", body=prior["body"],
                              from_role="release-19-lead", message_type="STATUS")
        with self.assertRaisesRegex(ValueError, "downstream result to close"):
            check_continuity([(old, NOW)], "release-19-lead", same["body"])

    def test_incomplete_coverage_never_counts_as_success(self):
        self.assertIn("no check-ins", bh.render(bh.progress(ctx([]))))
        a = self.report(1, 20, self.promise("17:00"))
        a["body"] = a["body"].replace("18:00Z", "18:00:00Z").replace("did=0", "did=3")
        self.assertIn("0 distinct", bh.render(bh.progress(ctx([a]))))
        self.assertIn("seconds", bh.render(bh.progress(ctx([a]))))
        a["body"] = a["body"].replace("18:00:00Z", "bad")
        self.assertIn("invalid check-in", bh.render(bh.progress(ctx([a]))))

    def test_bad_envelope_unattributed_and_bad_loop_isolated(self):
        broken = self.report(1, 25, self.promise("15:00"))
        broken["body"] = "~~~text\n" + broken["body"]
        second = self.report(2, 20, "LOOP: malformed\n" + self.promise("15:30"))
        report = bh.render(bh.progress(ctx([broken, second])))
        self.assertIn("unreadable check-in envelope", report)
        self.assertIn("unreadable commitment", report)
        self.assertIn("15:30", report)
        self.assertNotIn("15:00", report)

    def test_gate_requires_real_merge_and_bad_read_stays_unknown(self):
        a = self.report(1, 10, "gate: org/dev#1\ngate: org/app#2\ngate: org/app#3")
        with patch("boards.api", side_effect=[{"state": "closed", "merged": False},
                                              {"merged": True, "merged_at": "2026-11-29T15:40:00Z"},
                                              ValueError("unavailable")]) as read:
            found = bh.run(ctx([a]), ["gates"])
        self.assertEqual(read.call_count, 3)
        self.assertIn("pending", found[0].detail)
        self.assertIn("downstream step now", found[1].detail)
        self.assertIn("unknown", found[2].detail)
        self.assertNotIn("unavailable", found[2].detail)

    def test_distinct_success_draw_skips_diagnosis_and_future(self):
        diagnosis = self.report(1, 10, "did-ref: a diagnosed https://github.com/x/y/pull/1")
        success = self.report(2, 5, "did-ref: b started https://github.com/x/y/pull/2")
        future = self.report(3, -5, "did-ref: c shipped https://github.com/x/y/pull/3")
        self.assertIn("unknown", bh.render(bh.run(ctx([diagnosis, future]), ["sample"])))
        self.assertIn("b started", bh.render(bh.run(ctx([diagnosis, success, future]), ["sample"])))

    def test_terminal_display_bounds_each_role_and_keeps_oldest_miss(self):
        items = [bh.Finding("progress", "lane", str(i)) for i in range(10)]
        items.append(bh.Finding("progress", "lane", "2 missed deadlines"))
        rendered = bh.render(items)
        self.assertIn("2 missed deadlines", rendered)
        self.assertIn("8 more", rendered)
        self.assertEqual(len(items), 11)

    def test_worker_stop_wins_over_start_and_retry_is_separate(self):
        def claim(n, minutes, holder):
            return c(n, minutes, mailbox("manager", "all", "STATUS",
                     f"RESERVATION A holder: {holder}\n\n<!-- otto:plan:30:task:A:holder:{holder} -->", f"m{n}"))
        a = claim(1, 180, "h1")
        start = c(2, 150, mailbox("dispatcher", "all", "ACK", "<!-- dispatch:h1:m1 -->", "m2", "m1"))
        stop = c(3, 5, mailbox("h1", "orchestrator", "BLOCKED", "BLOCKED A error", "m3"))
        self.assertIn("reserved", bh.render(bh.handoffs(ctx([a]))))
        self.assertIn("dispatched", bh.render(bh.handoffs(ctx([a, start]))))
        events = [a, start, stop]
        findings = bh.run(ctx(events), ["handoffs"])
        self.assertEqual(findings[0].refs, ["1", "3"])
        self.assertIn("BLOCKED", findings[0].detail)
        events += [c(4, 4, mailbox("orchestrator", "all", "RELEASE", "RELEASE A holder: h1", "m4")),
                   claim(5, 3, "h2"), c(6, 2, mailbox("h1", "orchestrator", "BLOCKED", "late", "m6"))]
        self.assertEqual(bh.handoffs(ctx(events)), [])
        self.assertEqual(bh.handoffs(ctx(events + [
            c(7, 1, mailbox("manager", "all", "MERGED", "MERGED A " + "a" * 40, "m7"))], hours=0)), [])

    def test_closed_stage_is_distinct_from_integrated(self):
        from board_progress import receipts
        subject = "https://github.com/x/y/pull/9"
        self.assertEqual(receipts(f"did-ref: dev#1:test closed {subject}"),
                         {("dev#1:test", "closed", subject)})
        self.assertEqual(receipts(f"did-ref: dev#1:test integrated {subject}"),
                         {("dev#1:test", "integrated", subject)})
        with self.assertRaisesRegex(ValueError, "expected did-ref"):
            receipts(f"did-ref: dev#1:test merged {subject}")


class ResolutionGrammarTest(unittest.TestCase):
    """`resolved:` accepts the grammar `check-in.md` §"Closing a loop" documents.

    The writer and the reader that clears the loop must agree, or a correct closure is
    refused at send time and the loop stays open as `DROPPED` on every later read.
    """

    STATUS = "RIGHT: LM-1 landed\nWRONG: none\nNOW: LM-2 next\nLAST: 12:39 ACCEPT\n"

    def loop(self, key, state="PENDING", due="16:30", receipt="https://github.com/x/y/pull/1"):
        return (f"LOOP: {key} | {state} | owner=lane | receipt={receipt} "
                f"| expect=worker start@2026-11-29T{due}Z")

    def report(self, number, minutes, body, did=0):
        header = f"check-in: ok | slot=x | did={did} | blocked=0 | ack=none | next=2026-11-29T18:00Z\n"
        return c(number, minutes, mailbox("release-19-lead", "all", "STATUS", header + body, f"m{number}"))

    def prepared(self, body):
        from board_progress import prepare
        return prepare(self.STATUS + body, slot="lane@2026-11-29T17:00Z", state="ok",
                       next_at="2026-11-29T18:00:00Z")

    def record(self, number, body):
        from types import SimpleNamespace
        return (SimpleNamespace(message_id=f"checkin:dev:lead:{number}", body=self.report(number, 20, body)["body"],
                                from_role="release-19-lead", message_type="STATUS"), NOW)

    def test_documented_space_bearing_closure_passes_writer_and_reader(self):
        from board_progress import check_continuity, commitments
        prior = self.report(1, 45, self.loop("my-org/app#41:ship today"))
        for line in ("resolved: my-org/app#41:ship today | verified", "resolved: my-org/app#41:ship today"):
            with self.subTest(line=line):
                text = self.prepared(f"{line}\n")
                self.assertEqual(commitments(text)[2], {"my-org/app#41:ship today": ""})
                check_continuity([self.record(1, self.loop("my-org/app#41:ship today"))], "release-19-lead", text)
                self.assertEqual(bh.progress(ctx([prior, self.report(2, 10, line)])), [])

    def test_space_bearing_closure_with_a_receipt_url_before_or_after_the_prose(self):
        from board_progress import commitments
        anchor = "https://github.com/x/y/pull/1#issuecomment-9"
        prior = self.report(1, 45, self.loop("my-org/app#41:ship today"))
        for line in (f"resolved: my-org/app#41:ship today {anchor}",
                     f"resolved: my-org/app#41:ship today | verified {anchor}"):
            with self.subTest(line=line):
                body = f"{line}\ndid-ref: my-org/app#41:ship implemented {anchor}"
                self.assertEqual(commitments(self.prepared(f"{body}\n"))[2], {"my-org/app#41:ship today": anchor})
                self.assertEqual(bh.progress(ctx([prior, self.report(2, 10, body, did=1)])), [])

    def test_bare_ref_without_a_url_is_accepted(self):
        from board_progress import check_continuity, commitments
        prior = self.report(1, 45, self.loop("dev#1:test"))
        text = self.prepared("resolved: dev#1:test\n")
        self.assertEqual(commitments(text)[2], {"dev#1:test": ""})
        check_continuity([self.record(1, self.loop("dev#1:test"))], "release-19-lead", text)
        self.assertEqual(bh.progress(ctx([prior, self.report(2, 10, "resolved: dev#1:test")])), [])

    def test_backtick_wrapped_ref_round_trips_as_otto_canonicalises_it(self):
        from otto.pulse_claims import resolved_ref
        from board_progress import commitments, resolution
        self.assertEqual(resolution("`dev#1:test` | verified")[0], resolved_ref("`dev#1:test` | verified"))
        prior = self.report(1, 45, self.loop("`dev#1:test`"))
        self.assertEqual(set(commitments(prior["body"])[0]), {"dev#1:test"})
        self.assertEqual(commitments(self.prepared("resolved: `dev#1:test`\n"))[2], {"dev#1:test": ""})
        self.assertEqual(bh.progress(ctx([prior, self.report(2, 10, "resolved: `dev#1:test` | verified")])), [])

    def test_single_token_resolution_still_needs_its_matching_downstream_did_ref(self):
        resolved = "resolved: dev#1:test https://github.com/x/y/pull/2\n"
        for refs in ("", "did-ref: other#3 started https://github.com/x/y/pull/2\n",
                     "did-ref: dev#1:test started https://github.com/x/y/pull/3\n"):
            with self.subTest(refs=refs), self.assertRaisesRegex(ValueError, "matching did-ref"):
                self.prepared(resolved + refs)
        self.prepared(resolved + "did-ref: dev#1:test shipped https://github.com/x/y/pull/2\n")

    def test_space_bearing_receipt_re_cited_unchanged_is_still_a_self_echo(self):
        anchor = "https://github.com/x/y/pull/1#issuecomment-9"
        prior = self.report(1, 45, self.loop("my-org/app#41:ship today", receipt=anchor))
        same = self.report(2, 10, f"resolved: my-org/app#41:ship today {anchor}\n"
                                  f"did-ref: my-org/app#41:ship started {anchor}", did=1)
        self.assertIn("lacks new", bh.render(bh.progress(ctx([prior, same]))))

    def test_empty_and_duplicate_resolutions_are_refused(self):
        from board_progress import commitments
        for body in ("resolved: dev#1:test\nresolved: `dev#1:test`\n", "resolved: | verified\n",
                     "resolved:\n", "resolved: ` `\n"):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, r"expected resolved"):
                commitments(body)

    def test_invalid_loop_state_names_every_accepted_state(self):
        from board_progress import commitments
        for state in ("DELIVERED", "CLOSED", "ADOPTED"):
            with self.subTest(state=state):
                with self.assertRaisesRegex(ValueError, r"PENDING\|VERIFIED_MOVING\|RE_STALLED") as caught:
                    commitments(self.loop("dev#1:test", state=state))
                self.assertIn("owner, receipt URL and expect@UTC", str(caught.exception))


class RevisionGrammarTest(unittest.TestCase):
    """`revised:` names its loop ref exactly as `LOOP:` does.

    `LOOP:` accepts a ref carrying spaces, so `revised: <key> <first-UTC-deadline> <reason>`
    must accept the same ref (canonicalised by `loop_ref`). Refusing it at send time left the
    deadline change unrecorded instead of preserving the original deadline and its reason.
    """

    STATUS = "RIGHT: LM-1 landed\nWRONG: none\nNOW: LM-2 next\nLAST: 12:39 ACCEPT\n"

    def loop(self, key, due="16:30"):
        return (f"LOOP: {key} | PENDING | owner=lane | receipt=https://github.com/x/y/pull/1 "
                f"| expect=worker start@2026-11-29T{due}Z")

    def report(self, number, minutes, body):
        header = "check-in: ok | slot=x | did=0 | blocked=0 | ack=none | next=2026-11-29T18:00Z\n"
        return c(number, minutes, mailbox("release-19-lead", "all", "STATUS", header + body, f"m{number}"))

    def prepared(self, body):
        from board_progress import prepare
        return prepare(self.STATUS + body, slot="lane@2026-11-29T17:00Z", state="ok",
                       next_at="2026-11-29T18:00:00Z")

    def record(self, number, body):
        from types import SimpleNamespace
        return (SimpleNamespace(message_id=f"checkin:dev:lead:{number}", body=self.report(number, 20, body)["body"],
                                from_role="release-19-lead", message_type="STATUS"), NOW)

    def test_space_bearing_loop_ref_is_revisable(self):
        from board_progress import check_continuity, commitments
        key = "my-org/app#41:ship today"
        # The reason may name further timestamps: the deadline is the first UTC boundary.
        revision = f"revised: {key} 2026-11-29T16:30Z moved, next read 2026-11-30T09:00Z"
        prior = self.report(1, 45, self.loop(key))
        text = self.prepared(f"{self.loop(key, due='18:00')}\n{revision}\n")
        loops, revisions, _ = commitments(text)
        self.assertEqual(set(loops), {key})
        self.assertEqual(revisions, {key: datetime(2026, 11, 29, 16, 30, tzinfo=timezone.utc)})
        check_continuity([self.record(1, self.loop(key))], "release-19-lead", text)
        change = self.report(2, 20, f"{self.loop(key, due='18:00')}\n{revision}")
        self.assertEqual(bh.progress(ctx([prior, change])), [])

    def test_backticked_space_bearing_ref_round_trips_as_otto_canonicalises_it(self):
        from board_progress import commitments
        key = "banodoco/astrid-dev record PR `records/x`"
        prior = self.report(1, 45, self.loop(key))
        self.assertEqual(set(commitments(prior["body"])[0]), {"banodoco/astrid-dev record PR records/x"})
        text = self.prepared(f"{self.loop(key, due='18:00')}\n"
                             f"revised: {key} 2026-11-29T16:30Z moved deadline\n")
        loops, revisions, _ = commitments(text)
        self.assertEqual(set(revisions), {"banodoco/astrid-dev record PR records/x"})
        self.assertEqual(set(revisions), set(loops))
        self.assertEqual(bh.progress(ctx([prior, self.report(2, 20, text.split("\n", 1)[1])])), [])

    def test_single_token_revision_is_unchanged(self):
        from board_progress import commitments
        text = self.prepared(f"{self.loop('dev#1:test', due='18:00')}\n"
                             f"revised: dev#1:test 2026-11-29T16:30Z dependency\n")
        self.assertEqual(commitments(text)[1], {"dev#1:test": datetime(2026, 11, 29, 16, 30, tzinfo=timezone.utc)})

    def test_malformed_revisions_are_still_refused(self):
        from board_progress import commitments
        for body in ("revised: dev#1:test 2026-11-29T16:30Z\n",
                     "revised: dev#1:test 2026-11-29T16:30Z \n",
                     "revised:\n",
                     "revised: 2026-11-29T16:30Z reason\n",
                     "revised:  2026-11-29T16:30Z reason\n",
                     "revised: ` ` 2026-11-29T16:30Z reason\n",
                     "revised: my-org/app#41:ship today 2026-11-29T16:30 reason\n",
                     "revised: my-org/app#41:ship today 16:30Z reason\n"):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, r"expected revised"):
                commitments(body)
        with self.assertRaisesRegex(ValueError, r"expected revised"):
            commitments("revised: dev#1:test 2026-11-29T16:30Z one\n"
                        "revised: `dev#1:test` 2026-11-29T16:30Z two\n")

    def test_revising_an_unknown_loop_is_refused(self):
        for body in ("revised: my-org/app#41:ship today 2026-11-29T16:30Z reason\n",
                     "revised: dev#1:test 2026-11-29T16:30Z reason\n"):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "revise only an open loop"):
                self.prepared(body)


class IntakeTest(unittest.TestCase):
    def setUp(self):
        from types import SimpleNamespace
        from test_lane_briefs import plan_text, release_text

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = self.root / "plans/66-alpha"
        self.plan.mkdir(parents=True)
        self.release = self.root / "releases/19.md"
        self.release.parent.mkdir()
        self.page = release_text(19, "- [Plan 66](../plans/66-alpha/plan.md) — (rows from Release 18: A) Continue")
        self.release.write_text(self.page)
        self.header = plan_text("active").replace("Ada", "alpha-orchestrator")
        (self.plan / "plan.md").write_text(self.header)
        self.tasks = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                      "| --- | --- | --- | --- | --- | --- |\n"
                      "| A Land changes on `release/19/main` | X | none | src | check | [ ] |\n")
        (self.plan / "tasks.md").write_text(self.tasks)
        self.lane()
        self.ctx = bh.Context("19", NOW, [], self.root)
        workspace = SimpleNamespace(root=self.root, paths={"projects": self.root / "plans"})
        for guard in (patch("release_status._workspace", return_value=workspace),
                      patch.dict("os.environ", ASTRID_DEV_REPOSITORY="fixture/dev"),
                      patch("otto_dev._dev_api", side_effect=AssertionError("unexpected network read"))):
            guard.start()
            self.addCleanup(guard.stop)

    def lane(self, release="19", plans="66", state="running"):
        from test_lane_briefs import brief

        folder = self.root / "releases" / release / "briefs"
        folder.mkdir(parents=True, exist_ok=True)
        text = brief(releases=release, state=state, rows=(("66-alpha", release),), go="given")
        text = text.replace("route X; session not yet started", "`alpha-orchestrator`")
        if plans:
            text = text.replace("## Roles\n", f"## Roles\n\n- **Dispatcher:** `alpha-dispatcher`. Plans: {plans}.\n")
        (folder / "alpha.md").write_text(text)
        (self.plan / "inputs.md").write_text(
            f"**Run start:** Lane [alpha](../../releases/{release}/briefs/alpha.md): "
            "the brief records the owner's go, authority and limits.\n")

    def notes(self):
        return [f.detail for f in bh.run(self.ctx, ["intake"])]

    def test_local_only_and_advisory(self):
        self.assertIn("intake", bh.REVIEW_SIGNALS)
        self.assertNotIn("intake", bh.BOARD_SIGNALS)
        self.assertEqual(self.notes(), [])
        self.lane(plans="77")
        self.assertIn("dispatcher omits", self.notes()[0])
        self.lane(plans=None)  # A non-dispatcher lane may manage cards separately.
        self.assertEqual(self.notes(), [])

    def test_explicit_report_never_contacts_a_board_or_blocks_another_lane(self):
        import contextlib
        import io
        import json
        import boards

        self.lane(plans="77")
        output = io.StringIO()
        with patch.object(bh, "ROOT", self.root), patch.object(bh, "health_boards", side_effect=AssertionError), \
                contextlib.redirect_stdout(output):
            self.assertEqual(boards.main(["health", "release-19", "--only", "intake", "--json"]), 0)
        self.assertEqual([x["subject"] for x in json.loads(output.getvalue())], ["Plan 66"])

    def test_dispatcher_enrollment_can_wait_for_a_named_predecessor(self):
        self.lane(plans="77")
        tasks = self.tasks.replace("| none |", "| B |") + "| B Supply fixture | X | none | src | check | [ ] |\n"
        (self.plan / "tasks.md").write_text(tasks)
        self.assertEqual(self.notes(), [])
        (self.plan / "tasks.md").write_text(tasks.replace("B Supply fixture | X | none | src | check | [ ]",
                                                         "B Supply fixture | X | none | src | check | [x]"))
        self.assertIn("dispatcher omits", self.notes()[0])

    def test_transfer_separate_from_canonical_cards_and_landings(self):
        (self.root / "releases/19/briefs/alpha.md").unlink()
        self.lane("18")
        self.release.write_text(self.page.replace(": A)", ": A, P1-C1)"))
        (self.plan / "tasks.md").write_text(self.tasks.replace("19/main", "17/main") +
            "\n| Task / owner | Depends on | Outcome and focused proof | Progress |\n"
            "| --- | --- | --- | --- |\n| P1-C1 Provider | gate | proof | [ ] |\n")
        found = "\n".join(self.notes())
        self.assertIn("Run start resolves to alpha R18", found)
        self.assertIn("P1-C1 is included but absent", found)
        self.assertIn("A still targets release/17/main", found)

    def test_stale_owner_and_qualified_alias(self):
        self.release.write_text(self.page.replace("rows from Release 18: A", "from Release 18, owner, 1 Dec 2026"))
        path = self.plan / "plan.md"
        path.write_text(self.header.replace("alpha-orchestrator", "old-alpha-orchestrator"))
        self.assertIn("Owner", self.notes()[0])
        path.write_text(self.header.replace("alpha-orchestrator", "handoff to `alpha-orchestrator` (confirmed)"))
        self.assertEqual(self.notes(), [])

    def test_held_moved_and_closed_landings_are_quiet(self):
        self.lane(plans="77")
        for value in ("[ ] blocked: historical release", "[ ] waiting on approval", "[x] landed",
                      "Release 20 (owner, 1 Dec 2026) — [ ]"):
            with self.subTest(progress=value):
                text = self.tasks.replace("19/main", "17/main").replace("[ ]", value)
                (self.plan / "tasks.md").write_text(text)
                self.assertEqual(self.notes(), [])

    def test_later_handoff_unopened_or_inactive_plan_and_old_comparison(self):
        (self.plan / "tasks.md").write_text(self.tasks.replace("check", "compare release/17/main"))
        self.assertEqual(self.notes(), [])
        self.lane(plans="77")
        for body in (self.page.replace("1 Dec 2026, owner", "not yet set"), self.page.replace("Draft", "Final"),
                     self.page.replace("(rows from Release 18: A) ", "")):
            self.release.write_text(body)
            self.assertEqual(self.notes(), [])
        self.release.write_text(self.page)
        (self.plan / "plan.md").write_text(self.header.replace("active", "paused"))
        self.assertEqual(self.notes(), [])
        (self.plan / "plan.md").write_text(self.header)
        self.lane(state="paused", plans="77")
        self.assertEqual(self.notes(), [])
        self.lane("20", plans="77")
        self.assertEqual(self.notes(), [])

    def test_unresolved_release_is_a_finding_only_for_an_expected_assignment(self):
        from types import SimpleNamespace
        plan = SimpleNamespace(lane=None, release=None)
        with patch("release_status._context", return_value=plan):
            self.assertIn("no resolved release", self.notes()[0])
            with patch("release_status.lanes_for_release", return_value={}):
                self.assertEqual(self.notes(), [])

    def test_one_unreadable_plan_does_not_hide_another(self):
        missing = "- [Plan 67](../plans/67-missing/plan.md) — (rows from Release 18: B) Continue\n"
        self.release.write_text(self.page.replace("- [Plan 66]", missing + "- [Plan 66]"))
        self.lane(plans="77")
        findings = bh.run(self.ctx, ["intake"])
        self.assertEqual([x.subject for x in findings], ["Plan 67", "Plan 66"])
        self.assertIn("dispatcher omits", findings[1].detail)


if __name__ == "__main__":
    unittest.main()
