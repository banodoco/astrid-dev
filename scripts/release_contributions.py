"""Miscellaneous release contributions: work done outside a release that a contributor asked the Lead
to place (formerly "bring-ins"; requests written before the rename are still read).

`release contributions <N>` lists every contribution REQUEST on the release's Lead board, with its state
derived from the board, GitHub branches and pull requests into `release/<N>/main`, the next action
and who owes it. Nothing is typed in: the REQUEST, the Lead's replies and the PRs are the record.
`release contribution-request <N>` posts a REQUEST with the fixed `contribution:` block that this reads.

A contribution leaks when nobody owns its next step; each state names an owner, and `task pulse`
raises `CONTRIBUTION UNPLACED` and `CONTRIBUTION READY` for the Lead. Custody transfers to the Lead
(and the release's `fixes` / `contributions` lane) as soon as a request is placed or its branches are
pushed, so no state from `placed` onward names the contributor as owner; a moved `release/<N>/main` or
red CI is run down by the Lead, never handed back ([release-contribution.md]).
A contribution naming a repository outside `REPOSITORIES` is reported (`UNKNOWN REPOSITORY`), never
silently dropped: its branches are listed with no PR looked for, `task pulse` raises it for the Lead,
and it stays unresolved, so it blocks publication.
`unresolved(<N>)` returns every request the release still owes a step (not landed, carried, declined
or handed to a plan); the publish gate (`release_gate.py`) refuses while any remains.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import urllib.parse
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

OWNER = "banodoco"
REPOSITORIES = ("astrid-agent", "astrid-runtime", "astrid-app", "VibeComfy")
# Short names a prose request may use ("App `release/17/shots-panel`"), and the repository each names.
_SHORT = {"agent": "astrid-agent", "runtime": "astrid-runtime", "app": "astrid-app", "vibecomfy": "VibeComfy"}
# Every name a post may use, casefolded, -> the repository `REPOSITORIES` spells it as. Built from the
# two tables above, so a name added to `REPOSITORIES` is recognised everywhere the module reads text.
_NAMES = {name.casefold(): name for name in REPOSITORIES}
_NAMES.update(_SHORT)
# One alternation over every name, longest first so `astrid-agent` is read before its `agent` short name.
_ALTERNATION = "|".join(sorted(_NAMES, key=len, reverse=True))

# The fixed block, one line per branch: `contribution: <repo> <branch> <sha> issues: #a #b`
# (`bring-in:` in requests posted before the rename).
BLOCK = re.compile(r"(?m)^(?:contribution|bring-in):[ \t]+(\S+)[ \t]+(\S+)[ \t]+([0-9a-fA-F]{7,40})(?:[ \t]+issues:[ \t]*(.*))?$")
_BRANCH = r"((?:release/\d+|claude|fix|feat|docs)/[A-Za-z0-9._/-]+)"
# Prose: a repository name, optionally "and <other>", then a backticked branch.
_PROSE_BRANCH = re.compile(r"(?i)\b(" + _ALTERNATION + r")"
                           r"(?:\s+and\s+(" + _ALTERNATION + r"))?\s+`" + _BRANCH + "`")
_PR_LINK = re.compile(r"(?i)(?:https://github\.com/)?banodoco/(" + _ALTERNATION + r")(?:#|/pull/)(\d+)")
_ISSUE = re.compile(r"(?:banodoco/astrid-dev)?#(\d{3,5})\b")
_HANDED = re.compile(r"(?i)(?:hand(?:ed)?\s+(?:them|it|these|this)?\s*to|belongs?\s+to|become[s]?\s+an?)\s+[^.\n]*?Plan\s+(\d+)")
_DECLINED = re.compile(r"(?m)^\s*(?:\*\*)?DECLINED\b")
_CARRIED = re.compile(r"(?m)^\s*(?:\*\*)?CARRIED to Release (\d+)")
# A Lead ruling that keeps a branch as a topic branch only ("Open no PR and add no Branches row for
# this branch; preserve it as a topic branch only"): the branch is closed without landing, so it owes
# no PR even though the rest of the request may have landed through other branches.
_TOPIC_ONLY = re.compile(r"(?is)\bno\s+PR\b.{0,200}?\btopic\s+branch\s+only\b")
# Any Lead reply to the REQUEST rules on it (a RULING, ANSWER, DECISION, or a STATUS or FINDING
# that replies to it); an ACK only says it was read.
NOT_A_RULING = ("ACK",)
_LANE_ROLE = re.compile(r"(?:manager|orchestrator|dispatcher|deployer)(?:-\d+)?$")


@dataclass
class Post:
    id: int
    at: datetime
    sender: str
    kind: str
    reply_to: str
    message_id: str
    body: str
    url: str = ""


@dataclass
class Request:
    post: Post
    branches: dict = field(default_factory=dict)  # (repo, branch) -> sha or None
    issues: list = field(default_factory=list)
    prs: dict = field(default_factory=dict)       # (repo, number) -> pull dict
    replies: list = field(default_factory=list)
    lead_replies: list = field(default_factory=list)
    handed: list = field(default_factory=list)
    state: str = "requested"
    next_action: str = ""
    owner: str = ""
    ready: list = field(default_factory=list)      # (repo, number): CI finished, waiting on the Lead's gate
    pushed: dict = field(default_factory=dict)     # (repo, branch) -> bool
    contained: set = field(default_factory=set)    # (repo, branch) whose head is already in release/<N>/main
    unknown: set = field(default_factory=set)     # repositories named outside `REPOSITORIES`


def parse_post(comment: dict) -> Post:
    body = comment.get("body") or ""
    head = re.split(r"\r?\n\r?\n", body.lstrip("\r\n"), maxsplit=1)[0]
    fields = dict(re.findall(r"(?m)^(\w+):[ \t]*(.*)$", head))
    text = body.split("\n\n", 1)[1] if "\n\n" in body and "type" in fields else body
    at = datetime.fromisoformat(comment["created_at"].replace("Z", "+00:00"))
    return Post(int(comment["id"]), at, fields.get("from", "?").strip(), fields.get("type", "").strip(),
                fields.get("reply_to", "none").strip(), fields.get("message_id", "").strip(), text,
                comment.get("html_url", ""))


def is_contribution(post: Post) -> bool:
    """A REQUEST with the fixed block, or (as written before the block existed) one that names the
    workstream page or opens by calling itself a contribution or, before the rename, a bring-in."""
    if post.kind != "REQUEST":
        return False
    if BLOCK.search(post.body):
        return True
    # A lane's own request about contributed items (a plan manager taking some) is not a contribution.
    return not _LANE_ROLE.search(post.sender) and bool(
        re.search(r"(?:release-contribution|bring-in)\.md", post.body)
        or re.search(r"(?i)bring[- ]in|release contribution", post.body[:160]))


def _repo(name: str) -> str:
    """The repository `REPOSITORIES` names for `name` (`App` -> `astrid-app`, `VibeComfy` -> `VibeComfy`).
    An unconfigured name keeps the post's own spelling, so `render` can report it rather than drop it."""
    return _NAMES.get(name.casefold(), name)


def read_request(post: Post, release: int) -> Request:
    request = Request(post)
    add_text(request, post.body, release)
    return request


def add_text(request: Request, text: str, release: int) -> None:
    """Branches, PRs and issues a post names."""
    for repo, branch, sha, issues in BLOCK.findall(text):
        name = _repo(repo.split("/")[-1])
        request.branches[(name, branch)] = sha
        if name not in REPOSITORIES:
            request.unknown.add(name)
        for issue in _ISSUE.findall(issues or ""):
            if issue not in request.issues:
                request.issues.append(issue)
    for first, second, branch in _PROSE_BRANCH.findall(text):
        if re.fullmatch(r"release/\d+/(?:main|plan-\d+)", branch):
            continue  # a release or plan branch is where work lands, not a contribution's own branch
        for name in filter(None, (first, second)):
            request.branches.setdefault((_repo(name), branch), None)
    for repo, number in _PR_LINK.findall(text):
        request.prs.setdefault((_repo(repo), int(number)), None)
    if not BLOCK.search(text):
        for issue in _ISSUE.findall(text):
            if issue not in request.issues and len(request.issues) < 30:
                request.issues.append(issue)


class GitHub:
    """REST reads (no GraphQL). Tests replace it with a stub of the same three methods."""

    def __init__(self, release: int):
        self.release = release
        self._pulls = {}

    def _api(self, path):
        from boards import api
        return api(path)

    def branch_exists(self, repo: str, branch: str) -> bool:
        try:
            self._api(f"/repos/{OWNER}/{repo}/branches/{urllib.parse.quote(branch, safe='')}")
            return True
        except Exception:
            return False

    def pulls(self, repo: str) -> list[dict]:
        """Every PR into `release/<N>/main` in `repo`, newest first."""
        if repo not in self._pulls:
            out, page = [], 1
            base = urllib.parse.quote(f"release/{self.release}/main", safe="")
            while page <= 5:
                chunk = self._api(f"/repos/{OWNER}/{repo}/pulls?state=all&base={base}&per_page=100&page={page}")
                out += chunk
                if len(chunk) < 100:
                    break
                page += 1
            self._pulls[repo] = out
        return self._pulls[repo]

    def pull(self, repo: str, number: int) -> dict | None:
        try:
            return self._api(f"/repos/{OWNER}/{repo}/pulls/{number}")
        except Exception:
            return None

    def contained(self, repo: str, branch: str) -> bool:
        """The branch's head is already in `release/<N>/main` (it landed through another branch's PR)."""
        base = urllib.parse.quote(f"release/{self.release}/main", safe="")
        try:
            compare = self._api(f"/repos/{OWNER}/{repo}/compare/{base}...{urllib.parse.quote(branch, safe='')}")
        except Exception:
            return False
        return compare.get("status") in ("behind", "identical")

    def ci_finished(self, repo: str, sha: str) -> bool:
        try:
            runs = self._api(f"/repos/{OWNER}/{repo}/commits/{sha}/check-runs?per_page=100")
        except Exception:
            return False
        items = runs.get("check_runs") or []
        return bool(items) and all(run.get("status") == "completed" for run in items)


def _keys(post: Post) -> set[str]:
    return {str(post.id)} | ({post.message_id} if post.message_id else set())


def _pull_names_branch(pull: dict, repo: str, key: tuple[str, str]) -> bool:
    """The PR explicitly carries a requested branch through a replacement head."""
    return key[0] == repo and f"`{key[1]}`" in (pull.get("body") or "")


def _pull_carries_branch(pull: dict, key: tuple[str, str]) -> bool:
    """The pull request's own `contribution:` block names this requested repository and branch.

    A contributor may open the landing pull request directly, from a branch that is not one of the
    recorded ones; the fixed block in its body is then the only link back to the REQUEST.
    """
    for repo, branch, _sha, _issues in BLOCK.findall(pull.get("body") or ""):
        if (_repo(repo.split("/")[-1]), branch) == key:
            return True
    return False


def derive(posts: list[Post], release: int, lead_names, github, now: datetime) -> list[Request]:
    """Every contribution REQUEST in `posts` (oldest first) with its state, next action and owner."""
    requests = [read_request(post, release) for post in posts if is_contribution(post)]
    for request in requests:
        keys = _keys(request.post)
        for post in posts:
            if post.at <= request.post.at or post.reply_to not in keys:
                continue
            request.replies.append(post)
            if post.sender in lead_names and post.kind not in NOT_A_RULING:
                request.lead_replies.append(post)
                for plan in _HANDED.findall(post.body):
                    if plan not in request.handed:
                        request.handed.append(plan)
            if post.sender in lead_names or post.sender == request.post.sender:
                add_text(request, post.body, release)
        # The requester's later posts that name its issues carry its progress (a second REQUEST
        # reporting steps 4-5 done, a STATUS naming the PRs).
        named = set(request.issues[:15])
        for post in posts:
            if (post.at > request.post.at and post.sender == request.post.sender and post not in request.replies
                    and named & set(_ISSUE.findall(post.body))):
                add_text(request, post.body, release)
        # A PR into release/<N>/main from one of its branches, or naming the REQUEST, is its PR.
        for repo in REPOSITORIES:
            for pull in github.pulls(repo):
                head = (pull.get("head") or {}).get("ref")
                body = pull.get("body") or ""
                if ((repo, head) in request.branches or any(key in body for key in keys if len(key) > 6)
                        or any(_pull_names_branch(pull, repo, key) for key in request.branches)
                        or any(_pull_carries_branch(pull, key) for key in request.branches)):
                    request.prs[(repo, pull["number"])] = pull
                    if head:
                        request.branches.setdefault((repo, head), None)
        for key, pull in list(request.prs.items()):
            if pull is None:
                request.prs[key] = github.pull(*key)
        for repo, branch in request.branches:
            request.pushed[(repo, branch)] = github.branch_exists(repo, branch)
        _state(request, release, github, now)
    return requests


def _merged(pull: dict | None) -> bool:
    return bool(pull and (pull.get("merged_at") or pull.get("merged")))


def _state(request: Request, release: int, github, now: datetime) -> None:
    lead = request.lead_replies
    pulls = {key: pull for key, pull in request.prs.items() if pull is not None}
    into_release = {key: pull for key, pull in pulls.items()
                    if (pull.get("base") or {}).get("ref") in (None, f"release/{release}/main")}
    open_prs = {key: pull for key, pull in into_release.items() if pull.get("state") == "open"}
    merged = {key: pull for key, pull in into_release.items() if _merged(pull)}
    for (repo, number), pull in open_prs.items():
        sha = (pull.get("head") or {}).get("sha")
        if sha and github.ci_finished(repo, sha):
            request.ready.append((repo, number))
    pushed_unlanded = [key for key, there in request.pushed.items() if there and not any(
        (pull.get("head") or {}).get("ref") == key[1] and key[0] == repo for (repo, _), pull in merged.items())]
    # A branch landed when its head is in release/<N>/main or a merged replacement PR explicitly
    # names it as the carried source; a squash merge need not contain the original commit.
    if merged:
        request.contained = {key for key in pushed_unlanded if any(
            _pull_names_branch(pull, repo, key) for (repo, _), pull in merged.items()) or github.contained(*key)}
        pushed_unlanded = [key for key in pushed_unlanded if key not in request.contained]
    carried = next((m for post in lead for m in _CARRIED.findall(post.body)), None)
    if any(_DECLINED.search(post.body) for post in lead):
        request.state, request.next_action, request.owner = "declined", "none", "-"
    elif carried:
        request.state, request.next_action, request.owner = f"carried to Release {carried}", "none here", "-"
    elif not lead:
        request.state = "requested"
        request.next_action, request.owner = "rule: place it, hand it to a plan, or decline it", "Lead"
        if open_prs:
            request.next_action += " (PRs already open: " + ", ".join(f"{r}#{n}" for r, n in open_prs) + ")"
    elif open_prs:
        request.state = "PR open"
        if request.ready:
            ready = ", ".join(f"{repo}#{number}" for repo, number in request.ready)
            request.next_action, request.owner = f"by-id gate and merge ({ready}: CI finished)", "Lead"
        else:
            request.next_action, request.owner = "wait for full CI, then the Lead's by-id gate", CUSTODY
    elif merged and not pushed_unlanded:
        request.state, request.next_action, request.owner = "landed", "none", "-"
    elif merged and pushed_unlanded and any(_TOPIC_ONLY.search(post.body) for post in lead):
        # The Lead ruled the only unlanded branch a topic branch: the rest landed through the trees,
        # so nothing further is owed (no whole-request decline, no PR to open).
        request.state, request.next_action, request.owner = "landed (remainder declined)", "none", "-"
    elif any(request.pushed.values()):
        request.state = "pushed"
        request.next_action = ("land one PR per repository into release/%d/main, led by the base comparison" % release)
        if merged:
            request.next_action += " (not yet landed: " + ", ".join(f"{repo} {branch}" for repo, branch in pushed_unlanded) + ")"
        request.owner = CUSTODY
    elif request.handed and not request.branches:
        plans = ", ".join(f"Plan {plan}" for plan in request.handed)
        request.state, request.next_action, request.owner = f"handed to {plans}", "the plan's rows", "orchestrator"
    else:
        request.state = "placed"
        request.next_action = ("land one PR per repository into release/%d/main, led by the base comparison" % release)
        request.owner = CUSTODY
    if request.handed and not request.state.startswith("handed"):
        request.state += " (part handed to " + ", ".join(f"Plan {plan}" for plan in request.handed) + ")"


# Custody transfers to the Lead (and the release's `fixes` / `contributions` lane) as soon as the
# contributor posts the REQUEST or pushes the branches; from `placed` on, no state names the contributor.
CUSTODY = "lead (fixes lane)"
# A request the release owes no further step: it landed (wholly, or with its remainder declined as a
# topic branch), was carried to another release, was declined with a reason, or was handed to a plan,
# which then owns it exclusively (the plan's rows are the record from there; no double-counting).
RESOLVED_PREFIXES = ("landed", "carried to Release ", "declined", "handed to ")


def resolved(request: Request) -> bool:
    """True when the release owes this request no further step."""
    return request.state.startswith(RESOLVED_PREFIXES)


def unresolved(release: int, *, root: Path | None = None, now: datetime | None = None,
               days: float = 21) -> list[Request]:
    """Every contribution the release still owes a step, read from the release's Lead board.

    Refuse publication while any remains: every contribution must be landed, carried or declined
    before the owner's go. A request naming a repository outside `REPOSITORIES` is never resolved,
    because its pull requests were never looked for; add the repository, or fix the block.
    """
    requests = collect(release, Path(root) if root is not None else Path.cwd(),
                       now if now is not None else datetime.now(timezone.utc), days)
    return [request for request in requests if request.unknown or not resolved(request)]


def flags(requests: list[Request], now: datetime) -> list[str]:
    """The Lead's contribution flags for `task pulse`."""
    out = []
    for request in requests:
        post = request.post
        age = (now - post.at).total_seconds() / 3600
        if request.state == "requested" and age > 1:
            out.append(f"CONTRIBUTION UNPLACED: {post.sender} REQUEST {post.id}, {age:.1f} h with no Lead ruling")
        for repo, number in request.ready:
            out.append(f"CONTRIBUTION READY: {repo}#{number} (REQUEST {post.id}) CI finished; run the by-id gate")
        for name in sorted(request.unknown):
            out.append(f"CONTRIBUTION UNKNOWN REPOSITORY: {name} (REQUEST {post.id}) is not one of "
                       f"{', '.join(REPOSITORIES)}; its PRs are not looked for")
    return out


def branches_rows(root: Path, release: int) -> str:
    from workspace import get_workspace
    page = root / get_workspace(root).relative_path("releases") / f"{release}.md"
    return page.read_text(encoding="utf-8") if page.is_file() else ""


def render(requests: list[Request], now: datetime, rows: str = "") -> list[str]:
    lines = []
    for request in requests:
        post = request.post
        lines.append(f"{post.at:%m-%d %H:%M} {post.sender} REQUEST {post.id}: {request.state}; next: "
                     f"{request.next_action} ({request.owner})")
        if request.issues:
            lines.append(f"  issues: {' '.join('#' + issue for issue in request.issues[:15])}"
                         + (" …" if len(request.issues) > 15 else ""))
        for name in sorted(request.unknown):
            lines.append(f"  UNKNOWN REPOSITORY {name}: not one of {', '.join(REPOSITORIES)}; its PRs "
                         "are not looked for (add it to release_contributions.py)")
        for (repo, branch), sha in sorted(request.branches.items()):
            there = ("in the release main branch" if (repo, branch) in request.contained
                     else "pushed" if request.pushed.get((repo, branch)) else "not on GitHub")
            row = "row" if f"`{branch}`" in rows and branch != "release/" else "no Branches row"
            lines.append(f"  {repo} {branch}{(' ' + sha[:9]) if sha else ''}: {there}, {row}")
        for (repo, number), pull in sorted(request.prs.items()):
            if pull is None:
                lines.append(f"  {repo}#{number}: not found")
                continue
            state = "merged" if _merged(pull) else pull.get("state")
            ready = ", CI finished" if (repo, number) in request.ready else ""
            lines.append(f"  {repo}#{number} -> {(pull.get('base') or {}).get('ref')}: {state}{ready}")
    open_ones = [r for r in requests if r.owner not in ("-",)]
    unresolved_ones = [r for r in requests if r.unknown or not resolved(r)]
    lines.append(f"{len(requests)} contribution request(s); {len(open_ones)} with a next step; "
                 f"{len(unresolved_ones)} unresolved")
    return lines


def lead_board(release: int, root: Path) -> int:
    from boards import search_boards
    found = search_boards(f"board: release {release} lead", re.compile(rf"^board: release {release} lead$"), root=root)
    if len(found) != 1:
        raise ValueError(f"expected one open `board: release {release} lead`, found {len(found)}")
    return found[0]["number"]


def collect(release: int, root: Path, now: datetime, days: float = 21) -> list[Request]:
    from boards import api, planning_repository
    board = lead_board(release, root)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    comments, page = [], 1
    while True:
        chunk = api(f"/repos/{planning_repository(root)}/issues/{board}/comments?since={since}&per_page=100&page={page}")
        comments += chunk
        if len(chunk) < 100:
            break
        page += 1
    posts = sorted((parse_post(c) for c in comments), key=lambda p: (p.at, p.id))
    return derive(posts, release, lead_names(release), GitHub(release), now)


def lead_names(release: int) -> tuple[str, ...]:
    return (f"release-{release}-lead",)


def request_body(release: int, branches: list[str], text: str) -> str:
    """The REQUEST text: the fixed `contribution:` block, one line per `repo:branch:sha:issues`, then `text`."""
    lines = []
    for spec in branches:
        parts = spec.split(":", 3)
        if len(parts) != 4:
            raise ValueError(f"--branch takes <repo>:<branch>:<sha>:<issues>, got {spec!r}")
        repo, branch, sha, issues = parts
        repo = _repo(repo.split("/")[-1])
        if repo not in REPOSITORIES:
            raise ValueError(f"unknown repository {repo!r}; one of {', '.join(REPOSITORIES)}")
        if not re.fullmatch(r"[0-9a-fA-F]{7,40}", sha):
            raise ValueError(f"{sha!r} is not a commit SHA")
        if not branch.startswith(f"release/{release}/"):
            raise ValueError(f"branch {branch!r} is not release/{release}/<topic> (release contribution step 2)")
        numbers = re.findall(r"\d+", issues)
        if not numbers:
            raise ValueError(f"{spec!r} names no issue")
        lines.append(f"contribution: {repo} {branch} {sha} issues: {' '.join('#' + n for n in numbers)}")
    if not lines:
        raise ValueError("pass at least one --branch")
    return (f"Release contribution request ([release contribution](https://github.com/{OWNER}/astrid-dev/blob/main/"
            f"agent/shared/workstreams/release-contribution.md)): place these in Release {release}.\n\n" + "\n".join(lines) + "\n\n" + text.strip())


def main_list(root: Path, argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="astrid_dev.py release contributions")
    parser.add_argument("release", type=int)
    parser.add_argument("--days", type=float, default=21, help="how far back to read the Lead board (default 21)")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    try:
        requests = collect(args.release, Path(root), now, args.days)
    except (OSError, ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("\n".join(render(requests, now, branches_rows(Path(root), args.release))))
    return 0


def main_request(root: Path, argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="astrid_dev.py release contribution-request")
    parser.add_argument("release", type=int)
    parser.add_argument("--branch", action="append", default=[], required=True,
                        help="<repo>:<branch>:<sha>:<issues>, e.g. astrid-agent:release/17/topic:1a2b3c4:#3264,#3265")
    parser.add_argument("--body", required=True, help="file with the rest of the REQUEST: what, proof, label")
    parser.add_argument("--as", dest="as_name", metavar="NAME",
                        help="your mailbox name: selects ~/.config/astrid/identities/NAME.json, as boards.py does")
    parser.add_argument("--dry-run", action="store_true", help="print the post; post nothing")
    args = parser.parse_args(argv)
    from boards import compose, create_comment, identity_path, load_identity, require_identity
    try:
        text = request_body(args.release, args.branch, Path(args.body).read_text(encoding="utf-8"))
        identity = load_identity(identity_path(args.as_name))
        require_identity(identity, ("name", "session", "run"))
        if args.as_name and identity.get("name") != args.as_name and not os.environ.get("ASTRID_BOARD_IDENTITY"):
            raise ValueError(f"the identity file for {args.as_name} holds name={identity.get('name')}")
        body = compose(identity, to=lead_names(args.release)[0], to_session="all", kind="REQUEST",
                       reply_to="none", text=text)
        if args.dry_run:
            print(body)
            return 0
        print(create_comment(lead_board(args.release, Path(root)), body))
    except (OSError, ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0
