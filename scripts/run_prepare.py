"""Read-only, conservative readiness report for starting a plan."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import records


class Probe:
    def git(self, root, *args):
        try:
            return subprocess.run(['git', *args], cwd=root, text=True, capture_output=True,
                                  timeout=20, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0',
                                                   'GIT_NO_LAZY_FETCH': '1', 'GIT_OPTIONAL_LOCKS': '0'})
        except (OSError, subprocess.TimeoutExpired) as exc:
            return subprocess.CompletedProcess(args, 1, '', str(exc))


def scopes(text):
    """Read task-table Scope cells; return paths and unresolved expressions."""
    rows = [records.split_table_row(line) for line in text.splitlines() if line.strip().startswith('|')]
    header = next((i for i, row in enumerate(rows) if 'Scope' in row), None)
    if header is None:
        return [], ['task Scope table missing']
    col = rows[header].index('Scope')
    found, unknown = [], []
    for row in rows[header + 2:]:
        if len(row) <= col or not row[0] or re.fullmatch(r'-+', row[0]):
            continue
        cell = row[col]
        if cell.strip() == 'read-only':
            continue
        for value in re.findall(r'`([^`]+)`', cell):
            if '/' not in value and not value.startswith('$') and not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*\.[A-Za-z0-9]+', value):
                continue
            value = value.split(':', 1)[0]
            if '$' in value or '*' in value or '<' in value:
                unknown.append(f'{row[0]}: {value}')
                continue
            brace = re.fullmatch(r'([^{}]*)\{([^{}]+)\}([^{}]*)', value)
            paths = [brace.group(1) + part + brace.group(3) for part in brace.group(2).split(',')] if brace else [value]
            for path in paths:
                if '{' in path or '}' in path or path.startswith('/') or '..' in path.split('/'):
                    unknown.append(f'{row[0]}: {path}')
                else:
                    found.append((row[0], path))
        if not re.search(r'`(?:[^`]*[/\$][^`]*|[A-Za-z0-9_][A-Za-z0-9_.-]*\.[A-Za-z0-9]+)`', cell):
            unknown.append(f'{row[0]}: {cell}')
    return found, unknown


def run(root: Path, number: int, *, probe=None):
    probe = probe or Probe()
    blockers, warnings, info = [], [], []
    matches = sorted((root / 'plans').glob(f'{number}-*/plan.md'))
    if len(matches) != 1:
        print(f'BLOCKER: expected one plan {number}, found {len(matches)}')
        return 1
    folder = matches[0].parent
    try:
        plan = matches[0].read_text()
        inputs = (folder / 'inputs.md').read_text()
        tasks = (folder / 'tasks.md').read_text()
    except OSError as exc:
        print(f'BLOCKER: cannot read plan records: {exc}')
        return 1
    info.append('Live working-tree report; remote refs and attached checkouts are observations, not execution bases.')
    relpaths = [str((folder / name).relative_to(root)) for name in ('plan.md', 'inputs.md', 'tasks.md')]
    main = probe.git(root, 'rev-parse', '--verify', 'refs/remotes/origin/main^{commit}')
    origin = probe.git(root, 'remote', 'get-url', 'origin')
    live_main = probe.git(root, 'ls-remote', '--heads', origin.stdout.strip(), 'refs/heads/main') if not origin.returncode else None
    live_verified = bool(live_main and not live_main.returncode and live_main.stdout.strip()
                         and not main.returncode and live_main.stdout.split()[0] == main.stdout.strip())
    if live_main is None or live_main.returncode or not live_main.stdout.strip():
        blockers.append('plan merge cannot be verified against live origin/main')
    elif main.returncode == 0 and live_main.stdout.split()[0] != main.stdout.strip():
        blockers.append('local origin/main is stale; plan merge against live main not checked')
    if main.returncode:
        blockers.append('plan merge on origin/main cannot be checked: local origin/main unavailable')
    else:
        diff = probe.git(root, 'diff', '--quiet', 'refs/remotes/origin/main', '--', *relpaths)
        tracked = probe.git(root, 'ls-tree', '-r', '--name-only', 'refs/remotes/origin/main', '--', *relpaths)
        if diff.returncode or tracked.returncode or set(tracked.stdout.splitlines()) != set(relpaths):
            blockers.append('plan records differ from local origin/main; merged plan not established')
        else:
            info.append('plan records match local origin/main (remote-tracking ref may be stale)')

    decisions = records.section(inputs, 'Owner decisions', missing='none')
    if decisions is None:
        blockers.append('owner decisions section missing; cannot assess decisions')
    else:
        entries = re.findall(r'^-\s+(D\d+\b[^\n]*)', decisions, re.M)
        if not entries and decisions.strip().lower() not in ('none', 'none yet'):
            blockers.append('owner decisions cannot be parsed; review section manually')
        for line in decisions.splitlines():
            if line.strip().startswith('- ') and not re.match(r'^-\s+D\d+\b', line):
                blockers.append('owner decision entry unrecognized: ' + line.strip())
        for entry in entries:
            if re.search(r'\*\*Decided\b', entry, re.I):
                continue
            blockers.append('owner decision open or ambiguous: ' + entry)
    challenge = records.field_match(inputs, 'Challenge', style='bold')
    if not challenge or not (re.match(r'(Reviewed|Not needed)\s*[—–:-]\s*\S', challenge.group(1), re.I) or re.match(r'Accepted\s*[—–:-]\s*independent (?:review|critique) (?:completed|recorded)\b', challenge.group(1), re.I)):
        blockers.append('independent Challenge pending or not established')
    elif re.search(r'\b(pending|not (?:yet |the required )?independent|self[- ]review|independent (?:review|critique) (?:is )?still required|still (?:requires|needs) (?:an? )?independent)\b', challenge.group(1), re.I):
        blockers.append('Challenge status ambiguous: ' + challenge.group(1))
    else:
        info.append('Challenge: ' + challenge.group(1))

    paths, unresolved = scopes(tasks)
    blockers.extend('scope not checkable: ' + item for item in unresolved)
    identities = records.section(inputs, 'Source identities', missing='none') or ''
    sources = {}
    for line in identities.splitlines():
        cells = records.split_table_row(line)
        if line.strip().startswith('|') and len(cells) >= 2:
            name = re.match(r'([\w.-]+)\s+([^\s]+)', cells[0])
            sha = re.search(r'\b[0-9a-f]{40}\b', cells[1])
            if name and sha:
                sources[name.group(1)] = (name.group(2).strip('`'), sha.group())
    if not sources:
        warnings.append('Source identities missing or unparseable; scope history not checked')
    refs = {}
    for owner, repo in re.findall(r'https://github\.com/([^/\s)]+)/([\w.-]+)/(?:tree|blob)/', inputs):
        refs[repo] = f'https://github.com/{owner}/{repo}'
    remote = probe.git(root, 'remote', 'get-url', 'origin')
    if not remote.returncode:
        refs.setdefault('astrid-dev', remote.stdout.strip())
    # The route applies only when stated exactly in the plan header.
    header = re.split(r'^## ', plan, maxsplit=1, flags=re.M)[0]
    route_fields = re.findall(r'^\*\*Run route:\*\*\s*([^\n]*)$', header, re.M)
    dev_only = route_fields == ['astrid-dev-only']
    # A path is associated only if task metadata identifies one repository.
    aliases = {'app': 'astrid-app', 'pack': 'poms_packs', 'astrid-app': 'astrid-app',
               'astrid-runtime': 'astrid-runtime', 'astrid-agent': 'astrid-agent',
               'poms_packs': 'poms_packs', 'astrid-dev': 'astrid-dev',
               'astrid-marketing': 'astrid-marketing'}
    aliases.update({name.lower(): name for name in refs})
    task_cells = {}
    for line in tasks.splitlines():
        row = records.split_table_row(line)
        if line.strip().startswith('|') and len(row) >= 4:
            task_cells[row[0]] = row[3]
    def task_repositories(task, cell):
        # Quoted paths are not repository labels: src/app/ can belong to
        # any repository. Task outcome and unquoted scope prose supply context.
        prose = re.sub(r'`[^`]*`', '', task + ' ' + cell).lower()
        return {v for k, v in aliases.items() if re.search(rf'(?<![\w/-]){re.escape(k)}(?![\w/-])', prose)}

    mapped = {}
    # Reachability still needs checking when the only scope is uncheckable.
    for task, cell in task_cells.items():
        named = task_repositories(task, cell)
        if len(named) == 1:
            mapped.setdefault(next(iter(named)), [])
    for task, path in paths:
        named = task_repositories(task, task_cells.get(task, ''))
        repo = next(iter(named)) if len(named) == 1 else ('astrid-dev' if not named and dev_only else None)
        if repo is None:
            blockers.append(f'scope repository uncheckable: {task}: {path}')
        else:
            mapped.setdefault(repo, []).append((task, path))

    releases = []
    tracked_releases = probe.git(root, 'ls-tree', '-r', '--name-only', 'refs/remotes/origin/main', '--', 'releases/')
    if tracked_releases.returncode:
        blockers.append('release placement on main cannot be enumerated')
    else:
        for name in tracked_releases.stdout.splitlines():
            if re.fullmatch(r'releases/\d+\.md', name) and not (root / name).exists():
                recorded = probe.git(root, 'show', f'refs/remotes/origin/main:{name}')
                if recorded.returncode:
                    blockers.append(f'{name}: deleted release record could not be checked')
                else:
                    old = records.release_brief(recorded.stdout, strict=False)
                    if any(p['number'] == str(number) for p in old['plans']):
                        blockers.append(f'{name}: main contains plan placement but working-tree record is missing')
    for release_file in sorted((root / 'releases').glob('[0-9]*.md')):
        brief = records.release_brief(release_file.read_text(), strict=False)
        member = [p for p in brief['plans'] if p['number'] == str(number)]
        if member and (brief['state'] not in ('Draft', 'Final') or brief['number'] != release_file.stem
                       or brief['title_number'] != release_file.stem or brief['errors']
                       or any(p['folder'] != folder.name for p in member) or len(member) != 1):
            blockers.append(f'{release_file.relative_to(root)}: release placement or plan identity is ambiguous')
        if member and brief['state'] != 'Final':
            releases.append((release_file, brief))
            relative = release_file.relative_to(root).as_posix()
            recorded = probe.git(root, 'show', f'refs/remotes/origin/main:{relative}')
            if not live_verified or recorded.returncode or recorded.stdout != release_file.read_text():
                blockers.append(f'{relative}: placement is not verified against live main; working-tree placement is provisional')
    if route_fields and not dev_only:
        blockers.append('Run route header is unrecognized or duplicated')
    # ORS-3 integration: validate any selected non-Pending Run start with
    # records.run_start_errors(..., require_authorized=False) after it lands.
    if not releases and not dev_only:
        blockers.append('no unpublished release placement')
    elif len(releases) > 1:
        blockers.append('multiple unpublished release placements; select the intended landing')
    elif dev_only:
        info.append('Run route: astrid-dev-only')
    if dev_only and any(repo != 'astrid-dev' for repo in mapped):
        blockers.append('astrid-dev-only route conflicts with product repository scopes')
    for repo, entries in sorted(mapped.items()):
        url = refs.get(repo)
        if not url:
            blockers.append(f'{repo}: remote identity unavailable; reachability and landing cannot be checked')
            continue
        remote_refs = probe.git(root, 'ls-remote', '--heads', url)
        if remote_refs.returncode:
            blockers.append(f'{repo}: remote unreachable or uncheckable')
            heads = set()
        else:
            heads = {line.split()[-1].removeprefix('refs/heads/') for line in remote_refs.stdout.splitlines() if line.split()}
            info.append(f'{repo}: reachable ({len(heads)} heads)')
            release_heads = {head for head in heads if re.fullmatch(r'release/\d+/main', head)}
            if not release_heads:
                info.append(f'{repo}: no release branches advertised; work lands by PR to main and the release pins the shipped commit')
        if not releases and not dev_only and remote_refs.returncode == 0:
            candidates = sorted(set(re.findall(r'release/(\d+)/main', decisions or '')), key=int)
            for candidate in candidates:
                branch = f'release/{candidate}/main'
                info.append(f'{repo}: proposed {branch} ' + ('exists' if branch in heads else 'absent') + ' (proposal, not placement)')
        if releases and not dev_only:
            release_file, brief = releases[0]
            if remote_refs.returncode == 0:
                landing = f"release/{brief['number']}/main" if release_heads else 'main'
                if landing not in heads:
                    blockers.append(f'{repo}: required landing {landing} missing on remote')
                else:
                    info.append(f'{repo}: landing {landing} exists')
            info.append(f'{repo}: plan branches are to be created; their absence is not a blocker')
        source = sources.get(repo)
        candidates = [root.parent / repo, root.parent.parent / repo]
        checkout = next((p for p in candidates if (p / '.git').exists()), None)
        if repo == 'astrid-dev':
            checkout = root
        if not source or not checkout:
            warnings.append(f'{repo}: scope history not checked (source identity or attached checkout unavailable)')
            continue
        ref, sha = source
        checkout_origin = probe.git(checkout, 'remote', 'get-url', 'origin')
        origin_name = checkout_origin.stdout.strip().rstrip('/').removesuffix('.git').split('/')[-1]
        if checkout_origin.returncode or origin_name != repo:
            warnings.append(f'{repo}: scope history not checked (checkout origin identity does not match)')
            continue
        ancestor = probe.git(checkout, 'merge-base', '--is-ancestor', sha, ref)
        if ancestor.returncode:
            warnings.append(f'{repo}: scope history not checked (source is not a verified ancestor of local {ref})')
            continue
        for task, path in entries:
            result = probe.git(checkout, 'log', '--format=%h %s', f'{sha}..{ref}', '--', path)
            if result.returncode:
                warnings.append(f'{repo} {task} {path}: history not checked (identity/ref unavailable)')
            else:
                commits = result.stdout.splitlines()
                info.append(f'{repo} {task} {path}: {len(commits)} commits since {sha} on local {ref}' + (': ' + '; '.join(commits) if commits else ''))
    if not mapped:
        blockers.append('changed repositories could not be established from task scopes')

    lane_files = sorted((root / 'releases').glob('*/briefs/*.md'))
    lane_members = set()
    for lane_file in lane_files:
        try:
            lane_text = lane_file.read_text()
            if records.is_lane_brief(lane_text):
                lane = records.lane_brief(lane_text, lane_file.relative_to(root).as_posix())
                if lane['state'] in ('prepared', 'running', 'paused'):
                    lane_members.update(item['path'] for item in lane['plans'] if item['path'])
        except (OSError, ValueError) as exc:
            warnings.append(f'{lane_file.relative_to(root)}: lane membership not checked: {exc}')
    overlapping_plans = set()
    for other in sorted((root / 'plans').glob('*/plan.md')):
        if other == matches[0]:
            continue
        try:
            fields = records.project_fields(other.read_text())
            if fields['Status'] != 'active' and other.relative_to(root).as_posix() not in lane_members:
                continue
            other_tasks = other.parent / 'tasks.md'
            if not other_tasks.exists():
                warnings.append(f'{other.parent.name}: active plan has no tasks; overlap not checked')
                continue
            theirs, unknown = scopes(other_tasks.read_text())
            for _, path in paths:
                for task, other_path in theirs:
                    if path == other_path or other_path.startswith(path.rstrip('/') + '/') or path.startswith(other_path.rstrip('/') + '/'):
                        overlapping_plans.add(other.relative_to(root).as_posix())
                        warnings.append(f'possible overlap {other.parent.name} {task}: {path} / {other_path}; repository identity requires review')
            if unknown:
                warnings.append(f'{other.parent.name}: some scopes uncheckable for overlap')
        except (OSError, ValueError) as exc:
            warnings.append(f'{other.parent.name}: overlap not checked: {exc}')
    for lane_file in lane_files:
        try:
            lane_text = lane_file.read_text()
            if not records.is_lane_brief(lane_text):
                continue
            lane = records.lane_brief(lane_text, lane_file.relative_to(root).as_posix())
            if lane['state'] in ('prepared', 'running', 'paused'):
                for item in lane['plans']:
                    if item['path'] in overlapping_plans:
                        warnings.append(f"lane {lane_file.relative_to(root)} includes overlapping {item['label']}")
                if lane['errors']:
                    warnings.append(f'{lane_file.relative_to(root)}: lane metadata ambiguous; overlap may be incomplete')
        except (OSError, ValueError) as exc:
            warnings.append(f'{lane_file.relative_to(root)}: lane overlap not checked: {exc}')
    warnings.append('overlap results may be incomplete where task scopes or repository identities are uncheckable')
    print(f'Run prepare {number}')
    for label, items in [('INFO', info), ('WARNING', warnings), ('BLOCKER', blockers)]:
        for item in dict.fromkeys(items):
            print(f'{label}: {item}')
    return int(bool(blockers))
