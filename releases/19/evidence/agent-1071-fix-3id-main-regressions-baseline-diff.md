# Release 19 landing baseline diff — `banodoco/astrid-agent#1071` (three `release/19/main` unit regressions `(a)`, `(b)`, `(c)`)

- **PR:** [banodoco/astrid-agent#1071](https://github.com/banodoco/astrid-agent/pull/1071) (`release/19/fix-3id-main-regressions` → `release/19/main`, head `df9dc00a93d6a9b7b8019e56a2107e2a04adef8e`, `+43 / -5` across `astrid/core/generation/engine_contracts.py`, `tests/core/generation/test_entries.py`, `tests/core/test_dataset_build_credentials_parity.py`; 0 pin/lock changes)
- **Merged:** `2f45b10c9eaa2227faade822d1ac00d533fe366d` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `13:15:48Z`)
- **Base (`release/19/main`):** `5cabe1d09560099e1acb1c80bf807e942c35752c` (CI merged against `8b37943ce42bf2dae4e5da964bb01d6e191e9ee9`; compared against both complete 8-shard baselines `r19_6fc4b509ce` run [`51759315224`](https://github.com/banodoco/astrid-agent/actions/runs/51759315224) and `r19_ad74a5d3fd`)
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `13:15Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `2f45b10c9eaa2227faade822d1ac00d533fe366d`). Retires items `(a)`, `(b)`, `(c)` from `R19-AG-4ID-KNOWN-RED-AND-ROUTING` — completing all four items alongside `#1070` (`cd9e741b8b`).

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `160065794022` | `success` |
| `CI` — `boundary` | `160065794330` | `success` |
| `CI` — `engine deps` | `160065794256` | `success` |
| `CI` — `landing reference` | `160065794092` | `success` |
| `Execution size` (`execution-size`) | `160065792713` | `success` |
| `Chat service` (`chat`) | `160065793429` | `success` |
| `Windows fresh user install guard` (long paths off) | `160065792948` | `success` |
| `Windows fresh user install guard` (long paths on) | `160065792656` | `success` |
| `Windows task host journey` (`powershell.exe`) | `160065793547` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `160065793916` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `160065794099` | `failure` — **0 PR regressions, 0 no-baseline, 2 fixed** (see §2) |

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1071` `unit shard 1 / 8 (ubuntu-latest)` job `160065794099` (run [`51776507999`](https://github.com/banodoco/astrid-agent/actions/runs/51776507999), 4,911 tests, merged against `8b37943ce42b`).
- **8-shard baseline `r19_6fc4b509ce`** (run [`51759315224`](https://github.com/banodoco/astrid-agent/actions/runs/51759315224), 39,183 tests, `--allow-base-mismatch`, `EXIT=0`):

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 139 |
| `fixed` | **2** |
| `missing` (shards 2–8 not run on PR event) | 33,417 |

- **Fixed IDs observed in shard 1 / 8:**
  - `tests/core/generation/test_entries.py::test_contributed_entries_manifest_failure_skips_only_manifest` (item `(b)`)
  - `tests/packs/runpod/test_target_selection.py::test_retained_machine_reuse_does_not_require_current_market_stock`
- **8-shard cross-check `r19_ad74a5d3fd`** (39,072 tests, `--allow-base-mismatch`, `EXIT=0`): `regression=0`, `no-baseline=0`, `preexisting=139`, `fixed=2`, `missing=33,347`.
