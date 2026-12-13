Changed: tests/packs/timeline/test_verbs_working_copy.py — handler identity replaced with provided-name, _lookup identity to cli_working helper, and stub dispatch call assertion.
Changed: tests/packs/timeline/test_cli_edit_flags.py — __wrapped__ identity replaced with _lookup identities for _cmd_edit/_as_timeline_verb and wrapped dispatch call assertion.
Changed: tests/packs/timeline/test_cli_find.py — handler identity replaced with __name__ _find_run_find plus _lookup identity to cli_find.run_find; existing real handler call kept.
Changed: tests/packs/timeline/test_cli_v3_sweep_log.py — edit/check __name__ and log identity replaced with _lookup identities plus wrapped/plain dispatch call assertions; client/sweep/verify/json assertions kept.
Why: stale-test. Timeline verbs now bind through astrid/core/cli/domain_timelines.py:53-70 _provided/_provided_wrapper (run closure, _lookup at call time, __name__ set only by _provided), so identity/__wrapped__/__name__-of-helper assertions no longer hold.
Why: source quoted: astrid-agent commit edaa8e7c (5 Nov 2026, 'Port retained pack framework and transaction baseline') introduced _provided/_provided_wrapper in astrid/core/cli/domain_timelines.py; it postdates test_verbs_working_copy.py (1 Nov), test_cli_edit_flags.py (24 Oct) and test_cli_find.py (14 Oct).
Why: for test_cli_v3_sweep_log.py, git log -S shows its handler assertions were introduced in 71d43e003 (14 Oct 2026), before edaa8e7c; 2c781179 (5 Dec) touched only the label test in that file, and no post-5-Dec source other than merge f7efe996f carrying the same binding unchanged was found.
Ids now passing: tests/packs/timeline/test_verbs_working_copy.py::test_each_verb_parses_to_its_handler[argv0-_cmd_words]
Ids now passing: tests/packs/timeline/test_verbs_working_copy.py::test_each_verb_parses_to_its_handler[argv1-_cmd_lines]
Ids now passing: tests/packs/timeline/test_verbs_working_copy.py::test_each_verb_parses_to_its_handler[argv2-_cmd_lint]
Ids now passing: tests/packs/timeline/test_verbs_working_copy.py::test_each_verb_parses_to_its_handler[argv3-_cmd_discard]
Ids now passing: tests/packs/timeline/test_verbs_working_copy.py::test_each_verb_parses_to_its_handler[argv4-_cmd_duplicate]
Ids now passing: tests/packs/timeline/test_cli_edit_flags.py::test_edit_parses_to_its_handler[argv0]
Ids now passing: tests/packs/timeline/test_cli_edit_flags.py::test_edit_parses_to_its_handler[argv1]
Ids now passing: tests/packs/timeline/test_cli_find.py::test_find_verb_registered_and_a_miss_suggests_nearest_phrases
Ids now passing: tests/packs/timeline/test_cli_v3_sweep_log.py::test_timeline_cli_binds_check_log_and_sweep_to_the_shared_client
Still failing: none (card ids).
Still failing: held non-card test_duplicate_is_all_or_nothing — AttributeError: 'Timelines' object has no attribute 'history' (left red per card).
Still failing: held non-card test_normal_commit_conflict_keeps_head_and_has_no_force_overwrite — ERROR at setup: assert PosixPath(site-packages) == PosixPath(runtime) (left red per card).
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA '<9 card ids, each single-quoted>' before fix: 9 failed.
Proof: same command after fix: 9 passed.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA tests/packs/timeline/test_verbs_working_copy.py tests/packs/timeline/test_cli_edit_flags.py tests/packs/timeline/test_cli_find.py tests/packs/timeline/test_cli_v3_sweep_log.py: 93 passed, 1 failed, 1 error (the two held non-card ids above).
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA tests/packs/timeline/test_parent_clips.py tests/packs/timeline/test_cli_parity.py: 94 passed, 3 failed with unrelated product causes (pack not installed, tracks in create config, publish invalid choice); imported symbols bundle/FPS unchanged.