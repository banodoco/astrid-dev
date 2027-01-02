#!/usr/bin/env bash
# RF.1 A.0b — add the motion pack to the running stack and prove no restart.
#
# Run-sheet A.0b (row LE-2(b)): install the motion pack **after** Runtime start
# and check "Pack resolves with the same Runtime PID (no restart); `.group.json`
# `refresh: null` after the host finishes". The recorded run
# (live-proof.md §"Evidence"; report-small.md) is the shape: Runtime PID 543
# unchanged, transaction `bf52b99b…`, `.group.json` revision 3 with `refresh:
# null`, written 9 s after the install. `env.sh` carries the pack pin.
#
# What the freeze day supplies is values — the stack path, the Runtime PID and
# the pack source revision. What is committed code, and reused rather than
# re-derived here:
#   * the `packs add` argv surface, from the Agent CLI's own parser at the pin
#     (`astrid/core/pack/cli_manage.py:build_add_parser` ->
#      `packs add <source> --pack-id <id> [--subpath .] [--revision <ref>]
#       [--packs-root <root>] [--yes]`);
#   * the `.group.json` state fields, from `astrid/core/pack/transaction.py`
#     (`_state`: version, revision, transaction_id, removals, admissions,
#     refresh) — `refresh: null` is the host having consumed the refresh;
#   * the `pack-tree-v1` digest, called from the tuple's own
#     `astrid/core/pack/identity.py:pack_digest` (`RF1_DIGEST_CMD`), never
#     recomputed in this file.
#
# Nothing here has run on the pinned R19 tuple: this is prep, not a proof.
#
# Usage: pack-add.sh [--dry-run|--apply|--selftest]      (default: --dry-run)
#   --dry-run   print the exact sequence and every check with this host's pins.
#               Runs nothing.
#   --apply     run A.0b against the live stack; write $RF1_RUN/pack-add.json.
#   --selftest  offline: drive every check with a stub stack and prove that each
#               one FAILS when its fact is wrong (a restarted Runtime, an
#               unconsumed refresh, a digest that does not match the pin, a
#               missing admission, a dead Runtime) and that a placeholder pin is
#               refused. No stack, no Runtime, no pack, no network.

set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=env.sh
. "$HERE/env.sh"

MODE=dry-run
case "${1:-}" in
  --dry-run | "") MODE=dry-run ;;
  --apply) MODE=apply ;;
  --selftest) MODE=selftest ;;
  -h | --help)
    printf 'usage: pack-add.sh [--dry-run|--apply|--selftest]\n'
    exit 0
    ;;
  *)
    printf 'usage: pack-add.sh [--dry-run|--apply|--selftest]\n' >&2
    exit 2
    ;;
esac

PASS=0
FAIL=0
ok() { PASS=$((PASS + 1)); printf 'ok    %s\n' "$*"; }
bad() { FAIL=$((FAIL + 1)); printf 'bad   %s\n' "$*"; }

is_placeholder() {
  case "${1-}" in
    "" | *PIN_AT_FREEZE* | *pin_at_freeze* | *TO_BE_PINNED* | *to_be_pinned*) return 0 ;;
    *) return 1 ;;
  esac
}

# --- process identity -------------------------------------------------------
# A Runtime that restarted must not pass for the same one, so the identity is
# (pid, start time) and not the pid alone: a recycled pid would otherwise read
# as "unchanged". /proc field 22 is the Linux venue's own record; `ps -o lstart=`
# is the fallback where /proc is not readable.
proc_start() {
  local pid="$1"
  if [ -r "/proc/$pid/stat" ]; then
    # Field 2 is "(comm)" and may contain spaces, so cut it before splitting;
    # what remains starts at `state`, making starttime the 20th field.
    sed 's/^[0-9]* (.*) //' "/proc/$pid/stat" | awk '{print $20}'
  else
    ps -o lstart= -p "$pid" 2>/dev/null
  fi
}

runtime_identity() {
  local pid="$1" start
  start="$(proc_start "$pid")"
  [ -n "$start" ] || return 1
  printf '%s@%s' "$pid" "$start"
}

runtime_pid() {
  if [ -n "${RF1_RUNTIME_PID:-}" ]; then
    printf '%s' "$RF1_RUNTIME_PID"
    return 0
  fi
  if [ -n "${RF1_RUNTIME_PID_FILE:-}" ] && [ -r "$RF1_RUNTIME_PID_FILE" ]; then
    tr -dc '0-9' <"$RF1_RUNTIME_PID_FILE"
    return 0
  fi
  return 1
}

# Read one value out of the committed `.group.json` state file. Absent or
# unreadable state prints nothing, which fails the check that needed it.
state_get() {
  python3 - "$1" "$2" <<'PY'
import json, sys
try:
    state = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("")
    raise SystemExit(0)
try:
    value = eval(sys.argv[2], {"__builtins__": {}}, {"s": state})  # noqa: S307
except Exception:
    value = ""
print("" if value is None else value)
PY
}

# --- the checks -------------------------------------------------------------
# Globals: RF1_STACK_CMD RF1_STACK_HOME RF1_PACKS_ROOT RF1_PACK_REPO
#          RF1_PACK_COMMIT RF1_PACK_DIGEST RF1_PACK_NAME RF1_DIGEST_CMD RUN_DIR
# Every check is named, prints exactly one ok/bad line, and a wrong fact must
# turn its own line into `bad`.
run_checks() {
  local pid before after argv rc=0 manifest pinned

  # The pin this run proves must be the one the installed tuple ships. Read it
  # from the tuple's own release manifest (Plan 78 D2) rather than trusting the
  # committed default: a stale RF1_PACK_COMMIT/RF1_PACK_DIGEST would otherwise
  # prove a poms_packs revision the release does not carry.
  manifest="${RF1_APP:-}/public/install-manifest.json"
  pinned="$(python3 - "$manifest" "$RF1_PACK_NAME" <<'PY'
import json, sys
try:
    entry = (json.load(open(sys.argv[1], encoding="utf-8")).get("packs") or {}).get(sys.argv[2]) or {}
except Exception:
    entry = {}
print(f"{entry.get('commit', '')} {entry.get('digest', '')}")
PY
)"
  if [ "$pinned" = "$RF1_PACK_COMMIT $RF1_PACK_DIGEST" ]; then
    ok "pack_pin_matches_tuple: $RF1_PACK_NAME = $RF1_PACK_COMMIT, per the tuple's own public/install-manifest.json"
  else
    bad "pack_pin_matches_tuple: tuple manifest pins '$pinned' != RF1_PACK_COMMIT/RF1_PACK_DIGEST '$RF1_PACK_COMMIT $RF1_PACK_DIGEST'"
    return 1
  fi

  if ! pid="$(runtime_pid)"; then
    bad "runtime_alive: no RF1_RUNTIME_PID or readable RF1_RUNTIME_PID_FILE"
    return 1
  fi
  if ! before="$(runtime_identity "$pid")"; then
    bad "runtime_alive: Runtime pid $pid is not running"
    return 1
  fi
  ok "runtime_alive: Runtime $before"

  argv=("$RF1_STACK_CMD" packs add "$RF1_PACK_REPO" --pack-id "$RF1_PACK_NAME"
    --revision "$RF1_PACK_COMMIT" --packs-root "$RF1_PACKS_ROOT" --yes)
  env HOME="$RF1_STACK_HOME" \
    XDG_DATA_HOME="$RF1_STACK_HOME/.local/share" \
    XDG_STATE_HOME="$RF1_STACK_HOME/.local/state" \
    "${argv[@]}" >"$RUN_DIR/pack-add.out" 2>&1 || rc=$?
  if [ "$rc" -ne 0 ]; then
    bad "pack_add_ran: '${argv[*]}' exited $rc (see $RUN_DIR/pack-add.out)"
    return 1
  fi
  ok "pack_add_ran: ${argv[1]} ${argv[2]} --pack-id $RF1_PACK_NAME --revision $RF1_PACK_COMMIT"

  after="$(runtime_identity "$pid")" || after="(gone)"
  if [ "$before" = "$after" ]; then
    ok "same_runtime_pid: $before unchanged across the add (no restart)"
  else
    bad "same_runtime_pid: $before -> $after — the Runtime restarted"
    rc=1
  fi

  local tree="$RF1_PACKS_ROOT/$RF1_PACK_NAME"
  local got
  if ! got="$(bash -c "$RF1_DIGEST_CMD \"\$1\"" _ "$tree" 2>/dev/null)"; then got=""; fi
  if [ -n "$got" ] && [ "$got" = "$RF1_PACK_DIGEST" ]; then
    ok "digest_matches_pin: $RF1_PACK_NAME = $got"
  else
    bad "digest_matches_pin: ${got:-<no digest>} != pin $RF1_PACK_DIGEST"
    rc=1
  fi

  local state="$RF1_PACKS_ROOT/.group.json"
  local admitted
  admitted="$(state_get "$state" "s['admissions'].get('$RF1_PACK_NAME')")"
  if [ -n "$admitted" ]; then
    ok "admission_recorded: .group.json revision $(state_get "$state" "s['revision']") admits $RF1_PACK_NAME"
  else
    bad "admission_recorded: $state does not admit $RF1_PACK_NAME"
    rc=1
  fi

  local refresh
  refresh="$(state_get "$state" "s['refresh']")"
  if [ -z "$refresh" ]; then
    ok "refresh_consumed: .group.json refresh is null (host finished)"
  else
    bad "refresh_consumed: .group.json refresh is still $refresh (host has not consumed it)"
    rc=1
  fi

  python3 - "$RUN_DIR/pack-add.json" "$rc" "$pid" "$state" "$RF1_PACK_NAME" <<'PY'
import json, sys, datetime
out, rc, pid, state, name = sys.argv[1:6]
try:
    group = json.load(open(state, encoding="utf-8"))
except Exception:
    group = {}
json.dump({"ok": rc == "0", "runtime_pid": pid, "pack": name,
           "transaction_id": group.get("transaction_id"),
           "revision": group.get("revision"),
           "refresh": group.get("refresh"),
           "checked_at": datetime.datetime.now(datetime.timezone.utc)
                                 .strftime("%Y-%m-%dT%H:%M:%SZ")},
          open(out, "w", encoding="utf-8"), indent=2, sort_keys=True)
PY
  return "$rc"
}

# --- the sequence, for --dry-run and for the record --------------------------
print_plan() {
  local argv=("$RF1_STACK_CMD" packs add "$RF1_PACK_REPO" --pack-id "$RF1_PACK_NAME"
    --revision "$RF1_PACK_COMMIT" --packs-root "$RF1_PACKS_ROOT" --yes)
  cat <<EOF
RF.1 A.0b — motion pack into the running stack, no restart
  stack           $RF1_STACK
  stack home      $RF1_STACK_HOME
  packs root      $RF1_PACKS_ROOT
  Runtime pid     ${RF1_RUNTIME_PID:-${RF1_RUNTIME_PID_FILE:-<pin RF1_RUNTIME_PID>}}
  pack pin        $RF1_PACK_NAME $RF1_PACK_REPO@$RF1_PACK_COMMIT
  pack-tree-v1    $RF1_PACK_DIGEST
  digest source   $RF1_DIGEST_CMD

  add:  HOME="$RF1_STACK_HOME" \\
        XDG_DATA_HOME="$RF1_STACK_HOME/.local/share" \\
        XDG_STATE_HOME="$RF1_STACK_HOME/.local/state" \\
        ${argv[*]}

  checks (each must print its own ok, and fail loudly on a wrong fact):
    pack_pin_matches_tuple  the installed tuple's public/install-manifest.json pins this commit and digest
    runtime_alive        the pinned Runtime pid is running
    pack_add_ran         the committed 'packs add' argv exits 0
    same_runtime_pid     (pid, start time) unchanged -> no restart
    digest_matches_pin   installed tree = $RF1_PACK_NAME pin digest, via the tuple's own pack_digest
    admission_recorded   .group.json admissions records $RF1_PACK_NAME
    refresh_consumed     .group.json refresh is null after the host finishes

  result: $RUN_DIR/pack-add.json
EOF
}

refuse_unpinned() {
  local missing=() name
  for name in RF1_APP RF1_STACK RF1_STACK_CMD RF1_PACKS_ROOT RF1_PACK_REPO \
    RF1_PACK_COMMIT RF1_PACK_DIGEST RF1_PACK_NAME; do
    is_placeholder "${!name-}" && missing+=("$name")
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    printf 'pack-add: refusing — %s still PIN AT FREEZE (%s)\n' \
      "${#missing[@]} value(s)" "$(IFS=', '; echo "${missing[*]}")" >&2
    return 2
  fi
  if [ -z "${RF1_RUNTIME_PID:-}" ] && [ -z "${RF1_RUNTIME_PID_FILE:-}" ]; then
    printf 'pack-add: refusing — set RF1_RUNTIME_PID or RF1_RUNTIME_PID_FILE\n' >&2
    return 2
  fi
  return 0
}

RUN_DIR="${RF1_RUN:-}"

case "$MODE" in
  dry-run)
    print_plan
    printf '\nPIN AT FREEZE (re-pin env.sh on the freeze-day host): RF1_APP (the app\n'
    printf 'checkout whose public/install-manifest.json pins the pack), RF1_STACK,\n'
    printf 'RF1_RUNTIME_PID and RF1_PACKS_ROOT.\n'
    ;;

  apply)
    RUN_DIR="${RF1_RUN:?source env.sh first}"
    mkdir -p "$RUN_DIR"
    refuse_unpinned || exit 2
    printf 'RF.1 A.0b — pack add, same Runtime PID\n'
    if run_checks; then
      printf 'pack-add: OK — %s admitted, no restart\n' "$RF1_PACK_NAME"
    else
      printf 'pack-add: FAILED — see %s/pack-add.json\n' "$RUN_DIR"
      exit 1
    fi
    ;;

  selftest)
    TMP="$(mktemp -d)"
    trap 'rm -rf "$TMP"' EXIT
    STUB="$TMP/stub"; mkdir -p "$STUB"

    # The stub stack command stands in for $RF1_STACK/program/run-astrid: it
    # writes the committed `.group.json` shape, and FAKE_MODE picks which fact is
    # wrong, so each check below is proved able to fail rather than assumed to.
    cat >"$STUB/run-astrid" <<'STUBEOF'
#!/usr/bin/env bash
set -euo pipefail
root="$RF1_PACKS_ROOT"; mode="${FAKE_MODE:-ok}"
mkdir -p "$root/$RF1_PACK_NAME"
printf 'id: %s\n' "$RF1_PACK_NAME" >"$root/$RF1_PACK_NAME/pack.yaml"
refresh=null
[ "$mode" = stale-refresh ] && refresh='{"transaction_id":"txn-stub","revision":3,"changed_ids":["astrid_motion"]}'
admit='{"astrid_motion":{"staged_root":"x","after_digest":"y"}}'
[ "$mode" = no-admission ] && admit='{}'
cat >"$root/.group.json" <<EOF
{"version":1,"revision":3,"transaction_id":"txn-bf52b99b-stub","removals":[],"admissions":$admit,"refresh":$refresh}
EOF
if [ "$mode" = restart ]; then
  # A Runtime that restarted: the watched process is replaced, so the pinned
  # pid now names a different process with a different start time.
  kill "$(cat "$RF1_RUNTIME_PID_FILE")" 2>/dev/null || true
  sleep 300 & echo $! >"$RF1_RUNTIME_PID_FILE"
fi
exit 0
STUBEOF
    chmod +x "$STUB/run-astrid"

    # The digest seam is the tuple's own pack_digest; here it is a stub whose
    # answer FAKE_DIGEST picks, so the comparison — not the algorithm — is proved.
    cat >"$STUB/digest" <<'STUBEOF'
#!/usr/bin/env bash
printf '%s\n' "${FAKE_DIGEST:-${RF1_PACK_DIGEST}}"
STUBEOF
    chmod +x "$STUB/digest"

    scenario() { # scenario <name> <expect: pass|fail> <FAKE_MODE> <FAKE_DIGEST> [match|wrong]
      local name="$1" expect="$2" mode="$3" digest="$4" pin="${5:-match}" dir out rc=0
      dir="$TMP/$name"; mkdir -p "$dir/app/public"
      # The tuple manifest is the pin's authority, so a scenario states which
      # pin its stub tuple ships; `wrong` proves the check able to fail.
      if [ "$pin" = wrong ]; then
        printf '{"packs":{"%s":{"repo":"%s","commit":"%s","digest":"%s"}}}\n' \
          "$RF1_PACK_NAME" "$RF1_PACK_REPO" \
          0000000000000000000000000000000000000000 "$RF1_PACK_DIGEST" \
          >"$dir/app/public/install-manifest.json"
      else
        printf '{"packs":{"%s":{"repo":"%s","commit":"%s","digest":"%s"}}}\n' \
          "$RF1_PACK_NAME" "$RF1_PACK_REPO" "$RF1_PACK_COMMIT" "$RF1_PACK_DIGEST" \
          >"$dir/app/public/install-manifest.json"
      fi
      sleep 300 & echo $! >"$dir/runtime.pid"
      RUN_DIR="$dir" \
        RF1_APP="$dir/app" \
        RF1_STACK_CMD="$STUB/run-astrid" RF1_STACK_HOME="$dir/home" \
        RF1_PACKS_ROOT="$dir/home/Astrid/packs" \
        RF1_RUNTIME_PID= RF1_RUNTIME_PID_FILE="$dir/runtime.pid" \
        RF1_DIGEST_CMD="$STUB/digest" FAKE_MODE="$mode" FAKE_DIGEST="$digest" \
        bash -c "$(declare -f run_checks proc_start runtime_identity runtime_pid state_get ok bad); run_checks" \
        >"$dir/log" 2>&1 || rc=$?
      kill "$(cat "$dir/runtime.pid")" 2>/dev/null || true
      local got=pass
      [ "$rc" -eq 0 ] || got=fail
      if [ "$got" = "$expect" ]; then
        ok "selftest $name: $got as expected ($(grep -c '^ok    ' "$dir/log") checks green)"
      else
        bad "selftest $name: expected $expect, got $got"; sed 's/^/      /' "$dir/log"
      fi
    }

    # Identity is read through /proc, so a stale pid must not resolve. The
    # subject is a real spawned process, never `$$` — a wrapper may give the
    # shell a virtual pid that /proc does not carry.
    sleep 300 & probe=$!
    if [ -n "$(proc_start "$probe")" ] && [ "$(runtime_identity "$probe")" = "$probe@$(proc_start "$probe")" ]; then
      ok "runtime_identity: reads /proc field 22 for a live process"
    else
      bad "runtime_identity: no start time for live pid $probe"
    fi
    kill "$probe" 2>/dev/null || true

    scenario happy pass ok "$RF1_PACK_DIGEST"
    scenario wrong-pin fail ok "$RF1_PACK_DIGEST" wrong
    scenario restart fail restart "$RF1_PACK_DIGEST"
    scenario stale-refresh fail stale-refresh "$RF1_PACK_DIGEST"
    scenario bad-digest fail ok "0000000000000000000000000000000000000000000000000000000000000000"
    scenario no-admission fail no-admission "$RF1_PACK_DIGEST"

    # A dead Runtime is refused before anything runs. The pid is one that has
    # just exited, so no host can be running it.
    sleep 0.2 & dead="$!"; wait "$dead" 2>/dev/null || true
    d="$TMP/dead"; mkdir -p "$d/app/public"
    printf '{"packs":{"%s":{"repo":"%s","commit":"%s","digest":"%s"}}}\n' \
      "$RF1_PACK_NAME" "$RF1_PACK_REPO" "$RF1_PACK_COMMIT" "$RF1_PACK_DIGEST" \
      >"$d/app/public/install-manifest.json"
    if RUN_DIR="$d" RF1_APP="$d/app" bash -c "$(declare -f run_checks proc_start runtime_identity runtime_pid state_get ok bad); RF1_RUNTIME_PID=$dead run_checks" >"$d/log" 2>&1; then
      bad "selftest dead-runtime: a missing Runtime passed"
    else
      grep -q '^bad   runtime_alive' "$d/log" &&
        ok "selftest dead-runtime: refused before the add" ||
        { bad "selftest dead-runtime: wrong failure"; sed 's/^/      /' "$d/log"; }
    fi

    # A placeholder pin is refused with exit 2, not run.
    if bash -c "$(declare -f is_placeholder refuse_unpinned); RF1_STACK=PIN_AT_FREEZE_x RF1_STACK_CMD=/bin/true RF1_PACKS_ROOT=/tmp RF1_PACK_REPO=r RF1_PACK_COMMIT=c RF1_PACK_DIGEST=d RF1_PACK_NAME=n RF1_RUNTIME_PID=1 refuse_unpinned" >/dev/null 2>&1; then
      bad "selftest placeholder-refusal: an unpinned host was not refused"
    else
      [ "$?" -eq 2 ] && ok "selftest placeholder-refusal: exit 2 before any add" ||
        bad "selftest placeholder-refusal: wrong exit code"
    fi

    if [ "$FAIL" -eq 0 ]; then
      printf 'pack-add selftest: OK\n'
    else
      printf 'pack-add selftest: FAILED (%d bad)\n' "$FAIL"
      exit 1
    fi
    ;;
esac
