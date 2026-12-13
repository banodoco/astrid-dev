# Bring editorial changes back into Astrid

**Project:** Bring editorial changes back into Astrid

**Goal:** A creator can review a cut returned by an external editor and accept one supported trim without losing Astrid shot identity, local media bindings or history.

**Status:** queued

**Owner:** Unassigned

**Target milestone:** 0.3

**Estimate:** Allow 1–2 engineering days for the first reproduction. Estimate delivery only if it demonstrates a remaining gap.

**Waiting on:** Unscheduled after R19. Needs a demonstrated editing workflow, a named external editor version and the reviewed R19 provider. No release assignment or run authority.

**Start:** [Astrid agent start document](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Tasks](tasks.md) · [Inputs](inputs.md)

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Start with one editor and one returned trim on an exported copy. Compare the original export, the returned cut and the current Astrid revision. Show the affected use, old and new ranges, collateral movements and any unsupported fields. Accept once through the existing provider or decline without writing. Exclude general synchronization and AAF, EDL or XML support.

## Existing work and decision

Plan 129 tests interchange fidelity. Plan 130 adopts the supported document and Plan 102 owns edits. This adds a reviewable change proposal for an editorial return. Keep the existing profile checker strict. A rejected file cannot become an authoritative replacement.

## Sequence and readiness

First capture a deterministic external round trip and a stripped-identity negative control. A saved file that merely opens does not demonstrate a safe edit. Scope the remaining work from that evidence. If the accepted tools already pass, return the fixture to the owning tests and close the proposal as covered.

## Interfaces and handoff

Use a pinned export receipt and the existing interchange adapter. Produce an ID-based proposal with original guards, losses and a supported inverse. Keep OTIO knowledge out of the editor and commit provider. Use the existing proposal surface and return any missing host operation to its owner.

## Completion

Accept an unambiguous supported trim, retry once, reopen and undo. Require one commit before undo. Reject missing or duplicated IDs, stale bases, conflicting metadata and unapproved ripple without mutation. Preserve the original and the returned file.
