#!/usr/bin/env bash
# Bootstrap the Runtime source workspace and its retained source profile so
# `python -m astrid status`, `timelines` and `hivemind search` work from a clean
# source checkout (astrid-dev release-18 F3). No Runtime or Agent code is edited;
# this only calls the seams those repositories already ship.
#
# It writes the input source manifest, then `astrid-runtime workspace create`
# validates it and persists the retained profile at
# <data-root>/runtime/source-profiles/<profile>.json, which is exactly what the
# CLI reads. `python -m astrid.services declare` supplies the service declaration
# (pack host and chat) when bun is available.
#
# Usage: source-workspace.sh <snapshot-dir> [profile]
#   <snapshot-dir> holds side-by-side astrid-agent and astrid-runtime checkouts.
#   Run it with the source environment active: source <snapshot-dir>/activate.sh
set -euo pipefail
root="$(cd -P -- "${1:?expected the snapshot directory}" && pwd)"
profile="${2:-astrid}"
agent="$root/astrid-agent"
runtime="$root/astrid-runtime"
environment="${VIRTUAL_ENV:-$root/.venv}"
python="$environment/bin/python"
data="${ASTRID_RUNTIME_DATA_ROOT:-$root/data}"
[[ -x "$python" ]] || { echo "No source interpreter at $python. Activate $root/activate.sh first." >&2; exit 1; }
for repo in "$agent" "$runtime"; do
  [[ -d "$repo/.git" ]] || { echo "Missing source checkout: $repo" >&2; exit 1; }
done
mkdir -p "$data"
manifest="$data/source-manifest.json"
declaration=""
if bun="$(command -v bun)"; then
  "$python" -m astrid.services declare --source-checkout "$agent" \
    --data-root "$data" --bun "$bun" > "$data/services.json"
  declaration="$data/services.json"
fi
"$python" - "$manifest" "$agent" "$runtime" "$environment" "$declaration" <<'PY'
import json
import sys
from pathlib import Path

manifest, agent, runtime, environment, declaration = sys.argv[1:6]
payload = {
    "profile": "astrid",
    "source_checkout": agent,
    "runtime_checkout": runtime,
    "runtime_environment": environment,
}
if declaration:
    payload["service_declaration"] = declaration
Path(manifest).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
PY
# Validate the manifest and persist the retained profile the CLI reads.
"$python" -m astrid_runtime workspace create --profile "$profile" \
  --data-root "$data" --realm-root "$data/runtime/realms/scratch" \
  --realm-id scratch --source-manifest "$manifest" --json
profile_path="$data/runtime/source-profiles/$profile.json"
[[ -s "$profile_path" ]] || { echo "Runtime did not persist $profile_path" >&2; exit 1; }
echo "Source workspace ready: $profile_path"
