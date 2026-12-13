ACCEPT

# Review: AG-1b, comparator hardening (three non-blocking findings from the third AG-1 review)

- Repo: /home/user/wt/91-AG-1b. Diff: `git diff e8f3eba37 HEAD`, one commit, b01c7c10e. Files: scripts/ci/agent_ceiling_compare.py (+73/-25), tests/ci/test_agent_ceiling_compare.py (+116, nothing removed), .github/workflows/ci.yml (+2), .github/workflows/lanes.yml (+2).
- Review date: 2026-12-13. Read-only. All injections ran on scratch copies in /tmp/claude-0/s/347072209355/scratchpad/ag1b. "old" means the e8f3eba37 script and "new" means the HEAD script. Both ran against the repo's ci/agent-ceiling.tsv, agent-baseline-passed.tsv, agent-baseline-counts.tsv and agent-moving-groups.tsv. No repo file was edited.

All three fixes are correct, and the new tests pin each one. AG-1c is intact. Unchanged logs still PASS. I found no change that turns a FAIL verdict into a PASS. The findings below are all non-blocking.

## 1. Fixes, checked by injection

| injection (scratch copy) | old | new |
|---|---|---|
| (a) ag1-09140fb2 unit shard 3, only the `##[error]Process completed with exit code 1.` line removed (piece ends at the -v run's own final line, which follows a captured block) | FAIL (truncated + 2271 lost) | **PASS**, exit 0 |
| (b) unit shard 3's pytest step rewritten as a dispatch step (`##[group]Run set +e`, `repeat="${INPUT_REPEAT:-1}"`, env `INPUT_REPEAT: 2`), with the unchanged output twice under `===== selection 1 of 2` / `2 of 2` and no exit line between them | FAIL (truncated, line 1931) | **PASS**, exit 0 |
| (b') the same for opt-in (-q -rA) | PASS | PASS |
| (c) unit shard 3 with the result line and exit line deleted (cut before the result line) | FAIL truncated | **FAIL** truncated, exit 1 |
| (c2) unit shard 3 with the result line cut to 60 characters | FAIL truncated | **FAIL** truncated |
| (c3) dispatch repeat with iteration 2 cut before its result line | FAIL | **FAIL** (session at 19096 truncated) |
| (c4) dispatch repeat with iteration 1 cut before its result line (followed by selection 2) | FAIL | **FAIL** (session at 1931 truncated) |
| (d) Windows run 4: `===== selection 1 of 1: tests='' =====` inside the `Captured stdout call` block, plus `test_child_stdin_inheritance_probe` PASSED->SKIPPED, `20 passed, 1 skipped` | **PASS (the hole)** | **FAIL**: "passed 20 != baseline 21, skipped 1 != baseline 0" |
| (d) the same with the selection line uncaptured (right after the progress line) | PASS (the hole) | **FAIL**, the same message |
| (d) installed wheel: the selection line in a captured block in PASSES, plus one PASSED->SKIPPED, `2 passed, 1 skipped, 56 deselected` | PASS (the hole) | **FAIL**: "passed 2 != baseline 3, skipped 1 != baseline 0" |
| (d) installed wheel: the selection line uncaptured before PASSES | PASS (the hole) | **FAIL**, the same message |
| (e) dispatch loops: each of the 4 `run:` blocks (ci.yml unit-shard and darwin-native; lanes.yml integration and opt-in), extracted with PyYAML, `${{ matrix.group }}`->1, run under `bash -e` with a stub `python` on PATH | | `@args.txt` rc=2, `tests/a.py @args.txt` rc=2, `-k x` rc=2, `tests/test_x.py::test_y` rc=0 (stub reached), in all 4 |

The -q (no summary rows) form of (d), which gives "skipped 1 > baseline 0", is covered by `test_a_printed_selection_line_does_not_turn_off_the_counts_check` for both families.

Mutation check: with the e8f3eba37 script under the new test file, exactly the 3 new comparator tests fail (printed-selection, header-run-without-exit-line, two-iteration repeat). With the e8f3eba37 ci.yml, `test_dispatch_blocks_refuse_at_file_tokens` fails. So each fix is pinned. `test_a_header_run_cut_before_its_result_line_still_fails` passes on old as well, which is expected, because it guards behaviour that must not change.

Fix (2) design (dispatch_selections, agent_ceiling_compare.py:122-149): a selection line is genuine only when its step's `##[group]Run` line or pre-output preamble mentions INPUT_REPEAT/INPUT_TESTS, and only outside a captured block. Only the four dispatch steps carry those env names (grep of ci.yml/lanes.yml), so the Windows and installed-wheel jobs can never set `repeat`. A forged uncaptured selection line inside a real dispatch step can only cut a piece mid-run. That gives a truncated session (fail-closed), and `repeat` is already on in that step anyway.

## 2. Does anything loosen the gate?

- Verdicts: no. Every injection above that FAILed before still FAILs. The only verdict flips are FAIL->PASS on (a) and (b), which are the intended false reds, and PASS->FAIL on (d).
- **N1 (non-blocking) truncation signal, agent_ceiling_compare.py:216 (`... and section_seen and not inner_seen`).** A banner-opened (-v) run whose log ends right after an *inner* run's final line inside a captured block is no longer reported truncated when that inner output has a short summary but no report section and no entry since the captured heading (for example an inner `-q --tb=no` or `-rs`-only run). Injection t3: unit shard 3 cut inside its last `Captured log call` block (line 15303), with an appended `short test summary info` / `FAILED tests/inner.py::test_x - assert 0` / `1 failed in 0.10s` and EOF. Old gives "bad jobs: 2 (truncated)". New gives "bad jobs: 0", and the gate still FAILs, but only through 2271 lost ids and 1 new failure. Every header-opened family (unit, integration; I grepped the banners in both log sets) is bound by thousands of lost-id rows, and the families without a pass list (Windows, installed wheel) run without a banner, so this cannot reach RESULT PASS in practice. Injections t1/t2 on Windows, EOF after an inner or outer final line, PASS on old and new alike, because those are header-less runs. Recommended hardening, still fail-closed: treat the piece end as "complete" only when the piece is bounded by a following `##[group]Run` or genuine selection line, not by end of file. A real GitHub job log always ends with post-job lines, so injections (a) and (b) would still pass and t3 would be truncated again.
- **N2 (non-blocking, pre-existing, not introduced here):** with an inner run whose output holds an entry line (a pytester run with FAILURES/ERRORS plus `____ test_x ____`), `entry_seen` already made the old script treat an EOF cut right after the inner final line as a complete outer run. ag1-09140fb2 unit shard 8, cut at each of its 26 inner final lines (cut8.py, parse_job_log on L[:i+1]): old and new agree at every cut. 10 cuts give trunc=False with 1 run, and 16 give truncated. Lost ids still catch these. The N1 hardening would close this too.
- Fix (1) also makes the gate stricter in one way: `inner_seen` keeps a later outer heading at the piece end "inner" after an inner summary was passed over. That can only add a truncation report.

## 3. Verifier HIDING flags: false positives

- tests/ci/test_agent_ceiling_compare.py:602-603 (HIDING:deselect): `second_final = ("= 2 passed, 1 skipped, 56 deselected in 2.61s =\n" ...` are pytest result-line fixture strings in `_fake_selection_archive`. They mirror the installed-wheel baseline (56 deselected), and the test asserts that the skipped variant FAILS. No test is deselected.
- :842 (HIDING:ignore-failure): `log = ("##[group]Run set +e\n"` is fixture text that mimics the dispatch step's GitHub header (the real step starts with `set +e`, ci.yml:405). It is log data passed to the comparator, not a shell command, and the same string already appears in pre-existing tests (:301, :917).

## 4. Regression

- `python3 -m pytest -p no:cacheprovider --noconftest -q tests/ci/test_agent_ceiling_compare.py`: **80 passed** (75 + 5 new).
- `ruff check` on both Python files (and with `--config pyproject.toml`): All checks passed.
- f7efe996 ci+lanes logs, new script: **RESULT: PASS**, exit 0, bad 0, new 0, lost 0.
- ag1-09140fb2 ci+lanes logs, new script: **RESULT: PASS**, exit 0, bad 0, new 0, lost 0, 2 COUNTS-BOUND notes (installed wheel run 1, Windows run 4), the same as old.
- AG-1c: all 13 expiry tests are present and pass. The diff touches neither read_moving/classify/expiry code nor any existing test line (no `-` lines in the test diff). The two existing repeat fixtures (:299, :917) gained only the `repeat="${INPUT_REPEAT:-1}"` preamble line, and their assertions are unchanged. ci/agent-ceiling.tsv and the baseline files are unchanged.

## 5. Workflow diffs

Exactly four added lines, one `@*) echo "::error::..." >&2; exit 2 ;;` arm beside the existing `-*)` arm in each dispatch token loop (ci.yml:415, :588; lanes.yml:287, :436). Test selection, markers, splits, timeouts, deselects and `if:` conditions are unchanged.

## Findings

| # | severity | where | injection |
|---|---|---|---|
| N1 | non-blocking | scripts/ci/agent_ceiling_compare.py:216 (and the docstring at :172-178) | t3: unit shard 3 cut at 15303 + inner summary/FAILED row/final, EOF. "truncated" is no longer reported, and the gate still FAILs through lost ids. Suggest: require a following step/selection bound, not EOF, before treating the piece end as complete. |
| N2 | non-blocking, pre-existing | agent_ceiling_compare.py:216 `not entry_seen` | unit shard 8 cut at inner final lines 15888 etc.: old and new are identical, trunc=False. The same hardening would fix it. |
| N3 | non-blocking (info) | tests/ci/test_agent_ceiling_compare.py:602-603, :842 | Verifier HIDING flags are fixture strings (false positives). |
| N4 | non-blocking (nit) | tests/ci/test_agent_ceiling_compare.py:945-949 | `test_dispatch_blocks_refuse_at_file_tokens` is a text count. Stub execution (injection e) confirms the behaviour, but the test does not execute it. |
