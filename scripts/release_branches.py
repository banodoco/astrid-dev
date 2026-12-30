#!/usr/bin/env python3
"""Compare a release page's Branches table with GitHub, or list its branches and heads.

Hand-run by the release lead; it is not part of `astrid_dev.py check`.
Ancestry needs a clone (`--clone repository=path`, after a fetch) or GH_TOKEN;
without either, a row is "not verified", never passed or failed.

A `release/N/plan-PP` branch missing from the table is reported "carried (to release M)", not
flagged, when Plan PP was moved whole out of release N (a `release_carry` move record): `plan move`
removes the source rows and leaves the old plan branch where it is.

Two report-only commands read open plan branches from a fetched clone (`--clone repository=path`) and
never hold or serialise anything on their own:

- `freshness N`: per open plan branch, the exact release and plan heads, ahead/behind counts, whether the
  branch contains the current release head, the commit date it last synchronised to, and the files the
  release changed since that overlap the plan's own changes (the daily forward-merge policy in release.md).
- `intersections N`: the plans of each repository compared pairwise by their real deltas
  (`lane_intersections`), with optional `--forecast PLAN=SCOPE`, `--successor PREFIX=PLAN` and
  `--simulate-merge`.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import urllib.error
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from contribution_api import request
from workspace import get_workspace, repository_identity
from records import BRANCH_FIRST_RELEASE, BRANCH_REPOSITORIES, release_branch_errors, release_brief
from otto.markdown import section_by_heading as section, split_table_row
import lane_intersections

NOT_CUT = "not yet cut"
PLAN_BRANCH = re.compile(r"release/\d+/plan-(\d+)")
FORWARD_MERGE_WITHIN = timedelta(days=1)  # release.md, "Land continuously": forward-merge at least daily


class NotVerified(Exception):
    """An ancestry question this run cannot answer: no clone or token, or a commit missing from the clone."""


@dataclass
class Report:
    rows: list[dict] = field(default_factory=list)
    flagged: list[str] = field(default_factory=list)
    unverified: list[str] = field(default_factory=list)
    carried: list[str] = field(default_factory=list)


def planning_repository() -> str:
    identity = repository_identity()
    if identity is None:
        raise ValueError("workspace repository identity unavailable; set ASTRID_DEV_REPOSITORY")
    return identity


def target_repository(repo: str) -> str:
    identity = planning_repository()
    return identity if repo == "astrid-dev" else f"{identity.split('/')[0]}/{repo}"


def repo_url(repo: str) -> str:
    return f"https://github.com/{target_repository(repo)}"


def ls_remote(url: str, pattern: str) -> dict[str, str]:
    """Return {ref: sha} for the remote refs matching pattern."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    result = subprocess.run(["git", "ls-remote", url, pattern], capture_output=True, text=True,
                            timeout=120, env=env)
    if result.returncode != 0:
        raise ValueError(f"could not read {url}: {result.stderr.strip() or 'git ls-remote failed'}")
    refs = {}
    for line in result.stdout.splitlines():
        sha, ref = line.split("\t", 1)
        refs[ref] = sha
    return refs


def release_rows(text: str, number: int) -> list[dict]:
    """The Branches rows, after the structure check records.py makes."""
    plans = [plan["number"] for plan in release_brief(text, strict=False)["plans"]]
    errors = release_branch_errors(text, str(number), plans)
    if errors:
        raise ValueError("Branches table is malformed: " + "; ".join(errors))
    lines = [line.strip() for line in section(text, "Branches").splitlines() if line.strip().startswith("|")]
    rows = []
    for line in lines[2:]:
        repo, branch_cell, role, cut, state = split_table_row(line)
        rows.append({"repo": repo, "branch": branch_cell.strip("`"), "role": role, "cut": cut, "state": state})
    return rows


def read_heads(rows: list[dict], remote) -> None:
    """Set row["head"] from one exact ls-remote per row; None means the branch is missing."""
    for row in rows:
        ref = f"refs/heads/{row['branch']}"
        row["head"] = remote(repo_url(row["repo"]), ref).get(ref)


def short(sha: str | None, empty: str = "missing") -> str:
    return sha[:8] if sha else empty


def clone_ancestor(path: Path, ancestor: str, descendant: str) -> bool:
    for sha in (ancestor, descendant):
        present = subprocess.run(["git", "-C", str(path), "cat-file", "-e", sha + "^{commit}"], capture_output=True)
        if present.returncode != 0:
            raise NotVerified(f"{sha[:8]} is not in the clone at {path}; fetch it first")
    done = subprocess.run(["git", "-C", str(path), "merge-base", "--is-ancestor", ancestor, descendant],
                          capture_output=True)
    if done.returncode not in (0, 1):
        raise NotVerified(f"git merge-base failed in {path}")
    return done.returncode == 0


def api_ancestor(api, repo: str, ancestor: str, descendant: str) -> bool:
    """GitHub's compare status: "ahead" or "identical" means the base is an ancestor of the head."""
    try:
        data = api("GET", f"/repos/{target_repository(repo)}/compare/{ancestor}...{descendant}")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise ValueError(f"{ancestor[:8]} or {descendant[:8]} is not a commit in {repo}") from exc
        raise NotVerified(f"GitHub compare failed for {repo}: HTTP {exc.code}") from exc
    status = data.get("status") if isinstance(data, dict) else None
    if status in ("ahead", "identical"):
        return True
    if status in ("behind", "diverged"):
        return False
    raise NotVerified(f"unexpected compare status {status!r} for {repo}")


def ancestor_check(clones: dict[str, Path], api):
    """Answer ancestry from a clone when one is given, else from the API, else not at all."""
    def check(repo: str, ancestor: str, descendant: str) -> bool:
        if repo in clones:
            return clone_ancestor(clones[repo], ancestor, descendant)
        if api is not None:
            return api_ancestor(api, repo, ancestor, descendant)
        raise NotVerified("no --clone for this repository and no GH_TOKEN")
    return check


def api_issue_exists(api):
    """An issue-existence oracle over the GitHub API; 404 is False, anything else unanswerable."""
    def exists(number: int) -> bool:
        try:
            api("GET", f"/repos/{planning_repository()}/issues/{number}")
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False
            raise NotVerified(f"GitHub issue lookup failed: HTTP {exc.code}") from exc
        return True
    return exists


def ancestry(report: Report, label: str, check, repo: str, inner: str, outer: str | None,
             what: str, wrong: str) -> None:
    """Record one ancestry claim: flagged when false, not verified when it cannot be answered."""
    if outer is None:
        report.unverified.append(f"{label}: {what} not checked, release main is missing")
        return
    try:
        if not check(repo, inner, outer):
            report.flagged.append(f"{label}: {wrong}")
    except NotVerified as exc:
        report.unverified.append(f"{label}: {what} not verified ({exc})")
    except ValueError as exc:
        report.flagged.append(f"{label}: {exc}")


def carried_plans(root: Path, number: int) -> dict[int, int]:
    """Plan number -> receiving release, for each plan moved whole out of release `number`."""
    import release_carry

    entries, _ = release_carry.moves(root)
    return {int(entry["plan"].split("-", 1)[0]): entry["to"] for entry in entries
            if entry.get("whole") and number in entry["from"] and entry["to"] != number}


def verify(text: str, number: int, remote=ls_remote, check=None, issue_exists=None,
           carried: dict[int, int] | None = None) -> Report:
    """Check the table against the repositories. `remote` and `check` are injectable for tests.

    `carried` maps a plan moved whole out of this release to its receiving release (`carried_plans`)."""
    rows = release_rows(text, number)
    read_heads(rows, remote)
    check = check or ancestor_check({}, None)
    report = Report(rows=rows)
    for row in rows:
        if row["role"].startswith("fix #"):
            label, issue = f"{row['repo']} {row['branch']}", int(row["role"][5:])
            try:
                if issue_exists is None:
                    raise NotVerified("no GH_TOKEN")
                if not issue_exists(issue):
                    report.flagged.append(f"{label}: issue #{issue} does not exist in {planning_repository()}")
            except NotVerified as exc:
                report.unverified.append(f"{label}: issue #{issue} not verified ({exc})")
    heads = {(row["repo"], row["branch"]): row["head"] for row in rows}
    release_main = {row["repo"]: row["head"] for row in rows if row["role"] == "release"}
    for row in rows:
        label = f"{row['repo']} {row['branch']}"
        if row["head"] is None:
            report.flagged.append(f"{label}: branch is missing on GitHub")
            continue
        if row["state"] == "merged":
            ancestry(report, label, check, row["repo"], row["head"], release_main.get(row["repo"]),
                     "merged check", f"marked merged, but head {short(row['head'])} is not in "
                     f"release/{number}/main")
        if row["cut"] == NOT_CUT:
            report.unverified.append(f"{label}: Cut at is {NOT_CUT}")
        else:
            ancestry(report, label, check, row["repo"], row["cut"], row["head"], "Cut at check",
                     f"Cut at {short(row['cut'])} is not an ancestor of the branch head")
    for repo in BRANCH_REPOSITORIES:
        for ref in remote(repo_url(repo), f"refs/heads/release/{number}/*"):
            branch = ref.removeprefix("refs/heads/")
            if (repo, branch) in heads:
                continue
            plan = PLAN_BRANCH.fullmatch(branch)
            if plan and int(plan[1]) in (carried or {}):
                report.carried.append(f"{repo} {branch}: carried (to release {carried[int(plan[1])]})")
            else:
                report.flagged.append(f"{repo} {branch}: exists on GitHub but is not in the Branches table")
    return report


def table(rows: list[dict]) -> str:
    cells = [["Repository", "Branch", "Role", "Cut at", "State", "Head"]]
    for row in rows:
        cut = row["cut"] if row["cut"] == NOT_CUT else short(row["cut"])
        cells.append([row["repo"], row["branch"], row["role"], cut, row["state"], short(row["head"])])
    widths = [max(len(line[i]) for line in cells) for i in range(len(cells[0]))]
    return "\n".join("  ".join(value.ljust(width) for value, width in zip(line, widths)).rstrip()
                     for line in cells)


def parse_clones(values: list[str]) -> dict[str, Path]:
    clones = {}
    for value in values:
        repo, _, path = value.partition("=")
        if repo not in BRANCH_REPOSITORIES or not path:
            raise ValueError(f"--clone must be REPOSITORY=PATH with REPOSITORY one of {', '.join(BRANCH_REPOSITORIES)}")
        clones[repo] = Path(path)
    return clones


@dataclass
class Freshness:
    repo: str
    branch: str
    release_head: str
    plan_head: str
    ahead: int
    behind: int
    synced_at: str          # committer date of the newest release-main commit the plan contains
    oldest_unmerged: str | None  # committer date of the oldest release-main commit the plan lacks
    overlap: list[str]      # paths the release changed since the plan's base that the plan also changed
    overdue: bool           # an unmerged release commit is older than the daily forward-merge window

    @property
    def contains_release_head(self) -> bool:
        return self.behind == 0

    @property
    def status(self) -> str:
        if self.behind == 0:
            return "fresh"
        parts = ["behind"]
        if self.overlap:
            parts.append("overlapping release changes")
        if self.overdue:
            parts.append("past the daily forward-merge")
        return ", ".join(parts)

    def lines(self) -> list[str]:
        head = (f"{self.repo} {self.branch}: {self.status}; plan {short(self.plan_head)} release "
                f"{short(self.release_head)}; ahead {self.ahead}, behind {self.behind}; contains release head: "
                f"{'yes' if self.contains_release_head else 'no'}; synced to release main as of {self.synced_at}")
        lines = [head]
        if self.oldest_unmerged:
            lines.append(f"    oldest release commit not merged: {self.oldest_unmerged}")
        if self.overlap:
            shown = ", ".join(self.overlap[:8]) + (f" (+{len(self.overlap) - 8} more)" if len(self.overlap) > 8 else "")
            lines.append(f"    changed on both sides since the base: {shown}")
        return lines


def touched(changes: list[lane_intersections.Change]) -> set[str]:
    """Every path a delta touches: destinations, and the source of a rename or copy."""
    return {c.path for c in changes} | {c.old for c in changes if c.old}


def branch_freshness(clone: Path, repo: str, branch: str, release_head: str, plan_head: str,
                     now: datetime | None = None) -> Freshness:
    """How far one plan branch has drifted from release main, and where they overlap. Read-only."""
    git = lane_intersections.git
    for sha in (release_head, plan_head):
        if subprocess.run(["git", "-C", str(clone), "cat-file", "-e", sha + "^{commit}"],
                          capture_output=True).returncode != 0:
            raise lane_intersections.NotVerified(f"{sha[:8]} is not in the clone at {clone}; fetch it first")
    behind, ahead = (int(n) for n in git(clone, "rev-list", "--left-right", "--count",
                                         f"{release_head}...{plan_head}").split())
    base = git(clone, "merge-base", release_head, plan_head).strip()
    synced = git(clone, "show", "-s", "--format=%cI", base).strip()
    unmerged = git(clone, "log", "--reverse", "--format=%cI", f"{plan_head}..{release_head}").splitlines()
    oldest = unmerged[0] if unmerged else None
    overlap: list[str] = []
    if behind:
        parse = lane_intersections.parse_name_status
        release_side = touched(parse(git(clone, "diff", "--name-status", "-M", "-z", f"{plan_head}...{release_head}")))
        plan_side = touched(parse(git(clone, "diff", "--name-status", "-M", "-z", f"{release_head}...{plan_head}")))
        overlap = sorted(release_side & plan_side)
    now = now or datetime.now(timezone.utc)
    overdue = bool(oldest) and now - datetime.fromisoformat(oldest) > FORWARD_MERGE_WITHIN
    return Freshness(repo, branch, release_head, plan_head, ahead, behind, synced, oldest, overlap, overdue)


def open_plan_rows(rows: list[dict]) -> dict[str, list[dict]]:
    """Open plan rows by repository, each with the release head of its repository as row["release_head"]."""
    release = {row["repo"]: row["head"] for row in rows if row["role"] == "release"}
    by_repo: dict[str, list[dict]] = {}
    for row in rows:
        if row["role"].startswith("plan ") and row["state"] == "open":
            by_repo.setdefault(row["repo"], []).append({**row, "release_head": release.get(row["repo"])})
    return by_repo


def lane_reports(rows: list[dict], clones: dict[str, Path], now: datetime | None = None,
                 forecasts: dict[str, list[str]] | None = None, successors: dict[str, str] | None = None,
                 simulate_merge: bool = False) -> tuple[list[Freshness], list[tuple[str, lane_intersections.Finding]],
                                                         list[str]]:
    """Freshness of every open plan branch and the sibling intersections per repository, with what could not be read."""
    fresh: list[Freshness] = []
    found: list[tuple[str, lane_intersections.Finding]] = []
    unverified: list[str] = []
    for repo, plan_rows in open_plan_rows(rows).items():
        release_head = plan_rows[0]["release_head"]
        if release_head is None:
            unverified.append(f"{repo}: release main is missing, plan branches not compared")
            continue
        if repo not in clones:
            unverified.append(f"{repo}: no --clone, {len(plan_rows)} open plan branch(es) not compared")
            continue
        deltas, heads = [], {}
        for row in plan_rows:
            label = f"{repo} {row['branch']}"
            if row["head"] is None:
                unverified.append(f"{label}: branch is missing on GitHub")
                continue
            plan = row["role"].split()[1]
            try:
                fresh.append(branch_freshness(clones[repo], repo, row["branch"], release_head, row["head"], now))
                deltas.append(lane_intersections.plan_delta(clones[repo], plan, release_head, row["head"]))
                heads[plan] = row["head"]
            except lane_intersections.NotVerified as exc:
                unverified.append(f"{label}: not verified ({exc})")
        conflicts = {}
        if simulate_merge:
            for i, first in enumerate(deltas):
                for second in deltas[i + 1:]:
                    try:
                        conflicts[(first.plan, second.plan)] = lane_intersections.merge_conflicts(
                            clones[repo], heads[first.plan], heads[second.plan])
                    except lane_intersections.NotVerified as exc:
                        unverified.append(f"{repo} plan {first.plan} + plan {second.plan}: merge simulation not run ({exc})")
        found.extend((repo, finding) for finding in lane_intersections.intersections(
            deltas, forecasts, successors, conflicts))
    return fresh, found, unverified


def pairs(values: list[str], what: str) -> list[tuple[str, str]]:
    result = []
    for value in values:
        left, sep, right = value.partition("=")
        if not sep or not left or not right:
            raise ValueError(f"{what}: expected LEFT=RIGHT, got {value!r}")
        result.append((left, right))
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check_cmd = commands.add_parser("check", help="compare the Branches table with GitHub")
    check_cmd.add_argument("number", type=int)
    check_cmd.add_argument("--clone", action="append", default=[], metavar="REPOSITORY=PATH",
                           help="a local clone for ancestry checks (repeatable)")
    list_cmd = commands.add_parser("list", help="print the release's branches and heads")
    list_cmd.add_argument("number", type=int)
    for name, text in (("freshness", "report each open plan branch's drift from release main"),
                       ("intersections", "report where the open plan branches write the same ground")):
        cmd = commands.add_parser(name, help=text)
        cmd.add_argument("number", type=int)
        cmd.add_argument("--clone", action="append", default=[], metavar="REPOSITORY=PATH",
                         help="a fetched local clone holding the branch heads (repeatable)")
        if name == "intersections":
            cmd.add_argument("--forecast", action="append", default=[], metavar="PLAN=SCOPE",
                             help="a path, directory or glob a plan forecasts in its tasks.md Scope (repeatable)")
            cmd.add_argument("--successor", action="append", default=[], metavar="PREFIX=PLAN",
                             help="the plan that owns the replacement for a removed path prefix (repeatable)")
            cmd.add_argument("--simulate-merge", action="store_true",
                             help="run a disposable git merge-tree per plan pair to find unresolved shared writes")
    args = parser.parse_args(argv)
    try:
        if args.number < BRANCH_FIRST_RELEASE:
            raise ValueError(f"Release {args.number} has no Branches table; branches start with Release {BRANCH_FIRST_RELEASE}")
        settings = get_workspace()
        if not re.fullmatch(settings.id_pattern("release"), str(args.number)):
            raise ValueError("invalid release number")
        root = Path(__file__).resolve().parent.parent
        path = root / settings.relative_path("releases") / f"{args.number}.md"
        text = path.read_text(encoding="utf-8")
        if args.command == "list":
            rows = release_rows(text, args.number)
            read_heads(rows, ls_remote)
            print(table(rows))
            return 0
        if args.command in ("freshness", "intersections"):
            rows = release_rows(text, args.number)
            read_heads(rows, ls_remote)
            forecasts: dict[str, list[str]] = {}
            successors: dict[str, str] = {}
            if args.command == "intersections":
                for plan, scope in pairs(args.forecast, "--forecast PLAN=SCOPE"):
                    forecasts.setdefault(plan, []).append(scope)
                successors = dict(pairs(args.successor, "--successor PREFIX=PLAN"))
            fresh, found, unverified = lane_reports(
                rows, parse_clones(args.clone), forecasts=forecasts, successors=successors,
                simulate_merge=getattr(args, "simulate_merge", False))
            if args.command == "freshness":
                for item in fresh:
                    print("\n".join(item.lines()))
                print(f"\nChecked {len(fresh)} open plan branch(es): "
                      f"{sum(1 for item in fresh if item.behind)} behind, {sum(1 for item in fresh if item.overdue)} "
                      f"past the daily forward-merge, {len(unverified)} not verified.")
            else:
                for repo, finding in found:
                    print(f"{repo}: {finding.line()}")
                print(f"\nCompared {len(fresh)} open plan branch(es): {len(found)} finding(s), "
                      f"{sum(1 for _, finding in found if finding.hold)} holding, {len(unverified)} not verified.")
            for line in unverified:
                print(f"not verified: {line}")
            return 0
        api = request if os.environ.get("GH_TOKEN") else None
        report = verify(text, args.number, check=ancestor_check(parse_clones(args.clone), api),
                        issue_exists=api_issue_exists(api) if api else None,
                        carried=carried_plans(root, args.number))
        print(table(report.rows))
        print()
        for line in report.flagged:
            print(f"FLAGGED: {line}")
        for line in report.unverified:
            print(f"not verified: {line}")
        for line in report.carried:
            print(f"carried: {line}")
        print(f"\nChecked {len(report.rows)} rows: {len(report.flagged)} flagged, {len(report.unverified)} not verified.")
        return 1 if report.flagged else 0
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"release branches: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
