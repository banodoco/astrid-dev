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

Each worker streams its own verdicts as JSON lines on file descriptor 3, read
back on a pipe the runner owns. stdout is interleaved by whatever a test prints,
so parsing it can drop an ID whose ``... status`` line is split by a racing
write (the worker still reports ``OK``); the dedicated channel cannot, because
only the result class writes to it. ``_verdict_lines`` still parses stdout as a
fallback for a worker that never reached the channel (e.g. an import failure).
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
# unittest's own CLI runs the IDs we list with `-v`, so a human reading the job
# log sees one ``ok``/``FAIL``/``ERROR``/``skipped`` line per ID. The result
# class also writes each verdict as a JSON line to fd 3, which the runner reads
# back on its own pipe; that channel is the receipt's source of truth.
# The whole worker is one `-c` program: imports and the result class on their own
# lines, then unittest's own CLI. ``unittest.main(..., exit=False)`` so the
# channel is flushed and closed before the interpreter exits. The channel is the
# pipe fd the runner passes in WORKER_CHANNEL_FD, not a fixed number, because the
# number an inherited pipe lands on is the runner's to choose.
WORKER = """\
import json, os, sys, unittest
sys.path.insert(0, {start!r})
channel = os.fdopen(int(os.environ['WORKER_CHANNEL_FD']), 'w', encoding='utf-8')
STATUS = {{'ok': 'pass', 'skipped': 'skip', 'expected failure': 'expected-failure',
          'unexpected success': 'unexpected-success', 'FAIL': 'fail', 'ERROR': 'error'}}


class R(unittest.TextTestResult):
    def _emit(self, test, status, detail=''):
        parent = getattr(test, 'test_case', test).id()
        channel.write(json.dumps([parent, test.id(), STATUS[status], detail]) + '\\n')
        channel.flush()

    def addSuccess(self, test):
        self._emit(test, 'ok')
        super().addSuccess(test)

    def addSkip(self, test, reason):
        self._emit(test, 'skipped', reason)
        super().addSkip(test, reason)

    def addExpectedFailure(self, test, err):
        self._emit(test, 'expected failure')
        super().addExpectedFailure(test, err)

    def addUnexpectedSuccess(self, test):
        self._emit(test, 'unexpected success')
        super().addUnexpectedSuccess(test)

    def addFailure(self, test, err):
        self._emit(test, 'FAIL')
        super().addFailure(test, err)

    def addError(self, test, err):
        self._emit(test, 'ERROR')
        super().addError(test, err)


suite = unittest.TestLoader().loadTestsFromNames(sys.argv[1:])
result = unittest.TextTestRunner(verbosity=2, resultclass=R).run(suite)
channel.close()
sys.exit(0 if result.wasSuccessful() else 1)
"""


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
    """Run one worker's IDs; return (returncode, output, channel).

    ``channel`` is the raw JSON-line verdict stream the worker wrote to fd 3, or
    ``""`` when it never reached the channel (import failure, crash before the
    result class ran). ``output`` is the interleaved stdout+stderr, kept for the
    job log and as the fallback parse.
    """
    command = WORKER.format(start=str(ROOT / START))
    read_fd, write_fd = os.pipe()
    environment = dict(os.environ, WORKER_CHANNEL_FD=str(write_fd))
    try:
        process = subprocess.Popen(
            [sys.executable, "-c", command, *group],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            pass_fds=(write_fd,), env=environment)
    except BaseException:
        os.close(read_fd)
        os.close(write_fd)
        raise
    # The child owns write_fd now: close our copy so its close ends the read end.
    os.close(write_fd)
    with os.fdopen(read_fd, "r", encoding="utf-8") as channel:
        output, _ = process.communicate()
        channel_text = channel.read()
    return process.returncode, output, channel_text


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
    each ``(id) ... status`` line is counted once. This is only the fallback for
    a worker that wrote nothing to the fd-3 channel; see `_verdict_channel`.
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


# The worker's fd-3 channel: one ``[parent id, reported id, status, detail]``
# JSON array per completed test, written by the result class. Unlike stdout it
# is never interleaved, so it is the receipt's source of truth. status is the
# canonical event name (`pass`, `skip`, ...) the merged receipt uses.
_CHANNEL_STATUS = {
    "pass": "pass",
    "skip": "skip",
    "expected-failure": "expected-failure",
    "unexpected-success": "unexpected-success",
    "fail": "fail",
    "error": "error",
}


def _verdict_channel(text):
    """Return [(parent id, event)] parsed from one worker's fd-3 channel.

    Returns ``None`` when the channel is empty (the worker never reached it), so
    ``run`` can fall back to parsing stdout. A malformed line is a hard error:
    the channel is written only by our own result class, so a bad row means the
    receipt would otherwise silently lose a verdict.
    """
    if not text.strip():
        return None
    rows = []
    for line in text.splitlines():
        parent, _reported, status, _detail = json.loads(line)
        rows.append((parent, _CHANNEL_STATUS[status]))
    return rows


def _git(*args):
    """Return stdout of ``git args`` in the checkout, stripped."""
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def run(shard, ids, model):
    """Run ``shard`` (its IDs in ``ids``) and return the receipt dict.

    The receipt carries the same identity keys the aggregate census reads
    (`commit`, `tree`, `run`, `attempt`) and `ok` is true only when the checkout
    tree is still the one the shard started with, so a test that mutates the
    tree cannot pass its shard.
    """
    mine = list(ids)
    commit, tree = _git("rev-parse", "HEAD"), _git("rev-parse", "HEAD^{tree}")
    if "GITHUB_SHA" in os.environ and commit != os.environ["GITHUB_SHA"]:
        raise SystemExit("Incorrect candidate checkout")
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
    for index, (returncode, output, channel) in sorted(results.items()):
        print(f"=== shard {shard} worker {index + 1}/{workers}: "
              f"{len(groups[index])} tests, "
              f"{'ok' if returncode == 0 else f'FAILED (exit {returncode})'}")
        print("\n".join(output.rstrip().splitlines()[-3:]) if returncode == 0 else output)
        if returncode != 0:
            failed_workers.append(index)
        rows = _verdict_channel(channel)
        if rows is None:
            # The worker never opened the channel (import failure, crash before
            # the result class ran). Parse its interleaved stdout instead so the
            # receipt still records every verdict that did run.
            rows = [(test_id, event)
                    for test_id, events in _verdict_lines(output).items()
                    for event in events]
        for test_id, event in rows:
            ran.append(test_id)
            verdicts.setdefault(test_id, []).append([event, test_id, ""])

    # The census compares `started` to the shard's assignment order, so the merged
    # list is restored to discovery order on the raw parsed IDs. A worker that
    # reported an ID the shard does not own is kept (and fails `set` below).
    order = {test_id: position for position, test_id in enumerate(mine)}
    started = sorted(ran, key=lambda test_id: order.get(test_id, len(mine)))
    expected = set(mine)
    tree_unchanged = _git("rev-parse", "HEAD^{tree}") == tree
    ok = (not failed_workers
          and len(ran) == len(set(ran))
          and set(ran) == expected
          and set(verdicts) == expected
          and all(events for events in verdicts.values())
          and tree_unchanged)
    counts = Counter(event[0] for rows in verdicts.values() for event in rows)
    print(f"Shard {shard}: candidate {commit} tree {tree}; "
          f"{len(ran)}/{len(expected)} IDs across {len(results)} workers in "
          f"{elapsed:.0f}s; verdict events {dict(counts)}; ok={ok}")
    return {
        "shard": shard,
        "commit": commit,
        "tree": tree,
        "run": os.environ.get("GITHUB_RUN_ID", ""),
        "attempt": os.environ.get("GITHUB_RUN_ATTEMPT", ""),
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
