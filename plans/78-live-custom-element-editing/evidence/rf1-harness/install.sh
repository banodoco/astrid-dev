#!/usr/bin/env bash
# RF.1 A.0a / A.0b — the isolated Linux stack on the pinned tuple, then pack add.
#
# A.0a drives the App's own committed Linux launcher,
# `scripts/save-loop/start-isolated-linux.sh` (astrid-app `release/19/main`).
# It owns its program, data, HOME/XDG, logs and ports under `SL1_SCRATCH` and
# installs from that App checkout's committed `public/install-manifest.json`, so
# the tuple is the checkout's own pins instead of a hand-written command.
# Source: astrid-app `scripts/save-loop/README.md` §"Synthetic save-loop sweep"
# — "The older scripts/save-loop/start-isolated-linux.sh remains available for a
# foreground isolated stack. It uses SL1_SCRATCH and replaces only its own marked
# previous stack." This is the Linux `$0` CPU venue named by the lane's
# `R19-MW-RF1-HARNESS-OWNER` ruling; `scripts/astrid-release/astrid-release` is
# the macOS/APFS route and is not used here (its README: build/start/update
# require macOS).
#
# A.0b adds the motion pack into that running stack and checks the next commit
# resolves on the SAME Runtime PID (no restart). Its argv has no committed
# source, so it stays `PIN AT FREEZE` and `--apply` prints the stack command
# environment for it instead of guessing arguments.
#
# Nothing here has run on the pinned R19 tuple: this is prep, not a proof.
#
# Usage: install.sh [--dry-run|--apply]        (default: --dry-run)
#   --dry-run  print the exact sequence with this host's pins. Runs nothing.
#   --apply    run A.0a (clone -> pin check -> foreground launcher), then print
#              the A.0b command environment. Refuses placeholder pins.

set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=env.sh
. "$HERE/env.sh"

MODE=dry-run
case "${1:-}" in
  --dry-run | "") ;;
  --apply) MODE=apply ;;
  *)
    echo "usage: install.sh [--dry-run|--apply]" >&2
    exit 2
    ;;
esac

APP_DIR="$RF1_APP_DIR"
LAUNCHER="$APP_DIR/$RF1_STACK_LAUNCHER"

is_sha() { [[ "$1" =~ ^[0-9a-f]{40}$ ]]; }

echo "RF.1 A.0a/A.0b — isolated Linux stack on the pinned tuple (mode=$MODE)"
echo "  astrid-app     $RF1_APP"
echo "  astrid-agent   $RF1_AGENT"
echo "  astrid-runtime $RF1_RUNTIME"
echo "  stack          $RF1_STACK"
echo "  app checkout   $APP_DIR"
echo

echo "A.0a — isolated install, committed launcher, foreground:"
echo "  git clone --filter=blob:none $RF1_APP_REPO \"$APP_DIR\""
echo "  git -C \"$APP_DIR\" checkout --detach \"$RF1_APP\""
echo "  node \"$APP_DIR/scripts/installer/pin.mjs\" --check --in \"$APP_DIR/public/install-manifest.json\""
echo "  SL1_SCRATCH=\"$RF1_STACK\" \"$LAUNCHER\""
echo
echo "A.0b — pack add into the running stack, same Runtime PID (no restart):"
echo "  HOME=\"$RF1_STACK/home\" XDG_DATA_HOME=\"$RF1_STACK/home/.local/share\" \\"
echo "    XDG_STATE_HOME=\"$RF1_STACK/home/.local/state\" \\"
echo "    \"$RF1_STACK/program/run-astrid\" packs add <PIN AT FREEZE argv>"
echo "  pin data: $RF1_PACK_NAME $RF1_PACK_REPO@$RF1_PACK_COMMIT digest $RF1_PACK_DIGEST"
echo
echo "PIN AT FREEZE: the pack-add argv (run-sheet A.0b / row LE-2(b)) and the A.1"
echo "chat/SDK invocation have no committed source. The stack layout, launcher and"
echo "manifest check above are committed sources."

if [ "$MODE" = dry-run ]; then
  exit 0
fi

for v in RF1_APP RF1_AGENT RF1_RUNTIME; do
  if ! is_sha "${!v}"; then
    echo "refusing: $v is not a 40-character commit (\"${!v}\") — re-pin env.sh on the freeze-day host" >&2
    exit 1
  fi
done
for tool in git node python3; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "refusing: $tool is required for the A.0a install" >&2
    exit 1
  }
done

if [ ! -d "$APP_DIR/.git" ]; then
  git clone --filter=blob:none "$RF1_APP_REPO" "$APP_DIR"
fi
git -C "$APP_DIR" fetch --quiet origin "$RF1_APP"
git -C "$APP_DIR" checkout --detach "$RF1_APP"
[ "$(git -C "$APP_DIR" rev-parse HEAD)" = "$RF1_APP" ] || {
  echo "refusing: $APP_DIR is not at $RF1_APP" >&2
  exit 1
}

# The App checkout's own manifest must name the pinned Agent and Runtime: pin.mjs
# validates the Agent, Runtime and dependency pins and the Runtime schema digest.
node "$APP_DIR/scripts/installer/pin.mjs" --check --in "$APP_DIR/public/install-manifest.json"

[ -x "$LAUNCHER" ] || {
  echo "refusing: $LAUNCHER is missing from astrid-app@$RF1_APP" >&2
  exit 1
}

echo
echo "A.0a starting the isolated stack in the foreground; Ctrl+C stops it."
echo "Run A.0b (argv above) in another shell while it is up."
exec env SL1_SCRATCH="$RF1_STACK" "$LAUNCHER"
