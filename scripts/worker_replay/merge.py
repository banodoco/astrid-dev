"""Reconstruct the original conflict markers without publishing a solution."""

import os
from pathlib import Path
import subprocess
import tempfile


def preview(repo: Path, meta: dict, dst: Path):
    # A disposable git directory keeps synthetic ancestry out of the object cache.
    with tempfile.TemporaryDirectory() as temp:
        git = ["git", "-C", temp]
        env = dict(
            os.environ, GIT_ALTERNATE_OBJECT_DIRECTORIES=str(repo.resolve() / "objects")
        )
        subprocess.run(git + ["init", "-q"], env=env, check=True)
        (Path(temp) / ".git/shallow").write_text(meta["merge_base"] + "\n")
        for parent in meta["parents"]:
            subprocess.run(
                git + ["replace", "--graft", parent, meta["merge_base"]],
                env=env,
                check=True,
            )
        result = subprocess.run(
            git + ["merge-tree", "--write-tree", *meta["parents"]],
            env=env,
            stdout=subprocess.PIPE,
            text=True,
        )
        if result.returncode != 1 or result.stdout.splitlines()[:1] != [meta["tree"]]:
            raise ValueError(f"Unexpected merge preview {result.stdout[:200]}")
        dst.mkdir(parents=True)
        subprocess.run(git + ["read-tree", meta["tree"]], env=env, check=True)
        subprocess.run(
            git + ["--work-tree=" + str(dst.resolve()), "checkout-index", "-a"],
            env=env,
            check=True,
        )
