#!/usr/bin/env bash
# RF.1 A.1 step 5 — write this run's own three reads where the gate expects them.
#
# Run-sheet A.1 step 5 ("read the open editor (no reload) and the post-commit
# live `Timeline.open`/history read") had no committed command. `acceptance-route.sh`
# gates on `RF1_RECEIPT` / `RF1_HISTORY` / `RF1_REFS`, so a witness who did not
# hand-write three consistent files got the gate's exit 2 — a refusal, never a
# result — and a witness who hand-wrote an inconsistent set could reach the gate
# with reads that were not one run's own. This runner is that command.
#
# WHAT IT DOES
#   Runs the pinned reach (`RF1_READ_CMD`, default the committed page adapter's
#   `reads`), which prints ONE JSON object `{ receipt, history, refs }` — the open
#   page's own accepted response, post-commit history read and admitted-live-refs
#   read. It then writes those three reads at `RF1_RECEIPT` / `RF1_HISTORY` /
#   `RF1_REFS`, and only after proving they are one run's own, mutually consistent
#   reads in the shape `outcome-checks.py` consumes. A read that fails a check is
#   refused; nothing is written.
#
# EXIT CODES
#   0  the three reads are written at their paths and consistent
#   1  the reach command failed (its own exit code and stderr tail are named)
#   2  the reach is un-re-pinned, or an output path is unset (named)
#   3  the reads are not this run's own / not in the gate's shape (check named)
#
# Offline, `$0` CPU, loopback only, no tuple, no browser, no Runtime, no network:
#   bash read-run.sh --selftest
#   bash read-run.sh --print-plan
#
# Refs: README.md §"Run-sheet row → artifact"; run-sheet A.1 step 5.
set -u

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${RF1_PYTHON:-python3}"
PLACEHOLDER_RE='^(PIN_AT_FREEZE|TO_BE_PINNED)'
READ_CMD="${RF1_READ_CMD-node "$HERE/page-adapter.mjs" reads}"
RECEIPT="${RF1_RECEIPT:-}"
HISTORY="${RF1_HISTORY:-}"
REFS="${RF1_REFS:-}"

usage() {
  cat <<EOF
RF.1 A.1 step 5 — the committed read runner behind the run-sheet's read step

Usage:
  read-run.sh --apply [--print-plan]   run the reach and write this run's three reads
  read-run.sh --print-plan             print the plan (JSON) and stop
  read-run.sh --selftest               offline proof of this runner
  read-run.sh --help

Pins (env.sh):
  RF1_READ_CMD   the reach: a command printing one JSON object {receipt,history,refs}
                 (default: a committed reach — node $HERE/page-adapter.mjs reads)
  RF1_READS_JS   the page expression that reach evaluates (read by the driver)
  RF1_RECEIPT    where this run's accepted response is written  (gate input)
  RF1_HISTORY    where this run's post-commit history read is written (gate input)
  RF1_REFS       where this run's admitted-live-refs read is written  (gate input)

Exit codes:
  0 ok · 1 the reach failed · 2 un-re-pinned reach or unset output path · 3 reads refused
EOF
}

json_str() {
  "$PY" -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1"
}

print_plan() {
  local unrepinned=() name value
  for name in RF1_READ_CMD RF1_RECEIPT RF1_HISTORY RF1_REFS RF1_READS_JS; do
    value="$(eval "printf '%s' \"\${$name-}\"")"
    if [ -z "$value" ] || printf '%s' "$value" | grep -Eq "$PLACEHOLDER_RE"; then
      unrepinned+=("$name")
    fi
  done
  printf '{\n'
  printf '  "runner": "rf1-harness/read-run.sh",\n'
  printf '  "row": "78/RF.1 A.1 step 5",\n'
  printf '  "reach": {"cmd": %s, "contract": "one JSON object {receipt,history,refs} on stdout"},\n' "$(json_str "$READ_CMD")"
  printf '  "reads": {"receipt": %s, "history": %s, "refs": %s},\n' \
    "$(json_str "$RECEIPT")" "$(json_str "$HISTORY")" "$(json_str "$REFS")"
  printf '  "checks": ["one_json_object", "receipt_shape", "history_rows", "refs_admitted", "new_row_is_this_receipt", "head_is_accepted_revision"],\n'
  printf '  "writes": "the three reads, and only after every check passes",\n'
  printf '  "pins": {"unrePinned": %s}\n' \
    "$("$PY" -c 'import json,sys; print(json.dumps(sys.argv[1:]))' ${unrepinned[@]+"${unrepinned[@]}"})"
  printf '}\n'
}

# One run's own three reads, checked in the gate's own terms and written only
# when every check passes. Borrows outcome-checks.py's field names so the two
# agree about what "this run's own receipt" means.
validate_and_write() {
  local json_file="$1"
  "$PY" - "$json_file" "$RECEIPT" "$HISTORY" "$REFS" <<'PY'
import json
import sys
from pathlib import Path

src, receipt_path, history_path, refs_path = sys.argv[1:5]
failures: list[tuple[str, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"{'ok   ' if ok else 'FAIL '} {name}{' — ' + detail if detail and not ok else ''}", file=sys.stderr)
    if not ok:
        failures.append((name, detail))
    return ok


try:
    document = json.loads(Path(src).read_text())
except Exception as exc:  # noqa: BLE001 — a non-JSON reach is a refusal, not a crash
    print(f"FAIL  one_json_object — the reach printed no single JSON object: {exc}", file=sys.stderr)
    print("read-run: refused — the reach printed no single JSON object; nothing written", file=sys.stderr)
    sys.exit(3)

check("one_json_object", isinstance(document, dict), f"got {type(document).__name__}")

receipt = document.get("receipt") if isinstance(document, dict) else None
history = document.get("history") if isinstance(document, dict) else None
refs = document.get("refs") if isinstance(document, dict) else None

receipt_block = receipt.get("receipt") if isinstance(receipt, dict) else None
result_block = receipt_block.get("result") if isinstance(receipt_block, dict) else None
check(
    "receipt_shape",
    isinstance(receipt, dict)
    and isinstance(receipt_block, dict)
    and isinstance(result_block, dict)
    and bool(receipt_block.get("receipt_id"))
    and "ok" in receipt
    and "status" in receipt,
    "the accepted response must carry ok, status, receipt.receipt_id and receipt.result",
)

rows_ok = isinstance(history, list) and len(history) > 0
if rows_ok:
    rows_ok = all(isinstance(r, dict) and r.get("revision_id") and r.get("publication_id") for r in history)
check("history_rows", rows_ok, "the post-commit history read must be a non-empty array of {revision_id, publication_id}")

refs_ok = isinstance(refs, dict) and len(refs) > 0
if refs_ok:
    refs_ok = all(
        isinstance(v, dict) and all(v.get(k) for k in ("id", "packId", "revision", "kind")) for v in refs.values()
    )
check(
    "refs_admitted",
    refs_ok,
    "the admitted-live-refs read must be a non-empty object of {id, packId, revision, kind}",
)

accepted_publication = receipt_block.get("receipt_id") if isinstance(receipt_block, dict) else None
mirror = (receipt.get("data") or {}).get("accepted_publication_id") if isinstance(receipt, dict) else None
if isinstance(mirror, str) and accepted_publication and mirror != accepted_publication:
    check("new_row_is_this_receipt", False, f"the response mirrors {mirror!r} but its receipt id is {accepted_publication!r}")
else:
    head_row = history[-1] if isinstance(history, list) and history else {}
    check(
        "new_row_is_this_receipt",
        bool(accepted_publication) and head_row.get("publication_id") == accepted_publication,
        f"the last history row is {head_row.get('publication_id')!r}, the accepted publication is {accepted_publication!r}",
    )

accepted_revision = result_block.get("accepted_revision_id") if isinstance(result_block, dict) else None
head_row = history[-1] if isinstance(history, list) and history else {}
check(
    "head_is_accepted_revision",
    bool(accepted_revision) and head_row.get("revision_id") == accepted_revision,
    f"the last history row is {head_row.get('revision_id')!r}, the accepted revision is {accepted_revision!r}",
)

if failures:
    for name, detail in failures:
        print(f"read-run: refused — {name}: {detail or 'check failed'}", file=sys.stderr)
    print("read-run: nothing written; the gate would refuse exit 2 on a read this run did not write", file=sys.stderr)
    sys.exit(3)

for path, value in ((receipt_path, receipt), (history_path, history), (refs_path, refs)):
    Path(path).write_text(json.dumps(value, indent=1) + "\n")
print(f"read-run: wrote this run's own three reads — receipt {receipt_path}, history {history_path} ({len(history)} rows), refs {refs_path}", file=sys.stderr)
sys.exit(0)
PY
}

run_apply() {
  local tmp err rc
  if [ -z "$READ_CMD" ] || printf '%s' "$READ_CMD" | grep -Eq "$PLACEHOLDER_RE"; then
    printf 'read-run: RF1_READ_CMD is un-re-pinned — real mode needs the reach that reads the open editor.\n' >&2
    printf '  pin:    RF1_READ_CMD (default: a committed reach — node %s/page-adapter.mjs reads)\n' "$HERE" >&2
    printf '  source: report-small.md §"Files, PIDs, ports" — the run9 reads are machine-local; no committed source fixes the page expression (RF1_READS_JS).\n' >&2
    return 2
  fi
  local missing=() name value
  for name in RF1_RECEIPT RF1_HISTORY RF1_REFS; do
    value="$(eval "printf '%s' \"\${$name-}\"")"
    [ -n "$value" ] || missing+=("$name")
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    printf 'read-run: refusing — the gate input path(s) are unset: %s\n' "${missing[*]}" >&2
    printf '  env.sh defaults them into $RF1_RUN under the accepted run’s own names; set them, or point them here.\n' >&2
    return 2
  fi
  tmp="$(mktemp)"
  err="$(mktemp)"
  sh -c "$READ_CMD" >"$tmp" 2>"$err"
  rc=$?
  if [ "$rc" -ne 0 ]; then
    printf 'read-run: the reach exited %s — no reads written: %s\n' "$rc" "$READ_CMD" >&2
    tail -n 8 "$err" >&2
    rm -f "$tmp" "$err"
    return 1
  fi
  validate_and_write "$tmp"
  rc=$?
  rm -f "$tmp" "$err"
  return "$rc"
}

# --- selftest ----------------------------------------------------------------

# Each assertion runs this runner as a real child process, because the run-sheet
# calls it that way. Offline, $0 CPU: a stub reach prints the committed accepted
# run's own three reads, one mutation per check proves the check can fail, and
# the written reads are fed to the gate's own runner.
selftest() {
  local dir n=0 failed=0
  local evidence="$HERE/../live-proof-final"
  local plan help_rc nomode_rc flag_rc default_rc RC
  dir="$(mktemp -d)"
  check() {
    n=$((n + 1))
    if eval "$2"; then printf 'ok    %s\n' "$1"
    else printf 'FAIL  %s\n' "$1"; failed=$((failed + 1)); fi
  }
  # A reach: one JSON object on stdout, built from the committed reads.
  cat >"$dir/reach.sh" <<EOF
#!/usr/bin/env bash
exec python3 - "$evidence" <<'PYEOF'
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
read = lambda n: json.loads((d / n).read_text())
print(json.dumps({"receipt": read("commit-small1-receipt.json"),
                  "history": read("rows-after-commit.json"),
                  "refs": read("refs-small1.json")}))
PYEOF
EOF
  chmod +x "$dir/reach.sh"
  # Mutations of the same document, one per check.
  mutate() { # mutate <out.json> <python expression operating on doc>
    python3 - "$evidence" "$1" "$2" <<'PYEOF'
import json, sys
from pathlib import Path
d = Path(sys.argv[1]); out = Path(sys.argv[2]); expr = sys.argv[3]
read = lambda n: json.loads((d / n).read_text())
doc = {"receipt": read("commit-small1-receipt.json"),
       "history": read("rows-after-commit.json"),
       "refs": read("refs-small1.json")}
exec(expr)
out.write_text(json.dumps(doc))
PYEOF
  }
  # A reach that prints a given file, or exits non-zero.
  reach_for() { printf '#!/usr/bin/env bash\ncat %q\n' "$1"; }
  run_case() { # run_case <reach-file> [extra env assignments...] -> echoes rc; exports RC
    local reach="$1"; shift
    local -a envs=("RF1_READ_CMD=bash $reach")
    envs+=("RF1_RECEIPT=$dir/r.json" "RF1_HISTORY=$dir/h.json" "RF1_REFS=$dir/f.json")
    envs+=("$@")
    rm -f "$dir/r.json" "$dir/h.json" "$dir/f.json"
    ( cd "$dir" && env "${envs[@]}" bash "$HERE/read-run.sh" --apply >/dev/null 2>"$dir/stderr.txt" )
    RC=$?
  }

  # 1-3: the surface. Each child's exit code is captured, because `check` runs
  # `eval` and would otherwise read its own status instead of the child's.
  bash "$HERE/read-run.sh" --help >/dev/null 2>&1
  help_rc=$?
  check '--help exits 0' '[ "$help_rc" -eq 0 ]'
  bash "$HERE/read-run.sh" >/dev/null 2>&1
  nomode_rc=$?
  check 'no mode exits 2' '[ "$nomode_rc" -eq 2 ]'
  bash "$HERE/read-run.sh" --nope >/dev/null 2>&1
  flag_rc=$?
  check 'an unknown flag exits 2' '[ "$flag_rc" -eq 2 ]'
  plan="$(RF1_READ_CMD="$dir/reach.sh" RF1_RECEIPT="$dir/r.json" RF1_HISTORY="$dir/h.json" RF1_REFS="$dir/f.json" bash "$HERE/read-run.sh" --print-plan)"
  check '--print-plan prints the plan JSON with the three reads' \
    'printf %s "$plan" | python3 -c "import json,sys; d=json.load(sys.stdin); assert d[\"reads\"][\"receipt\"] and d[\"checks\"] and d[\"row\"]==\"78/RF.1 A.1 step 5\""'

  # 4-5: refusals that must not run the reach.
  run_case "$dir/reach.sh" 'RF1_READ_CMD=PIN_AT_FREEZE_the_read_reach'
  check 'an un-re-pinned RF1_READ_CMD exits 2 naming the pin' '[ "$RC" -eq 2 ] && grep -q RF1_READ_CMD "$dir/stderr.txt"'
  run_case "$dir/reach.sh" 'RF1_RECEIPT='
  check 'an unset gate input path exits 2 naming it' '[ "$RC" -eq 2 ] && grep -q RF1_RECEIPT "$dir/stderr.txt"'

  # 6: the happy path, end to end.
  run_case "$dir/reach.sh"
  check 'the committed accepted reads pass all six checks and exit 0' '[ "$RC" -eq 0 ]'
  check 'the three reads are written at the gate paths' \
    '[ -s "$dir/r.json" ] && [ -s "$dir/h.json" ] && [ -s "$dir/f.json" ]'
  cat >"$dir/check_written.py" <<'PYEOF'
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
r = json.loads((d / 'r.json').read_text())
h = json.loads((d / 'h.json').read_text())
f = json.loads((d / 'f.json').read_text())
assert h[-1]['publication_id'] == r['receipt']['receipt_id'], 'history head is not the accepted publication'
assert h[-1]['revision_id'] == r['receipt']['result']['accepted_revision_id'], 'history head is not the accepted revision'
assert sorted(f) == ['le4-cyan', 'le4-gold'], 'refs are not the admitted live refs'
PYEOF
  check 'the written reads are this run’s own (head is the accepted row and revision)' \
    "python3 \"$dir/check_written.py\" \"$dir\""
  check 'the gate’s own runner accepts the written reads (14 of 14)' \
    'python3 "$HERE/outcome-checks.py" --receipt "$dir/r.json" --history "$dir/h.json" --refs "$dir/f.json" >/dev/null 2>&1'
  rm -f "$dir/r.json" "$dir/h.json" "$dir/f.json"
  ( cd "$dir" && env -u RF1_READ_CMD -u RF1_PAGE_DRIVER RF1_RECEIPT="$dir/r.json" RF1_HISTORY="$dir/h.json" RF1_REFS="$dir/f.json" \
      bash "$HERE/read-run.sh" --apply >/dev/null 2>"$dir/stderr.txt" )
  default_rc=$?
  check 'the committed default reach refuses offline rather than inventing reads' \
    "[ \"\$default_rc\" -eq 1 ] && grep -q 'the reach exited' \"\$dir/stderr.txt\" && [ ! -e \"\$dir/r.json\" ]"

  # 7-12: one mutation per check, each refused with its own name, nothing written.
  local name expr expect
  while IFS='|' read -r name expr expect; do
    [ -n "$name" ] || continue
    mutate "$dir/mutated.json" "$expr"
    reach_for "$dir/mutated.json" >"$dir/reach-mut.sh"
    run_case "$dir/reach-mut.sh"
    check "$name exits 3 naming $expect, and writes nothing" \
      "[ \"\$RC\" -eq 3 ] && grep -q \"$expect\" \"\$dir/stderr.txt\" && [ ! -e \"\$dir/r.json\" ] && [ ! -e \"\$dir/h.json\" ] && [ ! -e \"\$dir/f.json\" ]"
  done <<'CASES'
history_rows|doc["history"] = {"not": "a list"}|history_rows
refs_admitted|doc["refs"] = {}|refs_admitted
refs_admitted|doc["refs"]["le4-gold"].pop("kind")|refs_admitted
new_row_is_this_receipt|doc["history"] = doc["history"][:-1]|new_row_is_this_receipt
head_is_accepted_revision|doc["history"][-1]["revision_id"] = "authoring-parent-revision-deadbeef"|head_is_accepted_revision
receipt_shape|doc["receipt"] = {}|receipt_shape
CASES

  # 13-14: a reach that fails, and a reach that prints no single JSON object.
  printf '#!/usr/bin/env bash\necho "the page is gone" >&2\nexit 7\n' >"$dir/reach-fail.sh"
  run_case "$dir/reach-fail.sh"
  check 'a reach that exits 7 exits 1, names the code and writes nothing' \
    '[ "$RC" -eq 1 ] && grep -q "exited 7" "$dir/stderr.txt" && [ ! -e "$dir/r.json" ]'
  printf '#!/usr/bin/env bash\nprintf "not json\\n"\n' >"$dir/reach-notjson.sh"
  run_case "$dir/reach-notjson.sh"
  check 'a reach that prints non-JSON is refused (exit 3, one_json_object) and writes nothing' \
    '[ "$RC" -eq 3 ] && grep -q one_json_object "$dir/stderr.txt" && [ ! -e "$dir/r.json" ]'

  rm -rf "$dir"
  printf 'read-run selftest: %s assertions, %s bad\n' "$n" "$failed"
  [ "$failed" -eq 0 ] || return 1
  printf 'read-run selftest: OK\n'
  return 0
}

main() {
  local mode='' print_plan=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --apply) mode=apply ;;
      --print-plan) print_plan=1 ;;
      --selftest) mode=selftest ;;
      -h|--help) usage; return 0 ;;
      *) printf 'read-run: unknown argument %s\n\n' "$1" >&2; usage >&2; return 2 ;;
    esac
    shift
  done
  case "$mode" in
    apply)
      if [ "$print_plan" = 1 ]; then print_plan; fi
      run_apply
      return $?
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
