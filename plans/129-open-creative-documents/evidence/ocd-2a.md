# OCD-2a — Compare three representations of Café twice

12 Dec 2026 · [Tasks](../tasks.md) · [Acceptance](../acceptance.md#café-twice) · [Lane brief](../../../releases/18/briefs/timeline-format.md) · [Comparison ruling](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7644268362)

Accepted inputs, read at `f79ac056267b81da80db4cebb746b34397c6126e`:
[OCD-1](https://github.com/banodoco/astrid-dev/blob/f79ac056267b81da80db4cebb746b34397c6126e/plans/129-open-creative-documents/evidence/ocd-1.md) ·
[OCD-2](https://github.com/banodoco/astrid-dev/blob/f79ac056267b81da80db4cebb746b34397c6126e/plans/129-open-creative-documents/evidence/ocd-2.md) ·
[OCD-3](https://github.com/banodoco/astrid-dev/blob/f79ac056267b81da80db4cebb746b34397c6126e/plans/129-open-creative-documents/evidence/ocd-3.md) ·
[OCD-4](https://github.com/banodoco/astrid-dev/blob/f79ac056267b81da80db4cebb746b34397c6126e/plans/129-open-creative-documents/evidence/ocd-4.md).
The bounded edit is the [Café twice](../acceptance.md#café-twice) trim: second use
`[72,144)` → `[72,132)`, source `[24,96)` → `[24,84)`, 12 black frames `[132,144)`,
first use and score unchanged, total [0,144) at 24 fps / 48 kHz.

## What this records

One disposable synthetic Café twice input in each of three representations, the same
bounded trim attempted in each, and a fresh-process reopen of each result. Verdicts use
the acceptance vocabulary: **native**, **requires convention**, **export only**,
**refused**, **loss**. Every claim is labelled **observed** (command output in this run),
**hand-work** (manual edit or arithmetic, no tool checked it), or **unrun**.

No product writes, new engine, adapter, producer execution, install, user media or
publication. Astrid work touched only read-only pins in `/tmp/ocd1-pins` and scratch files
under `/tmp/ocd2a-scratch`. OTIO work used the existing isolated install only. The sole
repository write is this file.

## Shared input (before)

All three representations encode the same hand-derived basis `C0` from OCD-2:
definition `cafe` revision 7, plate frames [0,96), two uses both named Café entering at
source frame 24, picture [0,72) and [72,144), score [0,144) = 288,000 samples per channel
(144 / 24 × 48,000, hand arithmetic). Opaque `vendor.extra` = `{"k":[0,false,"é"]}` is
carried on the second use (Astrid modelling caveat in [Astrid](#astrid-sheet-and-sdk-preview)).

| Item | Value in every representation |
| --- | --- |
| First use | source [24,96) at film [0,72); frame 71 → source 95 (hand) |
| Second use | source [24,96) at film [72,144); frame 72 → source 24 (hand) |
| Score | film [0,144), unchanged by the edit |
| After trim | frame 131 → source 83; frame 132 → black (hand, from ranges) |

## Astrid sheet and SDK (preview)

Environment, exactly as run: from `/tmp/ocd1-pins/astrid-agent`,

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:../astrid-runtime:../astrid-runtime/tests .venv/bin/python <script>
```

Pins are the OCD-1 source pins (Agent `3bff5f5358fdf89ee5a331245042e56c48838b4e`,
Runtime `958814ba037c217d4b8435e45a26f330b316a4b5`). This is a locally assembled source
path, not an installed tuple (same distinction as OCD-1). No commit, save or provider
call was made; only `NativeSheet.preview` local execution.

### Manual steps

1. Built a synthetic authoring bundle in scratch with `open_authoring_bundle`: project
   `p-cafe`, timeline `cafe-twice`, parent config `output.fps` 24, occurrences `occ-1`
   (start_ms 0) and `occ-2` (start_ms 3000), each `duration_ms` 3000, `source_offset` 0,
   speed 1, both naming shot `cafe` revision `cafe-rev7` / internal `cafe-internal-7`.
   The definition clip is `cafe-plate`, asset `plate-a`, `at` 0, `from` 1.0, `to` 4.0,
   `hold` 3.0 (source offset 24 frames = 1.0 s; 72 frames = 3.0 s). A parent clip `score`,
   asset `score-a`, `hold` 6.0 carries the music. Registry `media_id` values
   `sha256:aaa…` / `sha256:bbb…` and declared durations 4.0 s / 6.0 s are scratch
   declarations; no media bytes exist or were digested.
2. Constructed `NativeSheet(bundle, basis={"revision_id": "r0", "publication_id": "pub0"})`
   and saved bundle JSON (10,113 bytes) and sheet text to scratch.
3. Attempted the exact trim as a one-token sheet edit on the `occ-2` row:
   `trim=1.0..4.0` → `trim=1.0..3.5`, then `sheet.preview(...)`.
4. Attempted the bounded shortening as `hold=3.0` → `hold=2.5` on the `occ-2` row only,
   then `sheet.preview(...)`. Saved the sheet text and preview bundle JSON to scratch.
5. Attempted the `occ-2` row with its `# ref` binding removed.
6. In a separate fresh process, loaded the preview bundle JSON, rebuilt `NativeSheet`
   with the same basis, and read back both occurrence clips and the score clip.

### Before (observed sheet text)

```text
film ["p-cafe", "cafe-twice", {"publication_id": "pub0", "revision_id": "r0"}]
clips
   0.0   music    score       media  score-a                 hold=6.0 # ref "parent/clip:score"
   0.0   picture  cafe-plate  media  plate-a  trim=1.0..4.0  hold=3.0 # ref "occurrence:occ-1/clip:cafe-plate"
   3.0   picture  cafe-plate  media  plate-a  trim=1.0..4.0  hold=3.0 # ref "occurrence:occ-2/clip:cafe-plate"
```

### Smallest failing example (observed refusal)

The exact Café trim on a shared-definition use fails before any command is produced:

```text
trimmed row:  3.0 picture cafe-plate media plate-a trim=1.0..3.5 hold=3.0 # ref "occurrence:occ-2/clip:cafe-plate"
CommandError : 'occurrence:occ-2/clip:cafe-plate' does not match '^(?!.*::)parent/clip:[^/]+$'
```

The sheet emits `clip.trim` for a trim-cell edit, and the trim executor accepts only a
literal parent clip. An occurrence clip has no sheet path to the required source-window
result [24,84).

### Hold shortening (observed) and its loss

`hold=3.0` → `hold=2.5` on `occ-2` previewed as one guarded command (abridged):
`{"op": "clip.set", "select": "occurrence:occ-2/clip:cafe-plate", "args": {"values": {"hold": 2.5}, "clear": []}}`
with presence reads on the clip, occurrence and shot. In the preview bundle, read back
in a fresh process (**observed**):

| Ref | from | to | hold | asset | opaque |
| --- | --- | --- | --- | --- | --- |
| `occurrence:occ-1/clip:cafe-plate` | 1.0 | 4.0 | 3.0 | plate-a | `{"k":[0,false,"é"]}` |
| `occurrence:occ-2/clip:cafe-plate` | 1.0 | 4.0 | 2.5 | plate-a | `{"k":[0,false,"é"]}` |
| `parent/clip:score` | — | — | 6.0 | score-a | — |

First use and score entities compared equal to the before bundle (**observed**).
Occurrence placements kept `duration_ms` 3000 and starts 0 / 3000 (**observed**), so the
second occurrence slot still ends at 6.0 s while its clip hold ends at 5.5 s. The reopened
sheet still prints `trim=1.0..4.0 hold=2.5` on `occ-2`: the source window and the hold
disagree after this edit (**observed loss** — a text-only reader cannot tell from the row
whether source reads [24,96) consumed for 2.5 s or [24,84); OCD-1 records that standalone
v0.0.6 consumes numeric `hold`, but no renderer was run here).

Shared identity after opening the bundle (**observed**): `open_authoring_bundle` rewrites
each placement `shot_id` to a distinct `shot-placement-<hash>`, while `source_mapping.shots`
keeps both placements at shot `cafe`, revision `cafe-rev7`, internal revision
`cafe-internal-7`, with identical content digests. The preview did not change that mapping.
The sheet text itself shows neither revision: it shows clip id, asset and trim only.

Opaque data: the sheet text never shows the `opaque` clip field (**observed** in both
sheet renders). The value survived preview and JSON reopen inside the retained bundle
(**observed**), but sheet text alone cannot reopen anything: construction requires the
retained bundle plus a basis matching `base_parent.revision_id`; the text header carries
only the basis (**observed** API shape). In this construction the opaque value sat on the
shared definition clip, so both uses read the same value; a variant carrying it on the
second use only was not modelled (**unrun**, see limits).

Other observed refusals: removing the `occ-2` `# ref` binding gives
`SheetError: missing or duplicate sheet row binding` (**observed**). Selecting by display
name alone is not a sheet operation — every row requires its `# ref` binding (**observed**
grammar). A stale-basis edit on this synthetic bundle was not run (**unrun**; OCD-1
observed read guards on the film preview).

## OpenTimelineIO 0.18.1 with conventions

Environment, exactly as run:
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/scratch/otio python3.12 <script>`
(`opentimelineio.__version__` observed as `0.18.1`; available adapters in this install
observed as `otio_json`, `otioz`, `otiod` only).

Conventions applied before any edit (hand-work, declared here so a fresh reader uses the
same ones): stable use identity is `metadata.astrid_ocd2a.use_id` (`u1`, `u2`, `score`);
shared definition identity is `metadata.astrid_ocd2a.definition_id` / `definition_revision`
(`cafe` / 7) plus equal `media_reference.target_url`; the score sample count is
`metadata.astrid_ocd2a.samples_per_channel` 288000 at 48000 Hz. Everything else below is
native OTIO: clip `name`, `source_range`, `available_range`, track order, `Gap`, metadata
as arbitrary JSON, and `otio_json` serialization.

### Manual steps

1. Built the before timeline in scratch: video track `picture` with clips `u1`, `u2`,
   both named `Café`, `source_range` start 24 frames / duration 72 frames over an
   `ExternalReference` `media/cafe-plate.rev7.mov` with `available_range` 96 frames;
   audio track `music` with clip `score`, `source_range` [0,144) over
   `media/cafe-score.s16le`. Wrote `cafe-before.otio` (8,801 bytes) with
   `otio.adapters.write_to_file`.
2. In a separate process, loaded the before file, found `u2` by convention `use_id`,
   set its `source_range` duration 72 → 60 frames (start unchanged), appended a native
   `Gap` of 12 frames after `u2`, and wrote `cafe-after.otio` (9,714 bytes).
3. In a third fresh process, reopened `cafe-after.otio` and printed track items, ranges,
   URLs, metadata and `timeline.duration()`.
4. Failure probes in another process on deep copies: divergent definition, out-of-range
   trim, duplicate `use_id`, reference identity across serialization.

### After (observed fresh-process reopen)

```text
timeline: Café twice duration: RationalTime(144, 24)
track 'picture' kind=Video
  [0,72) Clip name='Café' use_id=u1 def=cafe@7 source=[24,+72) frames url=media/cafe-plate.rev7.mov vendor.extra=None
  [72,132) Clip name='Café' use_id=u2 def=cafe@7 source=[24,+60) frames url=media/cafe-plate.rev7.mov vendor.extra={'k': [0, False, 'é']}
  [132,144) Gap name='' use_id=None def=None@None source=[0,+12) frames url=None vendor.extra=None
  track total frames: 144
track 'music' kind=Audio
  [0,144) Clip name='score' use_id=score def=None@None source=[0,+144) frames url=media/cafe-score.s16le vendor.extra=None
  track total frames: 144
```

The exact trim is native here: source offset is `source_range` start (24), the end trim is
its duration (72 → 60, so source [24,84)), and the 12-frame black gap is a native `Gap`
item in the sequential video track. Total duration `RationalTime(144, 24)` survived the
edit (**observed**). Opaque `vendor.extra` round-tripped through OTIO JSON (**observed**
in file and reopen). The serialized `u2` clip carries, abridged:

```json
{"OTIO_SCHEMA": "Clip.2",
 "metadata": {"astrid_ocd2a": {"definition_id": "cafe", "definition_revision": 7, "use_id": "u2"},
              "vendor.extra": {"k": [0, false, "é"]}},
 "name": "Café", "source_range": {"start_time": {"value": 24, "rate": 24},
                                  "duration": {"value": 60, "rate": 24}}}
```

### Convention limits (observed probes)

- **Smallest failing example:** pointing `u2` at `media/cafe-plate.rev8.mov` while its
  metadata still claims `cafe` revision 7 reloads with no error (**observed**). OTIO has
  no shared-definition identity to conflict; OCD-2's `DEFINITION_CONFLICT` would be a
  hand-written convention check, not native behaviour.
- Setting `u2` `source_range` duration to 200 frames against a 96-frame
  `available_range` was accepted without error (**observed**). Range capacity is
  convention, not a native refusal.
- Duplicating `use_id` `u2` on both clips reloads without error (**observed**).
- After a JSON round trip the two plate references are distinct objects with equal URLs
  (**observed**); there is no shared reference to edit once. Changing the shared plate in
  both uses therefore means editing both clips under convention (hand-work).
- Both clips are named `Café` (**observed**); OTIO offers no native ambiguous-name refusal,
  and display-name selection was not expressed as an edit here (**unrun** as a refusal).
- The 288,000-sample score length is metadata convention (**hand-work**); OTIO carries
  only the 144-frame `@24` range, and no basis/stale check guards the edit (**unrun**).

## Hand-edited text sketch

A five-line hand sketch, written before the edit (**hand-work** throughout; no parser,
validator or engine was built or run for this representation):

```text
timeline cafe-twice basis=C0 fps=24 audio=48000Hz
definition cafe rev=7 plate=media/cafe-plate.rev7.mov frames=96
use u1 name="Café" def=cafe@7 at=[0,72) source=[24,96) note="two visits"
use u2 name="Café" def=cafe@7 at=[72,144) source=[24,96) vendor.extra={"k":[0,false,"é"]}
track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

### Manual steps

1. Wrote the before sketch above to scratch by hand.
2. Copied it to a separate after file with `cp`.
3. Hand-edited the after file: on the `u2` line changed `at=[72,144)` to `at=[72,132)`
   and `source=[24,96)` to `source=[24,84)` (144 − 12 = 132 and 96 − 12 = 84, hand
   arithmetic), leaving `def=cafe@7` and `vendor.extra` untouched; inserted one new line
   `gap picture at=[132,144) black` after the `u2` line. No other line was touched.
4. Verified in separate shell commands: `diff -u` of before/after, `cat` of the after
   file, and `grep` counts for `use u2`, `vendor.extra` and the `track music` line.

### After (observed diff; edited values are hand-work)

```diff
 use u1 name="Café" def=cafe@7 at=[0,72) source=[24,96) note="two visits"
-use u2 name="Café" def=cafe@7 at=[72,144) source=[24,96) vendor.extra={"k":[0,false,"é"]}
+use u2 name="Café" def=cafe@7 at=[72,132) source=[24,84) vendor.extra={"k":[0,false,"é"]}
+gap picture at=[132,144) black
 track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

The diff shows exactly one changed line and one added line (**observed**); the music line
is byte-identical in both files (**observed** by `grep` on both paths). A fresh reader
recomputes frames 71/72/131/132 from the printed ranges by hand: 95, 24, 83, black
(**hand-work**). Nothing checks the arithmetic, the `at`/`source` consistency, or the
gap: inserting a duplicate `use u2` line into a third scratch copy left `grep -c 'use u2'`
at 2 with no refusal available (**observed** — there is no checker to refuse). Selecting
by name `Café` returns both lines to a hand reader (**hand-work**); ambiguity is visible
only because both lines are printed.

## Comparison

Verdicts per representation for the same bounded edit. "Native" cells were observed in
this run; the sketch column is hand-work by construction.

| Check | Astrid sheet/SDK preview | OTIO 0.18.1 + conventions | Text sketch |
| --- | --- | --- | --- |
| Two uses, distinct IDs | native (`occ-1`/`occ-2` refs) | convention (`use_id` metadata) | hand (`u1`/`u2` text) |
| Source offset 24 | native (`trim` from 1.0) | native (`source_range` start) | hand (`source=[24,…`) |
| Shared `cafe@7` identity | native in bundle mapping; absent from sheet text | convention (metadata + equal URL) | hand (`def=cafe@7` twice) |
| End trim to source [24,84) | **refused** (trim cell); hold workaround loses window | native (duration 60) | hand (numbers edited) |
| 12-frame gap | absence after hold end; no gap object | native `Gap` item | hand (added line) |
| Score unchanged, 288k samples/ch | native entity equal; samples hand | native range equal; samples convention | hand; line byte-identical |
| Opaque `vendor.extra` | retained in bundle; **loss** in sheet text alone | native metadata JSON round trip | hand text retained |
| Total duration [0,144) | observed slots/score end 6.0 s | observed `RationalTime(144, 24)` | hand ranges |
| Name-only selection | refused shape: `# ref` required | no refusal (convention) | hand reader sees both |
| Divergent shared definition | unrun on synthetic bundle | silently accepted (observed) | undetected (hand) |

Reading of the table:

- The exact bounded edit is **native in OTIO** (trim plus `Gap`) and **refused in the
  Astrid sheet** for an occurrence clip, where the accepted hold edit records a placed
  shortening whose source window no longer matches the hold (**observed** both).
- **Shared identity** is the inverse: the Astrid bundle keeps one mapped definition
  revision for both uses (**observed**), while OTIO carries it only as convention metadata
  over duplicated references, so divergence is silent (**observed**).
- **Opaque data** survives in both machine formats (**observed**), but the Astrid sheet
  text alone drops it from view (**observed**); reopening needs the retained bundle.
- The sketch expresses every required fact (**hand-work**) and checks none of them
  (**observed** duplicate-ID copy).

## How a fresh reader repeats this

- **Astrid:** check out Agent `3bff5f5…` and Runtime `958814b…` as siblings, then run the
  bundle, preview and reopen steps in [Manual steps](#manual-steps) from the Agent
  checkout with its `.venv` interpreter and the `PYTHONPATH` shown. Expected observed
  lines: the before sheet above, the `CommandError` on the trim edit, one `clip.set`
  command on the hold edit, and the reopened sheet with `trim=1.0..4.0 hold=2.5` on
  `occ-2` beside `hold=3.0` on `occ-1`.
- **OTIO:** with the isolated 0.18.1 install on `python3.12`, build the before timeline
  from the conventions and values above, apply the duration/`Gap` edit, and reopen in a
  fresh process. Expected lines are the reopen block above, including
  `RationalTime(144, 24)` and `vendor.extra` on `u2` only.
- **Sketch:** write the five before lines, copy, make the two hand edits and one line
  insertion in [Manual steps](#manual-steps-2), then `diff -u` the pair. The diff must
  show one changed line and one added line only.

Scratch scripts and generated before/after files were disposable evidence-working files
under `/tmp/ocd2a-scratch`; they are not committed. The inputs, commands and expected
outputs above are sufficient to recreate them.

## Limits and unrun cases

- No decoded frames or audio in any representation: labels 95/24/83/black and the
  288,000-sample identity are hand-derived from ranges, not rendered output (**unrun**).
- Astrid: source-assembled pins only, no installed tuple; no provider `dry_run` commit on
  the synthetic bundle (local `preview` execution only); renderer precedence between
  `hold` and the retained trim window **unrun**; per-use opaque on `u2` only **unrun**
  (opaque was modelled on the shared definition clip); stale-basis and shared-definition
  replacement (rev 8 follower/pinned variants from OCD-2/OCD-3) **unrun** on the synthetic
  bundle.
- OTIO: `otio_json` only in the sampled install; AAF/EDL/XML export **unrun**; stale-basis
  refusal and name-ambiguity refusal have no native mechanism and were **unrun** as
  refusals; sample-accurate music identity is metadata convention, not verified audio.
- Sketch: no parser, validator or refusal exists; every value is hand-work. Duplicate-ID
  and arithmetic probes showed absence of checks, not a tested refusal.
- Independently sampled mains and missing-install flags from OCD-1 carry over unchanged.

## Proof

Focused proof for this card is the three-way comparison above on the same Café twice
input and bounded trim: both uses, source offset 24, stable IDs, shared identity, the
12-frame gap, unchanged score, opaque data and total duration checked independently per
representation, with the smallest failing examples attached (Astrid trim `CommandError`;
OTIO divergent-definition silent reload) and fresh-process reopens for the Astrid preview
bundle and the OTIO after file. Native behaviour, conventions, refusals and losses are
recorded separately, manual steps are recorded per representation, and every unrun case
is marked above. No grammar, engine or adapter is selected by this record.

Local docs checks for this file (venue check only; the records PR documentation-tests
shards are the proof venue, so a local pass is not the proof):

```bash
/workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_check_docs.py
/workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_document_structure.py
```
