# Tasks — Three.js Worlds as a removable pack

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** TH-1 through TH-5, TH-2a, TH-2b and R. **Critical path:** TH-1 → TH-2 → TH-3 → TH-4 → TH-5 → R. TH-1 → TH-2a → TH-2b can run alongside TH-2 through TH-4 and joins at TH-5.

**Test inventory:** Agent tests/packs/rendering/test_ffmpeg_worlds.py, test_threejs_backend.py and test_live_scene_composition.py. App tests/e2e/local/direct-journey.spec.ts, TimelineRenderer.rendered.test.tsx and clipCopyClient.test.ts. Reuse Agent tests/fixtures/renderer_packs/test_renderer_example.py. Add cases for inventory and project survival. At intake pin the release commits, actual test commands and installed fixture paths before making any row ready.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| TH-1 Record baseline | N | Lane intake, 47 IP1 | Dev fixture and inventory. Record one title over a trimmed Lantern Valley shot, a separate Python overlay and a 2D control. | Compare saved camera, trim, frames and audio across two runs. | [ ] Awaiting intake |
| TH-2 Prove independent ownership | X | TH-1, 128 CR-10 and review landed | Agent trusted renderer and editor fixture, App build. | Observe accepted digest and one world owner. Omit pack in a clean build and export 2D. | [ ] Waiting |
| TH-2a Preview one Python clip from the editor | X | TH-1, 128 CR-3/3d/5/6 integrated and CR-9 passing, 125 EA-2f landed | App installed journey. Use hello_renderer over a live world. Exercise the saved clip action, progress, stale state and retry. | With no current copy, click Render clip. Assert one lower-resolution clip job, no film render, correct alpha and timing. Change color, fail then retry. Check stale retention, deduplication and late results. | [ ] Waiting |
| TH-2b Prove delivery quality | X | TH-2a, accepted 128 runner | Agent and App mixed export. Start with only a warm preview and no final cache. | Export the same revision. Trace the Python adapter at delivery dimensions and compare to an independent full-quality reference. Check full-cache reuse on repeat, invalidation on source change and refusal on failure. Repeat without a preview. | [ ] Waiting |
| TH-3 Transfer the implementation | X | TH-2 | Agent pack, composition, editor, exclusive dependencies and generated App catalog. | Run Agent world tests, catalog check and App live-scene journey. Verify old selector and changed-source cache miss. | [ ] Waiting |
| TH-4 Integrate removal | X | TH-3, 142 PK-10, PK-8, PK-2, PK-9, PK-3 and 47 IP3 evidence | Agent inventory and Settings. Reuse lifecycle and rollback fixtures. | Remove, restart, edit title, upgrade, restore and interrupt update. Compare CLI, Settings, active registrations and saved fields. | [ ] Waiting |
| TH-5 Record installed demo | N | TH-4, TH-2b | Example project, recording, author guide and pinned proof. | Show the live world, manual clip preview and full export together. Compare identical inputs and verify title change independently. | [ ] Waiting |
| R Review installed result | S | TH-5 | Independent replay from the submitted instructions. | Check missing pack, clean build, restoration, preview isolation and delivery-quality evidence. | [ ] Proposed |
