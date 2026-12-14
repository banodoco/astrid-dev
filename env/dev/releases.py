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


def resolve(repo, branch):
    result = git("ls-remote", "--exit-code", url(repo), "refs/heads/" + branch)
    return result.split()[0]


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


def checkout(repo, branch, expected, folder):
    path = folder / repo
    if not path.exists():
        # Interrupted downloads must not leave a half-built checkout at the final path.
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            clone = Path(temp) / repo
            git("clone", "--quiet", "--depth=1", "--no-tags", "--branch", branch, url(repo), clone)
            if git("-C", clone, "rev-parse", "HEAD") != expected:
                raise SystemExit(f"{repo}: {branch} advanced during setup. Retry selection.")
            clone.rename(path)
    if (
        git("-C", path, "remote", "get-url", "origin") != url(repo)
        or git("-C", path, "rev-parse", "HEAD") != expected
        or git("-C", path, "branch", "--show-current") != branch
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
        if choice == "setup":
            if args.check:
                parser.error("setup does not take --check")
            subprocess.run(
                ["bash", Path(__file__).resolve().with_name("setup-source.sh"), folder], check=True
            )
            return
        print(folder)
        print((folder / "snapshot.json").read_text())
        for repo in REPOS:
            print(
                repo,
                git("-C", folder / repo, "rev-parse", "--short=12", "HEAD"),
                "modified" if git("-C", folder / repo, "status", "--porcelain") else "clean",
            )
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
    if not args.json:
        print(f"{branch} ({states[number]}) — source selection only", flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        heads = dict(zip(REPOS, pool.map(lambda repo: resolve(repo, branch), REPOS)))
        if not args.json:
            for repo, sha in heads.items():
                print(repo, sha, flush=True)
        key = hashlib.sha256(json.dumps(heads, sort_keys=True).encode()).hexdigest()[:12]
        folder = ROOT / f"r{number}-{key}"
        if args.check:
            agent = folder / "astrid-agent"
            pins = agent_pins(heads["astrid-agent"], agent if (agent / ".git").exists() else None)
            differences = [name for name in pins if pins[name] != heads[name]]
            if args.json:
                print(
                    json.dumps(
                        {
                            "release": number,
                            "branch": branch,
                            "state": states[number],
                            "paused": states[number] == "paused",
                            "astrid_dev_main": dev,
                            "development_heads": heads,
                            "agent_pins": pins,
                            "different_from_pin": differences,
                        },
                        indent=2,
                    )
                )
            else:
                for repo, pin in pins.items():
                    print(
                        f"Agent pins {repo} {pin}",
                        "(differs)" if repo in differences else "(matches)",
                    )
            return
        if current.exists() and not current.is_symlink():
            raise SystemExit(f"{current} is not a symlink. Refusing to replace it.")
        folder.mkdir(exist_ok=True)
        list(pool.map(lambda repo: checkout(repo, branch, heads[repo], folder), REPOS))
    agent = folder / "astrid-agent"
    pins = agent_pins(heads["astrid-agent"], agent)
    for repo, pin in pins.items():
        if pin != heads[repo]:
            print(f"Development heads differ: Agent pins {repo} {pin[:12]}.")
    data = {
        "branch": branch,
        "state_at_selection": states[number],
        "astrid-dev_main": dev,
        "development_heads": heads,
        "agent_pins": pins,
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
