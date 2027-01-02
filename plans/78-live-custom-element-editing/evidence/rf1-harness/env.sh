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

# --- pack-host pause window (`window.sh`; run-sheet A.2/A.3) ---
# The window SIGSTOPs the pack host so the live Runtime reads run inside it. The
# target is identified as (pid, start time) -- /proc/<pid>/stat field 22, the
# same record `pack-add.sh` uses -- so a stale or recycled pid is refused before
# any signal is sent instead of being stopped: pin `RF1_PACK_PID` (above) or
# point `RF1_PACK_PID_FILE` at a file the launcher writes its pid into, AND
# `RF1_PACK_PID_START`. `window.sh` refuses an un-re-pinned placeholder with
# exit 2 naming the pin, arms its watchdog before the STOP, asserts the host is
# running again after the window and never waits the watchdog out. SIGSTOP of
# the pack host still needs the owner/Lead permission rule (report-small.md
# §"Open items" item 1); the wrapper is committed code, not a print-only plan.
export RF1_PACK_PID_FILE="${RF1_PACK_PID_FILE:-}"
export RF1_PACK_PID_START="${RF1_PACK_PID_START:-PIN_AT_FREEZE_pack_host_starttime_proc_stat_field_22}"
export RF1_WINDOW_CAP="${RF1_WINDOW_CAP:-14}"
export RF1_WINDOW_WATCHDOG_S="${RF1_WINDOW_WATCHDOG_S:-15}"

# --- page adapter and driver (run-sheet A.1/A.2/A.4; `RF1_PAGE_CMD`) ---
# The capture controller drives its page adapter as a command, once per call:
#   <cmd> marker | <cmd> seek <seconds> | <cmd> still <seconds> <outfile>
# Both are committed: `page-adapter.mjs` is that command and `page-driver.mjs`
# is the `openPage()` module behind it, over the browser's DevTools Protocol.
# What the freeze day supplies is the driver's reach into the already-open
# editor page -- the CDP endpoint, the page URL and the playhead expression --
# not the module. The driver refuses a `PIN_AT_FREEZE…` value rather than
# guessing a page, so an un-re-pinned host fails loudly instead of obscurely.
RF1_HARNESS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export RF1_HARNESS_DIR
export RF1_PAGE_DRIVER="${RF1_PAGE_DRIVER:-$RF1_HARNESS_DIR/page-driver.mjs}"
export RF1_EDITOR_URL="${RF1_EDITOR_URL:-PIN_AT_FREEZE_open_editor_page_url}"
export RF1_CDP_URL="${RF1_CDP_URL:-PIN_AT_FREEZE_browser_cdp_http_endpoint}"
export RF1_SEEK_JS="${RF1_SEEK_JS:-PIN_AT_FREEZE_js_expression_with___RF1_T__}"
# A.1 step 5 reads the open page: one expression that returns this run's own three
# reads (the accepted response, the post-commit history read and the
# admitted-live-refs read) as one JSON object. Same class of pin as RF1_SEEK_JS --
# the reach is machine-local (report-small.md §"Files, PIDs, ports"); the runner
# that consumes it (`read-run.sh`) and the page adapter that prints it are committed.
export RF1_READS_JS="${RF1_READS_JS:-PIN_AT_FREEZE_page_read_expression_returning_receipt_history_refs}"

# --- the A.4 stills (`capture-run.sh`) ---------------------------------------
# Run-sheet A.4 names the page controller as a *command*
# (`--serve --port $RF1_PORT --root $RF1_RUN`), and that command is a BLOCKING
# HTTP server (`capture-controller.mjs`'s `serve()` ends in `return null; // keep
# serving`): nothing committed issued the capture request, so the row's own
# observable — `NEW TITLE 1` fully visible at 11.0 s, `$RF1_RUN/after-11.0.png`
# — was never produced or checked by committed code. `capture-run.sh` is that
# command: it starts the controller, waits for it to serve, issues the phase's
# capture request itself, stops the controller, and checks this run's own stills
# (the phase's recorded sample list, non-empty PNGs, one page, this run's own
# stills) before writing the run document. `RF1_CAPTURE_CMD` is the committed
# command for the row; the route (`acceptance-route.sh`) runs it for the before
# phase immediately before the drive and for the after phase after the gate.
# The page adapter the controller drives is committed code too (`page-adapter.mjs,
# <cmd> marker|seek|still`); what the freeze day pins is that adapter's reach
# (`RF1_CDP_URL`, `RF1_EDITOR_URL`, `RF1_SEEK_JS`), never the runner.
export RF1_PAGE_CMD="${RF1_PAGE_CMD:-node $RF1_HARNESS_DIR/page-adapter.mjs}"
export RF1_CAPTURE_CMD="${RF1_CAPTURE_CMD:-bash $RF1_HARNESS_DIR/capture-run.sh --phase after --apply}"
export RF1_CAPTURE_JSON="${RF1_CAPTURE_JSON:-$RF1_RUN/capture.json}"
# Two bounded waits, both committed defaults: the controller's readiness and the
# capture response. The real page settles SETTLE_SECONDS (3.5 s) per frame, so the
# after phase's seven samples are a long request, not a hung one.
export RF1_CAPTURE_READY_TIMEOUT_S="${RF1_CAPTURE_READY_TIMEOUT_S:-30}"
export RF1_CAPTURE_REQUEST_TIMEOUT_S="${RF1_CAPTURE_REQUEST_TIMEOUT_S:-600}"

# --- acceptance route (run-sheet A.1/A.2/A.3/A.5; `RF1_CHAT_CMD`) ---
# The acceptance route is the EDITOR CHAT AGENT (`AgentChatComposer`), and the
# chat step is recorded "re-run when Codex returns" -- never substituted with
# the SDK/CLI path. The drive is committed: `chat-driver.mjs` attaches over CDP
# to the already-open editor page, types the prompt into the composer and
# presses the app's own Send control, so the freeze day supplies reach and
# values, not code. Its two selectors default to the app's committed
# editor-tour anchors (astrid-app src/tools/video-editor/tour/anchors.ts:
# `data-editor-tour="chat-composer"` / `"chat-send"`, verified at
# `release/19/main`); override them if the freeze tuple moves them. The driver
# and `acceptance-route.sh` both refuse a `PIN_AT_FREEZE…` value rather than
# guessing, and the driver refuses an ambiguous selector rather than picking one.
export RF1_CHAT_CMD="${RF1_CHAT_CMD:-node $RF1_HARNESS_DIR/chat-driver.mjs}"
export RF1_CHAT_COMPOSER_SELECTOR="${RF1_CHAT_COMPOSER_SELECTOR:-[data-editor-tour=\"chat-composer\"] textarea}"
export RF1_CHAT_SEND_SELECTOR="${RF1_CHAT_SEND_SELECTOR:-[data-editor-tour=\"chat-send\"]}"
export RF1_CHAT_TIMEOUT_S="${RF1_CHAT_TIMEOUT_S:-900}"
export RF1_CHAT_POLL_MS="${RF1_CHAT_POLL_MS:-1000}"
export RF1_SDK_CMD="${RF1_SDK_CMD:-PIN_AT_FREEZE_sdk_cli_invocation}"

# --- the four LE-4 negatives (run-sheet A.2; `negatives-run.sh`) --------------
# A.2 issues four negatives -- stale head, wrong or unadmitted revision, failed
# compile and failed commit after good admission -- and checks the row's own
# observable: each refusal names the step that failed, the run's own
# pre-negative head read is still the head afterwards with every one of its
# history rows still present, and the failed commit leaves a recoverable pending
# record that it names. The runner, the reads and the checks are committed
# (`negatives-run.sh`, offline self-tested); the INVOCATION is machine-local
# (report-small.md and live-proof.md §"Negative cases", whose source is the
# machine-local `/root/codex/le4/run2/report.md`), so the freeze day supplies
# one command per negative -- the same
# `PIN AT FREEZE` class as `RF1_CHAT_CMD`/`RF1_SDK_CMD`, not code. Each command
# must exit non-zero and print one JSON object naming the failing step
# (`failed_step`, or `step`/`stage`, top level or under `error`); the
# failed-commit one must also name the pending record it left (`pending_record`,
# a path absolute or relative to `$RF1_RUN`). An un-re-pinned command is refused
# with exit 2 naming the pin.
export RF1_NEG_STALE_HEAD_CMD="${RF1_NEG_STALE_HEAD_CMD:-PIN_AT_FREEZE_stale_head_negative_invocation}"
export RF1_NEG_UNADMITTED_REVISION_CMD="${RF1_NEG_UNADMITTED_REVISION_CMD:-PIN_AT_FREEZE_unadmitted_revision_negative_invocation}"
export RF1_NEG_FAILED_COMPILE_CMD="${RF1_NEG_FAILED_COMPILE_CMD:-PIN_AT_FREEZE_failed_compile_negative_invocation}"
export RF1_NEG_FAILED_COMMIT_CMD="${RF1_NEG_FAILED_COMMIT_CMD:-PIN_AT_FREEZE_failed_commit_negative_invocation}"
# These are this run's own outputs, not pins: the negative's own refusal
# document, and beside it the run's own read taken before and after the negative
# (`<doc>` with `-before`/`-after`). Blank falls back to the default, so
# overriding one of them is not required to run the row.
export RF1_NEG_STALE_HEAD_DOC="${RF1_NEG_STALE_HEAD_DOC:-$RF1_RUN/negative-stale-head.json}"
export RF1_NEG_UNADMITTED_REVISION_DOC="${RF1_NEG_UNADMITTED_REVISION_DOC:-$RF1_RUN/negative-unadmitted-revision.json}"
export RF1_NEG_FAILED_COMPILE_DOC="${RF1_NEG_FAILED_COMPILE_DOC:-$RF1_RUN/negative-failed-compile.json}"
export RF1_NEG_FAILED_COMMIT_DOC="${RF1_NEG_FAILED_COMMIT_DOC:-$RF1_RUN/negative-failed-commit.json}"

# --- the run's own three reads, and the A.1/A.3 outcome-checks gate ---
# `acceptance-route.sh` gates itself: after the drive it runs `outcome-checks.py`
# over THIS run's own three reads and returns that result as its exit code. The
# committed `live-proof-final/outcome-small1.json` is the *accepted* run's
# output, so neither it nor its reads is a substitute here -- a read this run did
# not write is a refusal (exit 2, naming the file), never a fallback to that
# vector.
#
# These are the run's own outputs, so they are NOT `PIN AT FREEZE` values: the
# defaults name the files inside the run directory under the names the accepted
# run used (report-small.md §"Files, PIDs, ports"). Override them if the freeze-day
# reads land elsewhere; blanking one falls back to its default (it is not a pin).
export RF1_RECEIPT="${RF1_RECEIPT:-$RF1_RUN/commit-${RF1_TIMELINE}-receipt.json}"
export RF1_HISTORY="${RF1_HISTORY:-$RF1_RUN/rows-after-commit.json}"
export RF1_REFS="${RF1_REFS:-$RF1_RUN/refs-${RF1_TIMELINE}.json}"
export RF1_OUTCOME_OUT="${RF1_OUTCOME_OUT:-$RF1_RUN/outcome-${RF1_TIMELINE}.json}"
export RF1_OUTCOME_CHECKS="${RF1_OUTCOME_CHECKS:-$RF1_HARNESS_DIR/outcome-checks.py}"
export RF1_PYTHON="${RF1_PYTHON:-python3}"
# The committed command behind run-sheet A.1 step 5: it must print one JSON object
# `{receipt,history,refs}` on stdout, and `read-run.sh` writes that run's own three
# reads at RF1_RECEIPT / RF1_HISTORY / RF1_REFS only after checking them. The
# default is committed code: the page adapter's `reads` verb through page-driver.
export RF1_READ_CMD="${RF1_READ_CMD:-node $RF1_HARNESS_DIR/page-adapter.mjs reads}"

# --- motion pack pin (run-sheet A.0b; LE-2(b)) ---
# The pin is the `packs.astrid_motion` entry of the release manifest (Plan 78
# D2), astrid-app `public/install-manifest.json`. These defaults are that entry
# as `astrid-app:release/19/main` carries it at 2026-01-02; `pack-add.sh` checks
# them against the installed tuple's own manifest before the add, so a tuple
# that moves the pin fails loudly instead of proving the wrong revision. Plan
# 78's Release-15-era evidence (`live-proof.md`, `handover.md`,
# `evidence/app-motion-pin.patch`) records the superseded `2379ab54…` /
# `75234c10…`.
export RF1_PACK_REPO="${RF1_PACK_REPO:-https://github.com/banodoco/poms_packs}"
export RF1_PACK_COMMIT="${RF1_PACK_COMMIT:-81dcf0b499217532140b3392b723b28575e6f7af}"
export RF1_PACK_DIGEST="${RF1_PACK_DIGEST:-be6abd1feb9759eca56364c6a2ccded470977aaf965a8e208cdd4f1bedcf77cf}"
export RF1_PACK_NAME="${RF1_PACK_NAME:-astrid_motion}"

# --- A.0b pack add into the running stack (`pack-add.sh`) ---
# The add is `packs add` on the isolated stack's own launcher, against the
# collection that launcher owns, and the checks are the row's observable: the
# Runtime PID is unchanged and `.group.json` has `refresh: null` once the host
# has finished. The Runtime is identified as (pid, start time), so a recycled
# pid cannot pass for the same process; pin `RF1_RUNTIME_PID`, or point
# `RF1_RUNTIME_PID_FILE` at a file the launcher writes its pid into.
export RF1_STACK_CMD="${RF1_STACK_CMD:-$RF1_STACK/program/run-astrid}"
export RF1_STACK_HOME="${RF1_STACK_HOME:-$RF1_STACK/home}"
export RF1_PACKS_ROOT="${RF1_PACKS_ROOT:-$RF1_STACK_HOME/Astrid/packs}"
export RF1_RUNTIME_PID="${RF1_RUNTIME_PID:-}"
export RF1_RUNTIME_PID_FILE="${RF1_RUNTIME_PID_FILE:-}"
# The `pack-tree-v1` digest is the tuple's own implementation, imported from the
# pinned Agent checkout rather than re-derived here. Set RF1_AGENT_DIR to that
# checkout on the freeze host.
export RF1_AGENT_DIR="${RF1_AGENT_DIR:-$RF1_ROOT/agent}"
export RF1_DIGEST_CMD="${RF1_DIGEST_CMD:-PYTHONPATH=$RF1_AGENT_DIR python3 -c 'import sys; from astrid.core.pack.identity import pack_digest; print(pack_digest(sys.argv[1]))'}"
