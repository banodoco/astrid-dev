#!/usr/bin/env bash
# RF.1 A.1 / A.2 / A.3 — the acceptance-route runner (editor chat agent; SDK/CLI path).
#
# The acceptance route is the EDITOR CHAT AGENT (`AgentChatComposer`), not the
# SDK/CLI path: run-sheet A.5 records the chat step `re-run when Codex returns`
# and says the SDK path is not a substitute. The recorded machine-local entry
# point was
#   window.sh W1-online-outcome bash /root/codex/le4/run9/small/w1-online.sh
# with the negatives from /root/codex/le4/run2/report.md; neither is in the repo.
#
# The drive is committed: `chat-driver.mjs` (this directory) attaches over CDP to
# the already-open editor page, types the prompt into `AgentChatComposer` and
# presses the app's own Send anchor. It re-creates the run9 machine-local
# `w1-online.sh` step from `report-small.md`; nothing here substitutes the SDK
# path for the chat route. What the freeze day still supplies is reach
# (`RF1_CDP_URL`, `RF1_EDITOR_URL`, `RF1_SEEK_JS`) and, only if the tuple moves
# them, the two committed editor-tour anchor selectors —
#   RF1_CHAT_CMD                the committed runner (default in env.sh)
#   RF1_CHAT_COMPOSER_SELECTOR  the composer element it targets
#   RF1_CHAT_SEND_SELECTOR      the Send control it presses
#   RF1_SDK_CMD                 the SDK/CLI invocation (A.1's SDK path)
# — the SDK invocation stays `PIN AT FREEZE` in env.sh.
#
# This runner builds the exact plan it will take, prints it as JSON, and then
# refuses (exit 2, naming the pin) while any value it needs is still a
# `PIN_AT_FREEZE…` placeholder: a half-re-pinned host fails loudly instead of
# running against the wrong tuple. Real mode never silently continues past a
# placeholder. stdout is the plan JSON; the refusal and the run log are stderr.
#
# The route runs run-sheet step 5 (`read-run.sh --apply`) between the drive and
# the gate, so the three reads the gate consumes are written by the route from
# THIS run's page, not left to the witness; a read that is not one run's own
# stops the route with read-run.sh's exit code and the gate never runs.
#
# The route also runs run-sheet A.4's stills (`capture-run.sh`), twice: the
# BEFORE phase immediately before the drive, so its stills are pre-edit, and the
# AFTER phase (incl. the 11.0 s still — the row's whole observable) after the
# gate, so its stills are post-edit. Run-sheet step 7 named the page controller
# as a *command*, and that command is a blocking HTTP server: nothing committed
# ever issued the capture request, so step 7 was printed and never run — and had
# it been run, the route would have hung. The committed stills runner starts the
# controller, issues the request, stops it and checks this run's own stills; a
# step that refuses stops the route with the runner's own exit code.
#
# The route then gates itself: after the read step, `outcome-checks.py` recomputes
# the run-sheet's 14 A.1/A.3 booleans from THIS run's own three reads (the
# accepted response, the post-commit history read and the admitted-live-refs
# read; `RF1_RECEIPT`/`RF1_HISTORY`/`RF1_REFS`) and its exit code becomes this
# script's. The committed `live-proof-final/outcome-small1.json` is the
# *accepted* run's output, so reading its `checks` object — or its reads — as
# this run's result is the wrong pass this harness exists to remove: a missing
# read is a refusal (exit 2, naming the file), never a fallback to that vector.
#
# Nothing here has run on the pinned R19 tuple: this is prep, not a proof.
#
# Usage:
#   acceptance-route.sh <moderate|heavy> [--chat|--sdk]   print the plan, then run it, then gate
#   acceptance-route.sh --print-plan <moderate|heavy> [--chat|--sdk]
#   acceptance-route.sh --selftest
#   acceptance-route.sh --help
#
# `--selftest` is offline and `$0` CPU: no tuple, no browser, no agent, no
# Runtime, no network, no GPU. Node is not required; python3 is (the gate it
# exercises is `outcome-checks.py`).
#
# Exit codes: 0 ok · 1 the drive, the read step or a stills step failed · 2 usage,
# or a `PIN_AT_FREEZE…` / unset-output refusal · 3 the read step refused reads
# that were not one run's own, a stills step refused this run's own stills, or at
# least one of the 14 booleans is false · 4 `--expect` named a differing value.
set -uo pipefail
shopt -s nocasematch

HERE="$(cd "$(dirname "$0")" && pwd)"
SELF="$HERE/$(basename "$0")"
PROMPT="$HERE/prompt/le4-prompt.txt"
# Run-sheet A.4's stills runner (committed): the route runs it for the before
# phase immediately before the drive and for the after phase after the gate. It
# is overridable so this runner's own --selftest can prove the route runs it, in
# order, with the phase it names, and propagates its exit code — the same reason
# read-run.sh's reach is `RF1_READ_CMD`.
STILLS_RUNNER="${RF1_CAPTURE_RUNNER:-$HERE/capture-run.sh}"

USAGE="$(cat <<'EOF'
acceptance-route.sh — RF.1 A.1/A.2/A.3 acceptance-route runner (editor chat agent; SDK/CLI path)

Usage:
  acceptance-route.sh <moderate|heavy> [--chat|--sdk]
      Print the plan (JSON) and run it. Refuses (exit 2, naming the pin) while
      any value the plan needs is still a PIN_AT_FREEZE… placeholder.

  acceptance-route.sh --print-plan <moderate|heavy> [--chat|--sdk]
      Print the plan (JSON) and stop. Runs nothing. Same pin refusal.

  acceptance-route.sh --selftest
      Offline proof of this runner's whole surface: no tuple, no browser, no
      agent, no Runtime, no network, no GPU.

  acceptance-route.sh --help

Options:
  --chat            drive the editor chat agent (AgentChatComposer) — the acceptance route (default)
  --sdk             drive the SDK/CLI path — recorded, but NOT the acceptance route on its own

Pins (env.sh):
  RF1_CHAT_CMD                               the committed chat runner (rf1-harness/chat-driver.mjs)
  RF1_CHAT_COMPOSER_SELECTOR, RF1_CHAT_SEND_SELECTOR   its composer/Send anchors (committed defaults)
  RF1_SDK_CMD                                the SDK/CLI invocation
  RF1_APP, RF1_AGENT, RF1_RUNTIME            the pinned release/19/main tuple heads
  RF1_CDP_URL, RF1_SEEK_JS, RF1_EDITOR_URL   the page-capture reach (A.1's capture route)

Exit codes: 0 ok · 1 the pinned command failed · 2 usage, or a PIN_AT_FREEZE… value
           · 3 a read or stills step refused this run's own reads/stills
EOF
)"

usage() { printf '%s\n' "$USAGE"; }
die_usage() { printf 'acceptance-route: %s\n\n' "$*" >&2; usage >&2; exit 2; }

# --- JSON --------------------------------------------------------------------

json_str() {
  local s="${1-}"
  s="${s//\\/\\\\}"
  s="${s//\"/\\\"}"
  s="${s//$'\n'/\\n}"
  s="${s//$'\r'/\\r}"
  s="${s//$'\t'/\\t}"
  printf '%s' "$s"
}

json_array() {
  local out='' item
  for item in "$@"; do
    [ -n "$out" ] && out="$out, "
    out="$out\"$(json_str "$item")\""
  done
  printf '[%s]' "$out"
}

step_json() { printf '{"n": %s, "what": "%s", "cmd": "%s"}' "$1" "$(json_str "$2")" "$(json_str "$3")"; }

# A JSON lexer over the whole document: one object, balanced {} and [], every
# string closed with no raw control character inside it, escapes honoured.
json_ok() { # json_ok <file>
  awk '
    { doc = doc (NR > 1 ? "\n" : "") $0 }
    END {
      if (substr(doc, 1, 1) != "{" || substr(doc, length(doc), 1) != "}") exit 1
      n = length(doc); instr = 0; esc = 0; curly = 0; square = 0
      for (i = 1; i <= n; i++) {
        c = substr(doc, i, 1)
        if (instr) {
          if (esc) { esc = 0; continue }
          if (c == "\\") { esc = 1; continue }
          if (c == "\"") { instr = 0; continue }
          if (c == "\n" || c == "\r" || c == "\t") exit 1
          continue
        }
        if (c == "\"") { instr = 1; continue }
        if (c == "{") curly++
        else if (c == "}") { curly--; if (curly < 0) exit 1 }
        else if (c == "[") square++
        else if (c == "]") { square--; if (square < 0) exit 1 }
      }
      exit (instr == 0 && curly == 0 && square == 0) ? 0 : 1
    }
  ' "$1"
}

contains() { [[ "${1-}" == *"${2-}"* ]]; }

# --- pins --------------------------------------------------------------------

# The harness convention (page-adapter.mjs / page-driver.mjs): a `PIN_AT_FREEZE…`
# or `TO_BE_PINNED…` value is un-re-pinned and must fail loudly, never be guessed.
is_placeholder() { case "${1-}" in *pin_at_freeze*|*to_be_pinned*) return 0;; *) return 1;; esac; }

sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | cut -d' ' -f1
  else printf 'sha256-unavailable'; fi
}

# Every value the route needs, per mode. The tuple heads and the page-capture
# reach are needed by both; the drive command is the mode's own.
build_required() {
  REQUIRED=(RF1_APP RF1_AGENT RF1_RUNTIME RF1_RUN RF1_SMALL RF1_TIMELINE \
            RF1_CDP_URL RF1_SEEK_JS RF1_EDITOR_URL)
  case "$MODE" in
    # The chat drive is committed (rf1-harness/chat-driver.mjs) with committed
    # anchor selectors, so nothing extra is pinned here; the runner still refuses
    # a host that blanks or hand-edits one of them to a placeholder.
    chat) REQUIRED+=(RF1_CHAT_CMD RF1_CHAT_COMPOSER_SELECTOR RF1_CHAT_SEND_SELECTOR);;
    sdk)  REQUIRED+=(RF1_SDK_CMD);;
  esac
}

find_unpinned() {
  local name value
  UNPINNED=()
  for name in "${REQUIRED[@]}"; do
    value="${!name-}"
    if [ -z "$value" ] || is_placeholder "$value"; then UNPINNED+=("$name"); fi
  done
}

pin_source() {
  case "$1" in
    RF1_APP|RF1_AGENT|RF1_RUNTIME)
      printf '%s' 'run-sheet §"Pinned R19 tuple" — the exact release/19/main heads' ;;
    RF1_CHAT_CMD|RF1_CHAT_COMPOSER_SELECTOR|RF1_CHAT_SEND_SELECTOR)
      printf '%s' 'rf1-harness/chat-driver.mjs + astrid-app src/tools/video-editor/tour/anchors.ts at release/19/main — committed defaults in env.sh; re-pin only if the freeze tuple moves them' ;;
    RF1_SDK_CMD)
      printf '%s' 'report-small.md §"Files, PIDs, ports" — the run9 CLI/SDK invocation' ;;
    RF1_CDP_URL|RF1_SEEK_JS|RF1_EDITOR_URL)
      printf '%s' 'report-small.md §"Visual retakes" / §"Files, PIDs, ports" (editor port 864)' ;;
    *) printf '%s' 'env.sh' ;;
  esac
}

refuse_pins() {
  local name
  printf 'acceptance-route: refusing to run — %s value(s) the %s route needs are still PIN AT FREEZE\n' \
    "${#UNPINNED[@]}" "$MODE" >&2
  for name in "${UNPINNED[@]}"; do
    printf '  %s = %s\n    source: %s\n' "$name" "${!name-}" "$(pin_source "$name")" >&2
  done
  printf '  fix: re-pin these in rf1-harness/env.sh on the freeze-day host, then re-run.\n' >&2
  printf '  ref: rf1-harness/README.md §"Pins to set at freeze";\n' >&2
  printf '       releases/19/evidence/molten-witness-run-sheet.md §"Checks that are not yet turnkey"\n' >&2
}

# --- the plan ----------------------------------------------------------------

fixture_spec()    { case "$1" in heavy) printf '%s' heavy.json;; *) printf '%s' moderate.json;; esac; }
fixture_clips()   { case "$1" in heavy) printf '%s' 136;; *) printf '%s' 40;; esac; }
fixture_shots()   { case "$1" in heavy) printf '%s' 8;; *) printf '%s' 3;; esac; }
fixture_seconds() { case "$1" in heavy) printf '%s' 479.8;; *) printf '%s' 149.8;; esac; }

emit_plan() {
  local spec="$HERE/fixture-specs/$(fixture_spec "$FIXTURE")"
  local pbytes psha drive_cmd drive_note i
  local -a steps=()
  pbytes="$(wc -c <"$PROMPT" 2>/dev/null | tr -d ' ')"
  psha="$(sha256_of "$PROMPT")"
  case "$MODE" in
    chat)
      drive_cmd="$RF1_CHAT_CMD"
      drive_note='the acceptance route: one prompt through the editor chat agent (AgentChatComposer), recorded "re-run when Codex returns" and never substituted' ;;
    sdk)
      drive_cmd="$RF1_SDK_CMD"
      drive_note='the SDK/CLI path: recorded, but NOT the acceptance route on its own (run-sheet A.1/A.5)' ;;
  esac

  steps+=("$(step_json 1 'assert every value this route needs is re-pinned; refuse exit 2 naming the pin otherwise' '')")
  steps+=("$(step_json 2 'read the committed fixture spec and the pinned project identity' "python3 $HERE/fixture-specs/generate-fixtures.py --fixture $FIXTURE --plan")")
  steps+=("$(step_json 3 'generate the fixture on the pinned stack (A.0a up)' "python3 $HERE/fixture-specs/generate-fixtures.py --fixture $FIXTURE --apply --project ${RF1_SMALL-} --timeline ${RF1_TIMELINE-}")")
  steps+=("$(step_json 4 'send the LE-4 prompt verbatim through the drive' "$drive_cmd $PROMPT")")
  steps+=("$(step_json 5 'read the open editor (no reload) and the post-commit live Timeline.open/history read, writing the three own reads of this run at RF1_RECEIPT / RF1_HISTORY / RF1_REFS (the gate inputs)' "bash $HERE/read-run.sh --apply")")
  steps+=("$(step_json 6 'gate on the three own reads of this run: recompute the 14 A.1/A.3 booleans from the accepted response, the post-commit history read and the admitted-live-refs read -- exit 0 only when all 14 are true, 3 when any is false' "$RF1_PYTHON $RF1_OUTCOME_CHECKS --receipt $RF1_RECEIPT --history $RF1_HISTORY --refs $RF1_REFS")")
  steps+=("$(step_json 7 'capture this run’s own stills through the committed stills runner (A.4): the pre-edit before stills run immediately BEFORE the drive, the post-edit after stills (incl. 11.0 s) run after the gate — the runner starts the committed page controller, issues the capture request itself and stops it' "bash $STILLS_RUNNER --phase after --apply")")
  steps+=("$(step_json 8 'issue the four LE-4 negatives against the same stack: stale head, wrong or unadmitted revision, failed compile, failed commit after good admission (A.2)' "bash $HERE/negatives-run.sh all")")
  [ "$FIXTURE" = heavy ] &&
    steps+=("$(step_json 9 'heavy 136-clip fixture first (row R1.8), then the moderate fixture (A.3)' '')")

  printf '{\n'
  printf '  "runner": "rf1-harness/acceptance-route.sh",\n'
  printf '  "rows": ["78/RF.1 A.1", "78/RF.1 A.2", "78/RF.1 A.3"],\n'
  printf '  "fixture": {"name": "%s", "clips": %s, "shots": %s, "seconds": %s, "spec": "%s"},\n' \
    "$FIXTURE" "$(fixture_clips "$FIXTURE")" "$(fixture_shots "$FIXTURE")" "$(fixture_seconds "$FIXTURE")" "$(json_str "$spec")"
  printf '  "mode": "%s",\n' "$MODE"
  printf '  "drive": {"kind": "%s", "cmd": "%s", "composerSelector": "%s", "editorUrl": "%s", "argv": ["%s"], "note": "%s"},\n' \
    "$MODE" "$(json_str "$drive_cmd")" "$(json_str "${RF1_CHAT_COMPOSER_SELECTOR-}")" \
    "$(json_str "${RF1_EDITOR_URL-}")" "$(json_str "$PROMPT")" "$(json_str "$drive_note")"
  printf '  "prompt": {"path": "%s", "bytes": %s, "sha256": "%s"},\n' \
    "$(json_str "$PROMPT")" "${pbytes:-0}" "$(json_str "$psha")"
  printf '  "tuple": {"app": "%s", "agent": "%s", "runtime": "%s"},\n' \
    "$(json_str "${RF1_APP-}")" "$(json_str "${RF1_AGENT-}")" "$(json_str "${RF1_RUNTIME-}")"
  printf '  "project": {"name": "%s", "timeline": "%s", "seedTxn": "%s", "run": "%s"},\n' \
    "$(json_str "${RF1_SMALL-}")" "$(json_str "${RF1_TIMELINE-}")" "$(json_str "${RF1_SEED_TXN-}")" "$(json_str "${RF1_RUN-}")"
  printf '  "capture": {"controller": "%s", "pageAdapter": "%s", "pageDriver": "%s", "cdpUrl": "%s", "seekJs": "%s", "port": "%s"},\n' \
    "$(json_str "$HERE/capture-controller.mjs")" "$(json_str "$HERE/page-adapter.mjs")" \
    "$(json_str "${RF1_PAGE_DRIVER-}")" "$(json_str "${RF1_CDP_URL-}")" "$(json_str "${RF1_SEEK_JS-}")" "$(json_str "${RF1_PORT-}")"
  printf '  "stills": {"row": "78/RF.1 A.4", "runner": "%s", "before": "%s", "after": "%s", "document": "%s", "pageCmd": "%s"},\n' \
    "$(json_str "$STILLS_RUNNER")" "$(json_str "bash $STILLS_RUNNER --phase before --apply")" \
    "$(json_str "bash $STILLS_RUNNER --phase after --apply")" "$(json_str "${RF1_CAPTURE_JSON-}")" "$(json_str "${RF1_PAGE_CMD-}")"
  printf '  "steps": [\n'
  for i in "${!steps[@]}"; do
    [ "$i" -gt 0 ] && printf ',\n'
    printf '    %s' "${steps[$i]}"
  done
  printf '\n  ],\n'
  printf '  "reads": {"receipt": "%s", "history": "%s", "refs": "%s", "out": "%s", "runner": "%s", "acceptedRunVector": "%s"},\n' \
    "$(json_str "${RF1_RECEIPT-}")" "$(json_str "${RF1_HISTORY-}")" "$(json_str "${RF1_REFS-}")" \
    "$(json_str "${RF1_OUTCOME_OUT-}")" "$(json_str "${RF1_OUTCOME_CHECKS-}")" \
    "$(json_str "$HERE/../live-proof-final/outcome-small1.json")"
  printf '  "receipt": {\n'
  printf '    "oneReceipt": true, "oneNewHistoryRow": true,\n'
  printf '    "commands": 6, "clipSetElement": 3, "docPatch": 3,\n'
  printf '    "refsAdmittedInOrder": ["le4-gold", "le4-cyan", "le4-gold"],\n'
  printf '    "goldRef": "sha256:d8eaaf4855528d7c36e434a3c7ef07a73229f6aee70599e03d8fc1b41cf74fb8",\n'
  printf '    "cyanRef": "sha256:dcb5e113e7016f7c0a0792a66364be41a158b2a2a536c26b3d7b49aaaebed6ea",\n'
  printf '    "packId": "project_4944f3baaa40481ba360",\n'
  printf '    "acceptedHead": "authoring-parent-revision-6c55dabb0eca3ceac3fa12354d883311817bbda7de9a44362f8b346a1ce425ad",\n'
  printf '    "title": {"text": "NEW TITLE 1", "startSeconds": 10, "holdSeconds": 1.5},\n'
  printf '    "offlineOutcomeChecks": 14,\n'
  printf '    "gate": "the three own reads of this run (see reads), not the accepted run vector"\n'
  printf '  },\n'
  printf '  "pins": {"required": %s, "unrePinned": %s}\n' \
    "$(json_array "${REQUIRED[@]}")" "$(json_array ${UNPINNED[@]+"${UNPINNED[@]}"})"
  printf '}\n'
}

# --- the run -----------------------------------------------------------------

run_route() {
  local cmd rc
  case "$MODE" in chat) cmd="$RF1_CHAT_CMD";; sdk) cmd="$RF1_SDK_CMD";; esac
  {
    printf 'acceptance-route: running %s on fixture %s\n' "$MODE" "$FIXTURE"
    printf '  command: %s\n' "$cmd"
    printf '  argv:    %s\n' "$PROMPT"
    printf '  env:     RF1_PROMPT, RF1_FIXTURE=%s, RF1_MODE=%s\n' "$FIXTURE" "$MODE"
    [ "$MODE" = sdk ] && printf '  note:    the SDK/CLI path alone is NOT the acceptance route (run-sheet A.1/A.5)\n'
    :
  } >&2
  # A.4's BEFORE stills: pre-edit, immediately before the drive that makes the edit.
  run_route_stills before
  rc=$?
  [ "$rc" -eq 0 ] || return "$rc"
  RF1_PROMPT="$PROMPT" RF1_FIXTURE="$FIXTURE" RF1_MODE="$MODE" \
    sh -c "$cmd \"\$@\"" rf1-acceptance "$PROMPT"
  rc=$?
  if [ "$rc" -ne 0 ]; then
    printf 'acceptance-route: the %s drive exited %s — not gating: the 14 booleans are recomputed from a run that committed.\n' "$MODE" "$rc" >&2
    return "$rc"
  fi
  printf 'acceptance-route: the %s drive exited 0 — reading this run’s own three reads (run-sheet A.1 step 5), then gating.\n' "$MODE" >&2
  run_route_reads
  rc=$?
  if [ "$rc" -ne 0 ]; then
    printf 'acceptance-route: the read step exited %s — not gating: the 14 booleans are recomputed from this run’s own three reads.\n' "$rc" >&2
    return "$rc"
  fi
  run_route_gate
  rc=$?
  [ "$rc" -eq 0 ] || return "$rc"
  # A.4's AFTER stills: post-edit, incl. the 11.0 s sample — the row's own observable.
  run_route_stills after
}

# Run-sheet A.4, runnable: capture THIS run's own stills through the committed
# stills runner, which starts the committed page controller, issues the phase's
# capture request itself, stops it again and checks the row's own observable (the
# phase's recorded sample list on disk, non-empty PNGs, one page, this run's own
# stills) before writing its run document. The before phase runs immediately
# BEFORE the drive, so its stills are pre-edit; the after phase runs after the
# gate, so its stills are post-edit. A step that refuses stops the route with the
# runner's own exit code — never a silent continue into the next step.
run_route_stills() {
  local phase="$1" rc=0
  if [ ! -f "$STILLS_RUNNER" ]; then
    printf 'acceptance-route: refusing to capture — the stills runner is not at %s\n' "$STILLS_RUNNER" >&2
    return 2
  fi
  printf 'acceptance-route: running A.4 %s stills — bash %s --phase %s --apply\n' "$phase" "$STILLS_RUNNER" "$phase" >&2
  bash "$STILLS_RUNNER" --phase "$phase" --apply
  rc=$?
  if [ "$rc" -ne 0 ]; then
    printf 'acceptance-route: the %s stills step exited %s — stopping here (see the runner’s own lines above).\n' "$phase" "$rc" >&2
  fi
  return "$rc"
}

# Run-sheet A.1 step 5, runnable: write THIS run's own three reads at the gate's
# inputs through the committed read runner. The route runs it between the drive
# and the gate, so "prints the plan and then runs it" includes the read step
# instead of leaving it to the witness — and a read the run did not write (reach
# un-re-pinned, reach failed, or reads that are not one run's own) stops the
# route with read-run.sh's own exit code, never a fallback and never a silent
# continue into the gate.
run_route_reads() {
  local runner="$HERE/read-run.sh"
  if [ ! -f "$runner" ]; then
    printf 'acceptance-route: refusing to read — the read runner is not at %s\n' "$runner" >&2
    return 2
  fi
  printf 'acceptance-route: running step 5 — bash %s --apply (run-sheet A.1 step 5)\n' "$runner" >&2
  bash "$runner" --apply
}

# The post-run step, runnable: recompute the 14 booleans from THIS run's own
# reads and return that result as this script's exit code. The document goes to
# `RF1_OUTCOME_OUT` (stdout stays the plan JSON); every human line is the
# runner's own, on stderr. A read the run did not write is a refusal naming the
# file — the committed accepted vector is never read in its place.
run_route_gate() {
  local missing=() f rc
  if [ ! -f "$RF1_OUTCOME_CHECKS" ]; then
    printf 'acceptance-route: refusing to gate — the outcome-checks runner is not at %s\n' "$RF1_OUTCOME_CHECKS" >&2
    return 2
  fi
  for f in "$RF1_RECEIPT" "$RF1_HISTORY" "$RF1_REFS"; do
    [ -s "$f" ] || missing+=("$f")
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    printf 'acceptance-route: refusing to gate — this run wrote no read at:\n' >&2
    for f in "${missing[@]}"; do printf '  %s\n' "$f" >&2; done
    printf '  fix: run `bash %s/read-run.sh --apply` (run-sheet A.1 step 5) to write this run’s own accepted response, post-commit history read and admitted-live-refs read at those paths, or point RF1_RECEIPT / RF1_HISTORY / RF1_REFS at them; the committed accepted vector is NOT a substitute.\n' "$HERE" >&2
    return 2
  fi
  printf 'acceptance-route: gating — %s --receipt %s --history %s --refs %s\n' \
    "$RF1_OUTCOME_CHECKS" "$RF1_RECEIPT" "$RF1_HISTORY" "$RF1_REFS" >&2
  "$RF1_PYTHON" "$RF1_OUTCOME_CHECKS" \
    --receipt "$RF1_RECEIPT" --history "$RF1_HISTORY" --refs "$RF1_REFS" >"$RF1_OUTCOME_OUT"
  rc=$?
  case "$rc" in
    0) printf 'acceptance-route: outcome-checks OK — 14 of 14 A.1/A.3 booleans true on this run’s own reads; document %s\n' "$RF1_OUTCOME_OUT" >&2 ;;
    3) printf 'acceptance-route: outcome-checks FAIL — at least one of the 14 booleans is false (named above); document %s\n' "$RF1_OUTCOME_OUT" >&2 ;;
    *) printf 'acceptance-route: outcome-checks exited %s — see the lines above\n' "$rc" >&2 ;;
  esac
  return "$rc"
}

# --- selftest ----------------------------------------------------------------

# Each assertion runs this runner as a real child process, because the run-sheet
# calls it that way. No tuple, no browser, no agent, no Runtime, no network.
selftest() {
  local dir n=0 failed=0 rc=0 out='' err='' sentinel
  local evidence genuine_receipt genuine_history genuine_refs absent_receipt false_refs
  local gate_out argv_log stub_runner fail_drive stub_stills drive_sh stills_log
  local -a EXTRA_ENV=()
  local -a PINNED_ENV=(
    'RF1_APP=1111111111111111111111111111111111111111'
    'RF1_AGENT=2222222222222222222222222222222222222222'
    'RF1_RUNTIME=3333333333333333333333333333333333333333'
    'RF1_CDP_URL=http://127.0.0.1:9222'
    'RF1_SEEK_JS=globalThis.__rf1Seek(__RF1_T__)'
    'RF1_EDITOR_URL=https://127.0.0.1:864/editor?project=le4-small1'
    'RF1_CHAT_COMPOSER_SELECTOR=textarea[data-testid="agent-chat-composer"]'
    'RF1_SDK_CMD=/bin/true'
  )
  dir="$(mktemp -d)"
  sentinel="$dir/ran"
  # A.4's stills runner is stubbed for every pinned scenario: the stub records
  # the phase the route asked for, in order, so the route's own sequencing is
  # what is asserted here (capture-run.sh --selftest is what proves the runner).
  stub_stills="$dir/stills.sh"
  drive_sh="$dir/drive.sh"
  stills_log="$dir/stills-log"
  cat >"$stub_stills" <<'STUB'
#!/usr/bin/env bash
printf '%s\n' "$*" >>"$RF1_SELFTEST_STILLS_LOG"
phase=''
while [ $# -gt 0 ]; do [ "$1" = --phase ] && { phase="${2-}"; }; shift; done
[ -n "${FAKE_STILLS_FAIL_PHASE:-}" ] && [ "$phase" = "$FAKE_STILLS_FAIL_PHASE" ] && exit 3
exit 0
STUB
  cat >"$drive_sh" <<'STUB'
#!/usr/bin/env bash
printf 'drive\n' >>"$RF1_SELFTEST_STILLS_LOG"
exit 0
STUB
  chmod +x "$stub_stills" "$drive_sh"
  PINNED_ENV+=("RF1_CAPTURE_RUNNER=$stub_stills" "RF1_SELFTEST_STILLS_LOG=$stills_log")
  # The gate runs on the run's own three reads. The committed accepted run's reads
  # stand in for them here (offline, $0 CPU); `outcome-checks.py --selftest` is
  # what proves the recomputation, and these assertions prove the route runs it,
  # over the paths it was given, and returns its result.
  evidence="$HERE/../live-proof-final"
  genuine_receipt="$evidence/commit-small1-receipt.json"
  genuine_history="$evidence/rows-after-commit.json"
  genuine_refs="$evidence/refs-small1.json"
  gate_out="$dir/outcome.json"
  argv_log="$dir/gate-argv"
  stub_runner="$dir/stub-runner.sh"
  fail_drive="$dir/drive-fails.sh"                   # a drive that does not commit
  printf '#!/usr/bin/env bash\nexit 7\n' >"$fail_drive"
  # This run's own three reads live in $dir: the route's step 5 writes them and
  # the gate reads them. The committed accepted run's reads are only what the
  # stub reach prints, so a route run can never overwrite the evidence.
  read_receipt="$dir/read-receipt.json"
  read_history="$dir/read-history.json"
  read_refs="$dir/read-refs.json"
  stub_read="$dir/stub-read.sh"                     # the pinned reach: one JSON object
  stub_read_false="$dir/stub-read-false.sh"         # a reach whose refs read is not this run's
  stub_read_broken="$dir/stub-read-broken.sh"       # a reach that fails
  stub_read_short="$dir/stub-read-short.sh"         # a reach whose history is not this run's
  cat >"$stub_read" <<EOF
#!/usr/bin/env bash
python3 -c 'import json,sys
print(json.dumps({"receipt": json.load(open(sys.argv[1])), "history": json.load(open(sys.argv[2])), "refs": json.load(open(sys.argv[3]))}))' \\
  "$genuine_receipt" "$genuine_history" "$genuine_refs"
EOF
  cat >"$stub_read_false" <<EOF
#!/usr/bin/env bash
python3 -c 'import json,sys
d = {"receipt": json.load(open(sys.argv[1])), "history": json.load(open(sys.argv[2])), "refs": json.load(open(sys.argv[3]))}
d["refs"] = json.loads(json.dumps(d["refs"]).replace("\"kind\": \"effect\"", "\"kind\": \"footage\""))
print(json.dumps(d))' \\
  "$genuine_receipt" "$genuine_history" "$genuine_refs"
EOF
  cat >"$stub_read_short" <<EOF
#!/usr/bin/env bash
python3 -c 'import json,sys
print(json.dumps({"receipt": json.load(open(sys.argv[1])), "history": {"rows": []}, "refs": json.load(open(sys.argv[3]))}))' \\
  "$genuine_receipt" "$genuine_history" "$genuine_refs"
EOF
  printf '#!/usr/bin/env bash\necho boom >&2\nexit 7\n' >"$stub_read_broken"
  chmod +x "$stub_read" "$stub_read_false" "$stub_read_short" "$stub_read_broken"
  gate_env() { # step 5 writes this run's three reads here; the gate reads them here
    EXTRA_ENV+=("RF1_READ_CMD=bash $stub_read" \
                "RF1_RECEIPT=$read_receipt" "RF1_HISTORY=$read_history" \
                "RF1_REFS=$read_refs" "RF1_OUTCOME_OUT=$gate_out")
  }
  gate_doc_ok() {
    [ -s "$gate_out" ] && json_ok "$gate_out" || return 1
    contains "$(cat "$gate_out")" '"live_gold_params": true' || return 1
    contains "$(cat "$gate_out")" '"derived_from"'
  }

  all_named() { # all_named <text> <name>... — a condition helper, so no `return` sits inside check's eval
    local text="$1" name
    shift
    for name in "$@"; do contains "$text" "$name" || return 1; done
  }
  check() { # check <what> <condition, evaluated here>
    n=$((n + 1))
    if eval "$2"; then printf 'ok %s %s\n' "$n" "$1"
    else printf 'FAIL %s\n' "$1"; failed=$((failed + 1)); fi
  }
  run_plain() { # every pin blanked: env.sh's PIN_AT_FREEZE… defaults apply
    env RF1_APP= RF1_AGENT= RF1_RUNTIME= RF1_CDP_URL= RF1_SEEK_JS= RF1_EDITOR_URL= \
        RF1_CHAT_CMD= RF1_CHAT_COMPOSER_SELECTOR= RF1_SDK_CMD= \
        bash "$SELF" "$@" >"$dir/out" 2>"$dir/err"
    rc=$?
    out="$(cat "$dir/out")"; err="$(cat "$dir/err")"
  }
  run_pinned() { # every pin re-pinned, plus ${EXTRA_ENV[@]}
    env "${PINNED_ENV[@]}" ${EXTRA_ENV[@]+"${EXTRA_ENV[@]}"} bash "$SELF" "$@" >"$dir/out" 2>"$dir/err"
    rc=$?
    out="$(cat "$dir/out")"; err="$(cat "$dir/err")"
  }
  prompt_ok() {
    local sha bytes
    sha="$(sha256_of "$PROMPT")"; bytes="$(wc -c <"$PROMPT" 2>/dev/null | tr -d ' ')"
    [ -s "$PROMPT" ] && [ "${#sha}" = 64 ] || return 1
    contains "$out" "\"path\": \"$PROMPT\"" || return 1
    contains "$out" "\"sha256\": \"$sha\"" || return 1
    contains "$out" "\"bytes\": $bytes"
  }
  receipt_ok() {
    contains "$out" '"oneNewHistoryRow": true' || return 1
    contains "$out" '"commands": 6' || return 1
    contains "$out" '"offlineOutcomeChecks": 14' || return 1
    contains "$out" 'sha256:d8eaaf48' || return 1
    contains "$out" 'sha256:dcb5e113' || return 1
    contains "$out" '"packId": "project_4944f3baaa40481ba360"'
  }

  run_plain --help
  check '--help exits 0 and prints the usage' '[ "$rc" = 0 ] && contains "$out" "Usage:"'

  run_plain
  check 'no arguments exits 2 naming the valid fixtures' '[ "$rc" = 2 ] && contains "$err" "moderate | heavy"'

  run_plain bogus --chat
  check 'an unknown fixture exits 2 naming the valid values' '[ "$rc" = 2 ] && contains "$err" "unknown fixture" && contains "$err" "bogus"'

  run_plain moderate --interview
  check 'an unknown mode exits 2 naming --chat and --sdk' '[ "$rc" = 2 ] && contains "$err" "unknown option" && contains "$err" "--chat" && contains "$err" "--sdk"'

  run_plain --print-plan
  check '--print-plan without a fixture exits 2 (missing fixture)' '[ "$rc" = 2 ] && contains "$err" "missing fixture"'

  run_plain --selftest moderate
  check '--selftest with a fixture exits 2' '[ "$rc" = 2 ] && contains "$err" "--selftest takes no fixture"'

  run_plain moderate --chat
  check 'an un-re-pinned chat run exits 2 naming the pins that remain' \
    '[ "$rc" = 2 ] && contains "$err" "RF1_CDP_URL" && ! contains "$err" "RF1_CHAT_CMD"'
  check 'the refusal names every un-re-pinned value the chat route needs' \
    'all_named "$err" RF1_APP RF1_AGENT RF1_RUNTIME RF1_CDP_URL RF1_SEEK_JS RF1_EDITOR_URL'

  run_plain heavy --sdk
  check 'an un-re-pinned sdk run exits 2 naming RF1_SDK_CMD (and not the chat pins)' \
    '[ "$rc" = 2 ] && contains "$err" "RF1_SDK_CMD" && ! contains "$err" "RF1_CHAT_CMD"'
  check 'the plan is printed on stdout before the refusal and is valid JSON with the fixture and mode fields' \
    'contains "$out" "\"name\": \"heavy\"" && contains "$out" "\"mode\": \"sdk\"" && json_ok "$dir/out"'
  check 'the plan is the committed prompt file it will send (path, bytes, sha256)' 'prompt_ok'
  check 'the plan carries the receipt observables (6 commands, 14 checks, gold/cyan refs, one row)' 'receipt_ok'

  run_pinned --print-plan moderate --chat
  check 'a fully re-pinned --print-plan run exits 0, emits valid JSON and escapes the selector quotes' \
    '[ "$rc" = 0 ] && json_ok "$dir/out" && contains "$out" "textarea[data-testid=\\\"agent-chat-composer\\\"]"'
  check 'the chat plan drives the committed runner, not a pin' \
    'contains "$out" "chat-driver.mjs"'

  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel"); gate_env
  run_pinned moderate --chat
  check 'real mode with a fully re-pinned env runs the pinned command (exit 0, command ran)' \
    '[ "$rc" = 0 ] && [ -f "$sentinel" ]'
  check 'the drive is followed by step 5, which writes this run’s own three reads' \
    '[ -s "$read_receipt" ] && [ -s "$read_history" ] && [ -s "$read_refs" ] && contains "$err" "running step 5"'
  check 'the gate then runs over those three reads and exits 0' \
    'contains "$err" "outcome-checks OK — 14 of 14" && contains "$err" "--receipt $read_receipt --history $read_history --refs $read_refs"'
  check 'the gate writes the recomputed document, not the accepted run vector' 'gate_doc_ok'

  rm -f "$sentinel" "$gate_out" "$read_receipt" "$read_history" "$read_refs"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel"); gate_env
  EXTRA_ENV[1]="RF1_READ_CMD=bash $stub_read_broken"
  run_pinned moderate --chat
  check 'a read step whose reach fails is not gated: exit 1, no document, and the reason is named' \
    '[ "$rc" = 1 ] && [ -f "$sentinel" ] && [ ! -f "$gate_out" ] && contains "$err" "not gating"'

  rm -f "$sentinel" "$gate_out" "$read_receipt" "$read_history" "$read_refs"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel"); gate_env
  EXTRA_ENV[1]="RF1_READ_CMD=bash $stub_read_short"
  run_pinned moderate --chat
  check 'reads that are not one run’s own are refused by step 5 (exit 3) and never reach the gate' \
    '[ "$rc" = 3 ] && [ ! -f "$gate_out" ] && contains "$err" "not gating"'

  rm -f "$sentinel" "$gate_out" "$read_receipt" "$read_history" "$read_refs"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel"); gate_env
  EXTRA_ENV[1]="RF1_READ_CMD=bash $stub_read_false"
  run_pinned moderate --chat
  check 'a structurally valid but false read gates the route red (exit 3) and names the check' \
    '[ "$rc" = 3 ] && [ -f "$gate_out" ] && contains "$err" "refs_admitted_live"'

  rm -f "$sentinel" "$gate_out"
  EXTRA_ENV=("RF1_CHAT_CMD=bash $fail_drive"); gate_env
  run_pinned moderate --chat
  check 'a drive that fails is not gated: exit 7, no document, and the reason is named' \
    '[ "$rc" = 7 ] && [ ! -f "$gate_out" ] && contains "$err" "not gating"'

  rm -f "$gate_out"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel"); gate_env
  run_pinned --print-plan moderate --chat
  check 'the plan post-run step is the gate itself, over the read paths it will run on' \
    'contains "$out" "outcome-checks.py --receipt $read_receipt --history $read_history --refs $read_refs"'
  check 'the plan names step 5 as the committed read runner' \
    'contains "$out" "read-run.sh --apply"'
  check 'the plan names the gate inputs and the accepted vector it is NOT read from' \
    'contains "$out" "\"receipt\": \"$read_receipt\"" && contains "$out" "outcome-small1.json" && contains "$out" "\"gate\": \"the three own reads"'

  rm -f "$sentinel" "$gate_out" "$argv_log" "$read_receipt" "$read_history" "$read_refs"
  printf 'import os, sys\nopen(os.environ["RF1_STUB_ARGV_LOG"], "w").write(" ".join(sys.argv[1:]))\nraise SystemExit(3)\n' >"$stub_runner"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel" "RF1_OUTCOME_CHECKS=$stub_runner" "RF1_STUB_ARGV_LOG=$argv_log"); gate_env
  run_pinned moderate --chat
  check 'the gate is invoked with exactly the three read paths, and its exit code is the route’s' \
    '[ "$rc" = 3 ] && [ "$(cat "$argv_log" 2>/dev/null)" = "--receipt $read_receipt --history $read_history --refs $read_refs" ]'

  rm -f "$sentinel"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel" 'RF1_AGENT=PIN_AT_FREEZE_astrid-agent_release19main_head'); gate_env
  run_pinned moderate --chat
  check 'real mode with one un-re-pinned pin exits 2 and never runs the pinned command' \
    '[ "$rc" = 2 ] && [ ! -f "$sentinel" ] && contains "$err" "RF1_AGENT"'

  # A.4's stills: the route runs the committed stills runner for the before phase
  # immediately before the drive and for the after phase after the gate, and a
  # stills step that refuses stops the route with its own exit code.
  rm -f "$sentinel" "$stills_log" "$gate_out" "$read_receipt" "$read_history" "$read_refs" "$dir/err" "$dir/out"
  EXTRA_ENV=("RF1_CHAT_CMD=bash $drive_sh"); gate_env
  run_pinned moderate --chat
  check 'the route captures the pre-edit before stills, drives, then captures the after stills' \
    '[ "$rc" = 0 ] && [ "$(tr "\n" "|" <"$stills_log" 2>/dev/null)" = "--phase before --apply|drive|--phase after --apply|" ]'

  rm -f "$sentinel" "$stills_log" "$gate_out" "$read_receipt" "$read_history" "$read_refs"
  EXTRA_ENV=("RF1_CHAT_CMD=bash $drive_sh" "FAKE_STILLS_FAIL_PHASE=before"); gate_env
  run_pinned moderate --chat
  check 'a stills step that refuses before the drive stops the route with its exit code, and the drive never runs' \
    '[ "$rc" = 3 ] && [ "$(tr "\n" "|" <"$stills_log" 2>/dev/null)" = "--phase before --apply|" ] && contains "$err" "stills step exited 3"'

  rm -f "$sentinel" "$stills_log" "$gate_out" "$read_receipt" "$read_history" "$read_refs"
  EXTRA_ENV=("RF1_CHAT_CMD=bash $drive_sh" "FAKE_STILLS_FAIL_PHASE=after"); gate_env
  run_pinned moderate --chat
  check 'a stills step that refuses after the gate is the route’s own exit code (the after phase is the last step)' \
    '[ "$rc" = 3 ] && [ "$(tr "\n" "|" <"$stills_log" 2>/dev/null)" = "--phase before --apply|drive|--phase after --apply|" ] && contains "$err" "the after stills step exited 3"'

  rm -f "$sentinel" "$gate_out"
  EXTRA_ENV=("RF1_CHAT_CMD=: > $sentinel" "RF1_CAPTURE_RUNNER="); gate_env
  run_pinned --print-plan moderate --chat
  check 'the plan’s step 7 is the committed stills runner, not a blocking server' \
    'contains "$out" "capture-run.sh --phase after --apply" && ! contains "$out" "--serve"'
  check 'the plan names the pre-drive before phase and the stills document the runner writes' \
    'contains "$out" "capture-run.sh --phase before --apply" && contains "$out" "capture.json" && contains "$out" "\"row\": \"78/RF.1 A.4\""'

  rm -rf "$dir"
  if [ "$failed" -gt 0 ]; then
    printf 'acceptance-route selftest: FAIL — %s of %s assertions failed\n' "$failed" "$n"
    return 1
  fi
  printf 'acceptance-route selftest: OK\n'
  return 0
}

# --- argv --------------------------------------------------------------------

ACTION=run; ACTION_SET=0
MODE=chat; MODE_SET=0
FIXTURE=''

for arg in "$@"; do
  case "$arg" in
    --selftest|--print-plan)
      [ "$ACTION_SET" = 1 ] && die_usage "pick one of --selftest / --print-plan / --help"
      ACTION="${arg#--}"; ACTION_SET=1 ;;
    --help|-h)
      ACTION=help; ACTION_SET=1 ;;
    --chat|--sdk)
      MODE="${arg#--}"; MODE_SET=1 ;;
    moderate|heavy)
      [ -n "$FIXTURE" ] && die_usage "fixture given twice: '$FIXTURE' and '$arg'"
      FIXTURE="$arg" ;;
    -*)
      die_usage "unknown option '$arg' — valid values: --chat, --sdk, --print-plan, --selftest, --help" ;;
    *)
      die_usage "unknown fixture '$arg' — valid fixtures: moderate | heavy" ;;
  esac
done

if [ "$ACTION" = help ]; then usage; exit 0; fi
if [ "$ACTION" = selftest ]; then
  [ -n "$FIXTURE" ] && die_usage "--selftest takes no fixture (got '$FIXTURE')"
  [ "$MODE_SET" = 1 ] && die_usage "--selftest takes no --chat/--sdk"
  selftest
  exit $?
fi
[ -n "$FIXTURE" ] || die_usage "missing fixture — valid fixtures: moderate | heavy"

# shellcheck source=env.sh
. "$HERE/env.sh"
build_required
find_unpinned
emit_plan

if [ "${#UNPINNED[@]}" -gt 0 ]; then
  refuse_pins
  exit 2
fi

if [ "$ACTION" = print-plan ]; then
  printf 'acceptance-route: plan only (--print-plan) — nothing was run.\n' >&2
  exit 0
fi

run_route
exit $?
