"""Resolve table-row conflicts in records-only planning pull requests.

Records PRs that edit the same or adjacent rows of one project's tasks.md or
inputs.md conflict when their hunks touch. ``resolve <pr>`` merges main into such
a PR's branch only when every conflict is whole table rows. A row (keyed by the
first word of the first cell) is merged cell by cell against the merge base: a
cell changed on only one side takes that side, and one changed identically on
both takes either. Each side keeps the rows it changed and added; a cell changed
differently on both sides, and anything else, is refused and left for a person.
The result is pushed as an ordinary merge commit; nothing is force-pushed.

``sweep`` does the same for every open pull request against main, skipping those
that are not records-only or not conflicted. Both read GitHub with ``gh api``
(REST only) and operate on the git checkout given by ``--git-dir``.
"""

import argparse
from itertools import zip_longest
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import time

from auto_merge import eligibility_reason
from auto_merge_author import with_verified_author
from workspace import get_workspace, repository_identity

# Longer than any marker a person would type, so content cannot imitate one.
MARKER_SIZE = 41
RECORDS = {"tasks.md", "inputs.md"}
OURS, BASE, SPLIT, THEIRS = ("<" * MARKER_SIZE, "|" * MARKER_SIZE, "=" * MARKER_SIZE, ">" * MARKER_SIZE)
TABLE_ROW = re.compile(r"\|(.*)\|[ \t]*")
UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
SEPARATOR_CELL = re.compile(r"\s*:?-+:?\s*")


class Refused(Exception):
    """The pull request or a conflict is outside what this resolver may decide."""


def records_path(path):
    """True for a canonical ``<projects>/<NN-slug>/tasks.md`` or ``inputs.md`` path."""
    if (not isinstance(path, str) or "\\" in path
            or any(part in {"", ".", ".."} for part in path.split("/"))):
        return False
    settings = get_workspace()
    projects = PurePosixPath(settings.relative_path("projects").as_posix())
    candidate = PurePosixPath(path)
    return (candidate.name in RECORDS and candidate.parent.parent == projects
            and re.fullmatch(settings.id_pattern("project", component=True), candidate.parent.name) is not None)


def records_only_reason(files):
    """Return None when every changed file is a modified project tasks.md or inputs.md."""
    if not files:
        return "empty file list"
    for file in files:
        if file.get("previous_filename") or file.get("status") != "modified":
            return f"{file.get('filename')} is {file.get('status')}, not modified"
        if not records_path(file.get("filename")):
            return f"{file.get('filename')} is not a project tasks.md or inputs.md"
    return None


def row_id(line):
    row = TABLE_ROW.fullmatch(line)
    if not row:
        raise Refused(f"conflict line is not a table row: {line[:80]!r}")
    first = UNESCAPED_PIPE.split(row[1], 1)[0].strip()
    if not first or SEPARATOR_CELL.fullmatch(first):
        raise Refused(f"conflict row has no id: {line[:80]!r}")
    return first.split()[0]


def _keyed(lines, side):
    rows = {}
    for line in lines:
        key = row_id(line)
        if key in rows:
            raise Refused(f"row {key} appears twice on the {side} side of a conflict")
        rows[key] = line
    return rows


def _merge_row(base, ours, theirs):
    """Return one row with every cell merged three-way, or None for a cell both sides changed differently.

    A row a side lacks, like a cell past a side's last one, is None.
    """
    cells = []
    for b, o, t in zip_longest(*(UNESCAPED_PIPE.split(line) if line else [] for line in (base, ours, theirs))):
        if o == b:
            cell = t
        elif t == b or o == t:
            cell = o
        else:
            return None
        if cell is not None:
            cells.append(cell)
    return "|".join(cells)


def resolve_hunk(base, ours, theirs):
    """Combine one conflict's rows; ``ours`` is the PR, ``theirs`` is main.

    Returns the resolved lines and the ids either side changed.
    """
    b, o, t = _keyed(base, "base"), _keyed(ours, "pull request"), _keyed(theirs, "main")
    ids = set(b) | set(o) | set(t)
    changed_ours = {key for key in ids if o.get(key) != b.get(key)}
    changed_theirs = {key for key in ids if t.get(key) != b.get(key)}
    base_order, ours_order, theirs_order = list(b), list(o), list(t)
    if ours_order == base_order:
        order = theirs_order
    elif theirs_order == base_order:
        order = ours_order
    elif ours_order[:len(base_order)] == base_order and theirs_order[:len(base_order)] == base_order:
        # Both appended rows: main's (already merged) come first.
        order = base_order + theirs_order[len(base_order):] + ours_order[len(base_order):]
    else:
        raise Refused("both sides add, remove or reorder rows in one conflict")
    rows, both = [], []
    for key in order:
        row = _merge_row(b.get(key), o.get(key), t.get(key))
        if row is None:
            both.append(key)
        else:
            rows.append(row)
    if both:
        raise Refused(f"both sides changed row {', '.join(sorted(both))}")
    return rows, changed_ours | changed_theirs


def _split(text):
    # Split on "\n" only, as git does; str.splitlines() would also break on other characters.
    return text[:-1].split("\n") if text else []


def _check_input(text, label):
    if text and not text.endswith("\n"):
        raise Refused(f"{label} does not end with a newline")
    if any(line.startswith(marker) for line in _split(text) for marker in (OURS, BASE, SPLIT, THEIRS)):
        raise Refused(f"{label} already contains a conflict marker")


def resolve_text(base, ours, theirs):
    """Return (merged text, sorted changed row ids) or raise Refused."""
    for label, text in (("base", base), ("pull request", ours), ("main", theirs)):
        _check_input(text, label)
    with tempfile.TemporaryDirectory() as directory:
        paths = []
        for name, text in (("ours", ours), ("base", base), ("theirs", theirs)):
            path = Path(directory) / name
            path.write_bytes(text.encode("utf-8"))
            paths.append(str(path))
        done = subprocess.run(["git", "merge-file", "-p", "--diff3", f"--marker-size={MARKER_SIZE}",
                               "-L", "ours", "-L", "base", "-L", "theirs", *paths],
                              capture_output=True, check=False)
    if done.returncode < 0 or done.returncode >= 127:
        raise RuntimeError(f"git merge-file failed: {done.stderr.decode('utf-8', 'replace')}")
    merged, sections, state, rows = [], None, None, set()
    for line in _split(done.stdout.decode("utf-8")):
        if line == f"{OURS} ours":
            if state is not None:
                raise Refused("nested conflict markers")
            sections, state = {"ours": [], "base": [], "theirs": []}, "ours"
        elif line == f"{BASE} base" and state == "ours":
            state = "base"
        elif line == SPLIT and state == "base":
            state = "theirs"
        elif line == f"{THEIRS} theirs" and state == "theirs":
            resolved, changed = resolve_hunk(sections["base"], sections["ours"], sections["theirs"])
            rows.update(changed)
            merged.extend(resolved)
            state = None
        elif state is not None:
            sections[state].append(line)
        else:
            merged.append(line)
    if state is not None:
        raise Refused("unterminated conflict")
    return "".join(line + "\n" for line in merged), sorted(rows)


def gh_api(path, *, paginate=False):
    command = ["gh", "api", *(["--paginate", "--slurp"] if paginate else []), path]
    return json.loads(subprocess.run(command, capture_output=True, check=True, text=True).stdout)


def git(git_dir, *args, check=True):
    done = subprocess.run(["git", "-C", str(git_dir), *args], capture_output=True, text=True, check=False)
    if check and done.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done


def pull_request(api, repo, number, *, attempts=6, delay=5):
    """Fetch a PR, waiting for GitHub to compute its mergeability."""
    for attempt in range(attempts):
        pr = api(f"repos/{repo}/pulls/{number}")
        if pr.get("mergeable") is not None or pr.get("state") != "open":
            return pr
        if attempt + 1 < attempts:
            time.sleep(delay)
    return pr


def pull_request_reason(api, repo, pr):
    """Return None when ``pr`` is an eligible, dirty, records-only PR from this repository."""
    if pr.get("state") != "open":
        return "not open"
    base, head = pr.get("base") or {}, pr.get("head") or {}
    if base.get("ref") != (base.get("repo") or {}).get("default_branch"):
        return "base is not the default branch"
    if (head.get("repo") or {}).get("full_name") != repo or (base.get("repo") or {}).get("full_name") != repo:
        return "head branch is not in this repository"
    if pr.get("mergeable_state") != "dirty":
        return f"mergeable state is {pr.get('mergeable_state')}, not dirty"
    files = [file for page in api(f"repos/{repo}/pulls/{pr['number']}/files?per_page=100", paginate=True)
             for file in page]
    if len(files) != pr.get("changed_files"):
        return "incomplete file list"
    reason = records_only_reason(files)
    if reason:
        return reason
    login = (pr.get("user") or {}).get("login") or ""
    if not re.fullmatch(r"[A-Za-z0-9-]+(\[bot\])?", login):
        return "author login unavailable"
    try:
        verified = with_verified_author(pr, api(f"repos/{repo}/collaborators/{login}/permission"))
    except ValueError as error:
        return str(error)
    paths = [file["filename"] for file in files]
    return eligibility_reason(verified.get("draft"), verified.get("author_association"),
                              [label.get("name") for label in verified.get("labels") or []],
                              verified.get("body"), paths, file_entries=files)


def merge_main(git_dir, remote, pr, *, push=True):
    """Merge main into the PR head in a scratch worktree; return the merge commit."""
    head, ref, main = pr["head"]["sha"], pr["head"]["ref"], pr["base"]["ref"]
    local = f"refs/records-conflicts/{pr['number']}"
    git(git_dir, "fetch", "--no-tags", "--quiet", remote,
        f"+refs/heads/{main}:{local}/main", f"+refs/heads/{ref}:{local}/head")
    if git(git_dir, "rev-parse", f"{local}/head").stdout.strip() != head:
        raise Refused("head branch moved since inspection")
    with tempfile.TemporaryDirectory() as directory:
        worktree = Path(directory) / "merge"
        git(git_dir, "worktree", "add", "--quiet", "--detach", str(worktree), head)
        try:
            merged = git(worktree, "merge", "--no-ff", "--no-commit", f"{local}/main", check=False)
            unmerged = {}
            for entry in git(worktree, "ls-files", "-u", "-z").stdout.split("\0"):
                if entry:
                    meta, path = entry.split("\t", 1)
                    unmerged.setdefault(path, set()).add(meta.split()[2])
            if not merged.returncode or not unmerged:
                raise Refused("merging main has no conflicts to resolve")
            resolved = []
            for path, stages in sorted(unmerged.items()):
                if not records_path(path):
                    raise Refused(f"{path} conflicts and is not a project tasks.md or inputs.md")
                if stages != {"1", "2", "3"}:
                    raise Refused(f"{path} was added or deleted on one side")
                base, ours, theirs = (git(worktree, "show", f":{stage}:{path}").stdout for stage in "123")
                text, rows = resolve_text(base, ours, theirs)
                (worktree / path).write_bytes(text.encode("utf-8"))
                git(worktree, "add", "--", path)
                resolved.append(f"{path}: {', '.join(rows)}")
            if git(worktree, "ls-files", "-u").stdout:
                raise Refused("conflicts remain after resolution")
            message = (f"Merge {main} into {ref}\n\nResolved records table row conflicts "
                       f"(scripts/records_conflicts.py):\n" + "\n".join(f"- {line}" for line in resolved))
            git(worktree, "commit", "--quiet", "--no-verify", "-m", message)
            commit = git(worktree, "rev-parse", "HEAD").stdout.strip()
            if push:
                # An ordinary push: it fails rather than overwrite a branch that moved.
                git(worktree, "push", "--quiet", remote, f"{commit}:refs/heads/{ref}")
            return commit, resolved
        finally:
            git(git_dir, "worktree", "remove", "--force", str(worktree), check=False)
            git(git_dir, "update-ref", "-d", f"{local}/main", check=False)
            git(git_dir, "update-ref", "-d", f"{local}/head", check=False)


def resolve(number, *, repo, git_dir, remote, push, api=gh_api):
    pr = pull_request(api, repo, number)
    reason = pull_request_reason(api, repo, pr)
    if reason:
        raise Refused(reason)
    return merge_main(git_dir, remote, pr, push=push)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", help="owner/name (default: the workspace repository)")
    parser.add_argument("--git-dir", type=Path, default=Path.cwd())
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--dry-run", action="store_true", help="merge and resolve locally; do not push")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("resolve").add_argument("pr", type=int)
    commands.add_parser("sweep")
    args = parser.parse_args(argv)
    repo = args.repo or repository_identity()
    if not repo:
        parser.error("repository identity unavailable; pass --repo")
    numbers = ([args.pr] if args.command == "resolve" else
               [pr["number"] for page in gh_api(f"repos/{repo}/pulls?state=open&per_page=100", paginate=True)
                for pr in page])
    status = 0
    for number in numbers:
        try:
            commit, resolved = resolve(number, repo=repo, git_dir=args.git_dir,
                                       remote=args.remote, push=not args.dry_run)
        except Refused as error:
            print(f"#{number}: not resolved: {error}")
            status = 1 if args.command == "resolve" else status
            continue
        except (RuntimeError, subprocess.CalledProcessError) as error:
            # One failure (an API error, or a push refused because the branch moved)
            # must not stop the sweep; the run still fails visibly.
            detail = getattr(error, "stderr", None) or error
            print(f"#{number}: error: {str(detail).strip()}")
            status = 1
            continue
        verb = "would push" if args.dry_run else "pushed"
        print(f"#{number}: {verb} merge commit {commit}; " + "; ".join(resolved))
    return status


if __name__ == "__main__":
    sys.exit(main())
