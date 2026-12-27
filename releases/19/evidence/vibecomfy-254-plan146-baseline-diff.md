# Release 19 landing baseline diff — `banodoco/VibeComfy#254` (Plan 146 `DP-3`)

- **PR:** [banodoco/VibeComfy#254](https://github.com/banodoco/VibeComfy/pull/254) (`release/19/plan-146` → `release/19/main`, head `e64bf21aed426b258a763bb0c4f23a5152b9aa9e`, `+5029 / -98` across 9 Python/JSON files under `vibecomfy/`, `tools/`, and `tests/`; 0 pin/workflow changes)
- **Merged:** `b862593b737a65c31bdf001822edf92bc0ec3c7d` (`--no-ff` merge commit onto `banodoco/VibeComfy:release/19/main`, 27 Dec 2026 `22:14:18Z`; preserves exact pinned SHA `e64bf21aed426b258a763bb0c4f23a5152b9aa9e` consumed by `banodoco/astrid-agent#1138`)
- **Base (`release/19/main`):** `96b8280c44cb3252517326ee9dedd07c6b1a9be4` (base CI runs [`51823549037`](https://github.com/banodoco/VibeComfy/actions/runs/51823549037) and [`51823549102`](https://github.com/banodoco/VibeComfy/actions/runs/51823549102))
- **Tool:** `python3 scripts/ci_compare.py 52174700370 --repo banodoco/VibeComfy` plus direct base-vs-PR failure log comparison on `test`, `Strict-ready gates`, `browser-boot`, and `canonical-parity` (27 Dec 2026 `22:10Z–22:14Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN & MERGED** (`--no-ff` merge commit `b862593b737a65c31bdf001822edf92bc0ec3c7d`, **0 candidate-attributable regressions**).

## 1. Workflow gates

| Gate | Candidate job | Conclusion | Disposition |
| --- | --- | --- | --- |
| `ci` — `workflow bundle imports (ubuntu-latest)` | `52174700370` | `success` | Pass |
| `ci` — `workflow bundle imports (windows-latest)` | `52174700370` | `success` | Pass |
| `ci` — `workflow loading compatibility (ubuntu-latest, base)` | `52174700370` | `success` | Pass |
| `ci` — `workflow loading compatibility (ubuntu-latest, candidate)` | `52174700370` | `success` | Pass |
| `ci` — `landing reference` | `52174700370` | `success` | Pass |
| `ci` — `workflow loading compatibility (windows-latest, base)` & `(windows-latest, candidate)` | `161337814712`, `161337814634` | `failure` | **0 candidate regressions:** `ci_compare.py` reports `new 0 (regressions 0, no baseline 0), already failing 12, fixed 0, missing 0` (identical 12 pre-existing Windows IDs in both base and candidate) |
| `ci` — `test` | `161337814753` | `failure` | **Pre-existing (identical to base `160215824534`):** `strict_ready_ok: false` on `edit/qwen_image_edit` (`node:12.widget_0`) & `video/ltx2_3_lightricks_iclora_motion_track` (`node:5040.widget_3`) → `make: *** [Makefile:193: strict-ready] Error 1` |
| `Strict Ready` — `Strict-ready gates` | `161337813426` | `failure` | **Pre-existing (identical `strict-ready` target to base `160215824534`):** `make: *** [Makefile:193: strict-ready] Error 1` |
| `ci` — `browser-boot` | `161337814769` | `failure` | **Pre-existing infra (identical to base `160215824232`):** `Playwright does not support chromium on ubuntu26.04-x64` |
| `canonical-parity` | `161337813550` | `failure` | **Pre-existing (`PARITY_BYTE_IDENTICAL=YES` vs base `160215824540`):** `make: *** [Makefile:260: parity] Error 1` |

## 2. By-test-id summary (`ci_compare.py`)

- **Command:** `python3 scripts/ci_compare.py 52174700370 --repo banodoco/VibeComfy`
- **Result:** `proof 52174700370 (e64bf21a) vs base 51298013892 (69244233, first parent): new 0 (regressions 0, no baseline 0), already failing 12, fixed 0, missing 0`.
