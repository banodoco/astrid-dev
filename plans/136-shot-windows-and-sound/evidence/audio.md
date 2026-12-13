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

This is a specification of vectors on the pinned bases. No installed run and
no decoded-sample run has been executed for it; SWN-5 to SWN-7 implement the
vectors and the installed, decoded run is TF-1 ([tasks](../tasks.md),
Installed sequence).

**Bases (confirmed 13 Dec 2026, [tasks](../tasks.md)):** Agent `f7efe996`,
App `bf30631f`, Runtime `6887d5ff`, Dev `main` at
`fb253c48f74f089072eb7ec29879d30fb56ff0c3` for this capture. A pin change
invalidates the dependent comparisons in SWN-5 to SWN-7 and requires a replay.
[126 RS1.3](../../126-timeline-statuses/tasks.md) has since merged upstream
(`be4ee4a9`), so the skipped child status described below holds on these
pinned bases only and may not reproduce on later ones.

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
is specified here, except where a vector names a rule RS1 may overturn.

1. **Linked clap (and dialogue) control.** Linked sound is the child audio of
   one occurrence. Its projected start is the occurrence start plus its
   source offset on the source clock; its projected end is clipped to the
   occurrence end. Trimming or moving the occurrence picture moves the
   linked clip identically. Proposed only, with no vector, and RS1 can
   overturn it: muting the occurrence picture also silences its linked sound. The occurrence's effective status and the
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
   own projected track instance. Proposed instance key: the occurrence plus
   the child track id, never the child track id alone. Proposed bus rule:
   the bus gain replaces the routed occurrences' own gains. Both are
   behaviour RS1 can still overturn, not decisions (Open spellings 3 and 5).

Per-instance mute and gain travel with the instance named above. In the base
fixture both instances share (mute false, gain 0.2), so there the tuple does
not identify the owner; only in the identity variant below does the (mute,
gain) tuple identify its owner occurrence, exactly as its tone does.

## Current behaviour on the pinned bases (the defect these vectors expose)

- Both projections retain the first matching audio track id when a parent
  already has that id: Agent
  [track merge](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/core/timeline/shot_composition_projection.py#L357-L384)
  and App
  [track merge](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/data/shotCompositionProjection.ts#L313-L337).
  On these bases the child definition, including its status, is skipped
  ([126 RS1.3](../../126-timeline-statuses/tasks.md), since merged upstream).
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
| Picture rate and audio rate | 24 fps; 48 kHz, decoded PCM per channel (one frame = 2,000 samples) |
| Tones | Tone A: 440 Hz sine; Tone B: 880 Hz sine; sample n of the child clip is 0.50 × gain × sin(2π·f·n/48000), with n counted from source sample 0 of the definition (source-locked phase), so peak after gain = 0.50 × gain |
| Shot definition | Café, revision 7, source frames [0,96), source in at frame 24 for both uses. Child track `audio` holds one linked clip over source [0,96): Tone A, settings (mute false, gain 0.2) |
| Occurrence u1 (first use) | Timeline [0,72), source [24,96) |
| Occurrence u2 (second use) | Timeline [72,144), source [24,96) |
| Timeline length | 144 frames = 6.0 s = 288,000 samples per channel |
| Free score | Top-level track `score`, timeline [0,144), stereo 16-bit PCM. Generator: `x[0] = 136`, `x[k+1] = (1664525*x[k] + 1013904223) mod 2**32`; sample k (channels interleaved L, R from timeline sample 0) is the signed integer `(x[k+1] >> 18) - 8192`. Non-periodic, so any slip shows |
| Linked audio in the base | Both uses project the same child clip: Tone A at peak 0.10 on two instances, u1 on [0,72) and u2 on [72,144). Window and instance key, not tone, tell them apart. Parent has no track `audio` |
| Identity variant (V1 to V3, V7, V8) | Same geometry, but u2 uses a second definition, Bar, revision 1, built like Café (source [0,96), in at 24) whose child track is also id `audio` and holds Tone B, settings (mute false, gain 1.0). u1 stays the Café use |
| Clap fixture (V5 only) | Timeline and definition Clap, revision 1, both at 30000/1001 fps with 48 kHz audio (one frame = 1,601.6 samples; 30 frames = 1.001 s = 48,048 samples), labelled source frames [0,300). Its child track `audio` holds one linked clip over source [0,300): silence except one full-scale sample at the first sample of source frame 150 (source sample 240,240); settings (mute false, gain 1.0). u1 timeline [0,120), source [60,180); u2 timeline [120,240), source [60,180). Score [0,240) = 384,384 samples per channel, same generator |

**Why a second definition.** One definition has one child `audio` content,
and both Café uses read the same source window, so they cannot carry
different tones or settings without a per-use audio override, which neither
the plan nor the pinned bases define (Open spelling 4). The identity vectors
therefore use two definitions with identically keyed child tracks, which is
exactly the collision the pinned-base merge mishandles. Occurrence-scoped
keying is still required inside one definition: V4 must clip u2's instance
and leave u1's whole.

**Where readback is taken.** Each projected instance, the bus and the score
are decoded as separate per-track outputs (stems) at fixed timeline times;
tone or silence, peak level and placement are read from the stem, and score
bit-identity is on the score stem. The final mix or export is read only where
a row says so (V4 gap, V8 output). Frequency identifies the instance in the
identity variant; a checker that cannot tell Tone A from Tone B there proves
nothing and fails the vector.

**One rule for every level check.** Decode each stem to 32-bit float per
channel (16-bit PCM value v reads as v/32768). A stated peak passes when the
maximum absolute sample over the stated interval is within ±0.001 of it, so
0.10 from 16-bit (about 0.09998) passes and 0.08 against 0.10 fails. Where a
tone is stated, every sample must also match 0.50 × gain × sin(2π·f·n/48000)
at its source sample n within ±0.001; that ties phase to the source, so V2's
reversed order and the V4 and V5 shifts read the same source samples at the
expected timeline times. Silence means every sample within ±0.001 of zero.
"Bit-identical" (score) and peak indices (clap) are exact, with no tolerance.

**One rule for the render length.** The render length is the end of the last
clip on any track, audio included; a score that runs past the picture renders
over black, as Remotion does (the Lead's
[ruling of 13 Dec 2026](https://github.com/banodoco/astrid-dev/issues/4341),
after the SWN-8 and SWN-9 reports). In V4 the picture content ends at frame
131 and the score runs to frame 144 at 24 fps, so the render is 144 frames,
black from frame 132, and [132,144) holds the score alone. SWN-8 confirms
this on the real Remotion render: the mix is 144 frames
([Remotion mix](remotion-mix.md)). The ffmpeg renderer is made to match by
card SWN-10 ([tasks](../tasks.md)); until then its file has 132 video frames
and 144 frames of audio (SWN-9 note).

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
| V1 forward identity | Identity variant. u1 then u2; no explicit bus. | [0,72): Tone A at peak 0.10 (gain 0.2) on the instance keyed by u1. [72,144): Tone B at peak 0.50 (gain 1.0) keyed by u2. Two instances despite one child track id. Score stem identical to base at every sample. |
| V2 reversed order | Identity variant. Reverse the occurrence ordinals only. Clip times, tones and settings stay with their occurrence. | Identical to V1 at every fixed time: [0,72) Tone A peak 0.10, [72,144) Tone B peak 0.50. Order carries no sound meaning. The pinned-base defect reads the first-seen settings for both halves and fails here. |
| V3 mute control | Identity variant, V2 order. Set Bar's child `audio` track (used only by u2) to (mute true, gain 1.0). | [0,72) unchanged: Tone A peak 0.10. [72,144): silence on the u2 instance, which is still present and keyed by u2. Unmuting restores Tone B at peak 0.50 with no other change. |
| V4 linked trim | Base. Shorten u2 only: [72,144) to [72,132), source [24,84). Gap [132,144), total still 144 frames. | u1 picture and its Tone A instance unchanged. The u2 instance holds Tone A at peak 0.10 on [72,132) and silence on [132,144): the linked control clips with the occurrence. In the final mix, [132,144) holds the score alone: each sample within ±0.001 of the score stem (the level rule, not bit-exact, since mixing may requantise). Shared source revision unchanged; first use still reads source [24,96). Score stem bit-identical at all 288,000 samples per channel. Frames 71, 72, 131, 132 read 95, 24, 83, black ([tasks](../tasks.md), Installed sequence). The expected render length is 144 frames (the render-length rule above). |
| V5 linked clap shift | Clap fixture. Raise u2's source in-point by +1.001 s = 30 frames: source [60,180) to [90,210), window [120,240) unchanged. u1 and the score are not addressed. | The u2 clap peak moves from timeline sample 336,336 (frame 210, picture label 150) to 288,288 (frame 180, still label 150): 30 frames = 48,048 samples earlier, following the picture frame it was recorded with. u1's clap stays at 144,144 (frame 90). Score stem identical at all 384,384 samples per channel. Any other u2 peak index fails: unmoved, one frame off (about 1,602 samples) or millisecond-rounded. |
| V6 free score invariant | Base. Step 1: the V4 trim. Step 2, from that state: move u2 12 frames later, timeline [72,132) to [84,144), source [24,84) unchanged; its Tone A instance moves with it and [72,84) is a gap. | After each step the decoded score stem equals the base score sample for sample over its full length. Length changes only if the timeline length itself changes, and then only by the addressed timeline edit. No occurrence edit resamples, re-gains or slips the score. |
| V7 explicit bus | Identity variant. Route both occurrences' linked audio explicitly to one parent bus `mix`, settings (mute false, gain 0.8). No other change. | Exactly one projected bus stem. Routed audio renders no per-occurrence stem; a client that still exposes one reads silence there (proposed with the bus rule, Open spelling 5). Under the proposed rule (bus gain replaces occurrence gain), [0,72) reads Tone A at peak 0.40 and [72,144) Tone B at peak 0.40. If RS1 makes the bus gain multiply instead, the expected peaks become 0.08 and 0.40 and this row is reissued; no other level passes. Then trim u2 as in V4: bus gain and [0,72) unchanged, Tone B 0.40 on [72,132), silence on [132,144). Muting the bus silences both tones; there is no second bus to leave audible. |
| V8 status and collision | Identity variant. (a) Set u2 occurrence status `draft`. (b) Separately, set Bar's child `audio` track status `guide` with occurrence status `output`. (c) Separately, give the parent a loose output track also id `audio` holding a loose clip on timeline [0,144): 220 Hz sine, peak 0.50, phase from the loose clip's own sample 0 (timeline sample 0), settings (mute false, gain 0.5). | In (a) and (b) Tone B is absent from the output projection and the output mix/export, and present in the authored (Everything) projection; Tone A and the score are unaffected ([126 RS1.3](../../126-timeline-statuses/tasks.md)). In (c) the child instances read exactly as V1 while the parent stem reads 220 Hz at peak 0.25 over [0,144): the collision merges nothing. |
| V9 exact time | Timeline at 24000/1001 fps with 48 kHz audio (one frame = 1001/24000 s = 2,002 samples), length [0,200) = 400,400 samples per channel, no score. Definition Tick, revision 1, same rate, labelled source frames [0,48); child track `audio` holds one linked clip over source [0,48): silence except one full-scale marker sample at source sample 0; settings (mute false, gain 1.0). One occurrence, timeline [0,48), source [0,48). Run A moves the occurrence one frame later 100 times, saving and reopening after each move; run B moves it once by 100 frames. Its linked clip moves with it (control 1), never alone. | Position is read as the index of the marker peak (maximum absolute sample, exact), not as a first non-silent sample, and every other sample is silence. Both runs put the occurrence at [100,148) and the marker at frame 100 = 100100/24000 s = 200,200 samples. The vector expects this exact value, not a rounding: one rounding to 4,171 ms (200,208 samples) fails, per-step rounding to 42 ms (4,200 ms, 201,600 samples) fails, and so does 200,199 or 200,201. Historical playback: the publication saved before run A, reopened after both runs, still reads the marker at sample 0. |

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
  offset and the parent lane name collision (V8c). The 126 draft and guide
  cases are V8a and V8b. Open for SWN-2a, not a vector here: the
  two-distinct-revisions case (base revision 7 against a changed source
  revision, moving linked sound of following uses only) needs its fixture
  defined before SWN-5 and SWN-6 pin it.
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
3. The projected instance key on each client. This capture proposes its
   meaning (occurrence plus child track id, or the one explicit bus id); RS1
   may overturn it, and SWN-2a gives the exact paths in the Agent and App
   projections.
4. A per-use audio override (tone, mute or gain differing between two uses
   of one definition). None is defined in the plan or on the pinned bases,
   so no vector relies on one; SWN-2a and RS1 decide whether it exists.
5. Whether a bus gain replaces or multiplies the routed occurrence gains.
   V7 expects replacement; RS1 may overturn it, and V7 is then reissued.

## Proof

- Not executed here: no installed or decoded-sample run backs these
  vectors yet. TF-1 is that run.
- `python3 scripts/astrid_dev.py check` — run in the SWN-2 worktree and
  passing before each commit of this file; the latest commit records it in
  a `Proof:` line. Hosted documentation-tests shards on the records PR for
  `task/136/SWN-2` are the proof venue; a local pass is not the proof.
- Readback: V1 against V2 (two distinct tones on identically keyed child
  tracks, reversed order at fixed times), V4 and V5 (linked trim and clap),
  V6 (free score), V7 (explicit bus). These are contract vectors for
  SWN-5 to SWN-7; SWN-2 itself changes no projection code.

