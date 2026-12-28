# Release 19 Plan 91 D8 (`AG-A9`) baseline diff — `banodoco/astrid-runtime#212`

- **PR:** [banodoco/astrid-runtime#212](https://github.com/banodoco/astrid-runtime/pull/212) (`release/19/plan-91-ag-a9` → `release/19/main`)
- **Scope:** Plan 91 D8 `AG-A9` — accept rational `fps` in the timeline-config contract schema and re-pin `_REVIEWED_BUNDLE` (`76a3cdc2c715952b4760eb4d46ff1a85784ce0216ab92f367d4a0a85d118de58`) in `runtime_protocol/timeline_commit_validation.py` (6 files, 0 pin/lock diffs)
- **Base (`release/19/main`):** `c76952caab75cd5d0088c1c8f9c8d0d68c5fbf15`
- **Candidate (`release/19/plan-91-ag-a9`):** `3a0034251273aff1b3222adefcd8018c646c550d`
- **Merged:** `271738db36fbb8e67f59caae363109c847fac584` (`--no-ff`, `2026-12-28T01:20:29Z`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (28 Dec 2026 01:18Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families (+1 new passing test across `unit (ubuntu-latest)`, `unit (macos-latest)`, and `sandbox-process-control`); all 8 remaining PR workflow gates (`boundary`, `darwin-native`, `host-spawn` ubuntu/macos/windows, `landing reference`, `typescript-client`, `windows-realm-publication`) green.

## 1. PR #212 workflow gates (`3a00342512`, run `52198022703`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `161413036585` | `success` |
| `darwin-native` | `161413036386` | `success` |
| `host-spawn (ubuntu-latest)` | `161413036559` | `success` |
| `host-spawn (macos-latest)` | `161413036402` | `success` |
| `host-spawn (windows-latest)` | `161413036631` | `success` |
| `landing reference` | `161413036854` | `success` |
| `typescript-client` | `161413036576` | `success` |
| `windows-realm-publication` | `161413036457` | `success` |
| `unit (ubuntu-latest)` | `161413036493` | `failure` (0 regressions; 460 preexisting; see §2) |
| `unit (macos-latest)` | `161413036446` | `failure` (0 regressions; 464 preexisting; see §2) |
| `sandbox-process-control` | `161413036098` | `failure` (0 regressions; 471 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `161413036577` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `161413036499` | `failure` (0 regressions; 8 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `52197068074` (`c76952caab75cd5d0088c1c8f9c8d0d68c5fbf15`)
- **Candidate:** PR `#212` CI run `52198022703` (`3a0034251273aff1b3222adefcd8018c646c550d`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `161409920424` | `161413036493` | 11,559 → 11,560 | **0** | **0** | 460 | 0 | **0** |
| `unit (macos-latest)` | `161409919630` | `161413036446` | 11,298 → 11,299 | **0** | **0** | 464 | 0 | **0** |
| `sandbox-process-control` | `161409919828` | `161413036098` | 11,371 → 11,372 | **0** | **0** | 471 | 0 | **0** |
| `portability-lifecycle (ubuntu-latest)` | `161409919731` | `161413036577` | 641 → 641 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `161409919720` | `161413036499` | 628 → 628 | **0** | **0** | 8 | 0 | **0** |
