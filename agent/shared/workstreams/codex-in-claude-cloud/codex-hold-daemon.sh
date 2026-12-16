#!/usr/bin/env bash
# Restart-proof keep-alive for Codex runs in a Claude Code cloud session.
# A SessionStart hook launches it, detached, every time the session starts or resumes,
# including after a container restart:
#   setsid nohup <dir>/codex-hold-daemon.sh >/dev/null 2>&1 </dev/null &
# It never exits on its own. Every HOLD_TICK seconds (default 30) it reads one run folder per line from
# $CODEX_RUNS (default ~/codex/runs.txt) and restarts a run's runner if the run is
# unfinished (status running or waiting) and its runner process is gone. It allows at most
# 3 restarts per run per daemon life. A flock makes a second copy exit at once.
# It wakes nobody: scheduled check-ins (send_later) remain the wake-up path, and codex-hold.sh
# remains the in-turn waiter that exits on board posts to the host.
# A worker unit (a run folder with a `unit` file) is never left looking alive: when its runner
# keeps dying, or when it was started by unit-watch.sh and cannot be resumed at all, the daemon
# sets its status to `uncertain`, says why in <run>/uncertain, and adds a line to
# $CODEX_STATE/alerts.log for the next check-in. It never starts a unit again from its prompt.
HERE=$(cd "$(dirname "$0")" && pwd)
RUNS=${CODEX_RUNS:-$HOME/codex/runs.txt}
LOCK=${CODEX_DAEMON_LOCK:-/tmp/codex-hold-daemon.lock}
exec 9>"$LOCK"
flock -n 9 || exit 0
echo $$ > "$LOCK.pid"
# Restart record: one line per daemon start, with the container's uptime and when the previous
# container last beat, so the gap shows how long the machine was down.
STATE=${CODEX_STATE:-$(dirname "$RUNS")}
last=$(cat "$STATE/daemon.beat" 2>/dev/null || echo none)
echo "$(date -u +%FT%TZ) daemon start pid=$$ uptime=$(cut -d' ' -f1 /proc/uptime)s last_beat=$last" >> "$STATE/restarts.log"
declare -A restarts
uncertain() {  # <run> <reason>
  echo uncertain > "$1/status"; echo "$(date -u +%FT%TZ) $2" >> "$1/uncertain"
  echo "$(date -u +%FT%TZ) UNCERTAIN unit $(cat "$1/unit") ($1): $2" >> "$STATE/alerts.log"
}
while :; do
  while IFS= read -r RUN; do
    [ -n "$RUN" ] && [ -d "$RUN" ] || continue
    s=$(cat "$RUN/status" 2>/dev/null)
    pid=$(cat "$RUN/runner.pid" 2>/dev/null)
    if { [ "$s" = running ] || [ "$s" = waiting ]; } && { [ -z "$pid" ] || ! kill -0 "$pid" 2>/dev/null; }; then
      if [ ! -f "$RUN/runner.args" ]; then
        # A unit that cannot be resumed (unit-watch.sh) died with no result.
        [ -s "$RUN/unit" ] && uncertain "$RUN" "its process died with no result, and it cannot be resumed"
        continue
      fi
      restarts[$RUN]=$(( ${restarts[$RUN]:-0} + 1 ))
      if [ "${restarts[$RUN]}" -gt 3 ]; then
        if [ -s "$RUN/unit" ]; then uncertain "$RUN" "its runner died again after 3 restarts"
        else [ "${restarts[$RUN]}" -eq 4 ] && echo "$(date -u +%FT%TZ) daemon: runner keeps dying; giving up on this run until the next session start" >> "$RUN/hold.log"; fi
        continue
      fi
      echo "$(date -u +%FT%TZ) daemon: runner ${pid:-?} gone; restarting (${restarts[$RUN]}/3)" >> "$RUN/hold.log"
      # runner.args and runner.env hold %q-quoted values that the runner wrote itself.
      ( eval "export $(cat "$RUN/runner.env" 2>/dev/null)"; eval "set -- $(cat "$RUN/runner.args")"
        setsid nohup "$HERE/codex-runner.sh" "$@" > /dev/null 2>&1 < /dev/null 9>&- & )
      sleep 5 9>&-
    fi
  done < <(cat "$RUNS" 2>/dev/null)
  date -u +%FT%TZ > "$STATE/daemon.beat"
  sleep "${HOLD_TICK:-30}" 9>&-
done
