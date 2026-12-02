"""Dev's canonical authored records and line-addressed relationship adapter.

The domain readers still own interpretation. Location helpers locate accepted
declarations; they neither validate new fields nor introduce new edges.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# Otto loads this exact file by path, without adding its directory to sys.path.
_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from otto.checks import Check
from otto.config import Workspace
from otto.ids import RecordRef as _RecordRef, SourceLocation
from otto.markdown import markdown_heading_anchors, section_after_match
from otto.pipelines import Pipeline, load_pipeline
from otto.records import Record, RecordBatch, RelationshipRow
from otto.relationships import Relationship as _Relationship

import gap_relationships as goal_links
from gap_relationships import gap_metadata
from project_contract import (
    GAP_LINK, PLAN_FOLDER, VISION_GAPS, VISION_ROLE, plan_gap_links, project_number,
)
from records import (GAP_ID, GAPS, PROJECTS, RELEASES, VISION, RELEASE_ID,
                     RELEASE_PLAN_LINE, RELEASE_TITLE, issue_row_pattern, release_brief)
from workspace import CheckedPattern, get_workspace
from relationships import RecordRef, Relationship, RelationshipError, _SCHEMA
from vision_subject import CHARACTERISTIC, SECTION, parse_subject


GAP_FILE = CheckedPattern(r"^([^/\s-]+-\d+)-[a-z0-9-]+\.md$", {1: GAP_ID})


def _line(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _section_lines(text: str, name: str, pattern: re.Pattern) -> list[int]:
    """Locate rows in the same trimmed H2 section used by release_brief."""
    heading = re.search(r"^## " + re.escape(name) + r"\s*$", text, re.M)
    if heading is None:
        return []
    raw = section_after_match(text, heading, boundary=r"^## ", flags=re.M)
    first = _line(text, heading.end() + len(raw) - len(raw.lstrip()))
    return [number for number, line in enumerate(raw.strip().splitlines(), first)
            if pattern.fullmatch(line)]


def _goal_locations(text: str, provenance: str, items: list[dict]) -> list[SourceLocation]:
    # parse_subject has already validated this section and the ordered items.
    # Use its own heading patterns, including its whitespace trimming, solely
    # to recover their original source offsets.
    headings = list(SECTION.finditer(text))
    index = next(i for i, match in enumerate(headings)
                 if match.group(1).strip() == "Aspirations")
    start = headings[index].end()
    end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
    raw = text[start:end]
    start += len(raw) - len(raw.lstrip())
    marks = CHARACTERISTIC.finditer(raw.strip())
    anchors = markdown_heading_anchors(text)
    locations = []
    for item, mark in zip(items, marks, strict=True):
        matches = [anchor for level, title, anchor in anchors
                   if level == 3 and title == item["title"]]
        locations.append(SourceLocation(provenance, _line(text, start + mark.start()),
                                        matches[0] if len(matches) == 1 else None))
    return locations


def _collect_delivery(root: Path) -> tuple[
    tuple[Record, ...], tuple[_Relationship, ...], tuple[_RecordRef, ...]
]:
    """Collect only canonical, authored records and validated links.

    Read-only: draft release issue pulls are *not* proof of release membership.
    No unlabeled GitHub API result is silently given a relationship.
    """
    root = Path(root)
    if not root.is_dir():
        raise RelationshipError(f"delivery root is not an existing directory: {root}")
    # A real (possibly partial) authored tree needs at least one canonical
    # source area; an unrelated existing directory is not a valid empty graph.
    if not any((root / name).is_dir() for name in (VISION, PROJECTS, RELEASES, GAPS)):
        raise RelationshipError(
            f"delivery root contains no canonical {VISION}/, {PROJECTS}/, or {RELEASES}/ "
            f"directories: {root}")
    canonical_root = root.resolve()

    # An empty symlinked source area may contain no files for the per-file
    # containment check to examine; refuse escaped and dangling directories.
    for source_name in (VISION, f"{VISION}/pillars", f"{VISION}/principles",
                        GAPS, PROJECTS, RELEASES):
        source_area = root / source_name
        if source_area.is_symlink():
            if not source_area.is_dir():
                raise RelationshipError(
                    f"{source_name}: source directory symlink has no directory target")
            if not source_area.resolve().is_relative_to(canonical_root):
                raise RelationshipError(
                    f"{source_name}: source directory resolves outside delivery root")

    def require_authored_source(path: Path) -> None:
        # Authored facts may be aliased within this tree but not loaded from
        # an external symlink destination masquerading as a canonical path.
        if not path.resolve().is_relative_to(canonical_root):
            raise RelationshipError(
                f"{path.relative_to(root).as_posix()}: "
                "authored source resolves outside delivery root")

    records: list[Record] = []
    links: list[_Relationship] = []
    enablers: list[_RecordRef] = []
    seen_issues: set[_RecordRef] = set()
    gap_sources: dict[str, Path] = {}

    # The existing subject reader owns goal parsing, including stable slug IDs.
    for directory, kind in (("pillars", "pillar"), ("principles", "principle")):
        for path in sorted((root / VISION / directory).glob("*.md")):
            require_authored_source(path)
            text = path.read_text(encoding="utf-8")
            subject = parse_subject(text, path.as_posix())
            items = subject.get("goals", subject.get("characteristics", ()))
            provenance = path.relative_to(root).as_posix()
            for item, location in zip(items, _goal_locations(text, provenance, items), strict=True):
                ref = RecordRef("goal", f"{kind}:{path.stem}/{item['id']}")
                records.append(Record(ref, location, title=item["title"]))

    # The existing gap parser validates the *actual* subject and heading,
    # and determines the unique primary aspiration.
    for path in sorted((root / GAPS).glob("*.md")):
        require_authored_source(path)
        matched = GAP_FILE.fullmatch(path.name)
        if not matched:
            raise RelationshipError(f"{path}: gap filename lacks stable ID")
        text = path.read_text(encoding="utf-8")
        gap = RecordRef("gap", matched.group(1))
        provenance = path.relative_to(root).as_posix()
        # Mirror the canonical gap-structure title contract before emitting
        # any edge; a CA-001 filename cannot author a CA-002 relationship.
        required_heading = f"# {gap.id} —"
        if not text.startswith(required_heading):
            heading = text.splitlines()[0] if text else "<empty>"
            raise RelationshipError(
                f"{provenance} ({gap}): heading {heading!r} must start "
                f"{required_heading!r} to match the canonical gap filename")
        previous = gap_sources.get(gap.id)
        if previous is not None:
            raise RelationshipError(
                f"{gap}: duplicate authored sources "
                f"{previous.relative_to(root).as_posix()} and {provenance}")
        gap_sources[gap.id] = path
        records.append(Record(gap, SourceLocation(provenance, 1)))
        parse_goals = getattr(goal_links, "parse_gap_goals", None)
        if parse_goals is None:
            parse_goals = goal_links.parse_gap_aspirations  # Pending PR #1059
        try:
            metadata = gap_metadata(text)
            aspirations, primary = parse_goals(metadata, root / VISION)
        except ValueError as exc:
            raise RelationshipError(f"{provenance} ({gap}): {exc}") from exc
        metadata_line = next(i for i, line in enumerate(text.splitlines(), 1)
                             if line == metadata)
        for goal_id in aspirations:
            links.append(Relationship(
                gap, "measures", RecordRef("goal", goal_id),
                "primary" if goal_id == primary else "supporting",
                provenance, metadata_line))

    # Plan number is stable even when the folder's title changes.
    # Its own plan.md owns the gap relationship and enabler exception.
    project_folders: dict[str, str] = {}
    for path in sorted((root / PROJECTS).glob("*/plan.md")):
        if not PLAN_FOLDER.fullmatch(path.parent.name):
            continue  # Existing catalog-path check owns malformed folder names.
        require_authored_source(path)
        project = RecordRef("project", project_number(path))
        provenance = path.relative_to(root).as_posix()
        first_folder = project_folders.get(project.id)
        if first_folder is not None:
            raise RelationshipError(
                f"{provenance} ({project}): duplicate project number {project.id}: "
                f"{PROJECTS}/{first_folder}/plan.md and {provenance}")
        project_folders[project.id] = path.parent.name
        plan_text = path.read_text(encoding="utf-8")
        try:
            declared_links = plan_gap_links(plan_text)
        except ValueError as exc:
            raise RelationshipError(f"{provenance} ({project}): {exc}") from exc
        # The validated Vision declaration exists even in a partial fixture
        # that has no title. Prefer the actual H1 when one is present.
        declaration = (VISION_GAPS if declared_links else VISION_ROLE).search(plan_text)
        heading = re.search(r"^# .+$", plan_text, re.M)
        records.append(Record(project, SourceLocation(
            provenance, _line(plan_text, (heading or declaration).start()))))
        if not declared_links:
            enablers.append(project)
        else:
            # The canonical project parser owns relation role and raw link.
            # Validate the authored target, not just its numeric gap ID.
            for gap_id, role, href in declared_links:
                target = (path.parent / href).resolve()
                canonical = gap_sources.get(gap_id)
                if canonical is None:
                    raise RelationshipError(
                        f"{provenance} ({project}): unknown gap:{gap_id} "
                        f"linked as {href!r}")
                canonical_path = canonical.relative_to(root).as_posix()
                if not target.is_file():
                    raise RelationshipError(
                        f"{provenance} ({project}): gap:{gap_id} link {href!r} "
                        f"does not exist; canonical source is {canonical_path}")
                if target != canonical.resolve():
                    raise RelationshipError(
                        f"{provenance} ({project}): gap:{gap_id} link {href!r} "
                        f"does not name canonical source {canonical_path}")
            # Locate the already parsed links using the canonical reader's
            # match spans, including any leading whitespace in its value.
            positions = GAP_LINK.finditer(declaration.group(1))
            for (gap_id, role, _), match in zip(declared_links, positions, strict=True):
                line = _line(plan_text, declaration.start(1) + match.start())
                links.append(Relationship(
                    project, "addresses", RecordRef("gap", gap_id),
                    role, provenance, line))

    # A release explicitly includes projects; a project marked done doesn't
    # imply a release. Draft issue snapshots are deliberately *not* proof.
    for path in sorted((root / RELEASES).glob("*.md")):
        if not re.fullmatch(RELEASE_ID, path.stem):
            continue
        require_authored_source(path)
        provenance = path.relative_to(root).as_posix()
        release = RecordRef("release", path.stem)
        try:
            text = path.read_text(encoding="utf-8")
            brief = release_brief(text, root=root)
        except ValueError as exc:
            raise RelationshipError(f"{provenance} ({release}): {exc}") from exc
        if brief["number"] != path.stem or brief["title_number"] != path.stem:
            raise RelationshipError(
                f"{provenance} ({release}): heading "
                f"'# Release {brief['title_number'] or '<missing>'}' and "
                f"**Release:** {brief['number'] or '<missing>'} must match "
                f"Release {path.stem} from the filename")
        # The strict reader accepted one matching release title and field.
        heading = RELEASE_TITLE.search(text)
        records.append(Record(
            release, SourceLocation(provenance, _line(text, heading.start())),
            title=brief["title"], status=brief["state"]))
        membership_lines = _section_lines(text, "Included plans", RELEASE_PLAN_LINE)
        for membership, line in zip(brief["plans"], membership_lines, strict=True):
            number, folder = membership["number"], membership["folder"]
            if project_folders.get(number) != folder:
                raise RelationshipError(
                    f"{provenance}: Plan {number} names unknown folder {folder}")
            links.append(Relationship(
                release, "includes", RecordRef("project", number),
                "included", provenance, line))
        if brief["issues_frozen"]:
            issue_lines = _section_lines(text, "Issues", issue_row_pattern(root))
            for row, line in zip(brief["issues"], issue_lines, strict=True):
                issue = RecordRef("issue", str(row["number"]))
                if issue not in seen_issues:
                    records.append(Record(issue, SourceLocation(provenance, line)))
                    seen_issues.add(issue)
                links.append(Relationship(
                    issue, "listed-in", release, "frozen", provenance, line))

    return tuple(records), tuple(links), tuple(enablers)


def load_dev_records(workspace: Workspace) -> RecordBatch:
    """Registered Otto loader: one batch, no second registry or implicit edges."""
    records, links, _ = _collect_delivery(workspace.root)
    return RecordBatch(records, tuple(
        RelationshipRow(edge.source, edge.kind, edge.target, edge.role,
                        edge.source_path, edge.source_line)
        for edge in links))


def load_dev_pipeline(name: str) -> Pipeline:
    """Read a Dev pipeline from this code checkout, including for partial data roots."""
    if name not in ("delivery", "issue"):
        raise ValueError(f"unknown Dev pipeline {name!r}")
    settings = get_workspace()
    relative = (settings.relative_path("pipelines") / f"{name}.toml").as_posix()
    return load_pipeline(settings.root / relative, _SCHEMA, display_path=relative)


def register_dev_checks(workspace: Workspace) -> tuple[Check, ...]:
    """Add Dev domain policy to Otto's fixed generic checks.

    The legacy CLI retains checks.REGISTRY, including its ordering, triggers,
    IDs and presentation. This factory is only for Otto's strict workspace
    assembly; it never replaces or disables a generic check.
    """
    import checks

    record_ids = {
        "plan-catalog", "unique-project-numbers", "release-documents",
        "active-plans-in-releases", "strategy-consistency", "catalog-paths",
        "gap-structure", "plan-files", "subjects", "canonical-principles",
        "public-vision-content",
    }
    record_checks = tuple(entry for entry in checks.REGISTRY if entry.id in record_ids)

    def record_contracts(context):
        return [message for entry in record_checks for message in entry.run(context)]

    # Reuse the canonical delivery predicate: its collector validates the
    # explicit Vision role/gaps grammar and its configured graph enforces
    # EnablerRule (ordinary primary, enabler exclusion and existing identity).
    # Do not infer exemptions from a lack of edges or copy the graph rules.
    local = (
        Check("dev-record-contracts", "always", "Validate Dev authored record contracts",
              record_contracts),
        Check("dev-project-addresses", "always", "Validate Dev project addresses and enablers",
              checks._project_delivery),
    )

    # Otto already checks anchors and generated views. Their legacy-only
    # scope, trigger and diagnostic policy remain in the Dev registry.
    # Dev mandatory Markdown sources and new-pack planning shape have
    # additional domain rules beyond Otto's generic link/template checks.
    legacy_only = {"project-delivery", "link-anchors", "generated-views"}
    domain_names = {
        "markdown-links": "dev-mandatory-markdown-links",
        "pack-shape": "dev-new-pack-shape",
    }
    return local + tuple(
        Check(domain_names.get(entry.id, f"dev-{entry.id}"),
              entry.trigger, entry.description, entry.run)
        for entry in checks.REGISTRY
        if entry.id not in record_ids and entry.id not in legacy_only
    )


def register_dev_views(workspace: Workspace):
    """Expose the same Dev declarations and preflight to Otto's view engine."""
    import views

    return views.views_for(workspace.root)


# Workflow transition declarations. The runner and bound record effects belong
# to Otto. A declaration's predicates only read the selected workspace.
_DEV_TASK_HEADER = ("Task / outcome", "Route", "Depends on", "Scope",
                    "Focused proof", "Progress")
_DEV_READY_ITEMS = (
    "no Pending markers", "accepted scope and sourced prior art",
    "approach, challenge and completion evidence",
    "agreed review budget and zero-used review rows",
    "task inventory and focused proofs", "Run start or Accountable",
)
_DEV_READY_LINE = re.compile(r"(?m)^\*\*Readiness:\*\* [^\r\n]*\n?")
_DEV_PENDING = re.compile(
    r"(?mi)^(?:[-*]\s+)?(?:\*\*[^*\n]+:\*\*\s*)?\*{0,2}Pending\b")
_DEV_REVIEW = re.compile(r"(?:RS\d+[a-z]?|R)")
_DEV_MAXIMUM = re.compile(r"\bat most (\d+|one|two|three|four|five)\b", re.I)
_DEV_USED = re.compile(r"\brounds used:\s*(\d+)\s*of\s*(\d+)\b", re.I)


def _dev_read(workspace, path):
    """Read an authored relative file, refusing aliases out of or in the tree."""
    relative = Path(path)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"unsafe workspace path: {relative}")
    target = workspace.root
    for part in relative.parts:
        target = target / part
        if target.is_symlink():
            raise ValueError(f"workspace path traverses a symlink: {relative}")
    return target.read_text(encoding="utf-8")


def _dev_relative(workspace, key):
    return workspace.paths[key].relative_to(workspace.root)


def _dev_project_folders(workspace):
    root = workspace.root / _dev_relative(workspace, "projects")
    if root.is_symlink() or not root.is_dir():
        raise ValueError("projects root must be a normal workspace directory")
    return tuple(sorted(p.name for p in root.iterdir()
                        if PLAN_FOLDER.fullmatch(p.name)
                        and (p.is_dir() or p.is_symlink())))


def _dev_project(workspace, selector):
    """Accept an exact folder or its numeric identity, never an arbitrary path."""
    names = _dev_project_folders(workspace)
    if re.fullmatch(r"[0-9]+", selector):
        matches = [name for name in names
                   if int(name.split("-", 1)[0]) == int(selector)]
    else:
        matches = [name for name in names if name == selector]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one project for {selector!r}")
    path = _dev_relative(workspace, "projects") / matches[0]
    _dev_read(workspace, path / "plan.md")
    return path


def _dev_field(text, name):
    hits = re.findall(r"(?m)^(?:[-*] )?\*\*" + re.escape(name)
                      + r":\*\*[ \t]*([^\r\n]*)", text)
    if len(hits) != 1:
        return None
    return hits[0].strip()


def _dev_replace_field(text, name, value):
    pattern = r"(?m)^(\*\*" + re.escape(name) + r":\*\*)[^\r\n]*"
    result, count = re.subn(pattern, lambda hit: hit[1] + " " + value, text)
    if count != 1:
        raise ValueError(f"expected one {name} field")
    return result


def _dev_rows(text):
    from otto.templates import read_task_rows

    rows = read_task_rows(text, _DEV_TASK_HEADER)
    if any(not row.well_formed or not row.task_id for row in rows):
        raise ValueError("task table contains a malformed row")
    if len({row.task_id for row in rows}) != len(rows):
        raise ValueError("task table contains duplicate IDs")
    return rows


def _dev_maximum(row):
    hit = _DEV_MAXIMUM.search(row.outcome)
    if hit is None:
        raise ValueError(f"{row.task_id}: state 'at most N rounds' in the review row")
    word = hit[1].casefold()
    return int(word) if word.isdigit() else (
        "zero", "one", "two", "three", "four", "five").index(word)


def _dev_review_budget(inputs, rows):
    """Readiness is stricter than the active-plan historical review check."""
    errors = []
    rounds = _dev_field(inputs, "Review rounds")
    if (not rounds or _DEV_PENDING.search("**Review rounds:** " + rounds)
            or re.search(r"\b(?:recommend(?:ed|ation)?|awaiting|not agreed|Next:)\b",
                         rounds, re.I)):
        errors.append("Review rounds: record the owner's or delegated Lead's agreed budget")
    maxima = {}
    for row in rows:
        if not _DEV_REVIEW.fullmatch(row.task_id):
            continue
        try:
            maximum = _dev_maximum(row)
            maxima[row.task_id] = maximum
            used = _DEV_USED.search(row.progress)
            if not used or tuple(map(int, used.groups())) != (0, maximum):
                errors.append(f"{row.task_id}: write rounds used: 0 of {maximum}")
        except ValueError as exc:
            errors.append(str(exc))
    if rounds and not errors:
        if maxima:
            for task, maximum in maxima.items():
                if not re.search(r"\b" + re.escape(task)
                                 + r"\b[^;,.]*\b" + str(maximum) + r"\b", rounds, re.I):
                    errors.append(f"Review rounds: name {task}'s agreed maximum {maximum}")
        elif not re.search(r"\b(?:zero|none|0)\b", rounds, re.I):
            errors.append("Review rounds: no review rows; agree zero rounds")
    return errors


def _dev_readiness(workspace, args):
    from check_project_planning import validate_pack
    from checks import run_start_record_errors
    from records import project_fields

    path = _dev_project(workspace, args.plan)
    plan = _dev_read(workspace, path / "plan.md")
    inputs = _dev_read(workspace, path / "inputs.md")
    tasks = _dev_read(workspace, path / "tasks.md")
    errors = []
    for name, body in (("plan.md", plan), ("inputs.md", inputs), ("tasks.md", tasks)):
        if _DEV_PENDING.search(body):
            errors.append(f"{name}: resolve every Pending marker before readiness")
    if project_fields(plan)["Status"] != "queued":
        errors.append("Status must be queued; readiness is not a lifecycle state")
    errors.extend(validate_pack(path.as_posix(), inputs))
    if not (_dev_field(inputs, "Scope decision") or "").startswith("Accepted"):
        errors.append("Scope decision: record the traceable accepted owner choice")
    rows = _dev_rows(tasks)
    errors.extend(_dev_review_budget(inputs, rows))
    if not re.search(r"\*\*Test inventory:\*\*\s*\S", tasks):
        errors.append("Test inventory: list the existing affected tests")
    if not rows:
        errors.append("Task table: write bounded cards and their focused proofs")
    for row in rows:
        if (not row.outcome or not row.scope or not row.route or not row.proof
                or row.proof.casefold() in {"—", "-", "tbd", "pending"}):
            errors.append(f"{row.task_id}: supply outcome, route, scope and focused proof")
        if _DEV_PENDING.search(re.sub(r"^\[ \]\s*", "", row.progress)):
            errors.append(f"{row.task_id}: resolve the Pending marker")
    run_start = _dev_field(inputs, "Run start")
    accountable = _dev_field(inputs, "Accountable") or _dev_field(plan, "Accountable")
    if run_start:
        errors.extend(run_start_record_errors(
            workspace.root, (path / "inputs.md").as_posix(), inputs,
            require_authorized=True))
    elif not accountable or re.fullmatch(r"(?:unassigned|pending|tbd|none|—|-)",
                                         accountable, re.I):
        errors.append("Run start or Accountable: record the authorized session")
    return errors


def _dev_readiness_digest(workspace, path):
    import hashlib

    digest = hashlib.sha256()
    for name in ("plan.md", "inputs.md", "tasks.md"):
        body = _dev_read(workspace, path / name)
        if name == "inputs.md":
            body = _DEV_READY_LINE.sub("", body)
        digest.update(name.encode("utf-8") + b"\0" + body.encode("utf-8") + b"\0")
    return digest.hexdigest()


def _dev_ready_effects(workspace, args):
    from datetime import date
    from otto.effects import record_from_template

    path = _dev_project(workspace, args.plan)
    target = path / "inputs.md"
    old = _dev_read(workspace, target)
    digest = _dev_readiness_digest(workspace, path)
    existing = _DEV_READY_LINE.findall(old)
    if len(existing) > 1:
        raise ValueError("inputs.md: duplicate Readiness record")
    checklist = "; ".join("[x] " + item for item in _DEV_READY_ITEMS)
    suffix = f" — {checklist}; sources sha256:{digest}\n"
    if existing and existing[0].endswith(suffix):
        return ()
    line = f"**Readiness:** {date.today().isoformat()}{suffix}"
    if existing:
        desired = _DEV_READY_LINE.sub(lambda _: line, old)
    else:
        anchor = re.search(r"(?m)^## Owner decisions\s*$", old)
        if not anchor:
            raise ValueError("inputs.md: missing Owner decisions heading")
        # Insert a single record line; its removal restores the source bytes,
        # so the fingerprint remains stable after applying this effect.
        desired = old[:anchor.start()] + line + old[anchor.start():]
    return (record_from_template(workspace.root, target, desired, previous=old),)


def _dev_new_records(workspace, slug):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("slug must be lowercase words joined by hyphens")
    title = slug.replace("-", " ").title()
    templates = _dev_relative(workspace, "templates")
    records = {name: _dev_read(workspace, templates / name)
               for name in ("plan.md", "inputs.md", "tasks.md")}
    plan = records["plan.md"].replace("# <Project name>", "# " + title, 1)
    for name, value in (
        ("Project", title), ("Goal", "Pending — define the creator outcome"),
        ("Status", "queued"), ("Owner", "Unassigned"), ("Estimate", "TBD"),
        ("Waiting on", "Pending — agree scope and readiness"),
    ):
        plan = _dev_replace_field(plan, name, value)
    # A scaffold must not assert the template's example gap is real prior art.
    plan = _dev_replace_field(
        plan, "Vision gaps", "Pending — select the actual gap or record an enabler reason")
    records["plan.md"] = plan
    for name in ("inputs.md", "tasks.md"):
        records[name] = records[name].replace("<project name>", title, 1)
    return records


def _dev_new_target(workspace, slug):
    records = _dev_new_records(workspace, slug)
    folders = _dev_project_folders(workspace)
    numbers = [int(folder.split("-", 1)[0]) for folder in folders]
    if len(set(numbers)) != len(numbers):
        raise ValueError("duplicate project numbers; resolve before allocating a project")
    matches = [folder for folder in folders if folder.split("-", 1)[1] == slug]
    if len(matches) > 1:
        raise ValueError("slug already belongs to more than one project")
    name = matches[0] if matches else f"{max(numbers, default=0) + 1:02d}-{slug}"
    path = _dev_relative(workspace, "projects") / name
    # Retrying the identical scaffold or a partially applied creation is safe;
    # claiming an existing edited plan with the same slug is not.
    if matches:
        directory = workspace.root / path
        if directory.is_symlink() or any(child.name not in records for child in directory.iterdir()):
            raise ValueError(f"slug already in use: {name}")
        for filename, body in records.items():
            target = directory / filename
            if target.is_symlink() or (target.exists()
                    and _dev_read(workspace, path / filename) != body):
                raise ValueError(f"slug already in use: {name}")
    return path, records


def _dev_slug_free(workspace, args):
    _dev_new_target(workspace, args.slug)
    return []


def _dev_catalog_effect(workspace, path, plan):
    from tempfile import TemporaryDirectory
    from otto.effects import record_from_template
    import views

    projects = _dev_relative(workspace, "projects")
    target = projects / "index.md"
    previous = _dev_read(workspace, target)
    view = next(item for item in views.VIEWS if item.name == "plan-catalog")
    # Render the existing declared view against the projected state, so
    # dry-run and preflight need not write the actual project or catalog.
    with TemporaryDirectory() as directory:
        scratch = Path(directory)
        for folder in _dev_project_folders(workspace):
            relative = projects / folder / "plan.md"
            if relative == path / "plan.md":
                continue
            destination = scratch / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(_dev_read(workspace, relative), encoding="utf-8")
        for relative, body in ((path / "plan.md", plan), (target, previous)):
            destination = scratch / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(body, encoding="utf-8")
        priority = projects / "priority.md"
        if (workspace.root / priority).exists():
            (scratch / priority).write_text(_dev_read(workspace, priority), encoding="utf-8")
        desired = views.expected(view, scratch)
    return record_from_template(workspace.root, target, desired, previous=previous)


def _dev_new_effects(workspace, args):
    from otto.effects import record_from_template

    path, records = _dev_new_target(workspace, args.slug)
    return tuple(record_from_template(workspace.root, path / filename, body)
                 for filename, body in records.items()) + (
        _dev_catalog_effect(workspace, path, records["plan.md"]),)


def _dev_plan_args(parser):
    parser.add_argument("plan", help="plan number or exact project folder")


def _dev_new_args(parser):
    parser.add_argument("slug", help="lowercase hyphenated project slug")


# Each row is a declaration, not a workflow interpreter. Keep names tokenized
# for Otto's registry; the Dev CLI presents the two-word verbs in WF-4.
_DEV_TRANSITIONS = (
    ("plan-new", "Create a queued draft from the three project templates",
     _dev_new_args, (("slug-free", _dev_slug_free),), _dev_new_effects),
    ("plan-ready", "Record the dated planning Readiness checklist",
     _dev_plan_args, (("readiness", _dev_readiness),), _dev_ready_effects),
)


def register_dev_transitions(workspace: Workspace):
    """Expose the Dev transition declarations to Otto's guard-first runner."""
    from otto.transitions import Guard, Transition

    return tuple(Transition(name, description, arguments,
                            tuple(Guard(rule, predicate) for rule, predicate in guards),
                            effects)
                 for name, description, arguments, guards, effects in _DEV_TRANSITIONS)
