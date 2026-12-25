# Baseline diff — `banodoco/astrid-agent#1072` (Plan 54 rolling draft, HELD)

- **Date:** 2026-12-25T18:40Z (Release 19 Lead 6h Deep Dive)
- **PR:** `banodoco/astrid-agent#1072` (`release/19/plan-54` @ `500b8179d4` → `release/19/main` @ `9efac360df`)
- **Tool:** `python3 env/baseline-diff.py --baseline r19-main-9efac360=<8 shard logs of run 51810181653> --candidate <job 160197842081 of run 51817856943> --allow-base-mismatch`
- **Verdict:** **HOLD (`R19-GS-1072-HOLD-RUNPOD-REGRESSIONS`)** — **8 regressions** + **2 failing new `test_attestation.py` tests (`no-baseline`)**; do not merge onto `release/19/main` until cleared by `54/SP-49`.

## Summary counts

| Side | Tests run |
| --- | --- |
| `r19-main-9efac360` (all 8 unit shards, push run `51810181653`) | 39191 |
| `candidate` (`#1072@500b8179d4`, PR run `51817856943` job `160197842081`) | 4952 |

| Bucket | Count |
| --- | --- |
| `regression` | **8** |
| `no-baseline` | **2** (both newly added in `#1072` — block like regressions) |
| `preexisting` | 155 (includes `test_iteration_video_host_wiring_retains_exact_media_and_normal_submission`, failed on base shard 3 `160173130307`) |
| `fixed` | 0 |
| `missing` | 33436 (other 7 shards not run on PR workflow) |

## Blocking IDs (`regression` + new `no-baseline`)

### `no-baseline` (2 — newly added by `#1072`)
1. `tests/packs/runpod/test_attestation.py::test_in_place_edit_with_restored_mtime_still_reverifies` — `AttributeError: module 'astrid.packs.runpod.machine' has no attribute '_attestation_timing'`
2. `tests/packs/runpod/test_attestation.py::test_unusable_stamp_falls_back[incomplete]` — `AttributeError: module 'astrid.packs.runpod.machine' has no attribute '_attestation_timing'`

### `regression` (8 — passed on `r19-main-9efac360` run `51810181653`, failed on `#1072@500b8179d4`)
1. `tests/packs/cloud_tools/test_machine_lifetime.py::test_runpod_pod_stops_itself_after_the_declared_lifetime_without_the_client` — `RemotePlacementError: claimed pod is not live at the provider`
2. `tests/packs/runpod/test_failure_diagnostics.py::test_remote_issue_fields_are_allowlisted_and_redacted` — `{'category': 'unknown', 'code': 'unknown'}` vs `execution`/`generation_failed`
3. `tests/packs/runpod/test_failure_diagnostics.py::test_job_failure_crosses_cli_frame_and_journal_without_private_text[failure0-expected0]` — `('unknown', 'unknown') != ('generation_failed', 'execution')`
4. `tests/packs/runpod/test_failure_diagnostics.py::test_names_outside_the_submitted_graph_are_still_unknown` — `{'category': 'unknown', 'code': 'unknown'}` vs `input`/`input_rejected`
5. `tests/packs/runpod/test_failure_receipt.py::test_input_rejected_diagnostic_keeps_only_allowlisted_facts` — `'execution' != 'workflow_validation'`
6. `tests/packs/runpod/test_success_logs.py::test_completed_job_log_fetch_budget[None]` — `[] != ['wrapper-manifest.json', 'artifacts/cpu.png', 'manifest.json', 'logs/engine.log', 'logs/stdout.log']`
7. `tests/packs/runpod/test_success_logs.py::test_completed_job_output_failure_still_fails[timeout]` — `Failed: DID NOT RAISE <class 'TimeoutError'>`
8. `tests/core/execution/test_generic_host_claim_loop.py::test_failed_claims_back_off_per_slot_without_losing_the_other_slot` — `assert 2 >= 3`

## Note on comparison method

Single-shard `pull_request` runs (`51810188686` job `160173153226`) cannot be compared 1:1 against a candidate shard when test counts shift across shards (146 false-new IDs). All Release 19 unit baseline diffs must compare against all 8 shards of the newest `push` CI run on `release/19/main` (`51810181653`).
