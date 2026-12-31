# Release 19 agent CI ceiling — `release/19/main` at `ffe5dcab4`

[Evidence](../README.md) · [Tasks](../../tasks.md) · [Lane brief](../../../../releases/18/briefs/agent-green.md)

Sealed 31 December 2026 by a read-only measurement worker of the agent-green lane under
`R19-AG-RESEAL-R19-CEILING`. The historical [release-18-f7efe996 ceiling](../release-18-f7efe996/agent-ceiling.tsv)
is kept untouched.

## The base

astrid-agent `release/19/main` at `ffe5dcab4058388848b3b6169434a2758b4d0d2c`. Both runs were `push`
(`Merge pull request #1152 from banodoco/release/19/plan-125`) and completed.

| Workflow | Run | Conclusion | Read |
| --- | --- | --- | --- |
| CI | [52984577597](https://github.com/banodoco/astrid-agent/actions/runs/52984577597) | failure | 32 `unit shard N / 32` shards + `darwin native` |
| Lanes | [52984577634](https://github.com/banodoco/astrid-agent/actions/runs/52984577634) | failure | `integration shard 1..4 / 4` + `opt-in` |
| Chat service | [52984577756](https://github.com/banodoco/astrid-agent/actions/runs/52984577756) | success | ignored (green) |

## Method

Every failed job of the two runs was downloaded whole from the Actions API. Ids were read exactly as
[`env/baseline-diff.py`](../../../../env/baseline-diff.py) reads them: the job run's `-rA` `short test summary info`
`FAILED ` / `ERROR ` rows (leading timestamp token and any `[gwN]` prefix stripped) plus the failing subtests, which
pytest counts in `failed` but gives no summary row and were read from their `SUBFAILED(...)` progress lines. A failed
subtest is keyed `<nodeid> SUBFAILED(<params>)`. Rows are deduplicated on (job family, id) and sorted by
(`job_family`, `id`), byte order.

Columns match the historical file — `job_family`, `id`, `kind` (`FAILED` / `ERROR` / `SUBFAILED`), `cluster`, `cause`,
`card`. `cluster`, `cause` and `card` are left blank: this sealing pass records only what is red on the fresh
`release/19/main` run; R19 re-clustering and re-carding are separate analyses. `env/baseline-diff.py` reads only the
first two columns.

## Rows — 1,765 (job family, id) pairs

| Job family | `FAILED` | `ERROR` | `SUBFAILED` | Total |
| --- | ---: | ---: | ---: | ---: |
| `unit` | 757 | 136 | 33 | 926 |
| `darwin native` | 16 | 0 | 0 | 16 |
| `integration` | 457 | 354 | 0 | 811 |
| `opt-in` | 12 | 0 | 0 | 12 |
| **All** | 1,242 | 490 | 33 | **1,765** |

No id fails in two jobs of one family, so the deduplicated row count equals the sum of the per-job red counts.

## Reconciliation — every job's ids equal its own pytest result line

No job is marked. (FAILED + SUBFAILED, then ERROR.)

| Job | result line | ids read |
| --- | --- | --- |
| `darwin native` | 16 failed | 16, 0 |
| `unit shard 1 / 32` | 18 failed, 8 errors | 18, 8 |
| `unit shard 2 / 32` | 24 failed, 3 errors | 24, 3 |
| `unit shard 3 / 32` | 23 failed, 4 errors | 23, 4 |
| `unit shard 4 / 32` | 27 failed, 4 errors | 27, 4 |
| `unit shard 5 / 32` | 18 failed, 4 errors | 18, 4 |
| `unit shard 6 / 32` | 23 failed, 2 errors | 23, 2 |
| `unit shard 7 / 32` | 24 failed, 5 errors | 24, 5 |
| `unit shard 8 / 32` | 19 failed, 5 errors | 19, 5 |
| `unit shard 9 / 32` | 15 failed, 3 errors | 15, 3 |
| `unit shard 10 / 32` | 41 failed (19 subtests), 4 errors | 22 + 19, 4 |
| `unit shard 11 / 32` | 25 failed, 3 errors | 25, 3 |
| `unit shard 12 / 32` | 22 failed, 5 errors | 22, 5 |
| `unit shard 13 / 32` | 25 failed, 5 errors | 25, 5 |
| `unit shard 14 / 32` | 21 failed, 4 errors | 21, 4 |
| `unit shard 15 / 32` | 24 failed, 2 errors | 24, 2 |
| `unit shard 16 / 32` | 25 failed, 5 errors | 25, 5 |
| `unit shard 17 / 32` | 25 failed (7 subtests), 4 errors | 18 + 7, 4 |
| `unit shard 18 / 32` | 30 failed, 6 errors | 30, 6 |
| `unit shard 19 / 32` | 21 failed, 4 errors | 21, 4 |
| `unit shard 20 / 32` | 30 failed, 3 errors | 30, 3 |
| `unit shard 21 / 32` | 20 failed, 6 errors | 20, 6 |
| `unit shard 22 / 32` | 22 failed, 6 errors | 22, 6 |
| `unit shard 23 / 32` | 25 failed, 4 errors | 25, 4 |
| `unit shard 24 / 32` | 29 failed, 5 errors | 29, 5 |
| `unit shard 25 / 32` | 30 failed (7 subtests), 7 errors | 23 + 7, 7 |
| `unit shard 26 / 32` | 26 failed, 5 errors | 26, 5 |
| `unit shard 27 / 32` | 22 failed, 5 errors | 22, 5 |
| `unit shard 28 / 32` | 31 failed, 3 errors | 31, 3 |
| `unit shard 29 / 32` | 14 failed, 3 errors | 14, 3 |
| `unit shard 30 / 32` | 36 failed, 3 errors | 36, 3 |
| `unit shard 31 / 32` | 32 failed, 1 error | 32, 1 |
| `unit shard 32 / 32` | 23 failed, 5 errors | 23, 5 |
| `integration shard 1 / 4` | 118 failed, 95 errors | 118, 95 |
| `integration shard 2 / 4` | 118 failed, 95 errors | 118, 95 |
| `integration shard 3 / 4` | 105 failed, 80 errors | 105, 80 |
| `integration shard 4 / 4` | 116 failed, 84 errors | 116, 84 |
| `opt-in` | 12 failed | 12, 0 |
