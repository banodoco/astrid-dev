#!/usr/bin/env python3
"""Label new and edited issues; post, edit, close and remove nothing.

Trusted code from main. The issue's title and body are data: the type label comes from the
title's first word, and each real plan or gap ID under "### About", or on a line that starts
"**About:**", becomes a label. An ID is
real when main (the checkout this runs from) has its plan folder or gap file: no API call.
"""
from __future__ import annotations
import argparse
import json
import os
import re
import sys
from dataclasses import replace
from pathlib import Path

from otto.ids import identity_from_path, LocatedError

import contribution_api as api
from workspace import ROOT, WorkspaceSettings, get_workspace

# Trusted checkout declaration, resolved once by workspace through Otto.
TYPES = tuple(get_workspace().config.issue_types)
TYPE_TITLE = re.compile(r"^\s*(?:(" + "|".join(map(re.escape, TYPES)) + r")\s*:|\[(bug)\])", re.I)
# The section ends at the next heading, a line that is only "---" (the footer a session's
# GitHub access appends), or the end of the body.
ABOUT = re.compile(r"^###[ \t]+About[ \t]*\n(.*?)(?=^#{1,6}[ \t]|^---[ \t]*$|\Z)", re.I | re.M | re.S)
BOLD_ABOUT = re.compile(r"^\*\*About:\*\*[ \t]*(.*)$", re.I | re.M)  # the rest of that line, before any footer
MAX_ABOUT_LABELS = 5


def type_label(title: str) -> str | None:
    match = TYPE_TITLE.match(title.strip())
    return (match.group(1) or match.group(2)).lower() if match else None


def _known_ids(settings: WorkspaceSettings, root: Path, kind: str) -> set[str]:
    """Resolve actual record locations, not paths interpolated from issue text."""
    # Dev's adapter obtains these identities from the pack folder / gap stem.
    # Ask Otto to interpret those components using the same declared policies.
    if kind == "project":
        source = "parent"
        paths = (root / settings.relative_path("projects")).glob("*/plan.md")
    else:
        source = "stem"
        paths = (root / settings.relative_path("gaps")).glob("*.md")
    policy = replace(settings.ids[kind], source=source)
    ids = set()
    for path in paths:
        if not path.is_file():
            continue
        try:
            ident = identity_from_path(kind, policy, path.relative_to(root).as_posix())
        except LocatedError:
            continue
        # The existing Dev gap adapter and About lookup require a named
        # XX-NNN gap document, not a bare XX-NNN.md (Otto's preset permits both).
        if kind == "gap" and policy.policy == "XX-NNN" and path.stem == ident:
            continue
        ids.add(ident)
    return ids


def about_labels(body: str, root: Path = ROOT) -> list[str]:
    labels = []
    text = body.replace("\r\n", "\n")
    sections = ABOUT.findall(text) + BOLD_ABOUT.findall(re.split(r"^---[ \t]*$", text, maxsplit=1, flags=re.M)[0])
    if not sections:
        return labels
    # The executing trusted checkout owns the declaration. A partial source
    # tree supplied by the caller need not contain its own otto.toml.
    settings = get_workspace()
    known = {"plan": _known_ids(settings, root, "project"),
             "gap": _known_ids(settings, root, "gap")}
    # Known identities have already passed Otto's isolated path/ID checks.
    # Match escaped complete IDs, never embed their declaration expressions.
    def alternatives(ids):
        return "|".join(re.escape(ident) for ident in sorted(ids, key=lambda x: (-len(x), x))) or r"(?!)"

    plan_id = re.compile(r"\bPlan\s+(" + alternatives(known["plan"]) + r")\b", re.I | re.A)
    gap_id = re.compile(r"\b(" + alternatives(known["gap"]) + r")\b", re.A)
    for section in sections:
        found = [("plan", m[1]) for m in plan_id.finditer(section)]
        found += [("gap", m[1]) for m in gap_id.finditer(section)]
        for kind, ident in found:
            if ident in known[kind] and f"{kind}:{ident}" not in labels:
                labels.append(f"{kind}:{ident}")
    return labels


def skipped(issue: dict) -> bool:
    return bool(issue.get("pull_request")) or (issue.get("user") or {}).get("type") == "Bot"


def label_event(event: dict, repo: str, root: Path = ROOT) -> str:
    stub = event.get("issue") or {}
    number = stub.get("number")
    if not isinstance(number, int):
        raise ValueError("no issue number")
    issue = {} if skipped(stub) else api.request("GET", f"/repos/{repo}/issues/{number}")
    if skipped(stub) or skipped(issue):
        return "Ignored: a pull request or a bot's issue"
    have = {label.get("name") for label in issue.get("labels", [])}
    room = MAX_ABOUT_LABELS - sum(1 for name in have if name.startswith(("plan:", "gap:")))
    kind = type_label(issue.get("title") or "")
    about = [name for name in about_labels(issue.get("body") or "", root) if name not in have]
    new = ([kind] if kind and kind not in have else []) + about[:max(room, 0)]
    for name in new:
        api.ensure_label(repo, name, "ededed" if ":" in name else "c5def5",
                         f"About {name.replace(':', ' ')}" if ":" in name else f"Issue type: {name}")
    if new:
        api.request("POST", f"/repos/{repo}/issues/{number}/labels", {"labels": new})
    return f"Issue #{number}: added {', '.join(new) or 'no labels'}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", required=True, type=Path)
    args = parser.parse_args()
    try:
        event = json.loads(args.event.read_text(encoding="utf-8"))
        repo = os.environ["GITHUB_REPOSITORY"]
        if (event.get("repository") or {}).get("full_name") != repo:
            raise ValueError("event repository does not match trusted workflow")
        print(label_event(event, repo))
    except (ValueError, OSError, KeyError) as exc:
        print(f"Issue intake failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
