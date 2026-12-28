# Release 19 published-R18 forward-merge baseline diff — `banodoco/astrid-agent#1140`

- **PR:** [banodoco/astrid-agent#1140](https://github.com/banodoco/astrid-agent/pull/1140) (`release/19/forward-merge-r18-published` → `release/19/main`)
- **Scope:** Forward-merge published Release 18 (`0.1.2`) `main@2f46c6bb8d357d283bc7e41340f4efec865c4f9f` into `release/19/main` (`fixes-orchestrator` conflict resolution across 5 files; 7 files changed total: `.github/workflows/cr9-joined-editor-proof.yml`, `generic_host.py`, `task_scope.py`, `host_bootstrap.py`, `test_task_scope.py`, `test_darwin_custody_peer.py`, `test_darwin_foreground_task_pair.py`; 0 pin/lock downgrades — `runtime.lock.json` and `astrid/resources/runtime.lock.json` retained at R19 `603972c9`).
- **Base (`release/19/main`):** `cc2f9729a0571f1cee3fce99fbfb5e2e03323436`
- **Candidate (`release/19/forward-merge-r18-published`):** `690b71c4e3c5b269eaeb67fc7ed0660c0371e12a`
- **Merged:** `fa30c52aa91a3456e69a456ca5b0ee719b46c0f1` (`--no-ff`, `2026-12-28T02:20:25Z`, tree `787a252bfabd482f395da66190a5f41bb41d9919`)
- **Tool:** `python3 -I env/baseline-diff.py` on full GitHub Actions job logs (28 Dec 2026 02:18Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`). **0 regressions, 0 no-baseline** against all 8 shards of `release/19/main@cc2f9729a0` (`52172187543`, 39,578 tests; exact base match, `EXIT=0`); all 10 non-unit CI/Windows/execution-size gates green; `landing reference` (`161415094467`) failed solely on `#4423` vs `banodoco/astrid-dev#4423` formatting (non-blocking, waived by Lead). Completes **4/4** R18-published (`0.1.2`) forward-merges into `release/19/main`.

## 1. PR #1140 workflow gates (`690b71c4e3`, runs `52198660817`–`52198660867`)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `fast checks` | `161415094723` | `success` |
| `boundary` | `161415094783` | `success` |
| `engine deps` | `161415094956` | `success` |
| `execution-size` | `161415094153` | `success` |
| `chat` | `161415094458` | `success` |
| `windows-runtime-retention` | `161415094396` | `success` |
| `Fresh Windows install (long paths off)` | `161415094601` | `success` |
| `Fresh Windows install (long paths on)` | `161415094289` | `success` |
| `Windows task host journey (powershell.exe)` | `161415094308` | `success` |
| `Windows task host journey (pwsh.exe)` | `161415094600` | `success` |
| `landing reference` | `161415094467` | `failure` (`#4423` prefix formatting only; waived by Lead) |
| `unit shard 1 / 8 (ubuntu-latest)` | `161415094896` | `failure` (0 regressions; 90 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py`)

- **Baseline:** `release/19/main` push CI run `52172187543` (`cc2f9729a0571f1cee3fce99fbfb5e2e03323436`, all 8 shards: `161329646154`, `161329646139`, `161329646156`, `161329646124`, `161329646081`, `161329645987`, `161329646215`, `161329646224` — 39,578 tests)
- **Candidate:** PR `#1140` CI run `52198660822` (`161415094896`, tested merge `56118f5` of `690b71c4e3` into `cc2f9729a0` — 4,949 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 90 |
| `fixed` | 0 |
| `missing` (other 7 shards) | 33,817 |
