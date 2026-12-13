Changed: tests/sdk/test_timeline_checkout_history.py - added 'acknowledged' to the exact state key set at line 75.
Changed: tests/sdk/test_timeline_commit_provider_runtime.py - select tracks by id; assert one label is 'one' and, when selected, two label is 'Two'.
Why: stale-test. Reproduced first failures were Extra: acknowledged at checkout_history.py:75 and label present on V1 at commit_provider_runtime.py:81.
Why: Source e41817f8a (31 Oct 2026, 'fix: recover interrupted cross-actor pending closure', sync.py:1405-1408 acknowledged state) postdates checkout test f3afc274b (20 Oct 2026).
Why: Source 8c026af80 (18 Nov 2026, 'Label tracks with their id wherever a whole-document candidate or new track ...', capture.py:280 label_track_with_id) postdates commit-provider test 78f4ef0d1 (23 Oct 2026); Runtime seeds labelled V1/A1, so tracks[0]/[1] are no longer authored one/two.
Ids now passing: tests/sdk/test_timeline_checkout_history.py::test_checkout_accepted_inverse_reload_retry_and_redo_leave_draft_untouched
Ids now passing: tests/sdk/test_timeline_commit_provider_runtime.py::test_public_undo_redo_persists_v2_effect_bindings[False]
Ids now passing: tests/sdk/test_timeline_commit_provider_runtime.py::test_public_undo_redo_persists_v2_effect_bindings[True]
Still failing: card ids: none
Still failing: non-card test_structural_reservations_and_receipt_retry_survive_runtime_restart - RuntimeErrorBase: Additional properties are not allowed ('opaque' was unexpected)
Still failing: non-card test_restore_inverse_redo_and_exact_retry_survive_runtime_restart - RuntimeErrorBase: Additional properties are not allowed ('unknown' was unexpected)
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA tests/sdk/test_timeline_checkout_history.py::test_checkout_accepted_inverse_reload_retry_and_redo_leave_draft_untouched - 1 passed; before fix 1 failed at :75 Extra: acknowledged.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA -m 'integration and not opt_in and not app_checkout' 'tests/sdk/test_timeline_commit_provider_runtime.py::test_public_undo_redo_persists_v2_effect_bindings[False]' 'tests/sdk/test_timeline_commit_provider_runtime.py::test_public_undo_redo_persists_v2_effect_bindings[True]' - 2 passed; before fix 2 failed at :81.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA tests/sdk/test_timeline_checkout_history.py - 4 passed.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA -m 'integration and not opt_in and not app_checkout' tests/sdk/test_timeline_commit_provider_runtime.py - 2 passed, 2 failed (the non-card ids above; edit is inside the first test only, so unrelated and out of scope).