# R16-Q-96 · Row 1d VibeComfy local fast suite

Verdict: **ready**

Diagnostic evidence for the Thu 3 Dec 2026 Phase 1 candidate. The test scope is the 28 arguments in row 1d. Run sheet (`/home/user/astrid-dev/releases/16/evidence/dry-run/runsheet.md:88`, not kept in the repository)

## Checkout and tuple

| Input | Full SHA |
| --- | --- |
| Requested frozen VibeComfy head | `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` |
| `origin/release/16/main` from the fetch started at 2026-12-03 07:30:07 UTC | `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` |
| VibeComfy candidate checkout | `c6c897c24556cadf6b36b0ec2e8235bcfad3600c` |
| VibeComfy R15 reference | `55c3948212d23cf037fae8a4c6faad77d33e7279` |
| Previous VibeComfy R16 head | `cf4724e274fb465756a30bec0550cffaa13bc186` |
| `astrid-dev` run sheet, harness and R15 reference checkout | `f6e324d12fac5db27bf10c2d2a6ef2815344cb52` |

Setup and both candidate passes use the isolated environment beside `/home/user/codex/q96/VibeComfy`. Environment versions are Python 3.13.18, uv 0.11.32, pytest 9.0.3, pytest-cov 7.1.0, coverage 7.14.0, and pip 26.2.2.

The Qualifier recorded Agent `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`, App `49c6cf267c0b2b40e2da951ce05bb00403b2fc89`, Runtime `d4274c6be12eda6662d64c164490edc742fdda34`, and Pinokio `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` as tuple context. This row exercises VibeComfy. [Qualifier candidate record](/home/user/codex/q74/out/candidate-final.json)

## Release 15 reference

| Input | Passed | Failed | Skipped | Pytest exit | Pytest duration |
| --- | ---: | ---: | ---: | ---: | ---: |
| [R15 pass 1](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-1.log) | 758 | 9 | 9 | 1 | 348.95 s |
| [R15 pass 2](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-2.log) | 758 | 9 | 9 | 1 | 358.71 s |

I checked the outer pytest summary in each R15 log and verified that both failure sets match the [nine reference IDs](/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-r15-failing-ids.txt).

## Checkout and test commands

Clone, checkout and branch re-fetch ran from `/home/user/codex/q96`.

```bash
git -c credential.helper= -c core.askPass=true clone https://github.com/banodoco/VibeComfy.git VibeComfy
git -C VibeComfy checkout --detach c6c897c24556cadf6b36b0ec2e8235bcfad3600c
git -c credential.helper= -C VibeComfy fetch --no-tags origin refs/heads/release/16/main:refs/remotes/origin/release/16/main
git -C VibeComfy rev-parse refs/remotes/origin/release/16/main
```

| Step | UTC evidence on 2026-12-03 | Duration evidence | Exit |
| --- | --- | ---: | ---: |
| Clone | Directory created at 07:29:00.571, initial HEAD written at 07:29:06.728 | 6.16 s between those events | 0 |
| Detached checkout | HEAD updated at 07:29:11.327 | 0.6 s tool wall time | 0 |
| [Environment setup](vc-setup.log) | Log created at 07:29:19.391, exit file written at 07:29:25.595 | 6.20 s between those events | 0 |
| Fetch and ref resolution | Fetch started at 07:30:07, `FETCH_HEAD` written at 07:30:08.007 | 0.5 s tool wall time | 0 |

The preparatory steps have file timestamps or tool wall times where command boundaries were uninstrumented. [Candidate run receipt](run-candidate.md)

Setup and both test passes ran from `/home/user/codex/q96/VibeComfy`. The two values of `LOG` were `/home/user/codex/q96/out/vc-r16-fast-1.log` and `/home/user/codex/q96/out/vc-r16-fast-2.log`.

```bash
bash /home/user/astrid-dev/env/vc-setup.sh
PYTEST_ADDOPTS=-rA /home/user/astrid-dev/env/vc-pytest.sh -q --tb=short \
 tests/test_workflow_bundle_imports.py tests/test_cli_loader.py tests/test_import_command.py tests/test_node_command.py tests/test_node_source.py tests/test_scratchpad_loader.py tests/test_virtual_wire_round_trip.py tests/test_strict_ready.py tests/test_strict_ready_gate.py tests/test_porting_workbench.py tests/test_porting_inventory.py tests/test_cli_misc.py tests/test_cli_sources_workflows_nodes.py tests/test_porting_convert.py tests/test_plugin_discovery.py tests/test_agent_acceptance.py tests/test_comfy_nodes_agent_backend_spine.py tests/test_porting_edit_apply.py tests/test_porting_edit_ops.py tests/test_porting_edit_corpus.py tests/test_porting_ui_materialize.py tests/test_coverage_policy.py tests/test_v26_canonical_parity.py::test_canonical_parity_reports_hash_mismatch tests/test_v26_canonical_parity.py::test_canonical_parity_reports_missing_and_extra_templates tests/test_v26_canonical_parity.py::test_canonical_parity_rejects_new_unbuildable_template tests/test_v26_canonical_parity.py::test_canonical_parity_update_rewrites_baseline tests/test_v26_canonical_parity.py::test_canonical_parity_update_refuses_unbuildable_template tests/test_v26_canonical_parity.py::test_canonical_parity_excludes_manual_templates --cov=vibecomfy --cov-report=term-missing --cov-report=xml > "$LOG" 2>&1
```

The strict comparator used both complete logs from each side.

```bash
python3 -I /home/user/astrid-dev/env/baseline-diff.py \
  --baseline r15=/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-1.log,/home/user/astrid-dev/releases/16/evidence/reference-r15/vibecomfy-fast/vc-r15-fast-2.log \
  --candidate /home/user/codex/q96/out/vc-r16-fast-1.log,/home/user/codex/q96/out/vc-r16-fast-2.log \
  --strict --out /home/user/codex/q96/out/compare
```

## Candidate results

Times are UTC on 2026-12-03. Wall times are calculated from the recorded start and finish times for each pytest command. The comparator records its duration separately with nanosecond resolution.

| Step | Start | Finish | Wall duration | Exit | Passed | Failed | Skipped | Pytest duration |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Candidate pass 1](vc-r16-fast-1.log) | 07:30:22 | 07:35:02 | 4m 40s | 1 | 758 | 9 | 9 | 276.88 s |
| [Candidate pass 2](vc-r16-fast-2.log) | 07:35:19 | 07:40:02 | 4m 43s | 1 | 758 | 9 | 9 | 279.87 s |
| [Strict comparison](compare.log) | 07:40:20 | 07:40:21 | 0.062 s | 0 | | | | |

Both candidate logs are complete and distinct. All 767 parsed test IDs had the same outcome in each candidate pass and each R15 reference pass. The nine failed IDs match the saved R15 list exactly. Both candidate passes also reported 27 warnings. The detached checkout was clean after the runs.

| Strict comparison output | IDs |
| --- | ---: |
| [Regression](compare/regression.txt) | 0 |
| [No baseline](compare/no-baseline.txt) | 0 |
| [Preexisting](compare/preexisting.txt) | 9 |
| [Fixed](compare/fixed.txt) | 0 |
| [Missing](compare/missing.txt) | 0 |

The previous R16 head `cf4724e274fb465756a30bec0550cffaa13bc186` was outside the comparison because the R15 comparison found zero regressions. [Comparator summary](compare/summary.md)

## Output excerpts

Each excerpt contains the first 20 lines, or the entire output for shorter commands.

### Clone and detached checkout

```text
Cloning into 'VibeComfy'...
HEAD is now at c6c897c2 Merge pull request #232 from banodoco/release/16/p90-ws4-producer
```

### Re-fetch and remote ref resolution

The fetch produced no output. The ref resolution printed the following SHA.

```text
c6c897c24556cadf6b36b0ec2e8235bcfad3600c
```

### Environment setup

```text
warning: The `UV_NATIVE_TLS` environment variable is deprecated and will be removed in a future release. Use `UV_SYSTEM_CERTS` instead.
Using CPython 3.13.18 interpreter at: /usr/local/bin/python3.13
Creating virtual environment at: /home/user/codex/q96/VibeComfy.env/venv
   Building vibecomfy @ file:///home/user/codex/q96/VibeComfy
      Built vibecomfy @ file:///home/user/codex/q96/VibeComfy
Prepared 1 package in 2.32s
Installed 46 packages in 1.15s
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

### Candidate pass 1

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

### Candidate pass 2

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

### Strict comparison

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
