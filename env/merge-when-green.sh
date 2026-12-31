#!/usr/bin/env bash
# Merge a pull request once the contract for its base says it may land (a landing branch is only ever evaluated, never merged); stop without merging on any refusal.
# Usage: env/merge-when-green.sh <owner/repo> <number> [squash|merge]
#
# A pull request into a landing branch (any `release/<N>/main`, as ci/required-checks.json names them, so every future
# release inherits it) is decided by scripts/landing_verdict.py alone: the same evaluator whose verdict the trusted
# publisher posts as `landing / no-regressions`. For those branches this script is read-only: it waits for the verdict,
# prints it, and exits 0 (verdict ok: the Lead broker lands it, under the GitHub ruleset) or 1 (refused). It never merges
# one and never waives a red check, so this repository has no second writer to a release branch. Any other base keeps
# the ordinary rule: every check on the head finished and none failed, then the merge below.
set -uo pipefail
repo=$1; pr=$2; method=${3:-squash}
root=$(cd "$(dirname "$0")/.." && pwd)
verdict=$(mktemp); trap 'rm -f "$verdict"' EXIT
while :; do
  if ! sha=$(gh api "repos/$repo/pulls/$pr" --jq '.merged, .head.sha, .base.ref' | tr '\n' ' '); then
    sleep 60
    continue
  fi
  case $sha in true*) echo "$repo#$pr already merged"; exit 0;; esac
  read -r _ sha base <<<"$sha"
  if python3 "$root/scripts/landing_verdict.py" --match-only --repo "$repo" --pr "$pr" --base-ref "$base"; then
    # Landing branch: the one evaluator decides. 0 land, 3 evidence still running, 1 refused, 2 unreadable (retry).
    python3 "$root/scripts/landing_verdict.py" --repo "$repo" --pr "$pr" --out "$verdict" >/dev/null 2>&1
    case $? in
      0) evaluated=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["tuple"]["head_sha"])' "$verdict")
         if [ "$evaluated" = "$sha" ]; then
           echo "$repo#$pr $sha landing verdict ok (verdict_reason=ok): not merged here; the Lead broker lands it"
           exit 0
         fi;;
      1) python3 -c 'import json,sys; v=json.load(open(sys.argv[1])); print("%s#%s %s not merged: verdict_reason=%s" % (sys.argv[2], sys.argv[3], v["tuple"]["head_sha"], v["verdict_reason"])); [print("  - %s: %s" % (b["reason"], b["detail"])) for b in v["blockers"][:10]]' "$verdict" "$repo" "$pr"
         exit 1;;
    esac
    sleep 60
    continue
  fi
  if ! out=$(gh api "repos/$repo/commits/$sha/check-runs?per_page=100" --jq '[.total_count,
    ([.check_runs|group_by(.name)[]|max_by(.started_at)|select(.status!="completed")]|length),
    ([.check_runs|group_by(.name)[]|max_by(.started_at)|select(.status=="completed" and (.conclusion|IN("success","skipped","neutral")|not))|.name]|join(","))]|@tsv'); then
    sleep 60
    continue
  fi
  total=$(cut -f1 <<<"$out"); pending=$(cut -f2 <<<"$out"); bad=$(cut -f3 <<<"$out")
  if [ "${total:-0}" -gt 0 ] && [ "$pending" = 0 ]; then
    if [ -n "$bad" ]; then echo "$repo#$pr $sha not merged: failed [$bad]"; exit 1; fi
    break
  fi
  sleep 60
done
gh api -X PUT "repos/$repo/pulls/$pr/merge" -f merge_method="$method" -f sha="$sha" --jq '"merged " + .sha'
