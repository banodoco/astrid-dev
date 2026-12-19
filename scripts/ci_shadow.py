"""Audit PR shadow selections against actual full-control unittest verdicts.

Run on every main push and daily over the last 48 hours (always include HEAD).
An omission is a red job. Missing/stale evidence is an explicit coverage alert.
Triage either within one working day. Keep full validation until the dependency
or evidence gap is fixed and replayed on a full control. Never authorize skips.
"""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def failures(directory, commit, tree, run, attempt):
    """Read failed shards too. The required documentation job owns census parity."""
    failed = set()
    for shard in range(6):
        path = directory / f"docs-shard-{attempt}-{shard}" / "docs-shard.json"
        row = json.loads(path.read_bytes())
        identity = (row["commit"], row["tree"], row["run"], row["attempt"], row["shard"])
        if identity != (commit, tree, run, attempt, str(shard)):
            raise ValueError(f"wrong full-control identity for shard {shard}")
        for test, events in row["verdicts"].items():
            if any(event[0] in ("fail", "error", "unexpected-success") for event in events):
                failed.add(test)
    return failed


def omissions(report, failed):
    if report["mode"] == "full":
        return []
    if report["mode"] != "affected":
        raise ValueError("unknown impact mode")
    inventory = set(report["module_group_family_union"])
    selected = set(report["selected_modules"])
    if not inventory or not selected <= inventory:
        raise ValueError("invalid module inventory")
    skipped = {path.removeprefix("scripts/").removesuffix(".py").replace("/", ".")
               for path in inventory - selected}
    return sorted(test for test in failed if any(test.startswith(name + ".") for name in skipped))


def api(path):
    return subprocess.check_output(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}"])


def merged_receipt(commit):
    # Squash merges rewrite commit IDs. Resolve the merged head via GitHub,
    # then bind the PR's synthetic merge tree and base to the landed diff.
    pulls = json.loads(api(f"commits/{commit}/pulls"))
    pr, = [p for p in pulls if p["merged_at"] and p["merge_commit_sha"] == commit
           and p["base"]["ref"] == "main"]
    head = pr["head"]["sha"]
    runs = json.loads(api(f"actions/workflows/docs.yml/runs?event=pull_request&head_sha={head}"))
    run = next(r for r in runs["workflow_runs"] if r["conclusion"] == "success"
               and r["head_sha"] == head and r["head_branch"] == pr["head"]["ref"])
    name = f"dev-impact-{run['run_attempt']}"
    artifacts = json.loads(api(f"actions/runs/{run['id']}/artifacts"))
    artifact, = [a for a in artifacts["artifacts"] if a["name"] == name and not a["expired"]]
    print(f"{commit} PR #{pr['number']} run {run['id']} artifact {name}", flush=True)
    with zipfile.ZipFile(io.BytesIO(api(f"actions/artifacts/{artifact['id']}/zip"))) as archive:
        # Never extract or execute PR content.
        info = archive.getinfo("dev-impact.json")
        if info.file_size > 16 * 1024 * 1024:
            raise ValueError("oversized impact receipt")
        return json.loads(archive.read(info))


def audit(commits, failed):
    missed = False
    for commit in commits:
        try:
            report = merged_receipt(commit)
            selection = report["otto"]
            exact = (selection["base"] == git("rev-parse", commit + "^1")
                     and selection["candidate_tree"] == git("rev-parse", commit + "^{tree}"))
            gaps = omissions(report, failed)
        except (ValueError, KeyError, TypeError, StopIteration, subprocess.CalledProcessError,
                zipfile.BadZipFile) as exc:
            print(f"::warning::Shadow coverage unavailable for {commit} ({type(exc).__name__}). "
                  "Keep full validation. Investigate within one working day.")
            continue
        if not exact:
            # Even a stale receipt can tell us what the PR proposed to skip.
            # Do not claim parity or attribute a later regression to this PR.
            print(f"::warning::Shadow base/tree drift for {commit}. "
                  "Keep full validation. Investigate within one working day.")
            for test in gaps:
                print(f"::warning::Stale shadow for {commit} would skip failing test {test}")
            continue
        print(f"{commit} mode={report['mode']} failures={len(failed)} omissions={len(gaps)}")
        for test in gaps:
            missed = True
            print(f"::error::Shadow selection for {commit} would skip failing test {test}")
    return int(missed)


def main():
    head = os.environ["GITHUB_SHA"]
    if git("rev-parse", "HEAD") != head:
        raise ValueError("wrong full-control checkout")
    failed = failures(Path(sys.argv[1]), head, git("rev-parse", "HEAD^{tree}"),
                      os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"])
    if os.environ["GITHUB_EVENT_NAME"] == "schedule":
        commits = git("rev-list", "--first-parent", "--since=48 hours ago", head).split() or [head]
    else:
        before = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())["before"]
        commits = git("rev-list", "--first-parent", f"{before}..{head}").split()
    return audit(commits, failed)


if __name__ == "__main__":
    sys.exit(main())
