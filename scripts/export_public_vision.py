#!/usr/bin/env python3
"""Build a read-only public vision snapshot from Astrid Dev's existing Markdown."""
from __future__ import annotations

import argparse
import json
import posixpath
import re
from pathlib import Path
from urllib.parse import quote

from check_docs import ROOT, read
from gap_relationships import gap_metadata, parse_gap_aspirations, parse_gap_relationships
from project_contract import plan_gap_ids
from project_delivery import GAP_FILE as GAP_ID
from records import (PLAN_CELL, PROJECTS, RELEASES, VISION, GAPS,
                     GAP_ID as GAP_ID_PATTERN, source_repository)
from otto.git import git_output
from otto.markdown import heading as record_heading, section_by_heading as record_section
from vision_subject import parse_subject, render_subject_markdown

def repository_url(root: Path) -> str:
    repository = source_repository(root)
    if repository is None:
        raise ValueError("workspace repository identity unavailable; set ASTRID_DEV_REPOSITORY")
    return f"https://github.com/{repository}"


PILLAR = re.compile(r"^### \[([^\]]+)\]\((pillars/[^)]+\.md)\)\s*$", re.M)
PRINCIPLE = re.compile(r"^### \[([^\]]+)\]\((principles/[^)]+\.md)\)\s*$", re.M)
MD_LINK = re.compile(r"(?<!!)\[([^\]\n]+)\]\(([^)\n]+)\)")
STATUS = re.compile(r"^(Open|Partially evidenced|Closed|Needs recheck)\b", re.I)
REVISION = re.compile(r"^[a-f0-9]{40}$", re.I)


def heading(text: str, prefix: str = "# ") -> str:
    return record_heading(text, prefix, missing="error") or ""


def section(text: str, title: str) -> str:
    return record_section(text, title, missing="error", boundary=r"^## ", strip=True) or ""


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")


def rewrite_links(text: str, source: Path, revision: str, root: Path, *, repo_url: str | None = None) -> str:
    """Internal Markdown links go to the exact GitHub source revision."""
    def replace(match: re.Match[str]) -> str:
        label, target = match.groups()
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", target, re.I):
            return match.group(0)
        file_part, _, fragment = target.partition("#")
        destination = (root / source.parent / (file_part or source.name)).resolve()
        try:
            relative = destination.relative_to(root.resolve())
        except ValueError as exc:
            raise ValueError(f"{source}: link escapes repository: {target}") from exc
        if not destination.exists():
            raise ValueError(f"{source}: nonexistent link: {target}")
        kind = "tree" if destination.is_dir() else "blob"
        url = f"{repo_url or repository_url(root)}/{kind}/{revision}/{quote(relative.as_posix(), safe='/')}"
        if fragment:
            url += f"#{fragment}"
        return f"[{label}]({url})"
    return MD_LINK.sub(replace, text)


def project_subject(text: str, path: Path, revision: str, root: Path, *, repo_url: str | None = None) -> dict:
    """One canonical Markdown shape for pillars and principles alike."""
    parsed = parse_subject(text, path.as_posix())
    repo_url = repo_url or repository_url(root)
    return {
        "statement": parsed["statement"],
        "explanationMarkdown": rewrite_links(parsed["explanationMarkdown"], path, revision, root, repo_url=repo_url),
        "characteristics": [
            {**c, "detailsMarkdown": rewrite_links(c["detailsMarkdown"], path, revision, root, repo_url=repo_url)}
            for c in parsed["characteristics"]
        ],
        "bodyMarkdown": rewrite_links(render_subject_markdown(parsed), path, revision, root, repo_url=repo_url),
    }


def canonical_agent_prompt(root: Path) -> str:
    """Extract the exact copyable instruction block from the public root README."""
    contribution = section(read(root, Path("README.md")), "Want to contribute? Give this to your agent.")
    blocks = re.findall(r"(?ms)^\x60\x60\x60text[ \t]*\n(.*?)^\x60\x60\x60[ \t]*$", contribution)
    if len(blocks) != 1 or not blocks[0].strip():
        raise ValueError("README.md must have exactly one nonempty agent prompt code block")
    return blocks[0].strip()


INTRO_FILE = Path(f"{VISION}/intro.md")  # hand-written Ambition and "Build Astrid with us" text



def feed_state(state: str) -> str:
    """Map the package's Released terminal state to the app feed's Final.

    DT-7 migration: astrid-dev records use the v0.5.0 package vocabulary
    (Released); the public feed keeps the app's existing finished term.
    """
    return "Final" if state == "Released" else state


def build_roadmap(root: Path, revision: str) -> list[dict] | None:
    """Project authored strategy aims and canonical release membership, never copy the generated links."""
    from records import release_brief, strategy_milestones
    from views import release_membership
    from project_query import filter_projects, load_projects

    path = Path("strategy.md")
    if not (root / path).is_file():
        return None  # Older fixture trees predate the milestone format.
    source = read(root, path)
    versions = strategy_milestones(source)
    if not versions:
        return None  # Legacy strategy format.
    expected = tuple([*(f"0.{n}" for n in range(1, 10)), "1.0"])
    if versions != expected:
        raise ValueError("strategy.md: expected the ordered 0.1–1.0 milestones")
    repo_url = repository_url(root)
    briefs = []
    for file in sorted((root / RELEASES).glob("[0-9]*.md")):
        if not file.stem.isdigit():
            continue
        try:
            briefs.append(release_brief(read(root, file.relative_to(root))))
        except ValueError:
            continue  # The release checks report a malformed brief; the roadmap omits it.
    grouped = release_membership(briefs)
    targets = load_projects(root, briefs=briefs)
    result = []
    for version in versions:
        match = re.search(
            rf"^### Version {re.escape(version)}[ \t]*\n(.*?)^<!-- strategy-{re.escape(version)}:start -->",
            source, re.M | re.S,
        )
        if not match:
            raise ValueError(f"strategy.md: missing authored section for {version}")
        authored = match.group(1).strip()
        aim = re.fullmatch(r"\*\*Aim:\*\* (.+?) — (.+?)\n\n(.+)", authored, re.S)
        if not aim or not all(part.strip() for part in aim.groups()):
            raise ValueError(f"strategy.md: expected aim, outcome and proof for {version}")
        title, outcome, proof = (part.strip() for part in aim.groups())
        releases = []
        for brief in grouped.get(version, []):
            number = int(brief["number"])
            release_path = Path(RELEASES) / f"{number}.md"
            releases.append({
                "number": number,
                "title": brief["title"],
                "kind": brief["kind"],
                "state": feed_state(brief["state"]),
                "highlightMarkdown": rewrite_links(brief["highlight"], release_path, revision, root),
                "githubUrl": f"{repo_url}/blob/{revision}/{release_path.as_posix()}",
                "projectIds": list(dict.fromkeys(plan["folder"] for plan in brief["plans"])),
            })
        unallocated = [
            row["folder"] for row in filter_projects(targets, pending=True, milestone=version)
            if row["target_source"] == "explicit" and not row["draft_releases"]
        ]
        result.append({
            "version": version,
            "title": title,
            "aimMarkdown": rewrite_links(outcome, path, revision, root),
            "proofMarkdown": rewrite_links(proof, path, revision, root),
            "githubUrl": f"{repo_url}/blob/{revision}/strategy.md#version-{version.replace('.', '')}",
            "releases": releases,
            "targetedProjectIds": unallocated,
        })
    return result


def build(root: Path, revision: str) -> dict:
    if not REVISION.fullmatch(revision):
        raise ValueError("revision must be an immutable 40-character commit SHA")
    repo_url = repository_url(root)
    intro_text = read(root, INTRO_FILE)
    if not intro_text.startswith("# Astrid — "):
        raise ValueError("vision intro must have '# Astrid — <headline>'")
    title = heading(intro_text).removeprefix("Astrid — ")
    intro = section(intro_text, "Ambition")
    pillar_index = section(intro_text, "Four pillars")
    pillars = []
    for m in PILLAR.finditer(pillar_index):
        name, relative_path = m.groups()
        path = Path(VISION) / relative_path
        body = read(root, path)
        if heading(body) != f"Pillar {len(pillars)+1} — {name}":
            raise ValueError(f"{path}: heading must match intro and order")
        structured = project_subject(body, path, revision, root, repo_url=repo_url)
        pillars.append({
            "id": path.stem, "title": name, "descriptor": structured["statement"],
            **structured,
        })
    if len(pillars) != 4 or len({p["id"] for p in pillars}) != 4:
        raise ValueError("the vision must reference four distinct pillars")

    principles = []
    for m in PRINCIPLE.finditer(section(intro_text, "Four driving principles")):
        name, relative_path = m.groups()
        path = Path(VISION) / relative_path
        source = read(root, path)
        if heading(source) != name:
            raise ValueError(f"{path}: principle heading must match the intro")
        principles.append({
            "id": path.stem, "title": name,
            **project_subject(source, path, revision, root, repo_url=repo_url),
        })
    if len(principles) != 4 or len({p["id"] for p in principles}) != 4:
        raise ValueError("the vision must reference four distinct principles")
    valid_anchors = {f"pillar:{p['id']}" for p in pillars} | {f"principle:{p['id']}" for p in principles}

    gaps = []
    seen = set()
    for gap_file in sorted((root / GAPS).glob("*.md")):
        path = gap_file.relative_to(root)
        contents = read(root, path)
        match = re.match(r"^# (\S+) — (.+)$", contents, re.M)
        if (not match or not re.fullmatch(GAP_ID_PATTERN, match[1], re.M)
                or not GAP_ID.fullmatch(gap_file.name) or GAP_ID.fullmatch(gap_file.name).group(1) != match.group(1)):
            raise ValueError(f"{path}: invalid gap heading/name")
        gap_id, name = match.groups()
        if gap_id in seen:
            raise ValueError(f"duplicate gap ID: {gap_id}")
        seen.add(gap_id)
        metadata = gap_metadata(contents)
        assessment = metadata.split("**Assessment:**", 1)
        if len(assessment) != 2 or not (status := STATUS.match(assessment[1].strip())):
            raise ValueError(f"{path}: Assessment must begin with an allowed status")
        relationships, primary_relationship = parse_gap_relationships(metadata, root / VISION)
        aspiration_refs, primary_aspiration = parse_gap_aspirations(metadata, root / VISION)
        for relationship in relationships:
            if relationship not in valid_anchors:
                raise ValueError(f"{path}: unknown vision relationship {relationship}")
        gap = {"id": gap_id, "title": name,
               "githubUrl": f"{repo_url}/blob/{revision}/{path.as_posix()}",
               "assessment": status.group(1).lower(),
               "assessmentDetail": assessment[1].strip(),
               "appliesTo": relationships,
               "primaryAppliesTo": primary_relationship,
               "aspiration": primary_aspiration,
               "supportingAspirations": aspiration_refs[1:]}
        for source_title, out_key in [
            ("Desired state", "desiredMarkdown"),
            ("Current state", "currentMarkdown"),
            ("Gap", "missingMarkdown"),
            ("Closure evidence", "closureEvidenceMarkdown"),
        ]:
            value = section(contents, source_title)
            if not value:
                raise ValueError(f"{path}: empty {source_title}")
            gap[out_key] = rewrite_links(value, path, revision, root, repo_url=repo_url)
        gaps.append(gap)

    projects = []
    from records import projects as project_records
    from views import rebase_links
    for i, row in enumerate(project_records(root)):
        link = row[6]
        plan = Path(PROJECTS) / PLAN_CELL.fullmatch(link).group(1)
        row = [rebase_links(value, plan.parent, Path(PROJECTS)) for value in row[:6]] + [link]
        name, goal, status, owner, estimate, waiting, link = row
        plan_text = read(root, plan)
        linked = plan_gap_ids(plan_text)
        if any(gap not in seen for gap in linked):
            raise ValueError(f"{plan}: unknown gap reference")
        projects.append({
            "id": plan.parent.name, "title": name, "goalMarkdown": goal,
            "status": status, "owner": owner, "estimate": estimate,
            "waitingOn": waiting, "priorityOrder": i + 1,
            "gapIds": linked, "primaryGapId": linked[0] if linked else None, "githubUrl": f"{repo_url}/blob/{revision}/{plan.as_posix()}",
        })

    roadmap = build_roadmap(root, revision)
    return {
        **({"roadmap": roadmap} if roadmap is not None else {}),
        "schemaVersion": 1,
        "source": {"repository": repo_url.removeprefix("https://github.com/"), "revision": revision},
        "vision": {"title": title, "introMarkdown": rewrite_links(intro, INTRO_FILE, revision, root, repo_url=repo_url),
                   "contributeMarkdown": rewrite_links(section(intro_text, "Build Astrid with us"), INTRO_FILE, revision, root, repo_url=repo_url),
                   "agentPrompt": canonical_agent_prompt(root)},
        "pillars": pillars, "principles": principles, "gaps": gaps, "projects": projects,
    }



def render_readme(root: Path, page: dict) -> str:
    """One generated, complete vision index; source documents remain editable.

    Give every pillar/principle and gap a visible entry. A gap's concise closure
    synopsis is derived from its own evidence criteria, not a separate summary
    maintained by an author.
    """
    intro_text = read(root, INTRO_FILE)
    intro = section(intro_text, "Ambition")
    contribution = section(intro_text, "Build Astrid with us")
    from views import VIEWS
    marker = next(view.marker for view in VIEWS if view.name == "public-vision")
    lines = [
        marker,
        "",
        "# " + heading(intro_text),
        "",
        "<!-- Ambition, participation and the principle list come from intro.md; pillar, principle and gap summaries are derived from their own documents. -->",
        "",
        "## Ambition",
        "",
        intro,
        "",
        "## Four pillars",
        "",
        "Pillars and principles follow [one authoring template](templates/subject.md): a statement, short explanation, and expandable aspirations.",
        "",
    ]
    for pillar in page["pillars"]:
        lines.extend([
            f"### [{pillar['title']}](pillars/{pillar['id']}.md)",
            "",
            pillar["statement"],
            "",
        ])

    lines.extend(["## Four driving principles", ""])
    for principle in page["principles"]:
        lines.extend([
            f"### [{principle['title']}](principles/{principle['id']}.md)",
            "",
            principle["statement"],
            "",
        ])

    lines.extend([
        f"## Gaps — {len(page['gaps'])} assessed outcomes",
        "",
        "Each gap describes a result that remains independently verifiable even "
        "if its proposed implementation changes. Follow its link for the full "
        "current assessment, sources and closure evidence. Project completion "
        "never closes a gap automatically.",
        "",
    ])
    for gap in page["gaps"]:
        matches = sorted((root / GAPS).glob(gap["id"] + "-*.md"))
        if len(matches) != 1:
            raise ValueError(f"{gap['id']}: expected one canonical gap document")
        path = matches[0].relative_to(root)
        closure = section(read(root, path), "Closure evidence").split("\n\n", 1)[0]
        closure = " ".join(closure.split())
        synopsis = re.split(r"(?<=[.!?])\s+", closure, maxsplit=1)[0]
        synopsis = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", synopsis)
        lines.append(
            f"- **[{gap['id']} — {gap['title']}]({posixpath.relpath(path.as_posix(), VISION)})** — "
            f"{gap['assessment'].capitalize()}. {synopsis}"
        )

    lines.extend([
        "",
        "## Projects and participation",
        "",
        "Each project pack holds its own status, owner and estimate (at the "
        "top of its `plan.md`) and its scope, sources, tasks and proof; "
        f"[{PROJECTS}/priority.md]({posixpath.relpath(PROJECTS, VISION)}/priority.md) sets the order, and the "
        f"[project catalog]({posixpath.relpath(PROJECTS, VISION)}/index.md) lists every project. [How to contribute]({posixpath.relpath('docs', VISION)}/contribution-workflow.md) "
        "covers issues, claims, scope review, PRs, writing and completion. "
        "Individual gap records hold their own evidence and closure criteria.",
        "",
    ])
    lines.extend(["## Build Astrid with us", "", contribution, ""])
    return "\n".join(lines)


ROOT_SUMMARY_START = "<!-- vision-summary:start -->"
ROOT_SUMMARY_END = "<!-- vision-summary:end -->"


def render_root_summary(page: dict) -> str:
    """Keep navigation compact; only the gap anchor depends on source data."""
    gaps = len(page["gaps"])
    return (
        f"- [Vision]({VISION}/README.md) — What we aspire to achieve.\n"
        "- [Strategy](strategy.md) — Our path to 1.0.\n"
        f"- [Gaps]({VISION}/README.md#gaps--{gaps}-assessed-outcomes) — What's still missing.\n"
        f"- [Projects]({PROJECTS}/index.md) — The work underway and ahead of us.\n"
        f"- [Releases]({RELEASES}/) — How that work reaches creators."
    )

def render_root_readme(source: str, page: dict) -> str:
    """Keep just the source-dependent summary generated; all other copy is editable."""
    if source.count(ROOT_SUMMARY_START) != 1 or source.count(ROOT_SUMMARY_END) != 1:
        raise ValueError("README.md needs exactly one vision summary marker pair")
    before, remainder = source.split(ROOT_SUMMARY_START, 1)
    _, after = remainder.split(ROOT_SUMMARY_END, 1)
    from views import VIEWS
    view = next(view for view in VIEWS if view.name == "root-vision-summary")
    prefix = f"{view._marker_prefix}{view.name};"
    marker = next((line + "\n" for line in source.splitlines() if line.startswith(prefix)), "")
    return before + ROOT_SUMMARY_START + "\n" + marker + render_root_summary(page) + "\n" + ROOT_SUMMARY_END + after


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", help="40-character Astrid Dev revision (defaults to local HEAD)")
    parser.add_argument("--output", type=Path, help="optional JSON output; omit for validation only")
    args = parser.parse_args()
    revision = args.revision or git_output(ROOT, "rev-parse", "HEAD").strip()
    try:
        result = build(ROOT, revision)
    except (ValueError, OSError) as exc:
        print(f"ERROR public vision content: {exc}")
        return 1
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Public vision content OK: {len(result['pillars'])} pillars, "
          f"{len(result['principles'])} principles, {len(result['gaps'])} gaps, "
          f"{len(result['projects'])} projects")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
