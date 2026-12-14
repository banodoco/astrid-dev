#!/usr/bin/env bash
# Prepare Astrid from source on Linux. No agent tools or services required.
set -euo pipefail
unset META_API_KEY MODAL_PROXY_TOKEN GLM_BASE_URL GLM_MODEL ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN OPENAI_API_KEY
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec python3 "$here/dev/releases.py" --setup "$@"
