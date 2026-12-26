# Inputs — Composable signals and modulation

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the reusable single-pass contract: Signal, Target and Binding authored, plus a derived resolved execution plan, kept outside Release 18 and revised against two independent reviews and the converged pre-RS1 host-neutral resource contract before any persisted format (owner, 22 Dec 2026, [plan PR #5639](https://github.com/banodoco/astrid-dev/pull/5639), rulings D1–D3 [below](#owner-decisions)). The boundary excludes space, block depth and generated-time reference transitions; they stay named future capabilities, not silent omissions.

**Prior art:** [Steerable Motion](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/providers/contributions.py#L699-L769) resolves a pinned library member or existing audio occurrence. [Kent’s envelope adapter](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_lora.py#L349-L400) scales the LoRA contribution by video token group, and its [Audio-CFG](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_cfg.py#L113-L166) changes audio latents and multiplies work. [Timed Dials](https://github.com/matlowai/ComfyUI-Dials/blob/a0a8a8f6ebe3f2b78904a6a106501f1bfdcb3a0c/dials/timecurve.py#L123-L207) blends model predictions. The [colour renderer](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/astrid/packs/rendering/rendering/renderers/ffmpeg/audio_reactive_colour.py#L251-L275) changes pixels at explicit markers. [Teimlein’s composer](https://github.com/banodoco/teimlein/blob/69596fb7058cf59a10dd287aae5ac3275f00e556/open_timeline/compose.py#L43-L60) evaluates rational keys and separates local from composition time. [RAMP](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/ramp/ramp_paths.py#L164-L209) and [Context Smashing](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/context_smashing/omni_blend.py#L384-L405) traverse the reference, so generated-time beat bindings are refused rather than approximated. Each can use the same cue with its own interpretation.

**Approach:** Reuse managed action outputs and the existing model socket. Compare a typed result handle with a small versioned curve asset before extending core. A Kent-only wrapper would get a demo sooner but leave every consumer to analyse music again. A new graph engine would repeat discovery, scheduling and replay. Add the smallest shared binding that survives two independent implementations. Keep model-specific code in optional packs: detection belongs to an optional `rhythm` pack, the `understanding` pack is left untouched, and a kick list is never reported as a beat grid. Make pack code a first-class citizen inside bindings (an authoring SDK, pure pack operators inside `shape`, pack-namespaced targets with lowering presets) while the kernel stays strict, because otherwise developers bake curves offline and paste in numbers, bypassing the provenance this design exists to protect.

**Challenge:** Reviewed — Two independent reviews on 22 December 2026 changed this plan before greenlight: an adversarial architecture review (23 numbered findings, 14 blocking; **HOLD** on the persisted format, all corrections adopted) and a developer-extensibility review (**HOLD** until two wire-format changes land, four tweaks adopted). The first froze scalar operations, restored field identity, required a full sampling spec, separated the five identities and moved the composition and cost counterexamples ahead of the contract. The second added the authoring SDK, pack-owned pure operators, pack-namespaced targets with lowering presets and a local draft tier. Both are recorded here because their acceptance test is the outside-authoring proof in MOD-10. A third pass, the Open H3 Control Layer review, then converged with the adversarial findings: it holds Release 18 unchanged and accepts `149-RS1` conditionally, freezing generic resource identity, plural footprints, capabilities, arbitration-policy dispatch and receipts while keeping attention mathematics, reference projections and temporal grouping in adapters. Its four contract probes and `T31–T34` are recorded in [tasks.md](tasks.md#pre-rs1-resource-contract-probes). Its post-review pass then **simplified rather than added**, in three folds now recorded in [plan.md](plan.md#pre-rs1-host-neutral-resource-contract): the projection identity with a **target-owned reducer** (`peak`, `mean` or `center`), **stateless signals** with no per-step call-counting machinery and four separated application kinds, and **exact replay** on the recorded seed and mask digest with no implicit refinement pass. Dispositions: [plan PR #5639](https://github.com/banodoco/astrid-dev/pull/5639) and the rulings below; findings that belong to Release 18 were sent to its owners instead ([plan.md handoff](plan.md#interfaces-and-handoff)).

**Proof and limits:** The 22 December checks used isolated Python routines, synthetic metadata and NumPy stand-ins, plus an actual local FFmpeg render. They did not run an installed Astrid GPU job, and neither review executed candidate code or rechecked repository heads. Reproduce the cases from pinned sources and save expected and observed records separately. Compare the same shot with a shifted cue to distinguish rhythmic influence from stronger motion. A feasibility slice proves timing and honest refusal; it does not prove that Dials are installed or that the model responds to music. The four resource-contract probes are plan-level CPU fixtures on a private harness; none has been run, and none needs a GPU or live rendering. The three post-review simplifications need no new probe: they change MOD-2, MOD-4, MOD-5 and MOD-6–MOD-9 and are carried by T10, T23, T32 and the existing replay cases.

**Review rounds:** RS1 **1 of 1 used** — the contract review ran 23 Dec 2026 over `banodoco/astrid-agent` `cd19cfe55...0987df82f7` + `banodoco/Steerable-Motion` `0a9f98e5d...4e9ca05b3` and returned **HOLD** with 13 blocking findings (verdict [#5816#issuecomment-8011489070](https://github.com/banodoco/astrid-dev/issues/5816#issuecomment-8011489070); rows `RS1.1`–`RS1.15`). The budget was already covered by the owner's go ([#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)) with the Release Lead's decision ([#5678#issuecomment-8010874144](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8010874144)), so no separate owner ask applied. RS1 closes on its blocking rows, not on a new reviewer. One integrated review (R) after live proof remains, at most 1 round; it protects compatibility and cost claims.

**Run start:** Lane [open-h3](../../releases/19/briefs/open-h3.md): the brief records the owner's go, authority and limits. Owner go recorded 22 Dec 2026 ([#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)): Release 19 `open-h3` lane on `i-0f147bffe8386d24d` (`release/19/plan-149`, strictly zero PRs/merges into `release/18/*`). **Check-ins:** Fast Pulse + 3 h fresh-Opus Deep Dive. Stop on pause or closure.

### Worked example

A proposed data shape for discussion. It is **not frozen**: `astrid.signal/candidate-1` and `binding_version: 2` are the candidate revision that 149-RS1 evaluates, and the review may change them. Each target instance already belongs to the shot. The analyser runs once. The artist can change one release time or replace one signal without changing the others.

```yaml
signal:
  schema: astrid.signal/candidate-1
  id: kick_events_v1
  kind: events                 # or curve
  source: {digest: sha256:…, stream: a0, decode_policy: …}
  time_authority: decoded_audio   # or cfr_video_frames, …; declared by @signal, never inferred
  timebase: {rate: [48000, 1], range: [0, 240000]}   # half-open
  quantity: kick_onset
  unit: normalized
  normalization: {range: [0, 240000], rule: min_max}
  observation_resolution: 480
  timing_uncertainty: unknown  # never inferred from resolution or time authority
  events: [{id: k1, at: 3000, value: 1}]
  made_by: {action: rhythm.detect, digest: …, settings: …}

# Drawn overrides are a separate layer, not part of the analysed signal.
overrides:
  signal: kick_events_v1
  match: {time_authority: decoded_audio, source_digest: sha256:…}
  keys: [{at: 3000, value: 1.0}, {at: 8000, value: 0.4}]

# The creator writes only the target, the source and shape; the pack owns projection.
binding:
  binding_version: 2
  target: {family: dial, instance: rack_1/row_b, field: mix, operation: dial.mix, version: 1}
  input:
    kind: signal
    source: {signal: kick_events_v1, follow: song_occurrence_2}   # one primary source; or {pinned: sha256:…}
    shape: [{envelope: {attack: 2, release: 12}},                 # the drawn envelope comes first
            {use: rhythm.scurve@1, with: {tension: 0.4},
             inputs: {sidechain: {signal: energy_curve_v1, follow: song_occurrence_2}}}]
  overrides:                      # the artist may only touch fields the target explicitly exposes
    mix: {range: [0, 0.6]}

# The pack declares the target and its sampling spec; the consumer owns projection.
target_descriptor:
  target: dial.mix@1
  sampling:
    stage: project
    axis: frame
    origin: clip_start
    cells: h3_groups
    reduction: mean
    interpolation: hold
    event_assignment: floor        # an event lands in the cell that contains its start time
    precision: f32
    held: repeat_value_no_refire
    kept: keep_event_ids
    padded: pad_with_last_value
    outside: clamp
  lowering: {preset: scalar_per_h3_group}
```

`dial.mix@1` is illustrative; no such public operation exists yet. Scalar operations stay frozen (`reference.strength@1` is a number from 0 to 1) and temporal support is negotiated explicitly. **One primary source per binding; auxiliary operator inputs are typed signal references included in the projection key.** Every input — primary or auxiliary — is a full reference `{signal: <id>, follow: <occurrence>}` or `{pinned: <digest>}`, never a bare name such as the old `kick_grid`, so a song swap recomputes against the current source rather than a stale one. The pack, not the creator, owns `projection` (cells, reduction, precision, held and `event_assignment: floor`): retargeting from a Dial (mean) to Kent (peak) must not carry the wrong reduction. **Drawn overrides sit in their own layer**: after re-analysis on a song swap, an override that still matches its signal's time authority and source digest is kept and the rest are flagged for the creator — never silently discarded. The shot address and placement revision resolve against the selected project. Keep the analysis on the song clock. Project cues through the placement into the shot and each pass. Read the resulting values with the target's declared rule. A phase gate limits sampling steps independently of clip time. Reuse an existing control's address where it works. Keep spatial masks and reference-video time explicit until a provider proves their meaning. A kick list is never reported as a beat grid, so no operator input is named a grid. v1 advertises no `reference_media_time` or `out_of_canvas_position` clock; both were removed as broken, and a consumer that needs one must bring its own time authority.

## Owner decisions

Ruled on 22 December 2026; the earlier defaults lapse.

- **D1 Delivery boundary:** Accepted — a reusable single-pass contract of Signal, Target and Binding plus a derived resolved execution plan, proving interchangeability with one constant-only reference (`reference.strength@1`), one colour effect, one timed Dial and one LoRA adapter. Space, block depth and generated-time reference transitions stay future capabilities (owner, 22 Dec 2026, [plan PR #5639](https://github.com/banodoco/astrid-dev/pull/5639)).
- **D2 Placement:** Accepted — keep the project outside Release 18 on its own branch and offer compatibility fixtures to the active writers. Release 18 receives test cases within existing scope and no new card, field, gate or review round. Six Wave 1 investigation lanes (P1–P4, V1 and the new P5 Extension lane) are authorized on one `proto/149/<lane>` branch each with `--tools on` and `--workspace home`, restricted to new files and forbidden from opening pull requests into `release/18/*` or `task/140/*` (owner, 22 Dec 2026).
- **D3 Delayed Dials delivery:** Accepted — hold the two-method claim until a real rack and loader are qualified. A test double never counts as a working Dial, and the transferable work continues in the meantime (owner, 22 Dec 2026). MOD-7 records the refusal while the transferable work lands.
- **D4 One shared `$50` Modal-only Probe 2 / `MOD-9a` (owner, 26 Dec 2026, [#5140#issuecomment-8095514537](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8095514537), [#5678#issuecomment-8095506055](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8095506055)):** Shares one `$50 USD` total Modal-only ceiling (including setup, idle time, storage, execution and cleanup; RunPod retired, no fallback or extra run) with Plan 151 Probe 2, sole holder `open-h3-orchestrator` on `#5678`, routed through the existing managed Modal L40S / `ck-attention` path and gated on verified R19 pins, approved stock fixture, durable exclusive claim across duplicate wakes, provider reconciliation, enforceable all-in cost bound and teardown proof before any spend (stay `$0` if any gate is unresolved); no DIAL, paid retries, R18 resources or new permissions; `MOD-11a`, `MOD-11b` and all other paid runs remain held.


### Technical questions to resolve by experiment

| Question | Preferred starting point | Evidence that changes the choice |
| --- | --- | --- |
| Action-result handle or typed curve asset? | Compare binding envelopes and storage options side by side, with one reference, two Dials and one colour effect, before choosing either. | If handles cannot carry exact timebase, provenance and the address per use, choose the asset and keep the handle as a reference. Storage stays open until the comparison is recorded, and no choice is made from one consumer. |
| How can a song drive motion silently? | Read a selected authorized range for analysis independently of audible output and H3 conditioning. | If the only available input adds a guide or changes the soundtrack, stop that route and extend the source contract. Do not silently add an audio reference. |
| Can a Dial consume precomputed data? | Translate projected samples to step keys when equivalent. | Compare holds, normalized duration, audio protection, precision and payload size. Add a dedicated curve input only if the translation loses fidelity or becomes impractical. |
| Can two providers stack? | Build the call order and worst-case evaluations per step before submission. | Unknown ordering, overlapping writes or an unbounded total require refusal. Verified independence can simplify budgeting. |
| Will the motion adapter transfer? | Check Kent’s FL2VA example against the selected Ref2VA route separately. | If keys, token layout, base weights or quality differ, restrict support to a proven combination and report the gap. Separate Audio-CFG needs an audio-latent and preservation design, so v1 counts its cost only. |
| When may pack code run inside a binding? | Pure operators only: named inputs, no I/O, no undeclared randomness, recomputed under `follow`, with the evaluated output frozen with each take. | If an operator needs I/O, models or hidden state it becomes an action with the same recompute rule. If a target needs a genuinely new socket, clock or write surface, it returns to core review. |
| How much proof does a local draft need? | A draft runs immediately with an "application unobserved" warning while timing, conflict, permission and spend checks still apply. | A draft cannot be published or support a sync claim; promotion waits until `pack check` reports every requirement as met. |
| How are colour collisions resolved? | Advance state for every event and emit the final colour for that frame, preserving event lineage. | If dropping a cue would shift every later colour or breaks the integrated-composition proof (T12), keep the advancing rule. |
| Which sources are in scope for exact sync? | Decoded audio at a constant positive speed, constant frame rate and a single H3 pass; a constant-frame-rate rehearsal video also qualifies as a movement curve with frame-index time authority and no onset-accuracy claim. | Optical flow, MIDI, VFR, live OSC and generated-time beat bindings need their own time authority; refuse exact sync and name the missing authority rather than approximating it. |
| Is a private feasibility slice enough for completion? | No. It proves timing, refused routes and one private fixture only. | Completion needs a real Dial, a compatible motion LoRA, exact colour, bounded stacking and live qualification, and the slice's own format is deleted afterwards. |

## Source identities

Inspection snapshot on 22 December 2026. Rebase the evidence at intake. No release branch has been selected for this project; the authorized Wave 1 branches are `proto/149/<lane>` in astrid-dev and its pack repositories.

- [Astrid-dev](https://github.com/banodoco/astrid-dev/commit/b1f99d07bd21f6d7b87ef87046c5967a6c446381) is the planning baseline. [Steerable Motion 6448b39](https://github.com/banodoco/Steerable-Motion/commit/6448b39b84244ffc8f8f779a469cf3e960bf8ee0) is the inspected pack on `release/18/main`. [Agent PR 954](https://github.com/banodoco/astrid-agent/pull/954) delivered the [installed fixture](https://github.com/banodoco/astrid-agent/blob/3e4683a2aed77e88105535ef8d39922dd29b9046/tests/packs/h3_av/test_provider_snapshot_integration.py#L75-L142) on `release/18/plan-141`. Agent [main](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/astrid/packs/h3_av/pack.yaml) and [Release 18 main](https://github.com/banodoco/astrid-agent/blob/f0e3fa1d3bb0f3903e8a6bcd0e316646f12f795a/astrid/packs/h3_av/pack.yaml) still contained the old donor at inspection.
- [SM-17 dispatch](https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-7949568781) and [open PR 109](https://github.com/banodoco/Steerable-Motion/pull/109) establish active integration. The [registered rack](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/dials/extensions/steerable_motion.provider/rack.yaml#L168-L176) describes a fixed row. The [candidate test](https://github.com/banodoco/Steerable-Motion/blob/8ac686a81de37e3b311c5b94e0f8288b65cbf8cc/subpacks/nkd/tests/test_steering_delivery.py#L182-L221) expects an unprovisioned loader and unavailable rack. Verify real loader, library, single rack identity, timed invocation and observed result individually. Coordinate with [140](../140-h3-reference-controls/tasks.md) before assigning any missing work.
- [Teimlein 69596fb](https://github.com/banodoco/teimlein/blob/69596fb7058cf59a10dd287aae5ac3275f00e556/open_timeline/compose.py#L43-L60) evaluates rational keys and distinguishes local and composition time. [Agent preflight tests](https://github.com/banodoco/astrid-agent/blob/4a9c4802f9766ffc37c81cb4db7a1ea813a9cf87/tests/core/pack/test_public_capabilities.py#L584-L743) exercise stale choices and revision binding. Reuse those behaviours in both clients.
- [Kent e5d518a8](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/tree/e5d518a8c27c945ec2995fa76873b1f7055cfe99) and [Dials a0a8a8f6](https://github.com/matlowai/ComfyUI-Dials/tree/a0a8a8f6ebe3f2b78904a6a106501f1bfdcb3a0c) are external pins, not Astrid packs: neither has a `pack.yaml`, so both are read as source evidence rather than installed add-ons (Kent therefore needs the wrapper pack built in MOD-6). Each Wave 1 experiment records its own bases instead of sharing one pair of pins.

## References

### Counterexamples to keep

These are reproducible test inputs from the planning investigation. Re-run them on the selected revisions before treating the outputs as current acceptance evidence.

1. **One file twice.** Use two placements of the same 48 kHz WAV. Select samples [96000, 144000) on the second. The asset alone was ambiguous. Selecting the occurrence reached the model socket. A synthetic packaged `CURVE` with a typed loader also resolved. A direct signal field, literal curve array and direct `audio_vae` source were rejected by the [binding contract](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/extensions/points/provider.schema.json#L833-L948). Selecting the same provider twice produced one ID. Test two distinct rows through materialization and replay.
2. **One beat, three outcomes.** Move a unit pulse with no release across all 120 visible frames at 24 fps. H3 samples 124 frames in repeating groups of 1, 4, 4, 4, 4. At zero-based frame 1 the [peak](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_lora.py#L170-L188) is 1, the Dial step-key mean is 0.25 and the [RAMP window](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/ramp/ramp_paths.py#L164-L209) misses the midpoint for [1/124, 2/124]. These are control coefficients. Frames 1 and 4 share one group. An [Omni blend](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/subpacks/context_smashing/omni_blend.py#L384-L405) traverses the reference, so a still cannot supply a generated-time transition.
3. **Exact markers.** The [FFmpeg test](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/tests/packs/rendering/test_audio_reactive_colour.py#L162-L234) changed decoded pixels on frames 3, 8 and 17 at 48 fps. Preserve samples 3000, 8000 and 17000 at 48 kHz. Two fall halfway through an H3 frame. The test starts with approved events and says nothing about detector accuracy.
4. **Nested work.** Wrap a counting executor with timed Dials and [Audio-CFG](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_cfg.py#L113-L166). With zero, one and two nontrivial active Dial groups the simulated counts were 1, 2 and 3 without guidance, then 2, 4 and 6 with both audio branches active. [Additive accounting](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/providers/contributions.py#L449-L474) can miss nested work. Measure the installed order and fast paths separately.
5. **Declared versus available.** A synthetic extra model absent from graph requirements failed [reconciliation](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/generation/compile.py#L1563-L1607). Matching records passed. Trace the [native builder](https://github.com/banodoco/Steerable-Motion/blob/6448b39b84244ffc8f8f779a469cf3e960bf8ee0/h3/generation.py#L1952-L2011) and actual worker before concluding that a provider can supply a new model.

### Pre-RS1 resource contract probes

Four cheap CPU contract probes carry the host-neutral resource contract (frozen form, never H3's own list) into `149-RS1` before the wire freeze. Each runs on a private harness with no live rendering, no GPU and **zero core wire-format edits**; the fourth proves composition and conflict refusal rather than schema round-tripping alone. The `T31–T34` cases in [tasks.md](tasks.md#149-rs1-evidence-bar-t01t34) are their evidence bar. These disposable adapter fixtures are exactly what `149-RS1` freezes the **generic expression** against, so the review is **never gated by Plan 151's `151-RS1`**; Plan 151's `151-RS1` consumes this frozen revision and freezes H3 semantics only.

| Probe | Proves | Refusal under test |
| --- | --- | --- |
| `Wan` temporal grouping | A non-H3 resource groups temporally through data, not an H3 core term | None; the wire format stays host-neutral |
| `H3-AudioRefine` `hold` claims | Audio and video carry independent **held** domains, combined by an elementwise `min` | A claim that would freeze audio along with the video |
| `BFSNodes` spatial mask | A spatial attention mask is never confused with a temporal **hold** | Spatial claims refuse cleanly in v1 |
| Invented third-party resource | An unseen resource name composes deterministically with zero core edits | A conflicting second writer refuses by name |

### Coverage of the cited sources

| Source | Where it is consumed | Limit recorded |
| --- | --- | --- |
| [Kent `audio_lora.py`](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_lora.py#L349-L400) | v1, through MOD-6 (Ref2VA transfer) | The published example is FL2VA; the Ref2VA route is unproven until MOD-6 records it. |
| [Kent `audio_cfg.py`](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_cfg.py#L113-L166) | MOD-9 counts its cost only | Live Audio-CFG is held as a post-v1 extension; it can change audio latents and multiply calls. |
| [Dials `dials/timecurve.py`](https://github.com/matlowai/ComfyUI-Dials/blob/a0a8a8f6ebe3f2b78904a6a106501f1bfdcb3a0c/dials/timecurve.py#L123-L207) | MOD-7, and the timing fixtures | The installed rack cannot yet represent a timed row; a refusal leaves live proof open. |
| [Agent `audio_reactive_colour.py`](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/astrid/packs/rendering/rendering/renderers/ffmpeg/audio_reactive_colour.py#L251-L275) | MOD-4 and MOD-8 | It proves decoded-pixel change, not detector accuracy or musical response. |
| [Teimlein `open_timeline/compose.py`](https://github.com/banodoco/teimlein/blob/69596fb7058cf59a10dd287aae5ac3275f00e556/open_timeline/compose.py#L43-L60) | MOD-4 time authority, MOD-8 editing | Local and composition time must stay separate; a rounded millisecond timestamp cannot be repaired by rational ticks. |
| RAMP and Context Smashing | MOD-4 and V1 fixtures | Generated-time beat bindings are refused with a named reason rather than approximated. |
