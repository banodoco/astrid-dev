"""Conditional GitHub REST reads: an unchanged read costs no rate limit.

`get(endpoint)` sends `If-None-Match` with the ETag of the last response it
saw for that endpoint. GitHub answers 304 Not Modified, which does not count
against the rate limit, and the cached body is returned. Entries live under
`${XDG_CACHE_HOME:-~/.cache}/astrid-dev/gh-etag/`, one file per endpoint,
written atomically so concurrent processes on one machine share them safely.

`ASTRID_GH_CACHE=0` turns the cache off; `ASTRID_GH_CACHE_STATS=1` prints a
one-line count of 304 and 200 responses to stderr when the process exits.
Slow attempts (5s or more) and retries report only bounded metadata to stderr.
A transient failure can retry once, with at most 10s of sleep.

On a host where `gh` is not logged in (exit 4), reads fall back to public REST
without credentials after one TOOL-FAULT line per process; later reads of that
process no longer start `gh`.
"""
from __future__ import annotations

import atexit
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

_STATUS = re.compile(r"HTTP/\S+\s+(\d{3})")
_PRUNE_DAYS = 7
STATS = {"304": 0, "200": 0}
AUTH_EXIT = 4  # `gh api` before any request: the host is not logged in.
AUTH_FAULT = ("TOOL-FAULT: gh is not logged in on this host (gh api exit 4); public reads continue "
              "without credentials. Fix: gh auth login")
_not_logged_in = False


def enabled() -> bool:
    return os.environ.get("ASTRID_GH_CACHE", "1") != "0"


def cache_dir() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return Path(base) / "astrid-dev" / "gh-etag"


def _entry_path(endpoint: str) -> Path:
    return cache_dir() / (hashlib.sha256(endpoint.encode("utf-8")).hexdigest() + ".json")


def _load(endpoint: str):
    """The cached {etag, body} for `endpoint`, or None when absent or unusable."""
    try:
        entry = json.loads(_entry_path(endpoint).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if (not isinstance(entry, dict) or entry.get("endpoint") != endpoint
            or not isinstance(entry.get("etag"), str) or not entry["etag"] or "body" not in entry):
        return None
    return entry


def _store(endpoint: str, etag: str, body) -> None:
    directory = cache_dir()
    try:
        directory.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as file:
                json.dump({"endpoint": endpoint, "etag": etag, "body": body}, file)
            os.replace(temporary, _entry_path(endpoint))
        except BaseException:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise
    except OSError:
        return  # A cache that cannot be written only costs the next read.
    if random.random() < 0.01:
        _prune(directory)


def _prune(directory: Path) -> None:
    # Reads with a changing query (`since=`) leave entries nobody asks for again.
    cutoff = time.time() - _PRUNE_DAYS * 86400
    for path in directory.glob("*.json"):
        try:
            if path.stat().st_mtime < cutoff:
                path.unlink()
        except OSError:
            pass


def _parse(stdout: str):
    """(status, headers, body text) from `gh api -i` output."""
    parts = re.split(r"\r?\n\r?\n", stdout, maxsplit=1)
    head, body = parts[0], parts[1] if len(parts) > 1 else ""
    lines = head.splitlines()
    match = _STATUS.match(lines[0]) if lines else None
    status = int(match[1]) if match else None
    headers = {}
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if sep:
            headers[name.strip().lower()] = value.strip()
    return status, headers, body


def _rate_limit_delay(headers: dict[str, str]) -> int | None:
    """Seconds until a limited GET may retry, if GitHub supplied them."""
    retry_after = headers.get("retry-after", "")
    if re.fullmatch(r"[0-9]{1,12}", retry_after):
        return int(retry_after)
    reset = headers.get("x-ratelimit-reset", "")
    if headers.get("x-ratelimit-remaining") == "0" and re.fullmatch(r"[0-9]{1,12}", reset):
        return max(int(reset) - int(time.time()) + 1, 1)
    return None


def _target(endpoint: str) -> str:
    """Only fixed route names and bounded numeric identifiers may reach diagnostics."""
    path, _, query = endpoint.partition("?")
    issue = re.fullmatch(r"/?repos/[^/]+/[^/]+/issues/([0-9]{1,12})(/comments)?", path)
    target = "search" if path.lstrip("/").startswith("search/") else "rest"
    if issue:
        target = f"issue={issue[1]}" + (" comments" if issue[2] else "")
    page = re.search(r"(?:^|&)page=([0-9]{1,9})(?:&|$)", query)
    return target + (f" page={page[1]}" if page else "")


def _report() -> None:
    print(f"gh_cache: 304={STATS['304']} 200={STATS['200']}", file=sys.stderr)


if os.environ.get("ASTRID_GH_CACHE_STATS") == "1":
    atexit.register(_report)


_RATE_LIMIT_MAX_WAIT = 10
_PAGES_TIMEOUT = 300  # a whole walk, not one page: eight pages of a busy board fit inside it.


def public_read(endpoint: str):
    """A public REST read without credentials: what `gh` could not fetch for want of a login.

    The fault is reported once per process, so a command that makes many reads prints one line.
    GitHub's own refusal of the read (a private resource, or the anonymous limit of 60 reads an
    hour) is a ValueError that names neither a payload nor a token."""
    global _not_logged_in
    if not _not_logged_in:
        _not_logged_in = True
        print(AUTH_FAULT, file=sys.stderr)
    # Imported here: gh_cache otherwise reads nothing of the workspace, and only a host
    # without a login needs this module.
    import contribution_api
    target = _target(endpoint)
    try:
        return contribution_api.public_get(endpoint)
    except urllib.error.HTTPError as exc:
        raise ValueError(f"gh api GET {target} failed without credentials http={exc.code}") from None
    except OSError:  # URLError and a timeout: the read did not complete.
        raise ValueError(f"gh api GET {target} failed without credentials: could not complete") from None


def canonical_pages_endpoint(endpoint: str) -> str:
    """The identity of a whole walk of `endpoint`: its `page=` removed, `per_page=100` kept."""
    path, _, query = endpoint.partition("?")
    kept = [pair for pair in query.split("&") if pair and not pair.startswith("page=")]
    if not any(pair.split("=", 1)[0] == "per_page" for pair in kept):
        kept.append("per_page=100")
    return path + "?" + "&".join(kept)


def decode_pages(output: str):
    """Every page of a `gh api --paginate` walk, in order.

    The fleet's gh 2.45 has no `--slurp`, so `--paginate` writes one JSON array per page,
    back to back: `json.loads` refuses that, and `raw_decode` reads one page at a time
    (the parse #6354 gave `release_gate.py`)."""
    decoder, items, position = json.JSONDecoder(), [], 0
    while True:
        while position < len(output) and output[position] in " \t\r\n":
            position += 1
        if position >= len(output):
            return items
        page, position = decoder.raw_decode(output, position)
        if not isinstance(page, list):
            raise ValueError("a page is not a JSON list")
        items += page


def _public_pages(endpoint: str):
    """Every page of `endpoint` through the credential-less reader: `--paginate` needs a login."""
    items, page = [], 1
    while True:
        chunk = public_read(f"{endpoint}&page={page}")
        if not isinstance(chunk, list):
            raise ValueError(f"gh api GET {_target(endpoint)} page={page} is not a JSON list")
        items += chunk
        if len(chunk) < 100:
            return items
        page += 1


def get_pages(endpoint: str):
    """Every page of a list endpoint, in one `gh api --paginate` process.

    One page per `gh` process cost 6.9-15.2 s a page on the AWS fleet, and a
    `task_dispatch.py` controller fast-forward restarted the walk from page 1 (#6437 item 1).
    A walk read in one process is restart-safe: a fast-forward re-pays one call, never N,
    and the per-page ETag entries this module keeps for single-page reads are untouched."""
    endpoint = canonical_pages_endpoint(endpoint)
    if _not_logged_in:  # gh refused for want of a login earlier in this process.
        return _public_pages(endpoint)
    command = ["gh", "api", "--hostname", "github.com", "--paginate", endpoint]
    target = _target(endpoint)
    for attempt in (1, 2):
        start = time.monotonic()
        delay = None
        try:
            result = subprocess.run(command, capture_output=True, encoding="utf-8",
                                    timeout=_PAGES_TIMEOUT, check=False)
        except subprocess.TimeoutExpired:
            reason, delay = "timeout", 1
        except (OSError, UnicodeError):
            reason = "could not complete"
        else:
            if not result.returncode:
                break
            if result.returncode == AUTH_EXIT:
                return _public_pages(endpoint)
            reason = f"exit={result.returncode}"
            limited = re.search(r"(?:API|secondary) rate limit", result.stderr or "", re.I)
            if limited:
                reason += " rate limited"
                delay = 1
            elif re.search(r"connection reset by peer|i/o timeout|TLS handshake timeout|unexpected EOF|"
                           r"context deadline exceeded|temporary failure in name resolution",
                           result.stderr or "", re.I):
                reason += " transport"
                delay = 1
        detail = f"gh api GET {target} failed {reason} attempt={attempt} elapsed={time.monotonic() - start:.2f}s"
        if attempt == 2 or delay is None or delay > _RATE_LIMIT_MAX_WAIT:
            raise ValueError(detail)
        print(f"{detail} retrying in {delay}s", file=sys.stderr)
        time.sleep(delay)
    elapsed = time.monotonic() - start
    try:
        items = decode_pages(result.stdout or "")
    except ValueError as exc:
        raise ValueError(f"gh api GET {target} invalid paginated response ({exc}) attempt={attempt}") from None
    STATS["200"] += 1
    if elapsed >= 5:
        print(f"gh api GET {target} walked pages slow exit=0 elapsed={elapsed:.2f}s", file=sys.stderr)
    return items


COMMENTS_FULL_WALK_SECONDS = 600  # A deleted comment never shows in a `since` read; a full walk this often does.
COMMENTS_SINCE_OVERLAP = timedelta(minutes=2)  # `since` has one-second grain; overlap and dedupe by id.


def _comments_path(endpoint: str) -> Path:
    return cache_dir() / ("comments-" + hashlib.sha256(endpoint.encode("utf-8")).hexdigest() + ".json")


def _comment_time(value) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _load_comments(endpoint: str):
    """The saved walk of `endpoint`, or None when absent or unusable."""
    try:
        entry = json.loads(_comments_path(endpoint).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(entry, dict):
        return None  # Valid JSON that is not a saved walk: read the board whole.
    items = entry.get("items")
    if (entry.get("endpoint") != endpoint or not isinstance(entry.get("full_at"), (int, float))
            or not isinstance(entry.get("since_at"), (int, float)) or not isinstance(items, list)
            or any(not isinstance(item, dict) or type(item.get("id")) is not int for item in items)):
        return None
    return entry


def _store_comments(endpoint: str, items: list, full_at: float, since_at: float) -> None:
    """Save a walk with the two instants it is read against. `since_at` is when the read that built
    it STARTED, less the overlap: an edit made while it was being read is never older than that, so
    the next incremental read, which asks for everything since then, cannot miss it."""
    directory = cache_dir()
    try:
        directory.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=directory, prefix=".tmp-", suffix=".json")
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as file:
                json.dump({"endpoint": endpoint, "full_at": full_at, "since_at": since_at, "items": items}, file)
            os.replace(temporary, _comments_path(endpoint))
        except BaseException:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise
    except OSError:
        return  # A cache that cannot be written only costs the next read a full walk.


def _consistent(items: list, expected: int | None, board_updated) -> bool:
    """Whether an incremental result agrees with the board's own comment count.

    Fewer comments than the board counts means one was missed. More is fine only when the extras
    were posted after the board was read."""
    if expected is None:
        return True
    if len(items) == expected:
        return True
    if len(items) < expected:
        return False
    read_at = _comment_time(board_updated)
    newer = sum(1 for item in items if read_at is not None
                and (made := _comment_time(item.get("created_at"))) is not None and made > read_at)
    return len(items) - expected <= newer


def _tail_matches(endpoint: str, items: list) -> bool:
    """Whether the board's own last page, read now, is exactly the tail of `items`.

    A deleted comment never shows in a `since` read and a count can be coincidentally right, but
    deleting any comment moves every later one a place: the last page then differs from the
    saved tail in length or in ids. One conditional page read (free when unchanged) settles it."""
    if not items:
        return True
    page = (len(items) - 1) // 100 + 1
    tail = get(f"{endpoint}&page={page}")
    return (isinstance(tail, list) and all(isinstance(item, dict) for item in tail)
            and [(item.get("id"), item.get("updated_at")) for item in tail]
            == [(item["id"], item.get("updated_at")) for item in items[(page - 1) * 100:]])


def _walk_backward(endpoint: str, expected: int) -> list:
    """Every comment of an issue, read from its last page to its first.

    A page-numbered list moves under a reader: deleting a comment on page 1 pulls the first
    comment of page 2 into page 1, and a forward walk that has already read page 1 then skips it
    while an append at the end keeps the total right. Read in the other order, a deletion can only
    show a comment twice, which merging by id absorbs, and an append lands past what was read.
    Nothing that survives the walk is missed. Pages are read one at a time because their order is
    the guarantee."""
    last = max(1, -(-expected // 100))
    found: dict[int, dict] = {}

    def read(number):
        chunk = get(f"{endpoint}&page={number}")
        if (not isinstance(chunk, list)
                or any(not isinstance(item, dict) or type(item.get("id")) is not int for item in chunk)):
            raise ValueError(f"gh api GET {_target(endpoint)} page={number} is not a list of comments")
        found.update((item["id"], item) for item in chunk)
        return chunk

    number, chunk = last, read(last)
    while len(chunk) >= 100:  # Posted since the count was read: keep going to the true end.
        number += 1
        chunk = read(number)
    for number in range(last - 1, 0, -1):
        read(number)
    return [found[key] for key in sorted(found)]


def get_comment_pages(endpoint: str, *, expected: int | None, board_updated=None, now=time.time):
    """Every comment of an issue, reading only what changed since the last walk.

    A board of 1,253 comments is 13 pages; walking it whole on every guard of every attempt took
    about 40 minutes a pass and starved the lane (#4932). A board reservation and its RELEASE are
    custody, so a result is never trusted on the cache's word alone:

    - `expected` is the issue's own comment count. Without it nothing can be checked, so the board
      is walked whole and nothing is saved.
    - An incremental read (`since` the newest update seen, less an overlap, merged by id) is used
      only when it agrees with `expected` and the board's current last page equals the merged tail
      (ids and update times), which also exposes a comment deleted after the count was read. It asks
      for everything since the instant the saved walk began being read, never since the newest
      comment it holds: an edit to a page read early in a long walk is newer than that instant.
    - A first read, an unreadable or old save (`COMMENTS_FULL_WALK_SECONDS`), a failed read or any
      disagreement walks the board whole, last page first (`_walk_backward`), so a deletion and an
      append that cancel in the count cannot hide a comment that moved between pages. A whole walk
      that still disagrees with `expected` is an incomplete read and raises: the caller never
      decides custody from it."""
    endpoint = canonical_pages_endpoint(endpoint)
    if (not re.search(r"/issues/[0-9]+/comments\?", endpoint) or not endpoint.startswith(("/repos/", "repos/"))
            or expected is None):
        return get_pages(endpoint)
    saved = _load_comments(endpoint)
    moment = now()
    if saved is not None and saved["items"] and 0 <= moment - saved["full_at"] < COMMENTS_FULL_WALK_SECONDS:
        fetch_started = now()  # Before the request: nothing edited from here on can be older than it.
        since = datetime.fromtimestamp(saved["since_at"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            changed = get_pages(endpoint + f"&since={since}")
            valid = all(isinstance(item, dict) and type(item.get("id")) is int for item in changed)
        except ValueError:
            changed, valid = None, False
        if valid:
            merged = {item["id"]: item for item in saved["items"]}
            merged.update((item["id"], item) for item in changed)
            items = [merged[key] for key in sorted(merged)]
            try:
                trusted = _consistent(items, expected, board_updated) and _tail_matches(endpoint, items)
            except ValueError:
                trusted = False
            if trusted:
                _store_comments(endpoint, items, saved["full_at"], max(
                    saved["since_at"], fetch_started - COMMENTS_SINCE_OVERLAP.total_seconds()))
                return items
    # The board can move while it is read; one more walk settles that. A second disagreement is not
    # movement but a short read, and no custody decision is made from it.
    for attempt in (1, 2):
        items = _walk_backward(endpoint, expected)
        if _consistent(items, expected, board_updated):
            break
    else:
        raise ValueError(f"gh api GET {_target(endpoint)} incomplete walk: {len(items)} comments read, "
                         f"{expected} on the issue")
    if all(isinstance(item, dict) and type(item.get("id")) is int for item in items):
        # `moment` was read before the first page: an edit during the walk, however long, is newer than it.
        _store_comments(endpoint, items, moment, moment - COMMENTS_SINCE_OVERLAP.total_seconds())
    return items


def get(endpoint: str):
    """GET a GitHub REST endpoint as parsed JSON, free when it has not changed."""
    if _not_logged_in:  # gh refused for want of a login earlier in this process.
        return public_read(endpoint)
    cached = _load(endpoint)
    command = ["gh", "api", "--hostname", "github.com", "--include"]
    if cached is not None:
        command += ["-H", f"If-None-Match: {cached['etag']}"]
    command.append(endpoint)
    target = _target(endpoint)
    for attempt in (1, 2):
        start = time.monotonic()
        delay = None
        try:
            result = subprocess.run(command, capture_output=True, encoding="utf-8", timeout=60, check=False)
        except subprocess.TimeoutExpired:
            reason, delay = "timeout", 1
        except (OSError, UnicodeError):
            reason = "could not complete"
        else:
            status, headers, body = _parse(result.stdout or "")
            reason = f"http={status or 'none'} exit={result.returncode}"
            if (status == 304 and cached is not None) or (status == 200 and not result.returncode):
                break
            if result.returncode == AUTH_EXIT:
                return public_read(endpoint)
            limited = re.search(r"(?:API|secondary) rate limit", result.stderr or "", re.I)
            if status in (403, 429) or (status is None and limited):
                delay = _rate_limit_delay(headers)
                if limited or delay is not None or status == 429 or headers.get("x-ratelimit-remaining") == "0":
                    reason += " rate limited"
                    reset = headers.get("x-ratelimit-reset", "")
                    if re.fullmatch(r"[0-9]{1,12}", reset):
                        reason += f" reset={reset}"
                    if delay is not None:
                        reason += f" wait={delay}s"
            elif status in (500, 502, 503, 504):
                delay = _rate_limit_delay(headers) if "retry-after" in headers else 1
            elif status is None and result.returncode == 1 and re.search(
                    r"connection reset by peer|i/o timeout|TLS handshake timeout|unexpected EOF|"
                    r"context deadline exceeded|temporary failure in name resolution",
                    result.stderr or "", re.I):
                reason += " transport"
                delay = 1
        detail = f"gh api GET {target} failed {reason} attempt={attempt} elapsed={time.monotonic() - start:.2f}s"
        if attempt == 2 or delay is None or delay > _RATE_LIMIT_MAX_WAIT:
            raise ValueError(detail)
        print(f"{detail} retrying in {delay}s", file=sys.stderr)
        time.sleep(delay)
    elapsed = time.monotonic() - start
    if elapsed >= 5:
        print(f"gh api GET {target} slow {reason} attempt={attempt} elapsed={elapsed:.2f}s", file=sys.stderr)
    if status == 304 and cached is not None:
        # gh exits 1 on a 304; the status line, not the exit code, says what happened.
        STATS["304"] += 1
        try:
            os.utime(_entry_path(endpoint))
        except OSError:
            pass
        return cached["body"]
    try:
        parsed = json.loads(body)
    except ValueError:
        raise ValueError(f"gh api GET {target} returned invalid JSON attempt={attempt} elapsed={elapsed:.2f}s") from None
    etag = headers.get("etag")
    STATS["200"] += 1
    if etag:
        _store(endpoint, etag, parsed)
    return parsed
