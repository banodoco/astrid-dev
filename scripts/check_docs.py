"""Validate Astrid Dev's documentation index and local links (stdlib only)."""
from __future__ import annotations

import json
import posixpath
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

from gap_relationships import parse_gap_relationships
from otto import lifecycle
from project_contract import PLAN_FOLDER, plan_gap_ids
from project_delivery import GAP_FILE as GAP_NAME
from records import (PLACEHOLDERS_ACTIVE_OWNER, release_brief, release_branch_errors,
                     release_fix_issue_errors, BRANCH_FIRST_RELEASE)
from otto.markdown import (heading_present, is_placeholder, key_value_lines, read_text,
                           section_by_heading as record_section)
from vision_subject import parse_subject
from workspace import get_workspace
from records import PROJECTS, RELEASES, GAPS, PROJECT_ID, PROJECT_COMPONENT, RELEASE_ID

ROOT = get_workspace().root
TEMPLATES = get_workspace().relative_path('templates').as_posix()
CATALOG = Path(f'{PROJECTS}/index.md')
README = Path('README.md')
LINK = re.compile(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)')


def read(root: Path, path: Path) -> str:
    return read_text(root, path)


def local_links(root: Path, path: Path) -> list[str]:
    """Check paths, not GitHub-generated anchor fragments or external URLs."""
    if path.parts[:2] == ('docs', 'ledger'):
        return []  # frozen entries cannot be repaired when a document they cite is retired
    text = read(root, path)
    text = re.sub(r'(?ms)^\s*```.*?^\s*```[^\n]*$', '', text)
    missing = []
    for hit in LINK.finditer(text):
        target = hit.group(1).strip().split(' "', 1)[0].strip('<>')
        if target.startswith(('#', '/', '//')) or re.match(r'^[a-z][\w+.-]*:', target, re.I):
            continue
        target = unquote(target.split('#', 1)[0].split('?', 1)[0])
        if target and not (root / path.parent / target).exists():
            missing.append(f'{path}: missing link target {target}')
    return missing


def unnamed_active_owners(rows: list[list[str]]) -> list[str]:
    """Active work must have one named accountable catalog owner."""
    return [
        f"active project needs a named accountable owner: {row[0]}"
        for row in rows
        if row[2] in lifecycle.requiring("named-owner") and is_placeholder(row[3], PLACEHOLDERS_ACTIVE_OWNER, trim=None)
    ]



def obsolete_template_paths(root: Path) -> list[str]:
    """Reject stale project paths in Markdown, including GitHub's absolute form links."""
    issues: list[str] = []
    for path in root.rglob("*.md"):
        if ".git" not in path.relative_to(root).parts and "strategy/projects/" in read(root, path.relative_to(root)):
            issues.append(f"{path.relative_to(root)}: obsolete strategy/projects path; use {PROJECTS}/")
    for obsolete in (f"{TEMPLATES}/bug-issue.md", f"{TEMPLATES}/bug-pr.md", f"{TEMPLATES}/review-submission.md"):
        if (root / obsolete).exists():
            issues.append(f"{obsolete}: obsolete duplicate or ungrouped template")
    return issues

_ROUTE_PROJECTS = re.escape(posixpath.relpath(PROJECTS, GAPS))
ROUTE_PLAN = re.compile(rf"\[Plan ({PROJECT_ID})\]\({_ROUTE_PROJECTS}/({PROJECT_COMPONENT})/plan\.md\)")
def gap_section(text: str, title: str) -> str | None:
    return record_section(text, title, missing='none', boundary=r'^## ', strip=True)


def route_issues(name: str, gap_id: str, text: str, plans: dict[str, str]) -> list[str]:
    """Route to closure: structure and two-way links only, never strategic merit.

    `plans` maps a plan folder name (for example '33-unblock') to its plan.md text.
    """
    issues: list[str] = []
    route = gap_section(text, "Route to closure")
    approach = gap_section(text, "Closure approach")
    if route is None:
        return issues
    if not approach:
        issues.append(f"{name}: Route to closure needs a non-empty Closure approach section before it")
    elif text.index("## Closure approach") > text.index("## Route to closure"):
        issues.append(f"{name}: Closure approach must come before Route to closure")
    rows = [line for line in route.splitlines() if line.startswith("|") and not re.fullmatch(r"\|[\s|:-]+\|", line)]
    body = rows[1:] if rows else []
    if not body:
        issues.append(f"{name}: Route to closure needs at least one step row")
    route_status = re.compile(lifecycle.route_pattern())
    for line in body:
        for match in route_status.finditer(line):
            issues.append(f"{name}: route row carries status/ownership word '{match.group(1)}'; the catalog owns it")
        for _, folder in ROUTE_PLAN.findall(line):
            plan = plans.get(folder)
            if plan is None:
                issues.append(f"{name}: route names missing plan {folder}")
                continue
            try:
                declared = plan_gap_ids(plan)
            except ValueError:
                declared = []
            if gap_id not in declared:
                issues.append(f"{name}: routed plan {folder} does not name {gap_id} in its Vision gaps line")
            if not re.search(r"^\*\*Contributes to closure:\*\*.*\b" + re.escape(gap_id) + r"\b", plan, re.M):
                issues.append(f"{name}: routed plan {folder} needs a 'Contributes to closure:' line naming {gap_id}")
    return issues


LEDGER = Path('docs/ledger')
LEDGER_NAME = re.compile(r'(\d{4}-\d{2}-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md')
LEDGER_KINDS = {'papercut', 'issue', 'idea', 'fix'}
LEDGER_FIELDS = ('Date', 'Kind', 'Source', 'Resolved by')


def ledger_entry_errors(name: str, text: str, entries: set[str]) -> list[str]:
    """One ledger entry file: name, header fields, kind, date and references."""
    match = LEDGER_NAME.fullmatch(name)
    if not match:
        return [f'docs/ledger/{name}: file name must be YYYY-MM-DD-<short-slug>.md']
    label = f'docs/ledger/{name}'
    header, _, body = text.partition('\n\n')
    fields: dict[str, str] = {}
    for key, sep, value in key_value_lines(header):
        if not sep or key.strip() not in LEDGER_FIELDS or key.strip() in fields:
            return [f'{label}: header must be exactly Date, Kind, Source and Resolved by lines, then a blank line']
        fields[key.strip()] = value
    errors = [f'{label}: missing header field {f}:' for f in LEDGER_FIELDS if not fields.get(f)]
    if fields.get('Kind') and fields['Kind'] not in LEDGER_KINDS:
        errors.append(f'{label}: Kind must be one of {", ".join(sorted(LEDGER_KINDS))}')
    if fields.get('Date') and fields['Date'] != match.group(1):
        errors.append(f'{label}: Date must match the file name prefix {match.group(1)}')
    if not body.strip():
        errors.append(f'{label}: needs entry text after the header')
    refs = [(fields.get('Resolved by', '—'), 'Resolved by')]
    refs += [(m.group(1).strip(), 'Follows') for m in re.finditer(r'^Follows:(.*)$', body, re.M)]
    for ref, field in refs:
        if ref in ('', '—'):
            continue
        target = ref[:-3] if ref.endswith('.md') else ref
        if target + '.md' not in entries or target + '.md' == name:
            errors.append(f'{label}: {field} names no existing entry: {ref}')
    return errors


FROZEN_LEDGER_SNAPSHOT = '25dde01988ab1e273510d2bc359e47e6e4173feb0bc2b1e386b7898eb8387c47'


def ledger_errors(root: Path, *, pin_snapshot: bool = False) -> list[str]:
    folder = root / LEDGER
    if (root / 'docs').is_symlink() or folder.is_symlink():
        return ['docs/ledger: frozen process-ledger archive does not accept symlinks']
    allowed_support_files = {'README.md', 'frozen-entries.sha256'}
    all_files = sorted(p for p in folder.rglob('*') if p.is_symlink() or p.is_file())
    errors: list[str] = []
    for file in all_files:
        relative = file.relative_to(folder)
        if file.is_symlink():
            errors.append(
                f'{(LEDGER / relative).as_posix()}: frozen process-ledger archive does not accept symlinks; '
                'record friction in a meta issue')
            continue
        if relative.as_posix() in allowed_support_files:
            continue
        if relative.parent != Path('.') or file.suffix != '.md':
            errors.append(
                f'{(LEDGER / relative).as_posix()}: frozen process-ledger archive does not accept new files; '
                'record friction in a meta issue')
    files = sorted(p for p in folder.glob('*.md') if p.name != 'README.md' and not p.is_symlink())
    entries = {p.name for p in files}
    frozen_path = folder / 'frozen-entries.sha256'
    if frozen_path.is_symlink():
        return errors
    if not frozen_path.is_file():
        return errors + ['docs/ledger/frozen-entries.sha256: missing frozen archive snapshot']
    if pin_snapshot and hashlib.sha256(read(root, frozen_path.relative_to(root)).encode('utf-8')).hexdigest() != FROZEN_LEDGER_SNAPSHOT:
        errors.append('docs/ledger/frozen-entries.sha256: frozen archive snapshot does not match its pinned digest')
    frozen: dict[str, str] = {}
    for line_number, line in enumerate(read(root, frozen_path.relative_to(root)).splitlines(), 1):
        match = re.fullmatch(r'([0-9a-f]{64})  (.+\.md)', line)
        if not match or match.group(2) in frozen:
            errors.append(f'docs/ledger/frozen-entries.sha256: invalid or duplicate entry on line {line_number}')
            continue
        frozen[match.group(2)] = match.group(1)
    for name in sorted(entries - frozen.keys()):
        if LEDGER_NAME.fullmatch(name):
            errors.append(f'docs/ledger/{name}: new process-ledger entries are frozen; record friction in a meta issue')
    for name in sorted(frozen.keys() - entries):
        errors.append(f'docs/ledger/{name}: frozen process-ledger entry is missing')
    for file in files:
        text = read(root, file.relative_to(root))
        entry_errors = ledger_entry_errors(file.name, text, entries)
        errors.extend(entry_errors)
        if file.name in frozen and not entry_errors:
            normalized = re.sub(r'(?m)^Resolved by:.*$', 'Resolved by: —', text, count=1)
            digest = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
            if digest != frozen[file.name]:
                errors.append(f'docs/ledger/{file.name}: frozen entry changed beyond its Resolved by field')
    return errors


def ledger_history_errors(root: Path, base: str) -> list[str]:
    """Compare the archive with a trusted Git revision, including resolution fields."""
    if (root / 'docs').is_symlink() or (root / LEDGER).is_symlink():
        return ['docs/ledger: frozen process-ledger archive does not accept symlinks']

    def git(*args):
        return subprocess.run(['git', '-C', str(root), *args], capture_output=True, check=True).stdout

    try:
        # Resolve a commit first; never interpret an option-like base as a Git option.
        revision = git('rev-parse', '--verify', '--end-of-options', base + '^{commit}').decode('ascii').strip()
        paths = [raw.decode('utf-8') for raw in
                 git('ls-tree', '-rz', '--name-only', revision, '--', 'docs/ledger').split(b'\0') if raw]
        base_entries = {path.removeprefix('docs/ledger/') for path in paths
                        if LEDGER_NAME.fullmatch(path.removeprefix('docs/ledger/'))}
        folder = root / LEDGER
        candidate_entries = {p.name for p in folder.glob('*.md')
                             if LEDGER_NAME.fullmatch(p.name) and p.is_file() and not p.is_symlink()}
        errors = [f'docs/ledger/{name}: frozen entry is missing from candidate compared with base'
                  for name in sorted(base_entries - candidate_entries)]
        errors.extend(f'docs/ledger/{name}: new frozen archive entry is absent from base'
                      for name in sorted(candidate_entries - base_entries))
        index = git('ls-files', '--stage', '-z', '--', 'docs/ledger').split(b'\0')
        index_entries = set()
        for record in filter(None, index):
            info, raw_path = record.split(b'\t', 1)
            mode = info.split(b' ', 1)[0]
            path = raw_path.decode('utf-8')
            name = path.removeprefix('docs/ledger/')
            if mode not in (b'100644', b'100755'):
                errors.append(f'{path}: frozen archive does not accept tracked non-regular files')
            if LEDGER_NAME.fullmatch(name):
                index_entries.add(name)
            elif name not in ('README.md', 'frozen-entries.sha256'):
                errors.append(f'{path}: frozen archive does not accept new or nested tracked files')
        for name in sorted(index_entries - base_entries):
            errors.append(f'docs/ledger/{name}: tracked archive entry is absent from base')
        for name in sorted(base_entries - index_entries):
            errors.append(f'docs/ledger/{name}: frozen entry is missing from index compared with base')
        for path in paths:
            name = path.removeprefix('docs/ledger/')
            if name != 'frozen-entries.sha256' and not LEDGER_NAME.fullmatch(name):
                continue
            before = git('show', f'{revision}:{path}').replace(b'\r\n', b'\n')
            target = root / path
            if target.is_symlink() or not target.is_file():
                continue  # The portable archive check reports missing entries and symlinks.
            after = target.read_bytes().replace(b'\r\n', b'\n')
            if before == after:
                continue
            if name == 'frozen-entries.sha256':
                errors.append(f'{path}: frozen archive snapshot changed from base')
                continue
            pattern = rb'(?m)^Resolved by: ([^\r\n]*)$'
            old = list(re.finditer(pattern, before))
            new = list(re.finditer(pattern, after))
            if (len(old) == len(new) == 1 and old[0].group(1).decode('utf-8').strip() in ('', '—')
                    and new[0].group(1).decode('utf-8').strip() not in ('', '—')
                    and before[:old[0].start(1)] == after[:new[0].start(1)]
                    and before[old[0].end(1):] == after[new[0].end(1):]):
                continue
            errors.append(f'{path}: frozen entry differs from base; only filling an empty Resolved by field is allowed')
        return errors
    except (OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        return [f'cannot compare frozen ledger with base {base!r}: {exc}']


STRATEGY = Path('strategy.md')
STRATEGY_SECTIONS = ('## Focus now', '## Versions', '## Not now', '## Decisions')
VERSION_HEADING = re.compile(r'^(#{3,4}) Version (\d+)\.(\d+)\s*$', re.M)
# Not records.named_field_matches: its `\s*` after the label can cross a newline, so an empty
# `**Aim:**` would capture the next line as its value.
VERSION_FIELD = re.compile(r'^\*\*(Aim):\*\*[ \t]*(.*)$', re.M)
VERSION_OPEN = 'Open'


def release_errors(filename: str, body: str, *, root: Path | None = None) -> list[str]:
    """A release brief is valid as a draft, without publication pins."""
    issues = []
    stem = Path(filename).stem
    brief = release_brief(body, strict=False, root=root)
    if not re.fullmatch(RELEASE_ID, stem) or not re.fullmatch(RELEASE_ID, brief['number'] or '') or brief['number'] != stem:
        issues.append(f'{RELEASES}/{filename}: Release must equal the numeric filename')
    if brief['title_number'] != stem:
        issues.append(f'{RELEASES}/{filename}: title must be # Release {stem} — <title>')
    state = brief['state'] if brief['state'] in ('Draft', 'Final') else None
    if not state:
        issues.append(f'{RELEASES}/{filename}: State must be Draft or Final')
    sections = brief['sections']
    for name, content in sections.items():
        if not content:
            issues.append(f'{RELEASES}/{filename}: missing or empty ## {name}')
    highlight = sections['Highlight'].splitlines()
    if highlight and (len(highlight) != 1 or len(highlight[0]) < 15):
        issues.append(f'{RELEASES}/{filename}: Highlight must be one substantive sentence on one line')
    plans = brief['plan_links']
    none_yet = sections['Included plans'] == 'None yet' and state == 'Draft'
    if not plans and not none_yet:
        issues.append(f'{RELEASES}/{filename}: Included plans must link project plan.md files')
    if len({folder for _, folder in plans}) != len(plans):
        issues.append(f'{RELEASES}/{filename}: duplicated included plan')
    if any(number != folder.split('-', 1)[0] for number, folder in plans):
        issues.append(f'{RELEASES}/{filename}: included plan number does not match its link')
    for error in brief['errors']:
        # Preserve the existing no-links diagnostic without adding a duplicate.
        if error.startswith('Included plans') and not plans:
            continue
        issues.append(f'{RELEASES}/{filename}: {error}')
    if re.fullmatch(RELEASE_ID, stem) and int(stem) >= BRANCH_FIRST_RELEASE:
        issues.extend(f'{RELEASES}/{filename}: {e}' for e in release_branch_errors(
            body, stem, [number for number, _ in plans]))
        issues.extend(f'{RELEASES}/{filename}: {e}' for e in release_fix_issue_errors(body, stem, root=root))
    if state == 'Final' and brief['issues_present'] and not brief['issues_frozen']:
        issues.append(f'{RELEASES}/{filename}: Final Issues block must be frozen')
    if state:
        if state == 'Draft':
            if 'Not pinned.' not in sections['Publication']:
                issues.append(f'{RELEASES}/{filename}: draft publication must say Not pinned.')
        else:
            payload = re.search(r'^\x60{3}json\s*\n(\{.*?\})\s*\n\x60{3}', sections['Publication'], re.S | re.M)
            if not payload:
                issues.append(f'{RELEASES}/{filename}: final publication needs a JSON payload')
            else:
                try:
                    record = json.loads(payload.group(1))
                    required = {'version', 'kind', 'required', 'app', 'agent', 'runtime', 'runtime_schema_digest', 'tools'}
                    if not isinstance(record, dict) or not required <= record.keys():
                        issues.append(f'{RELEASES}/{filename}: final payload missing manifest fields')
                except json.JSONDecodeError:
                    issues.append(f'{RELEASES}/{filename}: invalid JSON publication payload')
    return issues


def strategy_errors(text: str, release_docs: dict[str, str] | None = None, *, root: Path | None = None) -> list[str]:
    """Validate authored structure and release kinds, excluding generated regions."""
    errors = []
    for version in [*(f'0.{n}' for n in range(1, 10)), '1.0']:
        start, end = f'<!-- strategy-{version}:start -->', f'<!-- strategy-{version}:end -->'
        if text.count(start) != 1 or text.count(end) != 1 or text.find(start) > text.find(end):
            errors.append(f'strategy.md: needs exactly one ordered {start} and {end} pair')
        else:
            text = text[:text.index(start)] + text[text.index(end) + len(end):]
    errors.extend(f'strategy.md: missing section {name}' for name in STRATEGY_SECTIONS
                  if not heading_present(text, rf'^{re.escape(name)}\s*$'))
    if not re.search(r'^\*\*Last reviewed:\*\* \d{4}-\d{2}-\d{2}', text, re.M):
        errors.append('strategy.md: needs a "**Last reviewed:** YYYY-MM-DD" line')
    if release_docs is not None:
        ordered = sorted(((int(Path(name).stem), release_brief(body, strict=False, root=root))
                          for name, body in release_docs.items() if re.fullmatch(RELEASE_ID, Path(name).stem)))
        if sum(brief['kind'] == 'minor' for _, brief in ordered) > 9:
            errors.append('strategy.md: release briefs declare more than nine minor releases')
        if any(brief['kind'] == 'major' and i != len(ordered) - 1
               for i, (_, brief) in enumerate(ordered)):
            errors.append('strategy.md: a major release brief must be last')
    return errors + version_errors(text)


def version_errors(text: str) -> list[str]:
    """Validate chronological minor milestones followed by one major milestone."""
    body = record_section(text, 'Versions', missing='none', boundary=r'^## ', strip=False)
    if body is None:
        return []
    errors = []
    heads = list(VERSION_HEADING.finditer(body))
    blocks = []
    for index, match in enumerate(heads):
        end = heads[index + 1].start() if index + 1 < len(heads) else len(body)
        fields: dict[str, str] = {}
        major, minor = int(match.group(2)), int(match.group(3))
        name = f'{major}.{minor}'
        for field, value in VERSION_FIELD.findall(body[match.end():end]):
            if field in fields:
                errors.append(f"strategy.md: version {name}: duplicate field '{field}'")
            fields[field] = value.strip()
        aim = fields.get('Aim', '')
        if not aim:
            errors.append(f'strategy.md: version {name} needs an "**Aim:**" sentence')
        if len(match.group(1)) != 3:
            errors.append(f'strategy.md: version {name} must be a level-three heading')
        if minor == 0 and aim == VERSION_OPEN:
            errors.append(f'strategy.md: major version {name} needs a real aim, not "{VERSION_OPEN}"')
        blocks.append((major, minor))
    majors = [major for major, minor in blocks if minor == 0 and major >= 1]
    if len(majors) != 1:
        errors.append('strategy.md: Versions must contain exactly one major version heading (### Version N.0)')
        return errors
    major = majors[0]
    expected = [(major - 1, n) for n in range(1, 10)] + [(major, 0)]
    for index, (actual, wanted) in enumerate(zip(blocks, expected), start=1):
        if actual != wanted:
            errors.append(f'strategy.md: expected version {wanted[0]}.{wanted[1]} here, found {actual[0]}.{actual[1]}')
    if len(blocks) != len(expected):
        errors.append(f'strategy.md: Versions must contain {major - 1}.1 to {major - 1}.9 followed by {major}.0 exactly once')
    return errors
