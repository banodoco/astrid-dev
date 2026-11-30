"""Read-only, conservative readiness report for starting a plan."""
from __future__ import annotations

import os
import posixpath
import re
import subprocess
from pathlib import Path

import records
from workspace import get_workspace, repository_identity, _origin_identity


REPOSITORY_ALIASES = {
    'app': 'astrid-app', 'pack': 'poms_packs', 'astrid-app': 'astrid-app',
    'astrid-runtime': 'astrid-runtime', 'astrid-agent': 'astrid-agent',
    'poms_packs': 'poms_packs', 'astrid-dev': 'astrid-dev',
    'astrid-marketing': 'astrid-marketing',
}
GITHUB_REFERENCE = re.compile(r'https://github\.com/([\w.-]+/[\w.-]+?)(?:\.git)?(?=/|[\s)>\x60]|$)', re.I)
REPOSITORY_ID = re.compile(r'(?<![\w./-])([\w.-]+/[\w.-]+)(?![\w./-])')
SCOPE_REPOSITORY_ID = re.compile(r'(?:^|;)\s*`?([\w.-]+/[\w.-]+)`?(?=\s*:|\s+`)')
CODE = re.compile(r'`([^`]+)`')
REMOTE_HEAD = re.compile(r'([0-9a-f]{40}|[0-9a-f]{64})\trefs/heads/(\S+)', re.I)
SCOPE_VARIABLE = re.compile(r'`(\$[A-Z][A-Z0-9_]*)/')


class Probe:
    planning_repository = None  # Explicit injection for a probe; otherwise use the workspace.

    def git(self, root, *args):
        try:
            return subprocess.run(['git', *args], cwd=root, text=True, capture_output=True,
                                  timeout=20, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0',
                                                   'GIT_NO_LAZY_FETCH': '1', 'GIT_OPTIONAL_LOCKS': '0'})
        except (OSError, subprocess.TimeoutExpired) as exc:
            return subprocess.CompletedProcess(args, 1, '', str(exc))


def scope_cells(text):
    """Read contiguous task tables using their Scope column, in source order."""
    cells, unknown = [], []
    scope_col = None
    for line in text.splitlines():
        if not line.strip().startswith('|'):
            scope_col = None
            continue
        row = records.split_table_row(line)
        if row[0].split(' / ')[0] == 'Task' and 'Scope' in row:
            scope_col = row.index('Scope')
            continue
        if scope_col is None or re.fullmatch(r':?-+:?', row[0]):
            continue
        if not row[0] or len(row) <= scope_col:
            unknown.append(f'malformed task Scope row: {line.strip()}')
            continue
        cell = row[scope_col].strip()
        if cell.casefold() != 'read-only':
            # Excluded paths and required checkouts are outside the changes.
            clauses = re.split(r';(?=(?:[^`]*`[^`]*`)*[^`]*$)', cell)
            cell = ';'.join(clause for clause in clauses if not re.match(r'\s*(?:no|excluding|except)\s+', clause, re.I))
            cell = re.sub(r'\b(?:needs|requires)\s+`\$APP`', '', cell, flags=re.I)
            cells.append((row[0], cell))
    if not cells and not unknown:
        unknown.append('no writable task Scope cells found')
    return cells, unknown


def scope_variables(text):
    preamble = re.split(r'^[ \t]*\|', text, maxsplit=1, flags=re.M)[0]
    definitions = {}
    for name, path in re.findall(r'`(\$[A-Z][A-Z0-9_]*)` is `([\w.-]+(?:/[\w.-]+)+/?)`', preamble):
        if not any(part in ('.', '..') for part in path.split('/')):
            definitions.setdefault(name, set()).add(path.rstrip('/'))
    return {name: next(iter(paths)) for name, paths in definitions.items() if len(paths) == 1}


def scope_paths(cells, full_ids=(), variables=None):
    found, unknown, expansions = [], [], {}
    variables = variables or {}
    for task, cell in cells:
        values = []
        prose = CODE.sub('', cell)
        normalized = cell.replace('`', '')
        repeated_manifests = set(re.findall(
            r'\b(?:each|every|all)\s+([\w.-]+\.(?:yaml|yml|json|toml))\b', normalized, re.I,
        ))
        broad_scope = re.search(
            r'\b(?:each|every|all|shared|common)\b[^|;,.]{0,100}\b(?:code|files?|imports?|elements?|sources?|digests?|timing)\b', prose, re.I,
        ) or re.search(r'\b(?:each|every|all)\s+[\w.-]+\s+(?:sourceClosure|digest)', normalized, re.I) or repeated_manifests
        if broad_scope:
            detail = prose.strip() or cell.strip()
            if repeated_manifests:
                detail += ('; repeated manifest: ' if detail else 'repeated manifest: ')
                detail += ', '.join(sorted(repeated_manifests))
            unknown.append((task, detail))
        for value in CODE.findall(cell):
            if value in repeated_manifests:
                continue
            if value.casefold() in full_ids:
                continue
            value = value.split(':', 1)[0]
            if '/' in value or value.startswith('$') or re.fullmatch(r'(?:\.?[\w-][\w.-]*\.\w+|[A-Z][A-Z0-9_-]+|Makefile|Dockerfile)', value):
                values.append(value)
        if not values:
            unknown.append((task, cell))
        for original in values:
            prefix, _, rest = original.partition('/')
            value = variables[prefix] + '/' + rest if prefix in variables and rest else original
            brace = re.fullmatch(r'([^{}]*)\{([^{}]+)\}([^{}]*)', value)
            paths = [brace[1] + part + brace[3] for part in brace[2].split(',')] if brace else [value]
            for path in paths:
                if re.search(r'[$*?<>\[\]{}\\\s]', path) or path.startswith(('/', '-')) or any(part in {'.', '..'} for part in path.split('/')):
                    unknown.append((task, original if original != value else path))
                else:
                    found.append((task, path))
                    if original != value:
                        expansions[task, path] = original
    return found, unknown, expansions


def scopes(text):
    """Return concrete paths and unresolved expressions for overlap checking."""
    cells, errors = scope_cells(text)
    paths, unknown, _ = scope_paths(cells, variables=scope_variables(text))
    return paths, errors + [f'{task}: {value}' for task, value in unknown]


def github_identity(url):
    try:
        return _origin_identity(url.strip())
    except ValueError:
        return None


def remote_heads(result):
    if result is None or result.returncode:
        return None
    heads = {}
    for line in result.stdout.splitlines():
        match = REMOTE_HEAD.fullmatch(line)
        if not match or set(match[1]) == {'0'} or match[2] in heads:
            return None
        heads[match[2]] = match[1].lower()
    return heads


def task_repositories(task, cell, aliases, full_ids):
    # Use explicit Scope names first. Parenthetical notes can describe
    # dependencies, inputs and implementation details in other repositories.
    code_labels = CODE.sub(
        lambda m: m[1] if m[1].casefold() in aliases or m[1].casefold() in full_ids else '', cell,
    )
    while re.search(r'\([^()]*\)', code_labels):
        code_labels = re.sub(r'\([^()]*\)', '', code_labels)
    qualified = {name.casefold() for name in REPOSITORY_ID.findall(code_labels)} & full_ids
    prose = REPOSITORY_ID.sub('', code_labels)
    explicit = {repo for name, repo in aliases.items() if re.search(rf'(?<![\w/-]){re.escape(name)}(?![\w/-])', prose, re.I)}
    explicit.update(aliases.get(identity.rsplit('/', 1)[1], identity.rsplit('/', 1)[1])
                    for identity in qualified)
    if explicit:
        return explicit, qualified
    title = CODE.sub('', task)
    return {repo for name, repo in aliases.items() if re.search(rf'(?<![\w/-]){re.escape(name)}(?![\w/-])', title, re.I)}, set()


def challenge_status(inputs):
    fields = records.named_field_matches(inputs, ('Challenge',), value_pattern=r'([^\n]*)')
    if len(fields) != 1:
        return None, 'independent Challenge pending or not established (missing or duplicate field)'
    challenge = fields[0]
    summary = challenge[2].strip()
    details = records.section_after_match(inputs, challenge, boundary=r'^(?:\*\*[^\n]+:\*\*|#{1,6} )')
    status = re.fullmatch(r'(Reviewed|Not needed)\s*[—–:-]\s*(.*)', summary, re.I)
    if not status:
        return summary, 'independent Challenge pending or not established'
    reviewed = status[1].casefold() == 'reviewed'
    if reviewed:
        source = re.search(
            r'https?://[A-Za-z0-9][^\s<>()\]]*|'
            r'\[[^\]]+\]\((?:(?:\.{1,2}/|/)[^\s)]+|[\w./-]+\.\w+(?:#[\w.-]+)?)\)',
            CODE.sub('', status[2]),
        )
        if not source:
            return summary, 'Challenge status ambiguous: independent review not documented with a source link'
    elif (not re.search(r'\w', status[2]) or records.is_placeholder(
        status[2], records.PLACEHOLDERS_PLANNING | {'because'}, trim=' .-—–`*', empty=True,
    )):
        return summary, 'Challenge status ambiguous: Not needed requires a reason'
    elif re.search(r'\b(?:pending|partial)\b', status[2], re.I):
        return summary, 'Challenge status ambiguous: ' + summary
    else:
        # A declared Not needed outcome is justified by its reason; review
        # completion rules apply only when the declaration says Reviewed.
        return summary, None
    statement = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', status[2])
    # In a finding, the quoted term can describe an earlier representation.
    # Keep quoted Pending everywhere else, including the status statement.
    details = re.sub(
        r'\bnot only the literal word\s+(?:`Pending`|"Pending"|\'Pending\'|“Pending”|‘Pending’)',
        '', details, flags=re.I,
    )
    text = ' '.join((statement + ' ' + details).split())
    if re.search(r'\b(?:current\s+)?status\s*:\s*(?:partial|incomplete)\b', text, re.I):
        return summary, 'Challenge status ambiguous: ' + summary
    review = r'\bindependent(?:\s+\w+(?:-\w+)?){0,3}\s+(?:review|critique|critic|advisor|reviewer|agent)\b'
    completion_verbs = r'(?:completed|recorded|conducted|held|found|returned|checked|reviewed|verified|done|obtained|happened)'
    unfinished = re.search(
        r'\b(?:pending|outstanding|self[- ]review|await(?:ing|s)?|'
        r'(?:still|yet to) (?:need\w*|require\w*|await\w*|obtain\w*|review|take place|run|happen)|'
        r'not (?:yet |the required )?(?:independent|complete(?:d)?|done|obtained|recorded|reviewed|happened)|'
        r'(?:no|next:)\s+(?:\w+\s+){0,3}independent (?:review|critique))\b',
        text, re.I,
    ) or re.search(
        review + r'[^.?!;]*\b(?:(?:not|never|cannot|can[’\']t|hasn[’\']t|wasn[’\']t|hadn[’\']t)\b[^.?!;]*\b'
        + completion_verbs + r'|requested|required|scheduled|planned|to be (?:done|run|obtained)|'
        r'will (?:run|happen|take place|be completed))\b',
        text, re.I,
    ) or re.search(r'\b(?:no|without)\s+(?:\w+\s+){0,3}' + review, text, re.I)
    if reviewed and re.search(
        r'\b(?:(?:review|critique)\s+(?:(?:is|was|has been)\s+)?(?:requested|required|scheduled|planned)|'
        r'will be reviewed independently)\b',
        text, re.I,
    ):
        unfinished = True
    if unfinished:
        return summary, 'Challenge status ambiguous: ' + summary
    return summary, None


def release_membership(text, release, number, folder, *, root=None):
    brief = records.release_brief(text, strict=False, root=root)
    members = [plan for plan in brief['plans'] if int(plan['number']) == int(number)]
    # Detect a target membership even when its row has malformed Markdown.
    headings = records.matching_sections(text, r'^## Included plans[ \t]*$')
    included = '\n'.join(records.section_after_match(text, heading, boundary=r'^## ') for heading in headings)
    settings = get_workspace()
    project_dir = settings.relative_path("projects").as_posix()
    link_dir = posixpath.relpath(project_dir, settings.relative_path("releases").as_posix())
    roots = "|".join(re.escape(path) for path in {project_dir, link_dir})
    references_plan = re.search(rf'\bPlan\s+0*{number}\b|(?:{roots})/0*{number}-[^/)\s]+/plan\.md', included, re.I)
    if not members and not references_plan:
        return None, False
    header = re.split(r'^## ', text, maxsplit=1, flags=re.M)[0]
    malformed = (
        brief['state'] not in ('Draft', 'Final')
        or len(records.named_field_matches(header, ('State',))) != 1
        or brief['number'] != release or brief['title_number'] != release
        or brief['errors'] or len(members) != 1 or members[0]['folder'] != folder
    )
    return brief['state'], bool(malformed)


def release_placements(root, probe, main_sha, live_verified, number, folder, blockers, info):
    settings = get_workspace()
    release_dir = settings.relative_path("releases")
    release_id = settings.id_pattern("release")
    files = {path.relative_to(root).as_posix() for path in (root / release_dir).glob('*.md')
             if re.fullmatch(release_id, path.stem)}
    tracked_files = set()
    if main_sha:
        tracked = probe.git(root, 'ls-tree', '-r', '--name-only', main_sha, '--', release_dir.as_posix() + '/')
        if tracked.returncode:
            blockers.append('release placement on main cannot be enumerated')
        else:
            tracked_files.update(name for name in tracked.stdout.splitlines()
                                 if Path(name).parent == release_dir and Path(name).suffix == '.md'
                                 and re.fullmatch(release_id, Path(name).stem))
    placements = []
    for name in sorted(files | tracked_files):
        path = root / name
        merged_state, merged_ambiguous = None, False
        merged_text = None
        if name in tracked_files:
            recorded = probe.git(root, 'show', f'{main_sha}:{name}')
            if recorded.returncode:
                blockers.append(f'{name}: release record on main could not be checked')
            else:
                merged_text = recorded.stdout
                merged_state, merged_ambiguous = release_membership(merged_text, path.stem, number, folder, root=root)
        try:
            current_text = path.read_text() if name in files else None
        except (OSError, UnicodeError):
            blockers.append(f'{name}: working-tree release record could not be read')
            current_text = None
        current_state, current_ambiguous = release_membership(current_text, path.stem, number, folder, root=root) if current_text is not None else (None, False)
        if merged_ambiguous or current_ambiguous:
            blockers.append(f'{name}: release placement or plan identity is ambiguous')
        if (merged_state or merged_ambiguous) and current_text != merged_text:
            change = 'is missing' if current_text is None else 'differs'
            blockers.append(f'{name}: main contains plan placement but working-tree record {change}')
        if (current_state or current_ambiguous) and current_state != 'Final' and (not live_verified or merged_text != current_text):
            blockers.append(f'{name}: placement is not verified against live main; working-tree placement is provisional')
        if merged_state == 'Draft' and not merged_ambiguous:
            provenance = 'live main' if live_verified else 'local origin/main'
            info.append(f'Release {path.stem}: Draft placement on {provenance}')
            placements.append(path.stem)
        elif current_state == 'Draft' and not current_ambiguous:
            info.append(f'Release {path.stem}: Draft placement in the working tree')
            placements.append(path.stem)
    return placements


def run(root: Path, number: int, *, probe=None):
    probe = probe or Probe()
    blockers, warnings, info = [], [], []
    settings = get_workspace()
    project_dir = settings.relative_path("projects")
    release_dir = settings.relative_path("releases")
    release_id = settings.id_pattern("release")
    try:
        planning_repository = probe.planning_repository or repository_identity()
    except ValueError as exc:
        print(f'BLOCKER: {exc}')
        return 1
    # Count numeric lookalikes as well as valid components to preserve the
    # ambiguity guard; only the declared component can be selected.
    matches = sorted(
        path for path in (root / project_dir).glob('*/plan.md')
        if path.parent.name.split('-', 1)[0].isdecimal()
        and int(path.parent.name.split('-', 1)[0]) == number
        and '-' in path.parent.name
    )
    if len(matches) != 1:
        print(f'BLOCKER: expected one plan {number}, found {len(matches)}')
        return 1
    folder = matches[0].parent
    if not re.fullmatch(settings.id_pattern("project", component=True), folder.name):
        print(f'BLOCKER: invalid plan folder {folder.relative_to(root).as_posix()}')
        return 1
    try:
        plan = matches[0].read_text()
        inputs = (folder / 'inputs.md').read_text()
        tasks = (folder / 'tasks.md').read_text()
    except (OSError, UnicodeError) as exc:
        print(f'BLOCKER: cannot read plan records: {exc}')
        return 1
    info.append('Live working-tree report; remote refs and attached checkouts are observations, not execution bases.')
    relpaths = [str((folder / name).relative_to(root)) for name in ('plan.md', 'inputs.md', 'tasks.md')]
    main = probe.git(root, 'rev-parse', '--verify', 'refs/remotes/origin/main^{commit}')
    main_sha = main.stdout.strip() if not main.returncode else None
    origin = probe.git(root, 'remote', 'get-url', 'origin')
    origin_url = origin.stdout.strip() if not origin.returncode else ''
    if origin_url and (planning_repository is None or github_identity(origin_url) != planning_repository):
        blockers.append(f'astrid-dev origin does not match the planning repository {planning_repository}')
        origin_url = ''
        main_sha = None
    live_main = probe.git(root, 'ls-remote', '--heads', origin_url, 'refs/heads/main') if origin_url else None
    planning_heads = remote_heads(live_main)
    advertised = planning_heads['main'] if planning_heads and set(planning_heads) == {'main'} else None
    if advertised and main_sha != advertised:
        available = probe.git(root, 'cat-file', '-e', f'{advertised}^{{commit}}')
        if not available.returncode:
            main_sha = advertised
    live_verified = bool(advertised and main_sha == advertised)
    if not advertised:
        blockers.append('plan merge cannot be verified against live origin/main')
    elif not live_verified:
        blockers.append(f'local origin/main is stale or unavailable; plan merge against live main {advertised} not checked')
    if not main_sha:
        blockers.append('plan merge on origin/main cannot be checked: local origin/main unavailable')
    else:
        recorded = [probe.git(root, 'show', f'{main_sha}:{path}') for path in relpaths]
        if any(result.returncode or result.stdout != current for result, current in zip(recorded, (plan, inputs, tasks))):
            blockers.append('plan records differ from local origin/main; merged plan not established')
        else:
            ref = 'live origin/main' if live_verified else 'local origin/main only'
            info.append(f'plan records match {ref} at {main_sha}')

    scope_decisions = records.named_field_matches(inputs, ('Scope decision',))
    if scope_decisions and (len(scope_decisions) != 1 or not re.match(r'Accepted\s*[—–:-]\s*\S', scope_decisions[0][2], re.I)):
        blockers.append('owner Scope decision pending or ambiguous')

    decision_sections = records.matching_sections(inputs, r'^## Owner decisions[ \t]*$')
    if len(decision_sections) > 1:
        blockers.append('owner decisions section duplicated; review each section manually')
    decisions = records.section(inputs, 'Owner decisions', missing='none')
    if decisions is None:
        blockers.append('owner decisions section missing; cannot assess decisions')
    else:
        entries = re.findall(r'^-\s+(?:\*\*)?(D\d+)\b([^\n]*)', decisions, re.M)
        if not entries and decisions.strip().casefold() != 'none':
            blockers.append('owner decisions cannot be parsed; review section manually')
        for line in decisions.splitlines():
            if re.match(r'^-\s+(?:\*\*)?D\d+\b', line):
                continue
            candidate = re.match(r'^(?:[>#+*|-]+\s*|\d+[.)]\s+)?[`*_]*D\d+\b', line.strip(), re.I)
            if candidate or line.strip().startswith(('- ', '* ', '+ ')):
                blockers.append('owner decision entry unrecognized: ' + line.strip())
        seen = set()
        for key, entry in entries:
            if key in seen:
                blockers.append(f'owner decision duplicated: {key}')
            seen.add(key)
            stamp = re.search(r'\bDecided (?:on )?\(?\d{1,2} [A-Za-z]+ \d{4}\)?:', entry, re.I)
            choice = entry[stamp.end():].strip().removeprefix('**').strip() if stamp else ''
            if not choice or re.match(r'\b(?:pending|tbd|undecided)\b|^\?', choice, re.I):
                blockers.append('owner decision open or ambiguous: ' + key + entry)
    challenge, challenge_error = challenge_status(inputs)
    if challenge_error:
        blockers.append(challenge_error)
    else:
        info.append('Challenge: ' + challenge)
        if challenge.casefold().startswith('reviewed'):
            warnings.append('Challenge free-text review provenance and reviewed version need human verification')

    planning_name = planning_repository.rsplit('/', 1)[1] if planning_repository else 'astrid-dev'

    def repository_key(identity):
        basename = identity.rsplit('/', 1)[-1]
        return 'astrid-dev' if basename == planning_name else basename

    identities = records.section(inputs, 'Source identities', missing='none') or ''
    sources, remote_identities = {}, {}
    for line in identities.splitlines():
        if not line.strip().startswith('|'):
            continue
        cells = records.split_table_row(line)
        if len(cells) < 2:
            continue
        name = re.fullmatch(r'(`?(?:[\w.-]+/)?[\w.-]+`?)\s+(`?[^\s`]+`?)', cells[0])
        sha = re.fullmatch(r'`?([0-9a-f]{40})`?', cells[1])
        if name and sha:
            identity = name[1].strip('`').casefold()
            repo = repository_key(identity)
            sources.setdefault(repo, set()).add((identity, name[2].strip('`'), sha[1]))
            if '/' in identity:
                remote_identities.setdefault(repo, set()).add(identity)
    if not sources:
        warnings.append('Source identities missing or unparseable; scope history not checked')
    for identity in GITHUB_REFERENCE.findall(inputs + '\n' + plan):
        identity = identity.casefold()
        remote_identities.setdefault(repository_key(identity), set()).add(identity)
    dev_identity = github_identity(origin_url)
    if dev_identity:
        remote_identities.setdefault('astrid-dev', set()).add(dev_identity)
    # The route applies only when stated exactly in the plan header.
    header = re.split(r'^## ', plan, maxsplit=1, flags=re.M)[0]
    route_fields = re.findall(r'^\*\*Run route:\*\*\s*([^\n]*)$', header, re.M)
    dev_only = route_fields == ['astrid-dev-only']
    aliases = REPOSITORY_ALIASES | {name: name for name in remote_identities.keys() | sources.keys()}
    aliases[planning_name] = 'astrid-dev'
    cells, scope_errors = scope_cells(tasks)
    full_ids = set().union(*remote_identities.values())
    for _, cell in cells:
        full_ids.update(identity.casefold() for identity in SCOPE_REPOSITORY_ID.findall(cell)
                        if repository_key(identity.casefold()) in aliases.values())
    variables = scope_variables(tasks)
    paths, unresolved, expansions = scope_paths(cells, full_ids, variables)
    blockers.extend('scope not checkable: ' + item for item in scope_errors)
    mapped, task_owners, scoped_identities = {}, {}, {}
    for task, cell in cells:
        named, qualified = task_repositories(task, cell, aliases, full_ids)
        task_owners.setdefault(task, set()).update(named or ({'astrid-dev'} if dev_only else set()))
        for identity in qualified:
            scoped_identities.setdefault(repository_key(identity), set()).add(identity)
    variable_owners = {}
    for task, cell in cells:
        for variable in set(SCOPE_VARIABLE.findall(cell)) & variables.keys():
            variable_owners.setdefault(variable, set()).update(task_owners[task])
    for task, cell in cells:
        if not task_owners[task]:
            for variable in SCOPE_VARIABLE.findall(cell):
                task_owners[task].update(variable_owners.get(variable, ()))
        # Reachability still needs checking when the paths cannot be checked.
        for repo in task_owners[task]:
            mapped.setdefault(repo, [])
    for task, value in unresolved:
        output = warnings if len(task_owners[task]) == 1 else blockers
        output.append(f'scope not checkable: {task}: {value}')
    for task, path in paths:
        named = task_owners[task]
        if len(named) == 1:
            mapped[next(iter(named))].append((task, path))
        else:
            blockers.append(f'scope repository uncheckable: {task}: {path}')

    releases = release_placements(root, probe, main_sha, live_verified, number, folder.name, blockers, info)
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
    checked_paths = set()
    for repo, entries in sorted(mapped.items()):
        evidence = remote_identities.get(repo, set())
        qualified = scoped_identities.get(repo, set())
        url = None
        identity = None
        if len(qualified) > 1 or (not qualified and len(evidence) > 1):
            urls = ', '.join(f'https://github.com/{item}' for item in sorted(qualified or evidence))
            blockers.append(f'{repo}: conflicting remote identities: {urls}')
        elif repo == 'astrid-dev':
            if qualified and qualified != {dev_identity}:
                blockers.append('astrid-dev: Scope identity does not match origin')
            else:
                identity, url = dev_identity, origin_url
        elif qualified:
            identity = next(iter(qualified))
        elif evidence:
            reference = next(iter(evidence))
            if dev_identity and reference.split('/')[0] != dev_identity.split('/')[0]:
                blockers.append(f'{repo}: {reference} does not establish the target repository; use its full identity in Scope')
            else:
                identity = reference
                if not dev_identity:
                    blockers.append(f'{repo}: {reference} cannot be confirmed as the target; use its full identity in Scope')
        if identity and not url:
            url = f'https://github.com/{identity}'
        if not url:
            blockers.append(f'{repo}: remote identity unavailable; reachability and landing cannot be checked')
            warnings.append(f'{repo}: scope history not checked (remote identity unavailable)')
            continue
        remote_refs = remote_heads(probe.git(root, 'ls-remote', '--heads', url))
        reachable = remote_refs is not None
        heads = set(remote_refs) if reachable else set()
        release_heads = sorted(head for head in heads if re.fullmatch(rf'release/(?:{release_id})/main', head))
        if not reachable:
            blockers.append(f'{repo}: remote unreachable or uncheckable')
        else:
            provisional_ref = ' (provisional target)' if repo != 'astrid-dev' and not (qualified or dev_identity) else ''
            info.append(f'{repo}: reachable at {identity or "origin"} ({len(heads)} heads)' + provisional_ref)
            if release_heads:
                info.append(f'{repo}: advertised release branches: ' + ', '.join(release_heads))
            else:
                info.append(f'{repo}: no release branches advertised; the landing rule requires a PR to main and the release pins the shipped commit')
        if (not releases or not live_verified) and not dev_only and reachable:
            proposed = sorted({m.group("number") for m in re.finditer(rf'release/(?P<number>{release_id})/main', decisions or '')
                               if m.group("number").isdecimal()}, key=int)
            for candidate in proposed:
                branch = f'release/{candidate}/main'
                info.append(f'{repo}: proposed {branch} ' + ('exists' if branch in heads else 'absent') + ' (proposal, not placement)')
        if len(releases) == 1 and not dev_only:
            if reachable:
                landing = f'release/{releases[0]}/main' if release_heads else 'main'
                provisional = ' (placement has not been verified against live main)' if not live_verified else ''
                if landing not in heads:
                    blockers.append(f'{repo}: required landing {landing} missing on remote' + provisional)
                else:
                    info.append(f'{repo}: landing {landing} exists' + provisional)
            info.append(f'{repo}: plan branches are to be created; their absence is not a blocker')
        source_names = {repo, identity}
        if repo == 'astrid-dev':
            source_names.add(planning_name)
        source = {item for item in sources.get(repo, set()) if item[0] in source_names}
        checkouts = [root] if repo == 'astrid-dev' else [p / repo for p in (root.parent, root.parent.parent) if (p / repo / '.git').exists()]
        if len(source) != 1 or not checkouts:
            warnings.append(f'{repo}: scope history not checked (source identity or attached checkout unavailable)')
            continue
        _, ref, sha = next(iter(source))
        checkout = None
        for candidate in checkouts:
            remote = probe.git(candidate, 'remote', 'get-url', 'origin')
            remote_url = remote.stdout.strip()
            if not remote.returncode and (github_identity(remote_url) == identity if identity else remote_url == url):
                checkout = candidate
                break
        if not checkout:
            warnings.append(f'{repo}: scope history not checked (checkout origin identity does not match)')
            continue
        tip = probe.git(checkout, 'rev-parse', '--verify', '--end-of-options', f'{ref}^{{commit}}')
        tip_sha = tip.stdout.strip()
        if tip.returncode or probe.git(checkout, 'merge-base', '--is-ancestor', sha, tip_sha).returncode:
            warnings.append(f'{repo}: scope history not checked (source is not a verified ancestor of local {ref})')
            continue
        for task, path in entries:
            result = probe.git(checkout, '--literal-pathspecs', 'log', '--full-history', '--format=%h %s', f'{sha}..{tip_sha}', '--', path)
            if result.returncode:
                warnings.append(f'{repo} {task} {path}: history not checked (identity/ref unavailable)')
            else:
                checked_paths.add((task, path))
                commits = result.stdout.splitlines()
                info.append(f'{repo} {task} {path}: {len(commits)} commits since {sha} on local {ref}' + (': ' + '; '.join(commits) if commits else ''))
    for (task, path), original in expansions.items():
        if (task, path) not in checked_paths and len(task_owners[task]) == 1:
            warnings.append(f'scope not checkable: {task}: {original} (resolved to {path}; history unavailable)')
    if not mapped:
        blockers.append('changed repositories could not be established from task scopes')

    # Membership is a planning decision, so inspect the lane briefs from the
    # same origin/main tree used above to verify the selected plan. The
    # checkout can lag behind a fetched remote ref while plan records match.
    lane_sources = set()
    if main_sha:
        listed = probe.git(root, 'ls-tree', '-r', '--name-only', main_sha, '--', release_dir.as_posix())
        if not listed.returncode:
            for lane_path in listed.stdout.splitlines():
                if not re.fullmatch(rf'{re.escape(release_dir.as_posix())}/[^/]+/briefs/[^/]+\.md', lane_path):
                    continue
                content = probe.git(root, 'show', f'{main_sha}:{lane_path}')
                if content.returncode:
                    blockers.append(f'origin/main lane membership cannot be verified: {lane_path} could not be read')
                else:
                    lane_sources.add((lane_path, content.stdout))
        else:
            blockers.append('origin/main lane membership cannot be verified: lane briefs could not be listed')
    # Also include local additions and edits: prepare runs against the user's
    # working tree, whose uncommitted lane state must remain visible.
    for path in sorted((root / release_dir).glob('*/briefs/*.md')):
        try:
            lane_sources.add((path.relative_to(root).as_posix(), path.read_text()))
        except (OSError, UnicodeError) as exc:
            warnings.append(f'{path.relative_to(root)}: lane membership not checked: {exc}')
    lane_files = sorted(lane_sources)
    lane_members = set()
    selected_lane_memberships = []
    for lane_path, lane_text in lane_files:
        try:
            if records.is_lane_brief(lane_text):
                lane = records.lane_brief(lane_text, lane_path)
                if lane['state'] in ('prepared', 'running', 'paused'):
                    for item in lane['plans']:
                        if item['path']:
                            lane_members.add(item['path'])
                            if item['path'] == relpaths[0]:
                                selected_lane_memberships.append(lane_path)
        except (OSError, ValueError) as exc:
            warnings.append(f'{lane_path}: lane membership not checked: {exc}')
    for lane_path in selected_lane_memberships:
        blockers.append(f'selected plan already belongs to active lane {lane_path}')
    overlapping_plans = set()
    plan_observations = set()
    if main_sha:
        listed = probe.git(root, 'ls-tree', '-r', '--name-only', main_sha, '--', project_dir.as_posix())
        if not listed.returncode:
            main_plan_paths = [path for path in listed.stdout.splitlines()
                               if re.fullmatch(rf'{re.escape(project_dir.as_posix())}/[^/]+/plan\.md', path)]
            for plan_path in main_plan_paths:
                plan_result = probe.git(root, 'show', f'{main_sha}:{plan_path}')
                if plan_result.returncode:
                    warnings.append(f'{plan_path}: overlap data not checked in origin/main')
                    continue
                task_path = f'{plan_path.rsplit("/", 1)[0]}/tasks.md'
                task_result = probe.git(root, 'show', f'{main_sha}:{task_path}')
                task_text = task_result.stdout if not task_result.returncode else None
                plan_observations.add((plan_path, plan_result.stdout, task_text))
        else:
            warnings.append('origin/main plan records could not be listed; overlap results may be incomplete')
    # Retain both distinct snapshots: a stale local record must not hide a
    # newer active state on main, and local edits remain useful diagnostics.
    for plan_file in sorted((root / project_dir).glob('*/plan.md')):
        plan_path = plan_file.relative_to(root).as_posix()
        try:
            plan_text = plan_file.read_text()
        except (OSError, UnicodeError) as exc:
            warnings.append(f'{plan_path}: overlap not checked: {exc}')
            continue
        task_file = plan_file.parent / 'tasks.md'
        task_path = f'{plan_file.parent.relative_to(root).as_posix()}/tasks.md'
        task_text = None
        if task_file.exists():
            try:
                task_text = task_file.read_text()
            except (OSError, UnicodeError) as exc:
                warnings.append(f'{task_path}: overlap not checked: {exc}')
        plan_observations.add((plan_path, plan_text, task_text))
    for other_plan_path, other_plan_text, other_tasks_text in sorted(
        plan_observations,
        key=lambda item: (item[0], item[1], item[2] is not None, item[2] or ''),
    ):
        if other_plan_path == relpaths[0]:
            continue
        try:
            fields = records.project_fields(other_plan_text)
            if fields['Status'] != 'active' and other_plan_path not in lane_members:
                continue
            if other_tasks_text is None:
                warnings.append(f'{other_plan_path.rsplit("/", 1)[0].split("/")[-1]}: active plan has no tasks; overlap not checked')
                continue
            theirs, unknown = scopes(other_tasks_text)
            for _, path in paths:
                for task, other_scope in theirs:
                    if path == other_scope or other_scope.startswith(path.rstrip('/') + '/') or path.startswith(other_scope.rstrip('/') + '/'):
                        overlapping_plans.add(other_plan_path)
                        other_name = other_plan_path.rsplit('/', 1)[0].split('/')[-1]
                        warnings.append(f'possible overlap {other_name} {task}: {path} / {other_scope}; repository identity requires review')
            if unknown:
                warnings.append(f'{other_plan_path.rsplit("/", 1)[0].split("/")[-1]}: some scopes uncheckable for overlap')
        except (OSError, ValueError) as exc:
            warnings.append(f'{other_plan_path.rsplit("/", 1)[0].split("/")[-1]}: overlap not checked: {exc}')
    for lane_path, lane_text in lane_files:
        try:
            if not records.is_lane_brief(lane_text):
                continue
            lane = records.lane_brief(lane_text, lane_path)
            if lane['state'] in ('prepared', 'running', 'paused'):
                for item in lane['plans']:
                    if item['path'] in overlapping_plans:
                        warnings.append(f"lane {lane_path} includes overlapping {item['label']}")
                if lane['errors']:
                    warnings.append(f'{lane_path}: lane metadata ambiguous; overlap may be incomplete')
        except (OSError, ValueError) as exc:
            warnings.append(f'{lane_path}: lane overlap not checked: {exc}')
    warnings.append('overlap results may be incomplete where task scopes or repository identities are uncheckable')
    print(f'Run prepare {number}')
    for label, items in [('INFO', info), ('WARNING', warnings), ('BLOCKER', blockers)]:
        for item in dict.fromkeys(items):
            print(f'{label}: {item}')
    return int(bool(blockers))
