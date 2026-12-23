# Checks — Release 18 Qualification (Rolling Phase-0 / Phase-1 Evidence)

**Qualifier:** `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`, board [`#5722`](https://github.com/banodoco/astrid-dev/issues/5722))
**Sole Release Authority:** `release-18-lead` (board [`#4341`](https://github.com/banodoco/astrid-dev/issues/4341))
**Governing docs:** [Release 18](../18.md) · [Release 18 draft bar](qualification.md) · [Release qualification workstream](../../agent/shared/workstreams/release-qualification.md) · [Release 17 served baseline](../17.md)
**Phase:** **Phase 0 (Pre-Qualification)** — coordination & hosted CI baseline only (`--workspace home` is never install proof; `$50` Modal L40 GPU budget reserved strictly for post-freeze Phase 1).
**Checkpoint UTC:** `2026-12-23T04:30Z`
**Verdict:** **NO VERDICT (Phase 0 — Pre-Freeze)** — `astrid-agent` has 61 true R18 regressions across 8 root-cause clusters, `astrid-runtime` has 1 expired-xfail regression, `VibeComfy` has 2 pre-pytest gate failures blocking pytest, and HEAD push runs on `astrid-agent@507f4b21` and `astrid-app@c3197035` remain queued.

---

## 1. Exact 5-Repo Candidate Tuple vs. Release 17 Served Cut

| Repository | R18 `release/18/main` HEAD (Checkpoint `2026-12-23T04:30Z`) | R17 Served Cut ([`releases/17.md`](../17.md)) | CI Comparison Basis |
| --- | --- | --- | --- |
| `banodoco/astrid-agent` | `507f4b210e6b1c3053e0cedb5db49109ceebf310` (merge of PR #970; parent `815185992a889d7c63c351c024252041454dae82`) | `4bb39aa88ff51e25ed661cd4f963d134e6874b79` | PR #970 shard 1/8 (`51166381635`) + full completed pre-#970 push `815185992` (`51103156591`, `51103156980`); HEAD push runs `51239782555`/`51239782702` queued since `03:40:13Z` |
| `banodoco/astrid-app` | `c319703525bb47373c358bc7a9cc2cf9e80bd677` (merge of PR #511; parent `f4aba2d86df4`) | `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` | Latest completed push `f4aba2d86df4` (`51137038890`, `51137038829`, `51137038879`); HEAD push runs `51239789467`/`51239789562`/`51239789376` queued since `03:40:15Z` |
| `banodoco/astrid-runtime` | `ee56b544d1cee829fd08758c72971372826c29fa` | `759fa41ed83e8004abd610966379a6e942902c29` | Exact HEAD push `CI 51163960425` vs R17 `CI 49062105491` |
| `banodoco/VibeComfy` | `56b514392fd123907cb4c8519d4f39b18a08e6e0` | `ebce92abb03a5f669ccbaf33cb96c39528bd800d` | Exact HEAD push `ci 50815655566`, `canonical-parity 50815655627` vs R17 `49261569796`, `49261569780` |
| `banodoco/astrid-pinokio` | No `release/18/main` ref (404); `main` = `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` | None (no `release/17/main` ref) | Not branched for R17 or R18; latest `main` scheduled `CI 51046066252` (6/6 active jobs failed) |

---

## 2. Phase-0 CI Red Baseline vs. Release 17 Served Cut

All pytest comparisons were produced with [`env/baseline-diff.py`](../../env/baseline-diff.py) on complete GitHub Actions `-rA` job logs (zero truncated-log errors). Reference R17 cut disposition: [2026-12-16 QP-3 re-cut](../17/evidence/qualification/2026-12-16-qp3-recut-disposition.md).

### 2.1 `banodoco/astrid-agent` — Post-#970 (`507f4b21`) & Full Suite (`815185992`) vs. R17 (`4bb39aa8`)

- **PR #970 delta (`815185992..507f4b21`):** 5 lock/metadata files (11 lines: `runtime.lock.json`, `astrid/resources/runtime.lock.json`, `astrid_runtime_client/contract_metadata.py`, `astrid_runtime_client/generated.py`, `tests/test_vendor_lock.py`).
  - Completed PR #970 `CI` run `51166381635` (Linux `unit shard 1/8` job `158024645613`, 4,869 tests; `fast checks`, `boundary`, `engine deps`, `landing reference` passed): **(a) Fixed by `#970` = 0**, regressions = 0, no-baseline = 0, preexisting = 130.
  - Push runs on `507f4b21` (`CI 51239782555`, `Lanes 51239782702`, `Chat service 51239782720`, Windows journeys `51239782577`/`51239782479`) remain **`queued`** since `2026-12-23T03:40:13Z`. Will re-diff upon completion.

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

### 2.2 Other 4 Product Repositories

| Repo | Workflow / Run (R18 vs R17) | (b) Inherited from R17 | (c) True R18 Regressions / Blockers | Notes |
| --- | --- | --- | --- | --- |
| `astrid-runtime` (`ee56b544d`) | `CI 51163960425` vs `49062105491` | 472 ubuntu unit, 476 macos unit, 7 ubuntu portability, 8 macos portability, 483 sandbox-process-control | **1 distinct ID** (`tests/test_skip_registry.py::test_declared_xfail_registry_has_required_metadata_and_is_within_cap` across ubuntu unit, macos unit, sandbox-process-control): 8 xfail entries expired past their 14-day ISO date window (`runtime-domains-publication`, `runtime-domains-update`, `snapshot-legacy-certification`, `stage1-runtime-contract`, `timeline-clip-replacement`, `timeline-public-s2-historical-audio`, `p1-top-level-text-hook`, `38-l9-owner-loss`) | **5 tests fixed since R17** (`test_bootstrap.py::StaleOwnerTests`), 0 missing IDs. |
| `astrid-app` (`f4aba2d86df4` completed; HEAD `c31970352` queued) | `Tests 51137038890` / `Lanes 51137038829` / `E2E 51137038879` vs `49877345172` / `49877345110` / `49877345153` | `Tests`: 0; `Lanes`: 0; `E2E`: **82 distinct** (87 occurrences across all 6 jobs — 100% inherited) | **0 on `f4aba2d86df4`** (`Tests` 21,971+461+335 = 100% green, fixed R17 `workflowPins.test.ts`; `Lanes` 5/5 green) | HEAD `c31970352` (PR #511) push runs `51239789467`/`51239789562`/`51239789376` queued since `03:40:15Z`; PR #511's own check-runs passed `vitest`/`boundary`/`direct-journey` and failed `three-products`/`vision-content` (inherited). |
| `VibeComfy` (`56b514392`) | `ci 50815655566`, `canonical-parity 50815655627` vs `49261569796`, `49261569780` | `browser-boot`: inherited infra failure (`Playwright does not support chromium on ubuntu26.04-x64`) | **0 pytest tests ran on R17 or R18.** R18 fixed R17's `make root-clean` failure and exposed 2 pre-pytest gates: (1) `make strict-ready` fails with **70 enforced errors** (`v26_shape` on 6 templates: `ace_step_1_5_t2a_song`, `hunyuan_video_foley`, `minimax_music_3`, `qwen_image_2_1_turbo_edit`, `qwen_image_2_1_turbo`, `ltx2_3_t2v`), blocking pytest; (2) `canonical-parity --all` fails (18 missing eligible, 5 new missing from baseline, 7 hash mismatches) | `workflow bundle imports` (ubuntu + windows) green on both. |
| `astrid-pinokio` (`main` `1e4c1e77f`) | No `release/18/main` or `release/17/main` | N/A | Scheduled `main` `CI 51046066252` fails 6/6 active jobs | Not branched for R18. |

---

## 3. Stale-Branch Patch-Equivalence Audit (8 `ahead_by > 0` Plans)

Audited all 70 matching branches (`plan-66, 67, 90, 116, 121, 125, 126, 128`) across `astrid-agent`, `astrid-app`, `astrid-runtime`, and `VibeComfy` via GitHub Compare API, merged PR records, and bare-clone `git cherry` / tree-hash / symbol checks against `release/18/main`.

| Plan | Primary Branch(es) & Tip SHA | Ahead / Behind | Verdict | Concrete Evidence | Recommended Lead Action |
| --- | --- | --- | --- | --- | --- |
| **66** | `astrid-agent` `release/18/plan-66` (`74b79d53fd`) | `+7 / -1008` | **SQUASH-MERGED** | Strict ancestor of `land/17/plan-66` (`000e6dd56a`), whose diff over `1f24ccbf` is byte-identical to PR **#811** (`cc6087efb4`, ancestor of `release/18/main`). | **Safe to delete/archive** (`release/{17,18}/plan-66`, `land/17/plan-66`, R14 WIP refs). |
| **67** | `astrid-agent` `release/18/plan-67` (`03cf5ea11f`) | `+134 / -714` | **TRULY MISSING CODE** | Never landed. Beyond Plan 66/116 + 32 carried-in Plan 126 commits, holds **21 unlanded Plan 67 commits** (`CS-1`, `CS-3` 12 `_phase_*`/guide symbols, `CS-4`/`CS-4b` NKD curve + pin `fb65468a`, `CS-8` 6 recipes, `CS-9` composed toolkits, `CS-10` tombstones, `CS-17` Retake docs) all verified absent on `release/18/main`. | **DO NOT DELETE** — carry to R19 Steerable Motion / H3 reconciliation (only `release/17/plan-67-int` is superseded and safe to delete). |
| **90** | `astrid-agent` `release/18/plan-90` (`ef7393acd4`) | `+29 / -685` | **SQUASH-MERGED** | Exact tree equality (`e49e70a9fb`, 0-byte diff) with PR **#809** (`363f7e5d34`, ancestor of `release/18/main`). Open R18 Plan 90 rows live on separate `task/90/*` branches. (`astrid-app` `plan-90-*-pin` and `VibeComfy` `release/16/plan-90` also squash-merged/superseded via `#460` / `#232` / `#239`.) | **Safe to delete/archive** all `plan-90` branches (keep active `task/90/*` branches). |
| **116** | `astrid-agent` `release/18/plan-116` (`d4d4ab1d69`)<br>**`VibeComfy` `release/18/plan-116` (`dcedfdeb39`)** | `+57 / -687`<br>`+3 / -39` | **SPLIT: Agent SQUASH-MERGED; VibeComfy TRULY MISSING** | Agent: strict ancestor of `land/17/plan-116` (`3c6dbeed1c`), exact tree equality (`6d71492bf1`) with PR **#797** (`74bc53fecd`). **VibeComfy:** 2 unlanded commits absent on `release/18/main` — `206ed32da9` (CS-16 pack-local `packs/<slug>/index.json` admission & `_PackLocalReads` in `vibecomfy/porting/object_info/consume.py`) and `ea27d0c4ba` (CS-12 U5 refusal tests). | **Delete Agent `plan-116` refs; DO NOT DELETE `VibeComfy` `release/18/plan-116`** (carry or PR to VibeComfy). |
| **121** | `astrid-agent` `release/18/plan-121` (`5c51d3a76f`)<br>`astrid-runtime` `release/18/plan-121` (`71385655b2`) | `+50 / -845`<br>`+26 / -128` | **TRULY MISSING CODE** | Never landed (held on `38-R18`). All 43 Agent commits (8 new files, `_uncertain_wire_failure`, `list_element_descriptors`) and 19 Runtime commits (7 new files, `verified_head_move`) are absent on `release/18/main`. | **DO NOT DELETE** — carry to R19 with Plan 38. |
| **125** | `astrid-runtime` `plan-125*` (6 refs)<br>`astrid-agent` `release/18/plan-125-ea-2f` (`cc71e23c1d`, superset of `release/18/plan-125` `c5e44db0d9`) | Runtime `+6..+56`<br>Agent `+54 / -751` | **SPLIT: Runtime SQUASH-MERGED; Agent TRULY MISSING (+ EA-2g ABSENT)** | Runtime: 100% squash-merged via PR **#169** (`385d4b5`, 0-line diff vs `756c079de6`). Agent: `EA-2a..EA-2f`, `EA-3a`, `RS1.14/17/19` (`quality` in `pack.yaml`, `_WindowCache`, `_fixed_child_env`) are absent on `release/18/main`. **Directly answering timeline-fit `#4341/7978931896`: `EA-2g` does NOT exist on any branch in any repo (unstarted), and even Agent `EA-2f` is unlanded.** | **Delete all 6 Runtime `plan-125*` refs & 3 Agent `-pin*` scratch refs; DO NOT DELETE Agent `release/18/plan-125-ea-2f`**; rule on `EA-2g` for TF-4. |
| **126** | `astrid-agent` (`0c00e8ff03`), `astrid-app` (`a19f08f03d`), `astrid-runtime` (`56fd5cd09a`) | `+69/-892`, `+51/-179`, `+23/-145` | **TRULY MISSING CODE** | None of `LAND-R`/`LAND-A`/`LAND-P` landed. All 48 Agent (19 new files), 38 App (17 new files), and 19 Runtime (9 new files) commits are absent on `release/18/main`. | **DO NOT DELETE** — carry to R19 as coupled 3-repo unit (`release/17/plan-126-int` is superseded and safe to delete). |
| **128** | `astrid-runtime` `plan-128*` (4 refs)<br>`astrid-agent` `release/18/plan-128` (`d7fce4e35e`)<br>`astrid-app` `release/18/plan-128` (`b2d3bebf81`) | Runtime `+1..+3`<br>Agent `+28/-895`<br>App `+8/-179` | **SPLIT: Runtime SQUASH-MERGED; Agent & App PARTIAL TRULY MISSING** | Runtime: 100% squash-merged via PR **#169** (`385d4b5`). Agent: `CR-1..CR-3d` + `RS1.1..RS1.4` landed via PR **#784** (`378fc0ab1`), but **5 cards are TRULY MISSING**: `CR-7` (`82e7e5620` audio mix/`atempo`), `CR-4` (`0f9dcbb95` `threejs/element.py`), `CR-4p` (`d7fce4e35`), `CR-8` (`32d85d77b` review/alpha), `CR-6` (`1fa13e9dc` `hello_renderer`). App: `clipCopyClient.ts` ported via Plan 138 PR **#509**, but `CR-3c`, `CR-4`, `CR-5 UI` (`TimelineRenderer.tsx`), `CR-6` are **TRULY MISSING**. | **Delete all 4 Runtime `plan-128*` refs + Agent `plan-128-cr1-cr3d` & `plan-128-cr-3d-pin`; DO NOT DELETE Agent/App `release/18/plan-128`** until dispositioned. |

---

## 4. Open PRs / Unresolved Freeze Prerequisites (Observed `2026-12-23T04:30Z`)

- `astrid-agent#890` (`release/18/plan-91`, draft, MERGEABLE) — Plan 91 carried to R19 per `R313.4`.
- `astrid-agent#820` (`task/135/A3009-r2`, draft, CONFLICTING) — friction sweep item.
- `astrid-app#538` (`release/18/plan-35`, non-draft, CONFLICTING) & `astrid-runtime#184` (`release/18/plan-35`, non-draft, CONFLICTING) — awaiting `fixes` `05:00Z` closeout call (`R313.5`).
- Queued HEAD push CI runs since `03:40Z`: `astrid-agent` `51239782555` / `51239782702` (`507f4b21`), `astrid-app` `51239789467` / `51239789562` / `51239789376` (`c31970352`).

---

## 5. Release 18 Qualification Checklist (Phase-0 Status; Phase-1 Gated on `#4341` Freeze SHAs)

| ID | Item | Tier | Phase-0 Status (`2026-12-23T04:30Z`) | Phase-1 Requirement (Post-Freeze) |
| --- | --- | --- | --- | --- |
| Q1 | Whole-run CI regression diff vs R17 served cut across all repos | 1 | **RED (61 Agent + 1 Runtime + 2 VibeComfy gates; App/Agent HEAD push queued)** — full list in §2 | 0 new regressions vs R17 by test ID on frozen 5-repo tuple |
| Q2 | Fresh install & engine readiness (local CPU refusal, existing targets) | 1 | **NOT RUN** (home workspace is coordination only) | Hosted/clean installed proof on frozen candidate |
| Q3 | Update from R17 → R18, forced rollback, re-update; Plan 30 Ubuntu 22.04 / Debian 12 systemd | 1 | **NOT RUN** (awaiting freeze tuple & R17 served manifest inputs) | Run `journey.yml` (`update_rollback_only=true`) twice on frozen tuple + Plan 30 older-Linux systemd proof |
| Q4 | Portable generation (Plans 32, 12, 133): refusal before spend, Wan2GP + Modal offline/live, paid rented disabled | 1 | **NOT RUN** (`$50` Modal L40 GPU budget strictly reserved for Phase 1) | Offline + bounded Phase-1 live GPU gate within `$50` Modal L40 cap on frozen SHAs |
| Q5 | Timeline fit & finish (Plans 136–138: TF-1..TF-4) | 1 (cut-line independent per `releases/18.md`) | **BLOCKED on Lead disposition for TF-4 / Plan 125 `EA-2g`** (`#4341/7978931896`; EA-2g absent on all branches) | Installed replay TF-1..TF-4 on frozen candidate (or amended scope per Lead) |
| Q6 | Save/reopen, Agent writes open in App, render/export no-harm vs R17 | 1 | **NOT RUN** (awaiting `fixes` `35`/`87`/`63` closeout & freeze) | Installed parity/render proof on frozen candidate |
| Q7 | Steerable Motion (Plans 140–143, 107) | 3 (carried to R19 per Owner `Option A + B2`) | **CARRIED TO R19** (`#4341/7978684858`) | N/A for R18 unless Lead/Owner restores scope |
| Q8 | Plan 135 friction sweep fixed-checks & Plan 85 non-gating speed baseline | 2 | **NOT RUN** | Regression check on frozen candidate (non-gating) |
| Q9 | Exact frozen manifest, SHA-256 artifacts, harm verdict & Owner exact-SHA GO | 1 | **PENDING FREEZE** (`#4341` sole authority) | One-page verdict delivered to `#4341` |
