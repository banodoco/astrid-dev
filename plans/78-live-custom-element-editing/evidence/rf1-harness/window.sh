#!/usr/bin/env bash
# RF.1 A.2/A.3 — pack-host pause wrapper (run-sheet A.2; report-small.md §"Pause windows").
#
# The live Runtime reads that refuse with `head_busy` run inside a window in
# which the pack host is paused. The recorded wrapper
# (`/root/codex/le4/run9/small/window.sh`) armed a watchdog
# `sleep 15; kill -CONT <pid>` before every STOP, capped the wrapped command at
# 14 s, sent CONT after it and appended to `$RF1_RUN/windows.log`. Three hazards
# this file removes, so a bug here cannot strand the stack on freeze day:
#
#   * it STOPped whatever pid `RF1_PACK_PID` named — a stale or recycled pid
#     stopped an unrelated process. Here the target is identified as
#     (pid, start time) from /proc/<pid>/stat field 22, the same record
#     `pack-add.sh` uses, and a pid whose identity does not match the pin is
#     refused before any signal is sent.
#   * it logged the post-window state but never asserted the host came back.
#     Here CONT runs on every path — wrapped-command failure, `timeout` cap hit,
#     non-zero exit, signal, wrapper exit — and the wrapper then ASSERTS the
#     target is not in state T, failing non-zero under the named scenario
#     `resumed_after_window` if it is.
#   * it waited the watchdog's whole duration after every window. Here the
#     watchdog is killed and joined as soon as the window closes, so a
#     one-second command costs no dead time.
#
# The run9 attempt was DENIED by the permission system before any window ran
# (SIGSTOP of pack host 554 refused), which is why the LE-4 negatives were
# unrun. SIGSTOP of the pack host still needs the owner/Lead permission rule
# (report-small.md §"Open items" item 1).
#
# What the freeze day supplies is the pack host's identity, not code: pin
# `RF1_PACK_PID` (or point `RF1_PACK_PID_FILE` at a file the launcher writes its
# pid into) and `RF1_PACK_PID_START`. An un-re-pinned placeholder is refused
# with exit 2 naming the pin.
#
# Nothing here has run on the pinned R19 tuple: this is prep, not a proof.
#
# Usage: window.sh <window-id> <command...>    run the command inside a window
#        window.sh --selftest                  offline; STOPs only its own scratch child

set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=env.sh
. "$HERE/env.sh"

PASS=0
FAIL=0
S_PASS=0
S_FAIL=0
ok() { PASS=$((PASS + 1)); S_PASS=$((S_PASS + 1)); printf 'ok    %s\n' "$*"; }
bad() { FAIL=$((FAIL + 1)); S_FAIL=$((S_FAIL + 1)); printf 'bad   %s\n' "$*"; }

is_placeholder() {
  case "${1-}" in
    "" | *PIN_AT_FREEZE* | *pin_at_freeze* | *TO_BE_PINNED* | *to_be_pinned*) return 0 ;;
    *) return 1 ;;
  esac
}

# --- process identity -------------------------------------------------------
# A pack host that restarted must not pass for the pinned one, so the identity is
# (pid, start time) and not the pid alone: a recycled pid would otherwise be
# STOPped. Field 2 of /proc/<pid>/stat is "(comm)" and may contain spaces, so it
# is cut before splitting — what remains starts at `state`, making starttime the
# 20th field and state the 1st. `ps` is the fallback where /proc is unreadable.
proc_start() {
  local pid="$1"
  if [ -r "/proc/$pid/stat" ]; then
    sed 's/^[0-9]* (.*) //' "/proc/$pid/stat" | awk '{print $20}'
  else
    ps -o lstart= -p "$pid" 2>/dev/null
  fi
}

proc_state() {
  local pid="$1"
  if [ -r "/proc/$pid/stat" ]; then
    sed 's/^[0-9]* (.*) //' "/proc/$pid/stat" | awk '{print $1}'
  else
    ps -o stat= -p "$pid" 2>/dev/null
  fi
}

is_stopped() { case "$(proc_state "$1")" in T* | t*) return 0 ;; *) return 1 ;; esac; }
# Gone (no /proc entry), a zombie and a traced stop are all "cannot confirm the
# pack host is running".
is_running() {
  case "$(proc_state "$1")" in "" | T* | t* | Z* | X*) return 1 ;; *) return 0 ;; esac
}

pack_pid() {
  if [ -n "${RF1_PACK_PID:-}" ]; then
    printf '%s' "$RF1_PACK_PID"
    return 0
  fi
  if [ -n "${RF1_PACK_PID_FILE:-}" ] && [ -r "$RF1_PACK_PID_FILE" ]; then
    tr -dc '0-9' <"$RF1_PACK_PID_FILE"
    return 0
  fi
  return 1
}

pack_identity() {
  local pid="$1" start
  start="$(proc_start "$pid")" || true
  [ -n "$start" ] || return 1
  printf '%s@%s' "$pid" "$start"
}

# --- the pin refusal --------------------------------------------------------
# Exit 2, naming the pin, before any signal is sent.
refuse_unpinned() {
  local missing=() name pid
  for name in RF1_PACK_PID_START; do
    is_placeholder "${!name-}" && missing+=("$name")
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    printf 'window.sh: refusing — %s value(s) still PIN AT FREEZE (%s)\n' \
      "${#missing[@]}" "$(IFS=', '; echo "${missing[*]}")" >&2
    return 2
  fi
  if ! pid="$(pack_pid)"; then
    printf 'window.sh: refusing — set RF1_PACK_PID or RF1_PACK_PID_FILE (the pack-host pid)\n' >&2
    return 2
  fi
  if is_placeholder "$pid"; then
    printf 'window.sh: refusing — 1 value(s) still PIN AT FREEZE (RF1_PACK_PID)\n' >&2
    return 2
  fi
  return 0
}

# --- the window -------------------------------------------------------------
# Globals the signal/exit traps read: PID, STOPPED, WATCHDOG_PID.
run_window() {
  local window="$1"
  shift
  local log="$RF1_RUN/windows.log"
  local cap="${RF1_WINDOW_CAP:-14}"
  local watchdog_s="${RF1_WINDOW_WATCHDOG_S:-15}"
  local pid start id rc=0 post_state post_id failed=0

  if ! pid="$(pack_pid)"; then
    printf 'window.sh: refusing — no pack-host pid (set RF1_PACK_PID or RF1_PACK_PID_FILE)\n' >&2
    return 2
  fi
  if ! start="$(proc_start "$pid")" || [ -z "$start" ]; then
    printf 'window.sh: refusing — pack host pid %s is not running; re-pin RF1_PACK_PID\n' "$pid" >&2
    return 2
  fi
  id="$pid@$start"
  if [ "$start" != "$RF1_PACK_PID_START" ]; then
    printf 'window.sh: refusing — pack host %s does not match RF1_PACK_PID_START=%s (stale or recycled pid?); nothing was stopped\n' \
      "$id" "$RF1_PACK_PID_START" >&2
    return 2
  fi

  mkdir -p "$RF1_RUN"
  PID="$pid"
  STOPPED=0
  WATCHDOG_PID=""

  resume() {
    [ "$STOPPED" = 1 ] || return 0
    kill -CONT "$PID" 2>/dev/null || true
    STOPPED=0
  }
  # Kill and JOIN the watchdog as soon as the window closes: never wait out its
  # duration. `pkill -P` takes its sleeping child with it.
  disarm_watchdog() {
    [ -n "$WATCHDOG_PID" ] || return 0
    kill "$WATCHDOG_PID" 2>/dev/null || true
    pkill -P "$WATCHDOG_PID" 2>/dev/null || true
    wait "$WATCHDOG_PID" 2>/dev/null || true
    WATCHDOG_PID=""
  }
  on_signal() { resume; disarm_watchdog; exit "$1"; }
  unguard() { trap - EXIT INT TERM HUP; }

  {
    printf '== %s %s pid=%s id=%s cap=%ss watchdog=%ss\n' \
      "$window" "$(date -u +%FT%TZ)" "$pid" "$id" "$cap" "$watchdog_s"
    printf 'pre  state=%s cmd=%s\n' "$(proc_state "$pid")" \
      "$(ps -o cmd= -p "$pid" 2>/dev/null | sed 's/^ *//')"
  } >>"$log" 2>&1

  # Armed BEFORE the STOP, so the host still resumes if this wrapper is killed.
  (sleep "$watchdog_s"; kill -CONT "$pid" 2>/dev/null || true) >/dev/null 2>&1 &
  WATCHDOG_PID=$!

  trap 'on_signal 143' TERM
  trap 'on_signal 130' INT
  trap 'on_signal 129' HUP
  trap 'resume; disarm_watchdog' EXIT

  STOPPED=1
  if ! kill -STOP "$pid" 2>/dev/null; then
    resume
    disarm_watchdog
    unguard
    printf 'window.sh: FAILED [stop_refused] — SIGSTOP of pack host %s was refused (window %s); check the host is alive and that the owner/Lead permission rule is granted\n' \
      "$id" "$window" >&2
    return 1
  fi

  timeout "$cap" "$@" >>"$log" 2>&1 || rc=$?

  resume
  disarm_watchdog
  unguard

  post_state="$(proc_state "$pid")"
  post_id="$(pack_identity "$pid" 2>/dev/null || true)"
  [ -n "$post_id" ] || post_id="(gone)"
  printf 'post state=%s rc=%s\n' "${post_state:-gone}" "$rc" >>"$log" 2>&1

  if [ -z "$post_state" ]; then
    printf 'window.sh: FAILED [resumed_after_window] — pack host %s is gone after window %s\n' \
      "$id" "$window" >&2
    failed=1
  elif ! is_running "$pid"; then
    printf 'window.sh: FAILED [resumed_after_window] — pack host %s is in state %s after window %s (not resumed)\n' \
      "$id" "$post_state" "$window" >&2
    failed=1
  else
    printf 'window.sh: resumed_after_window — pack host %s state %s, rc=%s\n' \
      "$id" "$post_state" "$rc" >&2
  fi
  if [ "$post_id" != "$id" ]; then
    printf 'window.sh: FAILED [same_pack_host] — %s -> %s across window %s\n' \
      "$id" "$post_id" "$window" >&2
    failed=1
  fi
  [ "$failed" -eq 0 ] || return 1
  return "$rc"
}

# --- the self-test ----------------------------------------------------------
# Offline, no browser, no tuple, no network. The subject is a scratch `sleep 60`
# child of this self-test, so the wrapper's real STOP/CONT path runs on it and on
# nothing else. Each scenario prints one PASS/FAIL line and the run prints an
# assertion count; any bad assertion exits non-zero.

# Scratch state the exit trap reads — it outlives this function's locals.
ST_TMP=""
ST_HOSTS=()
st_cleanup() {
  local h
  for h in "${ST_HOSTS[@]}"; do kill "$h" 2>/dev/null || true; done
  [ -n "$ST_TMP" ] && rm -rf "$ST_TMP"
  return 0
}

selftest() {
  local TMP SELF host start dir rc st t0 elapsed_ms wrapper
  TMP="$(mktemp -d)"
  ST_TMP="$TMP"
  SELF="$HERE/window.sh"
  trap st_cleanup EXIT

  # The scratch host never touches this run's stdout/stderr, so it cannot hold a
  # caller's pipe open after the wrapper has finished.
  spawn_host() { sleep 60 >/dev/null 2>&1 & HOST_PID=$!; ST_HOSTS+=("$HOST_PID"); }
  scenario_start() { S_PASS=0; S_FAIL=0; }
  scenario_end() {
    if [ "$S_FAIL" -eq 0 ]; then
      printf 'scenario %s: PASS (%d assertions)\n' "$1" "$S_PASS"
    else
      printf 'scenario %s: FAIL (%d of %d assertions bad)\n' "$1" "$S_FAIL" "$((S_PASS + S_FAIL))"
    fi
  }
  not_grep() { ! grep -q "$1" "$2"; }
  # Assert <scenario> <description> runs a command.
  assert_is() {
    local s="$1" d="$2"
    shift 2
    if "$@"; then ok "selftest $s: $d"; else bad "selftest $s: $d"; fi
  }

  # (a)+(f) the real path, plus the log fields: stopped inside the window,
  # running after it, identity unchanged, and no waiting out the watchdog.
  spawn_host
  host="$HOST_PID"
  start="$(proc_start "$host")"
  dir="$TMP/happy"
  mkdir -p "$dir"
  cat >"$dir/observe.sh" <<'OBS'
#!/usr/bin/env bash
# Runs INSIDE the window: record the target's /proc state, then succeed.
set -euo pipefail
sed 's/^[0-9]* (.*) //' "/proc/$1/stat" | awk '{print $1}' >"$2"
OBS
  chmod +x "$dir/observe.sh"
  scenario_start
  t0="$(date +%s%N)"
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START="$start" \
    RF1_WINDOW_CAP=10 RF1_WINDOW_WATCHDOG_S=30 \
    bash "$SELF" W-selftest-happy bash "$dir/observe.sh" "$host" "$dir/inside.state" \
    >"$dir/wrapper.log" 2>&1 || rc=$?
  elapsed_ms=$((($(date +%s%N) - t0) / 1000000))
  assert_is happy "wrapper exits 0" [ "$rc" -eq 0 ]
  assert_is happy "target is stopped inside the window" grep -q '^T' "$dir/inside.state"
  assert_is happy "target is running after the window" is_running "$host"
  assert_is happy "target identity is unchanged" [ "$(pack_identity "$host" 2>/dev/null)" = "$host@$start" ]
  assert_is happy "no fixed dead time (${elapsed_ms}ms, watchdog 30s)" [ "$elapsed_ms" -lt 5000 ]
  assert_is happy "windows.log records the window id" grep -q '^== W-selftest-happy ' "$dir/run/windows.log"
  assert_is happy "windows.log records the pre-state" grep -q '^pre  state=' "$dir/run/windows.log"
  assert_is happy "windows.log records the post-state" grep -q '^post state=' "$dir/run/windows.log"
  scenario_end happy
  kill "$host" 2>/dev/null || true
  wait "$host" 2>/dev/null || true

  # (b) a command that exceeds the cap: non-zero exit, target running after.
  spawn_host
  host="$HOST_PID"
  start="$(proc_start "$host")"
  dir="$TMP/cap"
  mkdir -p "$dir"
  scenario_start
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START="$start" \
    RF1_WINDOW_CAP=1 RF1_WINDOW_WATCHDOG_S=30 \
    bash "$SELF" W-selftest-cap sleep 30 >"$dir/wrapper.log" 2>&1 || rc=$?
  assert_is cap-exceeded "wrapper exits non-zero on the cap" [ "$rc" -eq 124 ]
  assert_is cap-exceeded "target is running after the cap" is_running "$host"
  assert_is cap-exceeded "target identity is unchanged" [ "$(pack_identity "$host" 2>/dev/null)" = "$host@$start" ]
  scenario_end cap-exceeded
  kill "$host" 2>/dev/null || true

  # (c) a command that fails immediately: its code is the wrapper's, target running.
  spawn_host
  host="$HOST_PID"
  start="$(proc_start "$host")"
  dir="$TMP/fail"
  mkdir -p "$dir"
  scenario_start
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START="$start" \
    RF1_WINDOW_CAP=10 RF1_WINDOW_WATCHDOG_S=30 \
    bash "$SELF" W-selftest-fail bash -c 'exit 7' >"$dir/wrapper.log" 2>&1 || rc=$?
  assert_is command-fails "wrapper exits with the command's code" [ "$rc" -eq 7 ]
  assert_is command-fails "target is running after the failure" is_running "$host"
  scenario_end command-fails
  kill "$host" 2>/dev/null || true

  # (d) an un-re-pinned placeholder is refused with exit 2, naming the pin: the
  # pid pin, the start-time pin, and no pid at all.
  dir="$TMP/placeholder"
  mkdir -p "$dir"
  scenario_start
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID=PIN_AT_FREEZE_pack_host_pid RF1_PACK_PID_START=1 \
    bash "$SELF" W-selftest-ph true >"$dir/pid.log" 2>&1 || rc=$?
  assert_is placeholder-refusal "un-re-pinned pid is refused with exit 2" [ "$rc" -eq 2 ]
  assert_is placeholder-refusal "that refusal names RF1_PACK_PID" grep -q 'RF1_PACK_PID' "$dir/pid.log"
  assert_is placeholder-refusal "that refusal names the placeholder" grep -q 'still PIN AT FREEZE' "$dir/pid.log"

  spawn_host
  host="$HOST_PID"
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START=PIN_AT_FREEZE_start_time \
    bash "$SELF" W-selftest-start true >"$dir/start.log" 2>&1 || rc=$?
  assert_is placeholder-refusal "un-re-pinned start time is refused with exit 2" [ "$rc" -eq 2 ]
  assert_is placeholder-refusal "that refusal names RF1_PACK_PID_START" grep -q 'RF1_PACK_PID_START' "$dir/start.log"
  assert_is placeholder-refusal "that refusal names the placeholder" grep -q 'still PIN AT FREEZE' "$dir/start.log"
  assert_is placeholder-refusal "the target was never stopped" is_running "$host"

  rc=0
  bash -c "$(declare -f is_placeholder pack_pid refuse_unpinned); RF1_PACK_PID= RF1_PACK_PID_FILE= RF1_PACK_PID_START=1 refuse_unpinned" \
    >"$dir/unset.log" 2>&1 || rc=$?
  assert_is placeholder-refusal "an unset pid is refused with exit 2" [ "$rc" -eq 2 ]
  assert_is placeholder-refusal "that refusal names RF1_PACK_PID" grep -q 'RF1_PACK_PID' "$dir/unset.log"
  scenario_end placeholder-refusal
  kill "$host" 2>/dev/null || true

  # (e) a pid whose (pid, start time) identity does not match the pin is refused
  # before any signal: this is the recycled-pid hazard.
  spawn_host
  host="$HOST_PID"
  dir="$TMP/mismatch"
  mkdir -p "$dir"
  scenario_start
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START=0 \
    bash "$SELF" W-selftest-mismatch true >"$dir/wrapper.log" 2>&1 || rc=$?
  assert_is identity-mismatch "mismatched identity is refused with exit 2" [ "$rc" -eq 2 ]
  assert_is identity-mismatch "the refusal names RF1_PACK_PID_START" grep -q 'RF1_PACK_PID_START' "$dir/wrapper.log"
  assert_is identity-mismatch "the refusal says nothing was stopped" grep -q 'nothing was stopped' "$dir/wrapper.log"
  assert_is identity-mismatch "the target was never stopped" is_running "$host"
  scenario_end identity-mismatch
  kill "$host" 2>/dev/null || true

  # (extra) the resumption assertion bites: a target that dies inside the window
  # is not "resumed", so the wrapper must fail by name rather than report success.
  # The target's parent is STOPped first, so the dead child stays a zombie with
  # its start time still readable — forcing the failure onto the resumption check
  # itself rather than letting the identity check answer for it.
  dir="$TMP/gone"
  mkdir -p "$dir"
  python3 -c '
import subprocess, sys, time
host = subprocess.Popen(["/bin/sleep", "600"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
open(sys.argv[1], "w").write(str(host.pid))
time.sleep(600)
' "$dir/host.pid" &
  keeper=$!
  for _ in $(seq 1 200); do [ -s "$dir/host.pid" ] && break; sleep 0.05; done
  host="$(cat "$dir/host.pid")"
  kill -STOP "$keeper"
  start="$(proc_start "$host")"
  scenario_start
  rc=0
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START="$start" \
    RF1_WINDOW_CAP=10 RF1_WINDOW_WATCHDOG_S=30 \
    bash "$SELF" W-selftest-gone bash -c "kill -KILL $host" >"$dir/wrapper.log" 2>&1 || rc=$?
  assert_is target-gone "wrapper fails non-zero" [ "$rc" -ne 0 ]
  assert_is target-gone "the failure names resumed_after_window" grep -q 'resumed_after_window' "$dir/wrapper.log"
  assert_is target-gone "the failure names the window id" grep -q 'W-selftest-gone' "$dir/wrapper.log"
  assert_is target-gone "the resumption check is what fired, not the identity check" \
    not_grep same_pack_host "$dir/wrapper.log"
  assert_is target-gone "windows.log still records the window" grep -q '^== W-selftest-gone ' "$dir/run/windows.log"
  scenario_end target-gone
  kill -CONT "$keeper" 2>/dev/null || true
  kill "$keeper" 2>/dev/null || true
  wait "$keeper" 2>/dev/null || true

  # (extra) the signal path resumes: the wrapper runs in the background so this
  # self-test can SIGTERM it while its window is open — the wrapper's own pid is
  # handed to the window's command through a file, because a nested shell's
  # $$/$PPID is not a /proc-visible pid in every venue.
  spawn_host
  host="$HOST_PID"
  start="$(proc_start "$host")"
  dir="$TMP/signal"
  mkdir -p "$dir"
  cat >"$dir/signal.sh" <<'SIG'
#!/usr/bin/env bash
# Runs INSIDE the window: wait until the pack host really is stopped, then
# SIGTERM the wrapper whose pid this self-test wrote to $2. Then exit, so the
# wrapper's deferred signal trap runs with nothing of ours left behind.
set -euo pipefail
pid="$1"
wrapper_pid_file="$2"
for _ in $(seq 1 200); do
  case "$(sed 's/^[0-9]* (.*) //' "/proc/$pid/stat" 2>/dev/null | awk '{print $1}')" in
    T* | t*) break ;;
  esac
  sleep 0.05
done
case "$(sed 's/^[0-9]* (.*) //' "/proc/$pid/stat" 2>/dev/null | awk '{print $1}')" in
  T* | t*) ;;
  *)
    echo "signal.sh: pack host $pid never reached state T" >&2
    exit 3
    ;;
esac
for _ in $(seq 1 200); do [ -s "$wrapper_pid_file" ] && break; sleep 0.05; done
kill -TERM "$(cat "$wrapper_pid_file")"
SIG
  chmod +x "$dir/signal.sh"
  scenario_start
  RF1_RUN="$dir/run" RF1_PACK_PID="$host" RF1_PACK_PID_START="$start" \
    RF1_WINDOW_CAP=60 RF1_WINDOW_WATCHDOG_S=60 \
    bash "$SELF" W-selftest-signal bash "$dir/signal.sh" "$host" "$dir/wrapper.pid" \
    >"$dir/wrapper.log" 2>&1 &
  wrapper=$!
  printf '%s' "$wrapper" >"$dir/wrapper.pid"
  rc=0
  wait "$wrapper" 2>/dev/null || rc=$?
  assert_is signal "wrapper exits on the signal (143)" [ "$rc" -eq 143 ]
  assert_is signal "target is running after the signal" is_running "$host"
  assert_is signal "target identity is unchanged" [ "$(pack_identity "$host" 2>/dev/null)" = "$host@$start" ]
  scenario_end signal
  kill "$host" 2>/dev/null || true

  st=0
  printf 'window.sh selftest: %d assertions, %d bad\n' "$PASS" "$FAIL"
  if [ "$FAIL" -eq 0 ]; then
    printf 'window.sh selftest: OK\n'
  else
    printf 'window.sh selftest: FAILED\n'
    st=1
  fi
  return "$st"
}

usage() {
  cat <<'EOF'
usage: window.sh <window-id> <command...>   run <command...> inside a pack-host pause window
       window.sh --selftest                 offline self-test; STOPs only its own scratch child

The pack host is identified as (pid, start time) and must match RF1_PACK_PID_START
(or RF1_PACK_PID_FILE for the pid); a mismatch, a placeholder or a dead pid is
refused with exit 2 before any signal is sent.
EOF
}

case "${1:-}" in
  -h | --help)
    usage
    exit 0
    ;;
  --selftest)
    rc=0
    selftest || rc=$?
    exit "$rc"
    ;;
  "")
    usage >&2
    exit 2
    ;;
esac

WINDOW="${1:?window id}"
shift
if [ "$#" -eq 0 ]; then
  printf 'window.sh: need a command to run inside the window\n' >&2
  exit 2
fi
: "${RF1_RUN:?source env.sh first}"
refuse_unpinned || exit 2
rc=0
run_window "$WINDOW" "$@" || rc=$?
exit "$rc"
