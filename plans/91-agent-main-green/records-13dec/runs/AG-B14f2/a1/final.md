Changed: tests/packs/rendering/test_live_source_label_native.py — restore retained parent via same timeline.restore commit before CaptureRuntime construction; content_sha256 bare hex via removeprefix; pop opaque_asset with other opaque_* fields.
Why: stale-test. Before: 16 ERROR at setup, IndexError at tests/sdk/test_capture_source_runtime.py:41 via test_live_source_label_native.py:101. Source: astrid-agent 915bd2a59 (23 Oct 2026) "test: migrate scene capture fixture to semantic Runtime source: Keep scene dispatch pins bound to the captured timeline and revision IDs" made CaptureRuntime read head occurrences[0] at construction (lines 40-48); it postdates this file's last change 5c0a1ab5d (21 Oct 2026). Reorder alone exposed two masked setup refusals in same fixture, fixed same-file: provider requires 64-char bare hex content_sha256 (Runtime normalises with removeprefix) and refuses unknown key opaque_asset. All assertions and restore payload/key/publisher kept.
Ids now passing: none of the 16 locally; all 16 now pass setup. Non-card ids in file pass: test_recorded_snapshot_and_bundle_bytes_are_never_recertified[False], [True].
Still failing: local env only (missing Remotion package / ASTRID_REMOTION_PROJECT_DIR, Node here v22 not 20.19.4):
- test_cas_and_unclaimed_inputs_stay_uncertified[False] — CapabilityValidationError: installed Remotion package is missing
- test_cas_and_unclaimed_inputs_stay_uncertified[True] — CapabilityValidationError: installed Remotion package is missing
- test_forged_capture_refuses_before_any_writes[config] — installed Remotion package is missing
- test_forged_capture_refuses_before_any_writes[expansion] — installed Remotion package is missing
- test_forged_capture_refuses_before_any_writes[missing-media] — installed Remotion package is missing
- test_forged_capture_refuses_before_any_writes[registry] — installed Remotion package is missing
- test_replacement_refuses_before_label[config] — installed Remotion package is missing
- test_replacement_refuses_before_label[metadata] — installed Remotion package is missing
- test_replacement_refuses_before_label[prepared] — installed Remotion package is missing
- test_replacement_refuses_before_label[ref] — installed Remotion package is missing
- test_replacement_refuses_before_label[registry] — installed Remotion package is missing
- test_replacement_refuses_before_label[source] — installed Remotion package is missing
- test_retained_source_reaches_exact_final_root_inside_normal_lifetime[False] — KeyError: 'ASTRID_REMOTION_PROJECT_DIR'
- test_retained_source_reaches_exact_final_root_inside_normal_lifetime[True] — KeyError: 'ASTRID_REMOTION_PROJECT_DIR'
- test_runtime_capture_ref_reaches_existing_host_source[False] — installed Remotion package is missing
- test_runtime_capture_ref_reaches_existing_host_source[True] — working copy cannot be projected: installed Remotion package is missing
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA -m 'integration and not opt_in and not app_checkout' <16 ids> before: 16 errors (IndexError); after reorder: 16 errors (content_sha256 refusal), then 16 errors (opaque_asset refusal), then 16 failed/0 errors env. Full file same command on tests/packs/rendering/test_live_source_label_native.py: 16 failed, 2 passed. tests/packs/rendering/test_fast_lane.py (only docstring reference): 13 passed.