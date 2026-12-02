# Sealed box, Linux preview

**Project:** Sandboxed execution with OpenShell

**Goal:** Offer a sealed box for Astrid, its agents and projects on Linux, with the App staying in the browser outside the box.

**Status:** queued

**Owner:** Unassigned

**Estimate:** Must 10–14 engineer-days, plus 3–5 if 15-2 is needed.

**Waiting on:** Release 16 announced and the lane's launch.

**Vision gaps:** [F-007 — First-class full-stack sandboxing](../../vision/gaps/F-007-first-class-sandbox.md) (primary); [F-002 — trustworthy user control](../../vision/gaps/F-002-safe-user-control.md) (supporting).

**Contributing:** [Astrid development skill](../../agent/start.md).

## Goal and scope

The sign-up promise:

> Keep Astrid in a sealed box (Linux, preview). Astrid, its agents and your projects run in their own virtual machine. Guest processes can't see your files, passwords, other apps or local network. Your API keys stay outside the box, and only the services you switch on can be reached. You still edit in Chrome as normal, add clips by dragging them in, and generate through cloud providers, or through your own ComfyUI if you choose to allow it.

The hosted editor connects; media is copied in through the browser; agents sign in or use a key; cloud generation, opt-in host ComfyUI, render and download, stop and resume with projects intact, and an update that keeps projects all work. Keys are held outside; advise spend caps. Linux x86_64 with KVM is the preview boundary. Host ComfyUI is offered only when the box is created, with its read-only output share disclosed. A later switch requiring a rebuild, which deletes the guest disk, is refused unless projects are backed up first. Backup or export before destroy or rebuild is should work. [Plan 123](../123-openshell-everywhere/plan.md) carries the remaining OpenShell scope; the full F-002 permission model and hiding the box behind the normal installer are outside this preview.

## What we build on

The [scope review](evidence/2026-12-02-scope-review.md) records the Release 16 candidate and the existing scripts, installer flag, process control and hosted browser connection. PR #109 is landed, so reconciliation is done; the App inside the sandbox is moot, as is defining platforms for this preview. General fixes in #746 are separate; Plans 16, 12 and 20 are coordination, not gates. The former target milestone 0.3 is superseded by Release 17.

## Sequence

The manager first rewrites the cards as R17-0. Then 15-0 records, 15-1 spikes on the Release 16 candidate and gates conditional 15-2; 15-3, 15-4 and 15-5 follow the spike and any necessary custody work, then 15-P proves the candidate. Plan 38's Linux provider and Agent adoption and Plan 79's streaming import must be in the base. See [tasks](tasks.md) and the [lane brief](../../releases/17/briefs/openshell.md).

## Completion

The [proof](evidence/2026-12-02-scope-review.md#6-the-proof) runs on Linux x86_64 with KVM against the frozen candidate, including denied probes, real editor, import, agent, cloud and opt-in host ComfyUI journeys, render, persistence, update, lockdown and destroy confirmation. The isolation claim covers guest processes; the browser route is [recorded, not scheduled](evidence/2026-12-02-attack-routes.md). One attended run uses the owner's Linux NVIDIA machine. The preview ships only with its must rows proven; otherwise it moves to Release 18.

## Historical scope — superseded

The following earlier draft is retained as history; where it differs, the locked scope above applies.

Offer an onboarding path to run the full Astrid stack—app/frontend, Runtime, and Agent backend—in OpenShell with clear, user-selected permissions. This is a draft; supported platforms and the isolation contract remain to be scoped against current source.

## Goal and scope

- Included: reuse the existing OpenShell setup, start/stop, account connection, and permission controls; define the actual sandbox and client boundaries; support explicitly authorized external inference; prove the stated boundary with focused checks.
- Deferred: implementation assignments and platform qualification until current repositories and retained work are inspected.

## What we build on

Agent PR #109 contains an OpenShell setup path, MCP integration, installer changes, and process-control propagation. Runtime #8, Runtime #9, and VibeComfy #160 are merged dependencies to reconcile against the candidate. See [inputs](inputs.md) for historical identities and limits.

## Sequence

Inspect and reconcile inputs, then scope executable tasks and selectors. Define which app and backend processes run inside the sandbox and which clients remain outside; specify supported platforms, default restrictions, and disclosed exceptions for host-folder sharing or host ComfyUI access. Coordinate first use with [onboarding](../20-zero-to-first-image/plan.md), [agent setup](../16-streamlined-agent-experience/plan.md), and [inference routing](../12-multiple-inference-routes/plan.md). The task outline is in [tasks](tasks.md).

## Completion

Users can choose, configure, run, and reliably stop the supported full-stack sandbox, understanding its granted access, outside client boundary, external inference data flow, and residual risks. Focused positive and negative checks establish the claims on the integrated candidate. This does not prove absolute safety or qualify unsupported platforms. Integration is subject to the existing `pre-main` destination and publication authority in the [shared run contract](../../agent/shared/run-contract.md).

## Read next

- [tasks.md](tasks.md): draft work outline and scoping needed before dispatch.
- [inputs.md](inputs.md): historical work, dependencies, and source identity requirements.
