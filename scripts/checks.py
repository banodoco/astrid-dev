"""Registry contract for repository checks."""
from pathlib import Path
import re
import sys
import subprocess

from otto.checks import Check, Context, _body, _markdown_paths, _link_anchors as _otto_link_anchors

sys.path.insert(0, str(Path(__file__).resolve().parent))

from workspace import get_workspace
from records import (PROJECTS, RELEASES, VISION, GAPS, PROJECT_COMPONENT, PROJECT_ID,
                     RELEASE_ID, LANE_BRIEF_PATH, TEMPLATE_LIBRARY, PACK_TEMPLATES,
                     TEMPLATE_ROOTS)

_SETTINGS = get_workspace()
AGENT = _SETTINGS.relative_path("agent").as_posix()
RELEASE_TEMPLATE = Path(TEMPLATE_LIBRARY) / "release" / "release.md"
SKILLS_OUTPUT = _SETTINGS.relative_path("skills_output")




# Documentation rules retain the legacy order and skip after a bad catalog.
def _catalog(context):
    from otto import lifecycle
    from project_contract import PLAN_FOLDER
    from records import project_fields, project_target_milestone, strategy_milestones, priority_order
    from otto.markdown import section_by_heading as section
    root = context.root
    errors = []
    folders = set()
    strategy_path = root / "strategy.md"
    milestones = strategy_milestones(strategy_path.read_text(encoding="utf-8")) if strategy_path.is_file() else ()
    for path in sorted((root / PROJECTS).glob("*/plan.md")):
        folder = path.parent.name
        if not PLAN_FOLDER.fullmatch(folder):
            errors.append(f"{PROJECTS}/{folder}: invalid plan folder name; rename it to the NN-short-name form, like 48-one-record-model")
            continue
        folders.add(folder)
        try:
            text = path.read_text(encoding="utf-8")
            fields = project_fields(text)
            target = project_target_milestone(text)
            if target is not None and target not in milestones:
                errors.append(f"{PROJECTS}/{folder}/plan.md: Target milestone {target} has no authored strategy milestone")
            if fields["Status"] not in lifecycle.names():
                errors.append(f"{PROJECTS}/{folder}/plan.md: invalid status {fields['Status']!r}; use {lifecycle.phrase()}")
        except (ValueError, OSError) as exc:
            errors.append(f"{PROJECTS}/{folder}/plan.md: {exc}")
    priority = root / f"{PROJECTS}/priority.md"
    priority_text = priority.read_text(encoding="utf-8") if priority.exists() else None
    order = priority_order(priority_text)
    order_section = section(priority_text or "", "Order")
    order_heading = re.search(r"^## Order\s*$", priority_text or "", re.M)
    first_order_line = (priority_text[:order_heading.start()].count("\n") + 2) if order_heading else 1
    for line_number, line in enumerate(order_section.splitlines(), first_order_line):
        if line.strip() and not (line.startswith("- ") and PLAN_FOLDER.fullmatch(line[2:])):
            errors.append(f"{PROJECTS}/priority.md: invalid line {line_number} under ## Order; fix it to - <folder-id>")
    seen = set()
    for folder in order:
        if folder in seen:
            errors.append(f"{PROJECTS}/priority.md: duplicate {folder} under ## Order; delete one of its lines")
        if folder not in folders:
            errors.append(f"{PROJECTS}/priority.md: unknown {folder} under ## Order (there is no {PROJECTS}/{folder}/plan.md); fix the name or delete the line")
        seen.add(folder)
    return errors


def _catalog_ready(context):
    """True when the plan catalog has no errors; the documentation checks skip otherwise."""
    try:
        return not _catalog(context)
    except (OSError, ValueError, IndexError):
        return False


def _unique_project_numbers(context):
    plans = context.root / PROJECTS
    by_number = {}
    for folder in plans.iterdir():
        number, separator, _ = folder.name.partition("-")
        if folder.is_dir() and separator and re.fullmatch(PROJECT_ID, number):
            by_number.setdefault(number, []).append(folder.name)
    return [f"duplicate project number {number}: {', '.join(sorted(folders))}"
            for number, folders in sorted(by_number.items()) if len(folders) > 1]


def _release_documents(context):
    from check_docs import read, release_errors
    from otto.git import git_show
    from release_record import (FIRST_RELEASE, final_errors, final_version,
                                change_errors, finalized_number_errors)
    from release_status import validate_change
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    release_folder = root / RELEASES
    if not (root / RELEASE_TEMPLATE).is_file():
        errors.append(f'{RELEASE_TEMPLATE.as_posix()}: missing canonical release template')
    release_docs = {p.name: read(root, p.relative_to(root))
                    for p in release_folder.glob('*.md') if re.fullmatch(RELEASE_ID, p.stem)}
    previous_version = None
    for filename in sorted(release_docs, key=lambda name: int(Path(name).stem)):
        body = release_docs[filename]
        number = int(Path(filename).stem)
        path = f"{RELEASES}/{filename}"
        errors.extend(release_errors(filename, body))
        if number >= FIRST_RELEASE:
            errors.extend(f"{path}: {message}" for message in
                          final_errors(number, body, previous_version))
        if (version := final_version(body)) is not None:
            previous_version = version
        if context.base:
            before = git_show(root, context.base, path, missing="none")
            errors.extend(f"{path}: {message}" for message in
                          validate_change(root, number, before, body))
    if context.base:
        # Inspect the base's records, not just the files that survived in the
        # working tree. Compare bytes so even whitespace/line endings are frozen.
        listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", context.base, "--", RELEASES],
                                 cwd=root, capture_output=True, text=True, check=False)
        if listing.returncode:
            errors.append(f"{RELEASES}: cannot read base records: {listing.stderr.strip()}")
        else:
            for path in listing.stdout.splitlines():
                match = re.fullmatch(re.escape(RELEASES) + r"/([1-9][0-9]*)\.md", path)
                if not match or int(match.group(1)) < FIRST_RELEASE:
                    continue
                before = subprocess.run(["git", "show", f"{context.base}:{path}"],
                                        cwd=root, capture_output=True, check=False)
                if before.returncode:
                    errors.append(f"{path}: cannot read base release record")
                    continue
                current = root / path
                after = current.read_bytes() if current.is_file() else None
                errors.extend(f"{path}: {message}" for message in
                              change_errors(int(match.group(1)), before.stdout, after))
    errors.extend(finalized_number_errors({int(Path(name).stem): body
                                           for name, body in release_docs.items()}))
    return errors


def _release_carry(context):
    """Move records follow the grammar, and every open release page's Moved in and out section is current."""
    import release_carry
    import views
    errors = release_carry.errors(context.root)
    for view in views.release_carry_views(context.root):
        errors.extend(views._otto_views.check_view(view, context.root, hint="run python3 scripts/astrid_dev.py sync", generic=True))
    return errors


def _active_plans_in_releases(context):
    from check_docs import read
    from records import active_plan_errors, project_fields, release_brief
    root = context.root
    if not _catalog_ready(context):
        return []
    active = {}
    errors = []
    for path in sorted((root / PROJECTS).glob('*/plan.md')):
        body = read(root, path.relative_to(root))
        if project_fields(body)['Status'] != 'active':
            continue
        if re.search(r"(?m)^\*\*Run route:\*\* astrid-dev-only\s*$", body):
            inputs = path.parent / 'inputs.md'
            evidence = inputs.read_text(encoding='utf-8') if inputs.is_file() else ''
            pointed = _running_lane_pointer(root, inputs.relative_to(root).as_posix(), evidence)
            if (not pointed
                    and (not re.search(r"(?m)^\*\*Run start:\*\* .+", evidence)
                         or 'owner-authorized' not in
                         next((line for line in evidence.splitlines()
                               if line.startswith('**Run start:**')), ''))):
                errors.append(f"{path.relative_to(root)}: astrid-dev-only active run requires an explicit owner-authorized Run start in inputs.md, or a Run start pointer to a running lane brief")
            continue
        active[path.parent.name.split('-', 1)[0]] = path.parent.name
    briefs = [release_brief(read(root, p.relative_to(root)), strict=False, root=root)
              for p in sorted((root / RELEASES).glob('*.md')) if re.fullmatch(RELEASE_ID, p.stem)]
    return [*errors, *active_plan_errors(active, briefs)]


def _review_limits(context):
    """Every active plan's review rows state a round maximum and the rounds used, and its Review rounds line is agreed."""
    root = context.root
    errors = []
    for plan in sorted((root / PROJECTS).glob('*/plan.md')):
        head = re.split(r"(?m)^## ", plan.read_text(encoding='utf-8'), maxsplit=1)[0]
        if not re.search(r"(?m)^\*\*Status:\*\*\s*active\s*$", head):
            continue
        name = f"{PROJECTS}/{plan.parent.name}"
        tasks = plan.parent / 'tasks.md'
        for line in tasks.read_text(encoding='utf-8').splitlines() if tasks.is_file() else []:
            cell = line.split('|')[1].strip() if line.startswith('|') and line.count('|') > 2 else ''
            row = re.match(r"(RS\d+[a-z]?|R)\s+(?!`)\S", cell)
            if row and re.search(r"(?i)review", cell) and not re.search(r"(?i)\bat most (\d+|one|two|three|four|five)\b", line):
                errors.append(f"{name}/tasks.md: review row {row.group(1)} states no maximum; write 'at most N rounds' in the row itself "
                              "(see the plan workstream, Write the task list)")
            used = re.search(r"(?i)rounds used:\s*(\d+)\s*of\s*(\d+)", line) if row else None
            if row and re.search(r"(?i)review", cell) and not used:
                errors.append(f"{name}/tasks.md: review row {row.group(1)} has no 'rounds used: <k> of <n>' in its Progress cell; "
                              "write how many review rounds have run so far, '0' included "
                              "(see the review workstream, step 5)")
            limit = re.search(r"(?i)\bat most (\d+)\b", line) if row else None
            if used and ((int(used.group(1)) > int(used.group(2)) and not re.search(r"(?i)over limit, closed", line)) or (limit and used.group(2) != limit.group(1))):
                errors.append(f"{name}/tasks.md: review row {row.group(1)} says 'rounds used: {used.group(1)} of {used.group(2)}'; "
                              "rounds may not pass the row's maximum, and the 'of' number is that maximum "
                              "(see the review workstream)")
        inputs = plan.parent / 'inputs.md'
        text = inputs.read_text(encoding='utf-8') if inputs.is_file() else ''
        rounds = re.search(r"(?m)^\*\*Review rounds:\*\*(.*)$", text)
        if rounds and (re.match(r"\s*Pending", rounds.group(1))
                       or re.search(r"Next:\s*the (owner|Lead) confirms", rounds.group(1))):
            errors.append(f"{name}/inputs.md: Review rounds is not agreed (Pending, or waiting on a confirmation); "
                          "the owner, or the Lead under delegation, agrees the number before the plan runs")
    return errors


_TASK_HEADER = ("Task / outcome", "Route", "Depends on", "Scope", "Focused proof", "Progress")


def _row_cells(line):
    line = line.strip()
    if not line.startswith('|'):
        return None
    return tuple(cell.strip() for cell in line.strip('|').split('|'))


def _task_table_integrity(context):
    """An edited task file of an active or queued plan keeps whole task tables: no hidden, malformed or duplicate rows.

    The workflow tools read only rows under an exact task-table header. A
    note dropped inside a table splits it and hides every later row, and a
    row whose cell count is wrong makes every claim and close on the plan
    refuse. Catch both when the file changes, not at claim time.
    """
    if not context.base:
        return []
    from otto.templates import read_task_rows
    from records import git_show

    errors = []
    for plan in sorted((context.root / PROJECTS).glob('*/plan.md')):
        head = re.split(r"(?m)^## ", plan.read_text(encoding='utf-8'), maxsplit=1)[0]
        if not re.search(r"(?m)^\*\*Status:\*\*\s*(active|queued)\s*$", head):
            continue
        tasks = plan.parent / 'tasks.md'
        if not tasks.is_file():
            continue
        name = f"{PROJECTS}/{plan.parent.name}/tasks.md"
        text = tasks.read_text(encoding='utf-8')
        # Like Run start, judge a task file when it changes; untouched files
        # keep their history until someone edits them.
        if text == (git_show(context.root, context.base, name, missing="none") or ""):
            continue
        rows = read_task_rows(text, _TASK_HEADER)
        seen = {}
        for row in rows:
            if not row.well_formed or not row.task_id:
                reason = "wrong number of cells" if not row.well_formed else "no task id in its first cell"
                line = text.splitlines()[row.line - 1] if 0 < row.line <= len(text.splitlines()) else ''
                hint = ("; the table parser does not support escaped pipes, so write the literal '|' another way"
                        if '\\|' in line else "")
                errors.append(f"{name}:{row.line}: task row is malformed ({reason}){hint}; "
                              "every claim and close on this plan refuses until it is fixed")
            elif row.task_id in seen:
                errors.append(f"{name}:{row.line}: task id {row.task_id} repeats line {seen[row.task_id]}; "
                              "give each task row its own id")
            else:
                seen[row.task_id] = row.line
        # Rows cut off from a task table by a note or blank line have no header,
        # so the tools never see them.
        lines = text.splitlines()
        fence = None
        in_table = False
        after_task_table = False
        for index, line in enumerate(lines):
            marker = re.match(r"^\s*(```|~~~)", line)
            if marker:
                fence = None if fence == marker[1] else (fence or marker[1])
                in_table = False
                continue
            if fence:
                continue
            cells = _row_cells(line)
            if cells is None:
                in_table = False
                continue
            if in_table:
                continue
            following = _row_cells(lines[index + 1]) if index + 1 < len(lines) else None
            if following and all(re.fullmatch(r":?-+:?", cell) for cell in following):
                in_table = True
                after_task_table = cells == _TASK_HEADER
                continue
            if after_task_table:
                errors.append(f"{name}:{index + 1}: table row outside any task table (a note or blank line "
                              "split the table above); the workflow tools cannot see it or the rows after it")
                in_table = True
    return errors


def _run_start_structure(context):
    """Validate only new or edited declarations; old prose stays valid until edited."""
    if not context.base:
        return []
    from records import git_show
    root = context.root
    errors = []
    for inputs in sorted((root / PROJECTS).glob("*/inputs.md")):
        relative = inputs.relative_to(root).as_posix()
        current = inputs.read_text(encoding="utf-8")
        previous = git_show(root, context.base, relative, missing="none") or ""
        def declaration(text):
            lines = text.splitlines()
            declarations = []
            for start, line in enumerate(lines):
                if not line.startswith("**Run start:**"):
                    continue
                content = [line]
                for following in lines[start + 1:]:
                    if not following.strip():
                        continue
                    field = re.match(r"^[-*] \*\*(.+?):\*\*", following)
                    if field and field.group(1) in RUN_START_CHECK_FIELDS:
                        content.append(following)
                    else:
                        break
                declarations.append("\n".join(content))
            return declarations
        if declaration(current) == declaration(previous):
            continue
        if declaration(previous) and not declaration(current):
            errors.append(f"{relative}: **Run start:** was removed; retain a declaration or Pending sentinel")
            continue
        errors.extend(f"{relative}: {message}" for message in run_start_record_errors(root, relative, current))
    return errors


RUN_START_CHECK_FIELDS = ("Go", "Covers", "Plan SHA", "Accountable", "Workers",
                          "Release and landing", "May do alone", "Needs the owner",
                          "Advisor", "Check-ins")


def run_start_record_errors(root, inputs, text, *, require_authorized=False, pinned_lane_briefs=None, lane_brief_loader=None):
    """Validate one selected Run start, including the lane brief it points to when applicable."""
    from records import is_lane_brief, lane_brief, run_start_briefs, run_start_errors
    errors = run_start_errors(text, inputs, require_authorized=require_authorized)
    if errors or not re.search(r"(?m)^\*\*Run start:\*\*[^\S\r\n]*Lane ", text):
        return errors
    targets = run_start_briefs(text, inputs)
    # The first link is the lane; established declarations can include source and task links.
    if not targets:
        return ["**Run start:** malformed lane pointer target"]
    target = targets[0]
    brief_path = root / target
    if lane_brief_loader is not None:
        body = lane_brief_loader(target)
        if body is None:
            return [f"**Run start:** lane brief does not exist in fetched origin/main: {target}"]
    elif pinned_lane_briefs is not None:
        if target not in pinned_lane_briefs or pinned_lane_briefs[target] is None:
            return [f"**Run start:** lane brief does not exist in fetched origin/main: {target}"]
        body = pinned_lane_briefs[target]
    elif not brief_path.is_file():
        return [f"**Run start:** lane brief does not exist: {target}"]
    else:
        body = brief_path.read_text(encoding="utf-8")
    if not is_lane_brief(body):
        return [f"**Run start:** pointer target is not a lane brief: {target}"]
    brief = lane_brief(body, target)
    if brief["errors"]:
        return [f"**Run start:** pointed lane brief is malformed: {target}"]
    if brief["lane"] != Path(target).stem:
        return [f"**Run start:** lane header does not match brief filename: {target}"]
    plan_folder = Path(inputs).parent.name
    if not any(row["path"] == f"{PROJECTS}/{plan_folder}/plan.md" for row in brief["plans"]):
        return [f"**Run start:** pointed lane brief does not include {PROJECTS}/{plan_folder}/plan.md"]
    if require_authorized and brief["state"] != "running":
        return [f"**Run start:** pointed lane brief must be running to launch; it is {brief['state']}"]
    return []



LANE_ACTIVE_STATES = ("prepared", "running", "paused")


def _running_lane_pointer(root, inputs, text):
    """True when the inputs.md Run start line links a lane brief whose State is running (contract §3, §5)."""
    from records import is_lane_brief, lane_brief, run_start_briefs
    for target in run_start_briefs(text, inputs):
        brief = root / target
        if LANE_BRIEF_PATH.fullmatch(target) and brief.is_file():
            body = brief.read_text(encoding="utf-8")
            if is_lane_brief(body) and lane_brief(body, target)["state"] == "running":
                return True
    return False


def _lane_brief_files(root):
    """Parsed lane briefs under releases/*/briefs/, keyed by root-relative path; files without **Lane:** are ignored."""
    from records import is_lane_brief, lane_brief
    briefs = {}
    for path in sorted((root / RELEASES).glob("*/briefs/*.md")):
        text = path.read_text(encoding="utf-8")
        if is_lane_brief(text):
            relative = path.relative_to(root).as_posix()
            briefs[relative] = lane_brief(text, relative)
    return briefs


OPENED_RECORD_FROM = 18


def _unopened_releases(root, brief):
    """A running or paused lane needs every Draft release it serves to have opened: a named Lead and an **Opened:** record."""
    from records import release_brief
    messages = []
    for number in brief["releases"]:
        # Releases before 18 opened before the **Opened:** record existed (Release 18 Lead, 12 Dec 2026).
        if int(number) < OPENED_RECORD_FROM:
            continue
        release_file = root / RELEASES / f"{number}.md"
        if not release_file.is_file():
            continue
        release = release_brief(release_file.read_text(encoding="utf-8"), strict=False, root=root)
        if release["state"] != "Draft":
            continue
        missing = [field for field, value in (("**Release lead:**", release["lead"]), ("**Opened:**", release["opened"]))
                   if not value or value.lower().startswith("not yet")]
        if missing:
            messages.append(f"the lane is {brief['state']} but Release {number} has not opened ({' and '.join(missing)} not set on "
                            f"{RELEASES}/{number}.md); the owner names the Lead and opens the release before any of its lanes runs "
                            "(agent/shared/workstreams/scope-release.md#procedure)")
    return messages


def _lane_briefs(context):
    from records import LANE_PLAN_FILE, release_brief, run_start_briefs
    root = context.root
    briefs = _lane_brief_files(root)
    errors = []
    lanes = {}
    active = {}
    for relative, brief in briefs.items():
        prefix = f"{relative}: "
        errors.extend(prefix + message for message in brief["errors"])
        number = Path(relative).relative_to(RELEASES).parts[0]
        stem = Path(relative).stem
        lane = brief["lane"]
        if lane and lane != stem:
            errors.append(prefix + f"**Lane:** {lane} differs from the file name {stem}; the lane slug is the file name without .md")
        if lane:
            lanes.setdefault(lane, []).append(relative)
        if brief["releases"] and str(brief["releases"][0]) != number:
            errors.append(prefix + f"the first **Releases:** number {brief['releases'][0]} differs from the path's release {number}")
        for row in brief["plans"]:
            plan = row["path"]
            if plan is None or not LANE_PLAN_FILE.fullmatch(plan) or not (root / plan).is_file():
                errors.append(prefix + f"Plans and order row {row['label']} does not link an existing {PROJECTS}/<PP>-<slug>/plan.md")
                continue
            folder = Path(plan).parent.name
            release = row["release"]
            if release is not None and release not in brief["releases"]:
                errors.append(prefix + f"{plan}: Release {release} is not in this brief's **Releases:** line")
            if release is not None:
                release_file = root / RELEASES / f"{release}.md"
                if not release_file.is_file():
                    errors.append(prefix + f"{plan}: {RELEASES}/{release}.md does not exist, so the plan is in no Release {release}")
                else:
                    included = {item["folder"] for item in release_brief(release_file.read_text(encoding="utf-8"), strict=False, root=root)["plans"]}
                    if folder not in included:
                        errors.append(prefix + f"{plan}: not in {RELEASES}/{release}.md ## Included plans; list the plan there or fix the Release cell")
            if brief["state"] in LANE_ACTIVE_STATES:
                active.setdefault(folder, []).append(relative)
            if brief["state"] == "done":
                import lifecycle
                from records import project_fields
                status = project_fields((root / plan).read_text(encoding="utf-8")).get("Status")
                if status not in lifecycle.terminal():
                    errors.append(prefix + f"{plan}: Status is {status} while the lane is done; a done lane's plans are done or cancelled, "
                                  "and a plan that moves to another lane or the Lead leaves this brief's Plans and order")
            if brief["state"] in ("running", "paused"):
                inputs = f"{PROJECTS}/{folder}/inputs.md"
                inputs_file = root / inputs
                text = inputs_file.read_text(encoding="utf-8") if inputs_file.is_file() else ""
                if relative not in run_start_briefs(text, inputs):
                    errors.append(prefix + f"{inputs}: the **Run start:** line must link this lane brief ({relative}) while the lane is {brief['state']}")
        if brief["state"] in ("running", "paused"):
            errors.extend(prefix + message for message in _unopened_releases(root, brief))
    for lane, paths in sorted(lanes.items()):
        if len(paths) > 1:
            for relative in paths:
                others = ", ".join(other for other in paths if other != relative)
                errors.append(f"{relative}: lane {lane} is also in {others}; a lane slug names one brief")
    for folder, paths in sorted(active.items()):
        owners = sorted(set(paths))
        if len(owners) > 1:
            errors.append(f"{PROJECTS}/{folder}/plan.md: in more than one active lane brief ({', '.join(owners)}); a plan belongs to one lane")
    return errors


def _listed(names):
    """`a`, `a and b`, or `a, b and c`."""
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _pack_pr_dispatch(context):
    """A lane's pack cards must be dispatchable before a pass refuses them (16 Dec 2026: Steerable
    Motion lost 14 of 42 cards while every check passed): the dispatcher reads each repository a
    plan routes by pack PR from the **Pack-PR proof venue:** Roles line of the brief deploying the
    plan, in backticks and nowhere else; and each card `task ready` offers that names such a
    repository belongs to a plan recording its pinned revision."""
    from types import SimpleNamespace
    import lifecycle
    import task_dispatch as dispatch
    from otto.config import load_workspace
    from otto_dev import _dev_context, _dev_unoffered
    from ember_runner import pack_pr_route

    root = context.root
    try:
        workspace = load_workspace(root, validate_registrations=False)
    except (OSError, ValueError) as exc:
        return [f"pack-pr dispatch: {exc}"]
    errors, briefs = [], {}
    for path in sorted((root / PROJECTS).glob("*/plan.md")):
        try:
            ctx = _dev_context(workspace, SimpleNamespace(plan=path.parent.name))
            if ctx.fields["Status"] in lifecycle.terminal():
                continue
            # The brief a pass reads the venue from, read as the pass reads it: the plan's own lane
            # brief, or for a plan with no lane of its own the one lane brief whose Dispatcher line
            # lists it.
            brief = dispatch.dispatch_brief(ctx)
        except (ValueError, OSError):
            continue  # An unreadable plan or an ambiguous dispatcher is another check's diagnostic.
        route = pack_pr_route(ctx)
        if brief:
            briefs.setdefault(brief[0], (brief[1], {}))[1][ctx.number] = route
        if route:
            inputs = (ctx.path / "inputs.md").as_posix()
            for row in ctx.rows:
                # Only a card `task ready` offers: a review, a row carried to a later release, on a
                # recorded hold or the owner's to run is never refused.
                if _dev_unoffered(ctx, row):
                    continue
                unpinned = dispatch.unpinned_pack_repositories(ctx, row)
                if unpinned:
                    names = ", ".join(f"`{route[repo]}`" for repo in unpinned)
                    errors.append(f"{(ctx.path / 'tasks.md').as_posix()}: {row.task_id} names {names}, which the plan routes "
                                   f"by pack PR, but {inputs} records no single pinned revision for "
                                   f"{'it' if len(unpinned) == 1 else 'them'}, so a grant_ready pass refuses the card; "
                                   f"{dispatch.pin_record(ctx, unpinned)}")
    for relative, (text, plans) in sorted(briefs.items()):
        plain = dispatch.plain_venues(text)
        if plain:
            errors.append(f"{relative}: **Pack-PR proof venue:** names {_listed(plain)} outside backticks, where the "
                           "dispatcher reads no repository; put repository names in backticks")
        venues = dispatch.pack_pr_venues(text)
        routed = {repo: name for names in plans.values() for repo, name in names.items()}
        missing = {repo: name for repo, name in routed.items() if repo not in venues}
        if missing:
            numbers = sorted(number for number, names in plans.items() if names.keys() & missing.keys())
            errors.append(f"{relative}: no **Pack-PR proof venue:** line under ## Roles names "
                           f"{_listed(f'`{name}`' for name in sorted(missing.values()))} in backticks, which "
                           f"Plan{'s' if len(numbers) != 1 else ''} {_listed(str(number) for number in numbers)} route"
                           f"{'' if len(numbers) != 1 else 's'} by pack PR, so the dispatcher refuses every card "
                           f"writing there (missing focused proof workflow or repository access); name each "
                           f"repository in backticks on a Roles line, e.g. - **Pack-PR proof venue:** "
                           f"{_listed(f'`{name}`' for name in sorted(set(routed.values())))}, "
                           f"each proving on its own PR checks.")
    return errors


def _strategy_consistency(context):
    from check_docs import read, STRATEGY, strategy_errors
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    release_folder = root / RELEASES
    release_docs = {p.name: read(root, p.relative_to(root)) for p in release_folder.glob('*.md') if re.fullmatch(RELEASE_ID, p.stem)}
    try:
        errors.extend(strategy_errors(read(root, STRATEGY), release_docs, root=root))
    except OSError as exc:
        errors.append(f'strategy.md: {exc}')
    return errors


def _catalog_paths(context):
    from check_docs import read, PLAN_FOLDER, unnamed_active_owners
    root = context.root
    if not _catalog_ready(context):
        return []
    from records import projects
    try:
        rows = projects(root)
    except (OSError, ValueError, IndexError):
        return []
    return unnamed_active_owners(rows)


def _gap_structure(context):
    from check_docs import read, GAP_NAME, parse_gap_relationships, route_issues
    from gap_relationships import gap_metadata
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    gaps = sorted((root / GAPS).glob('*.md'))
    gap_ids = set()
    for file in gaps:
        match = GAP_NAME.fullmatch(file.name)
        if not match:
            errors.append(f'bad gap filename: {file.name}')
            continue
        gap_id = match.group(1)
        if gap_id in gap_ids:
            errors.append(f'duplicate gap ID: {gap_id}')
        gap_ids.add(gap_id)
        text = read(root, file.relative_to(root))
        if not text.startswith(f'# {gap_id} —'):
            errors.append(f'{file.name}: title must start with gap ID')
        for field in ['**Aspiration:**', '**Assessment:**', '## Desired state', '## Current state', '## Gap', '## Closure evidence', '## Sources and reassessment']:
            if field not in text:
                errors.append(f'{file.name}: missing {field}')
        try:
            parse_gap_relationships(gap_metadata(text), root / VISION)
        except ValueError as exc:
            errors.append(f'{file.name}: {exc}')
        plan_texts = {p.parent.name: read(root, p.relative_to(root)) for p in (root / PROJECTS).glob('*/plan.md')}
        errors.extend(route_issues(file.name, gap_id, text, plan_texts))

    return errors


def _plan_files(context):
    from check_docs import read, GAP_NAME, plan_gap_ids
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    actual = set(Path(PROJECTS) / p.parent.name / 'plan.md' for p in (root / PROJECTS).glob('*/plan.md'))
    gap_ids = {m.group(1) for p in (root / GAPS).glob('*.md') if (m := GAP_NAME.fullmatch(p.name))}
    for plan in sorted(actual):
        for name in ('plan.md', 'tasks.md', 'inputs.md'):
            if not (root / plan.parent / name).is_file():
                errors.append(f'{plan.parent}: missing {name}')
        body = read(root, plan)
        try:
            refs = plan_gap_ids(body)
            for gap in refs:
                if gap not in gap_ids:
                    errors.append(f'{plan}: unknown vision gap {gap}')
        except ValueError as exc:
            errors.append(f'{plan}: {exc}')
    return errors


def _subjects(context):
    from check_docs import read, parse_subject
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    # Do not let pillar and principle docs quietly drift into unrelated prose
    # structures. Both are edited from one authoring template and parsed by
    # the public Vision exporter.
    for folder, prefix in (('pillars', 'Pillar'), ('principles', 'Principle')):
        entries = sorted((root / VISION / folder).glob('*.md'))
        if len(entries) != 4:
            errors.append(f'{VISION}/{folder}: expected exactly four canonical elements')
        for file in entries:
            relative = file.relative_to(root)
            try:
                parse_subject(read(root, relative), relative.as_posix())
            except ValueError as exc:
                errors.append(str(exc))
    return errors


def _obsolete_sources(context):
    from check_docs import read
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    for stale in ('AGENTS.md', 'visions', f'{VISION}/vision.md', f'{VISION}/principles.md', f'{VISION}/gaps.md',
                  'skills', 'sync.sh'):
        if ((root / stale).exists()
                or stale in ('skills', 'sync.sh') and (root / stale).is_symlink()):
            errors.append(f'obsolete source must be removed: {stale}')
    return errors


def _canonical_principles(context):
    from check_docs import read
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    expected_principles = {'local-first-cloud-capable', 'open-by-design', 'in-the-creators-control', 'eliminate-needless-technical-wrangling'}
    actual_principles = {p.stem for p in (root / f'{VISION}/principles').glob('*.md')}
    if actual_principles != expected_principles:
        errors.append(f'expected four canonical principle pages, got {sorted(actual_principles)}')
    return errors


def _obsolete_templates(context):
    from check_docs import read, obsolete_template_paths
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    errors.extend(obsolete_template_paths(root))
    return errors


def _agent_tests(context):
    from agent_tests import validate
    return validate(context.root)


def _ledger_git_root(root):
    """Check repository metadata without spawning Git for the history warning."""
    try:
        checkout = Path(root).resolve()
        git_path = checkout / '.git'
        if git_path.is_dir():
            return (git_path / 'HEAD').is_file()
        if not git_path.is_file():
            return False
        marker = git_path.read_text(encoding='utf-8').strip()
        if not marker.startswith('gitdir: '):
            return False
        git_dir = Path(marker[8:])
        if not git_dir.is_absolute():
            git_dir = checkout / git_dir
        return (git_dir.resolve() / 'HEAD').is_file()
    except (OSError, UnicodeError, ValueError):
        return False


def _ledger(context):
    from check_docs import ledger_errors, ledger_history_errors
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    errors.extend(ledger_errors(root, pin_snapshot=True))
    if context.base:
        errors.extend(ledger_history_errors(root, context.base))
    elif _ledger_git_root(root):
        errors.extend(ledger_history_errors(root, "HEAD"))
    return errors


def _rule_homes(context):
    from rule_homes import errors
    return errors(context.root)


def _markdown_links(context):
    from check_docs import read, CATALOG, README, local_links
    root = context.root
    if not _catalog_ready(context):
        return []
    errors = []
    mandatory = [README, CATALOG, Path(f'{VISION}/README.md'),
                 Path(f'{VISION}/templates/subject.md'),
                 Path('CONTRIBUTING.md'),
                 Path(f'{PACK_TEMPLATES}/plan.md'), Path('docs/project-format.md'),
                 Path('docs/contribution-design-principles.md'),
                 Path('docs/contribution-workflow.md'), Path('docs/contribution-automation-setup.md'),
                 Path(TEMPLATE_LIBRARY) / 'product-pr/review.md']
    # Every Markdown file must be current. No grandfathered dead references.
    # Product evidence and old task cards must either have valid local links
    # or be removed/replaced by their authoritative project source.
    mandatory += _markdown_paths(root, root / SKILLS_OUTPUT)
    # Only the repository's own files: a virtualenv or other untracked folder
    # inside a checkout (.venv/…/site-packages) carries third-party Markdown.
    try:
        listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
                                capture_output=True, check=True).stdout
        tracked = {Path(raw.decode("utf-8", "surrogateescape")) for raw in listed.split(b"\0") if raw}
    except (OSError, subprocess.CalledProcessError):
        tracked = None  # Outside git: keep every path.
    if tracked:
        mandatory = [path for path in mandatory
                     if (path.relative_to(root) if path.is_absolute() else path) in tracked]
    for path in sorted(set(mandatory)):
        errors.extend(local_links(root, path))

    return errors


def _link_anchors(context):
    """Use Otto's anchor engine with Dev's configured target domain."""
    target_roots = "|".join(re.escape(path) for path in (AGENT, *TEMPLATE_ROOTS))
    anchor_targets = rf"(?:{target_roots})/.+\.md|docs/[^/]+\.md"
    return _otto_link_anchors(context, anchor_targets, excluded=context.root / SKILLS_OUTPUT,
                              markdown_only=True)


def _public_vision(context):
    import export_public_vision
    try:
        page = export_public_vision.build(context.root, '0000000000000000000000000000000000000000')
    except (ValueError, OSError) as exc:
        return [f'public vision content: {exc}']
    return []



def _workstream_structure(context):
    from agent_documents import validate_documents
    from views import agent_index_errors
    errors = validate_documents(context.root)
    return errors if errors else agent_index_errors(context.root)


def _generated_views(context):
    import views
    declared, errors = views.views_for(context.root)
    errors = [f'shared blocks: {message}' for message in errors]
    if not context.base:
        return errors
    for view in declared:
        try:
            if views.touched(view, context.root, context.base):
                errors.extend(views.check_view(view, context.root))
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            errors.append(f'view {view.name}: cannot check {view.target}: {exc}; '
                          f'{view.target} is generated from {", ".join(view.sources)}, so fix any error there, '
                          'then run python3 scripts/astrid_dev.py sync')
    if _catalog(context):
        errors = [message for message in errors if not message.startswith(("view plan-catalog ", "view plan-catalog:"))]
    # The legacy public-vision rule owns diagnostics for these two targets.
    legacy_errors = _public_vision(context)
    if legacy_errors:
        errors = [message for message in errors
                  if not message.startswith(('view public-vision ', 'view public-vision:',
                                             'view root-vision-summary ', 'view root-vision-summary:'))]
    return errors


def _tracked_generated_skills(context):
    """Refuse tracked generated skill output: SKILL.md anywhere, or anything under .generated/."""
    try:
        result = subprocess.run(["git", "-C", str(context.root), "ls-files", "-z"], capture_output=True)
    except OSError as exc:
        return [f"cannot list tracked files with git ls-files: {exc}"]
    if result.returncode != 0:
        if b"not a git repository" in result.stderr:
            return []  # A tree outside git has no tracked files to refuse.
        return [f"cannot list tracked files with git ls-files: {result.stderr.decode('utf-8', 'replace').strip()}"]
    listed = result.stdout
    errors = []
    for raw in listed.split(b"\0"):
        path = raw.decode("utf-8", "surrogateescape")
        parts = path.split("/")
        if not path or not (parts[-1] == "SKILL.md" or parts[0] == ".generated" or Path(path).is_relative_to(SKILLS_OUTPUT)):
            continue
        errors.append(f"{path}: generated skill packages must not be tracked; "
                      f"edit the {AGENT}/ source and rebuild with python3 scripts/astrid_dev.py skills build")
    return errors


def _completion_impl(context):
    import check_completion as gate
    before = gate.project_statuses(context.root, context.base)
    after = gate.project_statuses(context.root)
    changes = gate.transitions_to_done(before, after)
    if not changes:
        return []
    errors = gate.check_pr(changes, _body(context), context.root)
    return errors

def _boundary_impl(context):
    import check_gap_boundaries as gate
    from gap_relationships import gap_metadata, parse_gap_aspirations
    from otto.markdown import read_text
    required = gate.affected_gaps(context.base, context.root)
    if not required:
        return []
    body = _body(context)
    expected = {}
    for gap_id in sorted(required):
        paths = list((context.root / GAPS).glob(gap_id + '-*.md'))
        if len(paths) > 1:
            raise ValueError(f'{gap_id}: duplicate gap files')
        if paths:
            meta = gap_metadata(read_text(context.root, paths[0].relative_to(context.root)))
            expected[gap_id] = parse_gap_aspirations(meta, context.root / VISION)
        else:
            expected[gap_id] = None
    return gate.check_pr(required, body, expected)


def _planning_impl(context):
    import check_project_planning as gate
    from otto.markdown import read_text
    names = gate.changed_projects(context.base, context.root)
    errors = []
    for name in sorted(names):
        errors.extend(gate.validate_pack(name, read_text(context.root, Path(PROJECTS) / name / 'inputs.md')))
    return errors


def _pack_shape_impl(context):
    import pack_shape as gate
    root = context.root
    shape = gate.template_shape(root)
    errors = []
    for name in gate.new_packs(context.base, root):
        errors.extend(gate.shape_errors(name, shape, root))
    return errors


def _completion(context):
    try:
        return _completion_impl(context)
    except (OSError, ValueError) as exc:
        return [f"completion gate: {exc}"]


def _boundary(context):
    try:
        return _boundary_impl(context)
    except (OSError, ValueError) as exc:
        return [f"gap boundary gate: {exc}"]


def _planning(context):
    try:
        return _planning_impl(context)
    except (OSError, ValueError) as exc:
        return [f"project evidence: {exc}"]


def _pack_shape(context):
    try:
        return _pack_shape_impl(context)
    except (OSError, ValueError) as exc:
        return [f"can't check new packs against the templates: {exc}; if the base revision is missing, fetch the PR base, then run the check again"]


def _project_delivery(context: Context) -> list[str]:
    from project_delivery import load_delivery

    try:
        load_delivery(context.root)
    except (ValueError, OSError) as exc:
        return [str(exc)]
    return []


def _workspace_roots(context):
    """Report absent or empty authored record roots without assuming their names."""
    errors = []
    for name in ("projects", "releases", "vision"):
        relative = _SETTINGS.relative_path(name)
        folder = context.root / relative
        if not folder.is_dir():
            errors.append(f"{relative.as_posix()}: missing directory")
        elif not any(folder.iterdir()):
            errors.append(f"{relative.as_posix()}: empty directory")
    return errors


REGISTRY: tuple[Check, ...] = (
    Check('workspace-roots', 'always', 'Require nonempty authored record roots', _workspace_roots),
    Check('plan-catalog', 'always', 'Parse the plan catalog', _catalog),
    Check('run-start-structure', 'always', 'Validate new or edited outside-lane Run start declarations', _run_start_structure),
    Check('unique-project-numbers', 'always', 'Require unique project numbers', _unique_project_numbers),
    Check('release-documents', 'always', 'Validate release documents', _release_documents),
    Check('release-carry', 'always', 'Validate release move records and the generated Moved in and out sections', _release_carry),
    Check('active-plans-in-releases', 'always', 'Require every active plan in an unpublished release brief', _active_plans_in_releases),
    Check('review-limits', 'always', "Require every active plan's review rows to state a maximum and its Review rounds line to be agreed", _review_limits),
    Check('task-table-integrity', 'pr', "Require active and queued plans' task tables to be whole: no hidden, malformed or duplicate rows", _task_table_integrity),
    Check('lane-briefs', 'always', 'Validate lane briefs: shape, plans, releases, active lanes and Run start pointers', _lane_briefs),
    Check('pack-pr-dispatch', 'always', "Require each pack-PR repository a plan routes to be named in backticks on the venue line of the brief deploying it, and pinned for every ready card naming it", _pack_pr_dispatch),
    Check('strategy-consistency', 'always', 'Validate strategy structure and release kinds', _strategy_consistency),
    Check('catalog-paths', 'always', 'Validate catalog paths', _catalog_paths),
    Check('gap-structure', 'always', 'Validate gap structure', _gap_structure),
    Check('plan-files', 'always', 'Validate plan files', _plan_files),
    Check('subjects', 'always', 'Validate subjects', _subjects),
    Check('obsolete-sources', 'always', 'Validate obsolete sources', _obsolete_sources),
    Check('canonical-principles', 'always', 'Validate canonical principles', _canonical_principles),
    Check('obsolete-templates', 'always', 'Validate obsolete templates', _obsolete_templates),
    Check('agent-tests', 'always', 'Validate agent-test cases: fields, sections, covered files, chains and results', _agent_tests),
    Check('ledger', 'always', 'Validate ledger', _ledger),
    Check('rule-homes', 'always', "Require templates to link each shared rule's home, not leave it blank", _rule_homes),
    Check('markdown-links', 'always', 'Validate markdown links', _markdown_links),
    Check('link-anchors', 'always', 'Validate links to headings in agent documents, templates and top-level docs', _link_anchors),
    Check('public-vision-content', 'always', 'Validate public vision source content', _public_vision),
    Check('workstream-structure', 'always', 'Validate canonical agent contracts, routing ownership and declared indexes', _workstream_structure),
    Check('project-delivery', 'always', 'Validate authored project-delivery relationships', _project_delivery),
    Check('generated-views', 'pr', 'Validate generated views that a pull request changes', _generated_views),
    Check('generated-skills-untracked', 'always', 'Refuse tracked SKILL.md files and .generated/ output', _tracked_generated_skills),
    Check('completion-assessment', 'pr', 'Require evidence for plans newly marked done', _completion),
    Check('gap-boundary-assessment', 'pr', 'Require a first-principles assessment for redefined gaps', _boundary),
    Check('project-planning-evidence', 'pr', 'Validate planning evidence for new or opted-in projects', _planning),
    Check('pack-shape', 'pr', 'Check that new project packs follow the templates', _pack_shape),
)
