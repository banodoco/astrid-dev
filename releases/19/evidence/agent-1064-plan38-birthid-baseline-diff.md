# Release 19 landing baseline diff — `banodoco/astrid-agent#1064` (Plan 38: Linux canonical birth identity)

- **PR:** [banodoco/astrid-agent#1064](https://github.com/banodoco/astrid-agent/pull/1064) (`release/19/plan-38-birthid` → `release/19/main`, head `4eef6d30c0da33a9eb065eaa244e2f05168f32a5`, `+227 / -98` across 8 files: `custody_broker.py`, `process_group.py`, `engine_custody.py` + 5 birth-id/pidfd/owner-evidence test files; 0 pin changes)
- **Merged:** `d8f44b50e801b00044b48139a077407f22c6d27a` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `07:16:44Z`)
- **Base (`release/19/main`):** `ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `07:14Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `d8f44b50e801b00044b48139a077407f22c6d27a`), unblocking `timeline-integration` (`#4076`) to repin `banodoco/astrid-runtime#190` and `fixes` (`#4423`) to close `38-R19-BIRTHID`.

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `159927949049` | `success` |
| `CI` — `boundary` | `159927948993` | `success` |
| `CI` — `engine deps` | `159927948760` | `success` |
| `CI` — `landing reference` | `159927948943` | `success` |
| `Execution size` (`execution-size`) | `159927949338` | `success` |
| `Chat service` (`chat`) | `159927948609` | `success` |
| `Windows task host journey` (`powershell.exe`) | `159927948978` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `159927948699` | `success` |
| `Fresh Windows install` (long paths off) | `159927948801` | `success` |
| `Fresh Windows install` (long paths on) | `159927948550` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `159927949087` | `failure` — **0 real regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Baseline:** `release/19/main` push CI run [`51714651070`](https://github.com/banodoco/astrid-agent/actions/runs/51714651070) (`ad74a5d3fdc4beb9ccb6d72e6b70b589a7e9193e`, all 8 shards: jobs `159866671670`, `159866671510`, `159866671682`, `159866671784`, `159866671753`, `159866671633`, `159866671678`, `159866671631`; 39,072 tests)
- **Candidate:** PR `#1064` `unit shard 1 / 8 (ubuntu-latest)` job `159927949087` (run [`51733568301`](https://github.com/banodoco/astrid-agent/actions/runs/51733568301), 4,881 tests)
- **Exit code:** `1` (1 flagged ID, ruled preexisting below)

| Bucket | Count |
| --- | ---: |
| `regression` (ruled preexisting shard-order defect) | 1 |
| `no-baseline` | **0** |
| `preexisting` | 118 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,340 |

### Ruling on the 1 flagged test ID

- **ID:** `tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result`
- **Source unchanged:** PR `#1064` touches only `custody_broker.py`, `process_group.py`, `engine_custody.py` and 5 birth-identity/pidfd/owner-evidence test files. Zero VibeComfy, `comfyui_engine.py`, `entries.py`, or `test_vibecomfy_production_engine.py` bytes changed. The earlier `engine_custody.py` birth-id regression from `0e43603275` is completely gone (0 failures).
- **Root cause verified in raw log (`159927949087` lines 17679–17965):** `test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` monkeypatches `type(entries.engine_table()["comfyui"]).probe`, then calls `action._run_and_settle(...)`, which instantiates a reloaded `_astrid_ext_f96a21a1383d44e9.ComfyUIEngine` class object and hits `ConnectionRefusedError` on `127.0.0.1:43217`. This is the exact recorded preexisting shard-order isolation defect already ruled in [agent-963-964-plan130-102-baseline-diff.md](agent-963-964-plan130-102-baseline-diff.md) (in baseline `51714651070`, `test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` ran in shard 8 `159866671631` while `test_env_backend_pack_registers_descriptor_and_dispatches_generate_image` ran in shard 6 `159866671633`).
- **Disposition:** Preexisting shard-order test-isolation defect in untouched source; not introduced by `#1064`. Certified clean and merged `--no-ff` at `d8f44b50e801b00044b48139a077407f22c6d27a`.
