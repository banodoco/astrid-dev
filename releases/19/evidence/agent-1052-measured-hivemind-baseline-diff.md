# Release 19 landing baseline diff — `banodoco/astrid-agent#1052` (Plan 32 measured builtin-hivemind custody root)

- **PR:** [banodoco/astrid-agent#1052](https://github.com/banodoco/astrid-agent/pull/1052) (`release/19/measured-hivemind-restore` → `release/19/main`, head `80233a238817f3f0750a74a5fbd2d101c8aad9c8`, 3 commits, `+152 / -4` across 3 files, 0 pin changes)
- **Merged:** `61b4071438b9d681b1c373f06404048be40a3edc` (`--no-ff` merge commit onto `release/19/main`, 24 Dec 2026)
- **Base (`release/19/main`):** `b1c82c0fd0ff2d3b8bebf8161fc306c989fe4c4e`
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (24 Dec 2026 17:38Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `61b4071438b9d681b1c373f06404048be40a3edc`), unblocking `timeline-integration` (`#4076`) to refresh `banodoco/astrid-runtime#190` (`tests/astrid-agent.pin`) to `61b4071438b9d681b1c373f06404048be40a3edc`.

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `159538640720` | `success` |
| `CI` — `boundary` | `159538640360` | `success` |
| `CI` — `engine deps` | `159538640319` | `success` |
| `CI` — `landing reference` | `159538640257` | `success` |
| `Execution size` (`execution-size`) | `159538640138` | `success` |
| `Chat service` (`chat`) | `159538638906` | `success` |
| `Windows runtime retention` | `159538638626` | `success` |
| `Windows fresh user install guard` (long paths on) | `159538638228` | `success` |
| `Windows fresh user install guard` (long paths off) | `159538638789` | `success` |
| `Windows task host journey` (`powershell.exe`) | `159538638051` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `159538638516` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `159538639807` | `failure` — **0 regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Baseline:** `release/19/main` push CI run `51587286539` (`b1c82c0fd0ff2d3b8bebf8161fc306c989fe4c4e`, all 8 shards: jobs `159443726166`, `159443725995`, `159443726289`, `159443725961`, `159443726206`, `159443726239`, `159443726209`, `159443726105`; 39,054 tests)
- **Candidate:** PR `#1052` `unit shard 1 / 8 (ubuntu-latest)` job `159538639807` (4,876 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 119 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,327 |

All 119 failing test IDs in `unit shard 1 / 8` are preexisting failures on `release/19/main@b1c82c0fd0`. All 11 non-unit PR workflow gates passed cleanly, with 0 pin changes across the 3 touched files (`astrid/core/execution/generic_host.py`, `astrid/core/execution/measured_hivemind_custody.py`, `tests/core/execution/test_measured_hivemind_custody.py`).
