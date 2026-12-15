"""Fetch pinned inputs into a private cache and export verified, history-free trees."""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile


CASES = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))


def repo(cache: Path, task: str) -> Path:
    return cache / CASES[task]["repo"]


def digest(root: Path) -> str:
    """Hash relative names, kinds, link targets, executable bits and file contents."""
    if not root.is_dir() or root.is_symlink():
        raise ValueError(f"Expected a real directory at {root}")
    result = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            kind, value = "link", os.readlink(path)
        elif path.is_dir():
            kind, value = "dir", ""
        elif path.is_file():
            kind = "exe" if path.stat().st_mode & 0o111 else "file"
            with path.open("rb") as stream:
                value = hashlib.file_digest(stream, "sha256").hexdigest()
        else:
            raise ValueError(f"Unsupported snapshot entry {name}")
        line = json.dumps([name, kind, value], separators=(",", ":"))
        result.update((line + "\n").encode())
    return result.hexdigest()


def _git(directory: Path, *args: str, **kwargs) -> bytes:
    return subprocess.check_output(["git", "-C", directory, *args], **kwargs)


def _fetch(directory: Path, commits: set[str]) -> None:
    if not directory.exists():
        subprocess.run(["git", "init", "--bare", "--quiet", directory], check=True)
    if _git(directory, "rev-parse", "--is-bare-repository").strip() != b"true":
        raise ValueError(f"Expected a bare Git cache at {directory}")
    missing = []
    for commit in sorted(commits):
        if not re.fullmatch("[0-9a-f]{40}", commit):
            raise ValueError(f"Invalid commit ID {commit}")
        check = subprocess.run(
            ["git", "-C", directory, "cat-file", "-e", commit + "^{commit}"],
            stderr=subprocess.DEVNULL,
        )
        if check.returncode:
            missing.append(f"{commit}:refs/heads/snapshots/{commit}")
    if missing:
        url = f"https://github.com/banodoco/astrid-{directory.stem}.git"
        _git(directory, "fetch", "--no-tags", "--depth=1", url, *missing)


def _report(cache: Path, artifact: dict, *, fetch: bool) -> bytes:
    path = cache / "fixtures" / "38-reports" / (artifact["label"] + ".xml")
    expected = artifact["sha256"]
    if path.is_file():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == expected:
            return data
    if not fetch:
        raise ValueError(f"Missing or invalid {path.name}. Run prepare again.")
    endpoint = f"repos/banodoco/astrid-runtime/actions/artifacts/{artifact['artifact']}/zip"
    archive = subprocess.check_output(["gh", "api", endpoint])
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        data = bundle.read("proof-1.xml")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Report digest mismatch for artifact {artifact['artifact']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return data


def prepare(cache: Path, tasks: list[str]) -> None:
    """Only this phase uses the network. The cache includes evaluator-only commits."""
    refs: dict[Path, set[str]] = {}
    for task in tasks:
        meta = CASES[task]
        commits = refs.setdefault(repo(cache, task), set())
        commits.update(meta[k] for k in ("before", "initial", "reference", "proof_parent") if k in meta)
        if task == "CS-16.1":
            # The base is a conflicted merge tree, not a fetchable commit.
            commits.update(meta["parents"])
            commits.add(meta["merge_base"])
        else:
            commits.add(meta["base"])
        if task == "OCD-4":
            commits.add(meta["prerequisite"]["commit"])
        if task == "38-L7":
            refs.setdefault(cache / meta["fixture_repo"], set()).add(meta["fixture"])
        if task == "38-RS1a":
            refs.setdefault(cache / meta["consumer_repo"], set()).add(meta["consumer_commit"])
    cache.mkdir(parents=True, exist_ok=True)
    for directory, commits in refs.items():
        _fetch(directory, commits)
    if "38-RS1a" in tasks:
        for artifact in CASES["38-RS1a"]["artifacts"]:
            _report(cache, artifact, fetch=True)


def _export(directory: Path, commit: str, dst: Path, projection: str | None = None) -> None:
    """Use a private index so concurrently exported snapshots share no checkout state."""
    dst.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        _git(directory, "read-tree", commit, env=env)
        checkout = ("-c", "core.autocrlf=false", "--work-tree=" + str(dst.resolve()), "checkout-index")
        if projection:
            names = _git(directory, "ls-tree", "-r", "-z", "--name-only", commit, "--", projection)
            _git(directory, *checkout, "-z", "--stdin", input=names, env=env)
        else:
            _git(directory, *checkout, "-a", env=env)


def _patch(directory: Path, old: str, new: str) -> bytes:
    return _git(
        directory, "diff", "--no-color", "--no-ext-diff", "--no-textconv",
        "--src-prefix=a/", "--dst-prefix=b/", "--full-index", "--binary",
        "--diff-algorithm=myers", "--unified=3", old, new,
    )


def _review(cache: Path, directory: Path, meta: dict, dst: Path) -> None:
    _export(cache / meta["consumer_repo"], meta["consumer_commit"], dst / "_agent")
    evidence = dst / "_review"
    evidence.mkdir()
    for label, old, new in (
        ("initial", "before", "initial"),
        ("delta", "initial", "base"),
        ("combined", "before", "base"),
    ):
        (evidence / f"{label}.patch").write_bytes(_patch(directory, meta[old], meta[new]))
    for artifact in meta["artifacts"]:
        report = _report(cache, artifact, fetch=False)
        (evidence / (artifact["label"] + ".xml")).write_bytes(report)


def build(cache: Path, task: str, dst: Path) -> None:
    """Publish a new worker directory only after its complete input digest matches."""
    meta, directory = CASES[task], repo(cache, task)
    if dst.exists() or dst.is_symlink():
        raise FileExistsError(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        source = Path(tmp) / "source"
        if task == "CS-16.1":
            from .merge import preview

            preview(directory, meta, source)
        else:
            _export(directory, meta["base"], source, meta.get("projection"))
        if task == "OCD-4":
            extra = meta["prerequisite"]
            spec = extra["commit"] + ":" + extra["file"]
            if _git(directory, "rev-parse", spec).strip().decode() != extra["blob"]:
                raise ValueError("OCD-4 prerequisite does not match the recorded blob")
            (source / extra["file"]).write_bytes(_git(directory, "show", spec))
        elif task == "32-RS1":
            # Git expands ambiguous prefixes as a cache grows. The recorded diff uses seven digits.
            patch = _patch(directory, meta["before"], meta["base"])
            patch = re.sub(
                rb"^index ([a-f0-9]{7})[a-f0-9]{33}\.\.([a-f0-9]{7})[a-f0-9]{33}",
                rb"index \1..\2", patch, flags=re.MULTILINE,
            )
            (source / "_review.patch").write_bytes(patch.strip() + b"\n")
        elif task == "38-RS1a":
            _review(cache, directory, meta, source)
        actual = digest(source)
        if actual != meta["frozen_sha256"]:
            raise ValueError(f"{task} snapshot mismatch: {actual} (expected {meta['frozen_sha256']})")
        source.rename(dst)
