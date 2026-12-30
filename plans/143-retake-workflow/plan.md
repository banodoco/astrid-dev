# Retake workflow

**Project:** Retake workflow

**Goal:** A creator can install Retake separately, revise a shot with Steerable Motion and keep the approved take and timeline when Retake is removed.

**Status:** active

**Owner:** steerable-motion-orchestrator

**Estimate:** 3–6 engineering days

**Waiting on:** `RT-4`'s separately authorised real stock H3 job (Owner GPU gate). Its `$0` CPU integration proof is actionable now: `tests/integrations/test_retake_scene.py` is present on `banodoco/astrid-agent:release/19/plan-143` (blob `333f24d1e3a7bd3bc51c853a922d3db2fdcc069b`), with `RT-3b1`/`RT-3b2` landed as pack PRs `banodoco/poms_packs#9` and `banodoco/Steerable-Motion#127` (steerable-motion-orchestrator, 30 Dec 2026, [#4869](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8231359729)).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [catalog](../index.md).

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) and [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md).

## Outcome and scope

Install `retake` from poms_packs as an independent workflow that calls `steerable_motion`. The user starts Retake to plan a scene, prepare materials, choose a method, compare takes and finish the edit. Keep existing users' access through the split. For a picture edit, choose an advertised H3 recipe and check its required inputs before requesting a job. Keep and voice-only paths leave the picture unchanged and never provision H3 weights.

Retake owns creative guidance. Astrid owns project documents, media, jobs and approval state. Steerable Motion owns generation and technical validation. Defer a general workflow engine, alternative generators and a bespoke Retake editor.

## Existing work and decision

The [source evidence](inputs.md#planning-evidence) identifies the embedded skills, installed names and shot advice that need to move together. Moving just the folder breaks installed links. A separate pack provides an independent entry and removal path while retaining one public H3 route. The [owner selected one Release 18 lane](../../releases/18.md#rulings).

## Sequence and readiness

After launch reconcile [Plan 126](../126-timeline-statuses/plan.md) and [Plan 141](../141-steerable-motion-extraction/plan.md). Inventory and stage the workflow against a pinned donor while the external host is being prepared. Switch the distribution only when the installed consumer works with that host. Coordinate discovery with [Plan 142](../142-pack-relationships/plan.md). [Tasks](tasks.md) separate the stock proof from the combined lane demonstration. Release 18 is paused.

## Interfaces and handoff

Consume versioned shot plans, templates, media IDs and the public `h3` generation entry. Return the job identity, receipt and verified draft through ordinary project operations. Require creator approval before treating a changed take as approved. Provide the lane with the installed manifest, source and distribution digests, fixture project, redacted request and receipt, and before/after document and take IDs at exact tested commits. [Plan 140](../140-h3-reference-controls/plan.md) can reuse this shot with controls enabled. Retake never calls RAMP or imports private H3 modules. Bind the picture call to Steerable Motion’s admitted public operation. A saved workflow also named h3 cannot silently replace it. Retake needs no VibeComfy SDK import. Discover optional reference strength via its public entry. Only the specific request that asks for an unavailable effect is blocked. Do not require RAMP to install or open Retake.

## Completion

Upgrade a project with an existing checklist, revise one shot through the installed entry, explicitly approve the draft and reopen it after removing Retake. Reinstall and resume the same checklist. With H3 unavailable, explain how to restore picture generation before submission. Demonstrate keep and voice-only paths without an H3 job. Attach focused checks and integrated results to the completion PR. A recorded worker response proves wiring only. Use a separately authorised live job for actual generation evidence.
