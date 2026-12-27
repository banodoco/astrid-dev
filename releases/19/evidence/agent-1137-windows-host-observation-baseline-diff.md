# Release 19 landing baseline diff — `banodoco/astrid-agent#1137` (Windows host CIM probe isolation; rework of `#1115`)

- **PR:** [banodoco/astrid-agent#1137](https://github.com/banodoco/astrid-agent/pull/1137) (`task/1115-rework` → `release/19/main`, head `b578b959326611ae8914973e86639d2180367481`, `+125 / -8` across 2 files: `astrid/sdk/host_bootstrap.py`, `tests/sdk/test_host_recovery.py`; zero pin diffs, zero workflow changes; supersedes `#1115`)
- **Merged:** [`cc2f9729a0571f1cee3fce99fbfb5e2e03323436`](https://github.com/banodoco/astrid-agent/commit/cc2f9729a0571f1cee3fce99fbfb5e2e03323436) (`--no-ff` onto `release/19/main@68c6b30cdff3ef265b5c56e9b6b4f4b9f8422b3c`, 27 Dec 2026 `21:14Z`; zero overlapping files with the 4 intervening `release/19/main` merges `#1136`/`#1109`/`#1118`/`#1124`)
- **Receiving review:** `fixes-orchestrator` `ACCEPT` (`#4423/8127299013`) and rework delivery (`#4423/8127970102`) verifying manifest freshness and confirming the 6 prior installer regressions in `#1115` were caused by `tests/test_installer_service_env.py` leaking `ASTRID_INSTALL_MANAGED_BY=pinokio` (fixed on base by `#1124` `68c6b30c`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (27 Dec 2026 `21:10Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` onto `release/19/main`; draft PR transitioned directly to `MERGED` per `R19-DRAFT-PR-NO-READY-NEEDED`).

## 1. Workflow gates (`b578b95932`)

| Gate | Run / Job | Conclusion |
| --- | --- | --- |
| `Focused proof` (`proof`) | `52155748322` / `161276898729` | `success` |
| `CI` — `fast checks` | `52155762144` / `161276936586` | `success` |
| `CI` — `boundary` | `52155762144` / `161276936967` | `success` |
| `CI` — `engine deps` | `52155762144` / `161276936893` | `success` |
| `Execution size` (`execution-size`) | `52155762162` / `161276936782` | `success` |
| `Chat service` (`chat`) | `52155762076` / `161276936233` | `success` |
| `Windows task host journey (powershell.exe)` | `52155762102` / `161276936271` | `success` |
| `Windows task host journey (pwsh.exe)` | `52155762102` / `161276936503` | `success` |
| `CI` — `landing reference` | `52155762144` / `161276936864` | `failure` — branch-prefix/body check only (`task/1115-rework` rework of `#1115` `release/19/windows-host-observation`) |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `52155762144` / `161276936939` | `failure` — **0 regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1137` `unit shard 1 / 8 (ubuntu-latest)` job `161276936939` (run [`52155762144`](https://github.com/banodoco/astrid-agent/actions/runs/52155762144), 4,942 tests; `tests/sdk/test_host_recovery.py`, `tests/test_artifact_manifest.py`, `tests/test_installer_startup_stop.py`, and `tests/test_installer_transaction_authority.py` all passed).
- **Exact matching 8-shard baseline `r19-main-52152823368`:** `release/19/main@68c6b30c` push CI run [`52152823368`](https://github.com/banodoco/astrid-agent/actions/runs/52152823368) (jobs `161267485320`, `161267485153`, `161267485057`, `161267485073`, `161267485019`, `161267485261`, `161267485191`, `161267485054`, 39,568 tests, `EXIT=0`):

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 109 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,829 |
