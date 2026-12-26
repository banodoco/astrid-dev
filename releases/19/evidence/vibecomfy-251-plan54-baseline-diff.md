# Release 19 landing baseline diff — `banodoco/VibeComfy#251` (Plan 54 `SP-13`, `SP-31`, `SP-32`)

- **PR:** [banodoco/VibeComfy#251](https://github.com/banodoco/VibeComfy/pull/251) (`release/19/plan-54` → `release/19/main`, head `4dd4e25437f059500bf3829bf2e033bb0e92f616`, `+945 / -182` across 8 Python files under `vibecomfy/runtime/`, `vibecomfy/schema/`, and `tests/`; 0 pin/workflow changes)
- **Merged:** `96b8280c44cb3252517326ee9dedd07c6b1a9be4` (`--no-ff` merge commit onto `banodoco/VibeComfy:release/19/main`, 25 Dec 2026 `17:41:27Z`; preserves pinned SHA `1f06e206ce4d638ed0a8134c12eb54d5c142872d` consumed by `astrid-agent#1072` dedicated pin commit `39daa67349`)
- **Base (`release/19/main`):** `0a5bfd798c0167a57642e4e93452970705df8d6d` (base CI runs [`51278587977`](https://github.com/banodoco/VibeComfy/actions/runs/51278587977) and [`51278587778`](https://github.com/banodoco/VibeComfy/actions/runs/51278587778))
- **Tool:** `python3 scripts/ci_compare.py 51792674476 --repo banodoco/VibeComfy` plus direct base-vs-PR failure log comparison on `test`, `Strict-ready gates`, `browser-boot`, and `canonical-parity` (25 Dec 2026 `17:38Z–17:41Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `96b8280c44cb3252517326ee9dedd07c6b1a9be4`, **0 candidate-attributable regressions**).

## 1. Workflow gates

| Gate | Candidate job | Conclusion | Disposition |
| --- | --- | --- | --- |
| `ci` — `workflow bundle imports (ubuntu-latest)` | `160117469554` | `success` | Pass |
| `ci` — `workflow bundle imports (windows-latest)` | `160117469309` | `success` | Pass |
| `ci` — `workflow loading compatibility (ubuntu-latest, base)` | `160117469376` | `success` | Pass |
| `ci` — `workflow loading compatibility (ubuntu-latest, candidate)` | `160117469366` | `success` | Pass |
| `ci` — `landing reference` | `160117469511` | `success` | Pass |
| `ci` — `workflow loading compatibility (windows-latest, base)` & `(windows-latest, candidate)` | `160117469310`, `160117469335` | `failure` | **0 candidate regressions:** identical 12 IDs fail in both `base` and `candidate` jobs of run [`51792674476`](https://github.com/banodoco/VibeComfy/actions/runs/51792674476) (ancestor run `51278587977` skipped that job family) |
| `ci` — `test` | `160117469113` | `failure` | **Pre-existing (byte-identical on base `158400402187`):** `ready_templates/video/ltx2_3_lightricks_first_last_parity.py` → `make: *** [Makefile:193: strict-ready] Error 1` |
| `Strict Ready` — `Strict-ready gates` | `160117468631` | `failure` | **Pre-existing (same `strict-ready` target as base `test` `158400402187`):** `ready_templates/video/ltx2_3_lightricks_first_last_parity.py` → `make: *** [Makefile:193: strict-ready] Error 1` |
| `ci` — `browser-boot` | `160117469445` | `failure` | **Pre-existing infra (identical on base `158400401666`):** `Playwright does not support chromium on ubuntu26.04-x64` |
| `canonical-parity` | `160117469022` | `failure` | **Pre-existing (identical on base `158400401380`):** `tools.check_canonical_parity --all` → `make: *** [Makefile:260: parity] Error 1` |

## 2. By-test-id summary (`ci_compare.py`)

- **Command:** `python3 scripts/ci_compare.py 51792674476 --repo banodoco/VibeComfy`
- **Result:** `proof 51792674476 (4dd4e254) vs base 51278587977 (0a5bfd79, nearest ancestor): new 12 (regressions 0, no baseline 12), already failing 0, fixed 0, missing 0`.
- All 12 `no baseline` IDs (`4` in `tests/test_cli_loader.py`, `8` in `tests/test_m1_contracts.py`) appear identically in both `workflow loading compatibility (windows-latest, base)` and `workflow loading compatibility (windows-latest, candidate)` of the same run, confirming zero candidate-attributable regressions.
