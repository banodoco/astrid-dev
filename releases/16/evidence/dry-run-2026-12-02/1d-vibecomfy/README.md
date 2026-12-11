# R16-Q-79 — VibeComfy local fast suite

Verdict: ready

Both complete candidate runs agree with both R15 runs on all 767 recorded test IDs. The same nine tests failed with matching assertion or exception text, and all four logs report the same nine skips. The strict comparison exited 0. The candidate checkout was clean before setup and after both runs.

## Source identities

The read-only fetch of `release/16/main` completed at `2026-12-02T07:36:51Z`. It matched the 07:26Z observation `de14d94a05a8e24761befe61223ff8a47a0b9eec`.

| Role | Repository | SHA |
|---|---|---|
| Candidate | VibeComfy | `de14d94a05a8e24761befe61223ff8a47a0b9eec` |
| R15 reference | VibeComfy | `55c3948212d23cf037fae8a4c6faad77d33e7279` |
| Setup, wrapper and comparator | astrid-dev | `7194140455f853643d09e9fef2b013e00120c7ec` |
| Recorded R15 tool source | astrid-dev | `364be87470afbd85d6469103f3a0481bb33419b1` |

The previous Release 16 head `cf4724e274fb465756a30bec0550cffaa13bc186` was omitted under the card’s regression condition. The candidate had zero regressions.

## Commands and timings

All timestamps are UTC. Wall times have one-second resolution. The commands and their working directories are also in run-metadata.tsv (`run-metadata.tsv`, not kept in the repository).

| Step | Start | End | Wall s | Exit |
|---|---|---|---:|---:|
| clone | 2026-12-02T07:36:37Z | 2026-12-02T07:36:43Z | 6 | 0 |
| checkout-requested | 2026-12-02T07:36:49Z | 2026-12-02T07:36:50Z | 1 | 0 |
| fetch | 2026-12-02T07:36:50Z | 2026-12-02T07:36:51Z | 1 | 0 |
| setup | 2026-12-02T07:36:57Z | 2026-12-02T07:37:03Z | 6 | 0 |
| pytest-1 | 2026-12-02T07:37:08Z | 2026-12-02T07:41:10Z | 242 | 1 |
| pytest-2 | 2026-12-02T07:41:16Z | 2026-12-02T07:45:25Z | 249 | 1 |
| compare | 2026-12-02T07:45:32Z | 2026-12-02T07:45:32Z | 0 | 0 |

```bash
cd /home/user/codex/q79
git clone https://github.com/banodoco/VibeComfy.git VibeComfy
cd /home/user/codex/q79/VibeComfy
git checkout --detach de14d94a05a8e24761befe61223ff8a47a0b9eec
git fetch origin refs/heads/release/16/main
git rev-parse HEAD FETCH_HEAD origin/release/16/main
git status --porcelain
bash /home/user/astrid-dev/env/vc-setup.sh

for LOG in /home/user/codex/q79/out/vc-r16-fast-{1,2}.log; do
    PYTEST_ADDOPTS=-rA /home/user/astrid-dev/env/vc-pytest.sh -q --tb=short \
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
        --cov=vibecomfy --cov-report=term-missing --cov-report=xml > "$LOG" 2>&1
done

cd /home/user/codex/q79
python3 -I /home/user/astrid-dev/env/baseline-diff.py --baseline r15=/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-1.log\,/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-2.log --candidate /home/user/codex/q79/out/vc-r16-fast-1.log\,/home/user/codex/q79/out/vc-r16-fast-2.log --strict --out /home/user/codex/q79/out/compare > /home/user/codex/q79/out/baseline-diff.log 2>&1
```

## Pytest results

| Log | Passed | Failed | Skipped | Warnings | Pytest s | Exit |
|---|---:|---:|---:|---:|---:|---:|
| [vc-r15-fast-1.log](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-1.log) | 758 | 9 | 9 | 27 | 348.95 | 1 |
| [vc-r15-fast-2.log](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-2.log) | 758 | 9 | 9 | 27 | 358.71 | 1 |
| vc-r16-fast-1.log (`vc-r16-fast-1.log`, not kept in the repository) | 758 | 9 | 9 | 27 | 239.97 | 1 |
| vc-r16-fast-2.log (`vc-r16-fast-2.log`, not kept in the repository) | 758 | 9 | 9 | 27 | 247.61 | 1 |

The R15 reference log markers record pass 1 from 2026-11-29T15:38:15Z to 15:44:08Z (352.216 s wall) and pass 2 from 16:38:02Z to 16:44:06Z (363.798 s wall). Both match the nine [canonical R15 failing IDs](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-r15-failing-ids.txt).

Setup used Python 3.13.18, uv 0.11.32, pytest 9.0.3, pytest-cov 7.1.0, coverage 7.14.0 and pip 26.2.2. This is the local diagnostic row 1d under the run-and-retry exception.

A Sol helper handled setup and pass 1. A Luna helper independently checked the reference and ran pass 2.

## Strict comparison with R15

The comparator exited **0**. It counts distinct per-ID outcomes and omits pytest skips. Full output is in baseline-diff.log (`baseline-diff.log`, not kept in the repository) and summary.md (`compare/summary.md`, not kept in the repository).

| Bucket | IDs |
|---|---:|
| regression (`compare/regression.txt`, not kept in the repository) | 0 |
| no-baseline (`compare/no-baseline.txt`, not kept in the repository) | 0 |
| preexisting (`compare/preexisting.txt`, not kept in the repository) | 9 |
| fixed (`compare/fixed.txt`, not kept in the repository) | 0 |
| missing (`compare/missing.txt`, not kept in the repository) | 0 |

## Output excerpts

Each excerpt preserves the first 20 lines or the entire output if shorter.

### clone.log (`clone.log`, not kept in the repository)

```text
Cloning into 'VibeComfy'...
```

### checkout-requested.log (`checkout-requested.log`, not kept in the repository)

```text
HEAD is now at de14d94a Merge pull request #227 from banodoco/release/16/plan-67
```

### fetch.log (`fetch.log`, not kept in the repository)

```text
From https://github.com/banodoco/VibeComfy
 * branch              release/16/main -> FETCH_HEAD
```

### observed-release-head.tsv (`observed-release-head.tsv`, not kept in the repository)

```text
2026-12-02T07:36:51Z	de14d94a05a8e24761befe61223ff8a47a0b9eec
```

### setup.log (`setup.log`, not kept in the repository)

```text
warning: The `UV_NATIVE_TLS` environment variable is deprecated and will be removed in a future release. Use `UV_SYSTEM_CERTS` instead.
Using CPython 3.13.18 interpreter at: /usr/local/bin/python3.13
Creating virtual environment at: /home/user/codex/q79/VibeComfy.env/venv
   Building vibecomfy @ file:///home/user/codex/q79/VibeComfy
      Built vibecomfy @ file:///home/user/codex/q79/VibeComfy
Prepared 1 package in 2.49s
Installed 46 packages in 1.17s
 + aiohappyeyeballs==2.6.1
 + aiohttp==3.13.5
 + aiosignal==1.4.0
 + annotated-doc==0.0.4
 + anyio==4.13.0
 + attrs==26.1.0
 + certifi==2026.4.22
 + click==8.3.3
 + coverage==7.14.0
 + execnet==2.1.2
 + filelock==3.29.0
 + frozenlist==1.8.0
 + fsspec==2026.3.0
```

### vc-r16-fast-1.log (`vc-r16-fast-1.log`, not kept in the repository)

```text
.............................FF.....F................................... [  9%]
..........................................F.........................ssss [ 18%]
......................................................F................. [ 27%]
............................................F........................... [ 37%]
...................F.................................................... [ 46%]
........................................................................ [ 55%]
...........................................F............................ [ 64%]
........................................................................ [ 74%]
.................................................ss..sss................ [ 83%]
........................................................................ [ 92%]
................................................F.......                 [100%]
=================================== FAILURES ===================================
_ test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-api.json-payload0] _
tests/test_cli_loader.py:328: in test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority
    assert rebound.provenance["operation"] == "imported"
E   AssertionError: assert 'authored' == 'imported'
E     
E     - imported
E     + authored
_ test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-ui.json-payload1] _
```

### vc-r16-fast-2.log (`vc-r16-fast-2.log`, not kept in the repository)

```text
.............................FF.....F................................... [  9%]
..........................................F.........................ssss [ 18%]
......................................................F................. [ 27%]
............................................F........................... [ 37%]
...................F.................................................... [ 46%]
........................................................................ [ 55%]
...........................................F............................ [ 64%]
........................................................................ [ 74%]
.................................................ss..sss................ [ 83%]
........................................................................ [ 92%]
................................................F.......                 [100%]
=================================== FAILURES ===================================
_ test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-api.json-payload0] _
tests/test_cli_loader.py:328: in test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority
    assert rebound.provenance["operation"] == "imported"
E   AssertionError: assert 'authored' == 'imported'
E     
E     - imported
E     + authored
_ test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-ui.json-payload1] _
```

### baseline-diff.log (`baseline-diff.log`, not kept in the repository)

```text
| Side | Tests run |
|---|---|
| r15 | 767 |
| candidate | 767 |

| Bucket | Count |
|---|---|
| regression | 0 |
| no-baseline | 0 |
| preexisting | 9 |
| fixed | 0 |
| missing | 0 |
```

### compare/summary.md (`compare/summary.md`, not kept in the repository)

```text
| Side | Tests run |
|---|---|
| r15 | 767 |
| candidate | 767 |

| Bucket | Count |
|---|---|
| regression | 0 |
| no-baseline | 0 |
| preexisting | 9 |
| fixed | 0 |
| missing | 0 |
```

### compare/regression.txt (`compare/regression.txt`, not kept in the repository)

Empty.

### compare/no-baseline.txt (`compare/no-baseline.txt`, not kept in the repository)

Empty.

### compare/preexisting.txt (`compare/preexisting.txt`, not kept in the repository)

```text
tests/test_agent_acceptance.py::test_acceptance_inspect_contract_and_doctor_surfaces_align_for_z_image
tests/test_cli_loader.py::test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-api.json-payload0]
tests/test_cli_loader.py::test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-ui.json-payload1]
tests/test_cli_loader.py::test_run_binds_public_inputs_without_mutating_candidate
tests/test_cli_misc.py::test_cli_command_registry_is_explicit_and_ordered
tests/test_cli_sources_workflows_nodes.py::test_workflows_lens_json_output
tests/test_comfy_nodes_agent_backend_spine.py::test_runtime_json_model_turn_retries_malformed_worker_json
tests/test_coverage_policy.py::test_make_installers_support_uv_venvs_without_pip
tests/test_strict_ready_gate.py::test_schema_default_omission_survives_envelope_round_trip
```

### compare/fixed.txt (`compare/fixed.txt`, not kept in the repository)

Empty.

### compare/missing.txt (`compare/missing.txt`, not kept in the repository)

Empty.

### [vc-r15-fast-1.log](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-1.log)

```text
===== RUN 1 START 2026-11-29T15:38:15Z =====
.............................FF.....F................................... [  9%]
..........................................F.........................ssss [ 18%]
......................................................F................. [ 27%]
............................................F........................... [ 37%]
...................F.................................................... [ 46%]
........................................................................ [ 55%]
...........................................F............................ [ 64%]
........................................................................ [ 74%]
.................................................ss..sss................ [ 83%]
........................................................................ [ 92%]
................................................F.......                 [100%]
=================================== FAILURES ===================================
_ test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-api.json-payload0] _
tests/test_cli_loader.py:328: in test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority
    assert rebound.provenance["operation"] == "imported"
E   AssertionError: assert 'authored' == 'imported'
E     
E     - imported
E     + authored
```

### [vc-r15-fast-2.log](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-2.log)

```text
===== RUN 2 RETRY START 2026-11-29T16:38:02Z =====
.............................FF.....F................................... [  9%]
..........................................F.........................ssss [ 18%]
......................................................F................. [ 27%]
............................................F........................... [ 37%]
...................F.................................................... [ 46%]
........................................................................ [ 55%]
...........................................F............................ [ 64%]
........................................................................ [ 74%]
.................................................ss..sss................ [ 83%]
........................................................................ [ 92%]
................................................F.......                 [100%]
=================================== FAILURES ===================================
_ test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority[raw-api.json-payload0] _
tests/test_cli_loader.py:328: in test_raw_json_is_bound_import_evidence_and_cannot_be_rebundled_as_authority
    assert rebound.provenance["operation"] == "imported"
E   AssertionError: assert 'authored' == 'imported'
E     
E     - imported
E     + authored
```

## Log SHA-256

```text
cc7c5cb37b191cc5691933457fe3efe07af6cf253786c5508b089ee0202a9ab1  vc-r15-fast-1.log
2ee274341e1c5f48b45e86ad27de14c981b4a40d6e42d2293cc9c439986f189f  vc-r15-fast-2.log
3028abe4d9060e873e99208a5b4061455f29e8127eca248a2a30417061aeec89  vc-r16-fast-1.log
e58c6f23646c3c812cb846cfdfb1ca5d713863419edb4ece0fa8e01060e4f436  vc-r16-fast-2.log
```
