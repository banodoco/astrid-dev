# Inputs — Steerable Motion extraction

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — [Release 18 ruling](../../releases/18.md#rulings), 14 December 2026. The owner selected one lane covering extraction, pack relationships, Retake and reference controls. This plan takes the stock migration out of [the original proposal](https://github.com/banodoco/astrid-dev/pull/4791).

**Prior art:** [H3 manifest](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L27-L31) already owns the generation entry and recommends NKD. Isolated checks found missing external pack API compatibility, refused missing VibeComfy and rejected duplicate host IDs. A trial API declaration only passed the narrow compatibility check. [Plan 47](../47-pack-stress-tests/tasks.md) supplies the installer fixture pattern.

**Guide-frame report (15 December 2026).** The owner asked how to use Ablejones’ node for degradation around a guide. [Hivemind and source trace](evidence/latent-masks.md) distinguish guide conditioning, native editing and provider masks. Capture the baseline during extraction. Any change to mask semantics or worker dependencies remains a separate proposal.

**Approach:** Move the verified implementation to one root pack. Retire the donor name and organize modules by responsibility. Reuse the existing atomic installer with reviewed release snapshots. A second wrapper pack would duplicate identity. A Git submodule alone would leave the built-in imports and worker cache unchanged.

**Challenge:** Reviewed — [prior host review](../140-h3-reference-controls/evidence/sense-check.md) called for observable worker switching. Track the split and its cross-plan dependencies in the [lane review](../../releases/18/evidence/scoping/steerable-motion.md).

**Proof and limits:** Require installed parity, crash recovery, exact pin and behavior checks and a simulated legacy restore. No production cutover or GPU quality claim follows.

**Review rounds:** Agreed by the owner on 14 Dec 2026 ([ruling](../../releases/18.md#rulings)). R at most 1 round to check installed upgrade, rollback and legacy recovery together.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits. **Check-ins:** hourly after launch until handoff.

**Readiness:** 2026-12-15 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:71d9dd29f2b7a8aedefdc362e470d6510ce1f423bfee94e3f8d47bae92146913
## Owner decisions

- 15 Dec 2026 · Owner accepted the [processing scope](../144-composable-processing/inputs.md#planning-evidence). Keep the four steering providers as the extraction baseline. Plan 144 qualifies the fifth default independently. At the next authorized reconciliation the lane orchestrator checks the changed proofs against the current donor and holder before dispatch. Existing release, grant and review limits stand.

- D1 · 14 December 2026 · [Owner direction](https://github.com/banodoco/astrid-dev/issues/4790#issuecomment-7708438722) and [lane ruling](../../releases/18.md#rulings) · Use the existing repository for the independent H3 pack. Keep the ComfyUI version recoverable. A breaking Manager update is acceptable. Plan the transition only.

- D2 · 14 December 2026 · [Owner clarification](../../releases/18.md#rulings) · Steerable Motion replaces h3_av outright. The root manifest, new identity and independent companion sources implement that direction. Earlier guidance to preserve the old package ID is superseded.

- D3 · 14 December 2026 · Direct owner instruction in the planning conversation supersedes the earlier conditional retention proposal. [Remove LanPaint completely](evidence/cleanup.md#remove-lanpaint-completely) from the successor and its distribution. Preserve native H3 edits and immutable records. The separate ComfyUI repository rehearsal remains in scope.

## Source identities

The H3 donor above and [Agent R18 104514d2](https://github.com/banodoco/astrid-agent/commit/104514d22d08c4533f7c78c0736168b990ec87d8) are research snapshots. Refresh release heads, legacy main, provider pins and retained donor changes before writing product code. Record actual base SHAs and landing refs for Agent and Steerable-Motion with the Lead. Use `release/18/plan-141` into `release/18/main` in release-branch repositories and the [landing rule](../../agent/shared/pipeline.md#branches-and-pull-requests) elsewhere. Stage [poms_packs](https://github.com/banodoco/poms_packs) snapshots in scratch. Land updated companion declarations by reviewed pack PR before switching the default bundle. [Release validation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/release_manifest.py#L211-L223) requires one repository and commit across the group. Re-pin every group entry together to one commit. Verify the renamed NKD and Dials digests and unchanged unrelated subtree digests. Record separate projected host and child digests under the [four-pack ruling](../../releases/18/evidence/scoping/steerable-motion-subpacks.md).

**Pack pins.** The two pack repositories this plan reaches by pack PR, each at the revision a card branches `task/141/<card>` from. Steerable Motion keeps the `main` revision recorded under [Repository cutover](#references); poms_packs `main` is the latest bundle head, the repository having no release branch. Recorded by the Lead, 16 Dec 2026, R70/R77 ([#4341/7775469780](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7775469780)):

| Repository | Pin |
| --- | --- |
| Steerable-Motion | `1b18a647f70528076156d6b9867d4684bab0e148` |
| poms_packs | `81dcf0b499217532140b3392b723b28575e6f7af` |

## References


**Workflow boundary.** [Pinned source findings and probes](evidence/vibecomfy.md) extend the earlier metadata-only check. EX-1 validates every import in the actual installable payload. EX-9, EX-3, EX-10 and EX-11 close selection, worker, preflight and author isolation gaps. Keep the activation and publication holds.

**Shared capabilities.** [Astra review and CPU probes](evidence/shared-capabilities.md) show that the generic archive writer mishandles repeated files and that the finish interface needs a supported result constructor. Both are acceptance requirements before EX-4. Keep model-specific time and composition local. Exercise isolated engine facts across overlapping calls.

**Authoring evidence.** The [source map and CPU probe](evidence/workflow-authoring.md#source-map-and-limits) track SDK versions, other generators and the missing bundle in the documented author path. EX-3 closes that gap. EX-11 checks the same recipe standalone and installed.

**Cleanup decision.** The [cleanup pass](evidence/cleanup.md) covers unused code, test-only adapters and the active discovery graph. Prefer removal and existing SDK calls. Record evidence for any permitted exception.

**Extraction hazards.** [VibeComfy local handoff](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/vibecomfy/local_job.py#L268-L276), [execution and lineage](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/vibecomfy/local_job.py#L462-L522), [child checks](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/vibecomfy/actions/run/run.py#L690-L703) and [Plan 126 shot warnings](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L439) directly import the built-in H3 namespace. Route through the selected pack's [admitted workflow hooks](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/generation/workflows.py#L143-L194), extending only for missing operations. Do not reverse the H3 → VibeComfy dependency. Move [wheel-specific masks](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/pyproject.toml#L190-L191) into tested pack resources. Compare source-free, mixed-reference, edit and continuation goldens before adding strength. A fresh external install must work with the bundled module absent from Python's search path.

**Upgrade invariant.** Exactly one admitted H3 host per installed generation. [The current loader](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/extensions/vibecomfy.workflows/hooks.py#L36-L51) caches the package in the process. Restart after draining or isolate imports by verified pack generation. Test behavior as well as reported pins across A → B → A. Stage compatible Agent and pack pins together and verify the host and companions before switching. Keep the last working pair until publication succeeds. During upgrade, drain or finish in-flight jobs on their original pinned generation. Refuse unreproducible old requests with a restore path. Retry a crash by recorded bundle digest. Roll back the Agent and default group together, preserving opt-outs. A missing host disables H3 with repair guidance while unrelated commands still work. Missing RAMP leaves neutral H3 intact.

**Repository cutover.** [Steerable Motion 1b18a647](https://github.com/banodoco/Steerable-Motion/tree/1b18a647f70528076156d6b9867d4684bab0e148) is the original ComfyUI package. [Manager clones the repo](https://github.com/Comfy-Org/ComfyUI-Manager/blob/eb5fefa46c76f68cfdc97071edcbf667a7d19efe/custom-node-list.json#L4271-L4281). Before any future cutover, freeze the then-current working revision on `legacy/comfyui` and an immutable release tag, retain notices, and link both in the README. Manager's git-clone entry follows the repository URL, with no legacy ref. Retire the obsolete listing via a separate request to the catalog maintainers at cutover. This cannot protect existing clones or stale catalogs. Announce the breaking change before the switch. Show existing users how to back up local changes, disable updates and use a separate checkout at the frozen SHA with the legacy dependencies. Test that recovery from a simulated update restores [the original registrations](https://github.com/banodoco/Steerable-Motion/blob/1b18a647f70528076156d6b9867d4684bab0e148/SteerableMotion.py#L1055-L1073) on the legacy setup. Make Astrid the main README and install path. No dual runtime, migration of old workflows or promise of ongoing Manager support. Keep the reviewed H3 adapter separate from the archived node bundle.

**README handoff for cutover.** Use the [opening notice, instructions and rehearsal](evidence/legacy-readme.md). The owner requested a visible route for existing ComfyUI users. Publish a transition notice on the old version before changing the default branch contents. Do not repoint the old Manager identifier to an unrelated installer. Record the status of the separate retirement request. A delayed catalog update need not block the new pack.
