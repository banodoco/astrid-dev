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


def errors(root: Path) -> list[str]:
    found: list[str] = []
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
