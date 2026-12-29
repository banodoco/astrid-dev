"""Relay a merged pin change as a normal board NOTE. Never start, retry or wake a worker."""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib

from auto_merge_author import WORKER_APP_BOT_ID, WORKER_APP_BOT_LOGIN
import boards

REPOSITORY = "banodoco/astrid-dev"
BOT = "github-actions[bot]"
SENDER = "otto-pin-bot"
# An installation token may not see private org membership. Require the exact
# provider identity and a current owner declaration before using this fallback.
OWNER = (4647941, "peteromallet")
BOARD = re.compile(
    r"board: (?:lane [\w-]+(?: plan \S+)?|release \d+ (?:lead|plan \S+)|initiative lead(?: .*)?)"
    r"|Release \d+ Lead Board(?: .*)?", re.I)


def trusted(item):
    user = item.get("user") or {}
    identity = user.get("id"), user.get("login")
    if (identity == (WORKER_APP_BOT_ID, WORKER_APP_BOT_LOGIN)
            or item.get("author_association") in {"OWNER", "MEMBER", "COLLABORATOR"}):
        return True
    if identity != OWNER or user.get("type") != "User":
        return False
    config = tomllib.loads((boards.ROOT / "otto.toml").read_text(encoding="utf-8"))
    owner = config.get("bindings", {}).get("owner", {})
    return owner.get("role") == "owner" and user["login"] in owner.get("trusted", [])


def candidate(issue):
    """Exclude PRs, cutover archives, closed boards and unverified lookalikes."""
    return (not issue.get("pull_request") and issue.get("state") == "open"
            and not boards.retired_board(issue) and BOARD.fullmatch(issue["title"])
            and trusted(issue))


def new_notice(root, before):
    """Only a real pin change and different text can trigger a broadcast."""
    from otto.bootstrap import pin_instructions
    notice = pin_instructions.read(root)
    if not notice:
        return None
    if not re.fullmatch("[a-f0-9]{40}", before):
        raise ValueError("invalid push base")
    git = ["git", "-C", str(root)]
    previous = subprocess.check_output([*git, "show", f"{before}:otto.toml"], text=True)
    if tomllib.loads(previous)["otto"]["commit"] == notice["commit"]:
        return None
    path = pin_instructions.RELATIVE.as_posix()
    if subprocess.check_output([*git, "ls-tree", before, "--", path]):
        old = json.loads(subprocess.check_output([*git, "show", f"{before}:{path}"]))
        if old.get("instructions") == notice["instructions"]:
            return None
    return notice


def current(notice):
    """An old queued job must never replace a newer instruction."""
    prefix = f"/repos/{REPOSITORY}/contents/"
    def content(path):
        item = boards.api(prefix + path + "?ref=main")
        return base64.b64decode(item["content"]).decode("utf-8")
    return (tomllib.loads(content("otto.toml"))["otto"]["commit"] == notice["commit"]
            and json.loads(content(".otto/pin-instructions.json")) ==
            {k: notice[k] for k in ("commit", "instructions")})


def owner_role(title):
    if lane := re.fullmatch(r"board: lane ([\w-]+)", title):
        return f"{lane[1]}-orchestrator"
    if release := re.match(r"(?:board: )?release (\d+) lead\b", title, re.I):
        return f"release-{release[1]}-lead"
    if boards.INITIATIVE_BOARD_PATTERN.match(title):
        return "astrid-initiative-lead"
    return None


def active_run(issue, posts, cutoff):
    """Use the declared run or the latest trusted STATUS by this legacy board's own role."""
    declared = boards.declared_run(issue)
    owner = owner_role(issue["title"])
    for post in sorted(posts, key=lambda p: (p["created_at"], p["id"]), reverse=True):
        body = post.get("body") or ""
        if (not trusted(post) or (post.get("user") or {}).get("login") == BOT
                or datetime.fromisoformat(post["created_at"]) < cutoff
                or not boards.header_value(body, "from_session")
                or boards.header_value(body, "from") in ("", SENDER)):
            continue
        run = boards.header_value(body, "run")
        if not re.fullmatch(r"[A-Za-z0-9._-]+", run):
            continue
        if declared == run or (not declared and boards.header_value(body, "from") == owner
                               and boards.header_value(body, "type") == "STATUS"):
            return run
    return None


def recipients(notice):
    """A board allowlist can only narrow delivery. Never broaden a malformed selection."""
    lines = [line.strip() for line in notice["instructions"].splitlines()
             if re.match(r"(?i)^\s*notify\s+board", line)]
    if not lines:
        return None
    if len(lines) != 1 or not re.fullmatch(r"Notify boards: #[1-9]\d*(?:, #[1-9]\d*)*", lines[0]):
        raise ValueError("use one line such as 'Notify boards: #4869, #5140'")
    return {int(n) for n in re.findall(r"#(\d+)", lines[0])}


def message(notice, run, sha, number, recipient="all"):
    identity = dict(run=run, name=SENDER, session=f"github-actions-{sha[:12]}")
    quoted = "\n".join("    " + line for line in notice["instructions"].splitlines())
    text = (f"Otto pin update · {notice['commit'][:12]} · {notice['id']}\n\n{quoted}\n\n"
            f"Verify the current pin and your loaded version before applying this change. "
            f"Existing approvals, holds and spending limits still apply. "
            f"Include evidence in your next normal report.\n"
            f"https://github.com/{REPOSITORY}/commit/{sha}")
    return boards.compose(identity, to=recipient, to_session="all", kind="NOTE", reply_to="none",
                          message_id=f"otto-pin-{sha}-{number}", text=text)


def deliver(notice, sha, pushed_at, now, *, send=False):
    """Scan only recent issues and comments. Reread from the push on reruns for deduplication."""
    cutoff = now - timedelta(hours=boards.STALE_HOURS)
    def since(dt):
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    prefix = f"/repos/{REPOSITORY}/issues"
    selected = recipients(notice)
    if selected is None:
        issues = boards.api_pages(f"{prefix}?state=open&per_page=100&since={since(cutoff)}")
        numbers = {i["number"] for i in issues if candidate(i)}
    else:
        numbers = selected
    results = {}
    for number in sorted(numbers):
        try:
            issue = boards.api(f"{prefix}/{number}")
            if not candidate(issue) or issue["number"] != number:
                if selected:
                    results[number] = "unverified (ineligible board)"
                continue
            start = min(cutoff, pushed_at - timedelta(seconds=1))
            posts = boards.api_pages(f"{prefix}/{number}/comments?per_page=100&since={since(start)}")
            key = f"otto-pin-{sha}-{number}"
            if any((p.get("user") or {}).get("login") == BOT and
                   boards.header_value(p.get("body") or "", "message_id") == key for p in posts):
                results[number] = "already posted"
                continue
            run = active_run(issue, posts, cutoff)
            if not run:
                results[number] = "no matching active mailbox"
                continue
            recipient = owner_role(issue["title"]) if selected else None
            body = message(notice, run, sha, number, recipient or "all")
            if not send:
                results[number] = "would post"
                continue
            if not current(notice):
                results[number] = "superseded"
                break
            comment = boards.create_comment(number, body)
            receipt = boards.api(f"{prefix}/comments/{comment}")
            if (receipt["user"]["login"] != BOT or receipt["body"] != body
                    or not receipt["issue_url"].endswith(f"/issues/{number}")):
                raise ValueError("delivery could not be verified")
            results[number] = receipt["html_url"]
        except (OSError, KeyError, ValueError, subprocess.SubprocessError) as exc:
            # Never repeat a possibly successful write. A rerun checks the stable message id.
            results[number] = f"unverified ({type(exc).__name__})"
    return results


def recovery(root, expected):
    """Keep the original delivery key. Only the current, targeted main notice is recoverable."""
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

    original = git("log", "--first-parent", "-1", "--format=%H", "--", ".otto/pin-instructions.json")
    if not re.fullmatch(r"[a-f0-9]{40}", expected) or expected != original:
        raise ValueError("specify the exact main commit that introduced the current pin notice")
    notice = new_notice(root, git("rev-parse", original + "^1"))
    if not notice or not recipients(notice):
        raise ValueError("recovery requires a targeted pin change")
    return notice, original, datetime.fromisoformat(git("show", "-s", "--format=%cI", original))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="publish only from main in GitHub Actions")
    args = parser.parse_args()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    now = datetime.now(timezone.utc)
    if args.send:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        if (os.environ["GITHUB_REF"] != "refs/heads/main" or os.environ["GITHUB_SHA"] != sha
                or event["repository"]["full_name"] != REPOSITORY
                or boards.planning_repository() != REPOSITORY):
            raise SystemExit("delivery requires the exact merged Astrid-dev main checkout")
        if os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch":
            notice, sha, pushed_at = recovery(boards.ROOT, event["inputs"]["notice_commit"])
        elif (os.environ["GITHUB_EVENT_NAME"] == "push" and event["ref"] == "refs/heads/main"
              and not event["forced"] and event["after"] == sha):
            notice = new_notice(boards.ROOT, event["before"])
            pushed_at = datetime.fromisoformat(event["head_commit"]["timestamp"])
        else:
            raise SystemExit("unsupported pin notice event")
    else:
        from otto.bootstrap import pin_instructions
        notice = pin_instructions.read(boards.ROOT)
        pushed_at = now
    if not notice:
        return
    results = deliver(notice, sha, pushed_at, now, send=args.send)
    print(json.dumps(results, indent=2))
    if any(v.startswith("unverified") for v in results.values()):
        raise SystemExit("Inspect unverified boards before rerunning this workflow.")


if __name__ == "__main__":
    main()
