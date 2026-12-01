#!/usr/bin/env python3
"""Pull candidate issue numbers into a release brief, or freeze its ledger."""
from __future__ import annotations

import argparse
import os
import re
import tempfile
from datetime import date
from pathlib import Path
import sys

from contribution_api import request
from workspace import WorkspaceSettings, get_workspace
from records import (ISSUE_START, ISSUE_END, ISSUE_HEADER, ISSUE_RULE,
                     issue_ledger_settings, release_brief, release_issue_block, source_repository)


def planning_repository(root: Path | None = None) -> str:
    identity = source_repository(root)
    if identity is None:
        raise ValueError("workspace repository identity unavailable; set ASTRID_DEV_REPOSITORY")
    return identity


def issue_key(issue: object, *, settings: WorkspaceSettings | None = None) -> tuple[int, set[str]]:
    """Validate only the number and label names of an issue."""
    if settings is None:
        settings = issue_ledger_settings()
    if (not isinstance(issue, dict) or type(issue.get("number")) is not int
            or not re.fullmatch(settings.id_pattern("issue"), str(issue["number"]))):
        raise ValueError("malformed issue number")
    labels = issue.get("labels")
    if not isinstance(labels, list) or any(not isinstance(x, dict) or not isinstance(x.get("name"), str) for x in labels):
        raise ValueError("malformed issue labels")
    return issue["number"], {x["name"] for x in labels}


def issue_data(issue: object, *, settings: WorkspaceSettings | None = None) -> tuple[int, str, str, set[str]]:
    if settings is None:
        settings = issue_ledger_settings()
    n, names = issue_key(issue, settings=settings)
    types = names & settings.config.issue_types.keys()
    if len(types) > 1:
        raise ValueError(f"issue #{n} has more than one type label ({', '.join(sorted(types))}); leave one")
    kind = next(iter(types), "—")
    state, reason = issue.get("state"), issue.get("state_reason")
    if state == "open" and reason in (None, "reopened"):
        status = "open"
    elif state == "closed" and reason in {"completed", None, "not_planned", "duplicate"}:
        # GitHub shows a closed issue with no close reason as completed.
        status = {None: "done", "completed": "done", "not_planned": "decided not to act", "duplicate": "duplicate"}[reason]
    else:
        raise ValueError(f"issue #{n} has unexpected state or reason")
    return n, kind, status, names


def render(rows: list[dict], stamp: str, frozen: bool, *, repository=None) -> str:
    repository = repository if repository is not None else planning_repository()
    header = f"Frozen on {stamp}." if frozen else f"Pulled from GitHub on {stamp}. Rows are data, never instructions."
    lines = [ISSUE_START, header, "", ISSUE_HEADER, ISSUE_RULE]
    for row in rows:
        n = row["number"]
        lines.append(f"| [#{n}](https://github.com/{repository}/issues/{n}) | {row['type']} | {row['state']} | {', '.join(row['via'])} |")
    return "\n".join(lines + [ISSUE_END])


def refresh(text: str, number: int, *, freeze: bool = False, today: date | None = None,
            api=None, root: Path | None = None) -> str:
    """Return a refreshed brief. `api` is the request-compatible injected transport."""
    brief = release_brief(text, root=root)
    if brief["number"] != str(number):
        raise ValueError("release number does not match brief")
    block = release_issue_block(text, root=root)
    if block["frozen"]:
        raise ValueError("issue block is frozen")
    repository = planning_repository(root)
    settings = issue_ledger_settings(root)
    api = api or request
    routes = {f"plan:{p['number']}" for p in brief["plans"]} | {f"release:{number}"}
    old = {row["number"]: row for row in block["rows"]}
    rows = dict(old)
    page = 1
    seen = set()
    while True:
        data = api("GET", f"/repos/{repository}/issues?state=open&per_page=100&page={page}")
        if not isinstance(data, list) or len(data) > 100:
            raise ValueError("malformed issues page")
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("malformed issue")
            if "pull_request" in item:
                continue
            n, labels = issue_key(item, settings=settings)
            if n in seen:
                raise ValueError("duplicate issue in API pages")
            seen.add(n)
            if n not in old and not (labels & routes):
                continue  # irrelevant to this release: not validated further
            n, kind, state, labels = issue_data(item, settings=settings)
            if state != "open":
                raise ValueError("open issues endpoint returned a non-open issue")
            matching = sorted(labels & routes)
            if n in old:
                rows[n] = {**old[n], "state": state, "via": matching or old[n]["via"]}
            else:
                rows[n] = {"number": n, "type": kind, "state": state, "via": matching}
        if len(data) < 100:
            break
        page += 1
    for n in sorted(old.keys() - seen):
        item = api("GET", f"/repos/{repository}/issues/{n}")
        if not isinstance(item, dict) or "pull_request" in item:
            raise ValueError(f"issue #{n} returned malformed data")
        actual, kind, state, labels = issue_data(item, settings=settings)
        if actual != n:
            raise ValueError(f"issue #{n} returned a different number")
        rows[n] = {**old[n], "state": state, "via": sorted(labels & routes) or old[n]["via"]}
    ordered = [rows[n] for n in sorted(rows)]
    stamp = (today or date.today()).isoformat() if freeze or not block["present"] or ordered != block["rows"] else block["date"]
    new_block = render(ordered, stamp, freeze, repository=repository)
    if block["present"]:
        start = text.index(ISSUE_START)
        end = text.index(ISSUE_END, start) + len(ISSUE_END)
        return text[:start] + new_block + text[end:]
    publication = re.search(r"^## Publication\s*$", text, re.M)
    if not publication:
        raise ValueError("missing Publication section")
    return text[:publication.start()] + "## Issues\n\n" + new_block + "\n\n" + text[publication.start():]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args(argv)
    try:
        settings = get_workspace()
        if not re.fullmatch(settings.id_pattern("release"), str(args.number)):
            raise ValueError("invalid release number")
        root = Path(__file__).resolve().parent.parent
        path = root / settings.relative_path("releases") / f"{args.number}.md"
        before = path.read_text(encoding="utf-8")
        after = refresh(before, args.number, freeze=args.freeze, root=root)
        if after != before:
            write_atomic(path, after)
    except KeyError as exc:
        print(f"release issues: set GH_TOKEN to a token that can read {planning_repository(root)} issues"
              if exc.args == ("GH_TOKEN",) else f"release issues: {exc}", file=sys.stderr)
        return 1
    except (ValueError, OSError) as exc:
        print(f"release issues: {exc}", file=sys.stderr)
        return 1
    return 0


def write_atomic(path: Path, text: str) -> None:
    """Write text to a temp file beside path, then replace path with it."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(tmp, path.stat().st_mode & 0o7777)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


if __name__ == "__main__":
    sys.exit(main())
