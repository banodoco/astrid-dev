#!/usr/bin/env bash
# Backwards-compatible Codex Cloud install hook.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec bash "$here/../install.sh" --profile codex "$@"
