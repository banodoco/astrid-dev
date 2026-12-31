#!/usr/bin/env python3
"""Publish the `landing / no-regressions` check run for one evaluated candidate (the trusted publisher).

  python3 scripts/publish_landing_verdict.py --evidence evidence.json [--shadow]

Reads the evidence record `scripts/landing_verdict.py` wrote and posts exactly one check run on its head sha. Run it from a
trusted workflow of this repository with the publisher App's installation token in GH_TOKEN. It never checks out or runs
candidate code, reads no PR-authored file and takes no input but the evidence and GitHub REST; the evidence it accepts is
re-verified rather than trusted:

  - the record is `mode: publish` (shadow evidence is refused) and its binding string, evidence digest and conclusion are
    recomputed from its own tuple: a hand-edited or forged record is refused;
  - the conclusion is the literal `success` only when `verdict_reason` is `ok` and no blocker remains; every other result
    is `failure`. Never `neutral`, `skipped`, `cancelled` or `action_required`, and never a `success` for missing proof;
  - the pin is re-read just before posting: if the pull request's head or the base tip moved the verdict is posted as a
    `stale_base` failure on the evidence's head, never as the success it recorded; a pull request that is already closed
    or merged is not published at all (`Concluded`), so a landing is never answered by a later refusal on its own head;
  - the protected policy is re-read from the policy repository's protected branch (default banodoco/astrid-dev `main`)
    both while checking drift and again as the last read before the post: a policy that is no longer the one the evidence
    was bound to, or cannot be read, is an `authority` failure, never a success;
  - the runs are re-read: a run of the evidence that was re-run (a later attempt), or a newer run of the same workflow and
    trigger for the same commit, supersedes the evidence, which is posted as a `waiting_for_evidence` failure so the
    gate is evaluated again rather than a stale answer standing.

The check run's name is `landing / no-regressions`, its `external_id` the tuple's binding string, and the first line of
`output.summary` the machine header `verdict_reason=<reason>`; the Lead broker verifies the App identity, that string and
the head before it merges. A `success` check run's summary therefore begins `verdict_reason=ok`. `--shadow` prints the exact
request body and posts nothing. Exit 0: published (or printed). 1: refused or the post failed.
"""
import argparse
import base64
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path


def _load(name, path):
    """Load a sibling script once per process (see scripts/landing_verdict.py `_load`)."""
    path = Path(path).resolve()
    known = sys.modules.get(name)
    if known is not None and Path(getattr(known, "__file__", "") or "").resolve() == path:
        return known
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


lv = _load("landing_verdict", Path(__file__).resolve().parent / "landing_verdict.py")


CHECK_QUERY = lv.CHECK_NAME.replace(" ", "%20").replace("/", "%2F")


class Refused(Exception):
    pass


class Concluded(Refused):
    """The pull request is closed or merged: no verdict is left to publish or to withdraw. A failure posted on a merged
    head would supersede the success the landing rested on."""


class Api:
    """GitHub REST through `gh api`; the only network surface. Tests substitute an object with the same two methods."""

    def get(self, path):
        return lv.cc.Gh().api(path)

    def post(self, path, body):
        r = subprocess.run(["gh", "api", "--method", "POST", "/" + path.lstrip("/"), "--input", "-"],
                           input=json.dumps(body), capture_output=True, text=True)
        if r.returncode != 0:
            raise Refused(f"post {path}: {(r.stderr or r.stdout).strip()[:300]}")
        return json.loads(r.stdout or "{}")


def verify_evidence(evidence):
    """The binding tuple of a publishable record, or Refused naming what does not hold."""
    if not isinstance(evidence, dict) or evidence.get("schema") != lv.SCHEMA:
        raise Refused("not a landing-verdict/v1 evidence record")
    if evidence.get("mode") != "publish":
        raise Refused(f"evidence mode is {evidence.get('mode')!r}; only a publish-mode record is published")
    try:
        t = evidence["tuple"]
        bound = lv.external_id(t["repo"], t["pr"], t["base_ref"], t["base_sha"], t["head_sha"], t["tree_sha"])
    except (KeyError, ValueError, TypeError) as e:
        raise Refused(f"evidence tuple is incomplete: {e}")
    for key in ("policy_sha", "run_ids", "attempts", "run_meta"):
        if not t.get(key):
            raise Refused(f"evidence tuple lacks {key}")
    evidenced = {str(r) for ids in t["run_ids"].values() for r in ids}
    if evidenced != set(t["attempts"]) or evidenced != set(t["run_meta"]):
        raise Refused("evidence run ids, attempts and run metadata do not describe the same runs")
    if evidence.get("external_id") != bound:
        raise Refused("external_id does not match the evidence tuple")
    if evidence.get("evidence_sha256") != lv.digest({k: v for k, v in evidence.items() if k != "evidence_sha256"}):
        raise Refused("evidence_sha256 does not match the record (altered after evaluation)")
    reason, blockers = evidence.get("verdict_reason"), evidence.get("blockers")
    if reason not in lv.REASONS or not isinstance(blockers, list):
        raise Refused(f"unknown verdict_reason {reason!r}")
    clean = reason == "ok" and not blockers
    if (evidence.get("conclusion") == "success") != clean:
        raise Refused("conclusion contradicts the verdict: success only for `ok` with no blocker")
    return t


def payload(evidence, *, drifted=None):
    """The check-run request body. A drifted pin, policy or run set turns any record into a failure for that reason
    (`drifted` is `(verdict_reason, detail)`)."""
    t = evidence["tuple"]
    if drifted:
        reason, detail = drifted
        conclusion = "failure"
        text = "\n".join([f"verdict_reason={reason}", "conclusion=failure",
                          f"evidence_sha256={evidence['evidence_sha256']}", "", f"- {reason}: {detail}"])
    else:
        reason, conclusion = evidence["verdict_reason"], evidence["conclusion"]
        text = lv.summary_text(evidence)
    title = ("Landing: no regressions against the release branch" if conclusion == "success"
             else f"Landing refused: {reason}")
    return {"name": lv.CHECK_NAME, "head_sha": t["head_sha"], "status": "completed", "conclusion": conclusion,
            "external_id": evidence["external_id"],
            "output": {"title": title, "summary": text}}


def _policy_drift(api, t, policy_source):
    repo, ref = policy_source
    try:
        got = api.get(f"repos/{repo}/contents/ci/required-checks.json?ref={ref}")
        policy = json.loads(base64.b64decode(got["content"]))
        current = lv.policy_sha(policy, t["repo"])
    except (lv.cc.GhError, OSError, KeyError, ValueError, TypeError) as e:
        return ("authority", f"the protected policy {repo}@{ref} cannot be read ({e})")
    if current != t["policy_sha"]:
        return ("authority", f"the protected policy {repo}@{ref} is no longer the one evaluated "
                f"(now {current[:12]}, evaluated {t['policy_sha'][:12]})")
    return None


def _runs_drift(api, t):
    for side, sha in (("candidate", t["head_sha"]), ("base", t["base_sha"])):
        listing = lv.paged_runs(api.get, t["repo"], sha, branch=t["base_ref"] if side == "base" else None)
        evidenced = {int(r) for r in t["run_ids"][side]}
        current = {int(r["id"]): r for r in listing}
        for rid in sorted(evidenced):
            run = current.get(rid) or api.get(f"repos/{t['repo']}/actions/runs/{rid}")
            if int(run.get("run_attempt") or 1) != t["attempts"][str(rid)]:
                return ("waiting_for_evidence", f"{side} run {rid} was re-run (attempt {t['attempts'][str(rid)]} "
                        f"evaluated, attempt {run.get('run_attempt')} now)")
        for run in listing:
            if int(run["id"]) in evidenced:
                continue
            file = (run.get("path") or "").rsplit("/", 1)[-1].split("@", 1)[0]
            for rid in evidenced:
                meta = t["run_meta"][str(rid)]
                if (meta["workflow_file"], meta["event"]) == (file, run.get("event")) \
                        and (run.get("created_at") or "", int(run["id"])) > (meta["created"], rid):
                    return ("waiting_for_evidence", f"{side} run {run['id']} ({file}, {run.get('event')}) is newer than "
                            f"the evaluated run {rid}")
    return None


def current_drift(api, t, policy_source=None):
    """`(verdict_reason, detail)` for why the evidence no longer describes the pull request, or None when it still does:
    the pin moved (`stale_base`), the protected policy changed or cannot be read (`authority`), or a run of the evidence
    was superseded (`waiting_for_evidence`). Raises `Concluded` when the pull request is no longer open."""
    pr = api.get(f"repos/{t['repo']}/pulls/{t['pr']}")
    if pr.get("state") != "open":
        raise Concluded(f"pull request #{t['pr']} is {pr.get('state')}: nothing to publish")
    if pr["head"]["sha"] != t["head_sha"]:
        return ("stale_base", f"head moved to {pr['head']['sha'][:12]} (evaluated {t['head_sha'][:12]})")
    if pr["base"]["ref"] != t["base_ref"]:
        return ("stale_base", f"base ref is {pr['base']['ref']!r} (evaluated {t['base_ref']!r})")
    tip = api.get(f"repos/{t['repo']}/git/ref/heads/{t['base_ref']}")["object"]["sha"]
    if tip != t["base_sha"]:
        return ("stale_base", f"base tip moved to {tip[:12]} (evaluated {t['base_sha'][:12]})")
    return _policy_drift(api, t, policy_source or default_policy_source()) or _runs_drift(api, t)


def default_policy_source():
    """The protected policy: this repository's default branch, wherever the publisher runs."""
    return (os.environ.get("LANDING_POLICY_REPO", "banodoco/astrid-dev"), os.environ.get("LANDING_POLICY_REF", "main"))


def build_body(api, evidence, *, policy_source=None):
    """(tuple, check-run body) for evidence that is publishable now: verified, re-read against the pin, the protected
    policy and the runs, and shaped as a refusal if any of them moved. Posts nothing."""
    t = verify_evidence(evidence)
    body = payload(evidence, drifted=current_drift(api, t, policy_source))
    if body["conclusion"] not in ("success", "failure"):
        raise Refused("only success or failure is ever published")
    first = body["output"]["summary"].split("\n", 1)[0]
    reason = first.removeprefix("verdict_reason=")
    if not first.startswith("verdict_reason=") or reason not in lv.REASONS or (reason == "ok") != (body["conclusion"] == "success"):
        raise Refused(f"the summary must begin with the verdict_reason of the conclusion, not {first!r}")
    return t, body


def last_read(api, evidence, t, body, *, policy_source=None):
    """`body`, or the `authority` failure that replaces a success, after the reads closest to the post: the pull request is
    still open (else `Concluded`) and the protected policy is still the evaluated one and readable. The earlier drift read
    precedes the run listing and the latest-check lookup; a revocation in that window must not publish a green."""
    pr = api.get(f"repos/{t['repo']}/pulls/{t['pr']}")
    if pr.get("state") != "open":
        raise Concluded(f"pull request #{t['pr']} is {pr.get('state')}: nothing to publish")
    drift = _policy_drift(api, t, policy_source or default_policy_source())
    return payload(evidence, drifted=drift) if drift and body["conclusion"] == "success" else body


def publish(api, evidence, *, shadow=False, policy_source=None):
    t, body = build_body(api, evidence, policy_source=policy_source)
    if shadow:
        return body
    body = last_read(api, evidence, t, body, policy_source=policy_source)
    api.post(f"repos/{t['repo']}/check-runs", body)
    return body


def latest_published(api, repo, head, *, app_id=None):
    """The newest `landing / no-regressions` check run on `head` (by the publisher App when `app_id` is known), or None.
    GitHub evaluates a required check by its newest run of that name, so this is the result the branch rules see."""
    got = api.get(f"repos/{repo}/commits/{head}/check-runs?check_name={CHECK_QUERY}&per_page=100")
    runs = [c for c in got.get("check_runs", [])
            if c.get("name") == lv.CHECK_NAME and (app_id is None or (c.get("app") or {}).get("id") == int(app_id))]
    return max(runs, key=lambda c: c["id"], default=None)


def _digest_line(summary):
    return next((l for l in (summary or "").splitlines() if l.startswith("evidence_sha256=")), None)


def same_result(check, body):
    """True when the published check run already says exactly what `body` would: the same binding, conclusion and
    evidence digest. A different tuple, conclusion or digest is a new result that must supersede it."""
    return (check.get("external_id") == body["external_id"] and check.get("conclusion") == body["conclusion"]
            and _digest_line((check.get("output") or {}).get("summary")) == _digest_line(body["output"]["summary"]))


def main(argv=None, api=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", required=True, metavar="FILE")
    ap.add_argument("--shadow", action="store_true", help="print the request body; post nothing")
    ap.add_argument("--policy-repo", help="repository holding the protected policy (default $LANDING_POLICY_REPO or banodoco/astrid-dev)")
    ap.add_argument("--policy-ref", help="its protected ref (default $LANDING_POLICY_REF or main)")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 1 if e.code else 0
    try:
        evidence = json.loads(Path(args.evidence).read_text())
        source = default_policy_source()
        source = (args.policy_repo or source[0], args.policy_ref or source[1])
        body = publish(api or Api(), evidence, shadow=args.shadow, policy_source=source)
    except Concluded as e:
        print(f"publish landing verdict: not published: {e}", file=sys.stderr)
        return 0
    except (Refused, OSError, ValueError, lv.cc.GhError, KeyError) as e:
        print(f"publish landing verdict: refused: {e}", file=sys.stderr)
        return 1
    print(json.dumps(body, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
