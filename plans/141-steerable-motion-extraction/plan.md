# Steerable Motion extraction

**Project:** Steerable Motion extraction

**Goal:** Creators get the same H3 generator by default from a separately maintained Astrid pack and can upgrade or recover it without breaking existing projects.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 5–8 engineering days

**Waiting on:** Release 18 resume and lane go, integrated H3 donor for parity, approved migration pins for the installed proof

**Start:** [Astrid agent start document](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Steerable Motion lane](../../releases/18/briefs/steerable-motion.md)

**Vision gaps:** [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

Steerable Motion **is** the H3 audiovisual pack. Make [Steerable-Motion](https://github.com/banodoco/Steerable-Motion) the authoring home of `h3_av/`, including compiler, workflows, schemas, tests, resources, skills and provider point. Keep the `h3_av` ID, `h3` entry, VibeComfy dependency, removable NKD default and saved requests. Preserve Retake's current entry until [143](../143-retake-workflow/plan.md) takes it over. Leave the generic loader, generation infrastructure and CLI in Agent. The App and Runtime stay in their own repositories.

Prepare the legacy ComfyUI archive, warning and recovery instructions in a disposable rehearsal. Publishing the transition, changing the legacy branch and retiring the Manager entry need separate authority. Exclude ongoing ComfyUI compatibility, new controls and a second host identity.

## Existing work and decision

[Plan 47](../47-pack-stress-tests/plan.md) tests portable fixtures. H3 adds real built-in imports, a cached worker and existing projects to migrate. Reuse its transaction tests and the admitted workflow hooks. An editable copy in Agent would leave two sources to maintain. See [sources, alternatives and owner choice](inputs.md#planning-evidence).

## Sequence and readiness

After the lane starts, reconcile the donor with the H3 lane and stage unchanged behavior alongside the legacy rehearsal. Prove hooks with built-ins masked before removing the donor. Switch the Agent and default group together, then verify actual worker behavior after a failed upgrade and rollback. See [tasks](tasks.md). No dependency on RAMP, new menus or Retake extraction.

## Interfaces and handoff

The H3 lane supplies the integrated donor tree and the disposition of later changes from Plans 67, 107, 116 and 126. Record each retained commit or exclusion. Transfer H3 writes once at the agreed revision. Hand [142](../142-pack-relationships/plan.md), [143](../143-retake-workflow/plan.md) and [140](../140-h3-reference-controls/plan.md) the source SHA, subpath, tree digest, admitted API, hook contract, installed Agent and bundle pins, stock fixtures and rollback pair. Changes after handoff require reconciliation before release qualification.

## Completion

A clean Agent wheel with no bundled H3 loads exactly one verified host. Reopen an existing project, compare stock requests and results against the donor, preserve opt-outs, then exercise interrupted activation and restore the old working pair. A missing host must leave unrelated commands usable and give H3 callers a repair action. Link integrated PRs, installed results and the legacy recovery rehearsal in the completion PR. Stock parity proves neither RAMP quality nor publication readiness for other packs.
