#!/usr/bin/env python3
"""Compare a proof's GitHub Actions run with a base run: which failing tests are new, already failing, fixed or missing.

  python3 scripts/ci_compare.py <proof-run-id> [--repo owner/name] [--base <run-id>] [--known <file>] [--json]

Reads only GitHub REST through `gh api`. Steps: read the proof run (workflow, head sha, jobs); choose a base (unless
--base): a completed run of the same workflow on the head commit's first parent that covers the proof's test jobs and
ran them, else the newest such run whose head sha is an ancestor of the proof's (REST compare), and print which and
why; refuse (exit 2) when either run is in progress, when no candidate base covers the proof's test jobs (for example
it ran 1 of 8 shards, or it stopped in setup before pytest and has no result for them), or when a test log is
truncated; download each test job's log (cached under $TMPDIR/ci-compare/<repo>/<run>/); and sort the union of each
run's jobs with env/baseline-diff.py, which also reads statuses from pytest's verbose progress lines.

Jobs: only the base must cover the proof. A proof test job the base lacks is "proof-only" when the base ran no job
of its family (name with shard numbers and a trailing "(os)" dropped), and is reported, its failures counting as
no-baseline; it is a refusal when the base ran siblings of it (shard 1 of 8 against 8 of 8), or shares no test job
with the proof. A job group (name with shard numbers dropped, so "(ubuntu-latest)" and "(macos-latest)" stay apart)
the proof ran is compared with EVERY base job of that same group, not only the shards the proof ran: a proof that ran
shards 1-4 of 32 reads all 32 base shards of that group (and none of another OS's), because the tests move between
shards. A base group that lacks a shard its own "n / total" names promise (a skipped, never-run or cancelled shard) is
a refusal, never a smaller union that reports false "no baseline" ids. A candidate whose job never printed a test result — it stopped in setup, as when the proof workflow
finds no `Proof:` trailer — has NO-RESULT for that job (green 3A) and is passed over for the next candidate rather
than compared. A group the proof ran only some shards of is "partial": its tests are not assessed as missing (the base's other shards
may hold them), and the partial group is listed and counted on the final line. Skipped or never-run jobs
and unexpanded matrix names ("${{ matrix.x }}") count as absent.

A job is a test job when its log holds pytest output, or its name is a shard ("unit shard 1 / 8 (...)"). Aggregate
jobs such as "unit" have no pytest output and are ignored.

Buckets: new = a failure that passed on the base (regression) or ran on no base run (no-baseline), minus the --known
list; already failing; fixed; missing (passed on the base, absent on the proof); known red (a new failure that is on
the --known list: one test id per line, "#" comments allowed).
Per-job: every new and missing id is listed with the proof jobs it failed on (missing: the base jobs it passed on),
with a "new by job" count table, so OS-scoped failures show. Classification is per job group (job name with shard
numbers dropped): a proof job is compared with the base jobs of the same group, so a test that fails on proof macOS is
"already failing" only if it failed on base macOS; a proof-only group falls back to the union of all base test jobs.
A proof-only group's failure that the base had only on other jobs is "already failing elsewhere" (listed with both
job lists, counted on the final line when non-zero, never blocking).
Exit 0: nothing new and nothing missing. Exit 1: new failures or missing tests. Exit 2: bad input or refusal.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "baseline_diff", Path(__file__).resolve().parent.parent / "env" / "baseline-diff.py")
bd = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(bd)

DEFAULT_REPO = "banodoco/astrid-agent"
SHARD = re.compile(r"shard\s*\d+\s*/\s*\d+", re.I)
SHOW = 20          # ids listed for the non-"new" buckets
CANDIDATE_RUNS = 100
ANCESTOR_CHECKS = 30


class Refusal(Exception):
    """Bad input or a run that cannot be compared (exit 2)."""


class GhError(Exception):
    pass


_ESCAPES = re.compile(
    r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"          # OSC: ESC ] ... BEL or ST (titles, hyperlinks)
    r"|\x1b[PX^_].*?\x1b\\"                          # DCS, SOS, PM, APC strings
    r"|\x1b\[[0-?]*[ -/]*[@-~]"                       # CSI: colours, cursor movement, erase
    r"|\x1b[()*+][0-9A-Za-z]"                         # character-set selection
    r"|\x1b[@-Z\\-_]"                                 # any other two-byte escape
    r"|\x1b",                                          # a stray ESC
    re.S)


def strip_terminal_escapes(text):
    """`text` without ANSI/OSC terminal escape sequences. A CI log carries them (colour from a tool, a terminal title, a
    progress bar), and a test id with `ESC[32mPASSED ESC[0m` around its status is not a test id to the readers."""
    return _ESCAPES.sub("", text)


class Gh:
    """The only network surface: REST through the gh CLI. Tests substitute an object with the same two methods.

    Current `gh` refuses to print a response that contains terminal escape sequences (every CI job log can) unless asked
    with `--allow-escape-sequences`; older `gh` has no such flag. Each call is made as-is and, if `gh` refuses for that
    reason, once more with the flag. Output is read as bytes: a log is decoded with replacement (and stripped of escapes),
    an artifact stays the exact bytes."""

    def _get(self, path):
        path = "/" + path.lstrip("/")
        r = subprocess.run(["gh", "api", path], capture_output=True)
        if r.returncode != 0 and b"--allow-escape-sequences" in r.stderr:
            r = subprocess.run(["gh", "api", "--allow-escape-sequences", path], capture_output=True)
        if r.returncode != 0:
            raise GhError(f"gh api {path}: {r.stderr.decode('utf-8', 'replace').strip()[:300]}")
        return path, r.stdout

    def api(self, path):
        path, out = self._get(path)
        try:
            return json.loads(out)
        except ValueError as e:
            raise GhError(f"gh api {path}: not JSON ({e})")

    def job_log(self, repo, job_id):
        raw = self._get(f"/repos/{repo}/actions/jobs/{job_id}/logs")[1]
        return strip_terminal_escapes(raw.decode("utf-8", errors="replace"))

    def artifact_zip(self, repo, artifact_id):
        return self._get(f"/repos/{repo}/actions/artifacts/{artifact_id}/zip")[1]


def _api(gh, path):
    try:
        return gh.api(path)
    except GhError as e:
        raise Refusal(str(e))


def read_run(gh, repo, run_id):
    run = _api(gh, f"repos/{repo}/actions/runs/{run_id}")
    jobs, page = [], 1
    while True:
        got = _api(gh, f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100&page={page}").get("jobs", [])
        jobs += got
        if len(got) < 100:
            break
        page += 1
    return {"id": int(run["id"]), "name": run.get("name"), "workflow_id": run.get("workflow_id"),
            "sha": run["head_sha"], "status": run.get("status"), "conclusion": run.get("conclusion"),
            "created": run.get("created_at") or "", "jobs": jobs}


def require_done(run, label):
    live = [j["name"] for j in run["jobs"] if j.get("status") != "completed"]
    if run["status"] != "completed" or live:
        extra = f" (jobs still running: {', '.join(live)})" if live else ""
        raise Refusal(f"{label} run {run['id']} is {run['status']}, not completed{extra}; wait for it to finish")


def _usable(job):
    """A job that ran. Skipped or never-run jobs, and unexpanded matrix names ("${{ matrix.x }}"), count as absent."""
    return job.get("conclusion") not in ("skipped", None) and "${{" not in job["name"]


def family(name):
    """A job's family: shard numbers and the trailing "(os)" or "(version)" are dropped, so "unit shard 3 / 8
    (ubuntu-latest)" and "host-spawn (macos-latest)" name the family of their siblings."""
    name = re.sub(r"shard\s*\d+\s*/\s*\d+", "shard", name, flags=re.I)
    return re.sub(r"\s*\([^()]*\)\s*$", "", name).strip()


def split_jobs(proof_names, base_run):
    """(missing, proof_only). A proof test job the base lacks is proof-only (new in the proof, so its failures have
    no baseline) when the base ran no job of that family; it is missing, and the base is unusable, when the base ran
    other jobs of that family (the base ran shard 1 of 8, the proof 8 of 8)."""
    have = {j["name"] for j in base_run["jobs"] if _usable(j)}
    fams = {family(n) for n in have}
    absent = sorted(set(proof_names) - have)
    return ([n for n in absent if family(n) in fams], [n for n in absent if family(n) not in fams])


_SHARD_INDEX = re.compile(r"shard\s*(\d+)\s*/\s*(\d+)", re.I)


def shard_gaps(proof_names, base_run):
    """The sibling shards a base group's own names promise ("shard 3 / 32" promises shards 1..32 of its group, same
    OS) that the base has no usable job for, for each proof test job group the base ran at all. A base that ran 28 of
    32 shards of a group would otherwise be a quietly smaller union: tests that failed on a missing shard read as
    "no baseline"."""
    have = {j["name"] for j in base_run["jobs"] if _usable(j)}
    ran = {job_key(n) for n in have}
    gaps = set()
    for name in proof_names:
        m = _SHARD_INDEX.search(name)
        if not m or job_key(name) not in ran:
            continue
        for i in range(1, int(m.group(2)) + 1):
            sibling = name[:m.start(1)] + str(i) + name[m.end(1):]
            if sibling not in have:
                gaps.add(sibling)
    return gaps


def missing_jobs(proof_names, base_run):
    """The proof's test jobs (and the sibling shards of their groups) the base has no usable job for."""
    gone, only = split_jobs(proof_names, base_run)
    if not set(proof_names) - set(only):
        return sorted(proof_names)  # nothing in common: the base is no baseline at all
    return sorted(set(gone) | shard_gaps(proof_names, base_run))


def group_jobs(proof_names, run):
    """{job name: job} for the run's usable jobs in a job group (job_key) the proof ran: the proof's own jobs and the
    sibling shards it did not run, of the same OS only."""
    keys = {job_key(n) for n in proof_names}
    return {j["name"]: j for j in run["jobs"] if _usable(j) and job_key(j["name"]) in keys}


def no_result_jobs(gh, repo, run, proof_names, cache_root):
    """The proof test jobs this run has a job for that never printed a test result, because the run stopped in
    setup (`expected exactly one Proof: trailer`, a cancelled install). Green 3A reads such a job as NO-RESULT,
    never as a green run whose tests are missing, so the run is passed over for the next candidate base instead of
    ending the comparison. A job the run has no job of that name for at all is not one of these: that is
    `missing_jobs`' own case."""
    jobs = group_jobs(proof_names, run)
    return sorted(n for n, job in jobs.items() if not _has_pytest(get_log(gh, repo, run, job, cache_root)))


def _candidates_for_sha(gh, repo, workflow_id, sha, exclude):
    data = _api(gh, f"repos/{repo}/actions/workflows/{workflow_id}/runs?head_sha={sha}&status=completed&per_page=100")
    runs = [r for r in data.get("workflow_runs", [])
            if r["id"] != exclude and r.get("conclusion") in ("success", "failure")]
    return sorted(runs, key=lambda r: (r.get("created_at") or "", r["id"]), reverse=True)


def candidate_bases(gh, repo, proof):
    """Yield (run summary, reason) newest first: the first parent's runs, then the nearest ancestors' runs."""
    commit = _api(gh, f"repos/{repo}/commits/{proof['sha']}")
    parents = [p["sha"] for p in commit.get("parents", [])]
    seen = set()
    if parents:
        for r in _candidates_for_sha(gh, repo, proof["workflow_id"], parents[0], proof["id"]):
            seen.add(r["id"])
            yield r, "first parent"
    data = _api(gh, f"repos/{repo}/actions/workflows/{proof['workflow_id']}/runs?status=completed"
                    f"&per_page={CANDIDATE_RUNS}")
    verdict, checks = {}, 0
    for r in sorted(data.get("workflow_runs", []), key=lambda r: (r.get("created_at") or "", r["id"]), reverse=True):
        sha = r["head_sha"]
        if r["id"] in seen or r["id"] == proof["id"] or sha == proof["sha"] or r.get("conclusion") not in ("success", "failure"):
            continue
        if sha not in verdict:
            if checks >= ANCESTOR_CHECKS:
                break
            checks += 1
            try:
                cmp = gh.api(f"repos/{repo}/compare/{sha}...{proof['sha']}")
                verdict[sha] = cmp.get("status") in ("ahead", "identical")
            except GhError:
                verdict[sha] = False
        if verdict[sha]:
            seen.add(r["id"])
            yield r, "nearest ancestor"


def choose_base(gh, repo, proof, proof_names, cache_root):
    """The newest candidate base that covers the proof's test jobs and ran them, with the reason; Refusal when none
    does."""
    first_missing = None
    for summary, reason in candidate_bases(gh, repo, proof):
        run = read_run(gh, repo, summary["id"])
        if run["status"] != "completed":
            continue
        gone = (missing_jobs(proof_names, run)
                or no_result_jobs(gh, repo, run, proof_names, cache_root))
        if not gone:
            return run, reason
        if first_missing is None:
            first_missing = (run, gone)
    if first_missing:
        run, gone = first_missing
        raise Refusal(f"no usable base: the newest candidate, run {run['id']} ({run['sha'][:8]}), has no test "
                      f"result for {', '.join(gone)}; pass --base <run-id> to choose one")
    raise Refusal(f"no completed run of workflow {proof['name']!r} found on the first parent or an ancestor of "
                  f"{proof['sha'][:8]}; pass --base <run-id>")


def _slug(text):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_")[:80] or "job"


def get_log(gh, repo, run, job, cache_root):
    path = Path(cache_root, "ci-compare", _slug(repo), str(run["id"]), f"{_slug(job['name'])}-{job['id']}.log")
    if path.is_file() and path.stat().st_size:
        return path
    try:
        text = strip_terminal_escapes(gh.job_log(repo, job["id"]))
    except GhError as e:
        raise Refusal(str(e))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_text(text)
    os.replace(tmp, path)
    return path


def _has_pytest(path):
    for raw in Path(path).read_text(errors="replace").splitlines():
        line = bd._STAMP.sub("", raw.removeprefix("﻿")).strip()
        if bd._HEADER.match(line) or bd._FINAL.match(line) or bd._PROGRESS.match(line) or bd._SUMMARY.match(line):
            return True
    return False


def _has_final(path):
    return any(bd._FINAL.match(bd._STAMP.sub("", raw.removeprefix("﻿")).strip())
               for raw in Path(path).read_text(errors="replace").splitlines())


def proof_test_logs(gh, repo, run, cache_root):
    """{job name: log path} for the run's test jobs."""
    out = {}
    for job in run["jobs"]:
        if not _usable(job):
            continue
        path = get_log(gh, repo, run, job, cache_root)
        if _has_pytest(path):
            out[job["name"]] = path
        elif SHARD.search(job["name"]):
            raise Refusal(f"job {job['name']!r} of run {run['id']} has no pytest output (conclusion "
                          f"{job.get('conclusion')}); it never ran its tests")
    if not out:
        raise Refusal(f"run {run['id']} has no job with pytest output")
    return out


def base_test_logs(gh, repo, run, names, cache_root):
    """{job name: log path} for every base test job in a group the proof ran, including the shards the proof did
    not run (see group_jobs). A proof-only job has no base job and is absent."""
    out = {}
    for name, job in sorted(group_jobs(names, run).items()):
        path = get_log(gh, repo, run, job, cache_root)
        if not _has_pytest(path):
            raise Refusal(f"job {name!r} of base run {run['id']} has no pytest output")
        out[name] = path
    return out


def check_complete(side, run_id, logs):
    for name, path in sorted(logs.items()):
        if not _has_final(path):
            raise Refusal(f"log of job {name!r} in {side} run {run_id} is truncated (no pytest final result line); "
                          "the job was cancelled, timed out or cut off")


def read_known(path):
    ids = set()
    for line in Path(path).read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            ids.add(line)
    return ids


def job_key(name):
    """What a job is compared against: its name with shard numbers dropped, so a test that moved between shards stays
    in its group but "(macos-latest)" and "(ubuntu-latest)" stay apart."""
    return SHARD.sub("shard", name)


def _in(node, ids):
    return node in ids or node.split(" SUBFAILED(")[0] in ids


def classify(base_logs, proof_logs, known):
    """Sort per job group: a proof job group (job_key) is compared with the base jobs of the same group; a group the
    base has no job for (a proof-only job) is compared with the union of all base test jobs. So a test that fails on
    proof macOS is "already failing" only if it failed on base macOS, not merely on some other base job.
    Also returns per-job detail: the proof jobs each id failed on, and for missing ids the base jobs it passed on."""
    base_jobs = {n: bd.parse([str(p)]) for n, p in base_logs.items()}
    proof_jobs = {n: bd.parse([str(p)]) for n, p in proof_logs.items()}
    if not any(proof_jobs.values()) or not any(base_jobs.values()):
        raise Refusal("a side has no test results")
    groups = {}
    for n in proof_jobs:
        groups.setdefault(job_key(n), []).append(n)
    bkeys = {}
    for n in base_jobs:
        bkeys.setdefault(job_key(n), []).append(n)

    def union(names, by_job):
        out = {}
        for n in names:
            for node, st in by_job[n].items():
                if out.get(node) != bd.FAIL:
                    out[node] = st
        return out

    pooled = {k: set() for k in ("regression", "no-baseline", "preexisting", "fixed", "missing")}
    elsewhere = set()
    partial = {}
    for key, names in groups.items():
        base = union(bkeys.get(key) or list(base_jobs), base_jobs)
        part = bd.sort_results({"base": base}, union(names, proof_jobs))
        if not bkeys.get(key):  # proof-only group: failing on the union means failing on some other base job group
            elsewhere.update(part["preexisting"])
            part = {**part, "preexisting": []}
        # A group the proof ran only some shards of cannot lose a test: the base's other shards hold it. Report it.
        assessed = bool(bkeys.get(key)) and set(bkeys[key]) <= set(names)
        if bkeys.get(key) and not assessed:
            partial[key] = {"proof_jobs": sorted(names), "base_jobs": sorted(bkeys[key])}
        for k, v in part.items():
            if k != "missing" or assessed:
                pooled[k].update(v)
    regression = sorted(pooled["regression"])
    nobase = sorted(pooled["no-baseline"] - pooled["regression"])
    newall = sorted(set(regression) | set(nobase))
    red = [n for n in newall if _in(n, known)]
    new = [n for n in newall if n not in red]
    failing = sorted(pooled["preexisting"] - set(newall))
    away = sorted(elsewhere - set(newall) - set(failing))
    fixed = sorted(pooled["fixed"] - set(newall) - set(failing) - set(away))
    missing = sorted(pooled["missing"])

    def failed_on(node):
        return sorted(n for n, r in proof_jobs.items() if r.get(node) == bd.FAIL)

    def passed_on(node):
        return sorted(n for n, r in base_jobs.items() if r.get(node) == bd.PASS)

    def failed_base(node):
        return sorted(n for n, r in base_jobs.items() if r.get(node) == bd.FAIL)

    jobs = {"already_failing_elsewhere": {n: {"proof_jobs": failed_on(n), "base_jobs": failed_base(n)} for n in away},
            "new": {n: failed_on(n) for n in new}, "known_red": {n: failed_on(n) for n in red},
            "already_failing": {n: failed_on(n) for n in failing}, "missing": {n: passed_on(n) for n in missing}}
    by_job = {}
    for n in new:
        for j in jobs["new"][n]:
            by_job[j] = by_job.get(j, 0) + 1
    return {"new": new, "known_red": red, "already_failing": failing, "fixed": fixed, "missing": missing,
            "already_failing_elsewhere": away, "partial_groups": dict(sorted(partial.items())), "regression": [n for n in regression if n in new], "no_baseline": [n for n in nobase if n in new],
            "jobs": jobs, "new_by_job": dict(sorted(by_job.items(), key=lambda kv: (-kv[1], kv[0])))}


def ruling_line(proof, base, reason, res, known_used):
    line = (f"ci compare: proof {proof['id']} vs base {base['id']} ({base['sha'][:8]}, {reason}): new {len(res['new'])}, "
            f"already failing {len(res['already_failing'])}, fixed {len(res['fixed'])}, missing {len(res['missing'])}")
    if res["already_failing_elsewhere"]:
        line += f", already failing elsewhere {len(res['already_failing_elsewhere'])}"
    if res["partial_groups"]:
        line += f", partial groups {len(res['partial_groups'])}"
    return line + (f", known red {len(res['known_red'])}" if known_used else "")


def render(proof, base, reason, res, known_used):
    lines = [f"proof run {proof['id']} ({proof['name']}, {proof['sha'][:8]})",
             f"base run  {base['id']} ({base['sha'][:8]}): {reason}"]
    if res.get("proof_only_jobs"):
        lines.append(f"proof-only jobs: {', '.join(res['proof_only_jobs'])} (compared with all the base's test jobs)")
    for key, d in res["partial_groups"].items():
        lines.append(f"partial group {key!r}: the proof ran {len(d['proof_jobs'])} of the base's {len(d['base_jobs'])} "
                     "jobs; compared with all of them, missing tests not assessed")
    lines.append("")
    lines.append(f"new ({len(res['new'])}): regressions {len([n for n in res['new'] if n in res['regression']])}, "
                 f"no baseline {len([n for n in res['new'] if n in res['no_baseline']])}")
    if res["new_by_job"]:
        lines.append("new by job: " + ", ".join(f"{j}: {c}" for j, c in res["new_by_job"].items()))
    lines += [f"  {n}  [{', '.join(res['jobs']['new'][n])}]" for n in res["new"]]
    others = [("already failing", "already_failing"), ("fixed", "fixed"), ("missing", "missing")]
    if known_used:
        others.insert(0, ("known red", "known_red"))
    if res["already_failing_elsewhere"]:
        ids = res["already_failing_elsewhere"]
        lines.append(f"already failing elsewhere ({len(ids)}; failed only on other base jobs, not blocking):")
        for n in ids:
            d = res["jobs"]["already_failing_elsewhere"][n]
            lines.append(f"  {n}  proof: [{', '.join(d['proof_jobs'])}]  base: [{', '.join(d['base_jobs'])}]")
    for title, key in others:
        ids = res[key]
        lines.append(f"{title} ({len(ids)})" + (f", first {SHOW}:" if len(ids) > SHOW else ":" if ids else ""))
        detail = res["jobs"].get(key, {})
        lines += [f"  {n}" + (f"  [{', '.join(detail[n])}]" if key in ("missing", "known_red") and n in detail else "")
                  for n in ids[:SHOW]]
    lines += ["", ruling_line(proof, base, reason, res, known_used)]
    return "\n".join(lines)


def run(args, gh, cache_root):
    repo = args.repo
    proof = read_run(gh, repo, args.proof)
    require_done(proof, "proof")
    proof_logs = proof_test_logs(gh, repo, proof, cache_root)
    names = sorted(proof_logs)
    known = read_known(args.known) if args.known else set()
    if args.base:
        base = read_run(gh, repo, args.base)
        require_done(base, "base")
        gone = missing_jobs(names, base)
        if gone:
            raise Refusal(f"base run {base['id']} lacks the proof's test jobs (or sibling shards of their groups): "
                          f"{', '.join(gone)}")
        reason = "given with --base"
    else:
        base, reason = choose_base(gh, repo, proof, names, cache_root)
        require_done(base, "base")
    base_logs = base_test_logs(gh, repo, base, names, cache_root)
    only = sorted(set(names) - set(base_logs))
    proof_logs = {n: p for n, p in proof_logs.items()}
    check_complete("proof", proof["id"], proof_logs)
    check_complete("base", base["id"], base_logs)
    try:
        res = classify(base_logs, proof_logs, known)
    except bd.TruncatedLog as e:
        raise Refusal(str(e))
    res["proof_only_jobs"] = only
    return proof, base, reason, res, bool(args.known)


def main(argv=None, gh=None, cache_root=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proof", help="the proof's GitHub Actions run id, or its run URL (which also names the repo)")
    ap.add_argument("--repo", default=None, metavar="owner/name",
                    help=f"default: the repo in a run URL, else {DEFAULT_REPO}")
    ap.add_argument("--base", type=int, metavar="RUN_ID", help="compare against this run instead of choosing one")
    ap.add_argument("--known", metavar="FILE", help="test ids (one per line, # comments) that are known red")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    m = re.fullmatch(r"(?:https?://github\.com/([\w.-]+/[\w.-]+)/actions/runs/)?(\d+)(?:[/?#].*)?", args.proof)
    if not m:
        print(f"ci compare: bad proof run {args.proof!r}", file=sys.stderr)
        return 2
    args.proof = int(m.group(2))
    if args.repo and m.group(1) and args.repo != m.group(1):
        print(f"ci compare: --repo {args.repo} disagrees with the run URL's {m.group(1)}", file=sys.stderr)
        return 2
    args.repo = args.repo or m.group(1) or DEFAULT_REPO
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
        print(f"ci compare: bad --repo {args.repo!r}", file=sys.stderr)
        return 2
    try:
        proof, base, reason, res, known_used = run(
            args, gh or Gh(), cache_root or os.environ.get("TMPDIR") or tempfile.gettempdir())
    except (Refusal, OSError) as e:
        print(f"ci compare: refused: {e}", file=sys.stderr)
        return 2
    code = 1 if res["new"] or res["missing"] else 0
    if args.json:
        print(json.dumps({"repo": args.repo, "proof": proof["id"], "proof_sha": proof["sha"], "base": base["id"],
                          "base_sha": base["sha"], "reason": reason, "proof_only_jobs": res["proof_only_jobs"], "buckets": {k: v for k, v in res.items() if k != "proof_only_jobs"}, "exit": code,
                          "ruling": ruling_line(proof, base, reason, res, known_used)}, indent=2))
    else:
        print(render(proof, base, reason, res, known_used))
    return code


if __name__ == "__main__":
    sys.exit(main())
