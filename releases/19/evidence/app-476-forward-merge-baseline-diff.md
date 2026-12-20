# Release 19 forward-merge baseline diff — `banodoco/astrid-app#476`

- **PR:** [banodoco/astrid-app#476](https://github.com/banodoco/astrid-app/pull/476) (`release/19/forward-merge-r18` → `release/19/main`)
- **Base (`release/19/main`):** `857acedc05305576a2d998579e697004e46068ee`
- **Candidate (`release/19/forward-merge-r18`):** `630be1abb8f11cb7296b2b661d269e92f91da2b0` (fast-forward ancestor of `857acedc`, +2 Release 18 commits from `#474`, 0 behind, 0 conflicts)
- **Diff:** single file `config/testing/direct-journey-expected-failures.json` (`+9 / -9`): renews the three `P39-R12` `three-products.spec.ts` expected-failure markers (`P39-R12-DUP-SHOT`, `P39-R12-EXT-BATCH`, `P39-R12-TASK-SWAP`) from `2026-12-19` to `2027-01-03` under `fixes-orchestrator`.
- **Verification:** full GitHub Actions job logs fetched and compared by distinct test ID (20 Dec 2026 19:42Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (merge commit, never squash). **0 regressions** across all 6 Playwright E2E jobs (87 failing rows / 82 distinct Playwright test IDs byte-identical to baseline `857acedc`), **fixes** the 3 expired expected-failure marker reds in `vitest` (`Tests` PR run `50651859267` 100% green), and all remaining PR/push gates green.

## 1. PR #476 workflow gates (`630be1ab`)

| Workflow / Job | Run ID | Job ID | Conclusion |
| --- | --- | --- | --- |
| `Tests` / `vitest` (pull_request) | `50651859267` | `156294992207` | `success` (fixes base `156069160708` failure on 3 expired `P39-R12` markers) |
| `Tests` / `boundary` (pull_request) | `50651859267` | `156294992191` | `success` |
| `Tests` / `landing reference` (pull_request) | `50651859267` | `156294991980` | `success` |
| `Dockerfile Check` (pull_request) | `50651859266` | — | `success` |
| `Tests` (push) | `50644824445` | — | `success` |
| `Lanes` (push: `quick-journey`, `checkout-lanes`, `installer-posix`, `installer-powershell`) | `50644824461` | — | `success` |
| `E2E` (push, 6 Playwright jobs) | `50644824400` | see §2 | `failure` (0 regressions; all 82 distinct failing IDs identical to base) |

## 2. By-test-id E2E comparison (Playwright final failure summary)

- **Baseline:** `release/19/main` push `E2E` run `50579467399` (`857acedc05305576a2d998579e697004e46068ee`)
- **Candidate:** `630be1ab` push `E2E` run `50644824400` (`630be1abb8f11cb7296b2b661d269e92f91da2b0`)

| Job | Baseline job | Candidate job | Failed rows / distinct IDs (base → head) | New red | Fixed | Preexisting (common) |
| --- | --- | --- | --- | --- | --- | --- |
| `playwright-timeline` | `156069160502` | `156272920692` | `36 / 31` → `36 / 31` | **0** | 0 | 31 |
| `playwright-default` | `156069160711` | `156272921040` | `32 / 32` → `32 / 32` | **0** | 0 | 32 |
| `extension-accessibility` | `156069160768` | `156272921072` | `9 / 9` → `9 / 9` | **0** | 0 | 9 |
| `extension-visual` | `156069160664` | `156272921082` | `1 / 1` → `1 / 1` | **0** | 0 | 1 |
| `extension-cross-browser` | `156069160702` | `156272921105` | `6 / 6` → `6 / 6` | **0** | 0 | 6 |
| `playwright-timeline-chrome-export` | `156069160789` | `156272921134` | `3 / 3` → `3 / 3` | **0** | 0 | 3 |
| **Total** | — | — | **`87 / 82` → `87 / 82`** | **0** | **0** | **82** |

## 3. Sibling product repositories (verified 20 Dec 2026 19:42Z)

- `VibeComfy`: `release/19/main == release/18/main` (`d9cdf4dd`, 0 ahead).
- `astrid-runtime`: certified PR `#177` (`2b2b0acb`, +3; [`runtime-177-forward-merge-baseline-diff.md`](runtime-177-forward-merge-baseline-diff.md)) awaiting human merge.
- `astrid-agent`: certified PR `#866` (`2203dd3f`, +9; [`agent-866-forward-merge-baseline-diff.md`](agent-866-forward-merge-baseline-diff.md)) awaiting human merge + close `#865` (`release/18/main` now `d656a287`, +31 ahead of `release/19/main` `895d7695`).
- `astrid-app`: certified PR `#476` (`630be1ab`, +2; this record) awaiting human merge (`release/18/main` now `4a5be408`, +26 ahead of `release/19/main` `857acedc`).
