# Inputs — Composable signals and modulation

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — On 22 December 2026 the owner requested a project that builds on current Steerable Motion work and keeps unfinished designs revisable. The proposed delivery boundary and lane remain open. Next: review D1–D3 against the upstream revisions before accepting scope.

**Prior art:** [Steerable Motion](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/providers/contributions.py#L699-L769) resolves a pinned library member or existing audio occurrence. [Kent’s envelope adapter](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_lora.py#L349-L400) scales the LoRA contribution by video token group. [Timed Dials](https://github.com/matlowai/ComfyUI-Dials/blob/a0a8a8f6ebe3f2b78904a6a106501f1bfdcb3a0c/dials/timecurve.py#L123-L207) blends model predictions. The [colour renderer](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/astrid/packs/rendering/rendering/renderers/ffmpeg/audio_reactive_colour.py#L251-L275) changes pixels at explicit markers. Each can use the same cue with its own interpretation.

**Approach:** Reuse managed action outputs and the existing model socket. Compare a typed result handle with a small versioned curve asset before extending core. A Kent-only wrapper would get a demo sooner but leave every consumer to analyse music again. A new graph engine would repeat discovery, scheduling and replay. Add the smallest shared binding that survives two independent implementations. Keep model-specific code in optional packs.

**Challenge:** Pending — The preliminary probes below did not establish independent review or live compatibility. Next: obtain a deep independent critique of timing, repeated uses, worker access and combined cost before greenlight. Require a counterexample for each proposed new core field.

**Proof and limits:** The 22 December checks used isolated Python routines, synthetic metadata and NumPy stand-ins, plus an actual local FFmpeg render. They did not run an installed Astrid GPU job. Reproduce the cases from pinned sources and save expected and observed records separately. Compare the same shot with a shifted cue to distinguish rhythmic influence from stronger motion.

**Review rounds:** Pending — Recommend one contract review after the first two consumers and one integrated review after live proof. The first protects persisted edits and the second protects compatibility and cost claims. Next: confirm the review budget before readiness.

**Run start:** Pending — No execution authority or release placement requested. Next: obtain a separate start decision after scope and readiness.

### Worked example

A proposed data shape for discussion, outside the current request schema. Each target instance already belongs to the shot. The analyser runs once. The artist can change one release time or replace one signal without changing the others.

```yaml
source:
  kicks: {action: rhythm.detect, placement: chorus_02, component: audio, use: analysis_only}
signals:
  fast: {from: kicks, envelope_ms: {attack: 0, release: 120}}
  slow: {from: kicks, envelope_ms: {attack: 0, release: 400}}
bindings:
  - {instance: title_01, parameter: colour_events, from: kicks, mapping: next_palette_colour}
  - {instance: motion_01, parameter: strength, from: fast, range: [0.35, 1.25]}
  - {instance: dial_02, parameter: mix, from: slow, range: [0, 0.6]}
```

The shot address and placement revision resolve against the selected project. Keep the analysis on the song clock. Project cues through the placement into the shot and each pass. Read the resulting values with the target's declared rule. A phase gate limits sampling steps independently of clip time. Reuse an existing control's address where it works. Keep spatial masks and reference-video time explicit until a provider proves their meaning.

## Owner decisions

Until each decision is recorded, the default from 22 December 2026 is to leave the project queued and preserve current release commitments. Silence grants no authority.

- **D1 — Delivery boundary.** Choose an audio-only demonstration, a reusable single-pass contract with two motion consumers and an exact renderer, or a full multidimensional engine. Recommend the middle option. Keep space, block depth and generated-time reference transitions as explicit future capabilities.
- **D2 — Placement.** Choose to expand an active release or keep this separately queued and offer compatibility fixtures to the active writers. Recommend the latter. If a pending upstream change would make the contract impossible, show the smallest failing case and request a ruling before that change lands.
- **D3 — Delayed Dials delivery.** If the real rack is unavailable, choose to hold the two-method claim or explicitly accept a smaller release with an independent substitute. Recommend holding the claim while completing the transferable work. A test double never counts as a working Dial.

### Technical questions to resolve by experiment

| Question | Preferred starting point | Evidence that changes the choice |
| --- | --- | --- |
| Where should curves live? | Use the timeline's existing keys for authored edits. Store measured data as a managed action result. | If the same keys cannot round-trip across clients, give the timeline owner a minimal failing document before adding another representation. |
| How can a song drive motion silently? | Read a selected authorized range for analysis independently of audible output and H3 conditioning. | If the only available input adds a guide or changes the soundtrack, stop that route and extend the source contract. Do not silently add an audio reference. |
| Can a Dial consume precomputed data? | Translate projected samples to step keys when equivalent. | Compare holds, normalized duration, audio protection, precision and payload size. Add a dedicated curve input only if the translation loses fidelity or becomes impractical. |
| Can two providers stack? | Build the call order and worst-case evaluations per step before submission. | Unknown ordering, overlapping writes or an unbounded total require refusal. Verified independence can simplify budgeting. |
| Will the motion adapter transfer? | Check Kent’s FL2VA example against the selected Ref2VA route separately. | If keys, token layout, base weights or quality differ, restrict support to a proven combination and report the gap. Separate Audio-CFG needs an audio-latent and preservation design. |

## Source identities

Inspection snapshot on 22 December 2026. Rebase the evidence at intake. No release branch has been selected for this project.

- [Astrid-dev](https://github.com/banodoco/astrid-dev/commit/b1f99d07bd21f6d7b87ef87046c5967a6c446381) is the planning baseline. [Steerable Motion 6448b39](https://github.com/banodoco/Steerable-Motion/commit/6448b39b84244ffc8f8f779a469cf3e960bf8ee0) is the inspected pack on `release/18/main`. [Agent PR 954](https://github.com/banodoco/astrid-agent/pull/954) delivered the [installed fixture](https://github.com/banodoco/astrid-agent/blob/3e4683a2aed77e88105535ef8d39922dd29b9046/tests/packs/h3_av/test_provider_snapshot_integration.py#L75-L142) on `release/18/plan-141`. Agent [main](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/astrid/packs/h3_av/pack.yaml) and [Release 18 main](https://github.com/banodoco/astrid-agent/blob/f0e3fa1d3bb0f3903e8a6bcd0e316646f12f795a/astrid/packs/h3_av/pack.yaml) still contained the old donor at inspection.
- [SM-17 dispatch](https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-7949568781) and [open PR 109](https://github.com/banodoco/Steerable-Motion/pull/109) establish active integration. The [registered rack](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/dials/extensions/steerable_motion.provider/rack.yaml#L168-L176) describes a fixed row. The [candidate test](https://github.com/banodoco/Steerable-Motion/blob/8ac686a81de37e3b311c5b94e0f8288b65cbf8cc/subpacks/nkd/tests/test_steering_delivery.py#L182-L221) expects an unprovisioned loader and unavailable rack. Verify real loader, library, single rack identity, timed invocation and observed result individually. Coordinate with [140](../140-h3-reference-controls/tasks.md) before assigning any missing work.
- [Teimlein 69596fb](https://github.com/banodoco/teimlein/blob/69596fb7058cf59a10dd287aae5ac3275f00e556/open_timeline/compose.py#L43-L60) evaluates rational keys and distinguishes local and composition time. [Agent preflight tests](https://github.com/banodoco/astrid-agent/blob/4a9c4802f9766ffc37c81cb4db7a1ea813a9cf87/tests/core/pack/test_public_capabilities.py#L584-L743) exercise stale choices and revision binding. Reuse those behaviours in both clients.

## References

### Counterexamples to keep

These are reproducible test inputs from the planning investigation. Re-run them on the selected revisions before treating the outputs as current acceptance evidence.

1. **One file twice.** Use two placements of the same 48 kHz WAV. Select samples [96000, 144000) on the second. The asset alone was ambiguous. Selecting the occurrence reached the model socket. A synthetic packaged `CURVE` with a typed loader also resolved. A direct signal field, literal curve array and direct `audio_vae` source were rejected by the [binding contract](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/extensions/points/provider.schema.json#L833-L948). Selecting the same provider twice produced one ID. Test two distinct rows through materialization and replay.
2. **One beat, three outcomes.** Move a unit pulse with no release across all 120 visible frames at 24 fps. H3 samples 124 frames in repeating groups of 1, 4, 4, 4, 4. At zero-based frame 1 the [peak](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_lora.py#L170-L188) is 1, the Dial step-key mean is 0.25 and the [RAMP window](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/ramp/ramp_paths.py#L164-L209) misses the midpoint for [1/124, 2/124]. These are control coefficients. Frames 1 and 4 share one group. An [Omni blend](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/context_smashing/omni_blend.py#L384-L405) traverses the reference, so a still cannot supply a generated-time transition.
3. **Exact markers.** The [FFmpeg test](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/tests/packs/rendering/test_audio_reactive_colour.py#L162-L234) changed decoded pixels on frames 3, 8 and 17 at 48 fps. Preserve samples 3000, 8000 and 17000 at 48 kHz. Two fall halfway through an H3 frame. The test starts with approved events and says nothing about detector accuracy.
4. **Nested work.** Wrap a counting executor with timed Dials and [Audio-CFG](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_cfg.py#L113-L166). With zero, one and two nontrivial active Dial groups the simulated counts were 1, 2 and 3 without guidance, then 2, 4 and 6 with both audio branches active. [Additive accounting](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/providers/contributions.py#L449-L474) can miss nested work. Measure the installed order and fast paths separately.
5. **Declared versus available.** A synthetic extra model absent from graph requirements failed [reconciliation](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/generation/compile.py#L1563-L1607). Matching records passed. Trace the [native builder](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/h3/generation.py#L1952-L2011) and actual worker before concluding that a provider can supply a new model.
