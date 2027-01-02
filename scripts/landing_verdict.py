#!/usr/bin/env python3
"""The one `landing / no-regressions` evaluator: may this exact pull request candidate land on a release branch?

  python3 scripts/landing_verdict.py --repo owner/name --pr N [--policy ci/required-checks.json]
         [--candidate-run ID ...] [--base-run ID ...] [--shadow] [--out evidence.json]

CI owns the comparison (this script), a trusted publisher posts the result (`scripts/publish_landing_verdict.py`), GitHub
enforces it and the Lead broker consumes it. Product jobs stay diagnostic and may stay red. The evaluator reads GitHub REST
through `gh api` and job logs as text; it never runs candidate code, so it needs no write credential.

Pass condition (agent/shared/workstreams/release.md#land-continuously, green.md 3A):
  1. Pin (repo, PR, base ref, B, H, T, policy, run ids, attempts). B is the base branch's live tip, H the PR head, T H's
     tree. B must be an ancestor of H (else `stale_base`); every job the verdict relies on must show, in its own log, a
     checkout of exactly H or a merge of H into exactly B; the base evidence must be completed runs for exactly B on the
     base branch, never "last green" or an arbitrary older run. A job is read only from the workflow and trigger its
     inventory entry names, so one trigger's skipped job never overwrites another's.
  2. Prove coverage before comparing. Against the trusted inventory (ci/required-checks.json, never the PR's): every hard
     and comparable job present with the expected count, completed (not skipped, cancelled or timed out), logs complete,
     tests collected, ids named by the job's own -rA log or results artifact (no conclusion stand-in; a test that errored
     before it ran is no result). Anything else is `missing_coverage` (NO-RESULT), never inherited. A run still in progress is
     `waiting_for_evidence`.
  3. Compare identities, not counts: per (job family, test id) `new = 0`, `unexplained missing = 0`, every hard check
     `success`, and a ceiling (ci/*-ceiling.tsv at B) only ever shrinks: a failure not on it is re-entry, and a PR that
     adds a row to it is refused. A failure the completed base also had is inherited only under the policy's recorded
     `inherited_red` decision (exact entries scoped to this repository and base ref), judged after coverage, freshness
     and new failures; a test that passed on any same-commit base run is never a failure the base had.
  4. Emit one evidence record bound to the exact tuple and a compact `external_id`:
        landing-verdict/v1|repo=<owner/repo>|pr=<n>|base_ref=<ref>|base=<B>|head=<H>|tree=<T>
     whose first summary line is `verdict_reason=<ok|waiting_for_evidence|stale_base|new_failure|missing_coverage|
     hard_gate|authority>`.

`--shadow` evaluates and prints the exact verdict and evidence without any publication path: its evidence is marked
`mode: shadow`, and the publisher refuses it. Exit 0: ok. 1: refused. 2: bad input or a read that failed. 3: waiting for
evidence (try again when the runs finish).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _load(name, path):
    """Load a sibling script once per process: every script that needs `name` gets the same module object, so the exception
    classes one raises are the ones another catches."""
    path = Path(path).resolve()
    known = sys.modules.get(name)
    if known is not None and Path(getattr(known, "__file__", "") or "").resolve() == path:
        return known
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bd = _load("baseline_diff", _HERE.parent / "env" / "baseline-diff.py")
cc = _load("ci_compare", _HERE / "ci_compare.py")
la = _load("landing_artifacts", _HERE / "landing_artifacts.py")
wp = _load("workflow_paths", _HERE / "workflow_paths.py")

SCHEMA = "landing-verdict/v1"
CHECK_NAME = "landing / no-regressions"
DEFAULT_POLICY = _HERE.parent / "ci" / "required-checks.json"
# Most blocking first: the reason a refusal reports when several hold.
PRIORITY = ("authority", "stale_base", "waiting_for_evidence", "missing_coverage", "hard_gate", "new_failure")
REASONS = ("ok",) + PRIORITY
_SHA = r"[0-9a-f]{40}"
EXTERNAL_ID = re.compile(rf"^{re.escape(SCHEMA)}\|repo=([\w.-]+/[\w.-]+)\|pr=(\d+)\|base_ref=([^|\s]+)"
                         rf"\|base=({_SHA})\|head=({_SHA})\|tree=({_SHA})$")
USABLE = ("success", "failure")


class Refusal(Exception):
    """Evidence that cannot be read at all (exit 2), as opposed to a verdict."""


def external_id(repo, pr, base_ref, base, head, tree):
    for label, value in (("base", base), ("head", head), ("tree", tree)):
        if not re.fullmatch(_SHA, str(value)):
            raise ValueError(f"{label} must be a full 40-hex sha, got {value!r}")
    return f"{SCHEMA}|repo={repo}|pr={int(pr)}|base_ref={base_ref}|base={base}|head={head}|tree={tree}"


def parse_external_id(text):
    """(repo, pr, base_ref, base, head, tree) of a binding string, or None when it is not exactly that shape."""
    m = EXTERNAL_ID.match(text or "")
    return (m[1], int(m[2]), m[3], m[4], m[5], m[6]) if m else None


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def load_policy(path=DEFAULT_POLICY):
    try:
        policy = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        raise Refusal(f"policy {path}: {e}")
    if not is_policy(policy):
        raise Refusal(f"policy {path} is not a version 2 landing policy")
    return policy


def is_policy(policy):
    """Whether `policy` is a version 2 landing policy whose containers are objects, so no reader meets `.get` on null."""
    return (isinstance(policy, dict) and policy.get("version") == 2 and isinstance(policy.get("landing"), dict)
            and isinstance(policy.get("repositories"), dict))


def repo_policy(policy, repo):
    return policy["repositories"].get(repo)


def policy_sha(policy, repo):
    """The revision a verdict is bound to: the landing rules and this repository's inventory, and nothing else.
    A document that is not a version 2 landing policy has no digest (`ValueError`)."""
    if not is_policy(policy):
        raise ValueError("not a version 2 landing policy")
    return digest({"landing": policy["landing"], "repository": policy["repositories"].get(repo)})


def landing_branch(policy, ref):
    return any(re.search(p, ref or "") for p in policy["landing"]["branches"])


def _match(entry, name):
    return re.fullmatch(entry["job"], name) is not None


def entry_events(policy, entry, side):
    """The triggers a job of `entry` may be read from on one side: its own list, else (for a `scope: candidate` job, which
    exists only on pull requests) pull_request, else the landing defaults."""
    if side == "candidate":
        return entry.get("candidate_events") or (["pull_request"] if entry.get("scope") == "candidate"
                                                 else policy["landing"]["candidate_events"])
    return entry.get("base_events") or policy["landing"]["base_events"]


def classify_job(rp, workflow_file, name):
    """The inventory entry a job of `workflow_file` belongs to; hard before comparable before aggregate before
    qualification_only. A job name alone never classifies: two workflows may both have a `proof` or a `boundary`."""
    for cls in ("hard", "comparable", "aggregate", "qualification_only"):
        for entry in rp["checks"]:
            if entry["class"] == cls and entry["workflow_file"] == workflow_file and _match(entry, name):
                return entry
    return None


DECISION_KEYS = frozenset({"repository", "base_ref", "authority", "scope"})


def inherited_red_covers(policy, repo, base_ref):
    """(True, None) when a recorded decision lets a failure the completed base also had stand for `repo` on `base_ref`,
    else (False, why). The decision is a list of exact entries {repository, base_ref, authority, scope}: null, a truthy
    string, an entry with other or missing keys, a blank field, or an entry for another repository, base ref or scope
    never covers anything."""
    block = policy["landing"].get("inherited_red") or {}
    decision = block.get("decision")
    if decision is None:
        return False, "no inherited-red decision is recorded (landing.inherited_red.decision is null)"
    if not isinstance(decision, list) or not decision:
        return False, "landing.inherited_red.decision is not a list of scoped entries"
    for entry in decision:
        if not isinstance(entry, dict) or set(entry) != DECISION_KEYS \
                or not all(isinstance(entry[k], str) and entry[k].strip() for k in DECISION_KEYS):
            return False, ("an inherited-red decision entry is not exactly {repository, base_ref, authority, scope} "
                           "with a non-blank string for each")
    scope = "completed_base_failure"
    if scope not in block.get("allowed_classes", ()):
        return False, f"landing.inherited_red.allowed_classes does not allow {scope}"
    if not any(e["repository"] == repo and e["base_ref"] == base_ref and e["scope"] == scope for e in decision):
        return False, f"no inherited-red decision is scoped to {repo} on {base_ref} for {scope}"
    return True, None


# ----- reading GitHub ------------------------------------------------------------------------------------------------

def _workflow_file(path):
    return (path or "").rsplit("/", 1)[-1].split("@", 1)[0]


def read_run(gh, repo, run_id, attempt=None):
    """One run and its jobs as GitHub reports them: the latest attempt, or `attempt` (an earlier one, `superseded`)."""
    root = f"repos/{repo}/actions/runs/{run_id}" + (f"/attempts/{attempt}" if attempt else "")
    raw = cc._api(gh, root)
    jobs, page = [], 1
    while True:
        got = cc._api(gh, f"{root}/jobs?per_page=100&page={page}").get("jobs", [])
        jobs += got
        if len(got) < 100:
            break
        page += 1
    return {"id": int(raw["id"]), "name": raw.get("name"), "workflow_id": raw.get("workflow_id"),
            "workflow_file": _workflow_file(raw.get("path")), "sha": raw["head_sha"], "status": raw.get("status"),
            "conclusion": raw.get("conclusion"), "created": raw.get("created_at") or "", "jobs": jobs,
            "event": raw.get("event"), "branch": raw.get("head_branch"), "attempt": int(raw.get("run_attempt") or 1),
            "superseded": bool(attempt)}


def _with_earlier_attempts(gh, repo, run):
    """The run and, for a re-run, each earlier attempt of it: a same-commit pass on any of them is a witness."""
    return [read_run(gh, repo, run["id"], n) for n in range(1, run["attempt"])] + [run]


def paged_runs(get, repo, sha, *, branch=None):
    """Every workflow run of `repo` for `sha` (on `branch` when given), all pages. `get` reads one API path as JSON.

    A same-commit run on a later page is as much evidence as one on the first: dropping it could hide a pass that defeats
    inheritance, or a newer run that supersedes a result. A listing GitHub reports as larger than what was returned is
    refused, never used short."""
    q = f"repos/{repo}/actions/runs?head_sha={sha}&per_page=100"
    if branch:
        q += f"&branch={branch}"
    runs, page = [], 1
    while True:
        got = get(f"{q}&page={page}")
        batch = got.get("workflow_runs", [])
        runs += batch
        if len(batch) < 100:
            break
        page += 1
    total = got.get("total_count")
    if total is not None and len({r["id"] for r in runs}) < int(total):
        raise Refusal(f"GitHub lists {total} runs for {sha[:12]} but only {len({r['id'] for r in runs})} could be read")
    return runs


def _runs_for(gh, repo, sha, *, branch=None):
    return paged_runs(lambda path: cc._api(gh, path), repo, sha, branch=branch)


def _newest(runs):
    """One run per (workflow, event): the newest by creation time then id."""
    best = {}
    for r in runs:
        key = (r.get("workflow_id"), r.get("event"))
        rank = (r.get("created_at") or "", r["id"])
        if key not in best or rank > (best[key].get("created_at") or "", best[key]["id"]):
            best[key] = r
    return sorted(best.values(), key=lambda r: r["id"])


def _contents(gh, repo, path, ref):
    try:
        got = gh.api(f"repos/{repo}/contents/{path}?ref={ref}")
    except cc.GhError as e:
        if "404" in str(e) or "Not Found" in str(e):
            return None
        raise Refusal(str(e))
    import base64
    return base64.b64decode(got["content"]).decode("utf-8", "replace")


def collect(gh, policy, repo, pr, *, candidate_runs=(), base_runs=()):
    """Everything the verdict reads, pinned: PR, B, H, T, ancestry, the two run sets and the ceilings.

    The candidate side is the newest run per (workflow, event) for H, or the runs the caller pins. The base side is always
    every run of a permitted event for B on the base branch, with the earlier attempts of each, plus any run the caller
    pins: a pin adds evidence, it never narrows the search, because a pass on any same-commit run is evidence the base
    cannot be said to fail deterministically."""
    rp = repo_policy(policy, repo)
    info = cc._api(gh, f"repos/{repo}/pulls/{pr}")
    base_ref, head = info["base"]["ref"], info["head"]["sha"]
    tip = cc._api(gh, f"repos/{repo}/git/ref/heads/{base_ref}")["object"]["sha"]
    tree = cc._api(gh, f"repos/{repo}/git/commits/{head}")["tree"]["sha"]
    ahead = cc._api(gh, f"repos/{repo}/compare/{tip}...{head}")
    files = ahead.get("files")
    facts = {"repo": repo, "pr": int(pr), "state": info.get("state"), "draft": bool(info.get("draft")),
             "base_ref": base_ref, "base": tip, "head": head, "tree": tree,
             "ancestry": {"status": ahead.get("status"), "behind_by": int(ahead.get("behind_by") or 0)},
             # What the pull request touches; None when GitHub truncated the list (300 files), which proves nothing.
             "changed": None if files is None or len(files) >= 300 else [f.get("filename") for f in files]}
    events, base_events = set(policy["landing"]["candidate_events"]), set(policy["landing"]["base_events"])
    for entry in (rp or {}).get("checks", ()):
        events.update(entry_events(policy, entry, "candidate"))
        base_events.update(entry_events(policy, entry, "base"))
    if candidate_runs:
        cand = [dict(read_run(gh, repo, r), pinned=True) for r in candidate_runs]
    else:
        cand = [read_run(gh, repo, r["id"]) for r in _newest(
            [r for r in _runs_for(gh, repo, head) if r.get("event") in events])]
    pinned = [int(r) for r in base_runs]
    discovered = sorted(r["id"] for r in _runs_for(gh, repo, tip, branch=base_ref)
                        if r.get("event") in base_events and r["id"] not in pinned)
    base = [dict(read_run(gh, repo, r), pinned=True) for r in pinned] + [read_run(gh, repo, r) for r in discovered]
    facts.update(candidate=cand, base_runs=[w for run in base for w in _with_earlier_attempts(gh, repo, run)])
    facts["workflows"] = {e["workflow_file"]: _contents(gh, repo, f".github/workflows/{e['workflow_file']}", tip)
                          for e in (rp or {}).get("checks", ()) if e.get("path_filtered")}
    ceiling = (rp or {}).get("ceiling")
    facts["ceiling"] = ({"base": _contents(gh, repo, ceiling, tip), "head": _contents(gh, repo, ceiling, head),
                         "path": ceiling} if ceiling else {"base": None, "head": None, "path": None})
    return facts


# ----- evaluating ----------------------------------------------------------------------------------------------------

def _live(job):
    """A job that ran, or is running: skipped jobs and unexpanded matrix names count as absent."""
    return job.get("conclusion") != "skipped" and "${{" not in job["name"]


def _index(runs):
    """({(workflow file, event): {job name: [(run, job), ...oldest first]}}, {(workflow file, event) with a run}).

    A job is keyed by the workflow and trigger it ran under, never by its name alone: a pull-request run's green
    `landing reference` and a later dispatch run's skipped one are two jobs of two intended runs, and the second must not
    overwrite the first."""
    idx, present = {}, set()
    for run in sorted(runs, key=lambda r: (r.get("created") or "", r["id"], r.get("attempt", 1))):
        key = (run["workflow_file"], run["event"])
        present.add(key)
        for job in run["jobs"]:
            idx.setdefault(key, {}).setdefault(job["name"], []).append((run, job))
    return idx, present


def _groups(idx, entry, events):
    """[(event, {job name: [(run, job)]})] of the live jobs of `entry`, one group per permitted trigger, in order."""
    out = []
    for event in events:
        jobs = {n: lst for n, lst in idx.get((entry["workflow_file"], event), {}).items()
                if _match(entry, n) and _live(lst[-1][1])}
        if jobs:
            out.append((event, jobs))
    return out


def _choose(groups, expect):
    """The one (event, jobs) group a comparable entry is read from: the first whose live job count is the expected one,
    else the fullest (so the coverage blocker names the real shortfall), else (None, {})."""
    for event, jobs in groups:
        if not expect or len(jobs) == expect:
            return event, jobs
    return max(groups, key=lambda g: len(g[1])) if groups else (None, {})


def _read_ceiling(text):
    rows = set()
    for raw in (text or "").splitlines():
        parts = raw.split("\t")
        if len(parts) >= 2 and parts[0].strip() and parts[0].strip() != "job_family" and parts[1].strip():
            rows.add((parts[0].strip(), parts[1].strip()))
    return rows


class _Blockers:
    def __init__(self):
        self.items = []
        self.flaky = []  # ids that passed only on a retry, counted as failures and surfaced

    def add(self, reason, detail, **extra):
        self.items.append(dict(reason=reason, detail=detail, **extra))


def _run_artifacts(gh, repo, run):
    """{artifact name: newest unexpired artifact} of a run, read once."""
    if "_artifacts" not in run:
        found, page = {}, 1
        while True:
            got = cc._api(gh, f"repos/{repo}/actions/runs/{run['id']}/artifacts?per_page=100&page={page}").get("artifacts", [])
            for a in got:
                if not a.get("expired") and (a["name"] not in found or a["id"] > found[a["name"]]["id"]):
                    found[a["name"]] = a
            if len(got) < 100:
                break
            page += 1
        run["_artifacts"] = found
    return run["_artifacts"]


def _produced_by(art, run):
    """Why `art` is not provably this run's own upload, or None. The artifact list of a run names its producer; an
    artifact of an earlier attempt of the same run id cannot be told from a later one, so it proves nothing."""
    if run.get("superseded"):
        return "an earlier attempt's artifacts are not separable from the later attempt's"
    producer = art.get("workflow_run") or {}
    if producer.get("id") != run["id"] or producer.get("head_sha") != run["sha"]:
        return (f"it was produced by run {producer.get('id')} at {str(producer.get('head_sha'))[:12]}, not by run "
                f"{run['id']} at {run['sha'][:12]}")
    return None


def _artifact_ids(gh, repo, run, job, entry):
    """(ids, flaky, problems, kind) read from the structured artifacts the inventory ties to this job, or None when the
    run uploaded none for it. An entry's `artifacts` rows are
    {match: artifact-name regex, format, files: member glob, job: name template over match's groups}; with no `job` the
    artifact belongs to the entry's only job. An artifact that is not provably this run's own upload is a problem."""
    specs = entry.get("artifacts")
    if not specs:
        return None
    ids, flaky, problems, kinds = {}, [], [], set()
    for spec in specs:
        pattern = re.compile(spec["match"])
        for art_name, art in sorted(_run_artifacts(gh, repo, run).items()):
            m = pattern.fullmatch(art_name)
            if not m or spec.get("job") and spec["job"].format(**m.groupdict()) != job["name"]:
                continue
            if not spec.get("job") and not _match(entry, job["name"]):
                continue
            kinds.add(spec["format"])
            why = _produced_by(art, run)
            if why:
                problems.append(f"artifact {art_name!r}: {why}")
                continue
            try:
                blob = gh.artifact_zip(repo, art["id"])
            except cc.GhError as e:
                problems.append(f"artifact {art_name!r}: {e}")
                continue
            got, bad, flk = la.read_artifact(spec["format"], blob, spec.get("files", "*"))
            for node, st in got.items():
                if ids.get(node) != bd.FAIL:
                    ids[node] = st
            problems += [f"artifact {art_name!r}: {b}" for b in bad]
            flaky += flk
    return (ids, flaky, problems, "+".join(sorted(kinds))) if kinds or problems else None


def _failing_ids(gh, repo, run, job, entry):
    """The named failing ids of a hard job's structured artifact, to say what failed; [] when it has none or it is unreadable."""
    try:
        got = _artifact_ids(gh, repo, run, job, entry)
    except (cc.Refusal, KeyError, ValueError):
        return []
    return sorted(i for i, st in got[0].items() if st == bd.FAIL) if got and not got[2] else []


def _pytest_ids(path):
    """({id: status}, errored ids) of a -rA log. A test that errored before it could run (setup, collection, import) has
    no result: it is listed apart and is never a failure the base can be said to have. A test that errored in teardown
    after a PASSED or FAILED row did run: it keeps its identity and fails."""
    rows = list(bd._result_lines(str(path)))
    ran = {node for status, node in rows if status != "ERROR"}
    ids, errored = {}, set()
    for status, node in rows:
        if status == "ERROR" and node not in ran:
            errored.add(node)
        elif status in ("ERROR", "FAILED"):
            ids[node] = bd.FAIL
        elif ids.get(node) != bd.FAIL:
            ids[node] = bd.PASS
    return ids, errored


def _job_evidence(gh, repo, run, job, entry, cache_root, blockers, side):
    """({id: status}, kind) for one job, or None after adding the blocker that keeps it from being compared.

    The ids are the job's own: from the structured artifact the inventory names for it, else from its -rA log. There is no
    third source: a job whose tests cannot be named (no pytest output, a failure no test shows) is no result, never a
    stand-in identity, so an incomplete job can never become a failure the base also had."""
    name = job["name"]
    where = f"{side} job {name!r} (run {run['id']})"

    def refuse(detail):
        blockers.add("missing_coverage", f"{where}: {detail}", job=name, run=run["id"])

    if job.get("status") != "completed" or job.get("conclusion") not in USABLE:
        refuse(f"concluded {job.get('conclusion')!r}, not success or failure")
        return None
    art = _artifact_ids(gh, repo, run, job, entry)
    if art is not None:
        ids, flaky, problems, kind = art
        for problem in problems:
            refuse(problem)
        if problems:
            return None
        if not ids:
            refuse("its results artifact holds zero tests")
            return None
        blockers.flaky += [{"side": side, "job": name, "id": i} for i in flaky]
        if job["conclusion"] == "failure" and bd.FAIL not in ids.values():
            refuse("it failed but its results artifact shows no failing test (a setup, teardown or upload failure)")
            return None
        return ids, kind
    try:
        path = cc.get_log(gh, repo, run, job, cache_root)
    except cc.Refusal as e:
        refuse(str(e))
        return None
    if not cc._has_pytest(path):
        refuse("it has no pytest output and no results artifact; it never named its tests")
        return None
    if not cc._has_final(path):
        refuse("it has a partial log (no pytest final result line)")
        return None
    try:
        ids, errored = _pytest_ids(path)
    except (bd.TruncatedLog, OSError) as e:
        refuse(str(e))
        return None
    if errored:
        refuse(f"{len(errored)} test(s) errored in setup, teardown or collection and did not run to a result: "
               f"{', '.join(sorted(errored)[:5])}{' ...' if len(errored) > 5 else ''}")
        return None
    if not ids:
        refuse("it ran zero tests")
        return None
    if job["conclusion"] == "failure" and bd.FAIL not in ids.values():
        refuse("it failed but its log shows no failing test (a setup, teardown or plugin failure)")
        return None
    return ids, "pytest"


def _merge_heads(path):
    """The head shas of every PR merge checkout ("HEAD is now at X Merge <head> into <base>") in a job log."""
    return {m.group(2) for m in map(bd._MERGE_HEAD.match, bd._log_lines(path)) if m}


def pinned_revision(entry, name, side="candidate"):
    """The revision ("base" or "candidate") job `name` of `entry` must have checked out. An entry that declares
    `base_revision_jobs` (a regex over whole job names) has jobs that test the base tip B on purpose, inside the
    candidate's own run, as the comparison half of a same-run base/candidate matrix; every other job is pinned by its side."""
    pattern = entry.get("base_revision_jobs")
    return "base" if pattern and re.fullmatch(pattern, name) else side


def _prove(gh, repo, side, run, job, facts, cache_root, blockers, proven, revision=None):
    """The job's own log shows it checked out the pinned commit. A job's checkout is proven by that job's log alone:
    another job's readable log in the same run says nothing about it. `revision` ("base" or "candidate") overrides the
    side's own pin for a job that tests the other revision by design (`pinned_revision`)."""
    if job["id"] in proven:
        return proven[job["id"]]
    B, H = facts["base"], facts["head"]
    revision = revision or side
    want = H if revision == "candidate" else B
    name = job["name"]
    where = f"{side} job {name!r} (run {run['id']})"
    ok = False
    try:
        path = cc.get_log(gh, repo, run, job, cache_root)
    except cc.Refusal as e:
        blockers.add("missing_coverage", f"{where}: its log cannot be read, so its checkout is unproven ({e})",
                     job=name, run=run["id"])
    else:
        mine = [c for c in bd.checkouts(path) if c[0] is None or c[0].lower() == repo.lower()]
        tested = next((c for c in mine if c[2]), mine[0] if mine else None)
        if tested is None:
            blockers.add("missing_coverage", f"{where}: its own log shows no checkout of {repo} "
                         "(unverifiable provenance)", job=name, run=run["id"])
        elif revision == "base" and tested[2]:
            # A merge checkout names the base only as what the head was merged into: it did not check out B itself.
            blockers.add("missing_coverage", f"{where} tested a merge of the head, not the base {B[:12]} it must check out",
                         job=name, run=run["id"])
        elif side == "candidate" and revision == "candidate" and run["event"] == "pull_request" and tested[2]:
            # The default pull_request checkout: a merge of the head into the base as it was when the run began.
            if not bd._same_commit(tested[1], B):
                blockers.add("stale_base", f"{where} tested a merge into {tested[1][:12]}, not the base tip {B[:12]}",
                             job=name, run=run["id"])
            elif H not in _merge_heads(path):
                blockers.add("missing_coverage", f"{where} merged a head other than the pinned {H[:12]}",
                             job=name, run=run["id"])
            else:
                ok = True
        elif not bd._same_commit(tested[1], want):  # a job that checks out the head itself, or any push or dispatch job
            blockers.add("missing_coverage", f"{where} tested {tested[1][:12]}, not {want[:12]}", job=name, run=run["id"])
        else:
            ok = True
    proven[job["id"]] = ok
    return ok


def _check_runs(policy, rp, facts, side, runs, blockers):
    """Run-level pins: the pinned commit, the right kind of run, and (for runs the caller chose) a workflow and trigger
    the inventory permits on this side."""
    want = facts["head"] if side == "candidate" else facts["base"]
    permitted = {(e["workflow_file"], ev) for e in rp["checks"] for ev in entry_events(policy, e, side)}
    for run in runs:
        if run["sha"] != want:
            blockers.add("missing_coverage",
                         f"{side} run {run['id']} is for {run['sha'][:12]}, not the pinned {want[:12]}"
                         + ("" if side == "candidate" else " (the base evidence must be the push for exactly B)"),
                         run=run["id"])
            continue
        if side == "base" and run["event"] == "pull_request":
            blockers.add("missing_coverage", f"base run {run['id']} is a pull_request run, not a branch run", run=run["id"])
        elif side == "base" and run.get("branch") != facts["base_ref"]:
            blockers.add("missing_coverage", f"base run {run['id']} ran on {run.get('branch')!r}, not {facts['base_ref']!r}",
                         run=run["id"])
        if run.get("pinned") and (run["workflow_file"], run["event"]) not in permitted:
            blockers.add("missing_coverage", f"{side} run {run['id']} is {run['workflow_file']!r} on {run['event']!r}, "
                         "which the inventory does not permit for this side", run=run["id"])


def _witnessed(gh, repo, entry, lst, got, cache_root, blockers, side):
    """`got` (the newest job's ids) with every earlier same-commit run of the job folded in: a test that passed on any
    of them is a pass, because a base that passed it once did not deterministically fail it. An earlier run that cannot
    be read cannot rule a pass out, so while the newest run has failures that is no result."""
    ids, kind = got
    for run, job in lst[:-1]:
        if job.get("status") != "completed" or job.get("conclusion") not in USABLE:
            continue
        earlier = _job_evidence(gh, repo, run, job, entry, cache_root, _Blockers(), side)
        if earlier is None:
            if bd.FAIL in ids.values():
                blockers.add("missing_coverage", f"{side} job {job['name']!r}: an earlier same-commit run "
                             f"({run['id']}, attempt {run.get('attempt', 1)}) cannot be read, so a pass on it cannot be "
                             "ruled out", job=job["name"], run=run["id"])
            continue
        for node, status in earlier[0].items():
            if status == bd.PASS and ids.get(node) == bd.FAIL:
                ids[node] = bd.PASS
            elif node not in ids:
                ids[node] = status
    return ids, kind


def _filter_refusal(entry, events, facts):
    """Why a path-filtered workflow that did not run on the candidate should have, or cannot be shown not to have; None
    when its `on:` filters exclude this pull request (its base branch, or every changed file)."""
    workflow = entry["workflow_file"]
    text = facts.get("workflows", {}).get(workflow)
    if text is None:
        return f"the workflow file cannot be read at the base tip, so its path filter is unknown"
    try:
        triggers = wp.parse_triggers(text)
    except ValueError as e:
        return f"its `on:` filters cannot be parsed ({e})"
    live = [ev for ev in ("pull_request", "push") if ev in events and ev in triggers]
    if "pull_request" in live:
        live = ["pull_request"]
    if not live:
        return f"it declares no pull_request or push trigger among {events}, so its absence is unexplained"
    event = live[0]
    try:
        filters = triggers[event]
        if not any(k in filters for k in wp.FILTER_KEYS):
            return f"it has no branch or path filter on {event}, so it should have run"
        if wp.would_run(filters, facts["changed"], facts["base_ref"] if event == "pull_request" else None):
            hit = wp.matching_files(filters, facts["changed"])[:3]
            return f"its {event} filter matches {', '.join(hit) or 'this pull request'}, so it should have run"
    except ValueError as e:
        return f"its filters cannot be evaluated ({e})"
    return None


def evaluate(gh, policy, facts, cache_root, *, shadow=False):
    """The verdict and its evidence record for collected `facts`."""
    repo = facts["repo"]
    rp = repo_policy(policy, repo)
    blockers = _Blockers()
    B, H = facts["base"], facts["head"]
    live_runs = lambda runs: [r for r in runs if not r.get("superseded")]
    evidence = {"schema": SCHEMA, "mode": "shadow" if shadow else "publish",
                "tuple": {"repo": repo, "pr": facts["pr"], "base_ref": facts["base_ref"], "base_sha": B,
                          "head_sha": H, "tree_sha": facts["tree"], "policy_sha": policy_sha(policy, repo),
                          "run_ids": {"candidate": sorted(r["id"] for r in facts["candidate"]),
                                      "base": sorted(r["id"] for r in live_runs(facts["base_runs"]))},
                          "attempts": {str(r["id"]): r.get("attempt", 1)
                                       for r in facts["candidate"] + live_runs(facts["base_runs"])},
                          "run_meta": {str(r["id"]): {"workflow_file": r["workflow_file"], "event": r["event"],
                                                      "created": r["created"]}
                                       for r in facts["candidate"] + live_runs(facts["base_runs"])},
                          "witnesses": sorted(f"{r['id']}#{r['attempt']}" for r in facts["base_runs"]
                                              if r.get("superseded"))}}
    evidence["external_id"] = external_id(repo, facts["pr"], facts["base_ref"], B, H, facts["tree"])
    hard, selection, untriggered = [], [], []

    if rp is None:
        blockers.add("authority", f"{repo} has no inventory in the landing policy")
    if not landing_branch(policy, facts["base_ref"]):
        blockers.add("authority", f"base ref {facts['base_ref']!r} is not a landing branch of the policy")
    if facts.get("state") != "open":
        blockers.add("authority", f"pull request is {facts.get('state')}, not open")
    anc = facts["ancestry"]
    if anc["status"] not in ("ahead", "identical") or anc["behind_by"]:
        blockers.add("stale_base", f"base tip {B[:12]} is not incorporated in head {H[:12]} "
                     f"(compare: {anc['status']}, behind by {anc['behind_by']})")

    if rp is not None:
        for side_name, runs in (("candidate", facts["candidate"]), ("base", live_runs(facts["base_runs"]))):
            if not runs:
                blockers.add("waiting_for_evidence" if side_name == "candidate" else "missing_coverage",
                             "no candidate run for the pinned head yet" if side_name == "candidate"
                             else f"no completed push run for the base tip {B[:12]}: the base evidence is missing")
            for run in runs:
                if run["status"] != "completed" or any(j.get("status") != "completed" for j in run["jobs"]):
                    blockers.add("waiting_for_evidence", f"{side_name} run {run['id']} is still {run['status']}",
                                 run=run["id"])
            _check_runs(policy, rp, facts, side_name, runs, blockers)
        pending = any(b["reason"] == "waiting_for_evidence" for b in blockers.items)
        cand_idx, cand_present = _index(facts["candidate"])
        base_idx, base_present = _index(facts["base_runs"])
        proven = {}

        def not_triggered(entry, events, present, side_name):
            """A path-filtered workflow that never ran on this side is not a missing job, when its own filters say it had
            no reason to: the workflow file's `branches` and `paths` are evaluated against the pull request's base and
            changed files. One the pull request edits, one whose filters cannot be read, and one that should have run are
            no result."""
            if not entry.get("path_filtered") or any((entry["workflow_file"], e) in present for e in events):
                return False
            why = f"{entry['workflow_file']} did not run"
            if side_name == "candidate":
                workflow = f".github/workflows/{entry['workflow_file']}"
                if facts["changed"] is None:
                    why = "the changed-file list is too long to prove the pull request leaves it alone"
                elif workflow in facts["changed"]:
                    why = "the pull request edits it"
                else:
                    why = _filter_refusal(entry, events, facts)
                if why:
                    blockers.add("missing_coverage", f"path-filtered workflow {entry['workflow_file']} did not run on the "
                                 f"candidate, but {why}", job=entry["job"])
                    return True
            untriggered.append({"side": side_name, "workflow_file": entry["workflow_file"], "job": entry["job"]})
            return True

        # Hard checks: success on the candidate, unconditionally, from every trigger the entry permits.
        for entry in (e for e in rp["checks"] if e["class"] == "hard"):
            events = entry_events(policy, entry, "candidate")
            groups = _groups(cand_idx, entry, events)
            row = {"job": entry["job"], "workflow_file": entry["workflow_file"],
                   "jobs": {f"{ev}:{n}": lst[-1][1].get("conclusion") for ev, jobs in groups for n, lst in jobs.items()}}
            hard.append(row)
            if not groups:
                if not_triggered(entry, events, cand_present, "candidate"):
                    continue
                if not entry.get("when_present") and not pending:
                    blockers.add("missing_coverage", f"hard check {entry['job']!r} ({entry['workflow_file']}) has no "
                                 f"live job on the candidate under {events}", job=entry["job"])
                continue
            for ev, jobs in groups:
                if entry.get("expect") and len(jobs) != entry["expect"] and not pending:
                    blockers.add("missing_coverage", f"hard check {entry['job']!r}: {len(jobs)} jobs on {ev}, expected "
                                 f"{entry['expect']}", job=entry["job"])
                for n, lst in sorted(jobs.items()):
                    run, j = lst[-1]
                    if j.get("status") != "completed":
                        continue
                    if j.get("conclusion") == "success":
                        if entry.get("checkout") is not False:
                            _prove(gh, repo, "candidate", run, j, facts, cache_root, blockers, proven,
                                   pinned_revision(entry, n))
                        continue
                    # A genuine failure must pass on its own; a skip, cancel or timeout is no result, not a pass.
                    named = _failing_ids(gh, repo, run, j, entry) if j.get("conclusion") == "failure" else []
                    blockers.add("hard_gate" if j.get("conclusion") == "failure" else "missing_coverage",
                                 f"hard check {n!r} concluded {j.get('conclusion')!r}"
                                 + (f"; failing: {', '.join(named[:5])}" + (" ..." if len(named) > 5 else "") if named else ""),
                                 job=n, **({"ids": named[:50]} if named else {}))

        # Unclassified contexts that did not succeed are unknown failing contexts: no result.
        for side_name, runs in (("candidate", facts["candidate"]), ("base", facts["base_runs"])):
            for run in runs:
                for j in run["jobs"]:
                    if j.get("status") == "completed" and classify_job(rp, run["workflow_file"], j["name"]) is None \
                            and j.get("conclusion") not in ("success", "skipped", "neutral"):
                        blockers.add("missing_coverage", f"{side_name} job {j['name']!r} of {run['workflow_file']} is in "
                                     f"no inventory class and concluded {j.get('conclusion')!r} (unknown failing context)",
                                     job=j["name"], run=run["id"])

        # Comparable checks: coverage on both sides from the intended run, then identities.
        sides = {"candidate": {}, "base": {}}
        for entry in (e for e in rp["checks"] if e["class"] == "comparable"):
            cand_events, base_events = entry_events(policy, entry, "candidate"), entry_events(policy, entry, "base")
            if not_triggered(entry, cand_events, cand_present, "candidate"):
                continue
            chosen = {"candidate": _choose(_groups(cand_idx, entry, cand_events), entry.get("expect")),
                      "base": _choose(_groups(base_idx, entry, base_events), entry.get("expect"))}
            if entry.get("path_filtered") and not any((entry["workflow_file"], e) in base_present for e in base_events):
                # The candidate ran it (else it was skipped above): the base tip has no run to compare with.
                blockers.add("missing_coverage", f"the candidate ran path-filtered workflow {entry['workflow_file']} but "
                             f"the base tip has no {base_events} run of it to compare with (dispatch it on the base tip)",
                             job=entry["job"])
                continue
            for side_name in ("candidate", "base"):
                event, jobs = chosen[side_name]
                if entry.get("expect") and len(jobs) != entry["expect"]:
                    if not pending:
                        blockers.add("missing_coverage", f"{side_name} has {len(jobs)} of the {entry['expect']} "
                                     f"{entry['family']!r} jobs the inventory expects (in {entry['workflow_file']})",
                                     job=entry["job"])
                    continue
                if not jobs:
                    if not pending:
                        blockers.add("missing_coverage", f"{side_name} has no {entry['family']!r} job "
                                     f"(in {entry['workflow_file']} on {entry_events(policy, entry, side_name)})",
                                     job=entry["job"])
                    continue
                selection.append({"entry": entry["job"], "family": entry["family"], "side": side_name,
                                  "workflow_file": entry["workflow_file"], "event": event,
                                  "runs": sorted({lst[-1][0]["id"] for lst in jobs.values()}), "jobs": len(jobs)})
                for n, lst in sorted(jobs.items()):
                    run, job = lst[-1]
                    if job.get("status") != "completed":
                        continue
                    got = _job_evidence(gh, repo, run, job, entry, cache_root, blockers, side_name)
                    if got is None:
                        continue
                    if side_name == "base":
                        got = _witnessed(gh, repo, entry, lst, got, cache_root, blockers, side_name)
                    _prove(gh, repo, side_name, run, job, facts, cache_root, blockers, proven)
                    sides[side_name][n] = (entry, got)

        # Identity comparison per job family (the job with shard numbers dropped, OS kept: tests move between shards).
        fam = {"candidate": {}, "base": {}}
        kinds = {}
        for side_name, jobs in sides.items():
            for n, (entry, (ids, kind)) in jobs.items():
                key = cc.job_key(n)
                kinds.setdefault(key, {}).setdefault(side_name, set()).add(kind)
                merged = fam[side_name].setdefault(key, {})
                for node, st in ids.items():
                    if merged.get(node) != bd.FAIL:
                        merged[node] = st
        explained = {(m["family"], m["id"]) for m in rp.get("explained_missing", ())}
        ceiling_base = _read_ceiling(facts["ceiling"]["base"]) if facts["ceiling"]["base"] is not None else None
        ceiling_head = _read_ceiling(facts["ceiling"]["head"]) if facts["ceiling"]["head"] is not None else None
        residual = []
        for key in sorted(set(fam["candidate"]) | set(fam["base"])):
            if key not in fam["candidate"] or key not in fam["base"]:
                continue  # already a coverage blocker
            k = kinds[key]
            if k.get("candidate") != k.get("base"):
                blockers.add("missing_coverage", f"family {key!r} reports {sorted(k.get('candidate', ()))} on the "
                             f"candidate but {sorted(k.get('base', ()))} on the base", family=key)
                continue
            part = bd.sort_results({"base": fam["base"][key]}, fam["candidate"][key])
            new = sorted(part["regression"] + part["no-baseline"])
            # Any base id the candidate no longer reports is lost coverage, whether it passed or failed there: a failing
            # test that vanished may be a failure that moved out of sight.
            missing = sorted(i for i in set(fam["base"][key]) - set(fam["candidate"][key]) if (key, i) not in explained)
            if ceiling_base is not None:
                fam_labels = {key, *(e["family"] for n, (e, _) in sides["candidate"].items() if cc.job_key(n) == key)}
                on_ceiling = {i for (f, i) in ceiling_base if f in fam_labels}
                reentry = sorted(i for i, st in fam["candidate"][key].items() if st == bd.FAIL and i not in on_ceiling)
                for i in reentry:
                    if i not in new:
                        new.append(i)
                new.sort()
            evidence.setdefault("comparison", {})[key] = {
                "new": new, "missing": missing, "already_failing": part["preexisting"], "fixed": part["fixed"],
                "candidate_ids": len(fam["candidate"][key]), "base_ids": len(fam["base"][key])}
            if new:
                blockers.add("new_failure", f"{len(new)} new failing id(s) in {key!r}", family=key, ids=new[:50])
            if missing:
                blockers.add("missing_coverage", f"{len(missing)} id(s) the base reported are absent in {key!r} "
                             "with no reviewed coverage mapping (unexplained missing)", family=key, ids=missing[:50])
            residual += [(key, i) for i in part["preexisting"] if i not in new]
        if residual and not blockers.items:
            # Coverage, freshness and new failures are settled first: only a clean comparison asks whether the recorded
            # decision lets the base's own failures stand.
            covered, why = inherited_red_covers(policy, repo, facts["base_ref"])
            if not covered:
                blockers.add("authority", f"{len(residual)} failure(s) the completed base also had are not covered by a "
                             f"recorded inherited-red decision: {why}", ids=[f"{f}::{i}" for f, i in residual[:50]])
        evidence["inherited"] = [{"family": f, "id": i} for f, i in residual]
        if ceiling_base is not None and ceiling_head is not None:
            grown = sorted(ceiling_head - ceiling_base)
            if grown:
                blockers.add("authority", f"the pull request adds {len(grown)} row(s) to {facts['ceiling']['path']}; "
                             "the ceiling only shrinks and only its manager edits it", rows=[list(r) for r in grown[:50]])
        evidence["ceiling"] = {"path": facts["ceiling"]["path"], "enforced": ceiling_base is not None,
                               "rows": len(ceiling_base) if ceiling_base is not None else None}
    evidence["hard"] = hard
    evidence["selection"] = selection
    evidence["not_triggered"] = untriggered
    evidence["flaky"] = blockers.flaky
    evidence["blockers"] = blockers.items
    reason = next((r for r in PRIORITY if any(b["reason"] == r for b in blockers.items)), "ok")
    evidence["verdict_reason"] = reason
    evidence["conclusion"] = "success" if reason == "ok" else "failure"
    evidence["evidence_sha256"] = digest({k: v for k, v in evidence.items() if k != "evidence_sha256"})
    return evidence


def summary_text(evidence, limit=60000):
    """The check run's `output.summary`: the machine header first, then the exact blockers."""
    t = evidence["tuple"]
    lines = [f"verdict_reason={evidence['verdict_reason']}", f"conclusion={evidence['conclusion']}",
             f"policy_sha={t['policy_sha']}", f"evidence_sha256={evidence['evidence_sha256']}",
             f"candidate_runs={','.join(map(str, t['run_ids']['candidate']))} base_runs={','.join(map(str, t['run_ids']['base']))}",
             f"attempts={json.dumps(t['attempts'], sort_keys=True)}", ""]
    for b in evidence["blockers"][:40]:
        lines.append(f"- {b['reason']}: {b['detail']}")
    if len(evidence["blockers"]) > 40:
        lines.append(f"- ... and {len(evidence['blockers']) - 40} more in the evidence record")
    return "\n".join(lines)[:limit]


def main(argv=None, gh=None, cache_root=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, metavar="owner/name")
    ap.add_argument("--pr", type=int, help="required unless --match-only")
    ap.add_argument("--policy", default=str(DEFAULT_POLICY))
    ap.add_argument("--candidate-run", action="append", type=int, default=[], metavar="RUN_ID",
                    help="pin a candidate run (repeat for a full run beside a PR subset); default: the newest per workflow")
    ap.add_argument("--base-run", action="append", type=int, default=[], metavar="RUN_ID",
                    help="pin a base run; it must still be for exactly B and a permitted event")
    ap.add_argument("--shadow", action="store_true", help="evaluate only; the evidence is marked shadow and unpublishable")
    ap.add_argument("--out", metavar="FILE", help="also write the evidence JSON here")
    ap.add_argument("--match-only", action="store_true",
                    help="exit 0 when --base-ref is a landing branch of the policy, else 1; reads nothing from GitHub")
    ap.add_argument("--base-ref", help="with --match-only")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        policy = load_policy(args.policy)
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
            raise Refusal(f"bad --repo {args.repo!r}")
        if args.match_only:
            # Day-0 release-branch-cut checklist item 1 reads this as "is the repository declared in
            # the landing policy?" (ci/required-checks.json), so an undeclared repository is refused,
            # never read as a match: without this a typo or an uncovered repo exits 0 and the gate
            # passes (release-20-lead residual, #5476/8264484817).
            if repo_policy(policy, args.repo) is None:
                raise Refusal(f"{args.repo} has no inventory in the landing policy")
            return 0 if args.base_ref and landing_branch(policy, args.base_ref) else 1
        if args.pr is None:
            raise Refusal("--pr is required unless --match-only")
        gh = gh or cc.Gh()
        cache_root = cache_root or os.environ.get("TMPDIR") or tempfile.gettempdir()
        facts = collect(gh, policy, args.repo, args.pr, candidate_runs=args.candidate_run, base_runs=args.base_run)
        evidence = evaluate(gh, policy, facts, cache_root, shadow=args.shadow)
    except (Refusal, cc.Refusal, cc.GhError, OSError, KeyError) as e:
        print(f"landing verdict: {e}", file=sys.stderr)
        return 2
    text = json.dumps(evidence, indent=2, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text + "\n")
    print(text)
    print(f"landing verdict ({evidence['mode']}): {evidence['verdict_reason']} -> {evidence['conclusion']}",
          file=sys.stderr)
    return {"ok": 0, "waiting_for_evidence": 3}.get(evidence["verdict_reason"], 1)


if __name__ == "__main__":
    sys.exit(main())
