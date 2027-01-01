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
# A.0a's observable is "three commits match the tuple and the process stays up",
# so `--apply` compares the checkout's committed manifest with this host's pins
# after `pin.mjs --check` — that script prints the manifest's own Agent, Runtime
# and schema-digest pins and compares them to nothing. What is checked here is
# that the checkout names the pinned Agent and Runtime; it is not a proof that
# the release is coherent.
#
# A.0b adds the motion pack into that running stack and checks the next commit
# resolves on the SAME Runtime PID (no restart). Its argv has no committed
# source, so it stays `PIN AT FREEZE` and `--apply` prints the stack command
# environment for it instead of guessing arguments.
#
# Nothing here has run on the pinned R19 tuple: this is prep, not a proof.
#
# Usage: install.sh [--dry-run|--apply|--selftest]      (default: --dry-run)
#   --dry-run   print the exact sequence with this host's pins. Runs nothing.
#   --apply     run A.0a (clone -> pin check -> manifest vs tuple -> foreground
#               launcher), then print the A.0b command environment. Refuses
#               placeholder pins.
#   --selftest  offline: drive every check `--apply` makes with `git` and `node`
#               stubbed on a prepended PATH and prove each one FAILS when its
#               fact is wrong — a placeholder pin, a short SHA, a manifest that
#               names another commit, a checkout at another commit, a pin check
#               that fails, a missing launcher, an absent tool, a directory that
#               is not a checkout — and that `--dry-run` runs nothing. No clone,
#               no launcher, no tuple, no network.

set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=env.sh
. "$HERE/env.sh"

MODE=dry-run
case "${1:-}" in
  --dry-run | "") ;;
  --apply) MODE=apply ;;
  --selftest) MODE=selftest ;;
  *)
    echo "usage: install.sh [--dry-run|--apply|--selftest]" >&2
    exit 2
    ;;
esac

APP_DIR="$RF1_APP_DIR"
LAUNCHER="$APP_DIR/$RF1_STACK_LAUNCHER"

is_sha() { [[ "$1" =~ ^[0-9a-f]{40}$ ]]; }

PASS=0
FAIL=0
ok() { PASS=$((PASS + 1)); printf 'ok    %s\n' "$*"; }
bad() { FAIL=$((FAIL + 1)); printf 'bad   %s\n' "$*"; }

# --- the self-test ----------------------------------------------------------
# Offline, `$0`, no network, no tuple, no browser, no GPU. The subject is the
# real `--apply` path run as a child process, with `git` and `node` stubbed on a
# prepended PATH so nothing is cloned, fetched or installed and no launcher runs;
# the real `python3` reads the manifest, so the comparison under test is real.
# Every check `--apply` makes has a scenario that breaks its fact, and the
# scratch tree is removed on exit.

ST_TMP=""
st_cleanup() {
  [ -n "$ST_TMP" ] && rm -rf "$ST_TMP"
  return 0
}

selftest() {
  local TMP BIN NOBIN SELF STACK APP_SHA AGENT RUNTIME OTHER
  local s_app s_agent s_runtime s_head s_manifest_agent s_manifest_runtime
  local s_launcher s_node_rc s_git_rc s_tools RUN_RC rc t BASH_BIN

  # The subject (`--apply`, `--dry-run`, an unknown flag) always runs under the
  # interpreter already running this self-test, by path. `run_apply` gives the
  # subject a PATH with no `bash` on it (the absent-tool scenario), and bash
  # before 5.3 resolves a bare command name through that new PATH, so a literal
  # `PATH=$NOBIN bash ...` dies with 127 on the system bash (5.2) and turns a
  # real refusal into a check that can never pass.
  BASH_BIN="${BASH:-}"
  [ -n "$BASH_BIN" ] || BASH_BIN="$(command -v bash)"

  TMP="$(mktemp -d)"
  ST_TMP="$TMP"
  trap st_cleanup EXIT
  BIN="$TMP/bin"
  NOBIN="$TMP/bin-nonode"
  SELF="$HERE/install.sh"
  STACK="$TMP/stack"
  APP_SHA=4444444444444444444444444444444444444444
  AGENT=1111111111111111111111111111111111111111
  RUNTIME=2222222222222222222222222222222222222222
  OTHER=3333333333333333333333333333333333333333
  mkdir -p "$BIN" "$NOBIN"

  # The real binary behind a tool name, for the restricted PATH below: a shell
  # function inherited from the caller must not be mistaken for the tool.
  real_tool() {
    if [ -x "/usr/bin/$1" ]; then printf '/usr/bin/%s' "$1"
    else command -v "$1" 2>/dev/null || true; fi
  }

  # Stub git: records its argv, stands up the checkout on `clone` (through
  # `mkapp`) and answers `rev-parse HEAD` with STUB_HEAD. Stub node: records its
  # argv and exits STUB_NODE_RC (the pin check). Neither touches the network.
  cat >"$BIN/git" <<'STUBEOF'
#!/usr/bin/env bash
set -euo pipefail
printf 'git %s\n' "$*" >>"$STUB_LOG"
# The subcommand may follow `-C <dir>`, so match it anywhere in the argv.
case " $* " in *" clone "*) "$STUB_DIR/mkapp" "${!#}" ;; esac
case " $* " in *" rev-parse "*) printf '%s\n' "${STUB_HEAD:-}" ;; esac
exit "${STUB_GIT_RC:-0}"
STUBEOF

  cat >"$BIN/node" <<'STUBEOF'
#!/usr/bin/env bash
set -euo pipefail
printf 'node %s\n' "$*" >>"$STUB_LOG"
exit "${STUB_NODE_RC:-0}"
STUBEOF

  # `mkapp` writes the committed manifest shape the apply path reads, plus the
  # launcher, so a scenario can break exactly one fact: the manifest's agent or
  # runtime sha, or the launcher (missing, or not executable).
  cat >"$BIN/mkapp" <<'STUBEOF'
#!/usr/bin/env bash
set -euo pipefail
dir="$1"
mkdir -p "$dir/.git" "$dir/public"
printf '{"agent":{"sha":"%s"},"runtime":{"sha":"%s"}}\n' \
  "$STUB_MANIFEST_AGENT" "$STUB_MANIFEST_RUNTIME" >"$dir/public/install-manifest.json"
case "${STUB_LAUNCHER:-ok}" in
  missing) ;;
  noexec) printf '#!/usr/bin/env bash\n' >"$dir/$RF1_STACK_LAUNCHER" ;;
  *)
    printf '#!/usr/bin/env bash\nprintf "launcher SL1_SCRATCH=%%s\\n" "${SL1_SCRATCH:-}" >>"$STUB_LOG"\n' \
      >"$dir/$RF1_STACK_LAUNCHER"
    chmod +x "$dir/$RF1_STACK_LAUNCHER"
    ;;
esac
STUBEOF
  chmod +x "$BIN/git" "$BIN/node" "$BIN/mkapp"

  # A PATH that carries everything the script needs to reach the tool loop but
  # no `node`, so the absent-tool refusal has to fire.
  ln -s "$BIN/git" "$NOBIN/git"
  for t in dirname python3; do ln -s "$(real_tool "$t")" "$NOBIN/$t"; done

  # Every scenario starts from these pins and moves exactly one fact (`s_*`).
  pins() {
    s_app="$APP_SHA"; s_agent="$AGENT"; s_runtime="$RUNTIME"; s_head="$APP_SHA"
    s_manifest_agent="$AGENT"; s_manifest_runtime="$RUNTIME"; s_launcher=ok
    s_node_rc=0; s_git_rc=0; s_tools="$BIN:$PATH"
  }

  # tree <dir>: stand up the checkout `--apply` expects, with the facts pinned.
  tree() {
    STUB_MANIFEST_AGENT="$s_manifest_agent" STUB_MANIFEST_RUNTIME="$s_manifest_runtime" \
      STUB_LAUNCHER="$s_launcher" RF1_STACK_LAUNCHER=sl1-launcher "$BIN/mkapp" "$1"
  }

  # run_apply <scenario> [app-dir]: run the real `--apply` in a child process,
  # its pins from `s_*`, its checkout at $TMP/<scenario>/app (the last scenario
  # moves it), its logs at $TMP/<scenario>.*
  run_apply() {
    rc=0
    STUB_DIR="$BIN" STUB_LOG="$TMP/$1.argv" STUB_HEAD="$s_head" \
      STUB_MANIFEST_AGENT="$s_manifest_agent" STUB_MANIFEST_RUNTIME="$s_manifest_runtime" \
      STUB_LAUNCHER="$s_launcher" STUB_NODE_RC="$s_node_rc" STUB_GIT_RC="$s_git_rc" \
      RF1_APP="$s_app" RF1_AGENT="$s_agent" RF1_RUNTIME="$s_runtime" \
      RF1_APP_REPO="https://stub.invalid/astrid-app.git" RF1_STACK="$STACK" \
      RF1_STACK_LAUNCHER=sl1-launcher RF1_APP_DIR="${2:-$TMP/$1/app}" \
      PATH="$s_tools" "$BASH_BIN" "$SELF" --apply >"$TMP/$1.log" 2>&1 || rc=$?
    RUN_RC="$rc"
  }

  assert_is() {
    local scenario="$1" description="$2"
    shift 2
    if "$@"; then ok "selftest $scenario: $description"
    else bad "selftest $scenario: $description"; fi
  }
  count() { grep -c "$1" "$2" 2>/dev/null || true; }

  # (a) the real path: cloned once, detached at the pin, manifest matches the
  # tuple, launcher runs exactly once with SL1_SCRATCH=$RF1_STACK.
  pins
  run_apply happy
  assert_is happy "apply exits 0" [ "$RUN_RC" -eq 0 ]
  assert_is happy "clone is invoked once" [ "$(count '^git clone ' "$TMP/happy.argv")" = 1 ]
  assert_is happy "the checkout is detached at \$RF1_APP" \
    [ "$(count "^git -C $TMP/happy/app checkout --detach $APP_SHA\$" "$TMP/happy.argv")" = 1 ]
  assert_is happy "the launcher runs exactly once, with SL1_SCRATCH=\$RF1_STACK" \
    [ "$(count "^launcher SL1_SCRATCH=$STACK\$" "$TMP/happy.argv")" = 1 ]
  assert_is happy "the manifest matched the tuple (pin.mjs ran, nothing refused)" \
    bash -c "grep -q '^node ' '$TMP/happy.argv' && ! grep -q refusing '$TMP/happy.log'"

  # (b)+(c) an un-re-pinned or non-40-hex pin is refused, naming it, before git
  # is reached at all: the stub log must not even exist.
  pins
  s_app=PIN_AT_FREEZE_astrid-app_release19main_head
  run_apply placeholder
  assert_is placeholder "a placeholder \$RF1_APP is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is placeholder "the refusal names RF1_APP" \
    grep -q 'RF1_APP is not a 40-character commit' "$TMP/placeholder.log"
  assert_is placeholder "git was never invoked" [ ! -e "$TMP/placeholder.argv" ]

  pins
  s_app=deadbeef
  run_apply short-sha
  assert_is short-sha "a non-40-hex \$RF1_APP is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is short-sha "the refusal quotes the value" grep -q 'deadbeef' "$TMP/short-sha.log"
  assert_is short-sha "git was never invoked" [ ! -e "$TMP/short-sha.argv" ]

  # (d)+(e) a manifest naming another commit than the pin is refused, naming the
  # manifest value and the pin, before the launcher.
  pins
  s_manifest_agent="$OTHER"
  run_apply manifest-agent
  assert_is manifest-agent "a manifest naming another agent is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is manifest-agent "the refusal names the manifest's value" grep -q "$OTHER" "$TMP/manifest-agent.log"
  assert_is manifest-agent "the refusal names the pin" grep -q "pinned $AGENT" "$TMP/manifest-agent.log"
  assert_is manifest-agent "the launcher never ran" [ "$(count '^launcher ' "$TMP/manifest-agent.argv")" = 0 ]

  pins
  s_manifest_runtime="$OTHER"
  run_apply manifest-runtime
  assert_is manifest-runtime "a manifest naming another runtime is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is manifest-runtime "the refusal names the manifest's value" grep -q "$OTHER" "$TMP/manifest-runtime.log"
  assert_is manifest-runtime "the refusal names the pin" grep -q "pinned $RUNTIME" "$TMP/manifest-runtime.log"
  assert_is manifest-runtime "the launcher never ran" [ "$(count '^launcher ' "$TMP/manifest-runtime.argv")" = 0 ]

  # (f) a checkout that is not at the pin is refused by name.
  pins
  s_head="$OTHER"
  run_apply head-mismatch
  assert_is head-mismatch "a checkout at another commit is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is head-mismatch "the refusal says it is not at \$RF1_APP" \
    grep -q "$TMP/head-mismatch/app is not at $APP_SHA" "$TMP/head-mismatch.log"
  assert_is head-mismatch "the launcher never ran" [ "$(count '^launcher ' "$TMP/head-mismatch.argv")" = 0 ]

  # (g) pin.mjs --check failing fails the install, before the launcher.
  pins
  s_node_rc=1
  run_apply pin-check-failed
  assert_is pin-check-failed "a failing pin.mjs --check fails with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is pin-check-failed "pin.mjs --check was invoked once" [ "$(count '^node ' "$TMP/pin-check-failed.argv")" = 1 ]
  assert_is pin-check-failed "the launcher never ran" [ "$(count '^launcher ' "$TMP/pin-check-failed.argv")" = 0 ]

  # (h) a launcher missing from the checkout, or present but not executable.
  pins
  s_launcher=missing
  run_apply launcher-missing
  assert_is launcher-missing "a missing launcher is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is launcher-missing "the refusal names astrid-app@\$RF1_APP" \
    grep -q "missing from astrid-app@$APP_SHA" "$TMP/launcher-missing.log"

  pins
  s_launcher=noexec
  run_apply launcher-noexec
  assert_is launcher-noexec "a non-executable launcher is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is launcher-noexec "the refusal names astrid-app@\$RF1_APP" \
    grep -q "missing from astrid-app@$APP_SHA" "$TMP/launcher-noexec.log"

  # (i) a required tool that is not on PATH.
  pins
  s_tools="$NOBIN"
  run_apply no-node
  assert_is no-node "a missing node is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is no-node "the refusal names the tool" \
    grep -q 'refusing: node is required for the A.0a install' "$TMP/no-node.log"
  assert_is no-node "git was never invoked" [ ! -e "$TMP/no-node.argv" ]

  # (j) a directory that exists but is not a git checkout: refused clearly,
  # instead of git clone failing with git's own text.
  pins
  mkdir -p "$TMP/notgit/app"
  printf 'not a checkout\n' >"$TMP/notgit/app/README"
  run_apply notgit
  assert_is notgit "a directory that is not a checkout is refused with exit 1" [ "$RUN_RC" -eq 1 ]
  assert_is notgit "the refusal says so plainly" grep -q 'is not a git checkout' "$TMP/notgit.log"
  assert_is notgit "git was never invoked" [ ! -e "$TMP/notgit.argv" ]

  # (k) an existing checkout is fetched and detached, never re-cloned.
  pins
  tree "$TMP/existing/app"
  run_apply existing
  assert_is existing "an existing checkout still exits 0" [ "$RUN_RC" -eq 0 ]
  assert_is existing "it is not cloned" [ "$(count '^git clone' "$TMP/existing.argv")" = 0 ]
  assert_is existing "it is fetched from the pin" \
    [ "$(count "^git -C $TMP/existing/app fetch --quiet origin $APP_SHA\$" "$TMP/existing.argv")" = 1 ]
  assert_is existing "it is detached at the pin" \
    [ "$(count "^git -C $TMP/existing/app checkout --detach $APP_SHA\$" "$TMP/existing.argv")" = 1 ]

  # (l) a flag it does not know.
  rc=0
  "$BASH_BIN" "$SELF" --bogus >"$TMP/badflag.log" 2>&1 || rc=$?
  assert_is badflag "an unknown flag exits 2" [ "$rc" -eq 2 ]
  assert_is badflag "it prints the usage" grep -q 'usage: install.sh' "$TMP/badflag.log"

  # (m) --dry-run runs nothing: no git, no node, no launcher, no tuple needed.
  rc=0
  STUB_LOG="$TMP/dry.argv" PATH="$BIN:$PATH" RF1_APP_DIR="$TMP/dry/app" \
    "$BASH_BIN" "$SELF" --dry-run >"$TMP/dry.log" 2>&1 || rc=$?
  assert_is dry-run "--dry-run exits 0 with un-re-pinned pins" [ "$rc" -eq 0 ]
  assert_is dry-run "--dry-run invokes nothing (no git, no node, no launcher)" [ ! -e "$TMP/dry.argv" ]
  assert_is dry-run "--dry-run still prints the A.0a sequence" grep -q 'A.0a — isolated install' "$TMP/dry.log"

  # (n) an RF1_APP_DIR containing a space survives the quoting.
  pins
  run_apply space-in-path "$TMP/with space app"
  assert_is space-in-path "a \$RF1_APP_DIR containing a space still exits 0" [ "$RUN_RC" -eq 0 ]
  assert_is space-in-path "the space survives into the clone target" \
    grep -qF "$TMP/with space app" "$TMP/space-in-path.argv"
  assert_is space-in-path "the launcher ran from that path" \
    [ "$(count '^launcher SL1_SCRATCH=' "$TMP/space-in-path.argv")" = 1 ]

  printf 'install.sh selftest: %d assertions, %d bad\n' "$PASS" "$FAIL"
  if [ "$FAIL" -eq 0 ]; then
    printf 'install.sh selftest: OK\n'
    return 0
  fi
  printf 'install.sh selftest: FAILED\n'
  return 1
}

if [ "$MODE" = selftest ]; then
  rc=0
  selftest || rc=$?
  exit "$rc"
fi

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
echo "  python3 reads \"$APP_DIR/public/install-manifest.json\": its agent/runtime sha must equal the pins"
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

if [ -e "$APP_DIR" ] && [ ! -d "$APP_DIR/.git" ]; then
  echo "refusing: $APP_DIR exists but is not a git checkout — move it aside, or point RF1_APP_DIR at a fresh path" >&2
  exit 1
fi
if [ ! -d "$APP_DIR/.git" ]; then
  git clone --filter=blob:none "$RF1_APP_REPO" "$APP_DIR"
fi
git -C "$APP_DIR" fetch --quiet origin "$RF1_APP"
git -C "$APP_DIR" checkout --detach "$RF1_APP"
[ "$(git -C "$APP_DIR" rev-parse HEAD)" = "$RF1_APP" ] || {
  echo "refusing: $APP_DIR is not at $RF1_APP" >&2
  exit 1
}

# `pin.mjs --check` validates the App checkout's own manifest — it prints its
# Agent, Runtime and schema-digest pins — but it compares them to nothing, so the
# row's observable ("three commits match the tuple") is checked here: the
# checkout's committed manifest must name the pinned Agent and Runtime.
node "$APP_DIR/scripts/installer/pin.mjs" --check --in "$APP_DIR/public/install-manifest.json"

manifest="$APP_DIR/public/install-manifest.json"
PY='import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))[sys.argv[2]]["sha"])'
m_agent="$(python3 -c "$PY" "$manifest" agent 2>/dev/null || true)"
m_runtime="$(python3 -c "$PY" "$manifest" runtime 2>/dev/null || true)"
[ "$m_agent" = "$RF1_AGENT" ] || {
  echo "refusing: $manifest names astrid-agent ${m_agent:-<unreadable>}, pinned $RF1_AGENT" >&2
  exit 1
}
[ "$m_runtime" = "$RF1_RUNTIME" ] || {
  echo "refusing: $manifest names astrid-runtime ${m_runtime:-<unreadable>}, pinned $RF1_RUNTIME" >&2
  exit 1
}

[ -x "$LAUNCHER" ] || {
  echo "refusing: $LAUNCHER is missing from astrid-app@$RF1_APP" >&2
  exit 1
}

echo
echo "A.0a starting the isolated stack in the foreground; Ctrl+C stops it."
echo "Run A.0b (argv above) in another shell while it is up."
exec env SL1_SCRATCH="$RF1_STACK" "$LAUNCHER"
