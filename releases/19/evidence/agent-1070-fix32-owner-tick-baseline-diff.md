# Release 19 landing baseline diff — `banodoco/astrid-agent#1070` (Plan 32 `99704b1bf` fix-forward: callable `owner_tick`)

- **PR:** [banodoco/astrid-agent#1070](https://github.com/banodoco/astrid-agent/pull/1070) (`release/19/fix-32-owner-tick` → `release/19/main`, head `c36653161b19457400845a1df187dc9f35a6dd48`, `+8 / -1` in `astrid/sdk/invocation.py`; 0 pin/lock changes)
- **Merged:** `cd9e741b8bafe66a591832283a4822259bc500bf` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `12:12:40Z`)
- **Base (`release/19/main`):** `8b37943ce42bf2dae4e5da964bb01d6e191e9ee9` (CI merged against `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4`, exact 8-shard baseline run [`51759315224`](https://github.com/banodoco/astrid-agent/actions/runs/51759315224))
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `12:10Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `cd9e741b8bafe66a591832283a4822259bc500bf`). Retires item `(d)` (`99704b1bf` / `test_pack_actions.py::test_claim_wait_policy_is_recognized_and_ctrl_c_cancels_known_task`) from `R19-AG-4ID-KNOWN-RED-AND-ROUTING`.

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `160045076599` | `success` |
| `CI` — `boundary` | `160045076638` | `success` |
| `CI` — `engine deps` | `160045076613` | `success` |
| `CI` — `landing reference` | `160045076712` | `success` |
| `Execution size` (`execution-size`) | `160045075939` | `success` |
| `Chat service` (`chat`) | `160045076159` | `success` |
| `Windows task host journey` (`powershell.exe`) | `160045076674` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `160045076234` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `160045076277` | `failure` — **0 PR regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1070` `unit shard 1 / 8 (ubuntu-latest)` job `160045076277` (run [`51770081110`](https://github.com/banodoco/astrid-agent/actions/runs/51770081110), 4,892 tests, merged against `6fc4b509cec1`).
- **Exact matching 8-shard base (`r19_6fc4b509ce`):** `release/19/main` push CI run [`51759315224`](https://github.com/banodoco/astrid-agent/actions/runs/51759315224) (all 8 shards completed: jobs `160010564158`, `160010564132`, `160010564206`, `160010564147`, `160010564213`, `160010564107`, `160010564143`, `160010564108`; 39,183 tests; exact base match, `EXIT=0`):

| Bucket (vs exact 8-shard `6fc4b509ce`) | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 122 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,417 |

- **Prior 8-shard cross-check (`r19_ad74a5d3fd`, `--allow-base-mismatch`):** 1 apparent regression (`tests/packs/runpod/test_worker_process.py::test_linux_owned_host_survives_launcher_and_exact_stop`) — solely the `#1064` regression already present on `6fc4b509ce` and fixed by `#1068` (`8b37943ce4`) after `#1070`'s CI ran; `no-baseline=0`, `fixed=1`.

## 3. Focused red-to-green proof (from PR `#1070`)

- **Red on `release/19/main` (`6fc4b509ce`):** `tests/packs/runpod/test_pack_actions.py::test_claim_wait_policy_is_recognized_and_ctrl_c_cancels_known_task` failed with `TypeError: 'NoneType' object is not callable` at `kwargs["owner_tick"](task)` because commit `99704b1bf` forwarded `owner_tick=owner_tick` (default `None`) instead of an inner `observed()` closure feeding `_GenerationFollow`.
- **Green on head `c36653161b`:** `tests/packs/runpod/test_pack_actions.py`, `tests/sdk/test_invocation_follow.py`, `tests/sdk/test_invocation_observation.py`, `tests/sdk/test_invoke_settlement_and_replay.py`, `tests/sdk/test_expired_task_wait.py`, `tests/sdk/test_target_connection_render_diagnostics.py`, `tests/stage1/test_invocation_runtime_cutover.py` → **212 passed** (`279.37s`).
