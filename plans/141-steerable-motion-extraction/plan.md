# Steerable Motion extraction

**Project:** Steerable Motion extraction

**Goal:** Creators get the same H3 generator by default from a separately maintained Astrid pack and can upgrade or recover it without breaking existing projects.

**Status:** active

**Owner:** steerable-motion-orchestrator

**Estimate:** 11–20 engineering days including 1–2 for cleanup and 2–4 for workflow isolation, preflight and installed author proof

**Waiting on:** open `R1.x` review rows and `EX-6` offline dry-run (`R19-SM-EX6-OFFLINE-DRYRUN`) in [steerable-motion](../../releases/18/briefs/steerable-motion.md); public cutover (`EX-2a`) remains a separate owner decision.

**Start:** [Astrid agent start document](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Steerable Motion lane](../../releases/18/briefs/steerable-motion.md)

**Vision gaps:** [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

[Steerable-Motion](https://github.com/banodoco/Steerable-Motion) is one native Astrid pack. A clone's root contains `pack.yaml` with ID `steerable_motion`. Retire `h3_av` entirely as a package, folder, import path, dependency, installed identity and extension namespace. H3 is the model Steerable Motion runs. Preserve VibeComfy, the four [steering subpacks](../../releases/18/evidence/scoping/steerable-motion-subpacks.md) and access to saved work.

### Fifth default after extraction

[Plan 144](../144-composable-processing/plan.md) owns Tessera as an independently versioned and removable processing workflow contributed through VibeComfy. It keeps the upstream nodes pinned separately. Preserve the four-provider qualification with Plan 140. After the fifth pack qualifies, add `tessera` to `default_addons` and stage six independent trees including the host using Plan 142. Fresh approved installs include Tessera. Execution and extra model downloads require selection. Preserve opt-outs on upgrade. Missing or removed Tessera leaves stock generation usable. EX-5 supplies the installed baseline and does not wait for finishing, Passes or GPU qualification of Tessera.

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
  subpacks/                 First-party source packages
    nkd/                    Event Curve guides
    ramp/                   Per-reference strength
    dials/                  Steering from a selected dial
    context_smashing/       Omni Reference Blend only
    tessera/                Video finishing, added by Plan 144 after qualification
```

Each steering child has its own `pack.yaml`, `extensions/steerable_motion.provider/`, documentation and tests. The host declares `default_addons: [nkd, ramp, dials, context_smashing]` on the four-provider candidate. Keep the provider point and the VibeComfy contribution at the root. Preserve the supported library point used by Dials. No parent field or nested installed copies.

Install from a reviewed commit with `--pack-id steerable_motion --subpath .`. [Plan 142](../142-pack-relationships/plan.md#bundled-source) stages five independent trees. Use the same projection for local development and the generated flat release. The host digest excludes child source by construction. A changed child needs its own review and pin.

Offer all four steering providers on a fresh approved installation during extraction. If a direct source lacks approved same-origin child pins, explain the skips and allow the host alone. Preserve independent choices on upgrade. Never switch origin silently.

Organize by responsibility. A request enters through the workflow hook. Generation resolves media and the provider contract resolves contributions. Only H3 code translates these into a model graph. Verify output before returning it to Astrid. Keep a single implementation of each step. Move donor modules with parity tests and keep their behavior. Avoid a general backend interface with only one model. Keep generic jobs, project state and the installer in Astrid.

**Ownership.** Steerable-Motion owns the four steering packs and the future finishing pack. Plan 141 moves NKD and Dials and supplies a stock fixture. Plan 140 implements RAMP and Context Smashing and joins all four. Keep generated snapshots in poms_packs. Third parties may publish in independent repositories and implement `steerable_motion.provider` through the public schema and test kit. Retake calls the public entry and remains separately authored in poms_packs. Keep existing access through [143](../143-retake-workflow/plan.md).

### VibeComfy boundary

Steerable Motion contributes the public `h3` entry through `vibecomfy.workflows`. Use one [authoring path](evidence/workflow-authoring.md#start-here) from a standalone recipe to an installed generator.

| Where a change belongs | Responsibility | Example with one image placed twice |
| --- | --- | --- |
| VibeComfy Python SDK | Construct, edit, validate and compile a workflow. Own the canonical workflow bundle format. | Wire both inputs and preserve their connections on reload. |
| Astrid, including its VibeComfy pack | Discover the selected pack, bind the job, stage media, run the engine and verify the returned files. Own the managed media archive and execution record. | Store the bytes once. Retain two bindings with separate lineage through local and remote preparation. |
| Steerable Motion and its providers | Interpret the shot, compose H3 nodes, apply provider rules and decide timing and output composition. | Keep the two occurrences distinct. RAMP can change the second strength without touching the first. |

Keep template-only use free of hooks. A variable graph adds a deterministic adapter returning the workflow, bindings and plan. Use the [injected helpers](evidence/shared-capabilities.md) only where needed. A recipe must never need an Astrid registry, a private host import or knowledge of job directories. Pass engine facts per invocation. The host verifies evidence against the final file and job attempt.

Follow the [declaration and isolation tests](evidence/vibecomfy.md). Distinguish the pack dependency from the imported Python distribution. Keep the exact SDK pin in the engine recipe. Derive calls from the admitted contribution. Reject production dispatch by generator name, graph node substring, donor import, hard-coded job folder or private receipt label. Keep H3 timing and provider rules out of the shared helpers. Prove a second use before expanding the SDK.

### Simplify the extracted pack

Freeze the donor behavior before [the cleanup pass](evidence/cleanup.md). Remove unused code, keep test-only builders outside the installed pack and [remove LanPaint entirely](evidence/cleanup.md#remove-lanpaint-completely). Ship no archived copy, fallback or dependency. Prefer direct Python functions and existing VibeComfy handles over a host-only callback framework. Keep the public kit, active discovery template, provider contracts and exact media behavior.

### Identity cutover

Follow the [migration cases](../../releases/18/evidence/scoping/steerable-motion-subpacks.md#upgrades). Replace the host, provider dependencies, contribution targets and release inventory together. Read legacy IDs only at the upgrade boundary. Translate known references into a new revision, preserve original receipts and pinned history, and refuse ambiguous replays with recovery instructions. No compatibility pack, dual registration or permanent forwarding import. Make the migration idempotent and rollback restore the complete previous set. Never rewrite a third party's files behind their back.

Put a [ComfyUI recovery link](evidence/legacy-readme.md) immediately below the successor README title. Rehearse installation and recovery from that link using the frozen version and pinned Wan and AnimateDiff examples. Publishing the transition, changing the legacy branch and retiring the Manager entry need separate authority. Exclude ongoing ComfyUI compatibility, new controls and a second host identity.

## Existing work and decision

[Plan 47](../47-pack-stress-tests/plan.md) tests portable fixtures. H3 adds real built-in imports, a cached worker and existing projects to migrate. Reuse its transaction tests and the admitted workflow hooks. An editable copy in Agent would leave two sources to maintain. See [sources, alternatives and owner choice](inputs.md#planning-evidence).

## Sequence and readiness

After the lane starts, reconcile the donor with the H3 lane and stage unchanged behavior alongside the legacy rehearsal. Prove hooks with built-ins masked before removing the donor. Switch the Agent and default group together, then verify actual worker behavior after a failed upgrade and rollback. See [tasks](tasks.md). Use a flat stock fixture for EX-5 until PK-10 is joined. Final direct-source parity is checked in PK-4 and SM-10. No dependency on RAMP or Retake extraction.

## Interfaces and handoff

The H3 lane supplies the integrated donor tree and the disposition of later changes from Plans 67, 107, 116 and 126. Record each retained commit or exclusion. Transfer H3 writes once at the agreed revision. Hand [142](../142-pack-relationships/plan.md), [143](../143-retake-workflow/plan.md) and [140](../140-h3-reference-controls/plan.md) the source SHA, root manifest, tree digest, admitted API, hook contract, installed Agent and bundle pins, stock fixtures and rollback pair. Changes after handoff require reconciliation before release qualification.

## Completion

EX-12 must prove LanPaint is absent, account for other removals or justified exceptions and pass the stock parity checks. Before switching the default, replay the combined recipe and hooks with the real shared writer and finish helper. Require both [acceptance cases](evidence/shared-capabilities.md) to pass. EX-11 must show a second independently installed workflow can build and finish without source edits to the host. A failing unrelated contributor must not break discovery or a selected job. At EX-3 install the isolated host-only root fixture. At EX-5 install the projected flat stock fixture. Each exposes exactly one host, `steerable_motion`. PK-4 owns the later direct bundled-source check and SM-10 the complete four-default check. An Agent wheel without the donor succeeds. Prove that the legacy ID, point and Python module cannot resolve. Reopen an existing project, compare stock requests and results against the donor, preserve opt-outs, then exercise interrupted activation and restore the old working pair. A missing host must leave unrelated commands usable and give H3 callers a repair action. Link integrated PRs, installed results and the legacy recovery rehearsal in the completion PR. Stock parity proves neither RAMP quality nor publication readiness for other packs.
