# Release 19 plan-landing baseline diffs — `banodoco/astrid-agent#963` & `#964`

- **PRs:**
  - [banodoco/astrid-agent#963](https://github.com/banodoco/astrid-agent/pull/963) (`release/19/plan-130` → `release/19/main`, head `3848bbb8ee66fa2eaef47917dc7b3156937e1fb6`, +9 commits, `+3239 / -0`, 7 new test files under `tests/sdk/`, 0 production files touched)
  - [banodoco/astrid-agent#964](https://github.com/banodoco/astrid-agent/pull/964) (`release/19/plan-102` → `release/19/main`, head `7bda3c150f72dac338e45960c53856b9254023cf`, +1 commit, `+128 / -0`, 1 new test file `tests/sdk/test_timeline_reader_roundtrip.py`, 0 production files touched)
- **Plans:** [Plan 130 (`AOT-1…AOT-5`)](../../../plans/130-adopt-open-timeline-format/tasks.md) & [Plan 102 (`TE-1`)](../../../plans/102-one-timeline-engine/tasks.md)
- **Base (`release/19/main`):** `895d76957cac23c8628673cfc33094444d6bb571`
- **File overlap (`#963`, `#964`, `#866`):** **0 overlapping files** across all three PRs (`#963` adds 7 `tests/sdk/test_aot*.py` + `test_timeline_export_readonly.py`; `#964` adds `tests/sdk/test_timeline_reader_roundtrip.py`; `#866` touches 0 files under `tests/sdk/`).
- **Tool:** `python3 env/baseline-diff.py --allow-base-mismatch` on full GitHub Actions job logs (22 Dec 2026 16:42Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **BOTH CERTIFIED CLEAN FOR MERGE** (merge commit into `release/19/main`).

## 1. Workflow gates

| PR | Run ID | Non-unit gates | `proof` run | `unit shard 1 / 8 (ubuntu-latest)` |
| --- | --- | --- | --- | --- |
| `#963` (`3848bbb8e`) | `51082005517` | `landing reference`, `engine deps`, `fast checks`, `boundary`, `chat` (`51082005364`), `execution-size` (`51082005478`), `Windows task host journey` powershell+pwsh (`51082005400`) — all `success` | `51002120236` (`success`) | `157729303102` (`failure` — 0 regressions; see §2) |
| `#964` (`7bda3c150`) | `51082023797` | `landing reference`, `engine deps`, `fast checks`, `boundary`, `chat` (`51082023057`), `execution-size` (`51082023195`), `Windows task host journey` powershell+pwsh (`51082022800`) — all `success` | `50846747182` (`success`) | `157729365430` (`failure` — 1 shard-order isolation flake on untouched VibeComfy test; see §3) |

## 2. By-test-id baseline comparison — `#963` (`plan-130`)

- **Baseline:** `release/19/main` push CI run `50579460564` (`895d7695`, all 8 shards: jobs `156069140360`, `156069140407`, `156069140506`, `156069140428`, `156069140336`, `156069140294`, `156069140447`, `156069140475`; 38,096 tests)
- **Candidate:** PR `#963` `unit shard 1 / 8` job `157729303102` (4,761 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 108 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 32,450 |

All 7 files added by `#963` are new test files under `tests/sdk/` (zero production files modified), and all new tests passed in focused `proof` run `51002120236`.

## 3. By-test-id baseline comparison — `#964` (`plan-102`)

- **Baseline:** `release/19/main` push CI run `50579460564` (`895d7695`, all 8 shards; 38,096 tests)
- **Candidate:** PR `#964` `unit shard 1 / 8` job `157729365430` (4,766 tests)
- **Exit code:** `1` (1 non-product shard-isolation flake ruled below)

| Bucket | Count |
| --- | ---: |
| `regression` | 1 (ruled non-regression below) |
| `no-baseline` | **0** |
| `preexisting` | 136 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 32,467 |

### Ruling on the 1 flagged test ID

- **ID:** `tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result`
- **Source unchanged:** PR `#964` touches **only** one newly added test file (`tests/sdk/test_timeline_reader_roundtrip.py`, `+128 / -0`), which passed in `proof` run `50846747182`. Zero production files and zero VibeComfy files are modified.
- **Root cause verified in raw logs:** In baseline `50579460564`, `tests/test_third_party_integration.py::test_env_backend_pack_registers_descriptor_and_dispatches_generate_image` ran in **shard 2** (`156069140407`) while `test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` ran in **shard 7** (`156069140447`). Adding one test file shifted shard hash placement so both tests ran in **shard 1** (`157729365430`), where the failing `test_env_backend_pack_registers_descriptor_and_dispatches_generate_image` immediately preceded `test_vibecomfy_production_engine.py` and reloaded the dynamic engine extension class (`_astrid_ext_f96a21a1383d44e9.ComfyUIEngine`), causing `monkeypatch.setattr(type(entries.engine_table()["comfyui"]), "probe", ...)` to patch a different class object than `_engine_for(manifest)` instantiated (`URLError: Connection refused` on `127.0.0.1:43217`).
- **Disposition:** Preexisting test-isolation / shard-order defect in untouched `tests/test_vibecomfy_production_engine.py` (not introduced by `#964`). Certified clean for merge.
