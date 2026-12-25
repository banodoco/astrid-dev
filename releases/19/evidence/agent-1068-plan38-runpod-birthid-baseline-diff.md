# Release 19 landing baseline diff — `banodoco/astrid-agent#1068` (Plan 38: RunPod canonical Linux birth-id fix-forward)

- **PR:** [banodoco/astrid-agent#1068](https://github.com/banodoco/astrid-agent/pull/1068) (`release/19/plan-38-runpod-birthid-fix` → `release/19/main`, head `707aabafb2a3acf5d896ab8d7d18275d9bab498d`, `+63 / -4` across 3 files; 0 pin/lock changes)
- **Merged:** `8b37943ce42bf2dae4e5da964bb01d6e191e9ee9` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `10:55:13Z`)
- **Base (`release/19/main`):** `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4` (prior full 8-shard baseline `ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`)
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `10:53Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `8b37943ce42bf2dae4e5da964bb01d6e191e9ee9`). Retires temporary known-red ruling `R19-KNOWN-RED-1064-RUNPOD-BIRTHID` & `R19-PLAN38-1064-RUNPOD-FIX-FORWARD`.

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `160015880956` | `success` |
| `CI` — `boundary` | `160015881369` | `success` |
| `CI` — `engine deps` | `160015881245` | `success` |
| `CI` — `landing reference` | `160015881411` | `success` |
| `Execution size` (`execution-size`) | `160015880381` | `success` |
| `Chat service` (`chat`) | `160015880821` | `success` |
| `Windows task host journey` (`powershell.exe`) | `160015881454` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `160015881005` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `160015881325` | `failure` — **0 PR regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1068` `unit shard 1 / 8 (ubuntu-latest)` job `160015881325` (run [`51760979292`](https://github.com/banodoco/astrid-agent/actions/runs/51760979292), 4,911 tests, merged against `6fc4b509cec1`).
- **Matching base (`r19_6fc4b509ce`):** `release/19/main` push CI run [`51759315224`](https://github.com/banodoco/astrid-agent/actions/runs/51759315224) completed shards 1, 2, 4, 6, 7, 8 (jobs `160010564158`, `160010564132`, `160010564147`, `160010564107`, `160010564143`, `160010564108`; 29,393 tests) → **`regression=0`**, `preexisting=107`, `fixed=0` (33 `no-baseline` solely from shards 3 and 5 still in progress on `51759315224`).
- **Full 8-shard prior baseline (`r19_ad74a5d3fd`):** `release/19/main` push CI run [`51714651070`](https://github.com/banodoco/astrid-agent/actions/runs/51714651070) (`ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`, all 8 shards, 39,072 tests, `--allow-base-mismatch`):

| Bucket (vs 8-shard `ad74a5d3fd`) | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 140 |
| `fixed` | 1 |
| `missing` (shards 2–8 not run on PR event) | 33,347 |

## 3. Focused red-to-green proof & caller audit (from PR `#1068`)

- **Red on base `d8f44b50e8`:** `tests/packs/runpod/test_worker_process.py::test_linux_owned_host_survives_launcher_and_exact_stop` failed deterministically with `WorkerProcessError: host launch is unresolved; inspect physical ownership before retry` (`worker_process.py:560`).
- **Green on head `707aabafb2`:** `tests/packs/runpod/test_worker_process.py` + `tests/core/execution/test_birth_identity_canonical.py` → **53 passed** (including new `linux_native` regression test `test_canonical_linux_birth_id_round_trips_from_dict_and_launch`), keeping `_SAFE_ID` strict for pod/account/executor/incarnation IDs and verifying all `process_birth_identity` callers across `astrid-agent`.
