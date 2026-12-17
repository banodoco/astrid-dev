"""Read-only delivery composition of existing Astrid Dev Markdown contracts.

All interpretation comes from the established domain readers. No persistent
graph, new authoring format, live GitHub calls or workflow execution.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from otto.pipelines import traverse
from otto.relationships import (
    RecordRef as _RecordRef, RelationshipIndex as _RelationshipIndex,
)
from otto_dev import GAP_FILE, _collect_delivery, load_dev_pipeline
from relationships import RecordRef, RelationshipError, RelationshipIndex


from workspace import ROOT


@dataclass(frozen=True)
class DeliveryPath:
    goal: _RecordRef
    gap: _RecordRef
    project: _RecordRef
    release: _RecordRef
    gap_role: str
    project_role: str


def load_delivery(root: Path = ROOT) -> _RelationshipIndex:
    """Collect canonical Dev records, then build Otto's configured graph."""
    records, links, enablers = _collect_delivery(root)
    return RelationshipIndex(records, links, enablers=enablers)


def deliveries_for_goal(
    graph: _RelationshipIndex, goal: _RecordRef
) -> tuple[DeliveryPath, ...]:
    """Prove authored goal → gap → project → release links, not gap closure.

    DT-7 migration: the vision segment walks the retained measures and
    addresses relations; the release segment walks the package's canonical
    path (includes-project lane ← has-lane release), with the direct
    authored includes edge still accepted where a project has no lane.
    """
    if goal.kind != "goal":
        raise RelationshipError(f"expected goal, got {goal}")
    found: dict[tuple[str, str, str, str, str], DeliveryPath] = {}
    for measures in graph.incoming(goal, "measures"):
        gap = measures.source
        for addresses in graph.incoming(gap, "addresses"):
            project = addresses.source
            releases = set()
            for included in graph.incoming(project, "includes-project"):
                for has_lane in graph.incoming(included.source, "has-lane"):
                    releases.add(has_lane.source)
            for included in graph.incoming(project, "includes"):
                releases.add(included.source)
            for release in releases:
                key = (gap.id, project.id, release.id, measures.role, addresses.role)
                found[key] = DeliveryPath(goal, gap, project, release,
                                          measures.role, addresses.role)
    return tuple(found[key] for key in sorted(found))


def frozen_releases_for_issue(
    graph: _RelationshipIndex, issue_number: str | int
) -> tuple[_RecordRef, ...]:
    """Return only release membership proved by its *frozen* issue ledger."""
    issue = RecordRef("issue", str(issue_number))
    return tuple(path.refs[1]
                 for path in traverse(load_dev_pipeline("issue"), graph, issue))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", choices=("check", "goal", "issue"))
    parser.add_argument("id", nargs="?")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    if args.query != "check" and not args.id:
        parser.error("goal and issue queries require an ID")
    try:
        graph = load_delivery(args.root)
        if args.query == "check":
            print(f"Validated {len(graph.records)} records and "
                  f"{len(graph.relationships)} typed relationships")
        elif args.query == "goal":
            for path in deliveries_for_goal(graph, RecordRef("goal", args.id)):
                print(f"{path.goal} -> {path.gap} ({path.gap_role}) -> "
                      f"{path.project} ({path.project_role}) -> {path.release}")
        else:
            for release in frozen_releases_for_issue(graph, args.id):
                print(f"issue:{args.id} -> {release}")
    except (ValueError, OSError) as exc:
        print(f"ERROR project delivery: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
