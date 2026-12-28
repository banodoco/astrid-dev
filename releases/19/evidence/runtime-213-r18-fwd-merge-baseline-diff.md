# Release 19 forward-merge baseline diff — `banodoco/astrid-runtime#213`

- **PR:** [banodoco/astrid-runtime#213](https://github.com/banodoco/astrid-runtime/pull/213) (`release/19/forward-merge-r18-published` → `release/19/main`)
- **Scope:** Forward-merge published Release 18 (`0.1.2`) `main@bf2ee05eaf` onto `release/19/main` (10 files, 0 conflicts, 0 pin/lock diffs)
- **Base (`release/19/main`):** `e59ee620e6d305e99afa2109f0949c322db69eb4`
- **Candidate (`release/19/forward-merge-r18-published`):** `954a0c9e0bd592dc1d0e523ea3997b606ac7ae3a`
- **Merged:** `c76952caab75cd5d0088c1c8f9c8d0d68c5fbf15` (`--no-ff`, `2026-12-28T00:44:17Z`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (28 Dec 2026 00:42Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families; all 8 remaining PR workflow gates (`boundary`, `darwin-native`, `host-spawn` ubuntu/macos/windows, `landing reference`, `typescript-client`, `windows-realm-publication`) green.

## 1. PR #213 workflow gates (`954a0c9e0b`, run `52193220086`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `161397593462` | `success` |
| `darwin-native` | `161397593806` | `success` |
| `host-spawn (ubuntu-latest)` | `161397593905` | `success` |
| `host-spawn (macos-latest)` | `161397593709` | `success` |
| `host-spawn (windows-latest)` | `161397593717` | `success` |
| `landing reference` | `161397593739` | `success` |
| `typescript-client` | `161397593767` | `success` |
| `windows-realm-publication` | `161397593979` | `success` |
| `unit (ubuntu-latest)` | `161397593756` | `failure` (0 regressions; 460 preexisting; see §2) |
| `unit (macos-latest)` | `161397593705` | `failure` (0 regressions; 464 preexisting; see §2) |
| `sandbox-process-control` | `161397593775` | `failure` (0 regressions; 471 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `161397593916` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `161397593971` | `failure` (0 regressions; 8 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `52153481577` (`e59ee620e6d305e99afa2109f0949c322db69eb4`)
- **Candidate:** PR `#213` CI run `52193220086` (`954a0c9e0bd592dc1d0e523ea3997b606ac7ae3a`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `161278125615` | `161397593756` | 11,421 → 11,559 | **0** | **0** | 460 | 0 | **0** |
| `unit (macos-latest)` | `161278125851` | `161397593705` | 11,213 → 11,298 | **0** | **0** | 464 | 0 | **0** |
| `sandbox-process-control` | `161278125710` | `161397593775` | 11,266 → 11,371 | **0** | **0** | 471 | 0 | **0** |
| `portability-lifecycle (ubuntu-latest)` | `161278125555` | `161397593916` | 641 → 641 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `161278125352` | `161397593971` | 628 → 628 | **0** | **0** | 8 | 0 | **0** |
