import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone
from unittest import mock

import boards
import gh_cache
import pin_broadcast as relay

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
BODY = """| Role | Mailbox name | Who |
| --- | --- | --- |
| Lead | `r15-release-lead` | Claude session `session_LEAD1` |
| Orchestrator | `r15-p87-orchestrator` | lane session `session_ORCH1`: writes packets |
| Manager | `r15-p87-manager-1` | Starts sessions |
| Packet sessions | `r15-<packet>-<n>` | One packet each |
"""
BOARD = {"title": "board: release 15 plan 87", "number": 1776, "body": BODY}


def comment(when, sender, extra=""):
    return {"created_at": when, "body": f"run: r15\nfrom: x\nfrom_session: {sender}\nto: all\n\n{extra}"}


FIXTURE = json.loads(json.dumps([
    comment("2026-11-24T11:30:00Z", "r15-p87-orchestrator", "session: session_ORCH2"),
    comment("2026-11-24T08:00:00Z", "r15-p87-orchestrator"),
    comment("2026-11-24T11:00:00Z", "session_PKT9"),
    comment("2026-11-24T05:00:00Z", "r15-P87-01-1"),
]))


class BoardsTest(unittest.TestCase):
    def test_table_skips_placeholders_and_header(self):
        self.assertEqual(boards.parse_table(BODY), {
            "r15-release-lead": "session_LEAD1", "r15-p87-orchestrator": "session_ORCH1", "r15-p87-manager-1": None})

    def test_posts_keep_last_time_and_newest_announce(self):
        p = boards.parse_posts(FIXTURE)
        self.assertEqual(p["r15-p87-orchestrator"], {"last": "2026-11-24T11:30:00Z", "session": "session_ORCH2"})
        self.assertEqual(p["session_PKT9"]["session"], "session_PKT9")

    def test_flags(self):
        rows = {r["name"]: r for r in boards.rows_for(BOARD, FIXTURE, NOW)}
        self.assertEqual(rows["r15-p87-orchestrator"]["flags"], [])
        self.assertEqual(rows["r15-p87-orchestrator"]["session"], "session_ORCH2")
        self.assertEqual(rows["r15-p87-orchestrator"]["age_hours"], 0.5)
        self.assertEqual(rows["r15-P87-01-1"]["flags"], ["QUIET"])
        self.assertEqual(rows["r15-p87-manager-1"]["flags"], ["STALE-ROSTER"])
        self.assertEqual(rows["r15-release-lead"]["session"], "session_LEAD1")
        self.assertNotIn("STALE-ROSTER", rows["r15-P87-01-1"]["flags"])

    def test_find_boards_filters_titles_and_roster_output(self):
        items = [{"title": "board: release 15 lead", "number": 2}, {"title": "board: release 150 x", "number": 3},
                 {"title": "board: release 15", "number": 1}]
        with mock.patch.object(boards, "api", return_value={"items": items}):
            self.assertEqual([b["number"] for b in boards.find_boards("15")], [1, 2])
        text = boards.render(boards.rows_for(BOARD, FIXTURE, NOW))
        self.assertIn("STALE-ROSTER", text)
        self.assertIn("r15-p87-orchestrator", text)

    def test_roster_finds_lane_boards_for_briefs_listing_the_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            briefs = root / "releases" / "16" / "briefs"
            briefs.mkdir(parents=True)
            for lane, releases in (("h3", "16, continuing in 17"), ("later", "17")):
                (briefs / f"{lane}.md").write_text(
                    f"# Lane brief — {lane}\n\n**Lane:** {lane}\n**Releases:** {releases}\n\n## Outcome\n\nFixture.\n",
                    encoding="utf-8")
            items = {"board: lane h3": [{"title": "board: lane h3", "number": 2100},
                                       {"title": "board: lane h3 plan 66", "number": 2102}],
                     "board: release 16": [{"title": "board: release 16 plan 66", "number": 2101},
                                           {"title": "board: lane h3 old", "number": 2999}]}
            queries = []

            def fake_api(path):
                queries.append(path)
                key = "board: lane h3" if "lane%20h3" in path else "board: release 16"
                return {"items": items.get(key, [])}

            with mock.patch.object(boards, "api", side_effect=fake_api):
                found = boards.find_boards("16", root)
                self.assertEqual([b["title"] for b in found],
                                 ["board: lane h3", "board: release 16 plan 66", "board: lane h3 plan 66"])
                self.assertEqual(boards.lane_names("16", root), ["h3"])
                self.assertEqual(boards.lane_names("17", root), ["h3", "later"])
                self.assertFalse(any("later" in q for q in queries))

    def test_repository_override_controls_board_queries(self):
        with mock.patch.dict("os.environ", {"ASTRID_DEV_REPOSITORY": "other-owner/workspace-dev"}):
            with mock.patch.object(boards, "api", return_value={"items": []}) as api:
                self.assertEqual(boards.find_boards("15"), [])
                self.assertIn("repo:other-owner%2Fworkspace-dev", api.call_args[0][0])
            with mock.patch.object(boards, "api_pages", return_value=[]) as pages:
                self.assertEqual(boards.comments(5), [])
                self.assertIn("/repos/other-owner/workspace-dev/issues/5/comments", pages.call_args[0][0])

    def test_api_without_the_cache_reads_public_rest_where_gh_is_not_logged_in(self):
        path = "/repos/banodoco/astrid-dev/issues/5/comments"
        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0", "GH_TOKEN": ""}), \
                mock.patch.object(boards.shutil, "which", return_value="/usr/bin/gh"):
            with mock.patch.object(boards.subprocess, "run", return_value=subprocess.CompletedProcess(
                    [], 0, stdout='[{"id": 1}]', stderr="")) as run:
                self.assertEqual(boards.api(path), [{"id": 1}])
            self.assertEqual(run.call_args.args[0], ["gh", "api", path])
            refused = subprocess.CompletedProcess([], gh_cache.AUTH_EXIT, stdout="", stderr="gh: log in")
            with mock.patch.object(boards.subprocess, "run", return_value=refused), \
                    mock.patch.object(gh_cache, "public_read", return_value=[]) as public:
                self.assertEqual(boards.api(path), [])
            public.assert_called_once_with(path)

    def test_a_list_read_is_one_paginated_call(self):
        """A board walk is one `gh api --paginate` process, not one per page (#6437 item 1)."""
        with mock.patch.object(boards.gh_cache, "get_pages", return_value=[{"n": 1}]) as walk:
            self.assertEqual(boards.api_pages("/repos/o/r/issues/5/comments?per_page=100"), [{"n": 1}])
        walk.assert_called_once_with("/repos/o/r/issues/5/comments?per_page=100")

    def test_a_list_read_walks_pages_where_the_cache_is_off(self):
        pages = [[{"n": i} for i in range(100)], [{"n": 100}]]
        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0", "GH_TOKEN": ""}), \
                mock.patch.object(boards.shutil, "which", return_value="/usr/bin/gh"), \
                mock.patch.object(boards, "api", side_effect=pages) as api:
            self.assertEqual(len(boards.api_pages("/repos/o/r/issues/5/comments?per_page=100")), 101)
        self.assertIn("comments?per_page=100&page=2", api.call_args[0][0])


    def test_board_cutover_excludes_the_still_open_archive(self):
        old = {"title": "board: release 18 lead (archived, see #6098)", "number": 4341, "state": "open"}
        new = {"title": "board: release 18 lead", "number": 6098}
        with mock.patch.object(boards, "api", return_value={"items": [new, old]}), \
                mock.patch.object(boards, "lane_names", return_value=[]):
            self.assertEqual(boards.find_boards("18"), [new])
        for issue in (old, dict(new, state="closed")):
            with self.assertRaisesRegex(ValueError, "archived or closed"):
                boards.check_root_run(issue, "org/repo", issue["number"], "r18")

    def test_find_boards_discovers_initiative_lead_board(self):
        initiative = {
            "title": "board: initiative lead — Astrid Programme & Cross-Release Intake",
            "number": 5476,
        }
        other = {"title": "board: initiative notes", "number": 9999}
        r18 = {"title": "board: release 18 lead", "number": 4341}

        def fake_api(path):
            if "initiative%20lead" in path:
                return {"items": [initiative, other]}
            if "release%2018" in path:
                return {"items": [r18]}
            return {"items": []}

        with mock.patch.object(boards, "api", side_effect=fake_api), \
                mock.patch.object(boards, "lane_names", return_value=[]):
            self.assertEqual([b["number"] for b in boards.find_initiative_boards()], [5476])
            self.assertEqual([b["number"] for b in boards.find_boards("initiative")], [5476])
            self.assertEqual([b["number"] for b in boards.find_boards("18")], [4341, 5476])

IDENTITY = {"name": "r17-p87-manager-1", "session": "session_MGR1", "run": "r17", "board": 2696}


class MailboxTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "identity.json"
        patcher = mock.patch.dict("os.environ", {"ASTRID_BOARD_IDENTITY": str(self.path)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.dir.cleanup)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = boards.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_identity_path_override_or_named_never_shared(self):
        self.assertEqual(boards.identity_path(), self.path)
        with mock.patch.dict("os.environ", {"ASTRID_BOARD_IDENTITY": ""}):
            self.assertEqual(boards.identity_path("r17-p87-manager"),
                             Path.home() / ".config" / "astrid" / "identities" / "r17-p87-manager.json")
            with self.assertRaisesRegex(ValueError, "--as"):
                boards.identity_path()
            with self.assertRaisesRegex(ValueError, "full mailbox name"):
                boards.identity_path("manager")

    def test_two_sessions_on_one_home_keep_their_own_identity(self):
        home = Path(self.dir.name) / "home"
        with mock.patch.dict("os.environ", {"ASTRID_BOARD_IDENTITY": "", "HOME": str(home)}):
            for name in ("h3-p116-manager", "r16-p31-manager"):
                code, _, err = self.run_main("whoami", "--set", f"name={name}", f"session={name}", "run=r17", "board=2696")
                self.assertEqual(code, 0, err)
            # No --as: refused, rather than posting under whichever session wrote last.
            code, _, err = self.run_main("post", "--to", "all", "--type", "STATUS", "--text", "x", "--dry-run")
            self.assertEqual(code, 1)
            self.assertIn("--as", err)
            code, out, _ = self.run_main("post", "--as", "r16-p31-manager", "--to", "all", "--type", "STATUS",
                                         "--text", "x", "--dry-run")
            self.assertEqual(code, 0)
            self.assertIn("from: r16-p31-manager\n", out)
            self.assertIn("Signed: r16-p31-manager", out)

    def test_whoami_sets_merges_and_prints(self):
        self.assertEqual(self.run_main("whoami")[0], 1)
        code, out, _ = self.run_main("whoami", "--set", "name=r17-p87-manager-1", "session=session_MGR1", "run=r17", "board=2696")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), IDENTITY)
        boards.save_identity({**IDENTITY, "read": {"2696": 5}})
        self.run_main("whoami", "--set", "board=3000")
        self.assertEqual(boards.load_identity(), {**IDENTITY, "board": 3000, "read": {"2696": 5}})
        for bad in ("name=manager", "board=x", "session=two words", "colour=red"):
            with self.subTest(bad=bad):
                code, _, err = self.run_main("whoami", "--set", bad)
                self.assertEqual(code, 1)
                self.assertTrue(err)

    def test_compose_builds_a_header_health_reads_back(self):
        import board_health
        body = boards.compose(IDENTITY, to="release-17-lead", to_session="all", kind="REQUEST", reply_to="none",
                              text="Please review #12.\n", message_id="m-1")
        self.assertEqual(body, "run: r17\nmessage_id: m-1\nfrom: r17-p87-manager-1\nfrom_session: session_MGR1\n"
                               "to: release-17-lead\nto_session: all\ntype: REQUEST\nreply_to: none\n\n"
                               "Please review #12.\n\nSigned: r17-p87-manager-1")
        post = board_health.parse({"id": 1, "created_at": "2026-12-06T00:00:00Z", "body": body}, 2696)
        self.assertEqual((post.sender, post.to, post.type, post.message_id, post.malformed),
                         ("r17-p87-manager-1", "release-17-lead", "REQUEST", "m-1", ""))
        fresh = boards.compose(IDENTITY, to="all", to_session="all", kind="STATUS", reply_to="none", text="x")
        self.assertRegex(boards.header_value(fresh, "message_id"), r"^[0-9a-f-]{36}$")

    def test_post_refuses_what_would_not_parse_and_dry_run_posts_nothing(self):
        boards.save_identity(IDENTITY)
        with mock.patch.object(boards, "create_comment") as create:
            for argv in (["--type", "NOPE", "--text", "x"], ["--type", "STATUS", "--text", "  "],
                         ["--type", "STATUS", "--reply-to", "m-1\nto: x", "--text", "x"]):
                with self.subTest(argv=argv):
                    code, out, err = self.run_main("post", "--to", "all", *argv)
                    self.assertEqual((code, out), (1, ""))
                    self.assertIn("refused", err)
            code, out, _ = self.run_main("post", "--to", "all", "--type", "STATUS", "--text", "hello", "--dry-run")
            create.assert_not_called()
        self.assertEqual(code, 0)
        self.assertIn("from: r17-p87-manager-1\nfrom_session: session_MGR1\n", out)
        self.assertTrue(out.rstrip().endswith("hello\n\nSigned: r17-p87-manager-1"))

    def test_status_preview_advises_on_missing_cursors_and_counts_without_posting(self):
        for sender in ("release-18-lead", "timeline-fit-orchestrator"):
            boards.save_identity(dict(IDENTITY, name=sender))
            with self.subTest(sender=sender), mock.patch.object(boards, "create_comment") as create:
                args = ("post", "--to", "all", "--type", "STATUS", "--dry-run", "--text")
                code, body, err = self.run_main(*args, "flags: none\ncursor: #9200 latest")
                self.assertEqual(code, 0)
                self.assertIn("Check flags", err)
                self.assertIn("Check cursor", err)
                self.assertNotIn("Check cursor", body)
                code, _, err = self.run_main(*args, "flags: raised 0 (0 up a level, 0 to the owner), "
                                              "answered 0, sent back 0, doc gaps fixed 0\ncursor: #9200=90 #4341=80")
                self.assertEqual((code, err), (0, ""))
                create.assert_not_called()

    def test_post_reads_a_file_and_calls_gh_issue_comment(self):
        boards.save_identity(IDENTITY)
        text = Path(self.dir.name) / "m.txt"
        text.write_text("from file\n", encoding="utf-8")
        done = mock.Mock(stdout="https://github.com/banodoco/astrid-dev/issues/9#issuecomment-777\n")
        with mock.patch.dict("os.environ", {"ASTRID_DEV_REPOSITORY": "banodoco/astrid-dev"}), \
                mock.patch.object(boards, "api", return_value={"body": "Board\n\nrun: example"}) as read, \
                mock.patch.object(boards.subprocess, "run", return_value=done) as run:
            code, out, _ = self.run_main("post", "--to", "all", "--type", "STATUS", "--file", str(text), "--board", "9")
        read.assert_called_once_with("/repos/banodoco/astrid-dev/issues/9")
        self.assertEqual((code, out.strip()), (0, "777"))
        argv, kwargs = run.call_args
        self.assertEqual(argv[0], ["gh", "issue", "comment", "9", "--repo", "banodoco/astrid-dev", "--body-file", "-"])
        self.assertIn("from file", kwargs["input"])
        self.assertTrue(kwargs["check"])

    def test_carried_root_protects_ordinary_replies_too(self):
        boards.save_identity(dict(IDENTITY, run="new-lane"))
        issue = {"title": "Lane", "body": "Lane\r\nrun: old-lane\r\n\r\nrun: example"}
        with mock.patch.dict(os.environ, {"ASTRID_DEV_REPOSITORY": "banodoco/astrid-dev"}), \
                mock.patch.object(boards, "api", return_value=issue), \
                mock.patch.object(boards.subprocess, "run") as send:
            code, _, err = self.run_main("post", "--to", "all", "--type", "RESPONSE",
                                         "--text", "receipt", "--board", "9")
        self.assertEqual(code, 1)
        self.assertIn("declares run old-lane", err)
        send.assert_not_called()

    def test_create_comment_rejects_unexpected_permalink_output(self):
        bad_outputs = (
            "",
            "https://github.com/other/repo/issues/9#issuecomment-777\n",
            "https://github.com/banodoco/astrid-dev/issues/10#issuecomment-777\n",
            "https://github.com/banodoco/astrid-dev/issues/9\n",
        )
        with mock.patch.dict("os.environ", {"ASTRID_DEV_REPOSITORY": "banodoco/astrid-dev"}):
            for stdout in bad_outputs:
                with self.subTest(stdout=stdout), \
                        mock.patch.object(boards.subprocess, "run", return_value=mock.Mock(stdout=stdout)):
                    with self.assertRaisesRegex(ValueError, "unexpected `gh issue comment` output"):
                        boards.create_comment(9, "body")

    def test_one_directed_reply_preserves_identity_and_verifies_the_live_destination(self):
        boards.save_identity(IDENTITY)
        done = mock.Mock(stdout="https://github.com/banodoco/astrid-dev/issues/9#issuecomment-777\n")
        args = ["post", "--board", "9", "--board-run", "original", "--to", "lane",
                "--to-session", "worker", "--type", "REQUEST", "--text", "receipt"]
        with mock.patch.dict(os.environ, {"ASTRID_DEV_REPOSITORY": "banodoco/astrid-dev"}), \
                mock.patch.object(boards, "api") as read, mock.patch.object(boards.subprocess, "run", return_value=done) as send:
            self.assertEqual(self.run_main(*args, "--dry-run")[0], 0)
            read.assert_not_called()
            for issue in ({"body": "run: different"}, {"body": "Heading\n\nrun: example"},
                          {"state": "closed", "body": "run: original"}):
                read.return_value = issue
                self.assertEqual(self.run_main(*args)[0], 1)
            self.assertEqual(self.run_main(*args, "--type", "STATUS", "--slot", "test")[0], 1)
            send.assert_not_called()
            read.return_value = {"body": "run: original\n\nNote."}
            self.assertEqual(self.run_main(*args)[0:2], (0, "777\n"))
            send.assert_called_once()
            self.assertIn("run: original\n", send.call_args.kwargs["input"])
            self.assertIn("to_session: worker\n", send.call_args.kwargs["input"])
        self.assertEqual(boards.load_identity(), IDENTITY)

    def test_inbox_lists_mine_and_advances_unless_peek(self):
        boards.save_identity(IDENTITY)
        posts = [
            {"id": 10, "created_at": "2026-12-06T01:00:00Z", "body": boards.compose(
                {**IDENTITY, "name": "release-17-lead", "session": "session_LEAD"}, to="r17-p87-manager-1",
                to_session="session_MGR1", kind="REQUEST", reply_to="m-0", text="Do the thing\nmore", message_id="m-10")},
            {"id": 11, "created_at": "2026-12-06T02:00:00Z", "body": "STATUS r17-p90-manager-1 to: all — hello all"},
            {"id": 12, "created_at": "2026-12-06T03:00:00Z", "body": "STATUS r17-p90-manager-1 to: release-17-lead — not mine"},
        ]
        with mock.patch.object(boards, "comments", return_value=posts):
            code, out, _ = self.run_main("inbox", "--peek", "--json")
            rows = json.loads(out)
            self.assertEqual([(r["id"], r["from"], r["type"], r["reply_to"], r["first_line"]) for r in rows],
                             [(10, "release-17-lead", "REQUEST", "m-0", "Do the thing"),
                              (11, "r17-p90-manager-1", "STATUS", "-", "STATUS r17-p90-manager-1 to: all — hello all")])
            self.assertNotIn("read", boards.load_identity())
            self.assertEqual([r["id"] for r in json.loads(self.run_main("inbox", "--all", "--peek", "--json")[1])], [10, 11, 12])
            self.assertEqual([r["id"] for r in json.loads(self.run_main("inbox", "--peek", "--json", "--since", "10")[1])], [11])
            since = self.run_main("inbox", "--peek", "--json", "--since", "2026-12-06T01:30:00Z")[1]
            self.assertEqual([r["id"] for r in json.loads(since)], [11])
            code, out, _ = self.run_main("inbox")
            self.assertEqual(code, 0)
            self.assertIn("Do the thing", out)
            self.assertEqual(boards.load_identity()["read"], {"2696": 12})
            self.assertEqual(self.run_main("inbox")[1].strip(), "inbox: nothing new")

    def test_pin_instructions_reach_named_holder_before_board_read(self):
        boards.save_identity(IDENTITY)
        with mock.patch.object(boards, "pin_notice", return_value="Read before work.") as notice:
            def read(number):
                notice.assert_called_once_with(boards.ROOT, IDENTITY["name"], IDENTITY["session"])
                return []

            with mock.patch.object(boards, "comments", side_effect=read):
                code, out, err = self.run_main("inbox", "--peek", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), [])
        self.assertIn("Read before work.", err)
        self.assertEqual(boards.load_identity(), IDENTITY)

    def test_inbox_needs_an_identity(self):
        code, _, err = self.run_main("inbox")
        self.assertEqual(code, 1)
        self.assertIn("whoami --set", err)


class ScheduledReportTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        env = mock.patch.dict(os.environ, {"ASTRID_BOARD_IDENTITY": self.home.name + "/id.json",
                                          "ASTRID_DEV_REPOSITORY": "banodoco/astrid-dev"})
        env.start()
        self.addCleanup(env.stop)
        boards.save_identity(dict(IDENTITY, name="release-19-lead", board=5140))
        reader = mock.patch("otto.boards.default_board_reader")
        self.reader = reader.start().return_value
        self.reader.get_issue.return_value = {"body": "Board"}
        self.addCleanup(reader.stop)
        self.args = ["post", "--type", "STATUS", "--to", "all", "--slot", "release-19@12",
                     "--state", "blocked", "--next", "2026-12-26T14:00:00Z", "--ack", "42,43"]
        self.text = ("RIGHT: admission checked\nWRONG: missing proof\nNOW: repair\nLAST: none\n"
                     "did-ref: 55/LS-7 diagnosed https://github.com/org/dev/pull/42\n"
                     "ask: verify the Runtime target")
        self.deep = "window: 6h\npattern: stuck\nevidence: observed\nchange made: tested\nescalation: none"
        self.review = ["post", "--type", "DEEP", "--slot", "6h-1200", "--board", "5709", "--to", "all"]

    def invoke(self, args, text, expected=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = boards.main([*args, "--text", text])
        self.assertEqual(code, expected, err.getvalue())
        return err.getvalue() if expected else out.getvalue()

    def test_round_trip(self):
        from otto.boards import parse_message
        from otto.checkin import parse_checkin
        with mock.patch("otto.boards.read_messages") as read, mock.patch("otto.boards.post_message") as post:
            msg = parse_message(self.invoke([*self.args, "--dry-run"], self.text))
            self.assertEqual(parse_checkin(msg.body), dict(slot="release-19@12", state="blocked",
                             did=1, blocked=1, ack=[42, 43], next="2026-12-26T14:00Z"))
            self.assertEqual(msg.message_id, "checkin:astrid-dev:release-19-lead:release-19@12")
            self.assertEqual(msg.to_session, "all")
            read.assert_not_called()
            post.assert_not_called()

    def test_legacy_and_interrupt(self):
        raw = ("check-in: blocked | slot=s | did=1 | blocked=1 | ack=42 | next=2026-12-26T14:00:12Z\n"
               + self.text)
        self.assertIn("next=2026-12-26T14:00Z", self.invoke([*self.args[:5], "--dry-run"], raw))
        with mock.patch("otto.boards.post_message") as post:
            self.assertIn("did must equal", self.invoke(self.args[:5], raw.replace("did=1", "did=50"), 1))
            self.assertIn("duplicate", self.invoke(self.args, self.text + "\n" + self.text.splitlines()[4], 1))
            self.assertIn("exactly one", self.invoke(self.args[:5], raw + "\n" + raw.splitlines()[0], 1))
            self.assertIn("invalid", self.invoke(self.args[:5], raw.replace("ack=42", "ack=foo"), 1))
            self.assertIn("ask", self.invoke(self.args, self.text.split("ask:")[0], 1))
            post.assert_not_called()
        urgent = ["post", "--to", "all", "--type", "BLOCKED", "--dry-run"]
        self.assertIn("did=50", self.invoke(urgent, raw.replace("did=1", "did=50")))

    def test_review_routing_and_replay(self):
        from otto.boards import parse_message
        with mock.patch("otto.boards.read_messages") as read, \
                mock.patch("otto.boards.post_message") as post:
            wrong = [arg if arg != "5709" else "5140" for arg in self.review]
            self.assertIn("log", self.invoke(wrong, self.deep, 1))
            self.assertIn("fields", self.invoke(self.review, "window: missing", 1))
            msg = parse_message(self.invoke([*self.review, "--dry-run"], self.deep))
            self.assertEqual(msg.message_id, "deep:astrid-dev:release-19-lead:6h-1200")
            self.assertEqual((msg.from_session, msg.to_session), (IDENTITY["session"], "all"))
            read.assert_not_called()
            read.return_value = [(msg, NOW)]
            self.assertIn("already posted", self.invoke(self.review, self.deep))
            self.assertIn("different content", self.invoke(self.review, self.deep + " changed", 1))
            post.assert_not_called()
            read.return_value = []
            post.return_value.confirmed_result.return_value = {"url": "https://github.com/example"}
            self.assertIn("https://github.com/example", self.invoke(self.review, self.deep))
            self.assertEqual(post.call_args.args[:2], ("banodoco/astrid-dev", 5709))
            self.assertFalse(post.call_args.kwargs.get("reconcile", False))
            post.return_value.apply.assert_called_once()

    def test_managed_status_carries_staged_answers_through_the_normal_board_writer(self):
        from otto.pulse_review_cli import _routes, writer
        ws = boards.get_workspace()
        routes = _routes(ws)
        route = routes["steerable-motion-orchestrator"]
        slot = "slot:" + route.assignment + "@" + datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        role = route.assignment
        binding = route.binding(ws, slot)
        boards.save_identity(dict(name=role, session=route.session, run=route.mailbox_run, board=route.issue))
        args = ["post", "--type", "STATUS", "--to", route.parent, "--to-session", routes[route.parent].session,
                "--reply-to", "123", "--slot", slot, "--state", "blocked", "--next", "2026-12-29T16:18Z"]
        url = f"https://github.com/{route.repo}/issues/{route.issue}#issuecomment-456"
        with mock.patch.dict(os.environ, XDG_STATE_HOME=self.home.name, OTTO_PULSE_REVIEWS="on"), \
                mock.patch("otto.pulse_review_cli._check_session"), \
                mock.patch("otto.pulse_review_cli._recheck_claim") as recheck, \
                mock.patch("otto.effects.board_binding", return_value=("store", route.trusted[0])), \
                mock.patch("otto.boards.read_messages", return_value=[]) as read, \
                mock.patch("otto.boards.post_message") as post:
            receipt = dict(id="a"*24, complete=True, claim=42, at=NOW.isoformat(), items=[])
            writer.stage_pass(ws.root, binding, receipt)
            writer.stage_response(ws.root, binding, dict(id="response", pass_id=receipt["id"], decision="follow"))
            self.invoke([*args, "--dry-run"], self.text)
            self.assertIsNone(writer.frozen_slot(ws.root, binding))
            self.assertIn("recipient", self.invoke([*args, "--to-session", "wrong"], self.text, 1))
            post.assert_not_called()
            post.return_value.confirmed_result.return_value = None
            self.assertIn("unverified", self.invoke(args, self.text, 1))
            self.assertFalse(writer.frozen_slot(ws.root, binding).get("url"))
            recheck.assert_called_with(route, slot, 42)
            post.return_value.confirmed_result.return_value = {"url": url}
            self.assertIn(url, self.invoke(args, self.text))
            message = post.call_args.args[2]
            self.assertEqual(message.reply_to, "123")
            self.assertTrue(writer.confirmed(ws.root, binding, message.body, url))
            decoded = writer.decode_reviews(message.body)
            self.assertEqual(decoded["binding"], binding)
            self.assertEqual(decoded["responses"][0]["decision"], "follow")
            read.return_value = [(message, NOW)]
            post.reset_mock()
            self.assertIn("already posted", self.invoke(args, self.text))
            self.assertIn("reconcile", self.invoke(args, self.text + " changed", 1))
            post.assert_not_called()

    def test_unconfirmed_report_checks_the_same_attempt_once_and_never_resends(self):
        """Both an unknown ack and a missing/unsafe provider confirmation verify, not resend."""
        from otto.send import SendError

        for code in ("unknown", "confirmation"):
            with self.subTest(code=code), \
                    mock.patch("otto.boards.read_messages", return_value=[]), \
                    mock.patch("otto.boards.post_message") as post:
                initial, recovery = mock.Mock(), mock.Mock()
                initial.apply.side_effect = SendError(code)
                recovery.apply.side_effect = SendError(code)
                post.side_effect = [initial, recovery]
                self.assertIn(code, self.invoke(self.args, self.text, 1))
                self.assertEqual(post.call_count, 2)
                first, second = post.call_args_list
                self.assertFalse(first.kwargs.get("reconcile", False))
                self.assertEqual(second.args, first.args)
                self.assertEqual(second.kwargs, dict(first.kwargs, reconcile=True))
                initial.apply.assert_called_once()
                recovery.needed.assert_called_once()
                recovery.apply.assert_called_once()

    def test_report_does_not_retry_other_errors_or_unverified_results(self):
        from otto.send import SendError

        for error in ("authorization", "custody", "store", None):
            with self.subTest(error=error), mock.patch("otto.boards.read_messages", return_value=[]), \
                    mock.patch("otto.boards.post_message") as post:
                if error:
                    post.return_value.apply.side_effect = SendError(error)
                post.return_value.confirmed_result.return_value = None
                self.assertIn(error or "unverified", self.invoke(self.args, self.text, 1))
                post.assert_called_once()
                post.return_value.apply.assert_called_once()

    def test_native_first_writes_two_roles_and_replay(self):
        """Real routing, send store and readback. Only GitHub is simulated."""
        from otto import boards as native

        repo = "banodoco/astrid-dev"
        issue = f"/repos/{repo}/issues/5709"
        url = f"https://github.com/{repo}/issues/5709"
        author = {"login": "test-poster[bot]"}
        items = []

        def rest(method, endpoint, payload=None, **kwargs):
            path = endpoint.partition("?")[0]
            if method == "POST":
                self.assertEqual(path, issue + "/comments")
                n = len(items) + 1
                items.append(dict(id=n, user=author, body=json.loads(payload)["body"],
                                  issue_url="https://api.github.com" + issue, html_url=f"{url}#issuecomment-{n}",
                                  created_at="2026-12-26T14:00:00Z", updated_at="2026-12-26T14:00:00Z"))
                if n == 2:
                    raise TimeoutError("provider accepted the second post but lost the acknowledgment")
                return items[-1]
            self.assertEqual(method, "GET")
            if path == "/user":
                return author
            if path == issue:
                return dict(number=5709, id=9007, title="Log", body="Deep", labels=[], user=author,
                            comments=len(items), html_url=url, repository_url=f"https://api.github.com/repos/{repo}")
            if path == issue + "/comments":
                return list(items)
            self.assertTrue(path.startswith(f"/repos/{repo}/issues/comments/"), path)
            return items[int(path.rsplit("/", 1)[-1]) - 1]

        def reader(**kwargs):
            return native.ConditionalBoardReader(
                lambda ep, tag: native.FetchResult(200, None, rest("GET", ep)), scope="test", cache_dir=None)

        env = {"OTTO_BOARD_POSTER": author["login"], "OTTO_BOARD_SEND_STORE": self.home.name + "/ops.db",
               "OTTO_BOARD_TRANSPORT": "rest", "GH_TOKEN": "fixture"}
        with mock.patch.dict(os.environ, env), mock.patch("otto.effects.github_api", side_effect=rest), \
                mock.patch("otto.boards.default_board_reader", side_effect=reader):
            self.assertIn(url + "#issuecomment-1", self.invoke(self.review, self.deep))
            self.assertIn("already posted", self.invoke(self.review, self.deep))
            boards.save_identity(dict(IDENTITY, name="release-18-lead", board=6098, run="r18"))
            self.assertIn(url + "#issuecomment-2", self.invoke(self.review, self.deep))
            self.assertIn("already posted", self.invoke(self.review, self.deep))
            self.assertEqual(len(items), 2)

    def test_bare_poster_is_accepted_as_its_canonical_bot_identity(self):
        """A bare ``OTTO_BOARD_POSTER`` is the same identity as its ``[bot]`` login.

        A GitHub App posts as its canonical ``<slug>[bot]`` login, so Otto
        refuses a bare configured slug before it can confirm the write: the
        credentials check cannot match the author GitHub reports. The read path
        normalises the configured poster instead of forbidding the bare form.
        """
        from otto import boards as native

        bare, canonical = "astrid-worker-c954b8f9", "astrid-worker-c954b8f9[bot]"
        repo = "banodoco/astrid-dev"

        issue = f"/repos/{repo}/issues/5709"
        url = f"https://github.com/{repo}/issues/5709"
        author = {"login": canonical}
        items = []

        def rest(method, endpoint, payload=None, **kwargs):
            path = endpoint.partition("?")[0]
            if method == "POST":
                self.assertEqual(path, issue + "/comments")
                n = len(items) + 1
                items.append(dict(id=n, user=author, body=json.loads(payload)["body"],
                                  issue_url="https://api.github.com" + issue, html_url=f"{url}#issuecomment-{n}",
                                  created_at="2026-12-26T14:00:00Z", updated_at="2026-12-26T14:00:00Z"))
                return items[-1]
            self.assertEqual(method, "GET")
            if path == "/user":
                return author
            if path == issue:
                return dict(number=5709, id=9007, title="Log", body="Deep", labels=[], user=author,
                            comments=len(items), html_url=url, repository_url=f"https://api.github.com/repos/{repo}")
            if path == issue + "/comments":
                return list(items)
            self.assertTrue(path.startswith(f"/repos/{repo}/issues/comments/"), path)
            return items[int(path.rsplit("/", 1)[-1]) - 1]

        def reader(**kwargs):
            return native.ConditionalBoardReader(
                lambda ep, tag: native.FetchResult(200, None, rest("GET", ep)), scope="test", cache_dir=None)

        env = {"OTTO_BOARD_POSTER": bare, "OTTO_BOARD_SEND_STORE": self.home.name + "/ops.db",
               "OTTO_BOARD_TRANSPORT": "rest", "GH_TOKEN": "fixture"}
        with mock.patch.dict(os.environ, env), mock.patch("otto.effects.github_api", side_effect=rest), \
                mock.patch("otto.boards.default_board_reader", side_effect=reader):
            self.assertIn(url + "#issuecomment-1", self.invoke(self.review, self.deep))
            self.assertEqual(os.environ["OTTO_BOARD_POSTER"], canonical)
            self.assertIn("already posted", self.invoke(self.review, self.deep))
        self.assertEqual(len(items), 1)
        self.assertEqual(boards.canonical_poster(bare), canonical)
        self.assertEqual(boards.canonical_poster(canonical), canonical)

    def test_silent_fast_pulse_and_fixed_cadence(self):
        from otto.boards import parse_message
        args = self.args[:-2]
        text = self.text.replace(self.text.splitlines()[4], "")
        msg = parse_message(self.invoke([*args, "--dry-run"], text))
        later = [x.replace("@12", "@13") for x in args]
        with mock.patch("otto.boards.read_messages", return_value=[(msg, NOW)]), \
                mock.patch("otto.boards.post_message") as post:
            line = self.invoke([*later, "--pulse"], text)
            self.assertIn("slot=release-19@13", line)
            post.assert_not_called()
            post.return_value.confirmed_result.return_value = {"url": "https://github.com/example"}
            self.invoke(later, text)
            post.assert_called_once()

    def test_carried_board_refuses_a_mismatched_run_before_binding(self):
        self.reader.get_issue.return_value = {"title": "Lane", "body": "Lane\r\nrun: prior-run\r\n\r\nbody"}
        with mock.patch("otto.boards.read_messages") as read, mock.patch("otto.boards.post_message") as post:
            self.assertIn("declares run prior-run", self.invoke(self.args, self.text, 1))
            read.assert_not_called()
            post.assert_not_called()

    def test_previous_actions_not_recounted(self):
        from otto.boards import parse_message
        msg = parse_message(self.invoke([*self.args, "--dry-run"], self.text))
        with mock.patch("otto.boards.read_messages", return_value=[(msg, NOW)]), \
                mock.patch("otto.boards.post_message") as post:
            later = [x.replace("@12", "@13") for x in self.args]
            self.assertIn("already counted", self.invoke(later, self.text, 1))
            post.assert_not_called()

    def test_preflight_has_no_dispatch_side_effects(self):
        import task_dispatch as dispatch
        row = mock.Mock(proof="no tests")
        with mock.patch.object(dispatch, "context"), mock.patch.object(dispatch.dev, "_dev_task_row", return_value=row), \
                mock.patch.object(dispatch, "card_repositories", return_value=["banodoco/astrid-agent"]), \
                mock.patch.object(dispatch, "card_paths", return_value=["scripts/driver.py"]), \
                mock.patch.object(dispatch, "ready_grant") as grant:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(boards.main(["preflight", "55", "LS-7"]), 1)
                row.proof = "python -m pytest -q tests/test_driver.py"
                self.assertEqual(boards.main(["preflight", "30", "UR-18a"]), 0)
            self.assertIn("tests=missing", out.getvalue())
            self.assertIn("tests=tests/test_driver.py", out.getvalue())
            grant.assert_not_called()

    def test_checkout_proof_uses_committed_files_even_if_a_local_file_exists(self):
        import board_progress as bp
        import task_dispatch as dispatch
        root = Path(self.home.name) / "tree"
        root.mkdir()
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=root, text=True).strip()
        git("init", "-q")
        (root / "tests").mkdir()
        (root / "tests/test_file.py").write_text("raise AssertionError('must never execute')")
        git("add", "tests")
        git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "base")
        sha = git("rev-parse", "HEAD")
        (root / "tests/test_untracked.py").write_text("")
        spec = f"banodoco/Astrid-Agent@{sha}={root}"
        row = mock.Mock(proof="tests/test_file.py::test_two[1-2] tests/test_untracked.py")
        with mock.patch.object(dispatch, "context"), mock.patch.object(dispatch.dev, "_dev_task_row", return_value=row), \
                mock.patch.object(dispatch, "card_repositories", return_value=["banodoco/astrid-agent"]), \
                mock.patch.object(dispatch, "card_paths", return_value=["core/transaction.py"]), \
                mock.patch.object(dispatch, "ready_grant") as grant:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                args = ["preflight", "142", "R1.8"]
                self.assertEqual(boards.main([*args, "--checkout", spec]), 1)
                row.proof = "tests/test_file.py::test_two[1-2]"
                self.assertEqual(boards.main([*args, "--checkout", spec]), 0)
                self.assertEqual(boards.main([*args, "R1.6", "--checkout", spec]), 1)
                self.assertEqual(boards.main([*args, "--checkout", spec.replace("Astrid-Agent", "other")]), 1)
            self.assertIn(f"base={sha} absent=tests/test_untracked.py", out.getvalue())
            self.assertIn("shared=core/transaction.py cards=R1.6,R1.8", out.getvalue())
            self.assertIn("no --checkout provided", out.getvalue())
            grant.assert_not_called()
        for value in (["bad"], [spec, spec.lower()]):
            with self.assertRaises(ValueError):
                bp.checkout_specs(value)
        with self.assertRaisesRegex(ValueError, "differs from requested"):
            bp.proof_files((root, "0" * 40), "tests/test_file.py")
        with self.assertRaisesRegex(ValueError, "repository root"):
            bp.proof_files((root / "tests", sha), "test_file.py")
        with self.assertRaisesRegex(ValueError, "repository-relative"):
            bp.proof_files((root, sha), "../test_file.py")
        self.assertEqual(git("rev-parse", "HEAD"), sha)


HOLDER = "steerable-motion-157-LM-1-1"
LANE = "https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-"
CARD = "https://github.com/banodoco/astrid-dev/issues/6775#issuecomment-"


def board_comment(cid, when, kind, sender, *, reply_to="", message_id="", body=""):
    """A mailbox comment as GitHub returns it, with its own native comment id and provider time."""
    header = (f"run: r18-steerable-motion\nfrom: {sender}\nfrom_session: {sender}\nto: all\ntype: {kind}\n"
              + (f"reply_to: {reply_to}\n" if reply_to else "") + (f"message_id: {message_id}\n" if message_id else ""))
    return {"id": cid, "created_at": when, "html_url": f"{CARD}{cid}", "body": f"{header}\n{body}"}


def lm1_board():
    """Plan 157's manager board #6775, as read (31 Dec 2026): reservation -> READY-PROOF (no message_id,
    a draft held for the lane join) -> ACCEPT, each replying to its predecessor by native comment id."""
    return [
        board_comment(8251746983, "2026-12-31T10:44:56Z", "STATUS", "steerable-motion-orchestrator", message_id="m-157-1",
                      body=f"RESERVATION LM-1 holder: {HOLDER}\n\n<!-- otto:plan:157:task:LM-1:holder:{HOLDER} -->"),
        board_comment(8251991500, "2026-12-31T10:55:52Z", "READY-PROOF", HOLDER, reply_to="8251746983",
                      body="READY-PROOF LM-1\n\nhead: a57e555f0a1b2c3d4e5f60718293a4b5c6d7e8f9\ndraft: #135\nhandoff: lane join"),
        board_comment(8254222674, "2026-12-31T12:39:39Z", "ACCEPT", "steerable-motion-orchestrator", reply_to="8251991500",
                      body="ACCEPT LM-1"),
    ]


class HandoffDeltaTest(unittest.TestCase):
    """Compact typed handoff deltas in the hourly lane STATUS: Core Pulse sees a manager board through #4869."""

    ORDER = dict(task="task:157/LM-1", stage="dispatch", phase="open", at="2026-12-31T02:30:21Z",
                 ref=f"{LANE}8241874282", actor="release-19-lead", after="2026-12-31T02:35:46Z")
    STATUS = ("RIGHT: LM-1 reserved, proof submitted and accepted\nWRONG: none\nNOW: LM-2 next\nLAST: 12:39 ACCEPT\n"
              "0-1h window · healthy\n")

    def posts(self, comments=None):
        import otto_dev

        return otto_dev._dev_board_posts(comments if comments is not None else lm1_board())

    def status(self, receipts):
        import board_progress

        lines = "\n".join(board_progress.render_handoff(**item) for item in receipts)
        return board_progress.prepare(f"{self.STATUS}{lines}\n", slot="steerable-motion@2026-12-31T12:00Z",
                                      state="ok", next_at="2026-12-31T13:00:00Z")

    def test_the_real_6775_chain_projects_through_4869_with_exact_clocks(self):
        import board_progress
        import task_flow

        # Ordinary Pulse never reads the manager board: #6775 is in no review binding.
        self.assertNotIn("6775", (Path(__file__).resolve().parents[1] / "pulse-reviews.toml").read_text())
        projected = task_flow.project_handoffs(self.posts(), 157)
        self.assertEqual([(i["stage"], i["phase"], i["ref"][-10:], i["at"]) for i in projected],
                         [("dispatch", "close", "8251746983", "2026-12-31T10:44:56Z"),
                          ("decision", "open", "8251991500", "2026-12-31T10:55:52Z"),
                          ("decision", "close", "8254222674", "2026-12-31T12:39:39Z")])
        self.assertEqual({i["chain"] for i in projected}, {"8251746983"})
        self.assertEqual(projected[1]["head"], "a57e555f0a1b2c3d4e5f60718293a4b5c6d7e8f9")
        self.assertTrue(projected[1]["qualifies"], "a draft with an explicit inspection handoff qualifies")
        self.assertEqual({i["actor"] for i in projected}, {"steerable-motion-orchestrator", HOLDER})

        # The lane's STATUS carries the lead order it read from #4869 plus those deltas, and its writer accepts them.
        text = self.status([self.ORDER, *projected])
        parsed = board_progress.parse_handoffs(text)
        self.assertEqual(len(parsed), 4)
        self.assertEqual([i["ref"] for i in parsed][:2], [f"{LANE}8241874282", f"{CARD}8251746983"])
        clocks = {(task, stage): text for task, stage, text in task_flow.handoff_clocks(parsed)}
        self.assertTrue(clocks[("task:157/LM-1", "dispatch")].startswith("8:09:10 (released 2026-12-31T02:35:46Z"))
        self.assertTrue(clocks[("task:157/LM-1", "decision")].startswith("1:43:47 "))
        # Measured from the order itself instead of its conditional release it is 8:14:35.
        unconditional = [dict(i, after="") for i in parsed]
        self.assertTrue(dict(((t, s), x) for t, s, x in task_flow.handoff_clocks(unconditional))
                        [("task:157/LM-1", "dispatch")].startswith("8:14:35 "))

    def test_the_status_lines_are_core_handoff_receipts_one_for_one(self):
        import board_progress
        import task_flow

        try:
            from otto.pulse_events import HandoffReceipt
            from otto.pulse_flow import drag_bottlenecks
        except ImportError:
            self.skipTest("the pinned Otto predates HandoffReceipt (otto#1372)")
        parsed = board_progress.parse_handoffs(self.status([self.ORDER, *task_flow.project_handoffs(self.posts(), 157)]))
        receipts = [HandoffReceipt(**item) for item in parsed]
        end = datetime(2026, 12, 31, 13, 0, tzinfo=timezone.utc)
        found = {row.drag.stage: row.drag for row in drag_bottlenecks(receipts, end=end)}
        self.assertEqual((found["dispatch"].gross_s, found["decision"].gross_s), (29350, 6227))

    def test_a_lane_status_with_these_lines_makes_core_fire_drag_on_the_pair(self):
        import task_flow
        from types import SimpleNamespace

        try:
            from otto import pulse_events
            from otto.pulse_flow import drag_bottlenecks
            reads = pulse_events._status_handoffs
        except (ImportError, AttributeError):
            self.skipTest("the pinned Otto does not yet read handoff lines from a lane STATUS")
        status = self.status([self.ORDER, *task_flow.project_handoffs(self.posts(), 157)])
        post = SimpleNamespace(body=status, url=f"{LANE}8255000000", role="steerable-motion-orchestrator",
                               run="release-19", edited=False)
        receipts = reads(post, {"project:157"}, "astrid-dev")
        self.assertEqual(len(receipts), 4)
        drags = {row.drag.stage: row for row in drag_bottlenecks(
            receipts, end=datetime(2026, 12, 31, 13, 0, tzinfo=timezone.utc))}
        self.assertEqual({stage: (row.drag.gross_s, row.drag.eligible_s) for stage, row in drags.items()},
                         {"dispatch": (29350, 29350), "decision": (6227, 6227)})
        self.assertEqual(drags["dispatch"].id, f"drag:task:157/LM-1|dispatch|{LANE}8241874282")
        # Another lane's projects are never read from this STATUS, and the lines are skipped, not guessed at.
        self.assertEqual(reads(post, {"project:other"}, "astrid-dev"), [])

    def test_an_unprojected_or_half_projected_board_is_unknown_never_invented_precision(self):
        import task_flow

        self.assertEqual(task_flow.project_handoffs(self.posts([]), 157), [])
        self.assertEqual(task_flow.handoff_clocks([]), [])
        projected = task_flow.project_handoffs(self.posts(), 157)
        # No order projected: dispatch has an exit and no opening, so no clock.
        rows = {stage: text for _, stage, text in task_flow.handoff_clocks(projected)}
        self.assertEqual(rows["dispatch"], "unknown (no verified opening projected)")
        # The proof without its verdict is open to the read, never a number it never measured.
        proof = [i for i in projected if i["phase"] != "close" or i["stage"] == "dispatch"]
        self.assertEqual(dict((s, t) for _, s, t in task_flow.handoff_clocks(proof))["decision"],
                         "unknown (no exit projected)")
        now = datetime(2026, 12, 31, 12, 55, 52, tzinfo=timezone.utc)
        self.assertEqual(dict((s, t) for _, s, t in task_flow.handoff_clocks(proof, now))["decision"],
                         "open 2:00:00 (no exit projected)")
        # A bare draft opens nothing, and an edited receipt counts for nothing it asserts.
        draft = [dict(i, qualifies=False) if i["phase"] == "open" and i["stage"] == "decision" else i for i in projected]
        self.assertEqual(dict((s, t) for _, s, t in task_flow.handoff_clocks(draft))["decision"],
                         "unknown (no verified opening projected)")
        edited = [dict(i, verified=False) for i in projected]
        self.assertTrue(all("unknown" in t for _, _, t in task_flow.handoff_clocks(edited)))
        # A post with no URL, a prose verdict and an unrelated reply project nothing.
        comments = lm1_board()
        comments[2]["body"] = comments[2]["body"].replace("type: ACCEPT", "type: STATUS")
        comments[1].pop("html_url")
        kinds = [(i["stage"], i["phase"]) for i in task_flow.project_handoffs(self.posts(comments), 157)]
        self.assertEqual(kinds, [("dispatch", "close")])

    def test_a_malformed_surplus_or_duplicate_delta_is_refused_by_the_status_writer(self):
        import board_progress

        good = board_progress.render_handoff(**self.ORDER)
        for name, extra in {
                "a bad stage": "handoff: task:157/LM-1 merge open 2026-12-31T02:30:21Z",
                "a bad time": "handoff: task:157/LM-1 dispatch open yesterday",
                "a free-text ref": "handoff: task:157/LM-1 dispatch close 2026-12-31T10:44:56Z ref=see-board",
                "a pause that is no kind": "handoff: task:157/LM-1 dispatch pause 2026-12-31T10:44:56Z pause=lunch",
                "an after on an exit": "handoff: task:157/LM-1 dispatch close 2026-12-31T10:44:56Z after=2026-12-31T10:00:00Z",
                "a duplicate": good,
                "seven lines": "\n".join(f"handoff: task:157/LM-{n} dispatch open 2026-12-31T02:30:2{n}Z" for n in range(7))}.items():
            with self.subTest(name), self.assertRaises(ValueError):
                board_progress.prepare(f"{self.STATUS}{good}\n{extra}\n", slot="s@2026-12-31T12:00Z", state="ok",
                                       next_at="2026-12-31T13:00:00Z")
        # A STATUS with no deltas is unchanged, and a hold names its kind.
        self.assertTrue(board_progress.prepare(self.STATUS, slot="s@2026-12-31T12:00Z", state="ok",
                                               next_at="2026-12-31T13:00:00Z").startswith("check-in:"))
        hold = board_progress.render_handoff("task:157/LM-1", "dispatch", "pause", "2026-12-31T05:00:00Z",
                                             ref=f"{LANE}1", pause="dependency")
        self.assertEqual(board_progress.parse_handoffs(hold)[0]["pause"], "dependency")

    def test_task_flow_renders_the_reported_projection_for_a_lane_from_boards_already_read(self):
        import task_flow

        lane = {"name": "steerable-motion", "free": 0, "ready": 0, "cap": 3, "states": [], "plans": {},
                "last_start": None, "last_accept": None, "started": 0, "proofs": 0, "accepted": 0,
                "released": 0, "claim_to_proof": [], "proof_to_merge": [], "proof_waits": [], "open": 0,
                "handoffs": task_flow.project_handoffs(self.posts(), 157)}
        now = datetime(2026, 12, 31, 13, 0, tzinfo=timezone.utc)
        text = "\n".join(task_flow.render_lane(lane, now, 3))
        self.assertIn("reported projection, not independently verified", text)
        self.assertIn("decision: 1:43:47", text.replace("task:157/LM-1 ", ""))
        self.assertIn("handoff: task:157/LM-1 decision close 2026-12-31T12:39:39Z", text)
        quiet = "\n".join(task_flow.render_lane(dict(lane, handoffs=[]), now, 3))
        self.assertNotIn("handoff", quiet)


class ResetReservedTest(unittest.TestCase):
    """`reset-reserved` clears exactly the orphan a send left between reserve and attempt (#5476)."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.store = str(Path(self.dir.name) / "sends.sqlite3")
        self.poster = "astrid-worker-c954b8f9"
        patcher = mock.patch.dict("os.environ", {
            "OTTO_BOARD_SEND_STORE": self.store, "OTTO_BOARD_POSTER": self.poster})
        patcher.start()
        self.addCleanup(patcher.stop)

    def seed_reserved(self):
        from otto.send import Destination, SQLiteStore, SendSpec
        sqlite = SQLiteStore(self.store)
        spec = SendSpec(operation_id="op-1", workspace="astrid-dev", record="record-1",
                        destination=Destination("github", "banodoco/astrid-dev", self.poster, self.poster),
                        content_digest="a" * 64, approval_id="approval-1")
        self.assertTrue(sqlite.claim(spec, "at-1"))
        return sqlite

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = boards.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_dry_run_reports_without_clearing_and_the_real_call_clears_one_row(self):
        sqlite = self.seed_reserved()
        code, out, err = self.run_main("reset-reserved", "--operation-id", "op-1", "--attempt-id", "at-1",
                                       "--evidence", "interrupted before send", "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertIn("would-reset: op-1 attempt=at-1", out)
        self.assertEqual(sqlite.read("op-1").state, "reserved")
        code, out, err = self.run_main("reset-reserved", "--operation-id", "op-1", "--attempt-id", "at-1",
                                       "--evidence", "interrupted before send")
        self.assertEqual(code, 0, err)
        self.assertIn("reset: op-1 attempt=at-1", out)
        self.assertIsNone(sqlite.read("op-1"))

    def test_a_mismatched_attempt_is_refused_and_leaves_the_fence(self):
        sqlite = self.seed_reserved()
        code, _, err = self.run_main("reset-reserved", "--operation-id", "op-1", "--attempt-id", "other",
                                     "--evidence", "guess")
        self.assertEqual(code, 1)
        self.assertTrue(err)
        self.assertEqual(sqlite.read("op-1").state, "reserved")


class PinBroadcastTest(unittest.TestCase):
    notice = {"commit": "a" * 40, "id": "a123", "instructions": "Check the latest receipt.\nKeep the hold."}
    sha = "b" * 40
    issue = {"title": "board: lane example", "body": "run: lane-run\n", "number": 123,
             "state": "open", "author_association": "MEMBER"}

    def activity(self, run="lane-run", sender="example-orchestrator"):
        return {"id": 3, "created_at": NOW.isoformat(), "author_association": "MEMBER",
                "body": f"run: {run}\nfrom: {sender}\nfrom_session: session_A\ntype: STATUS\n\nprogress"}

    def test_selects_live_board_and_legacy_owner_only(self):
        for bad in ({"state": "closed"}, {"title": "board: lane example (archived, see #234)"},
                    {"title": "ordinary issue"}, {"pull_request": {"url": "pr"}}, {"author_association": "NONE"}):
            self.assertFalse(relay.candidate(dict(self.issue, **bad)))
        self.assertTrue(relay.candidate(self.issue))
        worker = {"login": relay.WORKER_APP_BOT_LOGIN, "id": relay.WORKER_APP_BOT_ID}
        self.assertTrue(relay.candidate(dict(self.issue, author_association="NONE", user=worker)))
        for invalid in (self.activity("another"), dict(self.activity(), created_at="2026-11-20T04:00:00Z"),
                        dict(self.activity(), author_association="NONE"), self.activity(sender=relay.SENDER)):
            self.assertIsNone(relay.active_run(self.issue, [invalid], NOW))
        legacy = dict(self.issue, body="Existing manually opened board")
        foreign = dict(self.activity("other", "other-orchestrator"), id=6)
        self.assertIsNone(relay.active_run(legacy, [foreign], NOW))
        self.assertEqual(relay.active_run(legacy, [self.activity(), foreign], NOW), "lane-run")
        for title, owner in (("board: release 18 lead", "release-18-lead"),
                             ("Release 20 Lead Board — programme", "release-20-lead"),
                             ("board: initiative lead — programme", "astrid-initiative-lead")):
            self.assertEqual(relay.owner_role(title), owner)

    def test_private_owner_membership_requires_both_identifiers_and_current_binding(self):
        owner = {"type": "User", "id": 4647941, "login": "peteromallet"}
        issue = dict(self.issue, user=owner, author_association="NONE")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(boards, "ROOT", Path(tmp)):
            config = Path(tmp) / "otto.toml"
            config.write_text('[bindings.owner]\nrole="owner"\ntrusted=["peteromallet"]\n')
            self.assertTrue(relay.candidate(issue))
            for bad in (dict(id=11), dict(login="another"), dict(type="Bot")):
                self.assertFalse(relay.candidate(dict(issue, user=dict(owner, **bad))))
            config.write_text('[bindings.owner]\nrole="owner"\ntrusted=["another"]\n')
            self.assertFalse(relay.candidate(issue))

    def test_recovery_keeps_original_delivery_key_and_refuses_superseded_or_global_notices(self):
        notice = dict(self.notice, instructions="Notify boards: #123\n- Check the receipt.")
        with mock.patch.object(subprocess, "check_output", return_value=self.sha), \
                mock.patch.object(relay, "new_notice", return_value=self.notice) as read:
            with self.assertRaisesRegex(ValueError, "exact main"):
                relay.recovery(boards.ROOT, "c" * 40)
            with self.assertRaisesRegex(ValueError, "targeted"):
                relay.recovery(boards.ROOT, self.sha)
            read.return_value = notice
            with mock.patch.object(subprocess, "check_output", side_effect=[self.sha, "c"*40, NOW.isoformat()]):
                self.assertEqual(relay.recovery(boards.ROOT, self.sha), (notice, self.sha, NOW))

    def test_targeted_note_reaches_only_the_selected_active_lane(self):
        notice = dict(self.notice, instructions="Release notes\nNotify boards: #123\n- Check the receipt.")
        with mock.patch.object(boards, "api", return_value=self.issue) as get, \
                mock.patch.object(boards, "api_pages", return_value=[self.activity()]) as pages:
            self.assertEqual(relay.deliver(notice, self.sha, NOW, NOW), {123: "would post"})
            get.assert_called_once_with("/repos/banodoco/astrid-dev/issues/123")
            self.assertIn("/issues/123/comments?", pages.call_args.args[0])
            self.assertEqual(pages.call_count, 1)
            get.return_value = dict(self.issue, state="closed")
            self.assertIn("unverified", relay.deliver(notice, self.sha, NOW, NOW)[123])
        body = relay.message(notice, "lane-run", self.sha, 123, relay.owner_role(self.issue["title"]))
        self.assertEqual(boards.header_value(body, "to"), "example-orchestrator")
        self.assertEqual(relay.recipients(dict(notice, instructions="Notify boards: #123, #456")), {123, 456})
        for bad in ("Notify boards:", "Notify board: 123", "Notify boards: #123\nNotify boards: #456"):
            with self.assertRaises(ValueError):
                relay.deliver(dict(notice, instructions=bad), self.sha, NOW, NOW, send=True)

    def test_verified_note_is_visible_to_both_holders_and_rerun_does_not_repeat(self):
        posts = [self.activity()]
        receipt = {"id": 32, "created_at": NOW.isoformat(), "user": {"login": relay.BOT},
                   "html_url": "https://github.com/banodoco/astrid-dev/issues/123#issuecomment-32",
                   "issue_url": "https://api.github.com/repos/banodoco/astrid-dev/issues/123"}

        def post(number, body):
            self.assertEqual(number, 123)
            receipt["body"] = body
            posts.append(receipt)
            return receipt["id"]

        def read(url):
            return receipt if url.endswith("/comments/32") else self.issue

        def pages(url):
            return posts if "/comments?" in url else [self.issue, self.issue]

        with mock.patch.object(boards, "api", side_effect=read), mock.patch.object(boards, "api_pages", side_effect=pages), \
                mock.patch.object(boards, "create_comment", side_effect=post) as send, \
                mock.patch.object(relay, "current", return_value=True) as current:
            args = (self.notice, self.sha, NOW, NOW)
            self.assertEqual(relay.deliver(*args), {123: "would post"})
            send.assert_not_called()
            current.return_value = False
            self.assertEqual(relay.deliver(*args, send=True), {123: "superseded"})
            send.assert_not_called()
            current.return_value = True
            self.assertEqual(relay.deliver(*args, send=True), {123: receipt["html_url"]})
            self.assertEqual(relay.deliver(*args, send=True), {123: "already posted"})
            send.assert_called_once()
        for holder in ("orchestrator", "manager"):
            rows = boards.inbox_rows({"name": holder, "session": holder}, 123, [receipt])
            self.assertEqual([(r["to"], r["type"]) for r in rows], [("all", "NOTE")])
        self.assertIn("Keep the hold.", receipt["body"])

    def test_lost_receipt_is_reported_without_repeating_the_write(self):
        with mock.patch.object(boards, "api", return_value=self.issue), \
                mock.patch.object(boards, "api_pages", side_effect=[[self.issue], [self.activity()]]), \
                mock.patch.object(boards, "create_comment", side_effect=TimeoutError()) as send, \
                mock.patch.object(relay, "current", return_value=True):
            result = relay.deliver(self.notice, self.sha, NOW, NOW, send=True)
            self.assertIn("unverified", result[123])
            send.assert_called_once()


if __name__ == "__main__":
    unittest.main()
