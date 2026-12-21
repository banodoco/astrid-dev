# ARC-2 field evidence — authored data versus references

Plan 137 · [Tasks](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) ·
[Timeline fit lane brief](../../../releases/18/briefs/timeline-fit.md)

13 December 2026. Bases: Agent `f7efe996`, App `bf30631f`, Runtime `6887d5ff`,
Dev `dbb73fd9` (task base). Code facts below were read at Agent `0ad9e805e`;
`astrid/sdk/timeline_export.py`, `astrid/sdk/timeline_import_prepare.py` and
`astrid/core/timeline/bundle.py` are unchanged between the two Agent commits.
This file pins the synthetic field cases for ARC-2. ARC-3, ARC-4, ARC-4b,
ARC-5, ARC-5a and ARC-6 consume these cases without re-deriving them. Nothing
here changes shipping code, a sharing default, or installed behaviour.

**D1 is not decided.** [D1](../inputs.md#owner-decisions) only recommends
referenced transcripts by default, affirmative selection for additional
matching documents, and a documented complete backup route; its alternative
keeps the existing default with mandatory disclosure. Until the owner decides,
shipping behaviour does not change, and [the plan](../plan.md) still waits on
the owner to confirm the sharing default and the backup exception. Every
expectation below marked **PROPOSED (D1, owner decision pending)** describes
the recommended behaviour, not current behaviour. Expectations marked
**CURRENT** describe Agent `0ad9e805e` as read. Unmarked expectations are
D1-independent field rules for ARC-4 and ARC-4b.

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
| EXCLUDE | Not selected: no archive entry, no dependency, no remap. A selection preview counts it as excluded. |
| REFUSE | No export: no new archive is written, a prior destination file stays byte-identical, the source project is unchanged, and the diagnostic names the exact JSON pointer in the case. |

PRESERVE is semantic equality of the decoded JSON value. The writer emits
`timeline.json` and transcript entries as canonical JSON (`sort_keys=True`,
separators `,` and `:`). Archive comparisons ignore ZIP entry timestamps and
compare entries by name and bytes.

## Synthetic fixture

One saved bundle excerpt is the base case, as `open_bundle` returns it and as
`timeline.json` carries it. Only the fields shown are pinned; every other
bundle field is outside ARC-2 and must pass through untouched. The declared
transcript location and shape are the real ones: `export_plan` reads
`/parent/config/bundle/transcriptReferences` (`_transcript_refs`),
`validate_timeline_bundle` requires `schema` `media.transcript.references/v1`
and rows with string `assetId` and `documentId` (optional `mediaId`,
`sourceId`, nothing else), and `_rewrite_transcript_references` fails without
that `schema`. The `shots`, `assets` and `effects` pointers are synthetic
declarations; ARC-4 maps them onto the writer's real clip and registry
locations without changing the expectations.

```json
{
  "schema_version": 1,
  "project_id": "project-arc2-src",
  "parent": {
    "config": {
      "bundle": {
        "transcriptReferences": {
          "schema": "media.transcript.references/v1",
          "associations": [
            { "assetId": "asset-arc2-a",
              "documentId": "transcript:82142fd2919be9ea0b11595e9eff1ed1bb11a01c0a4b6ab5e394d50c1b926d5e" }
          ]
        }
      }
    }
  },
  "shots": [
    { "id": "shot-arc2-0", "notes": "transition near clipTypeB refers to media-a", "effects": [] },
    { "id": "shot-arc2-1",
      "effects": [ { "id": "effect-arc2-real", "pack": "arc2.synthetic-pack", "kind": "transition" } ] }
  ],
  "assets": [
    { "id": "asset-arc2-a",
      "source": "/srv/arc2-fixtures/media-a.bin",
      "managedCopy": {
        "digest": "sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b",
        "entry": "media/516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b" } },
    { "id": "asset-arc2-b" },
    { "id": "asset-arc2-c" }
  ],
  "extensions": {
    "urn:arc2:examples:opaque": {
      "source": "/shots/1",
      "media": "/assets/2",
      "destination": "/shots/0",
      "transition": "crossfade",
      "clipType": "note-only-clip",
      "transcriptReferences": {
        "schema": "media.transcript.references/v1",
        "associations": [
          { "assetId": "asset-arc2-a",
            "documentId": "transcript:82142fd2919be9ea0b11595e9eff1ed1bb11a01c0a4b6ab5e394d50c1b926d5e" }
        ]
      }
    }
  }
}
```

The only real local path in the fixture is the synthetic declared source
`/srv/arc2-fixtures/media-a.bin` at `/assets/0/source`. No opaque value is a
filesystem path. Source project id is `project-arc2-src`; the import
destination project id is `project-arc2-dest`. Workspace media files are
synthetic and their exact bytes are pinned, so a test can recreate them:

| File | Exact bytes | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Declared source and publication media for `asset-arc2-a` | `ARC2 declared managed copy\n` | 27 | `516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b` |
| Media for `asset-arc2-b` (unselected control) | `ARC2 synthetic media B\n` | 23 | `5d483804b806043396a23ac8009a598e843898237a46d0e02f2865ac6f98eeca` |
| Media for `asset-arc2-c` (unselected control) | `ARC2 synthetic media C\n` | 23 | `47a1d615a036078aa846c8e4062ee2fadab47d433c444c236a40209367de3e16` |
| `media/undeclared-extra.bin` (undeclared extra) | `ARC2 undeclared extra\n` | 22 | `609b6349eddb982b179d1ee5f9bb27616aea7ce68005a88e21043dcc17b833b1` |

Four `media.transcript` documents all match `asset-arc2-a`'s media. Each
content is `{"media_id":M,"schema":"media.transcript/v1","source_id":S,"text":T}`
with `M` = `sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`,
which carries the `media_id` and `source_id` that `_transcript_documents`
requires. The exact bytes are that object in the writer's canonical form, no
trailing newline, for example:

```text
{"media_id":"sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b","schema":"media.transcript/v1","source_id":"arc2-ref","text":"referenced transcript body ARC2-REF"}
```

| Label | `source_id` S | `text` T | Bytes | SHA-256 of entry bytes |
| --- | --- | --- | ---: | --- |
| `doc-arc2-ref` (referenced) | `arc2-ref` | `referenced transcript body ARC2-REF` | 185 | `1904a9cb4673596ee27612d4c947e48fddcaafe59e2a6c051208d13498fd6fad` |
| `doc-arc2-extra` (unreferenced, explicit add) | `arc2-extra` | `extra transcript body ARC2-EXTRA` | 184 | `5fb645a4126e18761879ba6bc1a3c96c2d6699ef95858f8853d11b03e4f96b72` |
| `doc-arc2-draft` (unreferenced control) | `arc2-draft` | `draft transcript body ARC2-DRAFT` | 184 | `7c7088a92bd9c3ef445de5014b910911c02ab907df805098877eac7d8d3207e8` |
| `doc-arc2-prod` (unreferenced control) | `arc2-prod` | `production transcript body ARC2-PROD` | 187 | `bc55629bcb8890f1af6850bbb62c33f1be6717823f5b3d5dd61a9bb18433662f` |

The writer names each entry `transcripts/<hex of M>.<S>.json`, for example
`transcripts/516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b.arc2-ref.json`,
and each media entry `media/<hex digest>`. Source document ids are the
importer's own derivation, `_document_id("project-arc2-src", M, S)`; the
labels above are names in this file only.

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
| `/parent/config/bundle/transcriptReferences` | `schema` `media.transcript.references/v1`; `associations` rows with string `assetId` and `documentId`, optional string `mediaId` and `sourceId`, no other keys | The named document is referenced: it must be exported (CURRENT: `export_plan` fails if it is missing) and its `documentId` is rewritten on import. Selected by default for sharing: PROPOSED (D1, owner decision pending). |
| `/shots/*/effects/*` | Row with `id`, `pack`, `kind` | A real authored effect: inventoried as a pack dependency of the selected publication. A missing pack on the recipient is a visible missing resource, never a silent drop. |
| `/assets/*/source` | Synthetic absolute locator path string | Locator only: its file is the asset source. On export the path is cleaned up positionally and the included media entry carries the pinned digest. |
| `/assets/*/managedCopy` | `digest` (`sha256:` plus hex) and `entry` | Declares the approved managed copy of that asset's publication media and its archive entry. Membership is checked by digest before delivery. |
| `/shots/*/notes` | Plain text | Authored prose. Preserved. Never parsed for keys, effects, or paths. |

## Field pairs — read back

Each pair puts a declared twin beside an opaque twin with the same key name
or value shape. Location alone decides the outcome. The opaque namespace in
every opaque pointer below is `/extensions/urn:arc2:examples:opaque`. `REF`
abbreviates the source id
`transcript:82142fd2919be9ea0b11595e9eff1ed1bb11a01c0a4b6ab5e394d50c1b926d5e`
and `REF-DEST` the destination id
`transcript:d305e3e7daf45c9fe5f12eb0c34fa761cbfc70321df29801cabd816e56b84640`.

### P1. Transcript association

| Twin | Location | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Declared | `/parent/config/bundle/transcriptReferences/associations/0` | `{"assetId":"asset-arc2-a","documentId":REF}` with sibling `schema` | PRESERVE. Its document is collected. Selected by default: PROPOSED (D1). | REMAP to exactly `{"assetId":"asset-arc2-a","documentId":REF-DEST}`. `assetId` is never rewritten. |
| Opaque lookalike | `/extensions/urn:arc2:examples:opaque/transcriptReferences/associations/0` | Same value, same sibling `schema` | PRESERVE verbatim. It selects nothing by itself (CURRENT: `_transcript_refs` reads only the declared pointer). | Target (ARC-4b): PRESERVE verbatim, still `REF`. CURRENT: `_rewrite_transcript_references` recurses into every dict and rewrites this row to `REF-DEST` as well; without `schema` it fails the import. ARC-4b fixes this. |

### P2. Pointer fields `source` and `media`, with `destination` control

| Twin | Location | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Opaque | `/extensions/urn:arc2:examples:opaque/source` | `"/shots/1"` | PRESERVE verbatim. CURRENT: `_strip_machine_paths` drops any `source` key whose string is an absolute path, so it vanishes. It pulls in no shot and no dependency. | PRESERVE verbatim as the literal string `/shots/1`, even if shot ids remap. |
| Opaque | `/extensions/urn:arc2:examples:opaque/media` | `"/assets/2"` | PRESERVE verbatim. CURRENT: dropped by the same rule under `media`. Asset at `/assets/2` stays unselected by this value. | PRESERVE verbatim as the literal string `/assets/2`. |
| Control | `/extensions/urn:arc2:examples:opaque/destination` | `"/shots/0"` | PRESERVE verbatim, exactly as its siblings. CURRENT already preserves it; all three must now survive together. | PRESERVE verbatim. |
| Declared | `/assets/0/source` | `"/srv/arc2-fixtures/media-a.bin"` | CLEANUP. No replacement token: the `source` key is absent from `/assets/0` in `timeline.json`, as `_strip_machine_paths` removes it today. The string occurs nowhere in the archive. `asset-arc2-a` resolves to entry `media/516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`. No other field of `/assets/0` changes. | CURRENT: `prepare_import` adds no locator, so `/assets/0` still has no `source` key and the asset resolves by media identity `sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`. Open for ARC-6: whether the destination project records its own locator. The workstation path never reappears. |

### P3. `transition` and `clipType`: phantom keys versus a real effect

| Twin | Location | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Opaque | `/extensions/urn:arc2:examples:opaque/transition` | `"crossfade"` | PRESERVE verbatim. No pack, effect, media, or codec dependency is inventoried from it. CURRENT: `inventory_elements` walks every dict and adds a transition from this key. | PRESERVE verbatim. Still creates no dependency. |
| Opaque | `/extensions/urn:arc2:examples:opaque/clipType` | `"note-only-clip"` | PRESERVE verbatim. No dependency is inventoried from it. CURRENT: added as an effect by the same walk. | PRESERVE verbatim. |
| Declared real effect | `/shots/1/effects/0` | `{"id":"effect-arc2-real","pack":"arc2.synthetic-pack","kind":"transition"}` | PRESERVE, and inventory pack `arc2.synthetic-pack` plus effect `effect-arc2-real` as real dependencies of the selected publication. | PRESERVE unchanged. Pack and effect ids are dependency names, not project ids, so no remap applies. |
| Prose control | `/shots/0/notes` | `"transition near clipTypeB refers to media-a"` | PRESERVE verbatim. The words `transition`, `clipType`, and `media` inside prose create no dependency and no selection. | PRESERVE verbatim. |

### P4. Declared managed copy versus the undeclared extra

| Twin | Location or file | Source value | Archive expectation | Import expectation |
| --- | --- | --- | --- | --- |
| Declared | `/assets/0/managedCopy` | `{"digest":"sha256:516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b","entry":"media/516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b"}` | PRESERVE the declaration. That entry is included, byte-identical to the publication media for `asset-arc2-a`, at the declared digest. | PRESERVE the declaration with the same digest. The imported copy is byte-identical again; asset id stays `asset-arc2-a`. |
| Undeclared extra | `media/undeclared-extra.bin` in the workspace, declared nowhere | `ARC2 undeclared extra\n`, SHA-256 `609b6349eddb982b179d1ee5f9bb27616aea7ce68005a88e21043dcc17b833b1` | EXCLUDE. No archive entry. It appears in no dependency list and no remap, although it sits beside the managed copy and although the opaque `media` pointer names `/assets/2`. | EXCLUDE. No destination copy and no remap entry are created for it. |

## Selection variants

Entry names are the real writer's (`export_timeline`): `manifest.json`,
`timeline.json`, `transcripts/<hex>.<source_id>.json`, `media/<hex>`. Every
variant contains `manifest.json` and `timeline.json`, with the pair
expectations above. Below, `T(S)` is
`transcripts/516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b.S.json`
and `MA` is `media/516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`.

CURRENT: `export_plan` collects every `media.transcript` document whose
`content.media_id` is in the media closure, whatever the associations say,
and exposes no selection or preview counts. All four synthetic transcripts
match `MA`, so today every variant below writes `MA` plus all four transcript
entries; that is the legacy leak. The transcript sets and preview counts below
are **PROPOSED (D1, owner decision pending)**. If the owner instead keeps the
existing default with mandatory disclosure, the default rows change to the
current set plus a disclosure, and ARC-3 and ARC-5 wait for that decision.

| Variant | Included entries beyond `manifest.json` and `timeline.json` | Excluded, counted in the preview |
| --- | --- | --- |
| Default referenced-only sharing — PROPOSED (D1) | `MA` (`516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`); `T(arc2-ref)` (`1904a9cb4673596ee27612d4c947e48fddcaafe59e2a6c051208d13498fd6fad`) | `doc-arc2-extra`, `doc-arc2-draft`, `doc-arc2-prod` (3 excluded); media for `asset-arc2-b` and `asset-arc2-c`; `media/undeclared-extra.bin`. Preview counts: 1 transcript included, 3 matching transcripts excluded. |
| Explicit add of the extra transcript — PROPOSED (D1) | Default set, plus `T(arc2-extra)` (`5fb645a4126e18761879ba6bc1a3c96c2d6699ef95858f8853d11b03e4f96b72`) | `doc-arc2-draft`, `doc-arc2-prod` (2 excluded); all other exclusions unchanged. Preview counts: 2 included, 2 excluded. The explicit add invents no new association in `/parent/config/bundle/transcriptReferences/associations`. |
| Documented complete backup route — PROPOSED (D1; route and scope undecided) | At least the explicit-add set, plus `T(arc2-draft)` (`7c7088a92bd9c3ef445de5014b910911c02ab907df805098877eac7d8d3207e8`) and `T(arc2-prod)` (`bc55629bcb8890f1af6850bbb62c33f1be6717823f5b3d5dd61a9bb18433662f`) | D1 says only "a documented complete backup route". Which surface offers it, and what else it carries beyond the four matching transcripts, is the owner's decision; this file pins only the transcript set. The default sharing route never takes this variant implicitly. |
| Zero-association variant — PROPOSED (D1): `associations` set to `[]`, opaque twin still present | `MA` only | All four transcripts, including `doc-arc2-ref` as a now-unreferenced document. Preview counts: 0 included, 4 excluded. Legacy leak control: draft and production bodies must not appear despite the opaque association lookalike. CURRENT: all four are written. |

In every variant the selected publication and the archive agree: the media
entries in the publication dependencies are exactly the media entries in the
archive, at identical digests. An entry present in one and not the other is
a failure, not a layout choice.

## Exact import remaps

The importer (`prepare_import`, Agent `0ad9e805e`) rewrites only
`documentId` in an association. Each carried document's id is checked against
`_document_id(source_project, media_id, source_id)` and the new id is
`_document_id(target_project, media_id, source_id)`, where
`_document_id(p, m, s) = "transcript:" + sha256(json.dumps(["media.transcript/v1", p, m, s], separators=(",",":")))`.
Values below were computed by running that function, extracted read-only from
`git show 0ad9e805e:astrid/sdk/timeline_import_prepare.py`, with
`m` = `M`, source project `project-arc2-src`, destination `project-arc2-dest`.

| Label (`source_id`) | Source document id | Destination document id | Applies |
| --- | --- | --- | --- |
| `doc-arc2-ref` (`arc2-ref`) | `transcript:82142fd2919be9ea0b11595e9eff1ed1bb11a01c0a4b6ab5e394d50c1b926d5e` | `transcript:d305e3e7daf45c9fe5f12eb0c34fa761cbfc70321df29801cabd816e56b84640` | Whenever carried. PROPOSED (D1): not in the zero-association variant. |
| `doc-arc2-extra` (`arc2-extra`) | `transcript:325105e1c344341da38625f2ea484d45530b280919a3421b8a8f860b27cfa955` | `transcript:42c3a08ba38d8ea4a51c90a3cb364e5fdeb6e9e828ada8b75216e8ad8f11972a` | Whenever carried. PROPOSED (D1): explicit-add and backup only. |
| `doc-arc2-draft` (`arc2-draft`) | `transcript:76c6447090aa9cecdb4393d8243e36e2400e31e4335bcc9a2251c121b575b8ae` | `transcript:c0f47466a95b82838cb43d3ec615214311e042f0c6f53bdbaca9de4273c4c34c` | Whenever carried. PROPOSED (D1): backup only. |
| `doc-arc2-prod` (`arc2-prod`) | `transcript:875672314d388e2c2ca7e6da598a92648977e8dcee6283957a86df7d4245abf1` | `transcript:2eff5700b5cba8303272ca0670820dfd92b9ca72df7c78fd6a7878e4c917b656` | Whenever carried. PROPOSED (D1): backup only. |
| `asset-arc2-a` | unchanged | unchanged | The importer never rewrites `assetId`. Media keeps identity `M`. |
| `asset-arc2-b`, `asset-arc2-c` | none | none | Excluded in every variant. No destination asset is created. |
| `effect-arc2-real`, pack `arc2.synthetic-pack` | unchanged | unchanged | Dependency names, not project ids. No remap. |
| Shot ids | as `copy_content` maps them | — | Real placement shot ids are remapped by `id_map`. Regardless, opaque pointer strings `/shots/1` and `/shots/0` are literal authored strings and are never rewritten. |

CURRENT: `prepare_import` carries every transcript the archive holds into the
destination, referenced or not, each under its destination id above.

After import, the declared association row reads exactly
`{"assetId":"asset-arc2-a","documentId":"transcript:d305e3e7daf45c9fe5f12eb0c34fa761cbfc70321df29801cabd816e56b84640"}`.
The opaque row under
`/extensions/urn:arc2:examples:opaque/transcriptReferences` must still read
`{"assetId":"asset-arc2-a","documentId":"transcript:82142fd2919be9ea0b11595e9eff1ed1bb11a01c0a4b6ab5e394d50c1b926d5e"}`.
That contrast is the ARC-4b assertion: remapping follows the declared
location only. CURRENT code rewrites both rows, so this assertion fails today.

## Refusals

A refusal happens before export writes anything. In each case: no new archive
file appears, a prior destination file stays byte-identical, the saved source
project is unchanged, and the diagnostic names the pointer and gives a
recovery that the author can act on. These are target behaviours for ARC-4
and ARC-5a; current behaviour is noted per case.

| Case | Trigger delta from the fixture | Expected refusal |
| --- | --- | --- |
| R1. Unsupported declared association | `/parent/config/bundle/transcriptReferences/associations/0` becomes `{"documentId":REF,"source":"/srv/arc2-fixtures/media-a.bin"}`: `assetId` missing and a locator key present at the declared slot. | REFUSE naming `/parent/config/bundle/transcriptReferences/associations/0`. Recovery: restore the declared row shape or remove the row. The opaque twin does not rescue the declared slot and does not itself refuse. CURRENT: `_strip_machine_paths` silently drops the `source` key in `export_plan`; `validate_timeline_bundle`, where it runs, refuses the row as `/bundle/transcriptReferences/associations/0`. |
| R2. Managed-copy digest mismatch | Publication media for `asset-arc2-a` is replaced by the same-length bytes `ARC2 declaXed managed copy\n` (one byte substituted, SHA-256 `9aec2c1624387da536e93cb6e76583635ef1990472f7bc902b01868dc2508ba6`, still 27 bytes) while `/assets/0/managedCopy/digest` still declares `516d04048af9b86d7cffcfc63e3004e68c8502b14efa24be37ba109afd5f6f7b`. | REFUSE naming `/assets/0/managedCopy/digest`. Length equality never passes for digest equality. Recovery: restore the approved publication media or redeclare the managed copy from the approved copy through its owning flow. Archive and publication media must be identical again before any delivery. |
| R3. Unproven lookalike at the extension root | A bare key `/extensions/transcriptReferences` appears, outside the pinned opaque namespace, holding the declared shape (with `schema`) and the `REF` association, while the declared association is also present. | REFUSE naming `/extensions/transcriptReferences`. Recovery: move the payload under a named opaque namespace that the exporter recognises as opaque, or remove it. The exporter does not guess whether the bare lookalike is authored data or a second reference. CURRENT: exported, and rewritten on import like P1's opaque twin. |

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
   the undeclared extra media file, and — PROPOSED (D1) — the draft and
   production transcripts in sharing variants.

## How downstream cards consume this file

| Card | Pins taken from here |
| --- | --- |
| ARC-3 | Selection variants: the exact entry sets and preview counts a bound selection must reproduce, once D1 is decided. |
| ARC-4 | Pairs P1 to P4, refusal cases R1 and R3, and the declared-copy membership check in P4. |
| ARC-4b | Pair P1 and the exact remap table. Only the declared association remaps. |
| ARC-5 | Selection variant preview counts and the excluded-by-default transcript set, once D1 is decided. |
| ARC-5a | R2: same-length substitution refuses by digest before delivery. |
| ARC-6 | Entry sets by digest, remap table, and the three-way media identity. |
| PG-1 | The declared managed-copy trace in P4, against its installed example or this documented shape. |

Claims left: the owner's D1 decision, which settles the PROPOSED rows and the
backup route's surface and scope; the mapping of the synthetic `shots`,
`assets` and `effects` pointers onto real writer locations (ARC-4); whether an
imported asset gets a destination locator (ARC-6). Installed transfer through
both paths remains ARC-6's `claims left:` under TF-2 in the
[task table](../tasks.md#installed-transfer). No installed claim is made by
this file.
