# Release 19 Plan 91 D8 (`AG-A7i-G`) baseline diff — `banodoco/astrid-runtime#215`

- **PR:** [banodoco/astrid-runtime#215](https://github.com/banodoco/astrid-runtime/pull/215) (`release/19/plan-91-ag-a7ig` → `release/19/main`)
- **Scope:** Plan 91 D8 `AG-A7i-G` — admit shared placement/move ops in the inverse shared-source gate (`runtime_protocol/timeline_commit_auth.py`, `tests/test_timeline_inverse_shared_placement.py`; 2 files, 0 pin/lock diffs)
- **Base (`release/19/main`):** `271738db36fbb8e67f59caae363109c847fac584`
- **Candidate (`release/19/plan-91-ag-a7ig`):** `53287d926f535235d3c8bb3d94d00d0bab06dedb`
- **Merged:** `2789c58b5d8a9851aabb4c66486fa3a27d69c53a` (`--no-ff`, `2026-12-28T01:42:59Z`)
- **Tool:** `python3 env/baseline-diff.py --fail-on-missing --fail-on-no-baseline` on full GitHub Actions job logs (28 Dec 2026 01:42Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families (+8 new passing tests across `unit (ubuntu-latest)`, `unit (macos-latest)`, and `sandbox-process-control`); all 8 remaining PR workflow gates (`boundary`, `darwin-native`, `host-spawn` ubuntu/macos/windows, `landing reference`, `typescript-client`, `windows-realm-publication`) green.

## 1. PR #215 workflow gates (`53287d926f`, run `52200165262`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `161419895638` | `success` |
| `darwin-native` | `161419894730` | `success` |
| `host-spawn (ubuntu-latest)` | `161419894687` | `success` |
| `host-spawn (macos-latest)` | `161419894703` | `success` |
| `host-spawn (windows-latest)` | `161419894932` | `success` |
| `landing reference` | `161419894887` | `success` |
| `typescript-client` | `161419894739` | `success` |
| `windows-realm-publication` | `161419894717` | `success` |
| `unit (ubuntu-latest)` | `161419894705` | `failure` (0 regressions; 460 preexisting; see §2) |
| `unit (macos-latest)` | `161419894736` | `failure` (0 regressions; 464 preexisting; see §2) |
| `sandbox-process-control` | `161419894372` | `failure` (0 regressions; 471 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `161419894855` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `161419894786` | `failure` (0 regressions; 8 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `52197068074` (`c76952caab75cd5d0088c1c8f9c8d0d68c5fbf15`)
- **Candidate:** PR `#215` CI run `52200165262` (`53287d926f535235d3c8bb3d94d00d0bab06dedb`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `161409920424` | `161419894705` | 11,559 → 11,567 | **0** | **0** | 460 | 0 | **0** |
| `unit (macos-latest)` | `161409919630` | `161419894736` | 11,298 → 11,306 | **0** | **0** | 464 | 0 | **0** |
| `sandbox-process-control` | `161409919828` | `161419894372` | 11,371 → 11,379 | **0** | **0** | 471 | 0 | **0** |
| `portability-lifecycle (ubuntu-latest)` | `161409919731` | `161419894855` | 641 → 641 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `161409919720` | `161419894786` | 628 → 628 | **0** | **0** | 8 | 0 | **0** |
