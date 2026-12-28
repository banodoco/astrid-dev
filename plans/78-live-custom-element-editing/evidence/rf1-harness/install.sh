#!/usr/bin/env bash
# RF.1 A.0a / A.0b — isolated install of the pinned tuple, then pack add.
#
# A.0a: install astrid-app RF1_APP + astrid-agent RF1_AGENT + astrid-runtime
#       RF1_RUNTIME into RF1_STACK and bring up Runtime + editor on exactly
#       those commits (no product branch). PASS = the process stays up through
#       step A.
# A.0b: after Runtime start, add RF1_PACK_NAME from RF1_PACK_REPO@RF1_PACK_COMMIT
#       (digest RF1_PACK_DIGEST). PASS = the pack resolves and the next commit
#       succeeds on the SAME Runtime PID (no restart); `.group.json` `refresh:
#       null` once the host finishes.
#
# The exact install/build/pack-add commands were machine-local
# (/root/codex/le4/run9/env.sh) and are NOT in the repo:
#   PIN AT FREEZE  (report-small.md §"Files, PIDs, ports"; run-sheet A.0a/A.0b)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; . "$HERE/env.sh"
: "${RF1_STACK:?source env.sh first}"

echo "A.0a install tuple into $RF1_STACK"
echo "  astrid-app     $RF1_APP"
echo "  astrid-agent   $RF1_AGENT"
echo "  astrid-runtime $RF1_RUNTIME"
echo "PIN AT FREEZE: isolated-install command (report-small.md §'Files, PIDs, ports')."
echo

echo "A.0b pack add (same Runtime PID)"
echo "  repo   $RF1_PACK_REPO"
echo "  commit $RF1_PACK_COMMIT"
echo "  digest $RF1_PACK_DIGEST  ($RF1_PACK_NAME)"
echo "PIN AT FREEZE: exact 'astrid packs add' args (run-sheet A.0b / LE-2(b))."
