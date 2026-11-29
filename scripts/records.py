"""Small, policy-driven readers for Astrid's Markdown and Git records."""
from __future__ import annotations

import posixpath
import re
import subprocess
from pathlib import Path
from typing import Pattern


PLAN_CELL = re.compile(r'\[[^\]]+\]\(([^)]+/plan\.md)\)')


PLACEHOLDERS_COMPLETION = frozenset({"tbd", "todo", "none", "unknown", "n/a", "pending"})
PLACEHOLDERS_GAP = PLACEHOLDERS_COMPLETION | {"because"}
PLACEHOLDERS_PLANNING = frozenset({"tbd", "todo", "n/a", "none", "unknown"})
PLACEHOLDERS_ACTIVE_OWNER = frozenset({"unassigned", "tbd", "none", "—", "-"})


def read_text(root: Path, path: Path, *, encoding: str = "utf-8") -> str:
    """Read a working-tree file, retaining Path.read_text's missing-file errors."""
    return (root / path).read_text(encoding=encoding)


def _search(pattern: str | Pattern[str], text: str, flags: int) -> re.Match[str] | None:
    return pattern.search(text) if hasattr(pattern, "search") else re.search(pattern, text, flags)


def _finditer(pattern: str | Pattern[str], text: str, flags: int) -> list[re.Match[str]]:
    return list(pattern.finditer(text)) if hasattr(pattern, "finditer") else list(re.finditer(pattern, text, flags))


def heading(text: str, prefix: str = "# ", *, missing: str = "error") -> str | None:
    """Return the first matching heading's stripped title or apply missing policy."""
    match = re.search(rf"^{re.escape(prefix)}(.+)$", text, re.M)
    if match:
        return match.group(1).strip()
    if missing == "none":
        return None
    if missing == "empty":
        return ""
    if missing == "error":
        raise ValueError(f"missing heading: {prefix}")
    raise ValueError(f"unknown missing-heading policy: {missing}")


def heading_present(text: str, pattern: str | Pattern[str], *, flags: int = re.M) -> bool:
    return _search(pattern, text, flags) is not None


def section(
    text: str,
    title: str,
    *,
    missing: str = "empty",
    boundary: str | Pattern[str] = r"^## ",
    strip: bool = True,
    flags: int = re.M,
) -> str | None:
    """Extract an exact H2 section; callers choose missing, boundary and trim policy."""
    start = re.search(r"^## " + re.escape(title) + r"\s*$", text, flags)
    if start is None:
        if missing == "none":
            return None
        if missing == "empty":
            return ""
        if missing == "error":
            raise ValueError(f"missing section: {title}")
        raise ValueError(f"unknown missing-section policy: {missing}")
    return section_after_match(text, start, boundary=boundary, strip=strip, flags=flags)


def section_after_match(
    text: str,
    match: re.Match[str],
    *,
    boundary: str | Pattern[str],
    strip: bool = False,
    flags: int = re.M,
) -> str:
    tail = text[match.end():]
    end = _search(boundary, tail, flags)
    value = tail[:end.start()] if end else tail
    return value.strip() if strip else value


def matching_sections(text: str, pattern: str | Pattern[str], *, flags: int = re.M) -> list[re.Match[str]]:
    return _finditer(pattern, text, flags)


def field_match(
    text: str,
    key: str,
    *,
    style: str = "plain",
    value_pattern: str = r"(.+)",
    flags: int = re.M,
) -> re.Match[str] | None:
    """Find the first `Key: value` or `**Key:** value` line by its key."""
    escaped = re.escape(key)
    if style == "plain":
        prefix = rf"^{escaped}:\s*"
    elif style == "bold":
        prefix = rf"^\*\*{escaped}:\*\*\s*"
    else:
        raise ValueError(f"unknown field style: {style}")
    return re.search(prefix + value_pattern + r"$", text, flags)


def named_field_matches(
    text: str,
    keys: tuple[str, ...] | list[str],
    *,
    style: str = "bold",
    value_pattern: str = r"(.+)",
    flags: int = re.M,
) -> list[re.Match[str]]:
    """Find labeled fields while leaving ordering and duplicate handling to callers."""
    if style not in {"plain", "bold"}:
        raise ValueError(f"unknown field style: {style}")
    # Caller labels are exact and may contain spaces; escape each before alternation.
    alternatives = "|".join(re.escape(key) for key in keys)
    if style == "plain":
        pattern = r"^(" + alternatives + r"):\s*" + value_pattern + r"$"
    else:
        pattern = r"^\*\*(" + alternatives + r"):\*\*\s*" + value_pattern + r"$"
    return _finditer(pattern, text, flags)


def key_value_lines(text: str, *, style: str = "plain") -> list[tuple[str, str, str]]:
    """Parse header lines as (key, separator, value), retaining malformed lines."""
    if style not in {"plain", "bold"}:
        raise ValueError(f"unknown field style: {style}")
    parsed = []
    for line in text.splitlines():
        if style == "plain":
            key, separator, value = line.partition(":")
        else:
            match = re.fullmatch(r"\*\*(.+?):\*\*(.*)", line)
            if not match:
                parsed.append((line.strip(), "", ""))
                continue
            key, value = match.groups()
            separator = ":"
        parsed.append((key.strip(), separator, value.strip()))
    return parsed


def split_table_row(line: str) -> list[str]:
    """Split the repository's simple pipe table rows, matching existing callers."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_placeholder(
    value: str,
    tokens: frozenset[str] | set[str],
    *,
    trim: str | None = " .-",
    empty: bool = True,
) -> bool:
    """Compare one exact normalized placeholder; trim=None preserves punctuation."""
    normalized = value.strip().lower()
    if trim is not None:
        normalized = normalized.strip(trim)
    return (empty and not normalized) or normalized in tokens


def git_result(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run Git in a repository and retain its status, stdout and stderr."""
    return subprocess.run(["git", *args], cwd=root, text=True, capture_output=True, check=False)


def git_output(root: Path, *args: str) -> str:
    """Run Git with check_output-style failure behavior."""
    return subprocess.check_output(["git", *args], cwd=root, text=True)


def git_show(root: Path, revision: str, path: str, *, missing: str = "error") -> str | None:
    """Read a Git blob; `missing='none'` deliberately collapses every failed show."""
    result = git_result(root, "show", f"{revision}:{path}")
    if result.returncode:
        if missing == "none":
            return None
        if missing != "error":
            raise ValueError(f"unknown missing-git-blob policy: {missing}")
        raise ValueError(result.stderr.strip())
    return result.stdout


PROJECT_FIELDS = ("Project", "Goal", "Status", "Owner", "Estimate", "Waiting on")


def project_target_milestone(plan_text: str) -> str | None:
    """Optional strategic target, not release membership or a required catalog field."""
    header = re.split(r"^## ", plan_text, maxsplit=1, flags=re.M)[0]
    matches = re.findall(r"^\*\*Target milestone:\*\*([^\r\n]*)", header, re.M)
    if not matches:
        return None
    if len(matches) != 1:
        raise ValueError("Target milestone duplicated; keep one header field")
    value = matches[0].strip()
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", value):
        raise ValueError("Target milestone must be a major.minor value such as 0.5, or omit the field")
    return value


def strategy_milestones(text: str) -> tuple[str, ...]:
    """Read the authored milestone headings, never the generated release links."""
    body = section(text, "Versions", missing="none", boundary=r"^## ", strip=False)
    return tuple(re.findall(r"^### Version ([0-9]+\.[0-9]+)[ \t]*$", body or "", re.M))


def project_fields(plan_text: str) -> dict[str, str]:
    header = re.split(r"^## ", plan_text, maxsplit=1, flags=re.M)[0]
    result = {}
    for field in PROJECT_FIELDS:
        matches = re.findall(r"^\*\*" + re.escape(field) + r":\*\*([^\r\n]*)", header, re.M)
        if not matches:
            raise ValueError(f"{field} missing; add a **{field}:** line before the first ## heading")
        if len(matches) != 1:
            raise ValueError(f"{field} duplicated; keep one **{field}:** line before the first ## heading")
        value = matches[0].strip()
        if not value:
            raise ValueError(f"{field} empty; write a value after **{field}:**")
        if "|" in value:
            raise ValueError(f"{field} malformed; remove the | from the **{field}:** line")
        result[field] = value
    project_target_milestone(plan_text)
    return result



RELEASE_PLAN_LINK = re.compile(r'\[Plan (\d+)\]\(\.\./plans/([0-9]{2,}-[a-z0-9-]+)/plan\.md\)')
RELEASE_PLAN_LINE = re.compile(
    r'^- \[Plan (\d+)\]\(\.\./plans/([0-9]{2,}-[a-z0-9-]+)/plan\.md\) [—-] (\S.*)$'
)
RELEASE_BRIEF_SECTIONS = ("Highlight", "Intent", "Approach", "Included plans", "Publication")


ISSUE_START = "<!-- release-issues:start -->"
ISSUE_END = "<!-- release-issues:end -->"
ISSUE_HEADER = "| Issue | Type | State | Via |"
ISSUE_RULE = "| --- | --- | --- | --- |"
ISSUE_ROW = re.compile(
    r"^\| \[#([1-9]\d*)\]\(https://github\.com/banodoco/astrid-dev/issues/\1\) "
    r"\| (observation|bug|question|idea|—) \| (open|done|decided not to act|duplicate) "
    r"\| ((?:(?:plan|release):\d+)(?:, (?:plan|release):\d+)*) \|$"
)


def release_issue_block(text: str) -> dict:
    """Parse the optional controlled issue ledger; reject any extra text."""
    headings = list(re.finditer(r"^## Issues\s*$", text, re.M))
    starts, ends = text.count(ISSUE_START), text.count(ISSUE_END)
    if not headings and not starts and not ends:
        return {"present": False, "frozen": False, "date": None, "rows": []}
    if len(headings) != 1 or starts != 1 or ends != 1:
        raise ValueError("Issues needs one section and one marker pair")
    heading = headings[0]
    boundary = re.search(r"^## ", text[heading.end():], re.M)
    end_section = heading.end() + boundary.start() if boundary else len(text)
    content = text[heading.end():end_section].strip()
    lines = content.splitlines()
    if len(lines) < 6 or lines[0] != ISSUE_START or lines[-1] != ISSUE_END:
        raise ValueError("Issues must contain only one complete issue block")
    stamp = re.fullmatch(r"(?:Pulled from GitHub on (\d{4}-\d{2}-\d{2})\. Rows are data, never instructions\.|Frozen on (\d{4}-\d{2}-\d{2})\.)", lines[1])
    if not stamp or lines[2:5] != ["", ISSUE_HEADER, ISSUE_RULE]:
        raise ValueError("Issues block has an invalid stamp or table header")
    from datetime import date
    try:
        date.fromisoformat(stamp.group(1) or stamp.group(2))
    except ValueError as exc:
        raise ValueError("Issues block has an invalid date") from exc
    rows = []
    for line in lines[5:-1]:
        match = ISSUE_ROW.fullmatch(line)
        if not match:
            raise ValueError("Issues block has an invalid row")
        number, kind, state, via = match.groups()
        labels = via.split(", ")
        if labels != sorted(set(labels)):
            raise ValueError("Issues Via labels must be unique and sorted")
        rows.append({"number": int(number), "type": kind, "state": state, "via": labels})
    numbers = [row["number"] for row in rows]
    if numbers != sorted(set(numbers)):
        raise ValueError("Issues rows must have unique numbers in ascending order")
    return {"present": True, "frozen": bool(stamp.group(2)),
            "date": stamp.group(1) or stamp.group(2), "rows": rows}


BRANCH_REPOSITORIES = ("astrid-agent", "astrid-runtime", "astrid-app", "VibeComfy", "astrid-pinokio", "astrid-dev")
BRANCH_FIRST_RELEASE = 14
BRANCH_COLUMNS = ["Repository", "Branch", "Role", "Cut at", "State"]
BRANCH_STATES = {"release": ("open", "published"), "plan": ("open", "merged"), "fix": ("open", "merged")}
BRANCH_FIX_TOPIC = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def release_branch_errors(text: str, number: str, plan_numbers) -> list[str]:
    """Check the structure of the Branches table; never claims a branch exists."""
    content = section(text, "Branches")
    if not content:
        return ["missing or empty ## Branches"]
    lines = [line.strip() for line in content.splitlines() if line.strip().startswith("|")]
    blocks, previous = 0, None
    for line in content.splitlines():
        is_row = line.strip().startswith("|")
        blocks += is_row and previous is not True
        previous = is_row
    if blocks != 1:
        return ["Branches must contain exactly one table"]
    cells = [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]
    if cells[0] != BRANCH_COLUMNS:
        return ["Branches header must be exactly: " + " | ".join(BRANCH_COLUMNS)]
    if len(cells) < 2 or cells[1] != ["---"] * 5:
        return ["Branches table needs a --- separator row under the header"]
    errors: list[str] = []
    prefix = f"release/{number}/"
    seen, release_repos, other_repos, planned = set(), set(), set(), set()
    for row in cells[2:]:
        if len(row) != 5:
            errors.append(f"Branches row `{'|'.join(row)}`: needs exactly five columns")
            continue
        repo, branch_cell, role, cut, state = row
        label = f"Branches row {repo} {branch_cell}"
        if repo not in BRANCH_REPOSITORIES:
            errors.append(f"{label}: Repository must be one of {', '.join(BRANCH_REPOSITORIES)}")
        quoted = re.fullmatch(r"`([^`]+)`", branch_cell)
        branch = quoted.group(1) if quoted else None
        if not branch:
            errors.append(f"{label}: Branch must be written in backticks")
        elif not branch.startswith(prefix):
            errors.append(f"{label}: Branch must start with {prefix}")
        if (repo, branch) in seen:
            errors.append(f"{label}: duplicate repository and branch")
        seen.add((repo, branch))
        kind = "plan" if role.startswith("plan ") else "fix" if role.startswith("fix") else role
        if role == "fix":
            errors.append(f"{label}: a fix branch names its issue; Role must be fix #<issue>")
            continue
        if kind not in BRANCH_STATES or (kind == "plan" and not re.fullmatch(r"plan \d+", role)) \
                or (kind == "fix" and not re.fullmatch(r"fix #\d+", role)):
            errors.append(f"{label}: Role must be release, plan <PP> or fix #<issue>")
            continue
        repeated = kind == "release" and repo in release_repos
        (release_repos if kind == "release" else other_repos).add(repo)
        if kind == "release":
            if branch and branch != prefix + "main":
                errors.append(f"{label}: a release row's branch must be exactly {prefix}main")
            if repeated:
                errors.append(f"{label}: at most one release row per repository")
        elif kind == "plan":
            plan = role.split()[1]
            planned.add(plan)
            if plan not in plan_numbers:
                errors.append(f"{label}: plan {plan} is not one of this page's Included plans")
            if branch and branch != f"{prefix}plan-{plan}":
                errors.append(f"{label}: a plan row's branch must be exactly {prefix}plan-{plan}")
        elif branch and branch.startswith(prefix):
            topic = branch[len(prefix):]
            if not BRANCH_FIX_TOPIC.fullmatch(topic) or topic == "main" or topic.startswith("plan-"):
                errors.append(f"{label}: a fix row's branch must be {prefix}<topic>, a lowercase slug that is not main and does not start with plan-")
        if not (re.fullmatch(r"[0-9a-f]{40}", cut) or cut == "not yet cut"):
            errors.append(f"{label}: Cut at must be 40 lowercase hex characters or not yet cut")
        if state not in BRANCH_STATES[kind]:
            errors.append(f"{label}: State for a {kind} row must be {' or '.join(BRANCH_STATES[kind])}")
    for repo in sorted(other_repos - release_repos):
        errors.append(f"Branches repository {repo}: has a plan or fix row but no release row")
    for plan in plan_numbers:
        if plan not in planned:
            errors.append(f"Branches: Included plan {plan} has no `plan {plan}` row; every included plan has a plan row "
                          "in each repository it changes, astrid-dev for a plan that changes only this repository (owner's decision)")
    return list(dict.fromkeys(errors))


def active_plan_errors(active: dict[str, str], briefs) -> list[str]:
    """An active plan (folder by plan number) must be listed by a brief whose State is not Final."""
    joined = {number for brief in briefs if brief["state"] != "Final" for number, _ in brief["plan_links"]}
    return [f"plans/{folder}/plan.md: Status is active but plan {number} is in no unpublished release brief; "
            "a plan joins a release by its line under a brief's Included plans (owner's decision) and does not run until then"
            for number, folder in sorted(active.items()) if number not in joined]


def release_fix_issue_errors(text: str, number: str) -> list[str]:
    """Each fix row's issue must be listed in the same brief's Issues block."""
    try:
        listed = {row["number"] for row in release_issue_block(text)["rows"]}
    except ValueError:
        return []  # the malformed block is reported by release_brief
    errors = []
    for line in (section(text, "Branches") or "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        match = re.fullmatch(r"fix #(\d+)", cells[2]) if line.strip().startswith("|") and len(cells) == 5 else None
        if match and int(match.group(1)) not in listed:
            errors.append(f"Branches row {cells[0]} {cells[1]}: issue #{match.group(1)} is not in the Issues block; "
                          f"it must carry release:{number} or the label of an included plan, then refresh the block")
    return list(dict.fromkeys(errors))


def release_brief(text: str, *, strict: bool = True) -> dict:
    """Read a brief; non-strict mode retains errors for multi-error validators."""
    header = re.split(r'^## ', text, maxsplit=1, flags=re.M)[0]
    fields: dict[str, list[str]] = {}
    for key, separator, value in key_value_lines(header, style="bold"):
        if separator and key in {"Release", "State", "Kind"}:
            fields.setdefault(key, []).append(value)
    title_match = re.search(r'^# Release ([1-9]\d*) — (\S.+)$', header, re.M)
    # Duplicated release headings or membership sections are ambiguous
    # authored sources, not a reason to choose the first one silently.
    release_titles = re.findall(r"^# Release\b.*$", text, re.M)
    included_headings = re.findall(r"^## Included plans\s*$", text, re.M)
    sections = {name: section(text, name) or "" for name in RELEASE_BRIEF_SECTIONS}
    content = sections["Included plans"]
    links = RELEASE_PLAN_LINK.findall(content)
    plans = []
    invalid_lines = []
    if content != "None yet":
        for line in content.splitlines():
            if not line.strip():
                continue
            match = RELEASE_PLAN_LINE.fullmatch(line)
            if match:
                number, folder, sentence = match.groups()
                plans.append({"number": number, "folder": folder, "sentence": sentence})
            else:
                invalid_lines.append(line)
    errors = []
    release_numbers = fields.get("Release", [])
    if len(release_numbers) > 1:
        errors.append("Release duplicated; keep exactly one **Release:** line")
    kinds = fields.get("Kind", [])
    if len(kinds) > 1:
        errors.append("Kind duplicated; keep one **Kind:** line")
    if kinds and not kinds[0]:
        errors.append("Kind empty; write patch, minor or major")
    elif kinds and kinds[0] not in {"patch", "minor", "major"}:
        errors.append("Kind must be patch, minor or major")
    if len(release_titles) > 1:
        errors.append("Release heading duplicated; keep exactly one # Release heading")
    if len(included_headings) > 1:
        errors.append("Included plans section duplicated; keep one ## Included plans")
    if invalid_lines:
        errors.append("Included plans must contain linked plan bullets with a dash and sentence")
    try:
        issue_block = release_issue_block(text)
    except ValueError as exc:
        errors.append(str(exc))
        issue_block = {"present": True, "frozen": False, "date": None, "rows": []}
    result = {
        "issues": issue_block["rows"],
        "issues_frozen": issue_block["frozen"],
        "issues_present": issue_block["present"],
        "issues_date": issue_block["date"],
        "number": fields.get("Release", [None])[0],
        "title_number": title_match.group(1) if title_match else None,
        "title": title_match.group(2) if title_match else None,
        "state": fields.get("State", [None])[0],
        "kind": kinds[0] if kinds else "patch",
        "highlight": sections["Highlight"],
        "plans": plans,
        "plan_links": links,
        "sections": sections,
        "errors": errors,
    }
    if strict and errors:
        raise ValueError("; ".join(errors))
    return result

LANE_STATES = ("prepared", "running", "paused", "done")
LANE_HEADER_FIELDS = ("Lane", "Releases", "State", "Go", "Orchestrator", "Reviewer", "Board")
LANE_SECTIONS = ("Outcome", "Plans and order", "Queue", "How it runs", "Roles", "Standing rulings",
                 "Context", "Cut line and coordination", "Owner only", "Launch", "Status")
LANE_PLAN_COLUMNS = ["Plan", "Release", "Starts when", "Branches"]
LANE_LABELS = ("Start.", "Dispatch.", "Proof.", "Reviews.", "Merges.", "Check-ins.")
LANE_PLACEHOLDER = re.compile(r"<(?!https?://)[^<>\n]+>")
LANE_RELEASES = re.compile(r"\d+(, (continuing in )?\d+)*")
LANE_PLAN_FILE = re.compile(r"plans/[0-9]{2,}-[a-z0-9-]+/plan\.md")
LANE_TASKS_LINK = re.compile(r"\]\([^)\s]*plans/[0-9]{2,}-[a-z0-9-]+/tasks\.md\)")
MARKDOWN_TARGET = re.compile(r"\]\(([^)\s]+)\)")


def lane_header(text: str) -> str:
    return re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]


def is_lane_brief(text: str) -> bool:
    """A file is a lane brief exactly when its header has a **Lane:** line (contract §1)."""
    return re.search(r"^\*\*Lane:\*\*", lane_header(text), re.M) is not None


def lane_brief(text: str, path: str) -> dict:
    """Parse one lane brief's shape. `path` is its root-relative posix path, which resolves the Plans links.

    Returns the header fields, each Plans and order row and every shape error. Cross-file rules
    (file names, plan existence, release membership, active lanes, pointers) belong to checks.py.
    """
    errors: list[str] = []
    values: dict[str, list[str]] = {}
    for key, separator, value in key_value_lines(lane_header(text), style="bold"):
        if separator and key in LANE_HEADER_FIELDS:
            values.setdefault(key, []).append(value)
    fields: dict[str, str | None] = {}
    for key in LANE_HEADER_FIELDS:
        found = values.get(key, [])
        if not found:
            errors.append(f"header **{key}:** is missing")
            fields[key] = None
            continue
        if len(found) > 1:
            errors.append(f"header **{key}:** is duplicated; keep one line")
        value = found[0]
        if not value:
            errors.append(f"header **{key}:** is empty")
        elif LANE_PLACEHOLDER.search(value):
            errors.append(f"header **{key}:** still holds a template placeholder; write its value")
        fields[key] = value or None

    state_match = re.match(r"(prepared|running|paused|done)\b", fields["State"] or "")
    state = state_match.group(1) if state_match else None
    if fields["State"] and state is None:
        errors.append("**State:** must start with prepared, running, paused or done")
    go = fields["Go"] or ""
    if go.startswith("Pending") and state not in (None, "prepared"):
        errors.append(f"**Go:** is Pending while State is {state}; record the owner's go before the lane runs")
    releases: list[int] = []
    releases_value = fields["Releases"] or ""
    if releases_value and not LANE_PLACEHOLDER.search(releases_value):
        if LANE_RELEASES.fullmatch(releases_value):
            releases = [int(number) for number in re.findall(r"\d+", releases_value)]
        else:
            errors.append(f"header **Releases:** must hold release numbers only, like 16 or 16, continuing in 17; it holds {releases_value!r}")

    sections: dict[str, str] = {}
    for name in LANE_SECTIONS:
        body = section(text, name, missing="none")
        if body is None:
            errors.append(f"section ## {name} is missing")
        elif not body:
            errors.append(f"section ## {name} is empty")
        sections[name] = body or ""

    plans = []
    rows = [line for line in sections["Plans and order"].splitlines() if line.strip().startswith("|")]
    if sections["Plans and order"] and not rows:
        errors.append("## Plans and order has no table")
    if rows:
        if split_table_row(rows[0]) != LANE_PLAN_COLUMNS:
            errors.append("## Plans and order: the columns must be exactly Plan | Release | Starts when | Branches")
        if len(rows) < 2 or not re.fullmatch(r"\|(\s*-{3,}\s*\|)+", rows[1].strip()):
            errors.append("## Plans and order: the table needs its --- separator row under the header")
    for line in rows[2:]:
        cells = split_table_row(line)
        if len(cells) != 4:
            errors.append(f"## Plans and order: a row has {len(cells)} cells, not 4: {line.strip()}")
            continue
        plan_cell, release_cell = cells[0], cells[1]
        label = plan_cell or line.strip()
        if any(LANE_PLACEHOLDER.search(cell) for cell in cells):
            errors.append(f"## Plans and order: row {label} still holds a template placeholder")
        targets = MARKDOWN_TARGET.findall(plan_cell)
        plan_path = (posixpath.normpath(posixpath.join(posixpath.dirname(path), targets[0].split("#")[0]))
                     if targets else None)
        release = int(release_cell) if re.fullmatch(r"\d+", release_cell) else None
        if release is None and not LANE_PLACEHOLDER.search(release_cell):
            errors.append(f"## Plans and order: row {label} has Release {release_cell!r}, not a release number")
        plans.append({"label": label, "path": plan_path, "release": release})
    if rows and len(rows) < 3:  # no data row was found
        errors.append("## Plans and order lists no plan")

    queue = sections["Queue"]
    if queue and not LANE_TASKS_LINK.search(queue):
        errors.append("## Queue needs at least one link to a plan's tasks.md")
    if queue and any(line.strip().startswith("|") for line in queue.splitlines()):
        errors.append("## Queue holds a table row; link each plan's tasks.md instead of copying it")

    how = sections["How it runs"]
    if how and not re.search(r"^\*\*Option:\*\*\s*(hosted|packets)\b", how, re.M):
        errors.append("## How it runs needs an **Option:** line saying hosted or packets")
    for label in LANE_LABELS:
        if how and not re.search(rf"^- \*\*{re.escape(label)}\*\*", how, re.M):
            errors.append(f"## How it runs has no bullet labelled **{label}**")

    launch = sections["Launch"]
    fences = re.findall(r"^```", launch, re.M)
    blocks = re.findall(r"^```text\s*\n.*?^```\s*$", launch, re.M | re.S)
    if launch and (len(fences) != 2 or len(blocks) != 1):
        errors.append("## Launch needs exactly one fenced text block")
    if LANE_PLACEHOLDER.search(launch):
        errors.append("## Launch still holds a template placeholder; write the owner's launch line")

    return {"path": path, "lane": fields["Lane"], "releases": releases, "state": state,
            "go": fields["Go"], "plans": plans, "errors": errors}


def run_start_briefs(text: str, path: str) -> list[str]:
    """Root-relative paths that the first **Run start:** line of an inputs.md links to."""
    line = next((found for found in text.splitlines() if found.startswith("**Run start:**")), "")
    return [posixpath.normpath(posixpath.join(posixpath.dirname(path), target.split("#")[0]))
            for target in MARKDOWN_TARGET.findall(line)]


RUN_START_FIELDS = ("Go", "Covers", "Plan SHA", "Accountable", "Workers",
                    "Release and landing", "May do alone", "Needs the owner",
                    "Advisor", "Check-ins")


def _go_has_refusal(value: str, path: str) -> bool:
    selected = re.search(r"(?:^|/)plans/(\d+)-", path, re.I)
    selected_number = int(selected.group(1)) if selected else None

    def ignore_unrelated_plan_clause(match):
        targets = [int(number) for number in re.findall(
            r"\bPlan\s+(\d+)\b", match.group("tail"), re.I)]
        # Only excuse a single, unambiguous restriction naming another plan.
        if (selected_number is not None and int(match.group("number")) != selected_number
                and not targets):
            return "permission recorded"
        return match.group(0)

    value = re.sub(
        r"\bdo not (?:start|run|launch)\s+Plan\s+(?P<number>\d+)\b(?P<tail>[^.!?;\n]*)",
        ignore_unrelated_plan_clause, value, flags=re.I)
    return bool(re.search(
        r"(?:\b(?:pending|tbd|todo|none|no[- ]go|awaiting authorization)\b"
        r"|\bno run (?:is )?authorized\b|\brun (?:is )?not (?:yet )?authorized\b"
        r"|^\s*not (?:yet )?authorized\b|^\s*no[.!]?(?:\s|$)"
        r"|\bdo not (?:start|run|launch)\b"
        r"|\bnot (?:yet )?authorized (?:this|the) run\b"
        r"|\bnot authorized to (?:start|run|launch)\b"
        r"|\b(?:refus(?:e|ed|es)|den(?:y|ied|ies)|declin(?:e|ed|es))\b[^.\n]*(?:permission to start|run|launch|start)\b"
        r"|[\"“‘']\s*no[.!]?\s*[\"”’'])", value, re.I))


def run_start_errors(text: str, path: str, *, require_authorized: bool = False) -> list[str]:
    """Validate Run start shape; launch callers can additionally reject the Pending sentinel."""
    starts = [line for line in text.splitlines() if line.startswith("**Run start:**")]
    if not starts:
        return (["**Run start:** is missing; an owner-authorized declaration is required to launch"]
                if require_authorized else [])
    if len(starts) > 1:
        return ["**Run start:** is duplicated"]
    line = starts[0]
    value = line[len("**Run start:**"):].strip()
    if value.startswith("Pending"):
        return (["**Run start:** is Pending; an owner-authorized declaration is required to launch"]
                if require_authorized else [])

    lane = re.fullmatch(
        r"Lane \[([a-z0-9-]+)\]\(([^)\s]+)\): the brief records the owner's go, authority and limits\..*",
        value)
    if value.startswith("Lane "):
        if not lane:
            return ["**Run start:** malformed lane pointer; use the Lane [slug](path) form"]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), lane.group(2).split("#")[0]))
        if (lane.group(1) != posixpath.splitext(posixpath.basename(target))[0]
                or not re.fullmatch(r"releases/[0-9]+/briefs/[a-z0-9-]+\.md", target)):
            return ["**Run start:** lane pointer must link its matching releases/<N>/briefs/<slug>.md"]
        return []

    # Fields may be inline on the Run start line or as bullets immediately below it.
    # A later note in the same section is not part of the declaration.
    lines = text.splitlines()
    start_index = lines.index(line)
    block_lines = [line]
    for following in lines[start_index + 1:]:
        if not following.strip():
            continue
        field_bullet = re.match(r"^[-*] \*\*(.+?):\*\*", following)
        if field_bullet and field_bullet.group(1) in RUN_START_FIELDS:
            block_lines.append(following)
            continue
        break
    block = "\n".join(block_lines)
    errors = []
    template_fields = {
        "Go": "the owner's words, date and link to where they were given",
        "Covers": "phase or task IDs",
        "Plan SHA": "the astrid-dev commit the run starts from",
        "Accountable": "session ID, manager route, permission mode and a one-line reason",
        "Workers": "Codex or Claude, and the account check from",
        "Release and landing": "per repository, the release branch and plan branch, or the",
        "May do alone": "what the run may do without asking",
        "Needs the owner": "what still needs the owner's go",
        "Advisor": "session ID or none",
        "Check-ins": "cadence and end condition",
    }
    field_names = "|".join(re.escape(name) for name in RUN_START_FIELDS)
    inline_prefix = r"(?:(?<=\*\*Run start:\*\* )|(?:^|[.;][\"”’']?)\s+)"
    field_label = rf"(?:\*\*(?:{field_names}):\*\*|{inline_prefix}(?:{field_names}):)"
    for label in RUN_START_FIELDS:
        matches = re.findall(
            rf"(?:\*\*{re.escape(label)}:\*\*|{inline_prefix}{re.escape(label)}:)[ \t]*(.*?)(?={field_label}|$)",
            block, re.M)
        if len(matches) == 1 and re.search(
                rf"(?<![\w*])(?:\*\*{re.escape(label)}:\*\*|{re.escape(label)}:)",
                matches[0]):
            errors.append(f"**Run start:** needs exactly one **{label}:** field (found 2)")
            continue
        if len(matches) != 1:
            errors.append(f"**Run start:** needs exactly one **{label}:** field (found {len(matches)})")
        elif not matches[0].strip() or matches[0].strip().casefold() in {"pending", "tbd", "todo"}:
            errors.append(f"**Run start:** **{label}:** must be populated")
        elif require_authorized and (re.search(r"(?<![\w/])<(?!https?://|mailto:)[^<>]+>", matches[0], re.I) or
                matches[0].strip().casefold().startswith(template_fields[label].casefold())):
            errors.append(f"**Run start:** **{label}:** still holds template instructions or a placeholder")
        elif label == "Go" and _go_has_refusal(matches[0], path):
            errors.append("**Run start:** **Go:** must record the owner's affirmative authorization")
    return errors


def priority_order(text: str | None) -> list[str]:
    return re.findall(r"^-\s+([^\s]+)\s*$", section(text or "", "Order"), re.M)


def projects(root: Path, revision: str | None = None) -> list[list[str]]:
    import lifecycle
    from project_contract import PLAN_FOLDER
    if revision is None:
        paths = sorted((root / "plans").glob("*/plan.md"))
        entries = [(p.parent.name, p.read_text(encoding="utf-8")) for p in paths if PLAN_FOLDER.fullmatch(p.parent.name)]
        priority = root / "plans/priority.md"
        order = priority_order(priority.read_text(encoding="utf-8") if priority.exists() else None)
    else:
        paths = git_output(root, "ls-tree", "-r", "--name-only", revision, "plans/").splitlines()
        entries = [(Path(p).parent.name, git_show(root, revision, p)) for p in paths
                   if len(Path(p).parts) == 3 and Path(p).name == "plan.md" and PLAN_FOLDER.fullmatch(Path(p).parent.name)]
        order = priority_order(git_show(root, revision, "plans/priority.md", missing="none"))
    ranks = {folder: i for i, folder in reversed(list(enumerate(order)))}
    items = []
    for folder, text in entries:
        try:
            fields = project_fields(text)
        except ValueError as exc:
            raise ValueError(f"plans/{folder}/plan.md: {exc}") from exc
        if fields["Status"] not in lifecycle.names():
            raise ValueError(f"plans/{folder}/plan.md: invalid status {fields['Status']!r}; use {lifecycle.phrase()}")
        row = [fields[f] for f in PROJECT_FIELDS]
        row.append(f"[Plan {folder.split('-')[0]}]({folder}/plan.md)")
        items.append((folder, row))
    terminal = set(lifecycle.terminal())
    items.sort(key=lambda item: (item[1][2] in terminal, ranks.get(item[0], len(order)), item[0]))
    return [row for _, row in items]
