"""Readers for the structured test-result artifacts the product workflows upload, for `scripts/landing_verdict.py`.

Each reader turns one artifact file (untrusted bytes: the pull request controls its workflow) into

    (ids, problems, flaky)

`ids` maps a test identity to `PASS` or `FAIL`; a skipped test has no identity, exactly as a skipped pytest test prints no
id, so a test that passed on the base and is skipped now is *missing*, never quietly green. `problems` are conditions that
mean the file shows less than the run did: a setup, collection or import error (a test that never got to run), a suite that failed to load, a report that does not account for its own totals. The evaluator treats any problem
as no result (`missing_coverage`), so an error is never a failure the base can be said to have had. `flaky` names the ids that passed only on a retry; they count as
`FAIL`, because a retry to green is not a pass.

Formats, each verified against the real artifacts of banodoco/astrid-runtime#226, astrid-app#604 and VibeComfy#266
(scripts/fixtures/landing/):

  junit         pytest `--junitxml`: <testsuites><testsuite><testcase classname name>, a <failure>/<error> child fails it
  vitest        Vitest `--reporter=json`: testResults[].assertionResults[] {fullName, status}
  playwright    Playwright JSON: suites[].specs[].tests[] {projectName, status expected|unexpected|flaky|skipped}, stats
  parity        VibeComfy canonical-parity report: items[] {id, status pass|fail|missing|extra}
  strict-ready  VibeComfy strict-ready gate log: the `check_strict_ready_templates --json` object (targets, diagnostics)
"""
import fnmatch
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile

PASS, FAIL = "passed", "failed"  # the same values env/baseline-diff.py uses
MAX_MEMBER = 256 * 1024 * 1024
MAX_TOTAL = 512 * 1024 * 1024
_WORK = re.compile(r"^.*?/work/[^/]+/[^/]+/")


def _relative(path):
    """A runner's absolute path as repository-relative, so two runners name one test one way."""
    return _WORK.sub("", path or "")


def _merge(ids, node, status):
    if ids.get(node) != FAIL:
        ids[node] = status


def parse_junit(name, data):
    text = data.decode("utf-8", "replace")
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        return {}, [f"{name}: a DOCTYPE or ENTITY declaration is refused"], []
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return {}, [f"{name}: not well-formed XML ({e})"], []
    ids, problems, errored = {}, [], []
    suites = list(root.iter("testsuite"))
    if not suites:
        return {}, [f"{name}: no testsuite element"], []
    for suite in suites:
        cases = suite.findall("testcase")
        shown = sum(1 for c in cases if c.find("error") is not None)
        declared = int(suite.get("errors") or 0)
        if declared > shown:
            problems.append(f"{name}: suite {suite.get('name') or '?'} reports {declared} error(s), {shown} shown")
        if suite.get("tests") is not None and int(suite.get("tests")) != len(cases):
            problems.append(f"{name}: suite {suite.get('name') or '?'} reports {suite.get('tests')} tests but holds "
                            f"{len(cases)} (a partial or truncated report)")
    results = []
    for case in root.iter("testcase"):
        node = f"{case.get('classname')}::{case.get('name')}" if case.get("classname") else str(case.get("name"))
        if case.find("skipped") is None:
            results.append((node, case.find("error") is not None, case.find("failure") is not None))
    ran = {node for node, error, _ in results if not error}
    for node, error, failure in results:
        if error and node not in ran:
            errored.append(node)  # errored before it could run (setup, collection, import): no result
        else:
            _merge(ids, node, FAIL if error or failure else PASS)  # an error after a recorded result is a failure
    if errored:
        problems.append(f"{name}: {len(errored)} test(s) errored in setup, teardown, collection or import, so they did "
                        f"not run to a result: {', '.join(sorted(errored)[:5])}{' ...' if len(errored) > 5 else ''}")
    return ids, problems, []


def parse_vitest(name, data):
    try:
        report = json.loads(data)
        results = report["testResults"]
    except (ValueError, KeyError, TypeError) as e:
        return {}, [f"{name}: not a Vitest JSON report ({e})"], []
    ids, problems, seen = {}, [], 0
    for suite in results:
        rel = _relative(suite.get("name"))
        shown = suite.get("assertionResults") or []
        seen += len(shown)
        if suite.get("status") == "failed" and not shown:
            problems.append(f"{name}: suite {rel} failed to load, so its tests did not run")
            continue
        failed_here = False
        for a in shown:
            status = a.get("status")
            if status in ("passed", "failed"):
                _merge(ids, f"{rel}::{a.get('fullName') or a.get('title')}", PASS if status == "passed" else FAIL)
                failed_here = failed_here or status == "failed"
        if suite.get("status") == "failed" and not failed_here:
            problems.append(f"{name}: suite {rel} failed with no failing test (a hook or teardown error)")
    total = report.get("numTotalTests")
    if total is not None and total != seen:
        problems.append(f"{name}: the report counts {total} tests but lists {seen} (a partial or truncated report)")
    return ids, problems, []


def _playwright_specs(suite, titles):
    here = titles + ([suite["title"]] if suite.get("title") and suite.get("title") != suite.get("file") else [])
    for spec in suite.get("specs", ()):
        yield spec, here
    for child in suite.get("suites", ()):
        yield from _playwright_specs(child, here)


def parse_playwright(name, data):
    try:
        report = json.loads(data)
        suites, stats = report["suites"], report["stats"]
    except (ValueError, KeyError, TypeError) as e:
        return {}, [f"{name}: not a Playwright JSON report ({e})"], []
    ids, problems, flaky = {}, [], []
    if report.get("errors"):
        problems.append(f"{name}: the run reported {len(report['errors'])} global error(s) (load or setup)")
    for top in suites:
        for spec, titles in _playwright_specs(top, []):
            for test in spec.get("tests", ()):
                node = f"{spec.get('file') or top.get('file')}::{' > '.join(titles + [spec['title']])}"
                if test.get("projectName"):
                    node += f" [{test['projectName']}]"
                status = test.get("status")
                if status == "expected":
                    _merge(ids, node, PASS)
                elif status in ("unexpected", "flaky"):
                    _merge(ids, node, FAIL)
                    if status == "flaky":
                        flaky.append(node)
    counted = sum(int(stats.get(k) or 0) for k in ("expected", "unexpected", "flaky"))
    if len(ids) != counted:
        problems.append(f"{name}: {len(ids)} test identities read but stats count {counted} "
                        "(a partial report, or tests sharing one identity)")
    return ids, problems, sorted(flaky)


def parse_parity(name, data):
    try:
        items = json.loads(data)["items"]
    except (ValueError, KeyError, TypeError) as e:
        return {}, [f"{name}: not a canonical-parity report ({e})"], []
    ids = {}
    for item in items:
        status = item.get("status")
        if status == "pass":
            _merge(ids, item["id"], PASS)
        elif status in ("fail", "missing", "extra", "mismatch"):
            _merge(ids, item["id"], FAIL)
    return ids, [], []


def parse_strict_ready(name, data):
    text = data.decode("utf-8", "replace")
    decoder, report = json.JSONDecoder(), None
    for m in re.finditer(r"^\{", text, re.M):
        try:
            obj, _ = decoder.raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict) and "targets" in obj:
            report = obj
            break
    if report is None:
        return {}, [f"{name}: no strict-ready JSON report in the log"], []
    ids, problems = {}, []
    targets = report["targets"]
    if report.get("target_count") != len(targets):
        problems.append(f"{name}: {len(targets)} targets read but the report counts {report.get('target_count')}")
    for target in targets:
        _merge(ids, target["ready_id"], PASS if target.get("ok") else FAIL)
    for d in report.get("diagnostics", ()):
        if d.get("enforced") and d.get("severity") == "error":
            tag = hashlib.sha256(str(d.get("message")).encode()).hexdigest()[:8]
            _merge(ids, f"{d.get('ready_id')}::{d.get('code')}::{tag}", FAIL)
    return ids, problems, []


FORMATS = {"junit": parse_junit, "vitest": parse_vitest, "playwright": parse_playwright, "parity": parse_parity,
           "strict-ready": parse_strict_ready}


def members(zip_bytes, pattern="*"):
    """[(member name, bytes)] of the files in an artifact zip that match `pattern`, bounded against a zip bomb."""
    out, total = [], 0
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for info in z.infolist():
            if info.is_dir() or not fnmatch.fnmatch(info.filename.rsplit("/", 1)[-1], pattern):
                continue
            total += info.file_size
            if info.file_size > MAX_MEMBER or total > MAX_TOTAL:
                raise ValueError(f"artifact member {info.filename} is too large to read")
            out.append((info.filename, z.read(info)))
    return out


def read_artifact(fmt, zip_bytes, pattern="*"):
    """(ids, problems, flaky) of every matching file of one artifact; no matching file is itself a problem."""
    parse = FORMATS[fmt]
    ids, problems, flaky = {}, [], []
    try:
        files = members(zip_bytes, pattern)
    except (zipfile.BadZipFile, ValueError) as e:
        return {}, [f"artifact is not readable: {e}"], []
    if not files:
        return {}, [f"artifact has no file matching {pattern!r}"], []
    for filename, data in files:
        got, bad, flaked = parse(filename, data)
        for node, status in got.items():
            _merge(ids, node, status)
        problems += bad
        flaky += flaked
    return ids, problems, flaky
