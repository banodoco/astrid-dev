#!/usr/bin/env bash
# RF.1 — the ordered freeze-day entry point for run-sheet A (Plan 78 RF.1).
#
# The run-sheet header lists RF.1's five sub-checks (1)–(5) and Plan 78's row `R1.8`
# adds "heavy fixture first"; nothing committed ran those sub-checks in an order at
# all, so a freeze-day witness had to guess one — and the header's 1–5 reads as a
# running order that contradicts `R1.8`. This runner is the order, and only the
# order: it COMPOSES the committed runners by invoking them (it re-implements no
# step) and stops at the first non-zero exit, naming the failing step and that
# step's own exit code.
#
# THE COMMITTED ORDER, and why each step is where it is
#   1 preflight   bash rf1-harness/preflight.sh                 A.0 (pre-run)
#        offline harness integrity: parses every artifact, self-tests every runner,
#        prints every value the freeze day must re-pin. Runs nothing on the tuple.
#   2 install     bash rf1-harness/install.sh --dry-run, then --apply   A.0a
#        the pinned tuple, through astrid-app's committed Linux launcher.
#   3 pack-add    bash rf1-harness/pack-add.sh --apply           A.0b
#        the motion pack into the running stack, same Runtime pid.
#   4 heavy       bash rf1-harness/acceptance-route.sh heavy --chat   A.3
#        row R1.8: the heavy 136-clip fixture run comes FIRST.
#   5 moderate    bash rf1-harness/acceptance-route.sh moderate --chat A.1
#        the online outcome checks; that route itself runs run-sheet step 5's reads,
#        A.4's before/after stills (incl. the 11.0 s sample) and the 14-check gate,
#        so sub-check (4) is inside this step, not a step of its own.
#   6 negatives   bash rf1-harness/negatives-run.sh all          A.2
#        all four LE-4 negatives against the same stack.
#   7 chat        $RF1_CHAT_CMD <prompt>                         A.5
#        recorded `re-run when Codex returns` and never substituted with the SDK path.
#
#   RF.1's sub-check list maps onto these as (3) → step 4, (1) → step 5, (4) → inside
#   step 5, (2) → step 6, (5) → step 7. The one ordering rule in the records is
#   `R1.8`'s "heavy fixture first", so A.3 precedes A.1: the header's 1–5 numbering is
#   the sub-check *set*, not the running order, and this runner is that order's single
#   committed home.
#
# WHAT IT NEVER RUNS (printed by every mode that prints the plan, executed by none)
#   B.1–B.4  Plan 24 `R1.28` — Release 19 Qualification's installed-candidate browser
#            journey; command `TO BE PINNED AT FREEZE`. Another plan's rows.
#   C.1  D2  fresh-install motion pack — astrid-dev#1525; out of this run-sheet's scope.
#   They appear in the plan's `notRun` list and have no step command, and the
#   pre-flight refuses a step id it has no command for, so a run-sheet edit cannot
#   quietly execute one of them.
#
# WHAT IT NEVER TOUCHES
#   No product repo: nothing here edits astrid-app, astrid-agent or astrid-runtime, and
#   neither do the committed runners it composes. No network of its own, no tuple of its
#   own, no browser, no Runtime, no pack, no GPU. `--print-plan` and `--dry-run` invoke
#   nothing at all; `--selftest` is offline and `$0` CPU.
#
# Usage:
#   run-sheet.sh --apply        run the steps in order, stopping at the first non-zero exit
#   run-sheet.sh --print-plan   print the ordered plan (JSON) and run nothing
#   run-sheet.sh --dry-run      print the plan, then refuse (exit 2) naming the first
#                               un-re-pinned `PIN_AT_FREEZE…` value or missing runner
#   run-sheet.sh                as --dry-run — the default, so a half-re-pinned host
#                               fails loudly instead of sequencing the wrong tuple
#   run-sheet.sh --selftest     offline proof of this runner: every step stubbed, the
#                               order, the stop, the refusal and the printed-not-run
#                               rows proved, with a mutant per check
#   run-sheet.sh --help
#
# Exit codes: 0 every step green · 1 a step failed (its id and its own exit code are
# named on stderr) · 2 usage, or a `PIN_AT_FREEZE…` / missing-runner refusal.
#
# Refs: README.md §"Run-sheet row → artifact"; run-sheet A.0–A.5 and row `R1.8`.
set -uo pipefail
shopt -s nocasematch

HERE="$(cd "$(dirname "$0")" && pwd)"
SELF="$HERE/$(basename "$0")"
PROMPT="$HERE/prompt/le4-prompt.txt"
PY="${RF1_PYTHON:-python3}"
PIN_FILE="${RF1_RUN_SHEET_PINS:-$HERE/env.sh}"

# --- the composed runners ------------------------------------------------------
# Every one of these is committed code, and every one is read at call time (after the
# pin file is sourced), so a freeze host that re-points a runner inside env.sh is
# honoured. The path is overridable only so this runner's own --selftest can compose
# stubs instead — the same seam acceptance-route.sh uses for capture-run.sh through
# RF1_CAPTURE_RUNNER. None of them is a freeze-day pin: a pin is a value a runner
# needs, never the runner.
preflight_runner() { printf '%s' "${RF1_PREFLIGHT_RUNNER:-$HERE/preflight.sh}"; }
install_runner()   { printf '%s' "${RF1_INSTALL_RUNNER:-$HERE/install.sh}"; }
pack_add_runner()  { printf '%s' "${RF1_PACK_ADD_RUNNER:-$HERE/pack-add.sh}"; }
route_runner()     { printf '%s' "${RF1_ROUTE_RUNNER:-$HERE/acceptance-route.sh}"; }
negatives_runner() { printf '%s' "${RF1_NEGATIVES_RUNNER:-$HERE/negatives-run.sh}"; }
chat_runner()      { printf '%s' "${RF1_CHAT_CMD:-node $HERE/chat-driver.mjs}"; }

# The committed chat runner behind RF1_CHAT_CMD: the command's last word when it names a
# file (env.sh's default is `node $HERE/chat-driver.mjs`). A bare command name is the
# PATH's business, not this checker's, so it names nothing to stat.
chat_file() {
  local last
  last="$(chat_runner)"
  last="${last##* }"
  contains "$last" / && printf '%s' "$last"
  return 0
}

# --- the committed order -------------------------------------------------------
# One literal list, in running order: this runner's whole ordering statement, and the
# line its own --selftest mutates to prove the order can be got wrong.
STEPS=(preflight install pack-add heavy moderate negatives chat)

# --- the rows this run-sheet prints and never runs -----------------------------
# Another plan's rows (B) and a row outside this run-sheet's execution scope (C.1).
# They have a row, a command placeholder and why — and no step command, which the
# pre-flight enforces, so they cannot be run by a run-sheet edit.
NOT_RUN_ROWS=(B.1 B.2 B.3 B.4 C.1)

USAGE="$(cat <<'EOF'
run-sheet.sh — RF.1: the ordered freeze-day entry point for run-sheet A (Plan 78 RF.1)

Composes the committed runners; re-implements no step. Stops at the first non-zero exit
and names the failing step and that step's own exit code. Prints the rows this run-sheet
does not run (B.1–B.4, C.1) and never runs them.

Usage:
  run-sheet.sh --apply        run the steps in order (0 green · 1 a step failed · 2 refusal)
  run-sheet.sh --print-plan   print the ordered plan (JSON) and run nothing
  run-sheet.sh --dry-run      print the plan, then refuse (exit 2) naming the first
                              un-re-pinned PIN_AT_FREEZE… value or missing runner
  run-sheet.sh                as --dry-run — the default, so a half-re-pinned host fails
                              loudly instead of sequencing the wrong tuple
  run-sheet.sh --selftest     offline proof of this runner ($0 CPU, every step stubbed)
  run-sheet.sh --help

The committed order (row RF.1's (1)–(5) is the sub-check list; row R1.8 is the ordering
rule, and it puts the heavy fixture first):
  1 preflight  bash rf1-harness/preflight.sh                   A.0  (pre-run)
  2 install    bash rf1-harness/install.sh --dry-run, --apply  A.0a
  3 pack-add   bash rf1-harness/pack-add.sh --apply            A.0b
  4 heavy      bash rf1-harness/acceptance-route.sh heavy --chat     A.3  R1.8: FIRST
  5 moderate   bash rf1-harness/acceptance-route.sh moderate --chat  A.1  runs step 5's
               reads, A.4's before/after stills and the 14-check gate itself
  6 negatives  bash rf1-harness/negatives-run.sh all           A.2
  7 chat       $RF1_CHAT_CMD <prompt>                          A.5  `re-run when Codex returns`

Seams (this runner's own --selftest only; none is a freeze-day pin):
  RF1_PREFLIGHT_RUNNER RF1_INSTALL_RUNNER RF1_PACK_ADD_RUNNER RF1_ROUTE_RUNNER
  RF1_NEGATIVES_RUNNER RF1_CHAT_CMD RF1_RUN_SHEET_PINS

Exit codes: 0 every step green · 1 a step failed (its id and its own exit code are named
on stderr) · 2 usage, an un-re-pinned PIN_AT_FREEZE… value, or a missing runner.
EOF
)"

usage() { printf '%s\n' "$USAGE"; }
die_usage() { printf 'run-sheet: %s\n\n' "$*" >&2; usage >&2; return 2; }

# --- JSON ---------------------------------------------------------------------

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

# A JSON lexer over the whole document: one object, balanced {} and [], every string
# closed with no raw control character inside it, escapes honoured.
json_ok_file() { # json_ok_file <file>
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

# The harness convention (page-adapter.mjs / page-driver.mjs): a `PIN_AT_FREEZE…` or
# `TO_BE_PINNED…` value is un-re-pinned and must fail loudly, never be guessed.
is_placeholder() { case "${1-}" in *pin_at_freeze*|*to_be_pinned*) return 0;; *) return 1;; esac; }

# --- the steps -----------------------------------------------------------------
# One row per step: its run-sheet row, what it does, the exact command, the runner's own
# --selftest, the file that runner must be, and the values that runner refuses on. The
# pin list mirrors each runner's own refusal (install.sh's 40-hex tuple, pack-add.sh's
# refuse_unpinned, acceptance-route.sh's per-mode list, read-run.sh's reach, the four
# negatives' invocations) so a half-re-pinned host is refused before step 1 instead of at
# the step that needs it. The runners still refuse their own pins: this is a fail-fast,
# not a substitute. RF1_SDK_CMD is deliberately absent — the chat route never reads it
# (run-sheet A.5), so a pinned host that leaves the SDK invocation un-re-pinned still runs.
step_row() { case "$1" in
  preflight)      printf '%s' '78/RF.1 A.0 (pre-run)' ;;
  install)        printf '%s' '78/RF.1 A.0a' ;;
  pack-add)       printf '%s' '78/RF.1 A.0b' ;;
  heavy)          printf '%s' '78/RF.1 A.3' ;;
  moderate)       printf '%s' '78/RF.1 A.1' ;;
  negatives)      printf '%s' '78/RF.1 A.2' ;;
  chat)           printf '%s' '78/RF.1 A.5' ;;
  *)              return 1 ;;
esac; }

step_what() { case "$1" in
  preflight) printf '%s' 'offline harness integrity: parses every artifact, self-tests every runner, prints the pin list — runs nothing on the tuple' ;;
  install)   printf '%s' 'A.0a: --dry-run prints the sequence, then --apply drives astrid-app’s committed Linux launcher on the pinned tuple and compares the checkout’s install manifest with the pins' ;;
  pack-add)  printf '%s' 'A.0b: the motion pack add into the running stack, same Runtime pid (no restart)' ;;
  heavy)     printf '%s' 'A.3: the LE-4 prompt through the editor chat agent on the 136-clip heavy fixture, then the reads, the 11.0 s stills and the 14-check gate — row R1.8 runs this BEFORE the moderate fixture' ;;
  moderate)  printf '%s' 'A.1: the same prompt on the 40-clip moderate fixture; the route runs run-sheet step 5’s reads, A.4’s before/after stills (incl. the 11.0 s sample) and the 14-check gate itself' ;;
  negatives) printf '%s' 'A.2: all four LE-4 negatives (stale head, wrong or unadmitted revision, failed compile, failed commit after good admission) against the same stack' ;;
  chat)      printf '%s' 'A.5: the LE-4 prompt through the editor chat agent — recorded `re-run when Codex returns`, never substituted with the SDK/CLI path' ;;
  *)         return 1 ;;
esac; }

step_cmd() { case "$1" in
  preflight) printf 'bash %s' "$(preflight_runner)" ;;
  install)   printf 'bash %s --dry-run && bash %s --apply' "$(install_runner)" "$(install_runner)" ;;
  pack-add)  printf 'bash %s --apply' "$(pack_add_runner)" ;;
  heavy)     printf 'bash %s heavy --chat' "$(route_runner)" ;;
  moderate)  printf 'bash %s moderate --chat' "$(route_runner)" ;;
  negatives) printf 'bash %s all' "$(negatives_runner)" ;;
  chat)      printf '%s' "$(chat_runner)" ;;
  *)         return 1 ;;
esac; }

step_selftest() { case "$1" in
  preflight)      printf 'bash %s --quiet' "$(preflight_runner)" ;;
  install)        printf 'bash %s --selftest' "$(install_runner)" ;;
  pack-add)       printf 'bash %s --selftest' "$(pack_add_runner)" ;;
  heavy|moderate) printf 'bash %s --selftest' "$(route_runner)" ;;
  negatives)      printf 'bash %s --selftest' "$(negatives_runner)" ;;
  chat)           printf 'node %s --selftest' "$(chat_file)" ;;
  *)              return 1 ;;
esac; }

step_runner_file() { case "$1" in
  preflight)      preflight_runner ;;
  install)        install_runner ;;
  pack-add)       pack_add_runner ;;
  heavy|moderate) route_runner ;;
  negatives)      negatives_runner ;;
  chat)           chat_file ;;
  *)              return 1 ;;
esac; }

step_pins() { case "$1" in
  preflight) printf '%s\n' ;;
  install)   printf '%s\n' RF1_APP RF1_AGENT RF1_RUNTIME ;;
  pack-add)  printf '%s\n' RF1_STACK RF1_STACK_CMD RF1_PACKS_ROOT RF1_PACK_REPO \
                            RF1_PACK_COMMIT RF1_PACK_DIGEST RF1_PACK_NAME ;;
  heavy|moderate)
             printf '%s\n' RF1_APP RF1_AGENT RF1_RUNTIME RF1_RUN RF1_SMALL RF1_TIMELINE \
                            RF1_CDP_URL RF1_SEEK_JS RF1_EDITOR_URL RF1_READS_JS \
                            RF1_CHAT_CMD RF1_CHAT_COMPOSER_SELECTOR RF1_CHAT_SEND_SELECTOR ;;
  negatives) printf '%s\n' RF1_RUN RF1_READ_CMD RF1_READS_JS RF1_NEG_STALE_HEAD_CMD \
                            RF1_NEG_UNADMITTED_REVISION_CMD RF1_NEG_FAILED_COMPILE_CMD \
                            RF1_NEG_FAILED_COMMIT_CMD ;;
  chat)      printf '%s\n' RF1_CHAT_CMD RF1_CHAT_COMPOSER_SELECTOR RF1_CHAT_SEND_SELECTOR \
                            RF1_CDP_URL RF1_EDITOR_URL ;;
  *)         return 1 ;;
esac; }

step_pos() { # step_pos <step> -> 1-based position in the committed order
  local i
  for i in "${!STEPS[@]}"; do
    [ "${STEPS[$i]}" = "$1" ] && { printf '%s' "$((i + 1))"; return 0; }
  done
  return 1
}

not_run_row() { case "$1" in
  B.1|B.2|B.3|B.4) printf '24/R1.28 %s' "$1" ;;
  C.1)              printf '%s' '24/R1.28 C.1 (D2)' ;;
  *)                return 1 ;;
esac; }

not_run_cmd() { case "$1" in
  B.1|B.2|B.3|B.4) printf '%s' 'TO BE PINNED AT FREEZE' ;;
  C.1)              printf '%s' 'not run here — tracked at astrid-dev#1525' ;;
  *)                return 1 ;;
esac; }

not_run_why() { case "$1" in
  B.*) printf '%s' 'Release 19 Qualification — the R19 qualifier’s installed-candidate browser journey (Plan 24 R1.28), not this run-sheet’s' ;;
  C.1) printf '%s' 'D2 fresh-install motion pack — outside this run-sheet’s execution scope' ;;
  *)   return 1 ;;
esac; }

# The un-re-pinned values these steps need, in step order and without repeats — the same
# set the pre-flight refuses on, printed so a witness sees what is left to re-pin.
unpinned_json() {
  local id name out=''
  for id in "${STEPS[@]}"; do
    while read -r name; do
      [ -n "$name" ] || continue
      is_placeholder "${!name-}" || continue
      contains "$out" "\"$name\"" && continue
      [ -n "$out" ] && out="$out, "
      out="$out\"$name\""
    done < <(step_pins "$id")
  done
  printf '[%s]' "$out"
}

# --- the plan ------------------------------------------------------------------

emit_plan() {
  local id i shown
  printf '{\n'
  printf '  "runner": "rf1-harness/run-sheet.sh",\n'
  printf '  "rows": ["78/RF.1 A.0", "78/RF.1 A.1", "78/RF.1 A.2", "78/RF.1 A.3", "78/RF.1 A.4", "78/RF.1 A.5"],\n'
  printf '  "entryPoint": "%s",\n' "$(json_str 'the ordered RF.1 freeze-day entry point: every A.0–A.5 sub-check, in one committed order, stopping at the first non-zero exit')"
  printf '  "order": %s,\n' "$(json_array "${STEPS[@]}")"
  printf '  "stopsAtFirstFailure": true,\n'
  printf '  "whyThisOrder": "%s",\n' "$(json_str 'RF.1’s (1)–(5) is the sub-check list; row R1.8 is the ordering rule and requires the heavy fixture run before the moderate one, so A.3 runs before A.1. (3)→step 4, (1)→step 5, (4)→inside step 5 (A.4’s stills), (2)→step 6, (5)→step 7.')"
  printf '  "steps": [\n'
  for i in "${!STEPS[@]}"; do
    id="${STEPS[$i]}"
    shown="$(step_cmd "$id")"
    # The chat step takes the prompt as its own argv: the plan shows it, the run passes it.
    [ "$id" = chat ] && shown="$shown $PROMPT"
    [ "$i" -gt 0 ] && printf ',\n'
    printf '    {"id": "%s", "row": "%s", "what": "%s", "cmd": "%s", "selftest": "%s"}' \
      "$id" "$(json_str "$(step_row "$id")")" "$(json_str "$(step_what "$id")")" \
      "$(json_str "$shown")" "$(json_str "$(step_selftest "$id")")"
  done
  printf '\n  ],\n'
  printf '  "notRun": [\n'
  for i in "${!NOT_RUN_ROWS[@]}"; do
    id="${NOT_RUN_ROWS[$i]}"
    [ "$i" -gt 0 ] && printf ',\n'
    printf '    {"id": "%s", "row": "%s", "cmd": "%s", "why": "%s"}' \
      "$id" "$(json_str "$(not_run_row "$id")")" "$(json_str "$(not_run_cmd "$id")")" \
      "$(json_str "$(not_run_why "$id")")"
  done
  printf '\n  ],\n'
  printf '  "pins": {"file": "%s", "unrePinned": %s}\n' "$(json_str "$PIN_FILE")" "$(unpinned_json)"
  printf '}\n'
}

print_out_of_scope() {
  local id
  printf 'run-sheet: printed, never run — these rows are not this run-sheet’s to execute:\n' >&2
  for id in "${NOT_RUN_ROWS[@]}"; do
    printf '  %-4s %-16s %s\n' "$id" "$(not_run_row "$id")" "$(not_run_cmd "$id")" >&2
  done
}

# --- the pin file --------------------------------------------------------------

# The pin file is where the freeze host re-pins; without it nothing can be refused by
# name, so every mode that could run a step requires it and reads it at call time.
load_pins() {
  if [ ! -f "$PIN_FILE" ]; then
    printf 'run-sheet: refusing — the pin file is not at %s; without it the sequencer cannot name what the freeze host has not re-pinned.\n' "$PIN_FILE" >&2
    printf '  fix: re-pin rf1-harness/env.sh on the freeze-day host (or point RF1_RUN_SHEET_PINS at it), then re-run.\n' >&2
    return 2
  fi
  # shellcheck source=env.sh
  . "$PIN_FILE"
  return 0
}

# --- the pre-flight ------------------------------------------------------------
# Runs before step 1, so a half-re-pinned host spends nothing. It refuses exit 2 naming
# the FIRST problem, and it is also what makes "B.1–B.4 and C.1 are printed but never
# run" an enforced fact rather than a comment: a step id with no committed command is
# refused here, never dispatched.
check_before_run() {
  local id name value f
  for id in "${STEPS[@]}"; do
    if [ -z "$(step_cmd "$id")" ]; then
      printf 'run-sheet: refusing — "%s" is in the order but has no committed command (the rows this run-sheet prints and never runs — B.1–B.4, C.1 — are exactly the ones with none).\n' "$id" >&2
      return 2
    fi
    f="$(step_runner_file "$id")"
    if [ -n "$f" ] && contains "$f" / && [ ! -f "$f" ]; then
      printf 'run-sheet: refusing — step %s (row %s) needs its runner at %s, which is not there.\n' \
        "$id" "$(step_row "$id")" "$f" >&2
      return 2
    fi
    while read -r name; do
      [ -n "$name" ] || continue
      value="${!name-}"
      is_placeholder "$value" || continue
      printf 'run-sheet: refusing — step %s/%s %s (row %s) needs %s, which is still PIN AT FREEZE:\n' \
        "$(step_pos "$id")" "${#STEPS[@]}" "$id" "$(step_row "$id")" "$name" >&2
      printf '  %s = %s\n' "$name" "$value" >&2
      printf '  source: %s — re-pin it on the freeze-day host (run-sheet §"Pinned R19 tuple")\n' "$PIN_FILE" >&2
      printf '  fix:    re-pin the values above in rf1-harness/env.sh, then re-run `run-sheet.sh --dry-run`.\n' >&2
      return 2
    done < <(step_pins "$id")
  done
  return 0
}

# --- the run -------------------------------------------------------------------

# One step. The chat step takes the prompt as its own argv (the run-sheet's chat route);
# every other step is the committed runner with the argv the plan printed.
run_step() {
  local id="$1" cmd
  cmd="$(step_cmd "$id")"
  case "$id" in
    chat) RF1_PROMPT="$PROMPT" sh -c "$cmd \"\$@\"" rf1-run-sheet "$PROMPT" ;;
    *)    sh -c "$cmd" ;;
  esac
}

run_steps() {
  local i id cmd rc total="${#STEPS[@]}"
  for i in "${!STEPS[@]}"; do
    id="${STEPS[$i]}"
    cmd="$(step_cmd "$id")"
    printf 'run-sheet: step %s/%s %s — row %s\n' "$((i + 1))" "$total" "$id" "$(step_row "$id")" >&2
    printf '  %s\n' "$cmd" >&2
    run_step "$id"
    rc=$?
    if [ "$rc" -ne 0 ]; then
      printf 'run-sheet: step %s (%s/%s, row %s) exited %s — stopping; the steps after it were not run.\n' \
        "$id" "$((i + 1))" "$total" "$(step_row "$id")" "$rc" >&2
      return "$rc"
    fi
  done
  printf 'run-sheet: OK — %s steps green, in order: %s\n' "$total" "${STEPS[*]}" >&2
  printf 'run-sheet: the out-of-scope rows were printed, not run.\n' >&2
  return 0
}

# --- selftest ------------------------------------------------------------------

# Offline, `$0` CPU. Every step is stubbed (through the seams above), so this runner is
# exercised the way the freeze-day witness runs it — as a real child process — and
# nothing touches a tuple: no install, no Runtime, no editor, no browser, no pack, no
# network, no GPU.
#
# The assertions cover the whole contract: the committed order (heavy before moderate,
# row R1.8), the stop at the first failure with the failing step and its own exit code
# named, the un-re-pinned / missing-runner refusal that runs nothing, the out-of-scope
# rows printed and never executed, and all-green ⇒ 0. Each is then proved able to FAIL by
# a mutant copy of this runner with one line changed.
selftest() {
  local dir n=0 failed=0 rc=0 out='' err='' log m s
  dir="$(mktemp -d)"
  log="$dir/log"
  : >"$log"

  # --- the stubs ---------------------------------------------------------------
  # One stub per composed runner: it records its own name and argv, in the order the
  # sequencer invoked it, and can be made to fail by name (FAKE_STEP_FAIL, FAKE_STEP_RC).
  mkdir -p "$dir/bin"
  cat >"$dir/bin/step.sh" <<'STUB'
#!/usr/bin/env bash
name="$(basename "$0" .sh)"
printf '%s|%s\n' "$name" "$*" >>"$RF1_SELFTEST_LOG"
[ "${FAKE_STEP_FAIL:-}" = "$name" ] && exit "${FAKE_STEP_RC:-7}"
exit 0
STUB
  for s in preflight install pack-add acceptance-route negatives-run chat; do
    cp "$dir/bin/step.sh" "$dir/bin/$s.sh"
  done

  local -a SEAM_ENV=(
    "RF1_PREFLIGHT_RUNNER=$dir/bin/preflight.sh"
    "RF1_INSTALL_RUNNER=$dir/bin/install.sh"
    "RF1_PACK_ADD_RUNNER=$dir/bin/pack-add.sh"
    "RF1_ROUTE_RUNNER=$dir/bin/acceptance-route.sh"
    "RF1_NEGATIVES_RUNNER=$dir/bin/negatives-run.sh"
    "RF1_CHAT_CMD=bash $dir/bin/chat.sh"
    "RF1_SELFTEST_LOG=$log"
  )
  # A re-pinned host. RF1_SDK_CMD is deliberately NOT here: the chat route does not read
  # it, and a run must stay green while that pin is still a placeholder (run-sheet A.5).
  local -a PINNED_ENV=(
    'RF1_APP=1111111111111111111111111111111111111111'
    'RF1_AGENT=2222222222222222222222222222222222222222'
    'RF1_RUNTIME=3333333333333333333333333333333333333333'
    'RF1_CDP_URL=http://127.0.0.1:9222'
    'RF1_SEEK_JS=globalThis.__rf1Seek(__RF1_T__)'
    'RF1_EDITOR_URL=https://127.0.0.1:864/editor?project=le4-small1'
    'RF1_READS_JS=globalThis.__rf1Reads()'
    'RF1_NEG_STALE_HEAD_CMD=/bin/false'
    'RF1_NEG_UNADMITTED_REVISION_CMD=/bin/false'
    'RF1_NEG_FAILED_COMPILE_CMD=/bin/false'
    'RF1_NEG_FAILED_COMMIT_CMD=/bin/false'
  )
  local -a EXTRA_ENV=()

  # The recorded order, as the invocations the stubs must see: install's dry run before
  # its apply, and the heavy fixture before the moderate one (row R1.8).
  printf '%s\n' \
    'preflight|' \
    'install|--dry-run' \
    'install|--apply' \
    'pack-add|--apply' \
    'acceptance-route|heavy --chat' \
    'acceptance-route|moderate --chat' \
    'negatives-run|all' \
    "chat|$PROMPT" >"$dir/expect-all"
  printf '%s\n' \
    'preflight|' \
    'install|--dry-run' \
    'install|--apply' \
    'pack-add|--apply' >"$dir/expect-up-to-pack-add"
  printf '%s\n' \
    'preflight|' \
    'install|--dry-run' \
    'install|--apply' \
    'pack-add|--apply' \
    'acceptance-route|heavy --chat' >"$dir/expect-up-to-heavy"

  # --- helpers ------------------------------------------------------------------
  check() { # check <what> <condition, evaluated here>
    n=$((n + 1))
    if eval "$2"; then printf 'ok    %s\n' "$1"
    else printf 'FAIL  %s\n' "$1"; failed=$((failed + 1)); fi
  }
  # run_seq <binary> <args…> — a re-pinned host, every step stubbed, plus ${EXTRA_ENV[@]}
  run_seq() {
    : >"$log"
    env "${PINNED_ENV[@]}" "${SEAM_ENV[@]}" ${EXTRA_ENV[@]+"${EXTRA_ENV[@]}"} \
      bash "$@" >"$dir/out" 2>"$dir/err"
    rc=$?
    out="$(cat "$dir/out")"; err="$(cat "$dir/err")"
  }
  # run_committed <binary> <args…> — the committed host: env.sh's own PIN_AT_FREEZE… defaults
  run_committed() {
    : >"$log"
    env RF1_APP= RF1_AGENT= RF1_RUNTIME= RF1_CDP_URL= RF1_SEEK_JS= RF1_EDITOR_URL= \
        RF1_READS_JS= RF1_NEG_STALE_HEAD_CMD= RF1_NEG_UNADMITTED_REVISION_CMD= \
        RF1_NEG_FAILED_COMPILE_CMD= RF1_NEG_FAILED_COMMIT_CMD= \
        "${SEAM_ENV[@]}" ${EXTRA_ENV[@]+"${EXTRA_ENV[@]}"} \
      bash "$@" >"$dir/out" 2>"$dir/err"
    rc=$?
    out="$(cat "$dir/out")"; err="$(cat "$dir/err")"
  }
  ran_nothing() { [ ! -s "$log" ]; }
  seq_is() { cmp -s "$1" "$log"; }
  plan_order() { "$PY" -c 'import json,sys; print(" ".join(json.load(open(sys.argv[1]))["order"]))' "$1"; }
  order_pos() { "$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["order"].index(sys.argv[2]))' "$1" "$2"; }
  order_ok() { [ "$(order_pos "$1" heavy)" -lt "$(order_pos "$1" moderate)" ]; }
  plan_steps_ok() {
    "$PY" - "$1" <<'PYEOF'
import json, sys
d = json.load(open(sys.argv[1]))
assert [s["id"] for s in d["steps"]] == ["preflight", "install", "pack-add", "heavy",
                                         "moderate", "negatives", "chat"], d["steps"]
for step in d["steps"]:
    assert step["row"] and step["what"] and step["cmd"] and step["selftest"], step
assert d["steps"][-1]["selftest"].endswith("--selftest"), d["steps"][-1]
PYEOF
  }
  plan_notrun_ok() {
    "$PY" - "$1" <<'PYEOF'
import json, sys
d = json.load(open(sys.argv[1]))
rows = d["notRun"]
assert [r["id"] for r in rows] == ["B.1", "B.2", "B.3", "B.4", "C.1"], rows
for row in rows:
    assert row["row"] and row["why"], row
    if row["id"] == "C.1":
        assert "1525" in row["cmd"], row
    else:
        assert row["cmd"] == "TO BE PINNED AT FREEZE", row
PYEOF
  }
  plan_pins_ok() {
    "$PY" - "$1" <<'PYEOF'
import json, sys
un = json.load(open(sys.argv[1]))["pins"]["unrePinned"]
assert un, un
assert un[0] == "RF1_APP", un
assert "RF1_SDK_CMD" not in un, un          # the chat route does not read the SDK pin
assert "RF1_PACK_PID_START" not in un, un   # nor the pack-host pause — not a step here
PYEOF
  }
  # mutant <name> <sed-expression> -> prints the mutated copy of this runner. It carries
  # the pin file and the prompt, so the copy is a working runner with one line changed.
  mutant() {
    local name="$1" expr="$2" mdir="$dir/mutants/$1"
    mkdir -p "$mdir/prompt"
    cp "$SELF" "$mdir/run-sheet.sh"
    cp "$PIN_FILE" "$mdir/env.sh"
    cp "$PROMPT" "$mdir/prompt/le4-prompt.txt" 2>/dev/null || :
    sed -i "$expr" "$mdir/run-sheet.sh"
    printf '%s' "$mdir/run-sheet.sh"
  }

  # --- the surface ---------------------------------------------------------------
  bash "$SELF" --help >"$dir/out" 2>&1
  rc=$?
  check '--help exits 0 and prints the usage' '[ "$rc" = 0 ] && grep -q "Usage:" "$dir/out"'
  bash "$SELF" --nope >/dev/null 2>&1
  rc=$?
  check 'an unknown flag exits 2' '[ "$rc" = 2 ]'
  bash "$SELF" --dry-run --apply >/dev/null 2>&1
  rc=$?
  check 'two modes exit 2' '[ "$rc" = 2 ]'

  # --- the plan, on the committed host -------------------------------------------
  run_committed "$SELF" --print-plan
  check '--print-plan exits 0 (it runs nothing and refuses nothing)' '[ "$rc" = 0 ]'
  check '--print-plan prints one JSON object' 'json_ok_file "$dir/out"'
  check 'the plan prints the committed order of the 7 steps' \
    '[ "$(plan_order "$dir/out")" = "preflight install pack-add heavy moderate negatives chat" ]'
  check 'the plan runs the heavy fixture before the moderate one (row R1.8)' 'order_ok "$dir/out"'
  check 'the plan names every step: its run-sheet row, what it does, the exact argv and its runner’s --selftest' \
    'plan_steps_ok "$dir/out"'
  check 'the plan prints the out-of-scope rows — B.1–B.4 (TO BE PINNED AT FREEZE) and C.1 (#1525) — and no others' \
    'plan_notrun_ok "$dir/out"'
  # Un-stubbed, so the plan shows the committed runner paths rather than the stubs.
  env -u RF1_CHAT_CMD bash "$SELF" --print-plan >"$dir/plan-committed.json" 2>"$dir/err"
  rc=$?
  check 'the committed plan names the committed chat runner’s own --selftest, and never the SDK pin' \
    '[ "$rc" = 0 ] && grep -q "chat-driver.mjs --selftest" "$dir/plan-committed.json" && ! grep -q "RF1_SDK_CMD" "$dir/plan-committed.json"'
  check 'the plan’s un-re-pinned list starts with RF1_APP and never names a pin no step reads (RF1_SDK_CMD)' \
    'plan_pins_ok "$dir/out"'
  check '--print-plan ran nothing' 'ran_nothing'

  # --- the refusal, on the committed host ----------------------------------------
  run_committed "$SELF" --dry-run
  check '--dry-run on a half-re-pinned host exits 2 naming the first un-re-pinned value' \
    '[ "$rc" = 2 ] && grep -q "RF1_APP" "$dir/err"'
  check 'the refusal names the pin, its value and where to re-pin it' \
    'grep -q "RF1_APP = PIN_AT_FREEZE" "$dir/err" && grep -q "env.sh" "$dir/err"'
  check '--dry-run ran nothing' 'ran_nothing'
  run_committed "$SELF"
  check 'no mode flag behaves as --dry-run: exit 2, nothing run' '[ "$rc" = 2 ] && ran_nothing'
  run_committed "$SELF" --apply
  check '--apply refuses the same way on a half-re-pinned host, and runs nothing' \
    '[ "$rc" = 2 ] && ran_nothing'
  EXTRA_ENV=("RF1_NEGATIVES_RUNNER=$dir/bin/gone.sh")
  run_seq "$SELF" --apply
  check 'a missing runner refuses exit 2 naming the path, before any step runs' \
    '[ "$rc" = 2 ] && grep -q "gone.sh" "$dir/err" && ran_nothing'
  EXTRA_ENV=("RF1_RUN_SHEET_PINS=$dir/no-such-env.sh")
  run_seq "$SELF" --apply
  check 'a missing pin file refuses exit 2 naming it, before any step runs' \
    '[ "$rc" = 2 ] && grep -q "no-such-env.sh" "$dir/err" && ran_nothing'
  EXTRA_ENV=()

  # --- the run, on a re-pinned host ----------------------------------------------
  run_seq "$SELF" --apply
  check 'all green: exit 0' '[ "$rc" = 0 ]'
  check 'all green: the invocations are exactly the recorded order — install --dry-run before --apply, heavy (R1.8) before moderate' \
    'seq_is "$dir/expect-all"'
  check '--apply prints the out-of-scope rows and executes no B./C. row' \
    'grep -q "printed, never run" "$dir/err" && grep -q "astrid-dev#1525" "$dir/err" && ! grep -Eq "^(B|C)\." "$log"'

  EXTRA_ENV=("FAKE_STEP_FAIL=acceptance-route")
  run_seq "$SELF" --apply
  check 'a step that fails stops the run: the steps after the failing one are not executed' \
    'seq_is "$dir/expect-up-to-heavy" && ! grep -q moderate "$log"'
  check 'a step that fails exits with that step’s own exit code' '[ "$rc" = 7 ]'
  check 'the failure names the failing step, its position and its run-sheet row' \
    'grep -q "step heavy (4/7, row 78/RF.1 A.3) exited 7" "$dir/err"'
  EXTRA_ENV=("FAKE_STEP_FAIL=preflight")
  run_seq "$SELF" --apply
  check 'a step that fails first refuses nothing and runs nothing after it' \
    '[ "$rc" = 7 ] && [ "$(tr -d "\n" <"$log")" = "preflight|" ]'
  EXTRA_ENV=("FAKE_STEP_FAIL=chat")
  run_seq "$SELF" --apply
  check 'a step that fails last exits with its own code, with the six before it run' \
    '[ "$rc" = 7 ] && seq_is "$dir/expect-all" && grep -q "step chat (7/7" "$dir/err"'
  EXTRA_ENV=()

  # --- the mutations: each check proved able to fail ------------------------------
  # A mutant is a copy of this runner with one line changed, run through the same stubs.
  # The check named in each assertion must come back FALSE on the mutant — so the fact it
  # asserts is one that can be got wrong, not one that cannot fail.
  m="$(mutant order 's|^STEPS=.*|STEPS=(preflight install pack-add moderate heavy negatives chat)|')"
  rm -f "$dir/m-order.json"
  run_seq "$m" --print-plan
  cp "$dir/out" "$dir/m-order.json" 2>/dev/null || :
  check 'the R1.8 ordering check can fail: a copy with heavy and moderate swapped is not heavy-before-moderate' \
    '[ "$rc" = 0 ] && ! order_ok "$dir/m-order.json"'
  m="$(mutant stop 's|\[ "\$rc" -ne 0 \]|[ "$rc" -eq 0 ]|')"
  run_seq "$m" --apply
  check 'the recorded-order check can fail: with the step-failure test inverted only the first step runs' \
    '[ "$rc" = 0 ] && ! seq_is "$dir/expect-all"'
  m="$(mutant refuse 's@^ *check_before_run || return 2@      : # mutant: the pre-flight is disabled@')"
  run_committed "$m" --dry-run
  check 'the un-re-pinned refusal can fail: with the pre-flight disabled a half-re-pinned host is not refused' \
    '[ "$rc" != 2 ]'
  m="$(mutant notrun 's|^NOT_RUN_ROWS=.*|NOT_RUN_ROWS=()|')"
  run_seq "$m" --print-plan
  check 'the printed-not-run check can fail: emptying the out-of-scope rows leaves the plan without them' \
    '[ "$rc" = 0 ] && ! plan_notrun_ok "$dir/out" 2>/dev/null'
  m="$(mutant exitcode 's|^      return "\$rc"|      return 0|')"
  EXTRA_ENV=("FAKE_STEP_FAIL=acceptance-route")
  run_seq "$m" --apply
  EXTRA_ENV=()
  check 'the exit-code check can fail: swallowing the step’s own code makes a failed run exit 0' \
    '[ "$rc" != 7 ]'
  m="$(mutant order-with-out-of-scope 's|^STEPS=.*|STEPS=(preflight install pack-add B.1 heavy moderate negatives chat)|')"
  run_seq "$m" --apply
  check 'a row with no committed command in the order is refused (exit 2, naming it) before any step runs' \
    '[ "$rc" = 2 ] && grep -q "B.1" "$dir/err" && ran_nothing'

  rm -rf "$dir"
  printf 'run-sheet selftest: %s assertions, %s bad\n' "$n" "$failed"
  [ "$failed" -eq 0 ] || return 1
  printf 'run-sheet selftest: OK\n'
  return 0
}

# --- argv ----------------------------------------------------------------------

main() {
  local mode='' set=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --print-plan|--dry-run|--apply|--selftest)
        if [ "$set" = 1 ]; then die_usage "pick one mode — --print-plan, --dry-run, --apply or --selftest"; return 2; fi
        case "$1" in
          --print-plan) mode=print-plan ;;
          --dry-run)    mode=dry ;;
          --apply)      mode=apply ;;
          --selftest)   mode=selftest ;;
        esac
        set=1 ;;
      -h|--help) usage; return 0 ;;
      *) die_usage "unknown argument '$1'"; return 2 ;;
    esac
    shift
  done

  case "$mode" in
    selftest)
      selftest
      return $? ;;
    print-plan)
      load_pins || return 2
      emit_plan
      printf 'run-sheet: plan only (--print-plan) — nothing was run and nothing was checked.\n' >&2
      return 0 ;;
    dry|'')
      load_pins || return 2
      emit_plan
      check_before_run || return 2
      print_out_of_scope
      printf 'run-sheet: dry run — nothing was executed; re-pin and re-run with --apply.\n' >&2
      return 0 ;;
    apply)
      load_pins || return 2
      emit_plan
      check_before_run || return 2
      print_out_of_scope
      run_steps
      return $? ;;
  esac
}

main "$@"
