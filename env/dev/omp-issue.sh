#!/usr/bin/env bash
# Optional, opt-in hook: install or check the OMP issue extension on this machine.
#
# Deliberately NOT wired into env/install.sh. It is machine setup only — it never
# starts a session, claims a plan, posts a comment or changes a profile — and it
# is idempotent, so it is safe to re-run and to preview with --dry-run.
#
# To avoid a second installer to keep in sync, it delegates to the extension
# checkout's own installer/doctor (integrations/astrid/{install,doctor}.sh); the
# extension and its private OMP_ISSUE_* contract stay owned by that checkout.
#
#   bash env/dev/omp-issue.sh install --repo /path/to/issue-channel [--profile linux|claude|codex] [--dry-run]
#   bash env/dev/omp-issue.sh doctor  --repo /path/to/issue-channel [--profile linux|claude|codex] [--omp BIN] [--json]
#
# Profiles mirror env/install.sh: linux has no OMP CLIs; claude and codex install
# OMP 19.6.1. Whatever OMP is on PATH is what the extension targets (17.4.0 or
# 19.6.1); the extension supports both.
set -euo pipefail

usage() {
  echo 'Usage: bash env/dev/omp-issue.sh <install|doctor> --repo DIR [--profile linux|claude|codex] [--dry-run] [--omp BIN] [--json]'
}

cmd="${1:-}"
shift || true
if [[ $cmd != install && $cmd != doctor ]]; then usage >&2; exit 2; fi

repo=""
profile="linux"
dry_run=false
omp="omp"
json=false
while (( $# )); do
  case "$1" in
    --repo) repo="${2:?--repo needs a value}"; shift 2 ;;
    --profile) profile="${2:?--profile needs a value}"; shift 2 ;;
    --dry-run) dry_run=true; shift ;;
    --omp) omp="${2:?--omp needs a value}"; shift 2 ;;
    --json) json=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done

[[ -n $repo ]] || { echo 'omp-issue: --repo <issue-channel checkout> is required' >&2; exit 2; }
[[ -d $repo ]] || { echo "omp-issue: no such checkout $repo" >&2; exit 3; }
repo="$(cd -- "$repo" && pwd -P)"

script="$repo/integrations/astrid/$cmd.sh"
[[ -f $script ]] || { echo "omp-issue: $script not found (is --repo an issue-channel checkout?)" >&2; exit 3; }

args=(--profile "$profile")
if [[ $cmd == install ]]; then
  $dry_run && args+=(--dry-run)
else
  args+=(--omp "$omp")
  $json && args+=(--json)
fi

echo "omp-issue $cmd (profile $profile) -> $script"
exec bash "$script" "${args[@]}"
