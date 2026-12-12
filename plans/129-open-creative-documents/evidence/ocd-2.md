# OCD-2 — Expected edits before choosing a grammar

12 Dec 2026 · [Plan 129 tasks](../tasks.md) · [Acceptance cases](../acceptance.md#café-twice) · [Accepted OCD-1 trace](https://github.com/banodoco/astrid-dev/blob/998ad05377e778650aa7280d7d138937e5792264/plans/129-open-creative-documents/evidence/ocd-1.md)

These are hand-derived comparison cases. Names, revision symbols and failure codes are provisional. Only the film preview is an observation, taken from OCD-1. No implementation, asset generation, producer execution, decoded output or installed product parity is claimed.

## What to compare

For each edit, inspect a fresh basis, preview against that basis and compare with a separate hand-edited copy after reopening. Expect the same scoped IDs, dependencies, effective values, time maps and normalized difference. A successful preview returns a candidate and its impact. It leaves the input untouched and issues no receipt. [Runtime owns authoritative product commits](../end-state.md#target-architecture).

| Question | Identity to retain |
| --- | --- |
| What supplies the content? | A stable source ID for a reusable definition, module or media family. A display name can repeat. |
| Where is it placed? | A use ID within its parent, qualified through every enclosing use. Its trim, overrides and status travel with it through a move or reorder. |
| Which state? | An immutable revision of the definition and a separate document basis. A working reference can follow a default or pin a revision. |
| What did it resolve to? | The selected immutable asset or code and input versions with content digests. A locator or alias alone cannot establish equality. |
| What came out? | A requested range and profile, resolved dependencies, effective parameters and actual frame/audio artifact identity if rendered. A procedural use needs no invented media ID. |

Check basis and reads, including the resolved dependencies being edited, before applying the whole batch. Failure identifies the stage, code, offending path and conflicting values or choices. A refused batch yields no partial change. A blocked render yields no complete output claim.

Use the [Plan 126 status predicate](../../126-timeline-statuses/plan.md#outcome-and-scope) for these comparisons. Take the first explicit status on clip, track, shot, then default to `output`. Keep everything inspectable. Only rendering items contribute pixels, mix or inferred export length. Changing a pin or previewing an edit does not promote a draft.

## Café twice

Basis `C0` spans [0,144) at 24 fps. Both picture uses are named Café and follow definition `cafe` at revision 7. Its one plate starts at local zero. Immutable plate A has 96 frames labelled 0 through 95, each with a distinct nonblack solid RGB value (label + 1, 0, 0). Both uses enter at frame 24 at 1×. Keep note “two visits” and optional opaque field `vendor.extra` with value `{"k":[0,false,"é"]}` on the second use. Score S is unity-gain stereo signed 16-bit PCM at 48 kHz. For sample index n from zero use left = (n mod 257) − 128 and right = −left. All three uses resolve to `output`.

**Edit.** On `C0/picture/u2` expect end 144, set end 132 and leave a black gap. Expect accepted preview. Only u2's duration changes from 72 to 60 and its uncovered tail becomes a gap. No ripple, hold-last, source change or new definition revision. Keep both IDs, starts, offsets, statuses, note, opaque value, music and film end.

| Use | Film before → after | Source before → after |
| --- | --- | --- |
| picture/u1 | [0,72) → [0,72) | A [24,96) → [24,96) |
| picture/u2 | [72,144) → [72,132) | A [24,96) → [24,84) |
| Empty picture | none → [132,144) | no source, opaque black |
| music/score | [0,144) → [0,144) | S [0,288000) per channel both times |

| Film frame | Hand calculation after edit | Before | After |
| --- | --- | --- | --- |
| 71 | u1, 24 + (71 − 0) | 95 | 95 |
| 72 | u1 ended, u2 starts, 24 + (72 − 72) | 24 | 24 |
| 131 | u2, 24 + (131 − 72) | 83 | 83 |
| 132 | Exclusive end of u2, no picture below | 84 | black |

Require exact decoded agreement before/after on [0,132), then 12 black frames. Each frame covers 48000 / 24 = 2000 samples per channel. Compare all 144 × 2000 samples unchanged, including [264000,288000) under black. A selected render [70,134) must equal that slice of the full result, including samples [140000,268000). Plant expected label 84 at 132 to get `FRAME_MISMATCH`. Trimming u1 instead must fail the diff at u1 and show black at 71.

**Shared edit on fresh C0.** Replace A with equally long B (label encoded in green instead of red) in a new `cafe` revision 8 and advance the working default. Both followers now use B with identical ranges. Repeat with u1 pinned to 7 first. Only u2 switches to B. Reopen the original frozen publication with 7, A and S even when 8 is current. An unavailable historical pin yields `MISSING_PIN`.

**Disagreement.** Distinct use trims or explicit pins to 7 and 8 are valid. If two expanded copies both claim `cafe@7` but one defines A and one B, refuse reconciliation with `DEFINITION_CONFLICT`. Report both use paths and differing source values. Require an explicit shared revision, a separate definition or a supported local override before retrying. Never select a winner by order.

| Independent mutation of C0 | Expected refusal |
| --- | --- |
| Select “Café” alone | `AMBIGUOUS_TARGET` with u1 and u2 and their ranges |
| Another edit moved u2's end to 138 | `STALE_BASIS`, preserve 138 |
| Valid u2 trim followed by setting u1 end to 0 | `INVALID_RANGE` on operation 2, u2 still ends at 144 |
| Duplicate u2 in the same parent, or reference cafe from itself | `DUPLICATE_ID` or `REFERENCE_CYCLE` with offending path |
| Lose the optional value on rewrite | `PRESERVATION_REQUIRED` before rewriting |
| Remove plate A, or require an unknown picture effect | `MISSING_MEDIA` at resolution or `UNSUPPORTED_EFFECT` at capability check. Preserve the declaration. |

## Clocks and conversion probes

Use zero-based, half-open intervals. Keep exact rational seconds and rates through the edit. In seconds, child time = in-point + (parent time − placement start) × speed. Compose mappings before rounding, intersect with ancestor windows and check source coverage. For these probes choose nearest absolute boundary with ties toward later time for both frames and PCM samples. Round each shared endpoint once. For numbered media take the floor of the mapped source frame at each active output frame start, anchored to the quantized placement start for an off-grid placement. Flag any collapse to zero frames as `EMPTY_PROJECTION`.

| Probe | Proposed portable result | Legacy comparison or counterexample |
| --- | --- | --- |
| Start at zero, add one frame 100 times at 24 fps | Same as one 100-frame move, 25/6 s = 200000 samples | Rounding each move to milliseconds gives 100 × 42 = 4200 ms, versus 4167 ms once. At 24 fps these project to 101 versus 100. |
| Start 21 ms, hold 1021 ms at 24 | Start 0.504 → 1, end 25.008 → 25, interval [1,25) | OCD-1 standalone sequence rule gives 1 + round(24.504) = 26 exclusive. |
| Start 0.019999999999999997 s at 25 | Exact product 0.499999999999999925 → 0. At 0.02 s exactly, 0.5 → 1. At 0.06 s, 1.5 → 2. | Binary64 product just below 0.5 rounds to 0 with JS Math.round. Adding 0.5 before flooring can round the sum to 1. A positive tiny hold in the standalone path gets at least one frame. |
| 24000/1001 fps, 48 kHz | Frame n begins at 2002n samples. [1,3) maps to [2002,6006). At 30 fps it maps to [1600,4800). | Substituting 24 fps loses two samples per frame. No legacy fractional-rate support assumed. |
| Audio split at 1/96000 s | Half a sample rounds to boundary 1. Adjacent parts of [0,2) samples are [0,1) and [1,2). | Do not round both durations independently. |
| Source [0,96) at 2×, same rates | Output [0,48) reads 0,2,…,94. Trim source to [24,84) for [0,30) reading 24,26,…,82. | A 96-frame hold divided by 2 also gives 48 in the standalone rule. Reject speed ≤ 0, negative hold or reversed trims as `INVALID_TIME` before division. OCD-1 records differing Python rejection and TS handling. |
| Picture ends 48, output audio ends 50, draft ends 60 at 24 | Inferred output ends 50. Add a declared 2-frame render tail for end 52, black [48,52), silence [100000,104000) samples. Authored draft still ends 60. | Counting all authored ends would give 60 before the tail. Keep authored, output and padded lengths separate. |

## Legacy three-shot film

Use the OCD-1 Runtime `tests/fixtures/precut-v31.tar.gz` (SHA-256 `e304773208ff96cea0dca545c69cfa3fcb7ef605c01c306017ed8bcfc654a6b5`), timeline `film`, basis `film-parent-v1`, original publication `txn-55c0651b2cd64255ae06e73f9708220a`. Follow `occurrence-2` → `shot-2` at `film-shot-revision-2` → `film-internal-2` → `clip-2` → `picture-2`. The projected asset key `occurrence-2:picture-2` does not establish a resolved byte digest.

**Measured in OCD-1.** Guarded `clip.set` on `occurrence:occurrence-2/clip:clip-2`, hold 1.8 → 1.5 s. Reads include original hold, placement start 1650 ms, duration 1800 ms and 24 fps. Provider status `preview`, `would_status` `accepted`, receipt `None`, original head unchanged. No same-track successor exists for the projected clip in the traced standalone path.

**Expected difference.** Permit only the shorter hold and resulting candidate revision references. Preserve all three placements and order, the other shots, offset zero, speed 1, 0.2 s crossfade field and parent music.

| Object | Exact seconds before → after | 24 fps expectation |
| --- | --- | --- |
| occurrence-2 | [1.65,3.45) unchanged | [40,83) |
| clip-2 | Local [0,1.8) → [0,1.5), film [1.65,3.45) → [1.65,3.15) | Start 39.6 → 40. Standalone v0.0.6 durations 43.2 → 43 and 36 give [40,83) → [40,76). Absolute ends 82.8 and 75.6 agree here. |
| music-bed | [0,5.5), volume 0.65, fade-in [0,0.25) unchanged | [0,132), fade [0,6) |

For comparison assume output picture and music absent any explicit status. No status changes. Frames [76,83) lose **this clip's** contribution. Other layer coverage, outer shot bounds and actual status tags are unmeasured. Moving 1.65 → 1.75 s instead produced “moved interval crosses the next occurrence” before command creation. Map to `OCCURRENCE_CROSSING` for comparison. A stale hold guard gives `STALE_BASIS`. Refuse a translation requiring a paired blend without a partner as `MISSING_TRANSITION_INPUT`. No claim about App 0.0.19 or rendered film length follows from the v0.0.6 source.

## Winter, a synthetic composition

Use a bounded variation of [Winter](../design-notes.md#timeline-notation-and-complexity) and the [producer cases](../standard-and-tooling.md#five-illustrative-uses-of-the-same-element-contract). Basis W0, 1920×1080, 24 fps, 48 kHz, [0,720). Use 1×, revision 1 for each named source, and immutable synthetic inputs identified below. A numbered plate uses its source index as its label. Compare contributor order, time requests and coverage exactly.

| Picture use | Nominal film → local | Requested source with handles |
| --- | --- | --- |
| arrival / street | [0,192) → [0,192) | street [0,210), including 18 outgoing frames |
| interior / room | [192,480) → [0,288) | room [0,306), first 18 frames are preroll, local zero reads 18 |
| departure / bus | [480,720) → [0,240) | bus [0,240) |

Crossfade the isolated street and room over [174,210). At frame f read street f and room f − 174, incoming weight (f − 174) / 35. Thus 173 is street alone, 174 starts at street 174, 209 ends at room 35, 210 reads room 36. At 479 read room 305, at 480 bus 0 and at 719 bus 239. Grade the combined picture once at 80% saturation over [96,360), with a continuous film clock. Composite foreground snow [0,720) then title “Winter” [48,192) above the grade. Neither receives it.

- **Room, bottom to top.** Opaque JS world `./world.js` with camera window and world time [96,402) for room source [0,306). Overlay a numbered window plate on local [0,96) fading linearly from full at 48 to zero at 96, then a glass layer on local [0,288) at 25% opacity through a mask, then Mink. The mask supplies no visible layer. Use premultiplied source-over. At film 264, local 72 reads room 90 and world 186 under a half-opacity plate.
- **Foreground.** A zero-control Python snow sequence `./snow.py` supplies transparent RGBA [0,168). Repeat with fresh local zero at 168, 336 and 504, then use its first 48 frames at 672. A seek to 264 needs local frame 96 of the second sequence via bounded replay or a pinned cache.
- **Mink.** Room local [24,240) gives film [216,432). JS `./mink.js` has required image slot sprite (`./mink.png` or managed `media_103` resolving to identical content), size default 25%, local override 30%. Move internally along a linear canvas path from (10%,80%) at Mink 0 to (90%,80%) at 216. At film 324 Mink 108 is halfway. No second host motion.
- **Sound and status.** Extend the Café score formula over [0,1440000) samples per channel. Mix a bell (add 1000 to each channel for 4800 samples) at room local 6.2 s, film 14.2 s, samples [681600,686400). A guide track above picture [192,480) and a draft voice clip on an output track [480,744) remain inspectable. Neither enters output or extends it. All other contributors default to output.

**Edit.** Preview only the wave cue on W0/interior/Mink, local [48,72) → [60,84), film [264,288) → [276,300). Expect accepted preview with just this use's cue override changed. At 264 the wave disappears, at 288 it is now active. Keep source revisions, trajectory, size, layers, camera, timing, statuses and mix. Compare cue requests independently of the producer's interpretation.

**Failure probes.** Withhold the required world adapter. Structure and inspection still succeed, complete rendering is unsupported (`UNSUPPORTED_PRODUCER`). Missing handles give `INSUFFICIENT_HANDLES`, an undeclared sprite alias gives `UNDECLARED_INPUT`, direct random access to snow without replay gives `SEQUENCE_REQUIRED`, and denied invocation gives `EXECUTION_DENIED`. No implicit execution, installation, substitution or omission during reading, formatting, inspection or validation.

## Choices for OCD-2a

Compare the same inputs under all three representations. Record where exact endpoint rounding versus legacy separate rounding needs a convention, how gaps and conflicting expanded definitions survive reopening, and whether overrides preserve the shared source. Reconcile pin scope with OCD-3 and the Winter request and refusal names with OCD-4. Treat missing film evidence and unrun render checks as open. These cases select no grammar, implementation or adapter.
