#!/usr/bin/env python3
"""Headless Muse Ember worker runner for astrid-dev deployer lanes."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from workspace import ROOT, get_workspace  # noqa: E402

DEFAULT_MODEL = "muse-ember-1.1"
DEFAULT_MAX_STEPS = 80
DEFAULT_BASE_DIR = Path.home() / "ember" / "base"
DEFAULT_WORKTREE_DIR = Path.home() / "ember" / "worktrees"
DEFAULT_CACHE_DIR = Path.home() / "ember" / "cache"
DEFAULT_PROOF_WORKFLOW = "focused-proof.yml"
RECORDS_PROOF_REPO = "banodoco/astrid-dev"
# A records PR proves through the job that carries the documentation-tests shard, inside
# this workflow. The run is named after the workflow ("Documentation integrity"), so
# matching a run name finds nothing; the job's own verdict is the proof (Lead, 10 Dec 2026).
RECORDS_PROOF_WORKFLOW = ".github/workflows/docs.yml"
RECORDS_PROOF_JOB = "documentation-tests"
# A records card's branch starts at main, because its records PR targets main; a stale plan
# head makes a conflicting PR, and a conflicting PR runs no workflow at all.
RECORDS_PROOF_BASE_REF = "origin/main"

_PROOF_TRAILER_RE = re.compile(r"^Proof:\s*(.+)$", re.M)
_SELECTOR_RE = re.compile(r"(?:tests?/\S+\.(?:py|ts|tsx)|test_[A-Za-z0-9_]+\.py(?:::[A-Za-z0-9_:.]+)?)")


@dataclass(frozen=True)
class CardSpec:
    plan: str
    card: str
    outcome: str
    scope: str
    proof: str
    route: str
    repo: str
    plan_branch: str
    board_number: int
    board_url: str
    brief_path: str
    lane: str
    orchestrator: str
    run_id: str
    dispatcher: str | None = None


def _run(cmd: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None,
         input_text: str | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        input=input_text,
        text=True,
        capture_output=True,
        check=check,
    )


def proof_workflow_path(repo: str, workflow: str) -> str | None:
    """Return the proof workflow's path when the repository can dispatch it, else None."""
    result = _run(
        ["gh", "api", f"repos/{repo}/contents/.github/workflows/{workflow}", "--jq", ".path"],
        check=False,
    )
    return result.stdout.strip() or None


def records_proof_route(repo: str) -> bool:
    """True when this repository proves on its records PR, not on a dispatched workflow.

    A card in banodoco/astrid-dev has no focused-proof.yml to dispatch; per the Lead's
    venue ruling it proves through its records PR's documentation-tests shard.
    """
    return repo == RECORDS_PROOF_REPO


def records_start_ref(repo: str, plan_branch: str) -> str:
    """Where a fresh card branch starts: main for a records repo, the plan branch otherwise."""
    return RECORDS_PROOF_BASE_REF if records_proof_route(repo) else f"origin/{plan_branch}"


def find_records_pr(repo: str, branch: str) -> dict | None:
    """The records PR whose head is branch, or None while none has been opened."""
    listed = _run(["gh", "pr", "list", "--repo", repo, "--head", branch, "--state", "all",
                   "--limit", "5", "--json", "number,url,state"], check=False)
    if listed.returncode != 0 or not listed.stdout.strip():
        return None
    pulls = json.loads(listed.stdout)
    return pulls[0] if pulls else None


def documentation_tests_runs(repo: str, branch: str) -> list[dict]:
    """The shard runs on branch, newest first, each carrying the shard job's own verdict.

    A run without the shard job is not a venue, and a shard that is skipped or cancelled is
    never a proof success; only its own success counts.
    """
    listed = _run(["gh", "run", "list", "--repo", repo, "--branch", branch,
                   "--workflow", RECORDS_PROOF_WORKFLOW, "--limit", "10",
                   "--json", "databaseId,name,status,conclusion,url"], check=False)
    if listed.returncode != 0 or not listed.stdout.strip():
        return []
    runs: list[dict] = []
    for run in json.loads(listed.stdout):
        viewed = _run(["gh", "run", "view", str(run["databaseId"]), "--repo", repo,
                       "--json", "jobs"], check=False)
        if viewed.returncode != 0 or not viewed.stdout.strip():
            continue
        shards = [job for job in json.loads(viewed.stdout).get("jobs", [])
                  if job.get("name") == RECORDS_PROOF_JOB]
        if not shards:
            continue
        run = dict(run)
        run["shard_conclusion"] = shards[0].get("conclusion")
        runs.append(run)
    return runs


def prove_on_records_pr(
    spec: CardSpec,
    holder: str,
    task_branch: str,
    head_sha: str,
    selectors: str,
    *,
    no_post: bool,
    poll_interval: int,
    deadline: float,
    steps: int,
    base_sha: str,
    start_time: float,
) -> dict:
    """Prove an astrid-dev card on its records PR's documentation-tests shards.

    A skipped dispatch is never a proof success: the READY-PROOF goes out only once
    every shard on the PR's head branch is green, and names the PR number and the
    exact run ids. No PR, no shard, or any failure is a BLOCKED.
    """
    pr: dict | None = None
    runs: list[dict] = []
    while time.monotonic() < deadline:
        if pr is None:
            pr = find_records_pr(spec.repo, task_branch)
        if pr:
            runs = documentation_tests_runs(spec.repo, task_branch)
            if runs and all(r.get("status") == "completed" for r in runs):
                break
        time.sleep(poll_interval)

    failed = [r for r in runs
              if r.get("conclusion") != "success" or r.get("shard_conclusion") != "success"]
    if pr is None:
        reason = f"no records PR for {task_branch}, so {spec.repo} has no proof venue"
    elif not runs:
        reason = f"records PR #{pr['number']} has run no documentation-tests shard yet"
    elif failed:
        bad = ", ".join(
            f"run {r['databaseId']} {RECORDS_PROOF_JOB} {r.get('shard_conclusion')}" for r in failed)
        reason = f"records PR #{pr['number']} documentation-tests shards are not green: {bad}"
    else:
        reason = ""

    if reason:
        kind = "BLOCKED"
        body = (f"BLOCKED {spec.card} {reason}\n"
                f"decision: fix the records PR's documentation-tests shards, then restart the card\n"
                f"recommendation: this repository proves on its records PR, not on a dispatched "
                f"{DEFAULT_PROOF_WORKFLOW}\n"
                f"continuing work: none")
    else:
        kind = "READY-PROOF"
        shards = ", ".join(
            f"run {r['databaseId']} {RECORDS_PROOF_JOB} {r.get('shard_conclusion')}" for r in runs)
        body = (f"READY-PROOF {spec.repo} {task_branch} {head_sha} {selectors or spec.proof} "
                f"(records PR #{pr['number']}; documentation-tests shards green: {shards}) "
                f"claims left: none")

    post_text = format_board_post(spec, holder, kind, body)
    if not no_post:
        _run(["gh", "issue", "comment", str(spec.board_number), "--repo", "banodoco/astrid-dev",
              "--body-file", "-"], input_text=post_text)

    result = {"status": kind, "steps": steps, "base_sha": base_sha, "head_sha": head_sha,
              "selectors": selectors, "records_pr": pr["number"] if pr else None,
              "run_ids": [r["databaseId"] for r in runs],
              "elapsed_seconds": round(time.monotonic() - start_time, 1), "post": post_text}
    if reason:
        result["reason"] = reason
    return result


def _extract_plan_branch(plan_dir: Path, brief_text: str | None, plan: str, repo: str) -> str:
    if brief_text:
        pattern = re.compile(
            rf"banodoco/{re.escape(repo)}:\s*`?([A-Za-z0-9._/-]+)`?"
            rf"|`?([A-Za-z0-9._/-]*plan-{re.escape(plan)}[A-Za-z0-9._/-]*)`?"
        )
        for line in brief_text.splitlines():
            if f"/{plan}-" in line or f"[{plan}" in line or f"plan-{plan}" in line:
                m = pattern.search(line)
                if m:
                    return m[1] or m[2]
    inputs_path = plan_dir / "inputs.md"
    if inputs_path.is_file():
        inputs = inputs_path.read_text(encoding="utf-8")
        m = re.search(rf"banodoco/{re.escape(repo)}:\s*`?([A-Za-z0-9._/-]+)`?", inputs)
        if m:
            return m[1]
    return f"release/17/plan-{plan}"


def _extract_orchestrator(brief_text: str | None, *, required: bool = False) -> str:
    if brief_text:
        m = re.search(r"mailbox\s+`([^`]+)`|\*\*Orchestrator:\*\*[^\n]*signing\s+`([^`]+)`", brief_text)
        if m:
            return m[1] or m[2]
    if required:
        raise ValueError("dispatcher requires a recorded orchestrator signing mailbox")
    return "h3-orchestrator"


def _extract_lane_name(brief_text: str | None, brief_path: str) -> str:
    if brief_text:
        m = re.search(r"^\*\*Lane:\*\*\s*(\S+)", brief_text, re.M)
        if m:
            return m[1]
    return Path(brief_path).stem


def load_card_spec(root: Path, plan: str, card: str, *, lane: str | None = None,
                   repo_override: str | None = None, branch_override: str | None = None) -> CardSpec:
    import otto_dev
    from types import SimpleNamespace
    from records import source_repository

    from otto.config import load_workspace
    ws = load_workspace(root, validate_registrations=False)
    ctx = otto_dev._dev_context(ws, SimpleNamespace(plan=str(plan)))
    row = otto_dev._dev_task_row(ctx, card)
    brief_path = lane or getattr(ctx, "lane", None) or ""
    brief_text = getattr(ctx, "lane_text", None)
    if brief_path and not brief_text:
        candidate = root / brief_path
        if not candidate.is_file():
            releases = get_workspace(root).relative_path("releases").as_posix()
            found = sorted(root.glob(f"{releases}/*/briefs/{brief_path}.md"))
            if found:
                candidate = found[0]
                brief_path = candidate.relative_to(root).as_posix()
        if candidate.is_file():
            brief_text = candidate.read_text(encoding="utf-8")

    dispatcher = None
    if otto_dev._dev_lane_astra(brief_text or ""):
        otto_dev._dev_require_astra_go(brief_text)
        if (ctx.fields["Status"] != "active" or not otto_dev._dev_deployer_plan(ctx)
                or row.route.strip() != "N" or otto_dev._DEV_REVIEW.fullmatch(card)):
            raise ValueError("dispatcher requires an active assigned N worker card for Ember")
        dispatcher = otto_dev._dev_deployer(ctx)["session"]
        brief_path = ctx.lane["path"]
    orchestrator = _extract_orchestrator(brief_text, required=bool(dispatcher))
    board = otto_dev._dev_board(ctx)
    # _dev_board returns the whole issue dict; the spec (and gh issue comment) need the number.
    board_number = board["number"] if isinstance(board, dict) else board
    planning_repo = source_repository(root) or "banodoco/astrid-dev"
    board_url = f"https://github.com/{planning_repo}/issues/{board_number}"

    pairs = {}
    try:
        pairs = otto_dev._dev_branch_pairs(ctx)
    except ValueError:
        if dispatcher:
            raise
    if dispatcher:
        targets = otto_dev._dev_card_repositories(row)
        if len(targets) != 1:
            raise ValueError("dispatcher Ember card must name one target repository")
        target = targets.pop()
        declared = next((r for r in pairs if r.split("/")[-1] == target), None)
        if (not declared or (repo_override and repo_override not in (declared, target))
                or (branch_override and branch_override != pairs[declared])):
            raise ValueError("dispatcher card does not match the recorded repository and branch")
        repo_override = declared
    if repo_override:
        repo = repo_override if "/" in repo_override else f"banodoco/{repo_override}"
    elif pairs:
        hint = f"{row.scope}\n{row.proof}"
        matched = next((r for r in pairs if r.split("/", 1)[-1] in hint), None)
        repo = matched or next(iter(pairs))
    else:
        repo = "banodoco/astrid-agent"

    repo_short = repo.split("/", 1)[-1]
    plan_branch = (
        branch_override
        or pairs.get(repo)
        or _extract_plan_branch(root / ctx.path, brief_text, str(plan), repo_short)
    )
    lane_name = _extract_lane_name(brief_text, brief_path)
    run_id = getattr(ctx, "run_id", None) or f"r{ctx.release or '17'}-p{plan}"

    return CardSpec(
        plan=str(plan),
        card=card,
        outcome=row.outcome,
        scope=row.scope,
        proof=row.proof,
        route=row.route.strip(),
        repo=repo,
        plan_branch=plan_branch,
        board_number=board_number,
        board_url=board_url,
        brief_path=brief_path,
        lane=lane_name,
        orchestrator=orchestrator,
        run_id=run_id,
        dispatcher=dispatcher,
    )


def build_task_start_message(spec: CardSpec, holder: str, base_sha: str, task_branch: str,
                             plan_folder: str) -> str:
    return (
        f"You are {holder}, the Muse Ember author of ONE task of the {spec.lane} lane, "
        f"created by deployer {spec.dispatcher or spec.lane + '-deployer-manager'}. "
        f"Follow agent/roles/worker/chatgpt-task.md in banodoco/astrid-dev; "
        f"the lane brief {spec.brief_path} on main is your authority and wins where they differ.\n"
        f"Task: {spec.card} in plans/{plan_folder}/tasks.md on main. "
        f"Outcome: {spec.outcome}. "
        f"May touch: {spec.scope}, and the fixtures its tests pin to. Must not touch: anything else.\n"
        f"Repository: {spec.repo}. Base: {spec.plan_branch} at {base_sha}. "
        f"Commit on {task_branch}, cut from that SHA. Open no pull request.\n"
        f"Focused tests: {spec.proof}. Run them in this workspace first. "
        f"Put them on your last commit as a trailer line, `Proof: <selectors>` "
        f"(space-separated pytest node ids or Vitest files).\n"
        f"Board: {spec.board_url} (to: {spec.orchestrator}). "
        f"Do not post on GitHub or push branches yourself; the runner pushes your branch and "
        f"posts READY-PROOF or BLOCKED when you finish, "
        + (
            f"proving on the records PR opened for {task_branch}: its documentation-tests shards "
            f"are the venue, so a local pass is not the proof.\n"
            if records_proof_route(spec.repo)
            else f"after dispatching {DEFAULT_PROOF_WORKFLOW} on {task_branch}.\n"
        )
        + f"Decide yourself anything inside May touch that keeps every existing assertion. "
        f"Then stop. Do not merge, tick tasks.md or start another task.\n"
    )


def extract_proof_selectors(commit_msg: str, card_proof: str, repo: str) -> str:
    m = _PROOF_TRAILER_RE.search(commit_msg)
    if m and m[1].strip():
        return m[1].strip()
    found = _SELECTOR_RE.findall(card_proof)
    if found:
        normalized = []
        for sel in found:
            if repo.endswith("astrid-agent") and sel.startswith("test_") and "/" not in sel:
                normalized.append(f"tests/packs/h3_av/{sel}")
            else:
                normalized.append(sel)
        return " ".join(dict.fromkeys(normalized))
    return ""


def parse_muse_json_steps(stdout: str) -> int:
    usage_calls = 0
    proposed = 0
    legacy_steps = 0
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        ptype = event.get("payload_type", "")
        payload = event.get("payload") or {}
        if ptype == "run.usage":
            usage_calls = max(usage_calls, int(payload.get("completed_calls") or payload.get("calls") or 0))
        elif ptype == "task.lifecycle.proposed":
            proposed += 1
        elif str(event.get("type", "")).lower() in ("step_start", "model_step", "turn_start"):
            legacy_steps += 1
    return usage_calls or proposed or legacy_steps


def parse_muse_terminal_reason(stdout: str) -> str:
    for line in reversed(stdout.splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("payload_type") == "run.terminal.failed":
            reason = (event.get("payload") or {}).get("reason")
            if reason:
                return str(reason)
    return ""


def format_board_post(spec: CardSpec, holder: str, kind: str, body: str) -> str:
    msg_id = f"{holder}-{uuid.uuid4().hex[:8]}"
    return (
        f"run: {spec.run_id}\n"
        f"message_id: {msg_id}\n"
        f"from: worker\n"
        f"from_session: {holder}\n"
        f"to: orchestrator\n"
        f"to_session: {spec.orchestrator}\n"
        f"type: {kind}\n"
        f"reply_to: none\n\n"
        f"{body}\n"
    )


def run_ember_card(
    *,
    root: Path,
    plan: str,
    card: str,
    holder: str,
    lane: str | None = None,
    branch: str | None = None,
    base_ref: str | None = None,
    repo: str | None = None,
    max_steps: int = DEFAULT_MAX_STEPS,
    base_dir: Path = DEFAULT_BASE_DIR,
    worktree_dir: Path = DEFAULT_WORKTREE_DIR,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    proof_workflow: str = DEFAULT_PROOF_WORKFLOW,
    poll_interval: int = 15,
    timeout_seconds: int = 2700,
    no_post: bool = False,
) -> dict:
    if not os.environ.get("META_API_KEY"):
        raise RuntimeError("META_API_KEY must be set in the environment (Standard mode)")

    spec = load_card_spec(root, plan, card, lane=lane, repo_override=repo, branch_override=base_ref)
    if spec.dispatcher and not re.search(r"-e\d+$", holder):
        raise ValueError("dispatcher requires an Ember holder for this card")
    task_branch = branch or f"task/{spec.plan}/{spec.card}"
    repo_short = spec.repo.split("/", 1)[-1]
    base_repo = base_dir / repo_short
    if not base_repo.is_dir():
        raise FileNotFoundError(f"Base clone not found: {base_repo}")

    plan_folders = sorted(get_workspace(root).paths["projects"].glob(f"{spec.plan}-*"))
    plan_folder = plan_folders[0].name if plan_folders else f"{spec.plan}-plan"

    worktree_dir.mkdir(parents=True, exist_ok=True)
    worktree_path = worktree_dir / f"{repo_short}-{spec.plan}-{spec.card}-{uuid.uuid4().hex[:8]}"
    prompt_dir = Path(tempfile.mkdtemp(prefix="ember-prompt-"))
    prompt_file = prompt_dir / "start.txt"

    start_time = time.monotonic()
    muse_proc = None
    try:
        _run(["git", "-C", str(base_repo), "fetch", "origin"])
        has_remote = _run(
            ["git", "-C", str(base_repo), "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{task_branch}"],
            check=False,
        ).returncode == 0
        start_ref = base_ref or (
            f"origin/{task_branch}" if has_remote else records_start_ref(spec.repo, spec.plan_branch))
        _run(["git", "-C", str(base_repo), "worktree", "add", "--force", "-B", task_branch,
              str(worktree_path), start_ref])
        base_sha = _run(["git", "-C", str(worktree_path), "rev-parse", "HEAD"]).stdout.strip()

        prompt_text = build_task_start_message(spec, holder, base_sha, task_branch, plan_folder)
        prompt_file.write_text(prompt_text, encoding="utf-8")

        env = os.environ.copy()
        env["UV_CACHE_DIR"] = str(cache_dir / "uv")
        env["pnpm_config_store_dir"] = str(cache_dir / "pnpm-store")
        env["npm_config_store_dir"] = str(cache_dir / "pnpm-store")

        muse_cmd = [
            "muse", "exec",
            "--provider", "meta",
            "--model", DEFAULT_MODEL,
            "--contributor-mode", "off",
            "--prompt-file", str(prompt_file),
            "--max-model-steps", str(max_steps),
            "--workspace", str(worktree_path),
            "--json",
            "--yolo",
        ]
        muse_proc = subprocess.run(
            muse_cmd,
            cwd=str(worktree_path),
            env=env,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
        )
        steps = parse_muse_json_steps(muse_proc.stdout)
        head_sha = _run(["git", "-C", str(worktree_path), "rev-parse", "HEAD"]).stdout.strip()
        commit_msg = _run(["git", "-C", str(worktree_path), "log", "-1", "--format=%B"]).stdout

        if muse_proc.returncode != 0 or head_sha == base_sha:
            terminal_reason = parse_muse_terminal_reason(muse_proc.stdout)
            reason = f"muse exec exited {muse_proc.returncode} (steps={steps}, head==base={head_sha == base_sha})"
            if terminal_reason:
                reason = f"{reason}: {terminal_reason}"
            escalation = ("refer the next failure to the orchestrator for a routing decision"
                          if spec.dispatcher else "escalate to ChatGPT X")
            body = (f"BLOCKED {spec.card} {reason}\n"
                    f"decision: retry or escalate {spec.card}\n"
                    f"recommendation: release and retry in Ember once or {escalation}\n"
                    f"continuing work: none")
            post_text = format_board_post(spec, holder, "BLOCKED", body)
            if not no_post:
                _run(["gh", "issue", "comment", str(spec.board_number), "--repo", "banodoco/astrid-dev",
                      "--body-file", "-"], input_text=post_text)
            return {"status": "BLOCKED", "reason": reason, "steps": steps, "head_sha": head_sha,
                    "base_sha": base_sha, "elapsed_seconds": round(time.monotonic() - start_time, 1),
                    "post": post_text}

        _run(["git", "-C", str(worktree_path), "push", "-u", "origin", f"HEAD:{task_branch}"])
        selectors = extract_proof_selectors(commit_msg, spec.proof, spec.repo)

        if records_proof_route(spec.repo):
            return prove_on_records_pr(spec, holder, task_branch, head_sha, selectors,
                                       no_post=no_post, poll_interval=poll_interval,
                                       deadline=start_time + timeout_seconds, steps=steps,
                                       base_sha=base_sha, start_time=start_time)

        if proof_workflow_path(spec.repo, proof_workflow) is None:
            reason = (f"{spec.repo} has no {proof_workflow} to dispatch; "
                      f"{task_branch} is pushed at {head_sha}")
            body = (f"BLOCKED {spec.card} {reason}\n"
                    f"decision: give this repository a proof venue, then restart the card\n"
                    f"recommendation: a test-only workflow_dispatch proof taking ref and selectors, as "
                    f"astrid-agent, astrid-runtime and astrid-app have, or rule that this repository proves "
                    f"on the records PR its run opens\n"
                    f"continuing work: none")
            post_text = format_board_post(spec, holder, "BLOCKED", body)
            if not no_post:
                _run(["gh", "issue", "comment", str(spec.board_number), "--repo", "banodoco/astrid-dev",
                      "--body-file", "-"], input_text=post_text)
            return {"status": "BLOCKED", "reason": reason, "steps": steps, "base_sha": base_sha,
                    "head_sha": head_sha, "selectors": selectors,
                    "elapsed_seconds": round(time.monotonic() - start_time, 1), "post": post_text}
        dispatch_cmd = [
            "gh", "workflow", "run", proof_workflow,
            "--repo", spec.repo,
            "--ref", task_branch,
            "-f", f"ref=refs/heads/{task_branch}",
        ]
        if selectors:
            dispatch_cmd += ["-f", f"selectors={selectors}"]
        _run(dispatch_cmd)

        # Find and wait for the dispatched run on task_branch.
        run_id = None
        for _ in range(12):
            listed = _run([
                "gh", "run", "list", "--repo", spec.repo,
                "--workflow", proof_workflow, "--branch", task_branch,
                "--limit", "5", "--json", "databaseId,headSha,status,conclusion,url",
            ])
            runs = json.loads(listed.stdout)
            match = next((r for r in runs if r.get("headSha") == head_sha), None) or (runs[0] if runs else None)
            if match:
                run_id = match["databaseId"]
                break
            time.sleep(5)

        if run_id is None:
            raise RuntimeError(f"Could not find dispatched {proof_workflow} run on {task_branch}")

        while True:
            viewed = _run([
                "gh", "run", "view", str(run_id), "--repo", spec.repo,
                "--json", "status,conclusion,url",
            ])
            info = json.loads(viewed.stdout)
            if info.get("status") == "completed":
                conclusion = info.get("conclusion")
                run_url = info.get("url")
                break
            time.sleep(poll_interval)

        if conclusion == "success":
            kind = "READY-PROOF"
            body = f"READY-PROOF {spec.repo} {task_branch} {head_sha} {selectors or spec.proof} ({run_url}) claims left: none"
        else:
            kind = "BLOCKED"
            body = (f"BLOCKED {spec.card} hosted proof {conclusion}: {run_url}\n"
                    f"decision: fix failing proof tests or escalate\n"
                    f"recommendation: inspect run {run_id}\n"
                    f"continuing work: none")

        post_text = format_board_post(spec, holder, kind, body)
        if not no_post:
            _run(["gh", "issue", "comment", str(spec.board_number), "--repo", "banodoco/astrid-dev",
                  "--body-file", "-"], input_text=post_text)

        return {
            "status": kind,
            "steps": steps,
            "base_sha": base_sha,
            "head_sha": head_sha,
            "run_id": run_id,
            "run_url": run_url,
            "conclusion": conclusion,
            "selectors": selectors,
            "elapsed_seconds": round(time.monotonic() - start_time, 1),
            "post": post_text,
        }
    finally:
        _run(["git", "-C", str(base_repo), "worktree", "remove", "--force", str(worktree_path)], check=False)
        shutil.rmtree(worktree_path, ignore_errors=True)
        _run(["git", "-C", str(base_repo), "worktree", "prune"], check=False)
        shutil.rmtree(prompt_dir, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one astrid-dev card in a headless Muse Ember worker.")
    parser.add_argument("plan", help="Plan number (e.g. 126)")
    parser.add_argument("card", help="Card id (e.g. TS-2)")
    parser.add_argument("--holder", required=True, help="Holder name (e.g. h3-TS-2-e1)")
    parser.add_argument("--lane", help="Lane brief name or path")
    parser.add_argument("--branch", help="Task branch override (default: task/<plan>/<card>)")
    parser.add_argument("--base-ref", help="Base ref override (default: origin/<plan_branch>)")
    parser.add_argument("--repo", help="Repository override (e.g. banodoco/astrid-agent)")
    parser.add_argument("--max-steps", type=int, default=DEFAULT_MAX_STEPS)
    parser.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR)
    parser.add_argument("--worktree-dir", type=Path, default=DEFAULT_WORKTREE_DIR)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--proof-workflow", default=DEFAULT_PROOF_WORKFLOW)
    parser.add_argument("--poll-interval", type=int, default=15)
    parser.add_argument("--timeout-seconds", type=int, default=2700)
    parser.add_argument("--no-post", action="store_true", help="Do not post on the plan board (dry run)")
    args = parser.parse_args(argv)

    result = run_ember_card(
        root=ROOT,
        plan=args.plan,
        card=args.card,
        holder=args.holder,
        lane=args.lane,
        branch=args.branch,
        base_ref=args.base_ref,
        repo=args.repo,
        max_steps=args.max_steps,
        base_dir=args.base_dir,
        worktree_dir=args.worktree_dir,
        cache_dir=args.cache_dir,
        proof_workflow=args.proof_workflow,
        poll_interval=args.poll_interval,
        timeout_seconds=args.timeout_seconds,
        no_post=args.no_post,
    )
    print(json.dumps({k: v for k, v in result.items() if k != "post"}, indent=2))
    return 0 if result["status"] == "READY-PROOF" else 1


if __name__ == "__main__":
    raise SystemExit(main())
