#!/usr/bin/env python3
"""The one `landing / no-regressions` evaluator: may this exact pull request candidate land on a release branch?

  python3 scripts/landing_verdict.py --repo owner/name --pr N [--policy ci/required-checks.json]
         [--candidate-run ID ...] [--base-run ID ...] [--shadow] [--out evidence.json]

CI owns the comparison (this script), a trusted publisher posts the result (`scripts/publish_landing_verdict.py`), GitHub
enforces it and the Lead broker consumes it. Product jobs stay diagnostic and may stay red. The evaluator reads GitHub REST
through `gh api` and job logs as text; it never runs candidate code, so it needs no write credential.

Pass condition (agent/shared/workstreams/release.md#land-continuously, green.md 3A):
  1. Pin (repo, PR, base ref, B, H, T, policy, run ids, attempts). B is the base branch's live tip, H the PR head, T H's
     tree. B must be an ancestor of H (else `stale_base`); a pull_request run must have tested a merge into exactly B; the
     base evidence must be a completed push run for exactly B, never "last green" or an arbitrary older run.
  2. Prove coverage before comparing. Against the trusted inventory (ci/required-checks.json, never the PR's): every hard
     and comparable job present with the expected count, completed (not skipped, cancelled or timed out), logs complete,
     tests collected. Anything else is `missing_coverage` (NO-RESULT), never inherited. A run still in progress is
     `waiting_for_evidence`.
  3. Compare identities, not counts: per (job family, test id) `new = 0`, `unexplained missing = 0`, every hard check
     `success`, and a ceiling (ci/*-ceiling.tsv at B) only ever shrinks: a failure not on it is re-entry, and a PR that
     adds a row to it is refused. A failure the completed base also had is inherited only under the policy's recorded
     `inherited_red` decision.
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
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bd = _load("baseline_diff", _HERE.parent / "env" / "baseline-diff.py")
cc = _load("ci_compare", _HERE / "ci_compare.py")
la = _load("landing_artifacts", _HERE / "landing_artifacts.py")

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
JOB_ID = "::job-conclusion"  # the one identity of a job whose result is its conclusion, or whose failure no test shows
_COLLECTION = re.compile(r"^(ERROR collecting\b|.*\b\d+ errors? during collection\b|Interrupted: .*collection)", re.I)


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
    if policy.get("version") != 2 or "landing" not in policy or "repositories" not in policy:
        raise Refusal(f"policy {path} is not a version 2 landing policy")
    return policy


def repo_policy(policy, repo):
    return policy["repositories"].get(repo)


def policy_sha(policy, repo):
    """The revision a verdict is bound to: the landing rules and this repository's inventory, and nothing else."""
    return digest({"landing": policy["landing"], "repository": policy["repositories"].get(repo)})


def landing_branch(policy, ref):
    return any(re.search(p, ref or "") for p in policy["landing"]["branches"])


def _match(entry, name):
    return re.fullmatch(entry["job"], name) is not None


def classify_job(rp, name):
    """The inventory entry a job belongs to; hard before comparable before aggregate before qualification_only."""
    for cls in ("hard", "comparable", "aggregate", "qualification_only"):
        for entry in rp["checks"]:
            if entry["class"] == cls and _match(entry, name):
                return entry
    return None


# ----- reading GitHub ------------------------------------------------------------------------------------------------

def read_run(gh, repo, run_id):
    raw = cc._api(gh, f"repos/{repo}/actions/runs/{run_id}")
    run = cc.read_run(gh, repo, run_id)
    run.update(event=raw.get("event"), branch=raw.get("head_branch"), attempt=int(raw.get("run_attempt") or 1))
    return run


def _runs_for(gh, repo, sha, *, branch=None):
    q = f"repos/{repo}/actions/runs?head_sha={sha}&per_page=100"
    if branch:
        q += f"&branch={branch}"
    return cc._api(gh, q).get("workflow_runs", [])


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
    """Everything the verdict reads, pinned: PR, B, H, T, ancestry, the two run sets and the ceilings."""
    rp = repo_policy(policy, repo)
    info = cc._api(gh, f"repos/{repo}/pulls/{pr}")
    base_ref, head = info["base"]["ref"], info["head"]["sha"]
    tip = cc._api(gh, f"repos/{repo}/git/ref/heads/{base_ref}")["object"]["sha"]
    tree = cc._api(gh, f"repos/{repo}/git/commits/{head}")["tree"]["sha"]
    ahead = cc._api(gh, f"repos/{repo}/compare/{tip}...{head}")
    facts = {"repo": repo, "pr": int(pr), "state": info.get("state"), "draft": bool(info.get("draft")),
             "base_ref": base_ref, "base": tip, "head": head, "tree": tree,
             "ancestry": {"status": ahead.get("status"), "behind_by": int(ahead.get("behind_by") or 0)}}
    if candidate_runs:
        cand = [read_run(gh, repo, r) for r in candidate_runs]
    else:
        events = policy["landing"]["candidate_events"]
        cand = [read_run(gh, repo, r["id"]) for r in _newest(
            [r for r in _runs_for(gh, repo, head) if r.get("event") in events])]
    if base_runs:
        base = [read_run(gh, repo, r) for r in base_runs]
    else:
        allowed = set(policy["landing"]["base_events"])
        for entry in (rp or {}).get("checks", ()):
            allowed.update(entry.get("base_events", ()))
        base = [read_run(gh, repo, r["id"]) for r in _newest(
            [r for r in _runs_for(gh, repo, tip, branch=base_ref) if r.get("event") in allowed])]
    facts.update(candidate=cand, base_runs=base)
    ceiling = (rp or {}).get("ceiling")
    facts["ceiling"] = ({"base": _contents(gh, repo, ceiling, tip), "head": _contents(gh, repo, ceiling, head),
                         "path": ceiling} if ceiling else {"base": None, "head": None, "path": None})
    return facts


# ----- evaluating ----------------------------------------------------------------------------------------------------

def _jobs(runs):
    """{job name: (run, job)}: each name once, from the newest run that has it (a later attempt supersedes)."""
    out = {}
    for run in sorted(runs, key=lambda r: (r.get("created") or "", r["id"])):
        for job in run["jobs"]:
            out[job["name"]] = (run, job)
    return out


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


def _artifact_ids(gh, repo, run, job, entry):
    """(ids, flaky, problems, kind) read from the structured artifacts the inventory ties to this job, or None when the
    run uploaded none for it (the log is then the evidence). An entry's `artifacts` rows are
    {match: artifact-name regex, format, files: member glob, job: name template over match's groups}; with no `job` the
    artifact belongs to the entry's only job."""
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
            kinds.add(spec["format"])
    return (ids, flaky, problems, "+".join(sorted(kinds))) if kinds or problems else None


def _failing_ids(gh, repo, run, job, entry):
    """The named failing ids of a hard job's structured artifact, to say what failed; [] when it has none or it is unreadable."""
    try:
        got = _artifact_ids(gh, repo, run, job, entry)
    except (cc.Refusal, KeyError, ValueError):
        return []
    return sorted(i for i, st in got[0].items() if st == bd.FAIL) if got and not got[2] else []


def _job_evidence(gh, repo, run, job, entry, cache_root, blockers, side):
    """({id: status}, kind) for one job, or None after adding the blocker that keeps it from being compared."""
    name = job["name"]
    where = f"{side} job {name!r} (run {run['id']})"
    if job.get("status") != "completed" or job.get("conclusion") not in USABLE:
        blockers.add("missing_coverage", f"{where} concluded {job.get('conclusion')!r}, not success or failure",
                     job=name, run=run["id"])
        return None
    art = _artifact_ids(gh, repo, run, job, entry)
    if art is not None:
        ids, flaky, problems, kind = art
        for problem in problems:
            blockers.add("missing_coverage", f"{where}: {problem}", job=name, run=run["id"])
        if problems:
            return None
        if not ids:
            blockers.add("missing_coverage", f"{where}: its results artifact holds zero tests", job=name, run=run["id"])
            return None
        blockers.flaky += [{"side": side, "job": name, "id": i} for i in flaky]
        if job["conclusion"] == "failure" and bd.FAIL not in ids.values():
            ids[JOB_ID] = bd.FAIL
        return ids, kind
    want = entry.get("evidence", "auto")
    if want == "job":
        return {JOB_ID: bd.PASS if job["conclusion"] == "success" else bd.FAIL}, "job"
    try:
        path = cc.get_log(gh, repo, run, job, cache_root)
    except cc.Refusal as e:
        blockers.add("missing_coverage", f"{where}: {e}", job=name, run=run["id"])
        return None
    text = Path(path).read_text(errors="replace")
    if not cc._has_pytest(path):
        if want == "pytest":
            blockers.add("missing_coverage", f"{where} has no pytest output; it never ran its tests",
                         job=name, run=run["id"])
            return None
        return {JOB_ID: bd.PASS if job["conclusion"] == "success" else bd.FAIL}, "job"
    if any(_COLLECTION.search(bd._STAMP.sub("", raw).strip()) for raw in text.splitlines()):
        blockers.add("missing_coverage", f"{where} has a collection error that hides tests", job=name, run=run["id"])
        return None
    if not cc._has_final(path):
        blockers.add("missing_coverage", f"{where} has a partial log (no pytest final result line)",
                     job=name, run=run["id"])
        return None
    try:
        ids = dict(bd.parse([str(path)]))
    except (bd.TruncatedLog, OSError) as e:
        blockers.add("missing_coverage", f"{where}: {e}", job=name, run=run["id"])
        return None
    if not ids:
        blockers.add("missing_coverage", f"{where} ran zero tests", job=name, run=run["id"])
        return None
    if job["conclusion"] == "failure" and bd.FAIL not in ids.values():
        ids[JOB_ID] = bd.FAIL  # the job failed where no test shows it (setup, teardown, a plugin): still a failure
    return ids, "pytest"


def _provenance(gh, repo, side_name, runs, facts, cache_root, blockers, read):
    """Every run is for the pinned sha, and every log that names what it tested names the pinned commit."""
    B, H = facts["base"], facts["head"]
    for run in runs:
        want = H if side_name == "candidate" else B
        if run["sha"] != want:
            blockers.add("missing_coverage",
                         f"{side_name} run {run['id']} is for {run['sha'][:12]}, not the pinned {want[:12]}"
                         + ("" if side_name == "candidate" else " (the base evidence must be the push for exactly B)"),
                         run=run["id"])
            continue
        if side_name == "base" and run.get("event") == "pull_request":
            blockers.add("missing_coverage", f"base run {run['id']} is a pull_request run, not a branch run",
                         run=run["id"])
            continue
        stated = []
        jobs = [j for j in run["jobs"] if j.get("status") == "completed" and cc._usable(j)]
        for job in (jobs if run["id"] in read else jobs[:1]):
            try:
                path = cc.get_log(gh, repo, run, job, cache_root)
            except cc.Refusal:
                continue
            tested = bd.checkouts(path)
            if tested:
                stated.append(next((c for c in tested if c[2]), tested[0]))
        if jobs and not stated:
            blockers.add("missing_coverage", f"{side_name} run {run['id']}: no job log states which commit it tested "
                         "(unverifiable provenance)", run=run["id"])
        for _, sha, merged in stated:
            if side_name == "candidate" and run.get("event") == "pull_request":
                if not merged:
                    blockers.add("missing_coverage", f"candidate run {run['id']} is a pull_request run that did not "
                                 "test a merge into the base", run=run["id"])
                elif not bd._same_commit(sha, B):
                    blockers.add("stale_base", f"candidate run {run['id']} tested a merge into {sha[:12]}, "
                                 f"not the base tip {B[:12]}", run=run["id"])
            elif not bd._same_commit(sha, want):
                blockers.add("missing_coverage", f"{side_name} run {run['id']} tested {sha[:12]}, not {want[:12]}",
                             run=run["id"])


def evaluate(gh, policy, facts, cache_root, *, shadow=False):
    """The verdict and its evidence record for collected `facts`."""
    repo = facts["repo"]
    rp = repo_policy(policy, repo)
    blockers = _Blockers()
    B, H = facts["base"], facts["head"]
    evidence = {"schema": SCHEMA, "mode": "shadow" if shadow else "publish",
                "tuple": {"repo": repo, "pr": facts["pr"], "base_ref": facts["base_ref"], "base_sha": B,
                          "head_sha": H, "tree_sha": facts["tree"], "policy_sha": policy_sha(policy, repo),
                          "run_ids": {"candidate": [r["id"] for r in facts["candidate"]],
                                      "base": [r["id"] for r in facts["base_runs"]]},
                          "attempts": {str(r["id"]): r.get("attempt", 1)
                                       for r in facts["candidate"] + facts["base_runs"]}}}
    evidence["external_id"] = external_id(repo, facts["pr"], facts["base_ref"], B, H, facts["tree"])
    hard, families = [], {}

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
        for side_name, runs in (("candidate", facts["candidate"]), ("base", facts["base_runs"])):
            if not runs:
                blockers.add("waiting_for_evidence" if side_name == "candidate" else "missing_coverage",
                             "no candidate run for the pinned head yet" if side_name == "candidate"
                             else f"no completed push run for the base tip {B[:12]}: the base evidence is missing")
            for run in runs:
                if run["status"] != "completed" or any(j.get("status") != "completed" for j in run["jobs"]):
                    blockers.add("waiting_for_evidence", f"{side_name} run {run['id']} is still {run['status']}",
                                 run=run["id"])
        pending = any(b["reason"] == "waiting_for_evidence" for b in blockers.items)
        cand_jobs, base_jobs = _jobs(facts["candidate"]), _jobs(facts["base_runs"])
        read = set()

        # Hard checks: success on the candidate, unconditionally.
        for entry in (e for e in rp["checks"] if e["class"] == "hard"):
            found = [(n, j) for n, (r, j) in cand_jobs.items() if _match(entry, n)]
            row = {"job": entry["job"], "jobs": {n: j.get("conclusion") for n, j in found}}
            hard.append(row)
            if not found:
                if not entry.get("when_present") and not pending:
                    blockers.add("missing_coverage", f"hard check {entry['job']!r} has no job on the candidate",
                                 job=entry["job"])
                continue
            if entry.get("expect") and len(found) != entry["expect"] and not pending:
                blockers.add("missing_coverage", f"hard check {entry['job']!r}: {len(found)} jobs, expected "
                             f"{entry['expect']}", job=entry["job"])
            for n, j in found:
                if j.get("status") != "completed":
                    continue
                if j.get("conclusion") == "success":
                    continue
                # A genuine failure must pass on its own; a skip, cancel or timeout is no result, not a pass.
                named = _failing_ids(gh, repo, cand_jobs[n][0], j, entry) if j.get("conclusion") == "failure" else []
                blockers.add("hard_gate" if j.get("conclusion") == "failure" else "missing_coverage",
                             f"hard check {n!r} concluded {j.get('conclusion')!r}"
                             + (f"; failing: {', '.join(named[:5])}" + (" ..." if len(named) > 5 else "") if named else ""),
                             job=n, **({"ids": named[:50]} if named else {}))

        # Unclassified contexts that did not succeed are unknown failing contexts: no result.
        for side_name, jobs in (("candidate", cand_jobs), ("base", base_jobs)):
            for n, (r, j) in jobs.items():
                if j.get("status") == "completed" and classify_job(rp, n) is None \
                        and j.get("conclusion") not in ("success", "skipped", "neutral"):
                    blockers.add("missing_coverage", f"{side_name} job {n!r} is in no inventory class and concluded "
                                 f"{j.get('conclusion')!r} (unknown failing context)", job=n)

        # Comparable checks: coverage on both sides, then identities.
        sides = {"candidate": {}, "base": {}}
        for entry in (e for e in rp["checks"] if e["class"] == "comparable"):
            for side_name, jobs in (("candidate", cand_jobs), ("base", base_jobs)):
                found = {n: rj for n, rj in jobs.items() if _match(entry, n)}
                if entry.get("expect") and len(found) != entry["expect"]:
                    if not pending:
                        blockers.add("missing_coverage", f"{side_name} has {len(found)} of the {entry['expect']} "
                                     f"{entry['family']!r} jobs the inventory expects", job=entry["job"])
                    continue
                if not found and not pending:
                    blockers.add("missing_coverage", f"{side_name} has no {entry['family']!r} job", job=entry["job"])
                for n, (run, job) in sorted(found.items()):
                    if job.get("status") != "completed":
                        continue
                    read.add(run["id"])
                    got = _job_evidence(gh, repo, run, job, entry, cache_root, blockers, side_name)
                    if got is not None:
                        sides[side_name][n] = (entry, got)
        _provenance(gh, repo, "candidate", facts["candidate"], facts, cache_root, blockers, read)
        _provenance(gh, repo, "base", facts["base_runs"], facts, cache_root, blockers, read)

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
            missing = sorted(i for i in part["missing"] if (key, i) not in explained)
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
                blockers.add("missing_coverage", f"{len(missing)} id(s) passed on the base and are absent in {key!r} "
                             "with no reviewed coverage mapping (unexplained missing)", family=key, ids=missing[:50])
            residual += [(key, i) for i in part["preexisting"] if i not in new]
        if residual:
            decision = policy["landing"].get("inherited_red", {})
            if "completed_base_failure" not in decision.get("allowed_classes", ()) or not decision.get("decision"):
                blockers.add("authority", f"{len(residual)} failure(s) the completed base also had are not covered by "
                             "a recorded inherited-red decision", ids=[f"{f}::{i}" for f, i in residual[:50]])
        evidence["inherited"] = [{"family": f, "id": i} for f, i in residual]
        if ceiling_base is not None and ceiling_head is not None:
            grown = sorted(ceiling_head - ceiling_base)
            if grown:
                blockers.add("authority", f"the pull request adds {len(grown)} row(s) to {facts['ceiling']['path']}; "
                             "the ceiling only shrinks and only its manager edits it", rows=[list(r) for r in grown[:50]])
        evidence["ceiling"] = {"path": facts["ceiling"]["path"], "enforced": ceiling_base is not None,
                               "rows": len(ceiling_base) if ceiling_base is not None else None}
    evidence["hard"] = hard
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
    ap.add_argument("--pr", required=True, type=int)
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
        if args.match_only:
            return 0 if args.base_ref and landing_branch(policy, args.base_ref) else 1
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
            raise Refusal(f"bad --repo {args.repo!r}")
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
