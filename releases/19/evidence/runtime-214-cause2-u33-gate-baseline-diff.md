# Release 19 Plan 35 Cause 2 U33 gate baseline diff — `banodoco/astrid-runtime#214`

- **PR:** [banodoco/astrid-runtime#214](https://github.com/banodoco/astrid-runtime/pull/214) (`task/35/cause2-r18r19-gate-rc` → `release/19/main`)
- **Scope:** Plan 35 Cause 2 R18→R19 U33 refusal regression test (`tests/test_runtime_upgrade.py`; 1 test-only file, 0 production changes, 0 pin/lock diffs; re-cut requested by Lead `#4423/8134714458`)
- **Base (`release/19/main`):** `2789c58b5d8a9851aabb4c66486fa3a27d69c53a`
- **Candidate (`task/35/cause2-r18r19-gate-rc`):** `fe8c104f4763a909d72db81a34179ed814897c95`
- **Merged:** `bf11b7d7d04c2e9719ef2b9c6cdda15c4a84a937` (`--no-ff`, `2026-12-28T01:42:59Z`)
- **Tool:** `python3 env/baseline-diff.py --fail-on-missing --fail-on-no-baseline` on full GitHub Actions job logs (28 Dec 2026 01:42Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families (+2 new passing tests on all 5 pytest jobs); all 8 build/test gates (`proof`, `boundary`, `darwin-native`, `host-spawn` ×3, `typescript-client`, `windows-realm-publication`) green; `landing reference` branch-name check (`task/35/...`) waived as Lead-requested re-cut (`astrid-dev#4423` cited in PR body).

## 1. PR #214 workflow gates (`fe8c104f47`, runs `52198818786` & `52198826941`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `proof` | `161415603498` | `success` |
| `boundary` | `161415630612` | `success` |
| `darwin-native` | `161415630647` | `success` |
| `host-spawn (ubuntu-latest)` | `161415630762` | `success` |
| `host-spawn (macos-latest)` | `161415630510` | `success` |
| `host-spawn (windows-latest)` | `161415630693` | `success` |
| `typescript-client` | `161415630571` | `success` |
| `windows-realm-publication` | `161415630691` | `success` |
| `landing reference` | `161415630694` | `failure` (branch-name regex only; waived by Lead) |
| `unit (ubuntu-latest)` | `161415630676` | `failure` (0 regressions; 460 preexisting; see §2) |
| `unit (macos-latest)` | `161415630512` | `failure` (0 regressions; 464 preexisting; see §2) |
| `sandbox-process-control` | `161415630331` | `failure` (0 regressions; 471 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `161415630681` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `161415630570` | `failure` (0 regressions; 8 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `52197068074` (`c76952caab75cd5d0088c1c8f9c8d0d68c5fbf15`)
- **Candidate:** PR `#214` CI run `52198826941` (`fe8c104f4763a909d72db81a34179ed814897c95`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `161409920424` | `161415630676` | 11,559 → 11,561 | **0** | **0** | 460 | 0 | **0** |
| `unit (macos-latest)` | `161409919630` | `161415630512` | 11,298 → 11,300 | **0** | **0** | 464 | 0 | **0** |
| `sandbox-process-control` | `161409919828` | `161415630331` | 11,371 → 11,373 | **0** | **0** | 471 | 0 | **0** |
| `portability-lifecycle (ubuntu-latest)` | `161409919731` | `161415630681` | 641 → 643 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `161409919720` | `161415630570` | 628 → 630 | **0** | **0** | 8 | 0 | **0** |
