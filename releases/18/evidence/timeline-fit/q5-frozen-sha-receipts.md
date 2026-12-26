# Q5 · TF-1 / TF-2 / non-Remotion TF-3 — frozen-SHA receipts and honest non-gating dispositions

**Ruling:** `R353.1` (`#5722/8083254566`), answered `#5722/8083015853`. Freeze stays CLOSED (`0` edits to `banodoco/astrid-app:release/18/main@0e1c937072`); Timeline Fit and Finish (`TF-1..TF-4`, Plans 136–138) is **non-gating** for the R18 patch per `releases/18.md` §Cut line and `releases/18/qualification.md`.

**Frozen tuple:** `astrid-agent@db6f9b3532d120a35468609df3f115cf074de4bb` · `astrid-app@0e1c937072` · served `VibeComfy@d9cdf4dd75`.

**Method:** extracted from the **existing** frozen-SHA GitHub Actions logs — no workflow re-dispatch. Logs: `banodoco/astrid-agent` `CI 51439994240` (`workflow_dispatch`, `db6f9b3532`, `2026-12-23T21:16Z`, all 8/8 Linux `unit shard n/8` jobs) and `Lanes 51337783123` (`push`, `db6f9b3532`, `2026-12-23T12:57Z`, `integration shard n/4` + `opt-in`). Buckets cross-checked against `releases/18/evidence/baseline-diff/astrid-agent/*` (R17 served baseline `4bb39aa88ff5`).

---

## TF-2 · reviewed archive — **SDK leg** `tests/editing_conformance/test_cli_timeline_transfer.py`

**Venue:** `astrid-agent/ci.yml` linux `unit shard n/8` on frozen `db6f9b3532` (`CI 51439994240`).

**Collected & PASSED — 5 test IDs** (0 failed / 0 errored):

- `test_cli_export_shares_referenced_transcripts_only_by_default` (referenced-only default; unit shard 1/8)
- `test_cli_export_include_transcript_picks_one_extra_document` (unit shard 3/8)
- `test_cli_export_refuses_a_stale_selection_without_replacing_the_destination` (stale refusal; unit shard 2/8)
- `test_cli_export_refuses_an_unknown_extra_transcript_without_replacing_the_destination` (unit shard 5/8)
- `test_cli_export_backup_discloses_extra_transcripts` (disclosed extras on backup; unit shard 8/8)

**DESELECTED — 1 test ID:** `test_cli_media_timeline_export_import_is_one_editable_commit` (the media round-trip / `LOCAL_JOURNEY_SPECS` opt-in lane) is **not run** by the unit shards (default project ignores it), so the linux-unit buckets carry **0 hits** for `test_cli_timeline_transfer.py` — as ruled in `R353.1` §2.

**Honest correction (preexisting red in the integration venue):** in `Lanes 51337783123` (`db6f9b3532`, `integration shard 2/4`) the opt-in round-trip **FAILS**:

```
FAILED tests/editing_conformance/test_cli_timeline_transfer.py::test_cli_media_timeline_export_import_is_one_editable_commit
  - astrid.sdk.exceptions.ServiceUnavailableError: runtime request failed
    (unavailable: runtime.<locals>.<lambda>() got an unexpected keyword argument 'timeout');
    run the Astrid install line again
```

This is the **same `GeneratedWorkspaceClient` monkeypatch red** the Owner Proxy recorded (`#5722/8083015853`, `test_native_batch_ingress.py:96`, `timeout=` kwarg). It is **preexisting**: `test_cli_media_timeline_export_import_is_one_editable_commit` sits in `baseline-diff/astrid-agent/lanes-integration/preexisting.txt` (candidate `815185992a88`) **and** `lanes-integration-507f4b21/preexisting.txt` (candidate `507f4b210e6b`) — i.e. it fails on the R17 served baseline `4bb39aa88ff5` too ⇒ **0 new regression** (`regression.txt` empty for this ID).

**Disposition:** the 5 non-opt-in SDK selectors are **recorded PASSED** on frozen `db6f9b3532`; the opt-in media round-trip is **recorded preexisting (0 new)**, never `passed`.

## TF-2 · reviewed archive — **App leg** `tests/e2e/local/timeline-transfer.spec.ts`

**Disposition: `unrun / held`.** Unwired on frozen R18 — the spec is in `defaultProjectIgnores` (`astrid-app/playwright.config.ts:95`) and absent from `playwright.direct.config.ts` `testMatch` (`['direct-journey.spec.ts','settings-persist.spec.ts']`) and from `direct-journey.yml`. No hosted job runs it. Per `R353.1` §1 the wiring edit is **declined for R18** (freeze-closed); non-gating per `releases/18.md` §Cut line. Wiring routed to R19.

## non-Remotion TF-3 · `py_fixture` — `tests/packs/rendering/test_python_element_adapter.py`

**Venue:** `astrid-agent/ci.yml` linux `unit shard n/8` on frozen `db6f9b3532` (`CI 51439994240`).

**Collected & PASSED — 44 test IDs** (parametrized; 0 failed / 0 deselected). Exact IDs:

**28 test functions — 44 parametrized IDs — all `PASSED`** (0 failed / 0 errored / 0 deselected); parenthesized count = parametrized cases:

- `test_adapter_is_part_of_the_cache_key`
- `test_bad_frames_and_crashes_fail_naming_clip_and_element` (×3)
- `test_bad_runtime_blocks_are_refused` (×10)
- `test_cache_hits_on_second_render_and_misses_on_params_or_source`
- `test_catalog_reports_python_final_render_supported`
- `test_element_only_timeline_renders_over_black`
- `test_entry_symlink_escaping_the_pack_is_refused`
- `test_env_origin_renderer_is_refused` (×2)
- `test_frame_mode_calls_the_function_per_frame`
- `test_good_runtime_block_is_accepted`
- `test_media_binding_and_element_assets_reach_the_entry`
- `test_media_bindings_must_be_managed_and_materialized`
- `test_missing_function_or_entry_is_refused`
- `test_mixed_remotion_python_and_media_timeline`
- `test_overlapping_python_clips_composite_in_one_window`
- `test_pack_renderer_check_refuses_before_work`
- `test_pack_renderer_manifest_timeout_is_used`
- `test_pack_renderer_manifest_validation`
- `test_pack_renderer_output_contract` (×3)
- `test_pack_renderer_refuses_clip_compositing` (×3)
- `test_python_only_timeline_renders_through_ffmpeg_without_remotion`
- `test_python_runtime_problem_is_none_here`
- `test_remotion_registry_discovery_skips_python_elements`
- `test_renderer_code_mutation_after_admission_is_refused`
- `test_timeout_kills_a_hanging_entry`
- `test_unresolved_pinned_element_is_reported_not_passed_off_as_remotion`
- `test_window_mov_has_alpha_and_exact_frame_count`
- `test_windows_keep_remotion_and_python_clips_apart`

> Note: `py_fixture` is the Agent CPU fixture that exercises the Python adapter but is **not** an installed example (`plans/138-portable-producers-in-the-stage/journey.md` §Local checks step 2).

## non-Remotion TF-3 · managed-file matrix

**Covered frozen-SHA receipts — `CI 51439994240` linux unit shards (`db6f9b3532`), all PASSED / 0 failed:**

| Suite | Passed | Failed |
| --- | ---: | ---: |
| `tests/core/pack/test_superseded_managed_sources.py` (stale copies set aside) | 4 | 0 |
| `tests/core/rendering/test_managed_asset_identity.py` (content-addressed media identity / strict digest) | 15 | 0 |
| `tests/packs/rendering/test_managed_timeline_render.py` (managed render projection/admission) | 83 | 0 |
| `tests/core/generation/test_managed_preparation.py` (pin/stale/quota/admission preflight) | 88 | 0 |

**Uncovered installed-boundary sub-rows — `unrun / held`:** the `TF-3` local matrix's two-instance installed-boundary observations (measured elapsed/CPU/peak-RSS/scratch high-water, retained bytes, cache hits, admission counts, `journey.md` step 2/4) have **no installed-boundary venue on frozen R18** (`journey.yml` `51871278960`/`51871289382` ran `update_rollback_only=true`, the installer-lifecycle rows only). Recorded **`unrun / held`**, non-gating per `releases/18.md` §Cut line; the CPU fixtures above are the only in-scope green.

## TF-1 · edit and sound — installed-boundary gesture

**Disposition: `unrun / held`.** No hosted installed-boundary venue on frozen R18. Accepted as the recorded no-harm regression check: hosted `astrid-app` push `E2E 51501576608` (`release/18/main@0e1c937072`) vs `51239789376` (`c319703525`) = **`0` new** (byte-identical failing sets, `82` inherited) — already folded in `#5728` §4.27.3 (`#5722/8020349993`). The `playwright-timeline` job is dev-server, not the installed boundary, and `51501576608` = `36F/3P` incl. an infra `browserType.launchPersistentContext: … /opt/pw-browsers/chromium does not exist` red. Non-gating per `releases/18.md` §Cut line; wiring routed to R19.

---

## Spend & census (Phase-1 Modal L40 GPU gate)

- **Container census:** `omp-modal container list` = **`0`** active containers at `2026-12-26T03:17Z` (all R18 apps `stopped`/`ephemeral`, `0` tasks).
- **Metered today (`omp-modal billing report --for today`), `astrid-r18-*` apps:** `ap-KalVYLKNuI` (h3av) `$0.04548175` · `ap-90vNyDgDoy` (h3av) `$0.04486826` · `ap-B57kh3KjFq` (core3) `$0.07150896` · `ap-eVIAJkeZ7i` (audio3) `$0.01360089` · `ap-muop72Bth8` (audio3) `$0.00218554` ⇒ **`$0.17765`** R18 GPU metered today. (`ep-deepseek-v…` `$24.23` is the model-inference endpoint, not R18 GPU.)
- **Running R18 GPU total vs cap:** `$0.1276` (Phase-0 `R316.1`, 2026-12-23) + `$0.1776` (today) **`≈ $0.3052 / $50.00`** L40 Phase-1 reserve; R18 GPU ceiling remaining **`≈ $69.69 / $70`**.
- **Remaining Q4:** default-slot rows × placements beyond `h3_av` (`core3`, `audio3` slices executed by the sibling Phase-1 slice at `03:03–03:12Z`); full Q4 receipt + reconciliation pending that slice's fold.

---

**Non-gating statement:** Timeline Fit and Finish (`TF-1..TF-4`) is non-gating for R18 per `releases/18.md` §Cut line; this file records honest dispositions only. It merges nothing and greenlights nothing. Freeze `banodoco/astrid-app@0e1c937072` / `banodoco/astrid-agent@db6f9b3532` stays CLOSED (`0` edits).
