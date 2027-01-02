#!/usr/bin/env bash
# RF.1 harness preflight — offline, `$0` CPU self-check of the A.0–A.5 artifacts.
#
# Runs nothing on a tuple: no install, no Runtime, no editor, no pack, no
# capture, no commit, no network. It proves the harness is intact and prints
# every value the freeze day must re-pin, so a broken artifact is found before a
# proof run starts rather than halfway through one.
#
# Run it: (a) now, on any host, to check the committed harness, and (b) again on
# the freeze-day host after re-pinning `env.sh`, before run-sheet step A.0a.
#
# Usage: preflight.sh [--quiet]
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
QUIET=0
[ "${1:-}" = "--quiet" ] && QUIET=1

FAILED=0
PASSED=0
note() { [ "$QUIET" = 1 ] || printf '%s\n' "$*"; }
ok()   { PASSED=$((PASSED + 1)); [ "$QUIET" = 1 ] || printf 'ok    %s\n' "$*"; }
bad()  { printf 'FAIL  %s\n' "$*"; FAILED=$((FAILED + 1)); }
have() { command -v "$1" >/dev/null 2>&1; }

# Every self-test below is bounded: a runner that never returns must turn its own
# check red, not stall A.0 — and the freeze-day A sequence behind it — forever.
# 300 s is ~4x the slowest runner observed on this host; a runner that hits it is
# named with `timeout`'s 124, and preflight then exits 1.
SELFTEST_TIMEOUT_S="${RF1_SELFTEST_TIMEOUT_S:-300}"
bounded() { if have timeout; then timeout "$SELFTEST_TIMEOUT_S" "$@"; else "$@"; fi; }

note "RF.1 harness preflight — $HERE"
note

# --- 1. shell artifacts parse (env.sh is sourced by the rest, so check it first) ---
for s in env.sh install.sh window.sh acceptance-route.sh pack-add.sh read-run.sh negatives-run.sh capture-run.sh run-sheet.sh preflight.sh; do
  if bash -n "$HERE/$s" 2>/dev/null; then ok "bash -n $s"; else bad "bash -n $s"; fi
done

# --- 2. page controller parses and self-tests ---
# --selftest runs the controller on an ephemeral 127.0.0.1 port with a stub page
# (stills go to a temp dir): loopback only, no browser, no tuple, nothing captured.
if have node; then
  if node --check "$HERE/capture-controller.mjs" 2>/dev/null; then ok "node --check capture-controller.mjs"; else bad "node --check capture-controller.mjs"; fi
  st="$(bounded node "$HERE/capture-controller.mjs" --selftest 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$st" | grep -q '^capture-controller selftest: OK$'; then
    ok "capture-controller --selftest: $(printf '%s' "$st" | grep -c '^ok    ') assertions"
  else
    bad "capture-controller --selftest"; printf '%s\n' "$st" | tail -5
  fi
  if node --check "$HERE/page-adapter.mjs" 2>/dev/null; then ok "node --check page-adapter.mjs"; else bad "node --check page-adapter.mjs"; fi
  at="$(bounded node "$HERE/page-adapter.mjs" --selftest 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$at" | grep -q '^page-adapter selftest: OK$'; then
    ok "page-adapter --selftest: $(printf '%s' "$at" | grep -c '^ok    ') assertions"
  else
    bad "page-adapter --selftest"; printf '%s\n' "$at" | tail -5
  fi
  if node --check "$HERE/page-driver.mjs" 2>/dev/null; then ok "node --check page-driver.mjs"; else bad "node --check page-driver.mjs"; fi
  dt="$(bounded node "$HERE/page-driver.mjs" --selftest 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$dt" | grep -q '^page-driver selftest: OK$'; then
    ok "page-driver --selftest: $(printf '%s' "$dt" | grep -c '^ok    ') assertions"
  else
    bad "page-driver --selftest"; printf '%s\n' "$dt" | tail -5
  fi
  # The chat runner (RF1_CHAT_CMD) drives the editor chat composer over CDP. Its
  # selftest runs it as a child process against its own offline stub endpoint --
  # loopback only, no browser, no agent, no Runtime -- and covers the refusals:
  # un-re-pinned pins, no/ambiguous composer, a disabled Send, an agent that never
  # settles, and a chat that stops without a new turn.
  if node --check "$HERE/chat-driver.mjs" 2>/dev/null; then ok "node --check chat-driver.mjs"; else bad "node --check chat-driver.mjs"; fi
  cht="$(bounded node "$HERE/chat-driver.mjs" --selftest 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$cht" | grep -q '^chat-driver selftest: OK$'; then
    ok "chat-driver --selftest: $(printf '%s' "$cht" | grep -c '^ok    ') assertions (RF1_CHAT_CMD path)"
  else
    bad "chat-driver --selftest"; printf '%s\n' "$cht" | tail -5
  fi
  # The controller drives its page adapter as a command, once per call. This is
  # the only check that executes that path -- with the adapter's offline --stub
  # standing in for the freeze-day command -- so a mismatch between the two is
  # found here and not halfway through A.4.
  ct="$(bounded node "$HERE/capture-controller.mjs" --selftest --page-cmd "node $HERE/page-adapter.mjs --stub" 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$ct" | grep -q '^capture-controller selftest: OK$'; then
    ok "capture-controller <-> page-adapter contract: $(printf '%s' "$ct" | grep -c '^ok    ') assertions (RF1_PAGE_CMD path)"
  else
    bad "capture-controller <-> page-adapter contract"; printf '%s\n' "$ct" | tail -5
  fi
  # The A.4 stills runner is the command the row's own observable needed: it
  # starts the committed controller, issues the capture request itself, stops it
  # and checks this run's own stills. Its --selftest runs the whole capture
  # offline against the committed adapter's --stub page (loopback only, no
  # browser, no tuple) and proves every check able to fail: a dropped 11.0 s
  # sample, a 0-byte PNG, a stale/foreign still, two different pages, a port the
  # controller cannot serve, and an unset or un-re-pinned value.
  cr="$(bounded bash "$HERE/capture-run.sh" --selftest 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$cr" | grep -q '^capture-run selftest: OK$'; then
    ok "capture-run --selftest: $(printf '%s' "$cr" | grep -c '^ok    ') assertions (A.4 stills)"
  else
    bad "capture-run --selftest"; printf '%s\n' "$cr" | tail -5
  fi
  # The adapter's real mode imports the committed driver and drives the open page
  # over CDP. This starts the driver's offline stub CDP endpoint (loopback only,
  # no browser) and runs the committed adapter THROUGH the committed driver
  # against it, so RF1_PAGE_CMD -> page-adapter -> page-driver is exercised here
  # rather than first on the freeze tuple.
  STUBDIR="$(mktemp -d)"
  node "$HERE/page-driver.mjs" --stub-server --port 0 --port-file "$STUBDIR/port" >/dev/null 2>&1 &
  STUB=$!
  for _ in $(seq 1 100); do [ -s "$STUBDIR/port" ] && break; sleep 0.1; done
  if [ -s "$STUBDIR/port" ]; then
    STUBURL="http://127.0.0.1:$(cat "$STUBDIR/port")"
    m1="$(RF1_CDP_URL="$STUBURL" RF1_EDITOR_URL= RF1_SEEK_JS='globalThis.__rf1Seek(__RF1_T__)' node "$HERE/page-adapter.mjs" marker --driver "$HERE/page-driver.mjs" 2>&1)"
    m2="$(RF1_CDP_URL="$STUBURL" RF1_EDITOR_URL= RF1_SEEK_JS='globalThis.__rf1Seek(__RF1_T__)' node "$HERE/page-adapter.mjs" marker --driver "$HERE/page-driver.mjs" 2>&1)"
    s1="$(RF1_CDP_URL="$STUBURL" RF1_EDITOR_URL= RF1_SEEK_JS='globalThis.__rf1Seek(__RF1_T__)' node "$HERE/page-adapter.mjs" still 11.0 "$STUBDIR/after-11.0.png" --driver "$HERE/page-driver.mjs" 2>&1)"
    r1="$(RF1_CDP_URL="$STUBURL" RF1_EDITOR_URL= RF1_SEEK_JS='globalThis.__rf1Seek(__RF1_T__)' RF1_READS_JS='globalThis.__rf1Reads()' node "$HERE/page-adapter.mjs" reads --driver "$HERE/page-driver.mjs" 2>&1)"
    if [ -n "$m1" ] && [ "$m1" = "$m2" ] && [ -s "$STUBDIR/after-11.0.png" ]; then
      ok "page-adapter <-> page-driver contract: stable marker ($m1) and a written still, over CDP (RF1_PAGE_CMD path)"
    else
      bad "page-adapter <-> page-driver contract"; printf '%s\n%s\n' "$m1" "$s1" | tail -5
    fi
    # `RF1_READ_CMD`'s default reach: the committed adapter's reads verb, driven
    # through the committed driver over the same stub CDP endpoint.
    if printf '%s' "$r1" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["receipt"] and d["history"] and d["refs"]' 2>/dev/null; then
      ok "page-adapter reads <-> page-driver: this run's three reads as one JSON object, over CDP (RF1_READ_CMD path)"
    else
      bad "page-adapter reads <-> page-driver"; printf '%s\n' "$r1" | tail -3
    fi
  else
    bad "page-driver --stub-server did not report a port"
  fi
  kill "$STUB" 2>/dev/null
  wait "$STUB" 2>/dev/null
  rm -rf "$STUBDIR"
else
  note "skip  node not on PATH — capture-controller.mjs, page-adapter.mjs and page-driver.mjs unchecked and untested"
fi

# --- 2b. the acceptance-route runner self-tests (bash + python3; runs no row) ---
# A.1/A.2/A.3's runner builds its plan, refuses an un-re-pinned pin, and gates a
# real run on THIS run's own three reads through `outcome-checks.py`. Its
# --selftest runs no tuple, browser, agent or network: it drives the gate offline
# over the committed accepted reads, over a false read, over a missing read and
# over a drive that fails.
rt="$(bounded bash "$HERE/acceptance-route.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$rt" | grep -q '^acceptance-route selftest: OK$'; then
  ok "acceptance-route --selftest: $(printf '%s' "$rt" | grep -c '^ok ') assertions"
else
  bad "acceptance-route --selftest"; printf '%s\n' "$rt" | tail -5
fi

# --- 2c. the A.0b pack-add runner self-tests (bash + python3; runs no row) ---
# A.0b's observable -- the pack resolves on the SAME Runtime PID and
# `.group.json` reads `refresh: null` -- is checked by a committed runner; its
# --selftest drives every check with a stub stack and proves each one FAILS when
# its fact is wrong. No stack, Runtime, pack or network is touched.
pa="$(bounded bash "$HERE/pack-add.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$pa" | grep -q '^pack-add selftest: OK$'; then
  ok "pack-add --selftest: $(printf '%s' "$pa" | grep -c '^ok    ') assertions (A.0b checks)"
else
  bad "pack-add --selftest"; printf '%s\n' "$pa" | tail -5
fi

# --- 2d. the A.2/A.3 pack-host pause wrapper self-tests (bash + python3; runs no row) ---
# The window's whole risk is the pack host, so `window.sh --selftest` exercises
# its real STOP/CONT path on a scratch child of its own and proves every check
# can fail: a recycled pid, a command that overruns the cap, a command that
# fails, an un-re-pinned or dead pin, and a target that does not come back. No
# tuple, pack host, browser or network is touched.
wt="$(bounded bash "$HERE/window.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$wt" | grep -q '^window.sh selftest: OK$'; then
  ok "window.sh --selftest: $(printf '%s' "$wt" | grep -c '^ok    ') assertions (A.2/A.3 pause window)"
else
  bad "window.sh --selftest"; printf '%s\n' "$wt" | tail -5
fi

# --- 2e. the A.0a install runner self-tests (bash + python3; runs no row) ---
# A.0a's observable -- "three commits match the tuple" -- is checked by a
# committed runner: `--apply` compares the checkout's committed
# `public/install-manifest.json` with the pinned Agent and Runtime, which
# `pin.mjs --check` (it prints the manifest's own pins) does not. Its --selftest
# stubs `git` and `node` on a prepended PATH and proves every check FAILS when
# its fact is wrong: a placeholder or short pin, a manifest naming another
# commit, a checkout at another commit, a failing pin check, a missing or
# non-executable launcher, an absent tool, a directory that is not a checkout.
# Nothing is cloned and no launcher, tuple or network is touched.
it="$(bounded bash "$HERE/install.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$it" | grep -q '^install.sh selftest: OK$'; then
  ok "install.sh --selftest: $(printf '%s' "$it" | grep -c '^ok    ') assertions (A.0a install checks)"
else
  bad "install.sh --selftest"; printf '%s\n' "$it" | tail -5
fi

# --- 2f. the A.2 four-negatives runner self-tests (bash + python3; runs no row) ---
# A.2's four negatives -- stale head, wrong or unadmitted revision, failed compile
# and failed commit after good admission -- are issued and judged by a committed
# runner: it runs each pinned `RF1_NEG_<NAME>_CMD`, captures that run's own
# refusal document and checks the row's own observable (the refusal names the
# failing step; the run's own pre-negative head and every one of its history rows
# are unchanged; the failed commit names a recoverable pending record that is
# there). Its --selftest stubs the reads and the four commands and proves every
# check FAILS when its fact is wrong -- head moved, row dropped, failing step
# unnamed or another step, pending record missing or unnamed, no document,
# non-JSON, a silent-success exit 0, an un-re-pinned pin, a reach that dies. No
# tuple, browser, Runtime, pack or network is touched.
nb="$(bounded bash "$HERE/negatives-run.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$nb" | grep -q '^negatives-run selftest: OK$'; then
  ok "negatives-run --selftest: $(printf '%s' "$nb" | grep -c '^ok    ') assertions (A.2 four negatives)"
else
  bad "negatives-run --selftest"; printf '%s\n' "$nb" | tail -5
fi

# --- 2g. the ordered entry point self-tests (bash; runs no row) ---
# The run-sheet's order now has one committed home: `run-sheet.sh` composes the runners
# above (preflight -> install -> pack-add -> heavy A.3 -> moderate A.1 -> negatives A.2 ->
# chat A.5) and stops at the first non-zero exit, naming the failing step and its own exit
# code. Row `R1.8` ("heavy fixture first") is why A.3 precedes A.1, and the run-sheet's
# own 1-5 is the sub-check list, not the running order. Its --selftest stubs every step
# through the runner seams and proves the committed order, the stop at the failing step,
# the un-re-pinned / missing-runner refusal that runs nothing, and that B.1-B.4 and C.1
# are printed and never executed — each check also proved able to fail by a mutant copy of
# the runner. Offline, bash + python3: no tuple, no install, no Runtime, no browser, no
# agent, no pack, no network, no GPU.
rs="$(bounded bash "$HERE/run-sheet.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$rs" | grep -q '^run-sheet selftest: OK$'; then
  ok "run-sheet --selftest: $(printf '%s' "$rs" | grep -c '^ok    ') assertions (the ordered entry point: heavy before moderate)"
else
  bad "run-sheet --selftest"; printf '%s\n' "$rs" | tail -5
fi

# --- 3. fixture generator: every spec check proved able to fail, then each spec ---
GEN="$HERE/fixture-specs/generate-fixtures.py"
gs="$(bounded python3 "$GEN" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$gs" | grep -q '^generate-fixtures selftest: OK$'; then
  ok "generate-fixtures --selftest: $(printf '%s' "$gs" | grep -c '^ok    ') assertions (A.1/A.3 spec checks)"
else
  bad "generate-fixtures --selftest"; printf '%s\n' "$gs" | tail -5
fi
for fx in seed moderate heavy; do
  out="$(python3 "$GEN" --fixture "$fx" --plan 2>&1)"
  if [ $? -eq 0 ] && printf '%s' "$out" | grep -q 'spec check: OK'; then
    ok "fixture --plan $fx: $(printf '%s' "$out" | grep 'spec check: OK' | head -1)"
  else
    bad "fixture --plan $fx"; printf '%s\n' "$out" | tail -5
  fi
done

# --- 3b. the A.1/A.3 outcome-check recomputation self-tests (python3; reads only) ---
# The run-sheet's 14 booleans exist today only as the accepted run's output, and
# reading that file as a freeze run's result is a wrong pass. This runner
# recomputes them from a run's own accepted response, post-commit history read and
# admitted-refs read. Its --selftest is offline ($0 CPU, no tuple, no Runtime, no
# browser, no network): it recomputes the committed accepted vector, requires the
# document to equal outcome-small1.json on every key that file carries, then
# mutates one of the three reads per check and proves each check flips — a check
# that cannot fail reports `bad`.
rr="$(bounded bash "$HERE/read-run.sh" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$rr" | grep -q '^read-run selftest: OK$'; then
  ok "read-run --selftest: $(printf '%s' "$rr" | grep -c '^ok    ') assertions (A.1 step 5 writes the gate's reads)"
else
  bad "read-run --selftest"; printf '%s\n' "$rr" | tail -5
fi
oc="$(bounded python3 "$HERE/outcome-checks.py" --selftest 2>&1)"
if [ $? -eq 0 ] && printf '%s' "$oc" | grep -q '^outcome-checks selftest: OK$'; then
  ok "outcome-checks --selftest: $(printf '%s' "$oc" | grep -c '^ok    ') assertions (A.1/A.3 outcome checks)"
else
  bad "outcome-checks --selftest"; printf '%s\n' "$oc" | tail -5
fi

# --- 4. the verbatim prompt is present and not empty ---
if [ -s "$HERE/prompt/le4-prompt.txt" ]; then ok "prompt/le4-prompt.txt ($(wc -c <"$HERE/prompt/le4-prompt.txt") bytes)"; else bad "prompt/le4-prompt.txt missing or empty"; fi

# --- 5. the freeze-day pin list ---
note
note "Re-pin on the freeze-day host before A.0a (env.sh):"
# shellcheck disable=SC1091
. "$HERE/env.sh"
for v in RF1_APP RF1_AGENT RF1_RUNTIME RF1_ROOT RF1_RUN RF1_STACK RF1_PORT \
         RF1_SMALL RF1_TIMELINE RF1_SEED_TXN \
         RF1_PACK_PID RF1_PACK_PID_FILE RF1_PACK_PID_START \
         RF1_WINDOW_CAP RF1_WINDOW_WATCHDOG_S \
         RF1_PAGE_DRIVER RF1_EDITOR_URL RF1_CDP_URL RF1_SEEK_JS \
         RF1_PAGE_CMD RF1_CAPTURE_CMD RF1_CAPTURE_JSON \
         RF1_CAPTURE_READY_TIMEOUT_S RF1_CAPTURE_REQUEST_TIMEOUT_S \
         RF1_CHAT_CMD RF1_CHAT_COMPOSER_SELECTOR RF1_CHAT_SEND_SELECTOR \
         RF1_CHAT_TIMEOUT_S RF1_CHAT_POLL_MS RF1_SDK_CMD \
         RF1_NEG_STALE_HEAD_CMD RF1_NEG_UNADMITTED_REVISION_CMD \
         RF1_NEG_FAILED_COMPILE_CMD RF1_NEG_FAILED_COMMIT_CMD \
         RF1_PACK_REPO RF1_PACK_COMMIT RF1_PACK_DIGEST RF1_PACK_NAME \
         RF1_STACK_CMD RF1_STACK_HOME RF1_PACKS_ROOT RF1_RUNTIME_PID \
         RF1_RUNTIME_PID_FILE RF1_AGENT_DIR RF1_DIGEST_CMD; do
  note "  $v = ${!v-}"
done
note
note "PIN AT FREEZE (no committed source fixes the exact command; re-derive on the tuple):"
note "  pack-add.sh       A.0b values only: the Runtime pid (RF1_RUNTIME_PID or RF1_RUNTIME_PID_FILE) and the stack/pack revision if the tuple moves them. The argv is the Agent's own committed parser surface (astrid/core/pack/cli_manage.py:build_add_parser), the .group.json fields are astrid/core/pack/transaction.py:_state, and the digest is called from the tuple's astrid/core/pack/identity.py:pack_digest rather than re-derived"
note "  install.sh        A.0a drives the committed Linux launcher; its A.0b echo is the stack command environment (pack-add.sh runs the add)"
note "  acceptance-route.sh A.1/A.2/A.3 and chat-driver.mjs A.5 drive — the runner, the committed chat runner (RF1_CHAT_CMD), its JSON plan and their refusals are committed and offline self-tested; what the freeze day sets is the CDP/editor reach those routes attach to, and only if the tuple moves them the two committed anchor selectors; RF1_SDK_CMD (SDK/CLI) stays a pin"
note "  capture-controller.mjs/page-adapter.mjs/page-driver.mjs RF1_PAGE_CMD (A.1/A.2/A.4) — the controller, the committed <cmd> marker|seek|still adapter and the committed openPage() driver are offline self-tested together; what the freeze day sets is the driver's reach (RF1_CDP_URL, RF1_EDITOR_URL, RF1_SEEK_JS)"
note "  capture-run.sh     A.4 stills — the runner that starts the controller, issues the capture request, stops it and checks this run's own stills (phase sample list, non-empty PNGs, one page, this run's own stills) is committed and offline self-tested; RF1_CAPTURE_CMD defaults to it, RF1_PAGE_CMD to the committed adapter, and the route runs it for the before phase before the drive and the after phase after the gate. What the freeze day still pins is the page adapter's reach, never the runner"
note "  window.sh         A.2/A.3 pack-host pause — the wrapper is committed and offline self-tested (its real STOP/CONT path on a scratch child); what the freeze day pins is the pack host's identity (RF1_PACK_PID or RF1_PACK_PID_FILE, plus RF1_PACK_PID_START) and the owner/Lead permission rule for SIGSTOP of the pack host"
note "  negatives-run.sh  A.2 four negatives — the runner, its checks and its four documents are committed and offline self-tested; what the freeze day pins is one invocation per negative (RF1_NEG_STALE_HEAD_CMD, RF1_NEG_UNADMITTED_REVISION_CMD, RF1_NEG_FAILED_COMPILE_CMD, RF1_NEG_FAILED_COMMIT_CMD), each of which must exit non-zero and print one JSON object naming the failing step (the failed-commit one also naming its pending record)"
note "  run-sheet.sh      A.0-A.5 order — no pin of its own: it invokes the runners above and nothing else, and refuses (exit 2, before step 1) naming the first PIN_AT_FREEZE… value or missing runner those runners need. Its RF1_PREFLIGHT_RUNNER/RF1_INSTALL_RUNNER/RF1_PACK_ADD_RUNNER/RF1_ROUTE_RUNNER/RF1_NEGATIVES_RUNNER/RF1_RUN_SHEET_PINS seams exist only so its own --selftest can stub every step, and are not freeze-day values"

# --- 6. install.sh plans the committed Linux launcher (offline; runs nothing) ---
plan="$(bash "$HERE/install.sh" --dry-run 2>&1)" && printf '%s' "$plan" | grep -q "$RF1_STACK_LAUNCHER" &&
  ok "install.sh --dry-run plans $RF1_STACK_LAUNCHER" ||
  { bad "install.sh --dry-run"; printf '%s\n' "$plan" | tail -3; }

# --- 6b. pack-add.sh plans the committed argv, and its digest seam is the tuple's ---
paplan="$(bash "$HERE/pack-add.sh" --dry-run 2>&1)" && printf '%s' "$paplan" | grep -q 'packs add .*--pack-id' &&
  ok "pack-add.sh --dry-run plans the committed 'packs add' argv" ||
  { bad "pack-add.sh --dry-run"; printf '%s\n' "$paplan" | tail -3; }
grep -q 'astrid.core.pack.identity import pack_digest' "$HERE/env.sh" &&
  ok "pack-add digest seam is the tuple's own pack_digest (RF1_DIGEST_CMD)" ||
  { bad "pack-add digest seam is not the tuple's pack_digest"; }

note
if [ "$FAILED" = 0 ]; then
  note "preflight: OK — $PASSED checks green; artifacts intact; this is prep, not proof. Pins above are unset/unverified until the freeze tuple exists."
  exit 0
fi
printf 'preflight: %s check(s) FAILED\n' "$FAILED"
exit 1
