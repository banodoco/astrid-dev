"""Rebase only the proved delta. Keep worker tests out of held-out checks."""

import hashlib
from pathlib import Path
import json
import shutil
import subprocess
import tempfile

from . import checks
from .snapshots import CASES, repo


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def reference(cache, task, base):
    """Return file bytes. Never expose this mapping to an author."""
    meta = CASES[task]

    def git(*args):
        return subprocess.check_output(["git", "-C", repo(cache, task), *args])

    ref = meta["reference"]
    if task == "CS-16.1":
        paths = [".github/focused-proof.py", "docs/focused-proof.md"]
    else:
        parent = meta.get("proof_parent", meta["base"])
        paths = git("diff", "--name-only", parent, ref).decode().splitlines()
        for name in paths:
            original = base / name
            if git("ls-tree", parent, "--", name):
                if original.read_bytes() != git("show", parent + ":" + name):
                    raise ValueError(f"{task} cannot rebase {name}")
            elif original.exists():
                raise ValueError(f"{task} unexpected launch file {name}")
    return {f: git("show", ref + ":" + f) for f in paths}


def files(source):
    result = {}
    for path in source.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError("Unexpected link or special file")
        if path.is_file():
            with path.open("rb") as stream:
                result[path.relative_to(source).as_posix()] = (
                    hashlib.file_digest(stream, "sha256").hexdigest(),
                    path.stat().st_mode & 0o111,
                )
    return result


def changes(original, source):
    current = files(source)
    return sorted(
        f for f in original.keys() | current.keys() if current.get(f) != original.get(f)
    )


def assay(task, source, out, env, *, overlay=None, extra=(), timeout=720):
    """Checks run on throwaway copies so tests can never change a worker tree."""
    out.mkdir()
    with tempfile.TemporaryDirectory(dir="/private/var/tmp") as tmp:
        dst = Path(tmp) / "source"
        logs = Path(tmp) / "logs"
        logs.mkdir()
        shutil.copytree(source, dst)
        for name, data in (overlay or {}).items():
            (dst / name).parent.mkdir(parents=True, exist_ok=True)
            (dst / name).write_bytes(data)
        result = checks.check(task, dst, logs, env, overlay is not None, timeout, extra)
        for path in logs.glob("*.log"):
            if path.is_file() and not path.is_symlink():
                shutil.copyfile(path, out / path.name)
        if result["rc"] == 124:
            raise TimeoutError(f"Check timed out in {out}")
        if (logs / "setup.log").exists() or result["rc"] in (125, 126, 127):
            raise RuntimeError(f"Check setup or timeout for {task}. Inspect {out}")
    save(out / "result.json", result)
    return result


def controls(task, base, out, env, delta):
    oracle = {k: v for k, v in delta.items() if k.startswith("tests/")}
    blank = assay(task, base, out / "blank", env, overlay=oracle)
    accepted = assay(task, base, out / "reference", env, overlay=delta)
    if accepted["rc"] or not accepted["cases"] or blank["rc"] == 0:
        raise RuntimeError(f"{task}: controls did not discriminate. Check {out}")
    return accepted


def heldout(task, base, patch, out, env, delta, expected):
    # Rebuild from clean files. Ignore even newly submitted tests and conftests.
    with tempfile.TemporaryDirectory(dir=base.parent) as tmp:
        src = Path(tmp) / "after"
        shutil.copytree(base, src)
        if patch.stat().st_size:
            subprocess.run(
                ["git", "apply", "--no-index", "-p2", patch], cwd=src, check=True
            )
        if (src / "tests").exists():
            shutil.rmtree(src / "tests")
        shutil.copytree(base / "tests", src / "tests")
        oracle = {k: v for k, v in delta.items() if k.startswith("tests/")}
        result = assay(task, src, out, env, overlay=oracle)
        result["matches_reference"] = (
            not result["rc"] and result["cases"] == expected["cases"]
        )
        save(out / "result.json", result)
        return result
