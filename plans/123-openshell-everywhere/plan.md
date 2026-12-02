# OpenShell everywhere

**Project:** OpenShell everywhere

**Goal:** Extend the sealed-box option to more machines, local generation and explicit permissions, each delivered when proven.

**Status:** queued

**Owner:** Unassigned

**Estimate:** Each item is sized after its own spike.

**Waiting on:** Release 16 announced, lane launch, Plan 15's 15-1 spike and 15-P for release proof; Plan 94 for its in-box engine pieces.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision gaps:** [F-007 — First-class full-stack sandboxing](../../vision/gaps/F-007-first-class-sandbox.md) (primary); [F-002 — trustworthy user control](../../vision/gaps/F-002-safe-user-control.md) (supporting).

## Outcome and scope

Each [card](tasks.md) ships independently when proven or moves to Release 18 at the cut: Linux NVIDIA GPU via Docker/Podman and CDI, with its weaker shared-kernel boundary disclosed; in-box engines and ComfyUI where Plan 94 permits; macOS Apple Silicon through Docker Desktop using cloud or host-ComfyUI generation; Windows via experimental upstream WSL 2, labelled preview; opt-in folder shares for Plan 80 in-place media with risk disclosed; App box status and permissions; gateway restart after reboot. Plan 94's needed dependability rows are restored to Release 17 hardening; consume only actual landed and qualified engine pieces, and defer OS-2 if its own proof cannot pass. Do not infer in-box support from host support.

## Existing work and decision

Build on Plan 15 and its [scope review](../15-openshell-safe-execution/evidence/2026-12-02-scope-review.md); the owner chose the full work in two projects with item-by-item cuts. See [inputs](inputs.md).

## Sequence and readiness

Items may begin as Plan 15's spike clears their prerequisites; 15-P gates release proof. Spike each OS first. Plan 94 gates its engine pieces. The [lane brief](../../releases/17/briefs/openshell.md) holds launch and coordination.

## Interfaces and handoff

Consume the pinned Plan 15 candidate and its proof, identifying exact revisions at run start. Produce independently proved platform and permission features with disclosed boundaries; record the integrated candidate and remaining limits per card.

## Completion

Each shipped card has its own positive and negative proof on its supported environment; unfinished cards move to Release 18. No platform or GPU boundary is claimed beyond the evidence.
