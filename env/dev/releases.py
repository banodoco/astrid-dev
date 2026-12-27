#!/usr/bin/env python3
"""Select a development snapshot without touching the attached repositories."""

import argparse
import concurrent.futures
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(
    os.environ.get("ASTRID_RELEASES", Path(__file__).resolve().parents[3] / "astrid-releases")
).resolve()
REPOS = ("astrid-app", "astrid-agent", "astrid-runtime", "VibeComfy")
SUPPORTED = (*REPOS, "astrid-dev", "astrid-pinokio", "astrid-marketing", "otto", "Steerable-Motion")


def url(repo):
    return f"https://github.com/banodoco/{repo}.git"


def git(*args):
    return subprocess.check_output(
        ["git", *args], text=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    ).strip()


def classify(text):
    header = text.split("\n## ", 1)[0]
    fields = dict(re.findall(r"^\*\*(\w+):\*\*[ \t]*(.*)$", header, re.MULTILINE))
    state = fields.get("State", "").strip().lower()
    if state == "final":
        return "final"
    if fields.get("Paused"):
        return "paused"
    if state in ("draft", "open", "active", "frozen") and re.match(r"\d", fields.get("Opened", "")):
        return "active"
    return "unopened or unrecognized"


def catalog():
    cache = ROOT / ".catalog.git"
    if not cache.exists():
        git("init", "--bare", "-q", cache)

    def read(*args):
        return git("-C", cache, *args)

    read("fetch", "--quiet", "--depth=1", "--no-tags", url("astrid-dev"), "refs/heads/main")
    sha = read("rev-parse", "FETCH_HEAD")
    states = {}
    for filename in read("ls-tree", "--name-only", sha + ":releases").splitlines():
        if re.fullmatch(r"[0-9]+\.md", filename):
            page = read("show", f"{sha}:releases/{filename}")
            states[int(filename[:-3])] = classify(page)
    return sha, states


def plan_branches(dev, number, plan):
    """Use the same main commit as the release catalog. Never guess from a branch prefix."""
    page = git("-C", ROOT / ".catalog.git", "show", f"{dev}:releases/{number}.md")
    sections = {
        section.partition("\n")[0]: section.partition("\n")[2]
        for section in page.split("\n## ")[1:]
    }
    ids = re.findall(r"^- \[Plan (\d+)\]\(", sections.get("Included plans", ""), re.MULTILINE)
    if sum(int(item) == plan for item in ids) != 1:
        raise SystemExit(f"Plan {plan} is not uniquely included in Release {number}")
    result = {}
    for line in sections.get("Branches", "").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            raise SystemExit("Malformed release branch table")
        repo, ref, role, _, state = cells
        match = re.fullmatch(r"plan (\d+)", role)
        if not match or int(match[1]) != plan:
            continue
        if repo not in SUPPORTED or repo in result or ref != f"`release/{number}/plan-{match[1]}`":
            raise SystemExit(f"Ambiguous or invalid plan branch for {repo}")
        if state != "open":
            raise SystemExit(f"{repo} {ref} is {state}. Inspect a specific branch explicitly.")
        result[repo] = ref.strip("`")
    if not result:
        raise SystemExit(f"No recorded branches for Plan {plan} in Release {number}")
    return result


def assignments(values):
    result = {}
    for pair in values:
        repo, _, value = pair.partition("=")
        if repo not in SUPPORTED or repo in result or not value:
            raise SystemExit(
                f"Expected a unique REPO=value for a supported repository, got {pair!r}"
            )
        result[repo] = value
    return result


def resolve(repo, branch):
    ref = "refs/heads/" + branch
    git("check-ref-format", ref)
    rows = git("ls-remote", "--heads", url(repo), ref).splitlines()
    for row in rows:
        sha, name = row.split()
        if name == ref:
            return sha
    raise SystemExit(f"Missing remote branch {repo}:{branch}. Selection unchanged.")


def local_status(folder):
    data = json.loads((folder / "snapshot.json").read_text())
    heads = data["development_heads"]
    branches = data.get("repository_branches", dict.fromkeys(REPOS, data["branch"]))
    pinned = data.get("lock_pins", {})
    if not set(REPOS) <= heads.keys() or heads.keys() != branches.keys():
        raise SystemExit("Incomplete snapshot")
    print(folder)
    print(json.dumps(data, indent=2))
    drift = []
    for repo, sha in heads.items():
        if repo not in SUPPORTED:
            raise SystemExit(f"Unexpected repository {repo}")
        path = folder / repo
        branch = git("-C", path, "branch", "--show-current")
        tip = git("-C", path, "rev-parse", "HEAD")
        modified = git("-C", path, "status", "--porcelain")
        print(repo, branch or "detached", tip[:12], "modified" if modified else "clean")
        # A pinned repository is detached at the Agent's runtime.lock.json commit;
        # every other repository stays on its recorded branch.
        expected_branch = "" if repo in pinned else branches[repo]
        if (
            branch != expected_branch
            or tip != sha
            or git("-C", path, "remote", "get-url", "origin") != url(repo)
        ):
            drift.append(repo)
    if drift:
        raise SystemExit(f"Branch, origin or HEAD differs from selection in {', '.join(drift)}")


def agent_pins(sha, repo=None):
    def read(path):
        if repo:
            return json.loads(git("-C", repo, "show", f"{sha}:{path}"))
        with urllib.request.urlopen(
            f"https://raw.githubusercontent.com/banodoco/astrid-agent/{sha}/{path}", timeout=25
        ) as response:
            return json.load(response)

    return {
        "astrid-runtime": read("runtime.lock.json")["source_commit"],
        "VibeComfy": read("astrid/packs/runpod/pins.json")["sources"]["vibecomfy"]["revision"],
    }


def lock_pin_selection(overrides, branches, heads, pins):
    """The checkout to use per repository, following the selected Agent's pins.

    Coherent mode (the Runtime branch is the release baseline, not an explicit
    selection): the Runtime checkout follows the selected Agent's
    ``runtime.lock.json`` ``source_commit`` so the schema digest matches the pin
    (astrid-dev release-18 F5). Ahead-of-Agent mode (an explicit
    ``--branch astrid-runtime=...`` or a ``--plan`` entry): the explicit branch is
    preserved exactly and never silently repinned; ``report_lock_pins`` says so.

    Returns ``(heads, pinned)`` where ``pinned`` maps each repinned repository to
    the commit it now follows. Inputs are not mutated.
    """
    if "astrid-runtime" in overrides:
        return dict(heads), {}
    pin = pins.get("astrid-runtime")
    if not pin or pin == heads.get("astrid-runtime"):
        return dict(heads), {}
    return {**heads, "astrid-runtime": pin}, {"astrid-runtime": pin}


def report_lock_pins(pins, resolved, branches, overrides, pinned):
    """Say which commit each repository will use, and any mismatch, loudly.

    A repinned repository follows the selected Agent's ``runtime.lock.json``. An
    explicit Runtime selection that differs from the pin is ahead of the Agent: it
    is preserved and reported, never silently repinned.
    """
    for repo in sorted(pins):
        pin = pins[repo]
        if repo in pinned:
            print(
                f"Lock pin {repo}: astrid-agent runtime.lock.json pins {pin[:12]}; "
                f"{branches[repo]} is {resolved[repo][:12]} — checking out the pin.",
                flush=True,
            )
        elif pin != resolved[repo]:
            mode = "explicit selection" if repo in overrides else "release baseline"
            print(
                f"Warning: {repo} {branches[repo]} {resolved[repo][:12]} differs from the "
                f"astrid-agent pin {pin[:12]} ({mode}); the schema digest may not match. "
                "Preserved the checkout; never silently repinned.",
                file=sys.stderr,
            )


def checkout(repo, branch, expected, folder, pin=None):
    path = folder / repo
    if not path.exists():
        # Interrupted downloads must not leave a half-built checkout at the final path.
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            clone = Path(temp) / repo
            if pin:
                # Follow the Agent's pinned commit directly: fetch just it so the
                # checkout matches the pin even when the release branch moved on.
                git("init", "--quiet", clone)
                git("-C", clone, "remote", "add", "origin", url(repo))
                git("-C", clone, "fetch", "--quiet", "--depth=1", "--no-tags", "origin", pin)
                git("-C", clone, "checkout", "--quiet", "--detach", "FETCH_HEAD")
            else:
                git("clone", "--quiet", "--depth=1", "--no-tags", "--branch", branch, url(repo), clone)
            if git("-C", clone, "rev-parse", "HEAD") != expected:
                raise SystemExit(f"{repo}: {branch} advanced during setup. Retry selection.")
            clone.rename(path)
    current = git("-C", path, "branch", "--show-current")
    if (
        git("-C", path, "remote", "get-url", "origin") != url(repo)
        or git("-C", path, "rev-parse", "HEAD") != expected
        or current != ("" if pin else branch)
    ):
        raise SystemExit(
            f"{path}: branch, remote or commit changed. Preserved local checkout. Check before reusing."
        )
    if git("-C", path, "status", "--porcelain"):
        print(f"Warning: {path} includes local edits. Preserved them.", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "release",
        nargs="?",
        default=os.getenv("ASTRID_RELEASE", "active"),
        help="active (default), a release number, list, resolve, status or setup",
    )
    parser.add_argument("--release", dest="target", help="release to resolve, e.g. 18 or active")
    parser.add_argument("--json", action="store_true", help="machine-readable release resolution")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Resolve remote heads without switching or cloning product repos",
    )
    parser.add_argument(
        "--setup", action="store_true", help="Prepare editable source dependencies before switching"
    )
    targets = parser.add_mutually_exclusive_group()
    targets.add_argument("--plan", type=int, help="select the recorded open plan branches")
    targets.add_argument(
        "--branch",
        action="append",
        metavar="REPO=BRANCH",
        help="select an exact remote branch (repeatable)",
    )
    parser.add_argument(
        "--expect",
        action="append",
        default=[],
        metavar="REPO=SHA",
        help="require an exact base commit (repeatable)",
    )
    args = parser.parse_args()
    choice = args.release
    if choice != "resolve" and (args.target or args.json):
        parser.error("--release and --json require resolve")
    if args.setup and (args.check or choice in ("list", "status", "setup", "resolve")):
        parser.error("--setup requires an active or numbered selection")
    if choice == "resolve":
        choice = args.target or "active"
        if choice != "active" and not re.fullmatch(r"[1-9][0-9]*", choice):
            parser.error("resolve --release expects active or a positive number")
        args.check = True
    if (args.plan is not None or args.branch or args.expect) and not re.fullmatch(
        r"[1-9][0-9]*", choice
    ):
        parser.error("plan, branch and base checks require a numbered release")
    if args.plan is not None and args.plan <= 0:
        parser.error("expected a positive plan number")
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        select_release(parser, args, choice)


def select_release(parser, args, choice):
    current = ROOT / "current"
    if choice in ("status", "setup"):
        if not current.is_symlink() or not (current / "snapshot.json").is_file():
            raise SystemExit("Select a release first with the development installer")
        folder = current.resolve()
        local_status(folder)
        if choice == "setup":
            if args.check:
                parser.error("setup does not take --check")
            subprocess.run(
                ["bash", Path(__file__).resolve().with_name("setup-source.sh"), folder], check=True
            )
            return
        return
    if choice not in ("list", "active") and not re.fullmatch(r"[1-9][0-9]*", choice):
        parser.error("choose active, a positive number, list, status or setup")
    dev, states = catalog()
    if choice == "list":
        for num in sorted(states, reverse=True):
            print(num, states[num])
        return
    if choice == "active":
        number = max((n for n, s in states.items() if s == "active"), default=None)
        if number is None:
            raise SystemExit("No opened, unpaused release found. Choose an explicit number.")
    else:
        number = int(choice)
    if number not in states:
        raise SystemExit(f"No release record for {number} on astrid-dev/main")
    branch = f"release/{number}/main"
    overrides = (
        plan_branches(dev, number, args.plan) if args.plan else assignments(args.branch or [])
    )
    branches = {**dict.fromkeys(REPOS, branch), **overrides}
    for repo, ref in overrides.items():
        if ref.startswith("-") or (
            ref.startswith("release/") and not ref.startswith(f"release/{number}/")
        ):
            raise SystemExit(f"Invalid branch for Release {number}: {repo}={ref}")
    expected = assignments(args.expect)
    if not args.json:
        print(f"{branch} ({states[number]}) — source selection only", flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        resolved = dict(zip(branches, pool.map(lambda repo: resolve(repo, branches[repo]), branches)))
        # A wrong Agent base commit fails before the extra pin fetch below.
        if "astrid-agent" in expected and resolved.get("astrid-agent") != expected["astrid-agent"]:
            raise SystemExit(
                f"astrid-agent: expected {expected['astrid-agent']}, "
                f"resolved {resolved.get('astrid-agent')}. Selection unchanged."
            )
        if not args.json:
            for repo, sha in resolved.items():
                print(repo, branches[repo], sha, flush=True)
        # Older release-only snapshots are keyed by heads. Distinguish same-SHA branches.
        identity = [args.plan, branches, resolved] if overrides else resolved
        key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:12]
        folder = ROOT / f"r{number}-{key}"
        # The Agent's runtime.lock.json decides the Runtime checkout. Read it from the
        # local checkout when one exists, otherwise straight from the remote commit, so
        # --check, resolve --json and a cold checkout all agree on one selection.
        agent = folder / "astrid-agent"
        pins = agent_pins(resolved["astrid-agent"], agent if (agent / ".git").exists() else None)
        heads, pinned = lock_pin_selection(overrides, branches, resolved, pins)
        # --expect matches the selection that is really checked out: a lock-pinned
        # Runtime is validated by its pin, not by the release baseline branch head.
        for repo, sha in expected.items():
            if heads.get(repo) != sha:
                raise SystemExit(
                    f"{repo}: expected {sha}, resolved {heads.get(repo)}. Selection unchanged."
                )
        if args.check:
            differences = [name for name in pins if pins[name] != heads[name]]
            if not args.json:
                report_lock_pins(pins, resolved, branches, overrides, pinned)
            if args.json:
                print(
                    json.dumps(
                        {
                            "release": number,
                            "branch": branch,
                            "plan": args.plan,
                            "repository_branches": branches,
                            "state": states[number],
                            "paused": states[number] == "paused",
                            "astrid_dev_main": dev,
                            "development_heads": heads,
                            "agent_pins": pins,
                            "runtime_lock_pin": pins.get("astrid-runtime"),
                            "lock_pins": pinned,
                            "different_from_pin": differences,
                        },
                        indent=2,
                    )
                )
            else:
                for repo, pin in pins.items():
                    state = "locked" if repo in pinned else ("differs" if repo in differences else "matches")
                    print(f"Agent pins {repo} {pin} ({state})")
            return
        if current.exists() and not current.is_symlink():
            raise SystemExit(f"{current} is not a symlink. Refusing to replace it.")
        folder.mkdir(exist_ok=True)
        # The pins read above already fix the Runtime checkout, so materialise the
        # Agent before the rest and report the selection.
        checkout("astrid-agent", branches["astrid-agent"], resolved["astrid-agent"], folder)
        report_lock_pins(pins, resolved, branches, overrides, pinned)
        list(
            pool.map(
                lambda repo: checkout(repo, branches[repo], heads[repo], folder, pinned.get(repo)),
                [repo for repo in branches if repo != "astrid-agent"],
            )
        )
    data = {
        "branch": branch,
        "plan": args.plan,
        "repository_branches": branches,
        "state_at_selection": states[number],
        "astrid-dev_main": dev,
        "development_heads": heads,
        "agent_pins": pins,
        "lock_pins": pinned,
    }
    if args.setup:
        subprocess.run(
            ["bash", Path(__file__).resolve().with_name("setup-source.sh"), folder], check=True
        )
    (folder / "snapshot.json").write_text(json.dumps(data, indent=2) + "\n")
    if current.is_symlink() and current.resolve() != folder:
        print(f"Previous snapshot preserved at {current.resolve()}")
    temp = ROOT / f".current-{os.getpid()}"
    temp.symlink_to(folder.name)
    temp.replace(current)
    print(f"{current} -> {folder.name}")


if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, OSError, KeyError, ValueError) as exc:
        sys.exit(f"Astrid: {exc}")
