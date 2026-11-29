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

**Wave 1** covers the fixes already made during the run: I1–I16, plus target I17. Base: astrid-agent `4e805b23`, astrid-runtime `59a4bb28`, astrid-app `50c65a1`, which are each repository's `release/16/main` when `release/16/plan-112` was cut on 29 November 2026. Red and green results are recorded per item below as the wave runs.

### Attempts

| Item | Attempt | Route and model | Branch | Check result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |
| I17 | 0 | S, manager diagnosis | — | default render took Remotion (over 3 min); forced FFmpeg succeeded in 56 s | — | [record](attempts/I17.md#attempt-0) |

## Items

| ID | Issue | Symptom | Cluster | Route | Fix area | Fixed-check | Wave | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 | friction #4 | Every video import reports `thumbnail_extraction_failed`. The sub-keys `<key>:thumbnail:upload` and `:ensure` break the Runtime's key grammar, which bans `:` | import | N | astrid-agent `astrid/core/execution/thumbnail_backfill.py` `_child_key`; `task/112/I1` | `pytest tests/core/test_timeline_thumbnail_backfill.py -k obey_runtime_key_grammar` | 1 | fixing |
| I2 | friction #8 | `timelines show` on a shotless film prints "11 cuts" and lists none; rows print only inside the per-shot loop | timeline show | N | astrid-agent `astrid/sdk/timeline_cuts.py` `render_cut_table`; `task/112/I2` | `pytest tests/sdk/test_timeline_cuts.py -k "no_shots or unsectioned"` | 1 | fixing |
| I3 | friction #24 | The `export` hint after a render (`media open run:…`) fails, because `media open` cannot resolve runs | render | N | astrid-agent `astrid/packs/timeline/cli.py` `_render_video_handle`; `task/112/I3` | `pytest tests/packs/timeline/test_visualize_export.py tests/v10/test_domain_cli_projects_timelines.py -k "hint or video_handle"` | 1 | fixing |
| I4 | friction #25 | Render progress shows a wild time-left estimate while warming up (for example "16/2500 · ETA 3m 7s") | progress | N | astrid-agent `astrid/core/cli/task_progress.py`; `task/112/I4` | `pytest tests/core/test_task_follow_progress.py -k warm` | 1 | fixing |
| I5 | friction #17 | With no transcript, contact sheets flag every narration pause as SILENT and note "no words stored" on every tile | visualize | N | astrid-agent `actions/timeline_visualize/contact_sheet.py`, `filmstrip_cards.py`; `task/112/I5` | `pytest tests/packs/rendering/test_visualize_readable_pages.py -k transcript` | 1 | fixing |
| I6 | friction #11, #1503 | A missing Remotion install fails with no fix named, and `astrid status` says ready | renderer setup | N | astrid-agent `astrid/core/rendering/_remotion_package.py`, `remotion_runtime.py` `renderer_status`, `gateway/dispatch.py`; `task/112/I6` | `pytest tests/core/rendering/test_remotion_renderer_status.py` | 1 | fixing |
| I7 | friction #14, #760, #1320 | When the Remotion child dies, the user sees only "renderer lease channel closed". Its stderr is buffered but never read | renderer setup | X | astrid-agent `astrid/core/execution/remotion_host_session.py`; `task/112/I7` | `pytest tests/core/execution/test_remotion_host_session.py -k stderr_tail` | 1 | fixing |
| I8 | friction #15, #760 | On Linux the shared Remotion browser is looked for in a macOS cache path and never downloaded | renderer setup | N | astrid-agent `remotion/shared-browser.mjs`, `scripts/reshape/remotion_gate.py`; `task/112/I8` | `node --test remotion/tests/shared-browser.test.cjs` | 1 | fixing |
| I9 | #2295, friction #5 | Directory import takes every file (a stray `order.json` became media), with no filter or dry run. Keys built from basenames collide and break the grammar | import | N | astrid-agent `astrid/sdk/remote.py` `import_directory`, `core/cli/domain_media.py`; `task/112/I9` | `pytest tests/v10/test_media_import_directory.py` | 1 | fixing |
| I10 | frictions #1, #7, #9, #10, #12, #16, #21, #23 | There is no source-setup page. The skills tell agents to report a `r["data"]["editor_url"]` that no code produces | docs | N | astrid-agent `docs/setup/run-from-source.md`, the timeline and core `SKILL.md`; `task/112/I10` | `pytest tests/test_skills.py`, plus agent-test case `triage`-style probe: a fresh `N` session given only the new page starts a source Runtime with Remotion working | 1 | fixing |
| I11 | friction #3 | `astrid_runtime run` is silent in the foreground; its log is in the platform log folder, not under `--data-root` | runtime diagnostics | N | astrid-runtime `astrid_runtime/cli.py` `_run_foreground`; `task/112/I11` | `pytest tests/test_foreground.py -k log_path` | 1 | fixing |
| I12 | friction #13 | Capture validation replaces the real cause with "send it as source_kind cas" | runtime diagnostics | N | astrid-runtime `runtime_protocol/capture_validation.py`; `task/112/I12` | `pytest -m integration tests/test_capture_claim_identity.py -k underlying_cause` | 1 | fixing |
| I13 | #759 | "An older Astrid is still running" gives no reason and no command | runtime diagnostics | N | astrid-runtime `astrid_runtime/identity.py`, `bootstrap.py`; `task/112/I13` | `pytest tests/test_bootstrap.py tests/test_real_bootstrap.py -k "refus or identity"` | 1 | fixing |
| I14 | friction #18 | `dev:local` refuses when the Runtime and agent share one virtualenv | editor setup | N | astrid-app `scripts/dev-local-workspace-options.mjs` `resolveRuntimeCommand`; `task/112/I14` | `node --import tsx --test scripts/dev-local-workspace.test.mjs` | 1 | fixing |
| I15 | frictions #12, #21 | The README says Node 20.19+ while the renderer pins exactly 20.19.4. The chat panel's opt-in is undocumented, and 503s look like failures | docs | N | astrid-app `README.md`; `task/112/I15` | `npm run check:contract-surface-map` and `node scripts/quality/check-docs-maturity-sync.mjs` | 1 | fixing |
| I16 | #2293, frictions #25, #26 | The FFmpeg backend refuses SDK-built timelines: hold+from/to, `clipType: audio`, and a 1e-9 epsilon. The router sends any film with audio to Remotion | render | X | astrid-agent `renderers/ffmpeg/support.py`, `command.py`, `run.py`, `actions/render/task_adapter.py`, `timeline_visualize/composed_frame.py`, `ffmpeg_frame_grab.py`; `task/112/I16` (WP1–WP4) | `pytest tests/packs/rendering/test_ffmpeg_sdk_shapes.py tests/packs/rendering/test_render_router.py tests/packs/rendering/test_ffmpeg_concat_copy.py tests/packs/rendering/test_visualize_ffmpeg_frames.py` | 1 | fixing |
| I17 | #2293, #2294 | **Target.** `timelines render` with no `--backend`, on a media-only film (the 2,500-frame *Into the Minkhole* cut, or a generated fixture of the same shape), must take FFmpeg by default. Today the real film still routes to Remotion | render | X | to be found; see [attempts](attempts/I17.md) | Measured: the default render uses `rendering.ffmpeg`; its render step is at most 2× plain FFmpeg (8.8 s here); the output has exactly 2,500 frames; PSNR is at least 40 dB against the offline reference | 1 | red |

## Causes

| Cause | Note | Symptoms | Parent idea | Kind | Route |
| --- | --- | --- | --- | --- | --- |
| Restart deadlock | to file | #759, #1472–#1476, #1501, #1502, #1514; the stuck render on 29 November 2026 | A local task whose executor died stays `cancel_requested` for good: its lease expired, a fresh Runtime boot kept it, and `restart` refuses while any task is busy. So the only way out is to kill the Runtime | structural | discussion → owner |
| Renderer metadata | to file | `storage.py:632` | The storage estimate always records `renderer: rendering.remotion`, whichever renderer runs, so diagnosis reads the wrong renderer | structural | discussion → owner |
