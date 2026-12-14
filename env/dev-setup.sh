#!/usr/bin/env bash
# Prepare Astrid from source on Linux. No agent tools or services required.
set -euo pipefail
unset META_API_KEY MODAL_PROXY_TOKEN GLM_BASE_URL GLM_MODEL
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec python3 "$here/dev/releases.py" --setup "$@"
