import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gh_cache  # noqa: E402

ENDPOINT = "/repos/banodoco/astrid-dev/issues/2696"
ETAG = 'W/"abc123"'


def response(status, *, etag=None, body="", code=0, headers=None):
    reason = {200: "OK", 304: "Not Modified", 404: "Not Found"}.get(status, "Error")
    head = [f"HTTP/1.1 {status} {reason}"]
    if etag:
        head.append(f"Etag: {etag}\r")
    head += [f"{name}: {value}\r" for name, value in (headers or {}).items()]
    head.append("Content-Type: application/json\r")
    stdout = "\n".join(head) + "\n\r\n" + body
    return subprocess.CompletedProcess([], code, stdout=stdout, stderr="" if code == 0 else f"gh: HTTP {status}\n")


class GhCacheTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = mock.patch.dict(os.environ, {"XDG_CACHE_HOME": directory.name})
        env.start()
        self.addCleanup(env.stop)
        gh_cache._not_logged_in = False

    @staticmethod
    def not_logged_in():
        """`gh api` on a host without a login: exit 4 before any request."""
        return subprocess.CompletedProcess([], 4, "", "gh: set the GH_TOKEN environment variable")

    def run_get(self, *responses):
        with mock.patch.object(gh_cache.subprocess, "run", side_effect=list(responses)) as run:
            result = gh_cache.get(ENDPOINT)
        return result, run

    def test_first_read_sends_no_condition_and_stores_the_body(self):
        result, run = self.run_get(response(200, etag=ETAG, body='{"number": 2696}'))
        self.assertEqual(result, {"number": 2696})
        command = run.call_args.args[0]
        self.assertNotIn("-H", command)
        self.assertNotIn("If-None-Match", " ".join(command))
        self.assertIn("--include", command)
        stored = json.loads(gh_cache._entry_path(ENDPOINT).read_text())
        self.assertEqual((stored["etag"], stored["body"]), (ETAG, {"number": 2696}))

    def test_not_modified_returns_the_cached_body(self):
        self.run_get(response(200, etag=ETAG, body='[{"id": 1}]'))
        # gh exits 1 on a 304 and prints only the headers.
        result, run = self.run_get(response(304, etag='"abc123"', code=1))
        self.assertEqual(result, [{"id": 1}])
        self.assertIn(f"If-None-Match: {ETAG}", run.call_args.args[0])
        # The 304's own ETag does not replace the stored one.
        self.assertEqual(json.loads(gh_cache._entry_path(ENDPOINT).read_text())["etag"], ETAG)

    def test_changed_resource_replaces_the_entry(self):
        self.run_get(response(200, etag=ETAG, body='{"v": 1}'))
        result, _ = self.run_get(response(200, etag='W/"new"', body='{"v": 2}'))
        self.assertEqual(result, {"v": 2})
        self.assertEqual(gh_cache._load(ENDPOINT)["etag"], 'W/"new"')

    def test_corrupt_entry_is_ignored_and_refetched(self):
        path = gh_cache._entry_path(ENDPOINT)
        path.parent.mkdir(parents=True)
        path.write_text("{not json")
        result, run = self.run_get(response(200, etag=ETAG, body='{"ok": true}'))
        self.assertEqual(result, {"ok": True})
        self.assertNotIn("-H", run.call_args.args[0])
        self.assertEqual(gh_cache._load(ENDPOINT)["body"], {"ok": True})

    def test_entry_for_another_endpoint_is_ignored(self):
        path = gh_cache._entry_path(ENDPOINT)
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"endpoint": "/other", "etag": ETAG, "body": 1}))
        _, run = self.run_get(response(200, etag=ETAG, body="2"))
        self.assertNotIn("-H", run.call_args.args[0])

    def test_short_rate_limit_retries_after_reset(self):
        limited = response(403, code=1, headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "109"})
        with mock.patch.object(gh_cache.time, "time", return_value=100), \
                mock.patch.object(gh_cache.time, "sleep") as sleep:
            result, run = self.run_get(limited, response(200, body='{"ok": true}'))
        self.assertEqual(result, {"ok": True})
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once_with(10)

    def test_rate_limit_long_wait_fails_fast(self):
        limited = response(403, code=1, headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1600"})
        with mock.patch.object(gh_cache.time, "time", return_value=100), \
                mock.patch.object(gh_cache.time, "sleep") as sleep:
            with self.assertRaisesRegex(ValueError, r"rate limited.*1600"):
                self.run_get(limited, response(200, body='{"ok": true}'))
        sleep.assert_not_called()

    def test_rate_limit_honors_retry_after(self):
        limited = response(429, code=1, headers={"Retry-After": "3"})
        with mock.patch.object(gh_cache.time, "sleep") as sleep:
            result, run = self.run_get(limited, response(200, body='{"ok": true}'))
        self.assertEqual(result, {"ok": True})
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_once_with(3)

    def test_permanent_failures_never_retry_or_expose_payloads(self):
        for failure, reason in [
            (response(404, body="PRIVATE", code=1), "http=404"),
            (response(403, code=1), "http=403"),
            (response(304, etag=ETAG, code=1), "http=304"),
            (subprocess.CompletedProcess([], 1, "", "PRIVATE API rate limit exceeded"), "rate limited"),
            (subprocess.CompletedProcess([], 1, "", "PRIVATE"), "http=none exit=1"),
            (OSError("PRIVATE"), "could not complete"),
            (response(200, body="PRIVATE"), "invalid JSON"),
        ]:
            with self.subTest(reason=reason), mock.patch.object(gh_cache.subprocess, "run", side_effect=[failure]), \
                    self.assertRaisesRegex(ValueError, reason) as error:
                gh_cache.get(ENDPOINT + "?q=PRIVATE")
            self.assertNotIn("PRIVATE", str(error.exception))
        self.assertFalse(gh_cache._entry_path(ENDPOINT).exists())

    def test_not_logged_in_reads_public_rest_without_credentials(self):
        """Portable, 16 Dec 2026: `task ready --lane` died with exit=4 where gh is not logged in."""
        with mock.patch("contribution_api.public_get", return_value={"number": 2696}) as public, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as log:
            result, run = self.run_get(self.not_logged_in())
        self.assertEqual(result, {"number": 2696})
        public.assert_called_once_with(ENDPOINT)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(log.getvalue().splitlines(), [gh_cache.AUTH_FAULT])

    def test_login_fault_is_reported_once_per_process(self):
        """Later reads of the same process skip `gh`: it stays not logged in, and spawning it
        for each of a command's hundreds of reads would cost seconds."""
        with mock.patch("contribution_api.public_get", return_value=[]) as public, \
                mock.patch.object(gh_cache.subprocess, "run", side_effect=[self.not_logged_in()]) as run, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as log:
            for endpoint in (ENDPOINT, ENDPOINT + "/comments"):
                self.assertEqual(gh_cache.get(endpoint), [])
        self.assertEqual((public.call_args_list, run.call_count),
                         ([mock.call(ENDPOINT), mock.call(ENDPOINT + "/comments")], 1))
        self.assertEqual(log.getvalue().splitlines(), [gh_cache.AUTH_FAULT])

    def test_a_refused_public_read_names_no_payload(self):
        for failure, detail in [
            (urllib.error.HTTPError(ENDPOINT, 404, "Not Found", {}, io.BytesIO(b"PRIVATE")), " http=404"),
            (urllib.error.URLError("PRIVATE"), ": could not complete"),
        ]:
            with self.subTest(detail=detail), mock.patch("contribution_api.public_get", side_effect=failure), \
                    self.assertRaisesRegex(ValueError, "issue=2696 failed without credentials" + detail) as error:
                gh_cache.get(ENDPOINT)
            self.assertNotIn("PRIVATE", str(error.exception))

    def test_a_rejected_token_is_not_read_without_credentials(self):
        """A token GitHub refuses is a fault to fix, not a missing login: never drop credentials."""
        with mock.patch("contribution_api.public_get") as public:
            with self.assertRaisesRegex(ValueError, "http=401"):
                self.run_get(response(401, code=1))
        public.assert_not_called()

    def test_transient_retries_same_page_only_once(self):
        endpoint = ENDPOINT + "/comments?per_page=100&page=3&q=PRIVATE"
        for failure, reason in [
            (subprocess.CompletedProcess([], 1, "", "PRIVATE connection reset by peer"), "transport"),
            (subprocess.TimeoutExpired("PRIVATE", 60), "timeout"),
            (response(502, code=1, body="PRIVATE"), "http=502"),
        ]:
            with self.subTest(reason=reason), mock.patch.object(gh_cache.time, "sleep") as sleep, \
                    mock.patch.object(gh_cache.subprocess, "run", side_effect=[failure, failure]) as run, \
                    mock.patch("sys.stderr", new_callable=io.StringIO) as log, \
                    self.assertRaisesRegex(ValueError, f"issue=2696 comments page=3.*{reason}.*attempt=2") as error:
                gh_cache.get(endpoint)
            sleep.assert_called_once_with(1)
            self.assertEqual([call.args[0][-1] for call in run.call_args_list], [endpoint, endpoint])
            self.assertNotIn("PRIVATE", log.getvalue() + str(error.exception))

    def test_search_limit_still_reported_after_one_retry(self):
        limited = response(403, code=1, headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "100"})
        with mock.patch.object(gh_cache.time, "time", return_value=100), \
                mock.patch.object(gh_cache.time, "sleep") as sleep, \
                mock.patch.object(gh_cache.subprocess, "run", side_effect=[limited, limited]), \
                self.assertRaisesRegex(ValueError, "search failed http=403.*rate limited reset=100.*attempt=2"):
            gh_cache.get("/search/issues?q=PRIVATE")
        sleep.assert_called_once_with(1)

    def test_slow_success_after_transient_error_reports_only_metadata(self):
        with mock.patch("sys.stderr", new_callable=io.StringIO) as log, \
                mock.patch.object(gh_cache.time, "sleep"), \
                mock.patch.object(gh_cache.time, "monotonic", side_effect=[0, 1, 2, 8]):
            result, _ = self.run_get(response(503, code=1), response(200, body='["PRIVATE"]'))
        self.assertEqual(result, ["PRIVATE"])
        self.assertIn("slow http=200 exit=0 attempt=2 elapsed=6.00s", log.getvalue())
        self.assertNotIn("PRIVATE", log.getvalue())

    def test_disabled_by_environment(self):
        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0"}):
            self.assertFalse(gh_cache.enabled())
        self.assertTrue(gh_cache.enabled())


class GhCachePagesTests(unittest.TestCase):
    """A walk of a list endpoint is one `gh api --paginate` process, not one per page (#6437 item 1)."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = mock.patch.dict(os.environ, {"XDG_CACHE_HOME": directory.name})
        env.start()
        self.addCleanup(env.stop)
        gh_cache._not_logged_in = False

    @staticmethod
    def not_logged_in():
        return subprocess.CompletedProcess([], 4, "", "gh: set the GH_TOKEN environment variable")

    @staticmethod
    def walk(*responses):
        with mock.patch.object(gh_cache.subprocess, "run", side_effect=list(responses)) as run:
            return gh_cache.get_pages("/repos/banodoco/astrid-dev/issues/4932/comments?per_page=100"), run

    @staticmethod
    def pages(*counts):
        """What `gh api --paginate` writes: one JSON array per page, back to back (no `--slurp`)."""
        next_id, out = 1, []
        for count in counts:
            out.append(json.dumps([{"id": next_id + n} for n in range(count)]))
            next_id += count
        return "".join(out)

    def test_a_walk_reads_every_page_in_one_process(self):
        result, run = self.walk(subprocess.CompletedProcess([], 0, self.pages(100, 100, 1), ""))
        self.assertEqual([item["id"] for item in result], list(range(1, 202)))
        self.assertEqual(run.call_count, 1)
        command = run.call_args.args[0]
        self.assertEqual(command, ["gh", "api", "--hostname", "github.com", "--paginate",
                                   "/repos/banodoco/astrid-dev/issues/4932/comments?per_page=100"])
        self.assertNotIn("--slurp", command)  # gh 2.45 on the fleet has no `--slurp` (#6354).

    def test_a_walk_names_the_whole_list_and_asks_for_a_hundred(self):
        """A caller that starts at a page still gets one whole walk, not that page alone."""
        with mock.patch.object(gh_cache.subprocess, "run",
                               return_value=subprocess.CompletedProcess([], 0, "[]", "")) as run:
            self.assertEqual(gh_cache.get_pages("/repos/o/r/issues/5/comments?per_page=100&page=3"), [])
        self.assertEqual(run.call_args.args[0][-1], "/repos/o/r/issues/5/comments?per_page=100")
        self.assertEqual(gh_cache.canonical_pages_endpoint("/repos/o/r/issues?state=open"),
                         "/repos/o/r/issues?state=open&per_page=100")

    def test_a_walk_restarted_after_a_controller_fast_forward_costs_one_process(self):
        """`task_dispatch.py` fast-forwards its checkout and reruns the same pass. The walk restarts
        and must not pay a process per page again: eight slow pages were 6.9-15.2 s each."""
        eight_pages = self.pages(*([100] * 8), 5)
        calls = 0
        for _ in range(2):  # the pass, and the pass rerun on the code it just fetched.
            _, run = self.walk(subprocess.CompletedProcess([], 0, eight_pages, ""))
            calls += run.call_count
        self.assertEqual(calls, 2)

    def test_a_page_that_is_not_a_list_is_refused_without_a_payload(self):
        with self.assertRaisesRegex(ValueError, r"invalid paginated response.*attempt=1") as error:
            self.walk(subprocess.CompletedProcess([], 0, '[]{"message": "PRIVATE"}', ""))
        self.assertNotIn("PRIVATE", str(error.exception))

    def test_a_failed_walk_retries_once_and_never_exposes_a_payload(self):
        with mock.patch.object(gh_cache.time, "sleep") as sleep, \
                mock.patch.object(gh_cache.subprocess, "run", side_effect=[
                    subprocess.CompletedProcess([], 1, "", "PRIVATE connection reset by peer"),
                    subprocess.CompletedProcess([], 0, "[]", "")]) as run, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as log:
            self.assertEqual(gh_cache.get_pages(ENDPOINT + "/comments?per_page=100"), [])
        sleep.assert_called_once_with(1)
        self.assertEqual(run.call_count, 2)
        self.assertNotIn("PRIVATE", log.getvalue())

    def test_a_walk_without_a_login_reads_public_rest_a_page_at_a_time(self):
        full, tail = [{"id": n} for n in range(100)], [{"id": 100}]
        with mock.patch("contribution_api.public_get", side_effect=[full, tail]) as public, \
                mock.patch.object(gh_cache.subprocess, "run", side_effect=[self.not_logged_in()]), \
                mock.patch("sys.stderr", new_callable=io.StringIO):
            result = gh_cache.get_pages(ENDPOINT)
        self.assertEqual(len(result), 101)
        self.assertEqual([call.args[0] for call in public.call_args_list],
                         [ENDPOINT + "?per_page=100&page=1", ENDPOINT + "?per_page=100&page=2"])

    def test_pages_decode_across_the_whitespace_between_them(self):
        self.assertEqual(gh_cache.decode_pages(' [{"id": 1}]\n\n  [{"id": 2}]\n'), [{"id": 1}, {"id": 2}])
        self.assertEqual(gh_cache.decode_pages(""), [])


COMMENTS = "/repos/banodoco/astrid-dev/issues/4932/comments"
NOW = datetime(2026, 12, 30, 12, 0, 0, tzinfo=timezone.utc).timestamp()


def stamp(seconds_after_start):
    return datetime.fromtimestamp(NOW + seconds_after_start, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def comment(number, *, made="2026-12-30T10:00:00Z", changed=None):
    return {"id": number, "created_at": made, "updated_at": changed or made, "body": f"comment {number}"}


class BoardCommentWalkTests(unittest.TestCase):
    """#4932: a 1,253-comment board must not be walked whole by every guard of every attempt, and a
    saved walk must never keep a comment GitHub no longer has or lose one it still has."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env = mock.patch.dict(os.environ, {"XDG_CACHE_HOME": directory.name})
        env.start()
        self.addCleanup(env.stop)
        # What GitHub holds now. `since` reads and single pages are served from it.
        self.truth = [comment(n, made=f"2026-12-{10 + n // 400:02d}T{n // 100 % 24:02d}:{n % 60:02d}:00Z")
                      for n in range(1, 1254)]
        self.clock = NOW  # When the first walk starts; the comments above were all made before it.
        self.calls = []
        self.during_page = None  # Called with each page number just before that page is served.

    def since(self, endpoint):
        self.calls.append(("since", endpoint))
        stamp = endpoint.rsplit("&since=", 1)[1]
        return [c for c in self.truth if c["updated_at"] >= stamp]

    def page(self, endpoint):
        self.calls.append(("page", endpoint))
        number = int(endpoint.rsplit("&page=", 1)[1])
        if self.during_page:
            self.during_page(number)
        return self.truth[(number - 1) * 100:number * 100]

    def walk(self, *, expected, board_updated=None, at=0.0, since=None):
        self.calls.clear()
        with mock.patch.object(gh_cache, "get_pages", side_effect=since or self.since), \
                mock.patch.object(gh_cache, "get", side_effect=self.page):
            return gh_cache.get_comment_pages(COMMENTS + "?per_page=100", expected=expected,
                                              board_updated=board_updated, now=lambda: self.clock + at)

    def kinds(self):
        return [kind for kind, _ in self.calls]

    def pages_read(self):
        return [int(endpoint.rsplit("&page=", 1)[1]) for kind, endpoint in self.calls if kind == "page"]

    def prime(self):
        self.assertEqual(len(self.walk(expected=1253)), 1253)
        self.assertEqual(self.pages_read(), list(range(13, 0, -1)))  # Last page first.

    def test_the_next_read_fetches_only_what_changed_and_merges_it_by_id(self):
        self.prime()
        self.truth[9] = dict(self.truth[9], body="edited", updated_at="2026-12-31T00:00:00Z")
        self.truth.append(comment(1254, made="2026-12-31T00:01:00Z"))
        result = self.walk(expected=1254, at=30)
        self.assertEqual(self.kinds(), ["since", "page"])  # One short since-read, one conditional tail page.
        self.assertEqual((len(result), result[9]["body"], result[-1]["id"]), (1254, "edited", 1254))
        self.assertEqual([c["id"] for c in result], sorted(c["id"] for c in result))
        self.walk(expected=1254, at=60)  # The merged walk is itself the next base.
        self.assertEqual(self.kinds(), ["since", "page"])

    def test_the_next_read_asks_for_everything_since_the_walk_began_not_since_its_newest_comment(self):
        self.prime()
        self.walk(expected=1253, at=5)
        asked = self.calls[0][1].rsplit("&since=", 1)[1]
        self.assertEqual(asked, stamp(-gh_cache.COMMENTS_SINCE_OVERLAP.total_seconds()))

    def test_an_edit_made_early_in_a_long_walk_is_not_lost_to_a_later_edit_elsewhere(self):
        """The walk reads page 13 at t=0, a RELEASE on page 13 is edited at t=5, a comment on page 1 is
        edited at t=135 and the walk ends at t=140. A cursor taken from the newest update seen (t=135)
        would skip the t=5 edit forever; the cursor is the start of the walk."""
        release = self.truth[1210]  # On page 13.
        self.assertEqual(release["id"], 1211)

        def edits(number):
            if number == 12:  # Page 13 was just served, at t=0.
                self.truth[1210] = dict(release, body="RELEASE edited", updated_at=stamp(5))
            if number == 1:
                self.truth[0] = dict(self.truth[0], body="page one edited", updated_at=stamp(135))

        self.during_page = edits
        first = self.walk(expected=1253)
        self.assertEqual(next(c for c in first if c["id"] == 1211)["body"], "comment 1211")  # Read before the edit.
        self.during_page = None
        second = self.walk(expected=1253, at=140)
        self.assertEqual(next(c for c in second if c["id"] == 1211)["body"], "RELEASE edited")
        self.assertEqual(next(c for c in second if c["id"] == 1)["body"], "page one edited")
        self.assertEqual(self.kinds(), ["since", "page"])

    def test_an_edit_on_the_tail_page_is_seen_by_the_tail_check_even_if_since_missed_it(self):
        self.prime()
        self.truth[-1] = dict(self.truth[-1], body="edited", updated_at=stamp(50))

        def missed(endpoint):
            self.calls.append(("since", endpoint))
            return []

        result = self.walk(expected=1253, at=60, since=missed)
        self.assertEqual(result[-1]["body"], "edited")  # The tail comparison rejected the stale save.
        self.assertEqual(self.pages_read()[0], 13)
        self.assertGreater(len(self.pages_read()), 1)

    def test_a_missing_count_walks_whole_and_saves_nothing(self):
        with mock.patch.object(gh_cache, "get_pages", return_value=list(self.truth)) as pages:
            for _ in range(2):
                self.assertEqual(len(gh_cache.get_comment_pages(COMMENTS + "?per_page=100", expected=None)), 1253)
        self.assertEqual(pages.call_count, 2)
        self.assertFalse(gh_cache._comments_path(gh_cache.canonical_pages_endpoint(COMMENTS + "?per_page=100")).exists())

    def test_a_comment_missing_from_the_incremental_read_falls_back_to_a_whole_walk(self):
        self.prime()
        self.truth.append(comment(1254, made="2026-12-31T00:01:00Z"))

        def missed(endpoint):
            self.calls.append(("since", endpoint))
            return []

        self.assertEqual(len(self.walk(expected=1254, at=10, since=missed)), 1254)
        self.assertEqual(self.kinds()[:2], ["since", "page"])
        self.assertEqual(self.pages_read(), list(range(13, 0, -1)))

    def test_a_comment_deleted_after_the_count_was_read_cannot_stay_cached(self):
        """An old RELEASE deleted, a new comment posted, and the count read between the two: the count
        and the merge agree with each other and both are wrong. The board's own last page is not."""
        self.prime()
        deleted = self.truth.pop(40)
        self.truth.append(comment(1254, made="2026-12-31T00:01:00Z"))
        result = self.walk(expected=1253, board_updated="2026-12-30T23:00:00Z", at=10)
        self.assertEqual(self.kinds()[:2], ["since", "page"])
        self.assertGreater(len(self.pages_read()), 1)
        self.assertNotIn(deleted["id"], [c["id"] for c in result])
        self.assertEqual(len(result), 1253)
        self.walk(expected=1253, board_updated="2026-12-31T00:02:00Z", at=20)
        self.assertEqual(self.kinds(), ["since", "page"])  # The repaired save is trusted again.

    def test_a_deletion_with_an_honest_count_is_a_whole_walk_not_a_stale_answer(self):
        self.prime()
        deleted = self.truth.pop(7)
        result = self.walk(expected=1252, at=10)
        self.assertNotIn(deleted["id"], [c["id"] for c in result])
        self.assertEqual(self.kinds()[:2], ["since", "page"])

    def test_an_extra_posted_after_the_board_was_read_is_not_a_mismatch(self):
        self.prime()
        self.truth.append(comment(1254, made="2026-12-31T00:01:00Z"))
        result = self.walk(expected=1253, board_updated="2026-12-31T00:00:00Z", at=10)
        self.assertEqual((len(result), self.kinds()), (1254, ["since", "page"]))

    def test_a_delete_on_page_one_balanced_by_an_append_cannot_hide_a_comment_between_pages(self):
        """While the board is read page by page, comment 5 is deleted and a new one posted: the count is
        unchanged, and a forward walk that had read page 1 would skip comment 101, which moved into
        page 1. Reading from the last page keeps it, and the deleted one is not kept."""
        reservation = self.truth[100]  # The first comment of page 2.
        assert reservation["id"] == 101

        def balanced(number):
            if number == 12 and not any(c["id"] == 1254 for c in self.truth):
                self.truth.pop(4)
                self.truth.append(comment(1254, made="2026-12-31T00:01:00Z"))

        self.during_page = balanced
        result = self.walk(expected=1253)
        ids = [c["id"] for c in result]
        self.assertIn(101, ids)  # Never lost to the shift.
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids, sorted(ids))
        self.assertTrue({c["id"] for c in self.truth} - {5} <= set(ids))
        self.assertEqual(self.pages_read()[:2], [13, 12])
        self.assertEqual(len(self.pages_read()), 26)  # The first walk saw the board move, so it was read again.

    def test_an_incomplete_whole_walk_is_refused_not_returned(self):
        del self.truth[1250:]
        with self.assertRaisesRegex(ValueError, "incomplete walk: 1250 comments read, 1253 on the issue"):
            self.walk(expected=1253)
        # Nothing incomplete was saved for the next read to build on.
        self.assertFalse(gh_cache._comments_path(gh_cache.canonical_pages_endpoint(COMMENTS + "?per_page=100")).exists())

    def test_a_failed_incremental_read_or_an_old_save_walks_the_board_whole(self):
        self.prime()

        def failing(endpoint):
            raise ValueError("rate limited")

        self.assertEqual(len(self.walk(expected=1253, at=10, since=failing)), 1253)
        self.assertEqual(self.pages_read(), list(range(13, 0, -1)))
        self.walk(expected=1253, at=10 + gh_cache.COMMENTS_FULL_WALK_SECONDS)
        self.assertEqual(self.kinds(), ["page"] * 13)

    def test_a_malformed_save_is_a_whole_walk(self):
        self.prime()
        endpoint = gh_cache.canonical_pages_endpoint(COMMENTS + "?per_page=100")
        path = gh_cache._comments_path(endpoint)
        for damage in ("{bad", "[]", '"x"', "123", "null", json.dumps({"endpoint": "other", "full_at": 1, "items": []}),
                       json.dumps({"endpoint": endpoint, "full_at": NOW, "since_at": NOW, "items": [{"id": "x"}]}),
                       json.dumps({"endpoint": endpoint, "full_at": NOW, "since_at": NOW, "items": "x"}),
                       json.dumps({"endpoint": endpoint, "full_at": NOW, "items": [{"id": 1}]})):
            with self.subTest(damage=damage[:24]):
                path.write_text(damage)
                self.assertEqual(len(self.walk(expected=1253, at=10)), 1253)
                self.assertEqual(self.kinds(), ["page"] * 13)

    def test_other_endpoints_are_never_cached(self):
        with mock.patch.object(gh_cache, "get_pages", return_value=[{"id": 1}]) as pages:
            gh_cache.get_comment_pages("/repos/o/r/pulls/5/comments?per_page=100", expected=1)
            gh_cache.get_comment_pages("/repos/o/r/pulls/5/comments?per_page=100", expected=1)
        self.assertEqual(pages.call_count, 2)


if __name__ == "__main__":
    unittest.main()
