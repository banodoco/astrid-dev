#!/usr/bin/env bash
# Local preflight. No inference, remote checks, workspace changes or service starts.
set -euo pipefail
unset META_API_KEY MODAL_PROXY_TOKEN GLM_BASE_URL GLM_MODEL
workspace="${ASTRID_WORKSPACE:-/workspace}"
current="${ASTRID_RELEASES:-$workspace/astrid-releases}/current"
skills="$HOME/.agents/skills"
receipt="$workspace/.astrid-cloud-setup"
failed=0
check() {
  local label="$1"
  shift
  if "$@" >/dev/null 2>&1; then echo "PASS $label"; else echo "FAIL $label" >&2; failed=1; fi
}
if [[ "${1:-}" != --installing ]]; then
  if [[ -r "$receipt" ]]; then head -1 "$receipt"; fi
  check 'Cloud setup finished for this user' grep -q "^ready uid=$(id -u) " "$receipt"
fi
for cmd in codex omp muse otto uv ffmpeg chromium; do
  check "$cmd on PATH" command -v "$cmd"
done
for name in astrid-dev-{start,leader,orchestrator,manager,worker,release} otto-dev-start; do
  check "$name on disk" test -s "$skills/$name/SKILL.md"
done
dev=$(readlink -f "$skills/astrid-dev-start/repo" || true)
otto=$(readlink -f "$skills/otto-dev-start/repo" || true)
check 'Contribution guidance' test -s "$dev/agent/shared/workstreams/release-contribution.md"
check 'Astrid Otto pin' python3 -c '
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
check 'Astrid skills match sources' python3 "$dev/scripts/astrid_dev.py" skills check
check 'Otto skills match sources' "$workspace/astrid-dev.env/otto-upstream/bin/otto" --root "$otto" skills check
check 'Selected checkout and sources' python3 - "$current" <<'PY'
import json,sys,subprocess
from pathlib import Path
p=Path(sys.argv[1])
snap=json.loads((p/'snapshot.json').read_text())
for name in ('astrid-app', 'astrid-agent', 'astrid-runtime', 'VibeComfy'):
    sha = snap['development_heads'][name]
    if subprocess.check_output(['git','-C',p/name,'rev-parse','HEAD'],text=True).strip()!=sha:
        sys.exit(1)
PY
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
