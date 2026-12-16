# Phase 0 re-measure — `release/18/main` at `f7efe996`

[Evidence](../README.md) · [Tasks](../../tasks.md) · [Inputs](../../inputs.md) · [Lane brief](../../../../releases/18/briefs/agent-green.md)

Taken 13 December 2026 by a read-only measurement worker of the agent-green lane (Release 18 Phase 0, for R18-0). Nothing was pushed, dispatched or posted. Method: [AG-0's](../release-15-514499de/README.md), with the same two scripts and the job-family key.

## The base

astrid-agent `f7efe996fec5c32a7d6be3f73211ed6a4362282d`, Release 17's Agent release-branch head, which `release/18/main` points at. Both runs below were dispatched (`workflow_dispatch`) on `release/17/main` at that commit on 12 December and completed.

## Runs read, every job

| Workflow | Run | Job | Kind | Conclusion | pytest result line | Usable |
| --- | --- | --- | --- | --- | --- | --- |
| CI | [49029954194](https://github.com/banodoco/astrid-agent/actions/runs/49029954194) | unit shard 1 / 8 | test | failure | 36 failed, 5929 passed, 3 skipped, 54 errors | yes |
| | | unit shard 2 / 8 | test | failure | 77 failed, 4918 passed, 19 skipped, 51 errors | yes |
| | | unit shard 3 / 8 | test | failure | 28 failed, 2273 passed | yes |
| | | unit shard 4 / 8 | test | failure | 27 failed, 2857 passed, 19 errors | yes |
| | | unit shard 5 / 8 | test | failure | 26 failed, 3408 passed, 33 errors | yes |
| | | unit shard 6 / 8 | test | failure | 243 failed (33 of them subtests), 5286 passed, 6 skipped, 7 errors | yes |
| | | unit shard 7 / 8 | test | failure | 236 failed, 6693 passed, 19 skipped, 161 errors | yes |
| | | unit shard 8 / 8 | test | failure | 74 failed, 4271 passed, 8 skipped, 1 error | yes |
| | | darwin native | test | failure | 13 failed, 49 passed (11:57, no hang) | yes |
| | | windows-native-and-installer | test | success | four runs: 15, 40, 42, 21 passed | yes; the last run (21) prints no per-test lines, see [below](#reporting-gaps) |
| | | fast checks | test + checks | success | 157 passed; 1 passed | yes |
| | | boundary | non-test check | success | none (vendor-lock check) | yes, by its own output |
| | | release wheel / Python 3.11, 3.12 | non-test check (build) | success | none | yes, by its own output |
| | | unit | aggregate | failure | none; "unit requires successful dependencies: fast checks=success, unit shards=failure" | yes, from its dependencies |
| | | landing reference | expected omission | skipped | none | runs only on `pull_request` into `release/*/main` (`ci.yml:630`) |
| Lanes | [49029979782](https://github.com/banodoco/astrid-agent/actions/runs/49029979782) | integration shard 1 / 4 | test | failure | 37 failed, 523 passed | yes |
| | | integration shard 2 / 4 | test | failure | 124 failed, 131 passed, 305 errors | yes |
| | | integration shard 3 / 4 | test | failure | 121 failed, 328 passed, 1 skipped, 110 errors | yes |
| | | integration shard 4 / 4 | test | failure | 109 failed, 422 passed, 26 errors | yes |
| | | opt-in | test | failure | 12 failed, 19 passed | yes |
| | | installed wheel | test | success | 3 passed | yes; no per-test lines, see [below](#reporting-gaps) |

**Every test job ran to a result line. None was cancelled or timed out, so no re-dispatch is needed.** Test counts did not fall against `514499de` (selected tests per family: `unit` 32,719 → 36,763, `integration` 2,174 → 2,237, `darwin native` 57 → 62, `opt-in` 31 → 31).

## Totals, each equal to the job's pytest result line

`cluster_failures.py` prints this check for every log; no job is marked.

| Job | pytest result line | Rows here (FAILED, ERROR) |
| --- | --- | --- |
| unit shard 1 | 36 failed, 54 errors | 36, 54 |
| unit shard 2 | 77 failed, 51 errors | 77, 51 |
| unit shard 3 | 28 failed | 28, 0 |
| unit shard 4 | 27 failed, 19 errors | 27, 19 |
| unit shard 5 | 26 failed, 33 errors | 26, 33 |
| unit shard 6 | 243 failed, 7 errors (33 of the failures are subtests) | 243, 7 |
| unit shard 7 | 236 failed, 161 errors | 236, 161 |
| unit shard 8 | 74 failed, 1 error | 74, 1 |
| darwin native | 13 failed | 13, 0 |
| integration shard 1 | 37 failed | 37, 0 |
| integration shard 2 | 124 failed, 305 errors | 124, 305 |
| integration shard 3 | 121 failed, 110 errors | 121, 110 |
| integration shard 4 | 109 failed, 26 errors | 109, 26 |
| opt-in | 12 failed | 12, 0 |

**CI: 1,086 (job, id) rows in 259 test files, 406 clusters. Lanes: 844 rows in 132 files, 112 clusters. 1,930 in all**, every one a distinct (job family, id) pair: no id fails in two shards of one family.

| Job family | FAILED | ERROR | SUBFAILED | Total | At `514499de` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `unit` | 714 | 326 | 33 | 1,073 | 1,103 |
| `darwin native` | 13 | 0 | 0 | 13 | 15 |
| `integration` | 391 | 441 | 0 | 832 | 815 |
| `opt-in` | 12 | 0 | 0 | 12 | 12 |
| **All** | 1,130 | 767 | 33 | **1,930** | 1,945 |

The logs were read in a fixed order (unit shards 1–8 then `darwin native`; integration shards 1–4 then `opt-in`), so the cluster numbers are reproducible. Commands: `python3 -I ../cluster_failures.py <out> <those logs>`, then `python3 -I ../make_wave_c.py .`.

## What changed since `514499de`

[changed-since-514499de.tsv](changed-since-514499de.tsv), keyed by job family. 51 ids no longer fail and 36 newly fail; no id changed between FAILED and ERROR.

| Job family | No longer failing | Newly failing |
| --- | ---: | ---: |
| `unit` | 34 | 4 |
| `darwin native` | 2 | 0 |
| `integration` | 15 | 32 |
| `opt-in` | 0 | 0 |

**Newly failing (36):**
- `integration`, `tests/sdk/test_timeline_checkout.py` (15, lanes:C6): `'RuntimeService' object has no attribute 'support_root'` (Runtime `service.py:8261`). The file's two earlier ids (L21) now fail the same way, so all 17 share one new cause.
- `integration`, `tests/packs/h3_av/test_cpu_rehearsal.py` (6 ERROR, lanes:C18): `media[N].range[N] is not representable on the native clock` (`h3_av/shared/request_v2.py:124`). H3 files: held for Release 17.
- `integration`, `test_h3_runtime_qualified_handle_cpu.py` (2) and `test_h3_runtime_handle_receipt_cpu.py` (1): `_h3_built_classes() missing … 'registry_cache'`, a test helper behind an H3 signature change (lanes:C43, C74).
- `integration`, one each: `test_media_only_render_without_remotion.py` (`retired_route`, lanes:C23, with L20's ids), `test_runpod_slot_path_cpu.py[video/i2v-runpod]` (lanes:C27, managed alignment, with L14's ids), `test_historical_shared_redo_authority.py` (`history_unavailable`), `test_generic_host_remotion_render.py`, `test_r14_builtin_transitions.py` (it also fails on `darwin native`, as before), `test_cold_launch_autobootstrap.py` ("An older Astrid is still running"), `test_local_media_streaming_runtime.py` (`payload_too_large` vs `protocol_error`), and `test_command_count_capture.py::test_fresh_process_command_counts`, which passed at `514499de` and failed at `b324d7c1`: a mover.
- `unit` (4): `tests/test_focused_proof.py` (2, new tests that run pytest themselves), `tests/test_user_state_side_stores.py::test_tree_ratchet_holds` (a new side store outside the ratchet), `tests/packs/h3_av/test_edit_inputs.py::…[watermark-raw0]` (H3).

**No longer failing (51):**
- `unit` (34): `test_pod_bootstrap.py` (4), `test_gpu_sanity.py` (4), `test_no_astrid_imports.py` (3, all of AG-B9's ci:C46), and 23 more in 17 files (see the TSV). Three are ids removed since `514499de` (`test_codex_backend.py` 1, `test_compile_generalized.py` 2). The research draft's local re-run found 34 ids green at `f7efe996`; 30 of them are in this list, and `test_installer_autostart.py` (2), `test_generic_host.py` (1) and `tests/v10/test_domain_cli_projects_timelines.py` (1) are still red on hosted CI.
- `darwin native` (2): `tests/packs/test_audio_render.py` and `tests/packs/test_text_card_render.py`, AG-B22's macOS render deadline group (ci:C93, D14), which moves between runs.
- `integration` (15): `test_m1_13_pack_provenance.py` (6) and two `test_workflow_input_a01.py` and one `test_generate_target_journey.py` id of AG-B17's process-control leak (L12; one id of that file is still red, now at a different assertion, lanes:C50); `test_hyperframes_backend.py` (2); and one each in `test_generic_host_child_bridge_d18.py` (the id that was new at `514499de`: a mover), `test_generic_host_remotion_render.py`, `test_runpod_dry_live_seam.py`, `test_capability_parity_gate_luna.py`.

The ceiling leaves out these 51. Several are known movers (the macOS render deadlines, the child-bridge race, command-count capture), so they can come back; under the ceiling a returning id is new red and fails the comparison.

## Cluster numbers and cards

[assignment.json](assignment.json) is remapped from `514499de` by grouping key. Where a key's line moved, it is mapped by the (job family, id) pairs the old cluster held; each old cluster's surviving ids sit in exactly one new cluster, so the mapping is unambiguous. 23 keys moved line:

| Card | `514499de` | Here |
| --- | --- | --- |
| AG-A1 | ci:C2 (`test_timeline_editing_acceptance_runtime.py:33`) | ci:C2 (`:39`) |
| AG-A2 | ci:C4, C18, C75 | ci:C4, C17, C55 |
| AG-A5 | ci:C3, C63 (`installer/core.py:651`, `:675`) | ci:C3, C80 (`:688`, `:712`) |
| AG-A7 | lanes:C1 (`service.py:3421`), C11 (`sync.py:1245`) | lanes:C1 (`:3456`), C12 (`:1373`) |
| AG-B2 | ci:C21, C22, C23, C51 (`test_pod_jobs.py`) | ci:C20, C21, C22, C44 |
| AG-B11 | lanes:C23 (`generic_host.py:12091`) | lanes:C21 (`:12423`) |
| AG-B13 | lanes:C6, C9, C42 | lanes:C8, C10, C46 |
| AG-B15 | lanes:C16 (`generic_host.py:1955`) | lanes:C15 (`:1996`) |
| AG-B17 | lanes:C12 (10 ids) | lanes:C50 (its 1 surviving id, now failing at `test_generate_target_journey.py:234`) |
| AG-B19 | lanes:C17, C21, C32 | lanes:C16, C19, C27 |
| AG-B21 | ci:C38 (`_trim_commands.py:63`) | ci:C45 (`:71`) |

Two old clusters have no failing id left: ci:C46 (AG-B9) and ci:C93 (AG-B22). Card ownership is still the Release 15 cards'; R18-0 rewrites the cards. [cards/](cards/) holds each Wave A or B card's ids, written by `make_wave_c.py`; `cards/AG-A8.tsv` carries AG-0's split forward: the same 96 ids, all still failing, all inside AG-A7's rows (now lanes:C1 87, lanes:C12 7, ci:C60 2). [wave-c-cards.md](wave-c-cards.md) and [prune-candidates.md](prune-candidates.md) are regenerated: **Wave C 432 ids in 225 files (AG-C1 to AG-C225); prune candidates 399 ids in 89 files.** Wave A and B own 1,498.

## The ceiling

[agent-ceiling.tsv](agent-ceiling.tsv) is the known-red list for Phase 1: one row per (job family, id), 1,930 rows, exactly the failing ids of the two runs. An independent read of the same logs with `env/baseline-diff.py` gives the same 1,930 (job family, id) pairs. Columns:

| Column | Meaning |
| --- | --- |
| `job_family` | `unit`, `darwin native`, `integration`, `opt-in` |
| `id` | pytest node id; a failed subtest is `<nodeid> SUBFAILED(<params>)` |
| `kind` | `FAILED`, `ERROR` or `SUBFAILED` |
| `cluster` | `ci:C<n>` or `lanes:C<n>` in this folder |
| `cause` | the research drafts' cause (`CAxx` for CI, `Lxx` for Lanes) where it is clear, else blank |
| `card` | the Wave A, B or P card that owns the id (`AG-A8` over `AG-A7` for its 96), else its Wave C card `AG-C<n>` |

Rows are sorted by (`job_family`, `id`), byte order.

**How `cause` was filled.** The research drafts name causes by `514499de` cluster. An id that also failed at `514499de` takes the cause its old cluster is listed under when that is a single cause. Lanes C1 and C11 split between L01 and L02 by AG-A8's ids, as the draft did. CI C6 and C9 are split by test file across CA05, CA06, CA07, CA08 and CA34; 17 ids whose file names no single cause stay blank. Every `darwin native` id is CA25. Clusters the CI draft lists only as "N small clusters (C30..)" and its tail areas (`TA-*`) are not named cause by cause, so their ids stay blank. The 36 new ids stay blank. That leaves 1,498 ids with a cause and 432 blank (396 `unit`, 36 `integration`). One caution: the drafts' causes are first readings at `514499de`, and some ids now fail differently (for example lanes:C6's two L21 ids, above, and AG-B17's one id).

## `env/baseline-diff.py` against these logs

Checked at astrid-dev `44f3ea2c`, reading each job log alone and each family's shards together.

**What works:**
- Its failing set equals this folder's rows for every test job: the same ids, counted with the same totals, including the 33 `SUBFAILED(...)` rows in unit shard 6 and the 43 ids that contain spaces (unit shard 2: 3; integration shards 2–4: 19, 18 and 3).
- Unit shards 1–8 read together as one family: 36,709 ids. Integration shards 1–4: 2,236 ids, equal to their result lines. Baseline = candidate gives 0 regression, 0 missing and exit 0 under `--strict`.
- The `unit` aggregate, `boundary` and the release wheels have no pytest output, so they exit 2 ("no final result line"). That is right for the test-job gate as long as it is given only test-job logs.

**Gaps:**
1. **A phantom id from an inner pytest run, unit shard 7.** `tests/test_focused_proof.py` runs pytest inside its tests and, while failing, prints that inner run under "Captured stdout call" in the FAILURES section. The first inner run prints only `1 deselected in 0.01s`, with no progress line. `_run_spans` pops the outer run's start on that final line, so the outer run is taken to end at log line 31,828. The next inner run (`.  [100%]` … `PASSED tests/test_example.py::test_plain` … `1 passed, 3 deselected`) becomes a top-level run, and its id is counted as a passing test: 6,694 passes against the result line's 6,693. The job's own summary section and its final result line (line 68,162) are never read. The failing set is still right here, but only because the verbose progress lines before the FAILURES section carry every status. The harm: `tests/test_example.py::test_plain` is a "passed" id in any baseline built from this log. When `test_focused_proof.py` is fixed, the phantom disappears from the candidate and reads as **missing**, which blocks under `--strict`. A log without `-v` would also lose the outer run's failures. `cluster_failures.py` is not affected, because it takes each step's last final line and last summary. Fix: in `_run_spans`, treat a final line inside a "Captured …" block as nested even when no progress line opened it, or use `cluster_failures.top_level_runs`' rule.
2. **No check of ids against each run's result line.** `installed wheel` (`lanes.yml:515`: `pytest -q -m installed`, no `-rA`, and the Lanes job sets no `PYTEST_ADDOPTS`) passes 3 tests but prints no per-test line, so baseline-diff reads 0 ids and exits 2 ("a side has no PASSED/FAILED lines"). The last pytest step of `windows-native-and-installer` (`-q … -rP`, 21 passed) also prints no per-test line, and there it is **silently** read as 0 ids, because the job's other runs have ids: a test in that step could fail or go missing unseen. Gap 1 would also have been caught by this check. Fix: compare each top-level run's ids with its result line (passed + failed + errors + skipped, subtests aside) and refuse a mismatch; and add `-rA` to `lanes.yml:515` and to the Windows step (AG-1's scope).
3. **No job or family key.** Results are keyed by id alone, and a failure anywhere wins. The gate must call it once per job family (all shards of `unit` together, `darwin native` on its own), or a Linux pass would mask a `darwin native` failure of the same id (`test_r14_builtin_transitions.py` fails on both today).
4. **It cannot read the ceiling.** Its sides are pytest logs, not `agent-ceiling.tsv`. Using these runs' logs as the baseline reads a ceiling id that later passes and then fails again as `preexisting`, so it does not enforce the ratchet: an id removed from the ceiling that turns red again is reintroduced red. AG-1 needs either a ceiling side (each row read as failed and keyed by family, with "fails on the candidate and not on the ceiling" blocking) or a check of the candidate's failures against the ceiling next to baseline-diff's missing bucket.

## Reporting gaps

Neither gap blocks the ceiling, since both steps passed, but under [green §2](../../../../agent/shared/workstreams/green.md#2-measure) a test job must report per-test results:
- `installed wheel`, Lanes: `lanes.yml:515` runs `pytest -q` without `-rA`, so the job's 3 tests have no ids.
- `windows-native-and-installer`, CI: its last pytest step (`-q … -rP`, 21 tests) has no ids. Its first three steps (97 ids) do.
