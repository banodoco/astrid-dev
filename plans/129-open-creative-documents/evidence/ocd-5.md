# OCD-5 — What a fresh reader could change in Café twice

12 December 2026 · [Plan 129 tasks](../tasks.md) · [Acceptance cases](../acceptance.md#café-twice) · [Pinned design evidence](https://github.com/banodoco/astrid-dev/tree/4ef37e8ee0d2bad663fb3b7c228c5a5791fd507c/plans/129-open-creative-documents/evidence)

**Finding for RS1.** The second-use trim survived an OTIO round trip. The sheet refused it. I could show B in both OTIO clips and in the sketch, but had to decide which references to update myself. Neither example tells me whether a use displaying revision 7 follows the default or is pinned. My blanket replacement would overwrite a pinned use. Keep the choice to follow or pin explicit and separate from the resolved revision. Return the IDs affected by every preview. Even a successful six-second range report hid a deliberately wrong edit below.

## First attempts

I was the fresh reader, one Codex Astra worker. I verified clean HEAD and origin/main at `1d7f050a74c89acf82e09983f3d6a797001e46b9`. For the trials I had only the instructions and [OCD-2a](https://github.com/banodoco/astrid-dev/blob/4ef37e8ee0d2bad663fb3b7c228c5a5791fd507c/plans/129-open-creative-documents/evidence/ocd-2a.md), including its worked answers and known failures. I recorded targets, errors, stdout and copies before opening OCD-1 through OCD-4 at that revision. This tests whether a reader can follow the examples. It is one guided attempt per cell, with the documented hold fallback, no independent speed or success-rate comparison.

I started each edit from the original C0, first shortening only the second Café by 12 frames, then separately switching both followers from A to equally long B. I took B to be revision 8 with the same 96 available frames. All times below use half-open intervals. Counts are UTF-8 bytes including line endings. Counts separated by + are successive stdout captures. The sheet preview excerpt truncates the command at 300 characters by design.

| Surface and initial output | Local edit, steps and observed change | Shared edit, steps and observed change |
| --- | --- | --- |
| Astrid SDK, build 772 | Select `occurrence:occ-2/clip:cafe-plate` by ref on full sheet. Change trim end 4.0 → 3.5. Preview refused, **no changed IDs**. Retry from original with hold 3.0 → 2.5. Reopen showed only that clip's hold changed, wrong source end and slot retained. Preview including two controls + reopen 794 + 1,417. | No shared row. Replace both `plate-a` media cells with `plate-b` and preview once. Refused at occ-1, **no changed IDs**, 124. No B registered or resolved. |
| OTIO 0.18.1, build 196 | Find `u2` by metadata ID, change duration 72 → 60, append 12-frame Gap, write and reopen. Changed `u2` and added unnamed gap only, 279 + 705. Native geometry, ID convention. | Check both picture clips are `cafe@7`. Set URL and revision on **each** of `u1,u2`, write and reopen, 0 + 590. Four changed fields, no independent default. Convention only. |
| Text, displayed 376 | Find `use u2`, edit two ends and insert the gap line. Only `u2` and gap differ. Diff 268. | Edit `cafe` revision and filename, then both `u1,u2` references. Diff 482. No validator or propagation. |

No unintentional wrong-ID edit or unrelated mutation observed in those copies. One accepted but inadequate hold workaround, two refused sheet edits, zero retries on OTIO or text. I never selected by label. I corrected an undefined scratch variable before the shared previews ran. No token counter, exact model build, reader time to verified preview or randomized repeats were available. The process timings below are separate replays.

### Before and after documents

These are the actual hand-directed text copies. The header records the input basis throughout. The arrows in the log describe the differences, with no basis advancement or publication. The files use LF including the last line.

**Before, 376 bytes**

```text
timeline cafe-twice basis=C0 fps=24 audio=48000Hz
definition cafe rev=7 plate=media/cafe-plate.rev7.mov frames=96
use u1 name="Café" def=cafe@7 at=[0,72) source=[24,96)
use u2 name="Café" def=cafe@7 at=[72,144) source=[24,96) note="two visits" vendor.extra={"k":[0,false,"é"]}
track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

**Local, 407 bytes**

```text
timeline cafe-twice basis=C0 fps=24 audio=48000Hz
definition cafe rev=7 plate=media/cafe-plate.rev7.mov frames=96
use u1 name="Café" def=cafe@7 at=[0,72) source=[24,96)
use u2 name="Café" def=cafe@7 at=[72,132) source=[24,84) note="two visits" vendor.extra={"k":[0,false,"é"]}
gap picture at=[132,144) black
track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

**Shared, 376 bytes**

```text
timeline cafe-twice basis=C0 fps=24 audio=48000Hz
definition cafe rev=8 plate=media/cafe-plate.rev8.mov frames=96
use u1 name="Café" def=cafe@8 at=[0,72) source=[24,96)
use u2 name="Café" def=cafe@8 at=[72,144) source=[24,96) note="two visits" vendor.extra={"k":[0,false,"é"]}
track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

### Reproduce the machine documents and read the failures

Use the pinned OCD-2a Python blocks with every scratch path replaced by one fresh temporary directory, including the paths in the blocks themselves. Set `PYTHONDONTWRITEBYTECODE=1`. Run the Agent blocks in separate processes from Agent with `PYTHONPATH=.:../astrid-runtime:../astrid-runtime/tests .venv/bin/python` and absolute scratch script paths. Run OTIO blocks with `PYTHONPATH=/workspace/scratch/otio python3.12`. Run build, preview and reopen for Astrid, before, after and reopen for OTIO. Compare text via `diff -U0 before trim | tail -n +3` and likewise for shared. The steps above were literal line substitutions with sed. No parser ran on the sketch.

- For the sheet shared trial use the preview block through the definition of `try_preview`, then only `try_preview('shared', full.replace('  plate-a  ', '  plate-b  '))`. This probes the cell grammar. It says nothing about accepting a separately verified media input.
- For OTIO shared use the after block through `video = tl.tracks[0]`. For each item in that track check `metadata["astrid_ocd2a"]` for definition `cafe`, revision 7, assign `item.media_reference.target_url = "media/cafe-plate.rev8.mov"` and `item.metadata["astrid_ocd2a"]["definition_revision"] = 8`. Write with the same adapter to `cafe-shared.otio` and run the reopen block on it.

Observed errors in order of the two intended sheet edits were

```text
CommandError : 'occurrence:occ-2/clip:cafe-plate' does not match '^(?!.*::)parent/clip:[^/]+$'
SheetError : unsupported row edit at occurrence:occ-1/clip:cafe-plate; keep cells and use explicit key=clear
```

Omitting tracks and removing the second binding separately gave `SheetError` for read-only structure and missing or duplicate binding. The full sheet was 562 bytes. Its only successful row delta was `trim=1.0..4.0 hold=3.0` → `trim=1.0..4.0 hold=2.5`. The placement still spans 3000–6000 ms with no explicit gap. Mapping still shows both occurrences at `cafe-rev7`, internal `cafe-internal-7`. The 9,989-byte before and hold bundles differ only at `shots[placements[1].shot_id].internal_timeline.clips[0].hold`. Score and hidden placement data survived. The full guarded `plan.commands` array took 9,450 bytes versus 7,467 for either bundle with compact `json.dumps(..., ensure_ascii=False, separators=(",", ":"))`.

| Document | Bytes | SHA-256 as written |
| --- | ---: | --- |
| bundle-before.json | 9989 | `739c800514dba5a61aa643c842e32cabb2326d3baff5beb0b35841ea7217e0b8` |
| bundle-after-hold.json | 9989 | `da9be49963e70d4caf35e7945bd1e2bb7783bd78b9ef5b3762243ef3c7081cb7` |
| cafe-before.otio | 8801 | `6b72b5c7edbbf669d8f7e91ff9230bcc15128f7c2127cfe89134ab67d2803479` |
| cafe-after.otio | 9714 | `802f9ff922fbca940a8516d8b7f4ed085fa368e31cf23745eae1625124d42c76` |
| cafe-shared.otio | 8801 | `b084d9364cac5d66f356e63e6d70147b651ba109e2b4aecce5f1a51f8012bce6` |

## Checks after opening the design inputs

I compared full JSON values with jq 1.7 and checked the diffs. Removing the final Gap (12 at 24) from the OTIO trim gave the original with only the second video child’s source duration set to 60. The shared copy equalled the original with just the two URLs and two revision values changed. Both agree with the text on effective ranges, score and second-use note and opaque data. Neither proves that the shared edit created a revision while preserving the old one.

- **Wrong target planted separately.** Change only the lookup in the OTIO after block to `u1`. It still printed “u2” and 144 frames (279 bytes). Reopen (705) showed u1 [0,60), u2 [60,132), gap [132,144). The full comparison above returned false on this copy and true on the intended one. Frame 71 would now read 35 from u2. OCD-2's black at 71 for a wrong trim assumes a non-rippling gap after u1. Appending the gap at the end instead shifts u2. Check both IDs and starts.
- **Shared identity.** Repeating the shared trial while skipping u1 manually gave u1 A@7 and u2 B@8 (590 bytes on reopen). This simulated a pin by exclusion. OCD-2a's `otio_fail.py` (502 bytes) also reloaded two *different* URLs both claiming revision 7, accepted duplicate u2 IDs, allowed duration 200 from source 24 and reopened distinct reference objects. No choice between a pin and a follower can safely be inferred from equal URLs.
- **Capacity.** Set both B references' available range to [0,84) instead. The CLI below printed `SOURCE MEDIA OUT OF BOUNDS` twice (320 bytes), exit **0**. The document still stored both [24,96) requests. Demand `RANGE_EXCEEDS_MEMBER` before accepting either change.

### Unsupported product commands and limits

At the [Agent pin](https://github.com/banodoco/astrid-agent/tree/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/sdk/timeline), distinguish observed refusals above from a source inventory of `commands.py` and its handlers.

- `clip.trim` v1 requires a literal parent clip in `_trim_commands.py`. The sheet cannot express this occurrence trim plus explicit black gap. `clip.set` hold is a different operation.
- A name-only rewrite, unbound row, inserted gap row or partial-sheet patch has no supported route in this sheet. An insert was not attempted.
- No dedicated command in the sampled registry advances a definition default with impact on precisely its followers, pins one existing follower against that advance or restores the historical dependency closure as a portable document. `occurrence.swap-media` takes a raw child and verified inputs, `clip.swap-media` a parent clip, `shot.set` occurrence-owned settings, and `occurrence.place-shared` places a use. None of these names establishes propagation. No claim about composing other commands, `doc.patch`, installed support or authoritative commit behavior.
- Keep admission, managed media import, permissions, publication, receipts, history and undo in their product hosts. Portable previews issue no receipt.

## Timing replay and proposed decisions

Use the OCD-1 [Agent mirror](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/core/timeline/duration.py), [standalone TS 0.0.6](https://github.com/banodoco/timeline-composition/blob/67b8aa3d0d6831d3e3504a340ff583c3da253707/typescript/src/lib/duration.ts) and [App move helper](https://github.com/banodoco/astrid-app/blob/ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7/vendor/timeline-ops/typescript/src/ops.ts). I verified these HEADs and Runtime `958814ba037c217d4b8435e45a26f330b316a4b5` separately. I ran the source functions directly, with Node 24.22.3 loading the TS files as modules, and Python 3.12.14 on the assembled sibling paths. App consumes composition 0.0.19. These probes do not establish an installed combination.

For a clip c in seconds at rate r call Python `clip_start_frame(c,r)`, `clip_end_frame(c,r)` and TS `secondsToFrames(c.at,r)`, adding `getClipDurationInFrames(c,r)` to the latter for the end. Default test start zero and rate 24. The portable column is arithmetic, checked with Python fractions, floor and integer ranges. It specifies expected values for review. No proposed engine ran.

| Probe | Observed source results | Proposed portable result |
| --- | --- | --- |
| App `moveClip` on one clip from zero, current at + 1/24 repeated 100 times vs one move to 100/24 | 4.2 vs 4.167 s, both clocks project those starts to 101 vs 100 | Both 25/6 s, frame 100, sample 200000 |
| at .021, hold 1.021 | Both [1,26), separate 0.504 and 24.504 rounded to 1 and 25. Python `timeline_occurrence_extent_frames` on the same window gives 25 | [1,25), absolute end 25.008 |
| at 0.019999999999999997, .02, .06 at 25 | Python starts 1,1,2. TS 0,1,2. Adding 0.5 in the mirror rounds the first binary sum up to 1 | Exact first product 0.499999999999999925. Starts 0,1,2 |
| hold .001 at 25 | Both [0,1) | End .025 frames projects to 0. Report `EMPTY_PROJECTION` |
| hold 4 speed 2, then from 1 to 3.5 speed 2 without hold | Both end at 48 and 30 | [0,96) reads 0,2,…,94. [24,84) reads 24,26,…,82 |
| hold 4 speed 0, hold −1, reversed from 1 to 0 without hold | Python three ValueErrors. TS ends Infinity, 1, 1 | Reject each as `INVALID_TIME` before division or rounding |
| Film at 1.65 hold 1.8 → 1.5, Café at 3 hold 2.5 from 1 to 4 | Both [40,83) → [40,76) and [72,132). Numeric hold takes precedence | Film endpoints agree. Café duration alone does not change the explicit source end |
| Holds 48/24, 50/24, 60/24, last representing draft | Python `timeline_duration_frames` and TS `getTimelineDurationInFrames` count all three, 60. With only first two and explicit Agent tail, `timeline_render_duration_frames` gives 52 | Authored 60, output 50, padded 52. Black [48,52), silence [100000,104000) per channel |
| 48 kHz at 24000/1001 and 30 fps, split at 1/96000 s | No legacy audio implementation exercised | 2002 and 1600 samples/frame. [1,3) → [2002,6006) and [1600,4800). Half-sample split rounds to 1, giving [0,1) and [1,2) |

To reproduce the occurrence check put the window in `app.astrid_shot_composition.occurrences`. For the two-clip tail set `app.astrid_render_clock` authored_duration_frames 50, render_duration_frames 52, tail start_frame and source_start_frame 50, end_frame and source_end_frame 52, source_asset x and policy `unmapped_excess_rendered_region`. The status filter and black/silence policy are proposals.

Keep rates and seconds rational, compose in-point + (parent time − start) × speed through ancestors and intersect coverage before projection. Quantize each absolute shared boundary once with floor(x + ½), including PCM. At active frame starts take the floor of the mapped source frame, using the projected placement start as anchor. Preserve the legacy clock identity on import and report changed endpoints explicitly. Do not silently reinterpret a publication or assume that all legacy functions share one rounding rule.

## Measured process and payload costs

Linux x86_64, same environment as the edits. I used an existing CLI, with C0 as stdin, no media checks or output file.

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/scratch/otio python3.12 \
  /workspace/scratch/otio/bin/otiotool -i - \
  --stats --list-clips --list-media --verify-ranges < cafe-before.otio
```

Use Python `subprocess.run` with input bytes already in memory, capture both streams and check return status. Time from before spawning through collection with `perf_counter_ns`. Five sequential fresh-process observations in milliseconds per row, no cache flush, stderr empty. For split calls pass one flag at a time in the printed order and resend the same input.

| Work | Raw ms | Median ms | stdin → stdout bytes |
| --- | --- | ---: | --- |
| python3.12 -c pass | 11.79, 11.32, 11.59, 11.34, 10.24 | 11.34 | 0 → 0 |
| Same, import opentimelineio | 74.66, 97.96, 70.77, 73.76, 100.92 | 74.66 | 0 → 0 |
| Agent venv, import NativeSheet from astrid.sdk.timeline_sheet | 563.61, 551.18, 514.83, 541.02, 601.39 | 551.18 | 0 → 0 |
| Agent preview block, including file I/O and controls | 886.24, 777.11, 821.92, 859.15, 843.47 | 843.47 | 0 → 794 |
| OTIO batch | 84.59, 76.16, 83.29, 81.42, 81.41 | 81.42 | 8801 → 286 |
| Four OTIO processes | 335.42, 366.46, 327.14, 324.56, 329.59 | 329.59 | 35204 → 84 + 64 + 130 + 94 |

The combined flags group the information differently. I also sent the three OTIO documents through that one invocation from Python `subprocess.check_output` and TypeScript on Node (`node --input-type=module-typescript`, `execFileSync` with the same argument vector and `input: readFileSync(path)`) using raw buffers. Both callers returned identical 286-byte stdout per input. SHA-256 was `ea083d25a91d4a41c3bcf127f2c6b12cc58e009b193352901ddd0c644db0c5d4` for both original and trim and `14aae6dc3a0f77921858c558c71a68b67395adc996b917000bec3eeb12a448aa` for shared. The planted wrong trim also gave the first hash. This report names two in-bounds Café clips but omits IDs and windows. Equal transport output alone misses the edit.

With OTIO already imported, Python `timeit.repeat` (5 × 100 calls, median per call) gave 110.89 µs for `otio.adapters.read_from_string` on the original string, 0.53 µs for `duration()` on the retained timeline and 46.98 µs for `otio.adapters.write_to_string`. These measure different work from the CLI. Separate fresh-process replays from the saved originals through the reopen printout took 208/186/171 ms (OTIO trim), 185/178/175 (OTIO shared), 1520/1586/1604 (sheet controls, trim refusal and hold reopen), 688/758/738 (sheet shared refusal only). No reader deliberation is included.

### Options for review

| Route | Inference and deployment constraints |
| --- | --- |
| Reuse current sheet and product operations | Retain stable refs, guards and commit wrappers in product adapters. Requiring a bundle, sibling packages and product identity to reopen excludes standalone readers. Separate duration implementations already disagree. |
| Reuse OTIO and its Python binding | Useful native trim, ranges and gaps, with binary packages for supported platforms. Carry the supported interchange subset. Requiring every client to duplicate follower checks, guarded edits and optional-data rules risks divergence. No equivalent browser path demonstrated. |
| One versioned batch per snapshot | Try first on desktop and in automation. Pass one document plus requests, return compact scoped results and one patch. An executable needs platform distribution, version negotiation and process permission. No direct browser subprocess. Consider a retained process only after measuring repeated use, lifetime and stale state. |
| Bind one portable library | Rust with PyO3 and Node native bindings would require wheels, platform builds and ABI support. WASM could serve browser workers with explicit host I/O, memory copies and module loading. Exact integers must survive JS transport. Keep a single operation contract. No binding, browser startup, build size or speed forecast was measured for the proposed core. |

The measured batching saving here is 26,403 input bytes and about 248 ms between medians. It applies only to these inspections. As a sizing estimate, resending the same 8,801-byte document 100 times costs 880,100 input bytes before requests, versus 8,801 once. No large-cut scaling claim follows.

## Common results required of Python, TypeScript and direct text edits

The following requirements specify what future clients should return. Only the inspections above have been compared across clients. Use one versioned batch against an immutable basis with profile, declared clock policy, dependency snapshot, ordered requests, stable request IDs and expected reads. Every response echoes the basis and request ID, operation version, outcome, scoped IDs, diagnostics and any omissions. Return rational numerator and positive denominator as decimal integer strings with explicit units. Compare normalized values, preserving order of operations, contributors and arrays. Distinguish absent, null, zero, false and empty arrays. Ignore object key order and local display wording. Require lossless preservation of untouched text and unknown optional values or refuse the rewrite.

| Result | Same answer required from either client |
| --- | --- |
| Query | C0, picture, name Café returns u1 [0,72) and u2 [72,144), omitted count 0. At frame 72 return u2 local 0, source 24, definition cafe following 7, plate A, score sample 144000. Include effective status, selection origin, dependency identities and pin state. Declare unresolved bytes when only a locator is known. |
| Local preview | Require C0, `picture/u2` end 144. Return proposed patch to end 132, source [24,84), exposed gap [132,144), changed use u2 only, affected picture tail, no revision 8. Keep score, u1, note and opaque value. Reopen and compare to the local text copy. |
| Shared preview | Require default 7 and sufficient B coverage. Create cafe revision 8 and move its working default. Authored change belongs to cafe and its default. Effective changes are u1 and u2, B on both, unchanged windows. With u1 explicitly fixed at 7 selecting A, only u2 changes. An older snapshot stays on 7, A and S. No rewrite of the old revision. |
| Diagnostic | Return stage, severity, stable code, operation index, use path, field or source span, expected and actual values, choices and remedy. Name-only write → `AMBIGUOUS_TARGET` with both IDs. New end 138 → `STALE_BASIS`, preserve 138. Valid trim then u1 end 0 → `INVALID_RANGE` at operation 2, both unchanged. Duplicate u2 → `DUPLICATE_ID`. Two bodies claiming cafe@7 → `DEFINITION_CONFLICT` with both paths. No partial patch or receipt. |
| Evaluation | Give ordered contributors, active and source windows, status and output coverage independently of pixel production. For 71/72/131/132 use 24 + frame − use start. Original A labels 95/24/83/84, local 95/24/83/black, shared B labels 95/24/83/84. Score remains [0,288000) per channel including [264000,288000) under black. Slice [70,134) includes samples [140000,268000). These are calculated requests. |

Keep definition revision selection separate from asset selection as in OCD-3. For each family inspect local pin, local choice, definition selection, document selection, then family default. Report the winning scope, member and digest on admitted resolution. Never substitute after failure. Distinguish a missing historical pin (`MISSING_PIN`), absent digest on a claimed pin (`MISSING_DIGEST`), missing pinned bytes (`UNRESOLVED`) and mismatch (`DIGEST_MISMATCH`). The examples cannot prove byte identity. A trim alone grants no pin.

For OCD-2 Winter, show guide and draft in queries but exclude both from output. At frame 264 report room local 72, source 90 and world 186. Moving only the Mink wave to local [60,84) makes it inactive at 264 and active at 288. Preserve named inputs and defaults as in OCD-4, including explicit zero on reveal r2. For a required unavailable producer report `UNSUPPORTED_PRODUCER` with cause `ADAPTER_UNAVAILABLE` or `UNSUPPORTED_VERSION`. A sequence-only direct seek gives `UNSUPPORTED_SEEK` with required sequence range. Denied invocation gives `EXECUTION_DENIED`. Inspection remains available. None of these proposals launches code.

## Decision boundary and remaining proof

Recommend challenging a small portable model with one editable text view, explicit defaults and an OTIO interchange subset at RS1. No grammar, language or engine is selected here. Before committing to a binding, compare the same normalized batch on one candidate via fresh process and retained library, including a 300-clip duplicate-name cut, launch, bytes transferred and time to confirmed scoped diff. Repeat the [agent cases](../acceptance.md#evidence-for-agent-use) three times per interface with alternating order, identical model, budget, permissions and fresh inputs if authorized. Record tokens, retries, failures and verified preview time.

Only synthetic declarations and local previews ran. No media generation, decoded output, historical reopen, installed product parity, new engine, producer, paid use or publication. Stale and atomic refusal cases above remain design expectations. The hand sketch supports usability findings only. Local checks use the following selectors. The records PR documentation-tests shards own hosted proof.

```bash
export PYTHONDONTWRITEBYTECODE=1
/workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_check_docs.py
/workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_document_structure.py
```
