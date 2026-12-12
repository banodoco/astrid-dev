# OCD-5a — Can a shared Café shot change without moving its pinned use?

12 December 2026 · [Plan 129 tasks](../tasks.md) · [Café twice](../acceptance.md#café-twice) · [OCD-5 baseline](https://github.com/banodoco/astrid-dev/blob/becf9b9f63c012f191380857c689302a2d445a34/plans/129-open-creative-documents/evidence/ocd-5.md) · [RS1 choice rule](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7646856482)

**Prefer the constrained OpenTimelineIO (OTIO) profile for the three operations tested.** Both candidates passed. OTIO stored the film and each revision once in one file. Pinning, trimming and advancing the default required the same number of independently authored changes in each. That meets RS1's reuse condition. The final editable JSON file took 881 bytes versus 14,880 for OTIO. JSON was also quicker to verify locally and has fewer places to keep clocks consistent during a raw text edit.

OCD-5 had to skip u1 manually when replacing a shared source. This trial stores the decision explicitly. In the OTIO file both picture URLs **still read `#cafe` after the advance**. A profile reader can explain why they now request different plates. Stock OTIO alone cannot. Keep one authoritative model and test a small editable view that preserves the selectors and untouched data. Require loss reporting and refuse ambiguous reimport across the profile boundary. If the profile needs a parallel document or independently synchronized authoring facts, keep OTIO for interchange. If both representations lose intent, revisit the design before building. This is evidence for OCD-6. It settles no grammar, engine, stewardship or release decision.

## Independent readback

The writers started with both uses following the same definition. Each reopened the preceding snapshot between changes. A separate reader in another process used the two reading instructions and Python's standard JSON parser, without either writer, their validators or the OTIO runtime. It indexed **all** revisions before resolving uses. It compared typed values recursively, ignoring object order and retaining array order, missing keys and the distinction between 0 and false. I regenerated both sets and repeated the independent readback. All ten input hashes matched. The normalized fields below agreed at every valid step, with no other changed paths.

The four valid snapshots share these properties.

- Input basis C0 throughout, 24/1 fps, picture and film [0,144), one picture layer and parallel music. Each track starts at zero and plays its children in sequence. All intervals are half-open. The film name `Café twice` exists only in OTIO.
- Both clips are named Café. Resolve by track and use ID. Their nested IDs are `picture/u1/plate` and `picture/u2/plate`. Each enters `cafe` at 24 and plays at 1×. Source end is in-point plus placed duration. For a frame f, request 24 + f − placement start.
- Revision 7 has one Video track with one plate A at local [0,96), `media/cafe-plate.rev7.mov`. Advance adds revision 8 with the same geometry, B at `media/cafe-plate.rev8.mov`. The complete parsed body of 7 and complete music track each stayed equal to their own originals in both formats.
- Only u2 has the note `two visits` and opaque `vendor.extra` value `{"k":[0,false,"é"]}`. Both remained on u2. No such keys on u1.
- Music `score` selects S, `media/cafe-score.s16le`, stereo signed 16-bit little-endian PCM declared at 48,000 Hz. Output [0,144) maps to [0,288000) samples per channel, 2,000 per frame. The gap still requests samples [264000,288000).

| Snapshot | Catalog and default | u1 selector → effective | u2 selector → effective | u2 output ← source | Black |
| --- | --- | --- | --- | --- | --- |
| Before | 7, default 7 | follow, inherit → 7 A | follow, inherit → 7 A | [72,144) ← [24,96) | none |
| Pinned | 7, default 7 | 7, A → 7 A | follow, inherit → 7 A | [72,144) ← [24,96) | none |
| Trim | 7, default 7 | 7, A → 7 A | follow, inherit → 7 A | [72,132) ← [24,84) | [132,144) |
| Advance | 7 and 8, default 8 | 7, A → 7 A | follow, inherit → 8 B | [72,132) ← [24,84) | [132,144) |

**u1 always requests A [24,96) at [0,72).** Pinning changes intent without changing a single frame request. The trim changes only u2 and exposes black. The advance changes the effective source of u2 without rewriting either placement. A revision pin and member selection are separate decisions. Neither locks media bytes.

| Film frame | Before and pinned | Trim | Advance | First score sample per channel |
| ---: | --- | --- | --- | ---: |
| 71 | u1 A95 | u1 A95 | u1 A95 | 142000 |
| 72 | u2 A24 | u2 A24 | u2 B24 | 144000 |
| 131 | u2 A83 | u2 A83 | u2 B83 | 262000 |
| 132 | u2 A84 | black | black | 264000 |

## What each format supplies

Count six shared rule groups by meaning. The JSON reading instructions group them into six steps, the OTIO instructions into seven. OTIO adds four specific mapping conventions to its native objects. Assign roles by collection position, reserve typed `metadata.p` fields, interpret local `#` URLs as definition links and use the plate reference's `name` for member identity. These counts describe the instructions. They do not measure implementation effort.

| Rule group | Editable JSON | OTIO 0.18.1 profile |
| --- | --- | --- |
| Identity and scope | Versioned object, track keys, unique use IDs, repeated names allowed | Native Timeline and tracks, scoped `p.use` by convention |
| Placement and gap | Sum `frames`, explicit black gap | Native Clip ranges, track order and Gap. Black fill depends on this sole layer |
| Revision and conflict | Index versions by definition and revision. Resolve `follow` from default | Native SerializableCollection with Timeline first and Stack bodies after it. Profile checks keys and resolves `#cafe` through `p.rev` and defaults |
| Member and bounds | Absent member inherits. Explicit member must match the selected plate | Profile maps `inherit` or explicit member to the selected Stack. Native ranges and transforms within it. Check containment explicitly |
| PCM | Convert score frames with sampleHz / fps | Native Audio track and sample-rate range. Profile supplies S and PCM meaning |
| Annotations | Preserve typed JSON, patch unique spans | Native metadata carries typed values. Profile assigns use-local meaning, with opaque data outside `p` |

No flattened export ran. An ordinary OTIO reader can open the collection, place the clips and see the gap. It cannot infer the selected body, pin, black output or conflict policy. No interchange claim follows from native deserialization.

### Exact edits and duplicated facts

Let `P` stand for `/children/0/tracks/children/0/children` in OTIO and `D` for `/definitions/cafe` in JSON. Indices below describe the observed diff. Selection used IDs. Count each changed leaf or newly inserted subtree as one logical path.

| Step | JSON paths | OTIO paths |
| --- | --- | --- |
| Pin u1 | `/picture/0/revision` follow → 7, add `/picture/0/member` A | `P/0/metadata/p/rev` follow → 7, `P/0/metadata/p/member` inherit → A |
| Trim u2 | `/picture/1/frames` 72 → 60, add `/picture/2` gap 12 | `P/1/source_range/duration/value` 72 → 60, add `P/2` Gap 12 |
| Advance | add `D/versions/1` B@8, `D/default` 7 → 8 | add `/children/2` B@8, `/metadata/p/defaults/cafe` 7 → 8 |
| Conflict from advance | add `D/versions/2` B claiming 7 | add `/children/3` B claiming 7 |

Both have two logical changes per successful step and **zero additional copies** to maintain of a revision body, follower's resolved revision or member, source end or converted score length. A default is movable independently of the revision it names. Each use owns its label, in-point and duration. The gap length is authored separately in both. The OTIO writer supplies schema tags, defaults and units for inserted ranges.

**Clock edits change the comparison.** JSON declares each clock once. OTIO stores root fps plus 6, 6, 8, 10 picture rate fields across the valid stages and two PCM rates throughout. That is 7, 7, 9, 11 extra rate locations relative to one per clock. None of the three operations edits an existing rate. A raw edit changing both clocks must keep those locations consistent under this profile. Counting each repeated literal as a manually maintained fact would favor JSON. The reuse recommendation assumes the writer constructs ranges and the profile checks rates.

## Failed and misleading cases

- **Conflicting revision.** Starting from advance, append B's body and locator with revision number 7. Keep default 8 and the real 8. The reader and both trial validators reported `DEFINITION_CONFLICT` at `cafe@7` before resolving the film. Claims were A and B at `D/versions/0` and `D/versions/2`, or `/children/1` and `/children/3`. The JSON diagnostic also named affected `picture/u1`. Stock OTIO opened the four children.
- **Identical duplicate.** Separately append an exact copy of A@7 instead. Stock OTIO opened this too. The JSON trial validator returned `DUPLICATE_ID` and the OTIO profile returned `DEFINITION_CONFLICT`. The independent reader rejected the OTIO repeat and accepted the JSON repeat, which the JSON reading instructions left unspecified. Require unique keys and distinguish identical repeats from conflicting bodies in any common diagnostic contract.
- **Wrong placement.** On copies of advance, give u1 60 frames and u2 72, leaving the trailing gap. Both still span 144. The independent reader recovered [0,60) and [60,132), with B35, B36, B95 and black at the four probes. The JSON shape and range check accepted this valid but unintended edit. Checking IDs, starts and expected paths catches it.
- **Other mutations.** In separate copies set u1's ID to u2, its member to B under 7, or its duration to 73 (source end 97). The independent reader refused all three in both formats. Both trial indexes caught the duplicate ID. JSON also reported a member failure and `RANGE_EXCEEDS_MEMBER`. OTIO fixture assertions on expected state fired first on the latter two. They supply no general diagnostic guarantee.
- **Trial corrections.** The first JSON patch failed because it expected the wrong line suffix. The corrected insertion follows the unique u2 line. OTIO `TimeRange.contains(TimeRange)` returned false for [0,96) containing [24,96) at 24 fps. I reproduced that result and confirmed the same check returned true for [24,95). Use `lo <= start < end <= hi` on these integer ticks. The first independent pass encountered incomplete score fields, a missing nested use ID and differently staged conflicts. A read during revision hit a missing channels key. The final rerun used explicit plate identity, S and PCM, and both conflicts branching from advance. Only corrected inputs are counted below.

## Size and time to a verified diff

Values in each pair are JSON / OTIO. Scalar counts include nulls, schema tags and defaults, excluding object keys. Changed scalars expand each insertion. Compact sizes use UTF-8 after Python JSON load and dump with `ensure_ascii=False, separators=(',', ':')` and no final newline. The original sizes include the writers' formatting.

| Stage | File bytes | Compact bytes | Stored scalars | Changed scalars |
| --- | ---: | ---: | ---: | ---: |
| Before | 716 / 11085 | 577 / 3331 | 32 / 121 | — |
| Pinned | 724 / 11072 | 583 / 3318 | 33 / 121 | 2 / 2 |
| Trim | 760 / 12161 | 611 / 3604 | 35 / 132 | 3 / 12 |
| Advance | 881 / 14880 | 713 / 4470 | 40 / 163 | 6 / 32 |
| Conflict | 1002 / 17599 | 815 / 5336 | 45 / 194 | 5 / 31 |

The original harness ran five sequential trials per arm using Python 3.12.14 and monotonic `perf_counter_ns`. All times are milliseconds. Each trial times a fresh editor process doing all three edits and a fresh verifier reopening all four valid files and checking typed paths and expected states. The combined median uses paired totals. Verifier stdout was 825 / 1006 bytes with different report shapes.

| Arm | Five combined times (ms) | Median edit | Median verify | Median combined |
| --- | --- | ---: | ---: | ---: |
| JSON | 57.820, 45.632, 49.106, 47.434, 44.672 | 22.716 | 24.718 | 47.434 |
| OTIO | 226.685, 229.585, 179.655, 182.143, 185.671 | 90.557 | 95.794 | 185.671 |

Startup, imports, file operations and captured output are included. No cache flush. Each writer shared helpers with its own timed verifier. OTIO used native range operations and parsed JSON for diffs. The JSON patcher depends on this exact layout. These are different workloads on tiny fixtures. Setup, negative controls, independent interpretation, human effort and media work are excluded. The independent replay confirms results separately. No general speed, usability or arbitrary lossless editing claim.

## Reproduce the snapshots

In an empty directory save the JSON as `before.json` (UTF-8, LF including the last line), then the Python blocks as `make.py` and `read.py`. Use Python 3.12 with OpenTimelineIO 0.18.1 for the writer. Run `python3.12 -B make.py` then `python3.12 -B read.py` with assertions enabled. These short reproductions target the exact files and readback, independently of the original timing harness. The reader needs only the standard library. The ten hashes below also catch changes to formatting and untouched metadata.

```json
{
  "profile": "cafe-trial/1", "basis": "C0",
  "clock": {"fps": [24,1], "sampleHz": 48000},
  "definitions": {
    "cafe": {
      "default": 7,
      "versions": [
        {"revision": 7, "picture": [{"id": "plate", "member": "A", "file": "media/cafe-plate.rev7.mov", "frames": 96}]}
      ]
    }
  },
  "picture": [
    {"id": "u1", "name": "Café", "definition": "cafe", "revision": "follow", "in": 24, "frames": 72},
    {"id": "u2", "name": "Café", "definition": "cafe", "revision": "follow", "in": 24, "frames": 72, "note": "two visits", "vendor.extra": {"k":[0,false,"é"]}}
  ],
  "music": [
    {"id": "score", "member": "S", "file": "media/cafe-score.s16le", "pcm": "stereo-s16le", "frames": 144}
  ]
}
```

### Writer

```python
from pathlib import Path
import opentimelineio as o

assert o.__version__ == '0.18.1'
S, T = o.schema, o.opentime.RationalTime

def span(start, length, rate=24):
    return o.opentime.TimeRange(T(start, rate), T(length, rate))

def body(rev, member):
    file = 'media/cafe-plate.rev' + ('7' if member == 'A' else '8') + '.mov'
    ref = S.ExternalReference(file, span(0, 96))
    ref.name = member
    plate = S.Clip(media_reference=ref, metadata={'p': {'use': 'plate'}})
    return S.Stack(children=[S.Track('picture', [plate])],
                   metadata={'p': {'id': 'cafe', 'rev': rev}})

def snapshot(name, doc):
    o.adapters.write_to_file(doc, name + '.otio')
    return o.adapters.read_from_file(name + '.otio')

clips = []
for uid in ('u1', 'u2'):
    md = {'p': {'use': uid, 'rev': 'follow', 'member': 'inherit'}}
    if uid == 'u2':
        md['p']['note'] = 'two visits'
        md['vendor.extra'] = {'k': [0, False, 'é']}
    clips.append(S.Clip('Café', S.ExternalReference('#cafe'), span(24, 72), metadata=md))
audio = S.ExternalReference('media/cafe-score.s16le', span(0, 288000, 48000))
score = S.Clip('score', audio, metadata={'p': {'use': 'score', 'member': 'S', 'pcm': 'stereo-s16le'}})
film = S.Timeline('Café twice', [S.Track('picture', clips), S.Track('music', [score], kind='Audio')])
md = {'p': {'profile': 1, 'basis': 'C0', 'fps': 24, 'defaults': {'cafe': 7}}}
d = snapshot('before', S.SerializableCollection(children=[film, body(7, 'A')], metadata=md))
pin, = [c.metadata['p'] for c in d[0].tracks[0] if c.metadata['p']['use'] == 'u1']
pin['rev'], pin['member'] = 7, 'A'
d = snapshot('pinned', d)
second, = [c for c in d[0].tracks[0] if c.metadata['p']['use'] == 'u2']
assert second.range_in_parent() == span(72, 72)
second.source_range = span(24, 60)
d[0].tracks[0].append(S.Gap(duration=T(12, 24)))
d = snapshot('trim', d)
d.append(body(8, 'B'))
d.metadata['p']['defaults']['cafe'] = 8
d = snapshot('advance', d)
d.append(body(7, 'B'))
assert len(snapshot('conflict', d)) == 4

def patch(old, new, marker, change):
    text = Path(old + '.json').read_text(encoding='utf8')
    line, = [s for s in text.splitlines() if marker in s]
    Path(new + '.json').write_bytes(text.replace(line, change(line)).encode())

patch('before', 'pinned', '"u1"', lambda s: s.replace('"follow"', '7, "member": "A"'))
patch('pinned', 'trim', '"u2"', lambda s: s.replace('"frames": 72', '"frames": 60')
      + ',\n    {"gap": "black", "frames": 12}')
b = '{"revision": 8, "picture": [{"id": "plate", "member": "B", "file": "media/cafe-plate.rev8.mov", "frames": 96}]}'
patch('trim', 'advance', '"revision": 7, "picture"', lambda s: s + ',\n        ' + b)
p = Path('advance.json')
p.write_bytes(p.read_bytes().replace(b'"default": 7', b'"default": 8'))
patch('advance', 'conflict', '"revision": 8, "picture"', lambda s: s + ',\n        ' + b.replace('8', '7', 1))
```

### Reader

Use the active reference, index revisions before selecting either use, then sum durations and compare the rows to the tables. The narrow reader below checks these exact documents. It refuses repeated keys in the revision index. The identical-copy behavior of the original independent reader is described above.

```python
from pathlib import Path
from hashlib import sha256
import json

def ref(c):
    return c['media_references'][c['active_media_reference_key']]

def span(r, rate):
    a, n = r['start_time'], r['duration']
    assert a['rate'] == n['rate'] == rate
    return a['value'], n['value']

def read(d, native):
    if native:
        assert d['metadata']['p']['fps'] == 24
        default = d['metadata']['p']['defaults']['cafe']
        picture, music = d['children'][0]['tracks']['children']
        bodies = d['children'][1:]
        uses = picture['children']
    else:
        c = d['definitions']['cafe']
        default, bodies, uses, music = c['default'], c['versions'], d['picture'], d['music']
    catalog = {}
    for body in bodies:
        if native:
            key = body['metadata']['p']
            assert key['id'] == 'cafe'
            rev = key['rev']
            plate = body['children'][0]['children'][0]
            assert plate['metadata']['p']['use'] == 'plate'
            a = ref(plate)
            assert span(a['available_range'], 24) == (0, 96)
            member, file = a['name'], a['target_url']
        else:
            rev = body['revision']
            plate, = body['picture']
            assert plate['id'] == 'plate' and plate['frames'] == 96
            member, file = plate['member'], plate['file']
        if rev in catalog:
            assert file == 'media/cafe-plate.rev8.mov'
            return ('DEFINITION_CONFLICT', rev, catalog[rev], member, default)
        assert file == f'media/cafe-plate.rev{rev}.mov'
        catalog[rev] = member
    assert catalog == ({7:'A'} if default == 7 else {7:'A', 8:'B'})
    m, = music['children'] if native else music
    if native:
        assert span(ref(m)['available_range'], 48000) == (0, 288000)
        assert ref(m)['target_url'] == 'media/cafe-score.s16le'
        assert m['metadata']['p'] == dict(use='score', member='S', pcm='stereo-s16le')
    else:
        assert d['clock'] == dict(fps=[24,1], sampleHz=48000)
        assert m == dict(id='score', member='S', file='media/cafe-score.s16le',
                         pcm='stereo-s16le', frames=144)
    rows, at = [], 0
    for u in uses:
        if native:
            start, n = span(u['source_range'], 24)
            gap = u['OTIO_SCHEMA'] == 'Gap.1'
        else:
            start, n, gap = u.get('in'), u['frames'], u.get('gap') == 'black'
        end = at + n
        if gap:
            rows.append(('black', at, end))
        else:
            meta = u['metadata'] if native else u
            p = meta['p'] if native else u
            uid, sel = (p['use'], p['rev']) if native else (p['id'], p['revision'])
            assert u['name'] == 'Café' and 0 <= start < start+n <= 96
            assert (ref(u)['target_url'] == '#cafe' if native else u['definition'] == 'cafe')
            if uid == 'u2':
                assert p['note'] == 'two visits'
                assert json.dumps(meta['vendor.extra'], ensure_ascii=False) == '{"k": [0, false, "é"]}'
            else:
                assert 'note' not in p and 'vendor.extra' not in meta
            rev = default if sel == 'follow' else sel
            choice = p.get('member', 'inherit')
            assert choice in ('inherit', catalog[rev])
            rows.append((uid, sel, choice, rev, catalog[rev], at, end, start, start+n))
        at = end
    assert at == 144
    return default, rows, json.dumps([bodies[0], music], sort_keys=True)

for ext in ('json', 'otio'):
    for i, stage in enumerate(('before', 'pinned', 'trim', 'advance', 'conflict')):
        data = Path(stage + '.' + ext).read_bytes()
        print(stage, ext, len(data), sha256(data).hexdigest())
        state = read(json.loads(data), ext == 'otio')
        if i == 4:
            assert state == ('DEFINITION_CONFLICT', 7, 'A', 'B', 8)
            continue
        default, rows, fixed = state
        if i == 0:
            initial = fixed
        assert fixed == initial and default == (8 if i == 3 else 7)
        pin = (7, 'A') if i else ('follow', 'inherit')
        expected = [('u1', *pin, 7, 'A', 0, 72, 24, 96),
                    ('u2', 'follow', 'inherit', default, 'B' if i == 3 else 'A',
                     72, 132 if i >= 2 else 144, 24, 84 if i >= 2 else 96)]
        if i >= 2:
            expected.append(('black', 132, 144))
        assert rows == expected
```

### SHA-256 of the exact snapshots

```text
572be46e3704d90871e32c003de9cfe8f6416cebb42deb29759e9ba861c3899a  before.json
59bc207926c2d497c3595e749cfb33a5f04e9a16ec73b2bd56d74fbd779027ba  pinned.json
60e5202b7559bc422356a10c5d11620069d394e47b37c127ca051f1e8e00f1b2  trim.json
23949ccfe642e44874016bf6a8ea2585f2be57b606451f0dbb74a2a32dcc1d9b  advance.json
4a92f33c853d5753303e22f5126cc5bd8603e6d73accd82237e02d7b95e8ec70  conflict.json
44e0058805021cb20f4a9b7596645882358984c872b5a59703cfaa697f80a0b9  before.otio
0e02fa05638602a42837f07ee68e4a50c56e9352eaa4c10d7924096a1df846fc  pinned.otio
875ad585ba1f346c4617e3d0517583a9909044ad5eea32e76a030eed22b35ac6  trim.otio
b1268f7b593c50d2792e7370ec403587034eee431da21bc3bad2f5159235367a  advance.otio
c5bc563e7b70397178343331ab875ee0130cca73b1f0e06a254ceb715a0f0d3e  conflict.otio
```

The snapshots contain synthetic declarations only. No media access or decoding, historical dependency freeze, producer execution, transactional edit proof, product compatibility, full conformance, publication or release. Local document tests check the record. The records PR documentation tests own hosted proof.
