Changed: tests/sdk/test_generation_verified_preparation_gr03.py only — producer fixture now offers qwen21 target nodes and root files (qwen_image_2.1_turbo_int8_convrot.safetensors, qwen3vl_8b_int8_convrot.safetensors, qwen_image_2.1_vae_bf16.safetensors), expected entry is qwen-image-2.1-turbo, vae path in changed-bytes and target-missing tests renamed, and KSampler seed/steps assertions became RandomNoise noise_seed, ManualSigmas sigmas, and TextEncodeQwenImage21 prompt assertions (qwen t2i has no steps input).

Why: stale-test. _prepare_verified_image_recipe selects the catalog's first preferred producer and never tries another candidate after an error, but the fixture offered only z-image models, so qwen resolution failed into the forbidden /internal/folder_paths call. Source quoted on the card: astrid-agent 8d96186db (31 Oct 2026, '006_GB_QWEN21_TURBO_R2') added qwen-image-2.1-turbo with a local t2i template to astrid/core/model_catalog/models.yaml (absent at b37482268, 30 Oct); models.yaml:50 calls the qwen21 paths the official defaults (names at :63-65); the test file last changed da41b15b2 (29 Oct 2026), before that commit; tests/sdk/test_generation_defaults_075a.py:20,65-69 pins qwen21 as default and passes. request_json and submit_prompt stay forbidden mocks and are asserted not called.

Ids now passing:
test_complete_frozen_recipe_matches_members_and_detached_approval
test_preparation_errors_do_not_try_another_catalog_candidate
test_randomness_is_resolved_before_binding_and_no_files_are_reopened_after_freeze
test_target_model_missing_from_actual_root_fails_closed

Still failing:
test_opaque_target_model_alias_is_rejected — AssertionError: unexpected endpoint operation. It is not reachable with qwen names, and was already failing this way before the change: FLUX1\ae.safetensors is not a declared qwen vae name (models.yaml:65 has only qwen_image_2.1_vae_bf16.safetensors), so role resolution misses and the attached placement path calls folder_paths through the forbidden request_json before the exact-relative guard in generation.py:1139 can run. Left untouched per card.
test_missing_target_schema_fails_closed — AttributeError: 'NoneType' object has no attribute 'runtime_nodes'. Same first failure as baseline; held product bug, left untouched per card.

Proof:
bash scripts/worker-env/agent-pytest.sh -v -rA <4 card ids> before change: 4 failed (unexpected endpoint operation via comfy_target.py:790,721,261; preparation-errors assert 'qwen-image-2.1-turbo' == 'z-image' at :172).
bash scripts/worker-env/agent-pytest.sh -v -rA tests/sdk/test_generation_verified_preparation_gr03.py before change: 16 passed, 6 failed.
bash scripts/worker-env/agent-pytest.sh -v -rA <4 card ids> after change: 4 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/sdk/test_generation_verified_preparation_gr03.py tests/sdk/test_generation_defaults_075a.py after change: 35 passed, 2 failed (the two untouched ids above).