#!/usr/bin/env bash
# Keep the hook and installer in one shell so the EXIT trap covers both.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
for arg in "$@"; do
  case $arg in
    --dry-run|-h|--help) exec bash "$here/../install.sh" --profile codex "$@" ;;
  esac
done
source "$here/../dev/install-history.sh"
begin_install "${here%/env/codex}" cloud hook
source "$here/../install.sh" --profile codex "$@"
