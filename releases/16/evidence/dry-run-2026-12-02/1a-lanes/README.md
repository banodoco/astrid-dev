# R16-Q-81 · Agent Lanes · 2 December 2026

**Row 1a Lanes is failing (29 new failing IDs versus R15 and one candidate/control outcome difference).** The 29 are in integration shards 2, 3 and 4, in counts of 1, 12 and 16 respectively. Of those 29, 28 also fail in the same-head control. The remaining ID, `tests/editing_conformance/test_historical_shared_redo_authority.py::test_shared_redo_rechecks_source_archive_at_acceptance`, fails in candidate shard 2 (`143365279259`) and passes in both the control (`143308706420`) and R15 (`139363187749`). Installed-wheel per-test outcomes and receipt payload verification are **missing**. The installed-wheel job conclusion and successful receipt upload are visible for all three runs. Exact R15 differences (`vs-r15/primary-by-id/all-test-jobs.new-outcomes.tsv`, not kept in the repository) · Exact control difference (`vs-control/pytest-job-outcome-differences.tsv`, not kept in the repository) · [Q80 CI half](/home/user/codex/q80/out/README.md)

## Run identity and coverage

The Qualifier supplied the REST snapshots and whole-job logs. Each run has six jobs and six usable logs, with no missing or duplicate job logs. The inventories record all 18 jobs, 663 REST step records, and each log's SHA-256. Inventory log paths are relative to `/home/user/codex/q80`. The step names, statuses and conclusions agree by job across the three runs. [Raw inputs](/home/user/codex/q80/lanes/raw) · Job inventory (`run-job-inventory.tsv`, not kept in the repository) · Step inventory (`run-job-step-inventory.tsv`, not kept in the repository) · Runsheet row 1a (`/home/user/astrid-dev/releases/16/evidence/dry-run/runsheet.md:45`, not kept in the repository)

| Role | Run ID | Attempt | Event and branch | Agent SHA | Conclusion |
| --- | ---: | ---: | --- | --- | --- |
| Candidate | 46849174114 | 1 | `workflow_dispatch`, `release/16/main` | `ee2d63f669c5bc0dcfbda5626be42f3dd5ae4fd5` | Failure |
| Control | 46837264058 | 1 | `push`, `release/16/main` | `ee2d63f669c5bc0dcfbda5626be42f3dd5ae4fd5` | Failure |
| R15 | 45658943220 | 1 | `push`, `release/15/main` | `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` | Failure |

The three `run.json` snapshots do not carry a dispatch inputs field. All four candidate integration jobs print `INPUT_LAUNCHER_REF=1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` and check out that SHA. The four control and four R15 integration jobs show an empty input, request `main`, and all resolve it to the same full SHA. The dispatch input and control fallback differ, while the observed launcher checkout matches. The opt-in and installed-wheel logs provide no independent launcher checkout evidence. [Candidate metadata](/home/user/codex/q80/lanes/raw/cand/run.json) · [Control metadata](/home/user/codex/q80/lanes/raw/control/run.json) · [R15 metadata](/home/user/codex/q80/lanes/raw/r15/run.json) · Candidate checkout (`/home/user/codex/q80/lanes/raw/cand/143365278854.integration_shard_1___4.log:339`, not kept in the repository) · Control checkout (`/home/user/codex/q80/lanes/raw/control/143308706346.integration_shard_1___4.log:325`, not kept in the repository) · R15 checkout (`/home/user/codex/q80/lanes/raw/r15/139363187893.integration_shard_1___4.log:325`, not kept in the repository)

| Job | Candidate ID | Control ID | R15 ID | Conclusion in all three | Pytest evidence |
| --- | ---: | ---: | ---: | --- | --- |
| Opt-in | 143365278460 | 143308705957 | 139363187824 | Failure | Complete `-rA` |
| Integration shard 1 / 4 | 143365278854 | 143308706346 | 139363187893 | Failure | Complete `-rA` |
| Integration shard 2 / 4 | 143365279259 | 143308706420 | 139363187749 | Failure | Complete `-rA` |
| Integration shard 3 / 4 | 143365279200 | 143308706361 | 139363188064 | Failure | Complete `-rA` |
| Integration shard 4 / 4 | 143365279082 | 143308706639 | 139363187187 | Failure | Complete `-rA` |
| Installed wheel | 143365278763 | 143308706477 | 139363187682 | Success | Aggregate `-q` selector counts only, no per-ID result |

## Distinct primary failure IDs

The Q80 extractor reads `FAILED` and `ERROR` IDs from the final top-level pytest summaries, deduplicates by exact node ID, and excludes `SUBFAILED` progress records. The strict runs observed no failed subtest keys. The installed-wheel jobs contribute no passing or failing IDs and appear in the separate no-result lists. Candidate jobs (`by-id/cand/jobs.tsv`, not kept in the repository) · Control jobs (`by-id/control/jobs.tsv`, not kept in the repository) · R15 jobs (`by-id/r15/jobs.tsv`, not kept in the repository) · Candidate no-result (`by-id/cand/no-result.tsv`, not kept in the repository) · Control no-result (`by-id/control/no-result.tsv`, not kept in the repository) · R15 no-result (`by-id/r15/no-result.tsv`, not kept in the repository)

| Scope | Candidate | Control | R15 supplied | vs control new / gone / preexisting | vs R15 new / gone / preexisting |
| --- | ---: | ---: | ---: | ---: | ---: |
| Opt-in | 12 | 12 | 12 | 0 / 0 / 12 | 0 / 0 / 12 |
| Integration shard 1 | 48 | 48 | 48 | 0 / 0 / 48 | 0 / 0 / 48 |
| Integration shard 2 | 427 | 426 | 424 | 1 / 0 / 426 | 3 / 0 / 424 |
| Integration shard 3 | 234 | 234 | 224 | 0 / 0 / 234 | 12 / 2 / 222 |
| Integration shard 4 | 134 | 134 | 119 | 0 / 0 / 134 | 16 / 1 / 118 |
| All integration shards | 843 | 842 | 815 | 1 / 0 / 842 | 29 / 1 / 814 |
| **All five test-bearing jobs** | **855** | **854** | **827** | **1 / 0 / 854** | **29 / 1 / 826** |

Two IDs that fail or error in R15 shard 3 move to shard 2 and still fail or error in the candidate. They remain preexisting in the whole-run union. The only R15 failure gone from that union, `tests/stage1/test_capability_parity_gate_luna.py::test_every_ready_capability_has_a_passing_family_proof`, passes in candidate shard 4. Shard 2 local additions (`vs-r15/primary-by-id/integration-shard-2.new.txt`, not kept in the repository) · Shard 3 local removals (`vs-r15/primary-by-id/integration-shard-3.gone.txt`, not kept in the repository) · Gone ID with outcomes (`vs-r15/primary-by-id/all-test-jobs.gone-outcomes.tsv`, not kept in the repository)

The first archive check found 826 IDs in the R15 archive and 827 in the supplied R15 run. The sole difference is `tests/test_installer_update_recovery.py::test_baseline_restore_catalog_gap_recovers_through_public_installer_and_real_c1[legacy-catalog-copy-staged]`. Its original R15 shard 4 `FAILED` summary row begins with a byte order mark immediately before the GitHub timestamp. The Q80 parser strips it and recovers the ID. The same ID fails in the candidate and control. All 826 archived IDs occur in the supplied R15 run. Using the archive alone would label this ID new and give 30 new IDs. Both comparisons here use the supplied run logs, which directly show that ID preexisting. [Archive](/home/user/astrid-dev/releases/15/evidence/qualification-cc1d48f0/by-id/lanes-dc45d97c-union-failing-ids.txt) · Archive difference (`by-id/r15/supplied-only-vs-archive.txt`, not kept in the repository) · R15 summary line (`/home/user/codex/q80/lanes/raw/r15/139363187187.integration_shard_4___4.log:53284`, not kept in the repository) · Candidate summary line (`/home/user/codex/q80/lanes/raw/cand/143365279082.integration_shard_4___4.log:54832`, not kept in the repository) · Control summary line (`/home/user/codex/q80/lanes/raw/control/143308706639.integration_shard_4___4.log:54821`, not kept in the repository)

## Strict comparator results

| Baseline | Parsed IDs baseline / candidate | Regression | No baseline | Preexisting | Fixed | Missing baseline passes | Strict exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R15 supplied logs | 2,252 / 2,255 | 28 | 1 | 826 | 1 | 0 | **1** |
| Same-head control | 2,255 / 2,255 | 1 | 0 | 854 | 0 | 0 | **1** |

The comparator's `regression` requires a baseline pass. Its `no-baseline` bucket contains candidate failures with no parsed baseline outcome. These buckets together match the primary new-ID sets for both comparisons. `missing` counts baseline passes without a parsed candidate result, and the installed-wheel evidence gap is outside that count. Skipped and deselected rows provide no passing IDs. R15 regression (`vs-r15/regression.txt`, not kept in the repository) · R15 no baseline (`vs-r15/no-baseline.txt`, not kept in the repository) · R15 preexisting (`vs-r15/preexisting.txt`, not kept in the repository) · R15 fixed (`vs-r15/fixed.txt`, not kept in the repository) · R15 missing (`vs-r15/missing.txt`, not kept in the repository) · Control regression (`vs-control/regression.txt`, not kept in the repository) · Control no baseline (`vs-control/no-baseline.txt`, not kept in the repository) · Control preexisting (`vs-control/preexisting.txt`, not kept in the repository) · Control fixed (`vs-control/fixed.txt`, not kept in the repository) · Control missing (`vs-control/missing.txt`, not kept in the repository)

| Candidate job | New IDs versus R15 across the workflow | Candidate log diagnosis |
| --- | ---: | --- |
| Shard 2 `143365279259` | 1 | The shared-redo archive test expects `timeline not found` and gets `history_unavailable`. Both baselines pass this ID. |
| Shard 3 `143365279200` | 12 | Three H3 handle failures report a missing `registry_cache` argument. Six H3 fake-Comfy setup errors report a media range unrepresentable on the native clock. Remaining failures concern the retired save route, transition visualization and an output build commitment mismatch. |
| Shard 4 `143365279082` | 16 | Fifteen SDK timeline checkout cases report missing `RuntimeService.support_root`. The loopback old-owner cold-launch case cannot import `IDENTITY_REFUSAL_MESSAGE` from `astrid_runtime.identity`. |

The exact 29 IDs, job IDs, R15 outcomes and first candidate summary lines are in the linked TSV. The sole `no-baseline` ID is shard 3's `tests/integrations/test_media_only_render_without_remotion.py::test_an_sdk_shaped_film_with_an_audio_clip_is_rendered_by_ffmpeg_without_remotion`. Candidate and control both report HTTP 410 `retired_route`. The shared-redo archive test is the only parsed outcome difference between candidate and control across all five per-ID jobs. A single dispatch and push control can show the difference but cannot establish reproducibility or attribute it to the event, launcher selection or another input. Exact 29 IDs and diagnoses (`vs-r15/primary-by-id/all-test-jobs.new-outcomes.tsv`, not kept in the repository) · Candidate shared-redo assertion (`/home/user/codex/q80/lanes/raw/cand/143365279259.integration_shard_2___4.log:110298`, not kept in the repository) · Control pass (`/home/user/codex/q80/lanes/raw/control/143308706420.integration_shard_2___4.log:131209`, not kept in the repository) · R15 pass (`/home/user/codex/q80/lanes/raw/r15/139363187749.integration_shard_2___4.log:130811`, not kept in the repository)

## Failed steps and diagnostics

All five failed jobs reached a final pytest result, returned exit 1, and failed the same named step in each run. The first traceback diagnostic in each candidate job also appears first in the corresponding control and R15 traceback. The text comparison covers the first line of each pytest summary record after stripping timestamps and byte order marks. Full traceback equivalence remains unverified.

| Candidate job | Failed step | First error or failure in candidate | Candidate failed / errors | Compared with control | Compared with R15 |
| --- | --- | --- | ---: | --- | --- |
| Opt-in `143365278460` | 19 `Opt-in tests` | `provide the saved actual public C06 frame-index artifact for affected readback replay`; first traceback `AssertionError: editorial.arrange not found in discovery`. Log (`/home/user/codex/q80/lanes/raw/cand/143365278460.opt-in.log:1864`, not kept in the repository) | 12 / 0 | Same IDs, statuses and all 12 failure summary lines | Same IDs, statuses and all 12 failure summary lines |
| Shard 1 `143365278854` | 31 `Integration tests (shard)` | `HostError: delegated child spec lacks admitted_source_digest; refusing before launch`. Log (`/home/user/codex/q80/lanes/raw/cand/143365278854.integration_shard_1___4.log:3194`, not kept in the repository) | 48 / 0 | Same IDs, statuses and all 48 failure summary lines | Same 48 failures and summary lines, one additional candidate pass |
| Shard 2 `143365279259` | 31 `Integration tests (shard)` | `FileNotFoundError` for `g5-sdk-authentic-capture-20261023-b6069d1d.tar.gz` during setup of `test_authenticated_source_baseline_restores_exact_legacy_bytes[inverse]`. Log (`/home/user/codex/q80/lanes/raw/cand/143365279259.integration_shard_2___4.log:3081`, not kept in the repository) | 122 / 305 | Shared-redo ID newly fails, and 3 of 426 shared failure summary lines differ | Local failure sets differ, with 3 new IDs and 3 of 424 shared summary lines differing |
| Shard 3 `143365279200` | 31 `Integration tests (shard)` | `CommitRejected` for unknown key `opaque` on `occ-a:clip-a` during setup of `test_image_hold_add_or_swap_is_accepted_with_exact_public_selection[swap]`. Log (`/home/user/codex/q80/lanes/raw/cand/143365279200.integration_shard_3___4.log:3114`, not kept in the repository) | 124 / 110 | Same parsed IDs and statuses, 9 of 234 failure summary lines differ | Local failure sets differ, with 12 new and 2 gone IDs, and 16 of 222 shared summary lines differing |
| Shard 4 `143365279082` | 31 `Integration tests (shard)` | `IndexError: list index out of range` during setup of `test_real_saved_projection_config_registry_and_full_pins_golden`. Log (`/home/user/codex/q80/lanes/raw/cand/143365279082.integration_shard_4___4.log:3087`, not kept in the repository) | 108 / 26 | Same parsed IDs and statuses, 11 of 134 failure summary lines differ | Local failure sets differ, with 16 new and 1 gone IDs, and 13 of 118 shared summary lines differing |

The job conclusions and terminal logs show no Actions-level timeout, cancellation, infrastructure interruption or receipt failure. The pytest output includes test-level timeouts in shards 3 and 4 and missing test input artifacts in the opt-in and shard 2 jobs. Those show up as completed pytest outcomes. The missing C06 replay input and missing G5 archive fixture are distinct from the installed-wheel receipt. The logs support the emitted diagnostics and leave the underlying causes unverified. Final summaries and first failure excerpts (`candidate-failure-evidence.md`, not kept in the repository) · Control summary text differences (`vs-control/pytest-job-summary-differences.tsv`, not kept in the repository) · R15 summary text differences (`vs-r15/pytest-job-summary-differences.tsv`, not kept in the repository) · Control job parity (`vs-control/pytest-job-parity.tsv`, not kept in the repository) · R15 job parity (`vs-r15/pytest-job-parity.tsv`, not kept in the repository)

## Installed wheel and receipt evidence

All three `Installed tests` steps run a narrow `-q -m installed` selector with `--junitxml` and report `3 passed, 56 deselected`. This is aggregate evidence only. The logs lack per-ID `-rA` rows, so the by-ID lists record these jobs as `NO-RESULT`, with per-test equivalence **missing**. Including all six logs in a second comparator invocation gives identical output because the wheel logs contribute zero parsed nodes. Candidate selector output (`/home/user/codex/q80/lanes/raw/cand/143365278763.installed_wheel.log:8263`, not kept in the repository) · Control selector output (`/home/user/codex/q80/lanes/raw/control/143308706477.installed_wheel.log:8259`, not kept in the repository) · R15 selector output (`/home/user/codex/q80/lanes/raw/r15/139363187682.installed_wheel.log:8095`, not kept in the repository)

Steps 15–17 succeed in all three jobs. The logged script assembles `RECEIPT.json`, hashes the receipt tree into `SHA256SUMS` with exclusions for the manifest and receipt JSON, records step exit codes in `inner-exits.txt`, and uses `selector.junit.xml` for selector counts. The log shows the upload-manifest validator succeeding and the upload action returning the artifact IDs below. `RECEIPT.json`, `SHA256SUMS`, `inner-exits.txt`, and `selector.junit.xml` are absent from the local download. File contents, hash verification, inner exit-code values and test IDs in the uploaded receipts are **missing** as direct evidence. Receipt step details (`installed-wheel-evidence.md`, not kept in the repository)

| Run | Successful upload | Artifact ID |
| --- | --- | ---: |
| Candidate | `installed-wheel-receipt-46849174114-1` | 15588743951 (`/home/user/codex/q80/lanes/raw/cand/143365278763.installed_wheel.log:8574`, not kept in the repository) |
| Control | `installed-wheel-receipt-46837264058-1` | 15583087910 (`/home/user/codex/q80/lanes/raw/control/143308706477.installed_wheel.log:8570`, not kept in the repository) |
| R15 | `installed-wheel-receipt-45658943220-1` | 15044855358 (`/home/user/codex/q80/lanes/raw/r15/139363187682.installed_wheel.log:8406`, not kept in the repository) |

## Commands and exits

Run from `/home/user/codex/q81`. The driver reuses Q80's primary extractor and runs the canonical comparator against each baseline separately. Final driver exit **0** means the extraction and cross-checks ran successfully. The two strict comparator exits are **1** with empty stderr. The earlier archive-equality check exited **1** for the single BOM-prefixed ID documented above. The driver now records the archive difference directly.

```bash
python3 -I compare-lanes.py

RAW=/home/user/codex/q80/lanes/raw
CAND_LOGS=$(rg -l 'short test summary info =+' "$RAW/cand" -g '*.log' | sort | paste -sd, -)
R15_LOGS=$(rg -l 'short test summary info =+' "$RAW/r15" -g '*.log' | sort | paste -sd, -)
CONTROL_LOGS=$(rg -l 'short test summary info =+' "$RAW/control" -g '*.log' | sort | paste -sd, -)
python3 -I /home/user/astrid-dev/env/baseline-diff.py \
  --baseline "r15=$R15_LOGS" --candidate "$CAND_LOGS" --strict --out out/vs-r15
python3 -I /home/user/astrid-dev/env/baseline-diff.py \
  --baseline "control=$CONTROL_LOGS" --candidate "$CAND_LOGS" --strict --out out/vs-control
```

The expanded executed commands and outputs are alongside the per-bucket ID lists, including the separate all-six-log checks. This diagnostic used the supplied local data only. Driver (`../compare-lanes.py`, not kept in the repository) · R15 command (`vs-r15/command.txt`, not kept in the repository) · R15 output (`vs-r15/stdout.txt`, not kept in the repository) · R15 all-six-log check (`vs-r15/all-six-logs-check.txt`, not kept in the repository) · Control command (`vs-control/command.txt`, not kept in the repository) · Control output (`vs-control/stdout.txt`, not kept in the repository) · Control all-six-log check (`vs-control/all-six-logs-check.txt`, not kept in the repository)
