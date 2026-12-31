# 18 — Extensible timeline editing

**Project:** Extensible timeline editing

**Goal:** An agent can discover and preview a timeline command from a pack, commit it once, undo it and inspect exact frames from the CLI, Python or MCP.

**Status:** queued

**Owner:** [Release 21 · native-rust-runtime](../../releases/21/briefs/native-rust-runtime.md) orchestrator (appointment pending). The [Release Lead](../../releases/21.md#lanes) owns scope until handoff.

**Target milestone:** 0.3

**Estimate:** About 10–11 engineering days for Phase A plus two for optional A5, subject to the installed acceptance guard at RS1.

**Waiting on:** R21 scope and launch, the published R20 engine and verified saving, decoder and undo receipts for the affected rows.

**Start:** [Contributor guide](../../agent/start.md) · [R21-0 and cards](tasks.md) · [Inputs](inputs.md) · [Lane](../../releases/21/briefs/native-rust-runtime.md)

**Vision gaps:** [LS-003 — Composable frontend and backend contributions](../../vision/gaps/LS-003-full-stack-contributions.md) (primary). [Plan 63](../63-dependable-saving/plan.md) owns dependable saving.


## Outcome and scope

Deliver Phase A in Agent only. A pack contributes a named client-side operation with a schema, a summary and an example. Discover it without executing it. Validate arguments when invoked. A batch or a function uses the existing commit path. Exact frames reuse the rendering pack. Include two working templates. A5 adds guidance if capacity permits. Editor gestures, unit renames, alternate views and a server-side operation registry are outside this release.

## Existing work and decision

### Release 17 Phase A, cut down

The [scope review](evidence/2026-12-02-scope-review.md) and [owner choices](inputs.md#owner-decisions) established client-side operations and batch frames. See the [longer design and deferred editor proposals](https://github.com/banodoco/astrid-dev/blob/b0ff7534e9c47cb4a0f51588792b57bbefedae4a/plans/18-timeline-editing/plan.md) for other phases. This release offers only the Phase A outcomes above.

## Sequence and readiness

Inventory the registry and frame provider against the published engine. Review A0 and the acceptance guard before the CLI changes. Bring a missing Runtime guard to the Lead as a scope decision. Keep other independent work eligible. Verify Plan 121 DS-4 and the saving results on the actual pins before relying on them.

## Interfaces and handoff

The Agent owns the extension point, discovery, invocation and frame API. Use the existing commit envelope, accepted revision and publication pair, renderer and undo path. The orchestrator replays A4 on the full R21 candidate after integration of 103. Do not edit the App or Runtime in this plan.

## Completion

- Discover a project pack without importing executable code. Return a coded refusal for bad arguments. A dry run leaves the head untouched.
- Replay one stagger command and a contact sheet with multiple exact frames via CLI, Python and MCP against a real Runtime. An accepted edit creates one revision. One undo restores the prior content.
- Inject a disjoint edit between precheck and batch acceptance. Demand `moved` with no partial publication. For a function commit, recompute on the new head. Exercise the shot child in #1407. Preserve single-frame behavior and existing client pins.
