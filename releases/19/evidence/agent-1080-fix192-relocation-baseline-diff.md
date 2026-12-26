# Release 19 landing baseline diff — `banodoco/astrid-agent#1080` (`fix(192)` macOS byte-copy pack relocation on `--pack-command`)

- **PR:** [banodoco/astrid-agent#1080](https://github.com/banodoco/astrid-agent/pull/1080) (`release/19/fix-192-pack-command-relocation` → `release/19/main`, head `e7571d0f32a00191497585bf056141bfd8b2f986`, 3 files `+194 / -18`; 0 pin/lock/workflow changes)
- **Merged:** `7cee2471aba974261bfa50e3023fdbcaf9dbc20c` (`--no-ff` merge commit onto `release/19/main`, 26 Dec 2026 `03:16:35Z`)
- **Base (`release/19/main`):** `6e406a9cf73b299261189170eeaf2640bb9d176a` (CI compared against all-8-shard `push` CI run [`51869127227`](https://github.com/banodoco/astrid-agent/actions/runs/51869127227) @ `77914729e7`, 39,192 tests)
- **Candidate:** PR `#1080` `CI` run [`51878760760`](https://github.com/banodoco/astrid-agent/actions/runs/51878760760) (`unit shard 1 / 8 (ubuntu-latest)` job `160392909645`, 4,895 tests)
- **Tool:** `python3 env/baseline-diff.py --baseline r19-main-77914729=<8 shard logs of run 51869127227> --candidate <job 160392909645 of run 51878760760> --allow-base-mismatch` (26 Dec 2026 `03:16Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `7cee2471aba974261bfa50e3023fdbcaf9dbc20c`). Unblocks `timeline-integration` to re-pin `banodoco/astrid-runtime#190`/`#191` and reprove macOS `host-spawn`.

## 1. Workflow gates

| Gate | Conclusion |
| --- | --- |
| `CI` — `fast checks` | `success` |
| `CI` — `boundary` | `success` |
| `CI` — `engine deps` | `success` |
| `CI` — `landing reference` | `success` |
| `Execution size` (`execution-size`) | `success` |
| `Chat service` (`chat`) | `success` |
| `windows-runtime-retention` | `success` |
| `Fresh Windows install (long paths off, long user name, TLS, private DACL)` | `success` |
| `Fresh Windows install (long paths on, long user name, TLS, private DACL)` | `success` |
| `Windows task host journey (powershell.exe)` | `success` |
| `Windows task host journey (pwsh.exe)` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` (`160392909645`) | `failure` — **0 PR regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

| Side | Tests run |
| --- | ---: |
| `r19-main-77914729` (all 8 unit shards, push run `51869127227`) | 39,192 |
| `candidate` (`#1080@e7571d0f32`, PR run `51878760760` job `160392909645`) | 4,895 |

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 113 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,433 |
