# Release 19 landing baseline diff — `banodoco/astrid-agent#1074` (`pack-cmd-root` identity for installed folder executors)

- **PR:** [banodoco/astrid-agent#1074](https://github.com/banodoco/astrid-agent/pull/1074) (`release/19/pack-cmd-root` → `release/19/main`, head `baadc4c64a9cc3ef2a0570251c7f630075dbcb1f`, `+82 / -8` across `astrid/core/execution/generic_host.py`, `astrid/core/execution/generic_host_worker.py`, `tests/core/execution/test_generic_host_pack_command.py`; 0 pin/lock changes)
- **Merged:** `9efac360df80f67a1825a35716cda91e16a064ff` (`--no-ff` merge commit onto `release/19/main`, 25 Dec 2026 `15:54Z`)
- **Base (`release/19/main`):** `2f45b10c9eaa2227faade822d1ac00d533fe366d` (exact matching 8-shard push CI baseline run [`51790875906`](https://github.com/banodoco/astrid-agent/actions/runs/51790875906), 39,190 tests)
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (25 Dec 2026 `15:51Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `9efac360df80f67a1825a35716cda91e16a064ff`). Clears the Agent-side `pack_root`/`pack_id` installed folder executor blocker (`R19-AGENT-PACK-COMMAND-PACK-ROOT`) for `banodoco/astrid-runtime#190` (`host-spawn`).

## 1. Workflow gates (`release/19/pack-cmd-root` @ `baadc4c64a`)

| Gate | Run / Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `51798477655` / `160135899899` | `success` |
| `CI` — `boundary` | `51798477655` / `160135900176` | `success` |
| `CI` — `landing reference` | `51798477655` / `160135900202` | `success` |
| `CI` — `engine deps` | `51798477655` / `160135900225` | `success` |
| `Execution size` (`execution-size`) | `51798477569` / `160135899457` | `success` |
| `Windows runtime retention` (`windows-runtime-retention`) | `51798477553` / `160135899077` | `success` |
| `Chat service` (`chat`) | `51798477588` / `160135899380` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `51798477493` / `160135899474` | `success` |
| `Windows task host journey` (`powershell.exe`) | `51798477493` / `160135899887` | `success` |
| `Windows fresh user install guard` (long paths off) | `51798477596` / `160135899256` | `success` |
| `Windows fresh user install guard` (long paths on) | `51798477596` / `160135899743` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `51798477655` / `160135900244` | `failure` — **0 PR regressions, 0 no-baseline, 1 fixed** (see §2) |

*(Note: red `proof` / `Fresh Windows install` / `landing reference` contexts on the shared commit SHA belong to superseded PR `#1073` on branch `task/147/pack-cmd-root`, not PR `#1074`'s `release/19/pack-cmd-root` runs.)*

## 2. By-test-id baseline comparison

- **Candidate:** PR `#1074` `unit shard 1 / 8 (ubuntu-latest)` job `160135900244` (run [`51798477655`](https://github.com/banodoco/astrid-agent/actions/runs/51798477655), 4,893 tests).
- **Exact matching 8-shard baseline `r19_2f45b10c9e`** (run [`51790875906`](https://github.com/banodoco/astrid-agent/actions/runs/51790875906), jobs `160111696135`, `160111696096`, `160111696208`, `160111696366`, `160111696252`, `160111696315`, `160111696195`, `160111696178`, 39,190 tests, `EXIT=0`):

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 121 |
| `fixed` | **1** |
| `missing` (shards 2–8 not run on PR event) | 33,436 |

- **Fixed ID observed in shard 1 / 8:**
  - `tests/test_bootmanifest2_admission.py::test_composition_preview_leaves_all_persistent_state_untouched[True]`
