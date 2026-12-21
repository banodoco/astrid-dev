"""Reproduce the Astrid S-worker comparison. No model calls without --live."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import providers, runner, snapshots
from .grading import assay, controls, reference, save
from .setup import PINS


def verify_env(env):
    for name, (_, sha) in PINS.items():
        cmd = ["git", "-C", env / name]
        if (
            subprocess.check_output(cmd + ["rev-parse", "HEAD"], text=True).strip()
            != sha
        ):
            raise ValueError(f"{name} revision mismatch")
        subprocess.run(cmd + ["diff", "--quiet", "HEAD"], check=True)
    return subprocess.check_output(
        [env / "venv/bin/python", "-I", "-m", "pip", "freeze"], text=True
    ).splitlines()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="new private results directory under your home",
    )
    parser.add_argument(
        "--cache", type=Path, help="reuse a dedicated bare object cache"
    )
    parser.add_argument(
        "--env", type=Path, help="test environment created by worker_replay.setup"
    )
    parser.add_argument("--seed", type=int, default=1213)
    parser.add_argument(
        "--models",
        default=",".join(runner.DEFAULT_MODELS),
        metavar="FIRST[,SECOND]",
        help="One model or a comma-separated pair from "
        + ", ".join(providers.SUPPORTED),
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--live",
        action="store_true",
        help="use selected providers after calibration",
    )
    mode.add_argument(
        "--calibrate", action="store_true", help="also run controls, no inference"
    )
    parser.add_argument("tasks", nargs="*", help="case IDs, default all ten")
    args = parser.parse_args()
    if set(args.tasks) - snapshots.CASES.keys() or len(set(args.tasks)) != len(
        args.tasks
    ):
        parser.error("Choose unique IDs from " + ", ".join(snapshots.CASES))
    models = tuple(name.strip() for name in args.models.split(","))
    try:
        pairs = runner.schedule(args.tasks or list(snapshots.CASES), args.seed, models)
        routes = {arm: providers.model_for(arm) for arm in models}
    except ValueError as exc:
        parser.error(str(exc))
    tasks = args.tasks or list(snapshots.CASES)
    out = args.out.resolve()
    if not out.is_relative_to(Path.home().resolve()) or out.is_relative_to(
        Path(__file__).resolve().parents[2]
    ):
        parser.error("Choose an output under your home outside this repository")
    calibrate = args.calibrate or args.live
    env = args.env.resolve() if args.env else out / "unused"
    needs_env = any(runner.coding(t) and t != "38-L7" for t in tasks)
    if calibrate and needs_env and not args.env:
        parser.error("--env required for Agent checks")
    if (
        calibrate
        and "38-L7" in tasks
        and not os.getenv("ASTRID_REPLAY_LINUX_IMAGE", "").startswith("sha256:")
    ):
        parser.error("Pin ASTRID_REPLAY_LINUX_IMAGE to the local image ID")
    if args.live:
        for arm in models:
            providers.credential(arm)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    manifest = dict(
        seed=args.seed,
        order=pairs,
        live=args.live,
        calibrate=calibrate,
        omp=providers.omp_version(),
        omp_image=os.getenv("REPLAY_OMP_IMAGE"),
        image=os.getenv("ASTRID_REPLAY_LINUX_IMAGE"),
        models=routes,
        packages=verify_env(env) if calibrate and needs_env else [],
        harness={
            f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in Path(__file__).parent.glob("*.py")
        },
        cases={
            t: dict(
                snapshot=snapshots.CASES[t]["frozen_sha256"],
                prompt=hashlib.sha256(runner.brief(t).encode()).hexdigest(),
            )
            for t in tasks
        },
    )
    save(out / "manifest.json", manifest)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        cache = args.cache.resolve() if args.cache else work / "cache"
        snapshots.prepare(cache, tasks)
        verified = {}
        probes = set()
        for task, arms in pairs:
            root = out / task
            root.mkdir()
            base = work / "before"
            snapshots.build(cache, task, base)
            readonly = snapshots.CASES[task]["kind"] == "review"
            if readonly not in probes:
                for arm in arms:
                    print(
                        providers.run(
                            arm, base, "", None, runner.BUDGET, False, readonly
                        ),
                        flush=True,
                    )
                probes.add(readonly)
            if runner.coding(task):
                delta = reference(cache, task, base)
                if calibrate:
                    expected = controls(task, base, root, env, delta)
                    known = []
                    if task == "38-L7":
                        raw = assay(task, base, root / "visible-base", env)
                        if not raw["cases"] or raw["rc"] not in (0, 1):
                            raise RuntimeError("Linux baseline unavailable")
                        known = [k for k, v in raw["cases"].items() if v == "failure"]
                    verified[task] = (delta, expected, known)
            shutil.rmtree(base)
            print(task, "verified", flush=True)
        if args.live:
            for task, arms in pairs:
                if shutil.disk_usage(work).free < 3 * 1024**3:
                    raise RuntimeError("Under 3 GiB free. Stop before the next pair.")
                snapshots.build(cache, task, base)
                runner.pair(
                    task,
                    arms,
                    base,
                    out / task,
                    env,
                    *verified.get(task, (None, None, [])),
                )
                shutil.rmtree(base)
                print(task, "pair frozen", flush=True)
    print("Completed", out)


if __name__ == "__main__":
    main()
