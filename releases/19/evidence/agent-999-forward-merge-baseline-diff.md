# Release 19 landing baseline diff — `banodoco/astrid-agent#999` (R18→R19 forward-merge `db6f9b3532`)

- **PR:** [banodoco/astrid-agent#999](https://github.com/banodoco/astrid-agent/pull/999) (`release/19/forward-merge-r18-db6f9b35` → `release/19/main`, head `92de85b0da7daa75c452de0609859ee2df1acd5f`, clean 0-conflict `--no-ff` merge of locked `release/18/main@db6f9b3532` onto `release/19/main@cd19cfe554`; supersedes stale `#865`/`#866`)
- **Authority / Tracking:** [Release 19 Lead board #5140](https://github.com/banodoco/astrid-dev/issues/5140) (R18→R19 one-way forward-merge; Lead `19:30Z` slip guard `#5140/8003768726`)
- **Base (`release/19/main`):** `cd19cfe554`
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (23 Dec 2026 22:06Z, `release-19-lead@i-0113ed7359b1696b0`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (**merge commit**, never squash, into `release/19/main` so `release/18/main@db6f9b3532` remains in `release/19/main` ancestry).

## 1. Workflow gates

| Gate | Run / Job | Conclusion |
| --- | --- | --- |
| `fast checks` | `51421331920` / `158890443965` | `success` |
| `boundary` | `51421331920` / `158890444010` | `success` |
| `engine deps` | `51421331920` / `158890443419` | `success` |
| `landing reference` | `51421331920` / `158890443946` | `success` |
| `chat` | `51421332784` / `158890445666` | `success` |
| `execution-size` | `51421331965` / `158890443383` | `success` |
| `windows-runtime-retention` | `51421331767` / `158890442956` | `success` |
| `Windows task host journey (powershell.exe)` | `51421331908` / `158890443892` | `success` |
| `Windows task host journey (pwsh.exe)` | `51421331908` / `158890443063` | `success` |
| `Fresh Windows install (long paths on, long user name, TLS, private DACL)` | `51421331893` / `158890443839` | `success` |
| `Fresh Windows install (long paths off, long user name, TLS, private DACL)` | `51421331893` / `158890443595` | `failure` — **known pre-existing runner flake (`AT15` / `LS-17`)**, see §3 |
| `unit shard 1 / 8 (ubuntu-latest)` | `51421331920` / `158890443893` | `failure` — **0 regressions, 5 fixed** (see §2) |

## 2. By-test-id baseline comparison

- **Baseline:** `release/19/main` push CI run `51240514619` (`cd19cfe554`, all 8 shards: jobs `158275560332`, `158275560205`, `158275560073`, `158275560342`, `158275560298`, `158275560462`, `158275560478`, `158275560147`; 38,143 tests)
- **Candidate:** PR `#999` `unit shard 1 / 8 (ubuntu-latest)` job `158890443893` (4,870 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 115 |
| `fixed` | **5** |
| `missing` (shards 2–8 not run on PR event) | 32,492 |

Five test IDs moved from failing on `release/19/main@cd19cfe554` to passing on `#999`:

- `tests/core/execution/test_per_call_custody.py::test_a_cancellation_read_never_marks_a_paid_transport`
- `tests/core/execution/test_per_call_custody.py::test_a_paid_submission_requires_the_hosts_boundary`
- `tests/core/generation/test_engine_release.py::test_archive_digest_tamper_refused_before_extraction`
- `tests/core/generation/test_engine_release.py::test_provenance_must_bind_all_product_wheels`
- `tests/stage1/test_capability_parity_gate_luna.py::test_stage1_capability_parity_is_explicit_and_family_proven`

## 3. Disposition of `Fresh Windows install (long paths off)` (`job/158890443595`)

`job/158890443595` failed in `scripts/ci_windows_install_guard.py smoke` (`generate defaults --json`, exit 2) with:

```text
"lifecycle_code": "pack_host_bootstrap_failed",
"message": "host native process metadata unavailable; field=registered_host"
```

This is the exact pre-existing Windows CI runner flake recorded in `plans/39-green-mains/evidence/release-14-record/tasks.md` (`AT15`) and `plans/55-local-speed/tasks.md` (`LS-17`, instrumentation already landed on `release/19/plan-55` via `astrid-agent#920`). On the same PR `#999`, `Fresh Windows install (long paths on)` (`158890443839`), both `Windows task host journey` jobs (`158890443892`, `158890443063`), and `windows-runtime-retention` (`158890442956`) all passed, and `release/18/main@db6f9b3532` passed `windows-native-and-installer` in `ci.yml` (`51439994240`). Not a regression.

Certified clean for **merge commit** (not squash) into `release/19/main`, triggering Plan 17 Step 2 and unblocking `151/OH3-1` and `Plan 147`.
