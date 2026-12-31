"""Decide planning auto-merge eligibility from API JSON; no network access."""

import argparse
import json
from pathlib import Path
import re

from otto.markdown import key_value_lines
from records import AUTHORITY_LINE, LANE_OPERATIVE_LINE
from workspace import CheckedPattern, get_workspace
# records.key_value_lines splits with str.splitlines(), which also breaks on these
# characters. A patch line containing one could be read as several lines, so refuse it.
UNUSUAL_LINE_BREAKS = frozenset("\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029")


#: The lane-brief lines that decide who may dispatch what: the header fields, the Roles heading and the
#: lines `lane_operative_text` reads, plus every `**Authority <field>:**` bullet. Changing any of them
#: changes lane rights, so only an authenticated owner or an explicitly delegated issuer may merge it.
LANE_AUTHORITY_LINE = re.compile(
    r"^(?:\*\*(?:Lane|Releases|State|Go|Orchestrator|Board):\*\*|##\s+Roles\s*$)")


def lane_brief_authority_reason(path, file):
    """Why a lane brief's change needs a person, or None when it touches only prose.

    A merged Markdown edit alone must never mint, widen or revoke lane rights, so any added or removed
    line that is a header field, the Roles heading, an operative line or an Authority bullet is refused,
    as is a lane brief this check cannot read in full. Rights come from an authenticated approval that the
    dispatcher verifies at use; this only keeps the unattended path from editing the source of them."""
    patch = file.get("patch")
    if not isinstance(patch, str) or not patch:
        return "lane brief patch unavailable"
    if file.get("previous_filename") or file.get("status") in {"renamed", "removed"}:
        return "lane brief renamed or removed"
    for line in patch.split("\n"):
        if UNUSUAL_LINE_BREAKS.intersection(line):
            return "lane brief patch has an unusual line break"
        if not line.startswith(("+", "-")):
            continue
        content = line[1:].lstrip(" \t")
        if (LANE_AUTHORITY_LINE.match(content) or LANE_OPERATIVE_LINE.match(content)
                or AUTHORITY_LINE.match(content) or re.match(r"[-*]\s+\*\*Authority\b", content)):
            return "lane brief changes its authority"
    return None


def eligibility_reason(draft, author_association, labels, body, changed_paths, file_entries=None):
    """Return None if eligible, otherwise a reason. Paths include rename sources."""
    if draft:
        return "draft pull request"
    if author_association not in {"OWNER", "MEMBER", "COLLABORATOR"}:
        return "author lacks verified repository write access"
    if "hold" in labels:
        return "hold label"
    if "Owner decision needed" in (body or ""):
        return "Owner decision needed in body"
    if not changed_paths:
        return "empty file list"
    settings = get_workspace()
    planning_roots = [settings.relative_path(kind).as_posix()
                      for kind in ("projects", "releases", "vision", "gaps")] + ["docs"]
    release_brief = CheckedPattern(
        re.escape(settings.relative_path("releases").as_posix()) + r"/([^/]+)\.md",
        {1: settings.id_pattern("release")}
    )
    # Keep refusing edits to malformed numeric plan links as well as declared IDs.
    # This guard is deliberately broader than the ID validity check.
    scope_line = re.compile(r"^- \[Plan ([^\]\s]+)\]\(")
    project_pattern = settings.id_pattern("project")
    for path in changed_paths:
        # Reject ambiguous spelling before matching, rather than normalizing a
        # traversal into an allowed directory. Git paths and this allowlist are
        # case-sensitive; only canonical repository-relative paths qualify.
        if (not isinstance(path, str) or "\\" in path
                or any(part in {"", ".", ".."} for part in path.split("/"))):
            return "non-canonical changed path"
        if path in {"strategy.md", "README.md"}:
            continue
        if not any(path.startswith(prefix + "/") for prefix in planning_roots):
            return "changed path outside planning content"

    lane_brief = CheckedPattern(
        re.escape(settings.relative_path("releases").as_posix()) + r"/([^/]+)/briefs/([^/]+)\.md",
        {1: settings.id_pattern("release")})
    lane_paths = {path for path in changed_paths if lane_brief.fullmatch(path)}
    covered_lane_paths = set()
    for file in file_entries or []:
        matching = {path for path in (file.get("filename"), file.get("previous_filename"))
                    if isinstance(path, str) and lane_brief.fullmatch(path)}
        if matching:
            covered_lane_paths.update(matching)
            if reason := lane_brief_authority_reason(next(iter(matching)), file):
                return reason
    if lane_paths - covered_lane_paths:
        return "lane brief patch unavailable"

    release_paths = {path for path in changed_paths if release_brief.fullmatch(path)}
    covered_release_paths = set()
    for file in file_entries or []:
        paths = [file.get("filename"), file.get("previous_filename")]
        matching = {path for path in paths if isinstance(path, str) and release_brief.fullmatch(path)}
        if not matching:
            continue
        covered_release_paths.update(matching)
        patch = file.get("patch")
        if not isinstance(patch, str) or not patch:
            return "release brief patch unavailable"
        # Split on "\n" only, as git writes patches. Hunks have no file headers,
        # so every "+" or "-" line is content, including ones starting "+++" or "---".
        for line in patch.split("\n"):
            if UNUSUAL_LINE_BREAKS.intersection(line):
                return "release brief patch has an unusual line break"
            if not line.startswith(("+", "-")):
                continue
            # Scoping a release is the owner's decision: a plan line or its heading changing needs the owner.
            content = line[1:].lstrip(" \t")
            plan = scope_line.match(content)
            if (re.fullmatch(r"## Included plans\s*", content)
                    or (plan and (re.fullmatch(r"\d+", plan[1]) or re.fullmatch(project_pattern, plan[1])))):
                return "release brief changes ## Included plans"
            fields = key_value_lines(line[1:].lstrip(" \t"), style="bold")
            if fields:
                key, separator, _ = fields[0]
                if separator and key in {"Kind", "State"}:
                    return f"release brief changes **{key}:**"
        # A rename shows only the lines that differ, so a brief moved into or out of
        # a configured release brief can carry a Kind or State line the patch never mentions.
        if file.get("previous_filename") or file.get("status") == "renamed":
            return "release brief renamed"
    if release_paths - covered_release_paths:
        return "release brief patch unavailable"
    return None


def required_checks_reason(rules, check_run_pages, status, sha):
    """Return None if every required check is green on exactly ``sha``.

    ``rules`` is GET /repos/{repo}/rules/branches/{base}; ``check_run_pages`` is
    the slurped, paginated GET /commits/{sha}/check-runs; ``status`` is GET
    /commits/{sha}/status. Only a "success" conclusion counts as green.
    """
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
        return "head sha unavailable"
    required = [check for rule in rules if rule.get("type") == "required_status_checks"
                for check in (rule.get("parameters") or {}).get("required_status_checks") or []]
    if not required:
        return "no required status checks"
    runs = [run for page in check_run_pages for run in page.get("check_runs") or []]
    totals = {page.get("total_count") for page in check_run_pages}
    if len(totals) > 1 or (check_run_pages and len(runs) != totals.pop()):
        return "incomplete check run list"
    if status.get("sha") != sha:
        return "commit status is for another sha"
    statuses = {entry.get("context"): entry.get("state") for entry in status.get("statuses") or []}
    for check in required:
        context, app = check.get("context"), check.get("integration_id")
        matches = [run for run in runs if run.get("name") == context and run.get("head_sha") == sha
                   and (app is None or (run.get("app") or {}).get("id") == app)]
        if matches:
            # A re-run adds a check run; GitHub gates on the newest one.
            latest = max(matches, key=lambda run: (run.get("started_at") or "", run.get("id") or 0))
            if latest.get("status") != "completed" or latest.get("conclusion") != "success":
                return f"required check {context} is not green"
        elif app is not None or statuses.get(context) != "success":
            return f"required check {context} is not green"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", type=Path)
    parser.add_argument("--files", type=Path)
    # Direct-merge gate: every required check green on the pinned head.
    parser.add_argument("--sha")
    parser.add_argument("--rules", type=Path)
    parser.add_argument("--check-runs", type=Path)
    parser.add_argument("--status", type=Path)
    args = parser.parse_args()
    if args.rules or args.check_runs or args.status or args.sha:
        if args.pr or args.files or not (args.rules and args.check_runs and args.status and args.sha):
            parser.error("checks mode takes exactly --sha, --rules, --check-runs and --status")
        read = lambda path: json.loads(path.read_text(encoding="utf-8"))
        reason = required_checks_reason(read(args.rules), read(args.check_runs), read(args.status), args.sha)
        print(reason or "green")
        return
    if not (args.pr and args.files):
        parser.error("--pr and --files are required")
    pr = json.loads(args.pr.read_text(encoding="utf-8"))
    pages = json.loads(args.files.read_text(encoding="utf-8"))
    files = [file for page in pages for file in page]
    # The files API caps responses at 3,000 files. Fail closed on truncation or
    # a changing snapshot, even when all returned paths look eligible.
    if len(files) != pr["changed_files"] or len({file["filename"] for file in files}) != len(files):
        print("incomplete file list")
        return
    paths = []
    for file in files:
        paths.append(file["filename"])
        if file.get("status") == "renamed" and not file.get("previous_filename"):
            print("missing rename source")
            return
        if "previous_filename" in file:
            paths.append(file["previous_filename"])
    reason = eligibility_reason(pr["draft"], pr["author_association"],
                                [label["name"] for label in pr["labels"]],
                                pr["body"], paths, file_entries=files)
    print(reason or "eligible")


if __name__ == "__main__":
    main()
