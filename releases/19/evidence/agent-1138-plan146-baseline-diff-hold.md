# Release 19 landing baseline diff (HOLD) — `banodoco/astrid-agent#1138` (Plan 146)

- **PR:** [banodoco/astrid-agent#1138](https://github.com/banodoco/astrid-agent/pull/1138) (`release/19/plan-146` → `release/19/main`, head `e73699fe43e1e82b79dbde9e5f5e93696be764cd`)
- **Base (`release/19/main`):** `cc2f9729a0571f1cee3fce99fbfb5e2e03323436` (all 8 unit shards of CI run [`52172187543`](https://github.com/banodoco/astrid-agent/actions/runs/52172187543))
- **Candidate run:** [`52175949712`](https://github.com/banodoco/astrid-agent/actions/runs/52175949712), `unit shard 1 / 8 (ubuntu-latest)` job [`161341892040`](https://github.com/banodoco/astrid-agent/actions/runs/52175949712/job/161341892040) (completed `2026-12-27T23:13:39Z`)
- **Tool:** `python3 env/baseline-diff.py --baseline r19-main-52172187543=<8 shard logs> --candidate <shard1-161341892040.log>` (`release-19-lead@i-0b14f04d43a20cdaf`, 27 Dec 2026 `23:17Z`)
- **Verdict:** **HOLD — 1 genuine candidate-introduced regression.** Rework routed to `generation-speed-orchestrator` ([`#5142/8132975291`](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-8132975291)).

## By-test-id summary (`env/baseline-diff.py`)

| Side | Tests run |
| --- | ---: |
| `r19-main-52172187543` (`cc2f9729a0`, 8 shards) | 39,578 |
| `candidate` (`#1138` `e73699fe43`, shard 1/8 `161341892040`) | 4,963 |

| Bucket | Count |
| --- | ---: |
| **regression** | **1** |
| no-baseline | 0 |
| preexisting | 110 |
| fixed | 0 |

## Blocking regression

- **ID:** `tests/core/generation/test_owned_doctor_schema.py::test_owned_doctor_refuses_missing_changed_or_redirected_schema[missing_class]`
- **Assertion (`tests/core/generation/test_owned_doctor_schema.py:156`):**
  `AssertionError: assert 'workflow_validation_failed' == 'schema_reconciliation_failed'`
- **Root cause:** `#1138` pins VibeComfy to `e64bf21aed` (`VibeComfy#254`, Plan 146 `DP-3`), where generated `CORE_COMFY_CLASSES` now includes `EmptyLatentImage` (`nodes`, absent from the prior 80-entry hand-maintained set in `vibecomfy/node_packs/_install.py`). When `schema_server` omits `EmptyLatentImage` from `/object_info`, `doctor` now falls through to `workflow_validation_failed` instead of `schema_reconciliation_failed` — allowing the advisory static `CORE_COMFY_CLASSES` set to mask Plan 133 `M9`'s runtime sealed `/object_info` reconciliation authority.
- **Required rework:** Fix at source (never loosen `test_owned_doctor_schema.py`), re-prove `tests/core/generation/test_owned_doctor_schema.py` + Plan 146's 221-test suite green, push to `#1138`, and return for Lead `env/baseline-diff.py` certification.
