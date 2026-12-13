Changed: [tests/_checkouts.py](/home/user/wt/91-AG-A2c/tests/_checkouts.py:80) — runpod_lifecycle_checkout now reads ASTRID_TEST_LIFECYCLE_CHECKOUT.
Changed: [tests/core/generation/test_engine_release.py](/home/user/wt/91-AG-A2c/tests/core/generation/test_engine_release.py:40) — resolver case and required_env entry now name ASTRID_TEST_LIFECYCLE_CHECKOUT.
Why: env. CI and agent-pytest.sh set ASTRID_TEST_LIFECYCLE_CHECKOUT, but the helper read ASTRID_RUNPOD_LIFECYCLE_CHECKOUT, so it ignored the Git checkout CI provides and refused on the derived non-Git package.
Why: Before the fix, the only readers of the old name in tests/ were those two scope files; test_runpod_host_endpoint_r5.py already reads the new name and was not changed.
Ids now passing: none of the 8 card ids.
Still failing: test_actual_whole_wheels_build_extract_installed_canonical_dryrun — ERROR at setup: AssertionError: The derived RunPod checkout is not a Git checkout; set ASTRID_RUNPOD_CHECKOUT to a Git checkout.
Still failing: test_archive_digest_tamper_refused_before_extraction — same first failure at runpod_checkout().
Still failing: test_explicit_entrypoint_verifier_refuses_fixture_and_tamper — same first failure at runpod_checkout().
Still failing: test_fixture_cannot_launch_install_or_startup — same first failure at runpod_checkout().
Still failing: test_production_build_refuses_incomplete_inputs — same first failure at runpod_checkout().
Still failing: test_provenance_must_bind_all_product_wheels — same first failure at runpod_checkout().
Still failing: test_retained_file_tamper_and_extra_file_refused — same first failure at runpod_checkout().
Still failing: test_retained_release_binds_plain_comfyui_and_selected_client — same first failure at runpod_checkout().
Still failing note: the lifecycle step now passes; the next step needs a RunPod Git checkout that CI, agent-setup.sh and agent-pytest.sh do not provide, so it was left red outside this scope.
Proof: before fix, `bash scripts/worker-env/agent-pytest.sh -v -rA <8 ids>` gave 8 errors, first failure naming ASTRID_RUNPOD_LIFECYCLE_CHECKOUT.
Proof: after fix, the same command gave 8 errors at ASTRID_RUNPOD_CHECKOUT, and lifecycle resolution no longer fails.
Proof: probe /tmp/probe_lifecycle_unset.py with the venv python gave UNSET_REFUSES and NON_GIT_REFUSES naming ASTRID_TEST_LIFECYCLE_CHECKOUT, and GIT_OK for the real lifecycle checkout.
Proof: `bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/generation/test_engine_release.py` gave 7 passed, 8 errors.
Proof: `bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/generation/test_engine_readiness.py` gave 69 passed, 0 failed; it imports tests/_checkouts.py but does not use the lifecycle helper.