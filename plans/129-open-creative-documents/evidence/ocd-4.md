# OCD-4 — Define producer boundaries

12 Dec 2026 · [Plan 129 tasks](../tasks.md) · [Owner directions D5–D7](../inputs.md#owner-decisions) · [Design principles](../design-principles.md) · [Ownership](../end-state.md)

**Design evidence only.** The three traces below derive requests and expected checks by hand. No script, producer, resolver or renderer ran. Names and versions are examples for comparison. Grammar, adapter protocol and v0 support remain open.

## What the document can promise

In [OCD-1 at 998ad053](https://github.com/banodoco/astrid-dev/blob/998ad05377e778650aa7280d7d138937e5792264/plans/129-open-creative-documents/evidence/ocd-1.md), the preview retained a crossfade on `occurrence-2:clip-2`. Standalone composition 0.0.6 would find no next clip on `occurrence-2~picture`. Its conditional interval was [40,76) at 24 fps. The App pins 0.0.19. Those independent source samples establish neither installed parity nor a rendered blend. Require both transition inputs and their handles before promising a blend.

Keep [Café twice](../acceptance.md#café-twice) unchanged. Two distinct use IDs share definition revision 7 and a label. At unit speed, parent frame 131 maps to source 24 + (131 − 72) = 83 in the trimmed second use. Frame 132 is outside [72,132), so no picture request there. Black lasts to 144 while the score continues for 144 × 2,000 = 288,000 samples per channel. The first use, opaque optional field and shared source stay intact. The seven-second scripts below are separate fixtures.

## One declaration for every adapter

Ordinary rendered media needs only a typed reference and placement. For an executable contribution, keep the following facts available as data, inline or through a pinned static declaration. A simple file can use an adapter's documented defaults without a pack or sidecar.

| Fact | Proposed interpretation |
| --- | --- |
| Identity | Use ID within its composition, referenced definition ID and revision, contribution role, namespace, type and exact interface version. Keep implementation, input and output identities separate. A generated use needs no invented media ID. |
| Compatibility | Example envelope `org.example.timeline/producer@1`, types under `org.example.studio`, adapters under `org.example.adapter`. Version each independently. Require an explicitly supported version for every required feature, port schema and output profile. Never infer compatibility from a file suffix, shared name or newer version. |
| Implementation | Typed file or managed code reference, adapter and runtime requirements, entry (by convention `render`), implementation revision and transitive dependencies. Record deterministic replay assumptions, seed if used, history or reset point and supported access modes. |
| Controls | An explicit empty exposure list exposes nothing. Omission uses static public metadata if supplied, otherwise none. A name list allows those names but leaves type checks incomplete. Typed controls add units, range, nullability, default and whether curves are allowed. No reflected variables or executable expressions. |
| Bindings | Match unique names in any order. For each exposed name use the occurrence value, else the definition binding, else the versioned public default. Required values still absent fail. Preserve optional absence. Zero, false, null and empty lists are supplied values subject to validation. Reject conflicting declarations or incompatible implementation defaults. Pin effective values and any agreed implementation defaults for replay. |
| Ports | Declare name, media or data kind, cardinality, optionality, clock, source range and mapping. A source may bind resources. An effect also names upstream inputs, stage, interval and whether it acts per input or on their composite. A transition needs ordered sides, overlap and source handles. Reject cycles, undeclared reads and insufficient coverage. |
| Output | Declare required streams, profile, geometry, exact rate and extent, access by frame, bounded range or whole sequence, and optional preview policy. A seek, a cache hit and deterministic replay are independent capabilities. |

For example, a [Winter](../design-notes.md#timeline-notation-and-complexity) grade on the combined picture track across the cut at frame 192 receives that composite alone. Titles and global music bypass it. An optional Mink trajectory port could take canvas-normalized points (0,0) and (1,0) at local frames 0 and 48, linear between and held outside. At frame 24 the point is (½,0). A wave cue on [48,72) is inactive at 72. The producer owns pose and occlusion. The host never reapplies the trajectory as a placement transform.

## From inspection to output

1. **Read without execution.** Open, parse, inspect, search, format, edit and validate from declarations alone. No imports, probes, installs, network calls or automatic rendering. Report structural errors separately from binding errors and unavailable capabilities. Preserve unknown optional data on rewrite or refuse the edit. An unknown required feature permits inspection but blocks full validation and rendering.
2. **Plan a bounded request.** The common evaluator intersects the requested parent range with each use and maps to placement-local and producer source time, including trims, speed and explicit handles. Supply the use and definition basis, exact windows, effective controls, typed input windows, profile and required capabilities. The compositor owns placement, transforms, order, alpha, blending and mixing. An adapter draws only its assigned contribution.
3. **Admit separately.** Only an explicitly authorized host may resolve resources or invoke a supported adapter. Resolve relative paths from the declaring document or explicit base, dependencies from their declaring package. Reject escapes including symlinks. Check managed IDs through their resolver with no path fallback. Verify kinds, grants, immutable revisions and digests for code, dependencies and inputs. Supply only bounded handles. A reference grants no execution, filesystem or network rights. Denial causes no launch or writes.
4. **Check the response.** Require exact coverage, profile metadata, actual output digest and provenance linking the request to pinned inputs, implementation, adapter and runtime. Reject missing, extra, mistimed or malformed output without silent padding or truncation. Reuse verified materializations only for matching dependencies, controls, clocks, history, profile and coverage. A declared lower-quality proxy is labelled preview only. Flag stale copies and never count a proxy or skipped required contribution as a complete render.

## Three hand traces

Use half-open frame ranges at 24 fps, unit speed and square pixels. Subtract the use start to get local time, then add the source offset (zero unless specified). In the example namespace `org.example.timeline`, `rgb@1` is opaque 1920×1080 linear sRGB, `rgba@1` adds straight alpha, `pcm@1` is signed 16-bit stereo L/R at 48 kHz, and `av@1` pairs RGB and PCM with a common zero. Each frame spans exactly 2,000 samples per channel. Codec and transport are external. All three sources require their named adapter and output, assume deterministic replay from pinned inputs and use no randomness. Resource tokens stand for immutable fixture identities. No hashes were measured.

### A. Python overlay with no controls

Use `s1` places `swing` revision 1, type `org.example.studio/swing@1`, on foreground [24,192). It references `./elements/swing.py` revision 3 via `org.example.adapter/python@1`, conventional entry, frame access and `rgba@1`. The exposure list and input ports are empty.

192 − 24 = 168 frames = 7 seconds. Parent [191,192) requests source [167,168), empty custom arguments and no input handles. Expect one alpha-bearing frame above picture. Frame 192 makes no request. Adding `speed` as a custom control gives `UNKNOWN_BINDING` at `s1.speed`. RGB without an alpha channel gives `OUTPUT_PROFILE` even if its dimensions match.

### B. JavaScript with named media

Definition `reveal` revision 2, type `org.example.studio/reveal@1`, uses `./elements/reveal.js` revision 5, `org.example.adapter/js@1`, export `render`, range access and `rgb@1`. Require one still image each for `picture` and `mask`, held throughout. Constant `intensity` is a non-null unitless number in [0,1], default 3/5. The definition binds `picture` to `./media/portrait.png` → P7 and `mask` to `./media/matte.png` → M2. For this trace managed image ID `portrait_7` also resolves to P7.

| Use and parent span | Occurrence bindings | Parent query → source | Effective request |
| --- | --- | --- | --- |
| `r1` [0,168) | Omitted | [24,26) → [24,26) | P7, M2, 3/5, two opaque frames |
| `r2` [192,360) | `intensity=0`, `picture=portrait_7` (managed), `mask=matte_9` (managed image → M9) | [216,218) → [24,26) | P7, M9, 0, two opaque frames |

Changing only `r2.mask` to M2 changes that input and invalidates its previous output. Keep `r2.intensity=0`, both ranges, `r1` and revision 2 unchanged. Supplying null intensity yields `INVALID_VALUE`. Removing the definition mask leaves `r1.mask` missing (`REQUIRED_INPUT`). An audio ID there yields `INPUT_KIND`.

### C. Sequence-only world with synchronized sound

Use `w2` places `village` revision 4, type `org.example.studio/world@1`, on [192,384). Managed scene `village_6` revision 6 requires `org.example.adapter/world@1`, entry `render`, `av@1` and a whole sequence from reset at source frame 0 through exclusive end 288. Camera is a constant enum, default `street`, overridden here to `window`. World time starts at source frame 96.

Parent [215,217) maps to local [23,25), then world [119,121). Request the entire [0,288) with 576,000 samples per channel or reuse its verified materialization. Place world frames 119 and 120 at parent frames 215 and 216. Copy source samples [238000,242000) to parent samples [430000,434000). Both slices contain 4,000 samples per channel. Reject a direct seek with `UNSUPPORTED_SEEK` before invocation. If full evaluation and valid reuse are unavailable, report unsupported. A 287-frame result or one missing sample gives `OUTPUT_COVERAGE`.

## Questions for OCD-2a

Compare the same declarations across the sheet, OTIO conventions and editable text. Can each preserve an omitted default versus explicit zero, the two use IDs, unknown optional data and exact dependency pins through a local edit? Change one fact at a time. A required `reveal@2` with only `reveal@1` supported gives `UNSUPPORTED_VERSION` even with the same file. No JS adapter gives `ADAPTER_UNAVAILABLE`, an unpinned dependency at replay gives `MISSING_DIGEST`, and withheld execution permission gives `EXECUTION_DENIED`. None launches a producer. Each diagnostic should identify stage, use, field and expected versus actual value.

Prefer named bindings for this comparison. Positional shorthand would require a versioned order and duplicate checks. Record whether any representation needs it or loses a binding. Reconcile clock and resource choices with OCD-2 and OCD-3 before choosing syntax. [Plan 125](../../125-element-runtime-adapters/plan.md) and [Plan 128](../../128-pack-renderers-assembled/plan.md) supply prior art for cached windows and assembly. Their installed capabilities, real adapter compatibility, execution isolation and decoded outputs remain unverified here.
