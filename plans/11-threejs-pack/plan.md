# Three.js as a pack

> **Cancelled on 7 December 2026 by the owner.** [Plan 128](../128-pack-renderers-assembled/plan.md) supersedes it: three.js worlds become a window renderer on a pack-renderer contract, always assembled by FFmpeg, with `rendering.threejs` kept as an alias, and the app uses the shared renderer lookup instead of hard-coded routing. Moving the three.js code into its own pack waits for installed packs to run code (Plans 15 and 47) and is tracked in banodoco/astrid-dev#3319. Nothing from this plan had started.

**Project:** Three.js as a pack

**Goal:** Ship Three.js as a default clip-type pack, preserving existing projects and output through the Remotion host.

**Status:** cancelled

**Owner:** Unassigned

**Target milestone:** 0.3

**Estimate:** None; cancelled.

**Waiting on:** Step 0 must determine whether an installed pack can run a renderer. Reserve specific shared host functions with Plans 13 and 83 when touched under the shared-execution-host ruling; Plan 87 supplies the real-render regression gate.

**Vision gaps:** [Dependable pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

**Contributing:** [Astrid development skill](../../agent/start.md).

## Goal and scope

A trusted-only, default-included Three.js clip-type pack contributes live-scene worlds and text planes, with export through a public Remotion capture host. Keep `rendering.threejs` as a compatibility alias. The website planet is outside this plan. Release 17 ships the pack in-repo and completes steps 0–4; step 5 is conditional on step 0 confirming that an installed pack can run a renderer (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

The pack provides schema and validation, an iframe preview, frame-exact rendering with a ready signal and disposal, an editor extension loaded as an installed bundle, and manifest-declared support read by App and Agent. The Remotion capture host supplies frame clock, ready waits, render lock, audio muxing and timeouts. Move compositions into the pack and register them through the host; select renderers by declared capability. Preserve stored scene revisions, pinned `three`, ANGLE and disposal of WebGL contexts.

## Prior art

[The scope review](evidence/2026-12-02-scope-review.md) identifies the existing renderer contract and Three.js implementation, the [Plan 06](../06-packs/plan.md) loader, trust and transactions, and the `astrid_motion` default-pin precedent. Reuse these rather than introducing a new loader; confirm source identities and installed-renderer support at setup.

## Sequence

0. Freeze the Lantern Valley stills (t00/t30/t54) and the text-plane fixture as parity goldens; inventory focused tests. Run an installed renderer through the real command path before step 5 can be enabled. Freeze preview and export separately, with tolerance fixed up front.
1. Define the clip contribution, capture-host API and capability routing contract. Preserve Runtime live-scene admission: the persisted clip ID (`store.py:2260`) and inline-scene envelope checked against immutable objects (`store.py:2301`); run `tests/test_canonical_render_admission.py:547` and neighboring mismatch cases against the packaged route.
2. Replace App hard-coded routing and IDs with registration, generalize Agent timing and expose the capture host, and move compositions and npm packages into the pack.
3. Prove frame, still, render-time and editor-load parity, retaining lazy loading and Plan 87's real-render check.
4. Ship the separate in-repo pack included by default, retaining the old renderer ID as an alias; repeat preview and export parity and the disabled-pack opening check after packaging.
5. Only if step 0 confirms an installed pack can run a renderer, move to poms_packs with the existing install, update and rollback route and a clear missing-pack read-only message. A third-party 3D pack and stronger isolation are later work.

The lane's records manager writes executable cards in [tasks.md](tasks.md).

## Definition of done

All Three.js code, npm packages and docs belong to one pack whose manifest declares its clip type, editor extension and export path. A text search finds no Three.js or live-scene names in Agent core, the shared Remotion project or App source except compatibility aliases and tests. The App chooses by declared capability. The Lantern Valley stills (t00/t30/t54) and the text-plane fixture match baseline frame for frame or within the tolerance fixed up front, separately in preview and export. Render time stays within baseline; focused tests and Plan 87's real-render check pass; existing projects open and render unchanged. The pack ships by the existing default-pack route, and disabling it leaves projects openable with a clear message.

## Read next

- [inputs.md](inputs.md): decisions, source identities and dependencies.
- [tasks.md](tasks.md): work outline, to be carded by the lane.
