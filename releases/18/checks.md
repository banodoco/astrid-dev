# Checks — Release 18 Qualification (Rolling Phase-0 / Phase-1 Evidence)

**Qualifier:** `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`, board [`#5722`](https://github.com/banodoco/astrid-dev/issues/5722))
**Sole Release Authority:** `release-18-lead` (board [`#4341`](https://github.com/banodoco/astrid-dev/issues/4341))
**Governing docs:** [Release 18](../18.md) · [Release 18 draft bar](qualification.md) · [Release qualification workstream](../../agent/shared/workstreams/release-qualification.md) · [Release 17 served baseline](../17.md)
**Phase:** **Phase 0 (Pre-Qualification)** — coordination, hosted CI baseline and `$0` prep. `--workspace home` is never install proof. The `$50` Modal L40 Phase-1 reserve is fenced at `$0` until `#4341` posts the immutable post-Tier-A Freeze tuple; one owner-authorised early engine-layer smoke (directive `#5722/7979690111`, `R315.1` item 4) was charged to the `$20` acceleration grant (total R18 GPU ceiling `$70`).
**Checkpoint UTC:** `2026-12-23T05:05Z`
**Verdict:** **NO VERDICT (Phase 0 — Pre-Freeze)** — unchanged 5-repo tuple; `R315.1` splits the 61 `astrid-agent` true R18 regressions into **4 Tier-A harm clusters (29 tests → `fixes` via `R315.2`, due `07:00Z`)** and **~32–36 Tier-B non-harm waived to R19 (Plan 91)**; `astrid-runtime@ee56b544` (1) and `VibeComfy@56b51439` (2 pre-pytest gates) are **WAIVED / non-blocking** by `R315.1`. Every candidate push run remains `queued` in GitHub Actions (>80 min org-wide backlog).

---

## 1. Exact Candidate Tuple vs. Release 17 Served Cut

| Repository | R18 `release/18/main` HEAD (Checkpoint `2026-12-23T05:05Z`) | R17 Served Cut ([`releases/17.md`](../17.md)) | CI Comparison Basis |
| --- | --- | --- | --- |
| `banodoco/astrid-agent` | `507f4b210e6b1c3053e0cedb5db49109ceebf310` (merge of PR #970; parent `815185992a889d7c63c351c024252041454dae82`) | `4bb39aa88ff51e25ed661cd4f963d134e6874b79` | PR #970 shard 1/8 (`51166381635`) + full completed pre-#970 push `815185992` (`51103156591`, `51103156980`); HEAD push runs `51239782555`/`51239782702` **queued** since `03:40:13Z` |
| `banodoco/astrid-app` | `c319703525bb47373c358bc7a9cc2cf9e80bd677` (merge of PR #511; parent `f4aba2d86df4`) | `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` | Latest completed push `f4aba2d86df4` (`51137038890`, `51137038829`, `51137038879`); HEAD push runs `51239789467`/`51239789562`/`51239789376` **queued** since `03:40:15Z` |
| `banodoco/astrid-runtime` | `ee56b544d1cee829fd08758c72971372826c29fa` | `759fa41ed83e8004abd610966379a6e942902c29` | Exact HEAD push `CI 51163960425` vs R17 `CI 49062105491` |
| `banodoco/VibeComfy` | `56b514392fd123907cb4c8519d4f39b18a08e6e0` | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` | Exact HEAD push `ci 50815655566`, `canonical-parity 50815655627` vs R17 `49261569796`, `49261569780` |
| `banodoco/Steerable-Motion` | `0a9f98e5d621be274ddefa69f405a929ee8fd4a9` (03:56:49Z) | None (no `release/17/main` ref) | Not branched for R17; Steerable Motion is **carried to R19** (Q7) |
| `banodoco/astrid-pinokio` | No `release/18/main` ref (404); `main` = `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` | None (no `release/17/main` ref) | Not branched for R17 or R18; latest `main` scheduled `CI 51046066252` (6/6 active jobs failed) |

Tuple reconfirmed byte-identical to the `R314.5` handover tuple; the only pre-Freeze deltas are the Plan 35 pair `astrid-runtime#184` → `astrid-app#538` (§4). No pinokio branch.

---

## 2. Phase-0 CI Red Baseline vs. Release 17 Served Cut

All pytest comparisons were produced with [`env/baseline-diff.py`](../../env/baseline-diff.py) on complete GitHub Actions `-rA` job logs (zero truncated-log errors). Reference R17 cut disposition: [2026-12-16 QP-3 re-cut](../17/evidence/qualification/2026-12-16-qp3-recut-disposition.md).

### 2.1 `banodoco/astrid-agent` — Post-#970 (`507f4b21`) & Full Suite (`815185992`) vs. R17 (`4bb39aa8`)

- **PR #970 delta (`815185992..507f4b21`):** 5 lock/metadata files (11 lines: `runtime.lock.json`, `astrid/resources/runtime.lock.json`, `astrid_runtime_client/contract_metadata.py`, `astrid_runtime_client/generated.py`, `tests/test_vendor_lock.py`).
  - Completed PR #970 `CI` run `51166381635` (Linux `unit shard 1/8` job `158024645613`, 4,869 tests; `fast checks`, `boundary`, `engine deps`, `landing reference` passed): **(a) Fixed by `#970` = 0**, regressions = 0, no-baseline = 0, preexisting = 130.
  - Push runs on `507f4b21` (`CI 51239782555`, `Lanes 51239782702`, `Chat service 51239782720`, Windows journeys `51239782577`/`51239782479`) remain **`queued`** since `2026-12-23T03:40:13Z` (>80 min); `R315.1` item 4(a) directs the re-diff the moment they complete. Delta therefore still rests on the completed pre-/at-#970 runs.

| Test Family | R18 Run (`815185992`) | R17 Served Run (`4bb39aa8`) | R18 / R17 Tests | (a) Fixed by `#970` | (b) Inherited from R17 | (c) True R18 Regressions | Fixed Since R17 | Missing IDs |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Linux CI unit (8 shards) | `51103156591` | `49877312845` | 38,944 / 37,182 | 0 (shard 1/8; full push queued) | 947 | **41** (39 reg + 2 no-base) | 18 | 20 |
| Darwin native | `51103156591` (`157803476288`) | `49877312845` (`153703267503`) | 63 / 62 | queued | 14 | **1** (1 reg) | 1 | 0 |
| Windows native & installer | `51103156591` (`157803476159`) | `49877312845` (`153703267778`) | 97 / 55 (PASS) | queued | 0 | **0** | 1 | 0 |
| Lanes integration (4 shards) | `51103156980` | `49877312888` | 2,290 / 2,249 | queued | 825 | **19** (15 reg + 4 no-base) | 6 | 1 (parametrized) |
| Lanes opt-in | `51103156980` (`157803476863`) | `49877312888` (`153703267781`) | 31 / 31 | queued | 12 | **0** | 0 | 0 |
| **Total (`astrid-agent`)** | — | — | **41,425 / 39,579** | **0** (verified shard 1/8) | **1,798** | **61** (55 reg + 6 no-base) | **26** | **21** |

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
   - **3a (7 Lanes int):** `_prepare_render_validation` returns `None` (`launch_transaction` outcome=`failed` in 0ms) breaking `test_generic_host_remotion_render.py` ×4, `test_native_selected_render_validation.py`, `test_capability_parity_gate_luna.py` (`rendering.render`), plus `test_renderer_parity.py::test_element_only_ffmpeg_remotion_parity` (`local text-card element not registered`, no-baseline).
   - **3b (7 Linux unit):** `os.walk` touches `installed/astrid/packs` (`test_selected_frame_inputs.py` ×4), `RemotionValidationError` not raised on corpus change (`test_render_export_task_adapter.py` ×2), and `root_state_checks=2` vs `1` (`test_type_resolve_registry_reuse.py`).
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
| `astrid-runtime` (`ee56b544d`) | `CI 51163960425` vs `49062105491` | 472 ubuntu unit, 476 macos unit, 7 ubuntu portability, 8 macos portability, 483 sandbox-process-control | **1 distinct ID** (`tests/test_skip_registry.py::test_declared_xfail_registry_has_required_metadata_and_is_within_cap` across ubuntu unit, macos unit, sandbox-process-control): 8 xfail entries expired past their 14-day ISO date window (`runtime-domains-publication`, `runtime-domains-update`, `snapshot-legacy-certification`, `stage1-runtime-contract`, `timeline-clip-replacement`, `timeline-public-s2-historical-audio`, `p1-top-level-text-hook`, `38-l9-owner-loss`) | **5 tests fixed since R17** (`test_bootstrap.py::StaleOwnerTests`), 0 missing IDs. `R315.1` item 2: **WAIVED / NON-HARM** — record on R18 known ledger, carry the xfail-date refresh to R19. |
| `astrid-app` (`f4aba2d86df4` completed; HEAD `c31970352` queued) | `Tests 51137038890` / `Lanes 51137038829` / `E2E 51137038879` vs `49877345172` / `49877345110` / `49877345153` | `Tests`: 0; `Lanes`: 0; `E2E`: **82 distinct** (87 occurrences across all 6 jobs — 100% inherited) | **0 on `f4aba2d86df4`** (`Tests` 21,971+461+335 = 100% green, fixed R17 `workflowPins.test.ts`; `Lanes` 5/5 green) | HEAD `c31970352` (PR #511) push runs `51239789467`/`51239789562`/`51239789376` queued since `03:40:15Z` (+80 min); PR #511's own check-runs passed `vitest`/`boundary`/`direct-journey` and failed `three-products`/`vision-content` (inherited). |
| `VibeComfy` (`56b514392`) | `ci 50815655566`, `canonical-parity 50815655627` vs `49261569796`, `49261569780` | `browser-boot`: inherited infra failure (`Playwright does not support chromium on ubuntu26.04-x64`) | **0 pytest tests ran on R17 or R18.** R18 fixed R17's `make root-clean` failure and exposed 2 pre-pytest gates: (1) `make strict-ready` fails with **70 enforced errors** (`v26_shape` on 6 templates: `ace_step_1_5_t2a_song`, `hunyuan_video_foley`, `minimax_music_3`, `qwen_image_2_1_turbo_edit`, `qwen_image_2_1_turbo`, `ltx2_3_t2v`), blocking pytest; (2) `canonical-parity --all` fails (18 missing eligible, 5 new missing from baseline, 7 hash mismatches) | `workflow bundle imports` (ubuntu + windows) green on both. `R315.1` item 2: both gates **DO NOT BLOCK FREEZE** — lint/parity debt carried to R19; Phase-1 GPU (Q4) proves the real templates on L40. |

### 2.3 `R315.1` Disposition of the Phase-0 Red (`#4341/7979817889` ≙ `#5722/7979818709`)

| Tier | Count | Root-cause clusters | Disposition |
| --- | ---: | --- | --- |
| **A — HARM / MUST-FIX** | **29** | Cluster 1 `KeyError: 'dry_run'` in `GenerationFacade._generate_on_target` (**11**); Cluster 2c+2b `astrid.core.gateway.main` `dict.startswith` CLI crash + `placement.py:496` `.endpoint` (**6**); Cluster 3a `_prepare_render_validation` → `None` + `RemotionValidationError` (**8**); Cluster 4b + Cluster 8 `source-overrun` (`test_local_server_run.py` ×2, `test_vibecomfy_ir_bridge.py`, `test_producer_insertion.py[source-overrun]`) (**4**) | Assigned to `fixes` on `#4423` via **`R315.2`**, due **`2026-12-23T07:00Z`**. Freeze waits for the fix; the immutable Phase-1 Freeze tuple is posted after the Tier-A fix (Lead target `07:30Z`). |
| **B — NON-HARM / WAIVED FOR R18 FREEZE** | **~32–36** | Clusters 2a (copy), 2d (parity/metadata), 3b remaining + `test_renderer_parity.py`, 4a (fake ComfyUI model list), 5 (pack-neutrality), 6 (RunPod — paid rented disabled), 7 (`test_timeline_window_cut_survives.py` wheel-CI path bug), 8 remaining (`requirements_preview`, Darwin audit count) | **Carried to R19 (Plan 91)**; recorded on the R18 known/unproved ledger. Does not block Freeze. |
| `astrid-runtime@ee56b544` | **1** | `tests/test_skip_registry.py` expired 14-day xfail dates | **WAIVED / NON-HARM** — R18 known ledger; refresh carried to R19. |
| `VibeComfy@56b51439` | **2 gates** | `make strict-ready` (70 `v26_shape`), `canonical-parity --all` | **DO NOT BLOCK FREEZE** — lint/parity debt carried to R19. `R315.1` item 2 directs direct `pytest` on `VibeComfy@56b51439` (bypassing `make strict-ready`) to establish whether any real pytest regressions exist vs R17; that run is **in progress / pending this tick** (R17→R18 delta is only 6 test files: 4 new — `test_model_assets`, `test_multi_output_attribution`, `test_node_approvals`, `test_nodes_resolve`; 2 touched — `test_runtime_run`, `test_unresolved_model_name`). No `TOOL-FAULT`. |

**Backlog note:** an org-wide GitHub Actions backlog >80 min holds every candidate push run (`astrid-agent@507f4b21` `51239782555`/`51239782702`; `astrid-app@c3197035` `51239789467`/`51239789562`/`51239789376`), so no fresh `baseline-diff` exists for `R315.1` item 4(a); the delta above rests on the completed pre-/at-#970 runs.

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

**`R315.1` item 3 locked verdicts:** *safe-to-retire (squash-merged, no R18/R19 work)* = Agent `plan-66` (`#811`), `plan-90` (`#809`; keep `task/90/*`), `plan-116` (`#797`), Runtime `plan-125*`/`plan-128*` (`#169`), scratch refs. *DO NOT DELETE — carried to R19 (`#5140`)* = `VibeComfy plan-116` (`dcedfdeb39`), `plan-67`, `plan-121`, Agent `plan-125-ea-2f` (`cc71e23c1d`, confirms `R314.1` that `EA-2g` is absent everywhere), `plan-126`, Agent/App `plan-128`, `plan-132`.

---

## 4. Open PRs & Ruling Refs (Observed `2026-12-23T05:05Z`)

| Ref | Head | State | Detail |
| --- | --- | --- | --- |
| `astrid-dev#5728` | `0ff084dc842cf8d7db5bac9a5b2eb3300bdab5fb` → this commit | **OPEN DRAFT (rolling evidence PR)** | `releases/18/checks.md`; the single SHA-keyed Phase-0/Phase-1 evidence vehicle. Never carries product code. |
| `astrid-dev#5718` | `6dfa164b4a189e263f93ecbbf11065dc8002dc71` | **OPEN, `MERGEABLE`, auto-merge ARMED** (`03:17:38Z`), **BLOCKED** on `documentation-tests` (`51235835219` queued; 20/33 green) | Plan 138 lane evidence → `astrid-dev` main; the single remaining gate before R18 Freeze for the timeline-fit lane. |
| `astrid-runtime#184` | `6457787ca5e01b1b98700d868b896e98a693b6cd` | **OPEN, `MERGEABLE` (conflict-free), `UNSTABLE`**, no auto-merge; run `51247086287` **queued** (13/13) | Plan 35 Stage-2 → `release/18/main`. `R314.2` `05:15Z` hard cut-line: merge `--no-ff` **only if green** by then; focused proof green (`test_operation_store.py` 23 passed; `+ test_client_parity.py` 27 passed). |
| `astrid-app#538` | `98a86be2ddaa98210f0fb2367354fbc6b7487e57` | **OPEN, `MERGEABLE` (conflict-free), `UNSTABLE`**, no auto-merge; runs `51247859264`/`51247859066`/`51247859130` **queued** (6/6) | Plan 35 Stage-2 → `release/18/main`, re-pinned to Runtime `6457787c`; merges **after** `#184`, only if green by `05:15Z`. Fallback: freeze on the `R314.5` tuple and carry Plan 35 to R19 (`R314.2`). |
| `astrid-agent#890` | — | OPEN draft, `MERGEABLE` | Plan 91 carried to R19 per `R313.4`. |
| `astrid-agent#820` | — | OPEN draft, `CONFLICTING` | Plan 135 friction sweep item. |
| `astrid-dev#5724` | — | OPEN, auto-merge auto-refused (author lacks write access) | Held/superseded into the single atomic `A + B2` Owner-merge records PR (`R314.4`); no merge from this lane. |

**Ruling refs (current):** `R313.2` (R19 carry ack) · `R313.4` (Plan 91 carry) · `R313.5` (superseded by `R314.2`) · **`R314.1`** (`#4341/7979117809` ≙ `#4449/7979121564`, `TF-4` `125/EA-2g` `UNPROVED / HELD`) · **`R314.2`** (`#4423/7979118777`, Plan 35 `05:15Z` cut-line) · **`R314.3`** (`#4869/7979119726`, plan-66 R18-inert) · **`R314.4`** (`#4080/7979120638`, hold/supersede `#5724`) · **`R314.5`** (`#5722/7979122421` ≙ `#4341`, Phase-0 handover + candidate tuple) · **`R315.1`** (`#4341/7979817889` ≙ `#5722/7979818709`, Tier-A/Tier-B split + locked stale-branch verdicts) · **`R315.2`** (`#4423`, Tier-A harm fix assignment, due `07:00Z`).

---

## 5. Qualification Checklist, `R314.1`/`R315.1` Ledger & Staged Phase-1 Inputs

### 5.1 Q1 — Whole-run CI regression diff vs R17 served cut

**Status:** **RED but dispositioned** — 61 `astrid-agent` true R18 regressions split by `R315.1` into **Tier-A harm 29 tests** (→ `fixes` `R315.2`, due `07:00Z`) and **Tier-B non-harm ~32–36** (waived to R19 Plan 91); 1 `astrid-runtime` and 2 `VibeComfy` gates **WAIVED non-harm**. Full cluster detail in §2; disposition table in §2.3. Re-diff of the queued `507f4b21`/`c3197035` push runs fires the moment they complete (`R315.1` item 4(a)).

### 5.2 Q5 — Timeline fit & finish (`R314.1` + `TF-1..TF-4`)

**Ledger line (explicit, per `R314.1` item 3):**

> **`TF-4 · 125/EA-2g` after-commit automatic-preview sub-claim = `UNPROVED / HELD`** — `125/EA-2f..EA-2h` are absent from the R18 candidate (`EA-2g`/`EA-2h` have no branch; even `EA-2f` sits unlanded on the pair-proof branch `625afc464`). **Non-blocking for Freeze; Owner disposition at `PUBLISH`.** Recommended R19 carry of `125/EA-2f..2h`.

| Row | Inputs | Phase-0 status (gated on `#5718` + Freeze) | Phase-1 requirement (post-Freeze) |
| --- | --- | --- | --- |
| **TF-1** · edit and sound | 136 `SWN-4/6/7` (`plans/136-shot-windows-and-sound/tasks.md#installed-sequence`) | **PREPARED** (`#4449`); runs on the frozen candidate only | Editor gesture + retry: both clients, decoded score, linked clap, undo |
| **TF-2** · reviewed archive | 137 `ARC-3b/5a/6` (`plans/137-predictable-timeline-archives/tasks.md#installed-transfer`) | **PREPARED** (`#4449`) | App + SDK transfer incl. CLI selection, changed transcript, wrong bytes of identical length, interruption |
| **TF-3** · local graphics | 138 `PG-1..PG-4` (`plans/138-portable-producers-in-the-stage/journey.md#local-checks`) | **PREPARED** (`#4449`) | Pins, stale copies, measured resources, admission counts |
| **TF-4** · one film on a clean installation | `TF-1..TF-3` + `PG-5` (`plans/138-portable-producers-in-the-stage/journey.md#joined-replay`) | **PREPARED** (`#4449`) — **runs `TF-1..TF-3` + every non-`EA-2g` `TF-4` check** (import/reopen zero-auto-task, pinned-descriptor refusal, archive integrity, edit/undo, negative controls); the `125/EA-2g` after-commit auto-preview sub-claim is **`UNPROVED / HELD`** (§5.2 ledger line) | Same edited film across both machines; rejected substitutions; no hidden execution |

`journey.md` step 4 is **not** silently edited (`R314.1` item 2). Inputs land via `astrid-dev#5718`.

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

`served_release=17`, `served_app_sha=c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c`, `old_launcher_ref=1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` are resolved; the only unknowns are the frozen `candidate` JSON (`{agent, app, runtime, pinokio, manifest_sha256, artifacts{public/install, public/install.sh, public/install.ps1}}`) and `stopped_path_agent_ref` (must equal the full accepted R18 candidate Agent SHA). Run the row **twice** for timing; read `update-attempt/report.json`, `complete-receipt.json` (errors empty) and `receipt-validation.json` (stage order `admission → … → final_projection`).

### 5.5 Checklist

| ID | Item | Tier | Phase-0 Status (`2026-12-23T05:05Z`) | Phase-1 Requirement (Post-Freeze) |
| --- | --- | --- | --- | --- |
| Q1 | Whole-run CI regression diff vs R17 served cut across all repos | 1 | **RED, dispositioned** — Tier-A 29 (→`fixes` `R315.2`, `07:00Z`) / Tier-B ~32–36 waived to R19; runtime + VibeComfy waived non-harm (§2.3) | 0 new regressions vs R17 by test ID on the frozen tuple |
| Q2 | Fresh install & engine readiness (local CPU refusal, existing targets) | 1 | **STAGED** (§5.4) — home workspace is coordination only | Hosted/clean installed proof on frozen candidate |
| Q3 | Update from R17 → R18, forced rollback, re-update; Plan 30 Ubuntu 22.04 / Debian 12 systemd | 1 | **STAGED** (§5.4) — served tuple resolved | Run `journey.yml` (`update_rollback_only=true`) twice on frozen tuple + Plan 30 older-Linux systemd proof |
| Q4 | Portable generation (Plans 32, 12, 133): refusal before spend, Wan2GP + Modal offline/live, paid rented disabled | 1 | **OFFLINE GREEN** — Plan 34 checker 68/68; live cells fenced (early engine smoke done, §6) | Offline + bounded Phase-1 live GPU gate within the `$70` R18 ceiling (`$50` L40 + `$20` grant) on frozen SHAs |
| Q5 | Timeline fit & finish (Plans 136–138: `TF-1..TF-4`) | 1 (cut-line independent per `releases/18.md`) | **PREPARED** — `R314.1` discharged; `TF-4 · 125/EA-2g` recorded `UNPROVED / HELD` (§5.2) | Installed replay `TF-1..TF-4` on frozen candidate |
| Q6 | Save/reopen, Agent writes open in App, render/export no-harm vs R17 | 1 | **STAGED** (§5.4) | Installed parity/render proof on frozen candidate |
| Q7 | Steerable Motion (Plans 140–143, 107) | 3 (carried to R19 per Owner `Option A + B2`) | **CARRIED TO R19** (`#4341/7978684858`) | N/A for R18 unless Lead/Owner restores scope |
| Q8 | Plan 135 friction sweep fixed-checks & Plan 85 non-gating speed baseline | 2 | **NOT RUN** | Regression check on frozen candidate (non-gating) |
| Q9 | Exact frozen manifest, SHA-256 artifacts, harm verdict & Owner exact-SHA GO | 1 | **PENDING FREEZE** (`#4341` sole authority; post-Tier-A target `07:30Z`) | One-page verdict delivered to `#4341` |

---

## 6. Early `steerable_motion` / `h3_av` Modal GPU Smoke Proof (Directive `#5722/7979690111`)

Evidence: [`evidence/gpu-validation/2026-12-23-507f4b21-h3av-smoke.md`](evidence/gpu-validation/2026-12-23-507f4b21-h3av-smoke.md) (executed by `H3AvModalWorker`).

**Verdict: PASS** — engine, custom nodes and an end-to-end H3 audiovisual graph run correctly on real Modal GPU at the candidate SHAs.

| Item | Value |
| --- | --- |
| GPU | **NVIDIA L40S**, `46,068 MiB`, driver `620.70.10`, CUDA `13.0`, `torch 2.10.0+cu130` |
| ComfyUI | `0.36.0`, `1,037` node classes; commit `6bfaacc67c2103481e5f0c84d75257cd0581d86a` (matches pin) |
| Custom nodes | H3-Motion-Context-MultiRef `361624fb…` + VideoHelperSuite `4ee72c06…` (both match pins; all 22 declared classes present; identical declarations in `astrid-agent` and `Steerable-Motion`) |
| Modal apps (3, all PASS) | `ap-epFbJuhTxwbpQk6PablPqz`, `ap-YJ5JlmCORvVOCaFyr74Nds`, `ap-lqvaQzQGEhHCxfgCqaXB96` (boot 15.1–15.7 s; generation 38.1–40.5 s) |
| Real AV output | `428,951 bytes`, `h264 608x352 73 frames 3.0417 s + aac 3.040 s`, sha256 `b4f5b81c3b44425be6b2a038bc5fe51e8c96e6dd8ffd8cdb901ca6eeb3b068be` (runs 1–2 byte-identical at `428,859 bytes`, sha256 `3ff6d384…`) |
| Exact billed spend | **`$0.1276` USD** = `0.64 %` of the `$20` acceleration grant; **`$50` Phase-1 L40 reserve untouched at `$0.00 / $50`**; total remaining R18 GPU headroom **`$69.87 / $70`** |
| Cleanup census | **3 stopped / 0 active containers**, volume `astrid-r18-h3av-weights` intact, 4 pre-existing apps untouched, `astrid-dev` worktree clean |

**Non-blocking defects surfaced (actionable for Phase 1):**

- **`F-A` — node provenance mis-declaration.** `MiniMaxH3ReferenceToVideo` and `MiniMaxH3SigmaShift` are declared as classes of `ComfyUI-H3-Motion-Context-MultiRef@361624fb` in **both** `astrid-agent` (`astrid/packs/h3_av/shared/generation.py:254`) and `Steerable-Motion` (`h3/generation.py`), but core ComfyUI `comfy_extras.nodes_minimax_h3` actually provides them. Graph execution is unaffected; any provenance assertion that maps these two classes to the custom source misattributes them (Plan 140 SM-8 / Plan 116 receipt projection).
- **`F-B` — VibeComfy pin drift on the Modal worker image.** `astrid-agent@507f4b21:astrid/packs/cloud_tools/modal_worker.py:318` clones VibeComfy at `861ce4f2593d3cfc086a72e4922dfdf99815a34c` — **6 commits behind** the release pin `d9cdf4dd753df61619ce420feb77793715e5018b` — missed by `effd1f701` and locked in by `tests/packs/cloud_tools/test_modal_worker.py:579`. Actionable for the Phase-1 `--placement modal` cell.

Claims left unproven by this smoke (engine/graph layer only; not the `--placement modal` product path, not the full `gpu-validate.md` matrix) are enumerated in §8 of the evidence file.
