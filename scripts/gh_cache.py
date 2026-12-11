"""Conditional GitHub REST reads: an unchanged read costs no rate limit.

`get(endpoint)` sends `If-None-Match` with the ETag of the last response it
saw for that endpoint. GitHub answers 304 Not Modified, which does not count
against the rate limit, and the cached body is returned. Entries live under
`${XDG_CACHE_HOME:-~/.cache}/astrid-dev/gh-etag/`, one file per endpoint,
written atomically so concurrent processes on one machine share them safely.

`ASTRID_GH_CACHE=0` turns the cache off; `ASTRID_GH_CACHE_STATS=1` prints a
one-line count of 304 and 200 responses to stderr when the process exits.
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
from pathlib import Path

_STATUS = re.compile(r"HTTP/\S+\s+(\d{3})")
_PRUNE_DAYS = 7
STATS = {"304": 0, "200": 0}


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
    """(status, etag, body text) from `gh api -i` output."""
    parts = re.split(r"\r?\n\r?\n", stdout, maxsplit=1)
    head, body = parts[0], parts[1] if len(parts) > 1 else ""
    lines = head.splitlines()
    match = _STATUS.match(lines[0]) if lines else None
    status = int(match[1]) if match else None
    etag = None
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if sep and name.strip().lower() == "etag":
            etag = value.strip()
    return status, etag, body


def _rate_limit_delay(stdout: str) -> int | None:
    """Seconds to wait before one retry of a rate-limited response, if GitHub supplied them."""
    head = re.split(r"\r?\n\r?\n", stdout, maxsplit=1)[0]
    lines = head.splitlines()
    match = _STATUS.match(lines[0]) if lines else None
    if not match or int(match[1]) not in (403, 429):
        return None
    headers = {}
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if sep:
            headers[name.strip().lower()] = value.strip()
    retry_after = headers.get("retry-after", "")
    if retry_after.isdigit():
        return min(int(retry_after), 900)
    reset = headers.get("x-ratelimit-reset", "")
    if headers.get("x-ratelimit-remaining") == "0" and reset.isdigit():
        return min(max(int(reset) - int(time.time()) + 1, 1), 900)
    return None


def _report() -> None:
    print(f"gh_cache: 304={STATS['304']} 200={STATS['200']}", file=sys.stderr)


if os.environ.get("ASTRID_GH_CACHE_STATS") == "1":
    atexit.register(_report)


_RATE_LIMIT_MAX_WAIT = 10


def get(endpoint: str):
    """GET a GitHub REST endpoint as parsed JSON, free when it has not changed."""
    cached = _load(endpoint)
    command = ["gh", "api", "--hostname", "github.com", "--include"]
    if cached is not None:
        command += ["-H", f"If-None-Match: {cached['etag']}"]
    command.append(endpoint)
    for attempt in range(2):
        try:
            result = subprocess.run(command, capture_output=True, encoding="utf-8", timeout=60, check=False)
        except (OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
            raise ValueError(f"gh api GET {endpoint} could not complete") from exc
        status, etag, body = _parse(result.stdout or "")
        delay = _rate_limit_delay(result.stdout or "") if attempt == 0 and result.returncode else None
        if delay is None or delay > _RATE_LIMIT_MAX_WAIT:
            break
        time.sleep(delay)
    if status == 304 and cached is not None:
        # gh exits 1 on a 304; the status line, not the exit code, says what happened.
        STATS["304"] += 1
        try:
            os.utime(_entry_path(endpoint))
        except OSError:
            pass
        return cached["body"]
    if status != 200 or result.returncode:
        detail = ""
        if delay is not None and delay > _RATE_LIMIT_MAX_WAIT:
            reset = re.search(r"(?im)^x-ratelimit-reset:\s*(\d+)", result.stdout or "")
            timing = f"reset {reset[1]}" if reset else f"retry in {delay} seconds"
            detail = f"; rate limited, {timing}"
        raise ValueError(f"gh api GET {endpoint} failed (exit {result.returncode or 1}{detail})")
    try:
        parsed = json.loads(body)
    except ValueError as exc:
        raise ValueError(f"gh api GET {endpoint} returned invalid JSON") from exc
    STATS["200"] += 1
    if etag:
        _store(endpoint, etag, parsed)
    return parsed
