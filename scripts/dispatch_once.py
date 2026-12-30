#!/usr/bin/env python3
"""One scheduled dispatcher pass that never turns its own schedule off.

A host launcher once counted consecutive failed passes and disabled its own timer after two. A
dirty checkout, a permit past its expiry or an unlucky network read then silenced a whole lane
until a person noticed (`#4869`, 30 Dec 2026: a 13:30Z permit expiry cost the lane an hour).
The failures themselves are the safety check and they stay: `task_dispatch.py` still refuses on
a dirty or stale controller, an expired or changed permit and a stale generation, and this
launcher still exits with its status. What it no longer does is decide for the scheduler.
Consecutive failures are kept as evidence for a report (`<state>/aux/<lane>.tick-failures.json`,
outside the receipts the dispatcher scans), cleared by the next pass that succeeds, and only the
owner or the Lead disables a schedule.

Run the pass in the foreground, which is what this launcher does by default: the exit status is
then the pass's own, and the scheduler's own detachment (`nohup`, a service unit) keeps workers
alive. `--detach` makes the dispatcher return 0 the moment it has started a session of its own, so
that status says nothing of the pass. With `--detach` this launcher therefore leaves the failure
count alone, neither clearing nor raising it; read the finished pass record (`--status`) instead.

    python3 scripts/dispatch_once.py --lane alpha --state-dir "$STATE" -- --execute "$PERMIT"
"""
import argparse
import fcntl
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

from dispatch_breaker import aux_dir, write_atomic

DISPATCHER = Path(__file__).resolve().with_name("task_dispatch.py")


def failures_path(state_dir, lane):
    return aux_dir(state_dir) / f"{lane}.tick-failures.json"


def note(state_dir, lane, code):
    """Evidence only: how many passes in a row exited non-zero and the last status. Written whole
    or not at all, under its own lock, in the auxiliary directory."""
    target = failures_path(state_dir, lane)
    aux_dir(state_dir).mkdir(mode=0o700, parents=True, exist_ok=True)
    with target.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if code == 0:
            target.unlink(missing_ok=True)
            return 0
        try:
            count = int(json.loads(target.read_text())["consecutive"])
        except (OSError, ValueError, KeyError, TypeError):
            count = 0
        count += 1
        write_atomic(target, dict(consecutive=count, last_exit=code,
                                  last_at=datetime.now(timezone.utc).isoformat()))
        return count


def run_once(lane, state_dir, dispatcher_args, *, command=None):
    """Run one pass under the lane's launch lock. A pass already running is a skipped tick, not a failure."""
    state_dir = Path(state_dir)
    aux_dir(state_dir).mkdir(mode=0o700, parents=True, exist_ok=True)
    with (aux_dir(state_dir) / f"{lane}.once.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"{lane}: a previous tick is still running; skipped", file=sys.stderr)
            return 0
        argv = command or [sys.executable, str(DISPATCHER)]
        code = subprocess.run([*argv, "--lane", lane, "--state-dir", str(state_dir), *dispatcher_args],
                              env=dict(os.environ)).returncode
    if "--detach" in dispatcher_args:
        print(f"{lane}: --detach returns before the pass ends; its failure count is left alone", file=sys.stderr)
        return code
    streak = note(state_dir, lane, code)
    if code:
        print(f"{lane}: pass exited {code} ({streak} in a row); the schedule stays enabled", file=sys.stderr)
    return code


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lane", required=True)
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("dispatcher_args", nargs=argparse.REMAINDER, help="after --: the task_dispatch.py arguments")
    args = parser.parse_args(argv)
    rest = args.dispatcher_args[1:] if args.dispatcher_args[:1] == ["--"] else args.dispatcher_args
    return run_once(args.lane, args.state_dir, rest)


if __name__ == "__main__":
    sys.exit(main())
