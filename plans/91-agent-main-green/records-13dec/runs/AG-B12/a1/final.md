Changed: tests/core/execution/test_openai_child_admission.py — imported PACK_API_VERSION as astrid.pack_api.VERSION and added "pack_api": "%d.%d" % PACK_API_VERSION to the schema_version 3 fixture pack.yaml in _setup.
Why: stale-test. The fixture declared schema_version 3 with no pack_api, so discovery quarantined pack 'bridge' as api_missing ("Pack does not declare pack_api compatibility", astrid/pack_validation.py:75) and every id failed with KeyError 'bridge.parent' at test line 72, reproduced 21/21 pre-fix. Source: astrid-agent commit 6cb3c650 (5 Nov 2026, 'Connect retained pack CLI validation and build consumers') introduced api_missing quarantine for v3 packs without pack_api; astrid/core/pack/cli_basic.py:132-134 states "External v3 packs must declare the pack API they target, or discovery quarantines them".
Ids now passing: 20 of 21 from the post-fix -v -rA run:
test_openai_existing_child_limits_refuse_before_upload_or_admission[limit0]
test_openai_existing_child_limits_refuse_before_upload_or_admission[limit1]
test_openai_existing_child_limits_refuse_before_upload_or_admission[limit2]
test_openai_existing_child_limits_refuse_before_upload_or_admission[limit3]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[bad-image]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[duplicate-key]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[malformed-jsonl]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[missing-producer]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[oversized-image]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[oversized-jsonl]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[too-many-outputs]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[undelegated]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[unsafe-producer]
test_openai_invalid_producer_request_never_binds_uploads_or_admits[wrong-provider]
test_openai_jsonl_and_ordered_edit_refs_are_retained_before_binding_and_upload
test_openai_managed_jsonl_custody_refusal_precedes_binding_and_mutation[malformed]
test_openai_managed_jsonl_custody_refusal_precedes_binding_and_mutation[oversized]
test_openai_managed_jsonl_custody_refusal_precedes_binding_and_mutation[unauthorized]
test_openai_managed_jsonl_custody_refusal_precedes_binding_and_mutation[wrong-hash]
test_openai_t2i_one_admitted_task_binds_frozen_outputs_and_replays
Still failing: test_openai_authenticated_managed_jsonl_and_ref_order_reach_real_materialization — TypeError: fake_urlopen() got an unexpected keyword argument 'context' at astrid/core/generation/backends/openai.py:385 via generate_core (test line 320); left red per card note, not chased.
Proof: card's reproduce command verbatim (bash scripts/worker-env/agent-pytest.sh -v -rA -m 'integration and not opt_in and not app_checkout' <the 21 ids>) pre-fix: 21 failed. Same command post-fix: 20 passed, 1 failed in 35.85s (covers the whole file: 6 test functions = 21 cases; no other test file imports this module). Single-id rerun of the remaining id with same flags: 1 failed in 5.68s.