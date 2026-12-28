#!/usr/bin/env bash
# RF.1 A.2/A.3 — pack-host pause wrapper (run-sheet A.2; report §"Pause windows").
#
# The live reads Runtime refuses with `head_busy` must run inside a window in
# which the pack host is paused. The recorded wrapper:
#   * arms a watchdog `sleep 15; kill -CONT <pack-host-pid>` BEFORE every STOP,
#   * caps the wrapped command at 14 s,
#   * sends CONT after, then checks state,
#   * appends to $RF1_RUN/windows.log.
#
# The run9 attempt was DENIED by the permission system before any window ran
# (SIGSTOP of pack host 554 refused), which is why the negatives were unrun.
# Requires the owner/Lead permission rule (report-small.md §"Open items" item 1).
#
# Usage: window.sh <window-id> <command...>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; . "$HERE/env.sh"
: "${RF1_RUN:?source env.sh first}"
WINDOW="${1:?window id}"; shift
LOG="$RF1_RUN/windows.log"

state() { ps -o pid,stat,cmd -p "$RF1_PACK_PID" 2>/dev/null || echo "pack host $RF1_PACK_PID gone"; }

{ echo "== $WINDOW $(date -u +%FT%TZ) pid=$RF1_PACK_PID"; state; } >>"$LOG" 2>&1

( sleep 15; kill -CONT "$RF1_PACK_PID" 2>/dev/null ) &   # watchdog: never leave it stopped
WATCHDOG=$!

kill -STOP "$RF1_PACK_PID"
timeout 14 "$@" >>"$LOG" 2>&1
RC=$?
kill -CONT "$RF1_PACK_PID" 2>/dev/null || true
wait "$WATCHDOG" 2>/dev/null || true

{ echo "rc=$RC"; state; } >>"$LOG" 2>&1
exit "$RC"
