# Browser rendering and independent shot reuse

**Project:** Browser rendering and independent shot reuse

**Goal:** An extension author can animate SVG, Canvas2D or WebGL with one reusable browser helper. Changing one independent shot reuses the other shots in the film.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 11–21 engineering days including the two-day comparison, excluding upstream repairs and release qualification.

**Waiting on:** Scope and review budget, then a separate start decision. Integration waits for the accepted Plan 128 runner and compatible Plan 125 cache work on the Release 18 base.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). [Planning evidence](inputs.md) · [Task list](tasks.md)

**Vision gaps:** [LS-003 — Full-stack contributions](../../vision/gaps/LS-003-full-stack-contributions.md) (primary) and [LS-004 — Cross-modal foundations](../../vision/gaps/LS-004-cross-modal-foundations.md). This tests reuse within video. Neither gap closes on these examples alone.

## Outcome and scope

A pack author supplies a self-contained drawing module and optional named controls. The author can start with one drawing function. The helper supplies the browser, frame clock, readiness, capture and disposal. A second author can add another element without editing core dispatch, the App or the helper. A creator places clips, changes one camera setting and exports again. The benchmark records exactly which picture ranges were reused.

Use ordinary placements with stable IDs. Keep shared drawing code in the pack and per-use controls on the timeline. One continuous live scene with internal markers remains one scene. No automatic split, project conversion, new timeline syntax, remote execution, GPU rental or change to which packs may run. Native producers can keep returning frames, sequences or completed media. The first browser examples produce silent picture. Audio stays with the assembler.

## Existing work and decision

[Plan 128](../128-pack-renderers-assembled/plan.md) supplies the pack contract, clip copies, runner and FFmpeg assembly. Its planner groups touching clips on a track by adapter. At the [observed revision](inputs.md#source-identities), changing a single placement can invalidate a whole run. [Plan 125](../125-element-runtime-adapters/tasks.md) owns cache limits, recovery, preview jobs and browser playback. Reuse those paths.

The current scene surface already runs HTML and waits for a requested source time. Compare it with direct capture before choosing. A 2D SVG has no explorable camera. Preserve the existing world contract and use the pack element route for ordinary drawings. Measure the cost of more browser starts and intermediate files alongside the frames saved.

## Sequence and readiness

1. **Compare on a pinned candidate, 2 days.** After a start decision, build the small synthetic comparison in isolation. Keep upstream branches untouched. If no comparable baseline can run, record the missing proof and hold the optimization.
2. **Reuse independent shots, 3–6 days.** Implement conservative boundaries and verified reuse in the existing planner. This slice also applies to an eligible non-browser example. It can land without a new capture engine.
3. **Make browser authoring reusable, 4–9 days.** Supply the shared helper and three examples. Use the existing capture machinery wherever it meets the measured need. A faster implementation has to earn its inclusion. Keep the existing renderer available for its supported cases.
4. **Prove the combination, 2–4 days.** Repeat edits, real renders and a fourth author's example. Deliver reproducible evidence, compatibility limits and recovery instructions.

[Release 18](../../releases/18.md) planning stays with [Dependable](../../releases/16/briefs/dependable.md) until the owner chooses a lane at scoping. See the [Lead handoff](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7653374835). No dispatch change. If the joined base, capacity or evidence is late, carry the unproved work. Neither the release cut nor the independent format waits. Retain the prior renderer and cache behavior for releases without this feature.

## Interfaces and handoff

The producer draws a local frame at an exact rate within a bounded request. The host resolves declared inputs, enforces existing permissions, composes, mixes and reports errors. Keep random access, repeatability and cacheability distinct. A stateful producer can require replay from reset. Never infer independence from a file suffix or a cut alone.

Map the request to [Plan 129's producer cases](../129-open-creative-documents/tasks.md) and report any differences. Keep the reference implementation independent. Hand the examples, source-time mapping, rejection cases and identity tests to [Plan 130](../130-adopt-open-timeline-format/plan.md). Text, code and the editor continue to operate on one composition under [Plan 102](../102-one-timeline-engine/plan.md). This plan introduces no product format migration or alternate writer.

## Completion

- A clean local export and a warm export agree on decoded picture, transparency, the 1,344-frame extent, 56-second duration and 17 audio cue positions. The [fixture](evidence/benchmark.md) defines counts, tolerances and negative cases.
- A camera edit draws only frames 438 through 515. A voice move draws zero new picture frames. Final assembly and audio work are reported separately. Shared source changes invalidate every dependent use. Unknown history keeps the continuous path.
- Three browser examples work through one documented helper. A different author adds a fourth from the guide alone. An unavailable browser or WebGL capability gives an actionable refusal. Cancelled or corrupt results never appear as complete.
- The release qualifier confirms the delivery path admits these fixtures and checks the actual CLI and editor against the same saved revision, export, reopen, replacement and undo. Record precise Agent, App, Runtime and browser versions, limitations, product PRs and outstanding claims before any shipping claim.
