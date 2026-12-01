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

    def test_unanswered_until_a_later_post_cites_or_replies(self):
        asks = [c(10, 90, "REQUEST x-orchestrator to: release-16-lead — one"),
                c(11, 90, mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "two", "m-2")),
                c(12, 90, "REQUEST x-orchestrator to: release-16-lead — three")]
        answers = [c(20, 30, "DECISION release-16-lead to: x-orchestrator, answering 10."),
                   c(21, 30, mailbox("h3-orchestrator", "h3-p66-manager", "RESUME", "ok", "m-3", reply_to="m-2"))]
        found = bh.unanswered(ctx(asks + answers))
        self.assertEqual([f.refs for f in found], [["12"]])
        self.assertIn("(the Lead)", found[0].subject)

    def test_load_counts_asks_per_sender_hour(self):
        many = [c(i, 10 + i, mailbox("h3-p66-manager", "h3-orchestrator", "REQUEST", "q")) for i in range(1, 9)]
        self.assertEqual(len(bh.load(ctx(many, hours=2))), 1)
        self.assertEqual(bh.load(ctx(many[:7], hours=2)), [])

    def test_flags_line_only_after_the_rule_began(self):
        posts = [c(1, 100, "STATUS a-manager to: b"), c(2, 10, "STATUS a-manager to: b"), c(3, 5, "STATUS c-manager to: b\nflags: raised 0")]
        found = bh.flags_line(ctx(posts, flags_since=NOW - timedelta(minutes=60)))
        self.assertEqual([(f.subject, f.refs) for f in found], [("a-manager", ["2"])])
        self.assertEqual(bh.flags_line(ctx(posts)), [])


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

    def test_merged_without_accept_only_for_review_stops(self):
        # A unit's route never calls for a review: only a review stop (38-RS) needs an ACCEPT post.
        posts = [c(5, 45, "MERGED 38-02 on plan-38"), c(3, 30, "MERGED 38-01 on plan-38"), c(4, 20, "MERGED 38-07 on plan-38")]
        self.assertEqual(bh.merged_without_accept(ctx(posts, self.root)), [])
        posts = [c(2, 40, "MERGED 38-RS on plan-38")]
        found = bh.merged_without_accept(ctx(posts, self.root))
        self.assertEqual([f.subject for f in found], ["38-RS"])
        posts = [c(1, 50, "ACCEPT — 38-RS reviewed"), c(2, 40, "MERGED 38-RS on plan-38")]
        self.assertEqual(bh.merged_without_accept(ctx(posts, self.root)), [])


if __name__ == "__main__":
    unittest.main()
