#!/usr/bin/env bash
# Merge a pull request once every check on its head passes; stop without merging on any failure.
# Usage: env/merge-when-green.sh <owner/repo> <number> [squash|merge]
set -uo pipefail
repo=$1; pr=$2; method=${3:-squash}
while :; do
  if ! sha=$(gh api "repos/$repo/pulls/$pr" --jq '.merged, .head.sha' | tr '\n' ' '); then
    sleep 60
    continue
  fi
  case $sha in true*) echo "$repo#$pr already merged"; exit 0;; esac
  sha=${sha#* }; sha=${sha% }
  if ! out=$(gh api "repos/$repo/commits/$sha/check-runs?per_page=100" --jq '[.total_count,
    ([.check_runs|group_by(.name)[]|max_by(.started_at)|select(.status!="completed")]|length),
    ([.check_runs|group_by(.name)[]|max_by(.started_at)|select(.status=="completed" and (.conclusion|IN("success","skipped","neutral")|not))|.name]|join(","))]|@tsv'); then
    sleep 60
    continue
  fi
  total=$(cut -f1 <<<"$out"); pending=$(cut -f2 <<<"$out"); bad=$(cut -f3 <<<"$out")
  if [ "${total:-0}" -gt 0 ] && [ "$pending" = 0 ]; then break; fi
  sleep 60
done
if [ -n "$bad" ]; then echo "$repo#$pr $sha not merged: failed [$bad]"; exit 1; fi
gh api -X PUT "repos/$repo/pulls/$pr/merge" -f merge_method="$method" -f sha="$sha" --jq '"merged " + .sha'
