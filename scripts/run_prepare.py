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
            if '/' not in value and not value.startswith('$'):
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
        if not re.search(r'`[^`]*[/\$][^`]*`', cell):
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
    if not challenge or re.match(r'(Pending|Partial)\b', challenge.group(1), re.I):
        blockers.append('independent Challenge pending or not established')
    elif re.search(r'\b(pending|not (?:yet |the required )?independent)\b', challenge.group(1), re.I):
        blockers.append('Challenge status ambiguous: ' + challenge.group(1))
    else:
        info.append('Challenge: ' + challenge.group(1))

    paths, unresolved = scopes(tasks)
    warnings.extend('scope not checkable: ' + item for item in unresolved)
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
    # A path is associated only if its prefix or task cell clearly identifies a repository.
    aliases = {'app': 'astrid-app', 'pack': 'poms_packs'}
    task_cells = {}
    for line in tasks.splitlines():
        row = records.split_table_row(line)
        if line.strip().startswith('|') and len(row) >= 4:
            task_cells[row[0]] = row[3]
    mapped = {}
    for task, path in paths:
        cell = task_cells.get(task, '')
        prefix = cell.lower().strip()
        repo = next((v for k, v in aliases.items() if re.match(rf'{k}\b', prefix)), None)
        if path.startswith('astrid_video/') or path.startswith('tests/packs/astrid_video/'):
            repo = 'poms_packs'
        elif path.startswith('src/'):
            repo = 'astrid-app'
        if repo is None and len(sources) == 1:
            repo = next(iter(sources))
        if repo is None:
            warnings.append(f'scope repository uncheckable: {task}: {path}')
        else:
            mapped.setdefault(repo, []).append((task, path))

    releases = []
    for release_file in sorted((root / 'releases').glob('[0-9]*.md')):
        brief = records.release_brief(release_file.read_text(), strict=False)
        if any(p['number'] == str(number) for p in brief['plans']) and brief['state'] != 'Final':
            releases.append((release_file, brief))
    dev_only = bool(re.search(r'Run route:\s*astrid-dev-only', plan + '\n' + inputs, re.I))
    if not releases and not dev_only:
        blockers.append('no unpublished release placement')
    elif len(releases) > 1:
        blockers.append('multiple unpublished release placements; select the intended landing')
    elif dev_only:
        info.append('Run route: astrid-dev-only')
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
        if not releases and not dev_only and remote_refs.returncode == 0:
            candidates = sorted(set(re.findall(r'release/(\d+)/main', decisions or '')), key=int)
            for candidate in candidates:
                branch = f'release/{candidate}/main'
                info.append(f'{repo}: proposed {branch} ' + ('exists' if branch in heads else 'absent') + ' (proposal, not placement)')
        if releases and not dev_only:
            release_file, brief = releases[0]
            landing = f"release/{brief['number']}/main"
            # ORS-1 supplies the canonical rule; no rule is inferred from history.
            # Integration point: ORS-2 owns the canonical rule text. Until that
            # contract can be recognized unambiguously, never guess from prose.
            if repo == 'poms_packs':
                blockers.append('poms_packs: landing rule cannot yet be parsed; review pipeline and release pin manually')
                landing = None
            if landing and remote_refs.returncode == 0 and landing not in heads:
                blockers.append(f'{repo}: required landing {landing} missing on remote')
            elif landing and remote_refs.returncode == 0:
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

    overlapping_plans = set()
    for other in sorted((root / 'plans').glob('*/plan.md')):
        if other == matches[0]:
            continue
        try:
            fields = records.project_fields(other.read_text())
            if fields['Status'] != 'active':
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
    for lane_file in sorted((root / 'releases').glob('*/briefs/*.md')):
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
