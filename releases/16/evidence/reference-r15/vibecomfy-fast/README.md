<!-- Provenance: Codex worker R16-Q-04 (Luna) for the Release 16 Qualifier, 29 Nov 2026. Two complete local runs an hour apart; the Qualifier checked that the logs are distinct runs with the same 9 failing ids. Counts were not independently re-derived. Replaces the empty vibecomfy-r15-failing-ids.txt from #2254: row 1d reference now exists. -->
# VibeComfy Release 15 fast reference

## Scope and checkout

- VibeComfy HEAD: `55c3948212d23cf037fae8a4c6faad77d33e7279` (requested Release 15 head).
- `astrid-dev` HEAD: `364be87470afbd85d6469103f3a0481bb33419b1`.
- VibeComfy working tree was clean before setup and remains clean after the runs.
- The Makefile defines 21 `FAST_PYTEST` feature files, one `tests/test_coverage_policy.py` entry, and six individual `FAST_POLICY_TESTS` parity selectors (28 total selected arguments). This matches 21 feature files and six selectors, with the additional policy module entry.
- Only that scoped selection was run. No broad suite, CI, GitHub write, pod, or paid resource was used.

## Setup and versions

Setup command, run from `/home/user/codex/q4/VibeComfy`:

```bash
bash ../astrid-dev/env/vc-setup.sh
```

The setup script created the isolated environment at `/home/user/codex/q4/VibeComfy.env/venv` and installed the frozen project development dependencies, then `pip`, `build==1.4.0`, and `hatchling>=1.20` as directed by the script. Setup completed successfully.

- Python: 3.13.18
- uv: 0.11.32
- pytest: 9.0.3
- pytest-cov: 7.1.0
- coverage: 7.14.0
- pip: 26.2.2

## Exact test command

Run from `/home/user/codex/q4/VibeComfy`; it was executed twice with the same selection and flags:

```bash
PYTEST_ADDOPTS=-rA bash ../astrid-dev/env/vc-pytest.sh -q --tb=short \
  tests/test_workflow_bundle_imports.py \
  tests/test_cli_loader.py \
  tests/test_import_command.py \
  tests/test_node_command.py \
  tests/test_node_source.py \
  tests/test_scratchpad_loader.py \
  tests/test_virtual_wire_round_trip.py \
  tests/test_strict_ready.py \
  tests/test_strict_ready_gate.py \
  tests/test_porting_workbench.py \
  tests/test_porting_inventory.py \
  tests/test_cli_misc.py \
  tests/test_cli_sources_workflows_nodes.py \
  tests/test_porting_convert.py \
  tests/test_plugin_discovery.py \
  tests/test_agent_acceptance.py \
  tests/test_comfy_nodes_agent_backend_spine.py \
  tests/test_porting_edit_apply.py \
  tests/test_porting_edit_ops.py \
  tests/test_porting_edit_corpus.py \
  tests/test_porting_ui_materialize.py \
  tests/test_coverage_policy.py \
  tests/test_v26_canonical_parity.py::test_canonical_parity_reports_hash_mismatch \
  tests/test_v26_canonical_parity.py::test_canonical_parity_reports_missing_and_extra_templates \
  tests/test_v26_canonical_parity.py::test_canonical_parity_rejects_new_unbuildable_template \
  tests/test_v26_canonical_parity.py::test_canonical_parity_update_rewrites_baseline \
  tests/test_v26_canonical_parity.py::test_canonical_parity_update_refuses_unbuildable_template \
  tests/test_v26_canonical_parity.py::test_canonical_parity_excludes_manual_templates \
  --cov=vibecomfy --cov-report=term-missing --cov-report=xml
```

The wrapper runs pytest with isolated environment variables and a fresh basetemp directory. `PYTEST_ADDOPTS=-rA` retains per-ID outcomes in the logs. Coverage is visibility-only for this target; the output reported 35% total coverage and imposed no floor.

## Results

| Pass | Result | Duration |
|---|---|---:|
| 1 | 9 failed, 758 passed, 9 skipped, 27 warnings | 348.95 s (5:48) |
| 2 | 9 failed, 758 passed, 9 skipped, 27 warnings | 358.71 s (5:58) |

All nine failing IDs were identical on both complete passes. `python3 -I astrid-dev/env/baseline-diff.py --baseline r15-pass1=out/vc-r15-fast-1.log --candidate out/vc-r15-fast-2.log --out out/r15-comparison` reports 9 preexisting, 0 regression, 0 no-baseline, 0 fixed, and 0 missing. There were no flaky IDs.

The nine failed IDs are listed in [vibecomfy-r15-failing-ids.txt](/home/user/codex/q4/out/vibecomfy-r15-failing-ids.txt). Per-ID combined outcomes are in [vibecomfy-r15-fast-ids.tsv](/home/user/codex/q4/out/vibecomfy-r15-fast-ids.tsv); [vibecomfy-r15-flaky-ids.txt](/home/user/codex/q4/out/vibecomfy-r15-flaky-ids.txt) is empty. Skip summaries are aggregated by pytest at source line, with their counts preserved in the TSV outcome.

## Logs and limitations

- [vc-r15-fast.log](/home/user/codex/q4/out/vc-r15-fast.log) contains the full output and command timing markers for both completed passes.
- [vc-r15-fast-1.log](/home/user/codex/q4/out/vc-r15-fast-1.log) and [vc-r15-fast-2.log](/home/user/codex/q4/out/vc-r15-fast-2.log) contain each completed pass separately.
- [vc-r15-fast-interrupted.log](/home/user/codex/q4/out/vc-r15-fast-interrupted.log) preserves the first attempt at pass 2, which was cut off by a container restart before a summary. It is incomplete and was excluded from all counts and comparisons; pass 2 was rerun from the beginning and completed.
- The nine skips consist of four PIL-dependent workbench cases and five quarantined Comfy node spine cases; see the complete logs for reasons. They remain skips, not passes.
- The results are a local Python fast-gate reference at the specified Release 15 checkout and environment. They do not establish broad-suite, CI, GPU, network-backed, or platform-matrix results.
