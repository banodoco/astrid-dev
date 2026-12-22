#!/usr/bin/env python3
"""Run one bounded sub-task on a helper model and return its diff for the caller to judge.

An Opus unit is the judge, not the typist (owner, 14 Dec 2026): it sends implementation, search,
test runs and mechanical edits here and applies what is right from the returned diff. Route N runs
Muse Ember 1.1 (`muse exec`) for routine work; route X runs GLM-5.4 on Modal (`codex exec`) for hard
work. Each runs exactly as `scripts/ember_runner.py` runs it, through that module's own functions:
`META_API_KEY` by stdin only, the GLM key by environment name only, and a bound Codex worker with the
`CODEX_COMMAND_ENV` include-only environment and a private `CODEX_HOME`.

One call:

1. refuses bad arguments, paths, keys, config or a missing worker command before anything runs;
2. adds a detached scratch worktree at the caller worktree's HEAD and carries over its uncommitted
   changes (tracked edits as a binary patch, untracked files copied; ignored files stay behind);
3. runs the worker once there, under a fresh HOME, within `--timeout-minutes`;
4. writes the worker's unified diff against that starting state (limited to `--paths` when given)
   and its final message to `--output`: the route and model, then `## Message`, then `## Diff`;
5. removes the scratch worktree.

The caller's worktree is never written to. The helper never commits, pushes, posts or retries, and
no key value enters an argument, the output or any file it writes.

Exit codes: 0 done; 2 refused (nothing ran); 3 the worker failed or timed out (`--output` stays
unwritten).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ember_runner as runner  # noqa: E402
import glm_runner as modal  # noqa: E402

ROUTES = ("N", "X")
TIMEOUT_MINUTES = (10, 120)
DEFAULT_TIMEOUT_MINUTES = 45
EXIT_DONE, EXIT_REFUSED, EXIT_FAILED = 0, 2, 3
# Route X's binding: GLM on Modal, as the catalog the Codex installer publishes defines it.
GLM = modal.route_spec("glm")
GLM_EFFORT = "high"
MODELS = {"N": runner.DEFAULT_MODEL, "X": GLM.model["id"]}
KEYS = {"N": "META_API_KEY", "X": modal.KEY_ENV}


class Refused(Exception):
    """Bad arguments, paths, key, config or worker command: nothing ran."""


class WorkerFailed(Exception):
    """The worker ran and failed, timed out, or could not be reported safely."""


@dataclass(frozen=True)
class Task:
    route: str
    caller: Path
    prompt_file: Path
    output: Path
    paths: tuple[str, ...]
    timeout_minutes: int

    @property
    def provider(self) -> str:
        return "muse" if self.route == "N" else "codex"


def git(*args: str, cwd: Path | None = None, env: dict[str, str] | None = None,
        input: bytes | None = None) -> bytes:
    """`git args` in `cwd`, as stdout bytes. No optional index lock is taken, so reading the caller's
    worktree leaves its index as it is."""
    result = subprocess.run(["git", *args], cwd=cwd, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", **(env or {})},
                            input=input, capture_output=True)
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, ["git", *args], result.stdout, result.stderr)
    return result.stdout


def parse_paths(value: str | None) -> tuple[str, ...]:
    """`--paths` as repository-relative paths, without duplicates; anything else is refused."""
    paths: list[str] = []
    for raw in value.split(",") if value is not None else ():
        text = raw.strip()
        path = PurePosixPath(text)
        if (not text or path.is_absolute() or not path.parts
                or {"..", ".", ".git"}.intersection(path.parts)):
            raise Refused(f"--paths entries must be repository-relative paths, not {raw!r}")
        if str(path) not in paths:
            paths.append(str(path))
    return tuple(paths)


def glm_binding(directory: Path) -> dict:
    """Route X's Codex binding: a private config.toml in `directory` that names the GLM key and holds
    none, as the Codex unit runner's config does. `check_codex_config` has accepted it."""
    config = directory / "config.toml"
    config.write_text('model_provider = "modal-glm"\n\n[model_providers.modal-glm]\n'
                      'name = "GLM-5.4 on Modal"\n'
                      f'base_url = "{GLM.config["baseUrl"]}"\n'
                      f'env_key = "{modal.KEY_ENV}"\n'
                      'wire_api = "responses"\n', encoding="utf-8")
    config.chmod(0o600)
    try:
        runner.check_codex_config(str(config), modal.KEY_ENV)
    except ValueError as exc:
        raise Refused(f"route X: {exc}") from None
    return dict(config=str(config), key_env=modal.KEY_ENV)


def caller_state(caller: Path) -> tuple[str, bytes, list[str]]:
    """The caller worktree's HEAD, its uncommitted changes as a binary patch against that commit, and
    its untracked files (ignored files excluded)."""
    try:
        head = git("rev-parse", "--verify", "HEAD", cwd=caller).decode().strip()
    except subprocess.CalledProcessError:
        raise Refused(f"--worktree has no commit: {caller}") from None
    if git("ls-files", "--unmerged", "-z", cwd=caller):
        raise Refused(f"--worktree has unmerged paths; resolve them first: {caller}")
    patch = git("diff", "--binary", "--no-renames", "--no-ext-diff", "--no-textconv", "--no-color",
                "--src-prefix=a/", "--dst-prefix=b/", head, cwd=caller)
    untracked = [os.fsdecode(name) for name in
                 git("ls-files", "--others", "--exclude-standard", "-z", cwd=caller).split(b"\0") if name]
    return head, patch, untracked


def carry_changes(caller: Path, scratch: Path, patch: bytes, untracked: list[str]) -> None:
    """Bring the caller's uncommitted changes into the scratch worktree without touching the caller."""
    if patch:
        git("apply", "--binary", "--whitespace=nowarn", "-", cwd=scratch, input=patch)
    for name in untracked:
        source = caller / name
        if source.is_dir() and not source.is_symlink():
            continue  # a nested repository
        target = scratch / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(os.readlink(source))
        else:
            shutil.copy2(source, target)


def private_objects(caller: Path, work: Path) -> dict[str, str]:
    """The environment of the snapshot commands: the objects they write go to a directory of the
    helper's, with the caller's objects as read-only alternates behind it, so a snapshot adds no
    object to the caller's repository."""
    directory = work / "objects"
    directory.mkdir()
    alternates = git("rev-parse", "--path-format=absolute", "--git-path", "objects",
                     cwd=caller).decode().strip()
    return {"GIT_OBJECT_DIRECTORY": str(directory), "GIT_ALTERNATE_OBJECT_DIRECTORIES": alternates}


def tree(scratch: Path, objects: dict[str, str], index: Path) -> str:
    """The scratch worktree as a tree, tracked and untracked files alike, read through a scratch index
    that leaves the worktree's own index alone."""
    env = {**objects, "GIT_INDEX_FILE": str(index)}
    git("read-tree", "HEAD", cwd=scratch, env=env)
    git("add", "-A", "--", ".", cwd=scratch, env=env)
    return git("write-tree", cwd=scratch, env=env).decode().strip()


def worker_diff(scratch: Path, objects: dict[str, str], before: str, after: str,
                paths: tuple[str, ...]) -> str:
    """The worker's unified diff, from the state it started on to the state it left, as `git diff-tree`
    gives it for two trees; limited to `paths`."""
    args = ["--literal-pathspecs", "diff-tree", "-p", "--binary", "--no-commit-id", "--no-renames",
            "--no-ext-diff", "--no-textconv", "--no-color", before, after, *(("--", *paths) if paths else ())]
    return git(*args, cwd=scratch, env=objects).decode("utf-8", "replace")


def muse_message(stdout: str) -> str:
    """The final message of a `muse exec --json` run: its terminal event's text, else its output."""
    final, deltas = None, []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = event.get("payload") or {}
        kind = str(event.get("payload_type", ""))
        if kind == "run.output.delta" and isinstance(payload.get("text"), str):
            deltas.append(payload["text"])
        elif kind.startswith("run.terminal.") and isinstance(payload.get("text"), str):
            final = payload["text"]
    return final if final is not None else "".join(deltas)


def prepare(args: argparse.Namespace, work: Path) -> tuple[Task, dict | None, tuple[str, bytes, list[str]]]:
    """Check everything that can be checked before anything runs. `work` is the helper's own directory."""
    caller = args.worktree
    if not caller.is_dir():
        raise Refused(f"--worktree is not a directory: {caller}")
    try:
        top = Path(git("rev-parse", "--show-toplevel", cwd=caller).decode().strip())
    except subprocess.CalledProcessError:
        raise Refused(f"--worktree is not a git worktree: {caller}") from None
    if top != caller.resolve():
        raise Refused(f"--worktree must be the top of the worktree, not a folder inside it: {caller}")
    if not args.prompt_file.is_file():
        raise Refused(f"--prompt-file is not a file: {args.prompt_file}")
    output = args.output.resolve()
    if output.is_relative_to(top):
        raise Refused(f"--output must be outside the caller worktree, which the helper never writes to: {output}")
    if not output.parent.is_dir():
        raise Refused(f"--output names a folder that does not exist: {output.parent}")
    if not TIMEOUT_MINUTES[0] <= args.timeout_minutes <= TIMEOUT_MINUTES[1]:
        raise Refused(f"--timeout-minutes must be a whole number from {TIMEOUT_MINUTES[0]} to {TIMEOUT_MINUTES[1]}")
    if not os.environ.get(KEYS[args.route]):
        raise Refused(f"{KEYS[args.route]} is not set for route {args.route}; nothing was run")
    if not shutil.which("muse" if args.route == "N" else "codex"):
        raise Refused(f"{'muse' if args.route == 'N' else 'codex'} is not on PATH for route {args.route}; nothing was run")
    binding = glm_binding(work) if args.route == "X" else None
    state = caller_state(top)
    task = Task(args.route, top, args.prompt_file.resolve(), output, parse_paths(args.paths), args.timeout_minutes)
    return task, binding, state


def execute(task: Task, binding: dict | None, state: tuple[str, bytes, list[str]], work: Path) -> int:
    """Run the worker once in the scratch worktree under `work` and write `--output`."""
    head, patch, untracked = state
    model = MODELS[task.route]
    scratch = work / "worktree"
    created = False
    try:
        # No hook runs for the scratch worktree: it exists only for the worker.
        git("-c", "core.hooksPath=/dev/null", "worktree", "add", "--detach", str(scratch), head, cwd=task.caller)
        created = True
        objects = private_objects(task.caller, work)
        carry_changes(task.caller, scratch, patch, untracked)
        before = tree(scratch, objects, work / "before.index")
        response = work / "last-message.txt"
        cmd, stdin = runner.worker_command(
            task.provider, model, task.prompt_file, response, scratch, effort=GLM_EFFORT, codex_binding=binding)
        try:
            proc = runner.run_worker(cmd, stdin, scratch, provider=task.provider,
                                     cache_dir=runner.DEFAULT_CACHE_DIR, timeout_seconds=task.timeout_minutes * 60,
                                     codex_binding=binding)
        except subprocess.TimeoutExpired:
            raise WorkerFailed(f"{cmd[0]} timed out after {task.timeout_minutes} minutes") from None
        if proc.returncode or (task.provider == "muse" and runner.parse_muse_terminal_reason(proc.stdout)):
            raise WorkerFailed(f"{cmd[0]} exited {proc.returncode}")
        message = response.read_text(encoding="utf-8") if response.is_file() else muse_message(proc.stdout)
        diff = worker_diff(scratch, objects, before, tree(scratch, objects, work / "after.index"), task.paths)
        text = (f"unit-helper: route {task.route} on {model}\n"
                f"base: {head} plus the caller's uncommitted changes\n"
                f"paths: {', '.join(task.paths) if task.paths else 'every changed path'}\n"
                "\n## Message\n\n" + (message.strip("\n") or "(none)")
                + "\n\n## Diff\n\n" + (diff or "(no changes)\n"))
        if os.environ[KEYS[task.route]] in text:
            raise WorkerFailed(f"{cmd[0]} output the route's key; nothing was written")
        task.output.write_text(text, encoding="utf-8")
        print(f"unit_helper: done: route {task.route} on {model}, {diff.count('diff --git')} files changed, "
              f"output {task.output}")
        return EXIT_DONE
    finally:
        if created:
            remove_scratch(task.caller, scratch)


def remove_scratch(caller: Path, scratch: Path) -> None:
    """Remove the scratch worktree and its registration. When git cannot, delete its folder and say so:
    the helper never runs `git worktree prune` on the caller's repository."""
    result = subprocess.run(["git", "-C", str(caller), "worktree", "remove", "--force", "--force", str(scratch)],
                            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}, capture_output=True)
    if result.returncode:
        shutil.rmtree(scratch, ignore_errors=True)
        left = "its folder" if scratch.exists() else "its registration"
        print(f"unit_helper: could not remove the scratch worktree {scratch} ({left} remains)", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="unit_helper.py", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="Run one bounded sub-task on a helper model and return its diff")
    run.add_argument("--route", required=True, choices=ROUTES, help="N: Muse Ember 1.1; X: GLM-5.4 on Modal")
    run.add_argument("--worktree", required=True, type=Path, help="the caller's worktree, its top level")
    run.add_argument("--prompt-file", required=True, type=Path, help="the sub-task, as text for the worker")
    run.add_argument("--output", required=True, type=Path,
                     help="where the diff and the final message go; outside the caller worktree")
    run.add_argument("--paths", help="comma-separated repository-relative paths the diff is limited to")
    run.add_argument("--timeout-minutes", type=int, default=DEFAULT_TIMEOUT_MINUTES,
                     help=f"a whole number from {TIMEOUT_MINUTES[0]} to {TIMEOUT_MINUTES[1]} (default "
                          f"{DEFAULT_TIMEOUT_MINUTES})")
    args = parser.parse_args(argv)
    work = Path(tempfile.mkdtemp(prefix="unit-helper-"))
    try:
        task, binding, state = prepare(args, work)
        return execute(task, binding, state, work)
    except Refused as exc:  # raised only before anything ran
        print(f"unit_helper: refused: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    except WorkerFailed as exc:
        print(f"unit_helper: worker failed: {exc}", file=sys.stderr)
        return EXIT_FAILED
    except subprocess.CalledProcessError as exc:
        tail = (exc.stderr or b"").decode("utf-8", "replace").strip().splitlines()[-1:] or [""]
        print(f"unit_helper: failed: {' '.join(exc.cmd)} exited {exc.returncode}: {tail[0]}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
