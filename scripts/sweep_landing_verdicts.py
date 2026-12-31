#!/usr/bin/env python3
"""Re-evaluate every open pull request into a landing branch and publish the result when it changed.

  python3 scripts/sweep_landing_verdicts.py [--shadow] [--policy ci/required-checks.json]

A published `landing / no-regressions` success describes one exact tuple (base tip, head, policy, runs). When any of them
moves (a push to the base, a new or re-run CI run, a changed protected policy) that success is stale, and nothing but a
newer check run of the same name takes its place: GitHub reads a required check by its newest run. This sweep is that
replacement, run on a schedule (and on `repository_dispatch` for a single pull request) by
`.github/workflows/publish-landing-verdict.yml`, so a stale success is withdrawn by a failure on the same head without
anyone dispatching anything.

For each open, non-draft pull request into a landing branch of every repository in the policy it evaluates exactly as
`scripts/landing_verdict.py` does, builds the body exactly as `scripts/publish_landing_verdict.py` does (re-reading the
pin, the protected policy and the runs), and posts it only when it differs from the newest published result (same binding,
conclusion and evidence digest): an unchanged answer is not posted again. A pull request that merged or closed since it was
listed is skipped, never answered by a refusal on its own head; the protected policy is read again immediately before each
post, so a revoked or unreadable policy publishes a refusal, not a stale success. One pull request that cannot be read is reported
and does not stop the others. `--shadow` posts nothing and says what it would post. Exit 0: every pull request was handled.
1: at least one could not be (the others were still handled).
"""
import argparse
import importlib.util
import json
import os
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


lv = _load("landing_verdict", _HERE / "landing_verdict.py")
pub = _load("publish_landing_verdict", _HERE / "publish_landing_verdict.py")


def landing_pulls(api, policy):
    """([(repo, number, head sha)], {repo: why}): every open, non-draft pull request into a landing branch of the policy,
    and the repositories whose pull request list could not be read (one repository's failure never hides another's)."""
    out, failed = [], {}
    for repo in sorted(policy["repositories"]):
        page, found = 1, []
        try:
            while True:
                got = api.get(f"repos/{repo}/pulls?state=open&per_page=100&page={page}")
                for pr in got:
                    if not pr.get("draft") and lv.landing_branch(policy, pr["base"]["ref"]):
                        found.append((repo, int(pr["number"]), pr["head"]["sha"]))
                if len(got) < 100:
                    break
                page += 1
        except Exception as e:  # one repository's listing failing must not stop the others being swept
            failed[repo] = f"{type(e).__name__}: {e}"
            continue
        out += found
    return out, failed


def sweep(gh, api, policy, cache_root, *, shadow=False, app_id=None, policy_source=None):
    """One record per pull request: {repo, pr, head, action, verdict_reason, conclusion}; action is `posted`,
    `would-post` (shadow), `unchanged` or `error: ...`.

    Each pull request is its own failure boundary. Whatever goes wrong reading or publishing one (GitHub, the publisher's
    own reads, the evidence) is reported as that pull request's `error` and the rest are still handled, so a stale
    success on one pull request is never left standing because another could not be read."""
    records = []
    pulls, failed = landing_pulls(api, policy)
    for repo, why in sorted(failed.items()):
        records.append({"repo": repo, "pr": None, "head": None, "action": f"error: {why}"})
    for repo, number, head in pulls:
        record = {"repo": repo, "pr": number, "head": head}
        try:
            facts = lv.collect(gh, policy, repo, number)
            evidence = lv.evaluate(gh, policy, facts, cache_root)
            tup, body = pub.build_body(api, evidence, policy_source=policy_source)
            last = pub.latest_published(api, repo, tup["head_sha"], app_id=app_id)
            if last is not None and pub.same_result(last, body):
                record["action"] = "unchanged"
            elif shadow:
                record["action"] = "would-post"
            else:
                body = pub.last_read(api, evidence, tup, body, policy_source=policy_source)
                if last is not None and pub.same_result(last, body):
                    record["action"] = "unchanged"
                else:
                    api.post(f"repos/{repo}/check-runs", body)
                    record["action"] = "posted"
            record.update(head=tup["head_sha"], verdict_reason=body["output"]["summary"].split("\n", 1)[0].split("=", 1)[1],
                          conclusion=body["conclusion"])
        except pub.Concluded as e:  # merged or closed since it was listed: its landing is not answered by a refusal
            record["action"] = f"skipped: {e}"
        except Exception as e:  # the failure boundary of one pull request (see above)
            record["action"] = f"error: {type(e).__name__}: {e}"
        records.append(record)
    return records


def main(argv=None, gh=None, api=None, cache_root=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--policy", default=str(lv.DEFAULT_POLICY))
    ap.add_argument("--shadow", action="store_true", help="post nothing; report what would be posted")
    ap.add_argument("--policy-repo", help="repository holding the protected policy (default $LANDING_POLICY_REPO or banodoco/astrid-dev)")
    ap.add_argument("--policy-ref", help="its protected ref (default $LANDING_POLICY_REF or main)")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        policy = lv.load_policy(args.policy)
        source = pub.default_policy_source()
        source = (args.policy_repo or source[0], args.policy_ref or source[1])
        records = sweep(gh or lv.cc.Gh(), api or pub.Api(), policy,
                        cache_root or os.environ.get("TMPDIR") or tempfile.gettempdir(), shadow=args.shadow,
                        app_id=os.environ.get("LANDING_PUBLISHER_APP_ID") or None, policy_source=source)
    except (lv.Refusal, lv.cc.GhError, OSError, KeyError) as e:
        print(f"sweep landing verdicts: {e}", file=sys.stderr)
        return 2
    for record in records:
        print(json.dumps(record, sort_keys=True))
    return 1 if any(r["action"].startswith("error") for r in records) else 0


if __name__ == "__main__":
    sys.exit(main())
