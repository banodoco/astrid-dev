# Keep layered shots editable

**Project:** Keep layered shots editable

**Goal:** A filmmaker can reuse a shot with overlapping picture layers and linked sound, transfer the film and still edit those layers independently.

**Status:** queued

**Owner:** Unassigned

**Target milestone:** 0.3

**Estimate:** Allow 1–2 engineering days for the first reproduction. Estimate delivery only if it demonstrates a remaining gap.

**Waiting on:** Unscheduled after R19. Needs the AOT-2 loss inventory and a confirmed unsupported layered shot. No release assignment or run authority.

**Start:** [Astrid agent start document](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Tasks](tasks.md) · [Inputs](inputs.md)

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Use the same shot twice. Inside it, overlap two picture layers for twelve frames with independent opacity, a linked clap and a separate music track in the parent. Trim B only, transfer, reopen and edit a layer in a new revision. Keep A pinned. Limit the first example to one level and one overlap. Arbitrary nesting and new effects stay outside.

## Existing work and decision

The [R19 mapping](../130-adopt-open-timeline-format/first-cut.md#mapping-decisions) must already preserve or visibly refuse unsupported cases. This proposal expands the editable subset. A rendered proxy can show the result but cannot restore the two source layers.

## Sequence and readiness

First replay the R19 loss on a synthetic shot with known per-frame colors and sample offsets. Scope the remaining work from that evidence. If the accepted tools already pass, return the fixture to the owning tests and close the proposal as covered.

## Interfaces and handoff

Consume the accepted profile, original occurrence IDs and timing vectors. Return a versioned representation example, reader behavior and an opt-in adapter test to the Teimlein maintainer and Astrid converter owner. Any upstream change follows its own approval and versioning process.

## Completion

Compare a normalized re-export, source identities, z-order, decoded overlap frames, clap and score. Edit B after reopening and prove A is unchanged. An older reader must refuse unsupported editing and preserve the original.
