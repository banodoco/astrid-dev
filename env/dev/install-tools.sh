#!/usr/bin/env bash
set -euo pipefail
bin="$HOME/.local/bin"
tools="$HOME/.local/share/astrid-env/tools"
mkdir -p "$bin" "$tools"
export PATH="$bin:$PATH"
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
      cat > "$bin/omp" <<'WRAPPER'
#!/usr/bin/env bash
root="$(dirname -- "$(readlink -f -- "$0")")/../share/astrid-env/tools/omp/node_modules"
exec "$root/@oven/bun-linux-x64/bin/bun" "$root/.bin/omp" "$@"
WRAPPER
      chmod +x "$bin/omp"
      ;;
    muse)
      curl -fsSL --retry 2 https://dev.meta.ai/install.sh -o "$tools/muse-install.sh"
      MUSE_NO_MODIFY_PATH=1 MUSE_INSTALL_DIR="$bin" bash "$tools/muse-install.sh"
      ;;
    *) echo "No installer for $1" >&2; return 2 ;;
  esac
}
for tool in "$@"; do
  if ! command -v "$tool" >/dev/null; then install_tool "$tool"; fi
  "$tool" --version
done
