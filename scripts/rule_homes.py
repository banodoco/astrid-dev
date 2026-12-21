"""Shared rules have one home: templates link it instead of leaving a blank for each author to restate.

A rule left blank in a template gets rewritten by every author who fills it in, and the copies drift
(the review protocol did, 29 November 2026). This check pins the lane brief template's protocol
sections to links, and the agent README's index of rule homes to its table.
"""
from __future__ import annotations

import re
from pathlib import Path

from records import RELEASES, TEMPLATE_LIBRARY, TEMPLATE_ROOTS
from workspace import get_workspace

_AGENT = get_workspace().relative_path("agent")
LANE_TEMPLATE = Path(TEMPLATE_LIBRARY) / "release/lane.md"
README = _AGENT / "README.md"
# Each of these lane-brief bullets states a shared rule; the template must link its home.
LANE_SECTIONS = ("Start.", "Dispatch.", "Proof.", "Reviews.", "Merges.", "Check-ins.",
                 "Orchestrator:", "Manager or chat sessions:", "Reviewer:", "Advisor:")
LINK = re.compile(r"\]\([^)]+\)")


# The agent tree holds roles and workstreams (owner, 29 November 2026); the few shared references below
# are linked from everywhere. Any other file must sit in a folder named after a sibling document.
# Otto's built-in agent index also reads the flat layout, `<source_root>/workstreams/*.md`, and reads a
# document there with no procedure structure as a supporting note rather than a workstream. Keep one
# such note so that declared source stays verifiable and the PR checks keep narrowing to affected work.
REFERENCES = {"README.md", "start.md", "shared/run-contract.md", "shared/glossary.md",
              "shared/domains.md", "shared/pipeline.md", "workstreams/README.md"}


def layout_errors(root: Path) -> list[str]:
    agent = root / _AGENT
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
        found.append(f"{_AGENT.as_posix()}/{rel}: the agent tree holds roles and workstreams only; put this file in a folder named "
                     f"after the document it belongs to ({README.as_posix()}, 'Link, don't restate')")
    return found


# A route label (N, X, S) chooses model and effort only; reviews follow the plan's load-bearing parts
# (owner, 30 November 2026). These phrases tie a review to a unit's route, which is how the rule drifted.
ROUTE_REVIEW_PHRASES = ("an `S` card's own review", "every S-route unit", "S-route unit or review stop",
                        "the card's route needs a review", "S-route merges")
ROUTE_REVIEW_PATHS = (_AGENT.as_posix(), *TEMPLATE_ROOTS, f"{RELEASES}/*/briefs")


def route_review_errors(root: Path) -> list[str]:
    found = []
    for pattern in ROUTE_REVIEW_PATHS:
        for base in sorted(root.glob(pattern)):
            for path in sorted(p for p in base.rglob("*.md") if p.is_file()):
                for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    for phrase in ROUTE_REVIEW_PHRASES:
                        if phrase.lower() in line.lower():
                            found.append(f"{path.relative_to(root)}:{number}: ties a review to a route ('{phrase}'); "
                                         f"reviews follow the plan's review stops, not a card's route "
                                         f"({_AGENT.as_posix()}/shared/run-contract.md#review-and-promotion-boundaries)")
    return found


def errors(root: Path) -> list[str]:
    found: list[str] = layout_errors(root) + route_review_errors(root)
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
