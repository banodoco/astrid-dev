# Checks — Release 18 Qualification (Rolling Phase-0 / Phase-1 Evidence)

**Qualifier:** `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`, board [`#5722`](https://github.com/banodoco/astrid-dev/issues/5722))
**Sole Release Authority:** `release-18-lead` (board [`#4341`](https://github.com/banodoco/astrid-dev/issues/4341))
**Governing docs:** [Release 18](../18.md) · [Release 18 draft bar](qualification.md) · [Release qualification workstream](../../agent/shared/workstreams/release-qualification.md) · [Release 17 served baseline](../17.md)
**Phase:** **Phase 0 (Pre-Qualification)** — coordination, hosted CI baseline and `$0` prep. `--workspace home` is never install proof. The `$50` Modal L40 Phase-1 reserve is fenced at `$0` until `#4341` posts the immutable post-Tier-A Freeze tuple; one owner-authorised early engine-layer smoke (directive `#5722/7979690111`, `R315.1` item 4) was charged to the `$20` acceleration grant (total R18 GPU ceiling `$70`).
**Checkpoint UTC:** `2026-12-23T06:20Z`
**Verdict:** **NO VERDICT (Phase 0 — Pre-Freeze)** — **`R316.1` (`05:15:37Z` Plan 35 cut-line enforced; `runtime#184` & `app#538` carried to R19) LOCKS 4 of 5 Freeze SHAs** (`astrid-runtime@ee56b544d1`, `astrid-app@c319703525`, `VibeComfy@56b514392f`, `Steerable-Motion@0a9f98e5d6`). Sole remaining pre-freeze delta: `astrid-agent` Tier-A + `F-B` PR (`fixes`, Draft `#979` @ `8e582d66d`, due `07:00Z`). **Cluster 1 on `#979@8e582d66d` verified red→green locally by exact ID vs base `507f4b21` (11/11 FAILED → 11/11 PASSED; 0 new regressions).** **`astrid-app@c3197035` E2E (`51239789376`) is now 6/6 COMPLETED = 0 true R18 regressions** (82/82 inherited; `Lanes` 5/5 ✅, `vitest` 22,023/22,023 ✅). All per-bucket `env/baseline-diff.py --out` ID files, all 21 `missing` Agent test explanations, and exact **Tier-A (29) + Tier-B (32) = 61** disjoint ID lists are committed under [`evidence/baseline-diff/`](evidence/baseline-diff/README.md). Early `h3_av` L40S smoke (`$0.1276`, 3/3 PASS) **accepted as Phase-0 evidence (`R316.1`)**; **`$50` Phase-1 L40 GPU reserve untouched at `$0.00 / $50`**.

---

## 1. Exact Candidate Tuple vs. Release 17 Served Cut

| Repository | R18 `release/18/main` HEAD (Checkpoint `2026-12-23T05:44Z`) | Freeze Lock (`R316.1`) | R17 Served Cut ([`releases/17.md`](../17.md)) | CI Comparison Basis |
| --- | --- | --- | --- | --- |
| `banodoco/astrid-agent` | `507f4b210e6b1c3053e0cedb5db49109ceebf310` (PR #970; parent `815185992a889d7c63c351c024252041454dae82`) | **OPEN** — sole pre-freeze delta (`fixes` Tier-A + `F-B` Draft `#979` @ `8e582d66d`, Cluster 1 verified 11/11 fixed, remaining clusters due `07:00Z`) | `4bb39aa88ff51e25ed661cd4f963d134e6874b79` | `507f4b21` completed jobs (`darwin`, `windows`, `lanes-optin`, `lanes-int shards 1–2`) + full parent `815185992` (`CI 51103156591` 8 shards, `Lanes 51103156980` 4 shards) — [bucket files](evidence/baseline-diff/README.md) |
| `banodoco/astrid-app` | `c319703525bb47373c358bc7a9cc2cf9e80bd677` (PR #511; parent `f4aba2d86df4`) | **LOCKED FREEZE SHA** (`R316.1`, `#538` carried to R19) | `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` | Exact HEAD push `Lanes 51239789562` (5/5 ✅), `Tests 51239789467` (5/6 ✅, `release-tooling-macos` queued), `E2E 51239789376` (**6/6 COMPLETED = 82/82 inherited, 0 new** — [Playwright IDs](evidence/baseline-diff/astrid-app/e2e/summary.md)) |
| `banodoco/astrid-runtime` | `ee56b544d1cee829fd08758c72971372826c29fa` | **LOCKED FREEZE SHA** (`R316.1`, `#184` carried to R19) | `759fa41ed83e8004abd610966379a6e942902c29` | Exact HEAD push `CI 51163960425` vs R17 `CI 49062105491` (1 waived `test_skip_registry` ID; 5 fixed — [bucket files](evidence/baseline-diff/README.md)) |
| `banodoco/VibeComfy` | `56b514392fd123907cb4c8519d4f39b18a08e6e0` | **LOCKED FREEZE SHA** (`R316.1`) | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` | Exact HEAD push `ci 50815655566`, `canonical-parity 50815655627` (2 pre-pytest gates waived `R315.1`; CI never reaches pytest on R17 or R18) + local direct `pytest` on 6 R17→R18 changed/added files (197 passed / 0 failed / 1 skipped / 77 env teardown errors); 25m-wake restarts stopped → requesting 1 `c7i.8xlarge` CPU host from `chairman` for detached full R18+R17 run (or explicit Lead waiver) |
| `banodoco/Steerable-Motion` | `0a9f98e5d621be274ddefa69f405a929ee8fd4a9` (03:56:49Z) | **LOCKED FREEZE SHA** (`R316.1`) | None (no `release/17/main` ref) | 0 GH workflows (`.github/workflows` 404); carried to R19 (Q7) |
| `banodoco/astrid-pinokio` | No `release/18/main` ref (404); `main` = `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` | Launcher pin (`old_launcher_ref`) | None (no `release/17/main` ref) | Not branched for R17 or R18; latest `main` scheduled `CI 51046066252` (6/6 active jobs failed) |

All 5 live GitHub `release/18/main` refs + `astrid-pinokio` `main` verified byte-for-byte against `R316.1` at `2026-12-23T05:25Z`. Plan 35 Stage-2 (`astrid-runtime#184` & `astrid-app#538`) missed the `05:15Z` cut-line (still open/unmerged/unstable) and is carried to R19; **4 of 5 Freeze SHAs are locked**, leaving only `astrid-agent` Tier-A + `F-B` (`#979`, due `07:00Z`; Lead immutable Freeze target `07:30Z`).

---

## 2. Phase-0 CI Red Baseline vs. Release 17 Served Cut

All pytest comparisons were produced with [`env/baseline-diff.py`](../../env/baseline-diff.py) (`--allow-base-mismatch --out`) on complete GitHub Actions `-rA` job logs (zero truncated-log errors). Every per-bucket ID file (`regression.txt`, `no-baseline.txt`, `preexisting.txt`, `fixed.txt`, `missing.txt`, `summary.md`), the exact commit measured for each family, all 21 `missing` Agent test explanations, and the exact **Tier-A (29) + Tier-B (32) = 61** ID lists are committed under [`evidence/baseline-diff/README.md`](evidence/baseline-diff/README.md). Reference R17 cut disposition: [2026-12-16 QP-3 re-cut](../17/evidence/qualification/2026-12-16-qp3-recut-disposition.md).

### 2.1 `banodoco/astrid-agent` — Post-#970 (`507f4b21`) & Full Suite (`815185992`) vs. R17 (`4bb39aa8`)

- **PR #970 delta (`815185992..507f4b21`):** 5 lock/metadata files (11 lines: `runtime.lock.json`, `astrid/resources/runtime.lock.json`, `astrid_runtime_client/contract_metadata.py`, `astrid_runtime_client/generated.py`, `tests/test_vendor_lock.py`).
  - Completed PR #970 `CI` run `51166381635` (Linux `unit shard 1/8` job `158024645613`, 4,869 tests; `fast checks`, `boundary`, `engine deps`, `landing reference` passed): **(a) Fixed by `#970` = 0**, regressions = 0, no-baseline = 0, preexisting = 130.
  - Push runs on `507f4b21` re-checked at `06:06Z` (>145 min org backlog): `Windows task host journey 51239782577` ✅, `Chat service 51239782720` ✅, `Windows runtime retention 51239782479` ✅, `CI 51239782555` **8/16 completed** (`windows-native 158273138249` ✅ **1 fixed / 0 reg**; `darwin-native 158273138261` ❌ **1 fixed / 14 inherited / 1 identical Tier-B reg**; Linux unit shards `1–4,6–8` in progress, shard `5` queued), `Lanes 51239782702` **4/6 completed** (`installed wheel` ✅; `opt-in 158273138255` **0 reg / 12 inherited**; **integration shards 1+2 (`158273139094`, `158273139041`) newly combined = 0 reg / 0 no-baseline / 466 inherited / 5 fixed**; shards `3–4` in progress).
  - **PR `astrid-agent#979` Cluster 1 (`8e582d66d4`) local exact-ID check (`06:14Z`, [`evidence/baseline-diff/astrid-agent/pr979-cluster1-8e582d66/`](evidence/baseline-diff/astrid-agent/pr979-cluster1-8e582d66/summary.md)):** Base `507f4b210e6b` **11/11 FAILED** (`KeyError: 'dry_run'` at `astrid/sdk/generation.py:2091`, `30.35s`) → Candidate `8e582d66d4` **11/11 PASSED** (`359.44s`), `env/baseline-diff.py` = **11 fixed / 0 regression / 0 no-baseline / 0 missing**. No later cluster commits pushed to `#979` as of `06:20Z`.

| Test Family | Candidate Commit & Run | R17 Served Run (`4bb39aa8`) | Bucket Dir | (b) Inherited | (c) True R18 Regressions | Fixed Since R17 | Missing IDs |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Linux CI unit (8 shards) | **`815185992`** (parent; `51103156591`) | `49877312845` | [`linux-unit`](evidence/baseline-diff/astrid-agent/linux-unit/summary.md) | 947 | **41** (39 reg + 2 no-base) | 18 | 20 |
| Darwin native | **`507f4b21`** (`51239782555` / `158273138261`) | `49877312845` (`153703267503`) | [`darwin-native`](evidence/baseline-diff/astrid-agent/darwin-native/summary.md) | 14 | **1** (identical Tier-B reg) | 1 | 0 |
| Windows native & installer | **`507f4b21`** (`51239782555` / `158273138249`) | `49877312845` (`153703267778`) | [`windows-native`](evidence/baseline-diff/astrid-agent/windows-native/summary.md) | 0 | **0** | 1 | 0 |
| Lanes integration (4 shards) | **`815185992`** (parent; `51103156980`; `507f4b21` shards 1–2 partial in [`lanes-integration-507f4b21-partial`](evidence/baseline-diff/astrid-agent/lanes-integration-507f4b21-partial/summary.md) = 0 reg / 5 fixed) | `49877312888` | [`lanes-integration`](evidence/baseline-diff/astrid-agent/lanes-integration/summary.md) | 825 | **19** (15 reg + 4 no-base) | 6 | 1 |
| Lanes opt-in | **`507f4b21`** (`51239782702` / `158273138255`) | `49877312888` (`153703267781`) | [`lanes-optin`](evidence/baseline-diff/astrid-agent/lanes-optin/summary.md) | 12 | **0** | 0 | 0 |
| **Total (`astrid-agent`, primary families)** | — | — | [`README`](evidence/baseline-diff/README.md) | **1,798** | **61** (55 reg + 6 no-base) | **26** | **21** |

**21 `missing` Agent tests ([full per-ID table with commits](evidence/baseline-diff/astrid-agent/missing-21.md)):** Every single ID passed on R17 `4bb39aa8`, and **0 tests were silently deleted** — **12** test functions were renamed in place, **7** changed `@pytest.mark.parametrize` ID/shape, **1** became parametrized (`test_remote_machine_job_seam_cpu.py`, producing the `[legacy]`/`[admitted]` no-baseline pair), and **1** (`test_authoring_bundle.py::test_frozen_candidate_projects_to_labelled_managed_render_without_publication`, commit `f7915489`) gained `@pytest.mark.remotion` and was deselected from `linux-unit` (routed to `darwin-native`).

#### Minimal Fix List — All 61 True R18 Regressions on `astrid-agent` (8 Root-Cause Clusters)

1. **Cluster 1 — `h3_av` `KeyError: 'dry_run'` in `GenerationFacade._generate_on_target` (11 Linux unit):**
   - `tests/packs/h3_av/test_file_map_media_handles.py` (2), `test_handle_admission.py` (3), `test_handle_build_compose.py` (6).
   - **Fix:** Default `dry_run` safely (`kwargs.get("dry_run", False)` or explicit parameter) in `GenerationFacade._generate_on_target` / callers.
2. **Cluster 2 — Placement refactor (`Placement` dict vs string, `.endpoint` on fakes, `--placement modal` copy, MCP/provider parity) (16 total: 13 Linux unit + 3 Lanes int):**
   - **2a (4 tests):** No-engine guidance now says `--placement modal or --placement runpod` (`test_cli_gold_075b.py` ×2, `test_installed_generation_package.py` ×2).
   - **2b (3 tests):** `astrid/core/generation/placement.py:496` reads `placement.endpoint` without `getattr` on `SimpleNamespace` fakes (`test_default_command_discovery.py` ×3).
   - **2c (3 tests):** Dict placement (`{'kind': ...}`) passed where string expected (`test_cli_installed_subprocess.py` `AttributeError: 'dict' object has no attribute 'startswith'` in `astrid.core.gateway.main` — **real product CLI crash**; `test_workflow_input_a01.py`; `test_pack_gateway_routes.py`).
   - **2d (6 tests):** `_PROVIDER_ENV` 11 vs `_CANONICAL_PROVIDERS` 10 (`test_dataset_build_credentials_parity.py`), MCP schema drift (`approval_ref`, `max_lifetime`, tool list, `engine_install` keys in `test_mcp_generation_parity.py` ×3), undeclared reason at `astrid/core/engine_cli.py:346` (`test_engine_error_reasons.py`), and extra `'object_info_sha256'` key in `test_modal_generation_cpu.py::test_ordinary_h3_path_imports_valid_media_once_from_the_result_document` (no-baseline).
3. **Cluster 3 — Rendering / Remotion launch validation & pack discovery corpus checks (14 total: 7 Linux unit + 7 Lanes int):**
   - **3a — Tier-A (8 tests: 6 Lanes int + 2 Linux unit):** `_prepare_render_validation` returns `None` (`launch_transaction` outcome=`failed` in 0ms) breaking `test_generic_host_remotion_render.py` ×4, `test_native_selected_render_validation.py` ×1, `test_capability_parity_gate_luna.py` (`rendering.render`) ×1; plus `RemotionValidationError` not raised on corpus change in `test_render_export_task_adapter.py` ×2.
   - **3b + `test_renderer_parity.py` — Tier-B (6 tests: 5 Linux unit + 1 Lanes int):** `os.walk` touches `installed/astrid/packs` (`test_selected_frame_inputs.py` ×4), `root_state_checks=2` vs `1` (`test_type_resolve_registry_reuse.py` ×1), and `tests/packs/test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` (`local text-card element not registered`, no-baseline, Tier-B ONLY per `R315.1`).
4. **Cluster 4 — VibeComfy local-managed preflight/model list & output producer attribution (10 total: 1 Linux unit + 9 Lanes int):**
   - **4a (7 Lanes int):** Local-managed CPU fake ComfyUI lacks new default Qwen-2.1-turbo / ACE-Step 1.5 models (`test_runpod_slot_path_cpu.py` ×4, `test_workflow_file_placements_cpu.py` ×1, `test_remote_machine_job_seam_cpu.py` `[admitted]`/`[legacy]` ×2 no-baseline HTTP 400).
   - **4b (3 tests):** `test_local_server_run.py` ×2 (ambiguous output producer did not raise `ProductionEngineError`; node attribution `'vibecomfy:saveimage_3:1'` vs `'vibecomfy:SaveImage:1'`), and `test_vibecomfy_ir_bridge.py::test_t9_actual_executor_child_loads_pinned_callable_and_settles_output` (`IndexError` on `artifacts/`).
5. **Cluster 5 — Pack-neutrality / import-boundary violations (2 Linux unit):**
   - `test_core_sdk_pack_neutral.py` (`astrid/core/generation/inspect_run.py` unallowlisted H3 references) and `test_no_astrid_imports.py[shared/stages.py]` (line 541 imports `astrid.core.generation.baked_object_info`).
6. **Cluster 6 — RunPod pack actions / provider gate / success logs (3 Linux unit):**
   - `test_pack_actions.py` (`owner_tick=None` `TypeError`), `test_provider_gate_review.py[timeout]` (`Provider pacing response could not be persisted`), `test_success_logs.py` (`TypeError: cannot unpack non-iterable SimpleNamespace`).
7. **Cluster 7 — New R18 SDK timeline tests failing CI path assertion (2 Linux unit, no-baseline):**
   - `tests/sdk/test_timeline_window_cut_survives.py` ×2 (`AssertionError: PosixPath('.../site-packages') == PosixPath('.../astrid-agent/astrid-runtime')` — fixture assumes editable source checkout rather than installed wheel in CI).
8. **Cluster 8 — Single-test regressions (3 total: 2 Linux unit + 1 Darwin native):**
   - `test_requirements_preview.py::test_actual_sam_p56_initial_stale_and_matching_retry` (extra `'digest'` field), `test_producer_insertion.py[source-overrun]` (`DID NOT RAISE CommandError`), and Darwin native `test_generic_host.py::test_native_persistent_capture_failure_contains_known_root_and_scrubs_fake_auth` (4 audit token captures vs 2).

### 2.2 Other Product Repositories

| Repo | Workflow / Run (R18 vs R17) | (b) Inherited from R17 | (c) True R18 Regressions / Blockers | Notes |
| --- | --- | --- | --- | --- |
| `astrid-runtime` (`ee56b544d`, **LOCKED**) | `CI 51163960425` vs `49062105491` | 472 ubuntu unit, 476 macos unit, 7 ubuntu portability, 8 macos portability, 483 sandbox-process-control | **1 distinct ID** (`tests/test_skip_registry.py::test_declared_xfail_registry_has_required_metadata_and_is_within_cap` across ubuntu unit, macos unit, sandbox-process-control): 8 xfail entries expired past their 14-day ISO date window (`runtime-domains-publication`, `runtime-domains-update`, `snapshot-legacy-certification`, `stage1-runtime-contract`, `timeline-clip-replacement`, `timeline-public-s2-historical-audio`, `p1-top-level-text-hook`, `38-l9-owner-loss`) | **5 tests fixed since R17** (`test_bootstrap.py::StaleOwnerTests`), 0 missing IDs. Re-verified unchanged at `05:28Z`. `R315.1` item 2: **WAIVED / NON-HARM** — R18 known ledger, carry refresh to R19. |
| `astrid-app` (`c31970352`, **LOCKED**) | `Lanes 51239789562` (5/5 ✅) · `Tests 51239789467` (5/6 ✅) · `E2E 51239789376` (**6/6 COMPLETED**) vs R17 `49877345172` / `49877345110` / `49877345153` | `Tests`: 0; `Lanes`: 0; `E2E`: **82/82 inherited** across all 6 completed jobs (`playwright-default` 32, `timeline` 31, `chrome-export` 3, `visual` 1, `a11y` 9, `cross-browser` 6) | **0 across every completed `c31970352` job** (`Lanes` 5/5 GREEN incl. `quick-journey`; `vitest` **22,023/22,023 passed, 0 failed**, `release.test.mjs` 24/0, `test:node` 469 pass / 0 fail / 26 skip, `sdk-boundary` 335/335; E2E 6/6 = **0 new / 82 inherited**) | Only `release-tooling-macos` (queued) remains pending on `c31970352`; exact Playwright failure IDs committed in [`evidence/baseline-diff/astrid-app/e2e/summary.md`](evidence/baseline-diff/astrid-app/e2e/summary.md) (`env/baseline-diff.py` exits 2 on Playwright logs — not pytest). |
| `VibeComfy` (`56b514392`, **LOCKED**) | `ci 50815655566`, `canonical-parity 50815655627` vs R17 `49261569796`, `49261569780` + local direct `pytest` | `browser-boot`: inherited infra failure (`Playwright` on `ubuntu26.04-x64`); `make strict-ready` 150 `v26_shape` errors inherited (0 `ready_templates/**` touched; R17 CI stopped earlier at `make root-clean`) | **0 product pytest regressions in 6-file R17→R18 delta** (`197 passed, 0 failed, 1 skipped, 77 identical comfy_weight::prefetch_anchor teardown errors`, `322.15s`). Pre-pytest gates waived (`R315.1`). **Blast-radius audit:** `ebce92ab..56b51439` changes 12 prod `vibecomfy/**` files (`+482/-41`) imported by **272/527 test files (56.1% of suite)**, and VibeComfy CI never reaches pytest on R17 or R18. | Stopped restarting 13,060-test sweep inside 25m wakes; requesting **1 `c7i.8xlarge` CPU host** from `chairman` (offer `#5722/7979654545`) for one detached `56b51439` + `ebce92ab` run (~24–28m total), or explicit Lead waiver accepting the 6-file 197/0 result. |

### 2.3 `R315.1` + `R316.1`/`R316.2` Disposition of Phase-0 Red & Known Ledger

| Tier / Item | Count | Root-cause clusters / defect | Disposition |
| --- | ---: | --- | --- |
| **A — HARM / MUST-FIX** | **29 + `F-B`** | **Exact 29 IDs ([`tier-a-ids.txt`](evidence/baseline-diff/astrid-agent/tier-a-ids.txt), [`tiers-61.md`](evidence/baseline-diff/astrid-agent/tiers-61.md)):** Cluster 1 `KeyError: 'dry_run'` (**11**, **VERIFIED FIXED 11/11** in Draft `#979` @ `8e582d66d`); Cluster 2c+2b `gateway.main` `dict.startswith` + `placement.py:496` (**6**); Cluster 3a `_prepare_render_validation` → `None` (6 Lanes int) + `RemotionValidationError` (2 Linux unit) (**8**); Cluster 4b + Cluster 8 `source-overrun` (**4**); plus **`F-B`** (`modal_worker.py:318` stale VibeComfy `861ce4f2` → read `astrid/packs/vibecomfy/pins.json` `d9cdf4dd`, 0 new pin bump, bundled via **`R316.2`**) | Assigned to `fixes` on `#4423` via **`R315.2` + `R316.2`**, due **`2026-12-23T07:00Z`**. Sole remaining pre-freeze delta (`astrid-agent`); Lead posts immutable 5-repo Freeze tuple after landing (target `07:30Z`). |
| **B — NON-HARM / WAIVED FOR R18 FREEZE** | **32** | **Exact 32 IDs ([`tier-b-ids.txt`](evidence/baseline-diff/astrid-agent/tier-b-ids.txt), [`tiers-61.md`](evidence/baseline-diff/astrid-agent/tiers-61.md)):** Clusters 2a (**4**), 2d (**6**), 3b remaining + `test_renderer_parity.py` (**6** — `test_renderer_parity.py` is Tier-B ONLY), 4a (**7**), 5 (**2**), 6 (**3**), 7 (**2**), 8 remaining (**2**). **Exact partition: 29 Tier-A + 32 Tier-B = 61 disjoint IDs.** | **Carried to R19 (Plan 91)**; recorded on the R18 known/unproved ledger. Does not block Freeze. |
| `astrid-runtime@ee56b544` (**LOCKED**) | **1** | `tests/test_skip_registry.py` expired 14-day xfail dates | **WAIVED / NON-HARM (`R315.1`)** — R18 known ledger; refresh carried to R19. |
| `VibeComfy@56b51439` (**LOCKED**) | **2 gates** | `make strict-ready` (70 `v26_shape`), `canonical-parity --all` | **DO NOT BLOCK FREEZE (`R315.1`)** — lint/parity debt carried to R19. Direct `pytest` across all 6 R17→R18 changed/added test files: **197 passed / 0 failed** (0 product regressions; 77 identical `comfy_weight::prefetch_anchor` teardown venv-reload errors; full 13,060-test sweep reached ~10% on 2-vCPU host). |
| **`F-A`** (`h3_av` / `Steerable-Motion`) | **1** | `MiniMaxH3ReferenceToVideo`/`MiniMaxH3SigmaShift` declared under `ComfyUI-H3-Motion-Context-MultiRef` in `astrid/packs/h3_av/shared/generation.py:254` & `Steerable-Motion` `h3/generation.py` though core `comfy_extras.nodes_minimax_h3` provides them | **LOCKED & CARRIED TO R19 (`R316.1`, `#5140`)** — recorded on R18 known ledger. Graph execution unaffected (3/3 L40S PASS); does not block Freeze. |
| **`TF-4 · 125/EA-2g`** | **1** | After-commit auto-preview sub-claim (`125/EA-2f..2h` absent from R18) | **`UNPROVED / HELD` (`R314.1`)** — recorded on R18 known ledger (§5.2); non-blocking for Freeze, Owner disposition at `PUBLISH`. |

**Backlog note (`06:06Z`):** Org-wide GitHub Actions backlog (>145 min) still holds `astrid-agent@507f4b21` Linux unit shards `1–8` (7 in progress, shard 5 queued) + Lanes integration shards `3–4` (in progress), and `astrid-app@c3197035` `release-tooling-macos` (queued). **`astrid-app@c3197035` E2E (`51239789376`) is now 6/6 completed** and `astrid-agent@507f4b21` Lanes integration shard 2/4 (`158273139041`) completed; all bucket files are committed in [`evidence/baseline-diff/README.md`](evidence/baseline-diff/README.md).

---

## 3. Stale-Branch Patch-Equivalence Audit (9 R17-legacy `ahead_by > 0` Branches)

Audited all matching branches (`plan-66, 67, 90, 116, 121, 125, 126, 128, 132`) across `astrid-agent`, `astrid-app`, `astrid-runtime`, `VibeComfy` and `Steerable-Motion` via GitHub Compare API, merged PR records, and bare-clone `git cherry` / tree-hash / symbol checks against `release/18/main`. `R315.1` item 3 **locks every verdict below**; no deletions are authorised during the Freeze rush — the DO-NOT-DELETE set is handed to `#5140` for the single atomic `A + B2` R19 records PR.

| Plan | Primary Branch(es) & Tip SHA | Ahead / Behind | Verdict | Concrete Evidence | Recommended Lead Action |
| --- | --- | --- | --- | --- | --- |
| **66** | `astrid-agent` `release/18/plan-66` (`74b79d53fd`) | `+7 / -1008` | **SQUASH-MERGED → CLOSED as R18-inert (`R314.3`)** | Strict ancestor of `land/17/plan-66` (`000e6dd56a`), whose diff over `1f24ccbf` is byte-identical to PR **#811** (`cc6087efb4`, ancestor of `release/18/main`). | **Safe to retire** (`release/{17,18}/plan-66`, `land/17/plan-66`, R14 WIP refs) — no R18/R19 work; keep active `task/90/*`-style scratch if any. |
| **67** | `astrid-agent` `release/18/plan-67` (`03cf5ea11f`) | `+134 / -714` | **TRULY MISSING CODE** | Never landed. Beyond Plan 66/116 + 32 carried-in Plan 126 commits, holds **21 unlanded Plan 67 commits** (`CS-1`, `CS-3` 12 `_phase_*`/guide symbols, `CS-4`/`CS-4b` NKD curve + pin `fb65468a`, `CS-8` 6 recipes, `CS-9` composed toolkits, `CS-10` tombstones, `CS-17` Retake docs) all verified absent on `release/18/main`. | **DO NOT DELETE** — carry to R19 Steerable Motion / H3 reconciliation (only `release/17/plan-67-int` is superseded and safe to retire). |
| **90** | `astrid-agent` `release/18/plan-90` (`ef7393acd4`) | `+29 / -685` | **SQUASH-MERGED** | Exact tree equality (`e49e70a9fb`, 0-byte diff) with PR **#809** (`363f7e5d34`, ancestor of `release/18/main`). Open R18 Plan 90 rows live on separate `task/90/*` branches. (`astrid-app` `plan-90-*-pin` and `VibeComfy` `release/16/plan-90` also squash-merged/superseded via `#460` / `#232` / `#239`.) | **Safe to retire** all `plan-90` branches (keep active `task/90/*` branches). |
| **116** | `astrid-agent` `release/18/plan-116` (`d4d4ab1d69`)<br>**`VibeComfy` `release/18/plan-116` (`dcedfdeb39`)** | `+57 / -687`<br>`+3 / -39` | **SPLIT: Agent SQUASH-MERGED; VibeComfy TRULY MISSING** | Agent: strict ancestor of `land/17/plan-116` (`3c6dbeed1c`), exact tree equality (`6d71492bf1`) with PR **#797** (`74bc53fecd`). **VibeComfy:** 2 unlanded commits absent on `release/18/main` — `206ed32da9` (CS-16 pack-local `packs/<slug>/index.json` admission & `_PackLocalReads` in `vibecomfy/porting/object_info/consume.py`) and `ea27d0c4ba` (CS-12 U5 refusal tests). | **Retire Agent `plan-116` refs; DO NOT DELETE `VibeComfy` `release/18/plan-116`** (carry to R19 `#5140`). |
| **121** | `astrid-agent` `release/18/plan-121` (`5c51d3a76f`)<br>`astrid-runtime` `release/18/plan-121` (`71385655b2`) | `+50 / -845`<br>`+26 / -128` | **TRULY MISSING CODE** | Never landed (held on `38-R18`). All 43 Agent commits (8 new files, `_uncertain_wire_failure`, `list_element_descriptors`) and 19 Runtime commits (7 new files, `verified_head_move`) are absent on `release/18/main`. | **DO NOT DELETE** — carry to R19 with Plan 38. |
| **125** | `astrid-runtime` `plan-125*` (6 refs)<br>`astrid-agent` `release/18/plan-125-ea-2f` (`cc71e23c1d`, superset of `release/18/plan-125` `c5e44db0d9`) | Runtime `+6..+56`<br>Agent `+54 / -751` | **SPLIT: Runtime SQUASH-MERGED; Agent TRULY MISSING (+ `EA-2g` ABSENT)** | Runtime: 100% squash-merged via PR **#169** (`385d4b5`, 0-line diff vs `756c079de6`). Agent: `EA-2a..EA-2f`, `EA-3a`, `RS1.14/17/19` (`quality` in `pack.yaml`, `_WindowCache`, `_fixed_child_env`) are absent on `release/18/main`. **Directly answering timeline-fit `#4341/7978931896`: `EA-2g` does NOT exist on any branch in any repo (unstarted), and even Agent `EA-2f` is unlanded.** | **Retire all 6 Runtime `plan-125*` refs & 3 Agent `-pin*` scratch refs; DO NOT DELETE Agent `release/18/plan-125-ea-2f`**; `R314.1` rules the `EA-2g` sub-claim `UNPROVED / HELD` (see §5.2). |
| **126** | `astrid-agent` (`0c00e8ff03`), `astrid-app` (`a19f08f03d`), `astrid-runtime` (`56fd5cd09a`) | `+69/-892`, `+51/-179`, `+23/-145` | **TRULY MISSING CODE** | None of `LAND-R`/`LAND-A`/`LAND-P` landed. All 48 Agent (19 new files), 38 App (17 new files), and 19 Runtime (9 new files) commits are absent on `release/18/main`. | **DO NOT DELETE** — carry to R19 as coupled 3-repo unit (`release/17/plan-126-int` is superseded and safe to retire). |
| **128** | `astrid-runtime` `plan-128*` (4 refs)<br>`astrid-agent` `release/18/plan-128` (`d7fce4e35e`)<br>`astrid-app` `release/18/plan-128` (`b2d3bebf81`) | Runtime `+1..+3`<br>Agent `+28/-895`<br>App `+8/-179` | **SPLIT: Runtime SQUASH-MERGED; Agent & App PARTIAL TRULY MISSING** | Runtime: 100% squash-merged via PR **#169** (`385d4b5`). Agent: `CR-1..CR-3d` + `RS1.1..RS1.4` landed via PR **#784** (`378fc0ab1`), but **5 cards are TRULY MISSING**: `CR-7` (`82e7e5620` audio mix/`atempo`), `CR-4` (`0f9dcbb95` `threejs/element.py`), `CR-4p` (`d7fce4e35`), `CR-8` (`32d85d77b` review/alpha), `CR-6` (`1fa13e9dc` `hello_renderer`). App: `clipCopyClient.ts` ported via Plan 138 PR **#509**, but `CR-3c`, `CR-4`, `CR-5 UI` (`TimelineRenderer.tsx`), `CR-6` are **TRULY MISSING**. | **Retire all 4 Runtime `plan-128*` refs + Agent `plan-128-cr1-cr3d` & `plan-128-cr-3d-pin`; DO NOT DELETE Agent/App `release/18/plan-128`**. |
| **132** | `astrid-agent` `release/18/plan-132` == `release/17/plan-132` (`f7b2a7df340bb84edeaa973c4fc0c027251d85c2`)<br>(zero `plan-132` refs on `astrid-runtime`, `astrid-app`, `VibeComfy`, `Steerable-Motion` — full paginated branch scan) | `+25 / -851` vs `release/18/main` (`merge_base 942cef2a`) | **TRULY MISSING CODE → superseded by R19 re-derivation** (`R314.5` item 2) | GitHub compare vs `release/18/main` = `diverged`, **25 ahead / 851 behind**, `merge_base 942cef2a0dd31aed680926fde219e3a4284698a9`; not an ancestor, so all 25 commits (`CT-1..CT-10`, `CT-2F` + forward-merges; 24 files, `+3595/-198`) are absent from `release/18/main`. Landing PR **`astrid-agent#798`** (base `release/17/main`, head `release/17/landing-132`) is **CLOSED unmerged** (`mergedAt=null`, `mergeCommit=null`). Not on R19 either — compare vs `release/19/plan-132` (`895d76957cac23c8628673cfc33094444d6bb571`) = `diverged`, `+25 / -335`. Supersession is by **R19 re-derivation** (`CT-11a..CT-11e` replacing `CT-2`/`CT-5`/`CT-10`; `CT-3`/`CT-6` already superseded by the R19 `machine_host.py` refactor), **not** by any squash of the R17/R18 branch. | **DO NOT DELETE** the R18/R19 refs pending the R19 re-derivation; no R18 merge PR. Carry to R19 `#5140`. |

**`R315.1` item 3 + `R316.1` locked verdicts:** *safe-to-retire (squash-merged, no R18/R19 work)* = Agent `plan-66` (`#811`), `plan-90` (`#809`; keep `task/90/*`), `plan-116` (`#797`), Runtime `plan-125*`/`plan-128*` (`#169`), scratch refs. *DO NOT DELETE — locked & carried to R19 (`#5140`)* = `VibeComfy plan-116` (`dcedfdeb39`), `plan-67`, `plan-121`, Agent `plan-125-ea-2f` (`cc71e23c1d`, confirms `R314.1` that `EA-2g` is absent everywhere), `plan-126`, Agent/App `plan-128`, **`plan-132`** (`release/18/plan-132 == release/17/plan-132 @ f7b2a7df`, locked by `R316.1`).

---

## 4. Open PRs & Ruling Refs (Observed `2026-12-23T05:40Z`)

| Ref | Head | State | Detail |
| --- | --- | --- | --- |
| `astrid-dev#5728` | `bb952bfb` → this commit | **OPEN DRAFT (rolling evidence PR)** | `releases/18/checks.md`; the single SHA-keyed Phase-0/Phase-1 evidence vehicle. Never carries product code. |
| `astrid-agent#979` | `8e582d66d43236743325be453264fa1f9970497f` | **OPEN DRAFT (`fixes`, `R315.2`+`R316.2`)**, CI queued since `05:15:06Z` | Sole remaining pre-freeze product delta (`release/18/r18-qual-harm-fixes` → `release/18/main`, cut from `507f4b21`): **Cluster 1 verified 11/11 fixed locally vs `507f4b21` (`06:14Z`)**; Clusters 2c+2b/3a/4b+8 + `F-B` due `07:00Z`. |
| `astrid-dev#5718` | `6dfa164b4a189e263f93ecbbf11065dc8002dc71` | **OPEN, `MERGEABLE`, auto-merge ARMED**, blocked on `documentation-tests` | Plan 138 lane evidence → `astrid-dev` main (`timeline-fit` Q5 input packet already delivered verbatim on `#5722/7980443822`). |
| `astrid-runtime#184` | `6457787ca5e01b1b98700d868b896e98a693b6cd` | **OPEN, unmerged, `UNSTABLE` — CARRIED TO R19 (`R316.1`)** | Plan 35 Stage-2 missed the `05:15:37Z` cut-line; `astrid-runtime` Freeze SHA locked at `ee56b544d1`. |
| `astrid-app#538` | `98a86be2ddaa98210f0fb2367354fbc6b7487e57` | **OPEN, unmerged, `UNSTABLE` — CARRIED TO R19 (`R316.1`)** | Plan 35 Stage-2 missed the `05:15:37Z` cut-line; `astrid-app` Freeze SHA locked at `c319703525`. |
| `astrid-agent#890` | — | OPEN draft, `MERGEABLE` | Plan 91 carried to R19 per `R313.4`. |
| `astrid-agent#820` | — | OPEN draft, `CONFLICTING` | Plan 135 friction sweep item. |
| `astrid-dev#5724` | — | OPEN, auto-merge auto-refused | Held/superseded into the single atomic `A + B2` Owner-merge records PR (`R314.4`); no merge from this lane. |

**Ruling refs (current):** `R313.2` (R19 carry ack) · `R313.4` (Plan 91 carry) · `R313.5` (superseded by `R314.2`) · **`R314.1`** (`#4341/7979117809` ≙ `#4449/7979121564`, `TF-4` `125/EA-2g` `UNPROVED / HELD`) · **`R314.2`** (`#4423/7979118777`, Plan 35 `05:15Z` cut-line) · **`R314.3`** (`#4869/7979119726`, plan-66 R18-inert) · **`R314.4`** (`#4080/7979120638`, hold/supersede `#5724`) · **`R314.5`** (`#5722/7979122421`, Phase-0 handover) · **`R315.1`** (`#4341/7979817889` ≙ `#5722/7979818709`, Tier-A/Tier-B split + locked stale-branch verdicts) · **`R315.2`** (`#4423`, Tier-A harm fixes) · **`R316.1`** (`#4341/7980510933` ≙ `#5722/7980526628`, `05:15Z` cut-line enforced → 4 locked Freeze SHAs, `h3_av` smoke accepted, `F-A` & `plan-132` locked/carried to R19) · **`R316.2`** (`#4423`, `F-B` bundled into `fixes` Tier-A, due `07:00Z`).

---

## 5. Qualification Checklist, `R314.1`/`R315.1` Ledger & Staged Phase-1 Inputs

### 5.1 Q1 — Whole-run CI regression diff vs R17 served cut

**Status:** **4 of 5 repos LOCKED; `astrid-agent` Tier-A + `F-B` in flight (`#979`, due `07:00Z`)** — `astrid-app@c3197035` completed jobs = **0 true R18 regressions** (`Lanes` 5/5 ✅, `vitest` 22,023/22,023 ✅, `E2E` 5/6 = 50/50 inherited); `astrid-runtime@ee56b544` = 1 waived `test_skip_registry` ID; `VibeComfy@56b51439` = 2 waived pre-pytest gates + direct `pytest` on all 6 R17→R18 changed/added test files = **197 passed / 0 failed** (0 product regressions); `astrid-agent@507f4b21` partial push confirms 0 fixed / 0 new regressions from `#970` across completed jobs while 8 unit shards + 3 Lanes shards finish. Full cluster detail in §2; disposition table in §2.3.

### 5.2 Q5 — Timeline fit & finish (`R314.1` + `TF-1..TF-4`)

**Ledger line (explicit, per `R314.1` item 3):**

> **`TF-4 · 125/EA-2g` after-commit automatic-preview sub-claim = `UNPROVED / HELD`** — `125/EA-2f..EA-2h` are absent from the R18 candidate (`EA-2g`/`EA-2h` have no branch; even `EA-2f` sits unlanded on the pair-proof branch `625afc464`). **Non-blocking for Freeze; Owner disposition at `PUBLISH`.** Recommended R19 carry of `125/EA-2f..2h`.

| Row | Inputs & Verified Anchor (`#5722/7980443822`) | Phase-0 Status (all 3 plans merged on `release/18/main`) | Phase-1 Requirement & Verbatim Fixtures (post-Freeze) |
| --- | --- | --- | --- |
| **TF-1** · edit and sound | 136 `SWN-4/6/7` (`plans/136-shot-windows-and-sound/tasks.md#installed-sequence`, verified L45) | **READY FOR FREEZE** (`#4449`, `READY=0`, no further edits) | Real editor gesture on B (cancel leaves no write; reject A against B's proposal + ordinary parent clip control). Café ×2 @24fps, source-in f24: frames **`71/72/131/132 → 95/24/83/black`**; compare **`288,000` score samples/ch**; **`1.001 s` source shift `@30000/1001`** (clap follows picture by exactly **30 frames**, score fixed); **100 1-frame moves `@24000/1001`** vs 1 absolute move + undo/restore at 132 |
| **TF-2** · reviewed archive | 137 `ARC-3b/5a/6` (`plans/137-predictable-timeline-archives/tasks.md#installed-transfer`, verified L24) | **READY FOR FREEZE** (`#4449`) | Both writers (App + SDK): CLI via `tests/editing_conformance/test_cli_timeline_transfer.py` (referenced-only default, disclosed extras on backup, stale refusal); App via pinned `tests/e2e/local/timeline-transfer.spec.ts`. Include changed transcript/sidecar, wrong bytes of **identical length**, and interruption (prior archive survives) |
| **TF-3** · local graphics | 138 `PG-1..PG-4` (`plans/138-portable-producers-in-the-stage/journey.md#local-checks`, verified L9) | **READY FOR FREEZE** (`#4449`) | Local matrix: verify pins, stale copies, measured resources, admission counts |
| **TF-4** · one film on a clean installation | `TF-1..TF-3` + `PG-5` (`plans/138-portable-producers-in-the-stage/journey.md#joined-replay`, verified L16) | **READY FOR FREEZE** (`#4449`) — **runs `TF-1..TF-3` + every non-`EA-2g` `TF-4` check**; **`125/EA-2g` = `UNPROVED / HELD`** (§5.2 ledger) | Same edited film across both machines; rejected substitutions; no hidden execution; count task admissions **with producer installed** |

`journey.md` step 4 is **not** silently edited (`R314.1` item 2). Landing merge provenance (`#5722/7980443822`): `astrid-agent#939` → `7712605ec13f6ebb15e6fe8561ac5b2321ea7de5`; `astrid-app#509` → `800be030cbaf12da7145b2fb5d526b8e68bd2935`; `astrid-runtime#175` → `2b2b0acb9c58c1e231dda9a4ba2a5ba6e1b7fc6f` (`release/18/plan-136`). All four procedure anchors verified intact on `origin/main` & `qual/r18-checks`.

### 5.3 Q4 — Portable generation / Plan 34 offline supplement

**Plan 34 offline receipt checker — GREEN (Q1/Q2/Q2A landed):**

```
python3 -m unittest discover -s releases/18/evidence/generation -p test_receipts.py
Ran 68 tests in 0.132s — OK (exit 0)
```

68 passed / 0 failed / 0 errored / 0 skipped. The checker (`releases/18/evidence/generation/{check_receipts.py,test_receipts.py,schema.json,fixtures/}`) rejects wrong candidate, omitted placement, failed/missing required cell, mismatched hashes, duplicate settlement, unknown spend, orphaned resources, changed tool/inputs, unapproved outbound fields and falsely reported hardware. **`#4080` offline closeout ready** — assemble `candidate.json` vs the Lead's frozen `expected.json` via `python3 releases/18/evidence/generation/check_receipts.py candidate.json --expected expected.json`. Live cells (Q3, supplement A–G, MS1/MS2/MS3) stay fenced behind `R315.1` item 4 until the post-Tier-A Freeze.

### 5.4 Q2/Q3/Q6 — Staged `journey.yml` inputs (instant dispatch on Freeze)

Independently observed live today: served R17 = `https://astrid.haus/build.json` → `{"app":"c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c","release":17}`; launcher pin = `banodoco/astrid-pinokio` `main` = `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` (no `release/17/main`; same placeholder R15/R16 recorded).

```
gh workflow run journey.yml -R banodoco/astrid-agent --ref release/18/main \
  -f update_rollback_only=true \
  -f served_release='17' \
  -f served_app_sha='c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c' \
  -f old_launcher_ref='1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb' \
  -f candidate="$candidate" \
  -f stopped_path_agent_ref='<R18_FROZEN_AGENT_SHA>'
```

`served_release=17`, `served_app_sha=c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c`, `old_launcher_ref=1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`, and locked `candidate.{app=c319703525bb47373c358bc7a9cc2cf9e80bd677, runtime=ee56b544d1cee829fd08758c72971372826c29fa, pinokio=1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb}` are resolved (`journey.yml` & `scripts/journey_hosted_update.py` verified present at `astrid-agent@507f4b21`; `update_rollback_only=true` is mutually exclusive with `row`). The only remaining inputs waiting on `astrid-agent` Tier-A Freeze (`target 07:30Z`) are `candidate.agent`, `stopped_path_agent_ref` (must equal accepted R18 Agent SHA), `candidate.manifest_sha256`, and `candidate.artifacts{public/install, public/install.sh, public/install.ps1}` SHA-256 hashes. Run the row **twice** for timing; read `update-attempt/report.json`, `complete-receipt.json` (errors empty) and `receipt-validation.json` (stage order `admission → … → final_projection`).

### 5.5 Checklist

| ID | Item | Tier | Phase-0 Status (`2026-12-23T05:44Z`) | Phase-1 Requirement (Post-Freeze) |
| --- | --- | --- | --- | --- |
| Q1 | Whole-run CI regression diff vs R17 served cut across all repos | 1 | **4/5 LOCKED; `agent` Tier-A+`F-B` in flight (`#979`, `07:00Z`)** — `app@c3197035` 0 reg (completed jobs), `runtime@ee56b544` 1 waived, `VibeComfy@56b51439` 197/0 direct pytest on R17→R18 delta (§2.3) | 0 new regressions vs R17 by test ID on the frozen tuple |
| Q2 | Fresh install & engine readiness (local CPU refusal, existing targets) | 1 | **STAGED** (§5.4 — 3/4 candidate SHAs locked; home workspace is coordination only) | Hosted/clean installed proof on frozen candidate |
| Q3 | Update from R17 → R18, forced rollback, re-update; Plan 30 Ubuntu 22.04 / Debian 12 systemd | 1 | **STAGED** (§5.4 — served tuple + `app`/`runtime`/`pinokio` locked; `journey.yml` verified) | Run `journey.yml` (`update_rollback_only=true`) twice on frozen tuple + Plan 30 older-Linux systemd proof |
| Q4 | Portable generation (Plans 32, 12, 133): refusal before spend, Wan2GP + Modal offline/live, paid rented disabled | 1 | **OFFLINE GREEN + Phase-0 L40S smoke ACCEPTED (`R316.1`)** — Plan 34 checker 68/68; `$50` Phase-1 L40 strictly at `$0.00` (§6) | Offline + bounded Phase-1 live GPU gate within remaining `$69.87` R18 ceiling (`$50` L40 reserve intact) on frozen SHAs |
| Q5 | Timeline fit & finish (Plans 136–138: `TF-1..TF-4`) | 1 (cut-line independent per `releases/18.md`) | **READY FOR FREEZE** — `timeline-fit` Q5 input packet (`#5722/7980443822`) folded; anchors verified; `TF-4 · 125/EA-2g = UNPROVED / HELD` (`R314.1`, §5.2) | Installed replay `TF-1..TF-4` on frozen candidate |
| Q6 | Save/reopen, Agent writes open in App, render/export no-harm vs R17 | 1 | **STAGED** (§5.4) | Installed parity/render proof on frozen candidate |
| Q7 | Steerable Motion (Plans 140–143, 107) | 3 (carried to R19 per Owner `Option A + B2`) | **CARRIED TO R19** (`#4341/7978684858`; `Steerable-Motion@0a9f98e5` locked) | N/A for R18 unless Lead/Owner restores scope |
| Q8 | Plan 135 friction sweep fixed-checks & Plan 85 non-gating speed baseline | 2 | **NOT RUN** | Regression check on frozen candidate (non-gating) |
| Q9 | Exact frozen manifest, SHA-256 artifacts, harm verdict & Owner exact-SHA GO | 1 | **4/5 LOCKED — PENDING `agent` FREEZE** (`#4341` sole authority; post-Tier-A target `07:30Z`) | One-page verdict delivered to `#4341` |

---

## 6. Early `steerable_motion` / `h3_av` Modal GPU Smoke Proof (Directive `#5722/7979690111`)

Evidence: [`evidence/gpu-validation/2026-12-23-507f4b21-h3av-smoke.md`](evidence/gpu-validation/2026-12-23-507f4b21-h3av-smoke.md) (executed by `H3AvModalWorker`).

**Verdict: PASS — ACCEPTED as Phase-0 evidence (`R316.1`, `#4341/7980510933` ≙ `#5722/7980526628`)** — engine, custom nodes and an end-to-end H3 audiovisual graph run correctly on real Modal GPU at the candidate SHAs.

| Item | Value |
| --- | --- |
| GPU | **NVIDIA L40S**, `46,068 MiB`, driver `620.70.10`, CUDA `13.0`, `torch 2.10.0+cu130` |
| ComfyUI | `0.36.0`, `1,037` node classes; commit `6bfaacc67c2103481e5f0c84d75257cd0581d86a` (matches pin) |
| Custom nodes | H3-Motion-Context-MultiRef `361624fb…` + VideoHelperSuite `4ee72c06…` (both match pins; all 22 declared classes present; identical declarations in `astrid-agent` and `Steerable-Motion`) |
| Modal apps (3, all PASS) | `ap-epFbJuhTxwbpQk6PablPqz`, `ap-YJ5JlmCORvVOCaFyr74Nds`, `ap-lqvaQzQGEhHCxfgCqaXB96` (boot 15.1–15.7 s; generation 38.1–40.5 s) |
| Real AV output | `428,951 bytes`, `h264 608x352 73 frames 3.0417 s + aac 3.040 s`, sha256 `b4f5b81c3b44425be6b2a038bc5fe51e8c96e6dd8ffd8cdb901ca6eeb3b068be` (runs 1–2 byte-identical at `428,859 bytes`, sha256 `3ff6d384…`) |
| Exact billed spend | **`$0.1276` USD** = `0.64 %` of the `$20` acceleration grant; **`$50` Phase-1 L40 reserve untouched at `$0.00 / $50`**; total remaining R18 GPU headroom **`$69.87 / $70`** |
| Cleanup census | **3 stopped / 0 active containers**, volume `astrid-r18-h3av-weights` intact, 4 pre-existing apps untouched, `astrid-dev` worktree clean |

**Non-blocking defects surfaced — `R316.1`/`R316.2` Dispositions:**

- **`F-A` — node provenance mis-declaration → LOCKED & CARRIED TO R19 (`R316.1`, `#5140`; recorded on R18 known ledger §2.3).** `MiniMaxH3ReferenceToVideo` and `MiniMaxH3SigmaShift` are declared as classes of `ComfyUI-H3-Motion-Context-MultiRef@361624fb` in **both** `astrid-agent` (`astrid/packs/h3_av/shared/generation.py:254`) and `Steerable-Motion` (`h3/generation.py`), but core ComfyUI `comfy_extras.nodes_minimax_h3` actually provides them. Graph execution is unaffected; non-blocking for R18 Freeze.
- **`F-B` — VibeComfy pin drift on the Modal worker image → BUNDLED INTO `fixes` Tier-A (`R316.2`, `#4423`, due `07:00Z`).** `astrid-agent@507f4b21:astrid/packs/cloud_tools/modal_worker.py:318` clones VibeComfy at `861ce4f2593d3cfc086a72e4922dfdf99815a34c` (28 commits behind `d9cdf4dd753df61619ce420feb77793715e5018b` per `R316.1`, missed by `effd1f701` and locked in by `tests/packs/cloud_tools/test_modal_worker.py:579`). Assigned to `fixes` to read `astrid/packs/vibecomfy/pins.json` (`d9cdf4dd`, 0 new pin bump) before Freeze.

Claims left unproven by this smoke (engine/graph layer only; not the `--placement modal` product path, not the full `gpu-validate.md` matrix) are enumerated in §8 of the evidence file.
