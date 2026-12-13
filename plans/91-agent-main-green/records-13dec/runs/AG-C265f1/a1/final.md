Changed:
astrid/agent_profiles/astrid.md: example changed from packs/media/docs/SKILL.md documenting media.clip_extract to packs/rendering/docs/SKILL.md documenting rendering.render.
tests/test_skills_selected_composition.py: in test_selected_declarations_drive_views_and_mcp only, pixel/sprites changed to generation/generate_audio, including packs/generation path and prompt checks.
tests/test_omp_agent.py: packaged-profile media path changed to rendering path; notice expectation changed to core/resources/skills/SKILL.md.
tests/test_skills_cli.py: foley changed to generation in test_external_dir_off_dry_run_is_read_only_through_cli.
Why: stale-test, confirmed. Packs pixel, foley and media were retired, and the installed notice path moved.
Source: astrid-agent 5d841e305 (5 Nov 2026, retire verified migrated copies including pixel, foley and media) and 6cb3c6504 (5 Nov 2026, notice packs/_core/docs/SKILL.md to core/resources/skills/SKILL.md). Both postdate the test lines.
The rendering guide exists and documents rendering.render. The generation pack has the generate_audio action.
Ids now passing:
tests/test_skills_selected_composition.py::test_selected_declarations_drive_views_and_mcp
tests/test_omp_agent.py::test_installed_prompt_notice_preserves_overrides_and_names_packaged_skills
tests/test_omp_agent.py::test_packaged_profile_resolves_skills_inside_selected_installation
tests/test_skills_cli.py::test_external_dir_off_dry_run_is_read_only_through_cli[install]
tests/test_skills_cli.py::test_external_dir_off_dry_run_is_read_only_through_cli[sync]
Still failing:
none of the 5 card ids.
Untouched non-card failures in the whole-file run: test_capability_index_check_is_non_mutating FAILED and test_tool_catalog_selection_preserves_declared_bindings TypeError at tests/test_skills_selected_composition.py:95 (both AG-C265f2, do not touch).
test_generate_managed_dry_run_without_comfyui_returns_target_not_ready AssertionError at tests/test_omp_agent.py:463 (uncarded, do not touch).
tests/test_skills_package_data.py::test_retained_integrations_flow_through_existing_sync_selection AssertionError at tests/test_skills_package_data.py:78, media and understanding not selected (out of scope file).
Note: tests/test_skills_installed_composition.py still uses pixel. It is AG-C266's file, out of scope, and was not edited.
Proof:
Before: bash scripts/worker-env/agent-pytest.sh -v -rA <the 5 ids> gave 5 failed (StopIteration for pixel, KeyError unknown pack foley, media is_file False, notice path mismatch).
After: same command gave 5 passed.
Whole files: bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_skills_selected_composition.py tests/test_omp_agent.py tests/test_skills_cli.py tests/test_skills_package_data.py gave 71 passed, 4 failed (the untouched failures above).