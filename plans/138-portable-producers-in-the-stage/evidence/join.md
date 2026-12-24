# PG-5 joined evidence — the four receipts in one comparison

Plan 138 · [Tasks](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) ·
[Journey](../journey.md) · [Timeline fit lane brief](../../../releases/18/briefs/timeline-fit.md)

19 December 2026. This file records the PG-5 comparison: one joined receipt
is checked against the pinned Plan 138 manifest, and a deliberately wrong
receipt — a **swapped target**, a **stale copy**, an **extra transcript**, an
excluded draft, an opaque lookalike, a **mismatched build**, a **nonzero
admission on open**, a **missing or mismatched descriptor accepted at
import**, a **`project_*` export not refused** or a **copy carried without a
declared binding** — must fail on its own comparison. It extends the PG-4
oracle in [local.md](local.md) and [compare_local.py](compare_local.py); the
machine-readable landed receipts, manifest, good receipt and every negative
control are pinned in [join.json](join.json), and
[test_local.py](test_local.py) re-derives all of them.

No product command ran from Dev for this record. Nothing here is an installed
claim, and no receipt below is a measurement. Task base on Dev:
`3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3` (the Plan 138 `PG-4` tip).

This is the **plan-tip** manifest, not the frozen Release 18 candidate: the
Agent and App pins are `release/18/plan-138`, Runtime is `release/18/main`
(no Runtime `plan-138` branch exists), and Dev is this plan branch. The
receipts it joins are the accepted plan-branch records — SWN-7
`1f30c185ad84495d93b16b9ff82f10fdc69481b5` and SWN-10a
`3ae9ba471ce87e7a7782beffb805a838a78c809e` (Plan 136), ARC-6
`7ae3c7fdef16e64b14756defcb6ffc1ecfa8d25a` (Plan 137) and PG-4
`3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3` (this plan). Re-pinning every
one of them on the frozen candidate and repeating the same comparison is
TF-4 work and stays claimed below.

## The pinned manifest

A joined receipt is only meaningful against a named build, so the manifest
pins all of it. A receipt that omits a pinned field reports
`missing_build:<field>`, one that pins a different value reports
`build_mismatch:<field>`, and one that pins a field the manifest does not
know reports `unpinned_build:<field>` — a build nobody pinned cannot be
presented as the joined one.

| Field | Pinned value | Source |
| --- | --- | --- |
| `dev` | `3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3` | Plan 138 `release/18/plan-138` |
| `agent` | `e8b95bf337bc881d81394a96f32500a30a5999af` | Agent `release/18/plan-138` |
| `app` | `8847fa8acb1d92bcc893fbc35f2dcc37e6a31cec` | App `release/18/plan-138` |
| `runtime` | `889a4159bb84699a6be51a7e886291446d3bb938` | Runtime `release/18/main` |
| `archive_format` | `astrid.timeline/1` | [capabilities.md](capabilities.md) |
| `rendering_pack` | `1.0.0` | [capabilities.md](capabilities.md) |
| `remotion_npm` | `4.0.509` | [capabilities.md](capabilities.md) |
| `timeline_composition_tgz` | `0.0.19` | [capabilities.md](capabilities.md) |

The manifest also pins the replay target — project `cafe-twice`, timeline
`pg5-joined-timeline`, graphic ids `pg5-graphic-a` and `pg5-graphic-b` — the
transcript set (declared `pg5-transcript-main`, excluded
`pg5-draft-transcript`), and the comparison matrix below. The joined
receipts name a 40-hex commit for each of the four joined records
(`swn7`, `swn10a`, `arc6`, `pg4`); a missing, short or non-hex commit
reports `invalid_pinned_receipt:<name>`, and a build pin that is not a
full lowercase commit sha reports `invalid_build_pin:<repo>`.

**Join provenance (R1.7/R1.22).** A receipt pinned only by its own length
proves nothing about the build that ran it, so the manifest also carries
one `provenance` record per joined receipt, naming the repository commit
that contains it. A receipt the record's build does not contain reports
`unjoined_build:<repo>:<name>`, and a pinned receipt no record covers
reports `unjoined_receipt:<name>`, so an unjoined build can never be
presented as the joined one. The records are re-derived from the real
checkouts, and `--verify-join-provenance` re-checks each one:

```text
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py \
  --verify-join-provenance --repo-dir ..
```

A frozen manifest is re-derived the same way, along the honest chain
**`receipt ⊂ joining commit ⊂ frozen build`**: the manifest's own
`build[repo]` pin must be a commit the checkout holds
(`unresolved_build_pin:<repo>`) and one that *contains* the record's `build`
(`provenance_build_mismatch:<repo>:<name>`). R1.21 asked this the other way
round — whether the pin sat inside the joining commit — which fails every
honest frozen run and accepts one whose pin is an ancestor of the join;
R1.22 reverses it and makes `--repo-dir` mandatory, so a run without the
repositories is bad usage (exit 2) rather than a silent `OK`.

A frozen manifest may widen the built-in pins from a `receipts` mapping and
a `provenance` list carried in `FROZEN.json` (`--frozen`), so the operator
supplies the real main-reachable receipts and provenance instead of this
script's plan-tip ones.

| Receipt | Joined by | Commit |
| --- | --- | --- |
| `pg4` | `astrid-dev` `release/18/plan-138` | `d7b60c7bf436c5971ed5413f6cb58f05fc8b026a` |
| `swn10a` | `astrid-dev` `release/18/plan-136` | `c2a7e7ed314aee719c3dafb733f6b00813ba09e8` |
| `swn7` | `astrid-agent` `release/18/main` | `378fc0ab18924c56b561e2c407cfcb63c457b9df` |
| `arc6` | `astrid-agent` `release/18/main` | `378fc0ab18924c56b561e2c407cfcb63c457b9df` |

The two `astrid-dev` records name plan-branch commits, and they are honest
for the plan-tip manifest this file pins — but they are **not** reachable from
`astrid-dev` `main`: `git merge-base --is-ancestor` exits 1 for both against
`origin/main` (`fdb2802ef75f5afe1ac6ebf76fa80a0b777ee4fd`), and the `pg4`
and `swn10a` receipt pins they carry
(`3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3`,
`3ae9ba471ce87e7a7782beffb805a838a78c809e`) are off `main` too. So **no
`main` commit can honestly carry them**: a frozen `dev = main` run fails
closed (`unjoined_build:dev:pg4`) until `FROZEN.json` supplies its own
`receipts` and `provenance`. The comparator never fakes that ancestry.

The manifest pins the portability rules [capabilities.md:440](capabilities.md)
routes here — publication-media membership, the `project_*` pack export
refusal, ZIP entry names and declared remaps, descriptor refusal before
import, the declared managed-copy binding, and the admission and execution
counts on open — and the joined receipt must reproduce them. The pins and the
receipt's observations are both read from the landed receipts
([join.json](join.json) `landed`): SWN-7 fixed the request samples, ARC-6 the
ZIP entry names and declared remaps, PG-4 the case matrix, and the binding
pins the product's copy contract `astrid.clip-copy.v1` — the value the Agent
`CLIP_COPY_CONTRACT` and App `CLIP_COPY_CONTRACT` emit (R319.2). No value is a
literal in the checker, and a control that changes the receipt changes the
verdict.

## Comparison rules

The joined receipt is `pg5.joined-receipt/v1`; the manifest is
`pg5.pinned-manifest/v1`. Six sections are checked, each with its own codes
so a failure names its cause.

| Section | Codes |
| --- | --- |
| build | `missing_build:<field>`, `build_mismatch:<field>`, `unpinned_build:<field>` |
| target | `missing_target:<field>`, `target_swapped:<field>` (project, timeline, or an extra `target_swapped:graphic:<id>`) |
| transcripts | `extra_transcript:<id>`, `excluded_transcript_present:<id>`, `opaque_lookalike_counted:<id>`, `missing_transcript:<id>` |
| comparisons | `missing_comparison:<key>`, `comparison_mismatch:<key>` |
| copy | `identity_mismatch:revision`, `identity_mismatch:snapshot`, `stale_presented_as_current`, `copy_stale`, `copy_reopened`, `copy_unavailable`, `unknown_status` |
| portability | `publication_media_missing:<id>`, `publication_media_extra:<id>`, `zip_entry_missing:<name>`, `zip_entry_extra:<name>`, `zip_entry_digest_mismatch:<name>`, `zip_unreadable:<path>`, `missing_pinned_zip_entries`, `remap_missing:<id>`, `remap_undeclared:<id>`, `project_pack_export_not_refused:<element>`, `project_pack_export_wrong_element:<element>`, `descriptor_accepted_without_match:<state>`, `descriptor_matched_not_imported`, `copy_without_declared_binding`, `admission_on_open:<n>`, `execution_on_open:<n>` |

| Join | Codes |
| --- | --- |
| provenance | `invalid_pinned_receipt:<name>`, `invalid_build_pin:<repo>`, `unjoined_build:<repo>:<name>`, `unjoined_receipt:<name>`, `unknown_build_repo:<repo>`, `unknown_receipt_pin:<name>` |

**Target.** The replay must have run on the pinned project and timeline, and
on both pinned graphics. A receipt for another film is `target_swapped:project`;
a graphic id the manifest does not pin is `target_swapped:graphic:<id>`, and a
pinned graphic the receipt does not carry is `missing_target:graphic:<id>`.

**Transcripts — the ARC-4 rule.** Only the declared reference travels. An id
presented as a reference but not declared is `extra_transcript:<id>`; a
declared reference that is missing is `missing_transcript:<id>`; the excluded
draft appearing in the export is `excluded_transcript_present:<id>`. A
`transcriptReferences` payload inside an opaque extension is **not** a
reference: an id that is only ever seen inside that payload reports
`opaque_lookalike_counted:<id>` rather than `extra_transcript:<id>`, so a
reader who counted the opaque payload is named as the cause.

**Copy.** The PG-4 status rules are reused unchanged. A copy is final-ready
only when its status is `current` *and* every `astrid.clip-copy.v1` identity
field equals the saved revision; an older copy labelled `current` reports
`stale_presented_as_current`, one correctly labelled `stale` reports
`copy_stale`, and one the product labels `reopened` — the App's
`CLIP_COPY_STATUSES` value for the last approved copy denied at reopen —
reports `copy_reopened`; each keeps final output denied.

**Comparisons.** The joined receipt must carry the SWN-7 frame samples —
frames 71, 72 and 131 at `95`, `24` and `83`, and frames 132–143 black past
the cut (journey step 2's full black range, pinned frame by frame so a
receipt that drops any of them fails) — the `288000` score samples per
channel at 24 fps, and the full PG-4 case matrix (`managed-file`,
`py-fixture-rgba`, `remotion-js`, `py-fixture-rgba-B`). A missing entry is
`missing_comparison:<key>`; a different value is `comparison_mismatch:<key>`.

**Portability — the capabilities.md:440 route.** The manifest pins the
publication-media membership, the ARC-6 ZIP entry names and declared remaps,
the `project_*` pack export refusal, the descriptor, the declared
managed-copy binding and the admission and execution counts on open; the
joined receipt records what the replay observed, and every expected value is
read from the pinned manifest rather than written into the checker. A
publication media id the manifest does not pin is
`publication_media_extra:<id>` and a pinned one the receipt drops is
`publication_media_missing:<id>`; the same pair names ZIP entries
(`zip_entry_missing:<name>`, `zip_entry_extra:<name>`) and remaps
(`remap_missing:<id>`, `remap_undeclared:<id>`). A `project_*` element the
export did not refuse reports `project_pack_export_not_refused:<element>`,
and an export of a different element reports
`project_pack_export_wrong_element:<element>`. A missing or mismatched
descriptor accepted at import reports
`descriptor_accepted_without_match:<state>`; a matched descriptor that was
never imported reports `descriptor_matched_not_imported`. A carried copy with
no declared binding reports `copy_without_declared_binding`: the held
binding is an explicit rejection case, never a silent pass. A nonzero
automatic task on open reports `admission_on_open:<n>` and a producer that
ran on open reports `execution_on_open:<n>`; both are pinned at zero.

**ZIP entry names and their digests (R324.1).** The pinned names are the
real writer's (`export_timeline`), not the `astrid.timeline/` prefixed
names an earlier reading of ARC-6 assumed (`fields.md:230`): the bare
`manifest.json`, `timeline.json`, `media/<sha256>` and
`transcripts/<sha256>.<source_id>.json`. A `media/<hex>` entry declares the
SHA-256 of the bytes it holds; a `transcripts/<hex>.<source_id>.json` entry
declares the SHA-256 of the media object it transcribes
(`timeline_export.py:353-359`), which is the `media/<hex>` entry in the same
archive and never the transcript's own bytes. So the pin is the archive:

| Pinned entry | Declares |
| --- | --- |
| `manifest.json` | the archive manifest |
| `timeline.json` | the timeline document |
| `media/aba8ce0f43ba4e1bb7541c2f15130f7158a4828951806b156f6063b9cc276f22` | SHA-256 of the `pg5-plate` media bytes |
| `transcripts/aba8ce0f43ba4e1bb7541c2f15130f7158a4828951806b156f6063b9cc276f22.pg5-transcript-main.json` | the `pg5-plate` media the transcript transcribes |

`check_zip_entries` opens a **real** archive with stdlib `zipfile`: the
entry set must match the pin exactly — a pinned entry the archive lacks is
`zip_entry_missing:<name>` and an archive entry the pin does not name is
`zip_entry_extra:<name>` — and every entry whose name embeds a digest
(pinned or not) is checked against the digest its name declares, else
`zip_entry_digest_mismatch:<name>`: a `media/<hex>` entry against the bytes
it holds, a transcript entry against the `content.media_id` it carries and
the `media/<hex>` entry it names (`zip_entry_missing:media/<hex>` when that
entry is absent). An archive that cannot be opened or read reports
`zip_unreadable:<path>`, and a manifest that pins no entries reports
`missing_pinned_zip_entries`. A receipt that names the archive it was read
from (`portability.zip`) is checked against that archive, so a receipt
cannot pass by listing entries the archive does not hold.

## Negative controls

Each control is the good receipt with exactly one deliberate change, and
each must fail on its own code. `join_fixture_problems` fails if any control
is *not* detected, so the fixture cannot quietly lose a control.

| Control | Change | Required code |
| --- | --- | --- |
| `swapped-target` | project changed to another film | `target_swapped:project` |
| `stale-copy` | the rev-A copy labelled `current` | `stale_presented_as_current` |
| `extra-transcript` | one undeclared reference presented | `extra_transcript:pg5-extra-transcript` |
| `excluded-draft` | the excluded draft presented | `excluded_transcript_present:pg5-draft-transcript` |
| `opaque-lookalike` | an opaque-only id presented as a reference | `opaque_lookalike_counted:pg5-opaque-lookalike` |
| `mismatched-build` | `rendering_pack` pinned to `0.9.0` | `build_mismatch:rendering_pack` |
| `admission-on-open` | one automatic task admitted on open | `admission_on_open:1` |
| `execution-on-open` | one producer execution on open | `execution_on_open:1` |
| `descriptor-missing-accepted` | the missing descriptor imported | `descriptor_accepted_without_match:missing` |
| `descriptor-mismatched-accepted` | the mismatched descriptor imported | `descriptor_accepted_without_match:mismatched` |
| `project-pack-export-not-refused` | the `project_*` export not refused | `project_pack_export_not_refused:project_stage` |
| `copy-without-declared-binding` | the carried copy declares no binding | `copy_without_declared_binding` |

The archive controls are `WriterZipTest` in
[test_local.py](test_local.py), because a real export is built into a
temporary directory rather than committed: a good writer archive written
with stdlib `zipfile` passes and every embedded digest re-verifies, and
four tampered archives each fail on their own code — a `media/` name
carrying a wrong digest (`zip_entry_digest_mismatch:`), an entry whose
bytes no longer hash to its name (`zip_entry_digest_mismatch:`), a missing
`manifest.json` (`zip_entry_missing:`) and an undeclared extra entry
(`zip_entry_extra:`).

## Replay instructions

The full sequence is [journey.md, Joined replay](../journey.md#joined-replay),
steps 1–5: rebuild Café twice from SWN-7 with a graphic above each use and
independent ids, trim B by twelve frames and change B's tint on the editable
examples, export through both ARC-6 writers, then reopen the approved archive
offline with the matching descriptor installed and execution unavailable.
Record the boot, the two edits, the export, the offline reopen and the three
negative controls, and preserve the first failing step.

From the Dev root:

```text
python3 -m unittest discover -s plans/138-portable-producers-in-the-stage/evidence -p test_local.py
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --join plans/138-portable-producers-in-the-stage/evidence/join.json
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-join plans/138-portable-producers-in-the-stage/evidence/join.json
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-pinned-manifest MANIFEST.json --frozen FROZEN.json
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-receipt RECEIPT.json --zip ARCHIVE.zip --render RENDER.json --import IMPORT.json
python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --frozen-manifest MANIFEST.json --receipt RECEIPT.json --zip ARCHIVE.zip --repo-dir DIR
```

`--join` prints `OK joined-replay` and one `OK rejected <control> (<rule>)`
line per control, and exits 0 only when the good receipt passes and every
control is detected. `--emit-join` regenerates the committed
[join.json](join.json) exactly, so the fixture cannot drift from its
generator; the tests assert the round trip.

`--frozen-manifest` judges a receipt by a manifest **read from disk**: the
mode never rebuilds or rewrites it, so a frozen Release 18 manifest
decides the verdict with no pin of this script's involved. `--receipt`,
`--zip` and `--repo-dir` are all mandatory: without the caller's own receipt
or archive the mode would grade this script's built pins or skip the entries
the archive holds, and without the repositories it could accept a manifest no
build ever ran. `--zip` names a real archive whose entries and digests are
then verified against the manifest's pin. It exits 0 when the receipt
satisfies the manifest, 1 with one `FAIL <problem>` line per problem, and 2
on bad usage.

## The TF-4 film recipe and the frozen manifest

The frozen path grades a real film, not this record's synthetic one (R1.24).
`build_pinned_manifest` no longer merges FROZEN.json over the plan-tip
manifest: `target`, `copy`, `transcripts` and `portability` come from the
frozen tuple or from [`tf4_recipe.json`](tf4_recipe.json), and a value neither
names fails closed. `--emit-pinned-manifest OUT --frozen FROZEN.json
[--recipe tf4_recipe.json]` prints one `FAIL` line per problem, writes nothing
and exits 1 on:

- `frozen_pin_missing:<section>.<field>` for any value of `target`
  (`project`, `timeline`, `graphic_ids`), `copy` (every identity field),
  `transcripts` (`declared`, `excluded`), `portability` (every pin) or the four
  `build` commits that neither FROZEN.json nor the recipe supplies;
- `frozen_pin_synthetic:<section>.<field>` for a value still equal to the
  synthetic film's — the `pg5-*` ids, the `py-fixture-rgba` renderer, the
  `rev-A`/`rev-B` revisions, the snapshot built from them, or a ZIP entry
  named after `ZIP_PLATE_BYTES`. Only the values the contracts fix are exempt:
  `copy.contract`, `portability.project_pack_element`, `declared_binding`, the
  zero open-time admission and execution counts, and the writer's own
  `manifest.json` and `timeline.json` entry names;
- `frozen_pin_contradicts_recipe:<section>.<field>` for a FROZEN.json value
  that differs from the one the recipe derives.

The recipe seeds project `tf4-cafe-twice`, timeline `tf4-cafe-twice-timeline`,
graphics `tf4-graphic-a` and `tf4-graphic-b`, the Remotion graphic
(renderer `remotion-js`, composition `tf4-tint-square`, its props and the
`tf4-remotion-descriptor/v1` descriptor), the transcripts
`tf4-transcript-main` (declared) and `tf4-draft-transcript` (excluded), and a
real playable plate: `--emit-plate PLATE.avi` writes a 144-frame, 24 fps AVI of
uncompressed 16x12 frames where frame N is gray level N (so source frames 95,
24 and 83 read 95, 24 and 83), with 288,000 samples of 48 kHz PCM. The recipe
pins the plate's SHA-256 and `derive_film` refuses a plate that no longer
matches it. Before the run the recipe fixes the archive entries
(`manifest.json`, `timeline.json`, `media/<plate sha256>` and
`transcripts/<plate sha256>.tf4-transcript-main.json`), the remaps, the copy
identity's `contract`, `timeline`, `clip`, `renderer`, `snapshot` and
`checked_sources`, and the SWN-7 frame samples.

Values the run generates are checked, not derived:

- **revision** is written by the product when step 1 saves the exact current
  copy. It is supplied as FROZEN.json `copy.revision` after that step; the
  emitter refuses it when absent (`frozen_pin_missing:copy.revision`) or
  synthetic. The receipt must then carry it in `saved_identity.revision` and
  `copy.identity.revision` (`identity_mismatch:revision`,
  `stale_presented_as_current`) and match the pin
  (`identity_not_pinned:revision`), so an older or later render cannot stand in.
- **snapshot** is derived before the run as `snapshot_digest(remotion props,
  {"plate": "tf4-plate"}, lossless-rgba-v1)`; the receipt's copy identity must
  equal it (`identity_not_pinned:snapshot`). A product snapshot that differs is
  a finding, not a value to repin.
- **copy digest** is the plate digest above: the real ZIP must hold the
  `media/<digest>` and `transcripts/<digest>.<id>.json` entries whose bytes and
  declared `media_id` hash to it (`zip_entry_digest_mismatch`,
  `zip_entry_missing`), read from the archive rather than from the receipt.

## Producing RENDER.json, IMPORT.json and the export ZIP

`--emit-receipt` reads three artifacts from an installed run — the export
`ARCHIVE.zip`, `RENDER.json` and `IMPORT.json` — and no landed command writes
the two JSON files yet. The writer is named here rather than invented:

- **The step that writes `RENDER.json`** is the render side of the installed
  joined replay on the frozen candidate, [journey.md, Joined replay](../journey.md#joined-replay)
  steps 1-2: rebuild Café twice from SWN-7 with a graphic above each use, trim
  B by twelve frames and change B's tint on the editable examples, render
  explicitly and save the exact current copy (step 1), then check the sampled
  frames and the score (step 2). It writes the `build`, `target`, `comparisons`,
  `saved_identity` and `copy` sections.
- **The step that writes `IMPORT.json`** is the import side, steps 3-4: export
  this revision through both ARC-6 writers (step 3), then reopen the approved
  archive offline on the second installation with the matching descriptor
  installed and execution unavailable (step 4). It writes `transcripts` plus the
  portability observations apart from the archive itself (`zip` and
  `zip_entries` are read from the ZIP). The ZIP is the ARC-6 `export_timeline`
  archive whose bare entry names are pinned above.
- **The command that emits those two files is not landed.** On the frozen
  build the operator runs those steps by hand and captures the two section
  sets; `--emit-receipt` then turns `ARCHIVE.zip`, `RENDER.json` and
  `IMPORT.json` into the `pg5.joined-receipt/v1` the comparator grades.

## Claims left

- **TF-4** owns the installed replay: the same comparison on the frozen
  Release 18 candidate, with every build pin re-read there, the archive
  written and reopened offline on a second installation, and the three
  journey negative controls run in the product rather than in this oracle.
- Every number in this record is synthetic and is not a measurement; the
  timing, cost and admission counts stay with TF-3 and TF-4.
- The portability section is a synthetic oracle over the plan-tip landed
  receipts: the publication-media membership, ZIP entry names, remaps,
  descriptor refusal, binding and admission/execution counts are read from
  the pinned records, not measured on the frozen candidate. TF-4 re-reads
  every one of them in the product.
- The pinned ZIP entry names follow the writer's bare naming
  (`fields.md:230`), and the payloads the two digest families hash are this
  record's synthetic archive contents, not bytes an `export_timeline` run
  produced: their digests are real SHA-256 values of those payloads, and
  `WriterZipTest` re-derives them from a real archive built with stdlib
  `zipfile`. The archived bytes a product export writes on the frozen
  candidate are TF-4's reading.
- The manifest is a plan-tip manifest. Until Plan 136 lands on
  `release/18/main` and its Dev records reach `main`, the Agent and App
  `plan-136` heads are not ancestors of their `release/18/main` heads.
- **The dev provenance records are plan-tip, not `main`-reachable.** `pg4`
  names `d7b60c7bf436c5971ed5413f6cb58f05fc8b026a` and `swn10a`
  `c2a7e7ed314aee719c3dafb733f6b00813ba09e8`; `git merge-base --is-ancestor`
  exits 1 for both against astrid-dev `origin/main`
  (`fdb2802ef75f5afe1ac6ebf76fa80a0b777ee4fd`), and the `pg4`/`swn10a` receipt
  pins they carry (`3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3`,
  `3ae9ba471ce87e7a7782beffb805a838a78c809e`) are off `main` too, so **no
  `main` commit can honestly carry them**. A frozen `dev = main` run therefore
  fails closed (`unjoined_build:dev:pg4`) until `FROZEN.json` supplies its own
  `receipts` and `provenance`; nothing here fakes that ancestry. TF-4 supplies
  the real `main`-reachable pins when it runs the frozen candidate.
- **No landed command writes `RENDER.json` or `IMPORT.json`.** The writers are
  the render side (steps 1-2) and the import side (steps 3-4) of the installed
  joined replay ([journey.md#joined-replay](../journey.md#joined-replay)),
  named above; the emitter itself is TF-4 work. `--emit-receipt` consumes the
  two files once that run has written them.
- The TF-4 recipe's product-side names (the `tf4-tint-square` composition, the
  `tf4-remotion-descriptor/v1` descriptor) and the product's own snapshot
  algorithm are this record's expectations, not yet read from an installed
  build: a product that names them differently fails the frozen comparison and
  is reported, not repinned.

No installed claim is made by this file.
