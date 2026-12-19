#!/usr/bin/env python3
"""Run one Astrid S-worker check and report it in the calibration harness's shape.

The Otto calibration corpus declares the ten S-worker tasks with a runner whose
command ends at this script; the selectors carry ``--task`` and, for the hidden
phase, ``--hidden``.  Everything about *which* pytest selectors a task runs stays
in :func:`checks.check`, its single home -- this script only translates a runner
invocation into that call and prints the result.

When ``OTTO_CALIBRATION_REPORT`` is set (the evaluator sandbox exports it) the
observed cases are also written there as JUnit XML, so ``sandbox.run_controls``
can read exactly the cases this task ran.

Usage::

    s_check_bridge.py --task R18-1 [--source DIR] [--out DIR] [--env DIR]
                      [--hidden] [--timeout SECONDS] [--extra tests/...]

Exit status is the check's ``rc`` (0 = every selected case ran and passed).
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape


def _write_junit(report: Path, cases: dict) -> None:
    """Serialise the observed ``{class::name: status}`` map as JUnit XML."""
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<testsuite>"]
    for key, status in sorted(cases.items()):
        classname, _, name = key.rpartition("::")
        child = {
            "failure": "<failure/>", "error": "<error/>", "skipped": "<skipped/>",
        }.get(status, "")
        lines.append(f'  <testcase classname="{escape(classname)}" name="{escape(name)}">{child}</testcase>')
    lines.append("</testsuite>")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--task", required=True, help="Task id, e.g. R18-1")
    parser.add_argument("--source", type=Path, help="Tree under test (default: cwd)")
    parser.add_argument("--out", type=Path, help="Scratch directory for logs (default: a temp dir)")
    parser.add_argument("--env", type=Path,
                        help="Prepared environment from worker_replay.setup (default: $ASTRID_REPLAY_ENV)")
    parser.add_argument("--hidden", action="store_true", help="Run the hidden selectors")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds before the check is killed")
    parser.add_argument("--extra", action="append", default=[],
                        help="Extra visible selector (relative pytest file); repeatable")
    args = parser.parse_args(argv)

    source = (args.source or Path.cwd()).resolve()
    env = args.env or (Path(os.environ["ASTRID_REPLAY_ENV"]) if os.environ.get("ASTRID_REPLAY_ENV") else None)
    if env is None:
        parser.error("--env or ASTRID_REPLAY_ENV must point at the prepared environment")
    scratch = args.out or Path(tempfile.mkdtemp(prefix="astrid-s-check-"))

    import checks  # sibling module: the single home of the S-worker selectors

    result = checks.check(
        args.task, source, scratch, Path(env).resolve(), args.hidden, args.timeout,
        tuple(args.extra),
    )
    report = os.environ.get("OTTO_CALIBRATION_REPORT")
    if report:
        _write_junit(Path(report), result.get("cases") or {})
    summary = {key: result.get(key) for key in ("rc", "cases", "selectors", "auxiliary")}
    print(json.dumps(summary, indent=2, sort_keys=True, default=str))
    return int(result.get("rc") or 0)


if __name__ == "__main__":
    sys.exit(main())
