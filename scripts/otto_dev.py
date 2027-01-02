"""Dev's canonical authored records and line-addressed relationship adapter.

The domain readers still own interpretation. Location helpers locate accepted
declarations; they neither validate new fields nor introduce new edges.
"""
from __future__ import annotations

import re
import sys
import threading
from functools import cache
from datetime import datetime, timezone
from pathlib import Path
from types import MappingProxyType, SimpleNamespace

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

# Adapter readers are imported as modules and their declaration-derived names
# read lazily, so importing this adapter performs no config load. Otto binds
# the workspace it already validated in each entrypoint below.
import dispatch_guard
import gap_relationships as goal_links
import landing_scope
import project_contract
import records as dev_records
import relationships
from gap_relationships import gap_metadata
from project_contract import VISION_GAPS, VISION_ROLE, plan_gap_links, project_number
from records import is_lane_brief, issue_row_pattern, lane_brief, release_brief
from workspace import CheckedPattern, bind_workspace, get_workspace
from relationships import RecordRef, Relationship, RelationshipError
from vision_subject import CHARACTERISTIC, SECTION, parse_subject


@cache
def _gap_file() -> CheckedPattern:
    """The gap-filename reader, resolved from the declaration on first use."""
    return CheckedPattern(r"^([^/\s-]+-\d+)-[a-z0-9-]+\.md$", {1: dev_records.GAP_ID})


def __getattr__(name: str):
    """Expose the gap-filename reader lazily, so importing this module loads no config."""
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if name == "GAP_FILE":
        return _gap_file()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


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


#: The bold header fields each record's authoritative Markdown writes. A kind
#: exposes exactly the fields its own header authors, so `otto pulse` reads the
#: board, status, owner and wait from the authored record and never a guess.
_PROJECT_FIELDS = ("Project", "Goal", "Status", "Owner", "Estimate", "Waiting on")
_RELEASE_FIELDS = ("Release", "State", "Kind", "Release lead", "Opened")
_LANE_FIELDS = ("Lane", "Releases", "State", "Go", "Orchestrator", "Reviewer", "Board")
#: The first backticked role or login a header names, so a prose lead line still
#: yields one addressable owner (`release-19-lead`) rather than a paragraph.
_ROLE_TOKEN = re.compile(r"`([\w.-]+)`")


def _header_region(text: str) -> str:
    """The record's header block: everything before the first level-2 heading."""
    return re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]


def _header_fields(text: str, names: tuple[str, ...], provenance: str
                   ) -> tuple[dict[str, str], dict[str, SourceLocation]]:
    """The bold header fields ``names`` writes, with their authored line numbers.

    A field the header does not write is left out, so a partial record stays
    loadable and the domain checks keep owning its missing-field diagnostic. A
    duplicated field keeps its first occurrence, as the canonical readers do.
    """
    fields: dict[str, str] = {}
    locations: dict[str, SourceLocation] = {}
    for index, line in enumerate(_header_region(text).splitlines(), 1):
        match = re.fullmatch(r"\*\*(.+?):\*\*[ \t]*(.*)", line)
        if match is None or match.group(1) not in names or match.group(1) in fields:
            continue
        fields[match.group(1)] = match.group(2).strip()
        locations[match.group(1)] = SourceLocation(provenance, index)
    return fields, locations


def _responsible(value: str | None) -> str | None:
    """The role or login a header names, else its whole prose value."""
    if not value:
        return value
    match = _ROLE_TOKEN.search(value)
    return match.group(1) if match else value


def _release_lead_board(text: str, provenance: str
                        ) -> tuple[str | None, SourceLocation | None]:
    """A release brief's own Lead board, from the ``## Lanes`` table's Lead row.

    The release Lead row is the one authored place that names the board its Lead
    keeps, so the record carries that release's board alone; a row that has not
    opened one (`not opened`) names none, and a release with no ``## Lanes``
    table declares no board at all.
    """
    heading = re.search(r"^## Lanes\s*$", text, re.M)
    if heading is None:
        return None, None
    raw = section_after_match(text, heading, boundary=r"^## ", flags=re.M)
    first = _line(text, heading.end() + len(raw) - len(raw.lstrip()))
    header: list[str] = []
    for offset, line in enumerate(raw.strip().splitlines()):
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not header:
            header = cells
            continue
        if len(cells) != len(header) or all(re.fullmatch(r"[-: ]*", cell) for cell in cells):
            continue
        row = dict(zip(header, cells))
        if row.get("Lane") == "Lead" and re.search(r"#\d+", row.get("Board", "")):
            return row["Board"], SourceLocation(provenance, first + offset)
    return None, None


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
    if not any((root / name).is_dir() for name in (dev_records.VISION, dev_records.PROJECTS, dev_records.RELEASES, dev_records.GAPS)):
        raise RelationshipError(
            f"delivery root contains no canonical {dev_records.VISION}/, {dev_records.PROJECTS}/, or {dev_records.RELEASES}/ "
            f"directories: {root}")
    canonical_root = root.resolve()

    # An empty symlinked source area may contain no files for the per-file
    # containment check to examine; refuse escaped and dangling directories.
    for source_name in (dev_records.VISION, f"{dev_records.VISION}/pillars", f"{dev_records.VISION}/principles",
                        dev_records.GAPS, dev_records.PROJECTS, dev_records.RELEASES):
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
        for path in sorted((root / dev_records.VISION / directory).glob("*.md")):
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
    for path in sorted((root / dev_records.GAPS).glob("*.md")):
        require_authored_source(path)
        matched = _gap_file().fullmatch(path.name)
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
            aspirations, primary = parse_goals(metadata, root / dev_records.VISION)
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
    for path in sorted((root / dev_records.PROJECTS).glob("*/plan.md")):
        if not project_contract.PLAN_FOLDER.fullmatch(path.parent.name):
            continue  # Existing catalog-path check owns malformed folder names.
        require_authored_source(path)
        project = RecordRef("project", project_number(path))
        provenance = path.relative_to(root).as_posix()
        first_folder = project_folders.get(project.id)
        if first_folder is not None:
            raise RelationshipError(
                f"{provenance} ({project}): duplicate project number {project.id}: "
                f"{dev_records.PROJECTS}/{first_folder}/plan.md and {provenance}")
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
        # Expose the plan's own header fields so `otto pulse` reads its status,
        # owner and wait from the authored record, never a guess.
        fields, field_locations = _header_fields(plan_text, _PROJECT_FIELDS, provenance)
        records.append(Record(project, SourceLocation(
            provenance, _line(plan_text, (heading or declaration).start())),
            fields=fields, field_locations=field_locations))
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
            positions = project_contract.GAP_LINK.finditer(declaration.group(1))
            for (gap_id, role, _), match in zip(declared_links, positions, strict=True):
                line = _line(plan_text, declaration.start(1) + match.start())
                links.append(Relationship(
                    project, "addresses", RecordRef("gap", gap_id),
                    role, provenance, line))

    # A release explicitly includes projects; a project marked done doesn't
    # imply a release. Draft issue snapshots are deliberately *not* proof.
    for path in sorted((root / dev_records.RELEASES).glob("*.md")):
        if not re.fullmatch(dev_records.RELEASE_ID, path.stem):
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
        heading = dev_records.RELEASE_TITLE.search(text)
        # Otto's delivery guards read an opened Draft release as the current one.
        state = brief["state"]
        if state == "Draft" and re.match(r"\d", brief["opened"] or ""):
            state = "Active"
        # The release's own header (Owner, Status) plus its ## Lanes Lead row
        # name the state and board `otto pulse` reads, so only a release that
        # opened a board declares one.
        fields, field_locations = _header_fields(text, _RELEASE_FIELDS, provenance)
        if (lead := _responsible(fields.get("Release lead"))):
            fields["Owner"], field_locations["Owner"] = lead, field_locations["Release lead"]
        heading_location = SourceLocation(provenance, _line(text, heading.start()))
        fields["Status"] = state
        field_locations["Status"] = field_locations.get("State", heading_location)
        board, board_location = _release_lead_board(text, provenance)
        if board:
            fields["Board"], field_locations["Board"] = board, board_location
        records.append(Record(
            release, SourceLocation(provenance, _line(text, heading.start())),
            title=brief["title"], status=state, fields=fields, field_locations=field_locations))
        membership_lines = _section_lines(text, "Included plans", dev_records.RELEASE_PLAN_LINE)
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

    # A lane is one lane brief: its **Releases:** header places it in releases
    # and its Plans and order table names its projects. The lane-briefs check
    # owns the brief's shape, so a brief naming no known release or plan is left out.
    release_states = {record.ref: record.status for record in records if record.ref.kind == "release"}
    numbers = {folder: number for number, folder in project_folders.items()}
    for path in sorted((root / dev_records.RELEASES).glob("*/briefs/*.md")):
        require_authored_source(path)
        text = path.read_text(encoding="utf-8")
        if not is_lane_brief(text):
            continue
        provenance = path.relative_to(root).as_posix()
        brief = lane_brief(text, provenance)
        releases = [ref for number in dict.fromkeys(brief["releases"])
                    if (ref := RecordRef("release", str(number))) in release_states]
        folders = dict.fromkeys(
            matched.group(1) for row in brief["plans"]
            if row["path"] and (matched := dev_records.LANE_PLAN_FILE.fullmatch(row["path"]))
            and matched.group(1) in numbers)
        if not brief["lane"] or not releases or not folders:
            continue
        lane = RecordRef("lane", brief["lane"])
        # The brief's State holds while one of its releases is open. Once all have
        # shipped the lane is history; before any has opened it is only queued.
        # The lane-briefs check already proves a done lane's plans are finished.
        states = {release_states[ref] for ref in releases}
        status = ("closed" if brief["state"] == "done" else brief["state"] if "Active" in states
                  else "historical" if states == {"Released"} else "queued")
        # The lane brief's own header names its board, orchestrator and status;
        # exposing them lets `otto pulse` read the lane's coordination surface.
        fields, field_locations = _header_fields(text, _LANE_FIELDS, provenance)
        if (orchestrator := _responsible(fields.get("Orchestrator"))):
            fields["Owner"], field_locations["Owner"] = orchestrator, field_locations["Orchestrator"]
        lane_location = SourceLocation(provenance, _line(text, text.index("**Lane:**")))
        fields["Status"], field_locations["Status"] = status, field_locations.get("State", lane_location)
        records.append(Record(lane, lane_location, status=status, fields=fields,
                              field_locations=field_locations))
        releases_line = _line(text, text.index("**Releases:**"))
        links.extend(Relationship(release, "has-lane", lane, "delivery",
                                  provenance, releases_line) for release in releases)
        for folder in folders:
            row_line = _section_lines(text, "Plans and order", re.compile(
                r".*" + re.escape(f"{folder}/plan.md") + r".*"))[0]
            links.append(Relationship(
                lane, "includes-project", RecordRef("project", numbers[folder]),
                "included", provenance, row_line))

    return tuple(records), tuple(links), tuple(enablers)


def load_dev_records(workspace: Workspace) -> RecordBatch:
    """Registered Otto loader: one batch, no second registry or implicit edges."""
    # Reuse the declaration Otto already validated rather than re-reading
    # otto.toml, which would refuse a read-only catalogue skew Otto verified.
    bind_workspace(workspace)
    records, links, _ = _collect_delivery(workspace.root)
    # Otto validates every returned source location against the workspace's
    # discovered sources, which are snapshotted when the workspace is
    # loaded. A plan created after that snapshot (the test fixtures'
    # scratch plans) is collected above from its real authored file, so its
    # true location is valid but undiscovered. Refresh the discovered set
    # with the collected authored paths (already containment-checked by the
    # collector) before returning, so each location validates as itself.
    try:
        sources = workspace.sources
        refreshed = {name: set(paths) for name, paths in sources.items()}
        for record in records:
            refreshed.setdefault(record.ref.kind, set()).add(record.source.path)
        for edge in links:
            refreshed.setdefault(edge.source.kind, set()).add(edge.source_path)
        updated = MappingProxyType({
            name: tuple(sorted(set(paths) | refreshed.get(name, set())))
            for name, paths in refreshed.items()})
        if dict(updated) != dict(sources):
            object.__setattr__(workspace, "sources", updated)
    except Exception:
        pass  # A workspace without mutable discovered sources keeps its own.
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
    return load_pipeline(settings.root / relative, relationships._SCHEMA, display_path=relative)


def register_dev_checks(workspace: Workspace) -> tuple[Check, ...]:
    """Add Dev domain policy to Otto's fixed generic checks.

    The legacy CLI retains checks.REGISTRY, including its ordering, triggers,
    IDs and presentation. This factory is only for Otto's strict workspace
    assembly; it never replaces or disables a generic check.
    """
    bind_workspace(workspace)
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
    """Keep Dev-specific views; Otto owns equivalent built-in agent indexes."""
    bind_workspace(workspace)
    from otto import views as otto_views
    import views

    declared, preflight = views.views_for(workspace.root)
    registration = workspace.config.views
    # Match the built-in registry used by Otto's strict loader. It reports its
    # own preflight errors; retain every Dev preflight error as well.
    indexes, _ = otto_views.workstream_index_views(
        workspace.root, workspace.skill_config,
        marker_prefix=registration.marker_prefix if registration else None)
    builtins = {view.name: view for view in indexes}
    errors = list(preflight)
    retained = []
    claimed = set()
    for view in declared:
        builtin = builtins.get(view.name)
        if builtin is None:
            retained.append(view)
            continue
        if view.name in claimed:
            errors.append(f"view {view.name}: duplicate Dev agent-index declaration")
            continue
        claimed.add(view.name)
        # Compare declarations only: this runs on every workspace load, and a
        # render re-reads all guidance. `otto check` and Dev's generated-view
        # check each render their own against the same file, so divergent
        # output still fails there.
        fields = [field for field in ("target", "sources", "region", "marker")
                  if getattr(view, field) != getattr(builtin, field)]
        if fields:
            errors.append(f"view {view.name}: Otto agent-index declaration differs: "
                          + ", ".join(fields))
    return tuple(retained), errors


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
    r"(?mi)^[ \t]*(?:(?:#{1,6}|[-*+]|\d+[.)])[ \t]+)?"
    r"(?:\[[ xX]\][ \t]+)?(?:\*\*[^*\r\n]+:\*\*[ \t]*)?\*{0,2}Pending\b")
# A row carried from an earlier release keeps its release and plan prefix: R16-31-R, R16-31-RS1.
_DEV_REVIEW = re.compile(r"(?:R\d+-\d+-)?(?:RS\d+[a-z]?|R)")
_DEV_MAXIMUM = re.compile(r"\bat most (\d+|one|two|three|four|five)\b", re.I)
_DEV_USED = re.compile(r"\brounds used:\s*(\d+)\s*of\s*(\d+)\b", re.I)
# A Lead or Owner may close a review row with no round started: the Progress is ticked, states the
# round was `waived`, and cites the RULING or DECISION it rests on. Completion accepts exactly that
# citation and still refuses a bare `rounds used: 0 of N` cell, so a missing round is never silently
# allowed through (release-18-lead, 24 Dec 2026; Plan 135 R row, RULING R345.1).
_DEV_REVIEW_WAIVER = re.compile(
    r"\bwaived\b(?=[^|]*(?:\bRULING\b|\bDECISION\b|#\d+/\d+))", re.I)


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
                        if project_contract.PLAN_FOLDER.fullmatch(p.name)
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
    # The budget is usually in the task cell; some rows record it in Scope
    # ("Read-only. At most 1 round."). Either cell states it.
    hit = _DEV_MAXIMUM.search(row.outcome) or _DEV_MAXIMUM.search(row.scope)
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
    from otto.markdown import section_by_heading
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
    completion = section_by_heading(plan, "Completion", missing="none")
    if completion is None:
        errors.append("plan.md: Completion: missing '## Completion' section")
    else:
        content = re.sub(r"<!--.*?-->", "", completion, flags=re.S).strip()
        if not content:
            errors.append("plan.md: Completion: record observable completion evidence")
        else:
            template = _dev_read(workspace, _dev_relative(workspace, "templates") / "plan.md")
            prompt = section_by_heading(template, "Completion")
            if " ".join(content.split()) == " ".join(prompt.split()):
                errors.append("plan.md: Completion: replace the untouched template prompt")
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
        if any(re.search(r"(?i)\bPending\s*(?:[—–:-]|$)", value)
               for value in (row.outcome, row.route, row.scope, row.proof, row.progress)):
            errors.append(f"{row.task_id}: resolve the Pending marker")
        if (_DEV_PENDING.search(row.depends_on)
                or re.search(r"(?i)\bPending\s*(?:[—–:-]|$)", row.depends_on)):
            errors.append(f"{row.task_id}: Depends on: resolve the Pending marker")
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
            body = re.sub(r"(?m)^<!-- otto:plan:\d+:board-pending -->[^\n]*\n(?:\n)?", "", body)
            # The board link is an administrative record, not part of what readiness approved.
            body = re.sub(r"(?m)^- \*\*Board:\*\* https://github\.com/[^/\s]+/[^/\s]+/issues/[1-9]\d*\n(?:\n)?", "", body)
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



# Evidence-bound transitions. Session names are recorded identities, not
# authentication; a shared GitHub account cannot distinguish its sessions.
_DEV_BOARD_FIELDS = ("run", "message_id", "from", "from_session", "to",
                     "to_session", "type", "reply_to")
# The structured envelope and evidence fields retain their existing parsers.
# Ordinary board-document formats are data in the workspace's body template;
# adding one does not add a transition, effect, message type or Python branch.
_DEV_SUBMIT_TEMPLATE = "templates/submit-formats.json"
_DEV_FORMATS = {
    # agent/roles/orchestrator/codex-cloud-sessions.md#establish-the-mailbox
    "board": _DEV_BOARD_FIELDS,
    # agent/shared/workstreams/close-task.md#steps
    "ready-proof": ("repository", "branch", "SHA", "tests run", "claims left:"),
    # agent/roles/manager/review.md#the-reviewer-brief
    "verdict": ("outcome", "route", "scope", "depends on", "focused proof", "blocking"),
}
_DEV_SHA = re.compile(r"[0-9a-f]{40}")
_DEV_SESSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]*")
_DEV_HOLDER = re.compile(r"(?:^|\[ \]\s+|;\s*)holder:\s*([^\s;]+)")
# A row moved between releases keeps its move marker at the front of Progress
# (move-to-release.md), and the release pages read it there. Claim and close keep it:
#   Release 17 (owner, 2 Dec 2026; continue fresh) — [ ] not started
#   Release 17 (owner, 2 Dec 2026; continue fresh) — [ ] not started; holder: w
#   [x] Release 17 (owner, 2 Dec 2026; continue fresh) — merged <sha>; READY-PROOF …
# Semicolon-separated open notes are ordinary text ("; $0 CPU-only"). Brackets stay excluded so
# a later [x]/[~] cannot turn a recorded close back into an unclaimed card; holders are read above.
_DEV_CARRIED_OPEN = re.compile(r"(Release \d+ \([^()|]+\)) — \[ \][^|\[\]]*")
_DEV_CARRIED_CLOSED = re.compile(r"\[x\] (Release \d+ \([^()|]+\)) — ((?:merged|landed) .*)")
# A carried row may hold notes on earlier partial work instead of "[ ]" (Lead, 5 Dec):
#   Release 17 (owner, 2 Dec 2026; continue fresh) — partial trace; [run](url): 5 pass
_DEV_CARRIED_NOTE = re.compile(r"(Release \d+ \([^()|]+\)) — (?!\[[ x~]\])(?!.*\bholder:)(?!.*\[[x~]\])[^|]+")
# An open row may carry a note on earlier partial work, kept through the claim:
#   [ ] — staged-admission repair closed: Agent 6a4ff66c; full card open
#   [ ] unblocked by #2941; validate original publication evidence
# A note without the dash may not record a merge or a READY-PROOF.
# A recorded hold ("[ ] blocked: <reason>", agent/shared/pipeline.md; "[ ] waiting on X") is not open.
# A carried row keeps its move marker at the front, so the hold may follow it (Plan 125 EA-3b):
#   Release 18 (Lead, 6 Dec 2026; continue fresh) — [ ] waiting on the owner: …
_DEV_RECORDED_HOLD = re.compile(r"(?:Release \d+ \([^()|]+\) — )?\[ \] (blocked:|waiting on)\s*([^;]+)")
# A recorded hold may name the release the card waits on, the form a records PR writes when a
# re-claim deadline passed (87-I9: `[ ] waiting on Release 18: carried (…)`). The card's next step
# is in that release, so the row is carried: this release neither offers nor holds it, whatever a
# stale board RESERVATION still says (#3192 7608398747).
_DEV_WAITING_RELEASE = re.compile(r"\[ \] waiting on Release (\d+)\b")
# A recorded hold names the cards it waits on. Cross-plan ones are written `Plan 129 OCD-12` (the
# form a Depends cell uses) or `129/OCD-12` (the form a records PR's note uses, e.g. Plan 130's
# `[ ] waiting on 129/OCD-12 and exact product baseline`); a bare id is looked up in this plan's
# table (Plan 133 M9's `waiting on M7a and Lead/orchestrator scheduling`). A name whose first
# character is not a capital or a digit is prose, not a card (`Plan 36 design`).
_DEV_HOLD_PLAN_CARD = re.compile(r"\bPlan\s+(\d+)\s+([A-Z0-9][A-Za-z0-9.-]*)")
_DEV_HOLD_SLASH_CARD = re.compile(r"(?<![\w.-])(\d+)/([A-Z0-9][A-Za-z0-9.-]*)")
# A card id ends at whitespace, punctuation or line end: `AOT-2.` closes its sentence, while
# `AOT-25` is another card and `P1.1` keeps its own dot. `AOT-2` in `AOT-2.5` is not named.
_DEV_CARD_CONTINUES = re.compile(r"[\w-]|\.[\w-]")
_DEV_OPEN_NOTE = re.compile(
    r"\[ \] (?!blocked:|waiting on\b)(?:— |(?!.*\bmerged\b)(?!.*READY-PROOF))(?!.*\bholder:)(?!.*\[[x~]\])[^|]+")


def _dev_carried_marker(progress):
    match = (_DEV_CARRIED_OPEN.match(progress) or _DEV_CARRIED_CLOSED.fullmatch(progress)
             or _DEV_CARRIED_NOTE.fullmatch(progress))
    return match[1] if match else None
# The header line names repository, branch and SHA; the tests run and `claims left:` may follow on
# later lines, in any case. Claims left run to a blank line or the signature. A chat may name the
# card before the repository (`READY-PROOF TS-12 banodoco/astrid-app task/126/TS-12 <sha>`: Plan 126
# TS-12 on #3149, Plan 38 38-10 on #2693). A card id has no `/`, so it is never read as the
# repository; `_dev_worker_ready` checks it names the card accepted (`_DEV_READY_PROOF_CARD`).
# An attempt qualifier may follow the card (`EA-2a (second try)`, #3168 7570340183).
# The SHA may end its sentence (`<sha>. Contains …`, TS-12): the stop is not part of it. Claims left
# also end at the post's `acted on:` or `cursor:` line, which follow it in a chat's reply.
_DEV_READY_PROOF_CARD = re.compile(
    r"READY-PROOF\s+([A-Za-z0-9][A-Za-z0-9.-]*)(?:[ \t]+\([^()\n]+\))?[ \t]+[A-Za-z0-9_.-]+/")
_DEV_READY_PROOF = re.compile(
    r"(?ms)^READY-PROOF\s+(?:[A-Za-z0-9][A-Za-z0-9.-]*(?:[ \t]+\([^()\n]+\))?[ \t]+)?"
    r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)\s+"
    r"(\S+)\s+([0-9a-f]{40})[.,;:]?\s+(.+?)\s+(?i:claims left):[ \t]*(?:\n[ \t]*)?"
    r"(\S[^\n]*(?:\n(?![ \t]*(?:\n|Signed:|(?i:acted on|cursor):))[^\n]*)*)")
# Claims left written on the label's own line are that line: a line under it explains them
# (TS-12: `claims left: screenshot` then `Screenshot owned by TS-19 per card.`, #3149 7505312617).
_DEV_READY_PROOF_ONE_LINE = re.compile(
    _DEV_READY_PROOF.pattern.split(r"(?i:claims left)")[0] + r"(?i:claims left):[ \t]*(\S[^\n]*)")
_DEV_COMMENT_LINK = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/issues/"
    r"([1-9]\d*)#issuecomment-([1-9]\d*)")
_DEV_PR_LINK = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/pull/([1-9]\d*)")
_DEV_REVIEW_STARTED = re.compile(
    r"reviewer: ([^\s;]+); repository: ([^\s;]+); "
    r"reviewed: ([0-9a-f]{40})\.\.\.([0-9a-f]{40})")
_DEV_REVIEW_RECORD = re.compile(
    r"\[x\]\s+rounds used:\s*\d+\s*of\s*\d+; reviewer: ([^\s;]+); "
    r"(.+?); verdict: (ACCEPT|HOLD) (https://github\.com/[^\s;,)<]+)"
    r"(?:; findings: ([A-Za-z0-9.,-]+))?")
_DEV_FINDING_RANGE = re.compile(r"^([A-Za-z][A-Za-z0-9-]*)\.(\d+)\.\.\1\.(\d+)$")
_DEV_FINDING_ITEM = re.compile(r"^([A-Za-z][A-Za-z0-9-]*)\.(\d+)$")


def _dev_parse_finding_ids(recorded):
    if not recorded:
        return []
    out = []
    for token in recorded.split(","):
        span = _DEV_FINDING_RANGE.fullmatch(token)
        if span and int(span[2]) < int(span[3]):
            out.extend(f"{span[1]}.{n}" for n in range(int(span[2]), int(span[3]) + 1))
        else:
            out.append(token)
    return out


def _dev_format_finding_ids(ids, *, compact=False):
    if compact and len(ids) >= 2:
        parsed = [_DEV_FINDING_ITEM.fullmatch(identity) for identity in ids]
        if all(parsed):
            prefixes = {match[1] for match in parsed}
            numbers = [int(match[2]) for match in parsed]
            if len(prefixes) == 1 and numbers == list(range(numbers[0], numbers[0] + len(numbers))):
                return f"{ids[0]}..{ids[-1]}"
    return ",".join(ids)
# A carried review row whose round ran before review start existed records it by hand, with the
# ACCEPT receipt it closes on (Plan 31's R16-31-R, #2696 7491755265):
#   [ ] Round 1/1; original [HOLD](…), then … **ACCEPT for R1.1–R1.9** … [#2795/7422007837](<receipt>) …
# review verdict closes it, the file being that receipt's own text, as:
#   [x] Round 1/1; verdict: ACCEPT <receipt>
_DEV_REVIEW_BY_HAND = re.compile(
    rf"\[[ x]\] Round (\d+)/(\d+);[^|]*?\bACCEPT\b[^|]*?({_DEV_COMMENT_LINK.pattern})")


def _dev_token(value, label):
    if not isinstance(value, str) or not _DEV_SESSION.fullmatch(value):
        raise ValueError(f"{label}: use one recorded identifier")
    return value


def _dev_section(text, name):
    from otto.markdown import section_by_heading

    return section_by_heading(text, name, missing="none", boundary=r"^## ", strip=True) or ""


def _dev_context(workspace, args):
    from types import SimpleNamespace
    from records import project_fields, run_start_briefs
    import release_carry
    from workspace import repository_identity

    path = _dev_project(workspace, args.plan)
    plan = _dev_read(workspace, path / "plan.md")
    inputs = _dev_read(workspace, path / "inputs.md")
    tasks = _dev_read(workspace, path / "tasks.md")
    number = int(path.name.split("-", 1)[0])
    repository = repository_identity(workspace.root)
    if not repository:
        raise ValueError("recorded workspace repository identity is missing")
    run_start = _dev_field(inputs, "Run start") or ""
    lane_path, lane, branch_record = None, None, ""
    release = None
    if run_start.startswith("Lane "):
        from records import lane_brief

        targets = run_start_briefs(inputs, (path / "inputs.md").as_posix())
        if not targets:
            raise ValueError("Run start: missing lane brief pointer")
        lane_path = Path(targets[0])
        lane_text = _dev_read(workspace, lane_path)
        lane = lane_brief(lane_text, lane_path.as_posix())
        selected = [row for row in lane["plans"]
                    if row["path"] == (path / "plan.md").as_posix()]
        if lane["errors"] or len(selected) != 1:
            raise ValueError("Run start: malformed lane brief or absent plan in Plans and order")
        release = selected[0]["release"]
        branch_lines = [line for line in _dev_section(lane_text, "Plans and order").splitlines()
                        if line.startswith("|") and selected[0]["label"] in line]
        if len(branch_lines) != 1:
            raise ValueError("lane brief: expected one plan branch declaration")
        branch_record = branch_lines[0].split("|")[4].strip()
    else:
        lane_text = ""
        homes = release_carry.homes(workspace.root).get(path.name, [])
        if len(homes) == 1:
            release = homes[0]
        elif len(homes) == 2 and getattr(args, "to", None) is not None and str(args.to).isdigit() and int(args.to) in homes:
            # A move publishes its destination before removing the source.
            # Only the move guard may reconcile that exact interrupted state.
            release = next(home for home in homes if home != int(args.to))
        elif len(homes) > 1:
            raise ValueError("plan belongs to more than one open release")
        branch_record = _dev_field(inputs, "Release and landing") or ""
        if not branch_record:
            match = re.search(r"\bRelease and landing:\s*([^;\n]+)", run_start)
            branch_record = match[1] if match else ""
    if release is None:
        raise ValueError("plan has no recorded release placement")
    return SimpleNamespace(workspace=workspace, path=path, number=number, plan=plan, inputs=inputs,
                           tasks=tasks, rows=_dev_rows(tasks), fields=project_fields(plan),
                           release=release, lane=lane, lane_text=lane_text,
                           lane_path=lane_path, branch_record=branch_record,
                           repository=repository, run_start=run_start)


def _dev_accountable_record(ctx):
    value = (_dev_field(ctx.inputs, "Accountable") or
             _dev_field(ctx.plan, "Accountable") or "")
    if not value:
        match = re.search(r"\bAccountable:\s*([^;\n]+)", ctx.run_start)
        value = match[1] if match else ""
    return value


def _dev_name_has_role(token, role):
    """A session name carries its role (`h3-p70-manager`). A dispatcher is not a plan manager even
    when its name ends in `manager`: `dispatcher` (before the rename, `deployer`) in the name decides."""
    name = token.casefold()
    if role is None:
        return True
    if role == "manager":
        return "manager" in name and "dispatcher" not in name and "deployer" not in name
    if role in {"dispatcher", "deployer"}:
        return "dispatcher" in name or "deployer" in name
    return role in name


def _dev_named_identities(value, role=None):
    """Use only names/session IDs actually written in the role declaration."""
    ids = set(re.findall(r"\bsession_[A-Za-z0-9]+\b", value))
    if role in {"orchestrator", "lead"}:
        # A field that names one role may record a host's bare session UUID (a Claude Code session on
        # the owner's Mac, 8 Dec 2026) or an EC2 instance ID (TOOL-FAULT #7937175746, 22 Dec 2026):
        # the field, not the token, carries the role.
        ids.update(re.findall(r"\x60([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\x60", value))
        ids.update(re.findall(r"(?<![A-Za-z0-9_-])(i-[0-9a-f]{8,17})(?![A-Za-z0-9_-])", value))
    ids.update(token for token in re.findall(r"\x60([^\x60]+)\x60", value)
               if _DEV_SESSION.fullmatch(token) and (role == "lead" or _dev_name_has_role(token, role)))
    if role is None and not ids:
        first = value.strip().split(maxsplit=1)
        if first and _DEV_SESSION.fullmatch(first[0]) and first[0].casefold() not in {
                "pending", "unassigned", "none", "tbd"}:
            ids.add(first[0])
    return ids


def _dev_release_leads(workspace, release):
    path = get_workspace().relative_path("releases") / f"{release}.md"
    record = _dev_field(_dev_read(workspace, path), "Release lead") or ""
    return _dev_named_identities(record, "lead")


def _dev_dispatcher(ctx):
    """The lane brief's Dispatcher line (session and plans), or None for a lane without one."""
    from records import lane_dispatcher

    return lane_dispatcher(ctx.lane_text) if ctx.lane else None


_dev_deployer = _dev_dispatcher


def _dev_outside_dispatcher(ctx):
    """A plan with no lane of its own: the Dispatcher line of the one lane brief whose `Plans:` list
    names this plan's number (read as `_dev_dispatcher` reads it), or None. It grants that session the
    dispatcher role only (Plan 124 QJ-1 on the dependable line, Lead, 13 Dec 2026). Two lane briefs
    listing the plan refuse as ambiguous."""
    found = _dev_outside_brief(ctx)
    return found[2] if found else None


def _dev_outside_brief(ctx):
    """A plan with no lane of its own: (path, text, Dispatcher line) of the one lane brief whose
    Dispatcher line lists this plan, or None. Two such briefs refuse as ambiguous."""
    from records import is_lane_brief, lane_dispatcher

    if ctx.lane:
        return None
    base = get_workspace().relative_path("releases").as_posix()
    found = []
    for path in sorted(ctx.workspace.root.glob(f"{base}/*/briefs/*.md")):
        relative = path.relative_to(ctx.workspace.root)
        text = _dev_read(ctx.workspace, relative)
        dispatcher = lane_dispatcher(text) if is_lane_brief(text) else None
        if dispatcher and ctx.number in dispatcher["plans"]:
            found.append((relative.as_posix(), text, dispatcher))
    if len(found) > 1:
        raise ValueError(f"ambiguous dispatcher for plan {ctx.number}: lane briefs "
                         f"{', '.join(path for path, _, _ in found)} each list it on their Dispatcher line")
    return found[0] if found else None


_dev_outside_deployer = _dev_outside_dispatcher


def _dev_dispatcher_plan(ctx):
    """Whether this plan's cards are deployed by the lane's named dispatcher."""
    dispatcher = _dev_dispatcher(ctx)
    return dispatcher is not None and ctx.number in dispatcher["plans"]


_dev_deployer_plan = _dev_dispatcher_plan


def _dev_direct_mode(ctx):
    """Whether this plan's lane brief records direct mode (one **Execution mode:** direct
    line in Roles) and names no dispatcher at all. A brief recording both is refused
    direct mode: fail closed, the dispatcher shape keeps its own guards. Any Dispatcher
    or Deployer line in Roles refuses it, even a malformed or duplicated one that
    `lane_dispatcher` cannot resolve to a session."""
    if not getattr(ctx, "lane", None):
        return False
    roles = _dev_section(getattr(ctx, "lane_text", "") or "", "Roles")
    if re.search(r"^[-*]\s+\*\*(?:Dispatcher|Deployer):\*\*", roles, re.M):
        return False
    if _dev_dispatcher(ctx) is not None:
        return False
    from records import lane_direct_mode

    return lane_direct_mode(getattr(ctx, "lane_text", "") or "")


def _dev_role_ids(workspace, ctx, role):
    if role == "deployer":  # Pre-rename spelling still resolves.
        role = "dispatcher"
    if role == "lead":
        return _dev_release_leads(workspace, ctx.release)
    if ctx.lane is None:
        if role == "dispatcher":
            dispatcher = _dev_outside_dispatcher(ctx)
            return {dispatcher["session"]} if dispatcher else set()
        return _dev_named_identities(_dev_accountable_record(ctx)) if role == "manager" else set()
    roles = _dev_section(ctx.lane_text, "Roles")
    if role == "orchestrator":
        return _dev_named_identities(_dev_field(ctx.lane_text.split("\n## ", 1)[0], "Orchestrator") or "", role)
    if role == "dispatcher":
        dispatcher = _dev_dispatcher(ctx)
        return {dispatcher["session"]} if dispatcher and ctx.number in dispatcher["plans"] else set()
    if role != "manager":
        return set()
    # Many lane Roles sections contain all managers on one line. Never
    # authorize another plan's manager by matching the whole line.
    names = set()
    for line in roles.splitlines():
        if not re.match(r"^[-*]\s+\*\*Managers?:\*\*", line):
            continue
        candidates = _dev_named_identities(line, "manager")
        named = {token for token in candidates
                 if re.search(rf"(?:^|[-_])p?0*{ctx.number}(?:[-_]|$)", token, re.I)}
        names.update(named)
        if not named and len(ctx.lane["plans"]) == 1:
            names.update(candidates)
        elif not named and re.search(rf"\bPlan 0*{ctx.number}\b", line, re.I):
            # A dedicated one-plan role declaration may name an opaque session.
            others = {int(n) for n in re.findall(r"\bPlan (\d+)\b", line, re.I)}
            if others == {ctx.number}:
                names.update(candidates)
    if _dev_dispatcher(ctx):
        # In a lane with a dispatcher the orchestrator does the plan managers' judgement.
        names.update(_dev_role_ids(workspace, ctx, "orchestrator"))
    return names


def _dev_require_role(workspace, ctx, role, session):
    if role == "deployer":  # Pre-rename spelling still resolves.
        role = "dispatcher"
    _dev_token(session, "session")
    recorded = _dev_role_ids(workspace, ctx, role)
    if session not in recorded:
        # Name who is recorded: a session that passes its raw session ID where the record holds
        # a role name (or the reverse) otherwise cannot tell a spelling mismatch from a missing record.
        names = ", ".join(f"`{name}`" for name in sorted(recorded)) or "nobody"
        raise ValueError(f"session {session!r} is not recorded for role {role} in "
                         "the lane Roles or Run start / Release lead record "
                         f"(recorded for this plan: {names}; pass that exact name as --session; "
                         "start-session, Check the brief first)")
    return session


def _dev_role_guard(role):
    def predicate(workspace, args):
        ctx = _dev_context(workspace, args)
        selected = role if isinstance(role, str) else role(ctx, args)
        if selected == "deployer":  # Pre-rename spelling still resolves.
            selected = "dispatcher"
        actual = getattr(args, "as_role", None)
        if actual == "deployer":
            actual = "dispatcher"
        if actual not in (None, selected):
            raise ValueError(f"--as must be {selected} for this recorded run")
        _dev_require_role(workspace, ctx, selected, args.session)
        return []
    return predicate


def _dev_accountable_role(ctx, args):
    return "orchestrator" if ctx.lane else "manager"


def _dev_task_claim_role(ctx, args):
    """A dispatcher's plans take cards from the named dispatcher, or from the lane orchestrator
    holding the card itself (a card with no code to write: orchestrate-dispatcher-lane.md);
    any other plan keeps the manager guard. A plan with no lane keeps its manager and also takes
    cards from a lane dispatcher whose Dispatcher line lists it."""
    if not ctx.lane:
        return "dispatcher" if args.session in _dev_role_ids(ctx.workspace, ctx, "dispatcher") else "manager"
    if not _dev_dispatcher_plan(ctx):
        return "manager"
    orchestrator = _dev_role_ids(ctx.workspace, ctx, "orchestrator")
    if args.session in orchestrator and getattr(args, "holder", None) in orchestrator:
        return "orchestrator"
    return "dispatcher"


def _dev_direct_orchestrator(workspace, ctx, session):
    """Whether `session` is the recorded orchestrator of a direct-mode lane: the brief
    records direct mode, records no manager, and names that session in its Orchestrator
    header field. Scoped
    to this plan's own lane by `_dev_context`, which resolves the lane from the plan's
    Run start pointer and the brief's Plans and order table."""
    return (_dev_direct_mode(ctx)
            and not _dev_role_ids(workspace, ctx, "manager")
            and session in _dev_role_ids(workspace, ctx, "orchestrator"))


def _dev_task_claim_role_guard(workspace, args):
    """The recorded-role guard for task claim. A direct-mode lane's orchestrator holds
    the manager duties itself (no separate manager is recorded), so it satisfies the
    manager guard on its own lane's plans; every other lane, session and role keeps
    the recorded-role refusal exactly as before."""
    ctx = _dev_context(workspace, args)
    selected = _dev_task_claim_role(ctx, args)
    if selected == "deployer":  # Pre-rename spelling still resolves.
        selected = "dispatcher"
    actual = getattr(args, "as_role", None)
    if actual == "deployer":
        actual = "dispatcher"
    if actual not in (None, selected):
        raise ValueError(f"--as must be {selected} for this recorded run")
    if selected == "manager" and _dev_direct_orchestrator(workspace, ctx, args.session):
        _dev_token(args.session, "session")
        return []
    _dev_require_role(workspace, ctx, selected, args.session)
    return []


def _dev_claim_role(ctx, args):
    return "orchestrator" if ctx.lane else "lead"


def _dev_task_branch_names(ctx, row):
    """The card's own branch, plus any `task/<PP>/...` branch its row names
    (a card told to continue an existing author branch)."""
    names = {f"task/{ctx.number}/{row.task_id}", f"task/{ctx.number:02d}/{row.task_id}"}
    for cell in (getattr(row, "outcome", ""), getattr(row, "scope", "")):
        names.update(re.findall(rf"`(task/0*{ctx.number}/[A-Za-z0-9._-]+)`", cell or ""))
    return names


def _dev_names_task_branch(ctx, row, branch):
    """Whether a READY-PROOF's branch is the card's, ignoring case: `task/94/94-l2` is card
    94-L2's branch. The tip check still reads the branch exactly as the proof names it."""
    return branch.casefold() in {name.casefold() for name in _dev_task_branch_names(ctx, row)}


def _dev_task_row(ctx, card):
    matches = [row for row in ctx.rows if row.task_id == card]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one card {card!r}")
    return matches[0]


# Only these two explicitly authorized Release 17 continuations use this
# grammar. The entire historical state remains part of the Progress cell.
_DEV_38_CONTINUATIONS = {
    "38-02": (131, "p38/recovery-38-02-darwin-backend",
              "17f9698c1f1ac1ffd608308b5950a93bc558502d",
              "Release 17 (owner, 28 Nov 2026; continue astrid-runtime#131) — "
              "[ ] in flight: Runtime draft #131 (`17f9698c`); a real macOS run reached "
              "HTTP 200 with the fixture fix; hosted jobs red. Joined to the shared broker "
              "by draft #137 (`e1fb47bf`)"),
    "38-03": (132, "p38/recovery-38-03-windows-authority",
              "3958840cf5711e798e88afddc9ee207d0f23f6d1",
              "Release 17 (owner, 28 Nov 2026; continue astrid-runtime#132) — "
              "[ ] in flight: Runtime draft #132; no real Windows run"),
}


def _dev_is_38_continuation(ctx, row):
    return (ctx.repository.casefold() == "banodoco/astrid-dev" and ctx.number == 38
            and ctx.release == 17 and row.task_id in _DEV_38_CONTINUATIONS)


def _dev_38_continuation_state(row):
    original = _DEV_38_CONTINUATIONS[row.task_id][3]
    # When Plan 38 became an R17 plan, its closed continuations stopped being
    # moves. Preserve the exact historical text and never admit a new claim in this form.
    retained = row.progress.startswith("Retained in ")
    if retained:
        original = "Retained in " + original
    pattern = (re.escape(original) + r"(?:; holder: ([A-Za-z0-9][A-Za-z0-9_.:/-]*))?"
               r"(?:; (\[x\] merged [0-9a-f]{40}; READY-PROOF \S+; proof \S+; claims left: \S.*))?")
    match = re.fullmatch(pattern, row.progress)
    holders = re.findall(r"(?:^|;\s*)holder:\s*", row.progress)
    closes = re.findall(r"(?:^|;\s*)\[x\] merged\b", row.progress)
    if (not match or (retained and not match[2]) or (match[2] and not match[1])
            or len(holders) > 1 or len(closes) > 1):
        raise ValueError(f"{row.task_id}: invalid, ambiguous or oversized continuation record")
    return original, match[1], match[2]


def _dev_38_source_evidence(ctx, row, *, check_live_ref):
    """The authorized handover and cessation are immutable, bounded inputs."""
    number, branch, head, _ = _DEV_38_CONTINUATIONS[row.task_id]
    required = {
        7405266570: (2086, "peteromallet", (branch, head, "HANDOVER EVIDENCE", "claims left")),
        7405507925: (2086, "AstridPseudon", ("attest cessation", "38-02", "38-03", branch, head[:8])),
        7406545521: (2696, "AstridPseudon", ("Cessation: resolved", "main as the serializer", branch, head[:8])),
        7406646893: (2693, "peteromallet", ("sole dispatcher", "checked merged PR", branch, head[:8])),
    }
    for identity, (issue, author, parts) in required.items():
        item = _dev_api("GET", f"/repos/banodoco/astrid-dev/issues/comments/{identity}")
        if (not isinstance(item, dict) or item.get("id") != identity
                or item.get("issue_url") != f"https://api.github.com/repos/banodoco/astrid-dev/issues/{issue}"
                or item.get("user", {}).get("login") != author
                or any(part not in (item.get("body") or "") for part in parts)):
            raise ValueError(f"{row.task_id}: missing or altered authorized continuation evidence {identity}")
    if check_live_ref:
        pull = _dev_api("GET", f"/repos/banodoco/astrid-runtime/pulls/{number}")
        source = pull.get("head") if isinstance(pull, dict) else None
        source_repo = source.get("repo") if isinstance(source, dict) else None
        if (not isinstance(source, dict) or not isinstance(source_repo, dict)
                or pull.get("number") != number or pull.get("state") != "open"
                or source.get("ref") != branch or source.get("sha") != head
                or str(source_repo.get("full_name", "")).casefold() != "banodoco/astrid-runtime"):
            raise ValueError(f"{row.task_id}: recorded continuation ref is missing or moved")


def _dev_38_main_progress(ctx, row):
    import base64
    import binascii
    path = (ctx.path / "tasks.md").as_posix()
    result = _dev_api("GET", f"/repos/{ctx.repository}/contents/{path}?ref=main")
    if (not isinstance(result, dict) or result.get("path") != path
            or result.get("encoding") != "base64" or not isinstance(result.get("content"), str)):
        raise ValueError("cannot read canonical continuation Progress on main")
    try:
        encoded = "".join(result["content"].split())
        text = base64.b64decode(encoded, validate=True).decode("utf-8")
        rows = [item for item in _dev_rows(text) if item.task_id == row.task_id]
    except (ValueError, UnicodeError, binascii.Error) as exc:
        raise ValueError("cannot parse canonical continuation Progress on main") from exc
    if len(rows) != 1:
        raise ValueError("cannot identify canonical continuation row on main")
    _dev_38_continuation_state(rows[0])
    return rows[0].progress


def _dev_38_main_holder(ctx, row):
    original, holder, closed = _dev_38_continuation_state(row)
    if not holder:
        raise ValueError(f"{row.task_id}: no recorded continuation holder")
    canonical = _dev_38_main_progress(ctx, row)
    from types import SimpleNamespace
    _, main_holder, main_closed = _dev_38_continuation_state(
        SimpleNamespace(task_id=row.task_id, progress=canonical))
    if main_holder != holder or (main_closed and main_closed != closed):
        raise ValueError(f"{row.task_id}: continuation holder must first be recorded on main")
    return holder


# A card whose own row says it pushes nothing (a rehearsal) has no merge to name: it closes on its
# accepted receipt instead. The words are the row's own; there is no separate flag.
# A row that runs on the owner's computer is the owner's, not a dispatcher card (#3149 7515706965:
# Plan 126 TS-25 was admitted though its scope says a ChatGPT task chat does not run it).
_DEV_OWNER_COMPUTER = re.compile(r"\bruns on the owner's computer\b", re.I)
# Tester-run and real-Windows rows also have no worker in this lane (#2795 7576918217:
# Plan 93 CD-5/CD-0L were admitted on every tick despite the standing tester/Windows ruling).
_DEV_TESTER_OR_WINDOWS = re.compile(r"\brun by a tester\b|\bon a Windows machine\b", re.I)
_DEV_PUSHES_NOTHING = re.compile(r"\bnothing is pushed\b|\bpushes nothing\b", re.I)
_DEV_PROOF_ONLY = re.compile(r"\[x\] proof-only, nothing pushed; accepted receipt (\S+); "
                             r"READY-PROOF (\S+); claims left: (\S.*)")
_DEV_LANDED = re.compile(r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([0-9a-f]{40})")
_DEV_LANDED_ONLY = re.compile(
    r"\[x\] landed ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([0-9a-f]{40}) on (release/\d+/main); "
    r"accepted receipt (\S+); READY-PROOF (\S+); claims left: (\S.*)")
_DEV_RECORDS_LANDED_ONLY = re.compile(
    r"\[x\] landed ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([0-9a-f]{40}) on main; "
    r"proof (\S+); accepted receipt (\S+); READY-PROOF (\S+); claims left: (\S.*)")
# The prose an orchestrator was forced to hand-record when `task close` refused to rewrite an
# already-closed cell (RM#1/8077414632): names the repository and a (possibly short) SHA but
# neither the canonical release/main landing form nor the records form. Ruled Option (b) by the
# Chairman (26 Dec 2026, #5476/8083780614): keep the canonical forms strict and let
# `task close --as orchestrator` upgrade this cell in place rather than refusing `already closed`.
_DEV_HAND_RECORDED_LANDED = re.compile(
    r"\[x\] landed ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([0-9a-f]{7,40}) on \S+"
    r"(?: \(PR #\d+, head [0-9a-f]+\))?; hand-recorded(?:\b.*)?")


def _dev_hand_recorded_landing(progress):
    """`(repository, short-SHA)` for a hand-recorded landed cell, or None for anything else."""
    match = _DEV_HAND_RECORDED_LANDED.fullmatch(progress or "")
    return (match[1].casefold(), match[2]) if match else None


def _dev_pushes_nothing(row):
    return bool(_DEV_PUSHES_NOTHING.search(f"{row.outcome} {row.scope}"))


def _dev_closed(row, ctx=None):
    if ctx is not None and _dev_is_38_continuation(ctx, row):
        return _dev_38_continuation_state(row)[2] is not None
    return row.progress.startswith("[x]") or (
        "." in row.task_id and row.progress.startswith("declined: ")
        and bool(row.progress.removeprefix("declined: ").strip()))


# A card id after "Plan N" has a capital or a digit; "Plan 38 owner" is prose.
_DEV_PLAN_CARD = r"(?=[A-Za-z0-9.-]*[A-Z0-9])[A-Za-z0-9][A-Za-z0-9.-]*"


class _DevWaiting(ValueError):
    """A cross-plan card that exists exactly once and is simply not closed."""

    def __init__(self, message, waiting):
        super().__init__(message)
        self.waiting = waiting


class _DevBoardError(ValueError):
    """A plan's board cannot be resolved from its records: an ambiguous, missing or mismatched
    board link. A write command refuses on it like any ValueError; a read-only report (`task flow`,
    `task pulse`) marks that one plan and goes on with the rest."""


class _DevProblem(ValueError):
    """A refusal that names who acts: `str()` is what is wrong, `action` is `<role>: <step>`."""

    def __init__(self, message, action):
        super().__init__(message)
        self.action = action

    def line(self):
        return _dev_problem(str(self), self.action)


# A run of cards written as its two ends: "38-01 to 38-09", "SR-1 through SR-7", "P1.1–P1.3".
# Both ends share a prefix and end in a number; the zero-padding of the ends is kept.
_DEV_DEPENDS_RANGE = re.compile(
    r"(?<![\w.-])([A-Za-z0-9][A-Za-z0-9.-]*?)(?<![0-9])([0-9]+)"
    r"(?: (?:to|through) | ?\u2013 ?)\1([0-9]+)(?![\w-]|\.\w)")


def _dev_expand_ranges(ctx, text):
    """Spell each range in `text` out as the ids in it that this plan's table has.
    A range whose ends are not both cards here is left as written (prose)."""
    def expand(match):
        prefix, low, high = match[1], match[2], match[3]
        width = len(low) if len(low) == len(high) else 0
        ids = [f"{prefix}{number:0{width}d}" for number in range(int(low), int(high) + 1)]
        present = [card for card in ids if sum(other.task_id == card for other in ctx.rows) == 1]
        if int(low) > int(high) or ids[0] not in present or ids[-1] not in present:
            return match[0]
        return " ".join(present)
    return _DEV_DEPENDS_RANGE.sub(expand, text)


# The orchestrator's record that a Depends cell's prose conditions hold (Lead, 8 Dec 2026).
_DEV_HAND_CHECKED = re.compile(r"(?i)\bchecked by hand\b")
_DEV_HAND_CHECKED_FORM = "checked by hand (<your name>, <date>: <evidence>)"

# A finding row whose card a recorded ruling changed after the review names that ruling at the
# end of its Outcome cell (Plan 136 RS1.1 to RS1.8 and R1.3; #4341 7669266862, 7740565483):
#   … (blocking) rescoped by https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7669266862
# The comment is a RULING or DECISION of the recorded Lead or orchestrator. Replaying the
# reviewer's original verdict then keeps the row as it is, route included.
_DEV_RESCOPED = re.compile(rf"\brescoped by\s+({_DEV_COMMENT_LINK.pattern})")
_DEV_RESCOPED_FORM = "rescoped by <ruling comment URL>"
_DEV_RESCOPED_HINT = "a row a recorded ruling changed ends its Outcome cell with "


def _dev_dependencies(ctx, row, ignored=None, *, cross_plan=None):
    """Cards this row depends on. Words that are not card ids are prose: they are
    left to the manager and, when `ignored` is a list, appended to it.
    Collect external (plan, row) pairs separately when requested. A whole
    plan has no single row. The return value remains local cards only."""
    depends = row.depends_on.strip()
    if depends in {"—", "-", ""} or depends.casefold() == "none" or re.match(r"none\s*[;.,]", depends, re.I):
        return ()
    if depends.casefold() == "all other tasks":
        # The final review cannot depend on its own newly opened findings.
        return tuple(other for other in ctx.rows if other.task_id != row.task_id
                     and not other.task_id.startswith(row.task_id + "."))
    local, external = [], []
    # With a `cross_plan` collector the cell is read to its end before an open cross-plan card
    # refuses it (its edge is collected first); without one the refusal is immediate, as before.
    waiting = []

    def cross_plan_rows(number, card):
        try:
            path = _dev_project(ctx.workspace, number)
            return [other for other in _dev_rows(_dev_read(ctx.workspace, path / "tasks.md"))
                    if other.task_id == card]
        except (OSError, ValueError) as exc:
            raise ValueError(f"{row.task_id}: cross-plan dependency Plan {number} {card}: {exc}") from exc

    def check_cross_plan(number, card, matches):
        if len(matches) == 1 and not matches[0].progress.startswith("[x]"):
            matches = [_dev_cross_plan_closure(ctx, number, matches[0]) or matches[0]]
        if len(matches) != 1 or not matches[0].progress.startswith("[x]"):
            message = (f"{row.task_id}: cross-plan dependency Plan {number} {card} "
                       "is missing, ambiguous or not closed")
            if len(matches) == 1:
                if cross_plan is None:
                    raise _DevWaiting(message, f"Plan {number} {card}")
                cross_plan.append((number, matches[0]))
                waiting.append(_DevWaiting(message, f"Plan {number} {card}"))
                return
            raise ValueError(message)
        if cross_plan is not None:
            cross_plan.append((number, matches[0]))

    def check_plan_done(number):
        try:
            text = _dev_read(ctx.workspace, _dev_project(ctx.workspace, number) / "plan.md")
        except (OSError, ValueError) as exc:
            raise ValueError(f"{row.task_id}: plan dependency Plan {number}: {exc}") from exc
        status = re.search(r"^\*\*Status:\*\*\s*(\S+)", text, re.M)
        if not status or status[1].casefold() != "done":
            raise ValueError(f"{row.task_id}: plan dependency Plan {number} is not done")
        if cross_plan is not None:
            cross_plan.append((number, None))

    clauses = []
    # A note in brackets ("CC-1.1 (same unit)") annotates a dependency; it names nothing.
    text = re.sub(r"\s*\([^()]*\)", "", depends.replace("\x60", "").replace("**", ""))
    text = re.sub(r"\bPlan ([0-9]+)'s ", r"Plan \1 ", text)
    for group in text.split(";"):
        # "Plan 66 CC-13b, CC-14" lists two Plan 66 cards: a bare ID after a
        # Plan clause, in the same ;-separated group, may belong to that plan.
        # "Plans 59, 64, 65" and "Plans 89 and 94" name whole plans, which must be done.
        plan, plans = None, False
        for clause in group.split(","):
            # A stop ending the cell's sentence ("…, PC-1.") is not part of the last id (#3516).
            clause = " ".join(clause.split()).rstrip(".,;:")
            whole = re.fullmatch(r"Plans? ([0-9]+(?:(?:,| and) [0-9]+)*)", clause)
            if whole or (plans and re.fullmatch(r"(?:and )?[0-9]+", clause)):
                plans = True
                for number in re.findall(r"[0-9]+", clause):
                    check_plan_done(number)
                continue
            match = re.fullmatch(rf"Plan ([0-9]+) ({_DEV_PLAN_CARD})", clause)
            if match:
                plan = match[1]
            clauses.append((clause, plan if not match else None))
    for clause, plan in clauses:
        if not clause:
            continue
        if plan and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", clause):
            here = [other for other in ctx.rows if other.task_id == clause]
            there = cross_plan_rows(plan, clause)
            if here and there:
                raise ValueError(f"{row.task_id}: dependency {clause!r} names a card in this plan "
                                 f"and in Plan {plan}; write 'Plan {plan} {clause}' or move it")
            if there:
                check_cross_plan(plan, clause, there)
                continue
        if clause.casefold() in {"an otto release", "the otto release"}:
            external.append(clause)
        elif re.fullmatch(rf"Plan [0-9]+ {_DEV_PLAN_CARD}", clause):
            match = re.fullmatch(rf"Plan ([0-9]+) ({_DEV_PLAN_CARD})", clause)
            check_cross_plan(match[1], match[2], cross_plan_rows(match[1], match[2]))
        else:
            # Card ids are read out of the clause; every other word is prose that
            # the manager confirms by hand (an owner's go, a note on the card).
            prose = _dev_expand_ranges(ctx, clause)
            for found in re.finditer(rf"\bPlan ([0-9]+) ({_DEV_PLAN_CARD})", clause):
                check_cross_plan(found[1], found[2], cross_plan_rows(found[1], found[2]))
                prose = prose.replace(found[0], " ", 1)
            words, left = prose.split(), []
            for word in words:
                pieces = [re.sub(r"(?:['\u2019]s)?[.,:]*$", "", piece) for piece in word.strip("\"'").split("/")]
                cards = [piece for piece in pieces if piece != row.task_id
                         and sum(o.task_id == piece for o in ctx.rows) == 1]
                local.extend(_dev_task_row(ctx, piece) for piece in cards)
                if len(cards) != len(pieces):
                    left.append(word)
            if len(words) == 1 and left and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", clause):
                # A bare ID this plan lacks names the one other plan that has it
                # ("CS-0" in Plan 116 is Plan 67's). Otherwise it is read as prose.
                owners = []
                for folder in _dev_project_folders(ctx.workspace):
                    if folder == ctx.path.name:
                        continue
                    try:
                        there = cross_plan_rows(folder, clause)
                    except ValueError:
                        continue
                    if there:
                        owners.append((folder.split("-", 1)[0], there))
                if len(owners) == 1:
                    check_cross_plan(owners[0][0], clause, owners[0][1])
                    continue
                if re.fullmatch(r"(?=.*[0-9])(?=.*-)[A-Za-z0-9][A-Za-z0-9.-]*", clause):
                    # A lone card-shaped id that no plan has is a typo, not prose.
                    _dev_task_row(ctx, clause)
            if left and ignored is not None:
                ignored.append(" ".join(left))
    if waiting:
        raise waiting[0]
    # Resolve external evidence, not a fictional row. Review coverage also uses
    # this reader and must receive only actual local cards.
    for clause in external:
        try:
            _dev_otto_release(ctx)
        except ValueError as exc:
            raise ValueError(f"{row.task_id}: external dependency {clause!r}: {exc}; "
                             "record the released Otto tag and source revision in inputs.md "
                             "Owner decisions and verify the tag in banodoco/otto") from exc
    return tuple(local)


def _dev_cross_plan_closure(ctx, number, card):
    """`card`, a row of Plan `number` whose tick has not reached main, as that plan's board closed it
    (`_dev_board_closed_row`) once the close verifies (`_dev_dependency_merge`); else None. A dependency
    on another plan is then settled by the same closure a card of this plan is, with no ticking PR."""
    try:
        source = _dev_context(ctx.workspace, SimpleNamespace(plan=str(number)))
        closed = _dev_board_closed_row(source, card, _dev_plan_closures(source))
        if closed is None:
            return None
        board = _dev_board(source, allow_closed=True)
        _dev_dependency_merge(source, closed, board,
                              _dev_dependency_message(board.get("body") or "", "STATUS").run)
    except (ValueError, OSError, RuntimeError):
        return None
    return closed


def _dev_otto_release(ctx):
    # The WF-4 dependency precedes the Dev pin change. Its authoritative
    # identity is the released version/revision recorded in Owner decisions,
    # not the installed package, current otto.toml pin or historical Prior art.
    records = re.findall(
        r"\bOtto \x60(v\d+\.\d+\.\d+)\x60 \(\x60([0-9a-f]{7,40})\x60\) carries\b",
        _dev_section(ctx.inputs, "Owner decisions"))
    if len(records) != 1:
        raise ValueError("expected one recorded Otto release and source revision")
    tag, revision = records[0]
    repository = "/repos/banodoco/otto"
    commit = _dev_api("GET", f"{repository}/commits/{revision}")
    source = commit.get("sha") if isinstance(commit, dict) else None
    if (not isinstance(source, str) or not _DEV_SHA.fullmatch(source)
            or not source.startswith(revision)):
        raise ValueError(f"cannot resolve recorded Otto source revision {revision}")

    ref = _dev_api("GET", f"{repository}/git/ref/tags/{tag}")
    obj = ref.get("object") if isinstance(ref, dict) else None
    if not isinstance(obj, dict) or ref.get("ref") != f"refs/tags/{tag}":
        raise ValueError(f"missing or invalid Otto release tag {tag}")
    # GitHub represents lightweight tags as commits and annotated tags as
    # tag objects. Read the latter's immutable target rather than trusting a
    # mutable branch with the same spelling or a release's target_commitish.
    if obj.get("type") == "tag":
        sha = obj.get("sha")
        if not isinstance(sha, str) or not _DEV_SHA.fullmatch(sha):
            raise ValueError(f"invalid annotated Otto release tag {tag}")
        annotation = _dev_api("GET", f"{repository}/git/tags/{sha}")
        if (not isinstance(annotation, dict) or annotation.get("sha") != sha
                or annotation.get("tag") != tag):
            raise ValueError(f"cannot resolve annotated Otto release tag {tag}")
        obj = annotation.get("object")
    if (not isinstance(obj, dict) or obj.get("type") != "commit"
            or obj.get("sha") != source):
        raise ValueError(f"Otto release tag {tag} does not identify recorded source revision {revision}")


def _dev_dependency_message(text, kind):
    from otto.boards import parse_message

    # These are Dev's existing board message kinds, not new states.
    extensions = {kind: "Recorded dependency evidence"} if kind != "STATUS" else None
    message = parse_message(text, extra_types=extensions)
    if message.message_type != kind or not message.from_session or not message.to_session:
        raise ValueError(f"dependency evidence requires a recorded {kind} message")
    return message


def _dev_dependency_ancestor(repository, ancestor, descendant):
    # Claims do not take --checkout. Resolve ancestry in the recorded remote
    # repository, including dependencies in a different code repository.
    if not all(_DEV_SHA.fullmatch(sha) for sha in (ancestor, descendant)):
        raise ValueError("dependency ancestry requires exact commit SHAs")
    try:
        comparison = _dev_api("GET", f"/repos/{repository}/compare/{ancestor}...{descendant}?per_page=1")
    except ValueError as exc:
        # GitHub refuses a comparison it cannot make — 404 for two commits with no
        # common lineage (a legacy `main` whose history is unrelated to the merge),
        # 422 for a ref it cannot resolve. That refusal is this predicate's own
        # answer: the two SHAs are not one lineage, so it is not an ancestor.
        # Every other failure is transport — a 5xx, a timeout, `gh_cache` giving up
        # against a rate limit — and is re-raised, so a broker blip never aborts a
        # dependency walk as a verdict (#6856).
        if not _dev_commit_missing(exc):
            raise
        return False
    return (isinstance(comparison, dict)
            and comparison.get("status") in {"ahead", "identical"}
            and isinstance(comparison.get("base_commit"), dict)
            and comparison["base_commit"].get("sha") == ancestor
            and isinstance(comparison.get("merge_base_commit"), dict)
            and comparison["merge_base_commit"].get("sha") == ancestor)


# Task close's closed line for a merge of the plan branch into its release branch.
_DEV_RELEASE_LANDING = re.compile(r"plan tip ([0-9a-f]{40}) merged into release/\d+/main")
# Task close --pr's closed line for a card whose own PR merged straight into release/<N>/main.
_DEV_DIRECT_LANDING = re.compile(
    r"landed by PR (https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/[1-9]\d*) "
    r"into release/(\d+)/main, branch (?:deleted|retained at [0-9a-f]{40})$")


_DEV_ACCEPT_ALSO = re.compile(r"also ([\w.-]+/[\w.-]+)@([0-9a-f]{40}) READY-PROOF #(\d+) run (\S+); ")


def _dev_earlier_boards(ctx, current):
    """Issues titled as this plan's board on another lane or release (`board: lane <lane> plan <n>`
    or `board: release <N> plan <n>`), open or closed, other than the recorded board `current`:
    the boards a plan left when it changed lanes (Plan 35: `board: lane dependable plan 35` #2847,
    then `board: lane fixes plan 35` #4942)."""
    title = re.compile(rf"board: (?:lane \S+|release \d+) plan 0*{ctx.number}(?!\d)")
    return [issue for issue in _dev_pages(f"/repos/{ctx.repository}/issues", issues=True)
            if ("pull_request" not in issue and issue.get("number") != current.get("number")
                and title.fullmatch(str(issue.get("title") or "")))]


def _dev_marker_post(ctx, board, marker):
    """The one post carrying `marker` as its own line for this plan, and the board carrying it.
    The recorded board is read first; when it has none, the plan's earlier boards are, and exactly
    one post among them all is required."""
    def carrying(issue):
        return [(item, issue) for item in _dev_comments(ctx, issue)
                if marker in (item.get("body") or "").splitlines()]

    found = carrying(board)
    if not found:
        for issue in _dev_earlier_boards(ctx, board):
            found += carrying(issue)
    if len(found) != 1:
        raise ValueError("missing or ambiguous MERGED closure on the recorded board "
                         "or an earlier board of this plan")
    return found[0]


def _dev_merged_closure(ctx, board, row, merge, run):
    """The one MERGED post task close wrote for `row` at `merge`, its closed lines, the run it is
    read with and, last, the post and the board carrying it. `run` is the recorded board's; a post
    on an earlier board, where the plan's close stayed when it changed lanes, is read with that
    board's own run, the one task close wrote it with."""
    marker = f"<!-- otto:plan:{ctx.number}:task:{row.task_id}:merge:{merge} -->"
    item, carrier = _dev_marker_post(ctx, board, marker)
    if carrier is not board:
        run = _dev_board_run(ctx.workspace, carrier)
    merged = _dev_dependency_message(item.get("body") or "", "MERGED")
    return (merged, [line for line in merged.body.splitlines() if line.startswith("closed:")],
            run, (item, carrier))


def _dev_proof_only_dependency(ctx, row, board, run, receipt, ready_link, claims):
    """A card that pushes nothing counts as done on the facts task close checked: its row says so, its
    record and MERGED post agree, and the receipt it names exists."""
    if not _dev_pushes_nothing(row):
        raise ValueError("record the exact merge, linked READY-PROOF and closure proof")
    merged, closed, run, _ = _dev_merged_closure(ctx, board, row, "proof-only", run)
    lines = merged.body.splitlines()
    shape = (rf"closed: proof {re.escape(receipt)} \(READY-PROOF {re.escape(ready_link)}\), "
             rf"review \S.*?, claims left: {re.escape(claims)}, no branch \(nothing pushed\)")
    closer = merged.from_role in {"manager", "orchestrator"} or _dev_closer_mailbox(merged.from_role)
    if (merged.run != run or not closer
            or f"MERGED {row.task_id} proof-only" not in lines
            or f"READY-PROOF {ready_link}" not in lines
            or len(closed) != 1 or not re.fullmatch(shape, closed[0])):
        raise ValueError("MERGED closed line does not match the recorded dependency evidence")
    _dev_issue_comment(ctx, receipt)


def _dev_landed_dependency(ctx, row, board, run, repository, sha, branch, receipt, ready_link, claims):
    """A carried card counts as done on the verified prior release landing its close recorded."""
    identity = f"landed:{repository}@{sha}"
    merged, closed, run, _ = _dev_merged_closure(ctx, board, row, identity, run)
    lines = merged.body.splitlines()
    shape = (rf"closed: proof {re.escape(receipt)} \(READY-PROOF {re.escape(ready_link)}\), "
             rf"review \S.*?, claims left: {re.escape(claims)}, prior landing {re.escape(branch)}")
    closer = merged.from_role in {"manager", "orchestrator"} or _dev_closer_mailbox(merged.from_role)
    if (merged.run != run or not closer
            or f"MERGED {row.task_id} landed {repository}@{sha}" not in lines
            or f"READY-PROOF {ready_link}" not in lines
            or len(closed) != 1 or not re.fullmatch(shape, closed[0])):
        raise ValueError("MERGED closed line does not match the recorded dependency evidence")
    _dev_prior_landing(ctx, row, repository, sha, branch)
    _dev_landing_receipt(ctx, row, receipt, sha)


def _dev_records_landed_dependency(ctx, row, board, run, repository, sha, proof, receipt,
                                   ready_link, claims):
    """An astrid-dev card counts as done on its merged records PR and green PR proof."""
    identity = f"landed:{repository}@{sha}"
    merged, closed, run, post = _dev_merged_closure(ctx, board, row, identity, run)
    lines = merged.body.splitlines()
    head, pull = _dev_records_landing(ctx, row, repository, sha)
    shape = (rf"closed: proof {re.escape(proof)} \(READY-PROOF {re.escape(ready_link)}\), "
             rf"review \S.*?, claims left: {re.escape(claims)}, records PR {re.escape(pull)} "
             rf"on main; accepted receipt ")
    closer = merged.from_role in {"manager", "orchestrator"} or _dev_closer_mailbox(merged.from_role)
    line = closed[0] if len(closed) == 1 else ""
    current = re.fullmatch(shape + re.escape(receipt), line)
    # The closed line names the record's receipt, or an earlier one that the recorded RULING
    # superseded (Plan 12 R18-0: the retired orchestrator's, then the Lead's #4088 7761540663).
    retired = None if current else re.fullmatch(shape + f"({_DEV_COMMENT_LINK.pattern})", line)
    if (merged.run != run or not closer
            or f"MERGED {row.task_id} landed {repository}@{sha}" not in lines
            or f"READY-PROOF {ready_link}" not in lines
            or not (current or retired)):
        raise ValueError("MERGED closed line does not match the recorded dependency evidence")
    receipt, ruling = _dev_records_landing_receipt(ctx, row, receipt)
    if retired:
        item, carrier = post
        closure = _dev_message_link(ctx, carrier, item)
        if not _dev_supersedes_receipt(ruling, receipt, retired[1], closure, pull):
            raise ValueError(f"receipt {receipt} does not supersede the closure's receipt {retired[1]}: "
                             "a superseding RULING names the records PR, links the closure and follows "
                             f"the receipt it replaces (records PR {pull}, closure {closure})")
    _dev_close_run(ctx, repository, head, proof, [], require_green=True)
    return head


def _dev_dependency_merge(ctx, row, board, run):
    """A closed card counts as merged on the same facts task close checked:
    its record and MERGED post agree, its merge is on the recorded plan
    branch, and its proof ran on (or names) that merge. Return verified
    repository/landing pairs for callers checking a downstream base."""
    progress = (_dev_38_continuation_state(row)[2] if _dev_is_38_continuation(ctx, row)
                else row.progress)
    carried = _DEV_CARRIED_CLOSED.fullmatch(progress or "")
    if carried:
        progress = f"[x] {carried[2]}"
    proof_only = _DEV_PROOF_ONLY.fullmatch(progress or "")
    if proof_only:
        _dev_proof_only_dependency(ctx, row, board, run, *proof_only.groups())
        return ()
    records_landed = _DEV_RECORDS_LANDED_ONLY.fullmatch(progress or "")
    if records_landed:
        _dev_records_landed_dependency(ctx, row, board, run, *records_landed.groups())
        return (records_landed.groups()[:2],)
    landed = _DEV_LANDED_ONLY.fullmatch(progress or "")
    if landed:
        _dev_landed_dependency(ctx, row, board, run, *landed.groups())
        return (landed.groups()[:2],)
    match = re.fullmatch(r"\[x\] merged ([0-9a-f]{40}); READY-PROOF (\S+); "
                         r"proof (\S+); ((?:also [^;]*; )*)claims left: (\S.*)", progress or "")
    if not match:
        raise ValueError("record the exact merge, linked READY-PROOF and closure proof")
    merge, ready_link, proof, also, claims = match.groups()
    # task accept records its approval at the end of the claims; whatever a hand adds after it
    # ("; continue <branch> <sha> ...", "see HANDOVER ...") is a note, not a part of the claims
    # the MERGED closed line carries.
    approved = re.match(r"(.*? \(approved by https://github\.com/[^\s()]+\))(?:[;,]\s|\s|$)", claims)
    if approved:
        claims = approved[1]
    others = _DEV_ACCEPT_ALSO.findall(also)
    if len(others) != also.count("also "):
        raise ValueError("record each other repository as `also <repo>@<sha> READY-PROOF #<id> run <url>; `")

    merged, closed, run, _ = _dev_merged_closure(ctx, board, row, merge, run)
    lines = merged.body.splitlines()
    # A dependency asks whether the card landed: the proof, READY-PROOF and claims must match.
    # What follows the claims says how the branch was cleaned up ("branch deleted", "branch
    # retained at <sha>", or a hand-written clause such as 38-02's "original task ref retained
    # (verified); worker worktree cleanup unverified"); it is not landing evidence, so any
    # clause is accepted. A recorded release landing in it is still read below.
    # A later row postscript may add evidence after the claims closed on the board, but cannot
    # remove or rewrite them. Try the complete claims first so commas inside them remain valid;
    # shorter alternatives end only at a postscript boundary. CR-4 gained such a postscript.
    claim_options = [claims] + [claims[:found.start()] for found in re.finditer(r"[; ]", claims)]
    claim_pattern = "|".join(re.escape(option) for option in claim_options)
    shape = (rf"closed: proof {re.escape(proof)} \(READY-PROOF {re.escape(ready_link)}\), "
             rf"review \S.*?, claims left: (?:{claim_pattern}), \S.*")
    # task accept closes by fast-forward and writes its own closed line.
    accepted = (rf"closed: accepted by fast-forward, proof {re.escape(proof)} "
                rf"\(READY-PROOF {re.escape(ready_link)}\), {re.escape(also)}"
                rf"claims left: (?:{claim_pattern}), branch retained at {merge}")
    ordinary = re.fullmatch(shape, closed[0]) if len(closed) == 1 else None
    fast_forward = re.fullmatch(accepted, closed[0]) if len(closed) == 1 else None

    # task close --pr landed the card by its own PR on release/<N>/main, never on a plan branch;
    # its plan may record no plan branch, or one in another repository, at all. The Release Lead
    # may close such a landing (task close --pr --as lead), so its MERGED post may be the Lead's.
    direct = _DEV_DIRECT_LANDING.search(closed[0]) if len(closed) == 1 else None
    closer = (merged.from_role in {"manager", "orchestrator"} or _dev_closer_mailbox(merged.from_role)
              or bool(direct and (merged.from_role == "lead"
                                  or _dev_closer_mailbox(merged.from_role, "lead"))))
    if (merged.run != run or not closer
            or f"MERGED {row.task_id} {merge}" not in lines
            or f"READY-PROOF {ready_link}" not in lines
            or len(closed) != 1
            or not (ordinary or fast_forward)):
        raise ValueError("MERGED closed line does not match the recorded dependency evidence")

    if direct:
        # task close --pr checked this landing on its own PR and proof, never on a plan branch, so
        # the same facts settle it whether or not a plan branch also holds the merge.
        landed = int(direct[2])
        # A card may land in an earlier release and be recorded by a later release's plan once that
        # release's main carries it (the one-way release/<n>/main -> release/<n+1>/main forward join);
        # a later release's main can never be contained in this plan's, so it is still refused.
        if landed > ctx.release:
            raise ValueError(f"dependency landed into release/{direct[2]}/main, not Plan {ctx.number}'s "
                             f"release/{ctx.release}/main")
        try:
            repository, pull, _ = _dev_direct_main_landing(ctx, row, merge, direct[1], release=landed)
            if landed < ctx.release:
                tip = _dev_remote_tip(repository, f"release/{ctx.release}/main")
                if not (tip and _dev_dependency_ancestor(repository, merge, tip)):
                    raise ValueError(f"release/{ctx.release}/main does not carry the "
                                     f"release/{direct[2]}/main landing {merge} "
                                     f"(compare {merge[:12]}...release/{ctx.release}/main)")
            checked = _dev_direct_main_proof(ctx, repository, pull, merge, proof)
        except ValueError as exc:
            raise ValueError(f"recorded direct release-main landing does not verify: {exc}") from exc
    else:
        repository, branch = _dev_merge_repository(ctx, merge, proof, row)
        tip = _dev_remote_tip(repository, branch)
        if not tip:
            raise ValueError(f"cannot resolve recorded plan branch {repository}:{branch}")
        if not _dev_dependency_ancestor(repository, merge, tip):
            landed = _DEV_RELEASE_LANDING.search(closed[0])
            if not (landed and landed[1] == tip
                    and _dev_plan_merged_into_release(ctx, repository, merge, tip)):
                raise ValueError("dependency merge is not on the recorded plan branch")
        checked = _dev_close_run(ctx, repository, merge, proof, [])
    if checked != proof:
        raise ValueError("dependency proof is not the recorded canonical proof link")
    pairs = _dev_branch_pairs(ctx) if others else {}
    for other, sha, _comment, other_proof in others:
        branch = pairs.get(other.casefold())
        tip = branch and _dev_remote_tip(other, branch)
        if not tip:
            raise ValueError(f"cannot resolve recorded plan branch {other}:{branch}")
        if not _dev_dependency_ancestor(other, sha, tip):
            raise ValueError(f"dependency merge {other}@{sha} is not on the recorded plan branch")
        link = (other_proof if not other_proof.isdigit()
                else f"https://github.com/{other}/actions/runs/{other_proof}")
        actions = _DEV_ACTIONS_RUN.fullmatch(link)
        if actions and actions[1].casefold() != other.casefold():
            checked = _dev_dependency_shared_run(ctx, row, board, merge, repository, ready_link, claims,
                                                 other, sha, _comment, link)
        else:
            checked = _dev_close_run(ctx, other, sha, link, [])
        if checked != link:
            raise ValueError(f"dependency proof for {other} is not the recorded canonical proof link")
    return ((repository, merge), *((other, sha) for other, sha, _, _ in others))


def _dev_legacy_38_01(ctx, row, board, run):
    """Verify the Lead's one authorized Release 16 evidence bridge, fail closed."""
    merge = "191964bda47172a838d2667d90ec9b53a0da727c"
    fixture = "ba859cb55f81c5f08164b6cab92376c2fba40bc2"
    round_d = "da775a2c5d934f4d3335a445d9f6400e1f2b9763"
    marker = f"<!-- otto:plan:38:task:38-01:merge:{merge} -->"
    if (ctx.repository.casefold() != "banodoco/astrid-dev" or ctx.number != 38
            or ctx.release != 17 or row.task_id != "38-01" or not _dev_closed(row, ctx)
            or board.get("number") != 2693 or run != "r17-core"):
        raise ValueError("legacy 38-01 bridge does not apply to this dependency")
    bridges = [item for item in _dev_comments(ctx, board)
               if marker in (item.get("body") or "").splitlines()]
    if (len(bridges) != 1 or bridges[0].get("id") != 7396169925
            or (bridges[0].get("body") or "").count(marker) != 1):
        raise ValueError("missing, wrong or ambiguous legacy 38-01 bridge marker")
    item = bridges[0]
    body = item.get("body") or ""
    message = _dev_dependency_message(body, "MERGED")
    if (item.get("user", {}).get("login") != "peteromallet"
            or message.run != run or message.from_session != "01a2397d-e5d5-7033-837b-d56364fa266f"
            or message.from_role != "core-orchestrator"
            or "legacy evidence bridge (Lead, 3 Dec)" not in body
            or f"MERGED 38-01 {merge}" not in body.splitlines()
            or any(value not in body for value in (fixture, round_d, "7250408228",
                                                   "7262750595", "7263351095"))):
        raise ValueError("legacy 38-01 bridge differs from the authorized evidence")

    lead = list(_dev_pages("/repos/banodoco/astrid-dev/issues/2696/comments"))
    approvals = [item for item in lead if "Plan 38-01 gets a legacy evidence bridge" in
                 (item.get("body") or "")]
    if (len(approvals) != 1 or approvals[0].get("id") != 7396111856
            or (approvals[0].get("body") or "").count(
                "Plan 38-01 gets a legacy evidence bridge") != 1):
        raise ValueError("missing, wrong or ambiguous legacy 38-01 authorization")
    approval = approvals[0]
    from otto.boards import parse_message
    decision = parse_message(approval.get("body") or "")
    if (approval.get("user", {}).get("login") != "AstridPseudon"
            or decision.message_type != "DECISION"
            or decision.from_role != "release-17-lead"
            or decision.from_session != "session_011EzfVzwqZJRctZ5jAQnQc9"
            or decision.run != "r17-lead"
            or any(value not in decision.body for value in ("7393641116", "7250408228",
                    "7262750595", "7263351095", "191964bd", "ba859cb5", "da775a2c"))):
        raise ValueError("legacy 38-01 authorization differs from the Lead decision")

    receipts = {
        7250408228: ("MERGED 38-01", merge, "85 passed", "40 passed"),
        7262750595: ("ACCEPT", fixture, "46309111694", "82 passed"),
        7263351095: ("MERGED 38-01 mocked-broker fixture", fixture,
                     "46309111694", "closed:", "claims left:"),
    }
    _dev_prefetch(f"/repos/banodoco/astrid-dev/issues/comments/{identity}" for identity in receipts)
    for identity, required in receipts.items():
        item = _dev_api("GET", f"/repos/banodoco/astrid-dev/issues/comments/{identity}")
        if (not isinstance(item, dict) or item.get("id") != identity
                or item.get("issue_url") != "https://api.github.com/repos/banodoco/astrid-dev/issues/2086"
                or item.get("user", {}).get("login") != "peteromallet"
                or any(part not in (item.get("body") or "") for part in required)):
            raise ValueError(f"missing or altered legacy 38-01 receipt {identity}")
    if not all(_dev_dependency_ancestor("banodoco/astrid-runtime", sha, round_d)
               for sha in (merge, fixture)):
        raise ValueError("legacy 38-01 commits are not ancestors of pinned Round D")


# A review closed past its limit before the 1 Dec 2026 rule (review.md step 5):
#   [x] rounds used: 6 of 1, over limit, closed before the 1 Dec 2026 rule; closed on rows RS1.1–RS1.11 …
_DEV_REVIEW_LEGACY = re.compile(
    r"\[x\] rounds used: \d+ of \d+, over limit, closed before the 1 Dec 2026 rule; "
    r"closed on rows (RS\d+[a-z]?|R)\.(\d+)[–-](?:(RS\d+[a-z]?|R)\.)?(\d+)\b")
# A review closed at its round limit on its own finding rows (review, step 6):
#   [x] rounds used: 1 of 1 — closed per … §6 … all 7 blocking findings of
#   HOLD [#4873/7925190084](https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-7925190084) …
# Its round never ran through `review start`, so no transition record exists to replay; the close
# is admitted on the facts the cell names — a reached limit, the HOLD post it closes on, and its
# finding rows, all closed or declined.
_DEV_REVIEW_CLOSED_ON_ROWS = re.compile(r"\bHOLD\b[^|\n]*?(" + _DEV_COMMENT_LINK.pattern + r")")
# A blocking finding whose correction only changes this plan's canonical records has no product
# merge or proof-only receipt. Its hand-written close names the record PR; the helper below verifies
# that PR, its exact record-only file set and its landing instead of treating the prose as evidence.
_DEV_RECORD_CORRECTION = re.compile(r"\[x\] record correction landed in astrid-dev#(\d+): .+")


def _dev_record_correction_merge(ctx, row):
    """The verified merge commit of a record-correction finding's PR.

    `_dev_dependency_record_correction` has already verified the PR is merged into the canonical
    branch, so this only re-reads the same merge. Used to record the finding's landing on the
    records repository so a multi-repository plan's completion evidence names it.
    """
    found = _DEV_RECORD_CORRECTION.fullmatch(row.progress)
    pull = _dev_api("GET", f"/repos/{ctx.repository}/pulls/{found[1]}")
    return pull["merge_commit_sha"]


def _dev_dependency_record_correction(ctx, row):
    """Whether a blocking review finding closed on a verified plan-record-only PR."""
    found = _DEV_RECORD_CORRECTION.fullmatch(row.progress)
    if not found:
        return False
    number = found[1]
    pull = _dev_api("GET", f"/repos/{ctx.repository}/pulls/{number}")
    merge = pull.get("merge_commit_sha") if isinstance(pull, dict) else None
    base = pull.get("base") if isinstance(pull, dict) else None
    base_repo = base.get("repo") if isinstance(base, dict) else None
    branch = base.get("ref") if isinstance(base, dict) else None
    if (not isinstance(pull, dict) or pull.get("merged") is not True
            or not isinstance(merge, str) or not _DEV_SHA.fullmatch(merge)
            or not isinstance(base_repo, dict) or base_repo.get("full_name") != ctx.repository
            or branch not in {"main", f"release/{ctx.release}/main"}):
        raise ValueError(f"record correction PR #{number} is not merged into the canonical branch")

    from urllib.parse import quote

    ref = _dev_api("GET", f"/repos/{ctx.repository}/git/ref/heads/{quote(branch, safe='/')}")
    obj = ref.get("object") if isinstance(ref, dict) else None
    tip = obj.get("sha") if isinstance(obj, dict) else None
    if (not isinstance(tip, str) or not _DEV_SHA.fullmatch(tip)
            or not _dev_dependency_ancestor(ctx.repository, merge, tip)):
        raise ValueError(f"record correction PR #{number} merge is not on {branch}")

    items = _dev_api("GET", f"/repos/{ctx.repository}/pulls/{number}/files?per_page=100")
    if not isinstance(items, list) or not items or len(items) >= 100:
        raise ValueError(f"record correction PR #{number} needs a complete bounded file list")
    changed = {item.get("filename") for item in items if isinstance(item, dict)}
    # A blocking finding whose fix only repairs this plan's canonical records may also repair
    # the plan's own evidence files (`evidence/**/*.md`), which sit inside the same plan directory.
    # `ctx.path` is workspace-relative, so the directory is resolved against the workspace root;
    # nothing outside the plan directory is ever a plan record, so anything else stays refused.
    records = [ctx.path / name for name in ("plan.md", "inputs.md", "tasks.md")]
    evidence = ctx.workspace.root / ctx.path / "evidence"
    if evidence.is_dir():
        records.extend(sorted(ctx.path / "evidence" / entry.relative_to(evidence)
                              for entry in evidence.rglob("*.md") if entry.is_file()))
    allowed = {path.as_posix() for path in records}
    if len(changed) != len(items) or not all(isinstance(path, str) for path in changed):
        raise ValueError(f"record correction PR #{number} has an invalid file list")
    # The upper bound is the plan's own records directory, not a single row's Scope: one combined
    # record-only PR may resolve many findings at once (#5401 repaired fourteen findings across
    # `evidence/fi-*.md` and `tasks.md`), so no individual row can bound it. Any non-empty subset
    # of the plan directory is a plan record; nothing outside it is ever accepted.
    if not changed or not changed <= allowed:
        raise ValueError(
            f"record correction PR #{number} files do not exactly match the finding's plan records")
    return True


def _dev_dependency_review(ctx, row, board, run):
    # Review stops have verdicts, not task merge SHAs. At the round limit a
    # HOLD closes on its kept blocking findings, not on another ACCEPT.
    legacy = _DEV_REVIEW_LEGACY.match(row.progress)
    if legacy:
        # It has no transition record to verify; it holds once every finding
        # row in its range is closed. Early findings fixed before rows were
        # kept have no row, so only the rows present are checked.
        prefix, first, again, last = legacy[1], int(legacy[2]), legacy[3], int(legacy[4])
        if prefix != row.task_id or (again and again != prefix) or first > last:
            raise ValueError("legacy review row names another review's findings")
        # Finding rows may sit in their own findings tables, outside the
        # canonical task table, so read every table row of the file.
        named = {f"{prefix}.{k}" for k in range(first, last + 1)}
        rows = {}
        for line in ctx.tasks.splitlines():
            cells = [cell.strip() for cell in line.strip().split("|")]
            if len(cells) > 3 and cells[0] == "" and cells[-1] == "":
                identity = cells[1].split(" ", 1)[0]
                if identity in named:
                    rows.setdefault(identity, []).append(cells[-2])
        if not rows or any(len(found) != 1 for found in rows.values()):
            raise ValueError("legacy over-limit review needs one row for each finding it names")
        still = sorted(identity for identity, (progress,) in rows.items()
                       if not progress.startswith("[x]") and not progress.startswith("declined: "))
        if still:
            raise ValueError(f"legacy over-limit review closed on open rows {', '.join(still)}")
        return
    by_hand = _dev_review_by_hand(ctx, row)
    if by_hand:
        if by_hand[0] != row.progress:
            raise ValueError("a review round recorded by hand closes through review verdict")
        return
    _, used, maximum = _dev_review_row(ctx, row.task_id)
    # At the limit a review closes on its rows, not on a further ACCEPT (review, step 6). Where
    # `review start` never ran the manual close is admitted on what its cell names: the limit is
    # reached, it links the HOLD post it closes on, and every finding row it added is closed or
    # explicitly declined. Any other shape keeps the refusal below.
    started = _DEV_REVIEW_STARTED.search(row.progress)
    closed_on_rows = (_DEV_REVIEW_CLOSED_ON_ROWS.search(row.progress)
                      if row.progress.startswith("[x]") and not started else None)
    if closed_on_rows:
        # A bare `R` review numbers its findings `R<round>.<n>` (`_dev_review_findings`), so its
        # rows are not prefixed by the row id itself.
        pattern = (r"R\d+\.\d+(?:-[A-Za-z0-9]+)?" if row.task_id == "R"
                   else re.escape(row.task_id) + r"\.\d+(?:-[A-Za-z0-9]+)?")
        findings = [other for other in ctx.rows if re.fullmatch(pattern, other.task_id)]
        if used == maximum and findings and all(
                _dev_closed(found, ctx) for found in findings
                if not _DEV_RESCOPED.sub("", found.outcome).rstrip().endswith(" (nonblocking)")):
            # The post is a hand-written verdict document, so its HOLD line stands on its own
            # (the header block precedes it); the link must still resolve on the plan's board.
            item, _ = _dev_verdict_post(ctx, board, closed_on_rows[1])
            if not re.search(r"(?m)^HOLD\b", item.get("body") or ""):
                raise ValueError("review dependency HOLD post does not record a HOLD verdict")
            return
    verdict = re.search(r"\bverdict: (ACCEPT|HOLD) (\S+?)(?:;|$)", row.progress)
    if not verdict or not started or used < 1:
        raise ValueError("review dependency needs a recorded round and verdict")
    item, carrier = _dev_verdict_post(ctx, board, verdict[2])
    if carrier is not board:
        run = _dev_board_run(ctx.workspace, carrier)
    message = _dev_dependency_message(item.get("body") or "", verdict[1])
    marker = f"<!-- otto:plan:{ctx.number}:review:{row.task_id}:round:{used}:verdict -->"
    if (message.run != run or message.from_session != started[1]
            or marker not in message.body.splitlines()
            or not re.match(r"\s*" + verdict[1] + r"\b", message.body)):
        raise ValueError("review dependency verdict differs from the recorded round")
    if verdict[1] == "HOLD":
        findings = re.search(r"\bfindings: ([A-Za-z0-9.,-]+)$", row.progress)
        if used != maximum or not findings:
            raise ValueError("review HOLD needs its round limit and finding dispositions")
        for identity in _dev_parse_finding_ids(findings[1]):
            finding = _dev_task_row(ctx, identity)
            pattern = (r"R\d+\.\d+" if row.task_id == "R"
                       else re.escape(row.task_id) + r"\.\d+")
            if not re.fullmatch(pattern, identity):
                raise ValueError("review dependency names a finding from another review")
            if not _DEV_RESCOPED.sub("", finding.outcome).rstrip().endswith(" (nonblocking)"):
                if not _dev_closed(finding, ctx):
                    raise ValueError(f"review dependency has open blocking finding {identity}")
                if (not finding.progress.startswith("declined: ")
                        and not _dev_dependency_record_correction(ctx, finding)):
                    _dev_dependency_merge(ctx, finding, board, run)


# A row closed by hand before the close transition existed. Its wording varies
# ("[x] 63a3298f", "[x] Agent merge `6adc9b79`", "[x] astrid-dev plan-31 63a3298f: …"),
# so the text is only a source of candidate commits; each is checked on the branch.
_DEV_LEGACY_COMMIT = re.compile(r"(?:\b(Agent|Runtime|App|Dev|VibeComfy)\s+`?)?(?<![0-9A-Za-z])([0-9a-f]{7,40})(?![0-9A-Za-z])")
_DEV_LEGACY_CANDIDATES = 8
# "[x] Agent 6adc9b79" names the repository; that commit is then looked for only there.
_DEV_LEGACY_REPOSITORIES = {"Agent": "banodoco/astrid-agent", "Runtime": "banodoco/astrid-runtime",
                            "App": "banodoco/astrid-app", "Dev": "banodoco/astrid-dev",
                            "VibeComfy": "banodoco/vibecomfy"}


def _dev_legacy_candidates(text):
    """Standalone 7-40 hex tokens; exclude URL, run and comment IDs, not numeric SHAs."""
    text = re.sub(r"https?://\S+", " ", text)
    candidates = []
    for match in _DEV_LEGACY_COMMIT.finditer(text):
        label, sha = match.groups()
        label = label or ""
        prefix = text[:match.start(2)].rstrip().lower()
        if sha.isdecimal() and len(sha) >= 10 and re.search(r"(?:^|\s)(?:run|comment)$", prefix):
            continue
        candidates.append((label, sha))
    return candidates[:_DEV_LEGACY_CANDIDATES]


def _dev_legacy_merge(ctx, row):
    """Accept a legacy closed row whose commit is on a recorded plan branch (Lead, 4 Dec),
    or on this plan's branch in one of the three earlier releases (carried rows, Lead, 5 Dec).

    The text is not trusted: the commit must resolve in a repository with a
    recorded plan branch and be an ancestor of that branch's tip. Rows in the
    current "[x] merged …; READY-PROOF …" form never take this path; a bare
    "[x] merged <sha>" does.
    """
    from urllib.parse import quote

    candidates = _dev_legacy_candidates(row.progress)
    if not candidates:
        raise ValueError("closed row names no commit; close it with task close")
    pairs = _dev_branch_pairs(ctx)
    # A row carried from an earlier release was merged on that release's branch
    # for the same plan (Lead, 5 Dec): those branches count too.
    earlier = ([name for n in range(ctx.release - 1, max(ctx.release - 4, 0), -1)
                for name in (f"release/{n}/plan-{ctx.number}", f"release/{n}/main")]
               if isinstance(ctx.release, int) and isinstance(ctx.number, int) else [])
    # astrid-dev plan work usually merges straight into main, and a repository's
    # own main or this release's main also counts as merged.
    own = ["main"] + ([f"release/{ctx.release}/main"] if isinstance(ctx.release, int) else [])
    earlier = [name for name in own + earlier]
    targets = [(repository, [branch] + [b for b in earlier if b != branch])
               for repository, branch in pairs.items()]
    workspace_repo = ctx.repository.casefold()
    if workspace_repo not in pairs:
        # Records-only cards in a multi-repository plan merge straight to this
        # workspace's main even when the brief lists only product plan branches.
        targets.append((workspace_repo, ["main"]))
    tips = {}
    for label, sha in candidates:
        for repository, branches in targets:
            if label and repository != _DEV_LEGACY_REPOSITORIES[label]:
                continue
            try:
                commit = _dev_api("GET", f"/repos/{repository}/commits/{sha}")
            except ValueError:
                continue
            full = commit.get("sha") if isinstance(commit, dict) else None
            if not (isinstance(full, str) and _DEV_SHA.fullmatch(full) and full.startswith(sha)):
                continue
            for name in branches:
                if (repository, name) not in tips:
                    try:
                        ref = _dev_api("GET", f"/repos/{repository}/git/ref/heads/{quote(name, safe='/')}")
                    except ValueError:
                        ref = None
                    obj = ref.get("object") if isinstance(ref, dict) else None
                    tips[repository, name] = obj.get("sha") if isinstance(obj, dict) else None
                tip = tips[repository, name]
                if (isinstance(tip, str) and _DEV_SHA.fullmatch(tip)
                        and _dev_dependency_ancestor(repository, full, tip)):
                    return full
    named = ", ".join(sha for _, sha in candidates)
    raise ValueError(f"closed row names {named}, not on a recorded plan branch; "
                     "close it with task close")


def _dev_check_dependencies(ctx, row, closures=None):
    dependencies = _dev_dependencies(ctx, row)
    if closures is None and any(not _dev_closed(other, ctx) for other in dependencies):
        closures = _dev_plan_closures(ctx)
    # A card the plan board shows closed by task close or accept counts as closed before its
    # tick reaches this checkout, and is checked below on the facts its MERGED post records.
    dependencies = tuple(_dev_board_closed_row(ctx, other, closures) or other for other in dependencies)
    missing = [other.task_id for other in dependencies if not _dev_closed(other, ctx)]
    if missing:
        raise ValueError(f"{row.task_id}: unmerged dependencies {', '.join(missing)} "
                         "(start-session, Check the brief first)")
    board = None
    for other in dependencies:
        # A recorded explicit decline is a disposition, not a fictional merge.
        # _dev_closed already requires a finding ID and a nonempty reason.
        if other.progress.startswith("declined: "):
            continue
        try:
            if board is None:
                board = _dev_board(ctx)
                run = _dev_dependency_message(board.get("body") or "", "STATUS").run
            if _DEV_REVIEW.fullmatch(other.task_id):
                _dev_dependency_review(ctx, other, board, run)
            elif (ctx.number == 38 and ctx.release == 17 and other.task_id == "38-01"
                  and not other.progress.startswith("[x] merged ")):
                _dev_legacy_38_01(ctx, other, board, run)
            # A legacy close names its commit without the task-close receipt form,
            # including a bare "[x] merged <sha>" from a board-authorized close.
            elif (other.progress.startswith("[x]") and "READY-PROOF" not in other.progress
                  and not _DEV_CARRIED_CLOSED.fullmatch(other.progress)
                  and _dev_legacy_candidates(other.progress)):
                _dev_legacy_merge(ctx, other)
            else:
                _dev_dependency_merge(ctx, other, board, run)
        except ValueError as exc:
            raise ValueError(f"{row.task_id}: unmerged dependencies {other.task_id}: {exc} "
                             "(start-session, Check the brief first)") from exc


def _dev_api(method, endpoint, payload=None):
    # Inside a read-only command (`_dev_reads_once`) each identical GET is sent once per run.
    reads = _DEV_READS
    if reads is None or method != "GET" or payload is not None:
        return _dev_api_send(method, endpoint, payload)
    import copy

    # Every caller gets its own copy, so one caller's edits never reach another's read.
    return copy.deepcopy(_dev_read_once(reads, endpoint).result())


# The reader `_dev_api` is at import: a caller that replaces `_dev_api` (a test's fake transport)
# answers the walk a page at a time, so its fake stays in charge of the pages it already serves.
_DEV_API_READER = _dev_api


def _dev_read_once(reads, endpoint):
    """The outcome of GET `endpoint` in `reads`: the first caller sends it, concurrent and later
    callers wait for and share its result or its failure."""
    def send():
        with _DEV_SENDS:
            return _dev_api_send("GET", endpoint)

    return _dev_shared_read(reads, endpoint, send)


def _dev_shared_read(reads, key, read):
    """Reserve a single read under the lock, then do its I/O outside it."""
    from concurrent.futures import Future

    with _DEV_READS_LOCK:
        outcome, first = reads.get(key), key not in reads
        if first:
            outcome = reads[key] = Future()
    if first:
        try:
            outcome.set_result(read())
        except BaseException as exc:
            outcome.set_exception(exc)
    return outcome


_DEV_API_CREDENTIALS = None
_DEV_API_CREDENTIALS_LOCK = threading.Lock()


def _dev_api_credentials(endpoint):
    """The explicit board credentials for Dev's REST reads and writes.

    Otto's current effects helper takes destination-scoped credentials rather
    than resolving a token implicitly. Resolve them once through Otto's own
    board binding (the configured shared store and permitted poster) and
    reuse that exact destination for every later read in this process; the
    fake transport in tests answers the same `/user` check locally.
    """
    global _DEV_API_CREDENTIALS
    if _DEV_API_CREDENTIALS is None:
        # Concurrent readers must not each resolve credentials again. The
        # resolution itself must not spend a provider read: Dev reads need
        # only the token Otto's `github_api` extracts, so build the scoped
        # credentials directly (Otto's post paths still verify via `/user`).
        with _DEV_API_CREDENTIALS_LOCK:
            if _DEV_API_CREDENTIALS is None:
                import os
                import subprocess

                from otto.effects import Credentials, Destination, board_binding

                token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
                if not token:
                    try:
                        result = subprocess.run(
                            ["gh", "auth", "token", "--hostname", "github.com"],
                            capture_output=True, encoding="utf-8", timeout=15,
                            check=False)
                        token = result.stdout.strip() if result.returncode == 0 else None
                    except (OSError, UnicodeError, subprocess.TimeoutExpired):
                        token = None
                if not token:
                    raise ValueError(
                        "GitHub credentials unavailable for Dev API reads; "
                        "configure GH_TOKEN/GITHUB_TOKEN or gh auth")
                try:
                    _path, poster = board_binding()
                except Exception:
                    poster = os.environ.get("OTTO_BOARD_POSTER") or "otto-dev"
                _DEV_API_CREDENTIALS = Credentials(
                    Destination("github", endpoint, poster, poster),
                    (("token", token),))
    return _DEV_API_CREDENTIALS


def _dev_api_send(method, endpoint, payload=None):
    # The same REST-only transport as Otto's generic issue/comment effects.
    # Reads go through the conditional-request cache, where an unchanged read
    # is free; a test that replaces Otto's transport keeps its fake.
    from otto.effects import github_api as _api
    import gh_cache

    if payload is not None and not isinstance(payload, (bytes, bytearray)):
        # Otto's transport hands `payload` straight to `http.client`, which takes
        # only bytes or text; a mapping makes the write die as "GitHub board
        # request could not be verified" (Otto swallows the TypeError). Serialize
        # the JSON body here, exactly as Otto's own board effects do (#5476).
        import json

        payload = json.dumps(payload, ensure_ascii=True).encode("ascii")
    read = method == "GET" and payload is None
    if (read and gh_cache.enabled()
            and getattr(_api, "__module__", None) == "otto.effects"):
        return gh_cache.get(endpoint)
    try:
        credentials = _dev_api_credentials(endpoint)
    except ValueError:
        if not read:
            return _dev_broker_write(method, endpoint, payload)
        # A read never needs a token. With the ETag cache off, resolving
        # credentials above is the only thing standing between a GET and the
        # brokered `gh api` reader, which answers an unauthenticated read (or
        # reports GitHub's own refusal) instead of failing for want of a login.
        return gh_cache.get(endpoint)
    return _api(method, endpoint, payload, credentials=credentials)


_DEV_ISSUE_ENDPOINT = re.compile(r"/repos/([^/]+/[^/]+)/issues/(\d+)\Z")
_DEV_ISSUE_COMMENT_ENDPOINT = re.compile(r"/repos/([^/]+/[^/]+)/issues/(\d+)/comments\Z")


def _dev_broker_write(method, endpoint, payload):
    """A Dev API write on a host that can mint no token, through the broker-served `gh`.

    On a broker-only host `gh auth token` exits 4 and `gh api` refuses every write, but the
    host's `gh` overlay does serve `gh issue ...` under a broker-minted, repository-scoped
    token. Only the write shapes with a faithful `gh issue` equivalent take this path; anything
    else still refuses, so a write is never silently dropped or half-applied (#5476).

    A claim or reservation is `POST .../issues/<n>/comments` (the board post `task claim` makes
    after `otto/effects.py` refuses the store write), and its only faithful `gh` equivalent is
    `gh issue comment --body-file -`; without it every dispatch pass on a broker-only host died
    at its first claim (#5476).
    """
    import json
    import subprocess

    if isinstance(payload, (bytes, bytearray)):
        payload = json.loads(payload)
    match = _DEV_ISSUE_ENDPOINT.fullmatch(endpoint)
    if method == "PATCH" and match and isinstance(payload, dict) and payload.get("state"):
        verb = {"closed": "close", "open": "reopen"}.get(payload["state"])
        if verb is not None:
            command = ["gh", "issue", verb, match[2], "--repo", match[1]]
            if verb == "close" and payload.get("state_reason") == "completed":
                command += ["--reason", "completed"]
            subprocess.run(command, check=True, capture_output=True, text=True)
            return _dev_api("GET", endpoint)
    comment = _DEV_ISSUE_COMMENT_ENDPOINT.fullmatch(endpoint)
    if (method == "POST" and comment
            and isinstance(payload, dict) and isinstance(payload.get("body"), str)):
        done = subprocess.run(
            ["gh", "issue", "comment", comment[2], "--repo", comment[1], "--body-file", "-"],
            input=payload["body"], check=True, capture_output=True, text=True)
        lines = [line.strip() for line in done.stdout.splitlines() if line.strip()]
        url = lines[-1] if lines else ""
        identifier = url.rsplit("-", 1)[-1] if url else ""
        if not (url.startswith("https://github.com/") and identifier.isdigit()):
            raise ValueError(
                "gh issue comment returned no confirmed comment URL; inspect before retry")
        return {"html_url": url, "body": payload["body"], "id": int(identifier)}
    raise ValueError(
        "GitHub credentials unavailable for Dev API writes; configure GH_TOKEN/GITHUB_TOKEN, "
        "or run the write on a host whose `gh` overlay serves an equivalent subcommand")


# Read-only commands (`task ready`, `--held`, `--lane`, `--free`) make hundreds of GitHub reads,
# each a `gh` process of about half a second; one after another they took 40-80 s (#2696).
# `_dev_reads_once` sends each identical GET once and lets `_dev_concurrently` overlap
# independent reads, at most `_DEV_SENDS` at a time.
_DEV_READS = None
_DEV_READS_LOCK = threading.Lock()
_DEV_SENDS = threading.BoundedSemaphore(16)


class _dev_reads_once:
    """Context manager: within it, `_dev_api` GETs are read once per endpoint and
    `_dev_concurrently` runs its calls together. Nested uses share the outermost's reads."""

    def __enter__(self):
        global _DEV_READS
        with _DEV_READS_LOCK:
            self.outer = _DEV_READS is None
            if self.outer:
                _DEV_READS = {}
        return self

    def __exit__(self, *exc):
        global _DEV_READS
        if self.outer:
            with _DEV_READS_LOCK:
                _DEV_READS = None
        return False


def _dev_concurrently(function, items):
    """One outcome per item, whose `.result()` returns or raises `function(item)`. Inside
    `_dev_reads_once` the calls start together on threads; outside, each runs when its result
    is asked for, so a caller that takes the results in order behaves as a plain loop would."""
    items = list(items)
    if _DEV_READS is None or len(items) < 2:
        return [SimpleNamespace(result=lambda item=item: function(item)) for item in items]
    from concurrent.futures import ThreadPoolExecutor

    pool = ThreadPoolExecutor(max_workers=min(len(items), 8), thread_name_prefix="dev-read")
    try:
        return [pool.submit(function, item) for item in items]
    finally:
        pool.shutdown(wait=False)


def _dev_prefetch(endpoints):
    """Start the GETs of `endpoints` together, inside `_dev_reads_once` only. Their callers then
    read each one (its result or its failure) from the cache, in their own order."""
    reads = _DEV_READS
    if reads is None:
        return
    with _DEV_READS_LOCK:
        endpoints = [endpoint for endpoint in dict.fromkeys(endpoints) if endpoint not in reads]

    # A failure is kept with the read, for its own caller to see.
    for outcome in _dev_concurrently(lambda endpoint: _dev_read_once(reads, endpoint), endpoints):
        outcome.result()


def _dev_api_pages(endpoint):
    """Every page of a list endpoint, in one `gh api --paginate` read.

    `_dev_api` answers one page at a time, so a walk of a busy board cost one `gh` process per
    page — 6.9-15.2 s each on the AWS fleet — and a `task_dispatch.py` controller fast-forward
    restarted it at page 1 (#6437 item 1). One process per walk is restart-safe: a fast-forward
    re-pays one call, never N."""
    import gh_cache
    if _dev_api is not _DEV_API_READER or not gh_cache.enabled():
        # A replaced reader, or a host that turned the cache off, walks its own pages.
        return _dev_pages_walk(endpoint)
    return gh_cache.get_pages(endpoint)


def _dev_pages_walk(endpoint):
    """A page at a time through `_dev_api`, for a caller that replaced the reader."""
    out, page = [], 1
    while True:
        chunk = _dev_api("GET", f"{endpoint}&page={page}")
        if not isinstance(chunk, list) or any(not isinstance(item, dict) for item in chunk):
            raise ValueError("GitHub REST returned a malformed evidence page")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def _dev_pages(endpoint, *, issues=False):
    result = _dev_api_pages(endpoint + "?" + ("state=all&" if issues else "") + "per_page=100")
    if not isinstance(result, list) or any(not isinstance(item, dict) for item in result):
        raise ValueError("GitHub REST returned malformed evidence")
    return result


_DEV_PAGES_READER = _dev_pages


def _dev_board_title(ctx):
    prefix = f"lane {ctx.lane['lane']}" if ctx.lane else f"release {ctx.release}"
    return f"board: {prefix} plan {ctx.path.name.split(chr(45), 1)[0]}"


def _dev_board(ctx, *, missing=False, allow_closed=False, title=None, number=None):
    canonical = title is None
    titles = {title} if title else {_dev_board_title(ctx)}
    if not title and ctx.lane:
        # A plan that joined a lane keeps the release board it was started on.
        titles.add(f"board: release {ctx.release} plan {ctx.path.name.split(chr(45), 1)[0]}")
    title = title or _dev_board_title(ctx)
    endpoint = f"/repos/{ctx.repository}/issues"
    # The plan's recorded link names its own board; a board asked for by title (a Lead board) is
    # found by that title, never through the plan's link.
    reference = number if number is not None else _dev_board_reference(ctx) if canonical else None
    if reference is not None:
        issue = _dev_api("GET", f"{endpoint}/{reference}")
        # A recorded link is the start record's own authority: number plus title.
        # Boards opened by hand before the tool carry no marker, so none is required.
        matches = ([issue] if isinstance(issue, dict)
                   and "pull_request" not in issue and issue.get("title") in titles else [])
        # A plan outside a lane may name another board of its release as its own, when its
        # inputs.md labels the link as its board (Plan 124 on #2757 `board: release 17
        # qualifier`, Lead, 13 Dec 2026). Unlabelled links still need the canonical title.
        if (not matches and canonical and number is None and not ctx.lane and isinstance(issue, dict)
                and "pull_request" not in issue
                and re.match(rf"board: release {ctx.release}(?:\s|$)", str(issue.get("title") or ""))
                and _dev_board_labelled(ctx)):
            matches = [issue]
        if not matches:
            raise _DevBoardError("recorded board link does not resolve to the canonical board")
    else:
        matches = [issue for issue in _dev_pages(endpoint, issues=True)
                   if "pull_request" not in issue and issue.get("title") == title]
    if not matches and missing:
        return None
    if len(matches) != 1:
        raise _DevBoardError(f"expected exactly one recorded board {title!r}; "
                         "resolve missing or duplicate board (start-session step 4)")
    board = matches[0]
    if reference is not None and reference != board.get("number"):
        raise _DevBoardError("canonical board differs from recorded board link")
    if type(board.get("number")) is not int or board["number"] < 1:
        raise ValueError("board has no positive issue number")
    if board.get("state") != "open" and not allow_closed:
        raise ValueError(f"board {title!r} is not open")
    return board


# A board's comment list is walked many times in one command — once per card, per holder check, per
# acceptance — and each walk is a full `gh api --paginate` of the same, unchanged board: one
# `--native-parent` pass walked `#6316` about 48 times at 5-12 s each and wedged (RM#22/8174339710).
# Cache each board's comments for the life of one read transaction (`_dev_reads_once`) — one command
# — so a command that consults the board per card walks it once, and a fresh transaction (the next
# command, or a unit test's next read) starts clean instead of serving a walk taken before the board
# changed outside this transaction (a test's direct state write, #6579).
def _dev_comments(ctx, board):
    """This board's comments, walked at most once per read transaction (`_dev_reads_once`), so one
    command reads the board once however many cards, holder checks or acceptances consult it. The
    tuple is shared, so callers must treat it as read-only."""
    endpoint = f"/repos/{ctx.repository}/issues/{board['number']}/comments"

    def walk():
        return tuple(_dev_comment_pages(endpoint, board))

    reads = _DEV_READS
    if reads is None:
        return walk()
    # Page reads have their own send budget. Never hold a send slot across a walk.
    return _dev_shared_read(reads, ("comments", endpoint), walk).result()


def _dev_comment_pages(endpoint, board):
    """A board's comments. On the stock reader, only what changed since the last walk (#4932): a
    busy board of 13 pages is read whole on a miss and by one short page otherwise. A replaced
    reader or page walk, or a host with the cache off, walks every page as `_dev_pages` does."""
    import gh_cache
    if _dev_api is not _DEV_API_READER or _dev_pages is not _DEV_PAGES_READER or not gh_cache.enabled():
        return _dev_pages(endpoint)
    count = board.get("comments")
    result = gh_cache.get_comment_pages(endpoint + "?per_page=100", expected=count if type(count) is int else None,
                                        board_updated=board.get("updated_at"))
    if not isinstance(result, list) or any(not isinstance(item, dict) for item in result):
        raise ValueError("GitHub REST returned malformed evidence")
    return result


def _dev_parse_message(workspace, body):
    from otto.boards import parse_message

    message = parse_message(body, extra_types=workspace.config.board_type_extensions)
    if not message.from_session or not message.to_session:
        raise ValueError("board message requires from_session and to_session (mailbox format)")
    return message


def _dev_message(workspace, *, run, actor, role, kind, body, marker, to="all",
                 to_session="all", reply_to=None):
    from uuid import uuid5, NAMESPACE_URL
    from otto.boards import BoardMessage, format_message

    # A stable logical message ID also makes a repeated effect harmless.
    message_id = str(uuid5(NAMESPACE_URL, f"{run}:{marker}"))
    return format_message(BoardMessage(
        run=run, message_id=message_id, from_role=role, to_role=to,
        message_type=kind, reply_to=reply_to, body=body,
        from_session=actor, to_session=to_session),
        extra_types=workspace.config.board_type_extensions)


def _dev_board_run(workspace, board):
    body = board.get("body") or ""
    # A board opened by hand repeats its title as the body's first line, ahead of the header.
    first, newline, rest = body.partition("\n")
    if newline and first.rstrip("\r") == board.get("title"):
        body = rest
    return _dev_parse_message(workspace, body).run


def _dev_post(workspace, ctx, board, args, kind, body, marker, role="manager", replace=None,
              reply_to=None):
    document = _dev_message(
        workspace, run=_dev_board_run(workspace, board), actor=args.session,
        role=role, kind=kind, body=body, marker=marker, reply_to=reply_to)
    return _dev_comment(ctx, board, document, marker, replace=replace)


# The footer a GitHub client may append to every comment it posts, after the marker.
_DEV_POST_FOOTER = re.compile(r"\n+---\n_Generated by \[[^\]\n]+\]\([^)\s]+\)_\s*\Z")


def _dev_same_post(posted, expected):
    """True when a posted body is the expected one, allowing a client's appended footer."""
    posted = posted or ""
    return posted == expected or _DEV_POST_FOOTER.sub("", posted) == expected


# The `run` header field of a formatted Dev board message (`_dev_message`, `format_message`).
_DEV_DOCUMENT_RUN = re.compile(r"^run: (.+)$", re.MULTILINE)


def _dev_document_run(document):
    """The `run` a formatted Dev board message was built with, or None."""
    match = _DEV_DOCUMENT_RUN.search(document or "")
    return match.group(1).strip() if match else None


def _dev_managed_board(ctx, board):
    """True when this repository#board is an enrolled managed board segment.

    A managed board (a `board_routing` `segment` row bound to this
    repo#number) refuses a raw native new write: Otto's `comment_issue`
    guard raises "managed board segment: use logical board post for a new
    write". Such a board takes Otto's logical writer instead.
    """
    try:
        from otto.boards import segment_key
        from otto.core.github_names import repository_name
        from otto.effects import _BoardRoutingStore, board_binding
    except ImportError:  # an Otto without the board-routing store has no managed boards
        return False
    try:
        path, _poster = board_binding()
        repo = repository_name(ctx.repository).lower()
        store = _BoardRoutingStore(path)
        return store.metadata("segment", segment_key(repo, board["number"])) is not None
    except Exception:  # an unreadable binding or store is not an enrolled board
        return False


def _dev_send_unconfirmed(marker):
    """True when the shared board store holds no *confirmed* send for `marker`.

    Otto's custody record (`OTTO_BOARD_SEND_STORE`) fences a rerun whose earlier
    `task release` wrote `state='attempted'` (`confirmation IS NULL`) before its
    comment reached the board: a changed `--reason`/branch head then raises
    `operation-collision`, and a lookup that finds nothing raises
    `unknown`/`confirmation`. A fresh board scan is the authority on whether the
    comment exists; this read is the second witness, and recovery is allowed
    only while the local row is unconfirmed. A `confirmed` row — or a store we
    cannot read — keeps the refusal, so custody is never weakened.
    """
    import os
    import sqlite3
    from contextlib import closing

    raw = os.environ.get("OTTO_BOARD_SEND_STORE", "")
    if not raw or not Path(raw).is_absolute():
        # No shared store is bound here, so nothing local fences this operation.
        return True
    path = Path(raw)
    if not path.exists():
        return True
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True,
                                     timeout=10)) as db:
            if db.execute("SELECT name FROM sqlite_master WHERE type='table' "
                          "AND name='sends'").fetchone() is None:
                return True
            row = db.execute("SELECT state, confirmation FROM sends "
                             "WHERE operation_id=?", (marker,)).fetchone()
    except sqlite3.Error:
        # An unreadable store is not evidence of absence: keep the refusal.
        return False
    if row is None:
        return True
    state, confirmation = row
    return confirmation is None and state != "confirmed"


def _dev_comment(ctx, board, document, marker, replace=None):
    from otto.effects import comment_issue, logical_board_comment

    # The Otto marker is an idempotency key, not evidence that an arbitrary
    # differently worded comment is ours. Refuse collisions before any edit,
    # except that a post holding the exact `replace` line is ours to update.
    expected = document if marker in document.splitlines() else document + "\n\n" + marker
    matches = [item for item in _dev_comments(ctx, board)
               if marker in (item.get("body") or "").splitlines()]
    if len(matches) == 1 and not _dev_same_post(matches[0].get("body"), expected) and replace:
        if replace in (matches[0].get("body") or "").splitlines():
            return _dev_edit_comment(ctx, board, matches[0], expected)
    if len(matches) > 1 or (matches and not _dev_same_post(matches[0].get("body"), expected)):
        raise ValueError("board post marker already exists with different content")
    if matches:
        # The exact post (allowing a client's appended footer) is already on
        # the board: a rerun is a no-op. Asking Otto's custody effect would
        # instead fail its readback on the footer, or on content since
        # edited through `replace` above.
        from otto.transitions import Effect

        return Effect(f"comment on {ctx.repository}#{board['number']}: {marker}",
                      "post", lambda: False, lambda: None)
    run = _dev_document_run(document)
    if run and _dev_managed_board(ctx, board):
        # An enrolled board refuses the raw native write above; route the new
        # post through Otto's logical writer, as `otto.boards.post_message` does
        # for a board message that carries its run (`banodoco/otto#929`).
        inner = logical_board_comment(ctx.repository, board["number"], document, marker, run=run)
    else:
        inner = comment_issue(ctx.repository, board["number"], document, marker)
    if not matches:
        # Recovery path: a rerun after an earlier attempt bound this operation
        # in the shared store but its comment never reached the board. Otto's
        # custody layer re-raises instead of reposting, in two flavours: a
        # readback that cannot reach the provider (`unknown`, or the transport's
        # `comment unavailable`), and a custody refusal that binds different
        # content (`operation-collision`) or a mismatched provider identity
        # (`confirmation`). Repost only when a fresh scan still shows no marker,
        # and — for a custody refusal — only while the earlier attempt never
        # confirmed (`state='attempted'`, `confirmation IS NULL`), so a live
        # marker, a competing writer, or a confirmed post is never duplicated.
        from otto.transitions import Effect

        def located():
            return [item for item in _dev_comments(ctx, board)
                    if marker in (item.get("body") or "").splitlines()]

        def _missing_evidence(exc):
            # The post's readback cannot reach the provider: the comment was
            # never created or has since vanished. Reposting the exact content is
            # the documented recovery, and a confirmed row still binds this same
            # operation, so this branch is not gated on the store witness.
            return (getattr(exc, "code", None) == "unknown"
                    or "comment unavailable" in str(exc))

        def _custody_refusal(exc):
            # Otto refuses a rerun that binds this marker to different content
            # (`operation-collision`) or whose recorded provider identity no
            # longer matches lookup (`confirmation`). #6515: when the earlier
            # attempt never confirmed, that is a dead attempt, not a competing
            # writer, so it is safe to repost while the board still shows no
            # marker. A confirmed row keeps the refusal.
            return getattr(exc, "code", None) in ("operation-collision", "confirmation")

        def _recoverable(exc):
            return _missing_evidence(exc) or _custody_refusal(exc)

        def _stale_attempt():
            return not located() and _dev_send_unconfirmed(marker)

        def needed():
            try:
                return inner.needed()
            except Exception as exc:
                if _missing_evidence(exc) and not located():
                    return True
                if _custody_refusal(exc) and _stale_attempt():
                    return True
                raise

        def apply():
            try:
                return inner.apply()
            except Exception as exc:
                if not _recoverable(exc):
                    raise
                current = located()
                if current:
                    if _dev_same_post(current[0].get("body"), expected):
                        return _dev_message_link(ctx, board, current[0])
                    raise ValueError("board post marker already exists with different content")
                if _custody_refusal(exc) and not _dev_send_unconfirmed(marker):
                    raise
                endpoint = f"/repos/{ctx.repository}/issues/{board['number']}/comments"
                result = _dev_api("POST", endpoint, {"body": expected})
                url = result.get("html_url") if isinstance(result, dict) else None
                if (not isinstance(result, dict) or result.get("body") != expected
                        or not isinstance(url, str)
                        or not url.endswith(f"#issuecomment-{result.get('id')}")):
                    raise ValueError(
                        "GitHub comment post returned no confirmed comment; inspect before retry")
                return url

        return Effect(inner.name, "post", needed, apply)
    return inner


def _dev_edit_comment(ctx, board, item, body):
    from otto.transitions import Effect

    endpoint = f"/repos/{ctx.repository}/issues/comments/{item['id']}"

    def needed():
        current = _dev_api("GET", endpoint)
        return not isinstance(current, dict) or current.get("body") != body

    def apply():
        if not needed():
            return None
        result = _dev_api("PATCH", endpoint, {"body": body})
        url = result.get("html_url") if isinstance(result, dict) else None
        if not isinstance(url, str) or not url.endswith(f"#issuecomment-{item['id']}"):
            raise ValueError("GitHub PATCH returned no confirmed comment URL; inspect before retry")
        return url

    return Effect(f"update comment {item['id']} on {ctx.repository}#{board['number']}", "post", needed, apply)


def _dev_verdict_post(ctx, board, link):
    """The verdict post a review row's Progress links, and the board carrying it: the recorded
    board's, or a board the plan left when it changed lanes after its review."""
    hit = _DEV_COMMENT_LINK.fullmatch(link)
    named = board
    if hit and hit[1].casefold() == ctx.repository.casefold() and int(hit[2]) != board["number"]:
        earlier = [issue for issue in _dev_earlier_boards(ctx, board)
                   if issue.get("number") == int(hit[2])]
        named = earlier[0] if earlier else None
    if named is None:
        raise _DevProblem("evidence must link a comment on the recorded plan board",
                          "dispatcher: pass the link to the comment on this plan's board, then rerun")
    return _dev_linked_comment(ctx, named, link), named


def _dev_message_link(ctx, board, item):
    number = item.get("id")
    if type(number) is not int or number < 1:
        raise ValueError("board evidence has no positive comment ID")
    return f"https://github.com/{ctx.repository}/issues/{board['number']}#issuecomment-{number}"


def _dev_linked_comment(ctx, board, link):
    hit = _DEV_COMMENT_LINK.fullmatch(link)
    if not hit or hit[1].casefold() != ctx.repository.casefold() or int(hit[2]) != board["number"]:
        raise _DevProblem("evidence must link a comment on the recorded plan board",
                          "dispatcher: pass the link to the comment on this plan's board, then rerun")
    matches = [item for item in _dev_comments(ctx, board) if item.get("id") == int(hit[3])]
    if len(matches) != 1:
        raise _DevProblem("linked board comment is missing or ambiguous",
                          "dispatcher: pass the link to the comment on this plan's board, then rerun")
    return matches[0]


def _dev_claim_manager(ctx, args):
    """The plan's recorded manager. A lane with a dispatcher lets its orchestrator activate a plan
    with no manager; every other plan names one."""
    if args.manager is None:
        if not _dev_dispatcher(ctx):
            raise ValueError("plan claim needs --manager, the plan's recorded manager session "
                             "(only a lane with a Dispatcher line activates a plan without one)")
        return None
    manager = _dev_token(args.manager, "manager")
    _dev_require_role(ctx.workspace, ctx, "manager", manager)
    return manager


def _dev_claim_ready(workspace, args):
    from checks import run_start_record_errors

    ctx = _dev_context(workspace, args)
    errors = run_start_record_errors(workspace.root, (ctx.path / "inputs.md").as_posix(),
                                     ctx.inputs, require_authorized=True)
    if errors:
        return errors
    manager = _dev_claim_manager(ctx, args)
    owner = args.session if ctx.lane else manager
    status = ctx.fields["Status"]
    if status == "active":
        # Plans activated by hand name their owner in prose ("h3-orchestrator,
        # session [`session_…`](…)"); claim rewrites the line to the bare id.
        if not re.search(rf"(?<![\w-]){re.escape(owner)}(?![\w-])", ctx.fields["Owner"]):
            return [f"active plan belongs to a different recorded accountable session: its Owner line "
                    f"does not name {owner!r}; if that session owns it now, record it there first"]
        return []
    if status != "queued":
        return ["plan claim requires a queued plan (start-session)"]
    found = _DEV_READY_LINE.findall(ctx.inputs)
    digest = _dev_readiness_digest(workspace, ctx.path)
    if len(found) != 1 or f"sources sha256:{digest}" not in found[0]:
        return ["plan ready: record the current Readiness checklist before claim"]
    return _dev_readiness(workspace, args)


def _dev_review_limits_at_claim(workspace, args):
    from tempfile import TemporaryDirectory
    from otto.checks import Context
    from checks import REGISTRY

    ctx = _dev_context(workspace, args)
    projects = _dev_relative(workspace, "projects")
    # The existing review-limits check intentionally skips queued plans.
    # Check the real rule on the prospective active record, without mutating
    # the live tree. Also retain diagnostics for already active plans.
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for folder in _dev_project_folders(workspace):
            for name in ("plan.md", "inputs.md", "tasks.md"):
                relative = projects / folder / name
                if not (workspace.root / relative).exists():
                    continue
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                body = _dev_read(workspace, relative)
                if relative == ctx.path / "plan.md":
                    body = _dev_replace_field(body, "Status", "active")
                target.write_text(body, encoding="utf-8")
        check = next(entry for entry in REGISTRY if entry.id == "review-limits")
        return check.run(Context(root))



def _dev_board_link_pattern(ctx):
    # A comment link (a ruling, a decision) points into an issue but is not a
    # board link; only bare issue links name a board.
    return r"https://github\.com/" + re.escape(ctx.repository) + r"/issues/([1-9]\d*)(?![\d#])"


def _dev_inputs_board_links(ctx):
    """A plan outside a lane: its inputs.md board links, and whether inputs.md labels them.

    The `Board:` field is the tool's own record of the board and wins. Without it, Run start may
    name more than the board ("Board [#2757]; reports to [#2696]", Plan 124): the link it labels
    as the board wins, else every bare link counts, unlabelled."""
    pattern = _dev_board_link_pattern(ctx)
    value = _dev_field(ctx.inputs, "Board") or ""
    values = {int(n) for n in re.findall(pattern, value, re.I)}
    if values:
        return values, True
    labelled = r"\bboard(?:\s+is)?:?\s+(?:\[[^\]\n]*\]\()?" + pattern
    values = {int(n) for n in re.findall(labelled, ctx.run_start, re.I)}
    if values:
        return values, True
    return {int(n) for n in re.findall(pattern, ctx.run_start, re.I)}, False


def _dev_board_labelled(ctx):
    """Whether a plan outside a lane labels its board link in its own inputs.md."""
    return not ctx.lane and _dev_inputs_board_links(ctx)[1]


def _dev_board_reference(ctx):
    """The documented board link, if the start record already has one."""
    pattern = _dev_board_link_pattern(ctx)
    if ctx.lane:
        roles = _dev_section(ctx.lane_text, "Roles")
        dedicated = re.findall(rf"(?m)^[-*] \*\*(?:Manager|Plan) board, Plan 0*{ctx.number}:\*\* (.+)$", roles)
        candidates = dedicated[:]
        for line in roles.splitlines():
            if not re.match(r"^[-*]\s+\*\*Managers?:\*\*", line):
                continue
            # Extract the board following this plan's named manager, not a
            # neighbouring manager's board in the same list.
            match = re.search(
                rf"\x60[^\x60]*[-_]p?0*{ctx.number}[-_][^\x60]*manager[^\x60]*\x60"
                r"\s*\(board (.*?)\)\s*(?:\x60|,|and|\.|$)", line, re.I)
            if match:
                candidates.append(match[1] + ")")
        if not candidates:
            return None
        values = {int(n) for item in candidates for n in re.findall(pattern, item, re.I)}
    else:
        values, _labelled = _dev_inputs_board_links(ctx)
    if len(values) > 1:
        raise _DevBoardError("ambiguous recorded manager board link")
    return next(iter(values), None)


def _dev_board_pending(ctx):
    """Whether a prior invocation may have posted without recording its URL."""
    marker = f"<!-- otto:plan:{ctx.number}:board-pending -->"
    source = ctx.lane_text if ctx.lane else ctx.inputs
    return marker in source


def _dev_board_pending_effect(workspace, ctx):
    from otto.effects import record_from_template
    from otto.transitions import Effect

    target = ctx.lane_path if ctx.lane else ctx.path / "inputs.md"
    old = ctx.lane_text if ctx.lane else ctx.inputs
    marker = f"<!-- otto:plan:{ctx.number}:board-pending -->"
    title = _dev_board_title(ctx)

    def wanted():
        if _dev_board_reference(ctx) is not None or _dev_board(ctx, missing=True) is not None:
            return False
        if marker in old:
            return False
        # Check the insertion anchor before any board is posted.
        if ctx.lane:
            if not re.search(r"(?m)^## Standing rulings\s*$", old):
                raise ValueError("lane brief has no end of Roles section")
        elif not re.search(r"(?m)^## Owner decisions\s*$", old):
            raise ValueError("inputs.md has no Owner decisions heading")
        return True

    def apply():
        if ctx.lane:
            anchor = re.search(r"(?m)^## Standing rulings\s*$", old)
        else:
            anchor = re.search(r"(?m)^## Owner decisions\s*$", old)
        line = f"<!-- otto:plan:{ctx.number}:board-pending --> Board creation may be in progress: {title}. Inspect before retrying.\n\n"
        body = old[:anchor.start()] + line + old[anchor.start():]
        return record_from_template(workspace.root, target, body, previous=old).apply()

    return Effect(f"record pending plan board creation in {target}", "change", wanted, apply)


def _dev_board_record_effect(workspace, ctx, created_number=None):
    from otto.effects import record_from_template
    from otto.transitions import Effect

    target = ctx.lane_path if ctx.lane else ctx.path / "inputs.md"
    old = ctx.lane_text if ctx.lane else ctx.inputs
    existing = _dev_board_reference(ctx)

    def wanted(number):
        link = f"https://github.com/{ctx.repository}/issues/{number}"
        if existing is not None:
            if existing != number:
                raise ValueError("canonical board differs from the recorded board link")
            return old
        if ctx.lane:
            # The start-session workstream records lane board links in Roles.
            anchor = re.search(r"(?m)^## Standing rulings\s*$", old)
            if not anchor:
                raise ValueError("lane brief has no end of Roles section")
            line = f"- **Manager board, Plan {ctx.number}:** {link}\n\n"
        else:
            # The board link is an administrative field adjacent to the
            # owner-authorized Run start; never replace the owner's go.
            anchor = re.search(r"(?m)^## Owner decisions\s*$", old)
            if not anchor:
                raise ValueError("inputs.md has no Owner decisions heading")
            line = f"- **Board:** {link}\n\n"
        return old[:anchor.start()] + line + old[anchor.start():]

    def needed():
        board = (_dev_board(ctx, number=created_number[0]) if created_number and created_number[0]
                 else _dev_board(ctx, missing=True))
        if board is None:
            if existing is not None:
                raise ValueError("recorded board link does not resolve to the canonical board")
            wanted(1)  # preflight format only; never publish this placeholder
            return True
        pending = f"<!-- otto:plan:{ctx.number}:board-pending -->" in old
        return pending or wanted(board["number"]) != old

    def apply():
        board = (_dev_board(ctx, number=created_number[0]) if created_number and created_number[0]
                 else _dev_board(ctx))
        current = (workspace.root / target).read_text(encoding="utf-8")
        previous = current
        marker = f"<!-- otto:plan:{ctx.number}:board-pending -->"
        current = re.sub(rf"(?m)^{re.escape(marker)}[^\n]*(?:\n\n)?", "", current)
        if ctx.lane:
            anchor = re.search(r"(?m)^## Standing rulings\s*$", current)
            line = f"- **Manager board, Plan {ctx.number}:** https://github.com/{ctx.repository}/issues/{board['number']}\n\n"
        else:
            anchor = re.search(r"(?m)^## Owner decisions\s*$", current)
            line = f"- **Board:** https://github.com/{ctx.repository}/issues/{board['number']}\n\n"
        if not anchor:
            raise ValueError("board link record has no insertion heading")
        updated = (current if existing is not None
                   else current[:anchor.start()] + line + current[anchor.start():])
        return record_from_template(workspace.root, target, updated, previous=previous).apply()

    return Effect(f"record canonical plan board in {target}", "change", needed, apply)


def _dev_claim_effects(workspace, args):
    from otto.effects import create_issue, record_from_template
    from otto.transitions import Effect

    ctx = _dev_context(workspace, args)
    title = _dev_board_title(ctx)
    if _dev_board_pending(ctx) and _dev_board_reference(ctx) is None:
        start = "the lane brief's Roles" if ctx.lane else "inputs.md"
        raise ValueError(f"board creation may have succeeded; inspect {title!r} on GitHub, then record "
                         f"its link in {start} and retry, or delete the board-pending line there if no "
                         "board exists")
    board = _dev_board(ctx, missing=True)
    owner = args.session if ctx.lane else args.manager
    plan = _dev_replace_field(ctx.plan, "Status", "active")
    plan = _dev_replace_field(plan, "Owner", owner)
    effects = []
    # Scope the send marker by the board it opens. Plan numbers repeat across
    # releases, so an unscoped `otto:plan:<N>:board` collides with a historical
    # lane's board for the same number (Release 17 boards #3162/#3168 for plans
    # 126/125), and the fail-closed marker scan then refuses the new claim. The
    # marker is only the send-operation identity — a board is discovered by its
    # title — so scoping it cannot hide an existing board.
    scope = f"lane-{ctx.lane['lane']}" if ctx.lane else f"release-{ctx.release}"
    marker = f"<!-- otto:plan:{ctx.number}:board:{scope} -->"
    budget = _dev_field(ctx.inputs, "Review rounds")
    if args.manager is None:
        launch = (f"Plan {ctx.number} is activated by {args.session} with no plan manager: "
                  f"{ctx.path.as_posix()}/inputs.md and tasks.md; Review rounds: {budget}. "
                  "Its lane's dispatcher takes its cards.")
        to_role, to_session = "orchestrator", args.session
    else:
        launch = (f"Manager {args.manager}: follow the astrid-dev-manager skill, "
                  f"{ctx.path.as_posix()}/inputs.md and tasks.md; "
                  f"Review rounds: {budget}. Start only on the owner's launch.")
        to_role, to_session = "manager", args.manager
    created_number = [None]
    if board is None:
        effects.append(_dev_board_pending_effect(workspace, ctx))
        body = _dev_message(
            workspace, run=f"release-{ctx.release}-plan-{ctx.number}",
            actor=args.session, role=_dev_claim_role(ctx, args), kind="STATUS",
            to=to_role, to_session=to_session, body=launch, marker=marker)
        create = create_issue(ctx.repository, title, body, marker)

        def apply_create():
            url = create.apply()
            if url is not None:
                match = re.fullmatch(
                    rf"https://github\.com/{re.escape(ctx.repository)}/issues/([1-9]\d*)", url)
                if not match:
                    raise ValueError("create issue returned an invalid canonical board URL")
                created_number[0] = int(match[1])
            return url

        effects.append(Effect(create.name, create.kind, create.needed, apply_create))
    record = record_from_template(workspace.root, ctx.path / "plan.md", plan, previous=ctx.plan)
    def apply_claim():
        changed = record.apply()
        if changed is None:
            return None
        current = _dev_board(ctx, number=created_number[0]) if created_number[0] else _dev_board(ctx)
        return f"{changed}; {launch} Board: https://github.com/{ctx.repository}/issues/{current['number']}"
    # This receipt describes an actual record change, not a session launch.
    effects += [_dev_board_record_effect(workspace, ctx, created_number),
                Effect(record.name + "; " + launch, "change", record.needed, apply_claim),
                _dev_catalog_effect(workspace, ctx.path, plan)]
    return tuple(effects)


def _dev_claim_problems(ctx, row, holder, closures=None):
    """What blocks `holder` (None: a new holder) from claiming an open card. `closures` are the plan
    board's tool closes (`_dev_board_closures`) when the caller has read them already."""
    _dev_check_dependencies(ctx, row, closures)
    if _dev_is_38_continuation(ctx, row):
        original, held, closed = _dev_38_continuation_state(row)
        if closed:
            return [f"{row.task_id}: already closed"]
        if held and held != holder:
            return [f"{row.task_id}: already held by {held}; resolve its reservation"]
        main_progress = _dev_38_main_progress(ctx, row)
        if main_progress not in {original, row.progress}:
            return [f"{row.task_id}: canonical Progress on main differs; refresh before claim"]
        _dev_38_source_evidence(ctx, row, check_live_ref=main_progress == original)
        return []
    held = _DEV_HOLDER.search(row.progress)
    if held and held[1] != holder:
        return [f"{row.task_id}: already held by {held[1]}; resolve its reservation"]
    hold = None if held else _DEV_RECORDED_HOLD.match(row.progress)
    if hold:
        return [f"{row.task_id}: Progress records a hold ({hold[1]} {hold[2].strip()}); "
                "whoever writes the plan's tasks.md clears it to [ ] before a claim"]
    if not held and not _dev_unclaimed_progress(row.progress):
        hint = ""
        if (row.progress.startswith("[ ] ") and not row.progress.startswith("[ ] — ")
                and _DEV_OPEN_NOTE.fullmatch("[ ] — " + row.progress[4:])):
            # An open note that names a merge or a READY-PROOF must say it is history.
            hint = ("; a note that names a merge or READY-PROOF is written "
                    "'[ ] — <note>' (with the dash)")
        return [f"{row.task_id}: Progress is not an unclaimed cell; resolve recorded state first{hint}"]
    return []


def _dev_unclaimed_progress(progress):
    """Whether a Progress cell with no holder is one a claim accepts as open."""
    # A bare "Release N" Progress only places the row in a release: it is open.
    return (progress in {"[ ]", "", "[ ] blocking"}
            or re.fullmatch(r"Release \d+", progress) is not None
            or _DEV_CARRIED_OPEN.fullmatch(progress) is not None
            or _DEV_CARRIED_NOTE.fullmatch(progress) is not None
            or _DEV_OPEN_NOTE.fullmatch(progress) is not None)


def _dev_task_claim_guard(workspace, args):
    ctx = _dev_context(workspace, args)
    row = _dev_task_row(ctx, args.card)
    if ctx.fields["Status"] != "active":
        return ["task claim requires an active authorized plan (start-session)"]
    _dev_token(args.holder, "holder")
    if _DEV_REVIEW.fullmatch(row.task_id) or _dev_closed(row, ctx):
        return [f"{row.task_id}: claim an open non-review task card"]
    # The guard only reads, so its GitHub reads go together as `task ready`'s do: a dependency
    # closed on a board the plan left is found by listing the repository's issues.
    with _dev_reads_once():
        closures = _dev_plan_closures(ctx)
        closure = closures.get(row.task_id)
        if closure:
            # The board is where the close is read (`task ready`, `plan complete`, `release status`
            # all take it from there); main's row catches up in the next records PR that touches it.
            return [f"{row.task_id}: closed on the plan board ({closure['url'] or 'comment ' + closure['id']}); "
                    "nothing to claim"]
        # A holder the board released no longer holds the card, though main still names it.
        if _dev_names_releasable_holder(ctx, row):
            row = _dev_admission_row(ctx, row, _dev_plan_posts(ctx))
        # A holder released from this card may claim it again: the new RESERVATION takes its own
        # marker (`_dev_reservation_key`), so it is posted and holds the card (H3 TS-M-agent, #2090).
        return (_dev_claim_problems(ctx, row, args.holder, closures)
                + _dev_reservation_problems(ctx, row, args.holder))


def _dev_card_answer(kind, card):
    """A RELEASE, MERGED, READY-PROOF or BLOCKED body line naming exactly `card`: the id is
    followed by whitespace or the line's end, so `MERGED CC-12.1` does not answer CC-12 and a
    proof's prose mention of another card is not evidence for it (#3192 7603940397)."""
    return re.compile(rf"(?m)^{kind} {re.escape(card)}(?=[ \t]|$)")


def _dev_release_holder(kind, card, body):
    """The holder a RELEASE post frees for `card` (`RELEASE <card> holder: <holder>`, the form
    `task release` writes, re-point included), or None when the post names none: a MERGED, and a
    RELEASE written by hand without the holder line, free whatever holds the card."""
    if kind == "MERGED":
        return None
    found = re.search(rf"(?m)^{kind} {re.escape(card)} holder: (\S+)[ \t]*$", body)
    return found[1] if found else None


def _dev_marker_without_release(ctx, board, marker, card):
    """Whether a live post carries `marker` yet is no answer to `card`'s RESERVATION.

    The RELEASE marker is keyed on `(plan, card, holder)`, so any post carrying it collides with
    the canonical RELEASE `task release` writes — including a hand-written narrative that names
    the card only in prose (`**RELEASE `145/TH-3a`** — …`), which `_dev_open_reservation` reads
    as no answer and so strands its holder. Such a post is not this operation's artifact: the
    RELEASE is keyed by the RESERVATION it answers instead (#4080/8279896918)."""
    answer = _dev_card_answer("(?:RELEASE|MERGED)", card)
    for item in _dev_comments(ctx, board):
        body = item.get("body") or ""
        if marker in body.splitlines() and not answer.search(body):
            return True
    return False


def _dev_holder_reservations(ctx, board, card, holder):
    """`holder`'s RESERVATION posts for `card` on the plan board, oldest first, each as
    (comment, answer id or None): the id of the RELEASE or MERGED post that answers it."""
    marker = f"<!-- otto:plan:{ctx.number}:task:{card}:holder:{holder} -->"
    release = re.compile(rf"(?m)^RELEASE {re.escape(card)} holder: {re.escape(holder)}$")
    found, ids = [], set()
    for item in sorted(_dev_comments(ctx, board), key=lambda found: found.get("id") or 0):
        body = item.get("body") or ""
        fields = dict(_DEV_HEADER_FIELD.findall(body.split("\n\n", 1)[0]))
        if fields.get("type") == "STATUS" and marker in body.splitlines():
            found.append([item, None])
            ids = {str(item.get("id") or 0), fields.get("message_id", "")} - {""}
        elif found and found[-1][1] is None and fields.get("type") in ("RELEASE", "MERGED") and (
                fields.get("reply_to") in ids or release.search(body)):
            found[-1][1] = str(item.get("id") or 0)
    return [tuple(pair) for pair in found]


def _dev_reservation_key(ctx, board, card, holder):
    """The idempotency marker of `holder`'s claim of `card`. The first claim's is the RESERVATION
    marker itself. Once a RELEASE or MERGED post answers a holder's RESERVATION, that marker is
    on the board already, so claiming the card again under the same name would post nothing and
    the card would look free; the new RESERVATION carries the plain marker line in its body and
    is keyed by the answer it follows, `<!-- otto:plan:<N>:task:<card>:reclaim:<holder>:<id> -->`.
    A retry while that RESERVATION is open reuses its key."""
    plain = f"<!-- otto:plan:{ctx.number}:task:{card}:holder:{holder} -->"
    reservations = _dev_holder_reservations(ctx, board, card, holder)
    if not reservations:
        return plain
    latest, answer = reservations[-1]
    if answer is None:
        key = re.search(rf"(?m)^<!-- otto:plan:{ctx.number}:task:{re.escape(card)}:reclaim:"
                        rf"{re.escape(holder)}:\d+ -->$", latest.get("body") or "")
        return key[0] if key else plain
    return f"<!-- otto:plan:{ctx.number}:task:{card}:reclaim:{holder}:{answer} -->"


def _dev_open_reservation(ctx, board, card):
    """The holder of the card's open RESERVATION on the plan board that no RELEASE or MERGED post
    answers, or None: the same holder selection `_dev_holder_states` makes, so the reader and
    `task release` agree. A RELEASE frees only the holder it names, so one naming another holder
    answers that holder's claim and ends nothing here, and a different-holder duplicate RESERVATION
    never displaces the incumbent whose own claim is still open (`task claim` refuses it,
    `_dev_reservation_problems`). A retry by the incumbent keeps it, and a MERGED or an unnamed
    RELEASE frees whatever holds the card; once freed, a later claim is the holder again
    (`_dev_reservation_key`). The board, not the checkout, is what two claims from fresh checkouts
    share."""
    marker = re.compile(rf"(?m)^<!-- otto:plan:{ctx.number}:task:{re.escape(card)}:holder:(\S+) -->$")
    answer = _dev_card_answer("(?:RELEASE|MERGED)", card)
    holder = None
    for item in sorted(_dev_comments(ctx, board), key=lambda found: found.get("id") or 0):
        body = item.get("body") or ""
        reservation = marker.search(body)
        kind = _dev_post_fields(body).get("type")
        if reservation and kind == "STATUS":
            # One open RESERVATION per card: a claim while another holder's is open is refused, so
            # its post must not re-point the card and strand the holder still working on it
            # (Plan 17 38-L6, #2686 7606334471).
            if holder is None or holder == reservation[1]:
                holder = reservation[1]
            continue
        if holder and kind in ("RELEASE", "MERGED") and answer.search(body):
            # Only the holder the RELEASE frees loses its hold: a RELEASE naming another holder
            # answers that holder's claim, and a MERGED or hand-written RELEASE names none.
            named = _dev_release_holder(kind, card, body)
            if named is None or named == holder:
                holder = None
    return holder


def _dev_holder_chain(ctx, board, card):
    """The card's holder chain on the plan board: one (holder, comment id) per RESERVATION post,
    oldest first. A RELEASE ends a holder's hold and a later RESERVATION re-points the card; the
    current holder is `_dev_open_reservation`, every other name here held the card before it."""
    marker = re.compile(rf"(?m)^<!-- otto:plan:{ctx.number}:task:{re.escape(card)}:holder:(\S+) -->$")
    chain = []
    for item in sorted(_dev_comments(ctx, board), key=lambda found: found.get("id") or 0):
        body = item.get("body") or ""
        reservation = marker.search(body)
        if reservation and _dev_post_fields(body).get("type") == "STATUS":
            chain.append((reservation[1], item.get("id") or 0))
    return chain


def _dev_earlier_holder(chain, name, current, posted):
    """Whether `name` held the card before `current` (None: nobody holds it now) on the board's
    holder chain, by a RESERVATION posted before comment `posted`, its READY-PROOF."""
    if not name or name == current:
        return False
    since = [found for holder, found in chain if holder == name and found < posted]
    if not since:
        return False
    if current is None:
        return True
    return any(holder == current and found > since[0] for holder, found in chain)


def _dev_reservation_problems(ctx, row, holder):
    reserved = _dev_open_reservation(ctx, _dev_board(ctx), row.task_id)
    # The same holder asking again is the retry of its own claim, not a second claimant.
    if reserved and reserved != holder:
        return [f"{row.task_id}: the plan board has a RESERVATION by {reserved} with no RELEASE or "
                "MERGED reply; release it first, even though main does not show it yet"]
    return []


def _dev_unreserved_work(posts, card, plan):
    """Latest worker READY-PROOF/BLOCKED naming `card` on its own evidence line that no later
    RELEASE/MERGED answers. The card comes from that line alone: the leading
    `READY-PROOF <card>`/`BLOCKED <card>` token (`_dev_card_answer`), or, for a repo-first proof
    (`READY-PROOF <repo> task/<plan>/<card> <sha> …`, the shape `_DEV_READY_PROOF` accepts), the
    card's canonical branch on that line. A proof's prose mention of another card is not evidence
    for it (#3192 7603940397)."""
    found = None
    answer = _dev_card_answer("(?:RELEASE|MERGED)", card)
    evidence = _dev_card_answer("(?:READY-PROOF|BLOCKED)", card)
    branch = re.compile(rf"(?m)^READY-PROOF[ \t]+\S+[ \t]+"
                        rf"(?i:task/0*{plan}/{re.escape(card)})(?=[ \t]|$)")
    for post in sorted(posts or (), key=lambda item: int(item["id"])):
        body = post["body"]
        if post["kind"] in {"RELEASE", "MERGED"} and answer.search(body):
            found = None
        elif post["kind"] in {"READY-PROOF", "BLOCKED"} and (evidence.search(body)
                                                             or branch.search(body)):
            found = post
    return found


def _dev_task_ready_lines(workspace, args):
    """Read-only: one READY/HELD/WAITING/CHECK line per open non-review card."""
    # One run reads each GitHub endpoint once and overlaps independent reads (#2696).
    with _dev_reads_once():
        return _dev_task_ready_run(workspace, args)


def _dev_task_ready_run(workspace, args):
    if getattr(args, "held", False) or getattr(args, "lane", None) or getattr(args, "free", None) is not None:
        return _dev_task_holder_lines(workspace, args)
    ctx = _dev_context(workspace, args)
    if ctx.fields["Status"] != "active":
        raise ValueError("task ready requires an active authorized plan (start-session)")
    lines, counts = [], dict.fromkeys(("READY", "HELD", "WAITING", "CHECK", "REVIEW"), 0)
    # The board's MERGED posts close cards before their ticks reach main, and its RESERVATIONs
    # hold cards before main shows a holder; read the board once.
    posts = getattr(args, "posts", None)
    if posts is None:
        posts = _dev_plan_posts(ctx)
    closures = _dev_board_closures(posts, ctx.number)
    # The holders `--held` lists: a RESERVATION no RELEASE or MERGED answers holds its card, so
    # `task claim` refuses it, though main's Progress cell does not name the holder yet (#3162
    # TS-4, Plan 121 CC-13R). Only which cards are held is used here, not their states. A card
    # this release does not own (`_dev_done_cards`: closed, moved, deferred or carried) is not
    # held here either: a stale RESERVATION must not put it back on the board's books.
    board_holders = {state["card"]: state["holder"]
                     for state in _dev_holder_states(posts, ctx.number, set(), None,
                                                     done=_dev_done_cards(ctx))}

    def add(kind, text):
        counts[kind] += 1
        # Guard messages already lead with the card id.
        lines.append(f"{kind} {text.replace(': ' + text.split(':')[0] + ': ', ': ', 1)}")

    def card(row):
        """The (kind, text) line of one row, or None when the row is not a card to list."""
        if _DEV_REVIEW.fullmatch(row.task_id):
            return _dev_review_due(ctx, row, closures)
        # A routed ([~]) or declined row is resolved elsewhere: not a card to claim.
        if _dev_resolved_elsewhere(row, ctx):
            return None
        if row.task_id in closures:
            # `task close` and `task accept` record the close on the plan board, which is where
            # every reader takes it; a row whose tick has not reached this checkout yet owes
            # nothing and is no card to offer or hold (`_dev_board_closed_row` rebuilds the tick).
            return None
        try:
            # A holder released on the board holds nothing, though main's Progress still names it.
            row = _dev_admission_row(ctx, row, posts)
            if _dev_is_38_continuation(ctx, row):
                holder = _dev_38_continuation_state(row)[1]
            else:
                found = _DEV_HOLDER.search(row.progress)
                holder = found[1] if found else None
            holder = holder or board_holders.get(row.task_id)
            if holder:
                return "HELD", f"{row.task_id} by {holder}"
            work = _dev_unreserved_work(posts, row.task_id, ctx.number)
            if work:
                return "CHECK", (f"{row.task_id}: {work['kind']} comment {work['id']} from "
                                 f"{work['sender'] or 'unknown'} has no RESERVATION; claim that worker "
                                 "before resuming or answering it; do not start a duplicate")
            # A hold whose conditions already hold is the orchestrator's or the Lead's to clear or
            # restate, so it is a CHECK and never a silent rewrite here (`_dev_stale_wait`).
            stale = _dev_stale_wait(row, ctx, closures)
            if stale:
                return "CHECK", stale
            # A row carried to a later release, on a recorded hold, or the owner's to run is no card
            # to offer yet (`_dev_recorded_wait`).
            waiting = _dev_recorded_wait(row, ctx)
            if waiting:
                return "WAITING", waiting
            try:
                problems = _dev_claim_problems(ctx, row, None, closures)
            except _DevWaiting as exc:
                return "WAITING", f"{row.task_id} on {exc.waiting}"
            except ValueError as exc:
                try:
                    unclosed = [d.task_id for d in _dev_dependencies(ctx, row)
                                if not _dev_closed(d, ctx) and not _dev_board_closed_row(ctx, d, closures)]
                except ValueError:
                    unclosed = []
                if unclosed:
                    return "WAITING", f"{row.task_id} on {', '.join(unclosed)}"
                return "CHECK", f"{row.task_id}: {exc}"
            if problems:
                return "CHECK", f"{row.task_id}: {'; '.join(problems)}"
            unbranched = _dev_unbranched_repositories(ctx, row)
            if unbranched:
                record = (ctx.lane_path.as_posix() + " Plans and order" if ctx.lane_path
                          else (ctx.path / "inputs.md").as_posix() + " Release and landing")
                return "CHECK", (f"{row.task_id}: names {', '.join(unbranched)}, where {_DEV_NO_PLAN_BRANCH}; "
                                 f"orchestrator: cut release/{ctx.release}/plan-{ctx.number} in "
                                 f"{', '.join(unbranched)} and record it in {record}")
            prose = []
            _dev_dependencies(ctx, row, prose)
            prose = [clause for clause in prose if not _DEV_HAND_CHECKED.search(clause)]
            if not prose or _DEV_HAND_CHECKED.search(row.depends_on):
                return "READY", row.task_id
            # One meaning of READY for every reader (`--free`, the pulse, the orchestrator): a prose
            # condition nobody has confirmed is not READY (Plan 67 CS-4 sat startable for 15 h, H3).
            note = ", ".join(prose)
            if len(note) > 80:
                note = note[:79].rstrip() + "…"
            return "CHECK", (f"{row.task_id}: check by hand: {note}; orchestrator: rewrite it into card ids, "
                             f"or confirm it and add `{_DEV_HAND_CHECKED_FORM}` to its Depends cell")
        except (ValueError, OSError, RuntimeError) as exc:
            return "CHECK", f"{row.task_id}: {exc}"

    # Each card's checks read GitHub on their own; run them together, list them in row order.
    for outcome in _dev_concurrently(card, ctx.rows):
        line = outcome.result()
        if line:
            add(*line)
    lines.append(f"{counts['READY']} ready, {counts['HELD']} held, "
                 f"{counts['WAITING']} waiting, {counts['CHECK']} to check")
    return lines


def _dev_review_due(ctx, row, closures):
    """("REVIEW", text) when a review row has no round yet and every row it names is closed.

    A review row is never a card to claim, so it used to go unlisted; Plan 128 RS1 then sat
    unstarted after CR-3 closed until the Lead noticed it (8 Dec 2026)."""
    if (_dev_closed(row, ctx) or row.progress.startswith(("[~]", "declined: "))
            or re.match(r"(?:moved|deferred) to\b", row.progress, re.I)):
        return None
    used = _DEV_USED.search(row.progress)
    if used and int(used[1]) > 0:
        return None
    try:
        dependencies = _dev_dependencies(ctx, row)
    except ValueError:
        return None
    if not dependencies or any(not _dev_closed(d, ctx) and not _dev_board_closed_row(ctx, d, closures)
                               for d in dependencies):
        return None
    return "REVIEW", (f"{row.task_id} due: {', '.join(d.task_id for d in dependencies)} closed; "
                      "start round 1 with `review start` this tick")


_DEV_STALE_MINUTES = 60
_DEV_CHAT_LINK = re.compile(r"https://chatgpt\.com/c/[A-Za-z0-9-]+")
_DEV_OPEN_STATES = {"unstarted", "active", "stale", "nudged", "resume admitted"}
_DEV_HEADER_FIELD = re.compile(r"(?m)^([A-Za-z_]+):[ \t]*(.*?)[ \t]*$")
_DEV_REPOSITORIES = re.compile(r"\b(astrid-dev|astrid-agent|astrid-app|astrid-runtime|otto|VibeComfy|astrid-pinokio)\b")

# Release 18 pack proof venues: external pack repositories with no Astrid plan branch, proved on
# their own PR checks and landed by a PR into that repository's integration branch
# (releases/18/briefs/steerable-motion.md, "Pack-PR proof venue"). Steerable-Motion keeps a release
# main (`release/<N>/main`, never frozen legacy `main`); poms_packs has no release branch and lands
# on `main`, pinning its approved PR commits. Their cards close on a receipt comment that names the
# merge, not an Actions run.
_DEV_PACK_VENUES = {"steerable-motion": "release/{release}/main", "poms_packs": "main"}
_DEV_PACK_VENUE_NAMES = re.compile(
    r"(?i)\b(" + "|".join(re.escape(venue) for venue in _DEV_PACK_VENUES) + r")\b")


def _dev_pack_venue_pairs(ctx, row):
    """{repository: integration branch} for the pack proof venues this card writes in: each venue's
    own branch — `release/<N>/main` for a pack with a release main, `main` for a pack without one."""
    text = re.sub(r"https?://\S+", "", f"{row.outcome} {row.scope}")
    owner = ctx.repository.split("/", 1)[0].casefold()
    return {f"{owner}/{venue.casefold()}": _DEV_PACK_VENUES[venue.casefold()].format(release=ctx.release)
            for venue in _DEV_PACK_VENUE_NAMES.findall(text)}


def _dev_pack_venue_branch(ctx, repository):
    """Integration branch for a pack-PR proof venue recorded on this plan, or None."""
    repo = repository.casefold()
    if repo not in _dev_pack_pr_repositories(ctx):
        return None
    template = _DEV_PACK_VENUES.get(repo.rsplit("/", 1)[-1])
    return template.format(release=ctx.release) if template else None


def _dev_card_repositories(row):
    """The repositories a card's outcome and scope name. A link (a board comment, a run) or an
    issue reference (`astrid-dev#3031`) names where evidence is, not where the card writes, so
    both are left out."""
    return _dev_literal_repositories(f"{row.outcome} {row.scope}")


def _dev_literal_repositories(text):
    text = re.sub(r"https?://\S+", "", text)
    # A JSON filename such as config/astrid-runtime.json is not a repository.
    # Keep any explicit repository prefix or separate mention in the same card.
    text = re.sub(r"(?<=/)[\w-]+\.json\b", "", text)
    return set(_DEV_REPOSITORIES.findall(re.sub(r"\b[A-Za-z0-9_.-]+#\d+", "", text)))


# A standard alias labels the paths after it as a repository name does in `landing_scope.scope_paths`:
# a backticked path or a bare file follows it (`Agent astrid/x.py`, `App `src/y.ts``, as Plans 136 and
# 140 write them). One in prose (`Dev evidence`, `the existing App and CLI`) names no repository.
_ALIAS_LABEL = re.compile(r"(?<![\w/-])(" + "|".join(_DEV_LEGACY_REPOSITORIES) + r")(?![\w/-])(?=\s+`|\s+" + landing_scope.BARE_PATH + ")")
# `landing_scope.scope_paths` recognises a repository name only as `landing_scope.REPOSITORIES` spells it
# (`VibeComfy`), never as the alias's casefolded target spells it (`vibecomfy`).
_SCOPED_NAMES = {alias: next(name for name in landing_scope.REPOSITORIES
                             if name.casefold() == repo.rsplit("/", 1)[-1].casefold())
                 for alias, repo in _DEV_LEGACY_REPOSITORIES.items()}


def _dev_without_link_destinations(text):
    return re.sub(r"\]\([^)]*\)", "]", text or "")


def _dev_dispatch_scope(scope):
    """The Scope cell with each alias labelling paths replaced by the repository it names, spelled as
    `landing_scope.REPOSITORIES` spells it, so `landing_scope.scope_paths` keys the paths after an
    alias by that repository, as it does after a literal name."""
    return _ALIAS_LABEL.sub(lambda found: _SCOPED_NAMES[found[1]], _dev_without_link_destinations(scope))


def _dev_dispatch_repositories(row):
    """Short names for dispatch, shared by grant derivation and the worker target gate.

    Only a scope label followed by a path is an alias. Keep the literal reader for
    plan history, where a mention and permission to edit are different questions.
    """
    text = _dev_without_link_destinations(f"{row.outcome} {row.scope}")
    names = {name.casefold() for name in _dev_literal_repositories(text)}
    scope = _dev_dispatch_scope(row.scope)
    names.update(name for name in landing_scope.scope_paths(scope) if name)
    return names


# The CHECK `task ready` gives a card naming a repository its plan records no plan branch for;
# `--free` lists these too, so the orchestrator cuts the branch (#3345, Plan 128 CR-3).
_DEV_NO_PLAN_BRANCH = "the plan records no plan branch"


def _dev_unbranched_repositories(ctx, row):
    """The repositories the card names (`_dev_card_repositories`) for which the plan's branch
    declaration (the lane brief's Plans and order Branches cell, or inputs' Release and landing)
    records no plan branch. A dispatcher cannot start a card in a repository with no plan branch to
    cut its task branch from. A plan with no readable declaration is left to the claim checks."""
    try:
        recorded = {repository.rsplit("/", 1)[-1].casefold() for repository in _dev_branch_pairs(ctx)}
    except ValueError:
        return []
    return sorted(name for name in _dev_card_repositories(row) if name.casefold() not in recorded)


def _dev_post_fields(body):
    """A post's envelope fields, read from its header paragraph: one home for what a post says it
    is. A hand or brokered post may space its header line loosely (`type:  STATUS `), and a reader
    matching that line literally sees no post where this reader sees a STATUS — reporting no holder
    for a card the board (and the dispatcher's own reader) still holds (astrid-dev#6493)."""
    return dict(_DEV_HEADER_FIELD.findall(body.split("\n\n", 1)[0]))


def _dev_board_posts(comments):
    """Mailbox posts on a plan board, oldest first: id, time, header fields, body."""
    posts = []
    for item in sorted(comments, key=lambda found: found.get("id") or 0):
        body = item.get("body") or ""
        fields = _dev_post_fields(body)
        if "type" not in fields:
            continue
        created = item.get("created_at")
        posts.append({"id": str(item.get("id") or 0), "at": datetime.fromisoformat(created.replace("Z", "+00:00"))
                      if created else None, "kind": fields["type"], "sender": fields.get("from_session", ""),
                      "from": fields.get("from", ""),
                      "to": {fields.get("to_session", ""), fields.get("to", "")} - {""},
                      "reply_to": fields.get("reply_to", ""), "message_id": fields.get("message_id", ""),
                      "body": body, "url": item.get("html_url")})
    return posts


def _dev_post_ids(post):
    """The ids a reply may name for a board post: its comment id or its message_id."""
    return {post["id"]} | ({post["message_id"]} if post["message_id"] not in ("", "none") else set())


def _dev_board_closures(posts, plan):
    """Cards the plan board shows closed by `task close` or `task accept`: card -> its MERGED post
    (merge, closed line, comment id and url), the post carrying the tool's marker
    `<!-- otto:plan:<N>:task:<card>:merge:<sha|proof-only|landed:repo@sha> -->`. The same command writes the tick
    in a progress checkout; the tick reaches main only with a progress PR, so until then the board
    is where the close is recorded."""
    marker = re.compile(
        rf"(?m)^<!-- otto:plan:{plan}:task:(\S+?):merge:"
        r"([0-9a-f]{40}|proof-only|landed:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}) -->$")
    closures = {}
    for post in posts:
        found = marker.search(post["body"]) if post["kind"] == "MERGED" else None
        if found:
            closed = [line for line in post["body"].splitlines() if line.startswith("closed:")]
            closures[found[1]] = {"card": found[1], "merge": found[2], "id": post["id"], "url": post.get("url"),
                                  "closed": closed[0] if len(closed) == 1 else ""}
    return closures


def _dev_plan_posts(ctx):
    """`_dev_board_posts` of the plan's own board; none when the board cannot be read, so the
    board then closes and holds nothing, as before the board was consulted.

    A closed board is still read: a plan board is closed at plan completion, but its MERGED
    markers and RELEASE posts remain the evidence a dependency check needs, so a landed
    dependency does not read as unclosed once its own plan's board closes (Plan 17's board
    closing left `47/IP4` blocked on a landed dependency)."""
    try:
        return _dev_board_posts(_dev_comments(ctx, _dev_board(ctx, allow_closed=True)))
    except (ValueError, OSError, RuntimeError):
        return []


def _dev_plan_closures(ctx):
    """`_dev_board_closures` of the plan's own board; none when the board cannot be read, so a
    dependency then reads as unclosed, as it did before the board was consulted."""
    return _dev_board_closures(_dev_plan_posts(ctx), ctx.number)


# The closed lines task accept and task close write on their MERGED post (see
# `_dev_dependency_merge` and `_dev_proof_only_dependency`, which check the same shapes).
_DEV_ACCEPTED_LINE = re.compile(r"closed: accepted by fast-forward, proof (\S+) \(READY-PROOF (\S+)\), "
                                r"((?:also [^;]*; )*)claims left: (\S.*), branch retained at ([0-9a-f]{40})")
_DEV_CLOSED_LINE = re.compile(r"closed: proof (\S+) \(READY-PROOF (\S+)\), review \S.*?(?:, tree matches)?, "
                              r"claims left: (\S.*), (?:plan tip [0-9a-f]{40} merged into release/\d+/main, )?"
                              r"(?:branch deleted|branch retained at [0-9a-f]{40}|no branch \(nothing pushed\))"
                              r"(?:, worktree removed)?")
_DEV_LANDED_CLOSED_LINE = re.compile(
    r"closed: proof (\S+) \(READY-PROOF (\S+)\), review \S.*?, claims left: (\S.*), "
    r"prior landing (release/\d+/main)")
_DEV_RECORDS_LANDED_CLOSED_LINE = re.compile(
    r"closed: proof (\S+) \(READY-PROOF (\S+)\), review \S.*?, claims left: (\S.*), "
    r"records PR (\S+) on main; accepted receipt (\S+)")


def _dev_closure_progress(closure):
    """The Progress tick task accept or task close wrote with this MERGED post, rebuilt from its
    closed line, or None when the line is not one the tool writes."""
    merge, line = closure["merge"], closure["closed"]
    landed = re.fullmatch(r"landed:([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@([0-9a-f]{40})", merge)
    if landed:
        records = _DEV_RECORDS_LANDED_CLOSED_LINE.fullmatch(line)
        if records:
            proof, ready, claims, _pull, receipt = records.groups()
            return (f"[x] landed {landed[1]}@{landed[2]} on main; proof {proof}; "
                    f"accepted receipt {receipt}; READY-PROOF {ready}; claims left: {claims}")
        closed = _DEV_LANDED_CLOSED_LINE.fullmatch(line)
        if not closed:
            return None
        proof, ready, claims, branch = closed.groups()
        return (f"[x] landed {landed[1]}@{landed[2]} on {branch}; accepted receipt {proof}; "
                f"READY-PROOF {ready}; claims left: {claims}")
    accepted = _DEV_ACCEPTED_LINE.fullmatch(line)
    if accepted and accepted[5] == merge:
        run, ready, also, claims = accepted.groups()[:4]
        return f"[x] merged {merge}; READY-PROOF {ready}; proof {run}; {also}claims left: {claims}"
    closed = _DEV_CLOSED_LINE.fullmatch(line)
    if not closed:
        return None
    proof, ready, claims = closed.groups()
    if merge == "proof-only":
        return (f"[x] proof-only, nothing pushed; accepted receipt {proof}; READY-PROOF {ready}; "
                f"claims left: {claims}")
    return f"[x] merged {merge}; READY-PROOF {ready}; proof {proof}; claims left: {claims}"


def _dev_board_closed_row(ctx, row, closures):
    """`row` with the tick its board MERGED post records, when the board closed it but this
    checkout's row is still open (its progress PR has not landed); else None. Dependency checks
    then verify that tick exactly as they verify one on main."""
    from dataclasses import replace

    closure = (closures or {}).get(row.task_id)
    if (not closure or _dev_closed(row, ctx) or _DEV_REVIEW.fullmatch(row.task_id)
            or _dev_is_38_continuation(ctx, row)):
        return None
    progress = _dev_closure_progress(closure)
    return replace(row, progress=progress) if progress else None


def _dev_board_released(posts, plan, card, holder):
    """Whether the plan board released `holder` from `card`: a RELEASE post whose line reads
    `RELEASE <card> holder: <holder>` (as `task release` writes it, a re-point included) after that
    holder's latest RESERVATION of the card. Another holder's RELEASE, or one older than the
    RESERVATION, releases nothing; with no RESERVATION by the holder there is nothing it answers."""
    marker = f"<!-- otto:plan:{plan}:task:{card}:holder:{holder} -->"
    release = re.compile(rf"(?m)^RELEASE {re.escape(card)} holder: {re.escape(holder)}[ \t]*$")
    released = None
    for post in posts or ():
        if post["kind"] == "STATUS" and marker in post["body"].splitlines():
            released = False
        elif released is False and post["kind"] == "RELEASE" and release.search(post["body"]):
            released = True
    return bool(released)


def _dev_names_releasable_holder(ctx, row):
    """Whether main's Progress names a holder a board RELEASE could free (`_dev_admission_row`):
    claim reads the board for that only then (Plan 38's continuation rows keep their own holder)."""
    return (not getattr(row, "rowless", False) and bool(_DEV_HOLDER.search(row.progress))
            and not _dev_is_38_continuation(ctx, row))


def _dev_admission_row(ctx, row, posts):
    """`row` as admission reads it: when main's Progress names `holder: X` and the plan board
    released X (`_dev_board_released`), the row with the Progress `task release` writes, so the
    card is READY, `--free` can admit it and `task claim` takes a new holder before the records PR
    that clears `holder: X` reaches main (Lead, 8 Dec 2026; Plan 63 US-1 stayed HELD until #3582).
    Otherwise `row` itself."""
    from dataclasses import replace

    if getattr(row, "rowless", False) or _dev_is_38_continuation(ctx, row):
        return row
    held = _DEV_HOLDER.search(row.progress)
    if not held or not _dev_board_released(posts, ctx.number, row.task_id, held[1]):
        return row
    try:
        return replace(row, progress=_dev_released_progress(row.progress, held[1]))
    except ValueError:
        # No unclaimed form once released: the recorded state stays for its writer to resolve.
        return row


def _dev_corrects_start(post, original):
    """A dispatcher may correct its own receipt across sessions, without restarting the writer."""
    header, _, text = post["body"].partition("\n\n")
    cited = re.match(r"CORRECTION to #(\d+)/(\d+)\b", text)
    if not cited or cited[2] != original["id"]:
        return False
    if original.get("url") and not original["url"].endswith(f"/{cited[1]}#issuecomment-{cited[2]}"):
        return False
    current = dict(_DEV_HEADER_FIELD.findall(header))
    prior = dict(_DEV_HEADER_FIELD.findall(original["body"].split("\n\n", 1)[0]))
    if not all(current.get(key) and current[key] == prior.get(key) for key in ("run", "from")):
        return False
    chats = re.findall(r"(?m)^chat:[ \t]*(\S+)", text)
    bases = re.findall(r"(?m)^base:[ \t]*(\S+)", text)
    return (len(chats) == len(bases) == 1 and _DEV_CHAT_LINK.fullmatch(chats[0]) is not None
            and re.fullmatch(r"[0-9a-f]{40}", bases[0]) is not None)


def _dev_start_ack(body):
    """`(chat, base)` from a start ACK's body, or None when it names no chat. A start ACK names its
    chat on a `chat:` line, or (as written before the line existed) as a ChatGPT link anywhere."""
    chat = (re.search(r"(?m)^chat:[ \t]*(\S+)", body) or [None, None])[1]
    link = _DEV_CHAT_LINK.search(body)
    if not chat and not link:
        return None
    return chat or link[0], (re.search(r"(?m)^base:[ \t]*(\S+)", body) or [None, None])[1]


_DEV_CONTINUATION = re.compile(
    r"(?ms)^\*\*Release (\d+) continuation in the existing lane \(owner directive, [^)]+\):\*\* "
    r"(.+?)(?=^\*\*|\Z)")

# The one exact owner authorization that continues a later release in this plan's existing lane.
# Every field is pinned — repository, plan, current release, carried release, the card families it
# names and the Lead-decision link — so the same prose copied into another repository, plan,
# release or card family admits nothing (Plan 125 EA-2/EA-3, Lead #2795 7560166323).
_DEV_CONTINUATIONS = (
    {"repository": "banodoco/astrid-dev", "plan": 125, "release": 17, "carried": 18,
     "families": ("EA-2", "EA-3"),
     "decision": "https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7560166323"},
)


def _dev_authorized_continuation(row, ctx):
    """Whether this exact, owner-authorized continuation admits the row here.

    The carry marker still keeps the work out of the current release's cut. Only a row whose
    repository, plan, current release, carried release and card family match `_DEV_CONTINUATIONS`,
    and whose plan's inputs carry the pinned Lead-decision link in that release's `… continuation
    in the existing lane …` section, may dispatch here; copied prose authorizes nothing (Plan 125
    EA-2/EA-3, Lead #2795 7560166323).
    """
    carried = re.match(r"Release (\d+) \(", row.progress)
    family = re.match(r"([A-Za-z]+-\d+)", row.task_id)
    if not (carried and family):
        return False
    for entry in _DEV_CONTINUATIONS:
        if (ctx.repository.casefold() != entry["repository"] or ctx.number != entry["plan"]
                or ctx.release != entry["release"] or int(carried[1]) != entry["carried"]
                or family[1] not in entry["families"]):
            continue
        for match in _DEV_CONTINUATION.finditer(ctx.inputs):
            if int(match[1]) == entry["carried"] and entry["decision"] in match[2]:
                return True
    return False


def _dev_carried_release(progress):
    """The release this Progress cell moves the card to, or None: a carry marker at the front
    (`Release N (…) — …`), or a recorded hold naming the release it waits on
    (`[ ] waiting on Release N: …`), which is the shape the re-claim path leaves on main
    (87-I9, #3192 7608398747)."""
    marker = re.match(r"Release (\d+) \(", progress)
    if marker and (_DEV_CARRIED_OPEN.fullmatch(progress) or _DEV_CARRIED_NOTE.fullmatch(progress)):
        return int(marker[1])
    waited = _DEV_WAITING_RELEASE.match(progress)
    return int(waited[1]) if waited else None


def _dev_later_release(row, ctx):
    """Whether the row's Progress takes it out of this release: `moved to …` or `deferred to …`,
    or a carry (`_dev_carried_release`) to a release later than the plan's. An owner-authorized
    continuation of the carry dispatches here instead (Plan 125 EA-2/EA-3)."""
    if re.match(r"(?:moved|deferred) to\b", row.progress, re.I):
        return True
    carried = _dev_carried_release(row.progress)
    return (carried is not None and carried > int(ctx.release)
            and not _dev_authorized_continuation(row, ctx))


def _dev_done_cards(ctx):
    """The plan's cards no writer holds in this release: their row on main is closed (`[x]`, or a
    declined finding) or moved, deferred or carried to a later release (Plan 94 94-G, deferred to
    Release 18 with its holder released, was admitted to RESUME on its BLOCKED's answer, #3191)."""
    return {row.task_id for row in ctx.rows if _dev_closed(row, ctx) or _dev_later_release(row, ctx)}


def _dev_resolved_elsewhere(row, ctx=None):
    """A row that is no card to claim, settled outside the queue: closed (`_dev_closed`), routed
    elsewhere (`[~]`), declined, moved or deferred to another plan or release, or an observation
    ("Open") carried to a review."""
    return (_dev_closed(row, ctx)
            or row.progress.startswith(("[~]", "declined: "))
            or re.match(r"(?:moved|deferred) to\b", row.progress, re.I)
            or row.progress == "Open")


def _dev_release_released(ctx, number):
    """Whether this workspace's `releases/<number>.md` records `**State:** Released`. A missing page
    is not released, and a plan is never read through another checkout's releases."""
    try:
        text = _dev_read(ctx.workspace, _dev_relative(ctx.workspace, "releases") / f"{number}.md")
    except (OSError, KeyError):
        return False
    state = re.search(r"(?m)^\*\*State:\*\*\s*(\S+)", text)
    return bool(state) and state[1].casefold() == "released"


def _dev_card_named(text, card):
    """Where a hold names `card` as a whole card id, or None: `AOT-2.` closes its sentence while
    `AOT-25` is another card and `AOT-2` inside `AOT-2.5` names nothing."""
    pattern = re.compile(rf"(?<![\w.-]){re.escape(card)}")
    match = pattern.search(text)
    while match and _DEV_CARD_CONTINUES.match(text, match.end()):
        match = pattern.search(text, match.end())
    return match


def _dev_hold_cards(ctx, row, text, closures=None):
    """The cards a recorded hold names, as `(position, label, closed)` in the order the hold writes
    them. The row's own `Depends on` cell is read first: it is the card's authoritative dependency
    list and the hold is its Progress note, so a bare id it places in another plan resolves there
    (`Plan 116 CS-17`). A name that resolves to no row is prose ("Plan 36 design", "exact product
    baseline"), not a card, and is left to the reader."""
    def local(card):
        return next((other for other in ctx.rows if other.task_id == card), None)

    def cross(number, card):
        """The other plan's row, or None when that plan or card is not readable here."""
        try:
            path = _dev_project(ctx.workspace, str(number))
            rows = _dev_rows(_dev_read(ctx.workspace, path / "tasks.md"))
        except (OSError, ValueError):
            return None
        found = [other for other in rows if other.task_id == card]
        return found[0] if len(found) == 1 else None

    abroad = {card: int(number) for number, card in _DEV_HOLD_PLAN_CARD.findall(row.depends_on)}
    named = [(match.start(), int(match[1]), match[2]) for match in _DEV_HOLD_PLAN_CARD.finditer(text)]
    named += [(match.start(), int(match[1]), match[2]) for match in _DEV_HOLD_SLASH_CARD.finditer(text)]
    for card in sorted({other.task_id for other in ctx.rows} | set(abroad)):
        match = _dev_card_named(text, card)
        if match:
            named.append((match.start(), abroad.get(card), card))
    cards, seen = [], set()
    for position, number, card in sorted(named):
        if (number, card) in seen or _DEV_REVIEW.fullmatch(card):
            continue
        other = cross(number, card) if number is not None else local(card)
        if other is None:
            continue  # Prose, not a card this workspace records.
        seen.add((number, card))
        # A board close counts before its tick reaches main, as the claim and ready checks read it.
        closed = (_dev_closed(other)
                  or (card in (closures or {}) if number is None
                      else _dev_cross_plan_closure(ctx, number, other) is not None))
        cards.append((position, f"Plan {number} {card}" if number is not None else card, closed))
    return cards


def _dev_stale_wait(row, ctx, closures=None):
    """The STALE_WAIT flag of a recorded hold whose condition already holds, or None.

    `task ready` reports it as a CHECK for the orchestrator or the Lead to clear or restate; nothing
    here rewrites a records file. Two forms are stale:

    - `[ ] waiting on Release N` whose release is behind this plan's: `N` before `ctx.release`, or
      `releases/<N>.md` recording `State: Released`. Only `N < ctx.release` would keep a released
      hold alive, since a number can repeat across lanes.
    - `[ ] waiting on <cards>` where every card the hold names — local (`ctx.rows`) or cross-plan
      (`Plan N <card>`, `<N>/<card>`) — is already closed (`_dev_hold_cards`), on main or on its board.
    """
    hold = _DEV_RECORDED_HOLD.match(row.progress)
    if not hold or hold[1] != "waiting on":
        return None
    text = hold[2].strip()
    carried = re.match(r"Release (\d+)\b", text)
    if carried:
        number = int(carried[1])
        released = _dev_release_released(ctx, number)
        current = ctx.release if isinstance(ctx.release, int) else None
        if not released and (current is None or number >= current):
            return None
        why = (f"Release {number} records State: Released" if released
               else f"this plan is on Release {current}")
        return (f"{row.task_id}: STALE_WAIT on Release {number} — {why}, so the recorded hold no "
                "longer gates it; orchestrator or Lead: clear the hold or restate what still gates the card")
    cards = _dev_hold_cards(ctx, row, text, closures)
    if not cards or not all(closed for _, _, closed in cards):
        return None
    return (f"{row.task_id}: STALE_WAIT on {', '.join(label for _, label, _ in cards)} — closed, "
            "so the recorded hold no longer gates it; orchestrator or Lead: clear the hold or "
            "restate what still gates the card")


def _dev_recorded_wait(row, ctx):
    """The WAITING text of a row `task ready` offers no worker while its records stand, or None: one
    carried to a later release (`_dev_later_release`), one on a recorded hold ("[ ] waiting on X",
    "[ ] blocked: <reason>"; dependable dispatcher, #3192 TOOL-FAULT 7492035277: S35-4w was admitted),
    or one that runs on the owner's computer, by a tester or on a Windows machine."""
    if _dev_later_release(row, ctx):
        return f"{row.task_id} on Release {_dev_carried_release(row.progress)}"
    hold = _DEV_RECORDED_HOLD.match(row.progress)
    if hold:
        return f"{row.task_id} {'on' if hold[1] == 'waiting on' else 'blocked:'} {hold[2].strip()}"
    if _DEV_OWNER_COMPUTER.search(f"{row.outcome} {row.scope}"):
        return (f"{row.task_id} on the owner: it runs on the owner's computer; "
                "the orchestrator routes it to the Lead's owner list")
    if _DEV_TESTER_OR_WINDOWS.search(f"{row.outcome} {row.scope}"):
        return (f"{row.task_id} on the owner: it requires a tester or a Windows machine; "
                "the orchestrator routes it to the Lead's owner list")
    return None


def _dev_unoffered(ctx, row):
    """Whether `task ready` never offers `row` as a card to start, whatever the boards say: a review
    row (never claimed), a row resolved elsewhere, or one waiting on its own records. The other rows
    are the cards a dispatcher pass would try; the pack-PR dispatch check reports only those."""
    return bool(_DEV_REVIEW.fullmatch(row.task_id) or _dev_resolved_elsewhere(row, ctx)
                or _dev_recorded_wait(row, ctx))


def _dev_posted_by(post, holder, orchestrators=()):
    """Whether `holder` wrote this post. Claims record the holder by the --session name, and an
    orchestrator holding its own card is recorded by its role name (h3-orchestrator), while a Claude
    Cloud orchestrator's board identity carries its raw session ID in from_session and the role in
    from (#2696, 13 Dec 2026). `from` counts only for a recorded orchestrator name: elsewhere it is a
    generic label such as worker or manager."""
    return post["sender"] == holder or (holder in orchestrators and post.get("from") == holder)


def _dev_resume_field(post, name):
    text = post["body"].partition("\n\n")[2]
    values = re.findall(rf"(?m)^{name}:[ \t]*(\S+)[ \t]*$", text)
    return values[0] if len(values) == 1 else None


def _dev_resume_time(post, name):
    value = _dev_resume_field(post, name)
    if not value or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)", value):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _dev_resume_reply(post, entry, dispatcher, run):
    """Bind an instruction to the recorded chat and the stop or reservation it answers."""
    start = entry.get("start_ack")
    targets = entry["stop_ids"] if entry["stop"] else entry["reservation_ids"]
    return dict(id=post["id"], ids=_dev_post_ids(post), admitted=False, request=post,
                stop=entry["stop"], chat=entry["chat"],
                bound=bool(run and start and entry["chat"] and _DEV_CHAT_LINK.fullmatch(entry["chat"])
                           and start["sender"] == dispatcher and _dev_post_fields(start["body"]).get("run") == run
                           and entry["reservation_run"] == run and _dev_post_fields(post["body"]).get("run") == run
                           and post["reply_to"] in targets))


def _dev_resume_matches(entry, reply):
    return (reply["bound"] and entry["chat"] == reply["chat"]
            and entry["stop"] == reply["stop"])


def _dev_resume_observation(entry, reply, plan, now):
    admission, delivery, progress = (reply.get(field) for field in ("admission", "delivery", "progress"))
    delivery_due = admission and min(filter(None, (
        _dev_resume_time(admission, "delivery-due"),
        _dev_resume_time(reply["request"], "delivery-due"))), default=None)
    # The parent supplies the next verified wake on the delivery ACK. A promised checkpoint
    # in the instruction can shorten that window.
    progress_due = delivery and _dev_resume_time(delivery, "progress-due")
    checkpoint = _dev_resume_time(reply["request"], "checkpoint")
    if progress_due and checkpoint:
        progress_due = min(progress_due, checkpoint)
    if delivery:
        stage = "progress pending"
        if not delivery_due or not progress_due or not now or delivery["at"] > now or progress and progress["at"] > now:
            stage = "timing gap"
        elif delivery["at"] > delivery_due:
            stage = "delivery overdue"
        elif progress and progress["at"] <= progress_due:
            stage = "progress confirmed"
        elif now >= progress_due:
            stage = "progress overdue"
    elif not _dev_resume_matches(entry, reply) or reply["admitted"] and not admission:
        stage = "unbound"
    elif not admission:
        stage = "awaiting admission"
    elif not delivery_due or not admission["at"] or not now or admission["at"] > now:
        stage = "timing gap"
    else:
        stage = "delivery overdue" if now >= delivery_due else "delivery pending"
    return dict(plan=str(plan), card=entry["card"], holder=entry["holder"], reservation=entry["reservation"],
                reply=reply["id"], owner=reply["request"]["sender"], stage=stage,
                delivery_due=delivery_due.isoformat() if delivery_due else None,
                progress_due=progress_due.isoformat() if progress_due else None,
                admitted=admission["id"] if admission else None, delivered=delivery["id"] if delivery else None,
                progress=progress["id"] if progress else None)


def _dev_resume_proof_head(post, plan, card, read_head):
    if read_head is None or post["at"] is None or not _dev_card_answer("READY-PROOF", card).search(post["body"]):
        return False
    proof = _DEV_READY_PROOF.search(post["body"])
    if not proof and (body := _dev_ready_bulleted(post["body"])):
        proof = _DEV_READY_PROOF.search(body)
    return bool(proof and re.fullmatch(rf"task/{plan}/{re.escape(card)}(?:-[1-9]\d*)?", proof[2])
                and read_head(proof[1], proof[2]) == proof[3])


def _dev_holder_states(posts, plan, orchestrators, now, pushes=None, done=(), leads=(),
                       *, resume_dispatcher=None, resume_run=None, resume_head=None):
    """The held cards of one plan board: card, holder, chat, base, state and the post to act on.

    A card in `done` (its row on main is closed) is not held, whatever the board says: a card
    closed with no MERGED post answering its RESERVATION is not an open writer (Plan 128 CR-7,
    ticked by #3444, held a dependable slot as stale).

    A RESERVATION holds its card from its own post, before `main` shows it, until a RELEASE or
    MERGED post frees it: a RELEASE frees the holder it names, so one that names another holder
    answers that holder's claim and ends nothing here (the form `_dev_open_reservation` reads). Only a RESUME
    from an orchestrator or recorded release Lead counts, and a holder's own STATUS after its BLOCKED ends the block but
    keeps an undelivered RESUME pending. An orchestrator's RULING or ANSWER, or a release Lead's
    DECISION, to the BLOCKED ends it once a `delivered:` ACK replies to that answer. A retained
    BLOCKED requires an explicit instruction on that stop before any delivery or holder activity
    can end it. An ACK may reply by comment id or message_id. States: unstarted (no ACK with a chat: a `chat:` line or a ChatGPT link), active, blocked, stale
    (no holder post and no push to its task branch for 60 minutes), nudged (a nudge MESSAGE is unanswered), proof (a READY-PROOF
    nothing has answered), resume waiting (a RESUME for a proof-stopped holder, not yet admitted),
    resume admitted (admitted and not yet delivered), blocked (a BLOCKED nothing has answered) and
    blocked, reply waiting (its RESUME, RULING or ANSWER not yet admitted). Stopped chats are idle: only
    resume admitted counts as open among them."""
    marker = re.compile(rf"(?m)^<!-- otto:plan:{plan}:task:(\S+?):holder:(\S+) -->$")
    held = {}
    seen_blocks = set()
    for post in posts:
        body, kind = post["body"], post["kind"]
        if kind == "BLOCKED":
            seen_blocks.update(_dev_post_ids(post))
        found = list(marker.finditer(body)) if kind == "STATUS" else []
        if found:
            # Every marker holds its own card: a dispatcher's batched RESERVATION post carries one
            # per card, and reading only the first leaves the rest of the batch looking free while
            # `task release` still reads them held (astrid-dev#6493). One open RESERVATION per
            # card: a claim while another holder's is open is refused
            # (`_dev_reservation_problems`), so a duplicate RESERVATION post must not re-point the
            # card and strand the holder still working on it (Plan 17 38-L6, #2686 7606334471).
            for found_card in found:
                prior = held.get(found_card[1])
                if prior and (prior["holder"] != found_card[2] or prior["retained"]
                              or resume_dispatcher and (
                                  (prior["resume"] or prior["answer"] or {}).get("admitted")
                                  or prior["resume_delivery"] and not prior["resume_delivery"].get("progress"))):
                    continue
                held[found_card[1]] = {
                    "card": found_card[1], "holder": found_card[2], "reservation": post["id"],
                    "reservation_ids": _dev_post_ids(post), "chat": None,
                    "base": None, "stop": None, "retained": False, "ref": post["id"], "resume": None,
                    "last": post["at"], "nudged": False, "blocked_ids": set(), "answers": set(),
                    "answer": None, "stop_ids": set(), "resume_delivery": None,
                    "reservation_run": _dev_post_fields(body).get("run") if resume_dispatcher else None}
            continue
        if kind in ("RELEASE", "MERGED"):
            for card, entry in list(held.items()):
                if not _dev_card_answer(kind, card).search(body):
                    continue
                # Only the holder the RELEASE frees loses its hold (Plan 17 38-L6, #2686
                # 7606334471: an orchestrator withdrew its own duplicate self-claim and the card,
                # held by the real holder, was dropped).
                named = _dev_release_holder(kind, card, body)
                if named is None or named == entry["holder"]:
                    del held[card]
            continue
        start = _dev_start_ack(body) if kind == "ACK" else None
        for entry in held.values():
            holder = entry["holder"]
            if start and post["reply_to"] in entry["reservation_ids"]:
                # Only the first chat receipt starts this writer. Earlier messages cannot
                # nudge it, and replaying the receipt is not fresh holder activity.
                if entry["chat"] is not None:
                    if _dev_corrects_start(post, entry["start_ack"]):
                        entry["chat"], entry["base"] = start
                        if resume_dispatcher:
                            entry["start_ack"] = post
                    elif _dev_posted_by(post, holder, orchestrators) and start[0] != entry["chat"]:
                        # The holder recording a fresh unit for a later review round is holder
                        # activity (h3 TS-19a round 2, #3162 7664395762); a replayed receipt is not.
                        entry["last"], entry["nudged"] = post["at"] or entry["last"], False
                    continue
                if not post["body"].partition("\n\n")[2].startswith("CORRECTION to "):
                    entry["start_ack"] = post
                    entry["chat"], entry["base"] = start
                    entry["last"], entry["nudged"] = post["at"] or entry["last"], False
                    if _dev_posted_by(post, holder, orchestrators):
                        entry["ref"] = post["id"]
                continue
            on_block = (entry["stop"] and entry["stop"][0] == "blocked"
                        and post["reply_to"] in entry["blocked_ids"])
            if resume_dispatcher and kind == "ACK":
                reply = next((reply for reply in (entry["resume"], entry["answer"], entry["resume_delivery"])
                              if reply and post["reply_to"] in reply["ids"]), None)
                if reply:
                    if post["sender"] != resume_dispatcher:
                        continue
                    admitted = re.search(r"(?m)^admitted:[ \t]*\S", body)
                    delivered = re.search(r"(?m)^delivered:[ \t]*\S", body)
                    if not resume_run:
                        if admitted:
                            reply["admitted"] = True
                        continue
                    if _dev_post_fields(body).get("run") != resume_run:
                        continue
                    previous = entry["resume_delivery"]
                    bound = (_dev_resume_matches(entry, reply)
                             and _dev_resume_field(post, "chat") == reply["chat"]
                             and _dev_resume_field(post, "reservation") == entry["reservation"]
                             and (not previous or previous is reply or previous.get("progress")))
                    if admitted:
                        reply["admitted"] = True  # Even an uncertain allocation occupies its opening.
                        if bound and not delivered and not reply.get("admission"):
                            reply["admission"] = post
                    elif (delivered and not admitted and bound and (admission := reply.get("admission"))
                          and not reply.get("delivery") and post["at"] and admission["at"]
                          and post["at"] >= admission["at"]):
                        # Keep the first delivery and its deadline. A repeated ACK cannot move the window.
                        reply["delivery"] = post
                        entry["resume_delivery"] = reply
                        entry["resume"], entry["answer"], entry["stop"], entry["retained"] = None, None, None, False
                        entry["answers"], entry["ref"] = set(), post["id"]
                        entry["last"], entry["nudged"] = post["at"] or entry["last"], False
                    continue
            if _dev_posted_by(post, holder, orchestrators):
                answers_resume = entry["resume"] and post["reply_to"] in entry["resume"]["ids"]
                if entry["retained"] and not answers_resume and kind != "BLOCKED":
                    continue  # Activity alone cannot lift a retained stop.
                if start and not answers_resume:
                    continue  # An ACK for another reservation is not this holder's reply.
                entry["last"], entry["nudged"], entry["ref"] = post["at"], False, post["id"]
                if answers_resume and not resume_dispatcher:
                    # The holder answering its RESUME shows the chat has it: the stop it answered is
                    # over, and a `delivered:` ACK posted after this changes nothing.
                    entry["resume"], entry["stop"], entry["retained"] = None, None, False
                if (kind in ("READY-PROOF", "BLOCKED")
                        and sum(other["holder"] == holder for other in held.values()) > 1
                        and not _dev_card_answer(kind, entry["card"]).search(body)):
                    # One holder (an orchestrator) holding several cards stops only the card its
                    # READY-PROOF or BLOCKED names (h3-orchestrator on TS-19, 19a, 19b; #3162).
                    continue
                if resume_dispatcher and kind == "READY-PROOF" and (delivery := entry["resume_delivery"]):
                    # Only a fresh, exact-card proof response is movement. ACKs, ETA changes and
                    # ordinary posts from this or another holder do not settle the obligation.
                    if (not delivery.get("progress") and post["sender"] == holder and post["at"]
                            and post["at"] >= delivery["delivery"]["at"]
                            and _dev_post_fields(body).get("run") == resume_run
                            and _dev_resume_field(post, "reservation") == entry["reservation"]
                            and _dev_resume_field(post, "chat") == delivery["chat"] == entry["chat"]
                            and post["reply_to"] in delivery["ids"] | _dev_post_ids(delivery["delivery"])
                            and _dev_resume_proof_head(post, plan, entry["card"], resume_head)):
                        delivery["progress"] = post
                if kind == "READY-PROOF":
                    entry["stop"] = ("proof", post["id"])
                    entry["stop_ids"] = _dev_post_ids(post)
                elif kind == "BLOCKED":
                    if not resume_dispatcher or not (entry["resume"] or {}).get("admitted"):
                        entry["resume"] = None
                    entry["stop"] = ("blocked", post["id"])
                    entry["stop_ids"] = entry["blocked_ids"] = _dev_post_ids(post)
                    if not resume_dispatcher or not (entry["answer"] or {}).get("admitted"):
                        entry["answers"], entry["answer"] = set(), None
                elif (kind == "STATUS" and entry["stop"] and entry["stop"][0] == "blocked"
                      and not (resume_dispatcher and ((entry["resume"] or entry["answer"] or {}).get("admitted")))):
                    # The holder working again ends the block. A RESUME it has not been handed yet
                    # stays pending until its `delivered:` ACK.
                    entry["stop"] = None
            elif (kind == "RESUME" and holder in post["to"]
                  and (post["sender"] in orchestrators or post["sender"] in leads)):
                # Legacy RESUMEs need no reply id, except after a HOLD. Never transfer an
                # instruction on an earlier BLOCKED to another stop or reservation.
                if (entry["retained"] or post["reply_to"] in seen_blocks) and not on_block:
                    continue
                if not resume_dispatcher or not (entry["resume"] or entry["answer"] or {}).get("admitted"):
                    entry["resume"] = _dev_resume_reply(post, entry, resume_dispatcher, resume_run)
            elif (not resume_dispatcher and kind == "ACK" and entry["resume"]
                  and post["reply_to"] in entry["resume"]["ids"]):
                if re.search(r"(?m)^delivered:", body):
                    entry["resume"], entry["stop"], entry["retained"] = None, None, False
                    entry["last"], entry["nudged"] = post["at"] or entry["last"], False
                elif re.search(r"(?m)^admitted:", body):
                    entry["resume"]["admitted"] = True
            elif (((kind in ("RULING", "ANSWER") and post["sender"] in orchestrators)
                   or (kind == "DECISION" and post["sender"] in leads))
                  and on_block):
                first = body.partition("\n\n")[2].partition("\n")[0]
                if first.startswith("disposition:"):
                    if holder not in post["to"] or first not in ("disposition: HOLD", "disposition: RESUME"):
                        continue
                    if resume_dispatcher and (
                            not resume_run or _dev_post_fields(body).get("run") != resume_run
                            or first == "disposition: RESUME"
                            and (entry["resume"] or entry["answer"] or {}).get("admitted")):
                        continue
                    # A correction supersedes even an admitted reply. Its late ACK cannot
                    # release this stop. Keep the guard through delivery of the new instruction.
                    entry["answers"], entry["answer"], entry["resume"] = set(), None, None
                    if first == "disposition: HOLD":
                        entry["retained"] = True
                        if resume_dispatcher:
                            entry["resume_delivery"] = None
                    else:
                        entry["resume"] = _dev_resume_reply(post, entry, resume_dispatcher, resume_run)
                elif not entry["retained"] and (
                        not resume_dispatcher or not (entry["resume"] or entry["answer"] or {}).get("admitted")):
                    entry["answers"] |= _dev_post_ids(post)
                    entry["answer"] = _dev_resume_reply(post, entry, resume_dispatcher, resume_run)
            elif (not resume_dispatcher and kind == "ACK" and entry["answer"] and post["reply_to"] in entry["answers"]
                  and re.search(r"(?m)^admitted:", body) and not re.search(r"(?m)^delivered:", body)):
                entry["answer"]["admitted"] = True
            elif (not resume_dispatcher and kind == "ACK" and post["reply_to"] in entry["answers"]
                  and re.search(r"(?m)^delivered:", body)
                  and entry["stop"] and entry["stop"][0] == "blocked"):
                # The orchestrator's answer to the BLOCKED reached the chat: the card is the
                # holder's again, so nothing waits on the dispatcher (Plan 67 CS-3, #3149).
                entry["stop"], entry["answers"], entry["answer"], entry["ref"] = None, set(), None, post["id"]
                entry["last"], entry["nudged"] = post["at"] or entry["last"], False
            elif kind == "MESSAGE" and holder in post["to"]:
                entry["nudged"] = True
    result = []
    for entry in held.values():
        if entry["card"] in done:
            continue
        stop, resume = entry["stop"], entry["resume"]
        # A stopped chat is idle. The orchestrator's reply to it (a RESUME, or for a block a RULING
        # or ANSWER) needs a slot: an ADMIT line from `--free` before it is delivered.
        reply = (resume or entry["answer"]) if stop and stop[0] == "blocked" else resume if stop else None
        if reply:
            state, ref = ("resume admitted" if reply["admitted"] else
                          "resume waiting" if stop[0] == "proof" else "blocked, reply waiting"), reply["id"]
        elif stop and stop[0] == "proof":
            state, ref = "proof", stop[1]
        elif stop:
            state, ref = "blocked", stop[1]
        elif entry["chat"] is None:
            state, ref = "unstarted", entry["reservation"]
        elif entry["nudged"]:
            state, ref = "nudged", entry["ref"]
        elif now and (last := max(filter(None, [entry["last"], (pushes or {}).get(entry["card"])]),
                                  default=None)) and (now - last).total_seconds() > _DEV_STALE_MINUTES * 60:
            state, ref = "stale", entry["ref"]
        else:
            state, ref = "active", entry["ref"]
        if resume_dispatcher:
            pending = resume or entry["answer"]
            observation = _dev_resume_observation(entry, pending, plan, now) if pending else None
            progress = (_dev_resume_observation(entry, entry["resume_delivery"], plan, now)
                        if entry["resume_delivery"] else None)
            progressing = progress and not progress["progress"]
            if ((pending and pending["admitted"]) or progressing) and state not in _DEV_OPEN_STATES:
                state, ref = "resume admitted", (pending or entry["resume_delivery"])["id"]
        result.append({"card": entry["card"], "holder": entry["holder"], "chat": entry["chat"],
                       "base": entry["base"], "state": state, "ref": ref,
                       "reservation": entry["reservation"],
                       # A reply to a holder that is still open needs no slot.
                       "deliver": resume["id"] if resume and state in _DEV_OPEN_STATES - {"resume admitted"} else None,
                       "resume": reply["id"] if reply else resume["id"] if resume else None, "at": entry["last"]})
        if resume_dispatcher:
            result[-1]["resume_observations"] = [row for row in (observation, progress) if row]
            result[-1]["resume_admissible"] = bool(observation and observation["stage"] == "awaiting admission"
                                                   and not progressing)
            result[-1]["deliver"] = (observation["reply"]
                                     if observation and observation["stage"] == "delivery pending" else None)
    return result


def _dev_lane_limits(text):
    """(plans in order, max open writers, new starts per tick) from a lane brief's Dispatcher line.

    Each limit is either a number ('At most N open writers', 'M new starts') or an explicit
    'no cap on ...' / 'none ...', which returns None for unlimited. Absence is not unlimited:
    a Dispatcher line stating neither form refuses, so a brief cannot lose its cap by accident.
    """
    from records import lane_dispatcher

    dispatcher = lane_dispatcher(text)
    if dispatcher is None:
        raise ValueError("lane brief has no Dispatcher line that names a session and its plans")
    line = next(found for found in re.findall(r"(?m)^[-*]\s+\*\*(?:Deployer|Dispatcher):\*\*\s*(.*)$", text))
    plans = re.search(r"\bPlans:\s*(\d+(?:\s*(?:,\s*and|,|and)\s*\d+)*)", line)
    order = [int(number) for number in re.findall(r"\d+", plans[1])]

    def limit(number_pattern, none_pattern):
        number, none = re.search(number_pattern, line, re.I), re.search(none_pattern, line, re.I)
        if bool(number) == bool(none):
            return ...
        return int(number[1]) if number else None

    cap = limit(r"\bat most (\d+) open writers\b", r"\bno cap on open writers\b|\bnone open writers\b")
    per_tick = limit(r"\b(\d+) new starts\b", r"\bno cap on new starts\b|\bnone new starts\b")
    if cap is ... or per_tick is ...:
        raise ValueError("the lane brief's Dispatcher line must state 'At most N open writers and M new starts' "
                         "or 'No cap on open writers and no cap on new starts'")
    return order, cap, per_tick, line


_DEV_ACCOUNT_LINE = re.compile(
    r"(?m)^[-*]\s+\*\*ChatGPT account:\*\*.*?\bat most (\d+) open writers\b", re.I)
_DEV_EMBER_HOLDER = re.compile(r"-e\d+$")
_DEV_EMBER_LINE = re.compile(r"(?im)^(?:[-*]\s+)?(?:\*\*)?Ember:(?:\*\*)?\s*on\b(?:,\s*at most (\d+) workers\b)?")


def _dev_is_ember_holder(holder):
    return bool(holder and _DEV_EMBER_HOLDER.search(holder))


def _dev_lane_ember(text):
    """The lane brief's Ember switch: (False, None) without an `Ember: on` line, (True, None) for
    `Ember: on` (no cap; owner, 8 Dec 2026), (True, k) for `Ember: on, at most <k> workers`."""
    found = _DEV_EMBER_LINE.search(text)
    return (True, int(found[1]) if found[1] else None) if found else (False, None)


def _dev_account_cap(release_text):
    """The release page's one `**ChatGPT account:**` line: at most K open writers across every
    lane with a Dispatcher line. None when the page has no such line."""
    found = _DEV_ACCOUNT_LINE.search(_dev_section(release_text, "Lanes"))
    return int(found[1]) if found else None


def _dev_account_open(workspace, release, now, counted, local=(), visible=None):
    """Open writers across every lane brief of `release` with a Dispatcher line. `counted` maps
    plan number to open writers already read; plans are read once each."""
    from records import is_lane_brief, lane_brief, lane_dispatcher

    base = get_workspace().relative_path("releases").as_posix()
    numbers, failure = [], None
    try:
        for path in sorted(workspace.root.glob(f"{base}/*/briefs/*.md")):
            text = _dev_read(workspace, path.relative_to(workspace.root))
            if not (is_lane_brief(text) and lane_dispatcher(text)
                    and int(release) in lane_brief(text, path.relative_to(workspace.root).as_posix())["releases"]):
                continue
            numbers += [number for number in _dev_split_active_plans(workspace, _dev_lane_limits(text)[0])[0]
                        if number not in counted and number not in numbers]
    except Exception as exc:
        # Raised after the plans read before it, as a brief-by-brief walk would.
        failure = exc
    holders = _dev_concurrently(lambda number: _dev_plan_holders(workspace, number, now), numbers)
    seen = set(visible or ())
    for number, outcome in zip(numbers, holders):
        found = outcome.result()[1]
        seen.update((number, s["holder"]) for s in found if s["state"] in _DEV_OPEN_STATES)
        counted[number] = sum(
            s["state"] in _DEV_OPEN_STATES and not _dev_is_ember_holder(s["holder"])
            for s in found
        )
    if failure is not None:
        raise failure
    return sum(counted.values()) + sum(n in counted and not _dev_is_ember_holder(holder)
                                       for n, holder in set(local) - seen)


def _dev_split_active_plans(workspace, plans):
    """A lane brief can list a plan that `plan claim` has not activated yet (no board exists for
    it). Such a plan is skipped for admission and counts rather than stopping the whole lane:
    returns (active plan numbers, inactive plan numbers), in lane order. A plan that is active
    keeps every guard, so a missing or duplicate board of it still refuses."""
    active, inactive = [], []
    for number in plans:
        status = _dev_context(workspace, SimpleNamespace(plan=str(number))).fields["Status"]
        (active if status == "active" else inactive).append(number)
    return active, inactive


def _dev_inactive_plan_flag(inactive):
    """Report uncounted plans. A board report cannot establish authority to activate them."""
    names = ", ".join(str(number) for number in inactive)
    return (f"PLAN NOT ACTIVE: {names} — orchestrator: verify release pause, lane go and assignment "
            "before any claim. Stay on standby without authorization.")


def _dev_note_skipped_plan(number, exc, lane_name, lines, attention):
    """Name one plan the lane read could not use, in the pass's lines, attention and stderr."""
    note = f"SKIPPED [{number}] plan not read, the rest of lane {lane_name} continues: {exc}"
    lines.append(f"FLAG {note}")
    if attention is not None:
        attention.append(note)
    print(note, file=sys.stderr, flush=True)


def _dev_skip_unreadable_plans(plans, skipped, lane_name, lines, attention):
    """The lane's plans minus those whose board, branches or context could not be read.

    One unboarded or malformed plan must not halt every healthy plan beside it (Plan 157 before its
    board, #6775, stopped the whole Steerable Motion lane): each skipped plan is named with its
    reason in the pass's lines and attention, then the lane goes on without it. A lane with no
    readable plan left refuses, naming each reason."""
    for number, exc in skipped.items():
        _dev_note_skipped_plan(number, exc, lane_name, lines, attention)
    remaining = [number for number in plans if number not in skipped]
    if not skipped:
        return plans
    if not remaining:
        raise ValueError(f"lane {lane_name!r} has no readable plan: "
                         + "; ".join(f"{number}: {exc}" for number, exc in skipped.items()))
    return remaining


def _dev_plan_holders(workspace, number, now, *, resume_dispatcher=None):
    ctx = _dev_context(workspace, SimpleNamespace(plan=str(number)))
    board = _dev_board(ctx)
    orchestrators = _dev_role_ids(workspace, ctx, "orchestrator")
    leads = _dev_role_ids(workspace, ctx, "lead")
    if not ctx.lane:
        orchestrators = orchestrators | _dev_role_ids(workspace, ctx, "manager")
    posts = _dev_board_posts(_dev_comments(ctx, board))
    resume_run = None
    if resume_dispatcher:
        try:
            resume_run = _dev_board_run(workspace, board)
        except (KeyError, TypeError, ValueError):
            pass  # Without the canonical run, every resume binding stays unverified.
    # `task ready --free` reads the same posts for the plan's board closes.
    ctx.posts = posts
    # A push only bears on a card the board still holds: one whose RESERVATION a RELEASE or MERGED
    # answered has no state left for it to change. Every card ever reserved, each in every code
    # repository, was most of this read's GitHub calls (#2696).
    done = _dev_done_cards(ctx)
    held = [state["card"] for state in _dev_holder_states(
        posts, ctx.number, orchestrators, now, done=done, leads=leads)]
    repositories = _dev_push_repositories(ctx)
    # A numbered attempt is as relevant as the bare branch. Fetch both through
    # the same bounded pool, rather than serializing one GET per holder and repo.
    _dev_prefetch(endpoint for card in held for repository in repositories
                  for endpoint in _dev_push_endpoints(ctx.number, card, repository))
    pushes = {card: push for card in held if (push := _dev_branch_push(ctx, card, repositories))}
    # `task flow` reads the same pushes for a card only its report counts as started.
    ctx.pushes = pushes

    def resume_head(repository, branch):
        if repository.casefold() in repositories:
            try:
                return _dev_api("GET", f"/repos/{repository}/branches/{branch}")["commit"]["sha"]
            except (KeyError, OSError, RuntimeError, TypeError, ValueError):
                pass  # A posted proof without a readable matching head remains unresolved.
        return None

    return ctx, _dev_holder_states(posts, ctx.number, orchestrators, now, pushes, done, leads,
                                   resume_dispatcher=resume_dispatcher, resume_run=resume_run,
                                   resume_head=resume_head if resume_dispatcher else None)


def _dev_push_repositories(ctx):
    """The repositories a card's task branch may live in: the plan's recorded code repositories
    (as `_dev_release_branch_head` walks them), then the plan's own."""
    try:
        return list(dict.fromkeys([*_dev_branch_pairs(ctx), ctx.repository.casefold()]))
    except ValueError:
        return [ctx.repository.casefold()]


def _dev_push_endpoints(number, card, repository):
    prefix = f"task/{number}/{card}"
    return (f"/repos/{repository}/branches/{prefix}",
            f"/repos/{repository}/git/matching-refs/heads/{prefix}-")


def _dev_branch_push(ctx, card, repositories=None):
    """When the card's task branch last took a commit in any of `repositories` (default: the
    plan's recorded code repositories and its own), or None when no readable one has the branch."""
    latest = None
    prefix = f"task/{ctx.number}/{card}"
    # A later attempt pushes to `task/<plan>/<card>-<n>` (holder core-38-L9-2 works on
    # task/38/38-L9-2). Reading only the bare branch showed that live writer as stale (#2696, 13 Dec 2026).
    attempt = re.compile(rf"refs/heads/{re.escape(prefix)}-\d+")
    for repository in repositories or _dev_push_repositories(ctx):
        dates = []
        bare, attempts = _dev_push_endpoints(ctx.number, card, repository)
        try:
            branch = _dev_api("GET", bare)
            dates.append(branch["commit"]["commit"]["committer"]["date"])
        except (ValueError, OSError, RuntimeError, KeyError, TypeError):
            pass
        try:
            refs = _dev_api("GET", attempts)
            for ref in refs if isinstance(refs, list) else []:
                if attempt.fullmatch(ref.get("ref", "")):
                    commit = _dev_api("GET", f"/repos/{repository}/commits/{ref['object']['sha']}")
                    dates.append(commit["commit"]["committer"]["date"])
        except (ValueError, OSError, RuntimeError, KeyError, TypeError):
            pass
        for date in dates:
            try:
                found = datetime.fromisoformat(date.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                continue
            latest = max(latest, found) if latest else found
    return latest


def _dev_progress_holder(ctx, card):
    """The holder the card's Progress on this checkout names, or None; None too when the plan
    board (`ctx.posts`, when read) released that holder."""
    row = next((row for row in ctx.rows if row.task_id == card), None)
    if row is None:
        return None
    row = _dev_admission_row(ctx, row, getattr(ctx, "posts", None))
    if _dev_is_38_continuation(ctx, row):
        return _dev_38_continuation_state(row)[1]
    found = _DEV_HOLDER.search(row.progress)
    return found[1] if found else None


def _dev_task_holder_lines(workspace, args):
    """Read-only: `task ready --held`, `--lane <brief>` and `--free <n>`."""
    now = getattr(args, "now", None) or datetime.now(timezone.utc)
    free = getattr(args, "free", None)
    if free is not None and free < 0:
        raise ValueError("--free takes a number of free chats, 0 or more")
    lane = getattr(args, "lane", None)
    lane_name = None  # Only a lane read names itself; a plan read raises on an unreadable plan.
    if lane:
        path = Path(lane)
        if not (workspace.root / path).is_file():
            releases = get_workspace().relative_path("releases").as_posix()
            found = sorted(workspace.root.glob(f"{releases}/*/briefs/{lane}.md"))
            if len(found) != 1:
                raise ValueError(f"lane brief {lane!r} not found")
            path = found[0].relative_to(workspace.root)
        text = _dev_read(workspace, path)
        plans, cap, per_tick, line = _dev_lane_limits(text)
        ember, ember_cap = _dev_lane_ember(text)
        prefixed, lane_name = True, path.stem
    else:
        ctx = _dev_context(workspace, args)
        plans, prefixed, ember, ember_cap = [ctx.number], False, False, None
        if free is not None:
            if not ctx.lane:
                raise ValueError("--free needs a lane with a Dispatcher line; this plan is not in a lane")
            lane_plans, cap, per_tick, line = _dev_lane_limits(ctx.lane_text)
            ember, ember_cap = _dev_lane_ember(ctx.lane_text)
            plans, prefixed, lane_name = lane_plans, True, ctx.lane["lane"]
    lines, states, opens, posts = [], [], 0, {}
    if prefixed:
        plans, inactive = _dev_split_active_plans(workspace, plans)
        if inactive:
            lines.append(f"FLAG {lane_name}: {_dev_inactive_plan_flag(inactive)}")
        if not plans:
            raise ValueError(f"lane {lane_name!r} has no active plan (start-session)")
    # Each plan's board and branches are read together; results are taken in lane order.
    resume_dispatcher = getattr(args, "resume_dispatcher", None)
    holder_options = dict(resume_dispatcher=resume_dispatcher) if resume_dispatcher else {}
    holders = _dev_concurrently(lambda number: _dev_plan_holders(workspace, number, now, **holder_options), plans)
    skipped = {}
    for number, outcome in zip(plans, holders):
        try:
            ctx, found = outcome.result()
        except (ValueError, OSError, RuntimeError) as exc:
            if not prefixed:
                raise
            skipped[number] = exc
            continue
        posts[number] = getattr(ctx, "posts", None)
        for state in found:
            state["plan"], state["ctx"] = number, ctx
            states.append(state)
    plans = _dev_skip_unreadable_plans(plans, skipped, lane_name, lines, getattr(args, "attention", None))
    proving = getattr(args, "proof_holders", ())
    one_shots = set(getattr(args, "dispatch_one_shots", ()))
    for state in states:
        mark = f"[{state['plan']}] " if prefixed else ""
        lines.append(f"HELD {mark}{state['card']} by {state['holder']} chat: {state['chat'] or 'none'} "
                     f"base: {state['base'] or 'none'} state: {state['state']} act-on: {state['ref']}")
        named = _dev_progress_holder(state["ctx"], state["card"])
        if named and named != state["holder"]:
            # The board follows only its RESERVATION's holder, so posts from the holder Progress
            # names are not read for the card until the two agree (Plan 63 US-1, #3191).
            lines.append(f"CHECK {mark}{state['card']}: the board RESERVATION names {state['holder']}, "
                         f"Progress names {named}; orchestrator: task release {state['plan']} {state['card']} "
                         f"--expected-holder {state['holder']}, then task claim {state['plan']} "
                         f"{state['card']} --holder {named}")
        one_shot = _dev_one_shot_match(state, one_shots)
        if one_shot and state.get("resume"):
            note = (f"CHECK {mark}{state['card']}: {state['holder']} is a one-shot worker; "
                    "inspect its head and proof or use guarded recovery; do not deliver a chat reply")
            lines.append(note)
            if getattr(args, "attention", None) is not None:
                args.attention.append(note)
        if resume_dispatcher:
            for observation in state.get("resume_observations", ()):
                if one_shot:
                    observation = dict(observation, stage="one-shot")
                args.resume_observations.append(observation)
                stage = observation["stage"]
                if stage in ("unbound", "timing gap", "delivery overdue", "progress overdue"):
                    note = (f"RESUME {mark}{state['card']} by {state['holder']} "
                            f"reservation {observation['reservation']} reply {observation['reply']}: "
                            f"{stage}; owner {observation['owner']}")
                    lines.append(note)
                    args.attention.append(note)
        if state["deliver"] and not one_shot and (state["plan"], state["holder"]) not in proving:
            lines.append(f"DELIVER {mark}{state['card']} to {state['holder']} reply: {state['deliver']}")
        opens += state["state"] in _DEV_OPEN_STATES
    held_cards = {(state["plan"], state["card"]) for state in states}
    # A programmatic pass passes the lane cap as `free`; None there is an uncapped lane, not a
    # held-only read. Held-only is `free` None with no dispatch filter (plain `task ready`).
    if free is None and getattr(args, "dispatch_filter", None) is None:
        return lines + [f"{len(states)} held, {opens} open"]
    chatgpt_opens = sum(s["state"] in _DEV_OPEN_STATES and not _dev_is_ember_holder(s["holder"]) for s in states)
    ember_opens = sum(s["state"] in _DEV_OPEN_STATES and _dev_is_ember_holder(s["holder"]) for s in states)
    summary = (f"{len(states)} held, chatgpt open {chatgpt_opens} of {cap if cap is not None else 'no cap'}, "
               f"ember running {ember_opens}")
    # Each lane plan's READY cards are checked while the account's other lanes are read.
    readies = _dev_concurrently(lambda number: _dev_task_ready_lines(
        workspace, SimpleNamespace(plan=str(number), posts=posts.get(number))), plans)
    room, account = None, ""
    release = _dev_context(workspace, SimpleNamespace(plan=str(plans[0]))).release
    page = workspace.root / get_workspace().relative_path("releases") / f"{release}.md"
    account_cap = _dev_account_cap(_dev_read(workspace, page.relative_to(workspace.root))) if page.is_file() else None
    visible = {(s["plan"], s["holder"]) for s in states if s["state"] in _DEV_OPEN_STATES}
    if account_cap is not None:
        counted = {
            n: sum(s["state"] in _DEV_OPEN_STATES and not _dev_is_ember_holder(s["holder"])
                   for s in states if s["plan"] == n)
            for n in plans
        }
        account_open = _dev_account_open(workspace, release, now, counted,
                                         getattr(args, "dispatch_holders", ()), visible)
        room, account = account_cap - account_open, f", account cap {account_cap}, account open {account_open}"
    candidates, checks = [], []
    for number, ready_lines in zip(plans, readies):
        attention = getattr(args, "attention", None)
        try:
            ctx = next((s["ctx"] for s in states if s["plan"] == number), None) or _dev_context(
                workspace, SimpleNamespace(plan=str(number)))
            ready_lines = ready_lines.result()
        except (ValueError, OSError, RuntimeError) as exc:
            if not prefixed:
                raise
            _dev_note_skipped_plan(number, exc, lane_name, lines, attention)
            continue
        if attention is not None:
            for row in ctx.rows:
                if (_DEV_REVIEW.fullmatch(row.task_id) and _DEV_REVIEW_STARTED.search(row.progress)
                        and not _dev_closed(row, ctx)):
                    attention.append(f"REVIEW [{number}] {row.task_id} {row.progress}")
        for ready in ready_lines:
            if attention is not None and ready.startswith(("REVIEW ", "CHECK ", "WAITING ")):
                kind, _, detail = ready.partition(" ")
                attention.append(f"{kind} [{number}] {detail}")
            if ready.startswith("CHECK ") and _DEV_NO_PLAN_BRANCH in ready:
                # Not admitted, and shown: only the orchestrator can cut the missing branch.
                checks.append(f"CHECK [{number}] {ready.removeprefix('CHECK ')}")
                continue
            card = re.fullmatch(r"READY (\S+)", ready)
            if not card or (number, card[1]) in held_cards:
                continue
            row = next(r for r in ctx.rows if r.task_id == card[1])
            repositories = _dev_card_repositories(row)
            if len(repositories) > 1 and not (_DEV_EVERY_TWO_REPOSITORY.search(line)
                                              or re.search(rf"\b{re.escape(card[1])}\b", line)):
                continue
            # A RESERVATION on the board that main does not show yet still holds the card.
            if not _dev_open_reservation(ctx, _dev_board(ctx), card[1]):
                candidates.append((number, card[1], row.route.strip().upper()))
    # Scope new work before slot allocation. Existing holders and resumes
    # across the entire lane still count against the same limits.
    eligible = getattr(args, "dispatch_filter", None)
    if eligible is not None:
        candidates = [c for c in candidates if eligible(*c)]
    first = getattr(args, "dispatch_first", None)
    if first:
        # Stable promotion of an already eligible card. Resumes and all
        # lane, provider and account caps still apply inside _dev_admissions.
        candidates.sort(key=lambda c: f"{c[0]}/{c[1]}" != first)
    effective_ember_cap = ember_cap
    if ember_cap is not None:
        unseen = set(getattr(args, "dispatch_holders", ())) - visible
        effective_ember_cap -= sum(n in plans and _dev_is_ember_holder(holder) for n, holder in unseen)
    ember_note = (f", ember cap {ember_cap}" if ember_cap is not None else ", ember on") if ember else ""

    # Keep the board state visible, but never allocate a worker reply to a hosted check.
    admissions = [dict(s, state="active") if (s["plan"], s["holder"]) in proving else s for s in states]

    def select(excluded):
        remaining = [c for c in candidates if f"{c[0]}/{c[1]}" not in excluded]
        admits = _dev_admissions(admissions, cap, per_tick, free, remaining, room,
                                 ember=ember, ember_cap=effective_ember_cap, one_shots=one_shots)
        return lines + checks + admits + [f"{summary}; free {free if free is not None else 'unlimited'}, "
                                          f"{len(admits)} admitted{account}{ember_note}"]

    if getattr(args, "dispatch_snapshot", None) is not None:
        # A local preparation failure can free a slot without another board read.
        args.dispatch_snapshot.select = select
    return select(set())


# A Dispatcher line that says `every two-repository card` lets the dispatcher start any card naming two
# repositories, as one chat whose start message names both (Lead, 8 Dec 2026); otherwise each such
# card must be named on the line.
_DEV_EVERY_TWO_REPOSITORY = re.compile(r"(?i)\bevery two-repository card\b")


def _dev_one_shot_match(state, one_shots):
    """Match the original GitHub reservation. A holder name can be reused."""
    reservation = state.get("reservation")
    return bool(one_shots and reservation and
                (str(state["plan"]), state["card"], state["holder"], str(reservation)) in one_shots)


def _dev_admissions(states, cap, per_tick, free, candidates, account_room=None, ember=False, ember_cap=None,
                    one_shots=()):
    """What `--free` lets the dispatcher do: replies to stopped holders (proof or blocked), oldest first, then
    READY cards in lane order, up to min(cap - open writers, free); starts also stop at the
    per-tick limit. A None `cap`, `per_tick` or `free` is unlimited and drops out of the minimum.
    `account_room` is the release's ChatGPT account cap minus every lane's open
    writers, when the release page has one. Holders named `-e<n>` count only against
    `ember_cap`, never against ChatGPT caps. With the brief's `Ember: on` line (`ember`), N-route
    cards are admitted to Ember (`ADMIT EMBER`), uncapped unless the line sets `ember_cap`; without
    it they start in ChatGPT like any card. Reads only; the dispatcher records an admitted resume
    with its ACK."""
    opens = sum(state["state"] in _DEV_OPEN_STATES and not _dev_is_ember_holder(state["holder"]) for state in states)
    rooms = [room for room in (None if cap is None else cap - opens, free, account_room) if room is not None]
    openings = max(0, min(rooms)) if rooms else len(candidates) + len(states) + 1
    ember_opens = sum(state["state"] in _DEV_OPEN_STATES and _dev_is_ember_holder(state["holder"]) for state in states)
    ember_openings = max(0, ember_cap - ember_opens) if ember_cap is not None else None
    waiting = sorted((s for s in states if s["state"] in ("resume waiting", "blocked, reply waiting")
                      and s.get("resume_admissible", True) and not _dev_one_shot_match(s, one_shots)),
                     key=lambda s: int(s["resume"]))
    admits = []
    for s in waiting:
        if _dev_is_ember_holder(s["holder"]):
            if ember_openings is None or ember_openings > 0:
                admits.append(f"ADMIT RESUME [{s['plan']}] {s['card']} to {s['holder']} reply: {s['resume']}")
                if ember_openings is not None:
                    ember_openings -= 1
        elif openings > 0:
            admits.append(f"ADMIT RESUME [{s['plan']}] {s['card']} to {s['holder']} reply: {s['resume']}")
            openings -= 1
    starts = openings if per_tick is None else max(0, min(openings, per_tick))
    for item in candidates:
        plan, card = item[:2]
        route = item[2] if len(item) > 2 else ""
        if ember and route == "N":
            if ember_openings is None or ember_openings > 0:
                admits.append(f"ADMIT EMBER [{plan}] {card}")
                if ember_openings is not None:
                    ember_openings -= 1
        elif starts > 0 and openings > 0:
            admits.append(f"ADMIT START [{plan}] {card}")
            starts -= 1
            openings -= 1
    return admits


def _dev_progress_record(text, row, progress):
    if "|" in progress or "\n" in progress or "\r" in progress or len(progress) > 600:
        raise ValueError("Progress must fit one documented task table cell")
    lines = text.splitlines(keepends=True)
    old = lines[row.line - 1]
    body = old.rstrip("\r\n")
    parts = body.split("|")
    if len(parts) != len(_DEV_TASK_HEADER) + 2:
        raise ValueError("task row is not a canonical table row")
    raw = parts[-2]
    if raw.strip():
        left, right = raw[:len(raw) - len(raw.lstrip())], raw[len(raw.rstrip()):]
    else:
        left, right = raw[:1], raw[1:]
    parts[-2] = left + progress + right
    lines[row.line - 1] = "|".join(parts) + old[len(body):]
    return "".join(lines)


def _dev_task_claim_effects(workspace, args):
    from otto.effects import record_from_template

    ctx = _dev_context(workspace, args)
    board = _dev_board(ctx)
    # The new holder replaces one the board released: the record clears it and names the new one.
    row = _dev_task_row(ctx, args.card)
    if _dev_names_releasable_holder(ctx, row):
        row = _dev_admission_row(ctx, row, _dev_board_posts(_dev_comments(ctx, board)))
    if _dev_is_38_continuation(ctx, row):
        original, holder, closed = _dev_38_continuation_state(row)
        if closed or (holder and holder != args.holder):
            raise ValueError(f"{row.task_id}: continuation state changed before claim effects")
        progress = row.progress if holder else f"{original}; holder: {args.holder}"
        main_progress = _dev_38_main_progress(ctx, row)
        if main_progress not in {original, progress}:
            raise ValueError(f"{row.task_id}: canonical Progress on main differs; refresh before claim")
    else:
        if _DEV_HOLDER.search(row.progress):
            progress = row.progress
        elif (row.progress == "[ ] blocking" or _DEV_CARRIED_OPEN.fullmatch(row.progress)
              or _DEV_CARRIED_NOTE.fullmatch(row.progress) or _DEV_OPEN_NOTE.fullmatch(row.progress)):
            progress = f"{row.progress}; holder: {args.holder}"
        else:
            progress = f"[ ] holder: {args.holder}"
        main_progress = progress
    # Notes too long for the cell (Plan 63 US-1's hand-written 1,708 characters, #3191) move whole
    # onto the RESERVATION post, and the cell points there, as `task release` does (#3343).
    notes = None
    if len(progress) > 600 and not _DEV_HOLDER.search(row.progress) and not _dev_is_38_continuation(ctx, row):
        notes = row.progress[len("[ ] — "):] if row.progress.startswith("[ ] — ") else row.progress[len("[ ] "):]
        progress = main_progress = f"[ ] — notes before claim are on the RESERVATION post; holder: {args.holder}"
    holder_marker = f"<!-- otto:plan:{ctx.number}:task:{row.task_id}:holder:{args.holder} -->"
    # Main, not an unmerged checkout or board post, serializes the two carried
    # cards. The first call prepares the record; retry after its checked PR has
    # merged to main to publish the normal reservation marker.
    record = record_from_template(workspace.root, ctx.path / "tasks.md",
                                  _dev_progress_record(ctx.tasks, row, progress), previous=ctx.tasks)
    if _dev_is_38_continuation(ctx, row) and main_progress != progress:
        return (record,)
    marker = _dev_reservation_key(ctx, board, row.task_id, args.holder)
    body = f"RESERVATION {row.task_id} holder: {args.holder}" + (f"\nnotes: {notes}" if notes else "")
    if marker != holder_marker:
        body += f"\n\n{holder_marker}"
    return (record, dispatch_guard.guarded(_dev_post(workspace, ctx, board, args, "STATUS", body, marker)))


def _dev_release_role(workspace, ctx, session):
    """The first of the dispatcher, orchestrator and manager roles the session holds on this plan,
    or None. That role names the RELEASE post's sender."""
    for role in ("dispatcher", "orchestrator", "manager"):
        if session in _dev_role_ids(workspace, ctx, role):
            return role
    return None


def _dev_released_progress(progress, holder):
    """The Progress cell a release writes: the holder clause removed, so `[ ] holder: w` reads
    `[ ]`, `[ ] blocking; holder: w` reads `[ ] blocking` and `[ ] holder: w; note` reads
    `[ ] — note`."""
    released = re.sub(rf"(?:\s*;\s*|(?<=\])\s+)holder:\s*{re.escape(holder)}(?=[\s;]|$)", "",
                      progress, count=1)
    # Notes written after the holder (`[ ] holder: w; ruling …`) stay, as the dash form of an open
    # note, which may name merges and READY-PROOFs: `[ ] — ruling …` (Plan 09 09-B1, #2696).
    released = re.sub(r"^\[ \]\s*;\s*(?=\S)", "[ ] — ", released, count=1)
    if not _dev_unclaimed_progress(released):
        raise ValueError(f"{progress!r} has no unclaimed form once {holder} is released")
    return released


def _dev_reservation_message_id(workspace, ctx, board, card, holder):
    """The message ID of `holder`'s latest RESERVATION post for `card`: the RELEASE's reply.

    Legacy RESERVATION posts without a canonical mailbox header (`message_id` / `to_session`)
    still hold the card in `_dev_open_reservation`; fall back to the GitHub comment ID, which
    `_dev_holder_reservations` already accepts as the RELEASE's `reply_to`.
    """
    reservations = _dev_holder_reservations(ctx, board, card, holder)
    if not reservations:
        raise ValueError(f"{card}: expected a RESERVATION post for {holder} on the plan board")
    comment = reservations[-1][0]
    try:
        return _dev_parse_message(workspace, comment.get("body") or "").message_id
    except ValueError:
        if comment.get("id"):
            return str(comment["id"])
        raise

def _dev_task_release_role_guard(workspace, args):
    _dev_token(args.session, "session")
    ctx = _dev_context(workspace, args)
    if _dev_release_role(workspace, ctx, args.session) is None:
        raise ValueError(f"session {args.session!r} is not recorded for role dispatcher, orchestrator or "
                         "manager in the lane Roles or Run start / Release lead record "
                         "(start-session, Check the brief first)")
    return []


def _dev_release_row(ctx, card):
    """The card's row, or, when tasks.md has no row for it, a stand-in with an empty Progress cell.
    A row split or renamed after its claim (Plan 09's 09-B became 09-B1 and 09-B2) leaves the
    board's open RESERVATION holding an account slot; only its RELEASE can free it."""
    matches = [row for row in ctx.rows if row.task_id == card]
    if not matches:
        return SimpleNamespace(task_id=card, progress="", outcome="", scope="", rowless=True)
    return _dev_task_row(ctx, card)


def _dev_task_release_guard(workspace, args):
    ctx = _dev_context(workspace, args)
    if ctx.fields["Status"] != "active":
        return ["task release requires an active authorized plan (start-session)"]
    _dev_token(args.expected_holder, "expected holder")
    row = _dev_release_row(ctx, args.card)
    board = _dev_board(ctx)
    reserved = _dev_open_reservation(ctx, board, row.task_id)
    if getattr(row, "rowless", False):
        if reserved is None:
            return [f"{row.task_id}: no row in tasks.md and no open RESERVATION on the plan board; "
                    "nothing to release"]
    elif _DEV_REVIEW.fullmatch(row.task_id) or _dev_closed(row, ctx):
        return [f"{row.task_id}: release an open non-review task card"]
    held = _DEV_HOLDER.search(row.progress)
    if not held:
        # The open RESERVATION is authoritative whether Progress is still unclaimed or records the
        # work without parsing a holder; only its exact holder may be released.
        if not reserved:
            return [f"{row.task_id}: no holder is recorded; nothing to release"]
        if reserved != args.expected_holder:
            return [f"{row.task_id}: held by {reserved} on the plan board, not {args.expected_holder}; "
                    "name the recorded holder"]
    elif held[1] != args.expected_holder and reserved != args.expected_holder:
        return [f"{row.task_id}: held by {held[1]}, not {args.expected_holder}; name the recorded holder"]
    # Progress may name another holder than the board's open RESERVATION (Plan 63 US-1, #3191: a
    # hand-edited Progress re-pointed it with no RELEASE). Releasing the board's holder answers its
    # RESERVATION and leaves Progress as it is; the holder Progress names then claims the card.
    if not args.reason.strip() or re.search(r"[\r\n]", args.reason):
        return [f"{row.task_id}: release needs --reason on one line"]
    if held and held[1] == args.expected_holder:
        _dev_released_progress(row.progress, args.expected_holder)
    if reserved != args.expected_holder:
        return [f"{row.task_id}: the plan board has no open RESERVATION by {args.expected_holder} to release"]
    _dev_reservation_message_id(workspace, ctx, board, row.task_id, args.expected_holder)
    return []


def _dev_release_branch_head(ctx, row):
    """[(branch, head)] for the RELEASE: the card's task branch in each recorded plan repository
    that has it, written `owner/repo:branch` outside the plan's own repository, so a restart
    continues the code where it is. A repository that cannot be read reads `unreadable`, never
    `none`; `none` means no recorded repository has the branch."""
    own = ctx.repository.casefold()
    try:
        repositories = list(dict.fromkeys([*_dev_branch_pairs(ctx), own]))
    except ValueError:
        repositories = [own]
    default = f"task/{ctx.number}/{row.task_id}"
    heads = []
    for repository in repositories:
        try:
            names, tips = _dev_task_branch_tips(ctx, row, repository)
        except (ValueError, OSError, RuntimeError):
            heads.append((default if repository == own else f"{repository}:{default}", "unreadable"))
            continue
        if tips:
            name, tip = tips[0]
            heads.append((name if repository == own else f"{repository}:{name}", tip))
    return heads or [(default, "none")]


def _dev_task_release_effects(workspace, args):
    from otto.effects import record_from_template

    ctx = _dev_context(workspace, args)
    row = _dev_release_row(ctx, args.card)
    board = _dev_board(ctx)
    holder = args.expected_holder
    # The branch is only read: its name and head go on the RELEASE, and no ref moves.
    heads = _dev_release_branch_head(ctx, row)
    # A hold only the board shows has no Progress to clear; the RELEASE alone answers it.
    # A board RESERVATION whose holder Progress does not name leaves Progress as it is.
    named = _DEV_HOLDER.search(row.progress)
    released = _dev_released_progress(row.progress, holder) if named and named[1] == holder else None
    # Notes too long for the cell (a hand-written 09-B1 cell of 1,115 characters, #2696) move whole
    # onto the RELEASE post, and the cell points there.
    notes = released[len("[ ] — "):] if released and len(released) > 600 and released.startswith("[ ] — ") else None
    if notes:
        released = "[ ] — notes before release are on the RELEASE post"
    record = (record_from_template(workspace.root, ctx.path / "tasks.md",
                                   _dev_progress_record(ctx.tasks, row, released), previous=ctx.tasks)
              if released is not None else None)
    # One RELEASE per holder: two holders released at the same head (`none` after two failed
    # starts) each get their own post.
    marker = f"<!-- otto:plan:{ctx.number}:task:{row.task_id}:release:{holder} -->"
    reply_to = _dev_reservation_message_id(workspace, ctx, board, row.task_id, holder)
    if (len(_dev_holder_reservations(ctx, board, row.task_id, holder)) > 1
            or _dev_marker_without_release(ctx, board, marker, row.task_id)):
        # A holder that claimed the card again gets one RELEASE per RESERVATION, and a post that
        # carries the plain marker without reading as this card's RELEASE — the hand-written
        # narrative `**RELEASE `145/TH-3a`** — …` is no answer, so it strands its holder — is not
        # this operation's artifact: keying the new RELEASE on it would close the sanctioned repair
        # path exactly when it is needed (#4080/8279896918).
        marker = f"<!-- otto:plan:{ctx.number}:task:{row.task_id}:release:{holder}:{reply_to} -->"
    body = (f"RELEASE {row.task_id} holder: {holder}\n"
            f"reason: {args.reason.strip()}\n"
            + "".join(f"branch: {branch}\nhead: {head}\n" for branch, head in heads)
            + (f"notes: {notes}\n" if notes else "") + marker)
    role = _dev_release_role(workspace, ctx, args.session)
    sender = args.session if _dev_closer_mailbox(args.session, role) else role
    post = _dev_post(workspace, ctx, board, args, "RELEASE", body, marker, role=sender, reply_to=reply_to)
    return (record, post) if record is not None else (post,)


def _dev_task_release_args(parser):
    _dev_card_args(parser)
    parser.add_argument("--expected-holder", required=True,
                        help="the holder Progress names; a release clears only this one")
    parser.add_argument("--reason", required=True, help="why the card goes back to READY; one line")


def _dev_carried_from(ctx):
    """The earlier releases this plan is carried from into its current release.

    Read from the same move records release_carry uses (a whole-plan "(from Release M, ...)" line or
    moved rows), never from prose: only a plan carried into ctx.release may name a plan branch of an
    earlier release. A later release never qualifies.
    """
    import release_carry

    root = getattr(getattr(ctx, "workspace", None), "root", ctx.path.parent.parent)
    entries, _ = release_carry.moves(root)
    return {m for entry in entries if entry["plan"] == ctx.path.name and entry["to"] == ctx.release
            for m in entry["from"] if m < ctx.release}


def _dev_carried_card_releases(ctx, row):
    """Earlier releases that explicitly carried this card into the current release."""
    root = getattr(getattr(ctx, "workspace", None), "root", ctx.path.parent.parent)
    import release_carry

    entries, _ = release_carry.moves(root)
    releases = {source for entry in entries
                if entry["plan"] == ctx.path.name and entry["to"] == ctx.release
                and (entry["rows"] is None or row.task_id in entry["rows"])
                for source in entry["from"] if source < ctx.release}
    page = release_carry.open_pages(root).get(ctx.release, "")
    for _number, folder, summary in release_carry.plan_lines(page):
        picked = release_carry.ROWS_LINE.match(summary)
        if folder == ctx.path.name and picked and int(picked[1]) < ctx.release:
            cards = re.split(r"[,\s]+", picked[2].strip())
            if row.task_id in cards:
                releases.add(int(picked[1]))
    return releases


def _dev_branch_pairs(ctx):
    """Read explicit repository/plan-branch pairs from the authoritative row.

    The branch is never inferred from a task branch name. A single-repo
    declaration may omit its repository, in which case it is this workspace.
    """
    pairs = {}
    chunks = re.split(r";(?=\s*(?:[A-Za-z0-9_.-]+/)?[A-Za-z0-9_.-]+:)",
                      ctx.branch_record.replace(chr(96), ""))
    for chunk in chunks:
        repo_match = re.search(r"(?<![\w/-])([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+):", chunk)
        if repo_match:
            repository = repo_match[1].casefold()
        else:
            short = re.search(r"(?<![\w/-])([A-Za-z0-9_.-]+):", chunk)
            repository = (ctx.repository.split("/")[0] + "/" + short[1].casefold()
                          if short and short[1] in {"astrid-dev", "astrid-agent", "astrid-app",
                                                   "astrid-runtime", "otto", "VibeComfy",
                                                   "astrid-pinokio", "Steerable-Motion",
                                                   "poms_packs"} else ctx.repository)
        names = set(re.findall(r"(?<![\w/-])(?:release/\d+/plan-\d+|project/[A-Za-z0-9_.-]+)"
                               r"(?![\w/-])", chunk))
        if not names:
            continue
        if len(names) != 1 or repository in pairs:
            raise ValueError(f"ambiguous plan branch for {repository} in recorded declaration")
        name = names.pop()
        release = re.fullmatch(r"release/(\d+)/plan-(\d+)", name)
        if release and (int(release[2]) != ctx.number
                        or (int(release[1]) != ctx.release
                            and int(release[1]) not in _dev_carried_from(ctx))):
            raise ValueError("recorded plan branch names a different release or plan")
        pairs[repository] = name
    if not pairs:
        raise ValueError("plan branch is not explicitly recorded in Plans and order / Run start")
    return pairs


def _dev_branch(ctx, repository):
    branch = _dev_branch_pairs(ctx).get(repository.casefold())
    if not branch:
        raise ValueError(f"no recorded plan branch for {repository}")
    return branch


def _dev_git_root(workspace, ctx, args, repository):
    from workspace import _origin_identity

    # For another code repository the caller supplies its actual checkout;
    # reject a path whose origin does not identify that repository.
    root = Path(getattr(args, "checkout", None) or workspace.root).resolve()
    origin = _dev_git(root, "remote", "get-url", "origin")
    top = _dev_git(root, "rev-parse", "--show-toplevel")
    if (origin.returncode or top.returncode or Path(top.stdout.strip()).resolve() != root
            or _origin_identity(origin.stdout.strip()) != repository.casefold()):
        raise ValueError(f"checkout origin does not identify {repository}; use --checkout")
    return root


def _dev_git(root, *command):
    import os
    import subprocess

    # GIT_NO_LAZY_FETCH (Git >= 2.46) makes an object this checkout does not hold fail at once
    # instead of lazily fetching it: a genuine miss then reads as a miss, not a slow fetch. It is
    # ignored by older Git, which the reviewed-range walk below is written not to depend on.
    return subprocess.run(["git", *command], cwd=root, text=True, capture_output=True,
                          timeout=30, check=False,
                          env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})


def _dev_ancestor(root, ancestor, descendant):
    if not _DEV_SHA.fullmatch(ancestor):
        raise ValueError("ancestry evidence needs an exact 40-character commit SHA")
    result = _dev_git(root, "merge-base", "--is-ancestor", ancestor, descendant)
    return result.returncode == 0


def _dev_branch_tip(root, branch):
    result = _dev_git(root, "rev-parse", "--verify", f"refs/remotes/origin/{branch}^{{commit}}")
    if result.returncode or not _DEV_SHA.fullmatch(result.stdout.strip()):
        raise ValueError(f"fetch recorded plan branch origin/{branch} before closure")
    return result.stdout.strip()


_DEV_READY_BULLET = re.compile(
    r"(?m)^[ \t]*[-*][ \t]+(?:banodoco/)?(astrid-dev|astrid-agent|astrid-app|astrid-runtime|VibeComfy|astrid-pinokio)"
    r"[ \t]+([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)[ \t]+([0-9a-f]{40})[.,;:]?[ \t]+([^\n]+)")
_DEV_READY_HEAD = re.compile(r"(?m)^READY-PROOF[ \t]+([A-Za-z0-9][A-Za-z0-9.-]*)[ \t]*$")
_DEV_READY_CLAIMS = re.compile(r"(?i)\bclaims left:[ \t]*(\S[^\n]*(?:\n(?![ \t]*\n)[^\n]*)*)")


def _dev_ready_bulleted(body, skip=()):
    """A READY-PROOF written as `READY-PROOF <card>`, one `- <repo> <branch> <sha> <tests and run>`
    line per repository (one or more), then one `claims left:`.
    Returns the one-repository block for the first repository not in `skip` (so the primary proof
    takes the first and each --also-ready-proof the next), or None for any other shape. One bullet
    is the same shape (dependable EA-3c, #3168 7665260438, was refused for having only one)."""
    head, claims = _DEV_READY_HEAD.search(body), _DEV_READY_CLAIMS.search(body)
    bullets = list(_DEV_READY_BULLET.finditer(body))
    if not head or not claims or not bullets:
        return None
    skipped = {str(item).casefold() for item in skip}
    for bullet in bullets:
        repository = f"banodoco/{bullet[1]}"
        if repository.casefold() in skipped:
            continue
        return (f"READY-PROOF {head[1]} {repository} {bullet[2]} {bullet[3]} {bullet[4].strip()} "
                f"claims left: {' '.join(claims[1].split())}")
    return None


def _dev_ready_document(workspace, text, skip=()):
    try:
        message = _dev_parse_message(workspace, text)
    except ValueError as error:
        raise _DevProblem(str(error), "worker: re-post the READY-PROOF as a board comment") from error
    # A chat names the repository by its short name ("astrid-app"): every plan repository is under
    # banodoco, so read it as banodoco/astrid-app instead of refusing a proof that is exact otherwise.
    body = re.sub(r"(?m)^(READY-PROOF[ \t]+(?:[A-Za-z0-9][A-Za-z0-9.-]*[ \t]+)?)(astrid-dev|astrid-agent|astrid-app|astrid-runtime|VibeComfy|astrid-pinokio)(?=[ \t])",
                  r"\1banodoco/\2", message.body)
    body = _dev_ready_bulleted(body, skip) or body
    match = _DEV_READY_PROOF_ONE_LINE.search(body) or _DEV_READY_PROOF.search(body)
    if not match or message.message_type != "READY-PROOF":
        raise _DevProblem("READY-PROOF needs repository, branch, exact SHA, tests run and "
                          "claims left: (close-task step 2)",
                          "worker: re-post a READY-PROOF with repository, branch, exact SHA, tests run "
                          "and claims left")
    return message, match


def _dev_worker_ready(workspace, ctx, board, row, reference, skip=()):
    comment = _dev_linked_comment(ctx, board, reference)
    message, ready = _dev_ready_document(workspace, comment.get("body") or "", skip)
    # The proof is a comment on this plan's own board (_dev_linked_comment), so its `run:`
    # header adds nothing: a hand-typed run label no longer refuses an otherwise exact proof.
    if not _dev_names_task_branch(ctx, row, ready[2]):
        raise _DevProblem(f"{row.task_id}: READY-PROOF names {ready[2]}, not the card's branch "
                          f"task/{ctx.number}/{row.task_id}",
                          f"worker: re-post the READY-PROOF for task/{ctx.number}/{row.task_id}, pushed to "
                          "that branch")
    card = _DEV_READY_PROOF_CARD.match(ready[0])
    if card and card[1].casefold() != row.task_id.casefold():
        raise _DevProblem(f"{row.task_id}: READY-PROOF names card {card[1]}, not {row.task_id}",
                          f"dispatcher: pass the READY-PROOF posted for {row.task_id}, then rerun")
    holder = _DEV_HOLDER.search(row.progress)
    if _dev_is_38_continuation(ctx, row):
        _dev_38_main_holder(ctx, row)
    # A proof from an earlier holder on the board's holder chain is judged by task accept's holder
    # check (Lead, 8 Dec 2026): it counts once the current holder or the orchestrator accepts it.
    chain = {holder for holder, _ in _dev_holder_chain(ctx, board, row.task_id)} if holder else set()
    author = _dev_author(message)
    # The lane's recorded orchestrator runs its X and S units in its own container; they have no
    # board identity, so it posts their READY-PROOF itself (core 38-L9 by core-38-L9-2, #2693
    # 7664466377). The orchestrator is accountable for its lane's writers.
    orchestrators = _dev_role_ids(workspace, ctx, "orchestrator") if ctx.lane else set()
    if holder and holder[1] != author and author not in orchestrators and not {holder[1], author} <= chain:
        raise _DevProblem(f"{row.task_id}: READY-PROOF author differs from the recorded holder",
                          f"dispatcher: pass the READY-PROOF that {holder[1]} posts for this card, then rerun")
    return comment, message, ready


def _dev_author(message):
    """The holder a board message speaks for: its session, except for an orchestrator holding a card as
    its own holder (#3455), whose holder is its mailbox name and whose session is its own session id, in
    whatever form its host gives (a cloud `session_…` id or a local Claude Code id; Plan 94 ER-P1b,
    #2686 7529367727; the H3 orchestrator on the owner's Mac, 8 Dec 2026)."""
    if message is None:
        return None
    role = message.from_role or ""
    if role.endswith("-orchestrator") and message.from_session:
        return role
    return message.from_session


_DEV_ACTIONS_RUN = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/actions/runs/([1-9]\d*)"
    r"(?:/(?:attempts|job)/[1-9]\d*)?/?")


def _dev_remote_tip(repository, branch):
    """The commit `branch` names on GitHub, or None when GitHub itself says the branch is gone.

    Only a ref GitHub refuses as missing — 404, or 422 for an unprocessable reference — reads as a
    gone branch (`_dev_commit_missing`). Every other failure is a transport one — a 5xx, a timeout,
    or `gh_cache` exhausting its retry against a rate limit — and is re-raised verbatim: reading a
    transient 403 as a gone branch handed `current` a `None` tip, so it reported its clean-checkout
    text instead of the refusal (#30/rowA).
    """
    from urllib.parse import quote

    try:
        ref = _dev_api("GET", f"/repos/{repository}/git/ref/heads/{quote(branch, safe='/')}")
    except ValueError as exc:
        if not _dev_commit_missing(exc):
            raise
        return None
    obj = ref.get("object") if isinstance(ref, dict) else None
    tip = obj.get("sha") if isinstance(obj, dict) else None
    if (not isinstance(tip, str) or not _DEV_SHA.fullmatch(tip)
            or ref.get("ref") != f"refs/heads/{branch}" or obj.get("type") != "commit"):
        return None
    return tip


# GitHub answers a commit it does not hold with 404 (and 422 for an
# unprocessable reference). The typed status is the production signal
# (`otto.effects._ApiStatus`); the text covers a transport that reports the same
# refusal as a bare message — `gh api` writes "Not Found (HTTP 404)", and the
# local test transport writes "commit unavailable".
_DEV_COMMIT_MISSING = re.compile(r"\b(?:404|422)\b|\bcommit unavailable\b", re.I)


def _dev_commit_missing(exc):
    """True only when GitHub itself said this commit is not in this repository.

    Every other `_dev_api` failure — a 5xx, a timeout, or `gh_cache` exhausting
    its retry against a broker blip — is a transport failure. Reading one as a
    missing commit refused every Plan 142 card with a false
    `merge <sha> is not a commit in the plan's recorded repositories`
    (`CHECK [142] R1.x: unmerged dependencies`), nearly writing that to
    `tasks.md` (#5476, RM#22/8137747536).
    """
    status = getattr(exc, "status", None)
    if isinstance(status, int) and not isinstance(status, bool):
        return status in (404, 422)
    return bool(_DEV_COMMIT_MISSING.search(str(exc)))


def _dev_merge_repository(ctx, merge, run=None, row=None):
    """The recorded plan repository holding `merge`, and its recorded plan branch.

    The repository comes from the plan's branch record, never a local checkout.
    An Actions run URL in --run names the repository when the plan has several.
    A pack proof venue the card names (row) adds that repository's release main.
    """
    pairs = _dev_branch_pairs(ctx)
    if row is not None:
        pairs = {**_dev_pack_venue_pairs(ctx, row), **pairs}
    actions = _DEV_ACTIONS_RUN.fullmatch(run or "")
    candidates = ([actions[1].casefold()] if actions and actions[1].casefold() in pairs
                  else list(pairs))
    found = []
    for repository in candidates:
        try:
            commit = _dev_api("GET", f"/repos/{repository}/commits/{merge}")
        except ValueError as exc:
            if not _dev_commit_missing(exc):
                raise
            continue
        if isinstance(commit, dict) and commit.get("sha") == merge:
            found.append(repository)
    if not found:
        raise ValueError(f"merge {merge} is not a commit in the plan's recorded "
                         f"repositories ({', '.join(candidates)}); pass the full merge SHA")
    if len(found) > 1:
        raise ValueError(f"merge {merge} is in several recorded repositories ({', '.join(found)}); "
                         "pass --run as an Actions run URL of the repository it was merged in")
    return found[0], pairs[found[0]]


def _dev_issue_comment(ctx, reference):
    """A comment on an astrid-dev issue, by URL or bare id, and its canonical URL."""
    hit = _DEV_COMMENT_LINK.fullmatch(reference)
    identity = hit[3] if hit else reference
    if (hit and hit[1].casefold() != ctx.repository.casefold()) or not re.fullmatch(r"[1-9]\d*", identity):
        raise ValueError(f"{reference} is not a comment URL on {ctx.repository}: use "
                         f"https://github.com/{ctx.repository}/issues/<n>#issuecomment-<id>")
    item = _dev_api("GET", f"/repos/{ctx.repository}/issues/comments/{identity}")
    issue = re.fullmatch(rf"https://api\.github\.com/repos/{re.escape(ctx.repository)}/issues/([1-9]\d*)",
                         (item.get("issue_url") or "") if isinstance(item, dict) else "", re.I)
    if (not isinstance(item, dict) or str(item.get("id")) != identity or not issue
            or (hit and issue[1] != hit[2])):
        raise ValueError(f"comment {reference} does not exist on {ctx.repository}")
    return item, f"https://github.com/{ctx.repository}/issues/{issue[1]}#issuecomment-{identity}"


def _dev_prior_landing(ctx, row, repository, sha, branch=None):
    """Verify a commit's repository and ancestry on a release this card was carried from."""
    repository = repository.casefold()
    pairs = _dev_branch_pairs(ctx)
    if repository not in pairs:
        raise ValueError(f"prior landing repository {repository} is not one of the plan's recorded "
                         f"repositories ({', '.join(pairs)})")
    if not _DEV_SHA.fullmatch(sha):
        raise ValueError("prior landing needs an exact 40-character commit SHA")
    try:
        commit = _dev_api("GET", f"/repos/{repository}/commits/{sha}")
    except ValueError as exc:
        raise ValueError(f"prior landing {repository}@{sha} is not a commit in that repository") from exc
    if not isinstance(commit, dict) or commit.get("sha") != sha:
        raise ValueError(f"prior landing {repository}@{sha} is not a commit in that repository")
    sources = sorted(_dev_carried_card_releases(ctx, row), reverse=True)
    if branch:
        match = re.fullmatch(r"release/(\d+)/main", branch)
        if not match or int(match[1]) not in sources:
            raise ValueError(f"prior landing branch {branch} is not a release this plan was carried from")
        candidates = [branch]
    else:
        candidates = [f"release/{source}/main" for source in sources]
    landed = []
    for candidate in candidates:
        tip = _dev_remote_tip(repository, candidate)
        if tip and _dev_dependency_ancestor(repository, sha, tip):
            landed.append(candidate)
    if not landed:
        raise ValueError(f"prior landing {repository}@{sha} is not an ancestor of a carried-from "
                         f"release main ({', '.join(candidates) or 'none recorded'})")
    return repository, sha, landed[0]


def _dev_landing_receipt(ctx, row, reference, sha):
    """Require this release Lead's explicit DECISION for this card and landing."""
    item, receipt = _dev_issue_comment(ctx, reference)
    body = (item.get("body") or "").strip()
    if not body:
        raise ValueError(f"receipt {receipt} is empty")
    try:
        decision = _dev_parse_message(ctx.workspace, body)
        leads = _dev_release_leads(ctx.workspace, ctx.release)
        authorized = (decision.message_type == "DECISION"
                      and (decision.from_session in leads or decision.from_role in leads))
    except ValueError:
        authorized = False
    if not authorized:
        raise ValueError(f"receipt {receipt} is not a DECISION from the recorded "
                         f"Release {ctx.release} Lead")
    candidates = re.findall(r"(?<![0-9a-f])[0-9a-f]{8,40}(?![0-9a-f])", decision.body, re.I)
    if (not re.search(rf"\b{re.escape(row.task_id)}\b", decision.body)
            or not re.search(r"\brecord-only close\b", decision.body, re.I)
            or not any(sha.startswith(candidate.casefold()) for candidate in candidates)):
        raise ValueError(f"receipt {receipt} does not explicitly authorize {row.task_id} "
                         f"record-only close against {sha}")
    return receipt


def _dev_records_landing(ctx, row, repository, sha):
    """Verify an astrid-dev card's squash/merge landing and the head of its records PR on main."""
    repository = repository.casefold()
    if repository != "banodoco/astrid-dev" or repository != ctx.repository.casefold():
        raise ValueError(f"records landing repository {repository} must be banodoco/astrid-dev")
    if not _DEV_SHA.fullmatch(sha):
        raise ValueError("records landing needs an exact 40-character commit SHA")
    try:
        commit = _dev_api("GET", f"/repos/{repository}/commits/{sha}")
    except ValueError as exc:
        raise ValueError(f"records landing {repository}@{sha} is not a commit in that repository") from exc
    if not isinstance(commit, dict) or commit.get("sha") != sha:
        raise ValueError(f"records landing {repository}@{sha} is not a commit in that repository")
    tip = _dev_remote_tip(repository, "main")
    if not tip or not _dev_dependency_ancestor(repository, sha, tip):
        raise ValueError(f"records landing {repository}@{sha} is not an ancestor of main")
    pulls = _dev_api("GET", f"/repos/{repository}/commits/{sha}/pulls?per_page=100")
    if not isinstance(pulls, list) or len(pulls) >= 100:
        raise ValueError("records landing needs a complete bounded associated-PR list")
    candidates = []
    for pull in pulls:
        if not isinstance(pull, dict):
            continue
        base = pull.get("base") or {}
        base_repo = base.get("repo") or {}
        head = pull.get("head") or {}
        merged = pull.get("merged") is True or bool(pull.get("merged_at"))
        if (merged and pull.get("state") == "closed" and pull.get("merge_commit_sha") == sha
                and base.get("ref") == "main"
                and str(base_repo.get("full_name") or "").casefold() == repository
                and isinstance(head.get("sha"), str) and _DEV_SHA.fullmatch(head["sha"])
                and isinstance(pull.get("number"), int)):
            candidates.append(pull)
    if len(candidates) != 1:
        raise ValueError(f"records landing {sha} does not identify one merged records PR on main")
    pull = candidates[0]
    text = f"{pull.get('title') or ''}\n{pull.get('body') or ''}"
    if not re.search(rf"\b{re.escape(row.task_id)}\b", text):
        raise ValueError(f"records PR #{pull['number']} does not name {row.task_id}")
    return pull["head"]["sha"], f"https://github.com/{repository}/pull/{pull['number']}"


def _dev_records_landing_receipt(ctx, row, reference):
    """Require a recorded Lead or orchestrator RULING naming this card's records-PR proof venue.
    Return the receipt's URL and the parsed RULING."""
    item, receipt = _dev_issue_comment(ctx, reference)
    body = (item.get("body") or "").strip()
    if not body:
        raise ValueError(f"receipt {receipt} is empty")
    try:
        ruling = _dev_parse_message(ctx.workspace, body)
        authorities = (_dev_release_leads(ctx.workspace, ctx.release)
                       | _dev_role_ids(ctx.workspace, ctx, "orchestrator"))
        authorized = (ruling.message_type == "RULING"
                      and bool({ruling.from_session, ruling.from_role} & authorities))
    except ValueError:
        authorized = False
    if not authorized:
        raise ValueError(f"receipt {receipt} is not a RULING from the recorded orchestrator or "
                         f"Release {ctx.release} Lead")
    if (not re.search(rf"\b{re.escape(row.task_id)}\b", ruling.body)
            or not re.search(r"\brecords? PR\b", ruling.body, re.I)):
        raise ValueError(f"receipt {receipt} does not explicitly authorize {row.task_id} "
                         "records-PR proof")
    return receipt, ruling


def _dev_supersedes_receipt(ruling, receipt, retired, closure, pull):
    """Whether the recorded RULING at `receipt` supersedes a closure's earlier receipt `retired`:
    it names the closure's records PR `pull` (as `#<number>` or by URL), links the closure comment
    itself, and is a later comment of the same repository. A closure that a later ruling keeps as
    canonical is read with the receipt task close wrote, though the record now names the ruling
    (Plan 12 R18-0)."""
    def comment(reference):
        repo, issue, identity = _DEV_COMMENT_LINK.fullmatch(reference).groups()
        return repo.casefold(), issue, identity

    body = ruling.body
    repo, number = _DEV_PR_LINK.fullmatch(pull).groups()
    named = (bool(re.search(rf"(?<![\w&#])#{number}(?!\d)", body))
             or any(found[1].casefold() == repo and found[2] == number
                    for found in _DEV_PR_LINK.finditer(body)))
    later, earlier = comment(receipt), comment(retired)
    linked = any((found[1].casefold(), found[2], found[3]) == comment(closure)
                 for found in _DEV_COMMENT_LINK.finditer(body))
    return bool(named and linked and earlier[:1] == later[:1] and int(earlier[2]) < int(later[2]))


_DEV_PACK_ROUTE = re.compile(
    r"([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?"
    r"(?:\s*,\s*[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?|\s+and\s+[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?)*)"
    r"\s+by\s+pack\s+PR", re.I)


def _dev_pack_pr_repositories(ctx):
    """Casefolded `owner/repo` names the plan's branch record explicitly routes `by pack PR`,
    within the workspace's own GitHub owner."""
    owner = ctx.repository.split("/")[0].casefold()
    repositories = set()
    for match in _DEV_PACK_ROUTE.finditer(getattr(ctx, "branch_record", None) or ""):
        for piece in re.split(r"\s*,\s*|\s+and\s+", match.group(1), flags=re.I):
            token = piece.strip()
            if not token:
                continue
            repo = token if "/" in token else f"{owner}/{token}"
            if repo.split("/", 1)[0].casefold() == owner:
                repositories.add(repo.casefold())
    return repositories


def _dev_direct_main_landing(ctx, row, merge, reference, release=None):
    """Verify a card that landed by its own PR straight onto release/<N>/main, not a plan branch.

    `reference` is that PR's URL. The PR must be merged, based on release/<N>/main of its
    repository, and have `merge` as its merge commit, and `merge` must be on that branch's tip.
    The repository is one the card or the plan's branch record names (including a pack repository
    the plan explicitly routes `by pack PR`, or any of the workspace's code repositories when
    neither names one). `release` is the release whose main the PR landed on, defaulting to the
    plan's own (`ctx.release`); a dependency reader passes the release the closed line records so
    a card landed in an earlier release verifies against that release, not the plan's. Returns
    (repository, pull, PR link).
    """
    found = _DEV_PR_LINK.fullmatch(reference or "")
    if not found:
        raise ValueError("--pr must be https://github.com/<owner>/<repository>/pull/<number>")
    repository, number = found[1].casefold(), found[2]
    owner, name = repository.split("/", 1)
    pack_repos = _dev_pack_pr_repositories(ctx)
    if (owner != ctx.repository.split("/")[0].casefold()
            or (not re.fullmatch(_DEV_REPOSITORIES.pattern, name, re.I)
                and repository not in pack_repos)):
        raise ValueError(f"--pr names {repository}, which is not one of the workspace's code repositories")
    try:
        recorded = set(_dev_branch_pairs(ctx))
    except ValueError:
        recorded = set()
    named = {f"{owner}/{card.casefold()}" for card in _dev_card_repositories(row)} | recorded | pack_repos
    if named and repository not in named:
        raise ValueError(f"{row.task_id}: --pr names {repository}, but the card and its plan name "
                         f"{', '.join(sorted(named))}")
    branch = f"release/{ctx.release if release is None else release}/main"
    pull = _dev_api("GET", f"/repos/{repository}/pulls/{number}")
    link = f"https://github.com/{repository}/pull/{number}"
    if not isinstance(pull, dict):
        raise ValueError(f"cannot read {link}")
    base, head = pull.get("base") or {}, pull.get("head") or {}
    if not (pull.get("merged") is True or pull.get("merged_at")) or pull.get("state") != "closed":
        raise ValueError(f"{link} is not merged")
    if _dev_instant(pull.get("merged_at")) is None:
        raise ValueError(f"{link} has no valid merged_at timestamp ({pull.get('merged_at')!r}); the merge "
                         "instant orders its landing proof")
    if (base.get("ref") != branch
            or str((base.get("repo") or {}).get("full_name") or "").casefold() != repository):
        raise ValueError(f"{link} targeted {base.get('ref')}, not {repository}:{branch}; only a PR "
                         "whose base is the release's main branch lands directly")
    if pull.get("merge_commit_sha") != merge:
        raise ValueError(f"--merge {merge} is not the merge commit of {link} "
                         f"({pull.get('merge_commit_sha')})")
    if not (isinstance(head.get("sha"), str) and _DEV_SHA.fullmatch(head["sha"])):
        raise ValueError(f"{link} has no readable head commit")
    try:
        commit = _dev_api("GET", f"/repos/{repository}/commits/{merge}")
    except ValueError as exc:
        raise ValueError(f"merge {merge} is not a commit in {repository}") from exc
    if not isinstance(commit, dict) or commit.get("sha") != merge:
        raise ValueError(f"merge {merge} is not a commit in {repository}")
    tip = _dev_remote_tip(repository, branch)
    if not tip:
        raise ValueError(f"cannot resolve {repository}:{branch}")
    if not _dev_dependency_ancestor(repository, merge, tip):
        raise ValueError(f"{row.task_id}: merge is not on {repository}:{branch} "
                         f"(compare {merge[:12]}...{branch} is neither ahead nor identical)")
    return repository, pull, link


# The trusted publisher App of `landing / no-regressions` (`scripts/publish_landing_verdict.py`). A
# policy that records `landing.publisher.app_id` overrides it.
_DEV_LANDING_PUBLISHER_APP = 6338541
_DEV_CHECK_RUN = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/runs/([1-9]\d*)/?")


def _dev_instant(value):
    """The timezone-aware instant of an ISO-8601 timestamp string, or None when it is anything else."""
    from datetime import datetime

    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def _dev_landing_policy(ctx):
    """The workspace's landing policy (`ci/required-checks.json`). Unreadable or malformed refuses: coverage is
    never guessed, so a covered product cannot fall back to an ordinary Actions run."""
    import json

    try:
        policy = json.loads((ctx.workspace.root / "ci" / "required-checks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read the landing policy ci/required-checks.json ({exc}); a direct landing "
                         "closes only once its repository's landing coverage is known") from exc
    import landing_verdict as lv

    if not lv.is_policy(policy):
        raise ValueError("ci/required-checks.json is not a version 2 landing policy; a direct landing "
                         "closes only once its repository's landing coverage is known")
    return policy


def _dev_landing_verdict(policy, repository, pull, merge, reference):
    """The trusted `landing / no-regressions` check run `reference` names: the newest of the publisher App's runs
    bound to this PR (every page of the head's check runs) that completed by the time it merged, a success whose
    summary starts `verdict_reason=ok`, bound to the PR's exact base, head and tree. A later run (a refusal posted
    after the merge) or another PR's run on the same head is not the verdict the landing rested on."""
    import landing_verdict as lv

    head, number, base_ref = pull["head"]["sha"], pull.get("number"), (pull.get("base") or {}).get("ref")
    found = _DEV_CHECK_RUN.fullmatch(reference or "")
    if not found or found[1].casefold() != repository:
        raise ValueError(f"--run for a direct release-main landing in {repository}, which publishes "
                         f"`{lv.CHECK_NAME}`, must be that check run's URL "
                         f"https://github.com/{repository}/runs/<id> on the PR head {head}")
    app = ((policy.get("landing") or {}).get("publisher") or {}).get("app_id") or _DEV_LANDING_PUBLISHER_APP
    # `filter=all` on every page: GitHub's default is the latest run per name, which would hide the success
    # that was operative when the PR merged behind a later same-name run on the same head.
    endpoint = (f"/repos/{repository}/commits/{head}/check-runs"
                f"?filter=all&check_name={lv.CHECK_NAME.replace(' ', '%20').replace('/', '%2F')}&per_page=100")
    listed, page = [], 1
    while True:
        chunk = _dev_api("GET", f"{endpoint}&page={page}")
        chunk = chunk.get("check_runs") if isinstance(chunk, dict) else None
        if not isinstance(chunk, list):
            raise ValueError(f"GitHub returned malformed check runs for {head}")
        listed += chunk
        if len(chunk) < 100:
            break
        page += 1
    merged_at = _dev_instant(pull.get("merged_at"))
    if merged_at is None:
        raise ValueError(f"PR #{number} has no valid merged_at timestamp; its landing proof cannot be ordered")
    operative = []
    for item in listed:
        bound = lv.parse_external_id(item.get("external_id"))
        if (item.get("name") != lv.CHECK_NAME or (item.get("app") or {}).get("id") != int(app) or not bound
                or bound[0].casefold() != repository or bound[1] != number):
            continue
        done = _dev_instant(item.get("completed_at"))
        if done is None:
            raise ValueError(f"`{lv.CHECK_NAME}` check run {item.get('id')} for PR #{number} has no valid "
                             f"completed_at ({item.get('completed_at')!r}); it cannot be ordered against the merge")
        if done <= merged_at:
            operative.append((item, bound))
    if not operative:
        raise ValueError(f"PR #{number} has no `{lv.CHECK_NAME}` check run from the trusted publisher "
                         f"(app {app}) on {head} completed by the time it merged; a direct landing closes only "
                         "on that verdict")
    newest, bound = max(operative, key=lambda pair: pair[0]["id"])
    if str(newest["id"]) != found[2]:
        raise ValueError(f"check run {found[2]} is not the newest trusted `{lv.CHECK_NAME}` verdict for PR "
                         f"#{number} at its landing ({newest['id']})")
    if newest.get("status") != "completed" or newest.get("conclusion") != "success":
        raise ValueError(f"`{lv.CHECK_NAME}` check run {newest['id']} is not a success "
                         f"(status {newest.get('status')}, conclusion {newest.get('conclusion')})")
    summary = (newest.get("output") or {}).get("summary")
    if not isinstance(summary, str) or summary.split("\n", 1)[0].strip() != "verdict_reason=ok":
        raise ValueError(f"`{lv.CHECK_NAME}` check run {newest['id']} does not begin `verdict_reason=ok`")
    # The machine header (the lines before the first blank one) names its policy digest exactly once. The
    # digest is evidence of the policy the verdict was judged under, never compared with today's.
    header = []
    for line in summary.splitlines():
        if not line.strip():
            break
        header.append(line.strip())
    named = [line for line in header if line.startswith("policy_sha=")]
    if len(named) != 1 or not re.fullmatch(r"policy_sha=[0-9a-f]{64}", named[0]):
        raise ValueError(f"`{lv.CHECK_NAME}` check run {newest['id']} must carry exactly one well-formed "
                         "`policy_sha=<64 hex>` header line")
    landed = _dev_api("GET", f"/repos/{repository}/commits/{merge}")
    tested = _dev_api("GET", f"/repos/{repository}/commits/{head}")
    tree = lambda commit: (((commit.get("commit") or {}).get("tree")) or {}).get("sha")  # noqa: E731
    parents = [(parent or {}).get("sha") for parent in landed.get("parents") or ()]
    if (bound[2], bound[3], bound[4], bound[5]) != (base_ref, (parents or [None])[0], head, tree(tested)):
        raise ValueError(f"`{lv.CHECK_NAME}` check run {newest['id']} is bound to {newest.get('external_id')}, "
                         "not this PR's exact base, head and tree")
    # What the broker reads back after merging: the landed tree is the tested one and the parents are the
    # base alone (squash) or the base and the tested head (merge commit).
    if tree(landed) != bound[5] or parents not in ([bound[3]], [bound[3], head]):
        raise ValueError(f"merge {merge} is not the tested landing: tree {tree(landed)} (tested {bound[5]}), "
                         f"parents {parents} (base {bound[3]}, head {head})")
    return f"https://github.com/{repository}/runs/{newest['id']}"


def _dev_direct_main_proof(ctx, repository, pull, merge, reference):
    """--run for a direct release-main landing: a passing verdict on that exact PR, never a warning.

    A repository the workspace's landing policy covers needs its trusted `landing / no-regressions`
    check run (`_dev_landing_verdict`). Any other repository, once the policy is read and does not list
    it, needs a completed, successful Actions run of that repository on the PR head `H` or on the
    verified landing commit `M` (a descendant of either is refused). A failed, unfinished or missing
    run, or a comment that merely names the merge, proves nothing.
    """
    policy = _dev_landing_policy(ctx)
    if any(name.casefold() == repository for name in policy["repositories"]):
        return _dev_landing_verdict(policy, repository, pull, merge, reference)
    actions = _DEV_ACTIONS_RUN.fullmatch(reference or "")
    if not actions:
        raise ValueError(f"--run for a direct release-main landing must be "
                         f"https://github.com/{repository}/actions/runs/<id>, a completed successful run "
                         "on the PR head or the merge; a comment that names the merge is not proof")
    if actions[1].casefold() != repository:
        raise ValueError(f"Actions run belongs to {actions[1]}, but the merge is in {repository}")
    run_id = actions[2]
    run = _dev_api("GET", f"/repos/{repository}/actions/runs/{run_id}")
    head = run.get("head_sha") if isinstance(run, dict) else None
    if head not in {pull["head"]["sha"], merge}:
        raise ValueError(f"Actions run {run_id} ran on {head}, which is neither the PR head "
                         f"{pull['head']['sha']} nor the merge {merge}")
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        raise ValueError(f"Actions run {run_id} is not a completed successful run "
                         f"(status {run.get('status')}, conclusion {run.get('conclusion')}); a direct "
                         "landing closes only on passing CI for its exact head")
    return f"https://github.com/{repository}/actions/runs/{run_id}"


def _dev_close_run(ctx, repository, merge, reference, warnings, *, require_green=False):
    """Check --run shows tests ran on the merged tree; return its canonical link.

    An Actions run must be in the merge's repository with head_sha equal to the
    merge or a descendant of it (warned). Its conclusion only warns unless require_green is set;
    a receipt comment on astrid-dev must contain the merge and is not green-run evidence.
    """
    if not isinstance(reference, str):
        raise ValueError("--run needs an Actions run URL or a receipt comment URL")
    actions = _DEV_ACTIONS_RUN.fullmatch(reference)
    if not actions and (_DEV_COMMENT_LINK.fullmatch(reference) or re.fullmatch(r"[1-9]\d*", reference)):
        try:
            item, link = _dev_issue_comment(ctx, reference)
        except ValueError:
            # A bare number that is no astrid-dev comment is an Actions run id.
            if _DEV_COMMENT_LINK.fullmatch(reference):
                raise
        else:
            if require_green:
                raise ValueError("--run for a records-PR landing must be its green Actions run, "
                                 "not a receipt comment")
            if not re.search(rf"(?<![0-9a-fA-F]){merge}(?![0-9a-fA-F])", item.get("body") or ""):
                raise ValueError(f"receipt {link} does not contain the exact merged SHA {merge}; "
                                 "post a receipt that names the full merge SHA and pass its URL")
            return link
    elif not actions:
        raise ValueError(f"--run must be https://github.com/{repository}/actions/runs/<id> "
                         f"or a receipt comment URL on {ctx.repository} that contains the merge SHA")
    if actions and actions[1].casefold() != repository.casefold():
        raise ValueError(f"Actions run belongs to {actions[1]}, but the merge is in {repository}")
    run_id = actions[2] if actions else reference
    run = _dev_api("GET", f"/repos/{repository}/actions/runs/{run_id}")
    head = run.get("head_sha") if isinstance(run, dict) else None
    if head != merge:
        # A run on a child of the merge (say, one that only adds the workflow)
        # still tested the merged tree, plus that child's change.
        if not (isinstance(head, str) and _DEV_SHA.fullmatch(head)
                and _dev_dependency_ancestor(repository, merge, head)):
            raise ValueError(f"Actions run {run_id} ran on {head}, which does not contain the exact "
                             f"merged SHA {merge}; run the tests on the merge, or pass a receipt "
                             "comment that names the merge SHA")
        warnings.append(f"Actions run {run_id} ran on {head}, a descendant of the merge {merge}; "
                        f"check that {head[:12]} adds nothing but the workflow, and say so in --claims-left")
    if require_green and (run.get("status") != "completed" or run.get("conclusion") != "success"):
        raise ValueError(f"Actions run {run_id} is not a green completed run "
                         f"(status {run.get('status')}, conclusion {run.get('conclusion')})")
    if run.get("status") != "completed":
        warnings.append(f"Actions run {run_id} has not completed (status {run.get('status')}); when it "
                        "finishes, compare its failures with the base by test id and confirm "
                        "`0 new failures` in --claims-left")
    elif run.get("conclusion") != "success":
        warnings.append(f"Actions run {run_id} concluded {run.get('conclusion')}; compare its failures "
                        "with the base by test id and confirm `0 new failures` in --claims-left")
    return f"https://github.com/{repository}/actions/runs/{run_id}"


def _dev_task_branch_tips(ctx, row, repository):
    """The card's task branch names, and (name, tip) for each that exists."""
    own = [f"task/{ctx.number}/{row.task_id}", f"task/{ctx.number:02d}/{row.task_id}"]
    names = list(dict.fromkeys(own + sorted(_dev_task_branch_names(ctx, row) - set(own))))
    return names, [(name, tip) for name in names if (tip := _dev_remote_tip(repository, name))]


def _dev_scratch_proof(ctx, board, row, message, proof, *, comment_id=None, retry=False):
    """A retained focused proof can be submitted and recorded, never used by task accept."""
    card = _DEV_READY_PROOF_CARD.match(proof[0])
    repository, branch, sha = proof[1].casefold(), proof[2], proof[3]
    if (not card or card[1] != row.task_id
            or not re.fullmatch(rf"proof/{ctx.number}/[A-Za-z0-9][A-Za-z0-9._-]*", branch)):
        raise ValueError("READY-PROOF must name the exact card and its plan's proof branch")
    _dev_branch(ctx, repository)
    author = message.from_session
    holder = _DEV_HOLDER.search(row.progress)
    chain = _dev_holder_chain(ctx, board, row.task_id)
    if (message.from_role not in {"worker", author}
            or message.run != _dev_board_run(ctx.workspace, board)
            or not chain or chain[-1][0] != author
            or (comment_id is not None and chain[-1][1] >= comment_id)
            or (not retry and (not holder or holder[1] != author
                               or _dev_open_reservation(ctx, board, row.task_id) != author))):
        raise ValueError("scratch READY-PROOF requires the recorded holder's reservation on this board")
    if _dev_remote_tip(repository, branch) != sha:
        raise ValueError(f"scratch READY-PROOF must name the live tip of {branch}")
    run_repo, run_id = _dev_accept_run(repository, proof[4])
    if not run_id or run_repo.casefold() != repository:
        raise ValueError("scratch READY-PROOF must name an Actions run in the same repository")
    run = _dev_api("GET", f"/repos/{repository}/actions/runs/{run_id}")
    if (not _dev_exact_green_run(run, sha) or run.get("head_branch") != branch
            or run.get("path") != ".github/workflows/focused-proof.yml"
            or (run.get("head_repository") or {}).get("full_name", "").casefold() != repository):
        raise ValueError("scratch READY-PROOF requires green focused proof on the exact branch and SHA")
    return f"https://github.com/{repository}/actions/runs/{run_id}"


def _dev_close_scratch(ctx, board, row, repository, merge, args):
    """Only after landing, with no task branch, verify the retained scratch against its own proof."""
    if not getattr(args, "branch_retained", False) or getattr(args, "branch_deleted", False):
        raise ValueError("scratch READY-PROOF requires --branch-retained without --branch-deleted")
    item = _dev_linked_comment(ctx, board, args.ready_proof)
    message, proof = _dev_ready_document(ctx.workspace, item.get("body") or "")
    if (proof[1].casefold() != repository or proof[3] != merge
            or (getattr(args, "task_sha", None) or merge) != merge):
        raise ValueError("retained scratch must be the exact merged commit in its recorded repository")
    retry = _dev_closed(row, ctx) and f"merged {merge}; READY-PROOF {args.ready_proof};" in row.progress
    url = _dev_scratch_proof(ctx, board, row, message, proof, comment_id=item["id"], retry=retry)
    if args.run != url:
        raise ValueError(f"retained scratch requires the READY-PROOF run {url}")
    return url


def _dev_close_task_commit(ctx, row, repository, merge, args, names, tips, ready_item, landed_head=None):
    """The card's commit in the merge, as (sha, task branch or None).

    --task-sha, when given, is the card's commit. Otherwise any task branch
    the card has (its own, or one its row names) whose tip the merge holds;
    with no task branch left, the first full SHA in the --ready-proof post.
    For a direct release-main landing, `landed_head` is the merged PR's head:
    a squash merge holds that head's tree, though not the commit itself.
    """
    def contains(sha):
        return sha == landed_head or _dev_dependency_ancestor(repository, sha, merge)

    task_sha = getattr(args, "task_sha", None)
    if task_sha:
        if not _DEV_SHA.fullmatch(task_sha):
            raise ValueError("--task-sha must be a full 40-character commit SHA")
        if not contains(task_sha):
            raise ValueError(f"{row.task_id}: merge {merge} does not contain --task-sha {task_sha}")
        return task_sha, None
    for name, tip in tips:
        if contains(tip):
            return tip, name
    tried = [f"{name} at {tip}" for name, tip in tips]
    if ready_item:
        found = re.search(r"(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])", ready_item.get("body") or "")
        if found and contains(found[0]):
            return found[0], None
        if found:
            tried.append(f"the --ready-proof commit {found[0]}")
    if not tried:
        raise ValueError(f"{row.task_id}: cannot tell the task commit: no task branch "
                         f"{' or '.join(names)} in {repository}, and no full SHA in a --ready-proof "
                         "post; pass --task-sha <the card's commit in the merge>")
    raise ValueError(f"{row.task_id}: merge {merge} contains none of: {'; '.join(tried)}; merge the "
                     "task's last commit, or pass --task-sha <the card's commit in the merge>")


def _dev_close_session(workspace, ctx, args, warnings):
    """The session named in the MERGED post. An unrecorded one is only warned, except for a
    direct release-main landing, which only its brief's orchestrator or the Release Lead closes."""
    role = _dev_close_role(ctx, args)
    if getattr(args, "pr", None) is not None:
        if role == "lead":
            recorded = _dev_release_leads(workspace, ctx.release)
        else:
            header = _dev_close_brief(ctx, True).split("\n## ", 1)[0]
            recorded = _dev_named_identities(_dev_field(header, "Orchestrator") or "", "orchestrator")
        session = getattr(args, "session", None)
        if session:
            _dev_token(session, "--session")
        if session not in recorded:
            names = ", ".join(sorted(recorded)) or "nobody"
            raise ValueError(f"a direct release-main landing is closed only by the recorded {role} "
                             f"(recorded: {names}); --session {session or '(none)'} is not one")
        return session
    recorded = sorted(_dev_role_ids(workspace, ctx, role))
    session = getattr(args, "session", None)
    if not session:
        return recorded[0] if recorded else role
    _dev_token(session, "--session")
    if session not in recorded:
        fix = (f"rerun with --session {recorded[0]}" if len(recorded) == 1 else
               f"rerun with one of {', '.join(recorded)}" if recorded else
               f"record the {role} in the plan's Run start or lane Roles")
        warnings.append(f"--session {session} is not a recorded {role} for Plan {ctx.number} "
                        f"(recorded: {', '.join(recorded) or 'none'}); {fix}")
    return session


def _dev_one_line(value, default):
    text = " ".join(value.split()).replace("|", "/") if isinstance(value, str) else ""
    return text or default


def _dev_close_evidence(workspace, args, warnings=None):
    """Check only what a close rests on (close-task step 4), and build its record.

    Refuses unless: the plan is active and the card is one open non-review row;
    the merge is a commit in the plan's recorded repository and on its recorded
    plan branch, or is that branch's tip merged into release/<N>/main; the card's task commit is in the merge; and --run ran on the
    merge or a descendant (Actions head_sha) or is an astrid-dev receipt naming it. A --landed close
    instead verifies a carried-from release landing, or an astrid-dev-only card's merged main records
    PR, green PR-head run and Lead/orchestrator RULING. A --pr close is a card whose own PR merged
    straight into release/<N>/main: the merge is that PR's merge commit on that branch, --run is on
    the PR head or the merge, and only the brief's orchestrator or the Release Lead closes it.
    Otherwise wording, reviews, cleanup flags and roles are not judged; see warnings instead.
    """
    warnings = [] if warnings is None else warnings
    ctx = _dev_context(workspace, args)
    if ctx.fields["Status"] != "active":
        raise ValueError(f"task close requires an active plan; Plan {ctx.number} is {ctx.fields['Status']}")
    row = _dev_task_row(ctx, args.card)
    if _DEV_REVIEW.fullmatch(row.task_id):
        raise ValueError("review rows close through review verdict")
    merge = args.merge
    landed = getattr(args, "landed", None)
    pull_reference = getattr(args, "pr", None)
    if pull_reference is not None and merge is None:
        raise ValueError("--pr needs --merge <full SHA of that PR's merge commit>")
    if getattr(args, "as_role", None) == "lead" and pull_reference is None:
        raise ValueError("--as lead closes only a direct release-main landing (--pr)")
    if landed is not None:
        if merge is not None:
            raise ValueError("--landed and --merge are mutually exclusive")
        return _dev_close_landed(workspace, ctx, row, args, warnings)
    if merge is None:
        return _dev_close_proof_only(workspace, ctx, row, args, warnings)
    if getattr(args, "receipt", None):
        raise ValueError("--receipt is only for a card whose row says it pushes nothing; pass --merge")
    if not isinstance(merge, str) or not _DEV_SHA.fullmatch(merge):
        raise ValueError("--merge must name a full 40-character commit SHA")
    if not args.run:
        raise ValueError("--run is required with --merge: an Actions run URL on the merge, or an "
                         "astrid-dev receipt comment URL naming it")
    if _dev_closed(row, ctx) or row.progress.startswith("[~]"):
        recorded = re.search(r"\[x\] (?:Release \d+ \([^()|]+\) — )?merged ([0-9a-f]{40});", row.progress)
        if not recorded and row.progress.startswith("[x]"):
            raise ValueError(
                f"{row.task_id}: Progress is marked [x] without the closed record `[x] merged <40-character SHA>; ...` "
                f"that only task close writes ({row.progress[:120]}); put the cell back as it was before the hand "
                "edit in a tasks.md PR, then run task close, which checks the merge and run and writes the record")
        if not recorded or recorded[1] != merge:
            raise ValueError(f"{row.task_id}: already closed ({row.progress[:120]})")
    ready = getattr(args, "ready_proof", None)
    if ready and not _DEV_COMMENT_LINK.fullmatch(ready):
        raise ValueError(f"--ready-proof must be a comment URL: "
                         f"https://github.com/{ctx.repository}/issues/<n>#issuecomment-<id>")
    release_merge = pull = None
    if pull_reference is not None:
        # A card whose PR targeted the release's main branch lands there, not on a plan branch.
        repository, pull, landing = _dev_direct_main_landing(ctx, row, merge, pull_reference)
        release_merge = f"landed by PR {landing} into release/{ctx.release}/main, "
    else:
        repository, branch = _dev_merge_repository(ctx, merge, args.run, row)
        tip = _dev_remote_tip(repository, branch)
        if not tip:
            raise ValueError(f"cannot resolve the recorded plan branch {repository}:{branch}")
    if pull is None and not _dev_dependency_ancestor(repository, merge, tip):
        # The plan branch merged into its release branch is the same landing.
        if not (_dev_release_cut(workspace, ctx, repository)
                and _dev_plan_merged_into_release(ctx, repository, merge, tip)):
            raise ValueError(f"{row.task_id}: merge is not on the recorded plan branch {repository}:{branch} "
                             f"(compare {merge[:12]}...{branch} is neither ahead nor identical)")
        release_merge = f"plan tip {tip} merged into release/{ctx.release}/main, "
    board = _dev_board(ctx)
    names, tips = _dev_task_branch_tips(ctx, row, repository)
    ready_item = _dev_issue_comment(ctx, ready)[0] if ready and not tips else None
    # A scratch proof must never fall back to the first SHA and "branch deleted",
    # even with --task-sha or when the caller forgot --branch-retained.
    if ready_item and re.search(r"(?m)^READY-PROOF[ \t]+[^\n]*[ \t]proof/", ready_item.get("body") or ""):
        if release_merge:
            raise ValueError("retained scratch must already be on the recorded plan branch")
        proof = _dev_close_scratch(ctx, board, row, repository, merge, args)
        kept = merge
    else:
        head = pull["head"]["sha"] if pull else None
        task, task_branch = _dev_close_task_commit(ctx, row, repository, merge, args, names, tips, ready_item,
                                                   landed_head=head)
        proof = (_dev_direct_main_proof(ctx, repository, pull, merge, args.run) if pull
                 else _dev_close_run(ctx, repository, merge, args.run, warnings))
        # An explicit task SHA may name a commit whose task branch still exists.
        kept = task if task_branch else tips[0][1] if tips else None
    args.session = _dev_close_session(workspace, ctx, args, warnings)
    claims = _dev_one_line(getattr(args, "claims_left", None), "none stated")
    review = _dev_one_line(getattr(args, "review", None), "not recorded")
    ready = ready or "none"
    branch_state = f"branch retained at {kept}" if kept else "branch deleted"
    # The closed line states only what close checked; cleanup is not checked.
    closed = (f"closed: proof {proof} (READY-PROOF {ready}), review {review}, "
              f"claims left: {claims}, {release_merge or ''}{branch_state}")
    progress = f"[x] merged {merge}; READY-PROOF {ready}; proof {proof}; claims left: {claims}"
    if _dev_is_38_continuation(ctx, row):
        # Claim and _dev_closed read a continuation's history before its close.
        original, holder, _ = _dev_38_continuation_state(row)
        if not holder:
            raise ValueError(f"{row.task_id}: continuation has no holder; claim it first")
        progress = f"{original}; holder: {holder}; {progress}"
        from types import SimpleNamespace
        _dev_38_continuation_state(SimpleNamespace(task_id=row.task_id, progress=progress))
    elif _dev_carried_marker(row.progress):
        progress = f"[x] {_dev_carried_marker(row.progress)} — {progress.removeprefix('[x] ')}"
    if len(progress) > 600:
        raise ValueError("Progress would exceed its 600-character cell limit; shorten --claims-left")
    return ctx, row, board, progress, closed


def _dev_close_landed(workspace, ctx, row, args, warnings):
    """Close a carried card on its prior landing, or an astrid-dev card on its main records PR."""
    carried = _dev_carried_marker(row.progress)
    carried_releases = _dev_carried_card_releases(ctx, row)
    run = getattr(args, "run", None)
    records = _dev_card_repositories(row) == {"astrid-dev"} and (not carried_releases or bool(run))
    if not carried_releases and not records:
        raise ValueError(f"{row.task_id}: --landed is only for a carried card; pass --merge")
    found = _DEV_LANDED.fullmatch(args.landed)
    if not found:
        raise ValueError("--landed must be <owner/repository>@<full 40-character commit SHA>")
    repository, sha = found.groups()
    if carried_releases and not records and run:
        raise ValueError("--landed uses --receipt, not --run")
    if records and not run:
        raise ValueError(f"{row.task_id}: an astrid-dev records-PR landing requires --run "
                         "<green Actions run>")
    receipt = getattr(args, "receipt", None)
    if not receipt:
        raise ValueError(f"{row.task_id}: --landed requires --receipt <accepted astrid-dev comment URL>")
    if _dev_closed(row, ctx) or row.progress.startswith("[~]"):
        progress = row.progress
        closed_carried = _DEV_CARRIED_CLOSED.fullmatch(progress or "")
        if closed_carried:
            progress = f"[x] {closed_carried[2]}"
        pattern = _DEV_RECORDS_LANDED_ONLY if records else _DEV_LANDED_ONLY
        recorded = pattern.fullmatch(progress or "")
        verified = (recorded is not None
                    and recorded[1].casefold() == repository.casefold() and recorded[2] == sha)
        # Option (b) (Chairman, 26 Dec 2026, #5476/8083780614): an orchestrator may upgrade a
        # verified hand-recorded landing in place instead of re-running close on a fresh cell.
        hand = None if recorded else _dev_hand_recorded_landing(progress)
        upgrade = (hand is not None and hand[0] == repository.casefold()
                   and sha.startswith(hand[1])
                   and getattr(args, "as_role", None) == "orchestrator")
        if not (verified or upgrade):
            raise ValueError(f"{row.task_id}: already closed ({row.progress[:120]})")
    ready = getattr(args, "ready_proof", None)
    if ready and not _DEV_COMMENT_LINK.fullmatch(ready):
        raise ValueError(f"--ready-proof must be a comment URL: "
                         f"https://github.com/{ctx.repository}/issues/<n>#issuecomment-<id>")
    if records:
        head, pull = _dev_records_landing(ctx, row, repository, sha)
        proof = _dev_close_run(ctx, repository, head, run, warnings, require_green=True)
        receipt, _ = _dev_records_landing_receipt(ctx, row, receipt)
    else:
        repository, sha, branch = _dev_prior_landing(ctx, row, repository, sha)
        receipt = _dev_landing_receipt(ctx, row, receipt, sha)
    repository = repository.casefold()
    args.landed = f"{repository}@{sha}"
    args.session = _dev_close_session(workspace, ctx, args, warnings)
    board = _dev_board(ctx)
    claims = _dev_one_line(getattr(args, "claims_left", None), "none stated")
    review = _dev_one_line(getattr(args, "review", None), "not recorded")
    ready = ready or "none"
    if records:
        closed = (f"closed: proof {proof} (READY-PROOF {ready}), review {review}, "
                  f"claims left: {claims}, records PR {pull} on main; accepted receipt {receipt}")
        progress = (f"[x] landed {repository}@{sha} on main; proof {proof}; "
                    f"accepted receipt {receipt}; READY-PROOF {ready}; claims left: {claims}")
    else:
        closed = (f"closed: proof {receipt} (READY-PROOF {ready}), review {review}, "
                  f"claims left: {claims}, prior landing {branch}")
        prefix = f"[x] {carried} — " if carried else "[x] "
        progress = (f"{prefix}landed {repository}@{sha} on {branch}; accepted receipt {receipt}; "
                    f"READY-PROOF {ready}; claims left: {claims}")
    if len(progress) > 600:
        raise ValueError("Progress would exceed its 600-character cell limit; shorten --claims-left")
    return ctx, row, board, progress, closed


def _dev_close_proof_only(workspace, ctx, row, args, warnings):
    """Close a card whose own row says it pushes nothing, on its accepted receipt instead of a merge."""
    if not _dev_pushes_nothing(row):
        raise ValueError(f"{row.task_id}: --merge is required; only a card whose row says it pushes "
                         "nothing (\"nothing is pushed\") closes on --receipt")
    receipt = getattr(args, "receipt", None)
    if not receipt:
        raise ValueError(f"{row.task_id}: pass --receipt <astrid-dev comment URL of the accepted receipt>")
    if _dev_closed(row, ctx) or row.progress.startswith("[~]"):
        if not _DEV_PROOF_ONLY.fullmatch(row.progress or ""):
            raise ValueError(f"{row.task_id}: already closed ({row.progress[:120]})")
    ready = getattr(args, "ready_proof", None)
    if ready and not _DEV_COMMENT_LINK.fullmatch(ready):
        raise ValueError(f"--ready-proof must be a comment URL: "
                         f"https://github.com/{ctx.repository}/issues/<n>#issuecomment-<id>")
    item, receipt = _dev_issue_comment(ctx, receipt)
    if not (item.get("body") or "").strip():
        raise ValueError(f"receipt {receipt} is empty")
    args.session = _dev_close_session(workspace, ctx, args, warnings)
    board = _dev_board(ctx)
    claims = _dev_one_line(getattr(args, "claims_left", None), "none stated")
    review = _dev_one_line(getattr(args, "review", None), "not recorded")
    ready = ready or "none"
    closed = (f"closed: proof {receipt} (READY-PROOF {ready}), review {review}, "
              f"claims left: {claims}, no branch (nothing pushed)")
    progress = (f"[x] proof-only, nothing pushed; accepted receipt {receipt}; READY-PROOF {ready}; "
                f"claims left: {claims}")
    if len(progress) > 600:
        raise ValueError("Progress would exceed its 600-character cell limit; shorten --claims-left")
    return ctx, row, board, progress, closed


def _dev_close_role(ctx, args):
    role = getattr(args, "as_role", None) or "manager"
    direct = getattr(args, "pr", None) is not None
    if role == "lead" and not direct:
        raise ValueError("--as lead closes only a direct release-main landing (--pr)")
    if direct and role not in {"orchestrator", "lead"}:
        raise ValueError("a direct release-main landing (--pr) is closed only by the lane brief's "
                         "orchestrator (--as orchestrator) or the Release Lead (--as lead)")
    if role == "orchestrator":
        roles = _dev_section(_dev_close_brief(ctx, direct), "Roles")
        if not re.search(r"\bmerge (?:a |the )?(?:card|task)s?\b[^\n]*\bplan branch\b",
                         roles, re.I):
            raise ValueError("lane brief does not name the orchestrator as a task merge authority")
    return role


def _dev_close_brief(ctx, direct):
    """The lane brief whose orchestrator may close: the plan's own lane brief; for a direct
    release-main landing of a plan with no lane, the one lane brief whose Dispatcher line lists it."""
    if ctx.lane:
        return ctx.lane_text
    found = _dev_outside_brief(ctx) if direct else None
    return found[1] if found else ""


def _dev_close_sender(ctx, args):
    """The MERGED post's `from`: the closer's mailbox name when --session is one
    (`<name>-manager` or `<name>-orchestrator`), else the bare role."""
    role = _dev_close_role(ctx, args)
    session = getattr(args, "session", None) or ""
    return session if _dev_closer_mailbox(session, role) else role


def _dev_closer_mailbox(sender, role=None):
    if role in {"dispatcher", "deployer"}:  # Both spellings name the same duty.
        roles = ("dispatcher", "deployer")
    elif role:
        roles = (role,)
    else:
        roles = ("manager", "orchestrator", "dispatcher", "deployer")
    return any(re.fullmatch(rf"[a-z0-9][a-z0-9-]*-{r}", sender or "") for r in roles)


def _dev_task_close_guard(workspace, args):
    _dev_close_evidence(workspace, args)
    return []


def _dev_task_close_effects(workspace, args):
    from otto.effects import record_from_template, update_table_row

    warnings = []
    ctx, row, board, progress, closed = _dev_close_evidence(workspace, args, warnings)
    for warning in warnings:
        print(f"warning: {warning}")
    landed = getattr(args, "landed", None)
    identity = args.merge or (f"landed:{landed}" if landed else "proof-only")
    marker = f"<!-- otto:plan:{ctx.number}:task:{row.task_id}:merge:{identity} -->"
    if _dev_is_38_continuation(ctx, row):
        record = record_from_template(workspace.root, ctx.path / "tasks.md",
                                      _dev_progress_record(ctx.tasks, row, progress), previous=ctx.tasks)
    else:
        record = update_table_row(workspace.root, ctx.path / "tasks.md", _DEV_TASK_HEADER,
                                  row.task_id, {"Progress": progress}, task_id=True)
    ready = getattr(args, "ready_proof", None) or "none"
    head = f"MERGED {row.task_id} {args.merge or (f'landed {landed}' if landed else 'proof-only')}"
    # A rerun for the same merge updates its MERGED post rather than adding one.
    return (
        record,
        _dev_merged_post(workspace, ctx, board, args, f"{head}\nREADY-PROOF {ready}\n{marker}\n{closed}",
                         marker, _dev_close_sender(ctx, args), head),
    )


def _dev_reservation_comment(workspace, ctx, board, card):
    """The card's latest RESERVATION post on the plan board as (holder, message id), or None.
    A MERGED or RELEASE post replies to this message id, answered or not."""
    marker = re.compile(rf"(?m)^<!-- otto:plan:{ctx.number}:task:{re.escape(card)}:holder:(\S+) -->$")
    found = None
    for item in sorted(_dev_comments(ctx, board), key=lambda found: found.get("id") or 0):
        body = item.get("body") or ""
        hit = marker.search(body)
        if not hit or _dev_post_fields(body).get("type") != "STATUS":
            continue
        try:
            found = (hit[1], _dev_parse_message(workspace, body).message_id)
        except ValueError:
            continue
    return found


def _dev_merged_post(workspace, ctx, board, args, body, marker, sender, replace):
    """The MERGED post of `task close` and `task accept`: it replies to the card's RESERVATION,
    the only post `_dev_open_reservation` takes as its answer."""
    from dataclasses import replace as with_fields
    from otto.boards import format_message, parse_message

    card = re.match(r"MERGED (\S+)", body)[1]
    document = _dev_message(workspace, run=_dev_board_run(workspace, board), actor=args.session,
                            role=sender, kind="MERGED", body=body, marker=marker)
    reservation = _dev_reservation_comment(workspace, ctx, board, card)
    if reservation:
        extra = workspace.config.board_type_extensions
        document = format_message(with_fields(parse_message(document, extra_types=extra),
                                              reply_to=reservation[1]), extra_types=extra)
    return _dev_comment(ctx, board, document, marker, replace=replace)


def _dev_accept_roles(ctx):
    """The sessions that may accept a card: the lane's dispatcher, its orchestrator, the plan's manager."""
    return {role: _dev_role_ids(ctx.workspace, ctx, role) for role in ("dispatcher", "orchestrator", "manager")}


def _dev_accept_role(ctx, args):
    for role, names in _dev_accept_roles(ctx).items():
        if args.session in names:
            return role
    return "dispatcher" if _dev_dispatcher_plan(ctx) else "manager"


def _dev_accepted_claims(ctx):
    """The claims-left phrases the lane brief lists as acceptable beyond `none`: backticked
    phrases on its `**Accepted claims left:**` line."""
    found = re.findall(r"(?m)^[-*]\s+\*\*Accepted claims left:\*\*(.*)$", ctx.lane_text) if ctx.lane else []
    return {" ".join(phrase.split()).casefold() for line in found for phrase in re.findall(r"`([^`]+)`", line)}


def _dev_accept_run(repository, text):
    """The Actions run a READY-PROOF names (a run URL, else `run <id>`), as (repository, id)."""
    url = _DEV_ACTIONS_RUN.search(text)
    if url:
        return url[1], url[2]
    bare = re.search(r"\brun\s+#?([1-9]\d*)\b", text)
    return (repository, bare[1]) if bare else (repository, None)


_DEV_TOOL_FAULT = "Lead: fix the tool fault, then rerun task accept"


def _dev_problem(message, action):
    """One refusal line: what is wrong, then who acts and the exact step."""
    return f"{message} — {action}"


def _dev_accept_check(problems, check, *args):
    """Run one accept check that can refuse by itself. A refusal joins `problems`; None comes back."""
    try:
        return check(*args)
    except _DevProblem as error:
        problems.append(error.line())
    except ValueError as error:
        problems.append(_dev_problem(str(error), _DEV_TOOL_FAULT))
    return None


def _dev_accept_state(workspace, args):
    """Every check `task accept` rests on, as `(state, problems)`. `problems` lists every refusal that
    holds, each ending `— <role>: <step>`. A check is skipped only when the input it needs failed, and
    that failure is already listed. `state` holds the facts the effects need, or is None when the
    card cannot be read or is already closed. Nothing here writes."""
    problems = []
    state = None
    try:
        state = _dev_accept_checks(workspace, args, problems)
    except _DevProblem as error:
        problems.append(error.line())
    except ValueError as error:
        problems.append(_dev_problem(str(error), _DEV_TOOL_FAULT))
    if state and not state.get("done") and not problems:
        progress, _claims, _also = _dev_accept_progress(state)
        if len(progress) > 600:
            problems.append(_dev_problem("Progress would exceed its 600-character cell limit",
                                         "dispatcher: shorten --claims-left, then rerun"))
    # The red-run and claims-left checks both read --approved; a bad ruling is listed once.
    return state, list(dict.fromkeys(problems))


def _dev_accept_checks(workspace, args, problems):
    try:
        ctx = _dev_context(workspace, args)
    except ValueError as error:
        raise _DevProblem(str(error), "dispatcher: pass the --plan of an active plan, then rerun") from error
    if ctx.fields["Status"] != "active":
        problems.append(_dev_problem(f"task accept requires an active plan; Plan {ctx.number} is "
                                     f"{ctx.fields['Status']}",
                                     "Lead: reactivate the plan with start-session, then rerun"))
    try:
        row = _dev_task_row(ctx, args.card)
    except ValueError as error:
        raise _DevProblem(str(error), "dispatcher: pass the --card of an open task on this plan, then rerun") from error
    if _DEV_REVIEW.fullmatch(row.task_id) or _dev_is_38_continuation(ctx, row):
        problems.append(_dev_problem(f"{row.task_id}: accept an open non-review task card (continuations "
                                     "close with task close)",
                                     "dispatcher: pass an open non-review card, or close a continuation with "
                                     "task close, then rerun"))
    board = _dev_board(ctx)
    parsed = _dev_accept_check(problems, _dev_worker_ready, workspace, ctx, board, row, args.ready_proof)
    comment, message, proof = parsed or (None, None, None)
    author = _dev_author(message)
    sha = proof[3] if proof else None
    repository = proof[1].casefold() if proof else None
    task_branch = proof[2] if proof else None
    proof_link = _dev_message_link(ctx, board, comment) if comment else None
    pairs = _dev_branch_pairs(ctx)
    branch = None
    if repository is not None:
        if repository in pairs:
            branch = pairs[repository]
        else:
            problems.append(_dev_problem(f"{row.task_id}: READY-PROOF repository {repository} has no recorded "
                                         f"plan branch ({', '.join(pairs)})",
                                         "worker: re-post the READY-PROOF for a repository this plan records"))
    # A forward-merge of the proven tip onto the moved plan head lands in its place (--forward-merge).
    forward = getattr(args, "forward_merge", None)
    landing = forward if isinstance(forward, str) and _DEV_SHA.fullmatch(forward) else sha
    if _dev_closed(row, ctx):
        if landing and f"merged {landing}; READY-PROOF {proof_link};" in row.progress:
            return dict(ctx=ctx, row=row, board=board, done=True, sha=landing, proof=proof_link,
                        proved=sha if forward else None)
        problems.append(_dev_problem(f"{row.task_id}: already closed ({row.progress[:120]})",
                                     "dispatcher: pass the --card of an open task on this plan, then rerun"))
        return None
    # Holder: the board's open RESERVATION, else the Progress cell (a claim whose progress PR has
    # not merged is on the board alone); a close that posted its MERGED but not its record keeps
    # its holder from the answered RESERVATION.
    cell = _DEV_HOLDER.search(row.progress)
    reserved = _dev_open_reservation(ctx, board, row.task_id)
    released = _dev_released_holder(ctx, board, row.task_id)
    # A READY-PROOF from an earlier holder of the card on the board's holder chain (released, or
    # re-pointed by a later RESERVATION) counts once the current holder or the orchestrator accepts
    # it (Lead, 8 Dec 2026; TS-5, #2090 7513556896).
    chain = _dev_holder_chain(ctx, board, row.task_id)
    posted = (comment or {}).get("id") or 0

    def accepted_by(current):
        if args.session in _dev_role_ids(workspace, ctx, "orchestrator"):
            return True
        if getattr(args, "approved", None) and _dev_accept_check(
                problems, _dev_accept_ruling, workspace, ctx, board, args, message, comment):
            return True
        return bool(current) and _dev_holder_acknowledged(workspace, ctx, board, current, message, comment)

    if cell and not reserved and cell[1] == released and not (
            author == released and _dev_earlier_holder(chain, author, None, posted) and accepted_by(None)):
        # The board's RELEASE is newer than a Progress cell whose release has not reached main.
        problems.append(_dev_problem(f"{row.task_id}: {released} was released on the plan board (RELEASE); "
                                     "its READY-PROOF closes nothing, even though Progress still names it",
                                     f"worker: {released} is released; the card's new holder claims it under "
                                     "a new session (task claim) and posts a READY-PROOF from that session"))
    if message is not None:
        merged = re.search(rf"(?m)^<!-- otto:plan:{ctx.number}:task:{re.escape(row.task_id)}:merge:{landing} -->$",
                           "\n".join(item.get("body") or "" for item in _dev_comments(ctx, board)))
        answered = _dev_reservation_comment(workspace, ctx, board, row.task_id) if merged else None
        holders = {name for name in (reserved, cell and cell[1], answered and answered[0]) if name}
        # A Progress cell that still names a holder the board re-pointed or released before the
        # open RESERVATION is behind the board, not a second holder (CR-3, S35-2c3, #2795 7512746831).
        if reserved and cell and cell[1] != reserved and _dev_earlier_holder(chain, cell[1], reserved,
                                                                            float("inf")):
            holders.discard(cell[1])
        current = next(iter(holders)) if len(holders) == 1 else None
        if (author != current and _dev_earlier_holder(chain, author, current, posted)
                and (current or not holders) and accepted_by(current)):
            holders = {author}
        if len(holders) != 1:
            if holders:
                problems.append(_dev_problem(f"{row.task_id}: holders disagree ({', '.join(sorted(holders))})",
                                             "Lead: reconcile the plan board's RESERVATION with the Progress "
                                             "holder, then rerun"))
            else:
                problems.append(_dev_problem(f"{row.task_id}: no holder holds the card (no open RESERVATION "
                                             "and no holder in Progress)",
                                             f"dispatcher: have {author} claim the card (task claim), then rerun"))
        elif author != next(iter(holders)):
            holder = next(iter(holders))
            if author in _dev_role_ids(workspace, ctx, "orchestrator") and accepted_by(holder):
                # The lane's orchestrator posts the READY-PROOF of an X or S unit it runs in its own
                # container (no board identity of its own); it counts once accepted as above
                # (core 38-L9 by core-38-L9-2, #2693 7664466377).
                pass
            elif _dev_earlier_holder(chain, author, holder, posted):
                problems.append(_dev_problem(
                    f"{row.task_id}: READY-PROOF is from {author}, an earlier holder, but {holder} holds the "
                    "card; it counts once the current holder or the orchestrator accepts it",
                    f"orchestrator: run task accept yourself, or post a RULING replying to the READY-PROOF and "
                    f"the dispatcher reruns with it as --approved; or {holder} posts an ACK replying to it"))
            else:
                problems.append(_dev_problem(f"{row.task_id}: READY-PROOF is from {author}, but {holder} holds "
                                             "the card",
                                             f"dispatcher: pass the READY-PROOF that {holder} posted for this card, "
                                             "then rerun"))
    for other in ctx.rows:
        if (_DEV_REVIEW.fullmatch(other.task_id) and _DEV_REVIEW_STARTED.search(other.progress)
                and "verdict:" not in other.progress and not _dev_closed(other, ctx)):
            problems.append(_dev_problem(f"{row.task_id}: review stop {other.task_id} is open on Plan "
                                         f"{ctx.number}; wait for its verdict",
                                         f"dispatcher: wait for the verdict on {other.task_id}, then rerun"))
    run_id = None
    primary = dict(repository=repository, sha=sha, message=message, comment=comment, run=None)
    known = {}
    if proof is not None:
        def inherited(red):
            if forward is not None and _dev_accept_check(problems, _dev_accept_repaired, workspace, ctx, board,
                                                         args, message, comment, forward):
                # The forward-merge's own run, checked green by `_dev_accept_forward`, is the proof.
                return True
            if getattr(args, "known_red", None):
                # Only the failures the Lead's RULING names by id; the record lists them (Lead, 13 Dec 2026).
                known.update(_dev_accept_check(problems, _dev_accept_known_red, workspace, ctx, board, args, row,
                                               repository, sha, message, comment, red) or {})
                return bool(known)
            return bool(_dev_accept_check(problems, _dev_accept_inherited, workspace, ctx, board, args,
                                          message, comment, red))
        def repaired():
            return bool(forward is not None and _dev_accept_check(
                problems, _dev_accept_repaired, workspace, ctx, board, args, message, comment, forward))
        evidence = {}
        before = len(problems)
        run_id = _dev_accept_proved(row, repository, task_branch, sha, proof[4], problems, inherited,
                                    forward=forward, repaired=repaired, evidence=evidence)
        if run_id and len(problems) == before:
            primary["run"] = evidence
    also = _dev_accept_also(workspace, ctx, board, row, args, author, repository, problems, primary)
    claims = " ".join(proof[5].split()) if proof is not None else None
    contained = None
    if proof is not None:
        accepted = _dev_accepted_claims(ctx)
        pending = [left for left in [claims] + [item["claims"] for item in also]
                   if left.rstrip(".").casefold() != "none" and left.casefold() not in accepted]
        if pending:
            ruled = _dev_accept_check(problems, _dev_accept_ruling, workspace, ctx, board, args, message, comment)
            if ruled is False:
                problems.extend(_dev_problem(f"{row.task_id}: claims left {left!r} is not none or a phrase the lane "
                                             "brief lists under Accepted claims left; the orchestrator rules, "
                                             "then --approved <ruling post>",
                                             "orchestrator: post the RULING on these claims left, then the "
                                             "dispatcher reruns with its URL as --approved")
                                for left in pending)
        if any(item["claims"] != claims for item in also):
            claims = " / ".join(f"{name}: {left}" for name, left in
                                [(repository, claims)] + [(item["repository"], item["claims"]) for item in also])
        if forward is not None and branch is not None:
            forward_run = _dev_accept_forward(
                row, repository, branch, sha, forward, getattr(args, "forward_run", None), problems,
                proof_run=run_id,
                inherited=lambda red: bool(_dev_accept_check(problems, _dev_accept_forward_inherited, workspace,
                                                             ctx, board, args, message, comment, red)),
                named=lambda run: bool(_dev_accept_check(problems, _dev_accept_forward_named, workspace,
                                                         ctx, board, args, message, comment, run)))
            if forward_run is not None:
                run_id = forward_run
                contained = _dev_accept_contained(row, repository, branch, forward, problems)
        elif getattr(args, "forward_run", None):
            problems.append(_dev_problem("--forward-run needs --forward-merge <the merge SHA>",
                                         "dispatcher: pass both --forward-merge and --forward-run, then rerun"))
        elif branch is not None:
            contained = _dev_accept_contained(row, repository, branch, sha, problems)
    for item in also:
        _dev_accept_contained(row, item["repository"], item["branch"], item["sha"], problems)
    return dict(ctx=ctx, row=row, board=board, done=False, repository=repository, branch=branch, sha=landing,
                proved=sha if forward else None,
                proof=proof_link, run=f"https://github.com/{repository}/actions/runs/{run_id}",
                claims=claims, contained=contained, approved=getattr(args, "approved", None), also=also,
                known=known or None)


def _dev_accept_proved(row, repository, task_branch, sha, text, problems, inherited=lambda red: False,
                       forward=None, repaired=lambda: False, evidence=None, shared=None):
    """The id of the Actions run a READY-PROOF names, or the canonical URL `shared` returns for exact
    primary-run evidence, after checking it is a green run on the exact task branch tip, or a completed
    red one that `inherited(run_id)` finds ruled as inheriting all its failures from the base. Each failed
    check joins `problems`; the checks after the tip check still run.
    With `forward`, the forward-merge of the proven tip (`_dev_accept_forward`), the task branch may
    also point at that merge, or at any commit that contains the proven tip. When `repaired()`
    finds the orchestrator's `repaired by forward-merge` RULING for it, the forward run, checked green on
    the merge whose second parent is the tip, is the proof, so the proof run may have run on another
    commit (Plan 38 38-10W, #2686 7529367727)."""
    tip = _dev_remote_tip(repository, task_branch)
    # With a forward-merge the landing is the merge, checked exactly, so the task branch only has to
    # still hold the proven tip: an orchestrator's mis-ordered merge pushed onto it, which only a force
    # push could undo, does not void the proof (H3 TS-13, #3149 7518256874).
    if tip != sha and not (forward and tip and (tip == forward or _dev_dependency_ancestor(repository, sha, tip))):
        problems.append(_dev_problem(f"{row.task_id}: READY-PROOF SHA {sha[:12]} is not the tip of {task_branch} "
                                     f"({(tip or 'branch missing')[:12]}); the worker posts a new READY-PROOF",
                                     f"worker: push {task_branch} and run the proof on its tip, then post a new "
                                     "READY-PROOF"))
    run_repository, run_id = _dev_accept_run(repository, text)
    if not run_id:
        problems.append(_dev_problem(f"{row.task_id}: READY-PROOF names no Actions run (`run <id>` or a run URL)",
                                     "worker: post a READY-PROOF that names the Actions run of the proof"))
        return None
    if run_repository.casefold() != repository:
        shared_url = shared(run_repository, run_id) if shared else None
        if shared_url:
            return shared_url
        problems.append(_dev_problem(f"{row.task_id}: the run belongs to {run_repository}, not {repository}",
                                     f"worker: post a READY-PROOF whose run is in {repository}"))
    try:
        run = _dev_api("GET", f"/repos/{repository}/actions/runs/{run_id}")
    except ValueError:
        run = None
    if not isinstance(run, dict):
        problems.append(_dev_problem(f"{row.task_id}: Actions run {run_id} is missing in {repository}",
                                     "worker: run the proof on the tip, then post a READY-PROOF naming that run"))
        return None
    if evidence is not None and _dev_exact_green_run(run, sha):
        evidence.update(repository=repository, run_id=run_id, head_sha=run.get("head_sha"))
    if (run.get("head_sha") != sha and not _dev_proof_child(repository, sha, run.get("head_sha"), text)
            and not (forward and repaired())):
        problems.append(_dev_problem(f"{row.task_id}: Actions run {run_id} ran on {run.get('head_sha')}, not {sha}",
                                     f"worker: run the proof on {sha[:12]}, or on a proof-only child the "
                                     "READY-PROOF names, and post a READY-PROOF naming that run"))
    if run.get("status") != "completed" or (run.get("conclusion") != "success" and not inherited(run_id)):
        problems.append(_dev_problem(f"{row.task_id}: Actions run {run_id} is {run.get('status')}/"
                                     f"{run.get('conclusion')}, not a green completed run",
                                     "worker: fix the failing proof, push, run it on the tip, then post a "
                                     "READY-PROOF naming the green run; or, when every failure also fails on "
                                     "the base, the orchestrator posts a RULING on the READY-PROOF that says "
                                     "`0 new failures by id` and names the base run, then --approved <ruling>; "
                                     "or, when the orchestrator's forward-merge repairs the failures, a RULING "
                                     "saying `repaired by forward-merge <sha>` with --forward-merge and a green "
                                     "--forward-run"))
    return run_id


# A RULING's by-id verdict on a red proof run: every failure is inherited from the base run it names.
_DEV_NO_NEW_FAILURES = re.compile(r"(?i)\b0 new failures by (?:test )?ids?\b")
_DEV_RULING_RUNS = re.compile(r"actions/runs/(\d+)|\b[Rr]un (\d+)\b")


def _dev_accept_inherited(workspace, ctx, board, args, proof_message, proof_comment, red):
    """Whether --approved is the orchestrator's RULING on this READY-PROOF that compared the red
    run `red` with a base run by test id: it says `0 new failures by id` and names a run other
    than `red`. The bar is no new failures by test id; inherited red never blocks."""
    if not proof_message or not getattr(args, "approved", None):
        return False
    if not _dev_accept_ruling(workspace, ctx, board, args, proof_message, proof_comment):
        return False
    body = _dev_parse_message(workspace, _dev_linked_comment(ctx, board, args.approved).get("body") or "").body
    runs = {found for pair in _DEV_RULING_RUNS.findall(body) for found in pair if found}
    return bool(_DEV_NO_NEW_FAILURES.search(body)) and bool(runs - {str(red)})


def _dev_accept_forward_inherited(workspace, ctx, board, args, proof_message, proof_comment, forward_run):
    """Whether --approved is the orchestrator's RULING on this READY-PROOF that compared the red
    forward-merge run itself by test id: it says `0 new failures by id`, names `forward_run`, and
    names a base run besides it. Failures the plan base already has don't block a forward-merge any
    more than a proof (H3 RS1.1, #3149: four base-red ids on every newer plan head)."""
    if not proof_message or not getattr(args, "approved", None):
        return False
    if not _dev_accept_ruling(workspace, ctx, board, args, proof_message, proof_comment):
        return False
    body = _dev_parse_message(workspace, _dev_linked_comment(ctx, board, args.approved).get("body") or "").body
    runs = {found for pair in _DEV_RULING_RUNS.findall(body) for found in pair if found}
    return (bool(_DEV_NO_NEW_FAILURES.search(body)) and str(forward_run) in runs
            and bool(runs - {str(forward_run)}))


def _dev_accept_forward_named(workspace, ctx, board, args, proof_message, proof_comment, forward_run):
    """Whether --approved is the orchestrator's RULING on this READY-PROOF that names `forward_run`, so a
    forward-merge run from another workflow than the proof's stands for the merge: the orchestrator has
    judged that it covers the card's proof (Plan 38 38-10W, #2696 7527103322)."""
    if not proof_message or not getattr(args, "approved", None):
        return False
    if not _dev_accept_ruling(workspace, ctx, board, args, proof_message, proof_comment):
        return False
    body = _dev_parse_message(workspace, _dev_linked_comment(ctx, board, args.approved).get("body") or "").body
    return str(forward_run) in {found for pair in _DEV_RULING_RUNS.findall(body) for found in pair if found}


_DEV_REPAIRED_BY = re.compile(r"(?i)\brepaired by forward-merge ([0-9a-f]{12,40})\b")


def _dev_accept_repaired(workspace, ctx, board, args, proof_message, proof_comment, merge):
    """Whether --approved is the orchestrator's RULING on this READY-PROOF saying `repaired by
    forward-merge <sha>` for this `merge`: the proof run is red only on a step the orchestrator owns
    (a regenerated manifest, vendor or pin) that the forward-merge repairs, and the forward run, checked
    green on the merge itself, is the proof (H3 RS1.4, #3149 7522337240)."""
    if not proof_message or not getattr(args, "approved", None):
        return False
    if not _dev_accept_ruling(workspace, ctx, board, args, proof_message, proof_comment):
        return False
    body = _dev_parse_message(workspace, _dev_linked_comment(ctx, board, args.approved).get("body") or "").body
    return any(merge.startswith(found) for found in _DEV_REPAIRED_BY.findall(body))


# A Lead RULING (--known-red) that accepts known intermittent failures of a proof run by full pytest id.
_DEV_KNOWN_RED = re.compile(r"(?i)\bknown[- ]red\b")
_DEV_PYTEST_ID = re.compile(r"`([^`\s]+\.py::[^`]+)`|(?<![\w./-])([\w./-]+\.py::[^\s`]+)")
# A job that only checks its dependencies' results (astrid-agent's `unit` over its shards) runs no tests.
_DEV_GATE_ERROR = re.compile(r"##\[error\](?!Process completed with exit code)(.*)$")


def _dev_known_red_ids(body):
    """The full pytest ids a RULING names: backticked, or bare `path.py::name` tokens."""
    ids = set()
    for quoted, bare in _DEV_PYTEST_ID.findall(body):
        node = quoted.strip() or bare.rstrip(".,;")
        while node.endswith(")") and node.count(")") > node.count("("):
            node = node[:-1]
        ids.add(node)
    return ids


def _dev_job_log(repository, job_id):
    """One Actions job's plain-text log (REST through gh, like `_dev_api`, but not JSON)."""
    import subprocess

    endpoint = f"/repos/{repository}/actions/jobs/{job_id}/logs"
    try:
        done = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
                              capture_output=True, text=True, errors="replace", timeout=300, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"gh api GET {endpoint} could not complete") from exc
    if done.returncode:
        raise ValueError(f"gh api GET {endpoint} failed (exit {done.returncode})")
    return done.stdout


def _dev_run_failures(repository, run_id):
    """The failing test ids of Actions run `run_id`, read from its failing jobs' logs with
    ci_compare's pytest reader, as `(failed, unexplained)`: `failed` maps each id to the jobs it
    failed on; `unexplained` names each failing job whose log shows no failing test id or is cut
    off. A job that ran no tests and only reports that its dependencies failed is a gate, not a
    failure of its own."""
    import tempfile

    import ci_compare

    jobs, page = [], 1
    while True:
        listed = _dev_api("GET", f"/repos/{repository}/actions/runs/{run_id}/jobs?per_page=100&page={page}")
        found = listed.get("jobs") if isinstance(listed, dict) else None
        if not isinstance(found, list):
            raise ValueError(f"cannot read the jobs of Actions run {run_id}")
        jobs += found
        if len(found) < 100:
            break
        page += 1
    failed, unexplained = {}, []
    with tempfile.TemporaryDirectory() as folder:
        for job in jobs:
            if job.get("conclusion") in ("success", "skipped", "neutral"):
                continue
            name = str(job.get("name"))
            path = Path(folder, f"{job.get('id')}.log")
            path.write_text(_dev_job_log(repository, job.get("id")), encoding="utf-8")
            if not ci_compare._has_pytest(path):
                errors = [hit[1] for line in path.read_text(encoding="utf-8").splitlines()
                          if (hit := _DEV_GATE_ERROR.search(line))]
                if not errors or not all("requires successful dependencies" in error for error in errors):
                    unexplained.append(f"{name}: no test ids ({job.get('conclusion')})")
                continue
            try:
                ids = (sorted(node for node, status in ci_compare.bd.parse([str(path)]).items()
                              if status == ci_compare.bd.FAIL) if ci_compare._has_final(path) else None)
            except ci_compare.bd.TruncatedLog:
                ids = None
            if not ids:
                unexplained.append(f"{name}: {'no failing test id' if ids == [] else 'log cut off'} "
                                   f"({job.get('conclusion')})")
                continue
            for node in ids:
                failed.setdefault(node, []).append(name)
    return failed, unexplained


def _dev_accept_known_red(workspace, ctx, board, args, row, repository, sha, proof_message, proof_comment, red):
    """The known-red record when --known-red is the Release Lead's RULING that accepts red run `red`'s
    failures by full pytest id: a RULING from a recorded Lead on the plan board that says `known
    red`, names the exact head SHA, replies to the READY-PROOF or names the card, and names each
    test id the run fails. Any other failure, a failing job without test ids, or a run not on the
    exact head refuses (Lead, 13 Dec 2026)."""
    link = getattr(args, "known_red", None)
    fix = "Lead: post a RULING that says `known red`, names the head SHA and each failing test id, then rerun"
    if not link or not proof_message:
        return None
    comment = _dev_linked_comment(ctx, board, link)
    try:
        ruling = _dev_parse_message(workspace, comment.get("body") or "")
    except ValueError as error:
        raise _DevProblem(f"--known-red: {error}", fix) from error
    leads = _dev_role_ids(workspace, ctx, "lead")
    if ruling.message_type != "RULING" or not {ruling.from_session, ruling.from_role} & leads:
        raise _DevProblem(f"--known-red must be a RULING from the recorded Release Lead "
                          f"({', '.join(sorted(leads)) or 'none'}), not a {ruling.message_type} "
                          f"from {ruling.from_session}", fix)
    keys = {proof_message.message_id} | ({str(proof_comment.get("id"))} if proof_comment else set())
    body = ruling.body
    if (not _DEV_KNOWN_RED.search(body) or not re.search(rf"(?<![0-9a-fA-F]){sha}(?![0-9a-fA-F])", body)
            or not (ruling.reply_to in keys
                    or re.search(rf"(?<![\w-]){re.escape(row.task_id)}(?![\w-])", body))):
        raise _DevProblem(f"{row.task_id}: --known-red RULING must say `known red`, name the head {sha}, and "
                          "reply to the READY-PROOF or name the card", fix)
    named = _dev_known_red_ids(body)
    run = _dev_api("GET", f"/repos/{repository}/actions/runs/{red}")
    if not isinstance(run, dict) or run.get("head_sha") != sha:
        raise _DevProblem(f"{row.task_id}: a known-red run must be on the exact head {sha}; Actions run {red} ran "
                          f"on {(run or {}).get('head_sha')}",
                          f"worker: run the proof on {sha[:12]}, then post a READY-PROOF naming that run")
    failed, unexplained = _dev_run_failures(repository, red)
    if unexplained or not failed:
        raise _DevProblem(f"{row.task_id}: Actions run {red} has failing jobs a known-red RULING cannot cover: "
                          f"{'; '.join(unexplained) or 'no failing test id'}",
                          "worker: fix or rerun the failing jobs, then post a READY-PROOF naming the run")
    import ci_compare

    extra = sorted(node for node in failed if not ci_compare._in(node, named))
    if extra:
        raise _DevProblem(f"{row.task_id}: Actions run {red} fails {len(extra)} test id(s) the known-red RULING "
                          f"does not name: {', '.join(extra[:5])}{' …' if len(extra) > 5 else ''}",
                          "worker: fix them and post a new READY-PROOF; or the Lead rules them known red by "
                          "full id in a new RULING")
    return dict(ruling=link, ids=sorted(failed))


def _dev_known_red_line(run, known):
    """The MERGED post's line that names the known-red ids a Lead RULING let through."""
    return (f"known red: proof {run} failed only {len(known['ids'])} test id(s) the Lead's RULING "
            f"{known['ruling']} accepts: {', '.join(known['ids'])}\n")


def _dev_proof_child(repository, sha, head, text):
    """Whether `head` is a proof-only child of the task tip `sha`: the READY-PROOF names it, it is
    exactly one commit ahead of `sha`, and it changes only files under .github/workflows/. A proof
    that needs its own workflow runs on such a child (Plan 94 RS1.5, #2696 7491116003); the code
    under test is the tip's."""
    if not (isinstance(head, str) and _DEV_SHA.fullmatch(head) and head in text):
        return False
    try:
        comparison = _dev_api("GET", f"/repos/{repository}/compare/{sha}...{head}")
    except ValueError:
        return False
    files = comparison.get("files") if isinstance(comparison, dict) else None
    return (comparison.get("status") == "ahead" and comparison.get("ahead_by") == 1
            and (comparison.get("merge_base_commit") or {}).get("sha") == sha
            and bool(files) and all(str(f.get("filename", "")).startswith(".github/workflows/")
                                    for f in files))


def _dev_accept_contained(row, repository, branch, sha, problems):
    """Whether the plan branch already contains `sha`, or None when `sha` is behind it or the branch
    cannot be read. Each refusal joins `problems`."""
    plan_tip = _dev_remote_tip(repository, branch)
    if not plan_tip:
        problems.append(_dev_problem(f"cannot resolve the recorded plan branch {repository}:{branch}",
                                     "Lead: restore the recorded plan branch, then rerun"))
        return None
    contained = _dev_dependency_ancestor(repository, sha, plan_tip)
    if not contained and not _dev_dependency_ancestor(repository, plan_tip, sha):
        problems.append(_dev_problem(f"{row.task_id}: behind: {repository}:{branch} is at {plan_tip[:12]} and "
                                     f"{sha[:12]} does not contain it; the worker merges origin/{branch} and "
                                     "posts a new READY-PROOF",
                                     f"worker: merge origin/{branch} into the task branch, push, run the proof, "
                                     "then post a new READY-PROOF; or the orchestrator forward-merges the proven "
                                     f"tip onto {plan_tip[:12]} (first parent the plan head), its hosted run goes "
                                     "green, and the dispatcher reruns with --forward-merge <merge> --forward-run "
                                     "<run>"))
        return None
    return contained


def _dev_accept_forward(row, repository, branch, sha, merge, reference, problems, proof_run=None,
                        inherited=lambda red: False, named=lambda run: False):
    """The id of the green Actions run on `merge`, the orchestrator's forward-merge of the proven tip
    `sha` onto the current plan head, after checking it exactly: `merge` has two parents, the first
    the plan branch's tip now and the second `sha`; the run is in `repository`, its head_sha is
    `merge`, and it completed green (Lead, 8 Dec 2026), or red with `inherited(run_id)` finding the
    orchestrator's ruling that compared this run by test id with a base run (H3 RS1.1, #3149). Each
    failed check joins `problems`, and None comes back when any did."""
    found = len(problems)
    if not isinstance(merge, str) or not _DEV_SHA.fullmatch(merge):
        problems.append(_dev_problem("--forward-merge must name the forward-merge's full 40-character SHA",
                                     "dispatcher: pass --forward-merge <merge SHA>, then rerun"))
        return None
    actions = _DEV_ACTIONS_RUN.fullmatch(reference or "")
    run_id = actions[2] if actions else reference if re.fullmatch(r"[1-9]\d*", reference or "") else None
    if not run_id:
        problems.append(_dev_problem(f"{row.task_id}: --forward-merge needs --forward-run, the Actions run "
                                     f"URL on {merge[:12]}",
                                     "dispatcher: pass --forward-run <the hosted run on the merge>, then rerun"))
        return None
    if actions and actions[1].casefold() != repository:
        problems.append(_dev_problem(f"{row.task_id}: the forward-merge run belongs to {actions[1]}, not "
                                     f"{repository}",
                                     f"dispatcher: pass the forward-merge's run in {repository}, then rerun"))
    plan_tip = _dev_remote_tip(repository, branch)
    try:
        commit = _dev_api("GET", f"/repos/{repository}/commits/{merge}")
    except ValueError:
        commit = None
    parents = commit.get("parents") if isinstance(commit, dict) else None
    shas = [parent.get("sha") if isinstance(parent, dict) else None for parent in parents or ()]
    if not isinstance(commit, dict) or commit.get("sha") != merge:
        problems.append(_dev_problem(f"{row.task_id}: forward-merge {merge[:12]} is not a commit in {repository}",
                                     "orchestrator: push the forward-merge, then the dispatcher reruns"))
    elif len(shas) != 2:
        problems.append(_dev_problem(f"{row.task_id}: forward-merge {merge[:12]} has {len(shas)} parents, "
                                     "not two (the plan head, then the proven tip)",
                                     f"orchestrator: merge {sha[:12]} onto origin/{branch} with the plan head "
                                     "as first parent, push it, run the proof on it, then the dispatcher reruns"))
    else:
        if shas[1] != sha:
            problems.append(_dev_problem(f"{row.task_id}: forward-merge {merge[:12]}'s second parent is "
                                         f"{(shas[1] or 'unreadable')[:12]}, not the proven tip {sha[:12]}",
                                         f"orchestrator: merge the READY-PROOF's tip {sha[:12]} onto "
                                         f"origin/{branch}, push it, run the proof on it, then the dispatcher "
                                         "reruns"))
        if shas[0] != plan_tip:
            problems.append(_dev_problem(f"{row.task_id}: forward-merge {merge[:12]}'s first parent is "
                                         f"{(shas[0] or 'unreadable')[:12]}, not the plan head "
                                         f"{(plan_tip or 'unreadable')[:12]} of {repository}:{branch}",
                                         f"orchestrator: forward-merge {sha[:12]} onto the current "
                                         f"origin/{branch}, push it, run the proof on it, then the dispatcher "
                                         "reruns"))
    try:
        run = _dev_api("GET", f"/repos/{repository}/actions/runs/{run_id}")
    except ValueError:
        run = None
    if not isinstance(run, dict):
        problems.append(_dev_problem(f"{row.task_id}: forward-merge run {run_id} is missing in {repository}",
                                     "orchestrator: run the proof on the forward-merge, then the dispatcher reruns"))
    else:
        if run.get("head_sha") != merge:
            problems.append(_dev_problem(f"{row.task_id}: forward-merge run {run_id} ran on "
                                         f"{run.get('head_sha')}, not the merge {merge}",
                                         f"orchestrator: run the proof on {merge[:12]}, then the dispatcher "
                                         "reruns with that run"))
        # The same proof, re-run: the forward run comes from the READY-PROOF run's own workflow, unless
        # the orchestrator's RULING names this run (Plan 38 38-10W, #2696 7527103322: a fourth hosted
        # Windows run is over the limit, and the Focused proof run on the merge covers the card's ids).
        try:
            proved = _dev_api("GET", f"/repos/{repository}/actions/runs/{proof_run}") if proof_run else None
        except ValueError:
            proved = None
        wanted = proved.get("workflow_id") if isinstance(proved, dict) else None
        if wanted is not None and run.get("workflow_id") != wanted and not named(run_id):
            problems.append(_dev_problem(f"{row.task_id}: forward-merge run {run_id} is workflow "
                                         f"{run.get('name')!r}, not the READY-PROOF run's {proved.get('name')!r}",
                                         f"orchestrator: run {proved.get('name')!r} on {merge[:12]}, or name "
                                         f"run {run_id} in a RULING on the READY-PROOF, then the dispatcher reruns "
                                         "with --approved"))
        inherited_red = (run.get("status") == "completed" and run.get("conclusion") == "failure"
                         and inherited(run_id))
        if not inherited_red and (run.get("status") != "completed" or run.get("conclusion") != "success"):
            problems.append(_dev_problem(f"{row.task_id}: forward-merge run {run_id} is {run.get('status')}/"
                                         f"{run.get('conclusion')}, not a green completed run",
                                         "orchestrator: fix the forward-merge, push, run the proof on it, then "
                                         "the dispatcher reruns with the green run"))
    return run_id if len(problems) == found else None


def _dev_exact_green_run(run, sha):
    # A primary may use a proof child, repaired run or inherited failure. A shared proof may not.
    return (isinstance(run, dict) and run.get("head_sha") == sha and run.get("status") == "completed"
            and run.get("conclusion") == "success")


def _dev_accept_shared_run(workspace, ctx, board, args, primary, other, other_sha, other_comment,
                           run_repository, run_id, as_posted=False):
    """The canonical URL when a secondary proof names the exact validated primary run and an
    orchestrator's RULING binds both proofs, both repository/SHA pairs and that run. Otherwise None."""
    evidence = primary.get("run") or {}
    if (evidence.get("repository") != run_repository.casefold()
            or str(evidence.get("run_id")) != str(run_id)
            or evidence.get("head_sha") != primary["sha"]):
        return None
    # A dependency read (`as_posted`) rechecks an accepted ruling: it stands if its author was the
    # recorded orchestrator when it was posted (H3 rotated sessions after CS-8, #2696 7673579447).
    if not _dev_accept_ruling(workspace, ctx, board, args, primary["message"], primary["comment"],
                              as_posted=as_posted):
        return None
    body = _dev_parse_message(
        workspace, _dev_linked_comment(ctx, board, args.approved).get("body") or "").body
    for repo, tip in ((primary["repository"], primary["sha"]), (other, other_sha)):
        if not re.search(rf"(?<![\w.-]){re.escape(repo)}(?:@|\s+){tip}\b", body, re.I):
            return None
    if not any(match[1].casefold() == primary["repository"] and match[2] == str(run_id)
               for match in _DEV_ACTIONS_RUN.finditer(body)) and not re.search(
            rf"\brun\s+#?{run_id}\b", body, re.I):
        return None
    proof_ids = (primary["comment"].get("id"), other_comment.get("id"))
    if any(identity is None or not re.search(rf"(?<!\d){re.escape(str(identity))}(?!\d)", body)
           for identity in proof_ids):
        return None
    return f"https://github.com/{evidence['repository']}/actions/runs/{evidence['run_id']}"


def _dev_dependency_shared_run(ctx, row, board, merge, repository, ready_link, claims,
                               other, sha, comment_id, link):
    """Revalidate a recorded shared run against both original READY-PROOFs and their approval."""
    try:
        primary_comment, primary_message, primary_proof = _dev_worker_ready(
            ctx.workspace, ctx, board, row, ready_link)
        primary_sha = primary_proof[3]
        if (primary_proof[1].casefold() != repository
                or not _dev_dependency_ancestor(repository, primary_sha, merge)):
            raise ValueError("shared run's primary proof does not match the recorded merge")
        run_repository, run_id = _dev_accept_run(repository, primary_proof[4])
        canonical = f"https://github.com/{run_repository.casefold()}/actions/runs/{run_id}"
        if not run_id or run_repository.casefold() != repository or link != canonical:
            raise ValueError("shared run is not the primary READY-PROOF's run")
        approved = re.search(r"\(approved by (https://github\.com/[^\s()]+)\)", claims)
        if not approved:
            raise ValueError("shared run has no recorded approval")
        args = SimpleNamespace(approved=approved[1])
        run = _dev_api("GET", f"/repos/{run_repository}/actions/runs/{run_id}")
        if not _dev_exact_green_run(run, primary_sha):
            raise ValueError("shared run is not green on the exact primary proof head")
        other_link = (f"https://github.com/{ctx.repository}/issues/{board['number']}"
                      f"#issuecomment-{comment_id}")
        other_comment, other_message, other_proof = _dev_worker_ready(
            ctx.workspace, ctx, board, row, other_link, (repository,))
        if _dev_author(other_message) != _dev_author(primary_message):
            raise ValueError("shared proofs have different authors")
        if other_proof[1].casefold() != other.casefold() or other_proof[3] != sha:
            raise ValueError("shared run's secondary proof does not match the recorded merge")
        other_run = _dev_accept_run(other, other_proof[4])
        if (other_run[0].casefold(), other_run[1]) != (run_repository.casefold(), run_id):
            raise ValueError("secondary READY-PROOF does not name the shared run")
        primary = dict(repository=repository, sha=primary_sha, message=primary_message,
                       comment=primary_comment,
                       run=dict(repository=run_repository.casefold(), run_id=run_id,
                                head_sha=run.get("head_sha")))
        checked = _dev_accept_shared_run(ctx.workspace, ctx, board, args, primary, other, sha,
                                         other_comment, run_repository, run_id, as_posted=True)
        if checked != link:
            raise ValueError("shared run approval does not bind both proofs")
    except (ValueError, _DevProblem) as error:
        raise ValueError(f"dependency proof for {other} is not the recorded canonical shared run") from error
    return link


_DEV_ALSO_FORWARD = re.compile(r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)=([0-9a-f]{40})@(\S+)")


def _dev_accept_also(workspace, ctx, board, row, args, author, repository, problems, primary):
    """A multi-repository card's READY-PROOFs for its other repositories (--also-ready-proof): one per
    recorded plan repository, from the same holder, each on its exact task branch tip with a green
    run or an approved inherited failure naming that specific run and a comparison run,
    or an explicitly approved share of the exact green primary run.
    Each refusal joins `problems`; the proofs that read cleanly are returned for the later checks."""
    pairs, found = _dev_branch_pairs(ctx), []
    seen = {repository} - {None}
    # One forward-merge per other repository (H3 RS1.7 TOOL-FAULT, #2696 7527975335): the second
    # repository's plan branch moves too, and only its own forward-merge can land it.
    forwards = {}
    for value in getattr(args, "also_forward", None) or ():
        given = _DEV_ALSO_FORWARD.fullmatch(value.strip())
        if not given:
            problems.append(_dev_problem(f"--also-forward {value!r} is not `<owner/repo>=<40-character merge SHA>@"
                                         "<run URL or id>`",
                                         "dispatcher: pass --also-forward in that form, then rerun"))
            continue
        forwards[given[1].casefold()] = (given[2], given[3])
    for link in getattr(args, "also_ready_proof", None) or ():
        parsed = _dev_accept_check(problems, _dev_worker_ready, workspace, ctx, board, row, link, tuple(seen))
        if parsed is None:
            continue
        comment, message, proof = parsed
        other, task_branch, sha = proof[1].casefold(), proof[2], proof[3]
        if other not in pairs:
            problems.append(_dev_problem(f"{row.task_id}: READY-PROOF repository {other} has no recorded plan "
                                         f"branch ({', '.join(pairs)})",
                                         "worker: re-post the READY-PROOF for a repository this plan records"))
            continue
        if other in seen:
            problems.append(_dev_problem(f"{row.task_id}: name one READY-PROOF per repository ({other} twice)",
                                         "dispatcher: pass one --also-ready-proof per repository, then rerun"))
            continue
        seen.add(other)
        if author is not None and _dev_author(message) != author:
            problems.append(_dev_problem(f"{row.task_id}: READY-PROOF {link} is from {_dev_author(message)}, "
                                         f"not {author}",
                                         f"dispatcher: pass the READY-PROOF that {author} posted for {other}, then rerun"))
            continue
        merge, reference = forwards.pop(other, (None, None))
        landing = sha
        # A combined RULING replies to the primary. Require the exact secondary run as
        # well as a comparison run, so a verdict about the primary alone cannot cover it.
        def inherited(red):
            return bool(_dev_accept_check(problems, _dev_accept_forward_inherited, workspace,
                                          ctx, board, args, primary["message"], primary["comment"], red))
        shared = None
        if not merge:
            def shared(run_repository, shared_id):
                return _dev_accept_check(problems, _dev_accept_shared_run, workspace, ctx, board, args,
                                         primary, other, sha, comment, run_repository, shared_id)
        run_id = _dev_accept_proved(row, other, task_branch, sha, proof[4], problems, inherited,
                                    forward=merge, shared=shared)
        if merge:
            forward_run = _dev_accept_forward(
                row, other, pairs[other], sha, merge, reference, problems,
                inherited=lambda red: bool(_dev_accept_check(problems, _dev_accept_forward_inherited, workspace,
                                                             ctx, board, args, message, comment, red)))
            if forward_run is not None:
                landing = merge
                run_id = forward_run
        found.append(dict(repository=other, branch=pairs[other], sha=landing, comment=comment.get("id"),
                          run=run_id, claims=" ".join(proof[5].split())))
    for other in forwards:
        problems.append(_dev_problem(f"{row.task_id}: --also-forward names {other}, which has no "
                                     "--also-ready-proof",
                                     f"dispatcher: pass the READY-PROOF for {other} with --also-ready-proof, or drop "
                                     "its --also-forward, then rerun"))
    return found


def _dev_accept_also_text(also):
    """The Progress and MERGED words for a card's other repositories; empty for one repository.
    A run id is sufficient beside its repository and is the established compact record form; a
    cross-repository shared run keeps its canonical Actions URL so dependency checks retain its owner."""
    return "".join(f"also {item['repository']}@{item['sha']} READY-PROOF #{item['comment']} "
                   f"run {item['run']}; " for item in also)


def _dev_accept_progress(state):
    """Build the compact Progress cell once for both validation and effects."""
    row, sha = state["row"], state["sha"]
    also = _dev_accept_also_text(state["also"])
    # A known-red accept names its Lead RULING ahead of any approval, which dependency reads end the claims at.
    approval = (f" (known red per {state['known']['ruling']})" if state.get("known") else "") + (
        f" (approved by {state['approved']})" if state["approved"] else "")

    def cell(claims_left):
        text = (f"[x] merged {sha}; READY-PROOF {state['proof']}; proof {state['run']}; {also}"
                f"claims left: {claims_left}{approval}")
        carried = _dev_carried_marker(row.progress)
        return f"[x] {carried} — {text.removeprefix('[x] ')}" if carried else text

    # Long approved claims remain in full on the linked READY-PROOF; the cell points at it.
    claims_left = state["claims"]
    if len(cell(claims_left)) > 600:
        claims_left = "as listed in the READY-PROOF"
    return cell(claims_left), claims_left + approval, also


def _dev_released_holder(ctx, board, card):
    """The holder of the card's latest RESERVATION when a RELEASE post for exactly this card
    answers it, or None. A Progress cell main has not updated yet does not outrank it."""
    marker = re.compile(rf"(?m)^<!-- otto:plan:{ctx.number}:task:{re.escape(card)}:holder:(\S+) -->$")
    answer = re.compile(rf"(?m)^RELEASE {re.escape(card)}(?:[ \t]|$)")
    holder, released = None, False
    for item in sorted(_dev_comments(ctx, board), key=lambda found: found.get("id") or 0):
        body = item.get("body") or ""
        kind = _dev_post_fields(body).get("type")
        reservation = marker.search(body)
        if reservation and kind == "STATUS":
            holder, released = reservation[1], False
        elif holder and kind == "RELEASE" and answer.search(body):
            released = True
    return holder if released else None


def _dev_holder_acknowledged(workspace, ctx, board, holder, proof_message, proof_comment):
    """Whether `holder` accepted the READY-PROOF on the plan board: an ACK from its session that
    replies to the proof by its message_id or its comment id."""
    if not proof_message or not proof_comment:
        return False
    keys = {proof_message.message_id, str(proof_comment.get("id"))}
    for item in _dev_comments(ctx, board):
        try:
            post = _dev_parse_message(workspace, item.get("body") or "")
        except ValueError:
            continue
        if post.message_type == "ACK" and post.from_session == holder and post.reply_to in keys:
            return True
    return False


def _dev_orchestrators_at(ctx, when):
    """The orchestrator sessions the lane brief's Orchestrator line recorded on main at `when`:
    the brief at the last main commit before that time, read from GitHub, not a checkout."""
    import base64
    import binascii
    from urllib.parse import quote

    if ctx.lane is None:
        return _dev_role_ids(ctx.workspace, ctx, "orchestrator")
    path = ctx.lane_path.as_posix()
    if not isinstance(when, str) or not when:
        raise ValueError("the ruling's posting time is unreadable")
    commits = _dev_api("GET", f"/repos/{ctx.repository}/commits?sha=main&path={quote(path)}"
                              f"&until={quote(when)}&per_page=1")
    sha = commits[0].get("sha") if isinstance(commits, list) and commits and isinstance(commits[0], dict) else None
    if not isinstance(sha, str) or not _DEV_SHA.fullmatch(sha):
        raise ValueError(f"{path} has no commit on main before the ruling was posted ({when})")
    result = _dev_api("GET", f"/repos/{ctx.repository}/contents/{quote(path)}?ref={sha}")
    if (not isinstance(result, dict) or result.get("path") != path
            or result.get("encoding") != "base64" or not isinstance(result.get("content"), str)):
        raise ValueError(f"cannot read {path} at {sha[:12]}")
    try:
        text = base64.b64decode("".join(result["content"].split()), validate=True).decode("utf-8")
    except (ValueError, UnicodeError, binascii.Error) as exc:
        raise ValueError(f"cannot read {path} at {sha[:12]}") from exc
    return _dev_named_identities(_dev_field(text.split("\n## ", 1)[0], "Orchestrator") or "", "orchestrator")


def _dev_accept_ruling(workspace, ctx, board, args, proof_message, proof_comment=None, as_posted=False):
    """Whether --approved is the orchestrator's RULING reply to this READY-PROOF, or the recorded
    Release Lead's reply when the proof is routed to that Lead, by message_id or comment id.
    A new approval is judged against today's Orchestrator line. With `as_posted`, a dependency
    recheck judges an earlier ruling against the line as it stood when the ruling was posted."""
    link = getattr(args, "approved", None)
    if not link:
        return False
    try:
        comment = _dev_linked_comment(ctx, board, link)
        ruling = _dev_parse_message(workspace, comment.get("body") or "")
    except ValueError as error:
        raise _DevProblem(str(error), "dispatcher: pass --approved as the orchestrator's RULING reply to this "
                                      "READY-PROOF, then rerun") from error
    keys = {proof_message.message_id} | ({str(proof_comment.get("id"))} if proof_comment else set())
    if ruling.message_type != "RULING" or ruling.reply_to not in keys:
        raise _DevProblem("--approved must be a RULING post that replies to the READY-PROOF",
                          "dispatcher: pass --approved as the orchestrator's RULING reply to this READY-PROOF, "
                          "then rerun")
    if as_posted:
        try:
            orchestrators = _dev_orchestrators_at(ctx, comment.get("created_at"))
        except ValueError as error:
            raise _DevProblem(f"cannot read the orchestrator recorded when the ruling was posted: {error}",
                              "orchestrator: check the lane brief's history on main, then rerun") from error
    else:
        orchestrators = _dev_role_ids(workspace, ctx, "orchestrator")
    leads = _dev_role_ids(workspace, ctx, "lead")
    lead_fallback = bool({ruling.from_session, ruling.from_role} & leads) and proof_message.to_role in leads
    if ruling.from_session not in orchestrators and not lead_fallback:
        raise _DevProblem(f"--approved ruling is from {ruling.from_session}, not a recorded orchestrator "
                          f"{'when it was posted ' if as_posted else ''}"
                          f"({', '.join(sorted(orchestrators)) or 'none'}) or the Release Lead for a proof "
                          "routed to that Lead; the lane brief's Orchestrator line records the orchestrator's session",
                          "orchestrator: post the RULING from a recorded orchestrator session; for a Lead fallback, "
                          "route the READY-PROOF to the recorded Lead and use that Lead's RULING; then the dispatcher "
                          "reruns with its URL as --approved")
    return True


def _dev_task_accept_guard(workspace, args):
    return _dev_accept_state(workspace, args)[1]


def _dev_push_hint(repository, branch):
    """Why a ref update failed, from what this session's token reports about the repository.
    Otto's transport keeps gh's error text out of receipts, so ask GitHub instead."""
    try:
        permissions = (_dev_api("GET", f"/repos/{repository}") or {}).get("permissions") or {}
    except ValueError:
        permissions = {}
    if permissions.get("push") is False:
        return (f"this session's GitHub credentials cannot push to {repository}: "
                "run task accept from a session that can, such as the lane's dispatcher")
    if permissions.get("push") is True:
        return (f"this session can push to {repository}, so {branch} may be protected or have moved: "
                "check its tip and protection, then rerun")
    return (f"GitHub did not say whether this session can push to {repository}: "
            "run task accept from a session that can, such as the lane's dispatcher")


def _dev_git_push_ref(repository, branch, sha):
    """Fast-forward `branch` in `repository` to `sha` with `git push`, never forced: the remote
    refuses anything but a fast-forward. Fetches only the commit, into a throwaway bare repository."""
    import subprocess
    import tempfile

    url = f"https://github.com/{repository}"
    with tempfile.TemporaryDirectory() as bare:
        for command in (["git", "init", "-q", "--bare", bare],
                        ["git", "-C", bare, "fetch", "-q", "--filter=tree:0", "--no-tags", url, sha],
                        ["git", "-C", bare, "push", "-q", url, f"{sha}:refs/heads/{branch}"]):
            done = subprocess.run(command, capture_output=True, text=True)
            if done.returncode:
                raise ValueError(f"{' '.join(command[3:5]) if command[1] == '-C' else 'git init'}: "
                                 f"{(done.stderr or done.stdout).strip()[-400:]}")


def _dev_task_accept_effects(workspace, args):
    from otto.effects import update_table_row
    from otto.transitions import Effect

    state, problems = _dev_accept_state(workspace, args)
    if problems:
        raise ValueError("\n".join(problems))
    if state["done"]:
        # A close whose MERGED post failed after its record: post it now (a no-op once it is there).
        return (dispatch_guard.guarded(_dev_accept_merged_post(workspace, args, state)),)
    ctx, row, board = state["ctx"], state["row"], state["board"]
    sha = state["sha"]

    def fast_forward(repository, branch, sha):
        endpoint = f"/repos/{repository}/git/refs/heads/{branch}"

        def needed():
            tip = _dev_remote_tip(repository, branch)
            return not (tip and _dev_dependency_ancestor(repository, sha, tip))

        def apply():
            if not needed():
                return None
            dispatch_guard.check()
            try:
                _dev_api("PATCH", endpoint, {"sha": sha, "force": False})
            except ValueError as exc:
                # A cloud session's proxy may refuse REST ref writes while `git push` works
                # (h3-orchestrator, #3149 TOOL-FAULT, 7 Dec 2026): push the same fast-forward.
                dispatch_guard.check()
                try:
                    _dev_git_push_ref(repository, branch, sha)
                except ValueError as pushed:
                    raise ValueError(f"{exc}; git push also failed: {pushed}; "
                                     f"{_dev_push_hint(repository, branch)}") from exc
            return f"{repository}:{branch} -> {sha}"

        return Effect(f"fast-forward {repository}:{branch} to {sha}", "change", needed, apply)

    progress, claims, also = _dev_accept_progress(state)
    if len(progress) > 600:
        raise ValueError("Progress would exceed its 600-character cell limit")
    return (
        fast_forward(state["repository"], state["branch"], sha),
        *(fast_forward(item["repository"], item["branch"], item["sha"]) for item in state["also"]),
        update_table_row(workspace.root, ctx.path / "tasks.md", _DEV_TASK_HEADER, row.task_id,
                         {"Progress": progress}, task_id=True),
        dispatch_guard.guarded(_dev_accept_merged_post(workspace, args, dict(state, claims=claims, also_text=also))),
    )


def _dev_accept_merged_post(workspace, args, state):
    """The MERGED post of `task accept`. On a rerun after the close was recorded, its run and
    claims come back from the Progress cell, so the post is the one the first run built."""
    ctx, row, board, sha = state["ctx"], state["row"], state["board"], state["sha"]
    run, claims, also = state.get("run"), state.get("claims"), state.get("also_text", "")
    if state["done"]:
        found = re.search(rf"merged {sha}; READY-PROOF \S+; proof (\S+); ((?:also [^;]*; )*)claims left: (.*)$",
                          row.progress)
        if not found:
            raise ValueError(f"{row.task_id}: closed Progress names no proof run and claims left")
        run, also, claims = found[1], found[2], found[3]
        ruled = re.search(r"\(known red per (\S+)\)", claims)
        if ruled:
            # A rerun names the same ids: the run's failures, which the accept checked against the RULING.
            actions = _DEV_ACTIONS_RUN.fullmatch(run)
            if not actions:
                raise ValueError(f"{row.task_id}: closed Progress names known red but no Actions proof run")
            failed, _unexplained = _dev_run_failures(actions[1], actions[2])
            state = dict(state, known=dict(ruling=ruled[1], ids=sorted(failed)))
    closed = (f"closed: accepted by fast-forward, proof {run} (READY-PROOF {state['proof']}), {also}"
              f"claims left: {claims}, branch retained at {sha}")
    # The closed line keeps the shape dependencies read; a forward-merge and known-red ids are named on
    # their own lines.
    forward = (f"forward-merge {sha}: proof tip {state['proved']} onto the plan head\n"
               if state.get("proved") else "")
    if state.get("known"):
        forward += _dev_known_red_line(run, state["known"])
    marker = f"<!-- otto:plan:{ctx.number}:task:{row.task_id}:merge:{sha} -->"
    head = f"MERGED {row.task_id} {sha}"
    session = args.session
    sender = session if _dev_closer_mailbox(session) else _dev_accept_role(ctx, args)
    return _dev_merged_post(workspace, ctx, board, args,
                            f"{head}\nREADY-PROOF {state['proof']}\n{forward}{marker}\n{closed}", marker, sender,
                            head)


def _dev_task_accept_args(parser):
    _dev_card_args(parser)
    parser.add_argument("--ready-proof", required=True, help="the worker's READY-PROOF comment URL")
    parser.add_argument("--also-ready-proof", action="append", default=[],
                        help="a two-repository card: the same holder's READY-PROOF for another recorded "
                             "plan repository; repeat for each")
    parser.add_argument("--approved", help="the orchestrator's RULING post replying to the READY-PROOF; "
                                           "replaces the claims-left check, and passes a red run when it "
                                           "says `0 new failures by id` and names the base run")
    parser.add_argument("--known-red", help="the Release Lead's RULING that accepts the proof run's known "
                                            "intermittent failures: it says `known red`, names the head SHA and "
                                            "each failing test id in full; a red run on that head passes only if "
                                            "every failing job's test ids are among them")
    parser.add_argument("--forward-merge", help="when the plan branch moved after the proof: the full SHA of the "
                                                "orchestrator's forward-merge, first parent the plan head and "
                                                "second parent the READY-PROOF's tip; the plan branch "
                                                "fast-forwards to it")
    parser.add_argument("--forward-run", help="with --forward-merge: the green hosted Actions run on the merge")
    parser.add_argument("--also-forward", action="append", default=[],
                        help="a two-repository card whose other repository's plan branch moved: "
                             "`<owner/repo>=<forward-merge SHA>@<green run URL or id>`, checked against that "
                             "repository as --forward-merge is; repeat for each")


def _dev_actor_args(parser):
    _dev_plan_args(parser)
    parser.add_argument("--session", required=True, help="recorded session identity")


def _dev_claim_args(parser):
    _dev_actor_args(parser)
    parser.add_argument("--manager", help="recorded manager session; a lane with a Dispatcher line "
                                          "may omit it and the orchestrator activates the plan")
    parser.add_argument("--as", dest="as_role", choices=("orchestrator", "lead"),
                        help="must agree with the recorded lane or standalone role")


def _dev_card_args(parser):
    _dev_actor_args(parser)
    parser.add_argument("card")


def _dev_task_claim_args(parser):
    _dev_card_args(parser)
    parser.add_argument("--holder", required=True)


def _dev_task_close_args(parser):
    _dev_plan_args(parser)
    parser.add_argument("card")
    parser.add_argument("--merge", help="full SHA of the merge on the plan branch; omit only for a card whose row says it pushes nothing")
    parser.add_argument("--landed", help="for a carried card's prior-release landing or an astrid-dev-only card's records-PR merge on main: <owner/repository>@<full SHA>")
    parser.add_argument("--receipt", help="accepted astrid-dev receipt comment URL: required with --landed; otherwise only for a card whose row says it pushes nothing")
    parser.add_argument("--run",
                        help="Actions run URL on the merge or records-PR head (required and green for a records-PR landing), or an astrid-dev receipt comment URL naming a plan merge")
    parser.add_argument("--ready-proof", help="the worker's READY-PROOF comment URL")
    parser.add_argument("--claims-left", help="what the close does not prove; one line")
    parser.add_argument("--task-sha", help="the card's commit in the merge; overrides the task "
                                           "branch tips and the --ready-proof commit")
    parser.add_argument("--session", help="the closing session; an unrecorded one is only warned")
    parser.add_argument("--pr", help="for a card whose own PR merged straight into release/<N>/main "
                                     "(no plan branch): that PR's URL; --merge is its merge commit and "
                                     "--run an Actions run on its head or the merge")
    parser.add_argument("--as", dest="as_role", choices=("manager", "orchestrator", "lead"),
                        help="orchestrator only where lane brief grants merge authority; "
                             "lead (the Release Lead) only with --pr")
    parser.add_argument("--checkout", help="accepted; not used")
    parser.add_argument("--review", help="recorded in the closed line only")
    parser.add_argument("--branch-retained", action="store_true",
                        help="with no task branch, verify the holder's retained proof/<plan>/ branch")
    for flag in ("--branch-deleted", "--worktree-removed"):
        parser.add_argument(flag, action="store_true", help="accepted; not checked")


def _dev_review_waived(row):
    """Whether a Lead or Owner closed this review row without starting a round: the ticked Progress
    states `waived` and cites the RULING or DECISION it rests on. A bare `0 of N` cell is not a
    waiver and is still refused."""
    return bool(row.progress.startswith("[x]") and _DEV_REVIEW_WAIVER.search(row.progress))


def _dev_review_row(ctx, card):
    row = _dev_task_row(ctx, card)
    if not _DEV_REVIEW.fullmatch(row.task_id):
        raise ValueError(f"{card}: reviews exist only as R or RS rows")
    used = _DEV_USED.search(row.progress)
    maximum = _dev_maximum(row)
    if not used or int(used[2]) != maximum or int(used[1]) > maximum:
        raise ValueError(f"{card}: invalid rounds used counter (review step 5)")
    return row, int(used[1]), maximum


# A covered card whose recorded hold waits on a later release, with or without its carry marker:
#   [ ] waiting on Release 18: carried (…)
#   Release 18 (Lead, 13 Dec 2026; continue fresh) — [ ] waiting on Release 18: carried (…)
_DEV_REVIEW_CARRIED = re.compile(r"(?:Release (\d+) \([^()|]+\) — )?\[ \] waiting on Release (\d+)\b")


def _dev_review_carried(other, ctx):
    """Whether a covered card is carried out of this release's review: its Progress records the
    hold `[ ] waiting on Release N` (behind a carry marker naming the same N, if any), N is later
    than the plan's release, and no owner-authorized continuation dispatches it here. Its next step
    is in that release, so this release reviews neither it nor its absence (Plan 126 RS1.15,
    carried to Release 18 while R waited on it, 13 Dec 2026)."""
    carried = _DEV_REVIEW_CARRIED.match(other.progress)
    return bool(carried and (carried[1] is None or carried[1] == carried[2])
                and int(carried[2]) > int(ctx.release)
                and not _dev_authorized_continuation(other, ctx))


def _dev_review_findings(ctx, stop):
    """A review row's finding rows: the rows its id prefixes with a `.` (`RS1.3`), or for R the
    `R<round>.<n>` rows, as `_dev_review_covered` and `review verdict` number them."""
    return [other for other in ctx.rows if other.task_id.startswith(stop.task_id + ".") or (
        stop.task_id == "R" and re.fullmatch(r"R\d+\.\d+", other.task_id))]


def _dev_review_stop_spent(ctx, stop):
    """Whether an earlier review row that never ticked is done for a later review: its last
    allowed round has a recorded verdict (`rounds used: N of N; …; verdict: …`), and every finding
    row it numbered, and every id its `findings:` names, is closed or carried
    (`_dev_review_carried`). A round still open, a HOLD with a round left, or a finding still open
    in this release keeps it unmerged (Plan 126 RS1: 2 of 2 used, RS1.8 to RS1.14 merged, RS1.15
    carried to Release 18)."""
    if not _DEV_REVIEW.fullmatch(stop.task_id):
        return False
    used = _DEV_USED.search(stop.progress)
    try:
        maximum = _dev_maximum(stop)
    except ValueError:
        return False
    if not used or int(used[1]) != int(used[2]) or int(used[2]) != maximum or used[1] == "0":
        return False
    if not re.search(r"\bverdict: (?:ACCEPT|HOLD) \S", stop.progress[used.end():]):
        return False
    by_id = {other.task_id: other for other in ctx.rows}
    named = re.search(r"\bfindings: ([A-Za-z0-9.,-]+)", stop.progress)
    findings = list(_dev_review_findings(ctx, stop))
    for identity in (_dev_parse_finding_ids(named[1]) if named else ()):
        if identity not in by_id:
            return False
        if by_id[identity] not in findings:
            findings.append(by_id[identity])
    return all(_dev_closed(other, ctx) or _dev_review_carried(other, ctx) for other in findings)


def _dev_review_covered(ctx, row):
    covered = list(_dev_dependencies(ctx, row))
    # A fresh round also reviews the fixes since the previous verdict.
    for other in ctx.rows:
        if other.task_id.startswith(row.task_id + ".") or (
                row.task_id == "R" and re.fullmatch(r"R\d+\.\d+", other.task_id)):
            if other not in covered:
                covered.append(other)
    # A card carried to a later release is out of this review's scope, and an earlier review row
    # whose rounds are spent and whose findings are all closed or carried is done (Plan 126 R).
    missing = [other.task_id for other in covered if not _dev_closed(other, ctx)
               and not _dev_review_carried(other, ctx)
               and not (other.task_id != row.task_id and _dev_review_stop_spent(ctx, other))]
    if missing:
        raise ValueError(f"{row.task_id}: unmerged covered cards {', '.join(missing)}")
    return [other for other in covered if not _DEV_REVIEW.fullmatch(other.task_id)
            and not other.progress.startswith("declined: ")
            and not _dev_review_carried(other, ctx)]


def _dev_review_ranges(workspace, ctx, args):
    from types import SimpleNamespace

    pairs = _dev_branch_pairs(ctx)
    repository = (args.repository or (next(iter(pairs)) if len(pairs) == 1 else "")).casefold()
    raw = [(repository, args.base, args.head, args.checkout)]
    # For a plan spanning multiple repositories, name each additional actual
    # checkout and range. Never silently omit a covered repository.
    for entry in getattr(args, "range", None) or ():
        match = re.fullmatch(r"([^=]+)=([0-9a-f]{40})\.\.\.([0-9a-f]{40})=(.+)", entry)
        if not match:
            raise ValueError("--range must be owner/repo=base...head=/checkout")
        raw.append((match[1].casefold(), match[2], match[3], match[4]))
    ranges = {}
    # Repositories whose plan branch the release record says was never cut: their range is on main.
    ctx.review_uncut = set()
    for repository, base, head, checkout in raw:
        if not repository or not _DEV_SHA.fullmatch(base) or not _DEV_SHA.fullmatch(head):
            raise ValueError("review requires repository and exact base/head SHAs")
        if repository in ranges:
            raise ValueError("duplicate review range for repository")
        root = _dev_git_root(workspace, ctx, SimpleNamespace(checkout=checkout), repository)
        if repository not in pairs and (pack_branch := _dev_pack_venue_branch(ctx, repository)):
            tip = _dev_branch_tip(root, pack_branch)
            if not (_dev_ancestor(root, head, tip) and _dev_ancestor(root, base, head)):
                raise ValueError(f"{repository}: review a head on fetched origin/{pack_branch} "
                                 "and an ancestor base")
            ranges[repository] = (base, head, root)
            continue
        branch = _dev_branch(ctx, repository)
        try:
            tip = _dev_branch_tip(root, branch)
        except ValueError:
            if not _dev_plan_branch_uncut(workspace, ctx, repository, branch):
                raise
            # The release record says this repository's plan branch was never cut, so the plan's
            # work there landed on main (Plan 121 R, astrid-dev, #2696 7507604226): review the
            # given range on the fetched main.
            main = _dev_branch_tip(root, "main")
            if not (_dev_ancestor(root, head, main) and _dev_ancestor(root, base, head)):
                raise ValueError(f"{repository}: {branch} is not yet cut; review a head on fetched "
                                 "origin/main and an ancestor base") from None
            ranges[repository] = (base, head, root)
            ctx.review_uncut.add(repository)
            continue
        if head != tip or not _dev_ancestor(root, base, head):
            raise ValueError(f"{repository}: review exact fetched plan branch head and ancestor base")
        ranges[repository] = (base, head, root)
    return ranges


def _dev_plan_branch_uncut(workspace, ctx, repository, branch):
    """Whether the release record's Branches table records this plan's `branch` in `repository`
    as `not yet cut`."""
    import release_carry

    text = release_carry.open_pages(workspace.root).get(ctx.release)
    if text is None:
        return False
    try:
        _, rows, _ = _dev_release_branch_rows(text)
    except ValueError:
        return False
    owner = ctx.repository.split("/")[0]
    return any(cells[1].strip(chr(96)) == branch and cells[2] == f"plan {ctx.number}"
               and cells[3] == "not yet cut"
               and (ctx.repository if cells[0] == "astrid-dev" else f"{owner}/{cells[0]}").casefold()
               == repository.casefold() for _, cells in rows)


#: `(root, base, head) -> the commits in base..head`, walked once per reviewed range.
_DEV_RANGE_COMMITS = {}


def _dev_review_range_commits(base, head, root):
    """The commits in `base..head` in `root`, walked once and cached.

    Membership of this set is exactly the reviewed-range predicate (`commit` is an ancestor of
    `head` and not of `base`), but one local commit walk answers it for every covered card. It
    replaces a `git merge-base --is-ancestor` per repository per card, which in a partial clone
    lazily fetches a foreign checkout's missing object — the ~2 s-per-object cost behind the R19
    `review start 128 R` timeout (owner, 26 Dec 2026, #5476/8096665167). A range whose own history
    cannot be walked raises its git error; it is never read as "the commit is outside the base".
    """
    key = (str(root), base, head)
    commits = _DEV_RANGE_COMMITS.get(key)
    if commits is None:
        result = _dev_git(root, "rev-list", f"{base}..{head}")
        if result.returncode:
            raise ValueError(f"cannot walk {base}..{head} in {root}: "
                             f"{result.stderr.strip() or result.returncode}")
        commits = _DEV_RANGE_COMMITS[key] = frozenset(result.stdout.split())
    return commits


def _dev_review_ranges_holding(ranges, commit, *repositories):
    """The reviewed ranges with `commit` in base..head.

    `repositories`, when the caller knows them (a card's READY-PROOF or records landing names its
    repository), restricts the probe to those ranges: a commit is a member of its own repository's
    range only, so probing the other supplied checkouts for it is wasted work — and, on a partial
    clone, a lazy fetch per foreign checkout.
    """
    names = repositories or tuple(ranges)
    return [(repository, ranges[repository]) for repository in names
            if repository in ranges and commit in _dev_review_range_commits(*ranges[repository])]


def _dev_review_squash_landing(ctx, row, merge, ranges):
    """In a repository whose plan branch was never cut, the card's recorded merge (made on a task
    or local branch) reached main as a squashed pull request: the commit in the reviewed range
    with the same patch as the merge's change from its first parent, and that range. Plan 121
    R17-0's merge bd74d015 landed on astrid-dev main as #2717 65289b07 (#2696 7507604226)."""
    import subprocess

    for repository in sorted(getattr(ctx, "review_uncut", ())):
        base, head, root = ranges[repository]
        if _dev_git(root, "cat-file", "-e", f"{merge}^{{commit}}").returncode:
            continue  # another repository's merge, or not fetched: the caller's refusal says which

        def patch_ids(log):
            found = subprocess.run(["git", "patch-id", "--stable"], cwd=root, text=True, input=log,
                                   capture_output=True, timeout=120, check=False)
            return [line.split() for line in found.stdout.splitlines() if len(line.split()) == 2]

        change = _dev_git(root, "diff", f"{merge}^1", merge)
        wanted = {pid for pid, _ in patch_ids(change.stdout)} if not change.returncode else set()
        log = subprocess.run(["git", "log", "--no-merges", "-p", f"{base}..{head}"], cwd=root,
                             text=True, capture_output=True, timeout=120, check=False)
        squashed = [commit for pid, commit in patch_ids(log.stdout) if pid in wanted]
        if wanted and squashed:
            return squashed[-1], [(repository, ranges[repository])]
    return merge, []


def _dev_review_release_landing(workspace, ctx, board, row, merge, ranges):
    """The plan tip `row` was closed through, and the reviewed ranges holding it.

    Only when task close recorded `merge` as that plan tip merged into
    release/<N>/main, and that still holds: the release branch is cut, `merge`
    is on it and has the plan tip as a parent. Otherwise no range.
    """
    try:
        _, closed, _, _ = _dev_merged_closure(ctx, board, row, merge, _dev_board_run(workspace, board))
    except ValueError:
        return merge, []
    landed = _DEV_RELEASE_LANDING.search(closed[0]) if len(closed) == 1 else None
    if not landed:
        return merge, []
    tip = landed[1]
    return tip, [(repository, bounds) for repository, bounds in _dev_review_ranges_holding(ranges, tip)
                 if _dev_release_cut(workspace, ctx, repository)
                 and _dev_plan_merged_into_release(ctx, repository, merge, tip)]


def _dev_review_author_evidence(workspace, ctx, row, ranges, board):
    covered = _dev_review_covered(ctx, row)
    authors = set()
    finding_pattern = r"R\d+\.\d+" if row.task_id == "R" else re.escape(row.task_id) + r"\.\d+"
    for other in covered:
        if _dev_is_38_continuation(ctx, other):
            run = _dev_board_run(workspace, board)
            _dev_dependency_merge(ctx, other, board, run)
        # A READY-PROOF is optional for an ordinary merge: when one parses,
        # it adds its author; the merge in the reviewed range is what counts,
        # and the commit trailers below name the authors either way.
        links = re.findall(r"READY-PROOF\s+(https://github\.com/[^\s;,)<]+)",
                           other.progress)
        proof = None
        if len(links) == 1:
            try:
                comment, message, proof = _dev_worker_ready(workspace, ctx, board, other, links[0])
                authors.add(message.from_session)
            except ValueError:
                proof = None
        records = _DEV_RECORDS_LANDED_ONLY.fullmatch(other.progress)
        direct = None if records else _DEV_LANDED_ONLY.fullmatch(other.progress)
        merged = None if (records or direct) else re.search(r"\bmerged ([0-9a-f]{40})\b", other.progress)
        if not merged and not direct:
            # A later round re-reviews the integrated result. Closed findings from this stop's
            # earlier rounds (record corrections, carries and declines) are ordering dependencies,
            # not product changes whose authors must be excluded from the fresh review (#3869).
            if re.fullmatch(finding_pattern, other.task_id) and _dev_closed(other, ctx):
                continue
            # An earlier closed review stop that lists this card already
            # reviewed it; for this round it is only an ordering dependency
            # (Plan 90 R and WS-2).
            if any(stop.task_id != row.task_id and re.fullmatch(r"RS\d+[a-z]?", stop.task_id)
                   and _dev_closed(stop, ctx)
                   and any(dep.task_id == other.task_id for dep in _dev_dependencies(ctx, stop))
                   for stop in ctx.rows):
                continue
            # A card whose row says it pushed nothing has no merge to find: task close checked
            # its record, MERGED post and accepted receipt, exactly as a claiming card's
            # dependency does, and it names no author for the fresh review.
            proof_only = _DEV_PROOF_ONLY.fullmatch(other.progress)
            if proof_only:
                run = _dev_board_run(workspace, board)
                _dev_proof_only_dependency(ctx, other, board, run, *proof_only.groups())
                continue
            if not records:
                raise ValueError(f"{other.task_id}: covered card has no recorded merge")
            # A records PR can squash the worker's head. Verify the PR and closure again,
            # bind its worker to the original head, and review the actual landing on main.
            repository, landing, _, _, ready, _ = records.groups()
            run = _dev_board_run(workspace, board)
            head = _dev_records_landed_dependency(ctx, other, board, run, *records.groups())
            if repository not in dict(_dev_review_ranges_holding(ranges, landing,
                                                                 repository.casefold())):
                raise ValueError(f"{other.task_id}: records landing is not in the reviewed range")
            # A records card may close with no READY-PROOF comment: task close defaults
            # --ready-proof to "none" on an astrid-dev records card (#4871 8088138780,
            # Plan 142 PK-4b). The dependency check above already verified its merged
            # records PR, the green run on that PR's head and the accepted RULING
            # receipt, so the landing itself binds the card. Only a READY-PROOF that is
            # present must name the head and come from a recorded holder.
            if ready != "none" and (not proof or links != [ready]
                                    or proof[1].casefold() != repository or proof[3] != head):
                raise ValueError(f"{other.task_id}: READY-PROOF must identify the records PR head")
            if proof is not None:
                chain = _dev_holder_chain(ctx, board, other.task_id)
                if chain and not _dev_earlier_holder(chain, _dev_author(message), None, comment["id"]):
                    raise ValueError(f"{other.task_id}: records READY-PROOF is not from a recorded holder")
                authors.add(_dev_author(message))
            continue
        recorded_merge = direct[2] if direct else merged[1]
        landed = recorded_merge
        # The card's own record names the repository that holds its merge, so probe that range
        # alone; a READY-PROOF names it too. Only a bare `merged <sha>` with neither probes every
        # supplied checkout.
        hint = tuple(dict.fromkeys(
            value for value in (direct[1].casefold() if direct else None,
                                proof[1].casefold() if proof is not None else None) if value))
        found = _dev_review_ranges_holding(ranges, landed, *hint)
        if direct:
            found = [item for item in found if item[0] == direct[1].casefold()]
        if not found and not direct:
            # Closed as its plan branch merged into release/<N>/main: the
            # reviewed range holds the plan tip named in the closed line.
            landed, found = _dev_review_release_landing(
                workspace, ctx, board, other, recorded_merge, ranges)
        squashed = False
        if not found and not direct:
            landed, found = _dev_review_squash_landing(ctx, other, recorded_merge, ranges)
            squashed = bool(found)
        if proof is not None:
            found = [item for item in found if item[0] == proof[1].casefold()]
        if not found:
            raise ValueError(f"{other.task_id}: covered merge is not in the reviewed range: {recorded_merge} "
                             "(name a --range for its repository; where the plan branch was never cut, "
                             "git fetch origin <merge> into that checkout)")
        repository, (base, head, root) = found[0]
        # A squashed landing holds the READY-PROOF head through the recorded merge it repeats.
        if proof is not None and not _dev_ancestor(root, proof[3], recorded_merge if squashed else landed):
            raise ValueError(f"{other.task_id}: covered READY-PROOF head is not in the merge")
    for repository, (base, head, root) in ranges.items():
        result = _dev_git(root, "log", "--format=%B", f"{base}..{head}")
        if result.returncode:
            raise ValueError(f"{repository}: cannot inspect session trailers in covered commits")
        authors.update(re.findall(
            r"(?mi)^(?:Claude-Session|Codex-Session|ChatGPT-Session|Session(?:-ID)?):"
            r"\s*([^\s,;]+)", result.stdout))
    return authors


def _dev_review_reconcile(workspace, ctx, row, board, ranges, reviewer, receipts):
    """Recover a missing start declaration, never an approval, from the recorded round."""
    if len(ranges) != 1 or ctx.review_uncut or not row.progress.startswith("[ ] rounds used: 1 of 1"):
        raise ValueError("reconciliation requires one open, counted round on one fetched plan branch")
    (base, head, root), = ranges.values()
    history = _dev_git(root, "show", "-s", "--format=%P %T", head)
    fields = history.stdout.split()
    if history.returncode or len(fields) != 2:
        raise ValueError("reconciliation requires a single-parent metadata commit")
    parent, tree = fields
    original = _dev_git(root, "rev-parse", parent + "^{tree}")
    if (original.returncode or original.stdout.strip() != tree
            or base == parent or not _dev_ancestor(root, base, parent)):
        raise ValueError("reconciliation requires the reviewed parent's identical tree and range")

    # Read the canonical plan thread, not an arbitrary supplied verdict document.
    comments = {str(item["id"]): item for item in _dev_comments(ctx, board)}
    prefix = f"https://github.com/{ctx.repository}/issues/{board['number']}#issuecomment-"
    if (any(not re.fullmatch(r"[1-9][0-9]*", key) or key not in comments
            or prefix + key + ")" not in row.progress for key in receipts)
            or not int(receipts[0]) < int(receipts[1]) < int(receipts[2])):
        raise ValueError("reconciliation needs three ordered receipts already linked on this review row")
    request, result, binding = messages = [
        _dev_parse_message(workspace, comments[key]["body"]) for key in receipts]
    managers = _dev_role_ids(workspace, ctx, "manager")
    if (request.from_session not in managers or reviewer in managers
            or any(m.from_session != request.from_session or m.run != request.run for m in messages)
            or request.run not in {_dev_board_run(workspace, board), f"release-{ctx.release}"}
            or [m.message_type for m in messages] != ["REQUEST", "REVIEW", "NOTE"]
            or request.to_session != reviewer or result.reply_to != receipts[0]
            or binding.reply_to != receipts[1]):
        raise ValueError("reconciliation requires the original manager, reviewer and reply chain")
    card = rf"\b{re.escape(row.task_id)}\b"

    def mentions(body, *tokens):
        return all(re.search(rf"(?<![\w-]){re.escape(value)}(?![\w-])", body) for value in tokens)

    if (not re.search(card, request.body) or not mentions(request.body, base)
            or not re.search(rf"(?m)^ACCEPT\b[^\n]*{card}[^\n]*round 1 of 1\b", result.body)
            or not re.search(r"(?m)^CONFIRMED\b", binding.body)
            or not mentions(result.body, reviewer, base, parent, tree)
            or not mentions(binding.body, reviewer, parent, head, tree, prefix + receipts[1])
            or not re.search(rf"(?m)^Signed: .*{re.escape(reviewer)}", binding.body)
            or not any(other.progress.startswith(f"[x] merged {head};")
                       for other in _dev_review_covered(ctx, row))):
        raise ValueError("receipts must bind the same review, accepted parent, tree and covered landing")


def _dev_review_start_state(workspace, args):
    ctx = _dev_context(workspace, args)
    row, used, maximum = _dev_review_row(ctx, args.card)
    reviewer = _dev_token(args.reviewer, "reviewer")
    if reviewer == args.session:
        raise ValueError("review requires a fresh session distinct from the manager")
    previous = _DEV_REVIEW_STARTED.search(row.progress)
    # A retry of the same open round is a no-op, not another round.
    ranges = _dev_review_ranges(workspace, ctx, args)
    identity = "; ".join(f"repository: {repo}; reviewed: {base}...{head}"
                         for repo, (base, head, _) in ranges.items())
    declaration = f"reviewer: {reviewer}; {identity}"
    if (_dev_closed(row, ctx) or "verdict:" in row.progress) and used >= maximum:
        raise ValueError(f"{row.task_id}: review already closed or at maximum {maximum}; "
                         "never start a round past its maximum (review step 5)")
    if previous and "verdict:" not in row.progress:
        if declaration in row.progress:
            return ctx, row, row.progress
        raise ValueError(f"{row.task_id}: round {used} already started with another reviewer or head")
    receipts = getattr(args, "reconcile", None)
    if receipts and (previous or used != 1 or maximum != 1 or "verdict:" in row.progress):
        raise ValueError("reconciliation only restores a missing one-of-one declaration")
    if used >= maximum and not receipts:
        raise ValueError(f"{row.task_id}: review at maximum {maximum}; no further round")
    if _dev_closed(row, ctx):
        raise ValueError(f"{row.task_id}: review already accepted")
    board = _dev_board(ctx)
    if receipts:
        _dev_review_reconcile(workspace, ctx, row, board, ranges, reviewer, receipts)
    authors = _dev_review_author_evidence(workspace, ctx, row, ranges, board)
    if reviewer in authors:
        raise ValueError(f"{row.task_id}: reviewer {reviewer} wrote covered code; "
                         "select an independent session (review, Who)")
    if previous and previous[1] == reviewer:
        raise ValueError("each review round needs a fresh reviewer session")
    for item in _dev_comments(ctx, board):
        body = item.get("body") or ""
        # A completed round consumes the reviewer session across this plan,
        # not just the current review row. Keep the open-round retry above.
        verdict = re.search(rf"(?m)^<!-- otto:plan:{ctx.number}:review:({_DEV_REVIEW.pattern}):"
                            r"round:\d+:verdict -->$", body)
        if verdict:
            message = _dev_parse_message(workspace, body)
            if message.from_session == reviewer:
                if verdict[1] == row.task_id:
                    raise ValueError("this reviewer already reviewed a round of this row")
                raise ValueError(f"this reviewer already reviewed a round of {verdict[1]}; "
                                 "each review round needs a fresh reviewer session")
    number = used if receipts else used + 1
    progress = f"rounds used: {number} of {maximum}; {declaration}"
    if len(progress) > 600:
        raise ValueError("review declaration exceeds Progress cell limit; record a bounded review")
    return ctx, row, progress


def _dev_review_start_guard(workspace, args):
    _dev_review_start_state(workspace, args)
    return []


def _dev_review_start_effects(workspace, args):
    from otto.effects import update_table_row

    ctx, row, progress = _dev_review_start_state(workspace, args)
    return (update_table_row(workspace.root, ctx.path / "tasks.md", _DEV_TASK_HEADER,
                             row.task_id, {"Progress": progress}, task_id=True),)


def _dev_verdict_document(workspace, document):
    message = _dev_parse_message(workspace, document)
    verdict = re.match(r"\s*(ACCEPT|HOLD)\b", message.body)
    if not verdict or message.message_type != verdict[1]:
        raise ValueError("review verdict must state ACCEPT or HOLD (review, The reviewer brief)")
    # Findings use the existing task-card fields, in a numbered Markdown
    # heading/list item, with one named value per line. No new workflow state.
    body = message.body
    headings = list(re.finditer(
        r"(?mi)^(?:#{2,6}\s+(?:Finding\s+)?|(?:Finding\s+)?)(\d+)(?:[.)]\s*|:\s*)[^\n]*$",
        body))
    findings = []
    fields = _DEV_FORMATS["verdict"]
    for index, heading in enumerate(headings):
        if int(heading[1]) != index + 1:
            raise ValueError("review findings must be numbered consecutively from 1")
        chunk = body[heading.end():headings[index + 1].start() if index + 1 < len(headings)
                     else len(body)]
        values = {}
        for field in fields:
            pattern = (r"(?mi)^\s*(?:[-*]\s+)?(?:\*\*)?" + re.escape(field)
                       + r":(?:\*\*)?\s*([^\r\n]+)")
            found = re.findall(pattern, chunk)
            if len(found) != 1 or not found[0].strip():
                raise ValueError(f"finding {index + 1}: missing or duplicate {field}")
            value = found[0].strip()
            if "|" in value:
                raise ValueError(f"finding {index + 1}: {field} must fit a task table cell")
            values[field] = value
        if values["route"] not in {"N", "X", "S", "T"}:
            raise ValueError(f"finding {index + 1}: invalid route")
        if values["blocking"].casefold() not in {"yes", "no", "blocking", "nonblocking",
                                                "non-blocking", "true", "false"}:
            raise ValueError(f"finding {index + 1}: state blocking or nonblocking")
        findings.append(values)
    if (verdict[1] == "HOLD") != bool(findings):
        raise ValueError("HOLD needs numbered finding cards; ACCEPT must not introduce findings")
    return message, verdict[1], tuple(findings)


def _dev_document_file(filename):
    path = Path(filename)
    if path.is_symlink() or not path.is_file():
        raise ValueError("submit requires a regular document file")
    return path.read_text(encoding="utf-8").rstrip("\n")


def _dev_review_by_hand(ctx, row):
    """A carried review row's hand-recorded round and its ACCEPT receipt (_DEV_REVIEW_BY_HAND), or
    None for any other row. The receipt must exist and say ACCEPT."""
    hand = _DEV_REVIEW_BY_HAND.match(row.progress)
    used = _DEV_USED.search(row.progress)
    matching_used = bool(
        hand and used and row.progress.startswith("[x]")
        and row.progress[:used.start()].rstrip().endswith(";")
        and used.end() == len(row.progress.rstrip())
        and tuple(map(int, used.groups())) == (int(hand[1]), int(hand[2])))
    if (not hand
            or not (re.match(r"R\d+-\d+-", row.task_id)
                    or re.fullmatch(r"RS\d+", row.task_id))
            or not _DEV_REVIEW.fullmatch(row.task_id)
            or (used and not matching_used)
            or int(hand[1]) > int(hand[2]) or int(hand[2]) != _dev_maximum(row)):
        return None
    item, receipt = _dev_issue_comment(ctx, hand[3])
    body = (item.get("body") or "").replace("\r\n", "\n").strip()
    if not re.search(r"\bACCEPT\b", body):
        raise ValueError(f"{row.task_id}: receipt {receipt} does not record an ACCEPT")
    progress = (row.progress if matching_used else
                f"[x] Round {hand[1]}/{hand[2]}; verdict: ACCEPT {receipt}")
    return progress, body


def _dev_review_by_hand_state(workspace, args):
    """Close a carried review row on the ACCEPT receipt its hand-written Progress links, or None."""
    ctx = _dev_context(workspace, args)
    card = getattr(args, "row", None) or getattr(args, "card", None)
    row = _dev_task_row(ctx, card) if card else None
    hand = _dev_review_by_hand(ctx, row) if row else None
    if hand is None:
        return None
    progress, body = hand
    if args.as_role != "manager":
        raise ValueError(f"{card}: a round recorded by hand closes through the plan's manager")
    _dev_require_role(workspace, ctx, "manager", args.session)
    if _dev_document_file(args.file).strip() != body:
        raise ValueError(f"{card}: the file must be the text of the ACCEPT receipt "
                         f"{progress.rsplit(' ', 1)[1]} its Progress links")
    if _dev_closed(row, ctx) and row.progress != progress:
        raise ValueError(f"{card}: already closed ({row.progress[:120]})")
    return ctx, row, progress


def _dev_dispatcher_relay(workspace, ctx, board, message, reviewer):
    """Whether a verdict post is the lane dispatcher's relay of the recorded reviewer's verdict.
    A ChatGPT reviewer chat cannot post: on the orchestrator's REQUEST the dispatcher opens it and
    relays its verdict, which the orchestrator records (dispatcher.md; Plan 121 R, #2691 7510052992).
    The relay must name the recorded reviewer, and this plan's board must hold the orchestrator's
    REQUEST to the dispatcher naming that reviewer. The dispatcher posts under its own run, so the
    REQUEST, not the run line, ties the relay to this round. False for any other sender."""
    dispatcher = _dev_role_ids(workspace, ctx, "dispatcher")
    if (message.from_session not in dispatcher
            or message.from_role not in {"dispatcher", "deployer", message.from_session}):
        return False
    named = re.compile(rf"(?<![\w-]){re.escape(reviewer)}(?![\w-])")
    if not named.search(message.body):
        raise ValueError(f"a dispatcher's relayed verdict must name the recorded reviewer {reviewer}")
    orchestrator = _dev_role_ids(workspace, ctx, "orchestrator")
    for item in _dev_comments(ctx, board):
        try:
            request = _dev_parse_message(workspace, item.get("body") or "")
        except ValueError:
            continue
        if (request.message_type == "REQUEST" and request.from_session in orchestrator
                and message.from_session in {request.to_role, request.to_session}
                and named.search(request.body)):
            return True
    raise ValueError(f"a dispatcher's relayed verdict needs the orchestrator's REQUEST to "
                     f"{message.from_session} naming reviewer {reviewer} on this plan's board")


_dev_deployer_relay = _dev_dispatcher_relay


def _dev_recorded_finding_disposition(row, number, link):
    """Whether a manager's finding row explicitly links this numbered card in this verdict."""
    return bool(link and f"[review finding {number}]({link})" in row.outcome)


def _dev_finding_rescoped(ctx, existing):
    """Whether an existing finding row records the ruling that changed its card after the
    review: `rescoped by <comment URL>` in its Outcome cell, naming a RULING or DECISION on this
    repository from the recorded Lead or orchestrator. False for any other row; a dangling
    citation, or a comment that is no such ruling, refuses."""
    hit = _DEV_RESCOPED.search(existing.outcome) if existing else None
    if not hit:
        return False
    item, receipt = _dev_issue_comment(ctx, hit[1])
    try:
        ruling = _dev_parse_message(ctx.workspace, (item.get("body") or "").strip())
        authorities = (_dev_release_leads(ctx.workspace, ctx.release)
                       | _dev_role_ids(ctx.workspace, ctx, "orchestrator"))
        recorded = (ruling.message_type in {"RULING", "DECISION"}
                    and bool({ruling.from_session, ruling.from_role} & authorities))
    except ValueError:
        recorded = False
    if not recorded:
        raise ValueError(f"{existing.task_id}: `rescoped by {receipt}` is not a RULING or "
                         "DECISION from the recorded Lead or orchestrator")
    return True


def _dev_finding_reconciled(ctx, existing, finding, outcome, disposition):
    """Whether an existing finding row may stand for the reviewer's card when a verdict is
    replayed or checked, and so is kept exactly as it is: its card is the reviewer's; or, with the
    reviewer's route, it is the manager's linked `disposition`; or its Outcome cell records the
    ruling that rescoped it, route included."""
    if _dev_finding_rescoped(ctx, existing):
        return True
    if existing.route != finding["route"]:
        return False
    return bool(disposition) or (
        (existing.outcome, existing.depends_on, existing.scope, existing.proof) == (
            outcome, finding["depends on"], finding["scope"], finding["focused proof"]))


def _dev_review_verdict_state(workspace, args):
    ctx = _dev_context(workspace, args)
    card = getattr(args, "row", None) or getattr(args, "card", None)
    if not card:
        raise ValueError("verdict requires --row or a review row argument")
    row, used, maximum = _dev_review_row(ctx, card)
    started = _DEV_REVIEW_STARTED.search(row.progress)
    if not started or used < 1:
        raise ValueError(f"{card}: review start must record the reviewer and reviewed head first")
    reviewer = started[1]
    actor_role = args.as_role
    if actor_role == "manager":
        _dev_require_role(workspace, ctx, "manager", args.session)
    elif actor_role != "reviewer" or args.session != reviewer:
        raise ValueError("session is not recorded for this review round")
    document = _dev_document_file(args.file)
    message, verdict, findings = _dev_verdict_document(workspace, document)
    board = _dev_board(ctx)
    relayed = _dev_dispatcher_relay(workspace, ctx, board, message, reviewer)
    if not relayed and message.run != _dev_board_run(workspace, board):
        raise ValueError("verdict is for a different run")
    if not relayed and (message.from_session != reviewer
                        or message.from_role not in {"reviewer", reviewer}):
        raise ValueError("verdict must name the recorded reviewer; manager may relay verbatim "
                         "the reviewer's own post or the lane dispatcher's relay of it")
    reviewed = re.findall(r"\breviewed: [0-9a-f]{40}\.\.\.([0-9a-f]{40})", row.progress)
    if any(not re.search(rf"(?<![0-9a-f]){head}(?![0-9a-f])", message.body) for head in reviewed):
        raise ValueError("verdict must identify every exact reviewed head")
    marker = f"<!-- otto:plan:{ctx.number}:review:{card}:round:{used}:verdict -->"
    current = re.search(r"\bverdict: (ACCEPT|HOLD) ([^\s;,)<]+)", row.progress)
    if current and current[1] != verdict:
        raise ValueError("review already has a different verdict")
    if _dev_closed(row, ctx) and not current:
        raise ValueError("review already closed without this recorded verdict")
    prior = re.search(r"\bfindings: ([A-Za-z0-9.,-]+)", row.progress)
    if prior:
        ids = _dev_parse_finding_ids(prior[1])
    elif card == "R":
        ids = [f"R{used}.{n}" for n in range(1, len(findings) + 1)]
    else:
        existing = [int(other.task_id.rsplit(".", 1)[1]) for other in ctx.rows
                    if re.fullmatch(re.escape(card) + r"\.\d+", other.task_id)]
        offset = max(existing, default=0)
        ids = [f"{card}.{offset + n}" for n in range(1, len(findings) + 1)]
    if len(ids) != len(findings):
        raise ValueError("recorded verdict finding IDs differ from submitted document")
    from graphlib import CycleError, TopologicalSorter

    finding_ids = set(ids)
    known = {other.task_id for other in ctx.rows} | finding_ids
    by_id = {other.task_id: other for other in ctx.rows}
    recorded_link = current[2] if current and used == maximum else None
    graph = TopologicalSorter()
    for number, (identity, finding) in enumerate(zip(ids, findings), 1):
        existing = by_id.get(identity)
        recorded = (existing and _dev_recorded_finding_disposition(
            existing, number, recorded_link))
        # A linked manager disposition at the round limit, or a row a recorded ruling rescoped,
        # supersedes the reviewer's card; its recorded row IDs are what the re-file must validate.
        source_depends = (existing.depends_on
                          if recorded or _dev_finding_rescoped(ctx, existing)
                          else finding["depends on"])
        # Reviewer cards refer to one another by document number, not their generated row ids.
        depends_on = re.sub(
            r"\bFinding\s+(\d+)\b",
            lambda match: (ids[int(match[1]) - 1]
                           if 1 <= int(match[1]) <= len(ids) else match[0]),
            source_depends.replace("\x60", ""))
        # A stop ending the field's sentence ("…, PC-1.", Plan 121 R) is not part of the id (#3516).
        dependencies = [dep.rstrip(".,;:") for dep in re.split(r"[\s,;]+", depends_on)]
        if depends_on.rstrip(".,;:").casefold() in {"—", "-", "none"}:
            graph.add(identity)
        else:
            if any(dep not in known or dep in {card, identity}
                   for dep in dependencies if dep):
                raise ValueError(f"{identity}: finding has unknown or circular review dependency")
            graph.add(identity, *(dep for dep in dependencies if dep in finding_ids))
    # Validate the whole batch before the verdict guard can allow any effect.
    # Only the submitted finding IDs are vertices; existing dependencies
    # retain their original validation, and forward references stay legal.
    try:
        graph.prepare()
    except CycleError as exc:
        raise ValueError("finding cards have a circular review dependency: "
                         + " -> ".join(exc.args[1])) from exc
    return ctx, row, used, maximum, board, document, verdict, findings, ids, marker


def _dev_verdict_record(workspace, state, link):
    ctx, row, used, maximum, _, _, verdict, findings, ids, _ = state
    lines = ctx.tasks.splitlines(keepends=True)
    by_id = {other.task_id: other for other in ctx.rows}
    current = re.search(r"\bverdict: (ACCEPT|HOLD) ([^\s;,)<]+)", row.progress)
    recorded_link = current[2] if current and used == maximum else None
    new_rows = []
    blocking_open = []
    for number, (identity, finding) in enumerate(zip(ids, findings), 1):
        blocking = finding["blocking"].casefold() in {"yes", "blocking", "true"}
        outcome = finding["outcome"] + (" (blocking)" if blocking else " (nonblocking)")
        existing = by_id.get(identity)
        recorded = bool(existing and _dev_recorded_finding_disposition(
            existing, number, recorded_link))
        if existing:
            if not _dev_finding_reconciled(ctx, existing, finding, outcome, recorded):
                raise ValueError(f"finding {identity} already exists with different card fields; "
                                 f"{_DEV_RESCOPED_HINT}`{_DEV_RESCOPED_FORM}`")
        else:
            new_rows.append("| " + " | ".join((
                f"{identity} {outcome}", finding["route"], finding["depends on"],
                finding["scope"], finding["focused proof"], "[ ]")) + " |\n")
        if blocking and (not existing or not _dev_closed(existing, ctx)):
            blocking_open.append(identity)
    close = verdict == "ACCEPT" or (used == maximum and not blocking_open)
    prefix = "[x] " if close else ""
    started = re.sub(r"^(?:\[x\]\s+)?", "", row.progress)
    started = started.split("; verdict:", 1)[0]
    progress = f"{prefix}{started}; verdict: {verdict} {link}"
    if ids:
        full = f"{progress}; findings: {_dev_format_finding_ids(ids)}"
        progress = (full if len(full) <= 600
                    else f"{progress}; findings: {_dev_format_finding_ids(ids, compact=True)}")
    if len(progress) > 600:
        raise ValueError("review Progress exceeds the documented cell limit")
    old_line = lines[row.line - 1]
    parts = old_line.rstrip("\r\n").split("|")
    if len(parts) != len(_DEV_TASK_HEADER) + 2:
        raise ValueError("review row is not a canonical task table row")
    raw = parts[-2]
    parts[-2] = raw[:len(raw) - len(raw.lstrip())] + progress + raw[len(raw.rstrip()):]
    lines[row.line - 1] = "|".join(parts) + old_line[len(old_line.rstrip("\r\n")):]
    if new_rows:
        lines[row.line:row.line] = new_rows
    return "".join(lines)


def _dev_marked_link(ctx, board, marker):
    hits = [item for item in _dev_comments(ctx, board)
            if marker in (item.get("body") or "").splitlines()]
    if len(hits) > 1:
        raise ValueError("duplicate review/board marker")
    return _dev_message_link(ctx, board, hits[0]) if hits else None


def _dev_shared_verdict_state(workspace, args):
    """Close R on the already-posted final RS round that explicitly covered both rows."""
    source_id = getattr(args, "shared_row", None)
    if not source_id:
        return None
    from types import SimpleNamespace

    ctx = _dev_context(workspace, args)
    target, target_used, target_maximum = _dev_review_row(ctx, args.card)
    source, source_used, source_maximum = _dev_review_row(ctx, source_id)
    combined = re.search(rf"\bcombined\b[^.;|]*\b{re.escape(source_id)}\b",
                         target.outcome, re.I)
    if (target.task_id != "R" or not re.fullmatch(r"RS\d+", source_id)
            or source not in _dev_dependencies(ctx, target) or not combined):
        raise ValueError("shared verdict closure requires R and its declared combined RS dependency")
    if not _dev_closed(source, ctx):
        raise ValueError(f"{source_id}: close the source combined review before R")
    if not _dev_closed(target, ctx) and (
            source_used != source_maximum or target_maximum != source_maximum
            or target_used + 1 != source_used):
        raise ValueError("R and its shared source must be adjacent rounds at the same round limit")
    source_values = vars(args).copy()
    source_values.update(card=source_id, row=None, shared_row=None)
    state = _dev_review_verdict_state(workspace, SimpleNamespace(**source_values))
    marker = state[-1]
    link = _dev_marked_link(ctx, state[4], marker)
    if not link:
        raise ValueError(f"{source_id}: the combined verdict is not posted on this plan's board")
    _dev_verified_review_record(workspace, ctx, state[4], source)
    progress = source.progress
    if not _DEV_REVIEW_RECORD.fullmatch(progress)[5]:
        raise ValueError("shared verdict closure needs the source finding IDs for completion verification")
    if _dev_closed(target, ctx) and target.progress != progress:
        raise ValueError(f"{target.task_id}: already closed on a different review record")
    return ctx, target, progress


def _dev_review_verdict_guard(workspace, args):
    if _dev_shared_verdict_state(workspace, args):
        return []
    if _dev_review_by_hand_state(workspace, args):
        return []
    state = _dev_review_verdict_state(workspace, args)
    # Validate row insertion even when the actual comment URL is not known
    # yet, so a bad finding cannot create a post before its record refuses.
    _dev_verdict_record(workspace, state, "https://github.com/example/example/issues/1#issuecomment-1")
    return []


def _dev_review_verdict_effects(workspace, args):
    from otto.effects import record_from_template, update_table_row
    from otto.transitions import Effect

    hand = _dev_review_by_hand_state(workspace, args)
    if hand:
        ctx, row, progress = hand
        return (update_table_row(workspace.root, ctx.path / "tasks.md", _DEV_TASK_HEADER,
                                 row.task_id, {"Progress": progress}, task_id=True),)
    shared = _dev_shared_verdict_state(workspace, args)
    if shared:
        ctx, row, progress = shared
        return (update_table_row(workspace.root, ctx.path / "tasks.md", _DEV_TASK_HEADER,
                                 row.task_id, {"Progress": progress}, task_id=True),)
    state = _dev_review_verdict_state(workspace, args)
    ctx, row, _, _, board, document, _, _, _, marker = state
    target = ctx.path / "tasks.md"
    post = _dev_comment(ctx, board, document, marker)

    def desired(link):
        return _dev_verdict_record(workspace, state, link)

    def needed():
        link = _dev_marked_link(ctx, board, marker)
        if not link:
            # Preflight candidate against the actual row shape; use a
            # placeholder only in memory, never publish a fabricated link.
            desired("https://github.com/example/example/issues/1#issuecomment-1")
            return True
        return _dev_read(workspace, target) != desired(link)

    def apply():
        link = _dev_marked_link(ctx, board, marker)
        if not link:
            raise ValueError("verdict post is not confirmed; inspect board before retry")
        return record_from_template(workspace.root, target, desired(link),
                                    previous=ctx.tasks).apply()

    return (post, Effect(f"record verdict and finding rows in {target}", "change", needed, apply))


def _dev_submit_state(workspace, args):
    ctx = _dev_context(workspace, args)
    board = _dev_board(ctx)
    document = _dev_document_file(args.file)
    message = _dev_parse_message(workspace, document)
    if message.run != _dev_board_run(workspace, board):
        raise ValueError("document is addressed to a different run")
    if message.from_session != args.session:
        raise ValueError("document sender does not match --session")
    role = args.as_role
    if message.from_role not in {role, args.session}:
        raise ValueError("document sender role differs from the recorded role")
    if role == "worker":
        if not args.card:
            raise ValueError("worker submission requires --card and its recorded holder")
        row = _dev_task_row(ctx, args.card)
        holder = _DEV_HOLDER.search(row.progress)
        if _dev_is_38_continuation(ctx, row):
            _dev_38_main_holder(ctx, row)
        # An unclaimed card has no holder to match (close accepts it too).
        if ((holder[1] != args.session if holder else _dev_is_38_continuation(ctx, row))
                or _dev_closed(row, ctx)):
            raise ValueError("session is not the card's recorded open holder")
    elif role == "reviewer":
        if not args.row:
            raise ValueError("reviewer submission requires --row")
        row, _, _ = _dev_review_row(ctx, args.row)
        started = _DEV_REVIEW_STARTED.search(row.progress)
        if not started or started[1] != args.session:
            raise ValueError("session is not the recorded reviewer")
    else:
        _dev_require_role(workspace, ctx, role, args.session)
    format_name = args.format.lower()
    if format_name == "ready-proof":
        if role != "worker":
            raise ValueError("READY-PROOF is the task holder's format")
        _, proof = _dev_ready_document(workspace, document)
        if proof[2].startswith("proof/"):
            _dev_scratch_proof(ctx, board, row, message, proof)
        elif not _dev_names_task_branch(ctx, row, proof[2]):
            raise ValueError("READY-PROOF names a different card")
        _dev_branch(ctx, proof[1])
    else:
        import json

        template = json.loads(_dev_read(workspace, Path(_DEV_SUBMIT_TEMPLATE)))
        declaration = template["formats"].get(format_name)
        if declaration is None:
            names = ", ".join(sorted((*template["formats"], "ready-proof", "verdict")))
            raise ValueError(f"unknown submit format {format_name!r}; declared formats: {names}")
        if message.message_type not in declaration["types"]:
            raise ValueError(f"{format_name}: document type differs from declared format "
                             f"({', '.join(declaration['types'])})")
        for label in declaration["fields"]:
            field = template["fields"][label]
            if (role not in field.get("roles", (role,))
                    or message.message_type not in field.get("types", (message.message_type,))):
                continue
            # Match one actual nonempty field line, not a mention in another
            # value. Horizontal whitespace cannot consume a following field.
            pattern = (r"(?mi)^[ \t]*(?:[-*][ \t]+)?(?:\*\*)?"
                       + re.escape(label) + r"(?:\*\*)?:(?:\*\*)?[ \t]*([^\r\n]*)$")
            values = re.findall(pattern, message.body)
            value = values[0].strip() if len(values) == 1 else ""
            if (not value or re.fullmatch(r"<[^>]+>", value)
                    or ("pattern" in field and not re.fullmatch(field["pattern"], value, re.I))):
                raise ValueError(f"{format_name}: missing, empty, duplicate or invalid {label}; "
                                 f"use {field['example']} ({field['source']})")
    marker = f"<!-- otto:message:{_dev_token(message.message_id, 'message_id')} -->"
    return ctx, board, document, marker


def _dev_submit_guard(workspace, args):
    if args.format == "verdict":
        return _dev_review_verdict_guard(workspace, args)
    _dev_submit_state(workspace, args)
    return []


def _dev_submit_effects(workspace, args):
    if args.format == "verdict":
        return _dev_review_verdict_effects(workspace, args)
    ctx, board, document, marker = _dev_submit_state(workspace, args)
    return (_dev_comment(ctx, board, document, marker),)


def _dev_review_start_args(parser):
    _dev_card_args(parser)
    parser.add_argument("--reviewer", required=True, help="fresh recorded reviewer session")
    parser.add_argument("--reconcile", nargs=3, metavar=("REQUEST", "REVIEW", "BINDING"),
                        help="restore an already counted round from three linked plan comment IDs")
    parser.add_argument("--repository", help="covered owner/repository (default if unique)")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--checkout", help="checkout of the covered repository")
    parser.add_argument("--range", action="append", metavar="REPO=BASE...HEAD=CHECKOUT",
                        help="additional covered repository and exact reviewed range")


def _dev_review_verdict_args(parser):
    _dev_card_args(parser)
    parser.add_argument("file")
    parser.add_argument("--as", dest="as_role", choices=("reviewer", "manager"), required=True)
    parser.add_argument("--shared-row",
                        help="closed RS row whose final combined verdict also covers R")


def _dev_submit_args(parser):
    parser.add_argument("format", type=str.lower,
                        help="ready-proof, verdict, or a format in templates/submit-formats.json")
    parser.add_argument("file")
    parser.add_argument("--plan", required=True)
    parser.add_argument("--session", required=True)
    parser.add_argument("--as", dest="as_role",
                        choices=("worker", "manager", "reviewer", "orchestrator", "lead"),
                        required=True)
    parser.add_argument("--card")
    parser.add_argument("--row")



def _dev_verified_review_record(workspace, ctx, board, row):
    """Reconcile the closed round with its linked verdict, not just its tick."""
    _, used, maximum = _dev_review_row(ctx, row.task_id)
    if used < 1:
        # A waived round has no reviewer record and no reviewed head to reconcile; the citation on
        # the row is the whole evidence. Everything below needs a started round.
        if _dev_review_waived(row):
            return []
        raise ValueError(f"{row.task_id}: review has no started round")
    record = _DEV_REVIEW_RECORD.fullmatch(row.progress)
    if not record:
        raise ValueError(f"{row.task_id}: review start must record the reviewer, "
                         "reviewed identities and linked verdict")
    reviewer, declaration, kind, link, recorded_ids = record.groups()
    if row.task_id == "R" and recorded_ids:
        source_id = recorded_ids.partition(".")[0]
        if re.fullmatch(r"RS\d+", source_id):
            source = _dev_task_row(ctx, source_id)
            source_record = _DEV_REVIEW_RECORD.fullmatch(source.progress)
            combined = re.search(rf"\bcombined\b[^.;|]*\b{re.escape(source_id)}\b",
                                 row.outcome, re.I)
            if (source not in _dev_dependencies(ctx, row) or not combined
                    or not source_record or source_record.groups() != record.groups()):
                raise ValueError("R: shared findings require the same combined review record "
                                 f"on its {source_id} dependency")
            return _dev_verified_review_record(workspace, ctx, board, source)
    _dev_token(reviewer, "reviewer")
    ranges = re.findall(
        r"repository: ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+); "
        r"reviewed: ([0-9a-f]{40})\.\.\.([0-9a-f]{40})", declaration)
    if (not ranges
            or "; ".join(f"repository: {repo}; reviewed: {base}...{head}"
                         for repo, base, head in ranges) != declaration
            or len({repo.casefold() for repo, _, _ in ranges}) != len(ranges)):
        raise ValueError(f"{row.task_id}: plan completion needs exact reviewed repository heads")

    # A plan that changed lanes after its review keeps the verdict on the board it left
    # (`_dev_earlier_boards`); resolve it the same way the dependency path does, so the linked
    # comment, the marker lookup and the run all read that carrier board.
    item, board = _dev_verdict_post(ctx, board, link)
    message, verdict, findings = _dev_verdict_document(workspace, item.get("body") or "")
    run = _dev_board_run(workspace, board)
    marker = f"<!-- otto:plan:{ctx.number}:review:{row.task_id}:round:{used}:verdict -->"
    if (verdict != kind or message.run != run
            or message.from_session != reviewer
            or message.from_role not in {"reviewer", reviewer}
            or marker not in message.body.splitlines()
            or _dev_marked_link(ctx, board, marker) != _dev_message_link(ctx, board, item)):
        raise ValueError(f"{row.task_id}: linked verdict differs from the recorded review round "
                         "or reviewer")
    # Use the same exact-head contract as review verdict submission; the
    # declared repository/head pairs are also required in the landing PR.
    if any(not re.search(rf"(?<![0-9a-f]){head}(?![0-9a-f])", message.body)
           for _, _, head in ranges):
        raise ValueError(f"{row.task_id}: verdict must identify every exact reviewed head")
    if verdict == "HOLD" and used != maximum:
        raise ValueError(f"{row.task_id}: HOLD can close only at the round limit")

    # Final-review IDs are round-qualified. Review-stop IDs accumulate across
    # rounds; recover the offset from prior marked verdicts, not editable rows.
    offset = 0
    ids = _dev_parse_finding_ids(recorded_ids)
    if row.task_id != "R" and findings:
        for earlier in range(1, used):
            prior_marker = (
                f"<!-- otto:plan:{ctx.number}:review:{row.task_id}:round:{earlier}:verdict -->")
            prior_link = _dev_marked_link(ctx, board, prior_marker)
            if not prior_link:
                # Legacy combined RS1/R round 1 was marked under R, not RS1. IDs beginning at
                # RS1.1 with no other RS1 finding rows prove a zero RS1 offset; a nonzero
                # offset still requires every earlier verdict and its finding count.
                finding_rows = [other.task_id for other in ctx.rows
                                if re.fullmatch(re.escape(row.task_id) + r"\.\d+", other.task_id)]
                if ids and ids[0] == f"{row.task_id}.1" and set(finding_rows) <= set(ids):
                    continue
                raise ValueError(f"{row.task_id}: missing earlier review verdict for finding IDs")
            prior = _dev_linked_comment(ctx, board, prior_link)
            prior_message, prior_kind, prior_findings = _dev_verdict_document(
                workspace, prior.get("body") or "")
            if prior_kind != "HOLD" or prior_message.run != run:
                raise ValueError(f"{row.task_id}: invalid earlier review verdict for finding IDs")
            offset += len(prior_findings)
    prefix = f"R{used}" if row.task_id == "R" else row.task_id
    expected_ids = [f"{prefix}.{offset + n}" for n in range(1, len(findings) + 1)]
    if ids != expected_ids:
        raise ValueError(f"{row.task_id}: recorded finding IDs differ from the linked verdict")

    for number, (identity, finding) in enumerate(zip(ids, findings), 1):
        blocking = finding["blocking"].casefold() in {"yes", "blocking", "true"}
        outcome = finding["outcome"] + (" (blocking)" if blocking else " (nonblocking)")
        for existing in _dev_finding_rows(ctx, identity):
            recorded = (used == maximum and _dev_recorded_finding_disposition(
                existing, number, link))
            if not _dev_finding_reconciled(ctx, existing, finding, outcome, recorded):
                raise ValueError(f"{existing.task_id}: finding card fields differ from the linked verdict; "
                                 f"{_DEV_RESCOPED_HINT}`{_DEV_RESCOPED_FORM}`")
            if not _dev_closed(existing, ctx):
                raise ValueError(f"{existing.task_id}: finding needs a merged or declined disposition")
    return [(repository, head) for repository, _, head in ranges]


def _dev_finding_rows(ctx, identity):
    """The card(s) standing for a final-review finding identity.

    A bare row keeps the exact-one contract. When a Lead ruling splits a multi-repository finding
    into `<identity>-<suffix>` rows (e.g. `R1.1-runtime`, `R1.1-agent`) with no bare row left,
    return all split parts so each must still satisfy reconciliation (`rescoped by <ruling>`) and
    closure.
    """
    if any(row.task_id == identity for row in ctx.rows):
        return [_dev_task_row(ctx, identity)]
    parts = [row for row in ctx.rows
             if re.fullmatch(re.escape(identity) + r"-[A-Za-z0-9._-]+", row.task_id)]
    if not parts:
        raise ValueError(f"expected exactly one card {identity!r}")
    if len({row.task_id for row in parts}) != len(parts):
        raise ValueError(f"duplicate split finding cards for {identity!r}")
    return parts


def _dev_release_cut(workspace, ctx, repository):
    """The recorded Cut at of release/<N>/main in `repository`, or None.

    Read from the release record's Branches table; an uncut, unrecorded or
    ambiguous release branch has none.
    """
    import release_carry

    text = release_carry.open_pages(workspace.root).get(ctx.release)
    if text is None:
        return None
    _, rows, _ = _dev_release_branch_rows(text)
    owner = ctx.repository.split("/")[0]
    cuts = [cells[3] for _, cells in rows
            if cells[2] == "release" and cells[1].strip(chr(96)) == f"release/{ctx.release}/main"
            and (ctx.repository if cells[0] == "astrid-dev"
                 else f"{owner}/{cells[0]}").casefold() == repository]
    if len(cuts) != 1 or not _DEV_SHA.fullmatch(cuts[0]):
        return None
    return cuts[0]


def _dev_cut_contains(workspace, ctx, repository, merge):
    """A plan PR merged into main before its release branch was cut has landed.

    The release record's Cut at for release/<N>/main must contain the merge
    commit; an uncut or unrecorded release branch never qualifies.
    """
    if not isinstance(merge, str) or not _DEV_SHA.fullmatch(merge):
        return False
    cut = _dev_release_cut(workspace, ctx, repository)
    if cut is None:
        return False
    comparison = _dev_api("GET", f"/repos/{repository}/compare/{merge}...{cut}?per_page=1")
    return isinstance(comparison, dict) and comparison.get("status") in {"ahead", "identical"}


def _dev_plan_merged_into_release(ctx, repository, merge, plan_tip):
    """`merge` is the plan branch merged into release/<N>/main.

    It is on that release branch and has the recorded plan branch's tip as a
    parent. Any other commit ahead of the plan branch does not qualify.
    """
    release_tip = _dev_remote_tip(repository, f"release/{ctx.release}/main")
    if not release_tip or not _dev_dependency_ancestor(repository, merge, release_tip):
        return False
    commit = _dev_api("GET", f"/repos/{repository}/commits/{merge}")
    parents = commit.get("parents") if isinstance(commit, dict) else None
    return isinstance(parents, list) and any(
        isinstance(parent, dict) and parent.get("sha") == plan_tip for parent in parents)


def _dev_plan_landing(ctx, repository, branch):
    """The landing branch a plan PR in `repository` must name.

    agent/shared/pipeline.md: pull requests go only into designated landing
    branches — `release/<N>/main` in a product repository with release branches,
    and `main` in astrid-dev, which holds the plan records. A plan whose
    recorded branch is not a release branch (a standalone `project/<slug>` plan)
    lands on `main` too. The release record's astrid-dev `release/<N>/main` rows
    reserve names only, so they never receive a plan PR.
    """
    if not branch.startswith("release/") or repository.casefold() == ctx.repository.casefold():
        return "main"
    return f"release/{ctx.release}/main"


def _dev_plan_contained_in(repository, branch, sources):
    """The plan's recorded work already sits on `branch`, so no plan PR exists.

    A repository whose plan branch was merged straight into a landing branch
    records no plan PR: its recorded plan tip, and every earlier recorded source,
    must be an ancestor of that branch. Returns the branch tip. Used for a product
    repository's `release/<N>/main` and for a Dev-only plan's records branch `main`.
    """
    tip = _dev_remote_tip(repository, branch)
    if not tip:
        raise ValueError(f"{repository}: no {branch} holds the plan's work")
    for sha, description in sources.items():
        if not _dev_dependency_ancestor(repository, sha, tip):
            raise ValueError(f"{repository}: {description} {sha} is not on {branch}")
    return tip


# A closed row with no product commit of its own: `proof-only` work whose receipt the board
# accepted and whose `READY-PROOF` it recorded. Nothing lands on a branch, so it names no source.
_DEV_PROOF_ONLY_RECEIPT = re.compile(r"\bproof-only\b")
_DEV_ACCEPTED_RECEIPT = re.compile(r"\baccepted receipt https?://\S+")
# A row's own `READY-PROOF`, distinct from the full multi-line proof parse (`_DEV_READY_PROOF`
# above): this only needs to see that the field is present, so it never rebinds that symbol. The
# documented closed line is `(READY-PROOF <link or none>)` (`close-task.md#the-closed-line`), so
# `none` is a value and not a missing field: `task close <plan> <card> --receipt <url>` with
# `--ready-proof` omitted writes `READY-PROOF none`, and reading that as a bare claim refused the
# plan completion of every proof-only row closed that way (#4076/8284524176).
_DEV_PROOF_ONLY_READY_PROOF = re.compile(r"\bREADY-PROOF (?:https?://\S+|none)\b")


def _dev_proof_only_row(progress):
    """Whether a closed row is a proof-only receipt: it says `proof-only`, names the board's
    `accepted receipt <url>`, and carries its `READY-PROOF` field — a link, or the documented
    `none` when the accepted receipt is the only proof. Such a row lands no source; a bare
    `proof-only` claim, with no accepted receipt or no `READY-PROOF` field at all, still needs
    the usual closed task merge."""
    return bool(_DEV_PROOF_ONLY_RECEIPT.search(progress)
                and _DEV_ACCEPTED_RECEIPT.search(progress)
                and _DEV_PROOF_ONLY_READY_PROOF.search(progress))


def _dev_complete_state(workspace, args):
    # `plan complete` is a transition, so it does not take the read-only fast path
    # (`_dev_reads_once` + `_dev_concurrently`) that `task ready` uses. Its per-row landing
    # lookup then sent one `gh` process per closed task, in series; a plan with dozens of rows
    # (Plan 128 has ~29) exceeded the caller's timeout with no partial output (#RM#1/8127446920).
    with _dev_reads_once():
        return _dev_complete_verify(workspace, args)


def _dev_complete_verify(workspace, args):
    ctx = _dev_context(workspace, args)
    if ctx.fields["Status"] not in {"active", "done"}:
        raise ValueError("plan complete requires an active or already completed plan")
    # A row the plan's own record carries to a later release ("Release 18 (who, when) — ...") is
    # not open in this one: the plan is complete for this release when only such rows remain
    # (Lead rule #2795/7508572647). The same carried-row shape `task ready` reads as WAITING.
    def carried(row):
        found = re.match(r"Release (\d+) \(", row.progress)
        return bool(found and int(found[1]) > int(ctx.release)
                    and (_DEV_CARRIED_OPEN.fullmatch(row.progress) or _DEV_CARRIED_NOTE.fullmatch(row.progress)))

    # A card the plan's own board shows closed is closed, whether or not its tick has reached this
    # checkout's tasks.md: `task close` and `task accept` record the close on the board, and the
    # records PR that ticks the row lands whenever it lands.
    closures = _dev_plan_closures(ctx)
    open_rows = [row.task_id for row in ctx.rows
                 if not _dev_closed(row, ctx) and not carried(row) and row.task_id not in closures]
    if not ctx.rows or open_rows:
        raise ValueError(f"plan has unclosed rows: {', '.join(open_rows) or 'no task rows'}")
    board = _dev_board(ctx, allow_closed=True)
    pairs = _dev_branch_pairs(ctx)
    records = ctx.repository.casefold()
    required = {repository: {} for repository in pairs}

    def require_source(repository, sha, description):
        repository = repository.casefold()
        # A closed row may name the records repository (astrid-dev) directly: it lands its records
        # on `main` and records no plan branch in `Plans and order` (`releases/<N>.md`: "astrid-dev
        # records land on `main`"), so `pairs` lists only the plan's product repositories. Collect
        # its source under its own key instead of refusing it; it is verified on `main` below.
        if repository not in required:
            if repository != records:
                raise ValueError(f"{description}: no recorded plan branch for {repository}")
            required[repository] = {}
        required[repository].setdefault(sha, description)

    # Start every closed task's landing lookup together, then read each result in order below,
    # so a row the loop never reaches is never awaited (#RM#1/8127446920).
    pending_merges = []
    for row in ctx.rows:
        if _DEV_REVIEW.fullmatch(row.task_id) or row.progress.startswith("declined: "):
            continue
        match = re.search(r"\bmerged ([0-9a-f]{40})\b", row.progress)
        if match:
            pending_merges.append((row, match[1]))
    merge_lookup = {}
    for (row, _sha), outcome in zip(pending_merges, _dev_concurrently(
            lambda item: _dev_merge_repository(ctx, item[1], row=item[0]), pending_merges)):
        merge_lookup[row.task_id] = outcome

    for raw in ctx.rows:
        # A row the plan's record carries to a later release is not open in this one (see
        # `open_rows` above), so it has no close of its own to verify here either: `plan complete 86`
        # refused its carried `TF-0` at the check below (#5476/8281489728).
        if carried(raw):
            continue
        row = _dev_board_closed_row(ctx, raw, closures) or raw
        if not _DEV_REVIEW.fullmatch(row.task_id):
            if _dev_is_38_continuation(ctx, row):
                _dev_dependency_merge(ctx, row, board, _dev_board_run(workspace, board))
            if row.progress.startswith("declined: "):
                continue
            # A blocking review finding whose fix repairs only this plan's own records has no
            # product merge; `_dev_dependency_record_correction` verifies its record-only PR.
            # In a multi-repository plan the review record may name only product repositories,
            # so such a finding still lands on the records repository and must satisfy
            # `require_source` there: record it, don't just skip the row.
            if _dev_dependency_record_correction(ctx, row):
                require_source(ctx.repository, _dev_record_correction_merge(ctx, row),
                               f"{row.task_id}: closed task merge")
                continue
            # A records-only row lands on `main` and names it: `landed <repo>@<40-hex> on main`
            # (`plans/32-generation-placement-targets` R18-0). Its source is verified on `main`
            # like any closed task merge; only the spelling differs.
            landed = re.search(r"\blanded ([^@\s]+)@([0-9a-f]{40}) on main\b", row.progress)
            if landed:
                require_source(landed[1], landed[2], f"{row.task_id}: landed task merge")
                continue
            merged = re.search(r"\bmerged ([0-9a-f]{40})\b", row.progress)
            if merged:
                repository, _ = (merge_lookup[row.task_id].result() if row.task_id in merge_lookup
                                 else _dev_merge_repository(ctx, merged[1], row=row))
                require_source(repository, merged[1], f"{row.task_id}: closed task merge")
                continue
            # A `proof-only` row with an accepted receipt and its READY-PROOF (Plan 129 OCD-12)
            # pushes nothing, so it records no source: accept it, but keep refusing a bare claim.
            if _dev_proof_only_row(row.progress):
                continue
            raise ValueError(f"{row.task_id}: plan completion needs an exact closed task merge "
                             "(close-task step 4)")
        for repository, head_sha in _dev_verified_review_record(workspace, ctx, board, row):
            require_source(repository, head_sha, f"{row.task_id}: reviewed head")
    seen = set()
    links = []
    for link in args.pr or []:
        hit = _DEV_PR_LINK.fullmatch(link)
        if not hit or hit[1].casefold() not in pairs:
            raise ValueError("implementation PR must belong to a recorded plan repository")
        repository = hit[1].casefold()
        if repository in seen:
            raise ValueError("name one merged plan PR per repository")
        seen.add(repository)
        branch = pairs[repository]
        landing = _dev_plan_landing(ctx, repository, branch)
        result = _dev_api("GET", f"/repos/{repository}/pulls/{hit[2]}")
        base = result.get("base") or {}
        head = result.get("head") or {}
        if base.get("ref") == "main" and landing != "main" and _dev_cut_contains(
                workspace, ctx, repository, result.get("merge_commit_sha")):
            landing = "main"
        if (result.get("merged") is not True or base.get("ref") != landing
                or head.get("ref") != branch or not _DEV_SHA.fullmatch(result.get("merge_commit_sha") or "")
                or (head.get("repo") or {}).get("full_name", "").casefold() != repository
                or (base.get("repo") or {}).get("full_name", "").casefold() != repository):
            raise ValueError(f"{repository}: plan PR is not merged from {branch} into {landing}")
        source_sha = head.get("sha")
        if not isinstance(source_sha, str) or not _DEV_SHA.fullmatch(source_sha):
            raise ValueError(f"{repository}: merged plan PR needs an exact source head.sha")
        if not required[repository]:
            raise ValueError(f"{repository}: no recorded task merge or reviewed head for plan completion")
        # GitHub's immutable merged PR source, not the current branch tip or
        # the landing commit, is the evidence. Squash and rebase landings need
        # not preserve the source commits in the landing branch's ancestry.
        for sha, description in required[repository].items():
            if sha == source_sha:
                continue
            diagnostic = (f"{repository}: plan PR source {source_sha} does not contain "
                          f"{description} {sha}")
            try:
                comparison = _dev_api("GET", f"/repos/{repository}/compare/"
                                      f"{sha}...{source_sha}?per_page=1")
            except ValueError as exc:
                raise ValueError(f"{diagnostic}; ancestry evidence unavailable") from exc
            base_commit = comparison.get("base_commit") if isinstance(comparison, dict) else None
            merge_base = comparison.get("merge_base_commit") if isinstance(comparison, dict) else None
            if (not isinstance(base_commit, dict) or base_commit.get("sha") != sha
                    or not isinstance(merge_base, dict) or merge_base.get("sha") != sha
                    or comparison.get("status") != "ahead"):
                raise ValueError(diagnostic)
        links.append(link)
    missing = sorted(set(pairs) - seen)
    # A missing repository whose recorded plan branch is a `release/<N>/plan-<P>` name lands its
    # tip on a tracked branch and records no plan PR — its recorded sources are verified below on
    # `release/<N>/main`, or, for the records repository (astrid-dev), on `main`. The records
    # repository always lands on `main` (`releases/<N>.md`: "astrid-dev records land on `main`;
    # the astrid-dev `release/<N>/main` entries reserve names only"), even when the plan also
    # records a product repository and is therefore not Dev-only (Fault #7978248866: Plan 12 keeps
    # `astrid-dev: release/18/plan-12`, a name the release record never cuts). A recorded
    # `project/<slug>` branch is no release name and still needs its merged plan PR.
    dev_only = set(pairs) == {ctx.repository.casefold()}
    unrecorded = [repository for repository in missing
                  if not pairs[repository].startswith("release/")]
    if unrecorded:
        raise ValueError("missing merged plan PR for " + ", ".join(unrecorded))
    # A product repository whose plan branch was merged straight into the release
    # branch records no plan PR; its recorded plan tip must already be on
    # release/<N>/main. A Dev-only plan's records must already be on `main`.
    for repository in missing:
        if not required[repository]:
            # A records-repository `release/<N>/plan-<P>` name is reserved, never cut (astrid-dev
            # records land on `main`; Fault #7978248866: Plan 12 keeps `astrid-dev: release/18/plan-12`).
            # With no task merge recorded for it there is no source to verify, so skip it rather
            # than failing on "no recorded task merge or reviewed head".
            if repository == ctx.repository.casefold() and pairs[repository].startswith("release/"):
                continue
            raise ValueError(f"{repository}: no recorded task merge or reviewed head for plan completion")
        # The records repository lands its plan tip on `main`; a product repository lands it on
        # `release/<N>/main`. Both are the branch its plan PR would otherwise have targeted.
        branch = ("main" if dev_only or repository == ctx.repository.casefold()
                  else f"release/{ctx.release}/main")
        tip = _dev_plan_contained_in(repository, branch, required[repository])
        links.append(f"https://github.com/{repository}/compare/"
                     f"{next(reversed(required[repository]))}...{tip}")
    # A records-repository `landed <repo>@<40-hex> on main` row (RS1.15: `landed
    # banodoco/astrid-dev@<sha> on main`) records no plan branch in `Plans and order`, so the loop
    # above never reads it. When the plan records only product repositories, verify its collected
    # sources on astrid-dev `main` directly and record the same compare link. A records repository
    # already in `pairs` is handled above; a records SHA not on `main` still raises.
    if records not in pairs and required.get(records):
        tip = _dev_plan_contained_in(records, "main", required[records])
        links.append(f"https://github.com/{records}/compare/"
                     f"{next(reversed(required[records]))}...{tip}")
    # The CLI formerly required at least one plan PR. Only the Dev-only path above
    # can replace it with verified main ancestry. An empty evidence set cannot close.
    if not args.pr and (not dev_only or not links):
        raise ValueError("omit --pr only for a Dev-only release plan with verified sources on main")
    evidence = "; ".join(sorted(links))
    plan = _dev_replace_field(ctx.plan, "Status", "done")
    existing = _dev_field(ctx.plan, "Completion evidence")
    if existing is not None and existing != evidence:
        raise ValueError("plan already records different completion evidence")
    if existing is None:
        if not re.search(r"(?m)^## Completion\s*$", plan):
            raise ValueError("plan has no Completion section")
        plan = plan.rstrip() + "\n\n**Completion evidence:** " + evidence + "\n"
    return ctx, board, plan, evidence


def _dev_complete_guard(workspace, args):
    _dev_complete_state(workspace, args)
    return []


def _dev_complete_effects(workspace, args):
    from otto.effects import record_from_template
    from otto.transitions import Effect

    ctx, board, plan, evidence = _dev_complete_state(workspace, args)
    marker = f"<!-- otto:plan:{ctx.number}:complete -->"
    if board.get("state") == "closed" and not _dev_marked_link(ctx, board, marker):
        raise ValueError("board already closed without the recorded closing STATUS")
    post = _dev_post(workspace, ctx, board, args, "STATUS",
                     f"Plan {ctx.number} complete. All rows closed; merged PR evidence: {evidence}",
                     marker, role=_dev_accountable_role(ctx, args))
    endpoint = f"/repos/{ctx.repository}/issues/{board['number']}"
    url = f"https://github.com/{ctx.repository}/issues/{board['number']}"
    def needed():
        return _dev_api("GET", endpoint).get("state") != "closed"
    def apply():
        if not needed():
            return None
        if not _dev_marked_link(ctx, board, marker):
            raise ValueError("closing STATUS is not confirmed")
        result = _dev_api("PATCH", endpoint, {"state": "closed", "state_reason": "completed"})
        if result.get("state") != "closed":
            raise ValueError("board closure not confirmed; inspect issue before retry")
        return url
    return (record_from_template(workspace.root, ctx.path / "plan.md", plan, previous=ctx.plan),
            _dev_catalog_effect(workspace, ctx.path, plan), post,
            Effect(f"close plan board {url}", "post", needed, apply))


def _dev_release_branch_rows(text):
    """Locate the canonical Branches table, retaining every other line."""
    from records import BRANCH_COLUMNS

    lines = text.splitlines(keepends=True)
    headings = [i for i, line in enumerate(lines)
                if line.rstrip("\r\n").strip() == "## Branches"]
    if len(headings) != 1:
        raise ValueError("release-documents: expected one Branches section")
    start = headings[0] + 1
    end = next((i for i in range(start, len(lines))
                if lines[i].startswith("## ")), len(lines))
    table = [(i, [cell.strip() for cell in lines[i].strip().strip("|").split("|")])
             for i in range(start, end) if lines[i].lstrip().startswith("|")]
    if (len(table) < 2 or table[0][1] != BRANCH_COLUMNS
            or table[1][1] != ["---"] * len(BRANCH_COLUMNS)
            or any(len(cells) != len(BRANCH_COLUMNS) for _, cells in table)
            or any(b[0] != a[0] + 1 for a, b in zip(table, table[1:]))):
        raise ValueError("release-documents: malformed Branches table")
    return lines, table[2:], table[-1][0] + 1


def _dev_release_branch_errors(text, release):
    from records import release_branch_errors
    from release_carry import plan_lines

    return release_branch_errors(text, str(release),
                                 [number for number, _, _ in plan_lines(text)])


def _dev_move_branch_rows(source_text, target_text, plan, destination):
    """Move allocation, not Git refs: retain unrelated rows and never invent a cut.

    The source plan's rows identify the repositories that move with it. The
    receiving plan and any newly required release rows are provisional until
    the Lead actually cuts them; continuation provenance lives in the move
    marker, not a purported cut SHA for a different branch.
    """
    src_lines, src_rows, _ = _dev_release_branch_rows(source_text)
    dst_lines, dst_rows, insertion = _dev_release_branch_rows(target_text)
    role = f"plan {plan}"
    selected = [(i, cells) for i, cells in src_rows if cells[2] == role]
    if not selected:
        raise ValueError(f"release-documents: Included plan {plan} has no {role} Branches row")
    repositories = [cells[0] for _, cells in selected]
    if len(repositories) != len(set(repositories)):
        raise ValueError("release-documents: duplicate repositories for moved plan")
    release_repos = {cells[0] for _, cells in dst_rows if cells[2] == "release"}
    existing = {cells[0]: cells for _, cells in dst_rows if cells[2] == role}
    wanted = {repo: [repo, f"\x60release/{destination}/plan-{plan}\x60", role,
                     "not yet cut", "open"] for repo in repositories}
    # A destination-first interrupted move can be retried only against the
    # exact provisional rows already published by this effect.
    if existing and existing != wanted:
        raise ValueError("release-documents: destination has different plan Branches rows")
    additions = [[repo, f"\x60release/{destination}/main\x60", "release",
                  "not yet cut", "open"]
                 for repo in repositories if repo not in release_repos]
    if not existing:
        additions.extend(wanted.values())
    dst_lines[insertion:insertion] = [
        "| " + " | ".join(cells) + " |\n" for cells in additions]
    for i, _ in reversed(selected):
        del src_lines[i]
    return "".join(src_lines), "".join(dst_lines)


def _dev_move_strip_markers(text, destination):
    """The moved plan's tasks.md with each `Release <destination> (…) — ` row marker dropped.

    Once the plan lives in the destination, that marker names the plan's own release, which
    release-carry refuses. Only the marker goes: a leading `[x] ` and the rest of the Progress
    cell stay byte for byte, so each row reads closed or open exactly as before. Markers naming
    any other release are left for release-carry to judge."""
    import release_carry
    from otto.markdown import split_table_row

    lines = text.splitlines(keepends=True)
    progress = None
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            progress = None
            continue
        cells = split_table_row(line.rstrip("\r\n"))
        if "Progress" in cells:
            progress = cells.index("Progress")
            continue
        if (progress is None or set(line.rstrip("\r\n")) <= set("|- :") or len(cells) <= progress
                or not release_carry.TASK_ID.match(line)):
            continue
        cell = cells[progress]
        marker = release_carry.MARKER.match(cell)
        if not marker or int(marker[1]) != destination:
            continue
        kept = cell[:marker.start(1) - len("Release ")] + marker[5]
        if line.count(cell) != 1:
            raise ValueError(f"move-to-release: cannot place the Progress cell of row "
                             f"{release_carry.TASK_ID.match(line)[1]} to drop its marker")
        lines[i] = line.replace(cell, kept, 1)
    return "".join(lines)


def _dev_move_changes(workspace, args):
    """Produce the whole-plan move record and refresh only its declared views."""
    from tempfile import TemporaryDirectory
    from otto.checks import Context
    from checks import REGISTRY
    import release_carry
    import views

    ctx = _dev_context(workspace, args)
    if not re.fullmatch(r"[1-9]\d*", str(args.to)):
        raise ValueError("--to must name an open release number")
    destination = int(args.to)
    releases = get_workspace().relative_path("releases")
    current = release_carry.open_pages(workspace.root)
    homes = release_carry.homes(workspace.root).get(ctx.path.name, [])
    interrupted = len(homes) == 2 and destination in homes
    if (len(homes) != 1 and not interrupted) or destination not in current:
        raise ValueError("move requires one current release and an open destination release")
    if ctx.fields["Status"] in {"done", "cancelled"}:
        raise ValueError("move-to-release cannot move a completed or cancelled plan")
    source = next(home for home in homes if home != destination) if interrupted else homes[0]
    target_text = current[destination]
    source_text = current[source]
    continuation = args.continue_ref
    if not (continuation == "fresh" or _DEV_PR_LINK.fullmatch(continuation)
            or re.fullmatch(r"[A-Za-z0-9_./-]+ [0-9a-f]{40}", continuation)):
        raise ValueError("--continue needs fresh, a branch and full SHA, or a PR link")
    if not re.fullmatch(release_carry.DATE, args.date):
        raise ValueError("--date must be the recorded ruling date, e.g. 1 Dec 2026")
    who = "owner"
    line_pattern = re.compile(
        r"(?m)^(- \[Plan 0*" + str(ctx.number) + r"\]\([^\r\n)]+\) [—-] )([^\r\n]+)$")
    hits = list(line_pattern.finditer(_dev_section(source_text, "Included plans")))
    if len(hits) != 1:
        raise ValueError("move requires a unique whole-plan Included plans line")
    hit = hits[0]
    summary = hit[2]
    already_moved = source == destination
    if already_moved:
        previous = release_carry.FROM_LINE.fullmatch(summary)
        if (not previous or previous[2].strip() != who or previous[3] != args.date
                or previous[4] != continuation):
            raise ValueError("plan already belongs to destination without this exact move record")
        source = int(previous[1])
        if source not in current:
            raise ValueError("source release has closed; no new move may be recorded")
        source_text = current[source]
    if args.session not in _dev_release_leads(workspace, source):
        raise ValueError("session is not recorded as the source release Lead")
    # The Lead records the owner's ruling, not a new scope decision. Require
    # a real matching dated line from the release/plan authority documents.
    authority = "\n".join((_dev_section(source_text, "Rulings"),
                           _dev_section(target_text, "Rulings"),
                           _dev_section(ctx.inputs, "Owner decisions")))
    ruling = args.ruling
    if not ruling.strip() or "\n" in ruling or not any(
            ruling in line and args.date in line and re.search(r"\bowner\b", line, re.I)
            and re.search(rf"\b0*{ctx.number}\b", line)
            and re.search(rf"\bRelease {destination}\b", line, re.I)
            for line in authority.splitlines()):
        raise ValueError("move-to-release: record the owner's dated ruling for this plan "
                         "and destination, then name its exact link or text with --ruling")
    # A lane continuation has its own brief/release-placement authority;
    # never silently change its Run start pointer or lane membership.
    if ctx.lane and (destination not in ctx.lane["releases"] or ctx.release != destination):
        raise ValueError("move-to-release: receiving lane brief must record this plan in the destination")
    # Each current page must already have a valid allocation table. The
    # move is responsible for preserving that invariant on both pages.
    for number, text in ((source, source_text), (destination, target_text)):
        errors = _dev_release_branch_errors(text, number)
        if errors:
            raise ValueError(f"release-documents: Release {number}: " + "; ".join(errors))
    projected = dict(current)
    if not already_moved:
        prior = release_carry.FROM_LINE.fullmatch(summary)
        if prior:
            summary = prior[5]
        old_line = hit[0]
        if source_text.count(old_line) != 1:
            raise ValueError("source plan line is ambiguous")
        marker = f"(from Release {source}, {who}, {args.date}; continue {continuation})"
        new_line = f"{hit[1]}{marker} {summary}"
        target_hits = list(line_pattern.finditer(_dev_section(target_text, "Included plans")))
        if target_hits and (not interrupted or len(target_hits) != 1 or target_hits[0][0] != new_line):
            raise ValueError("destination already includes a different plan move record")
        projected[source] = source_text.replace(old_line + "\n", "", 1)
        if projected[source] == source_text:
            raise ValueError("source Included plans line could not be removed")
        if not target_hits:
            section = re.search(r"(?m)^## Included plans\s*$", target_text)
            if not section:
                raise ValueError("destination has no Included plans section")
            end = re.search(r"(?m)^## ", target_text[section.end():])
            offset = section.end() + end.start() if end else len(target_text)
            prefix = target_text[:offset].rstrip() + "\n"
            projected[destination] = prefix + new_line + "\n\n" + target_text[offset:]
        projected[source], projected[destination] = _dev_move_branch_rows(
            projected[source], projected[destination], ctx.path.name.split("-", 1)[0],
            destination)
    for number in (source, destination):
        errors = _dev_release_branch_errors(projected[number], number)
        if errors:
            raise ValueError(f"release-documents after move: Release {number}: "
                             + "; ".join(errors))
    # The moved plan's rows already carried to the destination now belong to it.
    tasks = _dev_relative(workspace, "projects") / ctx.path.name / "tasks.md"
    tasks_before = _dev_read(workspace, tasks) if (workspace.root / tasks).is_file() else None
    tasks_after = (_dev_move_strip_markers(tasks_before, destination)
                   if tasks_before is not None else None)
    changes = {}
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / releases).mkdir(parents=True)
        for number, body in release_carry.pages(workspace.root).items():
            (root / releases / f"{number}.md").write_text(
                projected.get(number, body), encoding="utf-8")
        projects = _dev_relative(workspace, "projects")
        (root / projects).mkdir(parents=True)
        for folder in _dev_project_folders(workspace):
            relative = projects / folder / "tasks.md"
            if (workspace.root / relative).is_file():
                target = root / relative
                target.parent.mkdir(parents=True)
                target.write_text(tasks_after if relative == tasks else _dev_read(workspace, relative),
                                  encoding="utf-8")
        for view in views.release_carry_views(root):
            relative = Path(view.target)
            body = views.expected(view, root)
            (root / relative).write_text(body, encoding="utf-8")
        check = next(entry for entry in REGISTRY if entry.id == "release-carry")
        errors = check.run(Context(root))
        if errors:
            raise ValueError("release-carry after move: " + "; ".join(errors))
        for number, body in current.items():
            relative = releases / f"{number}.md"
            desired = (root / relative).read_text(encoding="utf-8")
            if desired != body:
                changes[relative] = (body, desired)
    if tasks_after != tasks_before:
        changes[tasks] = (tasks_before, tasks_after)
    return ctx, source, destination, changes


def _dev_move_guard(workspace, args):
    _dev_move_changes(workspace, args)
    return []


def _dev_move_effects(workspace, args):
    from otto.effects import record_from_template

    ctx, source, destination, changes = _dev_move_changes(workspace, args)
    # Publish destination first so an interruption cannot lose a plan.
    # The next invocation recognizes only the exact duplicate move marker.
    # The plan's tasks.md goes last: a retry after the pages moved strips its markers again.
    ordered = sorted(changes, key=lambda path: (path.name == "tasks.md", path.stem != str(destination),
                                                path.as_posix()))
    effects = [record_from_template(workspace.root, path, changes[path][1], previous=changes[path][0])
               for path in ordered]
    body = (f"Plan {ctx.number} moved from Release {source} to Release {destination} "
            f"(owner, {args.date}); continue {args.continue_ref}. Ruling: {args.ruling}")
    for release in (source, destination):
        # A release with no Lead yet has no Lead board: the receiving page's Moved in table is
        # its record until it has one (move-to-release). The source Lead's own board must exist.
        board = _dev_board(ctx, title=f"board: release {release} lead",
                           missing=release == destination)
        if board is None:
            continue
        effects.append(_dev_post(workspace, ctx, board, args, "STATUS", body,
                                 f"<!-- otto:plan:{ctx.number}:move:{source}:{destination}:{args.date}:release:{release} -->",
                                 role="lead"))
    return tuple(effects)


def _dev_complete_args(parser):
    _dev_actor_args(parser)
    parser.add_argument("--as", dest="as_role", choices=("manager", "orchestrator"),
                        help="must agree with the accountable role")
    parser.add_argument("--pr", action="append", default=[],
                        help="merged plan PR URL; repeat for each repository; omissible when the "
                             "plan records no plan PR (a Dev-only records plan lands its evidence "
                             "straight on main)")


def _dev_move_args(parser):
    _dev_actor_args(parser)
    parser.add_argument("--to", required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--continue", dest="continue_ref", required=True)
    parser.add_argument("--ruling", required=True, help="exact source link or text of owner ruling")


# Each row is a declaration, not a workflow interpreter. Keep names tokenized
# for Otto's registry; the Dev CLI presents the two-word verbs in WF-4.
def _dev_link_guard(predicate, *rules):
    """Keep the guard's diagnostic and name, adding its documented rule homes."""
    # Pin the rule revision: some of the documented sections are not on main
    # until this plan lands, and a moving branch can invalidate anchors later.
    rule_root = ("https://github.com/banodoco/astrid-dev/blob/"
                 "04016c34f7433c825e9065dd571d73e182cc4f4e/")
    links = "; ".join(rule_root + rule for rule in rules)

    def linked(workspace, args):
        try:
            messages = predicate(workspace, args)
            if (not isinstance(messages, list)
                    or not all(isinstance(m, str) and m.strip() for m in messages)):
                raise ValueError("guard must return a list of nonempty strings")
        except Exception as exc:
            # Otto normally renders a raised exception as a missing guard fact.
            messages = [str(exc)]
        return [f"{message} — governing rule: {links}" for message in messages]

    return linked


def _dev_agent_rule(settings, target):
    """Resolve a rule target against the selected workspace's agent directory."""
    path, separator, fragment = target.partition("#")
    resolved = (settings.relative_path("agent") / path).as_posix()
    return resolved + (separator + fragment if separator else "")


def _dev_transitions(settings):
    """Build guards with rule links rooted in the selected workspace."""
    return (
    ("plan-new", "Create a queued draft from the three project templates",
     _dev_new_args, (("slug-free", _dev_link_guard(
         _dev_slug_free, _dev_agent_rule(settings, "shared/workstreams/plan.md#steps"),
         "docs/workflow-transitions.md#commands")),), _dev_new_effects),
    ("plan-ready", "Record the dated planning Readiness checklist",
     _dev_plan_args, (("readiness", _dev_readiness),), _dev_ready_effects),
    ("plan-claim", "Claim an authorized ready plan and record its board",
     _dev_claim_args, (("recorded-role", _dev_link_guard(
         _dev_role_guard(_dev_claim_role), _dev_agent_rule(settings, "shared/workstreams/start-session.md#procedure"))),
                       ("readiness", _dev_link_guard(
         _dev_claim_ready, _dev_agent_rule(settings, "shared/workstreams/start-session.md#procedure"),
         _dev_agent_rule(settings, "shared/workstreams/plan.md#readiness"))),
                       ("review-limits", _dev_link_guard(
         _dev_review_limits_at_claim, _dev_agent_rule(settings, "shared/run-contract.md#review-and-promotion-boundaries"),
         _dev_agent_rule(settings, "roles/manager/review.md#steps"))),), _dev_claim_effects),
    ("manager-launch", "Alias of plan claim",
     _dev_claim_args, (("recorded-role", _dev_link_guard(
         _dev_role_guard(_dev_claim_role), _dev_agent_rule(settings, "shared/workstreams/start-session.md#procedure"))),
                       ("readiness", _dev_link_guard(
         _dev_claim_ready, _dev_agent_rule(settings, "shared/workstreams/start-session.md#procedure"),
         _dev_agent_rule(settings, "shared/workstreams/plan.md#readiness"))),
                       ("review-limits", _dev_link_guard(
         _dev_review_limits_at_claim, _dev_agent_rule(settings, "shared/run-contract.md#review-and-promotion-boundaries"),
         _dev_agent_rule(settings, "roles/manager/review.md#steps"))),), _dev_claim_effects),
    ("task-claim", "Reserve a task whose dependencies are merged",
     _dev_task_claim_args, (("recorded-role", _dev_link_guard(
         _dev_task_claim_role_guard, _dev_agent_rule(settings, "roles/manager/chatgpt-chats.md#start"))),
                            ("dependencies-and-holder", _dev_link_guard(
         _dev_task_claim_guard, _dev_agent_rule(settings, "shared/workstreams/start-session.md#procedure"),
         _dev_agent_rule(settings, "roles/manager/chatgpt-chats.md#start"),
         _dev_agent_rule(settings, "shared/workstreams/close-task.md#the-closed-line"),
         _dev_agent_rule(settings, "roles/manager/review.md#steps"))),), _dev_task_claim_effects),
    ("task-close", "Record a task merge on the plan branch and the run on that merge",
     _dev_task_close_args, (("close-task", _dev_link_guard(
         _dev_task_close_guard, _dev_agent_rule(settings, "shared/workstreams/close-task.md#steps"),
         _dev_agent_rule(settings, "shared/workstreams/close-task.md#limits"))),), _dev_task_close_effects),
    ("task-release", "Hand a held task card back to READY with a reason; its branch is kept",
     _dev_task_release_args, (("recorded-role", _dev_link_guard(
         _dev_task_release_role_guard, _dev_agent_rule(settings, "roles/dispatcher.md#authority"))),
                              ("holder-and-reservation", _dev_link_guard(
         _dev_task_release_guard, _dev_agent_rule(settings, "roles/dispatcher.md#responsibilities"))),),
     _dev_task_release_effects),
    ("task-accept", "Fast-forward the plan branch to a card's READY-PROOF SHA and close the card",
     _dev_task_accept_args, (("recorded-role", _dev_link_guard(
         _dev_role_guard(_dev_accept_role), _dev_agent_rule(settings, "shared/workstreams/close-task.md#steps"))),
                             ("accept-checks", _dev_link_guard(
         _dev_task_accept_guard, _dev_agent_rule(settings, "shared/workstreams/close-task.md#steps"),
         _dev_agent_rule(settings, "shared/workstreams/close-task.md#limits"))),), _dev_task_accept_effects),
    ("review-start", "Start one independent review round within its maximum",
     _dev_review_start_args, (("recorded-role", _dev_link_guard(
         _dev_role_guard("manager"), _dev_agent_rule(settings, "roles/manager/review.md#who"))),
                              ("review-round-and-authorship", _dev_link_guard(
         _dev_review_start_guard, _dev_agent_rule(settings, "roles/manager/review.md#who"),
         _dev_agent_rule(settings, "roles/manager/review.md#steps"),
         _dev_agent_rule(settings, "shared/run-contract.md#review-and-promotion-boundaries"))),),
     _dev_review_start_effects),
    ("review-verdict", "File the exact review verdict and finding cards",
     _dev_review_verdict_args, (("started-round-and-verdict-format", _dev_link_guard(
         _dev_review_verdict_guard, _dev_agent_rule(settings, "roles/manager/review.md#steps"),
         _dev_agent_rule(settings, "roles/manager/review.md#the-reviewer-brief"))),),
     _dev_review_verdict_effects),
    ("submit", "File a document in its declared board or verdict format",
     _dev_submit_args, (("recorded-role-and-format", _dev_link_guard(
         _dev_submit_guard, _dev_agent_rule(settings, "roles/orchestrator/codex-cloud-sessions.md#establish-the-mailbox"),
         _dev_agent_rule(settings, "shared/run-contract.md#coordination-boards-and-check-ins"),
         "docs/workflow-transitions.md#evidence-and-documents",
         _dev_agent_rule(settings, "roles/manager/review.md#the-reviewer-brief"))),), _dev_submit_effects),
    ("plan-complete", "Close the plan on closed rows and merged plan PR evidence",
     _dev_complete_args, (("recorded-role", _dev_link_guard(
         _dev_role_guard(_dev_accountable_role), _dev_agent_rule(settings, "shared/workstreams/land.md#record-plan-completion"))),
                          ("land-and-review", _dev_link_guard(
         _dev_complete_guard, _dev_agent_rule(settings, "shared/workstreams/land.md#record-plan-completion"),
         _dev_agent_rule(settings, "roles/manager/review.md#steps"),
         _dev_agent_rule(settings, "shared/workstreams/close-task.md#the-closed-line"))),), _dev_complete_effects),
    ("plan-move", "Record the owner's whole-plan release move and carry evidence",
     _dev_move_args, (("recorded-lead-owner-ruling-release-carry", _dev_link_guard(
         _dev_move_guard, _dev_agent_rule(settings, "shared/workstreams/move-to-release.md#steps"),
         _dev_agent_rule(settings, "shared/workstreams/move-to-release.md#the-marker"))),),
     _dev_move_effects),
    )


def register_dev_transitions(workspace: Workspace):
    """Expose the Dev transition declarations to Otto's guard-first runner."""
    from otto.transitions import Guard, Transition

    settings = get_workspace()
    return tuple(Transition(name, description, arguments,
                            tuple(Guard(rule, predicate) for rule, predicate in guards),
                            effects)
                 for name, description, arguments, guards, effects in _dev_transitions(settings))

