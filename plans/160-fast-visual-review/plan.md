# Fast visual review

**Project:** Fast visual review

**Goal:** A filmmaker can check a camera move or a still quickly on the master timeline without making and maintaining a second low-resolution timeline.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** Scope decision D1. Confirm the host and renderer baselines before changing their contracts.

**Start:** [Agent guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md)

**Vision gaps:** [F-003 — Creative execution](../../vision/gaps/F-003-creative-execution.md) (primary)

## Outcome and scope

A creator working on a 1080p timeline could try this **proposed** command to inspect two seconds of movement.

```sh
astrid timelines visualize T --project P --review --preset motion \
  --range 34.7..36.7 --every-frames 7 --frame-budget 9 --size 640x360 --preview
```

Return a labelled sheet and, with `--preview`, a GIF made from the same images. Support a single composed frame too. The opt-in `--review` changes the work behind the images. Fit the live drawing buffer and capture inside 640 × 360 without enlarging, using the existing render review sizing rule. Honor a smaller compatible explicit size. Explain unsupported sizes before launch. Keep the master, clock, framing and full-quality path unchanged.

Start with one opaque, full-canvas live scene covering the requested interval, with optional audio. Require explicit support for the lower drawing resolution. Reject incompatible scenes, overlapping visuals, alpha layers, crop or input inspection, existing render files and unsupported views with instructions to retry the regular command. Preserve existing behavior for `--size`, `--preview` and `render --review` used without the new mode.

## Existing work and decision

Two costs matter. A small motion sheet can still require nine full-resolution draws. Even a single small draw can spend longer preparing the host and composition than rendering. [Measurements and ownership](inputs.md#planning-evidence) identify the boundaries. The [command](../81-once-per-command/plan.md), [editor](../86-the-timeline-feels-fast/plan.md) and [host](../38-one-process-identity/plan.md) projects each cover part of the path. This project would own the measured time from a fresh CLI review request to usable images, on one unchanged master.

Reuse the batched provider, retained browser, timing model and review context. Changing the encoded dimensions alone leaves the scene free to draw at full cost. Duplicating the timeline works today but risks comparing different edits. A new renderer, service, persistent bundle cache and changes to delivery are outside scope.

## Sequence and readiness

[VR-1](tasks.md) pins a public workload and correlates preparation costs. Then the renderer and host paths can progress independently. Coordinate changes to the host with [38](../38-one-process-identity/plan.md) and [87](../87-render-works/plan.md). Measure again on their accepted base. If it already meets the setup budget, record the evidence and omit redundant host changes. Align the renderer contract with [145](../145-threejs-worlds-pack/plan.md) and the [proposed scene renderer work](https://github.com/banodoco/astrid-dev/pull/6333). The latter remains a proposal.

## Interfaces and handoff

- **Plan.** Resolve the same revision, frame IDs, trim, speed, source times, authored layout and lens as a regular request. Report eligibility, reason, requested size, expected drawing and output sizes, and sample count without acquiring a renderer. Leave uncalibrated timing unknown.
- **Capture.** Keep authored CSS dimensions and camera aspect. Pass a distinct drawing size through the pack boundary. Require confirmation of the actual buffer before accepting each frame. Reject a mismatch and leave the cache empty for that capture.
- **Presentation.** Label sheets and GIFs as low-resolution review. Show shot and time plus available pinned speech using the existing review context. Keep the underlying images clean. Label them as review in the index, filenames and output location. Changing annotations must refresh the presentation.
- **Reuse.** Separate review from native results, delivery and proof at every cache boundary. Bind the mode, policy version, effective size and renderer capability to the existing snapshot, frame and renderer identities. Keep attempts and projects isolated. Include measured dimensions, misses, hits and stage times in the receipt. A cache hit inherits its capture evidence.
- **Handoff.** Publish the fixture, exact revisions, build and hardware details, commands, measurements and examples with the implementation review. A draft frame can guide an edit. It cannot certify native rendering.

## Completion

On the agreed reference machine, demonstrate a lower actual buffer and unchanged composition, timestamps and camera transforms at all nine samples. Show that regular output is byte-stable on the pinned deterministic fixture after review, including when both modes request the same output dimensions. Run the [comparison and failure cases](tasks.md#comparison) on the integrated candidate. The thresholds are proposals for D1. No release, funding, priority or implementation authority is implied.
