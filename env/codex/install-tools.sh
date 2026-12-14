#!/usr/bin/env bash
set -euo pipefail
bin="$HOME/.local/bin"
tools="$HOME/.local/share/astrid-cloud"
mkdir -p "$bin" "$tools"
export PATH="$bin:$PATH"
if ! command -v codex >/dev/null; then
  npm install -g --prefix "$HOME/.local" --no-audit --no-fund @openai/codex
fi
if ! command -v omp >/dev/null; then
  npm install --prefix "$tools/omp" --ignore-scripts --no-audit --no-fund \
    @oven/bun-linux-x64@1.4.5 @oh-my-pi/pi-coding-agent@19.6.1
  cat > "$bin/omp" <<'WRAPPER'
#!/usr/bin/env bash
root="$(dirname -- "$(readlink -f -- "$0")")/../share/astrid-cloud/omp/node_modules"
exec "$root/@oven/bun-linux-x64/bin/bun" "$root/.bin/omp" "$@"
WRAPPER
  chmod +x "$bin/omp"
fi
if ! command -v muse >/dev/null; then
  curl -fsSL --retry 2 https://dev.meta.ai/install.sh -o "$tools/muse-install.sh"
  MUSE_NO_MODIFY_PATH=1 MUSE_INSTALL_DIR="$bin" bash "$tools/muse-install.sh"
fi
codex --version
omp --version
muse --version
