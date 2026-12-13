# ARC-2 field evidence — authored data versus references

Plan 137 · [Tasks](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) ·
[Timeline fit lane brief](../../../releases/18/briefs/timeline-fit.md)

13 December 2026. Bases: Agent `f7efe996`, App `bf30631f`, Runtime `6887d5ff`,
Dev `dbb73fd9` (task base). This file pins the synthetic field cases for
ARC-2. ARC-3, ARC-4, ARC-4b, ARC-5, ARC-5a and ARC-6 consume these cases
without re-deriving them. Nothing here changes shipping code, a sharing
default, or installed behaviour. D1 in [inputs](../inputs.md#owner-decisions)
remains the sharing decision: referenced transcripts by default, additional
matching transcripts only by affirmative selection, and a documented complete
backup route.

Legacy observations this file regression-pins, from
[inputs](../inputs.md#planning-evidence): an isolated ZIP contained draft and
production transcript bodies despite zero associations; opaque JSON pointers
under `source` and `media` vanished while a sibling `destination` survived;
separate `transition` and `clipType` keys created phantom dependencies.

## The rule

A reference is recognised only at a declared location: an exact JSON pointer
in the saved timeline bundle, a declared key name at that parent, and the
declared value shape. The same key name, value shape, or words anywhere else
are authored data. Authored data is carried verbatim. It is never followed as
a locator, never inventoried as a dependency, never stripped as a machine
path, and never rewritten on import — even when its strings match ids that a
declared reference remaps beside it.

Only the namespace pinned below, `urn:arc2:examples:opaque`, is proven opaque
in these synthetic cases. Prose in a declared authored text slot, here
`/shots/0/notes`, is likewise authored data and is never parsed for keys.
A lookalike outside a proven-opaque position, whose shape mimics a declared
reference, is ambiguous and refuses under R3 below. Cleanup is positional:
a workstation path is removed only at a declared locator slot, and the
cleanup applies to the archive copy only. Export never mutates the saved
source project.

## Outcomes

| Outcome | Meaning |
| --- | --- |
| PRESERVE | The decoded value in the archive bundle, and after import, equals the source value. |
| CLEANUP | Declared locator slot only: the workstation path string appears nowhere in the archive, and the asset still resolves to its included media entry at the pinned digest. |
| REMAP | Import only: a declared reference takes the exact destination id in the remap table. |
| EXCLUDE | Not selected: no archive entry, no dependency, no remap. The selection preview counts it as excluded. |
| REFUSE | No export: no new archive is written, a prior destination file stays byte-identical, the source project is unchanged, and the diagnostic names the exact JSON pointer in the case. |

PRESERVE is semantic equality of the decoded JSON value. JSON key order and
whitespace in the written bundle are the writer's concern. Archive
comparisons ignore ZIP entry timestamps and compare entries by name and
bytes.

## Synthetic fixture

One saved bundle excerpt is the base case. Only the fields shown are pinned;
every other bundle field is outside ARC-2 and must pass through untouched.

```json
{
  "schema_version": 1,
  "shots": [
    {
      "id": "shot-arc2-0",
      "notes": "transition near clipTypeB refers to media-a",
      "effects": []
    },
    {
      "id": "shot-arc2-1",
      "effects": [
        {
          "id": "effect-arc2-real",
          "pack": "arc2.synthetic-pack",
          "kind": "transition"
        }
      ]
    }
  ],
  "assets": [
    {
      "id": "asset-arc2-a",
      "source": "/srv/arc2-fixtures/media-a.bin",
      "managedCopy": {
        "digest": "sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b",
        "entry": "media/asset-arc2-a.bin"
      }
    },
    { "id": "asset-arc2-b" },
    { "id": "asset-arc2-c" }
  ],
  "transcriptReferences": {
    "associations": [
      { "assetId": "asset-arc2-a", "documentId": "doc-arc2-ref" }
    ]
  },
  "extensions": {
    "urn:arc2:examples:opaque": {
      "source": "/shots/1",
      "media": "/assets/2",
      "destination": "/shots/0",
      "transition": "crossfade",
      "clipType": "note-only-clip",
      "transcriptReferences": {
        "associations": [
          { "assetId": "asset-arc2-a", "documentId": "doc-arc2-ref" }
        ]
      }
    }
  }
}
```

The only real local path in the fixture is the synthetic declared source
`/srv/arc2-fixtures/media-a.bin` at `/assets/0/source`. No opaque value is a
filesystem path. Workspace files beside the saved project are synthetic and
their exact bytes are pinned here, so a test can recreate them anywhere:

| File | Exact bytes | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Declared source and publication media for `asset-arc2-a` | `ARC2 declared managed copy\n` | 27 | `516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b` |
| Media for `asset-arc2-b` (unselected control) | `ARC2 synthetic media B\n` | 23 | `5d483804b806043396a23ac8009a598e843898237a46d0e02f2865ac6f98eeca` |
| Media for `asset-arc2-c` (unselected control) | `ARC2 synthetic media C\n` | 23 | `47a1d615a036078aa846c8e4062ee2fadab47d433c444c236a40209367de3e16` |
| `media/undeclared-extra.bin` (undeclared extra) | `ARC2 undeclared extra\n` | 22 | `609b6349eddb982b179d1ee5f9bb27616aea7ce68005a88e21043dcc17b833b1` |
| `doc-arc2-ref` transcript (referenced) | `{"schema":"media.transcript/v1","text":"referenced transcript body ARC2-REF"}\n` | 78 | `013d2e01f9a1884ea2ee94ed67dc47231d2a5fef31ddd45bf357dd48d4587948` |
| `doc-arc2-extra` transcript (unreferenced, explicit add) | `{"schema":"media.transcript/v1","text":"extra transcript body ARC2-EXTRA"}\n` | 75 | `07ee8a91e6257f41d1fa08356bb5f13fc71fc8ae4cdcca1a974db41dca489f5d` |
| `doc-arc2-draft` transcript (unreferenced control) | `{"schema":"media.transcript/v1","text":"draft transcript body ARC2-DRAFT"}\n` | 75 | `cb8c82d1149c04deee7ffe6e92854df113ce7804d12d2ea691263b13ca824a15` |
| `doc-arc2-prod` transcript (unreferenced control) | `{"schema":"media.transcript/v1","text":"production transcript body ARC2-PROD"}\n` | 79 | `db6e36a7c949b9dd3087c51f6d1e0e025e0c0e2cbdd2065358f622570e83620b` |

The declared source file, the publication media for `asset-arc2-a`, the
archive media entry, and the imported copy are one byte sequence. Archive and
publication media are identical by digest
`516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b` at every
stage. The undeclared extra file sits beside the managed copy in the same
media folder and is declared nowhere. In the fixture's selected publication,
only `asset-arc2-a` is in scope, through its declared managed copy and the
real transcript association. Assets `asset-arc2-b` and `asset-arc2-c` are
workspace controls outside the selected publication.

## Declared locations and legitimate effects

| Pointer | Declared shape | Legitimate effect |
| --- | --- | --- |
| `/transcriptReferences/associations/*` | Row with string `assetId` and string `documentId`, no other locator keys | The named transcript is referenced: selected by default (D1), collected, and remapped on import. |
| `/shots/*/effects/*` | Row with `id`, `pack`, `kind` | A real authored effect: inventoried as a pack dependency of the selected publication. A missing pack on the recipient is a visible missing resource, never a silent drop. |
| `/assets/*/source` | Synthetic absolute locator path string | Locator only: its file is the asset source. On export the path is cleaned up positionally and the included media entry carries the pinned digest. |
| `/assets/*/managedCopy` | `digest` (`sha256:` plus hex) and `entry` | Declares the approved managed copy of that asset's publication media and its archive entry. Membership is checked by digest before delivery. |
| `/shots/*/notes` | Plain text | Authored prose. Preserved. Never parsed for keys, effects, or paths. |

## Field pairs — read back

Each pair puts a declared twin beside an opaque twin with the same key name
or value shape. Location alone decides the outcome. The opaque namespace in
every opaque pointer below is `/extensions/urn:arc2:examples:opaque`.

### P1. Transcript association

| Twin | Location | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Declared | `/transcriptReferences/associations/0` | `{"assetId":"asset-arc2-a","documentId":"doc-arc2-ref"}` | PRESERVE. Its document `doc-arc2-ref` is selected by default. | REMAP to `{"assetId":"asset-arc2-a-dest","documentId":"doc-arc2-ref-dest"}`. |
| Opaque lookalike | `/extensions/urn:arc2:examples:opaque/transcriptReferences/associations/0` | `{"assetId":"asset-arc2-a","documentId":"doc-arc2-ref"}` | PRESERVE verbatim. It selects nothing by itself. | PRESERVE verbatim, still `asset-arc2-a` and `doc-arc2-ref`, although both ids remapped at the declared twin. |

### P2. Pointer fields `source` and `media`, with `destination` control

| Twin | Location | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Opaque | `/extensions/urn:arc2:examples:opaque/source` | `"/shots/1"` | PRESERVE verbatim. Legacy behaviour deleted it under `source`. It pulls in no shot and no dependency. | PRESERVE verbatim as the literal string `/shots/1`, even if shot ids remap. |
| Opaque | `/extensions/urn:arc2:examples:opaque/media` | `"/assets/2"` | PRESERVE verbatim. Legacy behaviour deleted it under `media`. Asset at `/assets/2` stays unselected by this value. | PRESERVE verbatim as the literal string `/assets/2`. |
| Control | `/extensions/urn:arc2:examples:opaque/destination` | `"/shots/0"` | PRESERVE verbatim, exactly as its siblings. Legacy behaviour already preserved it; all three must now survive together. | PRESERVE verbatim. |
| Declared | `/assets/0/source` | `"/srv/arc2-fixtures/media-a.bin"` | CLEANUP. The string `/srv/arc2-fixtures/media-a.bin` occurs nowhere in the archive. `asset-arc2-a` resolves to entry `media/asset-arc2-a.bin` at SHA-256 `516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`. The replacement token is the writer's existing convention; the pinned invariants are absence of the path, presence of the entry at that digest, and no other bundle field changed. | The imported source locator is the destination project's own locator for the imported copy. The workstation path never reappears. |

### P3. `transition` and `clipType`: phantom keys versus a real effect

| Twin | Location | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Opaque | `/extensions/urn:arc2:examples:opaque/transition` | `"crossfade"` | PRESERVE verbatim. No pack, effect, media, or codec dependency is inventoried from it. Legacy behaviour created a phantom dependency from this key. | PRESERVE verbatim. Still creates no dependency. |
| Opaque | `/extensions/urn:arc2:examples:opaque/clipType` | `"note-only-clip"` | PRESERVE verbatim. No dependency is inventoried from it. Legacy behaviour created a phantom dependency from this key. | PRESERVE verbatim. |
| Declared real effect | `/shots/1/effects/0` | `{"id":"effect-arc2-real","pack":"arc2.synthetic-pack","kind":"transition"}` | PRESERVE, and inventory pack `arc2.synthetic-pack` plus effect `effect-arc2-real` as real dependencies of the selected publication. | PRESERVE unchanged. Pack and effect ids are dependency names, not project ids, so no remap applies. |
| Prose control | `/shots/0/notes` | `"transition near clipTypeB refers to media-a"` | PRESERVE verbatim. The words `transition`, `clipType`, and `media` inside prose create no dependency and no selection. | PRESERVE verbatim. |

### P4. Declared managed copy versus the undeclared extra

| Twin | Location or file | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Declared | `/assets/0/managedCopy` | `{"digest":"sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b","entry":"media/asset-arc2-a.bin"}` | PRESERVE the declaration. Entry `media/asset-arc2-a.bin` is included, byte-identical to the publication media for `asset-arc2-a`, at the declared digest. | PRESERVE the declaration with the same digest. The imported copy is byte-identical again, under destination asset `asset-arc2-a-dest`. |
| Undeclared extra | `media/undeclared-extra.bin` in the workspace, declared nowhere | `ARC2 undeclared extra\n`, SHA-256 `609b6349eddb982b179d1ee5f9bb27616aea7ce68005a88e21043dcc17b833b1` | EXCLUDE. No archive entry. It appears in no dependency list and no remap, although it sits beside the managed copy and although the opaque `media` pointer names `/assets/2`. | EXCLUDE. No destination copy and no remap entry are created for it. |

## Selection variants

Entry names below are the pinned synthetic layout. A test against a real
writer asserts the same entry set by digest under the writer's entry names;
a name mapping may be recorded in that test's fixture, but no entry may be
dropped or added silently. The bundle entry is `timeline/bundle.json` in
every variant, with the pair expectations above.

| Variant | Included entries beyond the bundle | Excluded, counted in the preview |
| --- | --- | --- |
| Default referenced-only sharing | `media/asset-arc2-a.bin` (`516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`); `transcripts/doc-arc2-ref.json` (`013d2e01f9a1884ea2ee94ed67dc47231d2a5fef31ddd45bf357dd48d4587948`) | Transcripts `doc-arc2-extra`, `doc-arc2-draft`, `doc-arc2-prod` (3 excluded); media for `asset-arc2-b` and `asset-arc2-c`; `media/undeclared-extra.bin`. Preview counts: 1 transcript included, 3 matching transcripts excluded. |
| Explicit add of the extra transcript | Default set, plus `transcripts/doc-arc2-extra.json` (`07ee8a91e6257f41d1fa08356bb5f13fc71fc8ae4cdcca1a974db41dca489f5d`) | Transcripts `doc-arc2-draft`, `doc-arc2-prod` (2 excluded); all other exclusions unchanged. Preview counts: 2 included, 2 excluded. The explicit add includes the document; it invents no new association in `/transcriptReferences/associations`. |
| Explicit complete backup (CLI backup route only) | Explicit-add set, plus `transcripts/doc-arc2-draft.json` (`cb8c82d1149c04deee7ffe6e92854df113ce7804d12d2ea691263b13ca824a15`) and `transcripts/doc-arc2-prod.json` (`db6e36a7c949b9dd3087c51f6d1e0e025e0c0e2cbdd2065358f622570e83620b`) | The backup route widens transcript documents only. Media selection is unchanged: `asset-arc2-b`, `asset-arc2-c`, and the undeclared extra stay excluded. The default sharing route never takes this variant implicitly. |
| Zero-association variant: fixture with `/transcriptReferences/associations` set to `[]`, opaque twin still present | `media/asset-arc2-a.bin` only | All four transcripts, including `doc-arc2-ref` as a now-unreferenced document. Preview counts: 0 included, 4 excluded. This is the legacy leak control: draft and production bodies must not appear despite the opaque association lookalike. |

In every variant the selected publication and the archive agree: the media
entries in the publication dependencies are exactly the media entries in the
archive, at identical digests. An entry present in one and not the other is
a failure, not a layout choice.

## Exact import remaps

Destination ids below are the seeded destination ids for these synthetic
cases. A test asserts these pairs exactly. If a real importer allocates ids
differently, the test maps through the importer's returned remap table and
asserts the same structure; it does not drop a remap or invent one.

| Source id | Destination id | Applies |
| --- | --- | --- |
| `asset-arc2-a` | `asset-arc2-a-dest` | Every variant that includes asset `asset-arc2-a` (all variants above). |
| `doc-arc2-ref` | `doc-arc2-ref-dest` | Default, explicit-add, and backup variants. In the zero-association variant it is excluded and has no destination id. |
| `doc-arc2-extra` | `doc-arc2-extra-dest` | Explicit-add and backup variants only. |
| `doc-arc2-draft` | `doc-arc2-draft-dest` | Backup variant only. |
| `doc-arc2-prod` | `doc-arc2-prod-dest` | Backup variant only. |
| `asset-arc2-b`, `asset-arc2-c` | none | Excluded in every variant. No destination asset is created. |
| `effect-arc2-real`, pack `arc2.synthetic-pack` | unchanged | Dependency names, not project ids. No remap. |
| Shot ids in this fixture | unchanged | Ids are kept in these cases. Regardless, opaque pointer strings `/shots/1` and `/shots/0` are literal authored strings and are never rewritten. |

After import, the declared association row reads exactly
`{"assetId":"asset-arc2-a-dest","documentId":"doc-arc2-ref-dest"}` in the
default variant. The opaque association row under
`/extensions/urn:arc2:examples:opaque/transcriptReferences` still reads
`{"assetId":"asset-arc2-a","documentId":"doc-arc2-ref"}`. That contrast is
the ARC-4b assertion: remapping follows the declared location only.

## Refusals

A refusal happens before export writes anything. In each case: no new archive
file appears, a prior destination file stays byte-identical, the saved source
project is unchanged, and the diagnostic names the pointer and gives a
recovery that the author can act on.

| Case | Trigger delta from the fixture | Expected refusal |
| --- | --- | --- |
| R1. Unsupported declared association | `/transcriptReferences/associations/0` becomes `{"documentId":"doc-arc2-ref","source":"/srv/arc2-fixtures/media-a.bin"}`: `assetId` missing and a locator key present at the declared slot. | REFUSE naming `/transcriptReferences/associations/0`. Recovery: restore the declared row shape (`assetId` and `documentId` strings only) or remove the row. The opaque twin under the pinned namespace does not rescue the declared slot and does not itself refuse. |
| R2. Managed-copy digest mismatch | Publication media for `asset-arc2-a` is replaced by the same-length bytes `ARC2 declaXed managed copy\n` (one byte substituted, SHA-256 `9aec2c1624387da536e93cb6e76583635ef1990472f7bc902b01868dc2508ba6`, still 27 bytes) while `/assets/0/managedCopy/digest` still declares `516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`. | REFUSE naming `/assets/0/managedCopy/digest`. Length equality never passes for digest equality. Recovery: restore the approved publication media or redeclare the managed copy from the approved copy through its owning flow. Archive and publication media must be identical again before any delivery. |
| R3. Unproven lookalike at the extension root | A bare key `/extensions/transcriptReferences` appears, outside the pinned opaque namespace, holding `{"associations":[{"assetId":"asset-arc2-a","documentId":"doc-arc2-ref"}]}` while the declared association is also present. | REFUSE naming `/extensions/transcriptReferences`. Recovery: move the payload under a named opaque namespace that the exporter recognises as opaque, or remove it. The exporter does not guess whether the bare lookalike is authored data or a second reference. |

R1 and R3 are the unsupported-ambiguity cases for ARC-4: the field is named,
the original is preserved, and nothing is silently stripped, followed, or
half-exported. ARC-4b relies on R1 already having refused before export; the
importer is never asked to remap an association the exporter should have
stopped.

## Identity invariants

1. Archive media, publication media, and imported media for `asset-arc2-a`
   are byte-identical, each at SHA-256
   `516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`.
2. Transcript entries match their pinned digests in the fixture table,
   whichever variant includes them. A same-length substitution fails by
   digest, per R2's rule applied to transcript entries.
3. Opaque values are semantically equal before export, in the archive
   bundle, and after import. Declared values differ only as P1 to P4 and the
   remap table state.
4. The source project is unchanged by a successful export and by every
   refusal. Cleanup at `/assets/0/source` exists only in the archive copy.
5. Unrelated controls stay out and intact: `asset-arc2-b`, `asset-arc2-c`,
   the draft and production transcripts in sharing variants, and the
   undeclared extra media file.

## How downstream cards consume this file

| Card | Pins taken from here |
| --- | --- |
| ARC-3 | Selection variants: the exact entry sets and preview counts a bound selection must reproduce. |
| ARC-4 | Pairs P1 to P4, refusal cases R1 and R3, and the declared-copy membership check in P4. |
| ARC-4b | Pair P1 and the exact remap table. Only the declared association remaps. |
| ARC-5 | Selection variant preview counts and the excluded-by-default transcript set. |
| ARC-5a | R2: same-length substitution refuses by digest before delivery. |
| ARC-6 | Entry sets by digest, remap table, and the three-way media identity. |
| PG-1 | The declared managed-copy trace in P4, against its installed example or this documented shape. |

Claims left: the real writer's entry names and its replacement token at a
cleaned declared source slot are recorded by ARC-4 and ARC-6 against the
actual writer, keeping the digest sets and invariants above. Installed
transfer through both paths remains ARC-6's `claims left:` under TF-2 in
the [task table](../tasks.md#installed-transfer). No installed claim is made
by this file.

