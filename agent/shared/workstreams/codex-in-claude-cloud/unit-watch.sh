#!/usr/bin/env bash
# Watch a worker unit that cannot be resumed (a Muse Ember N unit), so that a container restart
# leaves a clear verdict instead of a unit that silently vanished.
#   unit-watch.sh <unit-id> <run-dir> -- <command> [args ...]
# It refuses a run folder that was used before (a unit is delivered once), registers <run-dir> in
# $CODEX_RUNS (default ~/codex/runs.txt), writes unit, runner.pid and status running, runs the
# command with its output in <run-dir>/unit.log, then writes the exit code to <run-dir>/exit and
# status done (exit 0) or blocked (any other exit; the command's own output says why).
# If the container restarts meanwhile, codex-hold-daemon.sh finds the process gone and sets the
# status to uncertain, with an alert. Nothing ever runs the command again.
set -u
UNIT=${1:-}; RUN=${2:-}
[ -n "$UNIT" ] && [ -n "$RUN" ] && [ "${3:-}" = -- ] && [ $# -ge 4 ] \
  || { echo "usage: unit-watch.sh <unit-id> <run-dir> -- <command> [args ...]" >&2; exit 2; }
shift 3
mkdir -p "$RUN" && RUN=$(cd "$RUN" && pwd) || exit 2
if [ -e "$RUN/status" ] || [ -e "$RUN/unit" ]; then
  echo "unit-watch: $RUN already holds unit $(cat "$RUN/unit" 2>/dev/null) with status $(cat "$RUN/status" 2>/dev/null); a unit is never run twice" >&2
  exit 3
fi
RUNS=${CODEX_RUNS:-$HOME/codex/runs.txt}
mkdir -p "$(dirname "$RUNS")" && { grep -qxF "$RUN" "$RUNS" 2>/dev/null || echo "$RUN" >> "$RUNS"; }
echo "$UNIT" > "$RUN/unit"; echo $$ > "$RUN/runner.pid"; echo running > "$RUN/status"
"$@" > "$RUN/unit.log" 2>&1 < /dev/null
code=$?
echo "$code" > "$RUN/exit"
if [ "$code" -eq 0 ]; then echo "done" > "$RUN/status"; else echo blocked > "$RUN/status"; fi
exit "$code"
