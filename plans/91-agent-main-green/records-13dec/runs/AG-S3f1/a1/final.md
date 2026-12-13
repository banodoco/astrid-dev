Changed: tests/core/generation/test_workflow_auto_placement_proof.py — module snapshot now also captures ready_entries/action_entries during catalog_rows and shares one warmed _EntryDiscovery across all 63 rows.
Changed: tests/core/generation/test_readiness_missing_models.py — module snapshot freezes load_default/catalog_rows/user/ready/action entries plus pack_candidates/known_entries real results; fake server, settings and _local_readiness verdicts stay live per test.
Why: Cold full-catalog discovery repeated per row/test (fresh _EntryDiscovery, fresh ExtensionRegistry loads in defaults.listing, catalog_rows re-scans) made unloaded local calls 44-125 s against the 120 s timeout, so hosted load crossed it. Kind: flaky.
Ids now passing:
tests/core/generation/test_workflow_auto_placement_proof.py::test_non_registry_catalog_entries_use_default_placement
tests/core/generation/test_readiness_missing_models.py::test_a_partly_installed_default_names_only_what_is_missing
tests/core/generation/test_readiness_missing_models.py::test_defaults_is_ready_once_the_files_are_listed
tests/core/generation/test_readiness_missing_models.py::test_defaults_says_not_ready_when_the_server_lists_none_of_the_files
tests/core/generation/test_readiness_missing_models.py::test_list_and_defaults_agree_when_files_are_missing
tests/core/generation/test_readiness_missing_models.py::test_the_download_plan_and_readiness_agree[True]
tests/core/generation/test_readiness_missing_models.py::test_the_download_plan_and_readiness_agree[False]
Still failing: none.
Proof: before, bash scripts/worker-env/agent-pytest.sh -v -rA --durations=0 both files: 9 passed in 554.38 s (placement call 124.96 s, readiness calls 43.81-89.13 s); the 7 ids alone passed unloaded in 534.67 s.
Proof: after, same --durations=0 both files: 9 passed in 64.39 s, identical pass set (placement call 5.63 s setup 13.01 s, readiness calls 4.08-6.51 s setup 8.15 s).
Proof: after, exact 7 card ids with -v -rA: 7 passed in 64.15 s.
Proof: grep found no other test file importing either changed module; diff is fixture-only with no assertion, timeout or product changes.
Proof: 20 paired hosted repeat trials not run here (workers may not dispatch workflows); base rate from card evidence is hosted timeouts near 100-143 s, now replaced locally by max phase 13.01 s.
