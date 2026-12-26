# Baseline diff — `banodoco/astrid-agent#1072` (Plan 54 rolling draft, HELD)

## Update 2026-12-26T03:12Z (`103af57bb0` — 2 remaining regressions + VibeComfy pin refresh required)

- **PR:** [banodoco/astrid-agent#1072](https://github.com/banodoco/astrid-agent/pull/1072) (`release/19/plan-54` @ `103af57bb0575e798de861817bc0ab1f85c7a620` → `release/19/main`)
- **Base (`release/19/main`):** `77914729e7762f76ee2929d4ba9846fef0d3dd53` (all-8-shard `push` CI run [`51869127227`](https://github.com/banodoco/astrid-agent/actions/runs/51869127227), 39,192 tests)
- **Candidate:** PR `#1072` `CI` run [`51878134838`](https://github.com/banodoco/astrid-agent/actions/runs/51878134838) (`unit shard 1 / 8 (ubuntu-latest)` job `160390878544`, 4,930 tests)
- **Non-unit gates:** `fast checks`, `boundary`, `engine deps`, `landing reference`, `execution-size`, `chat`, `windows-runtime-retention`, and all 4 Windows install/journey jobs **PASS**.
- **Tool:** `python3 env/baseline-diff.py --baseline r19-main-77914729=<8 shard logs of run 51869127227> --candidate <job 160390878544 of run 51878134838> --allow-base-mismatch`
- **Verdict:** **HOLD** — all 10 prior `500b8179d4` blocking IDs cleared (and 1 preexisting ID fixed), leaving **2 remaining RunPod log regressions** plus a **stale VibeComfy pin** (`1f06e206ce4d` is 9 commits behind landed `VibeComfy:release/19/main@96b8280c44cb`).

### Summary counts (`103af57bb0`)

| Side | Tests run |
| --- | ---: |
| `r19-main-77914729` (all 8 unit shards, push run `51869127227`) | 39,192 |
| `candidate` (`#1072@103af57bb0`, PR run `51878134838` job `160390878544`) | 4,930 |

| Bucket | Count |
| --- | ---: |
| `regression` | **2** |
| `no-baseline` | **0** |
| `preexisting` | 132 |
| `fixed` | **1** |
| `missing` (shards 2–8 not run on PR event) | 33,454 |

### Remaining blocking IDs (`regression`, 2)

1. `tests/packs/runpod/test_job_logs_fetch.py::test_fetches_declared_logs_and_reports_local_paths[True]` — `FileNotFoundError` at `astrid/packs/runpod/machine.py:1565` (`_read_return_archive` calls `ops.get(f"{run.remote_root}/{RETURN_ARCHIVE_NAME}", archive)` when `return.tar` is absent on `far=True`).
2. `tests/packs/runpod/test_job_logs_script.py::test_generation_script_finishes_logs_once_on_early_and_generation_failures` — `ValueError: substring not found` at `tests/packs/runpod/test_job_logs_script.py:89` (`command.index("finish_logs\n", command.index("rc=$?"))`).

### Pin gate (must land as a dedicated pin commit before `--no-ff`)

- `#1072@103af57bb0` pins `vibecomfy` in `astrid/packs/runpod/pins.json` and `astrid/packs/vibecomfy/pins.json` to `1f06e206ce4d638ed0a8134c12eb54d5c142872d`, which is **9 commits behind** landed `VibeComfy:release/19/main@96b8280c44cb3252517326ee9dedd07c6b1a9be4` (missing `PK-11`, `F53`, `release/18/plan-142`, and `VibeComfy#251`). Re-pin to `96b8280c44cb3252517326ee9dedd07c6b1a9be4` with matching recipe `pins.sha256` in one dedicated commit (`scripts/ci/freshness.py` exit 0).

---

## Prior baseline diff — 2026-12-25T18:40Z (`500b8179d4`, superseded by `103af57bb0`)

- **Tool:** `python3 env/baseline-diff.py --baseline r19-main-9efac360=<8 shard logs of run 51810181653> --candidate <job 160197842081 of run 51817856943> --allow-base-mismatch`
- **Verdict:** **HOLD (`R19-GS-1072-HOLD-RUNPOD-REGRESSIONS`)** — **8 regressions** + **2 failing new `test_attestation.py` tests (`no-baseline`)**, all 10 subsequently cleared on `103af57bb0`.

## Note on comparison method

Single-shard `pull_request` runs cannot be compared 1:1 against a candidate shard when test counts shift across shards. All Release 19 unit baseline diffs must compare against all 8 shards of the newest `push` CI run on `release/19/main`.
