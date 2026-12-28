# Release 19 Plan 142 Runtime join baseline diff — `banodoco/astrid-runtime#219`

- **PR:** [banodoco/astrid-runtime#219](https://github.com/banodoco/astrid-runtime/pull/219) (`release/19/plan-142` → `release/19/main`)
- **Scope:** Plan 142 Runtime join (`R1.3b`, `R1.5b`, `PK-9-runtime`) — 4 files (`astrid_runtime/update.py` +206/-1, `runtime_protocol/door.py` +24/-2, `runtime_protocol/server.py` +45/-3, `tests/test_pack_management.py` +395/0); **0 pin/lock diffs**.
- **Base (`release/19/main`):** `7bc42ec217d418ed53341909b9172c4e6f201110` (baseline run `52218339421`)
- **Candidate (`release/19/plan-142`):** `3159d4317f41e6cea9ddcdb811e81fd2e54ec07d` (PR run `52364481006`)
- **Merged:** `--no-ff` onto `release/19/main` at `2026-12-28T19:54:59Z` as **`0ba56ac989dba31c8d731a980f5e59f0e87708be`**
- **Tool:** `python3 env/baseline-diff.py --strict` on full GitHub Actions job logs (28 Dec 2026 19:52Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families (+44 new passing tests in `tests/test_pack_management.py` across `sandbox-process-control`, `unit (ubuntu-latest)` and `unit (macos-latest)`), plus **8/8 green PR workflow gates**. Unblocks `timeline-integration` (`#4076`) final R19 trio repin (`astrid-runtime@0ba56ac989` → `astrid-agent` → `astrid-app`) and `steerable-motion` (`#4869`) `142/R1.12` (after `142/R1.9a` closes).

## 1. PR workflow gates (`#219` run `52364481006` on `3159d4317f`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `boundary` | `161964546831` | `success` |
| `darwin-native` | `161964546628` | `success` |
| `host-spawn (ubuntu-latest)` | `161964546796` | `success` |
| `host-spawn (macos-latest)` | `161964546773` | `success` |
| `host-spawn (windows-latest)` | `161964546629` | `success` |
| `landing reference` | `161964546714` | `success` |
| `typescript-client` | `161964546781` | `success` |
| `windows-realm-publication` | `161964546122` | `success` |
| `portability-lifecycle (ubuntu-latest)` | `161964546472` | `failure` (0 regressions; 7 preexisting; see §2) |
| `portability-lifecycle (macos-latest)` | `161964546670` | `failure` (0 regressions; 8 preexisting; see §2) |
| `sandbox-process-control` | `161964546523` | `failure` (0 regressions; 471 preexisting; see §2) |
| `unit (ubuntu-latest)` | `161964546807` | `failure` (0 regressions; 460 preexisting; see §2) |
| `unit (macos-latest)` | `161964546997` | `failure` (0 regressions; 464 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py --strict`)

- **Baseline:** `release/19/main` push CI run `52218339421` (`7bc42ec217d418ed53341909b9172c4e6f201110`)
- **Candidate:** `3159d4317f41e6cea9ddcdb811e81fd2e54ec07d` (run `52364481006`)
- **Exit code:** `0` on all 5 jobs

| Job | Baseline job | Candidate job | Tests (base → head) | `regression` | `no-baseline` | `preexisting` | `fixed` | `missing` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `portability-lifecycle (ubuntu-latest)` | `161478125921` | `161964546472` | 643 → 643 | **0** | **0** | 7 | 0 | **0** |
| `portability-lifecycle (macos-latest)` | `161478125860` | `161964546670` | 630 → 630 | **0** | **0** | 8 | 0 | **0** |
| `sandbox-process-control` | `161478125880` | `161964546523` | 11,386 → 11,430 | **0** | **0** | 471 | 0 | **0** |
| `unit (ubuntu-latest)` | `161478125871` | `161964546807` | 11,574 → 11,618 | **0** | **0** | 460 | 0 | **0** |
| `unit (macos-latest)` | `161478125911` | `161964546997` | 11,313 → 11,357 | **0** | **0** | 464 | 0 | **0** |
