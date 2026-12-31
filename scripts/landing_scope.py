"""`task landing-scope`: does a card's landing PR carry only that card's files?

Read-only. Compares the files a pull request changes with the files the card's task row declares
in its Scope cell, for the PR's repository, and reports the PR's commits. It exists because
astrid-runtime#166 (Plan 125 EA-2f into `release/18/main`) carried 56 commits and 70 files of other
plans' unfinished work from the lineage its task branch was cut from, and nobody saw it until full
CI was red; the minimal re-cut (#167) changed 15 files.

Signals, and why:
- Files (advisory). Show supporting edits for the reviewer to assess with the
  outcome and proof. Explicitly acknowledged paths are listed separately.
- Commits (reported, not judged). Commits whose message does not name the card are listed so the
  reader can see what came along. Naming the card in a commit is a habit, not a recorded rule
  (merge and regeneration commits often omit it), and comparing with the task branch would not
  help: #166's head was the task branch tip, so every foreign commit was on it.

Also flags an incomplete listing (GitHub lists at most 250 commits and 3000 files per PR).
"""
from __future__ import annotations

import fnmatch
import re
from pathlib import Path

USAGE = ("usage: astrid_dev.py task landing-scope <plan> <card> --repo <owner/repo> --pr <n> "
         "[--allow <path>]...")
REPOSITORIES = ("astrid-dev", "astrid-agent", "astrid-app", "astrid-runtime", "otto", "VibeComfy",
                "astrid-pinokio")
# A repository name outside backticks switches which repository the following paths belong to.
# `astrid-dev#3031` is an issue reference and a name after `/` is part of an owner/repo or a path.
# A bare path written in prose (`runtime_protocol/services.py, daemon.py`): a directory path or a
# file name with an extension (38-L9, #2693 7664899054).
BARE_PATH = r"(?:[\w.-]+/)*[\w-]+\.(?:py|ts|tsx|js|json|yaml|yml|toml|md|sh|rs|go)(?![\w/`-])"
# A line or line range a card pins its edit to (`store.py:120-180`, `daemon.py:42`,
# `commit.py:169-172,302-305`), as the R20 TE-6 rows scope a narrow deletion. What a reservation
# locks is the containing file, so the suffix is not part of the path.
_LINES = r"\s*:\s*\d+(?:\s*-\s*\d+)?(?:\s*,\s*\d+(?:\s*-\s*\d+)?)*"
_TOKEN = re.compile(r"`([^`\n]+)`|(?<![\w/.-])(" + "|".join(map(re.escape, REPOSITORIES))
                    + r")(?![\w#/.-])"
                    r"|(?<![\w/.`-])(" + BARE_PATH + ")")
_PATH = re.compile(r"[\w.*?\[\]-]+(?:/[\w.*?\[\]-]*)*")
_SHOWN = 12


def _scope_path(text):
    """The repository-relative file one Scope token names, or "" when it names none.

    A symbol (`service.py::_run`) and a line or line range pinned to the file (`store.py:120-180`,
    `commit.py:169-172,302-305`) are not part of its path, so a card naming a range reserves the
    containing file deterministically. A token whose suffix is neither (`daemon.py:later`), whose
    path is empty (`:169-172`), absolute or a parent directory names no file at all.
    """
    path = re.sub(_LINES + r"$", "", text.split("::", 1)[0].strip()).strip()
    # A path has a directory or a file extension; `_clip_identity` and `window_cache_key`
    # are symbols, `task/125/EA-2f` is a branch.
    if (not path or ".." in path.split("/") or not _PATH.fullmatch(path)
            or path.startswith(("task/", "release/"))
            or ("/" not in path and not re.search(r"\.\w+$", path))):
        return ""
    return path


def scope_paths(scope):
    """{repository or None: [path patterns]} named in a Scope cell, in order. Paths before any
    repository name are keyed None and apply to every repository. A path the cell names twice,
    whatever line ranges it pinned, is listed once."""
    text = re.sub(r"https?://\S+", "", scope or "")
    result, current = {}, None
    for hit in _TOKEN.finditer(text):
        if hit[2]:
            current = hit[2].casefold()
            continue
        path = _scope_path(hit[1] or hit[3])
        if not path:
            continue
        named = result.setdefault(current, [])
        if path not in named:
            named.append(path)
    return result


def in_scope(filename, patterns):
    for pattern in patterns:
        if pattern.endswith("/"):
            if filename.startswith(pattern):
                return True
        elif filename == pattern or fnmatch.fnmatchcase(filename, pattern):
            return True
        elif "/" not in pattern and filename.endswith("/" + pattern):
            # A bare file name in prose (`daemon.py`) names that file in whatever directory it is.
            return True
    return False


def names_card(message, card):
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(card)}(?![A-Za-z0-9]|\.\d)", message or "", re.I) is not None


def _pages(get, endpoint, limit):
    items, page = [], 1
    while True:
        batch = get(f"{endpoint}?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError(f"unexpected response from {endpoint}")
        items += batch
        if len(batch) < 100 or len(items) >= limit:
            return items
        page += 1


def task_row(root, plan, card):
    from otto_dev import _dev_rows

    from records import PROJECTS

    plans = Path(root, PROJECTS)
    folders = sorted({*plans.glob(f"{plan}-*"), *plans.glob(f"{plan:02d}-*")})
    if len(folders) != 1:
        raise ValueError(f"expected one {PROJECTS}/{plan:02d}-* folder, found {len(folders)}")
    rows = [row for row in _dev_rows((folders[0] / "tasks.md").read_text(encoding="utf-8"))
            if row.task_id == card]
    if len(rows) != 1:
        raise ValueError(f"Plan {plan} has no card {card!r} in {folders[0].name}/tasks.md")
    return rows[0]


def report(plan, card, scope, repository, number, get, allow=()):
    """(lines, ok) for PR `number` in `repository` against the card's Scope cell."""
    pull = get(f"/repos/{repository}/pulls/{number}")
    commits = _pages(get, f"/repos/{repository}/pulls/{number}/commits", 250)
    files = [item["filename"] for item in _pages(get, f"/repos/{repository}/pulls/{number}/files", 3000)]
    declared = scope_paths(scope)
    short = repository.rsplit("/", 1)[-1].casefold()
    patterns = declared.get(None, []) + declared.get(short, [])
    allowed = [name for name in files if not in_scope(name, patterns) and name in allow]
    outside = [name for name in files if not in_scope(name, patterns) and name not in allow]
    foreign = [item for item in commits if not names_card(item["commit"]["message"], card)]
    lines = [f"Landing scope: Plan {plan} {card} -> {repository}#{number} "
             f"({pull['head']['ref']} -> {pull['base']['ref']})",
             f"Commits ahead of base: {len(commits)} ({len(commits) - len(foreign)} name {card}, "
             f"{len(foreign)} do not)",
             f"Files changed: {len(files)}; forecast: {len(files) - len(outside) - len(allowed)}; "
             f"allowed by --allow: {len(allowed)}; unexpected: {len(outside)}"]
    problems = []
    base_ref, head_ref = pull["base"]["ref"], pull["head"]["ref"]
    release = re.fullmatch(r"release/(\d+)/main", base_ref)
    if release and not head_ref.startswith(f"release/{release[1]}/"):
        # The product repositories' `landing reference` job refuses it after a full CI run
        # (astrid-runtime#170 from task/38/38-L9-2, 13 Dec 2026).
        problems.append(f"a pull request into {base_ref} must come from release/{release[1]}/plan-<PP> "
                        f"or release/{release[1]}/<topic>, not {head_ref}")
    if not patterns and declared and None not in declared and short not in declared:
        problems.append(f"the card names other repositories but its Scope names no {short} files")
    elif not patterns and outside:
        # Prose-only forecasts give the reviewer no reliable path filter.
        lines.append(f"Note: Scope names no {short} files. Review the full diff.")
    elif not patterns:
        lines.append(f"Note: the {card} row's Scope names no {short} files; every file is allowed by name.")
    if len(commits) < pull.get("commits", 0) or len(files) < pull.get("changed_files", 0):
        problems.append(f"GitHub listed {len(commits)} of {pull.get('commits')} commits and "
                        f"{len(files)} of {pull.get('changed_files')} files; the listing is incomplete")
    if outside:
        lines += ["Unexpected files for review:"] + [f"  {name}" for name in outside]
    if allowed:
        lines += ["Allowed (carried, named with --allow):"] + [f"  {name}" for name in allowed]
    if foreign:
        lines.append(f"Commits not naming {card} ({min(len(foreign), _SHOWN)} of {len(foreign)} shown):")
        lines += [f"  {item['sha'][:8]} {item['commit']['message'].splitlines()[0][:100]}"
                  for item in foreign[:_SHOWN]]
    if problems:
        lines.append("FLAG: " + "; ".join(problems) + ". Resolve the landing issue before proceeding.")
    elif outside:
        lines.append(f"ADVISORY: review {len(outside)} unexpected file(s) against {card}'s outcome and proof.")
    else:
        lines.append(f"PASS: every changed file is in {card}'s declared scope"
                     + (" or explicitly allowed" if allowed else "") + ".")
    return lines, not problems


def parse(arguments):
    rest, options = list(arguments), {"allow": []}
    positional = []
    while rest:
        word = rest.pop(0)
        if word in ("--repo", "--pr", "--allow") and rest:
            value = rest.pop(0)
            if word == "--allow":
                options["allow"].append(value)
            elif word[2:] in options:
                raise ValueError(USAGE)
            else:
                options[word[2:]] = value
        elif not word.startswith("-"):
            positional.append(word)
        else:
            raise ValueError(USAGE)
    if len(positional) != 2 or "repo" not in options or "pr" not in options:
        raise ValueError(USAGE)
    if not positional[0].isdigit() or not options["pr"].isdigit() or options["repo"].count("/") != 1:
        raise ValueError(USAGE)
    return int(positional[0]), positional[1], options["repo"], int(options["pr"]), tuple(options["allow"])


def main(root, arguments, get=None):
    import sys

    if arguments in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    try:
        plan, card, repository, number, allow = parse(arguments)
    except ValueError:
        print(USAGE, file=sys.stderr)
        return 2
    if get is None:
        import gh_cache
        get = gh_cache.get
    try:
        row = task_row(root, plan, card)
        lines, ok = report(plan, card, row.scope, repository, number, get, allow)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR task landing-scope: {exc}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0 if ok else 1
