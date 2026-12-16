#!/usr/bin/env bash
# Local preflight. No inference, remote checks, workspace changes or service starts.
set -euo pipefail
unset META_API_KEY MODAL_PROXY_TOKEN GLM_BASE_URL GLM_MODEL
here="$(dirname -- "$(readlink -f -- "$0")")"
workspace="${ASTRID_WORKSPACE:?missing workspace}"
profile="${2:-${here##*/}}"
source "$here/profiles.sh"
astrid_profile
current="${ASTRID_RELEASES:-$workspace/astrid-releases}/current"
skills="${3:-$(cat "$here/skills")}"
workflow="${4:-$(cat "$here/python")}"
dev="${5:-$(cat "$here/dev")}"
export PATH="$(dirname "$workflow"):$PATH"
echo "Checking $profile in $workspace"
failed=0
check() {
  local label="$1"
  shift
  if "$@" >/dev/null 2>&1; then echo "PASS $label"; else echo "FAIL $label" >&2; failed=1; fi
}
if [[ "${1:-}" != --installing ]]; then
  if [[ -r "$receipt" ]]; then head -1 "$receipt"; fi
  check 'Setup finished for this user' grep -q "^ready uid=$(id -u) " "$receipt"
fi
for cmd in "${tools[@]}" otto uv ffmpeg chromium; do
  check "$cmd on PATH" command -v "$cmd"
done
for name in astrid-dev-{start,leader,orchestrator,manager,worker,release,prepare-a-development-environment} otto-dev-start; do
  check "$name on disk" test -s "$skills/$name/SKILL.md"
done
otto="$workspace/otto/dev"
if [[ $profile == codex ]]; then
  check 'Installed Modal providers match Astrid' "$workflow" -c '
import json,sys
from pathlib import Path
expected,actual = (json.loads(Path(path).read_text())["providers"] for path in sys.argv[1:])
sys.exit(any(actual.get(key) != provider for key,provider in expected.items()))
' "$dev/env/codex/modal-models.json" "$workspace/modal-omp/models.yml"
fi
check 'Astrid skill source' test "$skills/astrid-dev-start/repo" -ef "$dev"
check 'Otto skill source' test "$skills/otto-dev-start/repo" -ef "$otto"
check 'Contribution guidance' test -s "$dev/agent/shared/workstreams/release-contribution.md"
check 'Astrid Otto pin' "$workflow" -c '
import json,sys,tomllib
from importlib.metadata import distribution
pin=tomllib.load(open(sys.argv[1],"rb"))["otto"]["commit"]
sys.exit(json.loads(distribution("banodoco-otto").read_text("direct_url.json"))["vcs_info"]["commit_id"]!=pin)
' "$dev/otto.toml"
for mode in otto-dev otto-upstream; do
  check "editable $mode" "$workspace/astrid-dev.env/$mode/bin/python" -Ic '
import json,otto,sys
from importlib.metadata import distribution
sys.exit(not json.loads(distribution("banodoco-otto").read_text("direct_url.json"))["dir_info"]["editable"])'
done
check 'Astrid skills match sources' "$workflow" "$dev/scripts/astrid_dev.py" skills check
check 'Otto skills match sources' "$workspace/astrid-dev.env/otto-upstream/bin/otto" --root "$otto" skills check
check 'Selected branches, origins and commits' python3 "$here/releases.py" status
check 'Activation script' test -s "$current/activate.sh"
check 'Editable product packages' "$current/.venv/bin/python" -Ic '
import astrid,astrid_runtime,astrid_runtime_client,vibecomfy,json,sys
from importlib.metadata import distribution
from pathlib import Path
from urllib.parse import unquote,urlparse
for name,rel in (("astrid","astrid-agent"),("astrid-runtime","astrid-runtime"),("astrid-runtime-client","astrid-runtime/packages/python"),("vibecomfy","VibeComfy")):
 d=json.loads(distribution(name).read_text("direct_url.json"))
 if not d["dir_info"]["editable"] or Path(unquote(urlparse(d["url"]).path)).resolve()!=Path(sys.argv[1],rel).resolve(): sys.exit(1)
' "$current"
check 'Frontend dependencies' test -x "$current/astrid-app/node_modules/.bin/vite"
check 'Remotion dependencies' test -s "$current/astrid-agent/remotion/node_modules/@remotion/bundler/package.json"
for kind in effects animations transitions; do
  check "Remotion $kind registry" test -s "$current/astrid-agent/remotion/src/$kind.generated.ts"
done
echo 'This checks local provisioning. Verify skill discovery in the session and product behavior separately.'
exit "$failed"
