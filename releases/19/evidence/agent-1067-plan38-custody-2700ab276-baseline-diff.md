# Release 19 landing baseline diff — `banodoco/astrid-agent#1067` (Plan 38: Agent custody on the provider + `2700ab276` preflight optional-packages guard)

- **PR:** [banodoco/astrid-agent#1067](https://github.com/banodoco/astrid-agent/pull/1067) (`release/19/plan-38-custody-provider` → `release/19/main`, head `f4cc5ff240d423e7bd2cb36df0b997c2f2f5daf8`, `+537 / -36` across 7 files; 0 pin/lock changes)
- **Merged:** `5cabe1d09560099e1acb1c80bf807e942c35752c` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `12:43:31Z`)
- **Base (`release/19/main`):** `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4` (merged onto live tip `cd9e741b8bafe66a591832283a4822259bc500bf`)
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `12:41Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `5cabe1d09560099e1acb1c80bf807e942c35752c`). Clears both named `banodoco/astrid-runtime#190` blockers (`d0dcd6818` custody provider + `2700ab276` `optional_packages.unavailable_packages()` macOS `preflight_begin` guard; [`#4076/8066576082`](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8066576082), [`#4423/8066577385`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8066577385)).

## 1. Workflow gates

| Gate | Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `160050171550` | `success` |
| `CI` — `boundary` | `160050171970` | `success` |
| `CI` — `engine deps` | `160050171843` | `success` |
| `CI` — `landing reference` | `160050171788` | `success` |
| `Execution size` (`execution-size`) | `160049994728` | `success` |
| `Chat service` (`chat`) | `160049995334` | `success` |
| `windows-runtime-retention` | `160049994781` | `success` |
| `Fresh Windows install` (long paths off) | `160049994757` | `success` |
| `Fresh Windows install` (long paths on) | `160049994247` | `success` |
| `Windows task host journey` (`powershell.exe`) | `160049994414` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `160049994727` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `160050171959` | `failure` — **0 PR regressions** (1 shard-shift env-leak ID ruled non-blocking below; 0 `no-baseline`) |

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1067` `unit shard 1 / 8 (ubuntu-latest)` job `160050171959` (run [`51771591847`](https://github.com/banodoco/astrid-agent/actions/runs/51771591847), 4,894 tests).
- **Exact 8-shard baseline (`r19-main-6fc4b509ce`):** `release/19/main` push CI run [`51759315224`](https://github.com/banodoco/astrid-agent/actions/runs/51759315224) (all 8 shards, 39,183 tests):

| Bucket | Count |
| --- | ---: |
| `regression` | **1** (ruled non-blocking; see §3) |
| `no-baseline` | **0** |
| `preexisting` | 117 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,410 |

## 3. Single `regression` ID ruled non-blocking (unchanged source + shard-1 env leak)

- **ID:** `tests/test_generic_host.py::test_cli_writes_terminal_correlated_registration_failure_marker`
- **Failure observed in job `160050171959`:** `astrid/core/execution/generic_host.py:1522` (`_install_host_vibecomfy_import_root()` → `HostError: installed host VibeComfy checkout requires attested readiness`), entered solely because `filesystem.environ.get("ASTRID_HOST_EXECUTION_PROFILE") == "installed"` was leaked into `os.environ` by an earlier shard-1 test while `ci.yml` exports `ASTRID_VIBECOMFY_CHECKOUT`.
- **Baseline position:** In `51759315224`, that test ran in shard 4 (`job-160010564143.log:6137`) and `PASSED`; adding `#1067`'s tests shifted it into shard 1 (`shard1.log:6130`).
- **Unchanged source proof:** `#1067`'s complete 7-file diff (`6fc4b509ce...f4cc5ff240`) has **zero** lines touching `_cli`, `_cli_impl`, `_install_host_vibecomfy_import_root`, `ASTRID_HOST_EXECUTION_PROFILE`, `ASTRID_VIBECOMFY_CHECKOUT`, or `test_cli_writes_terminal_correlated_registration_failure_marker`.
- **Follow-up routed:** non-blocking Plan 91 backlog item sent to `agent-green-orchestrator` ([`#4418/8066578758`](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-8066578758)).
