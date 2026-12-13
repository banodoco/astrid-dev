[Running the remaining importing test files; script checks follow once that run lands.]Changed:
- scripts/gen_capability_index.py: added non-mutating --check (renders block, compares target, prints stale path to stderr and exits 1, exits 0 when fresh, never writes; write mode unchanged); hoisted availability_declaration() to once per _executor_rows call.
- scripts/gen_tool_catalog.py: generate(selected_pack_ids=None) filters by pack id (None = all packs byte-for-byte, () = no tools); sorting, duplicate-id refusal and hashes unchanged.

Why: product-bug, confirmed. Pre-fix: SystemExit 2 "unrecognized arguments: --check" at scripts/gen_capability_index.py:206, and TypeError unexpected keyword 'selected_pack_ids' at tests/test_skills_selected_composition.py:95; neither API exists in reachable history. After --check alone the capability test timed out (>120s) because _executor_rows rebuilt availability_declaration() per executor (~1s x 42 per render, 3 renders in the test); the hoist fixes that in the allowed file with identical output (committed-index test passes). Write-mode always-0 return left unchanged per card note: no caller or test states another code, and scripts/reshape/check_doc_references.py compares bytes on a temp copy.

Ids now passing:
- tests/test_skills_selected_composition.py::test_capability_index_check_is_non_mutating PASSED
- tests/test_skills_selected_composition.py::test_tool_catalog_selection_preserves_declared_bindings PASSED

Still failing:
- none of the card ids.
- tests/test_skills_selected_composition.py::test_selected_declarations_drive_views_and_mcp: StopIteration at :35, "pixel" pack absent from this checkout and from git history at astrid/packs/pixel; pre-existing, outside changed code paths.
- tests/core/generation/test_moved_data_composition.py::test_explicit_renderer_inventory_never_reads_ambient_or_unselected_bytes[True]: AssertionError reading .../render_fixture/unselected.py via capability_ledger/loader/pack_imports (untouched files); pre-existing ([False] passed).

Proof:
- Pre-fix: bash scripts/worker-env/agent-pytest.sh -v -rA <2 ids> -> 2 failed (lines above).
- Post-fix same command -> 2 passed in 52.83s (intermediate --check-only run: 1 passed, 1 timeout-failed in 123.12s, before the hoist).
- bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_skills_selected_composition.py tests/test_artifact_manifest.py tests/test_tool_catalog_v3.py tests/core/generation/test_generation_index.py tests/reshape/test_check_doc_references.py -> 50 passed, 1 failed (pixel, above) in 73.96s.
- Same harness on tests/core/generation/test_moved_data_composition.py tests/core/generation/test_availability.py -> 22 passed, 1 failed (ambient[True], above).
- Extra run over test_listing.py, test_catalog_auto_placement_proof.py, test_workflow_auto_placement_proof.py, test_entry_readiness.py was terminated by me with no output collected (buffered tail, still running); no counts claimed for it. Those files only import the unchanged _in_repo_packs_only helper.
- Scripts: gen_tool_catalog.py --check exit 0; gen_capability_index.py --check and write-mode regeneration under the agent-pytest harness env (PYTHONPATH=<env>/vibecomfy etc.) exit 0 and leave committed astrid/tools/catalog.json and astrid/packs/_core/docs/references/capabilities.md unchanged (git status shows only the two script files). A direct run without the vibecomfy PYTHONPATH reported the capability index stale (missing local template rows) and was regenerated under harness env back to byte-identical committed content.Changed:
- scripts/gen_capability_index.py: added non-mutating --check (renders block, compares target, prints stale path to stderr and exits 1, exits 0 when fresh, never writes; write mode unchanged); hoisted availability_declaration() to once per _executor_rows call.
- scripts/gen_tool_catalog.py: generate(selected_pack_ids=None) filters by pack id (None = all packs byte-for-byte, () = no tools); sorting, duplicate-id refusal and hashes unchanged.

Why: product-bug, confirmed. Pre-fix: SystemExit 2 "unrecognized arguments: --check" at scripts/gen_capability_index.py:206, and TypeError unexpected keyword 'selected_pack_ids' at tests/test_skills_selected_composition.py:95; neither API exists in reachable history. After --check alone the capability test timed out (>120s) because _executor_rows rebuilt availability_declaration() per executor (~1s x 42 per render, 3 renders in the test); the hoist fixes that in the allowed file with identical output (committed-index test passes). Write-mode always-0 return left unchanged per card note: no caller or test states another code, and scripts/reshape/check_doc_references.py compares bytes on a temp copy.

Ids now passing:
- tests/test_skills_selected_composition.py::test_capability_index_check_is_non_mutating PASSED
- tests/test_skills_selected_composition.py::test_tool_catalog_selection_preserves_declared_bindings PASSED

Still failing:
- none of the card ids.
- tests/test_skills_selected_composition.py::test_selected_declarations_drive_views_and_mcp: StopIteration at :35, "pixel" pack absent from this checkout and from git history at astrid/packs/pixel; pre-existing, outside changed code paths.
- tests/core/generation/test_moved_data_composition.py::test_explicit_renderer_inventory_never_reads_ambient_or_unselected_bytes[True]: AssertionError reading .../render_fixture/unselected.py via capability_ledger/loader/pack_imports (untouched files); pre-existing ([False] passed).
- tests/core/generation/test_catalog_auto_placement_proof.py (287 items) and tests/core/generation/test_listing.py: no result collected; the catalog proof run was terminated by me after >13 minutes without output (buffered tail), and test_listing.py was not run. No pass/fail claimed for either.

Proof:
- Pre-fix: bash scripts/worker-env/agent-pytest.sh -v -rA <2 ids> -> 2 failed (lines above).
- Post-fix same command -> 2 passed in 52.83s (intermediate --check-only run: 1 passed, 1 timeout-failed in 123.12s, before the hoist).
- bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_skills_selected_composition.py tests/test_artifact_manifest.py tests/test_tool_catalog_v3.py tests/core/generation/test_generation_index.py tests/reshape/test_check_doc_references.py -> 50 passed, 1 failed (pixel, above) in 73.96s.
- Same harness on tests/core/generation/test_moved_data_composition.py tests/core/generation/test_availability.py -> 22 passed, 1 failed (ambient[True], above).
- Same harness per file: tests/core/generation/test_workflow_auto_placement_proof.py -> 1 passed in 150.42s; tests/packs/runpod/test_entry_readiness.py -> 16 passed in 18.39s; tests/core/generation/test_catalog_auto_placement_proof.py -> terminated incomplete, no counts; tests/core/generation/test_listing.py -> not run.
- Scripts: gen_tool_catalog.py --check exit 0; gen_capability_index.py --check and write-mode regeneration under the agent-pytest harness env (PYTHONPATH=<env>/vibecomfy etc.) exit 0 and leave committed astrid/tools/catalog.json and astrid/packs/_core/docs/references/capabilities.md unchanged (git status shows only the two script files). A direct run without the vibecomfy PYTHONPATH reported the capability index stale (missing local template rows) and was regenerated under harness env back to byte-identical committed content.