# Tasks — Three.js Worlds as a removable pack

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** TH-1 through TH-5 and R. **Critical path:** TH-1 → TH-2 → TH-3 → TH-4 → TH-5 → R.

**Test inventory:** Agent tests/packs/rendering/test_ffmpeg_worlds.py, test_threejs_backend.py and test_live_scene_composition.py. App tests/e2e/local/direct-journey.spec.ts. Add cases for inventory and project survival. At intake pin the release commits, actual test commands and installed fixture paths before making any row ready.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| TH-1 Record baseline | N | Lane intake, 47 IP1 | Dev fixture and inventory. Record one title over a trimmed Lantern Valley shot and a 2D control. | Compare saved camera, trim, frames and audio across two runs. | [ ] Awaiting intake |
| TH-2 Prove independent ownership | X | TH-1, 128 CR-10 and review landed | Agent trusted renderer and editor fixture, App build. | Observe accepted digest and one world owner. Omit pack in a clean build and export 2D. | [ ] Waiting |
| TH-3 Transfer the implementation | X | TH-2 | Agent pack, composition, editor, exclusive dependencies and generated App catalog. | Run Agent world tests, catalog check and App live-scene journey. Verify old selector and changed-source cache miss. | [ ] Waiting |
| TH-4 Integrate removal | X | TH-3, 142 PK-10, PK-8, PK-2, PK-9, PK-3 and 47 IP3 evidence | Agent inventory and Settings. Reuse lifecycle and rollback fixtures. | Remove, restart, edit title, upgrade, restore and interrupt update. Compare CLI, Settings, active registrations and saved fields. | [ ] Waiting |
| TH-5 Record installed demo | N | TH-4 | Example project, recording, author guide and pinned proof. | Replay the plan journey. Compare identical inputs and verify title change independently. | [ ] Waiting |
| R Review installed result | S | TH-5 | Independent replay from the submitted instructions. | Check missing pack, clean build, restoration and output evidence. | [ ] Proposed |
