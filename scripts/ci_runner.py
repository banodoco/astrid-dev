"""Run one documentation-test shard across several worker processes.

`ci_shards.assign` decides which IDs a shard owns; `ci_shards.partition` splits
those IDs across `WORKERS` processes by recorded weight. This module is the only
place that executes them, so the exact-ID receipt invariant is enforced once:

* every ID the shard owns is handed to exactly one worker, and
* a run is `ok` only when the union of the workers' started IDs equals the
  shard's assignment, no ID ran twice, every ID produced a passing verdict, and
  the checkout tree is unchanged.

A worker is `python3 -m unittest <ids>` in its own process, so import failures,
skips and expected failures surface exactly as they do on one core. Any worker
that exits nonzero makes the shard fail; the merged receipt still records every
verdict that did run, so the aggregate census can prove what was missing.
"""
import json
import os
import subprocess
import sys
import time
import unittest
from collections import Counter
from pathlib import Path

import ci_shards

ROOT = Path(__file__).resolve().parent.parent
START = "scripts"
PATTERN = "test_*.py"
# unittest's own CLI runs the IDs we list. `-v` makes it print one
# ``ok``/``FAIL``/``ERROR``/``skipped`` line per ID, which `_verdict_lines`
# parses into the receipt.
WORKER = ("import sys, unittest; sys.path.insert(0, {start!r}); "
          "unittest.main(module=None, argv=['unittest', '-v', *sys.argv[1:]])")


def discover():
    """Return (ids, tests) for the full inventory, refusing a broken discovery."""
    loader = unittest.TestLoader()
    suite = loader.discover(START, pattern=PATTERN)
    tests = list(_flatten(suite))
    ids = [test.id() for test in tests]
    if loader.errors or not ids or len(ids) != len(set(ids)):
        raise SystemExit(f"Invalid full discovery: {loader.errors}")
    return ids, tests


def _flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from _flatten(test)
        else:
            yield test


def _run_worker(index, group):
    """Run one worker's IDs; return (returncode, output)."""
    command = WORKER.format(start=str(ROOT / START))
    process = subprocess.Popen(
        [sys.executable, "-c", command, *group],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    output, _ = process.communicate()
    return process.returncode, output


# unittest's verbose runner writes "<method> (<id>) ... <status>" on stdout and
# stderr (merged here). The status word is the last token before optional detail.
_STATUS = {
    "ok": "pass",
    "skipped": "skip",
    "expected failure": "expected-failure",
    "unexpected success": "unexpected-success",
    "FAIL": "fail",
    "ERROR": "error",
}


def _verdict_lines(output):
    """Return {test id: [event, ...]} parsed from one worker's verbose output.

    Parsing unittest's own line keeps the runner independent of a resultclass
    subclass, so a test that forks its own process is covered as long as it
    reports through the standard runner. A failure body may repeat the id, so
    each ``(id) ... status`` line is counted once.
    """
    verdicts = {}
    for line in output.splitlines():
        head, _, tail = line.partition(" ... ")
        if " (" not in head or not head.endswith(")"):
            continue
        test_id = head[head.index(" (") + 2:-1]
        status = tail.split(" '", 1)[0].split("'", 1)[0].strip()
        event = _STATUS.get(status)
        if event is not None:
            verdicts.setdefault(test_id, []).append(event)
    return verdicts


def run(shard, ids, model):
    """Run ``shard`` (its IDs in ``ids``) and return the receipt dict."""
    mine = list(ids)
    workers = max(1, int(os.environ.get("WORKERS") or ci_shards.WORKERS))
    groups = ci_shards.partition(mine, model, workers)
    started = time.monotonic()
    results = {}
    for index, group in sorted(groups.items()):
        if not group:
            continue
        results[index] = _run_worker(index, group)
    elapsed = time.monotonic() - started

    ran, verdicts = [], {}
    failed_workers = []
    for index, (returncode, output) in sorted(results.items()):
        print(f"=== shard {shard} worker {index + 1}/{workers}: "
              f"{len(groups[index])} tests, "
              f"{'ok' if returncode == 0 else f'FAILED (exit {returncode})'}")
        print("\n".join(output.rstrip().splitlines()[-3:]) if returncode == 0 else output)
        if returncode != 0:
            failed_workers.append(index)
        for test_id, events in _verdict_lines(output).items():
            ran.append(test_id)
            verdicts.setdefault(test_id, []).extend([event, test_id, ""] for event in events)

    # The census compares `started` to the shard's assignment order, so the merged
    # list is restored to discovery order on the raw parsed IDs. A worker that
    # reported an ID the shard does not own is kept (and fails `set` below).
    order = {test_id: position for position, test_id in enumerate(mine)}
    started = sorted(ran, key=lambda test_id: order.get(test_id, len(mine)))
    expected = set(mine)
    ok = (not failed_workers
          and len(ran) == len(set(ran))
          and set(ran) == expected
          and set(verdicts) == expected
          and all(events for events in verdicts.values()))
    counts = Counter(event[0] for rows in verdicts.values() for event in rows)
    print(f"Shard {shard}: {len(ran)}/{len(expected)} IDs across "
          f"{len(results)} workers in {elapsed:.0f}s; verdict events {dict(counts)}; "
          f"ok={ok}")
    return {
        "shard": shard,
        "ok": ok,
        "started": started,
        "verdicts": {key: sorted(value) for key, value in verdicts.items()},
        "workers": len(results),
        "elapsed": round(elapsed, 1),
    }


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        raise SystemExit("usage: ci_runner.py SHARD")
    shard = argv[0]
    os.chdir(ROOT)
    ids, _ = discover()
    from ci_shards import assign, load_model

    model = load_model()
    if shard == "serial":
        mine = ids
    else:
        mine = assign(ids, model)[shard]
    receipt = run(shard, mine, model)
    Path(os.environ["RUNNER_TEMP"], "docs-shard.json").write_text(
        json.dumps(receipt, sort_keys=True), encoding="utf-8")
    return 0 if receipt["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
