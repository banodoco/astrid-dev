# Composable signals and modulation

**Project:** Composable signals and modulation

**Goal:** A creator or agent can use the same beat, drawn curve or measured movement to drive independently authored controls, inspect what each will do and reopen the shot to change one connection.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** Scope and release placement after review of the proposed contract. Live proof also needs compatible worker and model pins and an approved budget.

**Start:** [Contributor guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Evidence and decisions](inputs.md) · [Tasks](tasks.md)

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) and [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (supporting).

## Outcome and scope

A creator selects the second occurrence of a chorus. Each kick changes a title colour on the beat and gives a motion LoRA a short burst of strength. A Dial follows the same rhythm with a slower release. The creator redraws the envelope over four beats, swaps the LoRA’s input for movement measured in a rehearsal video, and regenerates. The colour edits and the Dial keep their original source. Throughout, the creator can choose whether the song is heard, used as model conditioning, or used only for analysis.

An agent can discover the same targets, explain which cues will merge, edit one connection by stable ID and estimate the extra work before submitting. A third party can publish a producer or consumer against the documented contract without editing the host or learning the other pack’s implementation.

**Proposed first release.** Support time-stamped events and scalar curves, one ordinary H3 pass, an optional dynamic LoRA, one timed Dial and the existing colour effect. Use audio analysis, drawn keys and a small independent motion analyser to prove interchangeability. Keep constant requests unchanged. Treat a missing live consumer as a named gap in completion. A CPU fixture lets the other work proceed.

**Later extensions.** Qualify Audio-CFG separately because it can change audio latents and multiply work. Reuse the contract for camera controls, region masks, block schedules, overlapping windows and finishing only where a real consumer can explain and demonstrate the mapping. A parameter being numeric alone gives it no new capabilities.

## Existing work and decision

Build on [the single H3 compiler](../66-h3-composable-core/plan.md), [pack discovery](../142-pack-relationships/plan.md), [reference controls](../140-h3-reference-controls/plan.md) and [timeline evaluation](../129-open-creative-documents/plan.md). The [technical findings](inputs.md#planning-evidence) support adding one missing connection between an ordinary action result and a typed target. Keep the existing provider sockets, managed media, approved model inventory and one generation request.

| Responsibility | Proposed contract |
| --- | --- |
| Produce | A pack action publishes a versioned list of events or a scalar curve defined by samples or keys. Include exact timebase, origin, interval, units, interpolation, outside-range behaviour and provenance. Cache analysis by source bytes, range, implementation and settings. |
| Shape | Convert events to envelopes explicitly. Start with range, threshold, smoothing, delay and gain. Specify normalization over the selected range or whole song. Keep edits separate from the original observations. |
| Address | Identify shot, control instance and parameter. Add placement, component, branch and pass where applicable. A provider ID identifies an implementation. Two uses of that implementation need two independent addresses. |
| Bind | Preflight the operation, compatible sources, revisions and authorized implementation. Store the chosen connection. Reject cycles, mismatched units and ambiguous writers. Require an explicit mixer for multiple writers. |
| Project | The host supplies the time maps. Each target declares supported axes and how it samples them. Preserve clip time, reference time and sampling progress separately. Show the effective spans and values alongside authored cues. |
| Execute and reopen | Compile projected inputs through the existing sockets. Freeze the signal, projection and selected revisions for the take. Record observed calls and applied values separately from the preview. Editing a gain reuses the analysis. Replacing a source invalidates dependent results. |

## Sequence and readiness

1. Reconcile the live upstream revisions and run the [counterexamples](inputs.md#counterexamples-to-keep) before adopting a public format. Decide which missing pieces belong in a current writer's contract and which belong here.
2. Prove an authored curve and detected beats against a deterministic renderer and two independent CPU consumers. Use this to decide whether existing managed data handles suffice. Keep the experiment isolated from the release default.
3. Exercise the installed LoRA and Dials paths separately, then together. Join UI and agent editing through the same operation. Compare observed work, timing and perceived motion on one approved worker.

[The task outline](tasks.md) allows the producer and timing work to proceed while worker delivery is unresolved. The project is queued for design review. No existing release, priority, implementation assignment or spend changes here.

## Interfaces and handoff

Before taking a dependency, record the exact upstream revision, its test or receipt and any missing behaviour. Where a contract is still being written, give its owner the smallest failing case. If the owner accepts a change, consume the resulting revision and remove the duplicate task here. If the contract has landed, favour a compatible extension. If neither works, retain the refusal and identify the first blocked consumer.

| Workstream | Consume and return |
| --- | --- |
| [Release 18 Steerable Motion](../../releases/18/briefs/steerable-motion.md) | Use [141](../141-steerable-motion-extraction/plan.md) for installed identity, 142 for choice and recheck, [126](../126-timeline-statuses/plan.md) for shot inputs and [143](../143-retake-workflow/plan.md) as a public caller. Give 140 SM-5 a repeated-instance fixture and RS1.5 a preview-versus-execution case. Preserve the current constant-strength delivery. |
| [H3 passes](../107-h3-passes/tasks.md) and [community steering](../67-h3-community-steering/tasks.md) | Share HP-4 and HP-10 hold and padding cases, then HP-7 window offsets. Give CS-13 nested-call and conflict cases. Reconcile [116](../116-h3-optional-steering-extras/tasks.md) with the actual SM-17 rack and loader. Keep one owner for sampling maps and one compiler. |
| [Release 19](../../releases/19.md) | Use [130](../130-adopt-open-timeline-format/plan.md) for inspection and [102](../102-one-timeline-engine/plan.md) for edit semantics. Give [24](../24-liquid-workspace/plan.md) and [41](../41-agent-managed-tools/plan.md) the same source and target description for UI and agent tools. Use [146](../146-deployment-pin-registry-and-dogfood-gate/plan.md) for approved deployment identities where applicable and [132](../132-faster-cloud-takes/plan.md) for a warm-take comparison. |
| [Release 20](../../releases/20.md) and other packs | Give the native timeline work a portable round-trip fixture with held keys, a shifted placement and a pinned prior take. Reuse [128](../128-pack-renderers-assembled/plan.md) for exact colour events. Offer camera and retry cases to [145](../145-threejs-worlds-pack/plan.md) and [144](../144-composable-processing/plan.md) without making them prerequisites. |

## Completion

A fresh author adds a source and another adds a consumer from published documentation alone. The same saved shot drives both motion methods and exact colour changes. The UI and agent agree after reorder, save, reopen, undo and a source swap. Removing a pack preserves prior takes and unrelated generation. An affected edit names the missing implementation and remedy.

Deliver the versioned examples, negative tests, installed revisions and an observed comparison of stock, constant, beat-driven and time-shifted renders. Report onset alignment, visual side effects, audio preservation and actual evaluation counts. Show the limits of each claim. An emitted graph alone proves neither live influence nor synchronisation.
