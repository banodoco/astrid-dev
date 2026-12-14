# Steerable Motion extraction

**Project:** Steerable Motion extraction

**Goal:** Creators get the same H3 generator by default from a separately maintained Astrid pack and can upgrade or recover it without breaking existing projects.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 7–12 engineering days including identity migration

**Waiting on:** Release 18 resume and lane go, integrated H3 donor for parity, approved migration pins for the installed proof

**Start:** [Astrid agent start document](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Steerable Motion lane](../../releases/18/briefs/steerable-motion.md)

**Vision gaps:** [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

[Steerable-Motion](https://github.com/banodoco/Steerable-Motion) is one native Astrid pack. A clone's root contains `pack.yaml` with ID `steerable_motion`. Retire `h3_av` entirely as a package, folder, import path, dependency, installed identity and extension namespace. H3 is the model Steerable Motion runs. Preserve VibeComfy, the NKD recommendation and access to saved work.

### Repository layout

```text
Steerable-Motion/
  README.md                 Install, generate a shot, write an extension
  pack.yaml                 Single manifest and public entry
  extensions/
    points/                 Provider contract and schema
    vibecomfy.workflows/    Thin integration with Astrid's execution path
  schemas/                  Authored requests and versioned data
  generation/               Validate requests, resolve inputs and compose output
  providers/                Select contributions, check conflicts and bind targets
  h3/                       Model graph, masks, timing and engine requirements
  workflows/                Pinned templates and resources
  docs/                     Creator recipes and pack-author examples
  tests/                    Parity, contract and installed-pack fixtures
```

Install the source root at a reviewed commit with `--pack-id steerable_motion --subpath .`. The installer stages it under its pack ID. For direct local discovery, check out the repo into a directory named `steerable_motion`. This is the checkout name, with no second directory inside it.

The approved Astrid distribution can offer NKD and, after qualification, RAMP from its pinned group. A direct developer install from the generator repository has a different origin. Keep the host usable with required dependencies, show why companions were skipped and offer a separate reviewed install when available. Never silently change a user's chosen origin.

Organize by responsibility. A request enters through the workflow hook. Generation resolves media and the provider contract resolves contributions. Only H3 code translates these into a model graph. Verify output before returning it to Astrid. Keep a single implementation of each step. Move donor modules with parity tests and keep their behavior. Avoid a general backend interface with only one model. Keep generic jobs, project state and the installer in Astrid.

**External packs.** Publish `steerable_motion.provider`. A third party can implement it from the documented schema, example and test kit without importing generator code. Keep the existing provider sources in poms_packs. Stage Retake and RAMP as independent ordinary packs there too. Retake calls the public generation entry. RAMP implements the point. Keep old Retake access during transition until [143](../143-retake-workflow/plan.md) takes ownership. The final generator checkout contains neither companion.

### Identity cutover

Replace the host, provider dependencies, contribution targets and release inventory together. Read legacy IDs only at the upgrade boundary. Translate known references into a new revision, preserve original receipts and pinned history, and refuse ambiguous replays with recovery instructions. No compatibility pack, dual registration or permanent forwarding import. Make the migration idempotent and rollback restore the complete previous set. Never rewrite a third party's files behind their back.

Prepare the legacy ComfyUI archive, warning and recovery instructions in a disposable rehearsal. Publishing the transition, changing the legacy branch and retiring the Manager entry need separate authority. Exclude ongoing ComfyUI compatibility, new controls and a second host identity.

## Existing work and decision

[Plan 47](../47-pack-stress-tests/plan.md) tests portable fixtures. H3 adds real built-in imports, a cached worker and existing projects to migrate. Reuse its transaction tests and the admitted workflow hooks. An editable copy in Agent would leave two sources to maintain. See [sources, alternatives and owner choice](inputs.md#planning-evidence).

## Sequence and readiness

After the lane starts, reconcile the donor with the H3 lane and stage unchanged behavior alongside the legacy rehearsal. Prove hooks with built-ins masked before removing the donor. Switch the Agent and default group together, then verify actual worker behavior after a failed upgrade and rollback. See [tasks](tasks.md). No dependency on RAMP, new menus or Retake extraction.

## Interfaces and handoff

The H3 lane supplies the integrated donor tree and the disposition of later changes from Plans 67, 107, 116 and 126. Record each retained commit or exclusion. Transfer H3 writes once at the agreed revision. Hand [142](../142-pack-relationships/plan.md), [143](../143-retake-workflow/plan.md) and [140](../140-h3-reference-controls/plan.md) the source SHA, root manifest, tree digest, admitted API, hook contract, installed Agent and bundle pins, stock fixtures and rollback pair. Changes after handoff require reconciliation before release qualification.

## Completion

A clean install from the repository root and the released default bundle each expose only `steerable_motion`. An Agent wheel without the donor succeeds. Prove that the legacy ID, point and Python module cannot resolve. Reopen an existing project, compare stock requests and results against the donor, preserve opt-outs, then exercise interrupted activation and restore the old working pair. A missing host must leave unrelated commands usable and give H3 callers a repair action. Link integrated PRs, installed results and the legacy recovery rehearsal in the completion PR. Stock parity proves neither RAMP quality nor publication readiness for other packs.
