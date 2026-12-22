# Composable signals and modulation

**Project:** Composable signals and modulation

**Goal:** A creator or agent can use the same beat, drawn curve or measured movement to drive independently authored controls, inspect what each will do and reopen the shot to change one connection.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** The owner's 22 December 2026 rulings D1–D3 are recorded in [the evidence](inputs.md#owner-decisions) and six Wave 1 investigation lanes are authorized. The converged pre-RS1 host-neutral resource contract (below) is folded in and needs no new owner budget. Implementation still waits on the 149-RS1 review budget, a real Dial loader with an approved asset, and a separate GPU budget.

**Start:** [Contributor guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Evidence and decisions](inputs.md) · [Tasks](tasks.md)

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) and [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (supporting).

## Outcome and scope

A creator selects the second occurrence of a chorus. Each kick changes a title colour on the beat and gives a motion LoRA a short burst of strength. A Dial follows the same rhythm with a slower release. The creator redraws the envelope over four beats, swaps the LoRA’s input for movement measured in a rehearsal video, and regenerates. The colour edits and the Dial keep their original source. Throughout, the creator can choose whether the song is heard, used as model conditioning, or used only for analysis.

An agent can discover the same targets, explain which cues will merge, edit one connection by stable ID and estimate the extra work before submitting. A third party can publish a producer or consumer against the documented contract without editing the host or learning the other pack’s implementation.

**Decided scope (D1, 22 December 2026).** The reusable single-pass contract: a producer authors a **Signal** (what changes, and when), a pack declares a **Target** (what can be controlled) and the creator writes a **Binding** (how one drives the other). A fourth concept, the **resolved execution plan**, is derived by [Plan 66’s compiler](../66-h3-composable-core/plan.md) and is never authored. Creators see three concepts; the execution plan appears only as its consequences, such as “3 cues, 2 motion steps”, an extra cost or a refusal. Space, block depth and generated-time reference transitions stay explicit future capabilities.

**Proposed first release.** Support time-stamped events and scalar curves, one ordinary H3 pass, an optional dynamic LoRA, one timed Dial, one constant-only reference (`reference.strength@1`) and the existing colour effect. Use audio analysis, drawn keys and a small independent constant-frame-rate motion analyser (assigned to MOD-10) to prove interchangeability. Keep constant requests unchanged. Treat a missing live consumer as a named gap in completion. A CPU fixture lets the other work proceed.

**Later extensions.** Qualify Audio-CFG separately because it can change audio latents and multiply work; until then it appears only as a bounded cost count in MOD-9b. A constant-frame-rate rehearsal video is admitted: its measured movement curves carry frame-index time authority and make no onset-accuracy claim, while optical flow with a variable frame time stays out. MIDI and live OSC are not covered by v1 exact sync and need their own time authority. Reuse the contract for camera controls, region masks, block schedules, overlapping windows and finishing only where a real consumer can explain and demonstrate the mapping. A parameter being numeric alone gives it no new capabilities.

## Existing work and decision

Build on [the single H3 compiler](../66-h3-composable-core/plan.md), [pack discovery](../142-pack-relationships/plan.md), [reference controls](../140-h3-reference-controls/plan.md) and [timeline evaluation](../129-open-creative-documents/plan.md). The [technical findings](inputs.md#planning-evidence) support adding one missing connection between an ordinary action result and a typed target. Keep the existing provider sockets, managed media, approved model inventory and one generation request.

Two independent reviews on 22 December 2026 shaped this revision: an adversarial architecture review with 23 numbered findings, 14 of them blocking, all adopted, and a developer-extensibility review that holds the authoring surface until two wire-format changes land. The [evidence](inputs.md#planning-evidence) records both, the corrections they forced and the counterexamples that carry them.

| Primitive | Authored? | Says |
| --- | --- | --- |
| Signal | Measured or drawn | What changes, and when |
| Target | Declared by a pack | What can be controlled |
| Binding | Yes | How one drives the other |
| Resolved execution plan | No, derived by the compiler | What runs, on which clock, in what order, at what cost |

**One pipeline, three stages.** `Shape` turns events or samples into a defined signal. `Project` turns the signal, the exact time map and the consumer’s sampling spec into coefficients that retain event IDs. `Lower` turns those coefficients into the consumer’s real representation. The sampling spec names the axis, origin, cells, reduction, interpolation, precision, `event_assignment` (floor in v1), and the held, kept, padded and outside behaviour. A held frame may repeat a value but must never refire its event. Rational ticks do not repair timestamps already rounded to milliseconds, so each `@signal` declares its **time authority** (`decoded_audio`, `cfr_video_frames`, …) and a consumer refuses on that authority rather than on the producer’s type. Resolution, timing uncertainty, quantity and normalization stay distinct facts, and scalar operations stay frozen: `reference.strength@1` still means a number from 0 to 1, and temporal support is negotiated explicitly instead of widening `value` in place. Projection belongs to the pack’s target descriptor, not the creator’s binding: the creator writes `target`, `input.source`, `shape` and only the overrides the target exposes.
**One dynamic axis per binding in v1:** one primary source; auxiliary operator inputs are typed signal references included in the projection key, so a song swap recomputes them against the current source rather than a stale one. Creative mixing belongs upstream in operators.

**Five identities, kept apart.** The analysis key (source, stream, range, decode policy, implementation and settings) decides cache reuse. The observation digest, the projection key (including any pack operator implementation digest), the execution identity (including resolved seeds) and the attempt identity stay separate, because one projection digest is both too broad and too narrow. Retry uses the frozen resolution; regenerate resolves the current project and needs fresh approval. Bindings follow the song by default and pinning is explicit; sliding, trimming or gaining inside the analyzed coverage only reprojects. Drawn overrides are their own layer: after re-analysis on a song swap, keep the overrides that still match their signal’s time authority and source digest and flag the rest for the creator, never silently discarding them. Each editable leaf has its own address, so Context Smashing’s two mixes stay separate fields that resolve to one reducer, and two uses of one provider stay two occurrences.

**Developer extension surface.** The kernel stays strict and the host carries the paperwork.

| Add | Supply | No changes to |
| --- | --- | --- |
| Signal extractor | A pack action that publishes a Signal | Consumers |
| Modulation operator | A pure action that takes Signals and emits a derived Signal | The core `shape` list |
| Pack target | Descriptor, sampling spec, lowering preset and observed-application report | Producers |

An authoring SDK at `astrid/sdk/signals.py` carries the envelope: `@signal(kind=..., quantity=..., time_authority=...)`, with the host filling in digests, rational timebase, provenance, settings and UI parameter controls, and uncertainty defaulting to `unknown`. Inside `shape`, the core list stays closed but accepts pack-owned pure operators as `{use: mypack.op@1, with: {...}, inputs: {...}}` with named multiple inputs as typed signal references (sidechains), no I/O and no undeclared randomness; the operator’s contribution digest covers its code, not just its manifest, and enters the projection key, the operator recomputes under `follow`, and the evaluated output is frozen with each take so removing the pack never breaks a retry. Extension points are host-neutral and agent-owned: a pack registers an agent-owned `operator` and `target` point the same way `sidecar.py` discovers new points, and `registry.py::_check_protocol` must need no new `generation.machine`-style branch. Packs own namespaced targets such as `camrig.orbit@1` with a lowering preset (`scalar_per_frame`, `scalar_per_h3_group`, `constant_only`, `events_per_frame`) and a custom-lowering escape hatch, which replaces the host-owned operation table the current reference-shaped seam depends on. Only a genuinely new socket, clock or write surface needs core review. A local `draft` tier runs immediately with an “application unobserved” warning while timing, conflict, permission and spend checks still apply; `model.py`’s status set stays closed (`active | experimental | deprecated`), the draft’s computed digest is sealed into the snapshot, publication is blocked, and `pack check` names the 40-character node commit an H3 draft still needs before promotion.

**Boundaries this revision fixes.** Detection belongs to an optional `rhythm` pack: the `understanding` pack is left untouched and a kick list is never reported as a beat grid. Colour collisions advance state for every event and emit the final colour for that frame, with a separate integrated-composition proof. Retake ([Plan 143](../143-retake-workflow/plan.md)) needs resolved-request identity only and no signal knowledge. RAMP and Context Smashing keep their honest refusals for generated-time beat bindings, and each experiment records its own bases rather than one shared pair of pins.

## Pre-RS1 host-neutral resource contract

Astra's adversarial review and Opus's Open H3 Control Layer review converged on 22 December 2026 on what `149-RS1` must freeze: **how** a resource requirement is expressed, never a fixed list of H3 resource names. The five decisions below are the RS1 scope, and every one of them holds host-neutrality — no H3 term, node name or pack identity appears in the core wire format.

- **Generic resource expression.** A requirement is a stable, namespaced, versioned target ID that resolves through a host-supplied **plural** footprint and declared capabilities, never a single hard-coded slot. The **resource vocabulary is versioned independently of the core schema**: H3's terms live in the H3 adapter, and a **required resource the host does not know is refused by name** rather than defaulted or ignored. Arbitration is deterministic dispatch to a named policy, so two writers over one slot get a defined rule or an intelligible refusal, never silent last-writer-wins.
- **Stable reference occurrence IDs.** Every reference occurrence carries a durable ID that survives reorder, retry and removal. Positional indices are refused as durable identities, because more than one producer can append into the same list — a modulation/reference producer such as RefMod, timed references, and host continuation — so an index means different things in different producers and after any edit.
- **One dynamic axis, target-declared multi-parameter composition.** v1 keeps exactly one dynamic axis per binding, alongside the fixed `blocks` and `progress` selectors. A target **declares whether and how independently bound parameters compose**: where it does, the composition is a pack-owned deterministic product (for example RefMod's reference-time × progress), and reference time is explicitly **not** clip time. A target that does not declare the combination refuses it before sampling.
- **Host-supplied frame map and receipts.** The host supplies the frame map, and a **one-to-many canvas-to-sampled map is refused by name**. Receipts separate `scheduled` from `fired` — any provider that can skip an inner call declares `may_skip_inner: true` — and `declared` from `observed`, so a scheduled-but-skipped step is never reported as influence.
- **Removed clocks.** v1 advertises neither `reference_media_time` nor `out_of_canvas_position`: both were broken and are removed rather than carried, so anything that needs one of them must bring its own time authority instead of inheriting a clock v1 never offered.

The four cheap CPU contract probes in [tasks.md](tasks.md#pre-rs1-resource-contract-probes) exercise this surface with zero core edits, and the `T31–T34` cases join the RS1 evidence bar.

An author declares what and when in about fifteen lines of one-screen YAML, while the host owns arbitration, backend selection and cleanup and first-party packs use no private API. H3-specific primitives are deliberately not frozen here: they belong to the sibling post-R18 plan 151, `Open H3 Control Layer`.

**Freeze order — no circular gate.** `149-RS1` freezes the **generic resource expression** — target identity, plural footprints, declared capabilities, arbitration dispatch and refusal — against **disposable adapter fixtures** (the four cheap CPU probes and fixture-level lowering), so it **never waits on Plan 151's `151-RS1` and is never gated by it**. Plan 151's `151-RS1` then **consumes this frozen revision** and freezes H3 semantics only. The generic format is settled here first; the H3 adapter conforms to it afterwards.

**One writer per artifact.** No schema, admission path or draft lifecycle has two owners. R18 owns **canonical schema generation**; Plan 151's `OH3-1` owns **consolidating the single admission module** and retiring the duplicate copy; **`MOD-5` here extends the canonical contract** rather than regenerating or forking it; and **`MOD-2b` owns the generic `draft` lifecycle**, while Plan 151's `OH3-5` supplies only H3-specific isolation and diagnostics on top. Every refusal names **both conflicting controls and one concrete remedy**.

## Sequence and readiness

1. **Wave 1 (authorized 22 December 2026).** Six CPU investigation lanes run in parallel, one EC2 host and one `proto/149/<lane>` branch each, `--workspace home`, new files only, `--tools on`, and no pull requests into `release/18/*` or `task/140/*`. P1 names each exact and lossy timing boundary, P2 records real consumer sampling and call counts, P3 locates each identity collapse or refusal, P4 tests synthetic measurement, cache reuse and both storage options, P5 Extension proves the pack operators, pack-owned targets and draft path, and V1 carries one private fixture through every consumer below. Collect V1’s outputs before its private files are deleted and retain them through RS1. Reconcile the live upstream revisions and run the [counterexamples](inputs.md#counterexamples-to-keep) before adopting a public format.
2. **Wave 2 — wire contract only.** One `astra` contract owner publishes the candidate revision (MOD-2, route S) **with the four cheap CPU resource-contract probes of [tasks.md](tasks.md#pre-rs1-resource-contract-probes)**. Before RS1 the rhythm producer, the colour consumer and an independent author may build only against that revision: pack-operator and pack-target **fixture-level lowering and disposable probes** (the thin MOD-3 and MOD-4 proofs). The installed production adapters — MOD-5, MOD-6, MOD-7 and MOD-10 — stay strictly after RS1. A change to the candidate updates its version and replays the consumers deliberately; private interpretations are not reconciled at the end. SDK polish, the **generic `draft` lifecycle** and `pack check` run in parallel as MOD-2b (Plan 151's `OH3-5` adds only H3-specific isolation and diagnostics on top).
3. **RS1.** No persisted format before the review pass in [tasks.md](tasks.md) accepts it. Its bar splits by evidence class: the CPU/contract fixtures and schema cases — T01–T05, T08–T14, T18, T22, T23, T27–T30 and the resource-contract probes T31–T34, schema-level T15–T17 and explicit-refusal T06/T07 — run **before the wire freeze**, and T19–T21, T24–T26 and the end-to-end T14–T17 run **at implementation** on the installed path.
4. **Integration.** Gates per consumer, not one date: SM-5 and SM-7a on MOD-5, SM-8 on MOD-9 receipts, SM-16 on Context Smashing, and SM-17 on MOD-7 only. Plans 130, 102, 24 and 41 gate MOD-8, not the first musical shot. Starts when each consumer’s evidence has landed or been accepted as a base, not when the calendar says so.
5. **GPU.** Needs a real loader, an approved asset and a separate budget. Run one early disposable probe right after P2 — a hard-coded Kent Ref2VA envelope compared constant against aligned against half-beat-shifted — to test the riskiest assumption before MOD-11a. If aligned and half-beat-shifted cues look the same, drop the music-driven motion claim.

[The task outline](tasks.md) allows the producer and timing work to proceed while worker delivery is unresolved. The project stays queued for design review outside Release 18 (D2): no release, priority, implementation assignment or spend changes here beyond the authorized investigation lanes.

The four resource-contract probes need no GPU, no live rendering and no new owner budget; they run with the Wave 2 candidate and gate RS1 alongside T01–T30.

## Interfaces and handoff

Before taking a dependency, record the exact upstream revision, its test or receipt and any missing behaviour. Where a contract is still being written, give its owner the smallest failing case. If the owner accepts a change, consume the resulting revision and remove the duplicate task here. If the contract has landed, favour a compatible extension. If neither works, retain the refusal and identify the first blocked consumer. [MOD-1](tasks.md) keeps the one dependency ledger, including a recheck of the disputed Release 19 and 20 links.

| Workstream | Consume and return |
| --- | --- |
| [Release 18 Steerable Motion](../../releases/18/briefs/steerable-motion.md) | Use [141](../141-steerable-motion-extraction/plan.md) for installed identity, 142 for choice and recheck, [126](../126-timeline-statuses/plan.md) for shot inputs and [143](../143-retake-workflow/plan.md) as a public caller. Give 140 SM-5 a repeated-instance fixture and RS1.5 a preview-versus-execution case. Preserve the current constant-strength delivery. |
| [H3 passes](../107-h3-passes/tasks.md) and [community steering](../67-h3-community-steering/tasks.md) | Share HP-4 and HP-10 hold and padding cases, then HP-7 window offsets. Give CS-13 nested-call and conflict cases. Reconcile [116](../116-h3-optional-steering-extras/tasks.md) with the actual SM-17 rack and loader. Keep one owner for sampling maps and one compiler. |
| [Release 19](../../releases/19.md) | Use [130](../130-adopt-open-timeline-format/plan.md) for inspection and [102](../102-one-timeline-engine/plan.md) for edit semantics. Give [24](../24-liquid-workspace/plan.md) and [41](../41-agent-managed-tools/plan.md) the same source and target description for UI and agent tools. Use [146](../146-deployment-pin-registry-and-dogfood-gate/plan.md) for approved deployment identities where applicable and [132](../132-faster-cloud-takes/plan.md) for a warm-take comparison. |
| [Release 20](../../releases/20.md) and other packs | Give the native timeline work a portable round-trip fixture with held keys, a shifted placement and a pinned prior take. Reuse [128](../128-pack-renderers-assembled/plan.md) for exact colour events. Offer camera and retry cases to [145](../145-threejs-worlds-pack/plan.md) and [144](../144-composable-processing/plan.md) without making them prerequisites. |

Plan 149 adds no Release 18 card, field, gate or review round. Six cases were dispatched to the Plan 140 owner as current scope on the [steerable-motion lane board #4869](https://github.com/banodoco/astrid-dev/issues/4869); [tasks.md](tasks.md) lists them and the surfaces they leave untouched, including `provider.schema.json`, the timeline schemas, track kinds, `rack.yaml`, RAMP anchors, curve arguments, the default bundle and SM-11’s GPU scope.

## Completion

A fresh author adds a source and another adds a consumer from published documentation alone, with zero core edits: about ten lines of authoring code for the source, a multi-input operator that survives a song swap, and a pack-namespaced target that appears in both the UI and agent discovery. The same saved shot drives both motion methods and exact colour changes. The UI and agent agree after reorder, save, reopen, undo and a source swap. Removing a pack preserves prior takes and unrelated generation. An affected edit names the missing implementation and remedy.

Deliver the versioned examples, negative tests, installed revisions and an observed comparison of stock, constant, beat-driven and time-shifted renders. Report onset alignment, visual side effects, audio preservation and actual evaluation counts. Show the limits of each claim. An emitted graph alone proves neither live influence nor synchronisation, and a feasibility demonstration is not completion: the claim needs a real Dial, a compatible motion LoRA, exact colour, bounded stacking and live qualification.

The invented-resource probe demonstrates **composition and conflict refusal**, not merely schema round-tripping, and every probe passes with zero core wire-format edits.
