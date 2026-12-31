#!/usr/bin/env python3
"""Sort a candidate's test failures against one or more baselines (see env/README.md).

Input: pytest output run with -rA (PYTEST_ADDOPTS=-rA), one or more log files per side, comma-separated.
  python3 -I baseline-diff.py --baseline served-11=base.log --baseline main=main1.log,main2.log \
      --candidate cand.log [--out DIR]

Buckets for each test the candidate ran:
  regression   failed on the candidate; ran and passed on at least one baseline. Blocks.
  no-baseline  failed on the candidate; ran on no baseline. Fix it if the run added the test.
               Reported always; blocks only with --fail-on-no-baseline (or --strict).
  preexisting  failed on the candidate and on every baseline it ran on. Goes to its own project.
  fixed        passed on the candidate; failed on a baseline and passed on none.
  missing      passed on a baseline; not run on the candidate (deleted, skipped or uncollected).
               Reported always; blocks only with --fail-on-missing (or --strict).
An XFAIL counts as passing, because the test met its expectation; a strict XPASS is reported FAILED by pytest.
What is read from a log: if it holds a "short test summary info" section, the last one before each of the log's own
runs' final result lines (sequential runs, such as a GitHub job's several pytest steps, one step's several sessions, with
or without session headers or progress lines, or a repeat loop, are each read; a session that starts and has no result line is bad input;
pytest output that a test prints from an inner run is not counted), plus the failed subtests, which
pytest counts in "N failed" but gives no summary row; each is read from its SUBFAILED(...) progress line and keyed
"<nodeid> SUBFAILED(<params>)". A failed subtest with no entry on a baseline takes its parent test's status there.
Without -rA that section lists only failures, so each run's statuses also come from its verbose progress lines
("<id> PASSED [ 2%]", xdist's "[gw0] [ 2%] PASSED <id>", or a bare "PASSED [ 2%]" after the id's line), read only
before the FAILURES/ERRORS/summary sections; a failure anywhere wins.
A log with such a section but no final result line is truncated: bad input. A log with no such section (bare
PASSED/FAILED lines) is read line by line. GitHub's timestamp prefix is ignored. Each of a log's own runs is also
checked against its own result line: the ids read for the run must number what the line reports (passed, failed,
errors, xfailed, xpassed; a skipped or deselected test prints no id and is not counted), so a step that reports
tests but prints no id for them (a `-q` run without `-rA`, such as the installed-wheel step at lanes.yml:515) is bad
input, never a silent zero-id pass.
Stale base: a GitHub job log says which commit the job tested. A pull_request job checks out a merge of the PR head into
its base as the base was when the run was triggered ("HEAD is now at <sha> Merge <head> into <base>"), so its tested
commit is <base>; a push or dispatch job tested the sha that actions/checkout printed ("git log -1 --format=%H"). The
repository is the one the log's PR merge checked out, else its first checkout. When the candidate's tested commit
matches no baseline's tested commit, a "STALE BASE: ..." line heads the output: failures may come from base changes
the candidate never had (or tests only the newer base has), not from the candidate. A log with no such checkout gives
"base unknown" (said only when some log is a GitHub job log) and is compared as before. --allow-base-mismatch keeps a
deliberate cross-base comparison going as if the bases matched; the STALE BASE line is still printed.
Ceiling: --ceiling FILE reads a TSV whose first two columns are job_family and id (ci/agent-ceiling.tsv, Phase 0's
sealed known reds) and adds it as a side where every row is failed. A candidate id that fails and is not on the
ceiling is then a reintroduced red (no-baseline, or a regression against a passing baseline), so the ratchet only
falls. --family limits it to one job family: the gate calls the comparison once per family, so a pass on one platform
cannot mask a failure of the same id on another.
Exit 0: nothing that blocks. Exit 1: regressions; also missing with --fail-on-missing, and no-baseline with
--fail-on-no-baseline (--strict sets both, which is what a gate uses). Exit 2: bad input. Exit 3: stale base under
--strict (without --allow-base-mismatch); the bucket table is printed but no REGRESSION/MISSING/NO-BASELINE lines.
"""
import argparse
import re
import sys
from pathlib import Path

_LINE = re.compile(r"^(PASSED|FAILED|ERROR|XFAIL|XPASS) (.+)$")
_STAMP = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ?")
_FINAL = re.compile(r"^=*\s*((?:\d+ (?:failed|passed|errors?|skipped|deselected|xfailed|xpassed)\b|no tests ran\b).*) in [\d.]+s\b")
# Each number a run's own result line reports ("36 failed, 54 errors, 6693 passed, 8 skipped, ... in 12.3s").
_RESULT_COUNT = re.compile(r"(\d+) (failed|errors?|passed|skipped|deselected|xfailed|xpassed)\b")
# The statuses this tool records a row for: a skipped or deselected test prints no id line, so it is not counted
# when a run's ids are checked against its result line (gap 2).
_COUNTED_STATUSES = ("failed", "error", "errors", "passed", "xfailed", "xpassed")


def _counted_tests(result_line):
    """The number of tests a run's result line accounts for in the statuses this tool records."""
    found = {m.group(2): int(m.group(1)) for m in _RESULT_COUNT.finditer(result_line)}
    return sum(n for status, n in found.items() if status in _COUNTED_STATUSES)


_SUMMARY = re.compile(r"^=+ short test summary info =+$")
# Verbose (-v) progress lines: "tests/x.py::test_y PASSED  [ 2%]", xdist's "[gw0] [ 2%] PASSED tests/x.py::test_y",
# and, when test output interrupts the line, a bare "PASSED  [ 2%]" with the id on the line before.
_PROGRESS = re.compile(r"^(\S+::.*?)\s+(PASSED|FAILED|ERROR|XFAIL|XPASS)\s+\[\s*\d+%\]$")
_PROGRESS_XDIST = re.compile(r"^\[gw\d+\]\s+\[\s*\d+%\]\s+(PASSED|FAILED|ERROR|XFAIL|XPASS)\s+(\S+::.*)$")
_PROGRESS_BARE = re.compile(r"^(PASSED|FAILED|ERROR|XFAIL|XPASS)\s+\[\s*\d+%\]$")
_BARE_ID = re.compile(r"^[\w./-]+::\S+$")
_SECTION_END = re.compile(r"^=+ (?:FAILURES|ERRORS|short test summary info|warnings summary) =+$")
_SUBFAILED = re.compile(r"^(\S+::\S+) SUBFAILED(\(.*?\))\s+\[\s*\d+%\]$")
_PROGRESS_LINE = re.compile(r"\[\s*\d+%\]\s*$")  # any pytest progress line, verbose or -q ("....  [ 42%]")
_CAPTURE = re.compile(r"^-+\s*Captured \S+ \S+")  # pytest's captured-output banner: a nested run prints below it
_SECTION_RULE = re.compile(r"^(?:[=\-]{3,}|[=\-]{3,} .+ [=\-]{3,})$")  # a pytest section rule, or the closing banner line
PASS, FAIL = "passed", "failed"


class TruncatedLog(ValueError):
    """A log with a short test summary section but no final result line after it."""


def _is_test_id(rest):
    """A test id (or a collection-error path like tests/x.py), not a logging line such as "ERROR    astrid.core...:"."""
    head = rest.split(" - ", 1)[0].strip()
    return "::" in head or "/" in head or head.endswith(".py")


def _node_id(rest):
    """The node id at the start of a summary line's remainder; FAILED/ERROR lines append ' - message'."""
    head = rest.find("::")
    if head < 0:
        return rest.split(" - ", 1)[0].strip()
    bracket = rest.find("[", head)
    space = rest.find(" ", head)
    if bracket >= 0 and (space < 0 or bracket < space):
        depth = 0
        for i in range(bracket, len(rest)):
            if rest[i] == "[":
                depth += 1
            elif rest[i] == "]":
                depth -= 1
                if depth == 0:
                    return rest[: i + 1]
        return rest.strip()
    # No [parameters]: the id runs to the " - " before a message, or to the end (an id may hold spaces, as
    # Playwright's do; a pytest id without brackets never does).
    return rest.split(" - ", 1)[0].strip()


_HEADER = re.compile(r"^=+ test session starts =+$")
_STEP = re.compile(r"^##\[group\]Run ")
_SELECTION = re.compile(r"^===== selection \d+ of \d+: ")
_CANCELLED = re.compile(r"^##\[error\]The operation was cancell?ed\.")


def _captured_lines(lines, a, b):
    """Indices inside a test's "Captured ..." block, where the test's own inner pytest run prints.

    A test that runs pytest inside itself (for example test_focused_proof.py) prints that inner run under the
    "Captured stdout call" banner. Its lines are not this job's: an inner run's final result line must not close
    the outer run, and its ids are not this job's ids. The block runs from the banner to the next section rule.
    """
    inside, out = False, set()
    for i in range(a, b):
        if _CAPTURE.match(lines[i]):
            inside = True
        elif inside:
            if _SECTION_RULE.match(lines[i]):
                inside = False
            else:
                out.add(i)
    return out


def _unaccounted_nested_final(lines, begin, summary, end, stop, captured):
    """True when a result line closing the open session at `begin` is a session a test printed inside its own output.

    A test that runs pytest inside itself (`-q` prints no session header) leaves that run's section rules, summary and
    result line in the outer run's captured output; the section rule ends the "Captured" block early, so the inner
    result line looks like the open outer session's own. The outer's result line accounts for every test it ran; an
    inner line does not. So a result line whose count does not match the ids read since the session opened, and that is
    followed by a later result line that could still close the session, is nested and is not the session's end. A
    session that has no later result line keeps this one, and the mismatch is reported as bad input (gap 2).
    """
    if len(set(_run_rows(lines, begin, summary, end))) == _counted_tests(lines[end]):
        return False
    return any(_FINAL.match(lines[k]) and k not in captured for k in range(end + 1, stop))


def _run_spans(lines, a, b):
    """Every top-level pytest session in lines[a:b] as [(start, summary_start or None, final)], and problems.

    A GitHub job step can run several pytest sessions back to back (a focused proof runs one selector after another),
    each with its own result line; every one is a run and every one is read. A session ends at its final result line
    and starts at its "test session starts" header, or, when it printed none, right after the previous session's final
    line (the step's first starts at a). A session a test prints inside another's output is not a run of its own:
    it is nested under a "Captured ..." banner, or opens its own header while an outer header is still open. A
    session with a header that never ends, or a "short test summary info" section with no final result line after
    it, is a problem: the log was cut off, and nothing may be read from it as if complete.
    """
    captured = _captured_lines(lines, a, b)
    stack, runs, problems = [], [], []
    last_end = a - 1
    for i in range(a, b):
        if i in captured:  # a run a test printed inside its own captured output is not a run of this log
            continue
        if _HEADER.match(lines[i]):
            stack.append(i)
        elif _FINAL.match(lines[i]):
            begin = stack[-1] if stack else last_end + 1
            starts = [k for k in range(begin, i) if _SUMMARY.match(lines[k]) and k not in captured]
            summary = starts[-1] if starts else None
            if stack:
                if len(stack) == 1 and _unaccounted_nested_final(lines, begin, summary, i, b, captured):
                    continue
                stack.pop()
                if stack:  # an inner session printed inside an outer one
                    continue
            runs.append((begin, summary, i))
            last_end = i
    if stack:
        problems.append(f"a pytest session from line {stack[0] + 1} has no final result line")
    tail = [k for k in range(last_end + 1, b) if k not in captured and _SUMMARY.match(lines[k])]
    if tail:
        problems.append(f"a short test summary section from line {tail[0] + 1} has no final result line after it")
    return runs, problems


def _top_level_runs(lines):
    """The log's own pytest runs as [(start, summary_start or None, end)], and problems.

    A log can hold several sequential runs (a GitHub job's several pytest steps or sessions, a repeat loop, two runs
    pasted together), and a test can print an inner run's output inside the outer one. A GitHub job log is cut at each
    "##[group]Run" step line and each "===== selection i of n" repeat line; every top-level session in a piece is a
    run (see _run_spans), however many progress lines or headers it printed. GitHub's cancel line is a problem.
    """
    runs, problems = [], []
    if any(_CANCELLED.match(line) for line in lines):
        problems.append("the job was cancelled or timed out")
    bounds = [i for i, line in enumerate(lines) if _STEP.match(line) or _SELECTION.match(line)]
    if not any(_STEP.match(line) for line in lines):
        bounds = []
    for a, b in zip([0] + bounds, bounds + [len(lines)]):
        piece, probs = _run_spans(lines, a, b)
        runs += piece
        problems += probs
    return runs, problems


def _progress_lines(lines):
    """(status, node id) from the verbose progress lines of one run's lines. Only the part before the FAILURES/ERRORS/
    summary sections is read, so output that a test prints from an inner pytest run is not counted; logging lines such
    as "ERROR    astrid.core..." carry no "[ N%]" and never match."""
    for i, line in enumerate(lines):
        if _SECTION_END.match(line):
            return
        m = _PROGRESS.match(line)
        if m:
            yield m.group(2), _node_id(m.group(1))
            continue
        m = _PROGRESS_XDIST.match(line)
        if m:
            yield m.group(1), _node_id(m.group(2))
            continue
        m = _PROGRESS_BARE.match(line)
        if m and i and _BARE_ID.match(lines[i - 1]):
            yield m.group(1), lines[i - 1]


def _run_rows(lines, begin, summary, end):
    """[(status, node id)] one run read: its -rA summary rows, verbose progress rows and failed subtests.

    The -rA summary rows are the count, kept verbatim: a test that fails in call and errors in teardown has a FAILED
    and an ERROR row, and the result line counts both. A summary without -rA lists only failures, so a verbose progress
    line is added only for an id the summary does not already list."""
    got = []
    if summary is not None:
        for line in lines[summary + 1:end]:
            m = _LINE.match(line)
            if m and _is_test_id(m.group(2)):
                got.append((m.group(1), _node_id(m.group(2))))
    listed = {i for _, i in got}
    got += [row for row in _progress_lines(lines[begin:end]) if row[1] not in listed]
    seen = set()
    for line in lines[begin:end]:
        m = _SUBFAILED.match(line)
        if m and line not in seen:
            seen.add(line)
            got.append(("FAILED", f"{m.group(1)} SUBFAILED{m.group(2)}"))
    return got


def _result_lines(path):
    """(status, node id) for the lines of one log that count: each of the log's own runs' summary sections and failed
    subtests (see _top_level_runs), or every line of a log with no summary section at all (bare PASSED/FAILED lines)."""
    lines = _log_lines(path)
    if not any(_SUMMARY.match(line) or _HEADER.match(line) or _STEP.match(line) for line in lines):
        for line in lines:
            m = _LINE.match(line)
            if m and _is_test_id(m.group(2)):
                yield m.group(1), _node_id(m.group(2))
        yield from _progress_lines(lines)
        return
    runs, problems = _top_level_runs(lines)
    if problems or not runs:
        raise TruncatedLog(f"{path}: " + ("; ".join(problems) or "no final result line")
                           + " (cancelled, timed out or truncated job)")
    for begin, summary, end in runs:
        got = _run_rows(lines, begin, summary, end)
        rows = set(got)
        want = _counted_tests(lines[end])
        if len(rows) != want:
            # Gap 2: a run that reports tests on its result line but prints no id for them, or prints ids that
            # do not add up to its result line, is bad input: an id could be failing or missing unseen (for
            # example the installed-wheel step, lanes.yml:515, -q without -rA).
            raise TruncatedLog(
                f"{path}: the run ending at line {end + 1} reports {want} test(s) on its result line but "
                f"{len(rows)} id(s) were read \u2014 run pytest with -rA")
        yield from got


_SYNC = re.compile(r"^Syncing repository: (\S+)")
_CHECKOUT = re.compile(r"^##\[group\]Checking out the ref$")
_MERGE_HEAD = re.compile(r"^HEAD is now at ([0-9a-f]{7,40}) Merge ([0-9a-f]{40}) into ([0-9a-f]{40})$")
_PLAIN_HEAD = re.compile(r"^HEAD is now at ([0-9a-f]{7,40}) ")
_LOG_SHA = re.compile(r'(?:git|^\[command\]"[A-Za-z]:\\[^"\r\n]*\\git\.exe") log -1 --format=%H$')
_FULL_SHA = re.compile(r"^[0-9a-f]{40}$")


def _log_lines(path):
    return [_STAMP.sub("", raw.removeprefix("\ufeff")).strip()
            for raw in Path(path).read_text(errors="replace").splitlines()]


def checkouts(path):
    """[(repo or None, sha, merged)] for each actions/checkout in a GitHub job log, in order.

    Each actions/checkout ("Syncing repository: R" ... "Checking out the ref") is read up to the next step: a PR merge
    checkout ("HEAD is now at X Merge <head> into <base>") tested <base> (merged=True); otherwise the full sha printed
    after "git log -1 --format=%H", else the short sha of "HEAD is now at".
    """
    lines = _log_lines(path)
    found, repo, i = [], None, 0
    while i < len(lines):
        m = _SYNC.match(lines[i])
        if m:
            repo = m.group(1)
        if not _CHECKOUT.match(lines[i]):
            i += 1
            continue
        merge = full = short = None
        j = i + 1
        while j < len(lines) and not (_STEP.match(lines[j]) or _SYNC.match(lines[j]) or _CHECKOUT.match(lines[j])):
            m = _MERGE_HEAD.match(lines[j])
            if m:
                merge = m.group(3)
            elif _PLAIN_HEAD.match(lines[j]):
                short = short or _PLAIN_HEAD.match(lines[j]).group(1)
            if _LOG_SHA.search(lines[j]) and j + 1 < len(lines) and _FULL_SHA.match(lines[j + 1]):
                full = full or lines[j + 1]
            j += 1
        if merge or full or short:
            found.append((repo, merge or full or short, bool(merge)))
        i = j
    return found


def tested_commit(path):
    """(repo or None, sha, merged) for the commit a GitHub job log tested, or None when the log does not say: its first
    PR merge checkout (the repository the PR is for), else its first checkout."""
    found = checkouts(path)
    return next((c for c in found if c[2]), found[0] if found else None)


def _is_job_log(path):
    return any(_STEP.match(line) or _CHECKOUT.match(line) for line in _log_lines(path))


def _same_commit(a, b):
    """Full or abbreviated shas of one commit."""
    n = min(len(a), len(b))
    return n >= 7 and a[:n] == b[:n]


def base_check(baseline_logs, candidate_logs):
    """Lines that head the output, and whether the candidate's tested base differs from every baseline's.

    baseline_logs: {label: [log paths]}; candidate_logs: [log paths]. See the module doc ("Stale base").
    """
    cand = {p: tested_commit(p) for p in candidate_logs}
    base = {label: {p: checkouts(p) for p in logs} for label, logs in baseline_logs.items()}
    every = list(candidate_logs) + [p for logs in baseline_logs.values() for p in logs]
    if all(c is None for c in cand.values()) and not any(c for b in base.values() for c in b.values()):
        if not any(_is_job_log(p) for p in every):
            return [], False  # plain pytest output: nothing to check
    notes, stale = [], False
    for path, c in cand.items():
        if c is None:
            notes.append(f"base unknown: candidate {path} does not say which commit it tested; stale-base check skipped")
    for (repo, sha, merged) in dict.fromkeys(c for c in cand.values() if c):
        ran = {}  # label -> shas the baseline tested in the same repository
        for label, logs in base.items():
            # The baseline's checkout of the same repository (its first one when either log does not name it).
            shas = [next((b[1] for b in found if repo is None or b[0] in (None, repo)), None) for found in logs.values()]
            shas = [s for s in shas if s]
            if shas:
                ran[label] = shas
            else:
                notes.append(f"base unknown: baseline {label} does not say which commit of {repo or 'the repository'}"
                             " it tested")
        if not ran or any(_same_commit(sha, s) for shas in ran.values() for s in shas):
            continue
        stale = True
        shown = list(dict.fromkeys(s[:12] for shas in ran.values() for s in shas))
        if len(shown) == 1:
            where = f"baseline ran on {shown[0]}"
        else:
            where = "baselines ran on " + ", ".join(
                f"{s[:12]} ({label})" for label, shas in ran.items() for s in dict.fromkeys(shas))
        verb = "merged into" if merged else "ran on"
        notes.insert(0, f"STALE BASE: candidate {verb} {sha[:12]}, {where}; results are not comparable \u2014 update the "
                        f"PR branch or compare against a baseline run on {sha[:12]}")
    return list(dict.fromkeys(notes)), stale


def parse(paths):
    """Map node id to passed/failed across the given -rA logs; a failure anywhere wins."""
    out = {}
    for path in paths:
        for status, node in _result_lines(path):
            result = FAIL if status in ("FAILED", "ERROR") else PASS
            if out.get(node) != FAIL:
                out[node] = result
    return out


def read_ceiling(path, family=None):
    """{id: FAIL} for a ceiling TSV's rows: column 1 job_family, column 2 id (see ci/agent-ceiling.tsv).

    Every ceiling row is a known red, so it is read as a failed side: a candidate id that fails and is not on the
    ceiling is a reintroduced red (no-baseline, or a regression against a passing baseline), so the ratchet only
    falls. --family limits it to one job family; the gate calls the comparison once per family, so a pass on one
    platform cannot mask a failure of the same id on another.
    """
    out = {}
    for raw in Path(path).read_text(errors="replace").splitlines():
        parts = raw.split("\t")
        if len(parts) < 2:
            continue
        fam, node = parts[0].strip(), parts[1].strip()
        if not node or fam == "job_family":
            continue
        if family and fam != family:
            continue
        out[node] = FAIL
    return out


def sort_results(baselines, candidate):
    """baselines: {label: {id: status}}; candidate: {id: status}. Returns {bucket: sorted ids}."""
    buckets = {k: [] for k in ("regression", "no-baseline", "preexisting", "fixed", "missing")}
    for node, status in candidate.items():
        seen = [b[node] for b in baselines.values() if node in b]
        if not seen and " SUBFAILED(" in node:  # a subtest that fails is only new if its parent test was not failing
            parent = node.split(" SUBFAILED(")[0]
            seen = [b[parent] for b in baselines.values() if parent in b]
        if status == FAIL:
            if PASS in seen:
                buckets["regression"].append(node)
            elif seen:
                buckets["preexisting"].append(node)
            else:
                buckets["no-baseline"].append(node)
        elif FAIL in seen and PASS not in seen:
            buckets["fixed"].append(node)
    passed_somewhere = {n for b in baselines.values() for n, s in b.items() if s == PASS}
    buckets["missing"] = sorted(passed_somewhere - candidate.keys())
    return {k: sorted(v) for k, v in buckets.items()}


def summary(labels, buckets, counts):
    lines = ["| Side | Tests run |", "|---|---|"]
    lines += [f"| {label} | {counts[label]} |" for label in labels] + [f"| candidate | {counts['candidate']} |", ""]
    lines += ["| Bucket | Count |", "|---|---|"] + [f"| {k} | {len(v)} |" for k, v in buckets.items()]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baseline", action="append", required=True, metavar="LABEL=LOG[,LOG]")
    ap.add_argument("--candidate", required=True, metavar="LOG[,LOG]")
    ap.add_argument("--fail-on-missing", action="store_true",
                    help="exit 1 when any test that passed on a baseline did not run on the candidate")
    ap.add_argument("--fail-on-no-baseline", action="store_true",
                    help="exit 1 when a test fails on the candidate and ran on no baseline (a new failing test)")
    ap.add_argument("--strict", action="store_true", help="both --fail-on-missing and --fail-on-no-baseline")
    ap.add_argument("--allow-base-mismatch", action="store_true",
                    help="compare even when the candidate's tested base differs from the baseline's (exit 3 otherwise "
                         "under --strict); the STALE BASE line is still printed")
    ap.add_argument("--ceiling", metavar="FILE",
                    help="a ceiling TSV (job_family, id): each row is read as a failure, so a candidate failure that "
                         "is not on the ceiling blocks like a new failure (the ratchet only falls)")
    ap.add_argument("--family", metavar="NAME", help="with --ceiling, read only this job family's rows")
    ap.add_argument("--out", help="directory for summary.md and one <bucket>.txt per bucket (one id per line)")
    a = ap.parse_args(argv)
    baselines, counts, logs_of = {}, {}, {}
    try:
        for spec in a.baseline:
            label, sep, logs = spec.partition("=")
            if not sep or not label or not logs:
                ap.error(f"--baseline needs LABEL=LOG, got {spec!r}")
            logs_of[label] = logs.split(",")
            baselines[label] = parse(logs_of[label])
            counts[label] = len(baselines[label])
        if a.ceiling:
            ceiling = read_ceiling(a.ceiling, a.family)
            if ceiling:
                baselines["ceiling"] = ceiling
                counts["ceiling"] = len(ceiling)
        candidate = parse(a.candidate.split(","))
        notes, stale = base_check(logs_of, a.candidate.split(","))
    except (OSError, TruncatedLog) as e:
        print(f"baseline-diff: {e}", file=sys.stderr)
        return 2
    counts["candidate"] = len(candidate)
    if not candidate or not all(baselines.values()):
        print("baseline-diff: a side has no PASSED/FAILED lines; run pytest with -rA", file=sys.stderr)
        return 2
    buckets = sort_results(baselines, candidate)
    if stale and a.allow_base_mismatch:
        notes = [n + " (compared anyway: --allow-base-mismatch)" if n.startswith("STALE BASE:") else n for n in notes]
    text = "".join(n + "\n" for n in notes) + ("\n" if notes else "") + summary(list(baselines), buckets, counts)
    if a.out:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "summary.md").write_text(text)
        for k, v in buckets.items():
            (out / f"{k}.txt").write_text("".join(n + "\n" for n in v))
    sys.stdout.write(text)
    if stale and a.strict and not a.allow_base_mismatch:
        print("baseline-diff: stale base; no per-test lines, exit 3 (pass --allow-base-mismatch to compare anyway)")
        return 3
    for node in buckets["regression"]:
        print(f"REGRESSION {node}")
    fail_missing = a.fail_on_missing or a.strict
    fail_new = a.fail_on_no_baseline or a.strict
    if fail_missing:
        for node in buckets["missing"]:
            print(f"MISSING {node}")
    if fail_new:
        for node in buckets["no-baseline"]:
            print(f"NO-BASELINE {node}")
    blocked = buckets["regression"] or (fail_missing and buckets["missing"]) or (fail_new and buckets["no-baseline"])
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
