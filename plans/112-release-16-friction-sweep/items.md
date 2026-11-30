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

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | friction #4 | Every video import reports `thumbnail_extraction_failed`. The sub-keys `<key>:thumbnail:upload` and `:ensure` break the Runtime's key grammar, which bans `:` | import | N | astrid-agent `astrid/core/execution/thumbnail_backfill.py` `_child_key`; `task/112/I1` | `pytest tests/core/test_timeline_thumbnail_backfill.py -k obey_runtime_key_grammar` | 1 | verified |
| I2 | friction #8 | `timelines show` on a shotless film prints "11 cuts" and lists none; rows print only inside the per-shot loop | timeline show | N | astrid-agent `astrid/sdk/timeline_cuts.py` `render_cut_table`; `task/112/I2` | `pytest tests/sdk/test_timeline_cuts.py -k "no_shots or unsectioned"` | 1 | verified |
| I3 | friction #24 | The `export` hint after a render (`media open run:…`) fails, because `media open` cannot resolve runs | render | N | astrid-agent `astrid/packs/timeline/cli.py` `_render_video_handle`; `task/112/I3` | `pytest tests/packs/timeline/test_visualize_export.py tests/v10/test_domain_cli_projects_timelines.py -k "hint or video_handle"` | 1 | verified |
| I4 | friction #25 | Render progress shows a wild time-left estimate while warming up (for example "16/2500 · ETA 3m 7s") | progress | N | astrid-agent `astrid/core/cli/task_progress.py`; `task/112/I4` | `pytest tests/core/test_task_follow_progress.py -k warm` | 1 | verified |
| I5 | friction #17 | With no transcript, contact sheets flag every narration pause as SILENT and note "no words stored" on every tile | visualize | N | astrid-agent `actions/timeline_visualize/contact_sheet.py`, `filmstrip_cards.py`; `task/112/I5` | `pytest tests/packs/rendering/test_visualize_readable_pages.py -k transcript` | 1 | verified |
| I6 | friction #11, #1503 | A missing Remotion install fails with no fix named, and `astrid status` says ready | renderer setup | N | astrid-agent `astrid/core/rendering/_remotion_package.py`, `remotion_runtime.py` `renderer_status`, `gateway/dispatch.py`; `task/112/I6` | `pytest tests/core/rendering/test_remotion_renderer_status.py` | 1 | verified |
| I7 | friction #14, #760, #1320 | When the Remotion child dies, the user sees only "renderer lease channel closed". Its stderr is buffered but never read | renderer setup | X | astrid-agent `astrid/core/execution/remotion_host_session.py`; `task/112/I7` | `pytest tests/core/execution/test_remotion_host_session.py -k stderr_tail` | 1 | verified |
| I8 | friction #15, #760 | On Linux the shared Remotion browser is looked for in a macOS cache path and never downloaded | renderer setup | N | astrid-agent `remotion/shared-browser.mjs`, `scripts/reshape/remotion_gate.py`; `task/112/I8` | `node --test remotion/tests/shared-browser.test.cjs` | 1 | verified |
| I9 | #2295, friction #5 | Directory import takes every file (a stray `order.json` became media), with no filter or dry run. Keys built from basenames collide and break the grammar | import | N | astrid-agent `astrid/sdk/remote.py` `import_directory`, `core/cli/domain_media.py`; `task/112/I9` | `pytest tests/v10/test_media_import_directory.py` | 1 | verified |
| I10 | frictions #1, #7, #9, #10, #12, #16, #21, #23 | There is no source-setup page. The skills tell agents to report a `r["data"]["editor_url"]` that no code produces | docs | N | astrid-agent `docs/setup/run-from-source.md`, the timeline and core `SKILL.md`; `task/112/I10` | `pytest tests/test_skills.py`, plus agent-test case `triage`-style probe: a fresh `N` session given only the new page starts a source Runtime with Remotion working | 1 | verified |
| I11 | friction #3 | `astrid_runtime run` is silent in the foreground; its log is in the platform log folder, not under `--data-root` | runtime diagnostics | N | astrid-runtime `astrid_runtime/cli.py` `_run_foreground`; `task/112/I11` | `pytest tests/test_foreground.py -k log_path` | 1 | verified |
| I12 | friction #13 | Capture validation replaces the real cause with "send it as source_kind cas" | runtime diagnostics | N | astrid-runtime `runtime_protocol/capture_validation.py`; `task/112/I12` | `pytest -m integration tests/test_capture_claim_identity.py -k underlying_cause` | 1 | verified |
| I13 | #759 | "An older Astrid is still running" gives no reason and no command | runtime diagnostics | N | astrid-runtime `astrid_runtime/identity.py`, `bootstrap.py`; `task/112/I13` | `pytest tests/test_bootstrap.py tests/test_real_bootstrap.py -k "refus or identity"` | 1 | verified |
| I14 | friction #18 | `dev:local` refuses when the Runtime and agent share one virtualenv | editor setup | N | astrid-app `scripts/dev-local-workspace-options.mjs` `resolveRuntimeCommand`; `task/112/I14` | `node --import tsx --test scripts/dev-local-workspace.test.mjs` | 1 | verified |
| I15 | frictions #12, #21 | The README says Node 20.19+ while the renderer pins exactly 20.19.4. The chat panel's opt-in is undocumented, and 503s look like failures | docs | N | astrid-app `README.md`; `task/112/I15` | `npm run check:contract-surface-map` and `node scripts/quality/check-docs-maturity-sync.mjs` | 1 | verified |
| I16 | #2293, frictions #25, #26 | The FFmpeg backend refuses SDK-built timelines: hold+from/to, `clipType: audio`, and a 1e-9 epsilon. The router sends any film with audio to Remotion | render | X | astrid-agent `renderers/ffmpeg/support.py`, `command.py`, `run.py`, `actions/render/task_adapter.py`, `timeline_visualize/composed_frame.py`, `ffmpeg_frame_grab.py`; `task/112/I16` (WP1–WP4) | `pytest tests/packs/rendering/test_ffmpeg_sdk_shapes.py tests/packs/rendering/test_render_router.py tests/packs/rendering/test_ffmpeg_concat_copy.py tests/packs/rendering/test_visualize_ffmpeg_frames.py` | 1 | verified |
| I17 | #2293, #2294 | **Target.** `timelines render` with no `--backend`, on a media-only film (the 2,500-frame *Into the Minkhole* cut, or a generated fixture of the same shape), must take FFmpeg by default. Today the real film still routes to Remotion | render | X | to be found; see [attempts](attempts/I17.md) | Measured: the default render uses `rendering.ffmpeg`; its render step is at most 2× plain FFmpeg (8.8 s here); the output has exactly 2,500 frames; PSNR is at least 40 dB against the offline reference | 1 | red |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| Restart deadlock | to file | #759, #1472–#1476, #1501, #1502, #1514; the stuck render on 29 November 2026 | A local task whose executor died stays `cancel_requested` for good: its lease expired, a fresh Runtime boot kept it, and `restart` refuses while any task is busy. So the only way out is to kill the Runtime | structural | discussion → owner |
| Renderer metadata | to file | `storage.py:632` | The storage estimate always records `renderer: rendering.remotion`, whichever renderer runs, so diagnosis reads the wrong renderer | structural | discussion → owner |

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
