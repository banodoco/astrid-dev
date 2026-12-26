#!/usr/bin/env python3
"""Run Astrid repository checks, generate views, build skills and run workflow transitions."""
import argparse
import re
from pathlib import Path
import subprocess
import sys

try:
    from otto.checks import list_registry, run_registry
    from otto.ids import LocatedError
except ModuleNotFoundError as exc:
    if exc.name != "otto":
        raise
    raise SystemExit("Otto is not installed for this Python; from the astrid-dev checkout root run: "
                     "bash env/otto-setup.sh") from None


def otto_pin_problem(root=Path(__file__).resolve().parent.parent):
    """A one-line fix when the installed Otto is a git install of another commit than otto.toml pins, else None.

    An older Otto fails on newer otto.toml keys with a misleading "unknown key" error, and sessions then
    route around it with a private venv whose command spelling matches no permission allow rule
    (#2696, 13 Dec 2026). Editable and non-git installs are left alone: they are deliberate."""
    import json
    import tomllib
    from importlib.metadata import PackageNotFoundError, distribution

    try:
        pinned = tomllib.loads((root / "otto.toml").read_text())["otto"]["commit"]
        direct = json.loads(distribution("banodoco-otto").read_text("direct_url.json") or "{}")
    except (OSError, KeyError, ValueError, PackageNotFoundError):
        return None
    installed = (direct.get("vcs_info") or {}).get("commit_id")
    if not installed or (direct.get("dir_info") or {}).get("editable") or installed == pinned:
        return None
    return (f"Otto {installed[:12]} is installed for {sys.executable}, but otto.toml pins {pinned[:12]}; "
            "from the astrid-dev checkout root run: bash env/otto-setup.sh")


_PIN_PROBLEM = otto_pin_problem()
if _PIN_PROBLEM:
    raise SystemExit(_PIN_PROBLEM)

try:
    import checks
except LocatedError as exc:
    # The declaration is loaded while importing the checks. A missing required
    # directory must be a diagnostic even before the check parser exists.
    if __name__ == "__main__" and sys.argv[1:2] == ["check"]:
        print(f"ERROR workspace: {exc}")
        raise SystemExit(1) from None
    raise

ROOT = Path(__file__).resolve().parent.parent

# Command spelling is Dev policy; Otto owns argument validation, guards,
# effects, dry-run handling and receipt rendering.
_TRANSITION_COMMANDS = {
    "plan": {action: f"plan-{action}" for action in ("new", "ready", "claim", "complete", "move")},
    "task": {action: f"task-{action}" for action in ("claim", "close", "accept", "release")},
    "review": {action: f"review-{action}" for action in ("start", "verdict")},
    "manager": {"launch": "plan-claim"},
}
_STAGE_ON_CLEAN_MAIN = frozenset({"task-accept", "task-close", "task-claim", "task-release"})


def _git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=check)


def _is_clean_main_checkout(root: Path) -> bool:
    """True when `root` is a clean Git checkout on `refs/heads/main` with a committed HEAD.

    Controller checkouts stay clean on `main` for `scripts/task_dispatch.py:current()`.
    Staging task-transition record edits onto a local records branch via a temporary
    worktree keeps `main` clean without blocking concurrent dispatcher passes.
    """
    if not root.is_dir():
        return False
    resolved = root.resolve()
    try:
        top = _git(resolved, "rev-parse", "--show-toplevel", check=False)
    except FileNotFoundError:
        return False
    if top.returncode or Path(top.stdout.strip()).resolve() != resolved:
        return False
    head_ref = _git(resolved, "symbolic-ref", "--quiet", "HEAD", check=False)
    if head_ref.returncode or head_ref.stdout.strip() != "refs/heads/main":
        return False
    if _git(resolved, "rev-parse", "--verify", "--quiet", "HEAD", check=False).returncode:
        return False
    status = _git(resolved, "status", "--porcelain", check=False)
    return status.returncode == 0 and not status.stdout.strip()


def _staged_change_paths(worktree: Path) -> list[str]:
    """Paths modified or created inside `worktree`."""
    raw = _git(worktree, "status", "--porcelain", "-z").stdout
    paths: list[str] = []
    entries = raw.split("\0")
    index = 0
    while index < len(entries):
        entry = entries[index]
        index += 1
        if not entry:
            continue
        code = entry[:2]
        path = entry[3:]
        if "R" in code or "C" in code:
            index += 1
        if path:
            paths.append(path)
    return paths


def _projects_prefix(worktree: Path) -> str:
    from workspace import get_workspace

    settings = get_workspace(worktree) if (worktree / "otto.toml").is_file() else get_workspace()
    return settings.relative_path("projects").as_posix().rstrip("/")


def _extract_staged_plan_card(worktree: Path, paths: list[str]) -> tuple[str | None, str | None]:
    plan = None
    card = None
    prefix = re.escape(_projects_prefix(worktree))
    tasks_pattern = re.compile(rf"^{prefix}/(\d+)-[^/]+/tasks\.md$")
    tasks_path = None
    for path in paths:
        match = tasks_pattern.fullmatch(path)
        if match:
            tasks_path = path
            plan = match.group(1)
            break
    if tasks_path:
        diff = _git(worktree, "diff", "--unified=0", "--", tasks_path, check=False).stdout
        for line in diff.splitlines():
            if line.startswith("+") and not line.startswith("+++") and line[1:].lstrip().startswith("|"):
                cell = re.match(r"^\+\s*\|\s*(?:\*\*|`)?([^|\s*`]+)", line)
                if cell:
                    card = cell.group(1)
                    break
    return plan, card


def _sanitize_ref_token(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value)
    cleaned = re.sub(r"\.{2,}", ".", cleaned).strip("-.")
    if cleaned.endswith(".lock"):
        cleaned = cleaned[:-5].strip("-.")
    return cleaned or "record"


def _commit_staged_transition(root: Path, worktree: Path, name: str) -> tuple[str, str] | None:
    """Commit worktree record edits onto a new local `records/...` branch; None if nothing changed."""
    import uuid

    paths = _staged_change_paths(worktree)
    if not paths:
        return None
    action = name.removeprefix("task-")
    plan, card = _extract_staged_plan_card(worktree, paths)
    parts = [part for part in (plan, card, action) if part]
    slug = "-".join(_sanitize_ref_token(part) for part in parts) or action
    branch = f"records/{slug}"
    while _git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False).returncode == 0:
        branch = f"records/{slug}-{uuid.uuid4().hex[:6]}"
    _git(worktree, "switch", "--quiet", "-c", branch)
    _git(worktree, "add", "--", *paths)
    verb = {
        "task-accept": "tick {card} [x] (task accept)",
        "task-close": "tick {card} [x] (task close)",
        "task-claim": "record {card} claim",
        "task-release": "record {card} release",
    }.get(name, f"record {name}")
    if plan and card:
        message = f"records({plan}): {verb.format(card=card)}"
    elif plan:
        message = f"records({plan}): record {name}"
    else:
        message = f"records: {name}"
    commit_args = ["-c", "commit.gpgsign=false"]
    if not _git(worktree, "config", "--get", "user.name", check=False).stdout.strip():
        commit_args.extend(["-c", "user.name=astrid-dev"])
    if not _git(worktree, "config", "--get", "user.email", check=False).stdout.strip():
        commit_args.extend(["-c", "user.email=astrid-dev@banodoco.ai"])
    _git(worktree, *commit_args, "commit", "--quiet", "-m", message)
    commit_sha = _git(worktree, "rev-parse", "HEAD").stdout.strip()
    return branch, commit_sha


def _run_workflow_transition(root, name, arguments):
    import tempfile
    from otto.config import load_workspace
    from otto.transitions import invoke

    target = Path(root)
    stage_on_branch = (
        name in _STAGE_ON_CLEAN_MAIN
        and not any(arg in {"--dry-run", "-h", "--help"} for arg in arguments)
        and _is_clean_main_checkout(target)
    )
    staged = None
    try:
        if stage_on_branch:
            resolved = target.resolve()
            with tempfile.TemporaryDirectory(prefix="astrid-transition-") as tmp:
                worktree = Path(tmp) / "worktree"
                _git(resolved, "worktree", "add", "--quiet", "--detach", str(worktree), "HEAD")
                try:
                    workspace = load_workspace(worktree, validate_registrations=False)
                    receipt = invoke(workspace, name, arguments)
                    if receipt.ok:
                        staged = _commit_staged_transition(resolved, worktree, name)
                finally:
                    _git(resolved, "worktree", "remove", "--force", str(worktree), check=False)
        else:
            workspace = load_workspace(target, validate_registrations=False)
            receipt = invoke(workspace, name, arguments)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    rendered = receipt.render()
    print(rendered, end="")
    if staged is not None:
        branch, commit_sha = staged
        if rendered and not rendered.endswith("\n"):
            print()
        print(f"records branch: {branch} ({commit_sha[:12]}; main checkout left clean)")
        print(f"next: git push origin {branch} && gh pr create --base main --head {branch} --fill")
    return int(not receipt.ok)

def _run_landing_scope(root, arguments):
    from landing_scope import main as landing_scope
    return landing_scope(root, arguments)


def _run_task_ready(root, arguments):
    """Read-only: list a plan's ready, held, waiting and to-check task cards, or its holders."""
    from types import SimpleNamespace
    usage = ("usage: astrid_dev.py task ready <plan> [--held] [--free <n>]\n"
             "       astrid_dev.py task ready [<plan>] --lane <brief> [--held] [--free <n>]")
    if arguments in (["-h"], ["--help"]):
        print(usage)
        print("Read the queue. --held lists holders and replies. --free previews chat admissions.")
        return 0

    from otto.config import load_workspace
    from otto_dev import _dev_task_ready_lines

    options = SimpleNamespace(plan=None, held=False, lane=None, free=None)
    rest = list(arguments)
    try:
        while rest:
            word = rest.pop(0)
            if word == "--held":
                options.held = True
            elif word in ("--lane", "--free") and rest and options.__dict__[word[2:]] is None:
                value = rest.pop(0)
                options.__dict__[word[2:]] = int(value) if word == "--free" else value
            elif not word.startswith("-") and options.plan is None:
                options.plan = word
            else:
                raise ValueError(usage)
        if options.plan is None and options.lane is None:
            raise ValueError(usage)
    except ValueError:
        print(usage, file=sys.stderr)
        return 2
    try:
        workspace = load_workspace(Path(root), validate_registrations=False)
        lines = _dev_task_ready_lines(workspace, options)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


def _run_task_flow(root, arguments, pulse=False):
    """Read-only: throughput per dispatcher lane (writers working, queue depth, starts, accepts), or
    with `pulse`, what happened in the window at release, lane and plan level, with red flags."""
    from types import SimpleNamespace
    usage = (f"usage: astrid_dev.py task {'pulse' if pulse else 'flow'} [--lane <brief>] [--release N] "
             "[--hours N]")
    if arguments in (["-h"], ["--help"]):
        print(usage)
        print("Dispatcher lanes only. Specify --release N for the correct release and capacity.")
        print("Events, distinct cards and flags (default 3h). Use --hours 1 for STATUS." if pulse else
              "Current holders, capacity, queue depth and timings (default 24h).")
        return 0

    from otto.config import load_workspace
    from task_flow import task_flow_lines, task_pulse_lines

    # --release reads that release's lane briefs and account cap; without it, the lowest Draft release.
    options = SimpleNamespace(lane=None, release=None, hours=3 if pulse else 24)
    rest = list(arguments)
    try:
        while rest:
            word = rest.pop(0)
            if word == "--lane" and rest and options.lane is None:
                options.lane = rest.pop(0)
            elif word == "--release" and rest and options.release is None:
                options.release = int(rest.pop(0))
                if options.release < 1:
                    raise ValueError(usage)
            elif word == "--hours" and rest:
                options.hours = int(rest.pop(0))
                if options.hours < 1:
                    raise ValueError(usage)
            else:
                raise ValueError(usage)
    except ValueError:
        print(usage, file=sys.stderr)
        return 2
    try:
        workspace = load_workspace(Path(root), validate_registrations=False)
        lines = (task_pulse_lines if pulse else task_flow_lines)(workspace, options)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


_TASK_REPORTS = {
    "pulse": ("Starts, acceptances and flags in a time window", lambda root, args: _run_task_flow(root, args, pulse=True)),
    "flow": ("Current throughput, writers and spare capacity", _run_task_flow),
    "ready": ("Ready cards, holds and admission preview", _run_task_ready),
    "landing-scope": ("Compare a PR with one card's allowed paths", _run_landing_scope),
}


def main(argv=None, *, root=ROOT, registry=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for group, actions in _TRANSITION_COMMANDS.items():
        reports = _TASK_REPORTS if group == "task" else {}
        description = f"Run a {group} workflow transition"
        if reports:
            description += " or read a task report"
        notes = "\n".join(f"  {name:<15} {detail}" for name, (detail, _) in reports.items())
        workflow = commands.add_parser(group, help=description, formatter_class=argparse.RawDescriptionHelpFormatter,
                                       epilog=f"Read-only reports:\n{notes}" if notes else None)
        workflow.add_argument("action", choices=(*actions, *reports), help="Action to run")
    commands.add_parser("submit", help="Submit a workflow document through Otto")
    commands.add_parser("list", help="List each check's id, trigger and description")
    from project_query import add_arguments as add_project_arguments
    add_project_arguments(commands.add_parser("projects", help="Filter canonical project records and release allocations"))
    lanes = commands.add_parser("lanes", help="List lane targets and declared release assignments")
    lanes.add_argument("--target-release", "--targeted-release", type=int, help="Proposed release number")
    lanes.add_argument("--release", type=int, help="Release declared in the lane brief")
    lanes.add_argument("--json", action="store_true", help="Emit structured lane records")
    commands.add_parser("sync", help="Legacy spelling: regenerate declared Markdown views")
    views_command = commands.add_parser("views", help="Generated Markdown views")
    views_subcommands = views_command.add_subparsers(dest="views_action", required=True)
    views_subcommands.add_parser("generate", help="Regenerate declared Markdown views")

    skills_command = commands.add_parser("skills", help="Build/check/install generated agent skills")
    skills_subcommands = skills_command.add_subparsers(dest="skills_action", required=True)
    skills_subcommands.add_parser("build", help="Generate standard skills from opted-in Markdown")
    skills_subcommands.add_parser("check", help="Validate generated skill package identity and bytes")
    install = skills_subcommands.add_parser("install", help="Build and link owned skill packages")
    install.add_argument("--dry-run", action="store_true",
                         help="Display intended link changes; require existing build")
    install.add_argument("--destination", type=Path, action="append",
                         help="Already existing skills directory; repeat to install into several")

    from agent_tests import add_arguments as add_agent_test_arguments
    add_agent_test_arguments(commands.add_parser("agent-test", help="Agent tests: declared cases for role documents"))
    run_command = commands.add_parser("run", help="Plan run preparation")
    run_subcommands = run_command.add_subparsers(dest="run_action", required=True)
    prepare = run_subcommands.add_parser("prepare", help="Read-only readiness report")
    prepare.add_argument("number", type=int)
    start_check = run_subcommands.add_parser("check-start", help="Validate the selected plan's Run start before launch")
    start_check.add_argument("number", type=int)
    release_command = commands.add_parser("release", help="Release coordination tools")
    release_subcommands = release_command.add_subparsers(dest="release_action", required=True)
    release_subcommands.add_parser("contributions", help="Read outside requests, owners and next actions")
    release_subcommands.add_parser("contribution-request", help="Post a contribution request or preview with --dry-run")
    status = release_subcommands.add_parser("status", help="Reconcile included plan records")
    status.add_argument("number", type=int)
    mode = status.add_mutually_exclusive_group()
    mode.add_argument("--refresh", action="store_true", help="Refresh the draft release's recorded plan status")
    mode.add_argument("--check", action="store_true", help="Check the draft snapshot is current")
    mode.add_argument("--cards", action="store_true",
                      help="List each lane's cards with Otto's verdict, blockers and chokepoints (live GitHub reads)")
    mode.add_argument("--json", action="store_true", help="Print the --cards data as JSON")
    impact = commands.add_parser("impact", help="Describe affected proof in shadow mode (never skip checks)")
    impact.add_argument("--base")
    impact.add_argument("--candidate")
    impact.add_argument("--event", type=Path)
    impact.add_argument("--app-root", type=Path)
    impact.add_argument("--consumer-feed", type=Path)
    impact.add_argument("--full", action="store_true")
    check = commands.add_parser("check", help="Run applicable checks")
    check.add_argument("--base")
    body = check.add_mutually_exclusive_group()
    body.add_argument("--event", type=Path)
    body.add_argument("--body-file", type=Path)
    from sweep_check import add_arguments as add_sweep_check_arguments
    add_sweep_check_arguments(commands.add_parser("sweep-check", help="Prove a sweep fix"))
    argv = sys.argv[1:] if argv is None else list(argv)
    # Parse only the Dev command prefix, leaving the complete argument tail
    # (including flags before positionals and --help) to Otto's parser.
    if argv[:2] == ["release", "contributions"]:
        from release_contributions import main_list
        return main_list(root, argv[2:])
    if argv[:2] == ["release", "contribution-request"]:
        from release_contributions import main_request
        return main_request(root, argv[2:])
    if argv and argv[0] in _TRANSITION_COMMANDS:
        args = parser.parse_args(argv[:2])
        if args.command == "task" and args.action in _TASK_REPORTS:
            _, report = _TASK_REPORTS[args.action]
            return report(root, argv[2:])
        return _run_workflow_transition(root, _TRANSITION_COMMANDS[args.command][args.action], argv[2:])
    if argv and argv[0] == "submit":
        return _run_workflow_transition(root, "submit", argv[1:])
    args = parser.parse_args(argv)
    entries = checks.REGISTRY if registry is None else registry
    if args.command == "impact":
        from ci_selection import run
        return run(root, args)
    if args.command == "sweep-check":
        from sweep_check import run
        return run(args)
    if args.command == "run":
        if args.run_action == "check-start":
            checkout = Path(root).resolve()
            try:
                def git_read(*command):
                    return subprocess.run(["git", *command], cwd=checkout, capture_output=True, timeout=10)

                from workspace import get_workspace, repository_identity
                from run_prepare import github_identity

                settings = get_workspace()
                project_root = settings.relative_path("projects")
                expected = repository_identity()
                if expected is None:
                    print("ERROR run check-start: workspace repository identity unavailable; set ASTRID_DEV_REPOSITORY")
                    return 1
                origin = git_read("remote", "get-url", "origin")
                if origin.returncode:
                    print(f"ERROR run check-start: checkout has no origin for {expected}")
                    return 1
                if github_identity(origin.stdout.decode("utf-8")) != expected:
                    print(f"ERROR run check-start: origin does not match {expected}")
                    return 1
                top = git_read("rev-parse", "--show-toplevel")
                if top.returncode or Path(top.stdout.decode("utf-8").strip()).resolve() != checkout:
                    print("ERROR run check-start: selected checkout is not the Git root")
                    return 1

                pinned = git_read("rev-parse", "--verify", "refs/remotes/origin/main^{commit}")
                if pinned.returncode:
                    print("ERROR run check-start: cannot resolve fetched origin/main; fetch the Run start first")
                    return 1
                revision = pinned.stdout.decode("ascii").strip()
                tree = git_read("ls-tree", "-r", "--name-only", revision, "--", project_root.as_posix())
                if tree.returncode:
                    print(f"ERROR run check-start: cannot read {project_root.as_posix()} from fetched origin/main")
                    return 1
                folders = set()
                for item in tree.stdout.decode("utf-8").splitlines():
                    path = Path(item)
                    if not path.is_relative_to(project_root):
                        continue
                    parts = path.relative_to(project_root).parts
                    if len(parts) < 2:
                        continue
                    # Count malformed numeric lookalikes as well, so they cannot
                    # hide an ambiguity. Validate the selected component below.
                    number = parts[0].split("-", 1)[0]
                    if number.isdecimal() and int(number) == args.number:
                        folders.add(parts[0])
                matches = sorted(folders)
                if not matches:
                    print(f"ERROR run check-start: no plan folder found for {args.number:02d} in fetched origin/main")
                    return 1
                if len(matches) != 1:
                    names = ", ".join(matches)
                    print(f"ERROR run check-start: expected exactly one plan for {args.number:02d} in fetched origin/main, found {len(matches)}: {names}")
                    return 1
                folder_name = matches[0]
                relative_folder = project_root / folder_name
                if not re.fullmatch(settings.id_pattern("project", component=True), folder_name):
                    print(f"ERROR run check-start: invalid plan folder {relative_folder.as_posix()}; use <PP>-<lowercase-slug>")
                    return 1
                plans = checkout / project_root
                if plans.is_symlink() or not plans.is_dir() or plans.resolve() != plans:
                    print(f"ERROR run check-start: {project_root.as_posix()}/ must be a normal directory inside the checkout")
                    return 1
                folder = plans / folder_name
                if folder.is_symlink() or not folder.is_dir() or folder.resolve().parent != plans:
                    print(f"ERROR run check-start: plan folder {relative_folder.as_posix()} must be a normal directory inside {project_root.as_posix()}/")
                    return 1
                relative_plan = (relative_folder / "plan.md").as_posix()
                relative_inputs = (relative_folder / "inputs.md").as_posix()
                contents = {}
                relative_tasks = (relative_folder / "tasks.md").as_posix()
                for relative in (relative_plan, relative_inputs, relative_tasks):
                    entry = git_read("ls-tree", revision, "--", relative)
                    entry_text = entry.stdout.decode("utf-8").strip() if not entry.returncode else ""
                    if not entry_text:
                        print(f"ERROR run check-start: {relative} is missing from fetched origin/main")
                        return 1
                    mode = entry_text.split(None, 1)[0] if entry_text else ""
                    if mode not in {"100644", "100755"}:
                        print(f"ERROR run check-start: {relative} must be a regular file in fetched origin/main")
                        return 1
                    result = git_read("cat-file", "blob", f"{revision}:{relative}")
                    if result.returncode:
                        print(f"ERROR run check-start: {relative} is missing from fetched origin/main")
                        return 1
                    selected_file = checkout / relative
                    if (selected_file.is_symlink() or not selected_file.is_file()
                            or selected_file.resolve().parent != folder.resolve()):
                        print(f"ERROR run check-start: {relative} must be a normal file in the selected plan folder")
                        return 1
                    contents[relative] = result.stdout
                    if selected_file.read_bytes() != result.stdout:
                        print(f"ERROR run check-start: {relative} differs from fetched origin/main; fetch and merge the selected plan first")
                        return 1
                text = contents[relative_inputs].decode("utf-8")
                def load_pinned_lane(target):
                    result = git_read("cat-file", "blob", f"{revision}:{target}")
                    return result.stdout.decode("utf-8") if result.returncode == 0 else None

                errors = checks.run_start_record_errors(checkout, relative_inputs, text,
                                                        require_authorized=True, lane_brief_loader=load_pinned_lane)
            except (ValueError, OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
                print(f"ERROR run check-start: cannot read selected records from fetched origin/main: {exc}")
                return 1
            for error in errors:
                print(f"ERROR run check-start {relative_inputs}: {error}")
            if not errors:
                print(f"Selected Run start structure passes: {relative_inputs}")
            return int(bool(errors))
        from run_prepare import run
        return run(Path(root), args.number)
    if args.command == "lanes":
        from lane_query import run
        return run(Path(root), args)
    if args.command == "projects":
        from project_query import run
        try:
            return run(Path(root), args)
        except (ValueError, OSError) as exc:
            print(f"ERROR projects: {exc}")
            return 1
    if args.command == "agent-test":
        from agent_tests import run as run_agent_tests
        return run_agent_tests(Path(root), args)
    if args.command == "release":
        from release_status import run
        try:
            return run(Path(root), args.number, refresh=args.refresh, check=args.check,
                       cards=args.cards, as_json=args.json)
        except (ValueError, OSError) as exc:
            print(f"ERROR release status: {exc}")
            return 1
    if args.command in ("sync", "views"):
        import views
        try:
            changed = views.sync(Path(root))
        except (ValueError, OSError) as exc:
            print(f"ERROR {'sync' if args.command == 'sync' else 'views generate'}: {exc}")
            return 1
        for target in changed:
            print(f"Updated {target}")
        if not changed:
            print("Views are current")
        return 0
    if args.command == "skills":
        from skill_builder import build_packages, check_packages
        try:
            if args.skills_action == "build":
                changed = build_packages(Path(root))
                for item in changed:
                    print(item)
                if not changed:
                    print("Skill packages are current")
                return 0
            if args.skills_action == "check":
                problems = check_packages(Path(root))
                for item in problems:
                    print(f"ERROR skills check: {item}")
                if not problems:
                    print("Skill packages match their Markdown sources")
                return int(bool(problems))
            from skill_installer import install_packages
            if args.dry_run:
                problems = check_packages(Path(root))
                if problems:
                    raise ValueError("build skills first for a dry run: " + "; ".join(problems))
            else:
                built = build_packages(Path(root))
                for item in built:
                    print(item)
            linked = install_packages(Path(root), args.destination, dry_run=args.dry_run)
            for item in linked:
                print(item)
            if not linked:
                print("No skill links changed")
            return 0
        except (ValueError, OSError, UnicodeError) as exc:
            print(f"ERROR skills {args.skills_action}: {exc}")
            return 1
    if args.command == "list":
        return list_registry(entries)
    if bool(args.base) != bool(args.event or args.body_file):
        parser.error("--base and one of --event or --body-file must be supplied together")
    context = checks.Context(Path(root), args.base, args.event, args.body_file)
    if not args.base and not checks._ledger_git_root(Path(root)):
        print("WARNING ledger: Git history unavailable; Resolved by reversal protection is unavailable", file=sys.stderr)
    return run_registry(context, entries, ordered=True)


if __name__ == "__main__":
    raise SystemExit(main())
