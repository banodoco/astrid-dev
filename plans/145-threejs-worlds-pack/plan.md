# Three.js Worlds as a removable pack

**Project:** Three.js Worlds as a removable pack

**Goal:** A creator can restore a bundled pack, edit and export a 3D world, remove the pack and recover the same shot without repairing the project.

**Status:** active

**Owner:** portable-generation-orchestrator

**Estimate:** TBD

**Waiting on:** merge of `banodoco/astrid-runtime#230`, the one remaining owner base-repair leg, into `release/19/main`; `astrid-agent#1165` landed 2027-01-02T11:43:54Z (`astrid-agent` `release/19/main` = `5c798c66a3`) and `astrid-app#606` landed 2027-01-02T12:12:25Z (`astrid-app` `release/19/main` = `c281aeae80`). All eight kept blocking findings of the single `R` round are merged on `release/19/plan-145@57f7f3ef67` (`R1.7-agent`, `R1.7-app`, `R1.8`, `R1.9-app`, `R1.9-agent`, `R1.10-app`, `R1.10-agent`, `R1.11`; `TH-3a` and `R1.1`–`R1.6` closed earlier). Under `R19-PG-LANDING-ORDER-SERIALIZED-STORE`, `astrid-agent#1166` proceeds after its base `astrid-agent#1165` has landed: the landed base revision is forward-merged (never rebased) onto the landing branch, now `astrid-agent#1166@7237a3185b` with `release/19/main` an ancestor again. `astrid-app#608@e2b7e4674b` now has `release/19/main` as `behind_by` 62, so an app forward-merge is owed before its landing; the owner's `(b1)`/`(b2)` call still gates it. `astrid-runtime#228@a6c8748232` stays held and unrerun (`behind_by` 0) until `astrid-runtime#230` lands. Gen-2 `X` approval still pending.

**Start:** [Agent guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Lane board](https://github.com/banodoco/astrid-dev/issues/7048)

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

Show a creator what one pack can add to Astrid. Starting from a plain 2D project, restore Three.js Worlds in Settings, open Lantern Valley, move the camera, trim the shot and add a text title. Leave the world live. Add a transparent Python graphic on a separate track using Plan 128’s existing hello_renderer example. Change its color in the editor and save.

### Preview one clip and export the film

In a saved, editable project, choose **Render clip** on the Python graphic. Render only that clip at a lower resolution, show progress, and play the result over the live world at the correct time and scale. Display the preview dimensions and make it clear that this is a preview. Show a useful save prompt when rendering is unavailable. Reuse an identical preview. If an automatic job already exists, attach to it.

Change the graphic again. Keep the last good copy marked **Out of date** until its replacement succeeds. Offer **Render again** for a stale or failed copy. An older job finishing late must never replace a newer result. Keep manual rendering available independently of automatic scheduling. Use the supported browser fallback where transparent playback is unavailable.

Export the mixed film through the normal Render button. Use the same source, timing and adapter at the requested output resolution. Render again whenever a verified matching full-quality result is absent, even with a current preview. Never upscale a preview for delivery. If final rendering fails, report the failure. Keep the preview available for editing.

Remove the pack, restart and reopen. Preserve the world and its settings, explain how to restore it and allow an unrelated title edit. Refuse an incomplete export that would drop the world. Restore the pack and show the saved camera, trim and new title in the export. Deliver the example project, a short recording and a guide that identifies what the pack contributes.

Ship a trusted, bundled default with independent inventory and removal. Keep store distribution and execution of downloaded renderer code open under [#3319](https://github.com/banodoco/astrid-dev/issues/3319). Exclude a new execution framework, paid rendering and a timeline format migration.

## Existing work and decision

Use the [existing renderer work](../128-pack-renderers-assembled/plan.md) and [pack relationships](../142-pack-relationships/plan.md). The [earlier extraction](../11-threejs-pack/plan.md) was cancelled. This scope covers the remaining bundled extraction and its installed demonstration. See [evidence and tradeoffs](inputs.md#planning-evidence).

## Sequence and readiness

1. Prepare controls, the preview harness, the full-quality reference and the source example comparison at intake. Reuse [47 IP1 and IP3A](../47-pack-stress-tests/tasks.md). Withhold shared changes and verify preparation can still run.
2. Follow the [Lead order](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7754774211). Portable Generation holds 128 RS1.3a and CR-9 pending the product decision. Timeline Fit owns CR-10 and review. Land 128 on Release 18 main before 125 pickup. Preserve the EA-2f holder. Replay each consumed revision after landing.
3. Extract against the accepted runner, then stage both trusted packs through [142 PK-10 and PK-8](../142-pack-relationships/tasks.md). Record the selected owners, roots and digests on the installed host. Source discovery cannot replace that receipt.
4. From that receipt, test inventory and preview independently. Reserve manual App quality and dimension display with Timeline Fit. Use [128 CR-3/3d/5/6](../128-pack-renderers-assembled/tasks.md) and [125 EA-2f](../125-element-runtime-adapters/tasks.md). Join automatic EA-2g/h only when available. Gate only the concurrent removal replay on 47 IP3. See [the task graph](tasks.md) for precise waits and writer boundaries.
5. Join on one candidate before qualification if ready. Leave RT1, IP4, MIX and Q3 unchanged. Report missing evidence to the Lead if a dependency misses the cut.

## Interfaces and handoff

Follow the [code map and two-pack acceptance matrix](architecture.md). Before moving Three.js, demonstrate that the Python example needs only pack files and normal catalog generation on the pinned host. Prove installed removal separately from source discovery. Keep clip preview capability independent of the delivery renderer.

**Ref-only scenes, readers first (owner, 31 Dec 2026).** A live scene is a **reference plus declared authored parameters or hashes**, never a copy of the authored bytes carried inside a timeline edit. `TH-3a` proves the App browser author, the Agent SDK `prepared_scene.py`, the Runtime fence at `runtime_protocol/store.py:2424-2480`, playback `runtime.ts` and the `timeline_live_scenes.py` archives all accept a ref-only scene **before any writer emits one**, with missing, corrupt and wrong-project objects refused rather than silently substituted, legacy inline scenes byte-equivalent through read/render/archive/restore, and a clip byte cap on newly authored content. Legacy inline clips stay editable, movable and deletable. The evidence behind it is [the R19 live-scene investigation](../../releases/19/evidence/2026-12-31-live-scene-save-failure.md).

The pack owns world registration, capture composition, shared scene surface, editor, sample, docs and exclusive dependencies. Regenerate the browser catalog and refresh the App build. The host retains FFmpeg assembly, shared capture, validation and caching. Preserve `haus.astrid.liveScene`, `haus.astrid.threejs-live-editor` and the public `rendering.threejs` assembly alias. Supply a missing-world fixture to [138](../138-portable-producers-in-the-stage/plan.md) for reuse.

## Completion

On a pinned installed candidate, show CLI and Settings agreement across removal, restart, upgrade and restoration. Verify a clean build omitting the pack can export 2D. Compare the same world frames and audio before and after restoration with identical inputs. Verify the title edit separately, one active owner after restoration, correct cache invalidation and recovery from interrupted update. Record build IDs, inventories, results and remaining limitations with the demo. Include the editor action and a cold full export after a warm preview. Record actual renderer input dimensions and frame times, job scope and cache decisions. A full-size output file alone cannot prove full-resolution rendering.
