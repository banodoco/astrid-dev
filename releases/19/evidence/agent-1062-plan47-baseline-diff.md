# Release 19 landing baseline diff — `banodoco/astrid-agent#1062` (Plan 47: installed packs)

- **PR:** [banodoco/astrid-agent#1062](https://github.com/banodoco/astrid-agent/pull/1062) (`release/19/plan-47` → `release/19/main`, head `fcaaf98341e2c123688716e4c496c255acd4eba5`, `+2025 / -0` across 17 new test/fixture files, 0 production code edits, 0 pin changes)
- **Merged:** `ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `03:08:49Z`)
- **Base (`release/19/main`):** `61b4071438b9d681b1c373f06404048be40a3edc`
- **Review:** Independent `R` round 1 of 1 — **ACCEPT** (`#4091#issuecomment-8050882685`, `de7ae908aa..4745141328`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `03:07Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`), unblocking `portable-generation-orchestrator` (`#4080`) to run `plan complete 47`.

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `159805594235` | `success` |
| `CI` — `boundary` | `159805594210` | `success` |
| `CI` — `engine deps` | `159805594060` | `success` |
| `CI` — `landing reference` | `159805594487` | `success` |
| `Execution size` (`execution-size`) | `159805594266` | `success` |
| `Chat service` (`chat`) | `159805593355` | `success` |
| `Windows task host journey` (`powershell.exe`) | `159805592768` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `159805593129` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `159805593766` | `failure` — **0 regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Baseline:** `release/19/main` push CI run [`51636201443`](https://github.com/banodoco/astrid-agent/actions/runs/51636201443) (`61b4071438b9d681b1c373f06404048be40a3edc`, all 8 shards: jobs `159607396050`, `159607396048`, `159607396132`, `159607396099`, `159607396052`, `159607395941`, `159607396045`, `159607396104`; 39,057 tests)
- **Candidate:** PR `#1062` `unit shard 1 / 8 (ubuntu-latest)` job `159805593766` (run [`51695968246`](https://github.com/banodoco/astrid-agent/actions/runs/51695968246), 4,885 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 128 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,332 |

All 128 failing test IDs in `unit shard 1 / 8` are preexisting failures on `release/19/main@61b4071438`. All 8 non-unit PR workflow gates passed cleanly, with 0 pin changes across the 17 added test and fixture files.
