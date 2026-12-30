#!/usr/bin/env python3
"""Report where the plans of one lane write the same ground, from their real deltas.

Each plan's delta is `git diff --name-status -M <release-head>...<plan-head>` in one repository, which
lists every added, modified, deleted and renamed path (both sides of a rename). `git merge-tree` is NOT
a delta: it names only conflicted files. The merge simulation is a separate, optional step
(`merge_conflicts`) that decides whether a shared edit is an unresolved incompatible write.

Findings (report only; nothing here serialises plans or counts commits):

- delete-vs-edit: one plan deletes (or renames away) a file another plan edits.
- removed-package-descendant: one plan removes a whole directory (every file under it) and another
  edits or adds a file inside it, the shape of deleting `astrid/packs/h3_av/` while a sibling edits
  `astrid/packs/h3_av/pass.py`.
- rename-vs-edit: one plan renames a file another edits at its old path.
- shared-edit: both plans write the same path; a hold only when the merge simulation conflicts.
- forecast-overlap: a plan's forecast scope (`tasks.md` Scope paths) meets a sibling's actual delta.

A finding holds only when it is an unresolved incompatible write or names a removal with no successor
owner (`--successor PREFIX=PLAN`). Everything else is reported for the Lead and plan managers to read.
"""
from __future__ import annotations

import fnmatch
import subprocess
from dataclasses import dataclass, field
from pathlib import PurePosixPath


class NotVerified(Exception):
    """A git question this run cannot answer: a commit missing from the clone, or git too old."""


@dataclass(frozen=True)
class Change:
    status: str            # A, M, D, R, C or T
    path: str              # the path after the change (the new path of a rename)
    old: str | None = None  # a rename or copy's source
    score: int = 100       # similarity of a rename or copy


@dataclass
class Delta:
    plan: str
    changes: list[Change] = field(default_factory=list)
    removed_dirs: list[str] = field(default_factory=list)

    @property
    def written(self) -> set[str]:
        """Paths this plan leaves with new content: added, modified, type-changed, renamed or copied to."""
        return {c.path for c in self.changes if c.status != "D"}

    @property
    def removed(self) -> set[str]:
        """Paths this plan takes away: deleted, or the source of a rename."""
        return {c.path for c in self.changes if c.status == "D"} | {
            c.old for c in self.changes if c.status == "R" and c.old}

    @property
    def edited(self) -> set[str]:
        """Existing files this plan changes in place (rename sources count as moved, not edited)."""
        return {c.path for c in self.changes if c.status in ("M", "T")}


@dataclass
class Finding:
    kind: str
    a: str
    b: str
    paths: list[str]
    hold: bool
    note: str = ""

    def line(self) -> str:
        shown = ", ".join(self.paths[:6]) + (f" (+{len(self.paths) - 6} more)" if len(self.paths) > 6 else "")
        tail = f" [{self.note}]" if self.note else ""
        return f"{'HOLD' if self.hold else 'note'} {self.kind}: plan {self.a} vs plan {self.b}: {shown}{tail}"


def git(clone, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(clone), *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise NotVerified(f"git {' '.join(args[:2])} failed in {clone}: {result.stderr.strip() or result.returncode}")
    return result.stdout


def parse_name_status(output: str) -> list[Change]:
    """Parse `git diff --name-status -M -z`: status, then one path (two for R and C), NUL separated."""
    fields = output.split("\0")
    if fields and fields[-1] == "":
        fields.pop()
    changes, i = [], 0
    while i < len(fields):
        code = fields[i]
        letter, digits = code[0], code[1:]
        if letter in "RC":
            changes.append(Change(letter, fields[i + 2], fields[i + 1], int(digits or 100)))
            i += 3
        else:
            changes.append(Change(letter, fields[i + 1]))
            i += 2
    return changes


def ancestors(path: str) -> list[str]:
    parts = PurePosixPath(path).parts[:-1]
    return ["/".join(parts[:n]) for n in range(1, len(parts) + 1)]


def removed_directories(clone, plan_head: str, removed: set[str]) -> list[str]:
    """The topmost directories the plan removes entirely: they held a removed file and hold no file at its head."""
    candidates = {d for path in removed for d in ancestors(path)}
    if not candidates:
        return []
    kept = set()
    for line in git(clone, "ls-tree", "-r", "--name-only", "-z", plan_head).split("\0"):
        if line:
            kept.update(ancestors(line))
    gone = sorted(d for d in candidates if d not in kept)
    return [d for d in gone if not any(d.startswith(other + "/") for other in gone)]


def plan_delta(clone, plan: str, release_head: str, plan_head: str) -> Delta:
    """What plan `plan` changes against the release head, without the release's own newer commits."""
    for sha in (release_head, plan_head):
        if subprocess.run(["git", "-C", str(clone), "cat-file", "-e", sha + "^{commit}"],
                          capture_output=True).returncode != 0:
            raise NotVerified(f"{sha[:8]} is not in the clone at {clone}; fetch it first")
    changes = parse_name_status(git(clone, "diff", "--name-status", "-M", "-z", f"{release_head}...{plan_head}"))
    delta = Delta(plan, changes)
    delta.removed_dirs = removed_directories(clone, plan_head, delta.removed)
    return delta


def merge_conflicts(clone, head_a: str, head_b: str) -> list[str]:
    """Paths that conflict when two plan heads merge, from a disposable `git merge-tree`. Empty when clean."""
    result = subprocess.run(["git", "-C", str(clone), "merge-tree", "--write-tree", "--name-only", "--no-messages",
                             head_a, head_b], capture_output=True, text=True)
    if result.returncode == 0:
        return []
    if result.returncode != 1:
        raise NotVerified(f"git merge-tree failed in {clone}: {result.stderr.strip() or result.returncode}")
    lines = result.stdout.splitlines()
    return sorted(set(lines[1:]))  # first line is the tree id; then the conflicted paths


def under(path: str, prefix: str) -> bool:
    return path == prefix or path.startswith(prefix.rstrip("/") + "/")


def matches(path: str, scope: str) -> bool:
    """A forecast scope is a path, a directory prefix or a glob."""
    return fnmatch.fnmatchcase(path, scope) if any(ch in scope for ch in "*?[") else under(path, scope)


def successor_of(paths, successors: dict[str, str]) -> str | None:
    """The one owner named for every path, or None when any path has no successor."""
    owners = set()
    for path in paths:
        owner = next((plan for prefix, plan in successors.items() if under(path, prefix)), None)
        if owner is None:
            return None
        owners.add(owner)
    return ", ".join(sorted(owners)) if owners else None


def intersections(deltas: list[Delta], forecasts: dict[str, list[str]] | None = None,
                  successors: dict[str, str] | None = None,
                  conflicts: dict[tuple[str, str], list[str]] | None = None) -> list[Finding]:
    """Compare every ordered pair of plans' deltas, and each forecast against the other plans' deltas.

    `successors` maps a path prefix to the plan that owns its replacement; `conflicts` maps a plan pair
    (either order) to the paths its merge simulation conflicts on."""
    forecasts, successors, conflicts = forecasts or {}, successors or {}, conflicts or {}
    findings: list[Finding] = []

    def removal(kind, remover, other, paths, note="", shown=None):
        owner = successor_of(paths, successors)
        findings.append(Finding(kind, remover, other, sorted(shown or paths), owner is None,
                                note if owner is None else f"successor: plan {owner}"))

    for first in deltas:
        for second in deltas:
            if first.plan == second.plan:
                continue
            a, b = first, second
            descendants: set[str] = set()
            for directory in a.removed_dirs:
                inside = sorted(p for p in b.written if under(p, directory))
                if inside:
                    descendants.update(inside)
                    removal("removed-package-descendant", a.plan, b.plan, set(inside),
                            f"plan {a.plan} removes {directory}/; plan {b.plan} writes inside it and needs "
                            f"a successor owner", shown={f"{directory}/ <- {p}" for p in inside})
            deleted_vs_edit = {p for p in (a.removed & b.edited) if p not in descendants}
            plain = {p for p in deleted_vs_edit
                     if not any(c.old == p and c.status == "R" for c in a.changes)}
            if plain:
                removal("delete-vs-edit", a.plan, b.plan, plain,
                        f"plan {a.plan} deletes what plan {b.plan} edits")
            for change in a.changes:
                if change.status == "R" and change.old in b.edited and change.old not in descendants:
                    rewritten = change.score < 100
                    findings.append(Finding(
                        "rename-vs-edit", a.plan, b.plan, [f"{change.old} -> {change.path}"],
                        rewritten and successor_of([change.old], successors) is None,
                        f"plan {b.plan} edits the old path; " + ("the rename also rewrites it"
                                                               if rewritten else "a pure rename, git follows it")))
            if a.plan < b.plan:  # symmetric: report once
                shared = sorted((a.written & b.written))
                if shared:
                    conflicting = sorted(set(conflicts.get((a.plan, b.plan), conflicts.get((b.plan, a.plan), []))))
                    findings.append(Finding("shared-edit", a.plan, b.plan, shared, bool(conflicting),
                                            f"merge conflicts: {', '.join(conflicting)}" if conflicting
                                            else "same paths, merge simulation clean or not run"))
    for owner, scopes in sorted(forecasts.items()):
        for delta in deltas:
            if delta.plan == owner:
                continue
            hit = sorted({p for p in delta.written | delta.removed for s in scopes if matches(p, s)})
            if not hit:
                continue
            removed_hit = [p for p in hit if p in delta.removed and not any(
                p == c.old and c.status == "R" for c in delta.changes) or
                any(under(p, d) for d in delta.removed_dirs)]
            if removed_hit:
                removal("forecast-overlap", delta.plan, owner, set(removed_hit),
                        f"plan {delta.plan} removes ground plan {owner} forecasts and needs a successor owner")
            rest = [p for p in hit if p not in removed_hit]
            if rest:
                findings.append(Finding("forecast-overlap", owner, delta.plan, rest, False,
                                        f"plan {owner}'s forecast scope meets plan {delta.plan}'s delta"))
    return findings
