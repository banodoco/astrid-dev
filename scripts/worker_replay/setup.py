"""Create a dedicated Python 3.13 check environment from the historical R18-1 inputs."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import snapshots


PINS = {
    "runtime": ("astrid-runtime", "35a1cda7701f0b58f0bc012efaac2e80ffb4577b"),
    "vibecomfy": ("VibeComfy", "9d176376d809e08d4208d1521c205dc69696c92f"),
    "lifecycle": ("runpod-lifecycle", "9f88ef7640bc664f697112d966ecefa123d44340"),
}


def _verify_baseline(source: Path) -> None:
    packs = source / "astrid/packs"
    lock = json.loads((source / "runtime.lock.json").read_text())
    runpod = json.loads((packs / "runpod/pins.json").read_text())["sources"]
    comfy = json.loads((packs / "vibecomfy/pins.json").read_text())["sources"]
    actual = {
        "runtime": lock["source_commit"],
        "vibecomfy": comfy["vibecomfy"]["revision"],
        "lifecycle": runpod["lifecycle"]["revision"],
    }
    if actual != {key: pair[1] for key, pair in PINS.items()}:
        raise ValueError(f"Unexpected R18-1 dependency pins: {actual}")


def _checkout(dst: Path, repo: str, commit: str) -> None:
    subprocess.run(["git", "init", "-q", dst], check=True)
    git = ["git", "-C", dst]
    url = f"https://github.com/banodoco/{repo}.git"
    subprocess.run(git + ["fetch", "--quiet", "--no-tags", "--depth=1", url, commit], check=True)
    subprocess.run(git + ["checkout", "--quiet", "--detach", "FETCH_HEAD"], check=True)
    if subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip() != commit:
        raise ValueError(f"Unexpected {repo} revision")


def setup(dest: Path) -> None:
    if not dest.is_absolute():
        raise ValueError("Provide an absolute destination for the new environment")
    for tool in ("git", "uv", "ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise FileNotFoundError(f"Missing dependency: {tool}")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="worker-replay-setup-") as tmp:
        cache, source = Path(tmp) / "cache", Path(tmp) / "agent"
        snapshots.prepare(cache, ["R18-1"])
        snapshots.build(cache, "R18-1", source)
        _verify_baseline(source)
        for key, (repo, commit) in PINS.items():
            _checkout(dest / key, repo, commit)

        venv = dest / "venv"
        subprocess.run(["uv", "venv", "--python", "3.13", "--seed", venv], check=True)
        py = venv / "bin/python"
        install = ["uv", "pip", "install", "--python", py]
        # Read dependencies only. Each test must import Astrid from its candidate tree.
        subprocess.run(install + ["-r", "pyproject.toml", "--extra", "dev"], cwd=source, check=True)
        runtime = dest / "runtime"
        subprocess.run(install + ["--no-deps", runtime, runtime / "packages/python"], check=True)
        subprocess.run(
            [py, "-I", "-B", "-c",
             "import sys, importlib.util, pytest, yaml, runtime_protocol, astrid_runtime_client; "
             "assert sys.version_info[:2] == (3, 13); "
             "assert importlib.util.find_spec('astrid') is None"],
            cwd=dest, check=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path, help="new absolute directory, must not already exist")
    args = parser.parse_args()
    setup(args.dest)
    print(f"Prepared {args.dest}")


if __name__ == "__main__":
    main()
