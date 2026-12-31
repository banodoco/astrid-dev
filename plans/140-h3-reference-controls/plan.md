# Steerable Motion reference controls

**Project:** Steerable Motion reference controls

**Goal:** Creators and agents can control each reference separately in Steerable Motion through a shared extension point, with RAMP and blend paired inputs through Context Smashing. Qualify the four removable defaults.

**Status:** active

**Owner:** steerable-motion-orchestrator

**Estimate:** 12–21 engineering days plus separately authorized GPU time

**Waiting on:** integrated H3 and shot-input revisions for the joined proof in [steerable-motion](../../releases/18/briefs/steerable-motion.md), and separately approved GPU limits for live qualification.

**Start:** [Contributor guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Issue #4790](https://github.com/banodoco/astrid-dev/issues/4790)

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) and [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md).

## Outcome and scope

In an H3 shot I leave a character at 1.00, set a street image to 0.65 and reduce a blockout video to 0.30. I can control its attached sound separately from a voice recording. A slider, number and reset sit on each eligible input. An agent can discover and edit those same values. Two uses of one file retain distinct settings through reorder, save, undo and regeneration. The inspector explains which provider will run, any extra cost, and how to recover if it is missing.

[Plan 141](../141-steerable-motion-extraction/plan.md) owns extraction, legacy recovery and stock parity. Consume its single installed `steerable_motion` and preserve the `h3` entry. [Plan 142](../142-pack-relationships/plan.md) owns the general pack management experience. [Plan 143](../143-retake-workflow/plan.md) calls the public generation entry. Direct editing must also work without Retake.

The separately installable `Steerable-Motion/subpacks/ramp/` pack depends on `steerable_motion` and supplies the RAMP implementation. Steerable Motion selects it as a soft, removable default companion, like NKD. Installing it alone never activates a patch. An all-neutral shot uses stock H3 without provisioning any RAMP node. Keep RAMP-specific policy and worker code in the companion.

Start with constant soft strength on native generated reference conditioning. Propose 0–1 with 1 neutral and 0 minimum influence, subject to real qualification. Audio strength is influence, not volume. Keep exact pixels, PCM, edit permission, timelines, guides, noise masks and scheduling under existing ownership. Exclude replacement audio, unresolved sources and unqualified routes. Defer boosts in the UI, animation, masks, calibration, advanced binding and bridge or continuation variants.

### Context Smashing

Add `subpacks/context_smashing/` for **Omni Reference Blend** only. A creator selects two compatible Omni inputs A and B, then adjusts context mix and reference latent mix independently. The [contract and proof](../../releases/18/evidence/scoping/steerable-motion-subpacks.md#context-smashing) require a real two-input join before information is lost. No other H3 Experiments contribution ships. This operation is distinct from RAMP strength. Both packs can be installed together. Refuse unverified combinations on the same job.

## Existing work and decision

Extend [Plan 66](../66-h3-composable-core/plan.md) for per-occurrence data, reuse [67](../67-h3-community-steering/plan.md) for defaults, [116](../116-h3-optional-steering-extras/plan.md) for selected bindings and [126](../126-timeline-statuses/plan.md) for shot inputs. Deliver the shared extension, a strength provider, a distinct two-input blend and an independent alternative strength fixture. [Inputs](inputs.md#planning-evidence) records why the new binding, delivery proof and attention checks are necessary.

## Sequence and readiness

1. **Shared contract, 2–4 days.** Resolve one stable ID per placement against the actual encoded inputs. Probe node delivery and evidence on the installed path. Prove a second provider before committing clients to the contract.
2. **Authoring, 2–3 days.** Wire shot edits and reset through both clients using the same schema.
3. **RAMP, 3–5 days.** Use the reviewed contract and compiler binding. Include a pinned deterministic CPU replay and refusal cases. If delivery or attention coverage is unobservable, stop the affected work and re-estimate the missing prerequisite.
4. **Blend and remaining defaults, 4–7 days.** SM-15 probes the pinned blend early. RS1 includes its generic inputs. SM-16 integrates the two-input path. SM-17 verifies NKD and Dials on the installed route. Re-estimate if the worker lacks a usable Dials loader or library.
5. **Joined candidate, 1–2 days plus live qualification.** Test all four removable defaults in one installed bundle and capture evidence on one supported worker configuration. A live result is required before shipping the default.

[Tasks](tasks.md) include one agreed contract review and one final review. Follow the [Release 18 lane](../../releases/18/briefs/steerable-motion.md) for holds and source coordination.

## Interfaces and handoff

The admitted provider declares intent, qualified kind, modalities and per-reference JSON Schema using the existing discovery point. H3 validates target and provider, resolves the effective slots for each pass and supplies one versioned data-only binding to the existing model socket. The RAMP pack converts the binding to anchors and verifies the actual attention path. The App renders generic fields. Only the mechanism is pack-specific. See the [worked example](inputs.md#references).

Deliver the tested Agent, App, Steerable Motion, upstream RAMP, default distribution and engine revisions together with tree digests, fixture, dry run and corresponding executed receipt. The release owner consumes qualified pins. Preserve the prior default bundle for rollback.

## Completion

A clean Agent installation without bundled H3 code discovers exactly one external `steerable_motion`. On upgrade, preserve existing jobs, saved shots, receipts, entry names, NKD and user choices. Prove stock H3 with RAMP removed. A fresh default installation includes exactly NKD, RAMP, Dials and Context Smashing as Steerable Motion companions. Exercise each independently and pass the example above. Require one qualified result for the blend and one for the Dials rack with a selected asset. Reopening and editing from the other client preserves the intended occurrences. Both dry run and worker report the effective mapping. A different pack adds an image-only control with no provider-specific H3 or App edit. A competing strength provider requires one explicit choice. Uninstall, update and rollback respect opt-outs, leave ordinary H3 usable and make active saved effects fail with a remedy.

Demonstrate the trained-model result with same-seed comparisons, cost and creator inspection. Prove a requested effect cannot silently disappear or change semantics after a failed call, worker retry or provider change. Attach reproducible installed-path evidence and scoped limitations to the completion PR before any default release.
