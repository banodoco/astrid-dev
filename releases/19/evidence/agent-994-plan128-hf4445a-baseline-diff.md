# Release 19 landing baseline diff — `banodoco/astrid-agent#994` (`128/HF-4445a`)

- **PR:** [banodoco/astrid-agent#994](https://github.com/banodoco/astrid-agent/pull/994) (`release/19/hf-4445a` → `release/19/main`, head `3c025447e`, `+42 / -6` across 2 files: `astrid/sdk/timeline/_commit_patch.py` `+8/-6`, `tests/editing_conformance/test_hf4445_legacy_effect_gate.py` `+34/-0`)
- **Plan / Card:** [Plan 128 (`HF-4445a` items (1)–(2))](../../../plans/128-pack-renderers-assembled/tasks.md)
- **Base (`release/19/main`):** `cd19cfe55`
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (23 Dec 2026 17:38Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (merge commit into `release/19/main`).

## 1. Workflow gates

| Gate | Run / Job | Conclusion |
| --- | --- | --- |
| `proof` (`tests/editing_conformance/test_hf4445_legacy_effect_gate.py`) | `51370525882` / `158713883690` | `success` |
| `execution-size` | `51370519155` / `158713863128` | `success` |
| `fast checks` | `51370518899` / `158714141085` | `success` |
| `boundary` | `51370518899` / `158714141993` | `success` |
| `engine deps` | `51370518899` / `158714141632` | `success` |
| `landing reference` | `51370518899` / `158714141734` | `success` |
| `chat` | `51370519031` / `158714052438` | `success` |
| `Windows task host journey (powershell.exe)` | `51370518883` / `158714098150` | `success` |
| `Windows task host journey (pwsh.exe)` | `51370518883` / `158714097354` | `success` |
| `unit shard 1 / 8 (ubuntu-latest)` | `51370518899` / `158714141782` | `failure` — **0 regressions** (see §2) |

## 2. By-test-id baseline comparison

- **Baseline:** `release/19/main` push CI run `51240514619` (`cd19cfe55`, all 8 shards: jobs `158275560332`, `158275560205`, `158275560073`, `158275560342`, `158275560298`, `158275560462`, `158275560478`, `158275560147`; 38,143 tests)
- **Candidate:** PR `#994` `unit shard 1 / 8 (ubuntu-latest)` job `158714141782` (4,762 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 113 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 32,492 |

All 113 failing test IDs in `unit shard 1 / 8` are preexisting failures on `release/19/main@cd19cfe55`. The focused conformance proof (`51370525882`) and all 9 non-unit PR gates passed cleanly. Certified clean for merge commit into `release/19/main`.
