# SWN-2 — Capture the two audio intentions

[Plan](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Lane brief](../../../releases/18/briefs/timeline-fit.md)

SWN-2 pins the sound behaviour that SWN-2a turns into a reversible request and that
RS1 reviews before SWN-5 (Agent projection), SWN-6 (App projection) and SWN-7
(managed-render fixture) implement it. This file specifies observable mix
behaviour and synthetic readback vectors only. It proposes no durable schema
spelling; where the authored graph does not yet say which intention applies,
the behaviour below requires showing the distinction and retaining the
original, never a silent reinterpretation ([inputs](../inputs.md), Approach;
D1 default: no implicit reinterpretation of older projects).

**Bases (confirmed 13 Dec 2026, [tasks](../tasks.md)):** Agent `f7efe996`,
App `bf30631f`, Runtime `6887d5ff`, Dev `main` at
`fb253c48f74f089072eb7ec29879d30fb56ff0c3` for this capture. A pin change
invalidates the dependent comparisons in SWN-5 to SWN-7 and requires a replay.

## Outcome in one paragraph

Place the same three-second shot twice. Cut half a second from the end of the
second use. Leave the first use, the shared source, the edit positions and the
music alone. A source change moves synchronized dialogue with the image.
Independent tracks keep their own mute and level. An explicit common mix stays
shared ([plan](../plan.md), Outcome and scope). The two intentions below are
the whole contract; every control in the focused proof maps to one of them.

| Intention | Sound class | Follows | Never follows |
| --- | --- | --- | --- |
| 1. Linked sound follows its occurrence | Child audio projected from an occurrence of a shot (synchronized dialogue, a linked clap) | That occurrence's window, source in-point and source clock | Another occurrence of the same shot definition; ordinal or list position |
| 2. Independent sound keeps its own place | Free score (top-level, timeline-anchored) and explicitly routed sound (shared bus) | Its own timeline placement, or its one explicit destination | Any occurrence window, trim, move or source shift |

## The controls, exactly

Three controls decide every case in the vectors. RS1 freezes the durable
spelling of the first and third (see Open spellings); the readback behaviour
is already fixed here.

1. **Linked clap (and dialogue) control.** Linked sound is the child audio of
   one occurrence. Its projected start is the occurrence start plus its
   source offset on the source clock; its projected end is clipped to the
   occurrence end. Muting, trimming or moving the occurrence picture moves
   the linked clip identically. The occurrence's effective status and the
   child track's status govern whether it renders in the output mix
   ([126 RS1.3](../../126-timeline-statuses/tasks.md): occurrence draft or
   guide, and a guide child audio track, must both remove the audio from
   export and the mix). Picture-only helpers that ignore the audio offset
   are the defect to remove, not a behaviour to preserve ([inputs](../inputs.md),
   Proof: separate audio ignored the picture offset in an App helper).
2. **Free score control.** The score is a top-level clip on the timeline
   clock. No occurrence edit reaches it: a placement trim, a placement move
   and a source shift each leave every score sample unchanged at its
   timeline index. Only an edit addressed to the score track itself changes
   it.
3. **Explicit bus control.** Sharing is explicit or it does not happen. When
   occurrences route to one named parent destination, there is one projected
   bus track: one mute, one gain, applied to every routed source, and
   trimming one occurrence never splits the bus or re-levels another
   occurrence. Without an explicit destination, each occurrence keeps its
   own projected track instance. The instance key is the occurrence plus the
   child track id, never the child track id alone.

Per-instance mute and gain travel with the instance named above. A projected
track's (mute, gain) tuple identifies its owner occurrence exactly as its
tone does in the vectors.

## Current behaviour on the pinned bases (the defect these vectors expose)

- Both projections retain the first matching audio track id when a parent
  already has that id: Agent
  [track merge](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L357-L384)
  and App
  [track merge](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/data/shotCompositionProjection.ts#L313-L337).
  The child definition, including its status, is skipped
  ([126 RS1.3](../../126-timeline-statuses/tasks.md)).
- Probe already recorded ([inputs](../inputs.md), Proof): swapping ordinals
  while retaining clip times changed the sole projected audio track between
  muted at 0.2 and audible at 1.0. That establishes projected settings only.
  The vectors below require real decoded readback: tone, mute, gain and
  placement at fixed times.
- Projection already clips playback to the occurrence window
  ([Agent projection](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L449-L468));
  what is missing is occurrence identity for identically keyed child tracks,
  the audio offset for linked sound, and the explicit-versus-local routing
  distinction. SWN-5 and SWN-6 own those fixes against these vectors.

## Shared fixture base (all vectors start here unless a row says otherwise)

The Café twice geometry ([acceptance](../../129-open-creative-documents/acceptance.md),
Café twice; [tasks](../tasks.md), Installed sequence) with deterministic
synthetic sound instead of programme audio. Half-open ranges throughout.

| Object | Value |
| --- | --- |
| Picture rate and audio rate | 24 fps; 48 kHz, decoded PCM per channel |
| Shot definition | Café, revision 7, source frames [0,96), source in at frame 24 for both uses |
| Occurrence u1 (first use) | Timeline [0,72), source [24,96) |
| Occurrence u2 (second use) | Timeline [72,144), source [24,96) |
| Timeline length | 144 frames = 6.0 s = 288,000 samples per channel |
| Free score | Top-level track `score`, timeline [0,144), one deterministic PCM pattern for the whole length |
| Child audio lane (identically keyed) | Child track id `audio` in both occurrences; parent has no track with this id in the base fixture |
| Tone A (u1 linked audio) | 440 Hz sine, peak 0.50 before gain; settings (mute false, gain 0.2) |
| Tone B (u2 linked audio) | 880 Hz sine, peak 0.50 before gain; settings (mute false, gain 1.0) |
| Linked clap (V5 only) | One-sample peak of full scale at the linked clip's first sample, otherwise silence on that lane |

Tone or silence, the (mute, gain) tuple and the clip placement are read back
from decoded output at fixed timeline times. Frequency identifies the
occurrence even where a checker compares levels only. A checker that cannot
distinguish Tone A from Tone B proves nothing and fails the vector.

## Vectors (normative readback)

Each row is one delta from the base fixture plus its required readback.
"Fixed times" means timeline positions do not move between the compared
runs; only the named delta changes. Any single mismatch fails the vector:
a swapped tone, a carried-over mute or gain, a clap offset other than the
stated frame count, one changed score sample, a split or merged bus, or
non-rendering audio present in the output mix. The review row R replays a
deliberately swapped ID and a shifted clap as negative controls; both must
fail ([tasks](../tasks.md), R).

| Vector | Delta from base | Required readback at fixed times |
| --- | --- | --- |
| V1 forward identity | None. u1 then u2; no explicit bus. | [0,72): Tone A at gain 0.2 on its own projected instance keyed by u1. [72,144): Tone B at gain 1.0 keyed by u2. Two instances despite one child track id. Score identical to base at every sample. |
| V2 reversed order | Reverse the occurrence ordinals only. Clip times, tones and settings stay with their occurrence. | Identical to V1 at every fixed time: [0,72) Tone A gain 0.2, [72,144) Tone B gain 1.0. Order carries no sound meaning. The pinned-base defect reads the first-seen settings for both halves and fails here. |
| V3 mute control | Set u2 settings to (mute true, gain 1.0); keep V2 order. | [0,72) unchanged: Tone A audible at gain 0.2. [72,144): silence on the u2 instance (muted Tone B), instance still present and keyed by u2. Unmuting restores Tone B at gain 1.0 with no other change. |
| V4 linked trim | Shorten u2 only: [72,144) to [72,132), source [24,84). Gap [132,144), total still 144 frames. | u1 picture and Tone A unchanged. u2 Tone B present on [72,132) and absent (silence) on [132,144): the linked control clips with the occurrence. Shared source revision unchanged; first use still reads source [24,96). Free score bit-identical at all 288,000 samples per channel. Frames 71, 72, 131, 132 read 95, 24, 83, black ([tasks](../tasks.md), Installed sequence). |
| V5 linked clap shift | Separate fixture at 30000/1001 fps. Shift one occurrence's source in-point by +1.001 s with its picture; the free score is not addressed. | 1.001 s at 30000/1001 fps is exactly 30 frames. The linked clap peak moves by exactly +30 frames (decoded peak index advances by the samples in 30 frames at the fixture rate, with no millisecond rounding). Every score sample keeps its timeline index and value. A clap that stays, or moves by 29 or 31 frames, fails. |
| V6 free score invariant | Apply the V4 trim and, separately, a linked-picture move to the base fixture in turn. | After each step the decoded score equals the base score sample for sample over its full length. Length changes only if the timeline length itself changes, and then only by the addressed timeline edit. No occurrence edit resamples, re-gains or slips the score. |
| V7 explicit bus | Route both occurrences' linked audio explicitly to one parent bus `mix`, settings (mute false, gain 0.8). No other change. | Exactly one projected bus track. Tone A on [0,72) and Tone B on [72,144) are heard through it at bus gain 0.8 (occurrence gains no longer apply separately). Then trim u2 as in V4: the bus track, its gain and u1's level are unchanged; only [132,144) goes silent on the bus. Muting the bus silences both tones; there is no second bus to leave audible. |
| V8 status and collision | (a) Set u2 occurrence status `draft`. (b) Separately, set u2's child `audio` track status `guide` with occurrence status `output`. (c) Separately, give the parent a loose output track also id `audio` with a loose clip at gain 0.5. | In (a) and (b) Tone B is absent from the output projection and the output mix/export, and present in the authored (Everything) projection; Tone A and the score are unaffected ([126 RS1.3](../../126-timeline-statuses/tasks.md)). In (c) the child definition survives for projected child clips (V1 readback unchanged) while the loose parent clip keeps gain 0.5 on the parent instance: the collision merges nothing. |
| V9 exact time | At 24000/1001 fps, move one linked clip by 100 single-frame steps, save and reopen; compare with one absolute 100-frame move. | Both readbacks place the linked boundary at the same exact frame: 100 frames = 100100/24000 s. No accumulated millisecond rounding (4171 ms) and no one-sample drift after decode. Historical playback of an earlier publication keeps its original placement. |

## Reading the vectors downstream

- **SWN-2a** maps each control to the reversible request: which occurrence,
  which window, which destination. V7 is the only vector that may name a
  shared destination; V1 to V6 and V8 to V9 must remain occurrence-local or
  free exactly as stated. If a control cannot be represented without a
  schema change, SWN-2a holds that part and names the affected repositories
  ([plan](../plan.md), Sequence and readiness).
- **RS1** checks that exact time, sharing and the inverse live where this
  capture puts them: offset and clipping in the linked control (V4, V5, V9),
  identity in the occurrence key (V1 to V3), non-interference in the free
  score (V6) and explicit-only sharing in the bus (V7).
- **SWN-5 and SWN-6** pin these vectors in the Agent and App projection
  tests, including order reversal, explicit shared routing, mute, gain,
  offset, the parent lane name collision (V8c) and two distinct revisions
  (base revision 7 against a changed source revision, which must move linked
  sound of following uses only). The 126 draft and guide cases are V8a and
  V8b.
- **SWN-7 and TF-1** replay V4 with decoded picture and score on the fixed
  Café twice request and V5 as the separate 30-frame fixture
  ([tasks](../tasks.md), Installed sequence). [Plan 130](../../130-adopt-open-timeline-format/integration.md)
  consumes the same readbacks as its two-tones, linked-clap and
  independent-score comparison; [authoring](../../130-adopt-open-timeline-format/authoring.md)
  supplies the 100-step exact-time rule used in V9.

## Open spellings (for SWN-2a and RS1, not decided here)

1. The durable marker that makes child audio linked rather than free, if the
   current structure does not already imply it. Until RS1 freezes it, an
   ambiguous graph shows the distinction and retains the original.
2. The durable spelling of an explicit bus destination. Absence of the
   spelling means occurrence-local instances (V1); presence means one shared
   instance (V7). No inference from track-id equality: V1's identically
   keyed lanes stay separate precisely because no destination is named.
3. The projected instance key on each client. This capture fixes its
   meaning (occurrence plus child track id, or the one explicit bus id);
   SWN-2a gives the exact paths in the Agent and App projections.

## Proof

- `python3 scripts/astrid_dev.py check` — run in this workspace before and
  after this capture; see the commit `Proof:` trailer for the recorded
  selector. Hosted documentation-tests shards on the records PR for
  `task/136/SWN-2` are the proof venue; a local pass is not the proof.
- Readback: V1 against V2 (two distinct tones on identically keyed child
  tracks, reversed order at fixed times), V4 and V5 (linked trim and clap),
  V6 (free score), V7 (explicit bus). These are contract vectors for
  SWN-5 to SWN-7; SWN-2 itself changes no projection code.

