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
            with mock.patch.object(boards, "api", return_value=[]) as api:
                self.assertEqual(boards.comments(5), [])
                self.assertIn("/repos/other-owner/workspace-dev/issues/5/comments", api.call_args[0][0])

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

    def test_comments_pages_until_short_page(self):
        pages = [[{"n": i} for i in range(100)], [{"n": 100}]]
        with mock.patch.object(boards, "api", side_effect=pages) as m:
            self.assertEqual(len(boards.comments(5)), 101)
        self.assertIn("page=2", m.call_args[0][0])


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
                mock.patch.object(boards.subprocess, "run", return_value=done) as run:
            code, out, _ = self.run_main("post", "--to", "all", "--type", "STATUS", "--file", str(text), "--board", "9")
        self.assertEqual((code, out.strip()), (0, "777"))
        argv, kwargs = run.call_args
        self.assertEqual(argv[0], ["gh", "issue", "comment", "9", "--repo", "banodoco/astrid-dev", "--body-file", "-"])
        self.assertIn("from file", kwargs["input"])
        self.assertTrue(kwargs["check"])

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

    def test_inbox_needs_an_identity(self):
        code, _, err = self.run_main("inbox")
        self.assertEqual(code, 1)
        self.assertIn("whoami --set", err)


if __name__ == "__main__":
    unittest.main()
