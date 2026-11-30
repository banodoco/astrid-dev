"""Prove a sweep check against its base and compare narrow tests with release."""
import ast
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

CONFIG = Path(__file__).with_name("sweep_check.toml")


def add_arguments(parser):
    parser.add_argument("--repo", required=True)
    parser.add_argument("--worktree", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--check", action="append", required=True)
    parser.add_argument("--keep", choices=("yes", "no"), required=True)
    parser.add_argument("--runtime-for-worktree", type=Path)
    parser.add_argument("--runtime-for-release", type=Path)
    parser.add_argument("--out", type=Path)


def command(args, cwd, env=None):
    return subprocess.run(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT)


def git(checkout, *args):
    result = command(["git", *args], checkout)
    if result.returncode:
        raise ValueError(f"git {' '.join(args)}: {result.stdout.strip()}")
    return result.stdout


def mapped_tests(checkout, changed, settings):
    tests = set(settings.get("boundary", []))
    mapping = settings["mapping"]
    for name in changed:
        path = Path(name)
        if mapping == "python" and name.startswith("astrid/") and path.suffix == ".py":
            tests.update(str(p.relative_to(checkout)) for p in (checkout / "tests").glob(f"**/test_{path.stem}*.py"))
            module = name[:-3].replace("/", ".")
            parent, _, leaf = module.rpartition(".")
            pattern = re.compile(rf"\b(?:import\s+{re.escape(module)}\b|from\s+{re.escape(module)}\b|from\s+{re.escape(parent)}\s+import\s+[^\n]*\b{re.escape(leaf)}\b)")
            for test in (checkout / "tests").glob("**/test_*.py"):
                if pattern.search(test.read_text(encoding="utf-8")):
                    tests.add(str(test.relative_to(checkout)))
        elif mapping == "typescript" and name.startswith("src/") and path.suffix in (".ts", ".tsx"):
            for pattern in (f"{path.stem}.test.ts", f"{path.stem}.test.tsx", f"{path.stem}.*.test.tsx"):
                tests.update(str(p.relative_to(checkout)) for p in (checkout / path.parent).glob(pattern))
        elif mapping == "scripts" and name.startswith("scripts/") and path.suffix == ".py":
            test = checkout / "scripts" / f"test_{path.stem.removeprefix('test_')}.py"
            if test.is_file():
                tests.add(str(test.relative_to(checkout)))
    if settings.get("typecheck") and (checkout / "tsconfig.json").is_file():
        tests.add("<typecheck>")
    if mapping == "scripts":
        tests.add("<docs>")
    return sorted(tests)


def changed_definitions(checkout, changed):
    definitions = set()
    for name in changed:
        path = checkout / name
        if path.suffix != ".py" or not path.is_file():
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                definitions.add(node.name)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                definitions.add(node.id)
    return definitions


def explained_collection(output, definitions):
    if "ERROR collecting" not in output or "ERROR at setup" in output:
        return None
    lines = re.findall(r"^E\s+(ImportError|NameError|AttributeError): (.+)$", output, re.MULTILINE)
    # Every reported exception must be explained; unrelated collection errors are gaps.
    all_errors = re.findall(r"^E\s+(\w+(?:Error|Exception)): (.+)$", output, re.MULTILINE)
    if not lines or len(lines) != len(all_errors):
        return None
    for kind, message in lines:
        match = re.search(r"(?:cannot import name |name |has no attribute )['\"]([^'\"]+)['\"]", message)
        if not match or match.group(1) not in definitions:
            return None
    return "; ".join(f"{kind}: {message}" for kind, message in lines)


def run_test(checkout, test, settings, runtime, definitions=None):
    env = os.environ.copy()
    env.update({k: v.format(checkout=checkout, runtime=runtime or "") for k, v in settings.get("env", {}).items()})
    runner = settings["runner"]
    if test == "<typecheck>":
        args = ["npx", "tsc", "--noEmit", "-p", "."]
    elif test == "<docs>":
        args = ["python3", "-c", 'import sys; from otto.cli import main; sys.exit(main(["check"]))']
    elif runner == "pytest" or runner == "astrid-dev":
        args = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", test]
    else:
        args = ["npx", "vitest", "run", test]
    result = command(args, checkout, env)
    if definitions is not None:
        explanation = explained_collection(result.stdout, definitions)
        if explanation:
            return f"red (collection: {explanation})"
    # pytest distinguishes failed tests (1) from collection/infrastructure errors (>1).
    if result.returncode not in (0, 1):
        raise ValueError(f"{test} could not run in {checkout} (exit {result.returncode}):\n{result.stdout[-3000:]}")
    if runner == "pytest" and ("ERROR collecting" in result.stdout or "ERROR at setup" in result.stdout):
        raise ValueError(f"{test} has collection or setup errors in {checkout}:\n{result.stdout[-3000:]}")
    return result.returncode == 0


def run(args):
    rows = []
    reasons = []
    preexisting = []
    proof_rows = []
    try:
        settings = tomllib.loads(CONFIG.read_text(encoding="utf-8"))[args.repo]
        branch, release = args.worktree.resolve(), args.release.resolve()
        runtime_branch = args.runtime_for_worktree.resolve() if args.runtime_for_worktree else None
        runtime_release = args.runtime_for_release.resolve() if args.runtime_for_release else None
        if args.repo == "astrid-agent" and (not runtime_branch or not runtime_release):
            raise ValueError("astrid-agent requires both runtime checkout options")
        changed = git(branch, "diff", "--name-only", f"{args.base}...HEAD").splitlines()
        with tempfile.TemporaryDirectory(prefix="sweep-check-") as tmp:
            base = Path(tmp) / "base"
            try:
                git(branch, "worktree", "add", "--detach", str(base), args.base)
                for check in args.check:
                    name = check.split("::", 1)[0]
                    source = (branch / name).resolve()
                    if not source.is_relative_to(branch) or not source.is_file():
                        raise ValueError(f"check must name a test file in the worktree: {check}")
                    target = base / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                definitions = changed_definitions(branch, changed)
                red = [run_test(base, check, settings, runtime_branch, definitions) for check in args.check]
                rows.append(("Check on base", ", ".join(x if isinstance(x, str) else "pass" if x else "fail" for x in red)))
                if any(x is True for x in red):
                    reasons.append("check passed on base")
            finally:
                if base.exists():
                    git(branch, "worktree", "remove", "--force", str(base))
        green = [run_test(branch, check, settings, runtime_branch) for check in args.check]
        rows.append(("Check on branch", ", ".join("pass" if x else "fail" for x in green)))
        if not all(green):
            reasons.append("check failed on branch")
        for check, base_result, branch_result in zip(args.check, red, green):
            base_label = base_result if isinstance(base_result, str) else "pass" if base_result else "fail"
            proof_rows.append(("Proof", f"{check}: base {base_label}; branch {'pass' if branch_result else 'fail'}"))
        if args.keep == "no" and not reasons:
            deleted = []
            for name in dict.fromkeys(check.split("::", 1)[0] for check in args.check):
                path = branch / name
                is_test = path.name.startswith("test_") or ".test." in path.name or ".spec." in path.name
                exists_at_base = bool(git(branch, "ls-tree", "--name-only", args.base, "--", name).strip())
                if name in changed and not exists_at_base and is_test:
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    path.unlink()
                    deleted.append(f"{name} (sha256 {digest})")
            proof_rows.append(("Proof files", ", ".join(deleted) + "; deletion left uncommitted for the worker" if deleted else "nothing to delete; no new branch test files named by --check"))
        elif args.keep == "yes":
            proof_rows.append(("Proof files", "kept"))
        tests = mapped_tests(branch, changed, settings)
        branch_results, release_results = {}, {}
        for test in tests:
            branch_results[test] = run_test(branch, test, settings, runtime_branch)
            release_results[test] = (run_test(release, test, settings, runtime_release)
                                     if test.startswith("<") or (release / test).is_file() else None)
        regressions = [t for t in tests if not branch_results[t] and release_results[t] is not False]
        preexisting = [t for t in tests if not branch_results[t] and release_results[t] is False]
        for label, results in (("Narrow on branch", branch_results), ("Narrow on release", release_results)):
            passed = sum(value is True for value in results.values())
            failed = sum(value is False for value in results.values())
            absent = sum(value is None for value in results.values())
            rows.append((label, f"{passed} passed, {failed} failed" + (f", {absent} absent" if absent else "")))
        rows.append(("Regressions", ", ".join(regressions) or "0"))
        if regressions:
            reasons.append("regressions found")
    except (OSError, ValueError, KeyError, UnicodeError) as exc:
        reasons.append(str(exc).replace("\n", " "))
    labels = ("Check on base", "Check on branch", "Narrow on branch", "Narrow on release", "Regressions")
    found = dict(rows)
    rows = [(label, found.get(label, "not completed")) for label in labels]
    rows.extend(proof_rows)
    rows.append(("Pre-existing failures", ", ".join(preexisting) or ("not assessed" if reasons and "Regressions" not in found else "0")))
    output = "| Result | Value |\n| --- | --- |\n" + "".join(f"| {k} | {v.replace('|', chr(47))} |\n" for k, v in rows)
    output += "VERDICT: " + ("not ready: " + "; ".join(reasons) if reasons else "ready") + "\n"
    print(output, end="")
    if args.out:
        args.out.write_text(output, encoding="utf-8")
    return int(bool(reasons))
