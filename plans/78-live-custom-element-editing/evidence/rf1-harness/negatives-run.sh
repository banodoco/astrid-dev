#!/usr/bin/env bash
# RF.1 A.2 — the four LE-4 negatives, issued and checked by committed code.
#
# Run-sheet A.2 ("All LE-4 negatives") requires four negatives — stale head,
# wrong or unadmitted revision, failed compile and failed commit after good
# admission — each of which "reports which step failed and leaves the timeline
# unchanged (same head; all prior rows retained)", the failed commit also
# leaving "a recoverable pending record". The recorded run is machine-local
# (`/root/codex/le4/run2/report.md`, re-stated at live-proof.md §"Negative
# cases": "Each reported its failing step and retained the same head and all six
# history rows; the failed commit left a recoverable pending record"), and
# `acceptance-route.sh` step 8 only NAMED the four. This runner issues them and
# checks that observable, so the witness re-runs committed code instead of
# re-inventing four commands from a report that is not in the repo.
#
# WHAT THE FREEZE DAY SUPPLIES (`PIN AT FREEZE` — the invocation, never code;
# the same class of pin as `RF1_CHAT_CMD`/`RF1_SDK_CMD`):
#   RF1_NEG_STALE_HEAD_CMD            the stale-head negative's invocation
#   RF1_NEG_UNADMITTED_REVISION_CMD   ... wrong or unadmitted revision
#   RF1_NEG_FAILED_COMPILE_CMD        ... failed compile
#   RF1_NEG_FAILED_COMMIT_CMD         ... failed commit after good admission
# The reads, the checks, the exit codes and the documents are committed.
#
# THE CONTRACT of a pinned negative command (declared here, printed by
# `--print-plan`, and the only thing the freeze day can get wrong):
#   * it exits NON-ZERO — the negative is a refusal, and a zero exit is the
#     "silent success" the row calls a FAIL;
#   * it prints ONE JSON object on stdout: this run's own refusal document,
#     naming the step that failed —
#       {"failed_step": "<which step failed>", ...}
#     (`step`/`stage` are accepted too, at the top level or under `error`);
#   * for `failed-commit` it also names the recoverable pending record it left:
#       {"pending_record": "<path, absolute or relative to $RF1_RUN>"}
#     (`pending_record_path`/`pending` are accepted too).
# Anything else — no document, non-JSON, no failing step, a step that is not the
# negative's own, a pending record that is not named or not there — is a FAIL
# that names the check, never a warning. The runner runs no command that failed
# a read: a reach that fails stops the run (exit 1) before the next negative.
#
# THE OBSERVABLE, per negative (plan.md §"Completion", live-proof.md §"Negative
# cases"). The runner takes the run's own read (`RF1_READ_CMD`, the same
# committed reach A.1 step 5 writes from) before and after the negative, and
# checks:
#   command_refused         the negative exited non-zero
#   document_present        the run's own refusal document exists and is not empty
#   document_json           it is one JSON object
#   step_named              it names which step failed
#   step_is_expected        the step it names is this negative's own step
#   head_matches_accepted   its pre-negative head read is the run's accepted revision
#   head_unchanged          its post-negative head read is still that revision
#   rows_retained           its pre-negative row set is still the post-negative
#                           row set, row for row — the run's own rows, never a
#                           hard-coded six
#   pending_record_named    (failed-commit) the refusal names the pending record
#   pending_record_exists   (failed-commit) that record is there, so it is
#                           recoverable
# A negative that moves the head, drops (or adds) a row, omits the failing step
# or leaves no pending record is a FAIL. Nothing here has run on the pinned R19
# tuple: this is prep, not a proof.
#
# Usage:
#   negatives-run.sh <stale-head|unadmitted-revision|failed-compile|failed-commit|all>
#   negatives-run.sh <name|all> --print-plan    print the exact commands, run nothing
#   negatives-run.sh --selftest                 offline proof of this runner
#   negatives-run.sh --help
#
# Exit codes (the witness gates on `rc`, as the run-sheet rows do):
#   0  every requested negative passed every check
#   1  the read reach failed — no negative is judged (the code is named)
#   2  usage, or a value this runner needs is still `PIN AT FREEZE…` (named)
#   3  at least one requested negative failed a check (the check is named)
#
# Offline, `$0` CPU, no tuple, no browser, no Runtime, no pack, no network:
#   bash negatives-run.sh --selftest
#
# Refs: README.md §"Run-sheet row → artifact"; run-sheet A.2; plan.md:57;
#       live-proof.md §"Negative cases".
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=env.sh
. "$HERE/env.sh"

PY="${RF1_PYTHON:-python3}"
PLACEHOLDER_RE='^(PIN_AT_FREEZE|TO_BE_PINNED)'
NEG_NAMES=(stale-head unadmitted-revision failed-compile failed-commit)
RUN="${RF1_RUN:-}"
READ_CMD="${RF1_READ_CMD:-}"
REACH_FAILED=''
SELFTEST_DIR=''

usage() {
  cat <<EOF
RF.1 A.2 — the committed runner for the four LE-4 negatives

Usage:
  negatives-run.sh <stale-head|unadmitted-revision|failed-compile|failed-commit|all>
  negatives-run.sh <name|all> --print-plan   print the exact commands and stop
  negatives-run.sh --selftest                offline proof of this runner
  negatives-run.sh --help

Pins (env.sh; the freeze day supplies the invocation, not code):
  RF1_NEG_STALE_HEAD_CMD           the stale-head negative
  RF1_NEG_UNADMITTED_REVISION_CMD  the wrong/unadmitted-revision negative
  RF1_NEG_FAILED_COMPILE_CMD       the failed-compile negative
  RF1_NEG_FAILED_COMMIT_CMD        the failed-commit negative
  RF1_READ_CMD                     the read reach taken before and after each
                                   (default: committed code — $HERE/page-adapter.mjs reads)

This run's own outputs (not pins; env.sh defaults them into \$RF1_RUN):
  RF1_NEG_<NAME>_DOC               the refusal document (default \$RF1_RUN/negative-<name>.json)
  <doc>-before.json / -after.json  the run's own read before and after the negative

Each pinned command must exit non-zero and print one JSON object naming the step
that failed (\`failed_step\`, or \`step\`/\`stage\`, top level or under \`error\`);
the failed-commit one must also name its pending record (\`pending_record\`).

Exit codes:
  0 all requested negatives passed · 1 the read reach failed ·
  2 usage or an un-re-pinned value · 3 a negative failed a check
EOF
}

# --- pins --------------------------------------------------------------------

env_value() { local n="$1"; eval "printf '%s' \"\${$n-}\""; }

var_prefix() {
  case "$1" in
    stale-head) printf 'STALE_HEAD' ;;
    unadmitted-revision) printf 'UNADMITTED_REVISION' ;;
    failed-compile) printf 'FAILED_COMPILE' ;;
    failed-commit) printf 'FAILED_COMMIT' ;;
    *) return 1 ;;
  esac
}

neg_cmd_var() { printf 'RF1_NEG_%s_CMD' "$(var_prefix "$1")"; }
neg_doc_var() { printf 'RF1_NEG_%s_DOC' "$(var_prefix "$1")"; }
neg_cmd() { env_value "$(neg_cmd_var "$1")"; }

# The negative's refusal document is this run's own output (like RF1_RECEIPT),
# so an unset pin falls back to its default rather than refusing: only an
# un-re-pinned CMD is refused.
neg_doc() {
  local v d
  d="$(env_value "$(neg_doc_var "$1")")"
  [ -n "$d" ] || d="$RUN/negative-$1.json"
  printf '%s' "$d"
}

# The step of the negative being issued: the refusal must name this, not merely
# some step (plan.md:57 — "each … say which step failed"). The tokens are stems
# matched as substrings, so the tuple's own spelling of the step still counts
# ("admi" is admission / admitted / unadmitted).
step_tokens() {
  case "$1" in
    stale-head) printf 'head' ;;
    unadmitted-revision) printf 'admi revision ref' ;;
    failed-compile) printf 'compile' ;;
    failed-commit) printf 'commit' ;;
  esac
}

names_for() {
  if [ "$1" = all ]; then printf '%s\n' "${NEG_NAMES[@]}"; else printf '%s\n' "$1"; fi
}

is_known_negative() {
  local n
  for n in "${NEG_NAMES[@]}"; do [ "$n" = "$1" ] && return 0; done
  return 1
}

pin_source() {
  case "$1" in
    RF1_RUN) printf '%s' 'env.sh §"machine-local run paths" (report-small.md §"Files, PIDs, ports")' ;;
    RF1_READ_CMD) printf '%s' 'env.sh defaults it to committed code (page-adapter.mjs reads); re-pin only if the tuple moves the read reach' ;;
    *) printf '%s' 'report-small.md §"Negative cases" / live-proof.md §"Negative cases" — the run9 negative commands are machine-local; no committed source fixes the tuple-specific invocation (the same class as RF1_CHAT_CMD)' ;;
  esac
}

refuse_pins() {
  local missing=() name value
  for name in "$@"; do
    value="$(env_value "$name")"
    if [ -z "$value" ] || printf '%s' "$value" | grep -Eq "$PLACEHOLDER_RE"; then missing+=("$name"); fi
  done
  if [ "${#missing[@]}" -eq 0 ]; then return 0; fi
  printf 'negatives-run: refusing to run — %s value(s) this runner needs are still PIN AT FREEZE\n' "${#missing[@]}" >&2
  for name in "${missing[@]}"; do
    printf '  %s = %s\n    source: %s\n' "$name" "$(env_value "$name")" "$(pin_source "$name")" >&2
  done
  printf '  fix: re-pin these in rf1-harness/env.sh on the freeze-day host, then re-run.\n' >&2
  printf '  ref: rf1-harness/README.md §"Pins to set at freeze";\n' >&2
  printf '       releases/19/evidence/molten-witness-run-sheet.md §"Checks that are not yet turnkey" (A.2)\n' >&2
  return 2
}

# --- the run's own read ------------------------------------------------------

# One run's own read, in the contract read-run.sh writes from: one JSON object
# {receipt, history, refs}, a non-empty history of rows and the accepted
# revision of this run. A read that is not that is the reach failing (exit 1),
# never a read the checks silently skip.
read_shape_ok() {
  "$PY" - "$1" >&2 <<'PY'
import json, sys
from pathlib import Path

path = sys.argv[1]
try:
    doc = json.loads(Path(path).read_text())
except Exception as exc:
    print(f"{path}: not one JSON object: {exc}")
    raise SystemExit(1)
if not isinstance(doc, dict):
    print(f"{path}: not a JSON object")
    raise SystemExit(1)
history = doc.get("history")
if not isinstance(history, list) or not history:
    print(f"{path}: history is not a non-empty array of rows")
    raise SystemExit(1)
if not all(isinstance(r, dict) and r.get("revision_id") and r.get("publication_id") for r in history):
    print(f"{path}: a history row is missing revision_id or publication_id")
    raise SystemExit(1)
accepted = (((doc.get("receipt") or {}).get("receipt") or {}).get("result") or {}).get("accepted_revision_id")
if not accepted:
    print(f"{path}: no receipt.receipt.result.accepted_revision_id — not this run's own accepted read")
    raise SystemExit(1)
raise SystemExit(0)
PY
}

run_read() {
  local out="$1" err rc=0
  err="$(mktemp)"
  sh -c "$READ_CMD" >"$out" 2>"$err" || rc=$?
  if [ "$rc" -ne 0 ]; then
    printf 'negatives-run: the read reach exited %s — no negative is judged: %s\n' "$rc" "$READ_CMD" >&2
    tail -n 8 "$err" >&2
    rm -f "$err"
    return 1
  fi
  rm -f "$err"
  if ! read_shape_ok "$out"; then
    printf 'negatives-run: the read reach printed no read of this run (%s) — no negative is judged\n' "$READ_CMD" >&2
    return 1
  fi
  return 0
}

# --- the checks, per negative ------------------------------------------------

# Every check is named, prints exactly one ok/FAIL line and a wrong fact must
# turn its own line into FAIL. The result document is the negative's own record:
# its command, its reads, the failing step it named, the head and the row count
# on both sides, every check, and every failure.
check_negative() {
  local name="$1" doc="$2" before="$3" after="$4" neg_rc="$5" out="$6" rc=0
  "$PY" - "$name" "$doc" "$before" "$after" "$neg_rc" "$out" "$RUN" "$(step_tokens "$name")" <<'PY' || rc=$?
import json
import sys
from pathlib import Path

name, doc_path, before_path, after_path, neg_rc, out_path, run_dir, tokens = sys.argv[1:9]
tokens = tokens.split()
checks: dict[str, bool] = {}
failures: list[tuple[str, str]] = []
failing_step = None


def check(nm: str, ok: bool, detail: str = "") -> bool:
    checks[nm] = bool(ok)
    print(f"{'ok   ' if ok else 'FAIL '} {nm}{' — ' + detail if detail and not ok else ''}", file=sys.stderr)
    if not ok:
        failures.append((nm, detail))
    return bool(ok)


def load(path: str):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return None


before = load(before_path) or {}
after = load(after_path) or {}
before_rows = before.get("history") or []
after_rows = after.get("history") or []


def finish() -> None:
    result = {
        "name": name,
        "ok": not failures,
        "command": {"exit": neg_rc},
        "document": doc_path,
        "reads": {"before": before_path, "after": after_path},
        "expected_step_tokens": tokens,
        "failing_step": failing_step,
        "head": {"before": head_before, "after": head_after},
        "rows": {"before": len(before_rows), "after": len(after_rows)},
        "checks": checks,
        "failures": [{"check": n, "detail": d} for n, d in failures],
    }
    Path(out_path).write_text(json.dumps(result, indent=1) + "\n")
    raise SystemExit(3 if failures else 0)


check("command_refused", neg_rc != "0", f"the negative exited {neg_rc} — a silent success, not a refusal")

text = ""
try:
    text = Path(doc_path).read_text()
except OSError:
    pass
check("document_present", bool(text.strip()), f"no refusal document at {doc_path}")

document = None
try:
    document = json.loads(text) if text.strip() else None
except Exception as exc:  # noqa: BLE001 — a non-JSON refusal is a FAIL, not a crash
    document = None
    check("document_json", False, f"{doc_path} is not one JSON object: {exc}")
else:
    if text.strip():
        check("document_json", isinstance(document, dict), f"{doc_path} is not one JSON object")

if not isinstance(document, dict):
    # Nothing below can be read off a document that is not there or not JSON:
    # the head/row facts are still reported, so the record says what was seen.
    head_before = (before_rows[-1] or {}).get("revision_id") if before_rows else None
    head_after = (after_rows[-1] or {}).get("revision_id") if after_rows else None
    finish()

error_block = document.get("error") if isinstance(document.get("error"), dict) else {}


def first_string(*values):
    for value in values:
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


failing_step = first_string(
    document.get("failed_step"),
    document.get("step"),
    document.get("stage"),
    error_block.get("failed_step"),
    error_block.get("step"),
    error_block.get("stage"),
)
check(
    "step_named",
    bool(failing_step),
    "the refusal does not name which step failed (failed_step, or step/stage, top level or under error)",
)
if failing_step:
    named = failing_step.lower()
    check(
        "step_is_expected",
        any(token in named for token in tokens),
        f"the refusal names {failing_step!r}; the {name} negative's own step is named by {tokens}",
    )

head_before = (before_rows[-1] or {}).get("revision_id") if before_rows else None
head_after = (after_rows[-1] or {}).get("revision_id") if after_rows else None
accepted = (((before.get("receipt") or {}).get("receipt") or {}).get("result") or {}).get("accepted_revision_id")
check(
    "head_matches_accepted",
    bool(accepted) and accepted == head_before,
    f"the pre-negative read's head is {head_before!r}, this run's accepted revision is {accepted!r}",
)
check(
    "head_unchanged",
    head_before is not None and head_after == head_before,
    f"the head moved: {head_before!r} -> {head_after!r}",
)


def row_key(row: dict) -> tuple:
    return (row.get("revision_id"), row.get("publication_id"))


before_keys = [row_key(r) for r in before_rows]
after_keys = [row_key(r) for r in after_rows]
lost = [k for k in before_keys if k not in after_keys]
added = [k for k in after_keys if k not in before_keys]
check(
    "rows_retained",
    before_keys == after_keys,
    f"{len(lost)} row(s) lost (first {lost[0] if lost else None}), {len(added)} row(s) added "
    f"(a partial commit): {len(before_keys)} -> {len(after_keys)}",
)

if name == "failed-commit":
    pending = document.get("pending_record", document.get("pending_record_path", document.get("pending")))
    if isinstance(pending, dict):
        pending = pending.get("path") or pending.get("id") or pending.get("name")
    pending = pending.strip() if isinstance(pending, str) and pending.strip() else None
    check(
        "pending_record_named",
        bool(pending),
        "the failed commit names no recoverable pending record (pending_record)",
    )
    if pending:
        candidates = [Path(pending)] if Path(pending).is_absolute() else [Path(run_dir) / pending, Path(pending)]
        check(
            "pending_record_exists",
            any(c.exists() for c in candidates),
            f"the pending record {pending!r} is not at {candidates[0]}",
        )

finish()
PY
  return "$rc"
}

# --- one negative, and the requested set -------------------------------------

run_one() {
  local name="$1" doc before after cmd neg_rc=0 check_rc=0
  doc="$(neg_doc "$name")"
  before="${doc%.json}-before.json"
  after="${doc%.json}-after.json"
  cmd="$(neg_cmd "$name")"
  mkdir -p "$RUN"
  run_read "$before" || return 1
  printf 'negatives-run: %s — issuing %s\n' "$name" "$cmd" >&2
  # The negative's own exit code is a check (command_refused), not this
  # function's; only a failed read (1) and a failed check (3) travel outwards.
  sh -c "$cmd" >"$doc" 2>"${doc%.json}.stderr" || neg_rc=$?
  run_read "$after" || return 1
  check_negative "$name" "$doc" "$before" "$after" "$neg_rc" "$RUN/negative-$name-result.json" || check_rc=$?
  return "$check_rc"
}

emit_document() {
  local rc=0
  RF1_NEG_REACH_FAILED="$REACH_FAILED" "$PY" - "$RUN" "$@" <<'PY' || rc=$?
import json
import os
import sys
from pathlib import Path

run_dir = Path(sys.argv[1])
requested = list(sys.argv[2:])
reach_failed = os.environ.get("RF1_NEG_REACH_FAILED") or None
negatives = []
for name in requested:
    result = run_dir / f"negative-{name}-result.json"
    if result.exists():
        negatives.append(json.loads(result.read_text()))
    else:
        negatives.append({"name": name, "ok": False, "reached": False,
                          "detail": "not judged: the read reach failed first"})
document = {
    "runner": "rf1-harness/negatives-run.sh",
    "row": "78/RF.1 A.2",
    "requested": requested,
    "reach": {"failed": bool(reach_failed), "negative": reach_failed},
    "negatives": negatives,
}
print(json.dumps(document, indent=1))
if reach_failed:
    raise SystemExit(1)
raise SystemExit(0 if all(n.get("ok") for n in negatives) else 3)
PY
  return "$rc"
}

run_requested() {
  local requested="$1" name rc=0
  REACH_FAILED=''
  printf 'RF.1 A.2 — the four LE-4 negatives (%s)\n' "$requested" >&2
  for name in $(names_for "$requested"); do
    rc=0
    run_one "$name" || rc=$?
    if [ "$rc" -eq 1 ]; then REACH_FAILED="$name"; break; fi
  done
  emit_document $(names_for "$requested")
}

# --- the plan ----------------------------------------------------------------

pending_checks() {
  if [ "$1" = failed-commit ]; then printf ' pending_record_named pending_record_exists'; fi
  return 0
}

print_plan() {
  local name doc
  printf 'RF.1 A.2 — the LE-4 negatives (%s)\n' "$1"
  for name in $(names_for "$1"); do
    doc="$(neg_doc "$name")"
    printf '\n  negative       %s\n' "$name"
    printf '  read (before)  %s\n                 > %s\n' "$READ_CMD" "${doc%.json}-before.json"
    printf '  command        %s\n' "$(neg_cmd "$name")"
    printf '  document       %s\n' "$doc"
    printf '  read (after)   %s\n                 > %s\n' "$READ_CMD" "${doc%.json}-after.json"
    printf '  result         %s/negative-%s-result.json\n' "$RUN" "$name"
    printf '  step tokens    %s\n' "$(step_tokens "$name")"
    printf '  checks         command_refused document_present document_json step_named step_is_expected head_matches_accepted head_unchanged rows_retained%s\n' \
      "$(pending_checks "$name")"
  done
  printf '\n  --print-plan runs none of the above. Exit codes: 0 pass · 1 the read reach failed · 2 un-re-pinned value · 3 a negative failed.\n'
}

# --- selftest ----------------------------------------------------------------

# Offline, `$0` CPU: a stub read reach stands in for the run's own page read and
# a stub negative command for the pinned invocations, and every check is driven
# with the fact wrong, one scenario per check — a check that cannot fail ends
# this self-test on FAIL.
selftest() {
  local n=0 failed=0
  local evidence="$HERE/../live-proof-final"
  local RC=0 plan plan1
  SELFTEST_DIR="$(mktemp -d)"
  local dir="$SELFTEST_DIR"
  trap 'rm -rf "$SELFTEST_DIR"' EXIT
  check() {
    n=$((n + 1))
    if eval "$2"; then printf 'ok    %s\n' "$1"
    else printf 'FAIL  %s\n' "$1"; failed=$((failed + 1)); fi
  }

  # The pinned negative command: one JSON refusal document, a non-zero exit,
  # FAKE_NEG_MODE picking which fact is wrong.
  cat >"$dir/neg.sh" <<'STUB'
#!/usr/bin/env bash
step="${1:-step}"
case "${FAKE_NEG_MODE:-ok}" in
  empty) exit "${FAKE_NEG_RC:-1}" ;;
  notjson) printf 'refused at %s\n' "$step"; exit "${FAKE_NEG_RC:-1}" ;;
  nostep) printf '{"error":{"message":"refused"}}\n'; exit "${FAKE_NEG_RC:-1}" ;;
  badstep) printf '{"failed_step":"an-unrelated-stage"}\n'; exit "${FAKE_NEG_RC:-1}" ;;
  pending-missing)
    printf '{"failed_step":"%s","pending_record":"%s/absent-pending.json"}\n' "$step" "${RF1_RUN:-/nonexistent}"
    exit "${FAKE_NEG_RC:-1}" ;;
  *)
    if [ -n "${FAKE_PENDING:-}" ]; then
      printf '{"failed_step":"%s","pending_record":"%s"}\n' "$step" "$FAKE_PENDING"
    else
      printf '{"failed_step":"%s"}\n' "$step"
    fi
    exit "${FAKE_NEG_RC:-1}" ;;
esac
STUB
  chmod +x "$dir/neg.sh"

  # The read reach: the committed accepted run's own three reads, with the call
  # counted so the pre read stays this run's own accepted read and FAKE_READ_MODE
  # moves the head or drops a row on the post read.
  cat >"$dir/read.sh" <<STUB
#!/usr/bin/env bash
set -euo pipefail
count_file="\$RF1_SELFTEST_COUNT"
n=0
[ -f "\$count_file" ] && n="\$(cat "\$count_file")"
printf '%s' "\$((n + 1))" >"\$count_file"
case "\${FAKE_READ_FAIL:-}" in
  die) printf 'the page is gone\n' >&2; exit 7 ;;
  notjson) printf 'not json\n'; exit 0 ;;
esac
mode="\${FAKE_READ_MODE:-ok}"
[ "\$n" -gt 0 ] || mode=ok
"$PY" - "$evidence" "\$mode" "\${FAKE_RECEIPT_MISMATCH:-}" <<'PYEOF'
import json, sys
from pathlib import Path
d = Path(sys.argv[1]); mode = sys.argv[2]; mismatch = sys.argv[3]
read = lambda n: json.loads((d / n).read_text())
receipt = read("commit-small1-receipt.json")
hist = read("rows-after-commit.json")
if mode == "head-moved":
    hist = hist + [{"revision_id": "authoring-parent-revision-moved-by-the-negative",
                    "publication_id": "txn-00000000000000000000000000000neg"}]
elif mode == "row-dropped":
    hist = hist[:-1]
if mismatch:
    # the accepted read of a run whose head is not the revision it accepted
    receipt["receipt"]["result"]["accepted_revision_id"] = "authoring-parent-revision-some-other-run"
print(json.dumps({"receipt": receipt, "history": hist, "refs": read("refs-small1.json")}))
PYEOF
STUB
  chmod +x "$dir/read.sh"

  # The stub pins every scenario runs with. The document pins are passed EMPTY
  # on purpose: this self-test itself sourced env.sh, so they are exported at
  # the outer run directory, and empty is the documented fallback to the child's
  # own $RF1_RUN.
  local -a stub_env=(
    RF1_READ_CMD="bash $dir/read.sh"
    RF1_NEG_STALE_HEAD_CMD="$dir/neg.sh expected_head"
    RF1_NEG_UNADMITTED_REVISION_CMD="$dir/neg.sh admission"
    RF1_NEG_FAILED_COMPILE_CMD="$dir/neg.sh compile"
    RF1_NEG_FAILED_COMMIT_CMD="$dir/neg.sh commit"
    RF1_NEG_STALE_HEAD_DOC=
    RF1_NEG_UNADMITTED_REVISION_DOC=
    RF1_NEG_FAILED_COMPILE_DOC=
    RF1_NEG_FAILED_COMMIT_DOC=
  )

  # scenario <name> <requested> [FAKE_*/pin assignments...]: runs this runner as
  # a real child process, because the run-sheet calls it that way.
  scenario() {
    local name="$1" requested="$2"
    shift 2
    local d="$dir/$name"
    mkdir -p "$d"
    printf '{"staged":"the failed commit"}\n' >"$d/pending.json"
    RC=0
    env RF1_RUN="$d" RF1_SELFTEST_COUNT="$d/count" FAKE_PENDING="$d/pending.json" \
      "${stub_env[@]}" "$@" \
      bash "$HERE/negatives-run.sh" "$requested" >"$d/out.json" 2>"$d/log" || RC=$?
  }

  # 1-4: the argv surface. Each child's exit code is captured, because `check`
  # runs `eval` and would otherwise read its own status instead of the child's.
  bash "$HERE/negatives-run.sh" --help >/dev/null 2>&1 || RC=$?
  check '--help exits 0' '[ "$RC" -eq 0 ]'
  RC=0; bash "$HERE/negatives-run.sh" >/dev/null 2>&1 || RC=$?
  check 'no argument exits 2 (usage)' '[ "$RC" -eq 2 ]'
  RC=0; bash "$HERE/negatives-run.sh" --nope >/dev/null 2>&1 || RC=$?
  check 'an unknown argument exits 2' '[ "$RC" -eq 2 ]'
  RC=0; bash "$HERE/negatives-run.sh" stale-head-typo >/dev/null 2>&1 || RC=$?
  check 'an unknown negative name exits 2' '[ "$RC" -eq 2 ]'

  # 5-7: the plan, which must print the pinned commands and run nothing.
  RC=0
  plan="$(env RF1_RUN="$dir/plan" "${stub_env[@]}" bash "$HERE/negatives-run.sh" all --print-plan)" || RC=$?
  check '--print-plan prints the four pinned commands, one per negative' \
    '[ "$RC" -eq 0 ] && [ "$(printf %s "$plan" | grep -c "neg.sh")" -eq 4 ]'
  check '--print-plan runs nothing — no read taken and no document written' \
    '[ ! -e "$dir/plan/count" ] && [ ! -e "$dir/plan/negative-stale-head.json" ]'
  RC=0
  plan1="$(env RF1_RUN="$dir/plan" "${stub_env[@]}" bash "$HERE/negatives-run.sh" failed-compile --print-plan)" || RC=$?
  check '--print-plan of one negative prints only that negative' \
    '[ "$RC" -eq 0 ] && printf %s "$plan1" | grep -q compile && ! printf %s "$plan1" | grep -q stale-head'

  # 8-9: refusals that must not run the reach or the negative.
  scenario placeholder-negative stale-head 'RF1_NEG_STALE_HEAD_CMD=PIN_AT_FREEZE_stale_head_cmd'
  check 'an un-re-pinned negative command exits 2 naming the pin, and runs nothing' \
    '[ "$RC" -eq 2 ] && grep -q RF1_NEG_STALE_HEAD_CMD "$dir/placeholder-negative/log" && [ ! -e "$dir/placeholder-negative/count" ]'
  scenario placeholder-read stale-head 'RF1_READ_CMD=PIN_AT_FREEZE_the_read_reach'
  check 'an un-re-pinned read reach exits 2 naming RF1_READ_CMD' \
    '[ "$RC" -eq 2 ] && grep -q RF1_READ_CMD "$dir/placeholder-read/log"'

  # 10-11: the happy set, end to end.
  scenario happy all
  check 'all four negatives pass their checks and exit 0' '[ "$RC" -eq 0 ]'
  cat >"$dir/doc_check.py" <<'PYEOF'
import json, sys
d = json.load(open(sys.argv[1]))
assert d["runner"] == "rf1-harness/negatives-run.sh", d["runner"]
assert d["row"] == "78/RF.1 A.2", d["row"]
assert d["reach"] == {"failed": False, "negative": None}, d["reach"]
assert [n["name"] for n in d["negatives"]] == ["stale-head", "unadmitted-revision", "failed-compile", "failed-commit"]
for n in d["negatives"]:
    assert n["ok"] is True, n
    assert n["reads"]["before"].endswith(f"negative-{n['name']}-before.json"), n["reads"]
    assert n["reads"]["after"].endswith(f"negative-{n['name']}-after.json"), n["reads"]
    assert n["command"]["exit"] != 0, n["command"]
    assert n["failing_step"], n
    assert n["head"]["before"] and n["head"]["before"] == n["head"]["after"], n["head"]
    assert n["rows"]["before"] == n["rows"]["after"] > 0, n["rows"]
    assert n["checks"]["step_named"] and n["checks"]["step_is_expected"], n["checks"]
    assert n["checks"]["head_unchanged"] and n["checks"]["rows_retained"], n["checks"]
    if n["name"] == "failed-commit":
        assert n["checks"]["pending_record_named"] and n["checks"]["pending_record_exists"], n["checks"]
PYEOF
  check 'the document reports every negative with its reads, failing step, head and row count' \
    "python3 \"$dir/doc_check.py\" \"$dir/happy/out.json\""

  # 12-22: one scenario per check, each proved able to fail by its own mutation.
  scenario head-moved all 'FAKE_READ_MODE=head-moved'
  check 'a negative that moves the head exits 3 naming head_unchanged' \
    '[ "$RC" -eq 3 ] && grep -q head_unchanged "$dir/head-moved/log"'
  scenario row-dropped all 'FAKE_READ_MODE=row-dropped'
  check 'a negative that drops a row exits 3 naming rows_retained' \
    '[ "$RC" -eq 3 ] && grep -q rows_retained "$dir/row-dropped/log"'
  scenario step-unnamed all 'FAKE_NEG_MODE=nostep'
  check 'a refusal that omits the failing step exits 3 naming step_named' \
    '[ "$RC" -eq 3 ] && grep -q step_named "$dir/step-unnamed/log"'
  scenario wrong-step all 'FAKE_NEG_MODE=badstep'
  check 'a refusal that names another step exits 3 naming step_is_expected' \
    '[ "$RC" -eq 3 ] && grep -q step_is_expected "$dir/wrong-step/log"'
  scenario pending-missing failed-commit 'FAKE_NEG_MODE=pending-missing'
  check 'a failed commit whose pending record is not there exits 3 naming pending_record_exists' \
    '[ "$RC" -eq 3 ] && grep -q pending_record_exists "$dir/pending-missing/log"'
  scenario pending-unnamed failed-commit 'FAKE_PENDING='
  check 'a failed commit that names no pending record exits 3 naming pending_record_named' \
    '[ "$RC" -eq 3 ] && grep -q pending_record_named "$dir/pending-unnamed/log"'
  scenario no-document all 'FAKE_NEG_MODE=empty'
  check 'a negative that prints no document exits 3 naming document_present' \
    '[ "$RC" -eq 3 ] && grep -q document_present "$dir/no-document/log"'
  scenario bad-json all 'FAKE_NEG_MODE=notjson'
  check 'a negative that prints non-JSON exits 3 naming document_json' \
    '[ "$RC" -eq 3 ] && grep -q document_json "$dir/bad-json/log"'
  scenario silent-success all 'FAKE_NEG_RC=0'
  check 'a negative that exits 0 is refused as a silent success (command_refused)' \
    '[ "$RC" -eq 3 ] && grep -q command_refused "$dir/silent-success/log"'
  scenario reach-died all 'FAKE_READ_FAIL=die'
  check 'a read reach that exits 7 exits 1 naming the code, and no negative ran' \
    '[ "$RC" -eq 1 ] && grep -q "the read reach exited 7" "$dir/reach-died/log" && [ ! -e "$dir/reach-died/negative-stale-head.json" ]'
  scenario reach-notjson all 'FAKE_READ_FAIL=notjson'
  check 'a read reach that prints non-JSON exits 1 naming the read' \
    '[ "$RC" -eq 1 ] && grep -q "not one JSON object" "$dir/reach-notjson/log"'
  scenario accepted-mismatch all 'FAKE_RECEIPT_MISMATCH=1'
  check 'a read whose accepted revision is not its own head exits 3 naming head_matches_accepted' \
    '[ "$RC" -eq 3 ] && grep -q head_matches_accepted "$dir/accepted-mismatch/log"'

  printf 'negatives-run selftest: %s assertions, %s bad\n' "$n" "$failed"
  [ "$failed" -eq 0 ] || { printf 'negatives-run selftest: FAILED\n'; return 1; }
  printf 'negatives-run selftest: OK\n'
  return 0
}

# --- main --------------------------------------------------------------------

main() {
  local mode='' requested='' print_plan=0 name
  while [ $# -gt 0 ]; do
    case "$1" in
      --print-plan) print_plan=1 ;;
      --selftest) mode=selftest ;;
      -h | --help) usage; return 0 ;;
      -*)
        printf 'negatives-run: unknown argument %s\n\n' "$1" >&2
        usage >&2
        return 2
        ;;
      *)
        if [ -n "$requested" ]; then
          printf 'negatives-run: one negative name (or all) at a time\n\n' >&2
          usage >&2
          return 2
        fi
        requested="$1"
        ;;
    esac
    shift
  done

  if [ "$mode" = selftest ]; then
    if [ -n "$requested" ]; then
      printf 'negatives-run: --selftest takes no negative name\n' >&2
      return 2
    fi
    selftest
    return $?
  fi

  if [ -z "$requested" ]; then
    usage >&2
    return 2
  fi
  if [ "$requested" != all ] && ! is_known_negative "$requested"; then
    printf 'negatives-run: unknown negative %s\n\n' "$requested" >&2
    usage >&2
    return 2
  fi

  if [ "$print_plan" = 1 ]; then
    print_plan "$requested"
    return 0
  fi

  local needed=(RF1_RUN RF1_READ_CMD) name doc_var doc_value
  for name in $(names_for "$requested"); do
    needed+=("$(neg_cmd_var "$name")")
    # The document is this run's own output, so unset is fine (it falls back to
    # the default); a placeholder is not, and is refused by name.
    doc_var="$(neg_doc_var "$name")"
    doc_value="$(env_value "$doc_var")"
    [ -n "$doc_value" ] && needed+=("$doc_var")
  done
  refuse_pins "${needed[@]}" || return 2

  run_requested "$requested"
}

main "$@"
