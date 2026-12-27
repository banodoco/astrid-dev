# Inputs — Steerable Motion reference controls

[Plan](plan.md) · [Tasks](tasks.md)

## Release 19 editing handoff

The [Release Lead](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8107913007) and [Plan 126 receiver](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8107942125) cleared the minimum inputs under `R19-SM-140-P126-MIN-PINS`. The [lane brief](../../releases/18/briefs/steerable-motion.md) lists the exact accepted pieces and exclusions. On 27 December 2026 the owner confirmed both existing Plan 140 branches. The App branch is already at [1b093337](https://github.com/banodoco/astrid-app/commit/1b0933371dfde9f899fffabe4a9a907bf6dc879b). Preserve current reservations. Do not cut it again.

- SM-7a takes only TS-20 through TS-22 and the named TS-2 helper. Start from the existing Agent reviews [1093](https://github.com/banodoco/astrid-agent/pull/1093), [1100](https://github.com/banodoco/astrid-agent/pull/1100) and [1107](https://github.com/banodoco/astrid-agent/pull/1107). Coordinate the common test fixture with its current owner and keep the Retake legacy compatibility check.
- SM-9 takes TS-23, R1.3 and the optional metadata field. Start from the existing App reviews [566](https://github.com/banodoco/astrid-app/pull/566), [569](https://github.com/banodoco/astrid-app/pull/569) and [580](https://github.com/banodoco/astrid-app/pull/580). Recheck cache isolation, stale writes and retirement against the matching Agent and Runtime. The Motion orchestrator is the sole writer for both editing tasks. Reserve shared paths before changing them.
- SM-7b still requires SM-7a and R18-TAGS. Keep SM-18, the installed default and GPU qualification gated. Do not merge the whole Plan 126 branch.

### Local approval and retirement

The owner assigns the existing Motion holder to prepare a separate, fully local, explicitly invoked startup review. The [Release Lead and Plan 100 owner](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8110302005) review its interface and exact files before integration. Keep ordinary detached Start, hosted access, unattended startup and updates unbound. The [supervised Agent review](https://github.com/banodoco/astrid-agent/pull/1125) needs a trusted, active local session and a dedicated view. The installed owner retains the private writer. Losing the view, session or process must retire access independently. A web page, command argument, environment value or URL cannot grant consent. No external launcher paths are included in these two task grants.

On a supported desktop prove cancellation, selection, Apply, Reset, Undo, switching away and Back, renderer loss and replacement. Check refusal of the old session and count the saved SDK snapshots. A terminal rehearsal with a simulated seat leaves this acceptance open. The [Motion review](https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-8111683129) records the first result and limits.

## Planning evidence

**Scope decision:** Accepted — [Owner direction recorded on #4790](https://github.com/banodoco/astrid-dev/issues/4790#issuecomment-7708438722). On 14 December 2026 the owner requested a project for [#4790](https://github.com/banodoco/astrid-dev/issues/4790), selected default delivery, then selected evolution of the existing Steerable Motion repository with the earlier code preserved and linked. The owner explicitly limited the repository transition to planning in this scope PR. This supersedes the issue's optional-only starting point and provisional pack name.

**Prior art:** Plan 66 provides the single typed compiler. [Schema](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/schemas/request.v2.json#L65-L76) and [normalization](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/request_v2.py#L666-L687) do not give references a strength field with durable internal identity. [Socket preparation precedes final reference binding](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1741-L1769). Plan 126's [recipe](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/docs/recipes/references.json#L28-L86) maps motion to a guide. Its [projection](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/core/generation/templates.py#L90-L123) only copies declared fields. Add a true video reference choice and preserve guide behavior.

**Approach:** A single global parameter cannot address two uses of one asset. Forking the compiler or building an arbitrary node graph language duplicates existing work. Reuse [provider admission](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L188-L238) and [Plan 116's selected binding precedent](https://github.com/banodoco/astrid-agent/blob/d4d4ab1d6940d660c571fd76f112003699241330/astrid/packs/h3_av/shared/contributions.py#L743-L763). Keep one control schema per target, one host resolver, one adapter call per active pass. Author the RAMP adapter separately in poms_packs. Default distribution follows the existing atomic group.

**Pack boundary.** Steerable Motion owns all H3-specific behavior. Astrid includes the external `steerable_motion` host and four independently removable companions under [the amended scope](../../releases/18/evidence/scoping/steerable-motion-subpacks.md). The original source path `astrid/packs/h3_av` below identifies the donor only. Transfer ownership once. Avoid an Agent fork, a permanent duplicate host or a second registration. Keep the upstream RAMP implementation separately pinned. Preserve the existing `vibecomfy` dependency, NKD default and new `steerable_motion.provider` namespace. The pack must be usable from its reviewed repository root and via default distribution.

**Challenge:** Reviewed — [Independent scope check](./evidence/sense-check.md) against 335d1ec321e323e5567594bd05a774ca69a134ef accepted the scope. Four nonblocking changes adopted. This initial review predates the expanded host boundary. See the follow-up in the same report. See the [Release 18 split and rehearsal](../../releases/18/evidence/scoping/steerable-motion.md) for the current boundaries.

**Proof and limits:** The 14 December source check used [RAMP bdb2ecc7](https://github.com/WASasquatch/ramp-comfyui/tree/bdb2ecc7779f5d8cd84736ec48c122331fd02189). Thirty upstream attention tests and thirteen tiny-model tests passed. With [ComfyUI 6bfaacc6](https://github.com/Comfy-Org/ComfyUI/tree/6bfaacc67c2103481e5f0c84d75257cd0581d86a), kitchen 0.2.35, aimdo 0.5.5 and Torch 2.15.0, a random two-block CPU H3 matched stock at neutral. Resetting each of four synthetic anchors changed both predictions. A missing Picture 9 returned stock with a warning. This is separate from the [Astrid test-kit environment](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/testkit/engine.json). No installed pack, full GPU, quality or performance claim follows.

[Upstream issue #1](https://github.com/WASasquatch/ramp-comfyui/issues/1) gives the exact unmodified dispatch repro. Two equal keys, strength 0.30, CPU → MPS → identical CPU in one process produced 0.15 → 0.2307692 → 0.2307692 on macOS arm64. CPU forward-mode autodiff also triggered persistence after an unsupported kernel. A fresh CPU process restored 0.15. Widened fallback is a [documented multiplier-only limitation](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/README.md#L129-L137). The potential defect is [session-wide failure caching](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/anchors.py#L288-L355). **Unverified on CUDA.** Qualify or refuse each actual call regardless of upstream resolution.

**Review rounds:** Agreed by the owner on 14 Dec 2026 ([ruling](../../releases/18.md#rulings)). RS1 at most 1 round on selection, binding and worker evidence before implementing the clients and adapter. A late change would invalidate all three. R at most 1 round on installed evidence and qualified defaults.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits.
**Check-ins:** Hourly, 60 min, additions none, from activation until completion or pause.

**Readiness:** 2026-12-16 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:f02c10a75cc16ac867b345a844d0547403a58ff9239c02054f2b044956b0dff5
## Owner decisions

- D1 · 14 December 2026 · Owner, project request for [#4790](https://github.com/banodoco/astrid-dev/issues/4790) · Include RAMP as a removable default companion to H3. Verify using a clean install and a retained opt-out.
- D2 · 14 December 2026 · Owner, follow-up in the same scope discussion · Use the existing Steerable Motion repository as the next version, retain and link its original code. Plan the transition only. No branch changes, release or implementation now.
- D3 · 14 December 2026 · Owner, scope clarification · Breaking ComfyUI Manager compatibility is acceptable. Keep the legacy source accessible without maintaining the old node entry points on main.

- D4 · 14 December 2026 · Owner, H3 repository clarification · Make Steerable Motion the independently maintained H3 audiovisual pack included by Astrid. This supersedes the earlier provider-only placement. The [subsequent identity decision](../141-steerable-motion-extraction/plan.md#identity-cutover) supersedes the original layout.

- D5 · 14 December 2026 · [Owner, Release 18](../../releases/18.md#rulings) · Place all four outcomes together. SM-0, SM-1, SM-13, SM-14, the stock install and legacy handoff move to 141. Keep reference controls, RAMP and qualification here.

## Source identities

R18-0 reconciliation (16 December 2026) locks the donor. The Lead froze the H3 donor at Agent `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` on 15 December 2026 ([#4341/7751929512](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7751929512)), with Plans 107, 67 and 126 excluded from that tree. Release 17 `main` at `6f8d0f18` integrates Plans 66, 68, 70 and 116, including Agent #797. The Release 17 cut has since forward-merged into Release 18: Agent `release/18/main` is `20a90665a9f9c14fa14efca9e54fde4ef38cec4a` (16 December 2026, read by `git ls-remote`), carrying forward-merge `071537de` (#815); `6f8d0f18` is its ancestor. Freeze parity from `6f8d0f18` only. The earlier inspection pins are superseded for freezing: [Agent R17 cc6087ef](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L27-L31) is an ancestor three commits back and lacks the 116 landing (#797), and [Agent R18 104514d2](https://github.com/banodoco/astrid-agent/commit/104514d22d08c4533f7c78c0736168b990ec87d8) predates the 66, 116 and FX-1 landings. Retained donors outside the frozen tree: [67](https://github.com/banodoco/astrid-agent/commit/03cf5ea11f8a77275690855c58bc807bce404bd4) at `03cf5ea1`, Plan 116 VibeComfy deltas, and Plan 126 at Agent `0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64`, including [input validation](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L159-L183) and [App inspector](https://github.com/banodoco/astrid-app/blob/a19f08f03d817af4ff6483c7160af98653c2401b/src/tools/video-editor/components/PropertiesPanel/ShotPlanCard.tsx#L202-L214). Plan 107 is excluded with nothing to pin: Agent `release/17/plan-107` at `942cef2a0dd31aed680926fde219e3a4284698a9` carries zero HP commits over the donor, so EX-1 and EX-12 keep single-pass behavior and no 107 consumer starts from it. Release heads at reconciliation: Agent `release/18/main` `20a90665`, Agent `release/18/plan-141` `87547c30b2ccf476b019cc9c2bffe9f4fae4d242` (EX-9 merged); App `release/18/main` `b4bd88b4d09b6dc8be533cc3abe499867e829f9c`; Runtime `release/18/main` `889a4159bb84699a6be51a7e886291446d3bb938`. Plan 126 heads are the same on their Release 17 and 18 refs: Agent `0c00e8ff`, App `a19f08f03d817af4ff6483c7160af98653c2401b`, Runtime `56fd5cd09a178036c9cd2aac95fefd642a134bbe`. No `release/18/plan-140` branch exists yet in Agent, App or Runtime; cutting it from the reconciled `release/18/main` heads is an orchestrator act, and no Plan 140 product card lands before its branch exists. Steerable-Motion `main` is still the legacy tree at `1b18a647f70528076156d6b9867d4684bab0e148`; the staged stock pack exists only on draft branch `task/141/EX-1` at `f658c3944feb8bb94dc35371cb8b6a6900ea0d31` ([PR #99](https://github.com/banodoco/Steerable-Motion/pull/99), unmerged). poms_packs `main` is `81dcf0b499217532140b3392b723b28575e6f7af`; its remote `HEAD` points at `lane/M-GPU/packs-M3-10`, so consumers pin `main` or a plan head by SHA and never follow `HEAD`. Dev records go by PR to main. Use the [lane landing rules](../../releases/18/briefs/steerable-motion.md#plans-and-order) for Steerable-Motion and staged defaults. The full inventory behind this paragraph is [Plan 141 R18-0](../141-steerable-motion-extraction/evidence/r18-0-source-inventory.md).

[Plan 141](../141-steerable-motion-extraction/inputs.md#source-identities) owns the external package transition and rollback. Consume its tested stock candidate and record the exact revision with the joined proof.

**Pack pins.** The two pack repositories this plan reaches by pack PR, each at the revision a card branches `task/140/<card>` from. Steerable Motion keeps the current `release/19/main` head; poms_packs keeps the base already recorded for the NKD and Dials sources ([Upstream companion pins](#r18-0-reconciliation--baselines-writers-starts-and-missing-joins)), the latest retained bundle head. Recorded by the Lead, 16 Dec 2026, R70/R77 ([#4341/7775469780](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7775469780)); Steerable-Motion pin retargeted to the Release 18 branch head by Lead ruling R242.3 (21 Dec 2026), then to the current `release/19/main` head by the orchestrator, 23 Dec 2026, under the lane's Option A + B2 ruling ([#4869](https://github.com/banodoco/astrid-dev/issues/4869)) so a pack card branches from the reviewed `RS1.1-pack`–`RS1.7` landings it extends:

| Repository | Pin |
| --- | --- |
| Steerable-Motion | `37b5900e1c5b6bd00e9bcd08dc9cd6c77f7f4058` |
| poms_packs | `d6bf19b4e14c3dc86c5a15d795a520d2456b7d29` |

**Distribution.** [Current release validation](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/release_manifest.py#L211-L223) requires one repository and commit across the default group. Generate byte-verifiable flat snapshots for `steerable_motion/`, `nkd/`, `ramp/`, `dials/` and `context_smashing/` in [poms_packs](https://github.com/banodoco/poms_packs) from the reviewed Steerable-Motion tree. Preserve Astrid Motion. Keep separate origin subpaths and projected digests. Record origin, source and distributed tree digests, node pin and license. Never maintain a second editable copy. Publish the dedicated H3 worker node revision first. Then pin that immutable revision in the RAMP companion in a later commit so the manifest never needs to predict its own commit hash. If the integrated installer supports equivalent atomic independent pins, use that instead. Release preparation and consent freeze the full bundle. On interrupted staging keep the prior bundle, retry by digest and respect removal. The separate node install uses ordinary workflow setup only on selection.

## R18-0 reconciliation — baselines, writers, starts and missing joins

16 December 2026 · [Tasks](tasks.md) · [Plan 141 R18-0 inventory](../141-steerable-motion-extraction/evidence/r18-0-source-inventory.md) · [Lane brief](../../releases/18/briefs/steerable-motion.md)

This section locks what each Plan 140 card starts from. It changes no card scope or hold. Where a producing pin does not exist yet, the join is recorded as unavailable below; no card may substitute a look-alike pin.

### Supported route, node and worker baseline

**Routes.** The [lane worker routes](../../releases/18/briefs/steerable-motion.md#worker-routes) stand as written in [Tasks](tasks.md): SM-2 is the S author, SM-5, SM-8 and SM-16 are X, RS1 and R are S reviews, and every other Plan 140 card is N. R18-0 itself is N. An N start that needs a pack change in Steerable-Motion still runs supervised in the isolated pack checkout; never redirect a pack change to Dev to make it eligible.

**Supported generation route.** The preserved public entry is `generate video --entry h3`. EX-1 keeps that entry while replacing the host identity `h3_av` with `steerable_motion` and the admission point `h3_av.provider` with `steerable_motion.provider` (point version 1). There is exactly one admitted H3 host per installed generation and no dual runtime. All-neutral shots use stock H3 and provision no companion node.

**Node and engine pins at the frozen donor.** `astrid/packs/runpod/pins.json` and `astrid/packs/vibecomfy/pins.json` at `6f8d0f18` agree, and EX-1 `f658c394` carries the same test-kit engine: ComfyUI `6bfaacc67c2103481e5f0c84d75257cd0581d86a`, VibeComfy `ebce92abb03a5f669ccbaf33cb96c39528bd800d`, H3 motion-context `361624fb406b63eb6694442eac6c895fc1533a70`, VideoHelperSuite `4ee72c065db22c9d96c2427954dc69e7b908444b`, runpod-lifecycle `9f88ef7640bc664f697112d966ecefa123d44340`. The test-kit environment (`astrid/packs/h3_av/testkit/engine.json`, now `tests/testkit/engine.json` in the staged pack) is ComfyUI `6bfaacc6` with Torch `2.10.0+cpu`, comfy-kitchen `0.2.35`, comfy-aimdo `0.5.5`, transformers `4.57.6`, einops `0.8.2`, safetensors `0.7.0`, scipy `1.17.0`, torchsde `0.2.6` and torchvision `0.25.0+cpu`. Keep it separate from the RAMP source-check environment in [Proof and limits](#planning-evidence) (Torch 2.15.0). EX-1 declares tested SDK bounds (`vibecomfy>=2.8.0,<2.9` plus Pillow, jsonschema, referencing and PyYAML in its `pack.yaml`); EX-5 checks an incompatible SDK independently.

**Upstream companion pins.** RAMP starts from `bdb2ecc7779f5d8cd84736ec48c122331fd02189` with ComfyUI `6bfaacc6` (see [Proof and limits](#planning-evidence)); qualify or refuse each actual call regardless of upstream issue #1. Context Smashing starts from ComfyUI-MiniMaxH3-Experiment `14cc4824d965f7c900b427b4d2d0241c8e7df58c`, file `conditioning/reference_blend.py` lines 37–110, registering only `H3ExperimentsOmniReferenceBlend` as operation `context_smashing.omni_reference_blend`. Its CPU observation used Torch 2.15.0 with the ComfyUI frame-grouping constant `(1,4,4,4,4)` supplied by a stub; that is tensor evidence only, not worker evidence. NKD and Dials sources stay with EX-8: poms_packs `release/17/plan-67` at `d6bf19b4e14c3dc86c5a15d795a520d2456b7d29` is the latest retained bundle head, and its Dials loader (`dials/node-source.json`) was unprovisioned at inspection.

**Worker baseline.** The donor `pack.yaml` accelerator permission requires a CUDA-capable ComfyUI runtime; the transform coordinates `runpod.*` and `vibecomfy` child capabilities and opens no sockets itself. SM-3 must still name one approved isolated test worker, a minimal pinned MODEL identity fixture with a real emitted class outside the base recipe, and the stock backend baseline before any provider delivery claim. No such worker identity is recorded at R18-0, so SM-3's planted-class probe is unavailable until the orchestrator records one; its stock-predecessor comparison stays a separate row from SM-11 live qualification. Missing worker access holds only the live probes, per the [lane brief](../../releases/18/briefs/steerable-motion.md#plans-and-order); CPU work below proceeds.

### Shot schema lock

Two shot shapes exist today. Plan 140 builds on the second and lands only with it.

| Surface | Frozen donor `6f8d0f18` (in Release 18 `main`) | Plan 126 successor `0c00e8ff` / `a19f08f0` / `56fd5cd0` |
| --- | --- | --- |
| `astrid/sdk/shot_plan.py` | `version` 1; `inputs` is an object `{references: [media id], voice: {media, range}, masks: [media id]}`; no `steps`; takes carry `generation`, `media`, `note`, `range`, `covers` | `version` 1; `inputs` is a list, each entry exactly one of `media`, `clip`, `from` or `make`, plus required one-line `note` and optional `use`, `for`, `at`, `range`, `step`; ordered `steps` list; takes also carry `clip` (required to approve) and `step`; `convert_plan` rewrites the old object once; old shape refused naming `convert` |
| Use tags | None. Recipes cannot select one list item. | TS-21 vocabulary (`start`, `end`, `keyframe`, `character`, `look`, `motion`, `source`, `mask`, `voice`, `layout`, plus `x-` project/pack entries); TS-22 makes `validate_plan` call `check_input_use`, so an unknown tag is refused at `plan set` |
| Template fill `astrid/core/generation/templates.py` | Dotted-path fill only (`shot.get(kind)` then keys); a hole reads a whole field or a `--set` value | Tag selector `inputs[use=…]` with optional `for`, `at` and indexed `[i/n]` forms, `tag_items` projections owned by each recipe; missing or ambiguous tag stops naming shot and tag |
| H3 recipes | 21 donor recipes under `astrid/packs/h3_av/docs/recipes/`, `set`-sourced (for example `references.json` hole `references` from `--set`) | Same 21 names in tag form; `references.json` maps `motion`/`layout` to `guide` and the rest to `reference` with `for` |
| App plan card | Absent from App Release 17 `7a259204` and Release 18 `b4bd88b4` heads | `ShotPlanCard.tsx` and `ShotPlanCard.test.tsx` exist only at App plan-126 `a19f08f0`; `SchemaForm.tsx` and `SchemaForm.test.tsx` exist on App `main` |

The stored v2 excerpt in [References](#references) (with `controls` and provider bindings) is a Plan 140 proposal, not a locked schema. SM-7a extends the Plan 126 list shape once: it preserves `step`, `clip` and `use` metadata, adds stable per-placement input IDs and the server-derived provider pins, and ships a versioned migration so old readers refuse unsupported writes. SM-7a must not fork a parallel shot shape, and the App and CLI keep reading the same stored object through the timeline commit decoder.

The H3 request schema at the donor is `schemas/request.v2.json`: media `role` is `timeline`, `reference`, `control` or `guide`, with `for` required on references and `strength`, `phase`, `mask` and `params` forbidden on controls. A generic media `strength` field already exists, but it has no durable per-occurrence identity; SM-2 and SM-5 add that identity through the provider contract instead of widening the durable shot shape with provider pins supplied by clients.

### Staging writers — one writer per shared path

A handoff transfers a reservation only when the receiving card records the producing commit. Serial cards never edit the same path in the same window.

| Shared path | Sole writer | Handoff or join rule |
| --- | --- | --- |
| Agent shot data `astrid/sdk/shot_plan.py`, `astrid/sdk/timeline/` shot commands and the shot CLI | Plan 126 donor owner (LAND-A) until the 126 landing; then SM-7a | EX-3 precedes SM-7a on shot files and never edits `shot_plan.py`. EX-7 carries the legacy approved take without a `clip` through unchanged for RT-3. Reserve shot edits with timeline-fit. One writer at a time for Agent shot data. |
| Agent template fill `astrid/core/generation/templates.py` and recipes by tag | Plan 126 R18-TAGS owner | See the recipe move below. SM-7b replays tag fill and missing-tag refusal on the moved recipe; SM-7a does not rewrite the fill engine. |
| Steerable-Motion compiler `generation/` (`compile.py`, `stages.py`, `contributions.py` projection, `request`/`request_v2.py`, `prepare.py`) | EX-1 stages it; EX-12 cleans it; then SM-5, serialized with SM-8 | EX-12 hands the cleaned compiler to Plan 140 before shared edits land. SM-2 and SM-5 use isolated fixtures until that join, then rebase onto EX-12 and rerun both tests. SM-8 takes over shared compiler writes after SM-5; SM-16 serializes its compiler writes with SM-8. |
| Workflow hooks `extensions/vibecomfy.workflows/hooks.py:capabilities` and Agent execution transport | EX-3 (after EX-1 and EX-9) | SM-5 consumes the EX-3 hook fixture and wires `capabilities` plus `generation/`, `providers/` and `h3/`; it does not move the hook entry. EX-10 takes the Agent SDK and preflight handoff from EX-3. |
| Provider point `extensions/points/provider.schema.json`, `providers/` snapshot and `tag_bindings` projection | EX-1 declares `steerable_motion.provider` v1; SM-2 extends it | SM-2 freezes discovery and expected-revision fixtures and keeps `tag_bindings` descriptive. EX-7 owns provider target migration; never translate an unrelated effect to a blend. |
| Stock recipe `h3/` and root resources, docs and tests | EX-12 | EX-3 owns hooks; EX-8 owns subpacks. SM-8 reconciles extra worker evidence on the EX-12 revision, not on the donor. |
| Staging and asset writes (`managed_assets.py`, the generic archive writer, injected facts) | EX-3 owns the Agent writer and finish adapter; EX-12 owns pack-side recipe helpers | The generic writer mishandles repeated files and injected facts leak across jobs; both are acceptance requirements before EX-4, replayed with real helpers at EX-4. SM-5 preserves one occurrence and one soundtrack map through admission (`compile_job`) and encoding (`shared/stages.py` projection in its new location) and refuses before submit when the emitted graph disagrees. |
| Engine facts and receipt transport | EX-3 hands Agent engine facts to EX-10; SM-8 owns Plan 140 additions | Bind observed worker, models and nodes to the built graph and the worker attempt. Recipe metadata alone fails SM-8. |
| Subpacks `subpacks/ramp/` and `subpacks/context_smashing/` | SM-6 (RAMP adapter); SM-15 probes the blend, SM-18 exposes it | Each child depends on `steerable_motion`. Installing both leaves each usable alone; refuse unverified combined effects on one job. |
| Subpacks `subpacks/nkd/`, `subpacks/dials/` | EX-8 | SM-17 only verifies the installed NKD and Dials; it stages nothing. |
| Host manifest and generated default snapshots in poms_packs | EX-4 (stock manifest); SM-10b last, serially after RT-3b | Regenerate snapshots from one combined tree. One writer at a time for the host manifest and default bundle. Preserve Astrid Motion and every opt-out. |

### EX-1 recipe move and the Plan 126 R18-TAGS rebase owner

The move, verified at draft head `f658c394`: EX-1 copies the 21 donor recipes from `astrid/packs/h3_av/docs/recipes/*.json` to `Steerable-Motion/docs/recipes/*.json` in the staged root pack. The staged `references.json` is still the donor form: its `references` hole is `set`-sourced, with no tag selector and no `tag_items`. The tag form exists only in Plan 126 Agent `0c00e8ff` (for example `astrid/packs/h3_av/docs/recipes/references.json` lines 28–86), together with the tag-fill engine in `astrid/core/generation/templates.py`.

Owner: the **Plan 126 R18-TAGS owner**. R18-TAGS is the carried Release 18 row in [Plan 126 tasks](../126-timeline-statuses/tasks.md) (Lead ruling [#3162/7682149312](https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-7682149312)). That owner rebases the carried row onto the external `Steerable-Motion/docs/recipes/` paths once EX-1 lands, keeps the broader Minkhole proof (every installed H3 recipe fills from at least one Minkhole plan by tag and dry-runs; a missing tagged input stops naming the tag and the shot), and retains the fill engine on the Agent side. SM-7b then replays tag fill and missing-tag refusal on the changed recipe and extends `Steerable-Motion/docs/recipes/references.json` for the true video-reference choice. No Plan 140 card rewrites the Minkhole plans or the R18-TAGS proof.

### Starts — each start has a source

| Start | Source pin | State at R18-0 |
| --- | --- | --- |
| R18-0 | [Lane activation](../../releases/18/briefs/steerable-motion.md), checked by hand 2026-12-16 | This reconciliation. Proof runs on the records PR; the tick belongs to acceptance, not to this edit. |
| SM-3 (probe) | Donor test-kit `engine.json` and `pins.json` above; stock `ModelAttentionBackend` predecessor | CPU staging can start. The planted-class probe waits for the approved isolated test worker join below. |
| SM-4 (CPU probe) | RAMP `bdb2ecc7` plus ComfyUI `6bfaacc6`; 30 upstream attention tests, 13 tiny-model tests and the two-block CPU neutral match in [Proof and limits](#planning-evidence) | Source complete. Start independently on CPU. |
| SM-15 (CPU probe) | ComfyUI-MiniMaxH3-Experiment `14cc4824`, `conditioning/reference_blend.py`; donor single-branch join in `shared/prepare.py` and `shared/generation.py` | Source complete. Start independently on CPU; fixture evidence stays separate from worker observations. |
| SM-2 (isolated) | EX-1 draft root `task/141/EX-1` at `f658c394`: `pack.yaml` (`steerable_motion`, `pack_api 2.3`, tested SDK bounds), `extensions/points/provider.yaml` and `provider.schema.json`, `providers/contributions.py`, `schemas/request.v1.json` and `request.v2.json` | Usable read-only for isolated fixture work. Landing waits for the EX-1 merged pin and the EX-12 join. |
| SM-9 (fixture only) | App plan-126 `ShotPlanCard.test.tsx` fixture plus `SchemaForm.test.tsx` on App `main` | Fixture replay can stage. The integrated inspector join below still blocks the card. |
| EX-9 (already landed) | Agent `release/18/plan-141` merged `87547c30` | Done. SM-5 and PK-1 consume its owner-bound resolution shape. |

### Unavailable joins — recorded individually

Each row names the missing producing pin, the first Plan 140 consumer it blocks, and what stays unblocked. A blocked consumer stages only on the isolated fixture named in its card; it never promotes a draft pin to a landing pin.

| Missing join | Blocks | Does not block |
| --- | --- | --- |
| EX-1 merged pin (only draft `f658c394`, PR #99, unmerged; local parity proof only) | SM-2 landing, SM-10b source staging, pack PR venue for every Steerable-Motion card | SM-3, SM-4 and SM-15 CPU probes; EX-9 (landed); SM-2 isolated fixture work |
| EX-3 hook contract fixture (needs EX-1; EX-9 `87547c30` landed, EX-3 open) | SM-5 binding on hooks, SM-7a (EX-3 precedes it on shot files) | SM-4, SM-15 probes; SM-2 discovery fixtures |
| EX-12 cleaned compiler and stock recipe (needs the EX-1 freeze) | SM-2 and SM-5 landing, SM-16 compiler writes, SM-8 evidence reconciliation on the cleaned revision | Isolated SM-2 and SM-5 fixture work, rebased onto EX-12 before landing |
| Plan 126 landing LAND-A, LAND-R and LAND-P (plan heads `0c00e8ff` / `a19f08f0` / `56fd5cd0` only; no 126 commit is in any release `main`) | SM-7a shot API, SM-9 integrated inspector and edit client, the R18-TAGS rebase target in Agent | SM-7a schema design on the 126 fixture; SM-2 to SM-6 and SM-15 isolated work |
| R18-TAGS rebase onto external recipes (tag recipes exist only in 126 Agent; external paths exist only on the EX-1 draft) | SM-7b tag-fill replay closure on `Steerable-Motion/docs/recipes/references.json` | SM-7a binding and migration work on the reviewed 126 fixture |
| Plan 142 PK-1 shared caller fixture (142 R18-0 landed at `235736f2`; PK-1 stages it in draft Agent [PR #819](https://github.com/banodoco/astrid-agent/pull/819)) and PK-5 caller replay | RS1 join, SM-10a and SM-10b through PK-4b | SM-2 staging on the proposed fixture in [References](#references), whose symbolic revisions SM-2 replaces with recorded identities |
| Plan 141 EX-5 installed stock baseline (needs the EX-4 atomic switch) and Plan 142 PK-4b installed-host proof | SM-10a default-bundle proof, SM-17 installed verification | All pre-install contract and CPU work |
| Approved isolated test worker identity (none recorded) | SM-3 planted-class delivery probe, SM-17 isolated-worker run | SM-3 and SM-4 and SM-15 CPU staging; SM-11 keeps its separate GPU approval |
| Explicit GPU venue and budget approval | SM-11 qualification and the four-default release claim | Every CPU card; a skipped live run leaves SM-11 open |
| Dials loader immutable pin and library asset (unprovisioned in poms_packs `d6bf19b4` at inspection) | SM-17 Dials claim, SM-11 Dials case | SM-17 NKD Event Curve verification on its own row |
| Plan 67 retained diff list (CS-T1, CS-13, CS-15, R and the P1-C1 to P1-C3 claims; squash landings block an ancestry-only split) | EX-1 parity completeness, SM-8 custody claims that cite P1-C1, P1-C2 or P1-C3 | SM-4 and SM-15 tensor math; EX-9 metadata isolation |
| VibeComfy Plan 116 delta over donor pin `ebce92ab` (`dcedfdeb3903`, `206ed32da9c8`) | EX-1 SDK bounds if the delta changes declared operations; SM-8 transport assumptions | SM-4 and SM-15 CPU probes on their own pins |
| `release/18/plan-140` branches in Agent and App (uncut) | SM-7a, SM-7b, SM-9, SM-10a and SM-10b landing routes | This records reconciliation and every isolated start above |
| Steerable-Motion hosted proof workflow (`focused-proof.yml`) and pack branch (repo has legacy `main` plus task branches only) | SM-2 hosted proof venue; the S author still runs supervised in the isolated pack checkout per the [lane brief](../../releases/18/briefs/steerable-motion.md#worker-routes) | SM-2 local and supervised runs against draft `f658c394` |
| Plan 107 HP code (excluded; `942cef2a` adds zero HP commits) | Nothing. Multi-pass execution is refused or unimplemented exactly as at the donor until the Lead re-admits Plan 107 by a new pin | All Plan 140 cards, which assume single-pass stock parity. If HP-8 is retained later, EX-7 retargets its provider to `steerable_motion.provider` and re-measures the Dial Rack footprint from the MAINodes copy. |

### Fixtures each focused test pins to

Donor paths are at `6f8d0f18` unless a row names another pin. Paths under `tests/packs/h3_av/` move with EX-1 to the staged root (`generation/`, `providers/`, `h3/`, `tests/`); resolve each donor name against the EX-1 move inventory (`tests/test_h3_pack_parity.py` and `tests/fixtures/parity_goldens.json` at `f658c394`) before writing a new selector.

| Card | Focused proof pins to |
| --- | --- |
| SM-2 | Donor `tests/packs/h3_av/test_provider_contributions.py`, `test_provider_conflicts.py`, `test_provider_identity_drift.py`, `test_provider_snapshot_integration.py`, `test_socket_assembly.py` and `test_pack_testkit.py`; the shared fixture in [References](#references) (PK-1 example, symbolic until SM-2 freezes discovery and expected-revision fixtures) |
| SM-3 | Donor `tests/packs/h3_av/testkit/engine.json`; new minimal MODEL identity fixture (real emitted class outside the base recipe) plus the stock backend predecessor. No pre-seeding. |
| SM-4 | Upstream RAMP at `bdb2ecc7` (30 attention tests, 13 tiny-model tests) and ComfyUI `6bfaacc6`; new deterministic CPU H3 fixture in `subpacks/ramp/tests/test_ramp_paths.py` |
| SM-15 | Upstream blend at `14cc4824` (`conditioning/reference_blend.py` plus its curve helper); new `subpacks/context_smashing/tests/test_omni_blend.py`. The old single-handle refusal is captured, not assumed. |
| SM-5 | Donor `test_provider_snapshot_integration.py` in its new location; new `test_reference_binding.py`; the shared-capabilities replay (two independently controlled references to one file through local and remote preparation, one payload, two preserved bindings after reorder) |
| SM-6 | SM-4 `test_ramp_paths.py` controls plus real upstream RAMP nodes at `bdb2ecc7`; new `tests/test_ramp_adapter.py` from the subpack root |
| SM-7a | Plan 126 `tests/sdk/test_shot_plan.py` (input-list shape, `convert_plan`, take `clip` approval) and `tests/core/generation/test_templates.py` (tag fill); donor `tests/sdk/test_shot_plan.py` at `6f8d0f18` for the legacy neutral rows; new `tests/sdk/test_reference_edits.py` |
| SM-7b | Steerable-Motion `docs/recipes/references.json`, and the EX-1 move inventory `tests/test_h3_pack_parity.py` at draft `f658c394`; the R18-TAGS tag recipes at Plan 126 `0c00e8ff` |
| SM-8 | Donor `test_pack_testkit.py` on the pinned kit; new `test_reference_worker.py` on actual supported worker paths; Plan 116 P1-C1, P1-C2 and P1-C3 definitions with their named owners |
| SM-9 | App plan-126 `ShotPlanCard.test.tsx` at `a19f08f0`; App `SchemaForm.test.tsx` on `main`; the CLI edit replayed through the timeline commit decoder |
| SM-16 | Donor `test_socket_assembly.py` (including `test_mask_claims_restrict_native_permission_before_its_writer` and the paired-writer cases) in migrated fixtures; new `tests/test_conditioning_pair.py` |
| SM-17 | EX-8 staged `subpacks/nkd` and `subpacks/dials`; Dials `node-source.json` at poms_packs `d6bf19b4` (pin still to verify); approved rack and library fixture |
| SM-18 | SM-15 blend contract plus SM-7a and SM-9 client contracts; new `subpacks/context_smashing/tests/test_installed_blend.py` on an isolated flat host |
| SM-10a | Donor `tests/test_steerable_motion_defaults.py` is new (EX-5 owns the stock half); donor `tests/test_installer_default_packs.py` and `tests/core/pack/test_release_manifest.py`; PK-4b inventory on the installed 141 host |
| SM-10b | The flat `steerable_motion/`, `nkd/`, `ramp/`, `dials/` and `context_smashing/` snapshots in poms_packs and Steerable-Motion `pack.yaml` default_addons, compared against the reviewed Steerable-Motion tree at `1b18a647` |
| SM-11 | New `tests/test_h3_live.py` on authorized hardware only, fixed seed and inputs; the four-default comparisons in [Tasks](tasks.md) GPU evidence |
| RS1, R | The two SM-2 fixtures, SM-3 refusal or delivery rows, SM-15 blend contract and the PK-5 caller replay (RS1); SM-11 qualified evidence and installed recovery (R) |

Verified at R18-0: every donor test named above exists at `6f8d0f18`; `tests/sdk/test_shot_plan.py`, `tests/core/generation/test_templates.py`, `tests/test_installer_default_packs.py` and `tests/core/pack/test_release_manifest.py` also exist at Plan 126 `0c00e8ff`; `ShotPlanCard.test.tsx` exists only at App `a19f08f0`; `SchemaForm.test.tsx` exists on App `main`. New files named in [Tasks](tasks.md) are deliverables of their cards, not start sources.

## References

**Shared client fixture.** PK-1 publishes the entry, query and selection example in Agent's public author fixtures. PK-5 exercises it through the public host call. SM-2 specializes it for the strength contract. Compare the same revision in RS1, RT-3, SM-7, SM-9 and the installed replay. The following is proposed data, with symbolic revisions and digests for readability. Replace them with actual recorded identities during implementation.

**One operation, two implementations.** The key is the owning pack, public entry, machine-readable operation and operation version. Point API compatibility is checked separately. Neither a translated intent label nor a provider name establishes equivalence. Both providers advertise the same operation contract with distinct qualified kinds. [Admission](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L337-L343) still rejects duplicate kinds. The host checks target support, value semantics and compatibility before offering either choice. A fixture showing another provider proves choice and routing only.

```json
{
  "query": {"host":"steerable_motion","entry":"h3","operation":"reference.strength","version":1,"shot_occurrence":"shot-7","input_id":"street","component":"image","expected_revision":"r12"},
  "result": {"status":"choose","choices":["ramp.strength","alternate.strength"],"selection_revision":"s8","schema":{"type":"number","minimum":0,"maximum":1,"default":1}},
  "edit": {"shot_occurrence":"shot-7","input_id":"street","component":"image","operation":"reference.strength","version":1,"provider":"ramp.strength","selection_revision":"s8","value":0.4,"expected_revision":"r12","request_id":"edit-9"},
  "saved": {"revision":"r13","binding":{"operation":"reference.strength","version":1,"provider":"ramp.strength","digest":"p7"},"values":[{"input_id":"street","component":"image","value":0.4}]},
  "preview": {"revision":"r13","provider":"ramp.strength","digest":"p7","input_id":"street","component":"image","slot":"Picture 2","value":0.4,"request_digest":"q9"},
  "receipt": {"request_digest":"q9","provider":"ramp.strength","digest":"p7","slot":"Picture 2","value":0.4,"applied":true}
}
```

The response shows the changed row only. This example starts at r12 with no selected implementation and requires an explicit choice. For the pre-existing r12 variant below with a saved provider, offer the pinned implementation first and require an explicit action to change it. The shot owns one provider selection per operation, with independent values keyed by placement and component. Re-selecting a provider previews all affected rows. A partial replacement that cannot honor all active values is refused. The client can select an offered ID but cannot supply trusted pins, slot numbers or application evidence. The host obtains the resolved source, implementation and node digests from the admitted inventory, binds them to the shot revision and recomputes the target mapping at compilation. Recheck that exact selection at edit and submission. A stale revision yields a conflict before job creation. The worker must attest actual execution against the same job, request digest, provider pin and targets. A copied preview or boolean alone fails SM-8.

**Worked starting shot.** CLI, App and Retake share one authored shot. Extend the [Plan 126 validator](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L48-L55) with a versioned migration in SM-7. The proposed stored v2 excerpt uses illustrative media IDs and short server-issued pins. Old readers must refuse unsupported writes. Preserve the existing use vocabulary and note, step, clip and take semantics.

```yaml
version: 2
inputs:
  - {input_id: actor, media: m1, note: Actor portrait}
  - {input_id: street, media: m2, note: Street reference}
  - {input_id: motion, media: m3, note: Blockout with sound}
  - {input_id: voice, media: m4, note: Voice reference}
controls:
  - binding: {operation: reference.strength, version: 1, provider: ramp.strength, digest: p7}
    values:
      - {input_id: street, component: image, value: 0.65}
      - {input_id: motion, component: video, value: 0.30}
      - {input_id: motion, component: soundtrack, value: 0.45}
      - {input_id: voice, component: audio, value: 0.50}
```

**Resolved H3 projection.** The following is derived for the saved-provider variant at r12. Resolve media in the project and apply the chosen recipe. Never persist this second form or accept ports from clients. Reuse the compiler's [tag bindings](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/stages.py#L242-L261). Join input ID to compiled occurrence and component, then to the verified port. A label, array index or media ID cannot identify a placement. A source pointing at an approved take must be rechecked if the approved clip changes.

```yaml
media:
  - {id: actor, asset: actor.png, role: reference, modality: image}
  - {id: street, asset: street.png, role: reference, modality: image}
  - {id: motion, asset: blockout.mp4, role: reference, modality: video, audio: true}
  - {id: voice, asset: voice.wav, role: reference, modality: audio}
controls:
  - binding: {operation: reference.strength, version: 1, provider: ramp.strength, digest: p7}
    values:
      - {input_id: street, component: image, value: 0.65}
      - {input_id: motion, component: video, value: 0.30}
      - {input_id: motion, component: soundtrack, value: 0.45}
      - {input_id: voice, component: audio, value: 0.50}
```

[Effective order](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L124-L170) is actor → Picture 1 (neutral), street → Picture 2, motion → Video 1, motion.soundtrack → Audio 1, voice → Audio 2. Propose independent soundtrack strength, neutral unless set. With audio off refuse an active soundtrack value. Once reset, voice becomes Audio 1. Recompute the table per arrangement and evaluated branch. Refuse mismatched layouts until supported. Reject duplicate IDs, out-of-range values and ambiguous providers. Preserve explicit provider and implementation pins on replay. Select the qualified used kind for conflict checks. Disabled or missing providers keep saved intent visible with reset or restore.

[Host checks](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/compile.py#L1578-L1601) match node pins to [engine sources](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/generation/engine_facts.py#L269-L275) and declared classes to emitted classes. Declare only the adapter class, package or lock private RAMP dependencies with their MIT notice. Prefer the verified recipe path. If needed, admit only selected, independently approved pins without weakening reconciliation. Emit one `MODEL → MODEL` node at `before_sample` with a canonical STRING binding. Build [one anchor list and apply once](https://github.com/WASasquatch/ramp-comfyui/blob/bdb2ecc7779f5d8cd84736ec48c122331fd02189/nodes.py#L290-L340) with share, full_at 1, both branches, matched early/late, binding 1, body both, full clip, outside 1.

[The kit rejects changes to optimized_attention_override](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/pack_testkit.py#L319-L328). Measure the keyed diffusion wrapper, override and temporary replacements per actual double block. Only weights currently have [wildcard overlap](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/contributions.py#L91-L96). Test stock [ModelAttentionBackend](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/generation.py#L1976-L1979) as predecessor. Require a strict pack-owned hook or verified upstream equivalent. Validate nonempty groups and expected vision spans, required calls per block and actual kernel. Bind observed results to the worker attempt and table digest. A controller may recover only matching completed evidence. Missing, stale or degraded execution cannot authorize an output.
