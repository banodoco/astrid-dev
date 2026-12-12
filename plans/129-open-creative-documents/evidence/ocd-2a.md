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

Correction applied in this revision: per OCD-2 line 25, note `"two visits"` and opaque
`vendor.extra` `{"k":[0,false,"é"]}` belong only on the second use. All three
representations below were rebuilt and rerun on that corrected basis. The earlier
modelling that put the note on the first use or the opaque value on the shared
definition is withdrawn.

## What this records

One disposable synthetic Café twice input in each of three representations, the same
bounded trim attempted in each, and a fresh-process reopen of each result. Verdicts use
the acceptance vocabulary: **native**, **requires convention**, **export only**,
**refused**, **loss**. Every claim is labelled **observed** (command output in this run),
**hand-work** (manual edit or arithmetic, no tool checked it), or **unrun**.

No product writes, new engine, adapter, producer execution, install, user media or
publication. Astrid work touched only read-only pins in `/tmp/ocd1-pins`. OTIO work used
the existing isolated install only. Reproduction files were written under
`/tmp/ocd2a-repro` and are not committed. The sole repository write is this file.

## Shared input (before)

All three representations encode the same hand-derived basis `C0` from OCD-2:
definition `cafe` revision 7, plate frames [0,96), two uses both named Café entering at
source frame 24, picture [0,72) and [72,144), score [0,144) = 288,000 samples per channel
(144 / 24 × 48,000, hand arithmetic). Note `"two visits"` and opaque
`vendor.extra` = `{"k":[0,false,"é"]}` are carried on the second use only. In Astrid they
sit directly on occurrence `occ-2` (`note`, and `opaque.vendor.extra`); the shared
definition clip carries neither. In OTIO the note sits in `astrid_ocd2a` metadata on `u2`
only, and `vendor.extra` is top-level metadata on `u2` only.

| Item | Value in every representation |
| --- | --- |
| First use | source [24,96) at film [0,72); frame 71 → source 95 (hand) |
| Second use | source [24,96) at film [72,144); frame 72 → source 24 (hand) |
| Note / opaque | `u2` only: `"two visits"`, `{"k":[0,false,"é"]}`; absent on `u1` |
| Score | film [0,144), unchanged by the edit |
| After trim | frame 131 → source 83; frame 132 → black (hand, from ranges) |

## Astrid sheet and SDK (preview)

Environment, exactly as run: from `/tmp/ocd1-pins/astrid-agent`,

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:../astrid-runtime:../astrid-runtime/tests .venv/bin/python astrid_build.py
```

Pins are the OCD-1 source pins (Agent `3bff5f5358fdf89ee5a331245042e56c48838b4e`,
Runtime `958814ba037c217d4b8435e45a26f330b316a4b5`). This is a locally assembled source
path, not an installed tuple (same distinction as OCD-1). No commit, save or provider
call was made; only `NativeSheet.preview` local execution.

### Manual steps

1. Ran the build snippet below in its own process: synthetic bundle via
   `open_authoring_bundle` (project `p-cafe`, timeline `cafe-twice`, `output.fps` 24;
   occurrences `occ-1` start 0 ms and `occ-2` start 3000 ms, each `duration_ms` 3000,
   `source_offset` 0, speed 1, shot `cafe` revision `cafe-rev7` / internal
   `cafe-internal-7`; definition clip `cafe-plate`, asset `plate-a`, `from` 1.0,
   `to` 4.0, `hold` 3.0; parent clip `score`, asset `score-a`, `hold` 6.0).
   `note` and `opaque` were set on `occ-2` in `parent_payload["occurrences"]` before
   the parent digest was computed and before opening. Registry `media_id` values
   `sha256:aaa…` / `sha256:bbb…` and durations 4.0 s / 6.0 s are scratch declarations;
   no media bytes exist or were digested. Bundle JSON was written to
   `/tmp/ocd2a-repro/bundle-before.json` (9,989 bytes as written by the snippet).
2. Ran the preview snippet in a second process: loaded that JSON, rebuilt
   `NativeSheet(bundle, basis={"revision_id": "r0", "publication_id": "pub0"})`, then
   previewed (a) the excerpt without the `tracks` section, (b) the exact trim
   `trim=1.0..4.0` → `trim=1.0..3.5` on `occ-2`, (c) the hold shortening
   `hold=3.0` → `hold=2.5` on `occ-2` only (preview bundle saved), and (d) the
   `occ-2` row with its `# ref` binding removed.
3. Ran the reopen snippet in a third fresh process: loaded both JSON bundles, rebuilt
   `NativeSheet` on the preview bundle, and ran the independent before/after checks
   printed below (music, shared identity, source window, gap position, note, opaque).

### Before (observed full sheet text)

The complete sheet, including both track bindings. Any excerpt is marked as such below.

```text
film ["p-cafe", "cafe-twice", {"publication_id": "pub0", "revision_id": "r0"}]
clips
   0.0   music    score       media  score-a                 hold=6.0 # ref "parent/clip:score"
   0.0   picture  cafe-plate  media  plate-a  trim=1.0..4.0  hold=3.0 # ref "occurrence:occ-1/clip:cafe-plate"
   3.0   picture  cafe-plate  media  plate-a  trim=1.0..4.0  hold=3.0 # ref "occurrence:occ-2/clip:cafe-plate"
tracks
         picture  label  track      label=clear # ref "parent/track:picture"
         music    label  track      label=clear # ref "parent/track:music"
```

### Smallest failing examples (observed refusals)

Negative control: the excerpt printed in the earlier draft (film + clips rows only, no
`tracks` section) rejects even unchanged, so no edit result can be read from it.

```text
partial sheet unchanged (excerpt, no tracks) -> SheetError : sheet structure/basis is read-only; additions and removals are unsupported
```

On the full sheet, the exact Café trim on a shared-definition use fails before any
command is produced:

```text
trimmed row:  3.0 picture cafe-plate media plate-a trim=1.0..3.5 hold=3.0 # ref "occurrence:occ-2/clip:cafe-plate"
CommandError : 'occurrence:occ-2/clip:cafe-plate' does not match '^(?!.*::)parent/clip:[^/]+$'
```

The sheet emits `clip.trim` for a trim-cell edit, and the trim executor accepts only a
literal parent clip. An occurrence clip has no sheet path to the required source-window
result [24,84). Removing the `occ-2` `# ref` binding instead gives
`SheetError: missing or duplicate sheet row binding` (**observed**). Selecting by
display name alone is not a sheet operation; every row requires its `# ref` binding
(**observed** grammar). No native placement trim is claimed here.

### Hold shortening (observed) and its loss

`hold=3.0` → `hold=2.5` on `occ-2` previewed as one guarded command (abridged):
`{"op": "clip.set", "select": "occurrence:occ-2/clip:cafe-plate", "args": {"values": {"hold": 2.5}, "clear": []}}`
with presence reads on the clip, occurrence and shot. Fresh-process reopen checks
(**observed**, from the reopen snippet):

```text
clip checks (before -> after):
  occurrence:occ-1/clip:cafe-plate from 1.0->1.0 to 4.0->4.0 hold 3.0->3.0 asset plate-a opaque None
  occurrence:occ-2/clip:cafe-plate from 1.0->1.0 to 4.0->4.0 hold 3.0->2.5 asset plate-a opaque None
  parent/clip:score from None->None to None->None hold 6.0->6.0 asset score-a opaque None
music unchanged: True
occ-1 clip unchanged: True
placement checks:
  occ-1 start_ms 0->0 duration_ms 3000->3000 note '<absent>' opaque '<absent>'
  occ-2 start_ms 3000->3000 duration_ms 3000->3000 note 'two visits' opaque {'vendor.extra': {'k': [0, False, 'é']}}
shared identity (source_mapping):
  before: [('cafe', 'cafe-rev7', 'cafe-internal-7'), ('cafe', 'cafe-rev7', 'cafe-internal-7')]
  after: [('cafe', 'cafe-rev7', 'cafe-internal-7'), ('cafe', 'cafe-rev7', 'cafe-internal-7')]
```

The hold-only alternative changes only `hold` on `occ-2`, from 3.0 to 2.5. The explicit
source end stays `to` 4.0 and the occurrence `duration_ms` stays 3000 (**observed**
above), so the second occurrence slot still ends at 6.0 s while its clip hold ends at
5.5 s. The reopened sheet still prints `trim=1.0..4.0 hold=2.5` on `occ-2`: the source
window and the hold disagree after this edit (**observed loss** — a text-only reader
cannot tell from the row whether source reads [24,96) consumed for 2.5 s or [24,84);
OCD-1 records that standalone v0.0.6 consumes numeric `hold`, but no renderer was run
here). There is no gap object in this representation; absence after the hold end is not
an observed black frame, and decoded output was not run.

Shared identity after opening the bundle (**observed**): `open_authoring_bundle` rewrites
each placement `shot_id` to a distinct `shot-placement-<hash>`, while
`source_mapping.shots` keeps both placements at shot `cafe`, revision `cafe-rev7`,
internal revision `cafe-internal-7`, with identical content digests. The preview did not
change that mapping. The sheet text itself shows neither revision: it shows clip id,
asset and trim only.

Note and opaque data: the sheet text never shows the placement `note` or `opaque`
fields (**observed** in both sheet renders). Both survived as placement fields on
`occ-2` only, absent on `occ-1`, through preview and JSON reopen (**observed** above);
the definition clips carry no `opaque` in either bundle (**observed**). Sheet text alone
cannot reopen anything: construction requires the retained bundle plus a basis matching
`base_parent.revision_id`; the text header carries only the basis (**observed** API
shape). A stale-basis edit on this synthetic bundle was not run (**unrun**; OCD-1
observed read guards on the film preview).

### Astrid reproduction snippets

Save each block under the name shown and run it from `/tmp/ocd1-pins/astrid-agent`
with the environment in [Astrid sheet and SDK (preview)](#astrid-sheet-and-sdk-preview),
in order, each in its own process. No other files are needed.

Save as `astrid_build.py`, then run `.venv/bin/python astrid_build.py`:

```python
import copy, hashlib, json
from pathlib import Path

def digest(value):
    enc = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(enc.encode()).hexdigest()

PLATE_A = "sha256:" + "a" * 64
SCORE = "sha256:" + "b" * 64

internal_payload = {
    "tracks": [{"id": "picture", "kind": "visual"}],
    "clips": [{
        "id": "cafe-plate", "track": "picture", "clipType": "media",
        "asset": "plate-a", "at": 0, "from": 1.0, "to": 4.0, "hold": 3.0,
        "params": {},
    }],
    "registry": {"assets": {
        "plate-a": {"media_id": PLATE_A, "type": "video", "duration": 4.0},
    }},
}
shot_payload = {
    "name": "Café",
    "items": [{"item_id": "plate-a-item", "media_id": PLATE_A, "source_frame": None,
               "metadata": {"role": "primary_visual", "source_item_id": "plate-a-item"}}],
    "internal_timeline_revision_id": "cafe-internal-7",
}
def occ(oid, start_ms):
    return {
        "occurrence_id": oid, "shot_id": "cafe", "shot_revision_id": "cafe-rev7",
        "placement": {"start_ms": start_ms, "track": "picture"},
        "source_offset": 0, "duration_ms": 3000, "speed": 1, "track": "picture",
    }
score_clip = {"id": "score", "track": "music", "clipType": "media", "asset": "score-a",
              "at": 0, "hold": 6.0, "params": {}}
parent_payload = {
    "config": {
        "tracks": [{"id": "picture", "kind": "visual"}, {"id": "music", "kind": "audio"}],
        "clips": [copy.deepcopy(score_clip)],
        "output": {"fps": 24},
    },
    "registry": {"assets": {"score-a": {"media_id": SCORE, "type": "audio", "duration": 6.0}}},
    "clips": [copy.deepcopy(score_clip)],
    "occurrences": [occ("occ-1", 0), {**occ("occ-2", 3000), "note": "two visits", "opaque": {"vendor.extra": {"k": [0, False, "é"]}}}],
}
parent = {"revision_id": "parent-1", "project_id": "p-cafe", "timeline_id": "cafe-twice",
          "content_digest": digest(parent_payload), "payload": parent_payload}
shot = {"revision_id": "cafe-rev7", "project_id": "p-cafe", "shot_id": "cafe",
        "internal_timeline_revision_id": "cafe-internal-7",
        "content_digest": digest(shot_payload), "payload": shot_payload}
internal = {"revision_id": "cafe-internal-7", "project_id": "p-cafe", "timeline_id": "cafe-twice",
            "content_digest": digest(internal_payload), "payload": internal_payload}

from astrid.core.timeline.authoring_bundle import open_authoring_bundle
bundle = open_authoring_bundle(parent, shot_revisions=[shot], internal_timeline_revisions=[internal])
bundle["base_parent"]["revision_id"] = "r0"
bundle["base_parent"].setdefault("publication_id", "pub0")
out = Path("/tmp/ocd2a-repro"); out.mkdir(parents=True, exist_ok=True)
(out / "bundle-before.json").write_text(json.dumps(bundle, indent=1, ensure_ascii=False))
print("placements:")
for row in bundle["placements"]:
    print(" ", row["occurrence_id"], "start_ms", row["placement"]["start_ms"],
          "duration_ms", row["duration_ms"],
          "note", row.get("note", "<absent>"), "opaque", row.get("opaque", "<absent>"))

from astrid.sdk.timeline_sheet import NativeSheet
sheet = NativeSheet(bundle, basis={"revision_id": "r0", "publication_id": "pub0"})
print("=== SHEET BEFORE (full) ===")
print(sheet.text, end="")
```

Save as `astrid_preview.py`, then run `.venv/bin/python astrid_preview.py`:

```python
import json
from pathlib import Path

bundle = json.loads(Path("/tmp/ocd2a-repro/bundle-before.json").read_text())
from astrid.sdk.timeline_sheet import NativeSheet
sheet = NativeSheet(bundle, basis={"revision_id": "r0", "publication_id": "pub0"})
full = sheet.text

def edit_occ2(text, old, new):
    lines = []
    for line in text.splitlines():
        if "occurrence:occ-2" in line:
            assert old in line, line
            line = line.replace(old, new, 1)
        lines.append(line)
    return "\n".join(lines) + "\n"

def try_preview(label, text):
    print(f"--- {label} ---")
    try:
        plan = sheet.preview(text)
    except Exception as exc:
        print(type(exc).__name__, ":", exc)
        return None
    print("commands:", json.dumps(plan.commands, ensure_ascii=False)[:300])
    return plan

# Negative control: excerpt without the tracks section (film + clips rows only)
partial = "\n".join(full.splitlines()[:5]) + "\n"
try_preview("partial sheet unchanged (excerpt, no tracks)", partial)
# Exact Café trim on the full sheet: trim end 4.0 -> 3.5 (source [24,96) -> [24,84))
try_preview("full sheet, trim occ-2 trim=1.0..4.0 -> trim=1.0..3.5",
            edit_occ2(full, "trim=1.0..4.0", "trim=1.0..3.5"))
# Hold-only alternative on the full sheet
plan = try_preview("full sheet, hold occ-2 hold=3.0 -> hold=2.5",
                   edit_occ2(full, "hold=3.0", "hold=2.5"))
if plan is not None:
    Path("/tmp/ocd2a-repro/bundle-after-hold.json").write_text(
        json.dumps(plan.bundle, indent=1, ensure_ascii=False))
    print("wrote bundle-after-hold.json")
# Missing row binding
nobind = "\n".join(line.split(" # ref ")[0] if "occurrence:occ-2" in line else line
                   for line in full.splitlines()) + "\n"
try_preview("full sheet, occ-2 row without # ref binding", nobind)
```

Save as `astrid_reopen.py`, then run `.venv/bin/python astrid_reopen.py`:

```python
import json
from pathlib import Path

before = json.loads(Path("/tmp/ocd2a-repro/bundle-before.json").read_text())
after = json.loads(Path("/tmp/ocd2a-repro/bundle-after-hold.json").read_text())
from astrid.sdk.timeline_sheet import NativeSheet
from astrid.sdk.timeline._command_state import State

sheet = NativeSheet(after, basis={"revision_id": "r0", "publication_id": "pub0"})
print("=== SHEET REOPENED (fresh process, full) ===")
print(sheet.text, end="")

refs = ("occurrence:occ-1/clip:cafe-plate", "occurrence:occ-2/clip:cafe-plate", "parent/clip:score")
sb, sa = State(before), State(after)
print("clip checks (before -> after):")
for ref in refs:
    cb, ca = sb.entity(ref), sa.entity(ref)
    print(f"  {ref} from {cb.get('from')}->{ca.get('from')} to {cb.get('to')}->{ca.get('to')} "
          f"hold {cb.get('hold')}->{ca.get('hold')} asset {ca.get('asset')} opaque {ca.get('opaque')}")
print("music unchanged:", sb.entity("parent/clip:score") == sa.entity("parent/clip:score"))
print("occ-1 clip unchanged:", sb.entity(refs[0]) == sa.entity(refs[0]))
print("placement checks:")
for rb, ra in zip(before["placements"], after["placements"]):
    print(f"  {ra['occurrence_id']} start_ms {rb['placement']['start_ms']}->{ra['placement']['start_ms']} "
          f"duration_ms {rb['duration_ms']}->{ra['duration_ms']} note {ra.get('note', '<absent>')!r} "
          f"opaque {ra.get('opaque', '<absent>')!r}")
print("shared identity (source_mapping):")
for label, b in (("before", before), ("after", after)):
    rows = sorted((v["shot_id"], v["revision_id"], v["internal_timeline_revision_id"])
                  for v in b["source_mapping"]["shots"].values())
    print(f"  {label}:", rows)
```

## OpenTimelineIO 0.18.1 with conventions

Environment, exactly as run:
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/scratch/otio python3.12 otio_before.py`
(`opentimelineio.__version__` observed as `0.18.1`; available adapters in this install
observed as `otio_json`, `otioz`, `otiod` only).

Conventions applied before any edit (hand-work, declared here so a fresh reader uses the
same ones): stable use identity is `metadata.astrid_ocd2a.use_id` (`u1`, `u2`, `score`);
shared definition identity is `metadata.astrid_ocd2a.definition_id` /
`definition_revision` (`cafe` / 7) plus equal `media_reference.target_url`; the note
`"two visits"` is `astrid_ocd2a.note` on `u2` only; the score sample count is
`metadata.astrid_ocd2a.samples_per_channel` 288000 at 48000 Hz. Everything else below is
native OTIO: clip `name`, `source_range`, `available_range`, track order, `Gap`, metadata
as arbitrary JSON, and `otio_json` serialization.

### Manual steps

1. Ran the OTIO before snippet below in its own process: video track `picture` with
   clips `u1`, `u2`, both named `Café`, `source_range` start 24 frames / duration
   72 frames over `media/cafe-plate.rev7.mov` with `available_range` 96 frames; audio
   track `music` with clip `score`, `source_range` [0,144) over
   `media/cafe-score.s16le`. Wrote `/tmp/ocd2a-repro/cafe-before.otio`
   (8,801 bytes as written by the snippet) with `otio.adapters.write_to_file`.
   Observed before checks: `u1` note absent and `vendor.extra` absent; `u2` note
   `"two visits"` and `vendor.extra` present; score [0,+144).
2. Ran the edit snippet in a second process: loaded the before file, found `u2` by
   convention `use_id`, set its `source_range` duration 72 → 60 frames (start
   unchanged at 24), appended a native `Gap` of 12 frames after `u2`, and wrote
   `cafe-after.otio` (9,714 bytes as written by the snippet).
3. Ran the reopen snippet in a third fresh process: reopened `cafe-after.otio` and
   printed track items, ranges, URLs, note, metadata and `timeline.duration()`.
4. Ran the failure snippet in another process on deep copies: divergent definition,
   out-of-range trim, duplicate `use_id`, reference identity across serialization.

### After (observed fresh-process reopen)

```text
timeline: Café twice duration: RationalTime(144, 24)
track 'picture' kind=Video
  [0,72) Clip name='Café' use_id=u1 def=cafe@7 note='<absent>' source=[24,+72) frames url=media/cafe-plate.rev7.mov vendor.extra=None
  [72,132) Clip name='Café' use_id=u2 def=cafe@7 note='two visits' source=[24,+60) frames url=media/cafe-plate.rev7.mov vendor.extra={'k': [0, False, 'é']}
  [132,144) Gap name='' use_id=None def=None@None note='<absent>' source=[0,+12) frames url=None vendor.extra=None
  track total frames: 144
track 'music' kind=Audio
  [0,144) Clip name='score' use_id=score def=None@None note='<absent>' source=[0,+144) frames url=media/cafe-score.s16le vendor.extra=None
  track total frames: 144
```

The exact trim is native here: source offset is `source_range` start (24), the end trim
is its duration (72 → 60, so source [24,84)), and the 12-frame black gap is a native
`Gap` item in the sequential video track. Total duration `RationalTime(144, 24)` survived
the edit (**observed**). Music [0,144), shared `cafe@7` metadata, note on `u2` only and
opaque `vendor.extra` on `u2` only all survived (**observed**). Decoded black frames were
not rendered and are **unrun**; only the `Gap` item is observed. The serialized `u2`
clip carries, abridged:

```json
{"OTIO_SCHEMA": "Clip.2",
 "metadata": {"astrid_ocd2a": {"definition_id": "cafe", "definition_revision": 7, "note": "two visits", "use_id": "u2"},
              "vendor.extra": {"k": [0, false, "é"]}},
 "name": "Café", "source_range": {"start_time": {"value": 24, "rate": 24},
                                  "duration": {"value": 60, "rate": 24}}}
```

### Convention limits (observed probes)

- **Smallest failing example:** pointing `u2` at `media/cafe-plate.rev8.mov` while its
  metadata still claims `cafe` revision 7 reloads with no error (**observed**, probe A
  below). OTIO has no shared-definition identity to conflict; OCD-2's
  `DEFINITION_CONFLICT` would be a hand-written convention check, not native behaviour.
- Setting `u2` `source_range` duration to 200 frames against a 96-frame
  `available_range` was accepted without error (**observed**, probe B).
- Duplicating `use_id` `u2` on both clips reloads without error (**observed**, probe C).
- After a JSON round trip the two plate references are distinct objects with equal URLs
  (**observed**, probe D); there is no shared reference to edit once. Changing the
  shared plate in both uses therefore means editing both clips under convention
  (hand-work).
- Both clips are named `Café` (**observed**); OTIO offers no native ambiguous-name
  refusal, and display-name selection was not expressed as an edit here (**unrun** as a
  refusal).
- The 288,000-sample score length is metadata convention (**hand-work**); OTIO carries
  only the 144-frame `@24` range, and no basis/stale check guards the edit (**unrun**).

### OTIO reproduction snippets

Save each block under the name shown, run with the environment above in order, each in
its own process. No other files are needed.

Save as `otio_before.py`, then run `python3.12 otio_before.py`:

```python
import opentimelineio as otio
from opentimelineio import opentime as ot
from pathlib import Path

FPS = 24
def tr(start_f, dur_f):
    return ot.TimeRange(start_time=ot.RationalTime(start_f, FPS), duration=ot.RationalTime(dur_f, FPS))

plate = otio.schema.ExternalReference(target_url="media/cafe-plate.rev7.mov", available_range=tr(0, 96))
score_ref = otio.schema.ExternalReference(target_url="media/cafe-score.s16le", available_range=tr(0, 144))
u1 = otio.schema.Clip(
    name="Café", media_reference=plate, source_range=tr(24, 72),
    metadata={"astrid_ocd2a": {"use_id": "u1", "definition_id": "cafe", "definition_revision": 7}},
)
u2 = otio.schema.Clip(
    name="Café", media_reference=plate, source_range=tr(24, 72),
    metadata={"astrid_ocd2a": {"use_id": "u2", "definition_id": "cafe",
                               "definition_revision": 7, "note": "two visits"},
              "vendor.extra": {"k": [0, False, "é"]}},
)
score = otio.schema.Clip(
    name="score", media_reference=score_ref, source_range=tr(0, 144),
    metadata={"astrid_ocd2a": {"use_id": "score", "sample_rate_hz": 48000,
                               "channels": 2, "samples_per_channel": 288000}},
)
video = otio.schema.Track(name="picture", kind=otio.schema.TrackKind.Video)
video.extend([u1, u2])
audio = otio.schema.Track(name="music", kind=otio.schema.TrackKind.Audio)
audio.append(score)
tl = otio.schema.Timeline(name="Café twice", metadata={"astrid_ocd2a": {"basis": "C0", "fps": 24}})
tl.tracks.extend([video, audio])

out = Path("/tmp/ocd2a-repro"); out.mkdir(parents=True, exist_ok=True)
otio.adapters.write_to_file(tl, str(out / "cafe-before.otio"))
print("timeline duration:", tl.duration())
for item in video:
    md = item.metadata.get("astrid_ocd2a", {})
    print(f"  {md.get('use_id')} source=[{item.source_range.start_time.value:g},+{item.source_range.duration.value:g}) "
          f"note={md.get('note', '<absent>')!r} vendor.extra={item.metadata.get('vendor.extra')!r}")
for item in audio:
    print(f"  score source=[{item.source_range.start_time.value:g},+{item.source_range.duration.value:g})")
```

Save as `otio_after.py`, then run `python3.12 otio_after.py`:

```python
import opentimelineio as otio
from opentimelineio import opentime as ot

FPS = 24
tl = otio.adapters.read_from_file("/tmp/ocd2a-repro/cafe-before.otio")
video = tl.tracks[0]
u2 = next(item for item in video
          if isinstance(item, otio.schema.Clip)
          and item.metadata.get("astrid_ocd2a", {}).get("use_id") == "u2")
print("before u2 source_range:", u2.source_range)
u2.source_range = ot.TimeRange(start_time=u2.source_range.start_time,
                               duration=ot.RationalTime(60, FPS))
video.append(otio.schema.Gap(duration=ot.RationalTime(12, FPS)))
otio.adapters.write_to_file(tl, "/tmp/ocd2a-repro/cafe-after.otio")
print("after u2 source_range:", u2.source_range)
print("video items:", [(type(i).__name__, i.name, i.source_range.duration.value) for i in video])
print("timeline duration:", tl.duration())
```

Save as `otio_reopen.py`, then run `python3.12 otio_reopen.py`:

```python
import opentimelineio as otio

tl = otio.adapters.read_from_file("/tmp/ocd2a-repro/cafe-after.otio")
print("timeline:", tl.name, "duration:", tl.duration())
for t in tl.tracks:
    print(f"track {t.name!r} kind={t.kind}")
    pos = 0.0
    for item in t:
        dur = item.source_range.duration.value
        md = item.metadata.get("astrid_ocd2a", {}) if hasattr(item, "metadata") else {}
        ref = getattr(item, "media_reference", None)
        url = ref.target_url if ref is not None and hasattr(ref, "target_url") else None
        print(f"  [{pos:g},{pos+dur:g}) {type(item).__name__} name={item.name!r} use_id={md.get('use_id')} "
              f"def={md.get('definition_id')}@{md.get('definition_revision')} note={md.get('note', '<absent>')!r} "
              f"source=[{item.source_range.start_time.value:g},+{dur:g}) frames url={url} "
              f"vendor.extra={item.metadata.get('vendor.extra') if hasattr(item, 'metadata') else None}")
        pos += dur
    print(f"  track total frames: {pos:g}")
```

Save as `otio_fail.py`, then run `python3.12 otio_fail.py`:

```python
import copy
import opentimelineio as otio
from opentimelineio import opentime as ot

FPS = 24
base = otio.adapters.read_from_file("/tmp/ocd2a-repro/cafe-before.otio")

def find(tl, use_id):
    for item in tl.tracks[0]:
        if isinstance(item, otio.schema.Clip) and item.metadata.get("astrid_ocd2a", {}).get("use_id") == use_id:
            return item
    return None

# A. Divergent shared definition: u2 points at rev8 file, metadata still claims cafe@7.
tl = copy.deepcopy(base)
find(tl, "u2").media_reference.target_url = "media/cafe-plate.rev8.mov"
tl2 = otio.adapters.read_from_string(otio.adapters.write_to_string(tl))
u2r = find(tl2, "u2")
print("A divergent definition: reloaded without error; u2 url =", u2r.media_reference.target_url,
      "metadata def =", u2r.metadata["astrid_ocd2a"])
# B. Trim beyond available range (96 frames available; ask for 200 from 24).
tl = copy.deepcopy(base)
try:
    find(tl, "u2").source_range = ot.TimeRange(start_time=ot.RationalTime(24, FPS),
                                               duration=ot.RationalTime(200, FPS))
    print("B out-of-range trim: accepted without error; source_range =", find(tl, "u2").source_range,
          "available =", find(tl, "u2").media_reference.available_range)
except Exception as exc:
    print("B out-of-range trim: raised", type(exc).__name__, exc)
# C. Duplicate stable use_id.
tl = copy.deepcopy(base)
find(tl, "u1").metadata["astrid_ocd2a"]["use_id"] = "u2"
tl2 = otio.adapters.read_from_string(otio.adapters.write_to_string(tl))
print("C duplicate use_id: reloaded without error; use_ids =",
      [i.metadata.get("astrid_ocd2a", {}).get("use_id") for i in tl2.tracks[0] if isinstance(i, otio.schema.Clip)])
# D. Shared reference identity across serialization.
tlr = otio.adapters.read_from_string(otio.adapters.write_to_string(base))
a, b = find(tlr, "u1"), find(tlr, "u2")
print("D same python object after JSON round trip:", a.media_reference is b.media_reference,
      "equal urls:", a.media_reference.target_url == b.media_reference.target_url)
```

## Hand-edited text sketch

A five-line hand sketch, written before the edit (**hand-work** throughout; no parser,
validator or engine was built or run for this representation). Note and opaque value sit
on the `u2` line only; the `u1` line carries neither.

```text
timeline cafe-twice basis=C0 fps=24 audio=48000Hz
definition cafe rev=7 plate=media/cafe-plate.rev7.mov frames=96
use u1 name="Café" def=cafe@7 at=[0,72) source=[24,96)
use u2 name="Café" def=cafe@7 at=[72,144) source=[24,96) note="two visits" vendor.extra={"k":[0,false,"é"]}
track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

### Manual steps

1. Wrote the before sketch above by hand.
2. Copied it to a separate after file with `cp`.
3. Hand-edited the after file: on the `u2` line changed `at=[72,144)` to `at=[72,132)`
   and `source=[24,96)` to `source=[24,84)` (144 − 12 = 132 and 96 − 12 = 84, hand
   arithmetic), leaving `def=cafe@7`, `note` and `vendor.extra` untouched; inserted one
   new line `gap picture at=[132,144) black` after the `u2` line. No other line was
   touched; in particular the `u1` line still carries no note and no opaque value.
4. Verified in separate shell commands: `diff -u` of before/after, `cat` of the after
   file, and `grep -c` counts for `use u2`, `vendor.extra` and `two visits` in both
   files, plus a duplicate-`u2` probe on a third scratch copy.

### After (observed diff; edited values are hand-work)

```diff
 use u1 name="Café" def=cafe@7 at=[0,72) source=[24,96)
-use u2 name="Café" def=cafe@7 at=[72,144) source=[24,96) note="two visits" vendor.extra={"k":[0,false,"é"]}
+use u2 name="Café" def=cafe@7 at=[72,132) source=[24,84) note="two visits" vendor.extra={"k":[0,false,"é"]}
+gap picture at=[132,144) black
 track music use score at=[0,144) source=[0,288000) samples/channel asset=media/cafe-score.s16le
```

The diff shows exactly one changed line and one added line (**observed**); the `u1` line
and the music line are byte-identical in both files (**observed** by `grep` on both
paths, counts 1 each for `use u2`, `vendor.extra` and `two visits`). A fresh reader
recomputes frames 71/72/131/132 from the printed ranges by hand: 95, 24, 83, black
(**hand-work**). Nothing checks the arithmetic, the `at`/`source` consistency, or the
gap: inserting a duplicate `use u2` line into a third scratch copy left
`grep -c 'use u2'` at 2 with no refusal available (**observed** — there is no checker to
refuse). Selecting by name `Café` returns both lines to a hand reader (**hand-work**);
ambiguity is visible only because both lines are printed.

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
| Note + opaque on `u2` only | retained in bundle placements; sheets show neither | native metadata JSON round trip | hand text retained on `u2` line |
| Total duration [0,144) | observed slots/score end 6.0 s | observed `RationalTime(144, 24)` | hand ranges |
| Name-only selection | refused shape: `# ref` required | no refusal (convention) | hand reader sees both |
| Divergent shared definition | unrun on synthetic bundle | silently accepted (observed) | undetected (hand) |

Reading of the table:

- The exact bounded edit is **native in OTIO** (trim plus `Gap`) and **refused in the
  Astrid sheet** for an occurrence clip, where the accepted hold edit records a placed
  shortening whose source window no longer matches the hold (**observed** both).
- **Shared identity** is the inverse: the Astrid bundle keeps one mapped definition
  revision for both uses (**observed**), while OTIO carries it only as convention
  metadata over duplicated references, so divergence is silent (**observed**).
- **Note and opaque data** survive in both machine formats on the second use only
  (**observed**), but Astrid sheet text alone drops both from view (**observed**);
  reopening needs the retained bundle.
- The sketch expresses every required fact (**hand-work**) and checks none of them
  (**observed** duplicate-ID copy).

## How a fresh reader repeats this

This file plus the pinned dependencies is sufficient; no scratch files are needed.

- **Astrid:** check out Agent `3bff5f5…` and Runtime `958814b…` as siblings, save the
  three blocks in [Astrid reproduction snippets](#astrid-reproduction-snippets), and run
  them in order from the Agent checkout, each in its own process, with
  `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:../astrid-runtime:../astrid-runtime/tests`
  and the checkout `.venv` interpreter. Expected observed lines: placement `occ-1` with
  note and opaque absent beside `occ-2` with both present; the full before sheet (both
  track bindings); `SheetError` on the partial-sheet excerpt; `CommandError` on the
  full-sheet trim; one `clip.set` command on the hold edit; and the reopened sheet with
  `trim=1.0..4.0 hold=2.5` on `occ-2` beside `hold=3.0` on `occ-1`, with
  `music unchanged: True` and the placement checks above.
- **OTIO:** with the isolated 0.18.1 install on `python3.12`
  (`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/scratch/otio`), save the four blocks
  in [OTIO reproduction snippets](#otio-reproduction-snippets) and run them in order,
  each in its own process. Expected lines are the reopen block above, including
  `RationalTime(144, 24)`, note absent on `u1` and present on `u2`, and `vendor.extra`
  on `u2` only, plus probe lines A–D from `otio_fail.py`.
- **Sketch:** write the five before lines, copy, make the two hand edits and one line
  insertion in [Manual steps](#manual-steps-2), then `diff -u` the pair. The diff must
  show one changed line and one added line only.

Generated files (`bundle-before.json`, `bundle-after-hold.json`, `cafe-before.otio`,
`cafe-after.otio`) are disposable outputs of the snippets under `/tmp/ocd2a-repro`; they
are not committed.

## Limits and unrun cases

- No decoded frames or audio in any representation: labels 95/24/83/black and the
  288,000-sample identity are hand-derived from ranges, not rendered output (**unrun**).
  Astrid hold shortening claims no native placement trim and no observed black frames.
- Astrid: source-assembled pins only, no installed tuple; no provider `dry_run` commit
  on the synthetic bundle (local `preview` execution only); renderer precedence between
  `hold` and the retained trim window **unrun**; stale-basis and shared-definition
  replacement (rev 8 follower/pinned variants from OCD-2/OCD-3) **unrun** on the
  synthetic bundle. Registry media IDs are scratch declarations; no bytes were digested
  or matched, so digest-pin behaviour is **unrun** here.
- OTIO: `otio_json` only in the sampled install; AAF/EDL/XML export **unrun**;
  stale-basis refusal and name-ambiguity refusal have no native mechanism and were
  **unrun** as refusals; sample-accurate music identity is metadata convention, not
  verified audio. No asset digest pin is carried, so pin checking is **unrun**.
- Sketch: no parser, validator or refusal exists; every value is hand-work. Duplicate-ID
  and arithmetic probes showed absence of checks, not a tested refusal.
- OCD-3 choices C1–C8 are tracked as **unrun** where this comparison does not demonstrate
  them, with no new machinery proposed: C1 locator/pin orthogonality vs disjoint kinds,
  C2 absolute-path validity, C3 cross-scope reporting (“why this asset?”), C4
  missing-digest publication/render blocking, C5 managed-ID opacity, C6 in-document vs
  catalog family default (moving the default as a text edit), C7 role/capacity
  refuse-vs-clamp on a shorter revision, C8 authorized-root/symlink host policy. Only
  slices were touched: stable IDs, shared `cafe@7` identity and opaque preservation.
- OCD-4 questions are likewise **unrun** here: omitted default vs explicit zero, false,
  null or empty list; exact dependency/digest pins through a local edit; named vs
  positional bindings; and the `UNSUPPORTED_VERSION`, `ADAPTER_UNAVAILABLE`,
  `MISSING_DIGEST` and `EXECUTION_DENIED` diagnostics. No producer was executed.
- Independently sampled mains and missing-install flags from OCD-1 carry over unchanged.

## Proof

Focused proof for this card is the three-way comparison above on the same Café twice
input and bounded trim: both uses, source offset 24, stable IDs, shared identity, the
12-frame gap position, unchanged score, note and opaque data on the second use only,
and total duration checked independently per representation, with the smallest failing
examples attached (Astrid partial-sheet `SheetError` and full-sheet trim `CommandError`;
OTIO divergent-definition silent reload) and fresh-process reopens for the Astrid
preview bundle and the OTIO after file. Native behaviour, conventions, refusals and
losses are recorded separately, manual steps are recorded per representation, every
unrun case is marked above, and the executable snippets let a fresh reader reproduce
each result from this file alone. No grammar, engine or adapter is selected by this
record.

Local docs checks for this file (venue check only; the records PR documentation-tests
shards are the proof venue, so a local pass is not the proof):

```bash
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_check_docs.py
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_document_structure.py
```
