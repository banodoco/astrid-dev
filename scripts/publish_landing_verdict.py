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
  - the pin is re-read just before posting: if the pull request's head or the base tip moved, or the pull request closed,
    the verdict is posted as a `stale_base` failure on the evidence's head, never as the success it recorded.

The check run's name is `landing / no-regressions`, its `external_id` the tuple's binding string, and the first line of
`output.summary` the machine header `verdict_reason=<reason>`; the Lead broker verifies the App identity, that string and
the head before it merges. `--shadow` prints the exact request body and posts nothing. Exit 0: published (or printed).
1: refused or the post failed.
"""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("landing_verdict", Path(__file__).resolve().parent / "landing_verdict.py")
lv = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lv)


class Refused(Exception):
    pass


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
    for key in ("policy_sha", "run_ids", "attempts"):
        if not t.get(key):
            raise Refused(f"evidence tuple lacks {key}")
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
    """The check-run request body. A drifted pin turns any record into a `stale_base` failure."""
    t = evidence["tuple"]
    if drifted:
        reason, conclusion = "stale_base", "failure"
        text = "\n".join([f"verdict_reason={reason}", "conclusion=failure",
                          f"evidence_sha256={evidence['evidence_sha256']}", "", f"- stale_base: {drifted}"])
    else:
        reason, conclusion = evidence["verdict_reason"], evidence["conclusion"]
        text = lv.summary_text(evidence)
    title = ("Landing: no regressions against the release branch" if conclusion == "success"
             else f"Landing refused: {reason}")
    return {"name": lv.CHECK_NAME, "head_sha": t["head_sha"], "status": "completed", "conclusion": conclusion,
            "external_id": evidence["external_id"],
            "output": {"title": title, "summary": text}}


def current_drift(api, t):
    """Why the evidence no longer describes the pull request, or None when it still does."""
    pr = api.get(f"repos/{t['repo']}/pulls/{t['pr']}")
    if pr.get("state") != "open":
        return f"pull request #{t['pr']} is {pr.get('state')}"
    if pr["head"]["sha"] != t["head_sha"]:
        return f"head moved to {pr['head']['sha'][:12]} (evaluated {t['head_sha'][:12]})"
    if pr["base"]["ref"] != t["base_ref"]:
        return f"base ref is {pr['base']['ref']!r} (evaluated {t['base_ref']!r})"
    tip = api.get(f"repos/{t['repo']}/git/ref/heads/{t['base_ref']}")["object"]["sha"]
    if tip != t["base_sha"]:
        return f"base tip moved to {tip[:12]} (evaluated {t['base_sha'][:12]})"
    return None


def publish(api, evidence, *, shadow=False):
    t = verify_evidence(evidence)
    body = payload(evidence, drifted=current_drift(api, t))
    if body["conclusion"] not in ("success", "failure"):
        raise Refused("only success or failure is ever published")
    if shadow:
        return body
    api.post(f"repos/{t['repo']}/check-runs", body)
    return body


def main(argv=None, api=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", required=True, metavar="FILE")
    ap.add_argument("--shadow", action="store_true", help="print the request body; post nothing")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 1 if e.code else 0
    try:
        evidence = json.loads(Path(args.evidence).read_text())
        body = publish(api or Api(), evidence, shadow=args.shadow)
    except (Refused, OSError, ValueError, lv.cc.GhError, KeyError) as e:
        print(f"publish landing verdict: refused: {e}", file=sys.stderr)
        return 1
    print(json.dumps(body, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
