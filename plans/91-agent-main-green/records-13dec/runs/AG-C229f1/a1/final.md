Changed: [test_qwen_21_turbo.py](/home/user/wt/91-AG-C229f1/tests/core/generation/backends/test_qwen_21_turbo.py) — scoped Qwen lock checks to rows with a repository set, kept them exact, and added an exact whisper-row check (name, repository, revision, path, destination, url, bytes, sha256) against the transcription asset via a new `_transcription_asset()` helper pinned to the shipped transcription workflow asset and the `audio/transcribe` ready asset.
Why: stale-test. astrid-agent 4a89391f8 (16 Nov 2026, 'Lock transcription engine requirements') added the large-v3-turbo row to astrid/packs/vibecomfy/models.lock.json; the four test functions last changed 8d96186db (31 Oct) and a45dd06c4 (9 Nov), before it.
Ids now passing:
test_public_lock_matches_workflow_assets
test_shipped_graph_assets_match_indexed_recipe_lock[qwen-image-2.1-turbo-edit-edit-edit/qwen_image_2_1_turbo_edit]
test_shipped_graph_assets_match_indexed_recipe_lock[qwen-image-2.1-turbo-t2i-image/qwen_image_2_1_turbo]
test_shipped_windows_recipe_accepts_updated_lock
Still failing: none of the card ids. Untouched and pre-existing: test_generate_and_h3_share_vibecomfy_pin fails at :249 (recipe sources differ by comfyui-hunyuanvideo-foley and comfyui-qwentts), as before the change.
Proof:
- Before: `bash scripts/worker-env/agent-pytest.sh -v -rA <4 ids>` — 4 failed (assert 4 == 3; extra stt/whisper/large-v3-turbo.pt; extra None).
- Before: whole file — 5 passed, 5 failed.
- After: same 4-id command — 4 passed.
- Mutation: whisper bytes 1617941637 to 1617941638 in models.lock.json, test_public_lock_matches_workflow_assets failed at the whisper tuple assert (1617941638 != 1617941637); lock restored, only the test file is modified.
- After: whole file — 9 passed, 1 failed (the untouched pre-existing test_generate_and_h3_share_vibecomfy_pin).
- Importer file tests/core/generation/test_trusted_inventory.py (imports object_info) — 10 passed, 1 failed pre-existing and unrelated: test_catalog_trust_resolves_only_a_single_declared_missing_name, AttributeError 'folder_paths' in comfy_target.py:721; object_info is unchanged by this diff.