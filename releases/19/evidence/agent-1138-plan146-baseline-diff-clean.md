# Release 19 Plan 146 landing baseline diff — `banodoco/astrid-agent#1138` (CERTIFIED CLEAN & MERGED)

- **PR:** [banodoco/astrid-agent#1138](https://github.com/banodoco/astrid-agent/pull/1138) (`release/19/plan-146` → `release/19/main`)
- **Scope:** Plan 146 Deployment Pin Registry & dogfood gate landing after `R19-GS-146-VIBECOMFY-PRECONDITIONS-FIX` (`VibeComfy#259` `5a6885d49600372ea7ab85d640f05a32b50e7f8f` landed on `VibeComfy:release/19/main`, dedicated `scripts/vibecomfy_pin.py` commit updating `astrid/packs/{runpod,vibecomfy}/pins.json` & recipes).
- **Base (`release/19/main`):** `cc2f9729a0571f1cee3fce99fbfb5e2e03323436` (8-shard baseline run `52172187543`); merged onto `fa30c52aa91a3456e69a456ca5b0ee719b46c0f1` (zero file overlap)
- **Candidate (`release/19/plan-146`):** `b5f3b633a33b80660dad0877ccf246994417214d`
- **Merged:** `9d44f3f966510bc28e8a208890cc88f17e39d05b` (`--no-ff`, `2026-12-28T03:33:49Z`, under Owner DECISION [#5140#issuecomment-8137837700](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8137837700))
- **Tool:** `python3 env/baseline-diff.py --fail-on-no-baseline` on full GitHub Actions job logs (28 Dec 2026 02:44Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED 0-REGRESSION CLEAN & MERGED** (`--no-ff` onto `release/19/main`) after re-verifying exact Agent head `b5f3b633a33b80660dad0877ccf246994417214d` and VibeComfy pin SHA `5a6885d49600372ea7ab85d640f05a32b50e7f8f` in both `pins.json` files. Supersedes prior [HOLD diff](agent-1138-plan146-baseline-diff-hold.md).

## 1. PR #1138 workflow gates (`b5f3b633a3`, run `52198646609` and sibling workflows)

| Workflow / Job | Job ID | Conclusion |
| --- | --- | --- |
| `fast checks` | `161415228413` | `success` |
| `boundary` | `161415228665` | `success` |
| `engine deps` | `161415228697` | `success` |
| `landing reference` | `161415228701` | `success` |
| `execution-size` | `161415048029` | `success` |
| `chat` | `161415048282` | `success` |
| `Fresh Windows install (long paths off)` | `161415174285` | `success` |
| `Fresh Windows install (long paths on)` | `161415174506` | `success` |
| `Windows task host journey (powershell.exe)` | `161415275499` | `success` |
| `Windows task host journey (pwsh.exe)` | `161415275092` | `success` |
| `unit shard 1 / 8 (ubuntu-latest)` | `161415228717` | `failure` (0 regressions; 110 preexisting; see §2) |

## 2. By-test-id baseline comparison (`env/baseline-diff.py --fail-on-no-baseline`)

- **Baseline:** `release/19/main` push CI run `52172187543` (`cc2f9729a0571f1cee3fce99fbfb5e2e03323436`, all 8 shards — 39,578 tests)
- **Candidate:** PR `#1138` CI run `52198646609` (`161415228717`, head `b5f3b633a33b80660dad0877ccf246994417214d` — 4,963 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 110 |
| `fixed` | 0 |
| `missing` (other 7 shards) | 33,825 |
