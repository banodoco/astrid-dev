# Release 19 Plan 91 D8 (`AG-B16b` C11 + C53) baseline diff — `banodoco/astrid-runtime#216` & `#218`

- **PRs:** [banodoco/astrid-runtime#216](https://github.com/banodoco/astrid-runtime/pull/216) (`release/19/plan-91-ag-b16b` → `release/19/main`) and [banodoco/astrid-runtime#218](https://github.com/banodoco/astrid-runtime/pull/218) (`release/19/plan-91-c53` → `release/19/main`, auto-closing draft [#217](https://github.com/banodoco/astrid-runtime/pull/217))
- **Scope:** Plan 91 D8 `AG-B16b` (`#5140/8133533815`, `R19-TI-AG-B16B-C53-SPLIT-AND-217`) — C11 (`#216`: admit a compiled admission whose portable snapshot was dropped: `runtime_protocol/service.py`, `runtime_protocol/timeline_commit_inputs.py`, `tests/test_runtime_project_elements_http.py`) and C53 (`#218`: accept a `PARAM`-carrying rebase whose capture was prepared before the head move: `runtime_protocol/timeline_commit_auth.py`, `tests/test_timeline_commit_capture_head_anchor.py`); 0 pin/lock diffs.
- **Base (`release/19/main`):** `bf11b7d7d04c2e9719ef2b9c6cdda15c4a84a937` (baseline run `52204191616`)
- **Candidates:** `#216` `854c6f00ed13ac75502fc0130fcc9df1424e76f8`; `#218` (strict ancestral superset, `ahead_by: 2, behind_by: 0`) `721befe0cd9d615ef454c19c1af44d7db6c09fe5`
- **Merged:** `--no-ff` in sequence onto `release/19/main` at `2026-12-28T03:38:26Z`: `#216` → `2ebece388e956566c1d5d9850fc31bfd50fa2934`, then `#218` (auto-closing `#217`) → `7bc42ec217d418ed53341909b9172c4e6f201110`
- **Tool:** `python3 env/baseline-diff.py --fail-on-no-baseline` on full GitHub Actions job logs (28 Dec 2026 03:37Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline** across all 5 failing job families on both `#216` and `#218` (+4 new passing tests in `tests/test_timeline_commit_capture_head_anchor.py`, +1 fixed on `unit (macos-latest)`); the single `missing` test ID (`tests/test_runtime_project_elements_http.py::test_document_refuses_malformed_compiled_metadata[no-snapshot]`) is the explicit `#216` C11 contract update replacing the old refusal assertion. `#216` `unit (macos-latest)` (`161446155127`) stalled on a hung runner; strict superset `721befe0cd` (`161466349104`) completed `unit (macos-latest)` cleanly in 28m16s with 0 regressions. All 8 remaining PR workflow gates (`boundary`, `darwin-native`, `host-spawn` ubuntu/macos/windows, `landing reference` on `#216` `161446154881` & `#218` `161472717942`, `typescript-client`, `windows-realm-publication`) green.

## 1. PR workflow gates (`#216` run `52208381911`, `#217`/`#218` runs on `721befe0cd`)

| Workflow / Job | `#216` Job ID | `721befe0cd` (`#217`/`#218`) Job ID | Conclusion |
| --- | --- | --- | --- |
| `boundary` | `161446155047` | `161472717609` | `success` |
| `darwin-native` | `161446154891` | `161472717900` | `success` |
| `host-spawn (ubuntu-latest)` | `161446155059` | `161472717877` | `success` |
| `host-spawn (macos-latest)` | `161446155056` | `161472717883` | `success` |
| `host-spawn (windows-latest)` | `161446154925` | `161472717950` | `success` |
| `landing reference` | `161446154881` | `161472717942` (`#218`) | `success` |
| `typescript-client` | `161446154857` | `161472717915` | `success` |
| `windows-realm-publication` | `161446154601` | `161472717967` | `success` |
| `unit (ubuntu-latest)` | `161446155026` | `161466348600` | `failure` (0 regressions; 460 preexisting; see §2) |
| `unit (macos-latest)` | `161446155127` (runner hung) | `161466349104` (28m16s) | `failure` (0 regressions; +1 fixed; see §2) |
| `sandbox-process-control` | `161446154884` | `161466348908` | `failure` (0 regressions; 471 preexisting; see §2) |
| `portability-lifecycle (ubuntu-latest)` | `161446155038` | `161466348963` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `161446155133` | `161466349071` | `failure` (0 regressions; 8 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py --fail-on-no-baseline`)

- **Baseline:** `release/19/main` push CI run `52204191616` (`bf11b7d7d04c2e9719ef2b9c6cdda15c4a84a937`)
- **Candidate:** `721befe0cd9d615ef454c19c1af44d7db6c09fe5` (and `#216` `854c6f00ed` verified identical on all 4 completed jobs)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job (`721befe0cd`) | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `unit (ubuntu-latest)` | `161433948771` | `161466348600` | 11,570 → 11,574 | **0** | **0** | 460 | 0 | 1 (`no-snapshot` C11) |
| `unit (macos-latest)` | `161433948367` | `161466349104` | 11,309 → 11,313 | **0** | **0** | 464 | **1** | 1 (`no-snapshot` C11) |
| `sandbox-process-control` | `161433948876` | `161466348908` | 11,382 → 11,386 | **0** | **0** | 471 | 0 | 1 (`no-snapshot` C11) |
| `portability-lifecycle (ubuntu-latest)` | `161433948732` | `161466348963` | 643 → 643 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `161433948783` | `161466349071` | 630 → 630 | **0** | **0** | 8 | 0 | **0** |
