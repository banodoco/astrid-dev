# Release 19 plan-landing baseline diff — `banodoco/astrid-runtime#190`

- **PR:** [banodoco/astrid-runtime#190](https://github.com/banodoco/astrid-runtime/pull/190) (`release/19/combined-lock-sync` → `release/19/main`)
- **Plan / Card:** [Plan 75 (`FS-0`)](../../../plans/75-fast-saving/tasks.md) — Refresh Runtime CI Agent pin (`tests/astrid-agent.pin`) to combined `release/19/main`
- **Base (`release/19/main`):** `b9cf378a0bb19cfc27d50a97aa685a404372847e`
- **Candidate (`release/19/combined-lock-sync`):** `67d2c46fe94ae02e75510cf875e0fd111befea9d` (1 file, `+1 / -1`: `tests/astrid-agent.pin` `dba4fb42f2af9e47b45b389d84fdaff133cadb01` → `d459c13cbc47864927353b53eda7ad6479a74b9b`, exact `banodoco/astrid-agent:release/19/main` tip post-`#1081`/`#1072`)
- **Merged:** `70bc0b9b5ddc57dd7a886f8b06b0a5e26692d99f` (`--no-ff`, `2026-12-26T09:13:26Z`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (26 Dec 2026 09:11Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families, with **13 preexisting failures fixed** on `unit (ubuntu-latest)`, `unit (macos-latest)`, and `sandbox-process-control`; all 3 `host-spawn` jobs (`ubuntu`, `macos`, `windows`) and all 5 remaining PR workflow gates green. Retires `R19-RUNTIME-190-RECONCILIATION-HOLD`.

## 1. PR #190 workflow gates (`67d2c46f`, run `51921727308`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `160530303849` | `success` |
| `darwin-native` | `160530303765` | `success` |
| `host-spawn (ubuntu-latest)` | `160530303944` | `success` |
| `host-spawn (macos-latest)` | `160530303983` | `success` |
| `host-spawn (windows-latest)` | `160530304262` | `success` |
| `landing reference` | `160530303846` | `success` |
| `typescript-client` | `160530303864` | `success` |
| `windows-realm-publication` | `160530303792` | `success` |
| `unit (ubuntu-latest)` | `160530303916` | `failure` (0 regressions; 460 preexisting; 13 fixed; see §2) |
| `unit (macos-latest)` | `160530303776` | `failure` (0 regressions; 464 preexisting; 13 fixed; see §2) |
| `sandbox-process-control` | `160530303550` | `failure` (0 regressions; 471 preexisting; 13 fixed; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `160530303917` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `160530304044` | `failure` (0 regressions; 8 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `51461760043` (`b9cf378a0bb19cfc27d50a97aa685a404372847e`)
- **Candidate:** PR `#190` CI run `51921727308` (`67d2c46fe94ae02e75510cf875e0fd111befea9d`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `159028613426` | `160530303916` | 11,156 → 11,156 | **0** | **0** | 460 | **13** | **0** |
| `unit (macos-latest)` | `159028613475` | `160530303776` | 10,948 → 10,948 | **0** | **0** | 464 | **13** | **0** |
| `sandbox-process-control` | `159028613462` | `160530303550` | 11,001 → 11,001 | **0** | **0** | 471 | **13** | **0** |
| `portability-lifecycle (ubuntu-latest)` | `159028613603` | `160530303917` | 641 → 641 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `159028613536` | `160530304044` | 628 → 628 | **0** | **0** | 8 | 0 | **0** |

The 13 newly passing IDs across `unit` and `sandbox-process-control` are the 12 `tests/test_timeline_native_asset_union.py::test_disjoint_clip_merge_and_guarded_undo_preserve_explicit_scopes[...]` cases plus `tests/test_timeline_recorder_abi_authority.py::test_genuine_fork_recorder_authority_history_and_exact_retry[1]`.
