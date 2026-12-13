Changed: tests/test_journey_diagnostic_checkpoint.py: restored `@pytest.mark.skipif(sys.platform != "win32", reason="requires native Windows byte-range locks")` (reverts attempt-1 hunk 3).
Changed: tests/test_journey_windows_acl_capture.py: restored `import sys` and `@pytest.mark.skipif(sys.platform != 'win32', reason='requires Windows security APIs')` (reverts attempt-1 hunk 4).
Changed: tests/test_ci_journey.py: unchanged this attempt; attempt-1 LEGIT hunks 1-2 kept as committed (+8 lines vs base f7efe996f).

Why: kind env. Orchestrator ruling option A (binding): keep LEGIT hunks 1-2, restore both skipif lines and `import sys`, leave the 2 Windows ids red for a follow-up card owning ci.yml. The `windows_native` lane has no CI step selecting these ids, so the marker was TRUE-HIDING. R0 id unchanged: D5 retire candidate.

Ids now passing: tests/test_ci_journey.py::test_macos_cleanup_receipt_fails_if_r1_service_remains; tests/test_ci_journey.py::test_windows_release0_failure_retains_raw_bootstrap_and_exit_through_cleanup.

Still failing:
- tests/test_journey_diagnostic_checkpoint.py::test_native_windows_locked_owner_file_is_not_read: undeclared skip (Skipped: requires native Windows byte-range locks) - ERROR at setup, left red per ruling.
- tests/test_journey_windows_acl_capture.py::test_windows_explicit_users_ace_and_hardlink: undeclared skip (Skipped: requires Windows security APIs) - ERROR at setup, left red per ruling.
- tests/test_journey_diagnostic_checkpoint.py::test_real_r0_realm_checkpoint_when_runtime_checkout_available: undeclared skip (Skipped: set JOURNEY_TEST_R0_RUNTIME to the frozen R0 Runtime checkout) - FAILED, D5 retire candidate, untouched.

Proof: Before changes (attempt-1 head): `bash scripts/worker-env/agent-pytest.sh -v -rA <5 ids>` = 2 passed, 2 skipped (windows_native), 1 failed. After changes, same command = 2 passed, 1 failed, 2 errors. Full files: `bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_journey_windows_acl_capture.py tests/test_journey_diagnostic_checkpoint.py` = 14 passed, 1 failed, 2 errors; `bash scripts/worker-env/agent-pytest.sh -v -rA tests/test_ci_journey.py` = 123 passed, 16 failed, 1 skipped. The 16 are pre-existing local failures in untouched tests (sampled: ValueError: --run-root must be a child of the runner temporary directory, scripts/ci_journey.py:1551); monkeypatch setenv in the 2 card tests cannot affect them. Diff vs base f7efe996f is only tests/test_ci_journey.py +8.