#!/usr/bin/env bash
# RF.1 harness — shared pinned tuple, run paths and pack pin.
#
# Sources of record:
#   releases/19/evidence/molten-witness-run-sheet.md
#   plans/78-live-custom-element-editing/evidence/live-proof-final/report-small.md
# This file only exports; it runs no proof. Re-pin every `PIN AT FREEZE`
# value to the exact release/19/main heads on freeze day before any row runs.

# --- pinned R19 tuple (run-sheet §"Pinned R19 tuple"; re-pin at freeze) ---
export RF1_APP="${RF1_APP:-PIN_AT_FREEZE_astrid-app_release19main_head}"
export RF1_AGENT="${RF1_AGENT:-PIN_AT_FREEZE_astrid-agent_release19main_head}"
export RF1_RUNTIME="${RF1_RUNTIME:-PIN_AT_FREEZE_astrid-runtime_release19main_head}"

# --- machine-local run paths (report-small.md §"Files, PIDs, ports") ---
export RF1_ROOT="${RF1_ROOT:-/root/codex/le4}"
export RF1_RUN="${RF1_RUN:-$RF1_ROOT/run9/small}"
export RF1_STACK="${RF1_STACK:-$RF1_ROOT/isolated3}"
export RF1_PORT="${RF1_PORT:-16276}"

# --- Linux isolated-stack venue (`R19-MW-RF1-HARNESS-OWNER`: primary `$0` CPU venue) ---
# install.sh drives astrid-app's committed launcher instead of a hand-written
# install: it owns program/, data/, HOME/XDG, logs/ and ports under SL1_SCRATCH.
export RF1_APP_REPO="${RF1_APP_REPO:-https://github.com/banodoco/astrid-app.git}"
export RF1_APP_DIR="${RF1_APP_DIR:-$RF1_ROOT/app}"
export RF1_STACK_LAUNCHER="${RF1_STACK_LAUNCHER:-scripts/save-loop/start-isolated-linux.sh}"

# --- fixture / project identity ---
export RF1_SMALL="${RF1_SMALL:-le4-small1}"
export RF1_TIMELINE="${RF1_TIMELINE:-small1}"
export RF1_SEED_TXN="${RF1_SEED_TXN:-txn-1957160531d742acafeaf7b76ea1ccc1}"
export RF1_PACK_PID="${RF1_PACK_PID:-554}"

# --- motion pack pin (run-sheet A.0b; LE-2(b)) ---
export RF1_PACK_REPO="${RF1_PACK_REPO:-https://github.com/banodoco/poms_packs}"
export RF1_PACK_COMMIT="${RF1_PACK_COMMIT:-2379ab54aca522019ff4f869cfdf9375bdb56dfc}"
export RF1_PACK_DIGEST="${RF1_PACK_DIGEST:-75234c10217e67ec0f111a4cb6be4a6252e172a9cd382506498d07ce1d241029}"
export RF1_PACK_NAME="${RF1_PACK_NAME:-astrid_motion}"
