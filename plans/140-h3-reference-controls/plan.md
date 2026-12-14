# Steerable Motion for Astrid

**Project:** Steerable Motion for Astrid

**Goal:** Astrid includes Steerable Motion as its independently maintained H3 audiovisual pack, so creators and agents can control each reference separately with RAMP available by default.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 20–32 engineering days plus authorized GPU time

**Waiting on:** Integrated H3 and shot-input revisions for the joined proof, review budget and run authority

**Start:** [Contributor guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Issue #4790](https://github.com/banodoco/astrid-dev/issues/4790)

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) and [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md).

## Outcome and scope

In an H3 shot I leave a character at 1.00, set a street image to 0.65 and reduce a blockout video to 0.30. I can control its attached sound separately from a voice recording. A slider, number and reset sit on each eligible input. An agent can discover and edit those same values. Two uses of one file retain distinct settings through reorder, save, undo and regeneration. The inspector explains which provider will run, any extra cost, and how to recover if it is missing.

**Steerable Motion is the whole H3 pack.** Make [banodoco/Steerable-Motion](https://github.com/banodoco/Steerable-Motion) the independent source of truth for `h3_av/`, including its compiler, workflows, schemas, extension point, test kit, documentation and tests. Preserve the `h3_av` ID, existing `h3` entry and saved requests. Astrid includes that pack at a reviewed revision by default. Agent retains the generic pack loader, CLI and job infrastructure. The App, Runtime, VibeComfy and other packs stay in their own homes. The repository boundary is a versioned pack dependency. No Git submodule or checkout is required at runtime.

Alongside the host, a separately installable `h3_ramp/` pack depends on `h3_av` and supplies the RAMP implementation. H3 selects it as a soft, removable default companion, like NKD. Installing it alone never activates a patch. An all-neutral shot uses stock H3 without provisioning any RAMP node. Preserve the ComfyUI release on a named branch and immutable pin, link it in the README and document the intentional compatibility break. The new main branch does not have to load old ComfyUI workflows.

Start with constant soft strength on native generated reference conditioning. Propose 0–1 with 1 neutral and 0 minimum influence, subject to real qualification. Audio strength is influence, not volume. Keep exact pixels, PCM, edit permission, timelines, guides, noise masks and scheduling under existing ownership. Exclude replacement audio, unresolved sources and unqualified routes. Defer boosts in the UI, animation, masks, calibration, advanced binding and bridge or continuation variants.

## Existing work and decision

Extend [Plan 66](../66-h3-composable-core/plan.md) for per-occurrence data, reuse [67](../67-h3-community-steering/plan.md) for defaults, [116](../116-h3-optional-steering-extras/plan.md) for selected bindings and [126](../126-timeline-statuses/plan.md) for shot inputs. This picks up H3 extraction deferred by [Plan 06](../06-packs/plan.md) and [Plan 17](../17-vibecomfy-extensibility/plan.md). The deliverable includes an independently installable H3 host, the shared extension, one working research provider and a second independent fixture. [Inputs](inputs.md#planning-evidence) records why the new binding, delivery proof and attention checks are necessary.

## Sequence and readiness

1. **Foundation, 7–11 days.** In parallel, stage the unchanged H3 pack and prove its external loading boundary, record the legacy cutover checklist, define a host-owned binding with two fixtures, and reproduce the runtime and installation constraints. Review the shared contract before clients depend on it.
2. **Usable feature, 9–14 days.** Migrate built-in consumers to the admitted pack. Wire through immutable shot edits, recipe, inspector and CLI. In parallel implement the adapter, delivery and measured compatibility. Join at an installed multi-reference job.
3. **Default qualification, 4–7 days plus GPU time.** Exercise the actual default install and upgrade path with candidate pins, prove recovery and qualify a trained H3 workflow before recommending a release.

[Tasks](tasks.md) propose two review rounds total, one after the contract and one at completion. Scope review does not allocate a release, change the original repo, authorize spending or start a run.

## Interfaces and handoff

The admitted provider declares intent, qualified kind, modalities and per-reference JSON Schema using the existing discovery point. H3 validates target and provider, resolves the effective slots for each pass and supplies one versioned data-only binding to the existing model socket. Steerable Motion converts the binding to RAMP anchors and verifies the actual attention path. The App renders generic fields. Only the mechanism is pack-specific. See the [worked example](inputs.md#references).

Deliver the tested Agent, App, Steerable Motion, upstream RAMP, default distribution and engine revisions together with tree digests, fixture, dry run and corresponding executed receipt. The release owner consumes qualified pins. Preserve the prior default bundle for rollback.

## Completion

A clean Agent installation without bundled H3 code discovers exactly one external `h3_av`. On upgrade, preserve existing jobs, saved shots, receipts, entry names, NKD and user choices. Prove stock H3 with RAMP removed. A fresh default installation passes the example above. Reopening and editing from the other client preserves the intended occurrences. Both dry run and worker report the effective mapping. A different pack adds an image-only control with no provider-specific H3 or App edit. A competing strength provider requires one explicit choice. Uninstall, update and rollback respect opt-outs, leave ordinary H3 usable and make active saved effects fail with a remedy. At cutover, rehearse recovery from an updated old clone using the documented frozen revision. The original examples and dependencies remain available there.

Demonstrate the trained-model result with same-seed comparisons, cost and creator inspection. Prove a requested effect cannot silently disappear or change semantics after a failed call, worker retry or provider change. Attach reproducible installed-path evidence and scoped limitations to the completion PR before any default release.
