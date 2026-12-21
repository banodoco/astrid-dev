# Release 19 forward-merge baseline diff — `banodoco/astrid-runtime#177`

- **PR:** [banodoco/astrid-runtime#177](https://github.com/banodoco/astrid-runtime/pull/177) (`release/19/forward-merge-r18` → `release/19/main`)
- **Base (`release/19/main`):** `889a4159bb84699a6be51a7e886291446d3bb938`
- **Candidate (`release/19/forward-merge-r18` == `release/18/main`):** `2b2b0acb9c58c1e231dda9a4ba2a5ba6e1b7fc6f` (fast-forward ancestor of `889a4159`, +3 Release 18 Plan 136 commits, 0 behind, 0 conflicts)
- **Tool:** `python3 env/baseline-diff.py --allow-base-mismatch` on full GitHub Actions job logs (20 Dec 2026 18:43Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (merge commit, never squash). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing jobs (all 1,459 failing IDs are identical preexisting baseline failures; +1 newly passing test each on `unit (ubuntu-latest)`, `unit (macos-latest)`, and `sandbox-process-control`); all 7 remaining PR workflow gates green.

## 1. PR #177 workflow gates (`2b2b0acb`, run `50657971784`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `156314132008` | `success` |
| `darwin-native` | `156314132049` | `success` |
| `host-spawn (macos-latest)` | `156314131761` | `success` |
| `host-spawn (ubuntu-latest)` | `156314132114` | `success` |
| `host-spawn (windows-latest)` | `156314132042` | `success` |
| `landing reference` | `156314132029` | `success` |
| `typescript-client` | `156314132031` | `success` |
| `windows-realm-publication` | `156314131985` | `success` |
| `unit (ubuntu-latest)` | `156314131982` | `failure` (0 regressions; 478 preexisting; see §2) |
| `unit (macos-latest)` | `156314131925` | `failure` (0 regressions; 477 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `156314132076` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `156314132079` | `failure` (0 regressions; 8 preexisting; see §2) |
| `sandbox-process-control` | `156314131991` | `failure` (0 regressions; 489 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `50579463474` (`889a4159bb84699a6be51a7e886291446d3bb938`)
- **Candidate:** PR `#177` CI run `50657971784` (`2b2b0acb9c58c1e231dda9a4ba2a5ba6e1b7fc6f`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `unit (ubuntu-latest)` | `156069149312` | `156314131982` | 11,098 → 11,099 | **0** | **0** | 478 | 0 | **0** |
| `unit (macos-latest)` | `156069149323` | `156314131925` | 10,890 → 10,891 | **0** | **0** | 477 | 0 | **0** |
| `portability-lifecycle (ubuntu-latest)` | `156069149154` | `156314132076` | 637 → 637 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `156069149215` | `156314132079` | 624 → 624 | **0** | **0** | 8 | 0 | **0** |
| `sandbox-process-control` | `156069148971` | `156314131991` | 10,943 → 10,944 | **0** | **0** | 489 | 0 | **0** |

## 3. Sibling product repositories (verified 20 Dec 2026 18:43Z)

- `VibeComfy`: `release/19/main == release/18/main` (`d9cdf4dd`, 0 ahead).
- `astrid-agent`: certified PR `#866` (`2203dd3f`, +9; `release/18/main` now `d656a287`, +31 ahead of `release/19/main` `895d7695`) awaiting human merge + close `#865`.
- `astrid-app`: PR `#476` (`630be1ab`, +2; `release/18/main` now `4a5be408`, +26 ahead of `release/19/main` `857acedc`) awaiting human merge.
