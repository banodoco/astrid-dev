#!/usr/bin/env python3
"""Run one bounded sub-task on Muse Ember (N) or GLM on Modal (X) and return a diff for the caller to judge.

The caller's Opus unit is the judge, not the typist (owner, 14 Dec 2026): it sends implementation,
search, test runs and mechanical edits here, reviews the returned diff and applies what is right.
The worker runs in a detached scratch worktree at the caller's HEAD plus its uncommitted changes;
the caller's worktree is only read. Nothing is committed, pushed, posted or retried, and the scratch
worktree is removed afterwards. The output file holds the worker's final message, then the unified
diff against the caller's HEAD, limited to --paths when given.

Exit 0 done, 2 refused (bad arguments or paths), 3 worker failed or timed out.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ember_runner  # noqa: E402

ROUTES = ("N", "X")
TIMEOUT_MINUTES = (10, 120)
DEFAULT_TIMEOUT_MINUTES = 30
CACHE_DIR = ember_runner.DEFAULT_CACHE_DIR / "unit-helper"
EXIT_DONE, EXIT_REFUSED, EXIT_WORKER_FAILED = 0, 2, 3
DIFF_TITLE = "----- helper diff against the caller's HEAD (unified; paths: "
NO_CHANGES = "(the worker changed nothing)"
NO_MESSAGE = "(the worker left no final message)"

# Appended to the caller's prompt: the worker types, the caller judges and applies.
PROMPT_FOOTER = (
    "\n\nThis is one bounded sub-task sent by another author, who reviews your diff and applies "
    "what is right. Work only inside this scratch worktree, which holds the sender's current "
    "uncommitted changes. Leave your edits uncommitted: never commit, push, post or retry, never "
    "touch another worktree, and end with a short final message saying what you changed and checked.\n"
)


class Refused(Exception):
    """Bad arguments or paths: nothing runs."""


class WorkerFailed(Exception):
    """The worker failed or timed out."""


def _git(worktree: Path, *args: str, input_text: str | None = None,
         check: bool = True) -> subprocess.CompletedProcess:
    # Reading the caller must not refresh or write its index.
    return ember_runner._run(["git", "-C", str(worktree), *args], input_text=input_text, check=check,
                             env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})


def _parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="unit_helper.py", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run one bounded sub-task and write its diff")
    run.add_argument("--route", choices=ROUTES, required=True, help="N: Muse Ember 1.1; X: GLM-5.4 on Modal")
    run.add_argument("--worktree", type=Path, required=True, help="the caller's worktree, read only")
    run.add_argument("--prompt-file", type=Path, required=True, help="the sub-task's prompt")
    run.add_argument("--output", type=Path, required=True, help="where the final message and diff go")
    run.add_argument("--paths", default="", help="comma-separated repository-relative paths to limit the diff")
    run.add_argument("--timeout-minutes", type=int, default=DEFAULT_TIMEOUT_MINUTES)
    run.add_argument("--permit", type=Path, help="the permit whose routes.X binds GLM (route X only)")
    return parser.parse_args(argv)


def _paths(value: str) -> list[str]:
    paths = []
    for raw in filter(None, (part.strip() for part in value.split(","))):
        path = raw.strip()
        parts = Path(path).parts
        if not path or Path(path).is_absolute() or ".." in parts or ".git" in parts:
            raise Refused(f"--paths takes literal repository-relative paths; got {raw!r}")
        paths.append(path.rstrip("/") or path)
    return paths


def _timeout(minutes: int) -> int:
    if type(minutes) is not int or not TIMEOUT_MINUTES[0] <= minutes <= TIMEOUT_MINUTES[1]:
        raise Refused(f"--timeout-minutes must be a whole number from {TIMEOUT_MINUTES[0]} to {TIMEOUT_MINUTES[1]}")
    return minutes * 60


def _caller(worktree: Path) -> Path:
    if not worktree.is_dir():
        raise Refused(f"--worktree is not a directory: {worktree}")
    top = _git(worktree, "rev-parse", "--show-toplevel", check=False)
    if top.returncode or Path(top.stdout.strip()).resolve() != worktree.resolve():
        raise Refused("--worktree must be the top of a Git worktree")
    return worktree.resolve()


def _prompt(source: Path, paths: list[str]) -> str:
    if not source.is_file():
        raise Refused(f"--prompt-file is not a file: {source}")
    prompt = source.read_text(encoding="utf-8") + PROMPT_FOOTER
    if paths:
        prompt += f"Writable paths only: {', '.join(paths)}.\n"
    return prompt


def _output(path: Path) -> Path:
    if not path.parent.is_dir():
        raise Refused(f"--output needs an existing parent directory: {path.parent}")
    return path


def _x_binding(permit_path: Path | None) -> dict:
    """The permit's routes.X, checked the same way the dispatcher checks it before a pass."""
    if permit_path is None:
        raise Refused("route X needs --permit <PERMIT_JSON>, whose routes.X binds GLM")
    try:
        permit = json.loads(permit_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused(f"cannot read the permit {permit_path}: {exc}") from exc
    routes = permit.get("routes") if isinstance(permit, dict) else None
    binding = routes.get("X") if isinstance(routes, dict) else None
    if (not isinstance(binding, dict) or binding.get("transport") != "cli"
            or not ember_runner.parent_binding_ok(binding.get("model"), binding.get("effort"))):
        raise Refused("the permit's routes.X must be a cli binding with an exact model and effort")
    try:
        ember_runner.check_codex_config(binding.get("codex_config", ""), binding.get("key_env", ""))
    except ValueError as exc:
        raise Refused(f"the permit's routes.X is unusable: {exc}") from exc
    # The runner's binding, as task_dispatch hands it to run_card.
    return {"model": binding["model"], "effort": binding["effort"],
            "config": binding["codex_config"], "key_env": binding.get("key_env", "")}


def _copy(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_symlink():
        os.symlink(os.readlink(source), target)
    else:
        shutil.copy2(source, target)


def _create_scratch(caller: Path) -> tuple[Path, str, bool]:
    """A detached scratch worktree at the caller's HEAD: (path, base sha, linked to the caller's repository)."""
    head = _git(caller, "rev-parse", "HEAD").stdout.strip()
    root = Path(tempfile.mkdtemp(prefix="unit-helper-"))
    scratch = root / "scratch"
    linked = _git(caller, "worktree", "add", "--quiet", "--detach", str(scratch), head,
                  check=False).returncode == 0
    if not linked:
        # A sandboxed unit's Git metadata can be read-only: a clone of the caller's worktree reads it only.
        clone = ember_runner._run(["git", "clone", "--quiet", "--shared", "--no-checkout", str(caller),
                                   str(scratch)], check=False,
                                  env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
        if clone.returncode:
            shutil.rmtree(root, ignore_errors=True)
            raise WorkerFailed("could not create the scratch worktree (Git metadata may be read-only)")
        _git(scratch, "checkout", "--quiet", "--detach", head)
    return scratch, head, linked


def _carry_changes(caller: Path, scratch: Path) -> None:
    """The caller's uncommitted changes, into the scratch: tracked edits as a patch, untracked files copied."""
    diff = _git(caller, "diff", "--binary", "--no-color", "HEAD", "--").stdout
    if diff:
        _git(scratch, "apply", "--binary", "--whitespace=nowarn", "-", input_text=diff)
    for name in _git(caller, "ls-files", "--others", "--exclude-standard", "-z").stdout.rstrip("\0").split("\0"):
        if name:
            _copy(caller / name, scratch / name)


def _muse_final_message(stdout: str) -> str:
    """The last assistant text among Muse's JSONL events, whose envelope varies by release."""
    committed, deltas = [], []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        payload = event.get("payload")
        items = [event, payload, payload.get("event") if isinstance(payload, dict) else None]
        for item in items:
            if not isinstance(item, dict):
                continue
            kind = " ".join(str(item.get(key, "")) for key in ("type", "payload_type", "kind"))
            if "assistant_message" in kind and isinstance(item.get("text"), str):
                committed.append(item["text"])
            elif "text_delta" in kind and isinstance(item.get("text"), str):
                deltas.append(item["text"])
    text = committed[-1] if committed else "".join(deltas)
    return text.strip()


def _run_worker(route: str, scratch: Path, prompt_file: Path, response: Path,
                timeout_seconds: int, binding: dict | None) -> subprocess.CompletedProcess:
    """One worker run in the scratch, launched as ember_runner launches a card's worker."""
    provider = "muse" if route == "N" else "codex"
    worker_env = ember_runner._worker_env(provider, CACHE_DIR)
    try:
        if route == "N":
            cmd, stdin = ember_runner.muse_command(ember_runner.DEFAULT_MODEL, prompt_file, scratch,
                                                   ember_runner.DEFAULT_MAX_STEPS)
        else:
            cmd = ember_runner.codex_command(binding["model"], binding["effort"], response,
                                            codex_binding=binding)
            ember_runner.codex_home(worker_env, binding)
            stdin = prompt_file.read_text(encoding="utf-8")
        return ember_runner._run(cmd, cwd=scratch, env=worker_env, input_text=stdin, check=False,
                                 timeout=timeout_seconds)
    finally:
        if worker_env.get("HOME") != os.environ.get("HOME"):
            shutil.rmtree(worker_env["HOME"], ignore_errors=True)


def _diff(scratch: Path, base_sha: str, paths: list[str]) -> str:
    # Intent-to-add shows new files in the diff without staging anything.
    _git(scratch, "add", "--intent-to-add", "--", ".", check=False)
    return _git(scratch, "diff", "--binary", "--no-color", base_sha, "--", *paths).stdout


def _remove_scratch(caller: Path, scratch: Path, linked: bool) -> None:
    if linked:
        _git(caller, "worktree", "remove", "--force", str(scratch), check=False)
        _git(caller, "worktree", "prune", check=False)
    shutil.rmtree(scratch.parent, ignore_errors=True)


def _run_subtask(args: argparse.Namespace) -> int:
    caller = _caller(args.worktree)
    paths = _paths(args.paths)
    prompt = _prompt(args.prompt_file, paths)
    output = _output(args.output)
    timeout_seconds = _timeout(args.timeout_minutes)
    binding = None
    if args.route == "N":
        if args.permit is not None:
            raise Refused("--permit belongs to route X; route N takes no permit")
        if not os.environ.get("META_API_KEY"):
            raise Refused("route N requires META_API_KEY in the environment")
    else:
        binding = _x_binding(args.permit)

    scratch, base_sha, linked = _create_scratch(caller)
    try:
        _carry_changes(caller, scratch)
        prompt_dir = Path(tempfile.mkdtemp(prefix="unit-helper-prompt-"))
        try:
            prompt_file = prompt_dir / "prompt.txt"
            prompt_file.write_text(prompt, encoding="utf-8")
            response = prompt_dir / "response.txt"
            try:
                proc = _run_worker(args.route, scratch, prompt_file, response, timeout_seconds, binding)
            except subprocess.TimeoutExpired as exc:
                raise WorkerFailed(f"the worker timed out after {args.timeout_minutes} minutes") from exc
            if proc.returncode or (args.route == "N" and ember_runner.parse_muse_terminal_reason(proc.stdout)):
                raise WorkerFailed(f"the worker failed (exit {proc.returncode})")
            if args.route == "X":
                message = response.read_text(encoding="utf-8").strip() if response.is_file() else ""
            else:
                message = _muse_final_message(proc.stdout)
            diff = _diff(scratch, base_sha, paths)
        finally:
            shutil.rmtree(prompt_dir, ignore_errors=True)
    finally:
        _remove_scratch(caller, scratch, linked)
    try:
        body = diff if diff.endswith("\n") else (diff or NO_CHANGES) + "\n"
        output.write_text(f"{message or NO_MESSAGE}\n\n{DIFF_TITLE}{', '.join(paths) if paths else 'all'})\n"
                          + body, encoding="utf-8")
    except OSError as exc:
        raise Refused(f"cannot write --output {output}: {exc}") from exc
    return EXIT_DONE


def main(argv: list[str] | None = None) -> int:
    args = _parse(argv)
    try:
        return _run_subtask(args)
    except Refused as exc:
        print(f"unit_helper: refused: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    except WorkerFailed as exc:
        print(f"unit_helper: {exc}", file=sys.stderr)
        return EXIT_WORKER_FAILED
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"unit_helper: the scratch worktree could not be prepared: {exc}", file=sys.stderr)
        return EXIT_WORKER_FAILED


if __name__ == "__main__":
    raise SystemExit(main())
