#!/usr/bin/env bash
# RF.1 A.1 / A.2 / A.3 — editor chat-agent acceptance-route runner.
#
# The acceptance route is the EDITOR CHAT AGENT (AgentChatComposer), not the
# SDK/CLI path (run-sheet A.1/A.5). The recorded machine-local entry point was
#   window.sh W1-online-outcome bash /root/codex/le4/run9/small/w1-online.sh
# and the negatives ran from /root/codex/le4/run2/report.md. Neither is in the
# repo; this runner re-creates the command shape and must be reconciled with the
# run9 scripts at freeze: PIN AT FREEZE (report-small.md §"Files, PIDs, ports").
#
# Usage: acceptance-route.sh <moderate|heavy> [--chat|--sdk]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; . "$HERE/env.sh"
FIXTURE="${1:?moderate|heavy}"
MODE="${2:---chat}"

echo "RF.1 acceptance route: fixture=$FIXTURE mode=$MODE"
echo "prompt: $HERE/prompt/le4-prompt.txt"
echo
echo "PIN AT FREEZE: the chat-agent invocation (CODEX_HOME, editor chat composer"
echo "driver) and the SDK/CLI invocation (report-small.md §'Files, PIDs, ports')."
echo
echo "Expected observable (run-sheet A.1): one mixed commit = one receipt and"
echo "exactly one new history row equal to the receipt id; 6 commands (3"
echo "clip.set-element, 3 doc.patch); admitted refs le4-gold sha256:d8eaaf48…,"
echo "le4-cyan sha256:dcb5e113…; control clip byte-identical; one title NEW"
echo "TITLE 1 at 10 s hold 1.5 s; 14 offline outcome checks all true."
