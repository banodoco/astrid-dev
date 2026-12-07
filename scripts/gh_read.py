#!/usr/bin/env python3
"""Print a GitHub REST read as JSON; an unchanged read costs no rate limit.

Use it instead of `gh api` for reads, e.g.
  python3 scripts/gh_read.py '/repos/banodoco/astrid-dev/issues/2696/comments?since=2026-12-05T21:00:00Z&per_page=100'
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gh_cache  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in {"-h", "--help"}:
        print("usage: python3 scripts/gh_read.py <endpoint>", file=sys.stderr)
        return 2
    try:
        result = gh_cache.get(argv[0])
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    try:
        sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    except BrokenPipeError:  # e.g. piped into `head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
