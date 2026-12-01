# Items — Release 16 friction sweep

**Standing task:** SW-1

This board is the sweep's one record of each item. The [sweep workstream](../../agent/roles/manager/sweep.md#the-board) defines checks, routes and states. Authority is in [plan.md](plan.md) and [inputs.md](inputs.md).

## Intake

Two sources, both triaged on 29 November 2026:
- **The *Into the Minkhole* run.** Building the film as a real Release 16 timeline surfaced 26 frictions, against astrid-agent `4e805b23`, astrid-runtime `643169e` and astrid-app `50c65a1`. Their causes are in the run's triage notes; I1–I16 below come from it.
- **The astrid-dev issue sweep.** 154 open `bug`, `observation`, `usertest` and `release:16` issues, triaged by [Triage](../../agent/shared/workstreams/triage.md). Its rows join this board after SW-0c.

## Check rule

As the sweep workstream says. All work lands on the project branch `release/16/plan-112`, never on `release/16/main`. That branch reaches `release/16/main` once, by the plan PR, when the plan is done. Product checks run in a scratch worktree:
- **Red:** the item's tests run against the base code, the commit `release/16/plan-112` was cut from, and must fail.
- **Green:** the same tests run on `release/16/plan-112` after the item's task branch is merged, and must pass.

Python checks use one virtualenv holding astrid-runtime and astrid-agent. Node checks use Node 20.19.4.

## Waves

**Wave 1** covers the fixes already made during the run: I1–I16, plus target I17. Base: astrid-agent `4e805b23`, astrid-runtime `59a4bb28`, astrid-app `50c65a1`, which are each repository's `release/16/main` when `release/16/plan-112` was cut on 29 November 2026. Red and green results, recorded as the wave runs. Pushed: astrid-agent `release/16/plan-112` at `34c71c5f`, astrid-runtime at `a268ad20`, astrid-app at `9b66ffab`.

| Item | Red (tests on the base code) | Green (on `release/16/plan-112` after merge) |
| --- | --- | --- |
| I1 | red: 3 failed | green: 4 passed |
| I2 | red: 2 failed | green: 2 passed |
| I3 | red: 1 failed | green: 1 passed |
| I4 | red: 3 failed | green: 3 passed |
| I5 | red: (with I4) | green: (with I4) |
| I6 | red: 7 failed | green: 7 passed |
| I7 | red: 1 failed | green: 1 passed; node 12/12 |
| I8 | red: (with I7) | green: node 12/12 |
| I9 | red: 5 failed | green: 5 passed |
| I11 | red: no test on base | green: 53 passed; 4 env failures also on base |
| I12 | red: (with I11) | green: (with I11) |
| I13 | red: (with I11) | green: (with I11) |
| I14 | red: 3 failed of 65 | green: 65/65 |
| I10 | red: 1 failed, 132 passed | green: 133 passed |
| I16 | red: collection errors (its tests need the new code) | green: 307 passed with I16-fix and I17a; the Node-registry test was made independent of the environment (`task/112/I16-fix`) |
| I15 | red: (with I14) | green: docs checks pass |

The Runtime comparison was done by Codex Luna on 29 November 2026: no failure occurs only on the plan branch. The shared failures are environmental: Remotion package containment, and `Operation not permitted` in real-bootstrap.

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |
| I17 | 0 | S, manager diagnosis | — | default render took Remotion (over 3 min); forced FFmpeg succeeded in 56 s | — | [record](attempts/I17.md#attempt-0) |
| I17 | 1 | X, Claude Sonnet | `task/112/I17-a1` | routing green live; speed red (58.7 s) | kept, split into I17a and I17b | [record](attempts/I17.md#attempt-1) |
| I17b | 1 | N, Codex Luna | `task/112/I17b-a1` | blocked by I18 | instrumentation patch kept | [record](attempts/I17b.md#attempt-1) |
| I17b | 2 | N, Codex Luna | `task/112/I17b-a2` | task 15.6–17.1 s (meets); command 23.4–25.0 s (red) | kept, not merged (on hold) | [record](attempts/I17b.md#attempt-2) |
| I18 | 0 | S, manager diagnosis | — | `tasks clear` unresolved | — | [record](attempts/I18.md#attempt-0) |
| I18a | (part of I18) | The stuck judge, the confirmed clear, and hints 1–4 | runtime lifecycle | S | astrid-runtime `runtime_protocol/stuck_task.py`, `astrid_runtime/task_clear.py`, `lifecycle.py`; astrid-agent `domain_tasks.py`, `autobootstrap.py`; `task/112/I18-a1`, `task/112/I18-agent` | `pytest tests/test_tasks_clear.py tests/test_lifecycle_refusals.py tests/test_local_worker_composition.py tests/test_stuck_task_confirmation.py`, and agent `tests/v10/test_stuck_task_hints.py` | 1 | verified |
| I18b | (part of I18) | The agent's vendored Runtime client pins the old contract digest, so the CLI refuses the new Runtime | contract pin | N | astrid-agent `astrid_runtime_client/`; `task/112/I18b` | `python -m astrid status` against the plan-branch Runtime prints `runtime: ready` | 1 | verified |
| I18c | (part of I18) | Boot recovery settled the attempt but left its `cancel_requested` task stuck for good | runtime lifecycle | N | astrid-runtime `runtime_protocol/store.py` boot recovery; `task/112/I18c` | `pytest tests/test_stuck_task_confirmation.py`, plus live: the stuck task is `cancelled` after a reboot and `restart` succeeds | 1 | verified |
| I18 | 1 | X, Codex Terra | `task/112/I18-a1` | (c) green; (a), (b) and (d) open | kept | [record](attempts/I18.md#attempt-1) |
| I18 | 2 | S, Codex Sol | `task/112/I18-a1` | no safe automatic proof exists | evidence tests kept | [record](attempts/I18.md#attempt-2) |
| I16 | fix | N, Codex Luna | `task/112/I16-fix` | 4/4 with and without Remotion | kept | the test stubbed the registry check |
| I17a | #2293 | **Routing.** The default `timelines render` picks the renderer by availability in the generic host, not by content | render | X | astrid-agent `astrid/core/rendering/routing.py`, `generic_host.py` `_route_omitted_selector`; `task/112/I17-a1` | `pytest tests/test_generic_host.py -k omitted_selector_is_chosen_by_the_timeline_content`, plus live: `renderer_selection.selector == rendering.ffmpeg` | 1 | verified |
| I17b | #2294 | **Overhead.** About 46 s of the 58.7 s default render is outside ffmpeg | render | N | to be found; see [attempts](attempts/I17b.md) | A live default render of the film in at most 18 s wall, with 2,500 frames and PSNR of at least 40 dB | 1 | fixing |
| I18 | #759, #1472–#1476, #1501, #1502, #1514 | **Restart deadlock.** A local task whose executor died stays `cancel_requested` for good. `restart` refuses without naming a fix, and `tasks clear` returns `unresolved` | runtime lifecycle | X | astrid-runtime; see [attempts](attempts/I18.md) | The disposable-root life-cycle test (a)–(d) in the [record](attempts/I18.md) | 1 | fixing |

### Plan PRs (1 December 2026)

Opened on the Release 16 Lead's decision on [#2314](https://github.com/banodoco/astrid-dev/issues/2314#issuecomment-7293130918), in this order, each naming its items and proof and stating that CI runs the full suite. The sweep's own proof is in [evidence/wide-comparison-2026-11-30.md](evidence/wide-comparison-2026-11-30.md).

| Order | Repository | PR | Plan head when opened | Merged |
| --- | --- | --- | --- | --- |
| 1 | astrid-runtime | [#147](https://github.com/banodoco/astrid-runtime/pull/147) | `6edc705d` | `1c90c7436` |
| 2 | astrid-agent, with the Runtime lock bump to `6edc705d` | [#713](https://github.com/banodoco/astrid-agent/pull/713) | `b0c63798d` (head at merge `b408d7067`) | `55636b017` (release/16/main) |
| 3 | astrid-app | [#419](https://github.com/banodoco/astrid-app/pull/419) | `c760cd3f4` | `a8f175583` |
| 4 | VibeComfy (F12) | [#225](https://github.com/banodoco/VibeComfy/pull/225) | `0d8faf28` | `aac61ea90` |

All four merged on 1 December 2026 by the Release 16 Lead; the sweep merged none. Agent #713 passed the lead's by-id gate (0 new failing ids on 8 Linux shards; run 46597371683 against base run 46550915757). See [attempts/pr-gating.md](attempts/pr-gating.md) for what moved the head after it was opened.

**Closed with #713:** #1413, #1503, #1504, #1234, #1254, #615, #639, #626, #1394, #1406, #1294. **Kept open, `release:17`:** #1408, #1412, #1433, #1396 (F9 reverted).
**Moved to Release 17:** I4 (reverted from #713, `790757bd2`); the Darwin ids after the waves, the speed-two id and I4's test conflict in [#2456](https://github.com/banodoco/astrid-dev/issues/2456) under `claims left:`; the needs-env items #637, #785, #1397, #966, #1253, #1307, #621, #603 (already `release:17`).

Gate (the lead's): a new red by id against the base blocks a PR, inherited red does not; an item that goes red on a new id is dropped to Release 17 and not repaired. Landing slot Tuesday 1 December 22:00Z. Not merged by the sweep: the Release 16 Lead merges.

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Kept | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | friction #4 | Every video import reports `thumbnail_extraction_failed`. The sub-keys `<key>:thumbnail:upload` and `:ensure` break the Runtime's key grammar, which bans `:` | import | N | astrid-agent `astrid/core/execution/thumbnail_backfill.py` `_child_key`; `task/112/I1` | `pytest tests/core/test_timeline_thumbnail_backfill.py -k obey_runtime_key_grammar` | — | 1 | verified |
| I2 | friction #8 | `timelines show` on a shotless film prints "11 cuts" and lists none; rows print only inside the per-shot loop | timeline show | N | astrid-agent `astrid/sdk/timeline_cuts.py` `render_cut_table`; `task/112/I2` | `pytest tests/sdk/test_timeline_cuts.py -k "no_shots or unsectioned"` | — | 1 | verified |
| I3 | friction #24 | The `export` hint after a render (`media open run:…`) fails, because `media open` cannot resolve runs | render | N | astrid-agent `astrid/packs/timeline/cli.py` `_render_video_handle`; `task/112/I3` | `pytest tests/packs/timeline/test_visualize_export.py tests/v10/test_domain_cli_projects_timelines.py -k "hint or video_handle"` | — | 1 | verified |
| I4 | friction #25 | Render progress shows a wild time-left estimate while warming up (for example "16/2500 · ETA 3m 7s") | progress | N | astrid-agent `astrid/core/cli/task_progress.py`; `task/112/I4` | `pytest tests/core/test_task_follow_progress.py -k warm` | — | 1 | moved to Release 17: reverted from #713 (`790757bd2`), [#2456](https://github.com/banodoco/astrid-dev/issues/2456) |
| I5 | friction #17 | With no transcript, contact sheets flag every narration pause as SILENT and note "no words stored" on every tile | visualize | N | astrid-agent `actions/timeline_visualize/contact_sheet.py`, `filmstrip_cards.py`; `task/112/I5` | `pytest tests/packs/rendering/test_visualize_readable_pages.py -k transcript` | — | 1 | verified |
| I6 | friction #11, #1503 | A missing Remotion install fails with no fix named, and `astrid status` says ready | renderer setup | N | astrid-agent `astrid/core/rendering/_remotion_package.py`, `remotion_runtime.py` `renderer_status`, `gateway/dispatch.py`; `task/112/I6` | `pytest tests/core/rendering/test_remotion_renderer_status.py` | — | 1 | verified |
| I7 | friction #14, #760, #1320 | When the Remotion child dies, the user sees only "renderer lease channel closed". Its stderr is buffered but never read | renderer setup | X | astrid-agent `astrid/core/execution/remotion_host_session.py`; `task/112/I7` | `pytest tests/core/execution/test_remotion_host_session.py -k stderr_tail` | — | 1 | verified |
| I8 | friction #15, #760 | On Linux the shared Remotion browser is looked for in a macOS cache path and never downloaded | renderer setup | N | astrid-agent `remotion/shared-browser.mjs`, `scripts/reshape/remotion_gate.py`; `task/112/I8` | `node --test remotion/tests/shared-browser.test.cjs` | — | 1 | verified |
| I9 | #2295, friction #5 | Directory import takes every file (a stray `order.json` became media), with no filter or dry run. Keys built from basenames collide and break the grammar | import | N | astrid-agent `astrid/sdk/remote.py` `import_directory`, `core/cli/domain_media.py`; `task/112/I9` | `pytest tests/v10/test_media_import_directory.py` | — | 1 | verified |
| I10 | frictions #1, #7, #9, #10, #12, #16, #21, #23 | There is no source-setup page. The skills tell agents to report a `r["data"]["editor_url"]` that no code produces | docs | N | astrid-agent `docs/setup/run-from-source.md`, the timeline and core `SKILL.md`; `task/112/I10` | `pytest tests/test_skills.py`, plus agent-test case `triage`-style probe: a fresh `N` session given only the new page starts a source Runtime with Remotion working | — | 1 | verified |
| I11 | friction #3 | `astrid_runtime run` is silent in the foreground; its log is in the platform log folder, not under `--data-root` | runtime diagnostics | N | astrid-runtime `astrid_runtime/cli.py` `_run_foreground`; `task/112/I11` | `pytest tests/test_foreground.py -k log_path` | — | 1 | verified |
| I12 | friction #13 | Capture validation replaces the real cause with "send it as source_kind cas" | runtime diagnostics | N | astrid-runtime `runtime_protocol/capture_validation.py`; `task/112/I12` | `pytest -m integration tests/test_capture_claim_identity.py -k underlying_cause` | — | 1 | verified |
| I13 | #759 | "An older Astrid is still running" gives no reason and no command | runtime diagnostics | N | astrid-runtime `astrid_runtime/identity.py`, `bootstrap.py`; `task/112/I13` | `pytest tests/test_bootstrap.py tests/test_real_bootstrap.py -k "refus or identity"` | — | 1 | verified |
| I14 | friction #18 | `dev:local` refuses when the Runtime and agent share one virtualenv | editor setup | N | astrid-app `scripts/dev-local-workspace-options.mjs` `resolveRuntimeCommand`; `task/112/I14` | `node --import tsx --test scripts/dev-local-workspace.test.mjs` | — | 1 | verified |
| I15 | frictions #12, #21 | The README says Node 20.19+ while the renderer pins exactly 20.19.4. The chat panel's opt-in is undocumented, and 503s look like failures | docs | N | astrid-app `README.md`; `task/112/I15` | `npm run check:contract-surface-map` and `node scripts/quality/check-docs-maturity-sync.mjs` | — | 1 | verified |
| I16 | #2293, frictions #25, #26 | The FFmpeg backend refuses SDK-built timelines: hold+from/to, `clipType: audio`, and a 1e-9 epsilon. The router sends any film with audio to Remotion | render | X | astrid-agent `renderers/ffmpeg/support.py`, `command.py`, `run.py`, `actions/render/task_adapter.py`, `timeline_visualize/composed_frame.py`, `ffmpeg_frame_grab.py`; `task/112/I16` (WP1–WP4) | `pytest tests/packs/rendering/test_ffmpeg_sdk_shapes.py tests/packs/rendering/test_render_router.py tests/packs/rendering/test_ffmpeg_concat_copy.py tests/packs/rendering/test_visualize_ffmpeg_frames.py` | — | 1 | verified |
| I17 | #2293, #2294 | **Target.** `timelines render` with no `--backend`, on a media-only film (the 2,500-frame *Into the Minkhole* cut, or a generated fixture of the same shape), must take FFmpeg by default. Today the real film still routes to Remotion | render | X | to be found; see [attempts](attempts/I17.md) | Measured: the default render uses `rendering.ffmpeg`; its render step is at most 2× plain FFmpeg (8.8 s here); the output has exactly 2,500 frames; PSNR is at least 40 dB against the offline reference | — | 1 | red |
| F1 | #1413 | A Runtime timeout is reported as an identity failure because `transport_timeout` is dropped | runtime diagnostics | N | `astrid/sdk/host_bootstrap.py:2180-2187` | A transport timeout keeps its timeout message and does not report an identity failure. | yes (new test) | — | verified (`0f5462f4`, plan branch 30 Nov) |
| F2 | #1503 | A changed Remotion library is reported as not ready | renderer setup | N | `remotion_runtime.py:1350`; `failure_message.py:82` | A changed Remotion library reports the right failure reason. | light (structure, not wording) | — | verified (`ecf6eb53`, plan branch 30 Nov) |
| F3 | #1504 | A range is refused although its values print equal | render | N | `astrid/core/rendering/storage.py:315` | A range whose displayed values are equal is accepted or shows distinct values. | light (structure, not wording) | — | verified (`42e63e49`, plan branch 30 Nov) |
| F4 | #1234 | The error always suggests reinstalling | skills | N | `astrid/runtime_cli.py:435` | The error names a fix that matches its cause. | light (structure, not wording) | — | verified (`694f2bcf`, plan branch 30 Nov) |
| F5 | #1254 | `generate_audio` does not declare its required `FAL_KEY` | generation | N | `astrid/packs/generation/pack.yaml:194` | Pack metadata declares `FAL_KEY` as required. | yes (new test) | — | verified (`fdef7ee7b`, plan branch 30 Nov) |
| F6 | #615, #639, #626 | Schema-v2 and v2a fixtures are stale and fail current validation or selection | test fixtures | N | `test_registry.py` `_write_extension_pack`; `loader.py:169-172`; `tests/core/generation/test_foley_present_not_default.py:31` | Fixtures use the supported schema and Foley template. | no (existing test) | — | verified (`2335dd6ee`, plan branch 30 Nov; schema-v3 fixture and current Foley id; per-test comparison of 300 tests: 0 regressions) |
| F7 | #1394 | `show --json` ignores `--page` and `--page-size` | timeline CLI | N | `domain_timelines.py:970-971`; `timeline/cli.py:1063-1070` | JSON output honors page and page-size arguments. | yes (new test) | — | verified (`45145595f`, plan branch 30 Nov; narrow run 45 files, 0 regressions) |
| F8 | #1406 | Deleting a parent clip is refused while slots are declared | timeline SDK | N | `astrid/sdk/timeline/_delete_commands.py:45-50` | A parent clip can be deleted when its slots are declared. | yes (new test) | — | verified (`392874b74`, corrected; the first merge `cf6804a05` regressed the App golden, found by the per-test comparison) |
| F9 | #1396 | The installed stack lacks an understanding capability hint | capabilities | N | `config/astrid-beta-capabilities.json:1102-1105` | Discover or doctor surfaces the understanding capability. | yes (new test) | — | reclassified: reverted (`b461e01c0`); a contract decision for the owner (attempts/F9.md), release:17 |
| F10 | #1408 | Project-pack authoring does not choose a default folder | project packs | N | `astrid/core/element/project_packs.py:57-58` | Project-pack authoring chooses its default folder. | yes (new test) | — | verified, part 2 only (`555062096`, plan branch 30 Nov); #1408 parts 1 and 3 open, do not close |
| F11 | #621 | Pinokio readiness test uses a flaky one-shot snapshot | tests | N | `tests/test_pinokio_platform_adapter.py:298` | Readiness test passes reliably across repeated runs. | no (repeat run) | — | reclassified: needs-env, moved to Release 17 (label `release:17`, lead decision of 30 Nov); attempts/F11.md |
| F12 | #622 | VibeComfy still includes the v2a Foley template | VibeComfy | N | `ready_templates/audio/hunyuan_foley_v2a.py` | VibeComfy has one Foley template and no v2a file. Release 16 has no VibeComfy Plan 112 branch, so this waits on a brief row. | no (existing test) | — | verified (`37e4010`, VibeComfy plan branch `0d8faf28`, 30 Nov; v2a template deleted, index regenerated without the `vibecomfy_version` side effect; 0 regressions) |
| F13 | #930 (astrid-app) | An image-only timeline never marks preview ready | editor preview | N | `RemotionPreview.tsx:638`; `ReadinessVideo.tsx:50` | An image-only timeline reaches the ready preview state. | yes (new test) | — | verified (`ea74035b7`, astrid-app plan branch 30 Nov) |
| F14 | #1433 (astrid-app) | Editor preview pack load times out under load | editor preview | N | `admitted-elements.ts:23` | Preview pack loading succeeds under load within its time budget. | yes (new test) | — | verified, timeout part only (`7e00357da`, astrid-app plan branch 30 Nov); #1433 stays open |
| F15 | #603 (astrid-dev tooling) | Completion count is read at one commit | astrid-dev tooling | N | `scripts/check_completion.py:58-60` | Completion count reflects the selected commit. | yes (script test) | — | reclassified: a contract decision, moved to Release 17 (label `release:17`, lead decision of 30 Nov); attempts/F15.md |
| F16 | #632 (astrid-dev tooling) | Plan pack passes locally but fails a PR-only check | astrid-dev tooling | N | `scripts/astrid_dev.py:220-221`; `checks.py:729` | The same plan-pack check passes locally and in the PR. | yes (script test) | — | verified (`a69fa962`, astrid-dev plan branch 30 Nov) |
| F17 | #1294 | `os` in `generic_host.py` is the Runtime filesystem adapter; the rename is wide | runtime host | N | `generic_host.py:59` | The adapter has a specific name and host tests pass. | no (refactor) | — | verified (`3693e369e`; sweep-check cannot finish, it starts a Runtime; per-test comparison of 1,057 tests: 0 regressions) |
| V1 | #964 | `_tls_policy.py` is now under `astrid/installer` | installer | N | `astrid/installer/_tls_policy.py` | The moved module passes its checks and the issue can close. | no (demonstration) | — | verified |
| V1 | #1477 | Render hint now prints supported `media open` arguments | timeline CLI | N | `astrid/packs/timeline/cli.py:2521` | The printed hint works and the issue can close. | no (demonstration) | — | verified |
| V1 | #583 | `--inputs-json` now merges `--edit` | generation | N | `astrid/core/generation/cli.py:405-412` | Inputs JSON and edit are both applied and the issue can close. | no (demonstration) | — | verified |
| V1 | #836 | JSON workflow load no longer imports the node library | VibeComfy | N | `b83db46` | JSON workflow load passes without importing the node library and the issue can close. | no (demonstration) | — | verified |
| U1 | #614 | One R12 shard hang is gone; the other was not checked | tests | N | `tests/sdk/test_h3_endpoint_r4.py`; `test_runpod_front_door` | Run both shard cases and classify the result. | after classification | — | reclassified: already resolved by removal (the tests are deleted, Plan 32); #614 closed |
| U2 | #637 | Timeline SDK tests hardcode a Runtime pin; the pin was not traced | tests | N | 133 timeline SDK tests | Trace the pin and decide whether a fix is needed. | after classification | — | needs-env: the hardcoded pin is gone; the 133 tests need a Runtime-enabled run; #637 open |
| U3 | #785 | H3 end-to-end frame coverage test is flaky; cause not located | tests | N | H3 end-to-end tests | Run and trace the failing frame-coverage case. | after classification | — | needs-env: fixed in code (`c37c23048`); the test needs VibeComfy; #785 open |
| U4 | #905 | Register or claim after cleanup ACK has a reproducer not yet run | tests | N | `tests/core/execution/test_host_characterisation_activation_abort.py` | Run the reproducer and classify the result. | after classification | — | reclassified: already fixed by `aa988878`; #905 closed |
| U5 | #926 | Durable log retry returns 409 | runtime | N | Runtime repository; evidence not located | Run the Runtime test and classify the 409. | after classification | — | reclassified: already fixed by `8e8711fd` (Runtime #70); #926 closed |
| U6 | #958 | Durable logs fail first variant settlement with 422 | runtime | N | Runtime repository; evidence not located | Run the Runtime test and classify the 422. | after classification | — | reclassified: already fixed by `8e8711fd` (Runtime #70); #958 closed |
| U7 | #966 | An edit after Saved remains a local draft | editor save | N | App save flow; live evidence needed | Run a live save-race check and classify the result. | no (live) | — | reclassified: needs a live editor; moved to Release 17 (label `release:17`, lead decision of 30 Nov) |
| U8 | #973 | Ten App Vitest cases assert changed contracts | App tests | N | App Vitest suite | Run the ten cases and classify failures. | no (existing test) | — | reclassified: already fixed by `1d650f12d`; #973 closed |
| U9 | #1397 | Action failure prints three tracebacks | diagnostics | N | `astrid/core/pack/entrypoint.py:102` | Trigger an action failure and check its traceback output. | after classification | — | needs-env: error rendering is clean locally; the `sdk.invoke` path needs a Runtime; #1397 open |
| U10 | #935 | Workspace attach hides the doctor diagnosis | runtime | N | `astrid_runtime/workspace.py` | Run the Runtime workspace check and classify the message. | after classification | — | reclassified: already fixed by `740916c6a`; #935 closed |
| U11 | #1412 | Imported video has no resolution; writer not located | import | N | Import writer not located | Import a video and check its stored resolution. | after classification | — | verified, partly (`91acdb3a4`, videos up to 64 MiB); #1412 stays open for larger videos |
| U12 | #1436 | Dry-run preview raises `KeyError` for `_runtime_document` | timeline SDK | N | `astrid/sdk/timeline/commit.py:190` | Run dry-run preview and classify the result. | after classification | — | reclassified: already fixed by `73d9c642e`; #1436 closed |
| U13 | #1507 | Private App init may reject canonical starter tracks | App bootstrap | N | `bootstrapInitialization.ts`; refusal site not located | Run private initialization and classify the starter-track result. | after classification | — | reclassified: a real bug in an initialization guard; a decision, release:17 (#1507) |
| U14 | #2269 | App `amSprite.phase.test.tsx` is red on release/16/main | App tests | N | `amSprite.phase.test.tsx` | Run the test on release/16/main and classify the failure. | no (existing test) | — | reclassified: a cause in the vendored projection (`provenance.json`); fix upstream and re-vendor, release:17 (#2269) |
| U15 | #1253 | Installed release refuses every timeline render | render | N | Live render needed | Run an installed-release render and classify the refusal. | no (live) | — | reclassified: needs an installed release; moved to Release 17 (label `release:17`, lead decision of 30 Nov) |
| U16 | #1307 | Timeline tests fail on release/15 base and need a pinned Runtime | tests | N | Timeline tests; pinned Runtime needed | Run with a pinned Runtime and classify the result. | after classification | — | needs-env: both pairings fail setup on the Runtime lock check; needs a Runtime at the lock commit (#1307 open) |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| Restart deadlock | to file | #759, #1472–#1476, #1501, #1502, #1514; the stuck render on 29 November 2026 | A local task whose executor died stays `cancel_requested` for good: its lease expired, a fresh Runtime boot kept it, and `restart` refuses while any task is busy. So the only way out is to kill the Runtime | structural | discussion → owner |
| Renderer metadata | to file | `storage.py:632` | The storage estimate always records `renderer: rendering.remotion`, whichever renderer runs, so diagnosis reads the wrong renderer | structural | discussion → owner |
| Runtime reports one reason | to file | #575, #582, #591 | A task can be blocked for several reasons, but the Runtime reports only the first | A task can have several blocking reasons | structural | follow-up: cause note, Release 17 |
| Timeline edit scope | to file | #1401, #1403–#1405, #1409, #1430–#1432 | Which edits a shot's own media allows is decided in several places | Define allowed edits in one place | structural | follow-up: cause note, Release 17 |
| Preview against render | to file | #1411, #1433, #1434, #1469 | Editor preview and final render disagree on timing and layout | Make preview and render agree | structural | follow-up: cause note, Release 17 |
| Installer identity | to file | #815, #818, #825 | Install record and launchd label come from HOME, not `--root` | Derive identity from the selected root | structural | follow-up: cause note, Release 17 |
| RunPod lease | to file | #616–#618, #627, #628 | Lease table and claim path each judge the same lease | Use one lease decision rule | structural | follow-up: cause note, Release 17 |
| Runtime environment inheritance | to file | #1728 | Runtime keeps the environment of the command that started it | Decide and document Runtime environment ownership | structural | follow-up: cause note, Release 17 |

## Later

| Entry | Evidence | Why later | Disposition at close |
| --- | --- | --- | --- |
| ~~Restart deadlock~~ moved to I18: it blocks I17b's check | [I17 attempt 0](attempts/I17.md#attempt-0): a task left `cancel_requested` after its pack host died survives a Runtime boot and blocks `restart` | It is a structural Runtime cause, and it belongs with the stuck-recovery cluster (#1472–#1476, #1501, #1502, #1514) | pending |
| Storage estimate names the wrong renderer | `astrid/core/rendering/storage.py:632` always records `rendering.remotion` | It misleads diagnosis but blocks no check | pending |
| Vendored-client parity: `ingest_project_object_stream` has no `OPERATIONS` entry | `tests/stage1/test_vendored_workspace_client_parity_luna.py`: 1 failed, 15 passed, both at base `4e805b23` and after I18b | It is drift from Plan 79 LM-1's streaming change, not caused by this plan; it belongs with Plan 79 | pending |
| ~~Remove the unused per-task audio-mix cache (I17b-3 attempt 1) before I17b lands~~ done in I17b attempt 6 (`37584bc3`) | It never hits live, and the owner decided against a persistent cache on 30 November 2026 | — | done |
| The audio encoder for a render's mix | 6.5 s of a 17.8 s warm render: the native AAC encode of a 104 s mono WAV. `-aac_coder fast` takes 3.8 s but changes the audio ([trace](attempts/I17b.md)) | It is an owner choice about quality | Release 17's sweep, with the owner's choice |
| Render and visualize tasks stay warm: per-task process starts, setup and admission | About 4 s per visualize call and about 11 s of overhead per render remain after the planned work ([next.md](next.md)) | No plan covers it; Plan 92 excludes task execution | [banodoco/astrid-dev#2345](https://github.com/banodoco/astrid-dev/issues/2345), Release 17: a new plan or a wider Plan 92, the owner's choice |
| General speed costs that existing plans own: polling (LS-7), launcher connection (GS-1), first discovery (RA-0b), reads before submit (US-6) | The attempt-6 trace; an evidence note on each task | Each is owned by another plan | Plans 55, 81, 82 and 92 are in Release 17 (owner, 30 November 2026) |
| Visualize's Remotion path: V-e (bundle cache) and V-f (FFmpeg for layered frames) | [next.md](next.md), "Visualize: where the time goes" | Wave 3, after I19a lands | Release 17's sweep, if unfinished at the freeze |
| #607 | `astrid/sdk/generation.py:1793-1795` | Generate cannot reach cloud-only entries; a bigger provider-path change | issue, release:17 |
| #1017 | `generic_host.py:12317-12318` | Non-daemon reconcile thread needs a broader lifecycle fix | issue, release:17 |
| #1238 | `managed_timeline.py:603-617` | One stale asset fails the whole visualize timeline | issue, release:17 |
| #636 | `tests/editing_conformance/test_historical_shared_redo_authority.py:282` | Shared-redo test is order-dependent and needs broader test work | issue, release:17 |
| #1657 | `timelineLocalSaveHandoff.ts:391-392` | Splitting undo availability from inverse submission is a bigger App change | issue, release:17 |
| 64 MiB media cap | Plan 79 LM-2 is not on `release/16/main` | Owned by Plan 79; record evidence there | evidence note on Plan 79 (LM-2 not on release/16/main) |
| #1261 | Cluster report: separate batch-route issue | Needs triage before scheduling | needs triage |
| #1408 parts 1 and 3 | F10 fixed part 2 only: `run-astrid` does not reach `astrid.core.element.cli`; `validate` passes what `admit` refuses and `admit` prints a traceback | Not on the board; the issue must stay open when the plan PR lands | issue, release:17 |
| Optional external capabilities in `discover()` | F9 lists the five `understanding.*` rows from the ledger by prefix; `doctor` says nothing about them | A general rule for every optional external capability is a contract question | issue, release:17 |
| Old project-pack folder | F10 makes authoring follow the Runtime data root; packs authored under the old XDG default are no longer found by default | A migration is a separate decision | issue, release:17 |
| Listener ownership without IPv6 | `scripts/pinokio_platform_adapter.py:797-806` treats a missing `/proc/net/tcp6` as "not the owner"; with `ipv6.disable=1` readiness never succeeds ([F11 attempt 2](attempts/F11.md)) | A separate defect from #621; new items arrive only through Triage | Triage, then an issue (release:17 unless the owner pulls it in) |
| #1433 remainder | F14 fixed the shared timeout budget only: no stage in the error, no Retry control in some failed states, no timestamps in pack-host timeout logs | Not on the board; the issue stays open | issue, release:17 |
| Completion form: a count needs its commit (F15, #603) | The check passes a count that cites only a URL ([F15 attempt 1](attempts/F15.md)) | It changes the completion contract for every plan; the form, its documentation and the check must change together | issue #603 relabelled `release:17`, with the owner's choice of form |
| `discover()` and `doctor` do not name missing optional capabilities (F9, #1396) | Three attempts ([F9](attempts/F9.md)): every place that surfaces the five `understanding.*` rows changes a public contract | The owner chooses: a `doctor` inventory field, advisory rows in `discover()` behind a flag, or documentation only | issue #1396 labelled `release:17`, with the three options |
| Runtime lock in the agent plan PR | The agent plan branch's `runtime.lock.json` pins Runtime `24765710`, 42 commits behind the Runtime plan branch `e9c5fd3` that holds I11-I13, I18 and the other Runtime work (U16 evidence) | The plan PRs must land Runtime first, then bump the agent's lock to the merged commit; not a sweep fix | Finish step: order the plan PRs Runtime, then agent with the lock bump, then app |
