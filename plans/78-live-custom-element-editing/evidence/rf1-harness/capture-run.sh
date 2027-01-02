#!/usr/bin/env bash
# RF.1 A.4 — the committed stills runner behind the run-sheet's 11.0 s still.
#
# Run-sheet row A.4 ("The 11.0 s still") names
#   node rf1-harness/capture-controller.mjs --serve --port $RF1_PORT --root $RF1_RUN
# as its command. That is a BLOCKING HTTP server: `capture-controller.mjs`'s
# `serve()` ends in `return null; // keep serving` (`:447-471`), and nothing
# committed ever issued the capture request — the only callers of
# `/capture?phase=…` were inside the controller's own `--selftest`, against
# stub/adapter pages. `acceptance-route.sh` printed the capture as step 7
# (`:244`) but `run_route` (`:296-323`) ran only the drive, step 5 and the gate,
# so step 7 was never run and, had it been run, the route would have hung
# forever. `env.sh` never exported `RF1_PAGE_CMD` either, although this row
# names it. Nothing committed checked the run's own stills after a capture
# either, so "the 11.0 s still exists and shows the title" was a witness's
# memory, not a result. This runner is that missing command.
#
# WHAT IT DOES
#   Starts the committed controller (`capture-controller.mjs --serve --port
#   $RF1_PORT --root $RF1_RUN --page-cmd $RF1_PAGE_CMD`) as a child process,
#   waits a bounded, named time for it to answer, issues the phase's capture
#   request itself (`GET /capture?phase=before|after`, Node built-ins only),
#   stops the child again (trap, on every exit path), and then checks this row's
#   own observable before writing anything:
#     controller_sample_list_matches_run_sheet  the controller's own
#         AFTER_SAMPLES_RF1/BEFORE_SAMPLES still equal the lists this runner
#         checks against, so drift between the two is a red check rather than a
#         silent agreement;
#     after_list_complete / before_list_complete  the phase's recorded sample
#         list is on disk under $RF1_RUN as <phase>-<t>.png;
#     still_11_0_present  (after phase) A.4's own sample, named explicitly;
#     stills_non_empty_png  every still is non-empty AND starts with the PNG
#         magic — a truncated or foreign file is not a still;
#     one_page  the served page's marker is the marker the controller reported at
#         startup, and the marker this run's document already recorded — no new
#         page was launched, which is what the row's same-page rule requires;
#     this_run_own  every still in the run root was written inside THIS run's
#         window and is recorded by this run (a stale or foreign still is
#         refused, exit 3, and the check names the file).
#   Each check prints one JSON object naming the check, its result and the read
#   it came from; the exit code is the gate. `RF1_CAPTURE_JSON`
#   (default `$RF1_RUN/capture.json`) is written ONLY after every check passes —
#   exit 3 writes nothing — so a document in the run root is always a run whose
#   stills passed, never a run that merely finished.
#
# EXIT CODES
#   0  the phase's stills are on disk, this run's own, and the document is written
#   1  the reach failed — the controller did not serve inside the timeout,
#      exited, or the capture request failed (the code and the stderr tail are
#      named); `RF1_PAGE_CMD`/`--page-cmd` refusing is the same class
#   2  the reach is un-re-pinned, or the run root / port is unset (named)
#   3  a still is missing, empty, not a PNG, not this run's own, or the page is
#      not this run's one page (the check is named; nothing is written)
#
# Offline, `$0` CPU, loopback only, no tuple, no browser, no Runtime, no network:
#   bash capture-run.sh --selftest
#   bash capture-run.sh --print-plan
#
# Refs: README.md §"Run-sheet row → artifact"; run-sheet A.4.
set -u

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${RF1_PYTHON:-python3}"
NODE="${RF1_NODE:-node}"
PLACEHOLDER_RE='^(PIN_AT_FREEZE|TO_BE_PINNED)'
CONTROLLER="$HERE/capture-controller.mjs"

# The recorded sample lists, re-stated here as this runner's own literals: the
# run-sheet's A.4 row and report-small.md §"Visual retakes" record the run9
# before-list [1.5, 3.5, 5.5, 7.5] and this row's after-list, whose 11.0 s
# sample is the row's whole observable. `controller_sample_list_matches_run_sheet`
# compares them with the controller's own constants, so a dropped or renamed
# sample cannot agree with itself.
BEFORE_LITERAL='1.5 3.5 5.5 7.5'
AFTER_LITERAL='1.5 3.5 5.5 7.5 9.5 10.5 11.0'

PHASE=after
ROOT="${RF1_RUN:-}"
PORT="${RF1_PORT:-}"
PAGE_CMD="${RF1_PAGE_CMD:-}"
DOC="${RF1_CAPTURE_JSON:-}"
READY_TIMEOUT_S="${RF1_CAPTURE_READY_TIMEOUT_S:-30}"
REQUEST_TIMEOUT_MS="$(( ${RF1_CAPTURE_REQUEST_TIMEOUT_S:-600} * 1000 ))"
PROBE_TIMEOUT_MS=5000

CHILD=''
TMP=''
LOG=''
RESPONSE=''
HTTP_GET=''
SAMPLES=''
RUN_START=''
STARTUP_MARKER=''
SELFTEST_DIR=''
HOLDER=''

usage() {
  cat <<EOF
RF.1 A.4 — the committed stills runner behind the run-sheet's 11.0 s still

Usage:
  capture-run.sh [--phase before|after] --apply [--print-plan]
      Start the committed controller, wait for it to serve, issue this phase's
      capture request, stop it, then check the run's own stills and write
      \$RF1_CAPTURE_JSON — only after every check passes.
  capture-run.sh [--phase before|after] --dry-run
  capture-run.sh [--phase before|after] --print-plan
      Print the plan (JSON) and start nothing.
  capture-run.sh --selftest
      Offline proof of this runner: the whole capture, against the committed
      page adapter's --stub page, with every check proved able to fail.
  capture-run.sh --help

Values (env.sh defaults; none of them is a tuple result):
  RF1_PAGE_CMD                    the page adapter the controller drives — committed code
                                  (default: node $HERE/page-adapter.mjs)
  RF1_RUN                         the run root the stills are written into
  RF1_PORT                        the port the controller serves on
  RF1_CAPTURE_JSON                the run document (default: \$RF1_RUN/capture.json)
  RF1_CAPTURE_READY_TIMEOUT_S     the bounded wait for the controller to serve
  RF1_CAPTURE_REQUEST_TIMEOUT_S   the bounded wait for the capture response

Exit codes:
  0 ok · 1 the reach failed · 2 un-re-pinned reach or unset run path · 3 stills refused
EOF
}

json_str() {
  local s="${1-}"
  s="${s//\\/\\\\}"
  s="${s//\"/\\\"}"
  s="${s//$'\n'/\\n}"
  s="${s//$'\r'/\\r}"
  s="${s//$'\t'/\\t}"
  printf '%s' "$s"
}

json_numbers() { # json_numbers "1.5 3.5" -> [1.5, 3.5]
  local out='' t
  for t in $1; do
    [ -n "$out" ] && out="$out, "
    out="$out$t"
  done
  printf '[%s]' "$out"
}

json_array() {
  local out='' item
  for item in "$@"; do
    [ -n "$out" ] && out="$out, "
    out="$out\"$(json_str "$item")\""
  done
  printf '[%s]' "$out"
}

samples_for() { case "$1" in before) printf '%s' "$BEFORE_LITERAL";; *) printf '%s' "$AFTER_LITERAL";; esac; }

check_names_for() {
  local phase="$1"
  printf 'controller_sample_list_matches_run_sheet %s_list_complete ' "$phase"
  [ "$phase" = after ] && printf 'still_11_0_present '
  printf 'stills_non_empty_png one_page this_run_own'
}

document_for() {
  if [ -n "$DOC" ]; then printf '%s' "$DOC"; else printf '%s/capture.json' "$ROOT"; fi
}

print_plan() {
  local unrepinned=() name value doc runner
  doc="$(document_for)"
  runner="$HERE/capture-run.sh"
  # The values this runner cannot fall back on. RF1_CAPTURE_JSON falls back to
  # $RF1_RUN/capture.json and both timeouts have committed defaults, so neither is
  # listed here: they are knobs, not values a run must set.
  for name in RF1_RUN RF1_PORT RF1_PAGE_CMD; do
    value="$(eval "printf '%s' \"\${$name-}\"")"
    if [ -z "$value" ] || printf '%s' "$value" | grep -Eq "$PLACEHOLDER_RE"; then
      unrepinned+=("$name")
    fi
  done
  printf '{\n'
  printf '  "runner": "rf1-harness/capture-run.sh",\n'
  printf '  "row": "78/RF.1 A.4",\n'
  printf '  "phase": "%s",\n' "$PHASE"
  printf '  "samples": %s,\n' "$(json_numbers "$(samples_for "$PHASE")")"
  printf '  "root": "%s",\n' "$(json_str "$ROOT")"
  printf '  "port": "%s",\n' "$(json_str "$PORT")"
  printf '  "controller": {"path": "%s", "cmd": "%s", "pageCmd": "%s", "pageCmdPin": "RF1_PAGE_CMD"},\n' \
    "$(json_str "$CONTROLLER")" "$(json_str "$NODE $CONTROLLER --serve --port $PORT --root $ROOT --page-cmd $PAGE_CMD")" \
    "$(json_str "$PAGE_CMD")"
  printf '  "url": "http://127.0.0.1:%s/capture?phase=%s",\n' "$(json_str "$PORT")" "$PHASE"
  printf '  "readiness": {"probe": "GET http://127.0.0.1:%s/marker", "timeoutSeconds": %s, "pin": "RF1_CAPTURE_READY_TIMEOUT_S", "requestTimeoutSeconds": %s, "requestPin": "RF1_CAPTURE_REQUEST_TIMEOUT_S"},\n' \
    "$(json_str "$PORT")" "${READY_TIMEOUT_S:-30}" "$(( REQUEST_TIMEOUT_MS / 1000 ))"
  printf '  "checks": %s,\n' "$(json_array $(check_names_for "$PHASE"))"
  printf '  "document": "%s",\n' "$(json_str "$doc")"
  printf '  "writes": "the run document, and only after every check passes; exit 3 writes nothing",\n'
  printf '  "runnerPath": "%s",\n' "$(json_str "$runner")"
  printf '  "pins": {"unrePinned": %s}\n' \
    "$("$PY" -c 'import json,sys; print(json.dumps(sys.argv[1:]))' ${unrepinned[@]+"${unrepinned[@]}"})"
  printf '}\n'
}

# --- the reach ---------------------------------------------------------------

# One GET over Node built-ins only: prints the response body, exits 0 on 2xx and
# 1 otherwise, and never outlives its own timeout (the real page sleeps
# SETTLE_SECONDS per frame, so the capture request is a long one).
write_http_get() {
  cat >"$HTTP_GET" <<'JS'
import http from 'node:http';

const [url, timeoutMs] = process.argv.slice(2);
const req = http.get(url, { agent: false }, (res) => {
  let text = '';
  res.setEncoding('utf8');
  res.on('data', (chunk) => { text += chunk; });
  res.on('end', () => {
    if (res.statusCode < 200 || res.statusCode >= 300) {
      process.stderr.write(`http-get: HTTP ${res.statusCode} from ${url}: ${text.trim().slice(0, 400)}\n`);
      process.exitCode = 1;
      return;
    }
    process.stdout.write(text);
    process.exitCode = 0;
  });
});
req.setTimeout(Number(timeoutMs) || 600000, () => req.destroy(new Error(`no response within ${timeoutMs} ms`)));
req.on('error', (err) => {
  process.stderr.write(`http-get: ${err.message} (${url})\n`);
  process.exitCode = 1;
});
JS
}

stop_child() {
  [ -n "${CHILD:-}" ] || return 0
  kill "$CHILD" 2>/dev/null || true
  local i
  for i in $(seq 1 50); do
    kill -0 "$CHILD" 2>/dev/null || break
    sleep 0.1
  done
  kill -9 "$CHILD" 2>/dev/null || true
  wait "$CHILD" 2>/dev/null || true
  CHILD=''
}

cleanup() {
  stop_child
  if [ -n "${TMP:-}" ]; then rm -rf "$TMP"; fi
  TMP=''
  return 0
}

refuse_unset() {
  local missing=() name value
  for name in RF1_RUN RF1_PORT; do
    value="$(eval "printf '%s' \"\${$name-}\"")"
    [ -n "$value" ] || missing+=("$name")
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    printf 'capture-run: refusing — the run path(s) are unset: %s\n' "${missing[*]}" >&2
    printf '  env.sh defaults RF1_RUN to the recorded run9 run and RF1_PORT to the port the controller served on; set them, or point them here.\n' >&2
    return 2
  fi
  case "$PORT" in
    ''|*[!0-9]*)
      printf 'capture-run: refusing — RF1_PORT must be a TCP port 1-65535, got %s\n' "$PORT" >&2
      return 2 ;;
  esac
  if [ "$PORT" -lt 1 ] || [ "$PORT" -gt 65535 ]; then
    printf 'capture-run: refusing — RF1_PORT must be a TCP port 1-65535, got %s\n' "$PORT" >&2
    return 2
  fi
  if [ -z "$PAGE_CMD" ] || printf '%s' "$PAGE_CMD" | grep -Eq "$PLACEHOLDER_RE"; then
    printf 'capture-run: RF1_PAGE_CMD is un-re-pinned — this runner needs the command that drives the open editor page.\n' >&2
    printf '  pin:    RF1_PAGE_CMD (or --page-cmd; default: committed code — node %s/page-adapter.mjs)\n' "$HERE" >&2
    printf '  source: report-small.md §"Visual retakes" — the run9 page controller is machine-local (/root/codex/le4/run9/);\n' >&2
    printf '          no committed source fixes its command or its handler shape.\n' >&2
    printf '  fix:    RF1_PAGE_CMD=%s<%s>%s bash %s/capture-run.sh --phase %s --apply\n' "'" "'" "$HERE" "$PHASE" >&2
    return 2
  fi
  return 0
}

start_child() {
  # shellcheck disable=SC2086
  "$NODE" "$CONTROLLER" --serve --port "$PORT" --root "$ROOT" --page-cmd "$PAGE_CMD" >"$LOG" 2>&1 &
  CHILD=$!
}

wait_ready() {
  local deadline=$((SECONDS + READY_TIMEOUT_S)) rc=0
  while :; do
    if ! kill -0 "$CHILD" 2>/dev/null; then
      wait "$CHILD" 2>/dev/null
      rc=$?
      printf 'capture-run: the controller exited %s before it served — no capture was issued: %s\n' \
        "$rc" "$NODE $CONTROLLER --serve --port $PORT --root $ROOT --page-cmd $PAGE_CMD" >&2
      tail -n 5 "$LOG" >&2
      case "$rc" in 2) return 2;; *) return 1;; esac
    fi
    # Readiness is the controller's own serving line (`listen()` has resolved),
    # confirmed once against GET /marker: the line is cheap to poll, the probe is
    # a process, so the bounded wait costs one probe rather than one per attempt.
    if grep -q '^capture-controller: serving http://' "$LOG" 2>/dev/null &&
       "$NODE" "$HTTP_GET" "http://127.0.0.1:$PORT/marker" "$PROBE_TIMEOUT_MS" >/dev/null 2>&1; then
      return 0
    fi
    if [ "$SECONDS" -ge "$deadline" ]; then
      printf 'capture-run: the controller did not answer GET /marker within %ss (RF1_CAPTURE_READY_TIMEOUT_S) — no capture was issued\n' \
        "$READY_TIMEOUT_S" >&2
      tail -n 5 "$LOG" >&2
      return 1
    fi
    sleep 0.05
  done
}

capture() {
  local url="http://127.0.0.1:$PORT/capture?phase=$PHASE" rc=0
  printf 'capture-run: issuing GET %s (%s samples, %s s settle per frame on the real page)\n' \
    "$url" "$(printf '%s' "$SAMPLES" | wc -w | tr -d ' ')" "3.5" >&2
  "$NODE" "$HTTP_GET" "$url" "$REQUEST_TIMEOUT_MS" >"$RESPONSE" 2>"$TMP/capture.err"
  rc=$?
  if [ "$rc" -ne 0 ]; then
    printf 'capture-run: the capture request failed (exit %s) — no still is judged: %s\n' "$rc" "$url" >&2
    tail -n 5 "$TMP/capture.err" >&2
    return 1
  fi
  if [ ! -s "$RESPONSE" ]; then
    printf 'capture-run: GET %s returned an empty body — no still is judged\n' "$url" >&2
    return 1
  fi
  return 0
}

startup_marker() { sed -n 's/^capture-controller: page marker //p' "$LOG" | head -n 1; }

run_checks() {
  "$PY" - "$PHASE" "$ROOT" "$PORT" "$STARTUP_MARKER" "$RESPONSE" "$(document_for)" "$RUN_START" \
      "$SAMPLES" "$BEFORE_LITERAL" "$AFTER_LITERAL" "$CONTROLLER" "$PAGE_CMD" "78/RF.1 A.4" <<'PY'
import json
import os
import re
import sys
import time
from pathlib import Path

(phase, root, port, startup_marker, response_path, doc_path, run_start_s,
 samples_s, before_s, after_s, controller_path, page_cmd, row) = sys.argv[1:14]

RUN_START = float(run_start_s)
SAMPLES = [float(t) for t in samples_s.split()]
BEFORE = [float(t) for t in before_s.split()]
AFTER = [float(t) for t in after_s.split()]
ROOT = Path(root)
DOC = Path(doc_path)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# The check names this row is judged by, in the order they are printed. A.4's
# 11.0 s still is the after phase's own sample, so its named check is the after
# phase's alone.
ORDER = ["controller_sample_list_matches_run_sheet", f"{phase}_list_complete"]
if phase == "after":
    ORDER.append("still_11_0_present")
ORDER += ["stills_non_empty_png", "one_page", "this_run_own"]

results: dict[str, dict] = {}
failures: list[tuple[str, str]] = []


def iso(epoch: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


def emit(name: str, ok: bool, read, detail: str = "") -> bool:
    ok = bool(ok)
    results[name] = {"ok": ok, "read": read, "detail": detail}
    line = {"check": name, "ok": ok, "read": read}
    if detail:
        line["detail"] = detail
    print(json.dumps(line), flush=True)
    if not ok:
        failures.append((name, detail))
    return ok


def still(t: float) -> Path:
    return ROOT / f"{phase}-{t:.1f}.png"


def finish() -> None:
    if failures:
        for name, detail in failures:
            print(f"capture-run: refused — {name}: {detail or 'check failed'}", file=sys.stderr)
        print(f"capture-run: nothing written at {DOC} — a document with a failed check is not this run's result", file=sys.stderr)
        raise SystemExit(3)
    now = time.time()
    files = []
    for t in SAMPLES:
        path = still(t)
        stat = path.stat()
        files.append({
            "path": str(path),
            "name": path.name,
            "bytes": stat.st_size,
            "mtime": stat.st_mtime,
            "mtimeIso": iso(stat.st_mtime),
        })
    document = {
        "runner": "rf1-harness/capture-run.sh",
        "row": row,
        "phase": phase,
        "root": root,
        "port": int(port),
        "pageCmd": page_cmd,
        "marker": response.get("page"),
        "samples": SAMPLES,
        "files": files,
        "window": {"started": RUN_START, "startedIso": iso(RUN_START), "ended": now, "endedIso": iso(now)},
        "response": response,
        "checks": {name: results[name]["ok"] for name in ORDER},
        "checkReads": {name: {"read": results[name]["read"], "detail": results[name]["detail"]} for name in ORDER},
        "reads": {"response": response_path, "controller": controller_path, "rootListing": root},
        "ok": True,
    }
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text(json.dumps(document, indent=1) + "\n")
    print(f"capture-run: {phase} stills OK — {len(files)} stills, page {response.get('page')!r}, document {DOC}", file=sys.stderr)
    raise SystemExit(0)


def all_false(detail: str) -> None:
    # A response that is not one JSON object is a refusal, not a crash: the
    # named checks are still printed, each naming the read it could not make.
    read = {"source": "capture response", "path": response_path, "url": f"http://127.0.0.1:{port}/capture?phase={phase}"}
    for name in ORDER:
        emit(name, False, read, detail)
    finish()


# --- the read every file check below comes from ------------------------------

try:
    response = json.loads(Path(response_path).read_text())
except Exception as exc:  # noqa: BLE001 — a non-JSON response is a refusal, not a crash
    response = None
    response_detail = f"{response_path} is not one JSON object: {exc}"
else:
    response_detail = "" if isinstance(response, dict) else f"{response_path} is not one JSON object"
if not isinstance(response, dict):
    all_false(response_detail)

listed = [f for f in response.get("files") or [] if isinstance(f, str)]
listed_names = {os.path.basename(f) for f in listed}
response_marker = response.get("page")

# --- 1. the controller's own sample lists, against this runner's literals -----

def resolve_constants(text: str) -> dict:
    exprs = {}
    for match in re.finditer(r"^export const ([A-Z0-9_]+) = (.+?);\s*(?://.*)?$", text, re.M):
        exprs[match.group(1)] = match.group(2).strip()
    resolved: dict = {}

    def value(name: str, seen: tuple = ()):
        if name in resolved:
            return resolved[name]
        if name not in exprs or name in seen:
            return None
        expr = exprs[name]
        if not (expr.startswith("[") and expr.endswith("]")):
            return None
        out: list = []
        for token in expr[1:-1].split(","):
            token = token.strip()
            if not token:
                continue
            if token.startswith("..."):
                part = value(token[3:].strip(), seen + (name,))
                if part is None:
                    return None
                out.extend(part)
            else:
                try:
                    out.append(float(token))
                except ValueError:
                    return None
        resolved[name] = out
        return out

    return {name: value(name) for name in ("BEFORE_SAMPLES", "AFTER_SAMPLES_RF1")}


try:
    controller_source = Path(controller_path).read_text()
except OSError as exc:
    controller_source = ""
    controller_detail = f"{controller_path} cannot be read: {exc}"
else:
    controller_detail = ""
constants = resolve_constants(controller_source) if controller_source else {}
got_before = constants.get("BEFORE_SAMPLES")
got_after = constants.get("AFTER_SAMPLES_RF1")
same_lists = got_before == BEFORE and got_after == AFTER
emit(
    "controller_sample_list_matches_run_sheet",
    same_lists,
    {"source": "file", "path": controller_path, "constants": ["BEFORE_SAMPLES", "AFTER_SAMPLES_RF1"]},
    controller_detail or (
        f"the controller resolves BEFORE_SAMPLES={got_before} AFTER_SAMPLES_RF1={got_after}; "
        f"this runner checks {BEFORE} and {AFTER}"
    ),
)

# --- 2. the phase's recorded sample list is on disk --------------------------

missing = [still(t).name for t in SAMPLES if not still(t).is_file()]
listing_read = {"source": "directory", "path": root, "glob": f"{phase}-*.png"}
emit(
    f"{phase}_list_complete",
    not missing,
    listing_read,
    ("missing: " + ", ".join(missing)) if missing else f"all {len(SAMPLES)} recorded samples present as {phase}-<t>.png",
)

# --- 3. A.4's own sample, named explicitly -----------------------------------

if phase == "after":
    a4 = still(11.0)
    size = a4.stat().st_size if a4.is_file() else None
    emit(
        "still_11_0_present",
        size is not None and size > 0,
        {"source": "stat", "path": str(a4), "sample": 11.0},
        f"{a4.name}: {'missing' if size is None else f'{size} bytes'} — A.4's whole observable",
    )

# --- 4. every still is a non-empty PNG ---------------------------------------

unreadable = []
for t in SAMPLES:
    path = still(t)
    try:
        blob = path.read_bytes()
    except OSError as exc:
        unreadable.append(f"{path.name}: cannot be read ({exc})")
        continue
    if not blob:
        unreadable.append(f"{path.name}: 0 bytes")
    elif not blob.startswith(PNG_MAGIC):
        unreadable.append(f"{path.name}: not a PNG ({len(blob)} bytes, starts {blob[:8]!r})")
emit(
    "stills_non_empty_png",
    not unreadable,
    {"source": "read", "glob": f"{root}/{phase}-*.png", "magic": "89504e470d0a1a0a"},
    "; ".join(unreadable),
)

# --- 5. the served page is this run's one page -------------------------------

recorded = None
doc_broken = False
if DOC.is_file():
    try:
        document_before = json.loads(DOC.read_text())
        recorded = document_before.get("marker") if isinstance(document_before, dict) else None
        recorded_detail = f"{DOC} already records page marker {recorded!r}"
    except Exception as exc:  # noqa: BLE001
        doc_broken = True
        recorded_detail = f"{DOC} exists but is not one JSON object: {exc}"
else:
    recorded_detail = f"{DOC} is not written yet (this is the run's first phase)"
emit(
    "one_page",
    bool(response_marker) and response_marker == startup_marker and not doc_broken
    and (recorded is None or recorded == startup_marker),
    {"source": "marker", "controllerStdout": startup_marker, "response": response_marker, "document": str(DOC)},
    f"the controller served page {startup_marker!r}, the capture response reports {response_marker!r}, {recorded_detail} — a page that is not this run's own breaks the one-page rule",
)

# --- 6. every still in the run root is this run's own ------------------------

problems = []
for entry in listed:
    path = Path(entry)
    if not path.is_file():
        problems.append(f"{entry}: this run recorded the still, but it is not there")
        continue
    if os.path.realpath(path.parent) != os.path.realpath(root):
        problems.append(f"{entry}: outside the run root {root}")
        continue
    mtime = path.stat().st_mtime
    if mtime < RUN_START - 1.0:
        problems.append(
            f"{path.name}: written {iso(mtime)}, before this run's window opened ({iso(RUN_START)}) — a stale still, not this run's own"
        )
try:
    in_root = sorted(n for n in os.listdir(root) if n.startswith(f"{phase}-") and n.endswith(".png"))
except OSError as exc:
    in_root = []
    problems.append(f"{root} cannot be listed: {exc}")
foreign = [n for n in in_root if n not in listed_names]
if foreign:
    problems.append("in the run root but not written by this run: " + ", ".join(foreign))
emit(
    "this_run_own",
    not problems,
    {"source": "run root listing + stat of every still this run recorded",
     "path": root, "window": {"started": RUN_START, "startedIso": iso(RUN_START)}},
    "; ".join(problems),
)

finish()
PY
}

run_apply() {
  local rc=0
  SAMPLES="$(samples_for "$PHASE")"
  refuse_unset || return $?
  if ! mkdir -p "$ROOT"; then
    printf 'capture-run: cannot create the run root %s\n' "$ROOT" >&2
    return 1
  fi
  TMP="$(mktemp -d)"
  LOG="$TMP/controller.log"
  RESPONSE="$TMP/capture-response.json"
  HTTP_GET="$TMP/http-get.mjs"
  write_http_get
  trap cleanup EXIT INT TERM
  RUN_START="$("$PY" -c 'import time; print(repr(time.time()))')"
  printf 'capture-run: %s stills — controller %s %s --serve --port %s --root %s --page-cmd %s\n' \
    "$PHASE" "$NODE" "$CONTROLLER" "$PORT" "$ROOT" "$PAGE_CMD" >&2
  start_child
  wait_ready
  rc=$?
  [ "$rc" -eq 0 ] || return "$rc"
  capture || return 1
  STARTUP_MARKER="$(startup_marker)"
  stop_child
  run_checks
}

# --- selftest ----------------------------------------------------------------

# Each assertion runs this runner as a real child process against the committed
# controller and the committed adapter's --stub page, because the run-sheet calls
# it that way. Offline, loopback only, `$0` CPU: no browser, no tuple, no
# Runtime, no network. The runner under test is a byte-identical copy of the
# committed one (`cmp` below) whose only difference is the per-frame settle:
# `SETTLE_SECONDS` is zeroed in the copy, so a self-test costs no 3.5 s per frame
# — the settle value itself is pinned by `capture-controller.mjs --selftest`.
# Every check is proved able to fail by its own perturbation.
# Every child the self-test starts is reaped on every exit path — the case-16 port
# holder included — so a killed or timed-out self-test cannot leave a process
# behind holding a caller's pipe or a port.
selftest_cleanup() {
  if [ -n "${HOLDER:-}" ]; then
    kill -9 "$HOLDER" 2>/dev/null || true
    wait "$HOLDER" 2>/dev/null || true
    HOLDER=''
  fi
  [ -n "${SELFTEST_DIR:-}" ] && rm -rf "$SELFTEST_DIR"
  return 0
}

selftest() {
  local dir n=0 failed=0 RC=0
  SELFTEST_DIR="$(mktemp -d)"
  dir="$SELFTEST_DIR"
  trap selftest_cleanup EXIT INT TERM
  check() {
    n=$((n + 1))
    if eval "$2"; then printf 'ok    %s\n' "$1"
    else printf 'FAIL  %s\n' "$1"; failed=$((failed + 1)); fi
  }

  # The immutable copy: the committed runner, controller and adapter, with the
  # controller's per-frame settle zeroed (documented above).
  local imm="$dir/immutable"
  mkdir -p "$imm"
  cp "$HERE/capture-run.sh" "$HERE/capture-controller.mjs" "$HERE/page-adapter.mjs" "$imm/"
  sed -i 's/^export const SETTLE_SECONDS = .*/export const SETTLE_SECONDS = 0;/' "$imm/capture-controller.mjs"
  n=$((n + 1))
  if grep -q '^export const SETTLE_SECONDS = 0;$' "$imm/capture-controller.mjs"; then
    printf 'ok    %s\n' 'the copy under test zeroes the per-frame settle (7 x 3.5 s is not paid per assertion)'
  else
    printf 'FAIL  %s\n' 'the per-frame settle in the copy was not zeroed — the controller’s SETTLE_SECONDS line moved'
    failed=$((failed + 1))
  fi

  local root="$dir/run" page_cmd
  page_cmd="node $imm/page-adapter.mjs --stub"

  free_port() {
    "$NODE" -e 'const s=require("net").createServer(); s.listen(0,"127.0.0.1",()=>{console.log(s.address().port); s.close();});'
  }
  # The holder must not inherit this runner's stdout/stderr: a `$( )` caller keeps
  # reading that pipe while any child still holds it, so a holder that outlived its
  # run could stall a caller that has already finished. Its stdio goes to /dev/null
  # and its pid is recorded for the EXIT trap.
  hold_port() { # prints the holding pid once it accepts connections
    "$NODE" -e 'require("net").createServer().listen(Number(process.argv[1]),"127.0.0.1",()=>{});' "$1" \
      >/dev/null 2>&1 </dev/null &
    printf '%s' "$!"
  }
  wait_port() {
    local i
    for i in $(seq 1 100); do
      "$NODE" -e 'const s=require("net").connect(Number(process.argv[1]),"127.0.0.1"); s.on("connect",()=>{s.destroy();process.exit(0)}); s.on("error",()=>process.exit(1));' "$1" && return 0
      sleep 0.1
    done
    return 1
  }
  json_check() { "$PY" -c "$1" "$2" >/dev/null 2>&1; }
  # check_red <red,red> <green,green>: a perturbation proves the checks it moves
  # red, and that the checks it does not touch still ran and stayed green — a run
  # that stopped early would satisfy neither.
  check_red() {
    "$PY" - "$dir/out" "$1" "$2" <<'PY'
import json
import sys

path, reds, greens = sys.argv[1:4]
lines = [json.loads(line) for line in open(path) if line.strip()]
by = {check["check"]: check for check in lines}
for name in [n for n in reds.split(",") if n]:
    assert by.get(name, {}).get("ok") is False, f"{name} is not red: {by.get(name)}"
for name in [n for n in greens.split(",") if n]:
    assert by.get(name, {}).get("ok") is True, f"{name} did not stay green: {by.get(name)}"
PY
  }
  ran() { # ran <runner-dir> <phase> [extra env assignments...] -> $RC, stdout, stderr
    local runner_dir="$1" phase="$2"
    shift 2
    # The self-test's stub page answers at once, so a stuck stub must come back as
    # this assertion's own failure (rc 1, naming the capture request) inside a
    # minute — not block the runner for its 600 s default and stall A.0 with it.
    local -a envs=("RF1_RUN=$root" "RF1_PORT=$RUN_PORT" "RF1_PAGE_CMD=$page_cmd" \
                   "RF1_CAPTURE_JSON=$root/capture.json" \
                   "RF1_CAPTURE_READY_TIMEOUT_S=${RUN_READY_TIMEOUT:-30}" \
                   "RF1_CAPTURE_REQUEST_TIMEOUT_S=${RUN_REQUEST_TIMEOUT:-60}")
    rm -f "$dir/out" "$dir/err"
    env "${envs[@]}" "$@" bash "$runner_dir/capture-run.sh" --phase "$phase" --apply \
      >"$dir/out" 2>"$dir/err"
    RC=$?
    OUT="$(cat "$dir/out")"
    ERR="$(cat "$dir/err")"
  }

  # 1-3: the surface. Each child's exit code is captured, because `check` runs
  # `eval` and would otherwise read its own status instead of the child's.
  local help_rc nomode_rc flag_rc phase_rc plan cmp_rc
  bash "$imm/capture-run.sh" --help >/dev/null 2>&1
  help_rc=$?
  check '--help exits 0' '[ "$help_rc" -eq 0 ]'
  bash "$imm/capture-run.sh" >/dev/null 2>&1
  nomode_rc=$?
  check 'no mode exits 2' '[ "$nomode_rc" -eq 2 ]'
  bash "$imm/capture-run.sh" --apply --nope >/dev/null 2>&1
  flag_rc=$?
  check 'an unknown flag exits 2' '[ "$flag_rc" -eq 2 ]'
  bash "$imm/capture-run.sh" --phase sideways --apply >/dev/null 2>&1
  phase_rc=$?
  check '--phase sideways exits 2' '[ "$phase_rc" -eq 2 ]'
  cmp -s "$HERE/capture-run.sh" "$imm/capture-run.sh"
  cmp_rc=$?
  check 'the runner under test is the committed runner, byte for byte' '[ "$cmp_rc" -eq 0 ]'

  # 4-5: the plan, and that it starts nothing.
  RUN_PORT="$(free_port)"
  local plan_out
  plan_out="$(RF1_RUN="$root" RF1_PORT="$RUN_PORT" RF1_PAGE_CMD="$page_cmd" bash "$imm/capture-run.sh" --phase after --print-plan)"
  check '--print-plan prints the plan JSON for the after phase, with 11.0 and the named checks' \
    'printf %s "$plan_out" | '"$PY"' -c "import json,sys; d=json.load(sys.stdin); assert d[\"phase\"]==\"after\" and 11.0 in d[\"samples\"] and \"still_11_0_present\" in d[\"checks\"] and d[\"document\"].endswith(\"capture.json\") and d[\"row\"]==\"78/RF.1 A.4\""'
  rm -rf "$root"
  printf 'RF1_RUN=%s RF1_PORT=%s RF1_PAGE_CMD=%s bash %s --phase after --dry-run\n' "$root" "$RUN_PORT" "$page_cmd" "$imm/capture-run.sh" >/dev/null
  env RF1_RUN="$root" RF1_PORT="$RUN_PORT" RF1_PAGE_CMD="$page_cmd" bash "$imm/capture-run.sh" --phase after --dry-run >/dev/null 2>&1
  RC=$?
  check '--dry-run exits 0 and starts nothing (no run root, no still, no document)' \
    '[ "$RC" -eq 0 ] && [ ! -e "$root" ]'

  # 6-8: refusals that must not start the controller.
  ran "$imm" after 'RF1_RUN='
  check 'an unset run root exits 2 naming RF1_RUN' '[ "$RC" -eq 2 ] && grep -q RF1_RUN "$dir/err"'
  ran "$imm" after "RF1_PAGE_CMD=PIN_AT_FREEZE_page_adapter"
  check 'an un-re-pinned RF1_PAGE_CMD exits 2 naming the pin' '[ "$RC" -eq 2 ] && grep -q RF1_PAGE_CMD "$dir/err"'
  ran "$imm" after 'RF1_PORT='
  check 'an unset RF1_PORT exits 2 naming it' '[ "$RC" -eq 2 ] && grep -q RF1_PORT "$dir/err"'

  # 9-12: the happy paths, end to end, on the committed code.
  rm -rf "$root"
  RUN_PORT="$(free_port)"
  ran "$imm" after
  check 'the committed runner captures the after phase and exits 0' '[ "$RC" -eq 0 ]'
  check 'the seven recorded after samples are on disk, incl. after-11.0.png' \
    '[ -s "$root/after-1.5.png" ] && [ -s "$root/after-11.0.png" ] && [ "$(ls "$root"/after-*.png | wc -l | tr -d " ")" = 7 ]'
  check 'every check the run printed is true, and the document records them' \
    'json_check "import json,sys; d=json.load(open(sys.argv[1])); assert d[\"ok\"] and d[\"phase\"]==\"after\" and all(d[\"checks\"].values()) and len(d[\"files\"])==7 and d[\"marker\"] and d[\"window\"][\"started\"] <= d[\"window\"][\"ended\"] and all(f[\"bytes\"]>0 for f in d[\"files\"])" "$root/capture.json"'
  check 'the checks are printed as JSON, each naming the read it came from' \
    'printf %s "$OUT" | '"$PY"' -c "import json,sys; lines=[json.loads(l) for l in sys.stdin if l.strip()]; names=[c[\"check\"] for c in lines]; assert names==[\"controller_sample_list_matches_run_sheet\",\"after_list_complete\",\"still_11_0_present\",\"stills_non_empty_png\",\"one_page\",\"this_run_own\"], names; assert all(c[\"read\"] for c in lines) and all(c[\"ok\"] for c in lines)"'
  local after_marker
  after_marker="$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["marker"])' "$root/capture.json")"
  ran "$imm" before
  check 'the before phase then passes on the same page, and records the same marker' \
    '[ "$RC" -eq 0 ] && [ -s "$root/before-3.5.png" ] && [ "$('"$PY"' -c "import json,sys; print(json.load(open(sys.argv[1]))[\"marker\"])" "$root/capture.json")" = "$after_marker" ]'
  ran "$imm" after
  check 'the after phase re-passes against the before document (the one-page read is exercised, not skipped)' \
    '[ "$RC" -eq 0 ] && [ -s "$root/after-11.0.png" ]'

  # 13: a dropped 11.0 s sample — the controller and this runner no longer agree.
  local drop="$dir/dropped"
  mkdir -p "$drop"
  cp "$imm/capture-run.sh" "$imm/capture-controller.mjs" "$imm/page-adapter.mjs" "$drop/"
  sed -i 's/^export const AFTER_SAMPLES_RF1 = .*/export const AFTER_SAMPLES_RF1 = [...AFTER_SAMPLES];/' "$drop/capture-controller.mjs"
  rm -rf "$root"
  RUN_PORT="$(free_port)"
  ran "$drop" after
  check 'a dropped 11.0 s sample exits 3 with still_11_0_present, after_list_complete and the drift check red, the rest green, and nothing written' \
    '[ "$RC" -eq 3 ] && check_red still_11_0_present,after_list_complete,controller_sample_list_matches_run_sheet,stills_non_empty_png one_page,this_run_own && [ ! -e "$root/capture.json" ]'

  # 14: a still that is zero bytes — a truncated PNG is not a still.
  local empty="$dir/empty"
  mkdir -p "$empty"
  cp "$imm/capture-run.sh" "$imm/capture-controller.mjs" "$imm/page-adapter.mjs" "$empty/"
  cat >"$empty/page-cmd.sh" <<EOF
#!/usr/bin/env bash
# the committed adapter for marker/seek; a still of zero bytes for still.
case "\${1:-}" in
  still) node "$imm/page-adapter.mjs" --stub marker >/dev/null; : >"\$3"; exit 0 ;;
  *) exec node "$imm/page-adapter.mjs" --stub "\$@" ;;
esac
EOF
  chmod +x "$empty/page-cmd.sh"
  rm -rf "$root"
  RUN_PORT="$(free_port)"
  ran "$empty" after "RF1_PAGE_CMD=bash $empty/page-cmd.sh"
  check 'a 0-byte still exits 3 with stills_non_empty_png and still_11_0_present red, the rest green, and nothing written' \
    '[ "$RC" -eq 3 ] && check_red stills_non_empty_png,still_11_0_present after_list_complete,one_page,this_run_own && grep -q "0 bytes" "$dir/out" && [ ! -e "$root/capture.json" ]'

  # 15: a stale still left in the run root by another run.
  rm -rf "$root"
  mkdir -p "$root"
  RUN_PORT="$(free_port)"
  printf 'not this run\n' >"$root/after-12.5.png"
  touch -t 202501010000 "$root/after-12.5.png"
  ran "$imm" after
  check 'a stale/foreign still older than this run exits 3 with this_run_own red (naming the file), the rest green, and nothing written' \
    '[ "$RC" -eq 3 ] && check_red this_run_own after_list_complete,still_11_0_present,stills_non_empty_png,one_page && grep -q after-12.5.png "$dir/out" && [ ! -e "$root/capture.json" ]'

  # 16: a reach that is not there — the port is taken before the controller starts.
  rm -rf "$root"
  RUN_PORT="$(free_port)"
  HOLDER="$(hold_port "$RUN_PORT")"
  if wait_port "$RUN_PORT"; then
    ran "$imm" after
    check 'a port that cannot be served exits 1 (the reach failed), naming the controller' \
      '[ "$RC" -eq 1 ] && grep -q "the controller exited" "$dir/err" && [ ! -e "$root/capture.json" ]'
  else
    check 'a port that cannot be served exits 1 (the reach failed), naming the controller' 'false'
  fi
  kill "$HOLDER" 2>/dev/null
  wait "$HOLDER" 2>/dev/null
  HOLDER=''

  # 17: two pages — the run's page is not the page the run's document recorded.
  rm -rf "$root"
  RUN_PORT="$(free_port)"
  ran "$imm" before "RF1_STUB_MARKER=rf1-page-a"
  local a_rc="$RC"
  ran "$imm" after "RF1_STUB_MARKER=rf1-page-b"
  check 'a second, different page exits 3 with one_page red (naming the marker), the rest green, and the before document left untouched' \
    '[ "$a_rc" -eq 0 ] && [ "$RC" -eq 3 ] && check_red one_page after_list_complete,still_11_0_present,stills_non_empty_png,this_run_own && grep -q rf1-page-b "$dir/out" && [ "$('"$PY"' -c "import json,sys; print(json.load(open(sys.argv[1]))[\"marker\"])" "$root/capture.json")" = rf1-page-a ]'

  rm -rf "$dir"
  SELFTEST_DIR=''
  printf 'capture-run selftest: %s assertions, %s bad\n' "$n" "$failed"
  [ "$failed" -eq 0 ] || return 1
  printf 'capture-run selftest: OK\n'
  return 0
}

main() {
  local mode='' print_plan=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --phase)
        if [ $# -lt 2 ]; then printf 'capture-run: --phase needs before|after\n' >&2; return 2; fi
        PHASE="$2"; shift ;;
      --page-cmd)
        if [ $# -lt 2 ]; then printf 'capture-run: --page-cmd needs a value\n' >&2; return 2; fi
        PAGE_CMD="$2"; shift ;;
      --apply) mode=apply ;;
      --dry-run) mode=dry ;;
      --print-plan) print_plan=1 ;;
      --selftest) mode=selftest ;;
      -h|--help) usage; return 0 ;;
      *) printf 'capture-run: unknown argument %s\n\n' "$1" >&2; usage >&2; return 2 ;;
    esac
    shift
  done
  case "$PHASE" in
    before|after) ;;
    *) printf 'capture-run: --phase must be before or after, got %s\n' "$PHASE" >&2; return 2 ;;
  esac
  SAMPLES="$(samples_for "$PHASE")"
  case "$mode" in
    apply)
      if [ "$print_plan" = 1 ]; then print_plan; fi
      run_apply
      return $?
      ;;
    dry)
      print_plan
      return 0
      ;;
    selftest)
      selftest
      return $?
      ;;
    '')
      if [ "$print_plan" = 1 ]; then print_plan; return 0; fi
      usage >&2
      return 2
      ;;
  esac
}

main "$@"
