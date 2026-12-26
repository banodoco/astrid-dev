#!/usr/bin/env bash
# Prepare an isolated Linux source environment. Does not launch services.
#
# --workspace-only prepares the Python environment and the Runtime source
# workspace/profile (astrid-dev release-18 F3) without the editor toolchain, npm
# dependencies or Remotion build. It is the cold-bootstrap path the hosted smoke
# workflow runs.
set -euo pipefail
workspace_only=false
root=""
for arg in "$@"; do
  case $arg in
    --workspace-only) workspace_only=true ;;
    -h|--help) echo 'Usage: setup-source.sh [--workspace-only] <snapshot-dir>'; exit 0 ;;
    -*) echo "Unknown option: $arg" >&2; exit 2 ;;
    *) root="$arg" ;;
  esac
done
[[ -n "$root" ]] || { echo 'Usage: setup-source.sh [--workspace-only] <snapshot-dir>' >&2; exit 2; }
workspace_helper="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/source-workspace.sh"
cd -P -- "$root"
root="$PWD"
tools="$HOME/.local/share/astrid-dev/editor"
host_path="${PATH//"$tools/bin:"/}"
if [[ $(uname -sm) != "Linux x86_64" ]]; then
  echo 'Source setup requires Linux x86_64.' >&2
  exit 1
fi
for repo in astrid-app astrid-agent astrid-runtime VibeComfy; do
  [[ -d "$repo/.git" ]] || continue
  changes=$(git -C "$repo" status --porcelain)
  if [[ -n "$changes" ]]; then
    echo "Local changes in $root/$repo. Save them before re-running setup." >&2
    exit 1
  fi
done
export PATH="$host_path"
command -v uv >/dev/null || { echo "Missing uv" >&2; exit 1; }
if ! $workspace_only; then
  for tool in ffmpeg node npm chromium; do
    command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
  done
  if (( $(node -p 'process.versions.node.split(".")[0]') < 22 )); then
    echo 'Frontend setup needs host Node 22 or newer.' >&2
    exit 1
  fi
  editor_ready() (
    export PATH="$tools/bin:$host_path"
    [[ -x "$tools/bin/node" && -x "$tools/bin/npm" && -x "$tools/bin/bun" &&
       "$(node -v)" == v20.19.4 && "$(npm -v)" == 10.8.2 && "$(bun -v)" == 1.3.14 ]]
  )
  if ! editor_ready; then
    npm install --prefix "$tools" --no-audit --no-fund --ignore-scripts \
      node-linux-x64@20.19.4 npm@10.8.2 @oven/bun-linux-x64@1.3.14
    mkdir -p "$tools/bin"
    ln -sfn ../node_modules/node-linux-x64/bin/node "$tools/bin/node"
    ln -sfn ../node_modules/npm/bin/npm-cli.js "$tools/bin/npm"
    ln -sfn ../node_modules/@oven/bun-linux-x64/bin/bun "$tools/bin/bun"
  fi
  editor_ready || { echo "Unexpected editor tool versions" >&2; exit 1; }
fi
if [[ ! -x .venv/bin/python ]]; then
  uv venv --python 3.12 .venv
fi
packages=(-e ./astrid-agent -e ./astrid-runtime -e ./astrid-runtime/packages/python)
if [[ -d ./VibeComfy/.git ]]; then packages+=(-e ./VibeComfy); fi
uv pip install --python .venv/bin/python "${packages[@]}"
uv pip check --python .venv/bin/python
if ! $workspace_only; then
  for project in astrid-agent/remotion astrid-app; do
    (
      cd "$project"
      digest=$(sha256sum package-lock.json package.json)
      expected=node_modules/@remotion/bundler/package.json
      if [[ "$project" == "astrid-app" ]]; then expected=node_modules/vite/package.json; fi
      if [[ -s "$expected" && -f node_modules/.astrid-dev-ready && "$(cat node_modules/.astrid-dev-ready)" == "$digest" ]]; then
        exit 0
      fi
      if [[ "$project" == "astrid-app" ]]; then
        # Use the host Node for frontend dependencies that require Node 22+.
        PATH="$host_path" npx --yes npm@11 ci --no-audit --no-fund
      else
        # Remotion pins engines.node=20.19.4 / npm=10.8.2 with engine-strict=true, so install it
        # with the toolchain just provisioned in "$tools/bin", not the host Node.
        PATH="$tools/bin:$host_path" npm ci --no-audit --no-fund
      fi
      printf '%s\n' "$digest" >node_modules/.astrid-dev-ready
    )
  done
fi
cat > activate.sh <<'ACTIVATE'
# Source from Bash. Use the physical snapshot path even after a switch.
root="$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$root/.venv/bin/activate"
export PATH="$HOME/.local/share/astrid-dev/editor/bin:$PATH"
export ASTRID_CHECKOUT="$root/astrid-agent"
export RUNTIME_CHECKOUT="$root/astrid-runtime"
export ASTRID_RUNTIME_CHECKOUT="$RUNTIME_CHECKOUT"
export ASTRID_RUNTIME_PYTHON="$VIRTUAL_ENV/bin/python"
export ASTRID_REMOTION_BROWSER_EXECUTABLE="$(command -v chromium || true)"
export PYTHONPATH="$ASTRID_CHECKOUT:$RUNTIME_CHECKOUT"
# VibeComfy is an optional generation dependency of the snapshot: the pack host
# refuses to start when ASTRID_VIBECOMFY_CHECKOUT is not a checkout at the
# recipe's pin, so bind it only when the snapshot carries one.
if [[ -d "$root/VibeComfy/.git" ]]; then
  export ASTRID_VIBECOMFY_CHECKOUT="$root/VibeComfy"
  export PYTHONPATH="$PYTHONPATH:$root/VibeComfy"
fi
export DATA="$root/data"
export ASTRID_RUNTIME_DATA_ROOT="$DATA"
export XDG_STATE_HOME="$DATA/state"
ACTIVATE
source ./activate.sh
if $workspace_only; then
  python -c 'import astrid, astrid_runtime, astrid_runtime_client'
else
  python -c 'import astrid, astrid_runtime, astrid_runtime_client, vibecomfy'
  (cd astrid-agent && python scripts/gen_effect_registry.py --bundled-only)
  for kind in effects animations transitions; do
    test -s "astrid-agent/remotion/src/$kind.generated.ts"
  done
fi
# F3: create the Runtime source workspace and its retained source profile so the
# CLI (`status`, `timelines`, `hivemind search`) works from this clean checkout.
bash "$workspace_helper" "$root"
echo "Prepared $root. In Bash run: source $root/activate.sh"
