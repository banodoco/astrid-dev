#!/usr/bin/env python3
"""Read-only view of who is where on a release's coordination boards."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

import gh_cache
from contribution_api import request
from records import is_lane_brief, lane_brief, source_repository
from workspace import ROOT, get_workspace

QUIET_HOURS, STALE_HOURS = 2, 24
ROW = re.compile(r"^\|[^|]*\|\s*`([^`<>]+)`\s*\|(.*)\|\s*$")
SESSION = re.compile(r"session_[A-Za-z0-9]+")
FROM = re.compile(r"^from_session:\s*(\S+)", re.M)
ANNOUNCE = re.compile(r"^session:\s*(session_[A-Za-z0-9]+)", re.M)


def planning_repository(root: Path | None = None) -> str:
    identity = source_repository(root)
    if identity is None:
        raise ValueError("workspace repository identity unavailable; set ASTRID_DEV_REPOSITORY")
    return identity


def api(path: str):
    """GET a REST path, with GH_TOKEN if set, else the gh CLI."""
    if os.environ.get("GH_TOKEN") or not shutil.which("gh"):
        return request("GET", path)
    if gh_cache.enabled():
        return gh_cache.get(path)
    return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)


def lane_names(release: str, root: Path = ROOT) -> list[str]:
    """Lanes whose lane brief lists `release` in its Releases header (contract §1, §3)."""
    settings = get_workspace()
    if not re.fullmatch(settings.id_pattern("release"), release):
        return []
    try:
        number = int(release)
    except ValueError:
        return []
    names = []
    for path in sorted((root / settings.relative_path("releases")).glob("*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        if is_lane_brief(text):
            brief = lane_brief(text, path.relative_to(root).as_posix())
            if brief["lane"] and number in brief["releases"]:
                names.append(brief["lane"])
    return sorted(set(names))


def search_boards(title: str, pattern: re.Pattern, *, root: Path = ROOT) -> list[dict]:
    q = urllib.parse.quote(f'repo:{planning_repository(root)} is:issue is:open in:title "{title}"', safe=":")
    found = api(f"/search/issues?q={q}&per_page=100")["items"]
    return [i for i in found if pattern.match(i["title"])]


def find_boards(release: str, root: Path = ROOT) -> list[dict]:
    """Open release boards (`board: release <N> ...`) and, for each lane brief listing <N>, its `board: lane <lane>` and its managers' `board: lane <lane> plan <P>`."""
    found = search_boards(f"board: release {release}", re.compile(rf"^board: release {re.escape(release)}( .+)?$"), root=root)
    for lane in lane_names(release, root):
        found += search_boards(f"board: lane {lane}", re.compile(rf"^board: lane {re.escape(lane)}( plan \S+)?$"), root=root)
    unique = {i["number"]: i for i in found}
    return sorted(unique.values(), key=lambda i: i["number"])


def comments(number: int, *, root: Path = ROOT) -> list[dict]:
    repository = planning_repository(root)
    out, page = [], 1
    while True:
        chunk = api(f"/repos/{repository}/issues/{number}/comments?per_page=100&page={page}")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def parse_table(body: str) -> dict[str, str | None]:
    """Mailbox name -> session id (or None) from the first post's role table."""
    names = {}
    for line in (body or "").splitlines():
        m = ROW.match(line)
        if m and m[1] != "Mailbox name":
            s = SESSION.search(m[2])
            names[m[1]] = s[0] if s else None
    return names


def parse_posts(items: list[dict]) -> dict[str, dict]:
    """from_session name -> {last: ISO time, session: newest self-announced id}."""
    seen: dict[str, dict] = {}
    for c in sorted(items, key=lambda c: c["created_at"]):
        body = c.get("body") or ""
        for name in FROM.findall(body):
            rec = seen.setdefault(name, {"last": None, "session": None})
            rec["last"] = c["created_at"]
            ann = ANNOUNCE.findall(body)
            if ann:
                rec["session"] = ann[-1]
            elif name.startswith("session_"):
                rec["session"] = name
    return seen


def rows_for(board: dict, items: list[dict], now: datetime) -> list[dict]:
    table = parse_table(board.get("body") or "")
    posts = parse_posts(items)
    out = []
    for name in list(table) + [n for n in posts if n not in table]:
        post = posts.get(name, {})
        last = post.get("last")
        age = (now - datetime.fromisoformat(last.replace("Z", "+00:00"))).total_seconds() / 3600 if last else None
        flags = []
        if age is not None and age > QUIET_HOURS:
            flags.append("QUIET")
        if name in table and (age is None or age > STALE_HOURS):
            flags.append("STALE-ROSTER")
        out.append({"board": board["title"], "issue": board["number"], "name": name,
                    "session": post.get("session") or table.get(name), "last_post": last,
                    "age_hours": None if age is None else round(age, 1), "flags": flags})
    return out


def roster(release: str, now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    return [r for b in find_boards(release) for r in rows_for(b, comments(b["number"]), now)]


def render(rows: list[dict]) -> str:
    head = ("BOARD", "#", "NAME", "SESSION", "LAST POST (UTC)", "AGE_H", "FLAGS")
    body = [(r["board"], str(r["issue"]), r["name"], r["session"] or "-",
             (r["last_post"] or "never").replace("T", " ").rstrip("Z"),
             "-" if r["age_hours"] is None else f"{r['age_hours']:.1f}", " ".join(r["flags"])) for r in rows]
    w = [max(len(x[i]) for x in [head] + body) for i in range(len(head))]
    return "\n".join("  ".join(c.ljust(w[i]) for i, c in enumerate(x)).rstrip() for x in [head] + body)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("roster", help="Who is where on a release's boards")
    r.add_argument("release")
    r.add_argument("--json", action="store_true")
    h = sub.add_parser("health", help="Health signals for a release: quiet sessions, unanswered asks, load, flags lines, merges without ACCEPT, rows depending on moved rows")
    h.add_argument("release")
    h.add_argument("--hours", type=float, default=2.0, help="window for load, flags-line and merged-without-accept (default 2)")
    h.add_argument("--only", help="comma-separated signal names")
    h.add_argument("--flags-since", help="ISO time the flags: line rule began (flags-line is skipped without it)")
    h.add_argument("--closed-since", help="ISO time the closed: line rule began (closed-line is skipped without it)")
    h.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    if args.command == "health":
        import board_health
        return board_health.main(args)
    rows = roster(args.release)
    print(json.dumps(rows, indent=2) if args.json else render(rows) if rows else f"no open boards for release {args.release}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
