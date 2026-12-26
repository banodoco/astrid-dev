# Release 19 landing baseline diff — `banodoco/astrid-agent#1021` (Plan 17 Step 2)

- **PR:** [banodoco/astrid-agent#1021](https://github.com/banodoco/astrid-agent/pull/1021) (`release/19/plan-17` → `release/19/main`, head `6d3d923faf5c4277b386cd6e0b807df7585aa74c`, 32 commits, `+2641 / -56` across 23 files)
- **Plan:** [Plan 17 (`17-vibecomfy-extensibility`)](../../../plans/17-vibecomfy-extensibility/tasks.md) (all blocking and fixable review findings `R1.1`–`R1.9` merged `[x]`, `R1.10` explicitly carried to Plan 34, `17/R` closed `[x]` via [astrid-dev#5880](https://github.com/banodoco/astrid-dev/pull/5880))
- **Base (`release/19/main`):** `a99eea95f7c278f3f93212e5c84d1b0fbb005624` (`ahead_by=32`, `behind_by=0`, `MERGEABLE`)
- **Tool:** `python3 env/baseline-diff.py` on full GitHub Actions job logs (24 Dec 2026 08:10Z, `release-19-lead@i-0b14f04d43a20cdaf`)
- **Verdict:** **CERTIFIED CLEAN FOR MERGE** (**merge commit**, never squash, into `release/19/main` so all Plan 17 commits and the combined-tip `runtime.lock.json` refresh remain in `release/19/main` ancestry).

## 1. Workflow gates

| Gate | Run / Job | Conclusion |
| --- | --- | --- |
| `Focused proof` (`proof`) | `51518593454` / `159216750815` | `success` |
| `Execution size` (`execution-size`) | `51522034687` / `159227882755` | `success` |
| `CI` — `fast checks` | `51522034759` / `159227884639` | `success` |
| `CI` — `boundary` | `51522034759` / `159227884355` | `success` |
| `CI` — `engine deps` | `51522034759` / `159227884797` | `success` |
| `CI` — `landing reference` | `51522034759` / `159227884853` | `success` |
| `Chat service` (`chat`) | `51522034724` / `159227883168` | `success` |
| `Windows runtime retention` | `51522034695` / `159227883302` | `success` |
| `Windows fresh user install guard` (long paths on) | `51522034678` / `159227882917` | `success` |
| `Windows fresh user install guard` (long paths off) | `51522034678` / `159227883464` | `success` |
| `Windows task host journey` (`powershell.exe`) | `51522034717` / `159227883039` | `success` |
| `Windows task host journey` (`pwsh.exe`) | `51522034717` / `159227883384` | `success` |
| `CI` — `unit shard 1 / 8 (ubuntu-latest)` | `51522034759` / `159227884825` | `failure` — **0 regressions, 0 no-baseline** (see §2) |

## 2. By-test-id baseline comparison

- **Baseline:** `release/19/main` push CI run `51461768104` (`a99eea95f7c278f3f93212e5c84d1b0fbb005624`, all 8 shards: jobs `159028641285`, `159028641014`, `159028641342`, `159028641067`, `159028641365`, `159028641350`, `159028641128`, `159028641202`; 38,999 tests)
- **Candidate:** PR `#1021` `unit shard 1 / 8 (ubuntu-latest)` run `51522034759` / job `159227884825` (4,879 tests)
- **Exit code:** `0`

| Bucket | Count |
| --- | ---: |
| `regression` | **0** |
| `no-baseline` | **0** |
| `preexisting` | 129 |
| `fixed` | 0 |
| `missing` (shards 2–8 not run on PR event) | 33,284 |

All 129 failing test IDs in `unit shard 1 / 8` are preexisting failures on `release/19/main@a99eea95f7`. All 12 non-unit PR workflow gates passed cleanly.

## 3. Lock refresh & inherited red repair route

- **Lock refresh:** `runtime.lock.json` and `astrid/resources/runtime.lock.json` advance `source_commit` to `astrid-runtime:release/19/main@b9cf378a0b` (artifact-neutral; `producer_version` unchanged), explicitly authorized by Lead RULING [#5140/8003768726](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8003768726) §1 Step 2.
- **Inherited red on `release/19/main`:** Retiring the preexisting failing unit shards on `release/19/main` belongs to Plan 91 (`agent-green` lane, [#4418](https://github.com/banodoco/astrid-dev/issues/4418)), not a `#1021`-scoped repair (`run-a-lead-check-in.md`: inherited red never blocks a clean-delta landing).

Certified clean for **merge commit** (not squash) into `release/19/main`, unblocking `plan complete 17` (`#4074`), `timeline-integration` combined lock sync (`#4076`), and `portable-generation` (`#4080`).
