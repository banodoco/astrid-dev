# Release 18 — `env/baseline-diff.py` bucket evidence

Per-test-family bucket output of `env/baseline-diff.py --allow-base-mismatch --out`, sorting each R18 CI
candidate against the **R17 served cut**. Every `regression.txt` / `no-baseline.txt` / `preexisting.txt` /
`fixed.txt` / `missing.txt` / `summary.md` set below was written **directly by the tool** (exit 0 or 1; never
exit 2). One id per line; empty buckets are still written as 0-byte files (the tool always emits all five).

- **Measurement (UTC):** `2026-12-23T06:06Z` (first pass) → **`2026-12-23T07:43Z`** (complete `507f4b21` push runs; see the `*-507f4b21*` dirs below) → **`2026-12-24T00:15Z`** (complete `db6f9b3532` push run `CI 51439994240`, all 8/8 Linux `unit shard 1..8 / 8` jobs; see the `linux-unit-db6f9b3532*` dirs below) → **`2026-12-24T02:10Z`** (`R340.1`/`R340.2` fold: all 8/8 `CI 51439994240` Linux `unit shard 1..8 / 8` jobs + `darwin native` + `windows native` + 6/6 `Lanes 51337783123` jobs diffed — `R340.1` waives the `unit_1` dynamic-extension test-isolation artifact as **Tier-B #38** (`banodoco/astrid-dev#5834`) → `0` unwaived / **Whole-Run `ACCEPT`**; `R340.2` `TF-4` = `"expected values not pinned"`)
- **Tool:** `/home/ec2-user/astrid/astrid-dev/env/baseline-diff.py` (branch `qual/r18-checks`, PR `#5728`)
- **Recipe:** `python3 env/baseline-diff.py --allow-base-mismatch --baseline r17=<R17 logs> --candidate <R18 logs> --out <family>`
- Mode: `--allow-base-mismatch` (R17 and R18 sit on different bases by construction); each `summary.md` keeps its `STALE BASE:` note.

## Headline (astrid-agent primary families only — see caveat)

| Bucket | Count |
|---|---:|
| regression | **55** |
| no-baseline | **6** |
| **true R18 regressions (reg + no-base)** | **61** |
| preexisting (inherited from R17) | **1,798** |
| fixed since R17 | **26** |
| missing | **21** |

Totals = `linux-unit` + `darwin-native` + `windows-native` + `lanes-integration` + `lanes-optin`.
The `*-507f4b21*` directories below are supplementary **complete `507f4b21` head** views and are NOT counted here.

## Family index

### astrid-agent — `banodoco/astrid-agent` @ `4e871001f7dcb85b46585ac760ce221a325459c3` (merged `#979` onto `507f4b21`)

R17 baseline: `banodoco/astrid-agent` @ `4bb39aa88ff51e25ed661cd4f963d134e6874b79`
— CI run `49877312845`, Lanes run `49877312888` (2026-12-16T18:52:58Z).

| Family dir | Candidate SHA | Candidate run (job id) | R17 run (job id) | reg | no-base | pre | fixed | missing |
|---|---|---|---|---:|---:|---:|---:|---:|
| `astrid-agent/linux-unit` | `815185992a889d7c63c351c024252041454dae82` ¹ | CI `51103156591` (shards 1–8: `157803477101`,`157803476708`,`157803476826`,`157803477188`,`157803476900`,`157803476363`,`157803476575`,`157803477150`) | CI `49877312845` (shards 1–8: `153703268220`,`153703267669`,`153703268061`,`153703267839`,`153703268058`,`153703268092`,`153703268076`,`153703267826`) | 39 | 2 | 947 | 18 | 20 |
| `astrid-agent/darwin-native` | `507f4b21…` ² | CI `51239782555` (job `158273138261`) | CI `49877312845` (job `153703267503`) | 1 | 0 | 14 | 1 | 0 |
| `astrid-agent/windows-native` | `507f4b21…` ² | CI `51239782555` (job `158273138249`) | CI `49877312845` (job `153703267778`) | 0 | 0 | 0 | 1 | 0 |
| `astrid-agent/lanes-integration` | `815185992a88…` ¹ | Lanes `51103156980` (shards 1–4: `157803477140`,`157803476676`,`157803477490`,`157803476574`) | Lanes `49877312888` (shards 1–4: `153703268221`,`153703268450`,`153703267851`,`153703268032`) | 15 | 4 | 825 | 6 | 1 |
| `astrid-agent/lanes-optin` | `507f4b21…` ² | Lanes `51239782702` (job `158273138255`) | Lanes `49877312888` (job `153703267781`) | 0 | 0 | 12 | 0 | 0 |
| `astrid-agent/linux-unit-507f4b21` ³ | `507f4b210e6b…` ² | CI `51239782555` (shards 1–8: `158273138442`,`158273138523`,`158273138370`,`158273138522`,`158273138616`,`158273138411`,`158273138510`,`158273138472`) | CI `49877312845` (shards 1–8) | 39 | 2 | 947 | 18 | 20 |
| `astrid-agent/linux-unit-507f4b21-vs-815185992` ³ | `507f4b210e6b…` ² vs `815185992a88…` ¹ | CI `51239782555` vs pre-#970 CI `51103156591` | — (head-vs-parent delta) | 2 | 0 | 986 | 2 | 0 |
| `astrid-agent/lanes-integration-507f4b21` ³ | `507f4b210e6b…` ² | Lanes `51239782702` (shards 1–4: `158273139094`,`158273139041`,`158273139034`,`158273139035`) | Lanes `49877312888` (shards 1–4) | 15 | 4 | 825 | 6 | 1 |
| `astrid-agent/pr979-cluster1-8e582d66` ⁴ | `8e582d66d4…` (PR `#979`) | Local `pytest -rA` (exact 11 Cluster 1 IDs) | Base `507f4b210e6b` local `pytest -rA` (11 IDs) | 0 | 0 | 0 | 11 | 0 |
| `astrid-agent/pr979-cluster4b-t9-974bbec83` ⁵ | `974bbec835…` (PR `#979`) | Local `pytest -rA` (exact Cluster 4b `t9` ID) | Base `507f4b210e6b` local `pytest -rA` (same ID) | 0 | 0 | 0 | 1 | 0 |
| `astrid-agent/pr979-windows-path-budget-3321614a8` ⁶ | `3321614a8d…` (PR `#979`) | Local `pytest -rA` (`tests/test_windows_path_budget.py`, 5 IDs) | Base `507f4b210e6b` local `pytest -rA` (5 IDs) | 0 | 0 | 0 | 1 | 0 |
| `astrid-agent/linux-unit-db6f9b3532` ⁸ | `db6f9b3532d1…` ⁹ | CI `51439994240` (shards 1–8: `158954553458`,`158954553437`,`158954553714`,`158954553390`,`158954553731`,`158954553519`,`158954553543`,`158954553414`) | CI `49877312845` (shards 1–8) | 19 | 2 | 947 | 18 | 20 |
| `astrid-agent/linux-unit-db6f9b3532-vs-507f4b21` ⁸ | `db6f9b3532d1…` ⁹ vs `507f4b210e6b…` ² | CI `51439994240` vs CI `51239782555` | — (head-vs-parent delta) | 3 | 0 | 965 | 23 | 0 |

¹ **`R315.1` reference baseline** `815185992a889d7c63c351c024252041454dae82` — the pre-#970 parent, complete (CI `51103156591` 8/8 shards, Lanes `51103156980` 4/4 shards). It is the `linux-unit` / `lanes-integration` basis of the **61-ID Tier split** and is deliberately left in place; the complete `507f4b21` head views (all 8 unit + 4 integration shards finished `07:36Z–07:43Z`) live in the `*-507f4b21*` dirs ³.
² **`507f4b21` head** `507f4b210e6b1c3053e0cedb5db49109ceebf310` — push CI `51239782555` / Lanes `51239782702`.
³ **Supplementary complete `507f4b21` views** (no shard is partial any more): `linux-unit-507f4b21` = `507f4b21` vs R17 (`39 / 2 / 947 / 18 / 20`); `lanes-integration-507f4b21` = `507f4b21` vs R17 (`15 / 4 / 825 / 6 / 1`); `linux-unit-507f4b21-vs-815185992` = `507f4b21` vs pre-#970 `815185992` (`2 / 0 / 986 / 2 / 0`, a clean **`+2 / −2`** swap: new deterministic `#970` pin-witness red `tests/test_windows_path_budget.py::test_installed_runtime_pinned_source_witness_fits_fresh_version_staging` + suspected single-shard flake `tests/core/generation/test_engine_custody.py::test_failed_launch_is_drained_and_same_supervisor_can_rerun[exit]`, clearing `test_render_export_task_adapter.py::test_registry_qualifying_discovery_refuses_corpus_change[state_appears]` and `test_provider_gate_review.py::test_started_create_late_result_retains_exact_custody[timeout]`). **Not** part of the headline 61/1,798/26/21.
The former `lanes-integration-507f4b21-partial` view (shards 1–2 only, `missing=743`) is superseded by `lanes-integration-507f4b21` and has been removed.

⁴ **PR `astrid-agent#979` Cluster 1 exact-ID verification (`2026-12-23T06:14Z`):** base `507f4b210e6b` failed 11/11 (`KeyError: 'dry_run'` at `astrid/sdk/generation.py:2091`, `30.35s`); candidate `8e582d66d4` passed 11/11 (`359.44s`, 0 failures, 0 new regressions).
⁵ **PR `astrid-agent#979` Cluster 4b `t9` exact-ID verification (`2026-12-23T07:39Z`, head `974bbec8350392af54123a9ce0e5964c21d2c253`):** base `507f4b210e6b` RED→RED (`IndexError: list index out of range` at `tests/packs/test_vibecomfy_ir_bridge.py:1320`); candidate `974bbec83` GREEN (`1 passed in 5.32s`) = `1 fixed / 0 reg / 0 no-base / 0 missing` (fix: `astrid/packs/vibecomfy/actions/run/run.py`, `+8/−3`).
⁶ **PR `astrid-agent#979` `R322.1` Option (i) + `R322.2` `RUNTIME_PIN` exact-ID verification (`2026-12-23T08:20Z`, head `3321614a8dabc6aa8ba1d4c74608acaaa4cc4652`):** `tests/test_windows_path_budget.py` base `507f4b21` `1 failed, 4 passed` → candidate `3321614a8` `5 passed` (`1 fixed / 0 reg / 0 no-base / 0 missing`); `astrid/core/subprocess_env.py` byte-identical (`sha256 48d35d3ebc0588096862ebb70ef9d25437afb45a3e76483878100ad100b8ee5a`) with `tests/core/test_subprocess_env.py` `8 passed`; new regression test `test_launch_context_own_pack_custody_is_projected_not_refused` PASSED (`test_remotion_runtime.py` `0 reg / 12 preexisting` vs base); on the 5 Tier-A Remotion `lanes_int` IDs, **all 5/5 now complete `launch_transaction`** (`2/5 PASSED` outright — `test_worker_validation_reports_changed_pack_root_without_other_values` & `test_selected_native_action_consumes_real_launch_validation` — while the other `3/5` fail solely on EC2's Node `v22.24.0` vs `remotion/package.json` pin `v20.19.4`).
⁷ **Merged `astrid-agent@4e871001f7dcb85b46585ac760ce221a325459c3` (`R323.1`, `08:56:38Z`, exact tree equality `2807486b9760d6d6a75d84395ff2c93b4e9dd248` with `#979@3321614a8`) early Node `v20.19.4` Remotion 5-ID check (`2026-12-23T09:13Z–09:21Z`, plain `npm ci --prefix remotion` exit 0, `ASTRID_RUNTIME_CHECKOUT=ee56b544`, run twice without & with Remotion browser):** `2/5 PASSED` (`test_worker_validation_reports_changed_pack_root_without_other_values`, `test_selected_native_action_consumes_real_launch_validation`), `1/5 DETERMINISTIC SUB-DEFECT` (`test_short_managed_contract_project_and_collection_elements_through_command_worker`, `setup 71.19s + call 33.95s`, `host_pack_admission.py:120` `HostError: film renderer owner 'project_<hex>' is not discovered`, reproduced twice, escalated to `#4341`), and `2/5` hit `pytest-timeout (>120.0s)` on 2-vCPU EC2 (`register_claim_execute_settle_and_cas` & `builtin_and_fade`, handed to 8-vCPU `r18-proof-1..4` Step B). Full 12-shard Step-B bucket dirs will be added on receipt (`<=09:45Z`).
⁸ **Complete `db6f9b3532` push run `CI 51439994240` (all 8/8 Linux `unit shard 1..8 / 8` jobs complete, diffed `2026-12-24T00:15Z`):** `linux-unit-db6f9b3532` = `db6f9b3532` vs R17 (`19 / 2 / 947 / 18 / 20`; `0` newly `missing` vs `missing-21.md`, `no-baseline` = both pre-waived Tier-B); `linux-unit-db6f9b3532-vs-507f4b21` = `db6f9b3532` vs `507f4b21` head (`3 / 0 / 965 / 23 / 0`; the 3 regressions are `test_one_engine.py` R330.1 Tier-B waived, `test_cli_writes_terminal_correlated_registration_failure_marker` preexisting-on-R17, and the **1 NEW UNWAIVED** `test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` test-isolation artifact — Condition (1) `unit 3/8` is CLEAN). All 8/8 shards `check_stepb_validity.py` = `VALID` (non-truncated, Node `v20.19.4`, `selection_ok=True`, `38,950` candidate tests vs `37,182` R17). **`R340.1` fold (`2026-12-24T02:10Z`):** that sole NEW UNWAIVED `unit_1` regression is **waived Tier-B #38** — a non-harm test-harness dynamic-extension class-identity shard-order artifact (`r17 unit_7` PASS → `507f4b21 unit_8` PASS → `db6f9b3532 unit_1` FAIL after `+6` tests in `#979`/`#987`; **0** commits in `507f4b21..db6f9b3532` touched `comfyui_engine.py`, `entries.py`, `_engine_for`, or `test_vibecomfy_production_engine.py`; `banodoco/astrid-dev#5834`) → **`0` unwaived / Whole-Run `ACCEPT`** for `astrid-agent@db6f9b3532d1` (`R340.1`, `releases/18/checks.md` §4.26). **Not** part of the headline 61/1,798/26/21.
⁹ **`db6f9b3532` head** `db6f9b3532d120a35468609df3f115cf074de4bb` — push CI `51439994240` on `astrid-agent:release/18/main` (Linux `unit` shards `158954553458`/`158954553437`/`158954553714`/`158954553390`/`158954553731`/`158954553519`/`158954553543`/`158954553414`; `darwin native` `158954553201` & `windows native` `158954552762` diffed in `checks.md` §4.24).
**SHARD PROVENANCE (815185992 vs 507f4b21):** the `R315.1` reference baseline is the **complete `815185992` run** (`linux-unit` 8/8 + `lanes-integration` 4/4), and the **complete `507f4b21` run** is now available for `linux-unit` (8/8 shards), `lanes-integration` (4/4 shards), `darwin-native`, `windows-native` and `lanes-optin`. The `507f4b21` unit and integration head views are committed as `linux-unit-507f4b21`, `lanes-integration-507f4b21` and `linux-unit-507f4b21-vs-815185992` ³; the superseded `lanes-integration-507f4b21-partial` directory has been deleted. The **complete `db6f9b3532` push run** (`CI 51439994240`, all 8/8 unit shards) is committed as `linux-unit-db6f9b3532` (vs R17) and `linux-unit-db6f9b3532-vs-507f4b21` (vs the `507f4b21` head) ⁸.

### Exact ID lists & `missing` root-cause inventory (`astrid-agent`)

- [`astrid-agent/missing-21.md`](astrid-agent/missing-21.md) — all 21 `missing` Agent test IDs (20 `linux-unit`, 1 `lanes-integration`) with exact git commit and cause per ID (12 renamed, 7 parametrize ID/shape changed, 1 became parametrized, 1 gained `@pytest.mark.remotion` and moved out of `linux-unit`; **0 silently deleted**).
- [`astrid-agent/tiers-61.md`](astrid-agent/tiers-61.md) — complete cluster & tier breakdown of all **64** classified R18 Agent regressions (`R315.1` 61 + `R322.2` `#970` `test_windows_path_budget.py` + `R330.1` `#979` `test_one_engine.py` + `R340.1` `#340` `test_vibecomfy_production_engine.py` = 64), backed by disjoint plain-text ID lists:
  - [`astrid-agent/tier-a-ids.txt`](astrid-agent/tier-a-ids.txt) — **26 exact IDs (+ `F-B`)** (Tier-A HARM / MUST-FIX per `R315.1` + `R321.1` + `R322.1` + `R322.2`: Cluster 1 = 11, Cluster 2b+2c = 6, Cluster 3a = 6 Lanes int [`capability_parity_gate_luna` + 5 Remotion], Cluster 4b = 1 [`t9`, fixed & ACCEPTED on `#979@974bbec835`], Cluster 8 `source-overrun` = 1, Cluster 9 `#970` `test_windows_path_budget.py` = 1 [**ADDED & FOLDED INTO `#979` by `R322.2`**; verified RED→GREEN on `#979@3321614a8`]).
  - [`astrid-agent/tier-b-ids.txt`](astrid-agent/tier-b-ids.txt) — **38 exact IDs (+1 non-gating timing flake `test_engine_custody.py::...[exit]`)** (Tier-B NON-HARM / WAIVED FOR R18 FREEZE per `R315.1` + `R321.1` + `R322.1` + `R322.2` + `R330.1` + `R340.1`: includes `tests/packs/test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` solely in Tier-B, `test_multiple_outputs_…` **reclassified A→B by `R321.1`**, `test_ambiguous_output_producer_fails_closed` **reclassified A→B by `R322.1`**, `test_render_export_task_adapter.py` `[new_manifest]` & `[state_appears]` **reclassified A→B by `R322.2`** with `R322.1`'s `STALE BASE` label retracted, `tests/core/generation/test_one_engine.py::test_no_removed_name_survives_in_astrid_or_tests` **waived Tier-B by `R330.1`** / **`banodoco/astrid-dev#5752`**, and `tests/test_vibecomfy_production_engine.py::test_local_server_mode_selection_canonicalizes_url_and_requires_managed_result` **waived Tier-B by `R340.1`** / **`banodoco/astrid-dev#5834`**). **26 + 38 = 64 exact disjoint IDs (`A ∩ B = ∅`).**

### astrid-runtime — `banodoco/astrid-runtime` @ `ee56b544d1cee829fd08758c72971372826c29fa`

R17 baseline: `banodoco/astrid-runtime` @ `759fa41ed83e8004abd610966379a6e942902c29`
— run `49062105491` (2026-12-13T03:33:17Z).

Per-job-family (distinct jobs, generated cleanly):

| Family dir | R18 job id | R17 job id | reg | no-base | pre | fixed | missing |
|---|---|---:|---:|---:|---:|---:|---:|
| `astrid-runtime/ubuntu-unit` | `158016208595` | `150915868927` | 1 | 0 | 472 | 5 | 0 |
| `astrid-runtime/macos-unit` | `158016208184` | `150915868935` | 1 | 0 | 476 | 0 | 0 |
| `astrid-runtime/ubuntu-portability` | `158016208528` | `150915868908` | 0 | 0 | 7 | 0 | 0 |
| `astrid-runtime/macos-portability` | `158016208684` | `150915868841` | 0 | 0 | 8 | 0 | 0 |
| `astrid-runtime/sandbox-process-control` | `158016208748` | `150915868906` | 1 | 0 | 483 | 5 | 0 |

R18 run `51163960425` (completed `failure`, locked). Roll-up `astrid-runtime/ci` (all five logs combined,
`reg 1 / no-base 0 / pre 494 / fixed 5 / missing 0`) also generated cleanly; per-job-family chosen as the
primary view because each job is a distinct test family.

The **single distinct** runtime regression id (identical across `ubuntu-unit`, `macos-unit`,
`sandbox-process-control`) is `tests/test_skip_registry.py::test_declared_xfail_registry_has_required_metadata_and_is_within_cap`
(8 xfail entries past their 14-day ISO window) — waived/non-harm per `R315.1` item 2.

### astrid-app — `banodoco/astrid-app` @ `c319703525bb47373c358bc7a9cc2cf9e80bd677`

R17 baseline: `banodoco/astrid-app` @ `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` — run `49877345153`.

| Family dir | R18 run | R17 run | Result |
|---|---|---|---|
| `astrid-app/e2e` | E2E `51239789376` | E2E `49877345153` | **Playwright, not pytest → `baseline-diff.py` exits 2.** Exact Playwright ids in `astrid-app/e2e/`: 82 distinct R18 failures, all 82 inherited, **0 new / 0 fixed**. See `astrid-app/e2e/summary.md`. |

E2E job ids — R18 `51239789376`: `playwright-default 158273160322`, `playwright-timeline 158273159597`,
`playwright-timeline-chrome-export 158273159980`, `extension-visual 158273160000`,
`extension-accessibility 158273160205`, `extension-cross-browser 158273160427`; R17 `49877345153`:
`playwright-default 153703382510`, `playwright-timeline 153703382791`,
`playwright-timeline-chrome-export 153703382603`, `extension-visual 153703382849`,
`extension-accessibility 153703382699`, `extension-cross-browser 153703382960`.

## Notes

- `env/baseline-diff.py --out` always writes **all five** bucket files (`regression.txt`, `no-baseline.txt`,
  `preexisting.txt`, `fixed.txt`, `missing.txt`) plus `summary.md`, even when a bucket is empty (0 bytes).
- Non-pytest families cannot be bucketed by the tool; `astrid-app/e2e` is documented with raw Playwright ids
  and the tool is **not** run to fake pytest output there.
- Linked from [`releases/18/checks.md`](../../checks.md).
