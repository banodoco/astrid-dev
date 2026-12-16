#!/usr/bin/env bash
set -euo pipefail
bin="$HOME/.local/bin"
tools="$HOME/.local/share/astrid-env/tools"
mkdir -p "$bin" "$tools"
export PATH="$bin:$PATH"
write_omp_launcher() {
  cat > "$bin/omp" <<'WRAPPER'
#!/usr/bin/env bash
# Astrid-managed OMP launcher
share="$(dirname -- "$(readlink -f -- "$0")")/../share/astrid-env"
root="$share/tools/omp/node_modules"
# Cloud restores the home directory read-only during ordinary tasks. Keep
# OMP's database beside the workspace catalog. Leave isolated runners alone.
if [[ -z ${PI_CODING_AGENT_DIR:-} && -r "$share/codex/workspace" ]]; then
  workspace=$(<"$share/codex/workspace")
  [[ $workspace == /* && -d $workspace ]] || { echo "Missing Astrid workspace" >&2; exit 1; }
  # A restored snapshot can have an old catalog even if no setup hook ran.
  if [[ ${1:-} != --version && -f "$share/codex/modal_catalog.py" ]]; then
    python3 -I "$share/codex/modal_catalog.py" "$workspace" || exit 1
  fi
  if [[ -f "$workspace/modal-omp/models.yml" ]]; then
    export PI_CODING_AGENT_DIR="$workspace/modal-omp"
  fi
fi
exec "$root/@oven/bun-linux-x64/bin/bun" "$root/.bin/omp" "$@"
WRAPPER
  chmod +x "$bin/omp"
}

# Existing installs reuse the pinned binaries. Upgrade only our own launcher.
upgrade_omp_launcher() {
  [[ $(command -v omp) == "$bin/omp" && -f "$bin/omp" && ! -L "$bin/omp" ]] || return 0
  if grep -Fqx '# Astrid-managed OMP launcher' "$bin/omp" || cmp -s "$bin/omp" - <<'LEGACY'
#!/usr/bin/env bash
root="$(dirname -- "$(readlink -f -- "$0")")/../share/astrid-env/tools/omp/node_modules"
exec "$root/@oven/bun-linux-x64/bin/bun" "$root/.bin/omp" "$@"
LEGACY
  then
    write_omp_launcher
  fi
}

install_tool() {
  case "$1" in
    codex|claude)
      local package=@openai/codex
      if [[ $1 == claude ]]; then package=@anthropic-ai/claude-code; fi
      npm install -g --prefix "$HOME/.local" --no-audit --no-fund "$package"
      ;;
    omp)
      npm install --prefix "$tools/omp" --ignore-scripts --no-audit --no-fund \
        @oven/bun-linux-x64@1.4.5 @oh-my-pi/pi-coding-agent@19.6.1
      write_omp_launcher
      ;;
    muse)
      curl -fsSL --retry 2 https://dev.meta.ai/install.sh -o "$tools/muse-install.sh"
      MUSE_NO_MODIFY_PATH=1 MUSE_INSTALL_DIR="$bin" bash "$tools/muse-install.sh"
      ;;
    *) echo "No installer for $1" >&2; return 2 ;;
  esac
}
for tool in "$@"; do
  if ! command -v "$tool" >/dev/null; then
    install_tool "$tool"
  elif [[ $tool == omp ]]; then
    upgrade_omp_launcher
  fi
  "$tool" --version
done
