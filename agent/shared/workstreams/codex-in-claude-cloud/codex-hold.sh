#!/usr/bin/env bash
# Keep-alive and restarter for Codex runs in a Claude Code cloud session.
# Run with the Bash tool's run_in_background (timeout 7200000), never with `&`, `nohup` or `setsid`: a
#   session with no harness-tracked background task counts as idle, and its VM can be paused and restored,
#   which ends every process. Re-arm it at EVERY check-in:
#   codex-hold.sh <run-dir> [<run-dir> ...]
# It keeps the session busy for up to ~70 minutes (HOLD_SECONDS), longer than the hour between check-ins, so
#   an armed hold outlasts the next wake. Every 30 s, for each run, it:
#   - restarts the runner if its process is gone while the run is unfinished (a container worker
#     restart kills every process, the runner included); the runner resumes the same Codex session;
#   - exits to wake the host when the run board (named in <run-dir>/board, written by the runner) has a
#     new post addressed to the host that needs action (any type but STATUS and ACK), printing every
#     new post, or when a run reaches done, blocked, gave-up, waiting or uncertain.
#     <run-dir>/host.cursor records the last board post it printed, so nothing is shown twice or missed
#     between re-arms. The board is the only channel; nothing is exchanged through files.
# A worker restart kills this script too. Only the server-side scheduled check-in survives a
# restart, so that check-in must start this script again.
HERE=$(cd "$(dirname "$0")" && pwd)
end=$(( $(date +%s) + ${HOLD_SECONDS:-4200} ))
declare -A restarts first
for RUN in "$@"; do first[$RUN]=$(cat "$RUN/status" 2>/dev/null)
  # First arm: start from the board as it is now.
  if [ ! -s "$RUN/host.cursor" ] && read -r REPO ISSUE HOST ME < "$RUN/board" 2>/dev/null; then
    "$HERE/board-read.sh" new "$REPO" "$ISSUE" 0 "$HOST" | sed -n 's/^CURSOR //p' | tail -1 > "$RUN/host.cursor"
  fi
done
while [ "$(date +%s)" -lt "$end" ]; do
  for RUN in "$@"; do
    s=$(cat "$RUN/status" 2>/dev/null)
    # Wake only on a change: a run that was already waiting when this started stays quiet until it moves.
    if [ "$s" != "${first[$RUN]}" ]; then case "$s" in
      done|blocked|gave-up|waiting|uncertain)
        echo "RUN $RUN STATUS=$s"; tail -n 40 "$RUN/result.md" 2>/dev/null; exit 0 ;;
    esac; fi
    if read -r REPO ISSUE HOST ME < "$RUN/board" 2>/dev/null; then
      new=$("$HERE/board-read.sh" new "$REPO" "$ISSUE" "$(cat "$RUN/host.cursor" 2>/dev/null || echo 0)" "$HOST" --wake 2>/dev/null)
      if [ -n "$new" ]; then
        printf '%s\n' "$new" | sed -n 's/^CURSOR //p' | tail -1 > "$RUN/host.cursor"
        echo "BOARD POST FOR $HOST ($RUN):"; printf '%s\n' "$new"; echo "STATUS=$s"; exit 0
      fi
    fi
    pid=$(cat "$RUN/runner.pid" 2>/dev/null)
    # A waiting runner must also be alive: it is what resumes Codex when the host replies on the board.
    if { [ "$s" = running ] || [ "$s" = waiting ]; } && [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null && [ -f "$RUN/runner.args" ]; then
      restarts[$RUN]=$(( ${restarts[$RUN]:-0} + 1 ))
      if [ "${restarts[$RUN]}" -gt 3 ]; then
        # A worker unit is never left looking alive: it ends uncertain, and is not started again.
        [ -s "$RUN/unit" ] && { echo uncertain > "$RUN/status"; echo "$(date -u +%FT%TZ) its runner died again after 3 restarts" >> "$RUN/uncertain"; }
        echo "RESTART FAILED ($RUN): runner keeps dying; see codex.log"; exit 4
      fi
      echo "$(date -u +%FT%TZ) runner $pid gone; restarting (${restarts[$RUN]}/3)" | tee -a "$RUN/hold.log"
      # runner.args and runner.env hold %q-quoted values that the runner wrote itself.
      ( eval "export $(cat "$RUN/runner.env" 2>/dev/null)"; eval "set -- $(cat "$RUN/runner.args")"
        setsid nohup "$HERE/codex-runner.sh" "$@" > /dev/null 2>&1 < /dev/null & )
      sleep 5
    fi
  done
  sleep ${HOLD_TICK:-30}
done
echo "STILL RUNNING (re-arm codex-hold.sh)"
