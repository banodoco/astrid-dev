Changed: none in attempt 2.
Changed: tests/_checkouts.py already had the attempt 1 lifecycle rename in HEAD.
Changed: tests/core/generation/test_engine_release.py already had the attempt 1 lifecycle rename in HEAD.
Why: env. The lifecycle helper now reads ASTRID_TEST_LIFECYCLE_CHECKOUT as CI sets.
Why: that cause is fixed, but a second missing input now blocks the same ids.
Why: no workflow or worker script sets ASTRID_RUNPOD_CHECKOUT or provides a RunPod git checkout.
Why: the worker provides only the installed PyPI runpod 1.12.0 wheel in site-packages.
Why: the runtime and lifecycle checkouts are shallow, so their BASES commits are absent for git diff.
Why: hatchling is also absent, so a lifecycle source wheel build with --no-build-isolation cannot run.
Why: a complete fix needs a held file, namely .github/workflows/ci.yml or scripts/worker-env/agent-setup.sh and agent-pytest.sh, to provide a full RunPod checkout and full histories.
Ids now passing: none of the eight ids.
Still failing: test_actual_whole_wheels_build_extract_installed_canonical_dryrun — AssertionError: The derived RunPod checkout is not a Git checkout; set ASTRID_RUNPOD_CHECKOUT to a Git checkout.
Still failing: test_archive_digest_tamper_refused_before_extraction — same first failure.
Still failing: test_explicit_entrypoint_verifier_refuses_fixture_and_tamper — same first failure.
Still failing: test_fixture_cannot_launch_install_or_startup — same first failure.
Still failing: test_production_build_refuses_incomplete_inputs — same first failure.
Still failing: test_provenance_must_bind_all_product_wheels — same first failure.
Still failing: test_retained_file_tamper_and_extra_file_refused — same first failure.
Still failing: test_retained_release_binds_plain_comfyui_and_selected_client — same first failure.
Proof: bash scripts/worker-env/agent-pytest.sh -v -rA with the eight ids — 0passed, 8 errors in 0.80s, all at setup in wheel_inputs.
Proof: grep of tests/ and workflows for ASTRID_RUNPOD_CHECKOUT, ASTRID_RUNPOD_LIFECYCLE_CHECKOUT, and ASTRID_TEST_LIFECYCLE_CHECKOUT — lifecycle now matches CI, RunPod is set nowhere.
Proof: git cat-file and git diff checks — astrid BASE exists, runtime and lifecycle BASE objects are absent in shallow checkouts.
Proof: venv python import hatchling — ModuleNotFoundError.