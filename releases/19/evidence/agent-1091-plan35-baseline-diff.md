# Release 19 landing baseline diff — `banodoco/astrid-agent#1091` & `banodoco/astrid-runtime#192` (Plan 35 Steps 2–3)

- **Agent PR (Step 2):** [banodoco/astrid-agent#1091](https://github.com/banodoco/astrid-agent/pull/1091) (`release/19/plan-35` → `release/19/main`, head `ede9552b968606c59d09c655df53e147a1726d4a`, `+381 / -69` across 14 files; `runtime.lock.json` `source_commit` `603972c9bdbd4001eb8cab32b4352b83fd481e0a` verified strictly ancestral to `astrid-runtime:release/19/main@fb305cc04a`)
- **Agent merged:** `150244a1b23f9c308e6b3b3a415a95cebbe6602d` (`--no-ff`, `tree_equal=yes`, 27 Dec 2026 `00:13:18Z`)
- **Runtime PR (Step 3):** [banodoco/astrid-runtime#192](https://github.com/banodoco/astrid-runtime/pull/192) (`release/19/plan-35` → `release/19/main`, head `d2fa98197dcc88773023bbb91d0d0f444a97bccc`, 1 file `+1 / -1`: `tests/astrid-agent.pin` → `ede9552b968606c59d09c655df53e147a1726d4a`, strictly ancestral & tree-identical to `150244a1b2`)
- **Runtime merged:** `ed90b107f197e0e9757413ea7167524d1b852e4e` (`--no-ff`, `tree_equal=yes`, 27 Dec 2026 `00:14:31Z`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (27 Dec 2026 `00:09Z`, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **BOTH CERTIFIED CLEAN & MERGED** (`--no-ff` onto `release/19/main`). Retires the `astrid-runtime#192` hold on Plan 55 `55/LS-7`; `banodoco/astrid-runtime:release/19/plan-55` cut at `ed90b107f197e0e9757413ea7167524d1b852e4e`.

## 1. Agent `#1091` workflow gates (`ede9552b96`)

| Gate | Run / Job | Conclusion |
| --- | --- | --- |
| `CI` — `fast checks` | `52012001515` / `160816496691` | `success` |
| `CI` — `boundary` | `52012001515` / `160816497084` | `success` |
| `CI` — `landing reference` | `52012001515` / `160816496984` | `success` |
| `CI` — `engine deps` | `52012001515` / `160816497015` | `success` |
| `Execution size` (`execution-size`) | `52012001495` / `160816320896` | `success` |
| `Windows runtime retention` | `52012001524` / `160816321091` | `success` |
| `Chat service` (`chat`) | `52012001533` / `160816321692` | `success` |
| `Windows task host journey` (`powershell.exe`) | `52012001582` / `160816321488` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `52012001582` / `160816321826` | `success` |
| `Windows fresh user install guard` (long paths off) | `52012001576` / `160816321454` | `success` |
| `Windows fresh user install guard` (long paths on) | `52012001576` / `160816321801` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `52012001515` / `160816496985` | `failure` — **0 regressions, 0 no-baseline** (see §2) |

## 2. Agent `#1091` by-test-id baseline comparison

- **Candidate:** PR `#1091` `unit shard 1 / 8 (ubuntu-latest)` job `160816496985` (run [`52012001515`](https://github.com/banodoco/astrid-agent/actions/runs/52012001515), 4,927 tests).
- **Exact matching 8-shard baseline `r19-main-d459c13cbc`:** `release/19/main@d459c13cbc` push CI run [`51920339293`](https://github.com/banodoco/astrid-agent/actions/runs/51920339293) (jobs `160525853368`, `160525853400`, `160525853265`, `160525853255`, `160525853439`, `160525853392`, `160525853566`, `160525853542`, 39,464 tests, `EXIT=0`):

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 129 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,674 |

## 3. Runtime `#192` certification carried forward on exact tree (`ed90b107f1`)

- Certified by `env/baseline-diff.py` on run [`52012046616`](https://github.com/banodoco/astrid-runtime/actions/runs/52012046616) (`d2fa98197d`) vs `release/19/main@fb305cc04a` (`51989906086`), recorded in `#4423/8106043066`: **0 regressions, 0 no-baseline, 0 missing** across all 5 failing job families (`portability-lifecycle` macOS 8 / ubuntu 7 preexisting; `sandbox-process-control` 471 preexisting; `unit` macOS 464 / ubuntu 460 preexisting), `host-spawn` 3/3 (`ubuntu`, `macos`, `windows`) GREEN, and all 5 remaining PR gates GREEN.
- `--no-ff` merge onto `fb305cc04a` produced `ed90b107f197e0e9757413ea7167524d1b852e4e` with `tree_equal=yes` to `d2fa98197d` (1 file changed: `tests/astrid-agent.pin`).
