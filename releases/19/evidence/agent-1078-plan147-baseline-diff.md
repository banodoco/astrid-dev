# Release 19 landing baseline diff — `banodoco/astrid-agent#1078` (Plan 147 — Release 19 friction sweep)

- **PR:** [banodoco/astrid-agent#1078](https://github.com/banodoco/astrid-agent/pull/1078) (`release/19/plan-147` → `release/19/main`, head `dfbe19f384c88735576d53e595d92ed9f46a6c8e`, 33 files `+2356 / -193`; 0 pin/lock/workflow changes)
- **Merged:** `6e406a9cf73b299261189170eeaf2640bb9d176a` (`--no-ff` merge commit onto `release/19/main`, 26 Dec 2026 `03:12:49Z`)
- **Base (`release/19/main`):** `77914729e7762f76ee2929d4ba9846fef0d3dd53` (all-8-shard `push` CI run [`51869127227`](https://github.com/banodoco/astrid-agent/actions/runs/51869127227), 39,192 tests)
- **Candidate:** PR `#1078` `CI` run [`51871277971`](https://github.com/banodoco/astrid-agent/actions/runs/51871277971) (`unit shard 1 / 8 (ubuntu-latest)` job `160368983702`, 4,901 tests)
- **Review gate:** Plan 147 `R` round 1 of 1 HOLD (`#5960/8067079732`) discharged by bounded-fix re-run `fixes-147-R-check-e1` → **ACCEPT** (`#5960/8077747339`), `R1.4` evidence landed (`banodoco/astrid-dev#6094` `a25e473d`).
- **Tool:** `python3 env/baseline-diff.py --baseline r19-main-77914729=<8 shard logs of run 51869127227> --candidate <job 160368983702 of run 51871277971> --allow-base-mismatch` (26 Dec 2026 `03:11Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `6e406a9cf73b299261189170eeaf2640bb9d176a`).

## 1. Workflow gates

| Gate | Conclusion |
| --- | --- |
| `CI` — `fast checks` | `success` |
| `CI` — `boundary` | `success` |
| `CI` — `engine deps` | `success` |
| `CI` — `landing reference` | `success` |
| `Execution size` (`execution-size`) | `success` |
| `Chat service` (`chat`) | `success` |
| `Fresh Windows install (long paths off, long user name, TLS, private DACL)` | `success` |
| `Fresh Windows install (long paths on, long user name, TLS, private DACL)` | `success` |
| `Windows task host journey (powershell.exe)` | `success` |
| `Windows task host journey (pwsh.exe)` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` (`160368983702`) | `failure` — **0 PR regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

| Side | Tests run |
| --- | ---: |
| `r19-main-77914729` (all 8 unit shards, push run `51869127227`) | 39,192 |
| `candidate` (`#1078@dfbe19f384`, PR run `51871277971` job `160368983702`) | 4,901 |

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 111 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,430 |
