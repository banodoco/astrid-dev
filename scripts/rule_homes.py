"""Shared rules have one home: templates link it instead of leaving a blank for each author to restate.

A rule left blank in a template gets rewritten by every author who fills it in, and the copies drift
(the review protocol did, 29 November 2026). This check pins the lane brief template's protocol
sections to links, and the agent README's index of rule homes to its table.
"""
from __future__ import annotations

import re
from pathlib import Path

LANE_TEMPLATE = Path("templates/release/lane.md")
README = Path("agent/README.md")
# Each of these lane-brief bullets states a shared rule; the template must link its home.
LANE_SECTIONS = ("Start.", "Dispatch.", "Proof.", "Reviews.", "Merges.", "Check-ins.",
                 "Orchestrator:", "Manager or packet sessions:", "Reviewer:", "Advisor:")
LINK = re.compile(r"\]\([^)]+\)")


# The agent tree holds roles and workstreams (owner, 29 November 2026); the few shared references below
# are linked from everywhere. Any other file must sit in a folder named after a sibling document.
REFERENCES = {"README.md", "start.md", "shared/run-contract.md", "shared/glossary.md",
              "shared/domains.md", "shared/pipeline.md"}


def layout_errors(root: Path) -> list[str]:
    agent = root / "agent"
    if not agent.is_dir():
        return []
    found = []
    for path in sorted(p for p in agent.rglob("*") if p.is_file()):
        rel = path.relative_to(agent).as_posix()
        parts = rel.split("/")
        if rel in REFERENCES:
            continue
        if parts[0] == "roles" and len(parts) in (2, 3) and rel.endswith(".md"):
            if len(parts) == 2 or (agent / "roles" / f"{parts[1]}.md").exists():
                continue
        if parts[:2] == ["shared", "workstreams"] and len(parts) == 3 and rel.endswith(".md"):
            continue
        # A supporting file: its folder must be named after a sibling .md document.
        folder = path.parent
        if folder != agent and (folder.parent / f"{folder.name}.md").exists():
            continue
        found.append(f"agent/{rel}: the agent tree holds roles and workstreams only; put this file in a folder named "
                     f"after the document it belongs to (agent/README.md, 'Link, don't restate')")
    return found


def errors(root: Path) -> list[str]:
    found: list[str] = layout_errors(root)
    lane = root / LANE_TEMPLATE
    if lane.exists():
        lines = lane.read_text(encoding="utf-8").splitlines()
        for name in LANE_SECTIONS:
            bullet = next((line for line in lines if line.startswith(f"- **{name}**")), None)
            if bullet is None:
                found.append(f"{LANE_TEMPLATE}: missing the '- **{name}**' bullet")
            elif not LINK.search(bullet):
                found.append(f"{LANE_TEMPLATE}: '{name}' states a shared rule; link its home "
                             f"(see the rule-homes table in {README}) and ask only for this lane's choices")
    readme = root / README
    if readme.exists() and "| Rule | Home |" not in readme.read_text(encoding="utf-8"):
        found.append(f"{README}: the rule-homes table ('| Rule | Home |') is missing from 'Link, don't restate'")
    return found
