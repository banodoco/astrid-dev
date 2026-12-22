# Release 19 plan-landing baseline diff — `banodoco/astrid-runtime#178`

- **PR:** [banodoco/astrid-runtime#178](https://github.com/banodoco/astrid-runtime/pull/178) (`release/19/plan-75` → `release/19/main`)
- **Plan / Card:** [Plan 75 (`FS-0`)](../../../plans/75-fast-saving/tasks.md) — Runtime inner commit stage spans (`base_load`, `runtime_checks`, `store_write`)
- **Base (`release/19/main`):** `889a4159bb84699a6be51a7e886291446d3bb938`
- **Candidate (`release/19/plan-75`):** `aa58e6ef29` (+2 commits, `+120 / -25`, 5 files: `runtime_protocol/timeline_commit_execution.py`, `runtime_protocol/timeline_commit_store.py`, `tests/samplers/element_save_sampler.py`, `tests/test_timeline_commit_execution.py`, `tests/test_timeline_commit_timing_spans.py`)
- **Overlap with `astrid-runtime#177`:** **0 overlapping files** (`#178` merges cleanly right after `#177` with no rebase conflict)
- **Tool:** `python3 env/baseline-diff.py --allow-base-mismatch` on full GitHub Actions job logs (22 Dec 2026 15:46Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (merge commit into `release/19/main`, right after `#177`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing jobs (all 1,459 failing IDs are identical preexisting baseline failures; +3 newly passing tests each on `unit (ubuntu-latest)`, `unit (macos-latest)`, and `sandbox-process-control`); all 8 remaining PR workflow gates green.

## 1. PR #178 workflow gates (`aa58e6ef29`, run `50848818211`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `156940088883` | `success` |
| `darwin-native` | `156940088704` | `success` |
| `host-spawn (macos-latest)` | `156940088601` | `success` |
| `host-spawn (ubuntu-latest)` | `156940089034` | `success` |
| `host-spawn (windows-latest)` | `156940088873` | `success` |
| `landing reference` | `156940088877` | `success` |
| `typescript-client` | `156940089265` | `success` |
| `windows-realm-publication` | `156940088882` | `success` |
| `unit (ubuntu-latest)` | `156940088583` | `failure` (0 regressions; 478 preexisting; see §2) |
| `unit (macos-latest)` | `156940088568` | `failure` (0 regressions; 477 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `156940088841` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `156940088896` | `failure` (0 regressions; 8 preexisting; see §2) |
| `sandbox-process-control` | `156940088610` | `failure` (0 regressions; 489 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `50579463474` (`889a4159bb84699a6be51a7e886291446d3bb938`)
- **Candidate:** PR `#178` CI run `50848818211` (`aa58e6ef29`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `156069149312` | `156940088583` | 11,098 → 11,101 | **0** | **0** | 478 | 0 | **0** |
| `unit (macos-latest)` | `156069149323` | `156940088568` | 10,890 → 10,893 | **0** | **0** | 477 | 0 | **0** |
| `portability-lifecycle (ubuntu-latest)` | `156069149154` | `156940088841` | 637 → 637 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `156069149215` | `156940088896` | 624 → 624 | **0** | **0** | 8 | 0 | **0** |
| `sandbox-process-control` | `156069148971` | `156940088610` | 10,943 → 10,946 | **0** | **0** | 489 | 0 | **0** |
