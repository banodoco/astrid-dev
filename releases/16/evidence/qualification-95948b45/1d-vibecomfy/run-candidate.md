# R16-Q-96 VibeComfy local candidate diagnostic

## Scope and identity

- Repository: `https://github.com/banodoco/VibeComfy.git`, cloned anonymously with Git credential helper disabled.
- Requested candidate checkout: detached `c6c897c24556cadf6b36b0ec2e8235bcfad3600c`.
- Final explicit remote fetch: `2026-12-03T07:30:07Z`; `origin/release/16/main` resolved to full SHA `c6c897c24556cadf6b36b0ec2e8235bcfad3600c`, matching checkout.
- Checkout remained clean after both runs.
- Setup: `bash /home/user/astrid-dev/env/vc-setup.sh`; exit 0. Python 3.13.18, pytest 9.0.3, pytest-cov 7.1.0. Full setup output: [vc-setup.log](vc-setup.log).
- q74 `to-codex.md` was read after clone/checkout, setup, fetch, and both runs; no additional notes were present.

## Commands and evidence

Commands ran from `/home/user/codex/q96` unless noted. Clone stdout began `Cloning into 'VibeComfy'...`; clone exit 0. Checkout output: `HEAD is now at c6c897c2 Merge pull request #232 from banodoco/release/16/p90-ws4-producer`; checkout exit 0. Fetch stdout was empty; fetch exit 0 and SHA is recorded above.

```sh
git -c credential.helper= -c core.askPass=true clone https://github.com/banodoco/VibeComfy.git VibeComfy
git -C VibeComfy checkout --detach c6c897c24556cadf6b36b0ec2e8235bcfad3600c
git -c credential.helper= -C VibeComfy fetch --no-tags origin refs/heads/release/16/main:refs/remotes/origin/release/16/main
git -C VibeComfy rev-parse refs/remotes/origin/release/16/main
bash /home/user/astrid-dev/env/vc-setup.sh
```

Both test runs used the exact runsheet 1d command, from `/home/user/codex/q96/VibeComfy`, with only the destination log differing:

```sh
PYTEST_ADDOPTS=-rA /home/user/astrid-dev/env/vc-pytest.sh -q --tb=short \
 tests/test_workflow_bundle_imports.py tests/test_cli_loader.py tests/test_import_command.py tests/test_node_command.py tests/test_node_source.py tests/test_scratchpad_loader.py tests/test_virtual_wire_round_trip.py tests/test_strict_ready.py tests/test_strict_ready_gate.py tests/test_porting_workbench.py tests/test_porting_inventory.py tests/test_cli_misc.py tests/test_cli_sources_workflows_nodes.py tests/test_porting_convert.py tests/test_plugin_discovery.py tests/test_agent_acceptance.py tests/test_comfy_nodes_agent_backend_spine.py tests/test_porting_edit_apply.py tests/test_porting_edit_ops.py tests/test_porting_edit_corpus.py tests/test_porting_ui_materialize.py tests/test_coverage_policy.py tests/test_v26_canonical_parity.py::test_canonical_parity_reports_hash_mismatch tests/test_v26_canonical_parity.py::test_canonical_parity_reports_missing_and_extra_templates tests/test_v26_canonical_parity.py::test_canonical_parity_rejects_new_unbuildable_template tests/test_v26_canonical_parity.py::test_canonical_parity_update_rewrites_baseline tests/test_v26_canonical_parity.py::test_canonical_parity_update_refuses_unbuildable_template tests/test_v26_canonical_parity.py::test_canonical_parity_excludes_manual_templates \
 --cov=vibecomfy --cov-report=term-missing --cov-report=xml
```

## Run results

| Pass | Start UTC | End UTC | Wall duration | Pytest duration | Exit | Summary |
|---|---|---|---:|---:|---:|---|
| 1 | 2026-12-03 07:30:22Z | 2026-12-03 07:35:02Z | 4m40s | 276.88s | 1 | 9 failed, 758 passed, 9 skipped, 27 warnings |
| 2 | 2026-12-03 07:35:19Z | 2026-12-03 07:40:02Z | 4m43s | 279.87s | 1 | 9 failed, 758 passed, 9 skipped, 27 warnings |

Both passes produced the same nine failing IDs:

- `tests/test_cli_loader.py::test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-api.json-payload0]`
- `tests/test_cli_loader.py::test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-ui.json-payload1]`
- `tests/test_cli_loader.py::test_run_binds_public_inputs_without_mutating_candidate`
- `tests/test_strict_ready_gate.py::test_schema_default_omission_survives_envelope_round_trip`
- `tests/test_cli_misc.py::test_cli_command_registry_is_explicit_and_ordered`
- `tests/test_cli_sources_workflows_nodes.py::test_workflows_lens_json_output`
- `tests/test_agent_acceptance.py::test_acceptance_inspect_contract_and_doctor_surfaces_align_for_z_image`
- `tests/test_comfy_nodes_agent_backend_spine.py::test_runtime_json_model_turn_retries_malformed_worker_json`
- `tests/test_coverage_policy.py::test_make_installers_support_uv_venvs_without_pip`

Parent-reported strict comparison to both references: exit 0, nine matching failures, zero regressions. No comparator was run here.

## Files

- [vc-r16-fast-1.log](vc-r16-fast-1.log), [vc-r16-fast-2.log](vc-r16-fast-2.log): full pytest output, including `-rA` per-test outcomes.
- [vc-r16-fast-1.meta](vc-r16-fast-1.meta), [vc-r16-fast-2.meta](vc-r16-fast-2.meta), [vc-r16-fast-1.exit](vc-r16-fast-1.exit), [vc-r16-fast-2.exit](vc-r16-fast-2.exit): timestamps and process exits.
- [vc-setup.log](vc-setup.log), vc-setup.exit (`vc-setup.exit`, not kept in the repository): setup output and exit.

Diagnostic local scoped suite only; no comparator, GitHub write, CI dispatch, RunPod, or credentials used.
