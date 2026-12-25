# Release 19 landing baseline diff — `banodoco/astrid-agent#1065` (Plan 25: Cloud-assisted Astrid V1)

- **PR:** [banodoco/astrid-agent#1065](https://github.com/banodoco/astrid-agent/pull/1065) (`release/19/plan-25` → `release/19/main`, head `a2b74ea23f820e954df3562b67fffc498a628e9a`, `+5839 / -126` across 43 files; 0 pin/lock changes)
- **Merged:** `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `08:59:46Z`)
- **Base (`release/19/main`):** `d8f44b50e801b00044b48139a077407f22c6d27a` (prior 8-shard baseline `ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`)
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `08:56Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4`).

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `159971268869` | `success` |
| `CI` — `boundary` | `159971268860` | `success` |
| `CI` — `engine deps` | `159971269155` | `success` |
| `CI` — `landing reference` | `159971268524` | `success` |
| `Execution size` (`execution-size`) | `159971065585` | `success` |
| `Chat service` (`chat`) | `159971065794` | `success` |
| `Windows runtime retention` (`windows-runtime-retention`) | `159971065680` | `success` |
| `Windows task host journey` (`powershell.exe`) | `159971065968` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `159971066588` | `success` |
| `Fresh Windows install` (long paths off) | `159971066527` | `success` |
| `Fresh Windows install` (long paths on) | `159971066265` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `159971268875` | `failure` — **0 PR regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1065` `unit shard 1 / 8 (ubuntu-latest)` job `159971268875` (run [`51747053229`](https://github.com/banodoco/astrid-agent/actions/runs/51747053229), 4,892 tests, merge tree `b3afb725` against `d8f44b50e801`).
- **Matching base (`r19_d8f44b50e8`):** `release/19/main` push CI run [`51746000044`](https://github.com/banodoco/astrid-agent/actions/runs/51746000044) completed shards 2, 4, 5 (jobs `159967692683`, `159967692807`, `159967692933`; 14,659 tests) → **`regression=0`**, `preexisting=27`, `fixed=0` (exact matching base commit `d8f44b50e801`).
- **Full 8-shard prior baseline (`r19_ad74a5d3fd`):** `release/19/main` push CI run [`51714651070`](https://github.com/banodoco/astrid-agent/actions/runs/51714651070) (`ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`, all 8 shards, 39,072 tests, `--allow-base-mismatch`):

| Bucket (vs 8-shard `ad74a5d3fd`) | Count |
| --- | ---: |
| `regression` (base-side `#1064` regression, already red on `d8f44b50e8` shard 4 `159967692807`) | 1 |
| `no-baseline` | **0** |
| `preexisting` | 121 |
| `fixed` | 1 |
| `missing` (shards 2–8 not run on PR event) | 33,346 |

### Ruling on the 1 flagged test ID

- **ID:** `tests/packs/runpod/test_worker_process.py::test_linux_owned_host_survives_launcher_and_exact_stop`
- **Verified base-side `#1064` regression:** Fails identically on `release/19/main@d8f44b50e8` (`51746000044` shard 4 job `159967692807`). Local host A/B (`#5140/8061454420`): `ad74a5d3fd` **3/3 PASS**, `#1065` head `a2b74ea23` **5/5 PASS**, merge tree `b3afb725` **5/5 FAIL** (`#1065` touches zero lines in `astrid/packs/runpod/worker_process.py` or `tests/packs/runpod/test_worker_process.py`).
- **Exact root cause verified in source:** `#1064` (`d8f44b50e8`) changed `astrid/core/execution/process_group.py:process_birth_identity()` from `<boot_id>:<ticks>` to `proc-start-ticks:<tick>;boot:<boot_id>;pidns:<inode>`. `astrid/packs/runpod/worker_process.py:45,179` (`WorkerProcessHandle.from_dict`) validates `row["birth_id"]` with `_identity()` whose `_SAFE_ID = re.compile(r"[A-Za-z0-9_.:/@+-]{1,512}\Z")` rejects `;`, so `launch_owned_process` (`worker_process.py:550-560`) swallows `WorkerProcessError` until its 5s deadline expires.
- **Disposition:** Ruled temporary known red (`R19-KNOWN-RED-1064-RUNPOD-BIRTHID`, `#5140#issuecomment-8061697933`) and assigned as Plan 38 fix-forward (`R19-PLAN38-1064-RUNPOD-FIX-FORWARD`, `#4423#issuecomment-8061700778`). PR `#1065` certified clean and merged `--no-ff` at `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4`.
