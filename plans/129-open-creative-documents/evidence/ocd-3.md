# OCD-3 — Define asset and placement choices

12 Dec 2026 · [Tasks](../tasks.md) · [Lane brief](../../../releases/18/briefs/timeline-format.md) · [Card check](card-check.md)

## What this records

Proposed resolution and pinning rules for assets, placements and composition alternatives: file references, managed-ID references, immutable (digest-pinned) assets, default-following placement scope and local (pinned or overridden) placement scope. Four hand maps cover the cases the card names: unrelated local overrides, relocation, a conflicting selection and a missing digest. The first half of map 3 is also the shared-definition scope case from [Café twice](../acceptance.md#café-twice): pin one use, move the default, only the follower changes.

([Accepted baseline](https://github.com/banodoco/astrid-dev/blob/998ad05377e778650aa7280d7d138937e5792264/plans/129-open-creative-documents/evidence/ocd-1.md) at `998ad05377e778650aa7280d7d138937e5792264`, read with `git show` from that pin, is the only source baseline used. [Acceptance](../acceptance.md) and the shared [end-state](../end-state.md) supply the cases and the boundary rules.)

This file is a records-only design proposal. It implements no resolver, resolves no real media and executes no producer. Surface syntax below is a sketch to test the rules, not a decided grammar; [OCD-7](../../../plans/129-open-creative-documents/tasks.md) freezes any grammar. Open choices are flagged for [OCD-2a comparison](#choices-flagged-for-ocd-2a-and-rs1).

## Shared assumptions

These are taken from OCD-1 and Café twice and are not re-decided here. If OCD-2 settles identity or clock rules differently, the attachment points in this file move with them (see [disagreements](#disagreements-with-sibling-cards)).

- Source, use, revision, resolved asset and rendered output are separate things. A placement (use) refers to a reusable definition; it does not copy it ([tasks OCD-2 scope](../tasks.md)).
- OCD-1 trace distinction reused: occurrence placement `start_ms` 1650 is placement-owned, while clip `clip-2` stays at local `at` 0 inside its definition. Placement-owned facts and definition-owned facts must not be stored in the same place.
- A display name alone never selects. Resolving the display name Café must return both placements as choices; a repeated label is ambiguous, never a silent pick ([acceptance scope and conflicts](../acceptance.md#café-twice)).
- Changing the target after inspection must leave the newer value intact: a stale edit is refused, with no partial write ([acceptance conflicts](../acceptance.md#café-twice)). Resolution below follows the same rule.
- An older publication reopens with its original dependencies ([acceptance scope](../acceptance.md#café-twice)). So a publication must freeze what each placement resolved to. Current defaults must not reach back into an old publication.
- The resource resolver resolves references to admitted resources. It does not own editing or rendering semantics ([end-state boundary table](../end-state.md#boundary-and-responsibility)). Parse, format, inspect and validate never resolve-and-execute; resolution is a separate, explicit step.
- Independently sampled mains flag from OCD-1 carries over. Nothing here assumes a joined installed tuple, and no statement here is a claim about installed behaviour.

### Café twice numbers (hand-checked basis for every map below)

One reusable plate definition at revision 7, at least 96 frames. Two placements, each starting at source frame 24. Integer frames at 24 fps, half-open ranges, 48 kHz sound.

| Object | Before | After the Cafés-twice trim |
| --- | --- | --- |
| First placement | [0,72), source [24,96) | unchanged |
| Second placement | [72,144), source [24,96) | [72,132), source [24,84) |
| Gap | empty | [132,144) black |
| Score | [0,144) | identical, 288,000 samples per channel |

Hand checks: 96 − 24 = 72 frames, so [0,72) is filled exactly. Output frame 71 shows source frame 24 + 71 = 95. Output frame 72 shows source 24 (second placement start). Trimmed second placement: 132 − 72 = 60 frames and 84 − 24 = 60 source frames, so output frame 131 shows source 24 + (131 − 72) = 83, and frames [132,144) are the 12 black gap frames. Sound: 144 / 24 = 6 seconds, and 6 × 48,000 = 288,000 samples per channel. These are the [acceptance](../acceptance.md#café-twice) values, recomputed by hand here; no new timing rule is introduced.

## Vocabulary (proposed)

| Term | Meaning | Not this |
| --- | --- | --- |
| Family | A logical slot with a role (picture, sound, named producer input) and a declared default member. Example: `cafe-plate`, role picture. | A file, or a rendering engine |
| Member / alternative | One concrete asset that can fill a family. Example: rev 7 plate bytes, rev 8 plate bytes. | A placement |
| Locator | How to find candidate bytes: a document-relative file path, or a managed ID for a resolver. | Proof of which bytes were found |
| Pin | A digest (and, for compositions, a revision) that fixes exactly which member or revision a reference means. | A locator |
| Resolved asset | The member a placement evaluates to after selection, location and digest checks. | The family, or the display name |
| Placement (use) | One use of a definition in a composition, with its own position, source offset and local overrides. Café-1 and Café-2 are two placements of one definition. | The definition itself |
| Default-following scope | The placement carries no local selection. It resolves to the family's current default member. | Pinned |
| Local scope | The placement carries its own selection, pin or override. It is insulated from default moves. | A copy of the definition |
| Local override | A placement-owned value unrelated to asset identity: trim, source offset, track position, gain. It must survive a change of resolved member (see map 1). | A new definition |
| Composition alternative | A revision of a reusable composition definition (for example shot revision 7 versus 8). A placement follows the current revision or pins one revision. | An asset alternative |

The central proposal, choice C1 in [the flagged list](#choices-flagged-for-ocd-2a-and-rs1): locator and pin are orthogonal. A reference is a locator (file or managed ID) plus an optional pin. An immutable asset is not a third locator kind; it is a reference whose pin is present and checked. OCD-2a must test this against the disjoint-kinds reading.

## Asset references

Sketch syntax only. Field names are placeholders for OCD-7; the rules under each sketch are the claim being recorded.

### File reference

```text
asset cafe-plate@rev7
  locator file "media/cafe-plate.rev7.mov"
  role picture
  pin sha256:<digest of the rev7 bytes>
```

- The path is relative to the document (its declared base), never to the process working directory. Resolution must give the same result after the folder moves (map 2).
- Absolute paths are proposed as invalid in the portable profile (choice C2). A host-local profile may accept them only if it says so.
- A digest may be absent on a floating file reference in a working document. If a digest is present, it is checked and a mismatch is a hard failure (rule R4). Presence of the file with a different name is never a substitute.
- The role is declared by the family, not guessed from a file extension.

### Managed-ID reference

```text
asset cafe-plate@rev8
  locator managed "example-namespace/cafe-plate/rev8"   # opaque to the document
  role picture
  pin sha256:<digest of the rev8 bytes>
```

- The document stores an opaque typed identifier. It does not store a host path, a database row or a URL convention. OCD-10e later requires an independent managed-ID resolver for examples; the document must still parse and inspect without one.
- Resolution is delegated to a named resolver in an admitted context ([end-state](../end-state.md#boundary-and-responsibility): the resolver resolves, it does not edit or render). Without that resolver, without the ID, or with a revoked ID, resolution is `unresolved`, named in the result. It never falls back to a same-named file.
- Namespace syntax and authority are undecided here (choice C5). The portable claim is only that the ID is opaque, typed and optionally digest-pinned, exactly as a file locator is.

### Immutable asset (digest pin)

- A pin is `sha256:` followed by 64 hex characters over the candidate bytes. Format check by hand against OCD-1 inventory values: `e304773208ff96cea0dca545c69cfa3fcb7ef605c01c306017ed8bcfc654a6b5` counts as 10+10+10+10+10+10+4 = 64 hex characters, and `655a9a0d29af5d483056a90495749c6a9e05cb8f8da3c686560f28fc541cac0c` counts the same way. Those two values are quoted from the OCD-1 fixture inventory (26,257 B archive and 10,282 B publishable bundle) and are used here only to fix the format by hand. Café plate digests below are symbolic (`D7`, `D8`) because no café media file exists in this baseline; no digest is invented for it.
- Same pin, different bytes: refused (`DIGEST_MISMATCH`). Different bytes need a new member and a new pin; bytes are never edited in place under an existing pin. This is what makes an old publication reopenable: the publication records the pin, and any later location that supplies matching bytes is the same asset.
- A pin with no digest is not a pin. A reference that claims immutable scope but carries no digest is `missing-digest` (map 4), never silently treated as pinned and never silently floated forward.

## Placement scope: default-following and local

| Scope | Stored on the placement | Effect of moving the family default |
| --- | --- | --- |
| Default-following | Nothing about asset identity. Position, source offset and local overrides may still be present. | The placement resolves to the new default. All followers move together. |
| Local pin | Member identity plus digest pin (for compositions: definition revision). | No effect. The placement keeps the pinned member. |
| Local alternative selection | A chosen member, with or without a digest pin. | No effect on the choice. Without a pin the member is named but its bytes are not fixed until publication snapshots the digest. |
| Local override only | Trim, source offset, position or gain. No asset choice. | The placement still follows the default for identity, and its overrides are kept unchanged (map 1). |

Rules that follow from the acceptance scope case:

- Pin one use to the original, move the default, and only the follower changes ([acceptance](../acceptance.md#café-twice)). A pin is therefore a placement-local fact. It is never written into the shared definition.
- Editing the shared definition (changing the plate) changes every default-following placement that uses it. Trimming one placement never edits the definition. The two operations target different objects and diagnostics must say which object was targeted.
- Local overrides are placement-owned and asset-unrelated. A member change must not rewrite them. The only exception is a capacity failure: if the new member cannot supply the requested source range, resolution reports the range failure (R9). It does not silently clamp the trim to fit.
- Scope is per placement, per family. Pinning Café-1's picture asset says nothing about Café-1's sound, and nothing about Café-2. There is no placement-wide hidden pin, and any document-level selection is explicit and reported like any other scope (R2).

## Composition alternatives

A reusable composition definition has revisions, just as a family has members. The same scope rules apply one level up, and the two levels compose:

| Placement choice | What it fixes | What still follows the default |
| --- | --- | --- |
| Pin composition revision 7 | The definition content at rev 7, including rev 7's own asset pins as recorded in rev 7 | Nothing inside that definition. A later asset-default move does not reach into rev 7. |
| Follow composition default | The definition's current revision | That revision's asset pins, and any placement-local asset pin (below) |
| Local asset pin inside a followed composition | Only that asset, for that placement | The composition revision and all other assets |

Precedence when both levels speak: a placement-local asset pin wins for that asset; a pinned composition revision wins over the current composition default and carries its recorded asset pins with it. A placement cannot pin an asset inside a composition revision it did not also pin or follow consistently; if the pinned revision has no such family, resolution reports the missing family instead of borrowing another revision's asset.

Cycle note: nested composition references must be acyclic for resolution ([acceptance conflicts](../acceptance.md#café-twice) require a cycle case). A cycle is a resolution refusal naming the cycle, not a partial evaluation. Clock and identity invariants for cycles belong to OCD-2; this file claims only the refusal shape.

## Resolution and pinning rules (proposed)

- R1. Parse, inspect, format and validate never resolve media and never execute a producer. Resolution happens only in an explicitly admitted context (render, publish, export, or a named resolve query).
- R2. Effective selection order, highest first: placement-local pin; placement-local alternative selection; composition or document-level selection; family default. The winning source is reported with every result (R12). A difference between scopes is not an error; it is the mechanism pins exist for (choice C3).
- R3. A file locator resolves against the document's declared base, which for a portable example is the document folder. It never resolves against the process working directory, and a display name is never a locator. Querying by display name returns every matching placement; ambiguity is reported, not chosen.
- R4. If a digest pin is present, candidate bytes must match it exactly. Mismatch is `DIGEST_MISMATCH`: hard failure for that placement, no substitution, no fall-forward to the default, no nearest-file guess.
- R5. A claimed pin without a digest is `MISSING_DIGEST`. The placement stays in the document, unresolved. Publication of that placement is refused until a digest is supplied (choice C4). A floating reference with no pin claim may resolve by locator alone in a working document; publication snapshots its digest (R10).
- R6. Missing locator targets are `UNRESOLVED` with a named cause: file absent, resolver absent, managed ID absent or revoked. The placement is retained, other placements are unaffected, and a required unresolved placement refuses a complete render instead of being silently omitted ([design principles](../design-principles.md): never silently omit a required contribution).
- R7. Two different selections at the same scope for the same placement and family are `CONFLICTING_SELECTION`. So is a pin whose digest belongs to no member of the family, or a member whose role does not match the family slot. The edit or resolution that introduces the conflict is refused whole; the document is unchanged.
- R8. Conflicts are checked against the basis the editor inspected. If the target changed after inspection, the stale operation leaves the new value intact ([acceptance conflicts](../acceptance.md#café-twice)). A resolution result therefore names the family default revision and member digest it was computed against.
- R9. An alternative must satisfy the family role and supply the requested source range. If it cannot, resolution reports `RANGE_EXCEEDS_MEMBER` (or the role equivalent). It never clamps, extends or retimes the placement to fit (choice C7 fixes the minimum checks for v0).
- R10. Publication freezes, per placement: definition revision, family, member, digest and selection source. Reopening a publication uses exactly that frozen set, ignoring current defaults (map 4, second half). This is the mechanism behind the acceptance reopen rule; without it pinning cannot make an old publication reproducible.
- R11. Relocation invariance: the resolved asset depends on the base-relative locator, the resolver namespace and the digest — never on the absolute location of the folder. Moving a self-contained document folder changes no resolution result (map 2).
- R12. Every resolution result is machine-readable and names: placement id, family, selected member, digest (or none), selection source (`local-pin`, `local-selection`, `document-selection`, `family-default`, `publication-pin`), status, and the basis revision it was resolved against. A reader must be able to answer "why this asset?" from the result alone.

## Hand maps

Shared setup for all maps, reset per map. Family `cafe-plate`, role picture. Member rev 7 (digest `D7`, at least 96 frames) is the initial default. Member rev 8 (digest `D8`) is assumed to hold at least 96 frames wherever a map moves the default to it; a shorter rev 8 would trigger R9 instead, and maps say so where it matters. Café-1 at [0,72), source offset 24. Café-2 at [72,144), source offset 24. Both default-following unless a map says otherwise. Sound is the unchanged [0,144) score, 288,000 samples per channel, in every map.

### Map 1 — Unrelated local override survives a default move

Hand change, in order: (1) trim Café-2's end by 12 frames as a placement-local override; (2) move the family default from rev 7 to rev 8. The trim is unrelated to asset identity: it names no member and no digest.

| Object | Expected result | Hand check |
| --- | --- | --- |
| Café-1 | [0,72), source [24,96), resolves rev 8 / `D8`, source `family-default` | 96 − 24 = 72 frames fills [0,72); output 71 shows source 95 of rev 8 |
| Café-2 | [72,132), source [24,84), resolves rev 8 / `D8`, source `family-default`; trim override unchanged | 132 − 72 = 60 placed frames, 84 − 24 = 60 source frames; output 131 shows source 83 |
| Gap and score | Gap [132,144) black; score identical, 288,000 samples per channel | 12 gap frames; 144 / 24 × 48,000 = 288,000 |
| Definition | Rev 7 definition not edited by the trim; rev 8 becomes the default member | The trim lives on the Café-2 placement only |

Expected diagnostics: none. The point of the map: a default move changes identity for both followers, and changes no placement-owned fact. If rev 8 held fewer than 96 frames, Café-1's source [24,96) would fail R9 with `RANGE_EXCEEDS_MEMBER` and Café-2's [24,84) might still pass; neither range would be silently clamped.

### Map 2 — Relocation of the document folder

Setup: a self-contained folder `cafe/` holds the document and `media/cafe-plate.rev7.mov`. Both placements use the file locator `media/cafe-plate.rev7.mov` with pin `D7`. Hand change: move the whole folder, layout unchanged, from one absolute root to another. Resolve again from the new location, with a working directory elsewhere.

| Variant | Expected result |
| --- | --- |
| Document-relative file locator (proposed portable form) | Both placements resolve rev 7 / `D7` exactly as before. Ranges, gap and score unchanged. Relocation invariance (R11) holds because the locator is base-relative and the pin checks bytes, not location. |
| Working-directory-relative path | Fails once the working directory is not the document folder: `UNRESOLVED` file absent. This variant is refused by R3, so the failure is a spec refusal, not a silent wrong file. |
| Absolute path to the old root | After the move the locator names a place that no longer holds the folder: `UNRESOLVED` file absent. If unrelated bytes sat there, the pin would make it `DIGEST_MISMATCH` instead of a silent substitution. Proposed invalid in the portable profile (C2). |
| Managed-ID locator for the same member | Resolves in a context that provides that resolver namespace, from any folder location. In a clean environment with no such resolver: `UNRESOLVED`, cause resolver absent (R6). The document still parses and inspects; only resolution waits. |

Expected diagnostics: none for the document-relative variant. The map separates two claims that are often merged: the file variant is standalone but location-bound to its folder; the managed variant is location-free but resolver-bound. Neither may borrow the other's success.

### Map 3 — Conflicting selection, and the scope case

Reset ranges to the before-trim state ([0,72) and [72,144)) so only selection varies. Hand change, first half: pin Café-1 locally to rev 7 / `D7`; move the family default to rev 8 / `D8`. Café-2 carries no local selection.

| Object | Expected result | Why |
| --- | --- | --- |
| Café-1 | [0,72), source [24,96), resolves rev 7 / `D7`, source `local-pin` | Local pin outranks the family default (R2). This is the acceptance scope case: pin one use, move the default, only the follower changes. |
| Café-2 | [72,144), source [24,96), resolves rev 8 / `D8`, source `family-default` | No local selection, so the new default applies. Output 72 shows source 24 of rev 8. |
| Report | Names the overridden default for Café-1 (`local-pin` over `family-default` rev 8 / `D8`, basis recorded) | Cross-scope difference is reported, not an error (R2, R12; choice C3) |

Hand change, second half: a merged or hand-edited document now carries two local pins on Café-1 for the same family: rev 7 / `D7` and rev 8 / `D8`.

| Object | Expected result |
| --- | --- |
| Café-1 | `CONFLICTING_SELECTION` (R7). The change that introduced the second pin is refused whole; Café-1 keeps the single rev 7 / `D7` local pin from the first half. |
| Café-2, gap, score | Unchanged: rev 8 / `D8` by `family-default`, gap state and score as in the first half. No partial write. |
| Same code, other forms | A pin whose digest belongs to no member of `cafe-plate`, or a sound member selected for the picture slot, is likewise `CONFLICTING_SELECTION`, refused whole. |

### Map 4 — Missing digest on a claimed pin

Reset to map 3 first-half state, then remove the digest from Café-1's rev 7 pin, leaving the claim of pin scope and the file locator, with no digest value.

| Object | Expected result |
| --- | --- |
| Café-1 | `MISSING_DIGEST` (R5). Status unresolved; the placement, its locator and its [0,72) source [24,96) facts stay in the document. It does not fall forward to rev 8 / `D8`, even though rev 8 is the current default and could fill the slot. |
| Café-2 | Unchanged: [72,144), source [24,96), rev 8 / `D8` by `family-default`. |
| Publish and render | Publication of Café-1 refused until a digest is restored; a complete render is refused rather than rendering Café-1 with guessed bytes (R5, R6; choice C4). Parse, inspect and format still work (R1). |

Two contrasts, by hand. (a) Digest present, bytes differ: `DIGEST_MISMATCH` (R4), same refusal, different cause — the pin exists and the candidate bytes are wrong. (b) Recovery through publication: a publication frozen while the default was rev 7 recorded per-placement pins under R10, including `D7` for both placements (selection source `publication-pin`). Reopening that older publication resolves both placements to rev 7 / `D7` from the frozen set, ignoring the current rev 8 default and ignoring the working document's lost digest. The working document is not rewritten by the reopen; the publication's frozen set governs publication-shaped reads.

## Alternatives considered

| Alternative | Why it fails a map |
| --- | --- |
| Copy the definition into each placement | Two copies diverge silently; there is no default to move and no pin to keep (acceptance rejects this shape for OTIO). Map 3 has nothing to conflict or to follow. |
| Resolve by display name | Café-1 and Café-2 share the name Café. Selecting by name picks one silently or refuses every edit. R3 requires the name query to return both placements. |
| Floating latest everywhere, no pins | Map 3 first half and map 4 recovery both become impossible: moving the default rewrites the pinned use and every old publication. |
| File paths only, absolute | Fails relocation (map 2) and cannot name a managed catalog asset without leaking a host path into the document. |
| Managed IDs only | Fails independence: a clean-environment reader with no Astrid catalog cannot resolve a plain local example, contradicting the standalone goal. Map 2 file variant must work with no resolver present. |
| Digest only, no locator | A digest names bytes but not where to find them. Standalone use then needs a catalog anyway. Locator plus pin keeps both halves explicit. |
| Silent fallback to the default on any failure | Map 4 Café-1 would quietly become rev 8. That is a wrong-target write with a plausible picture, the failure acceptance blocks outright. |

## Choices flagged for OCD-2a and RS1

Each choice states the recommendation in this file, then what OCD-2a must show on the same edit in all three representations (current sheet and SDK, OTIO with conventions, compact text sketch) before RS1 relies on it. Mark any representation that cannot carry the rule as `requires convention`, `export only` or `refused`, per acceptance.

- C1. Locator and pin orthogonal, versus three disjoint reference kinds (file, managed-ID, immutable). Recommendation: orthogonal (R1–R12 assume it). OCD-2a: show a pinned managed reference and an unpinned file reference in each representation, or record the loss.
- C2. Absolute file paths invalid in the portable profile, versus allowed with a warning. Recommendation: invalid (map 2). OCD-2a: check whether the sheet or OTIO sketch can even express the distinction, or whether it must be a convention.
- C3. Cross-scope selection difference reported as `local-pin` over default, versus hard error. Recommendation: report and proceed (map 3 first half). OCD-2a: verify a fresh reader can answer "why this asset?" from each representation's resolution result (R12).
- C4. Missing digest blocks publication and complete render of that placement, but never parse, inspect or format. Recommendation: as stated (map 4). OCD-2a: check the draft-preview consequence; a preview that substitutes the default silently violates R5 and must be named as such.
- C5. Managed-ID namespace and authority syntax undecided. Recommendation: treat the ID as opaque and typed in the core; authorities are resolver business. OCD-2a: confirm no representation needs to parse inside the ID to carry selection or pin semantics.
- C6. Family default declared in the document, versus held in an external catalog. Recommendation: in-document default for the portable profile, so a standalone file carries its own following behaviour; a catalog may still be the resolver behind a managed locator. OCD-2a: test moving the default as a text edit in each representation.
- C7. v0 alternative checks: role match plus source-range capacity (R9). Recommendation: minimum only; geometry, colour and codec equivalence belong to renderer profiles (OCD-4 boundary). OCD-2a: hand it the shorter-rev-8 variant from map 1 and record refuse-versus-clamp per representation.
- C8. Authorized-root and symlink enforcement is host resolver policy, not document semantics. Recommendation: the document records locators and pins only; OCD-10e owns the reject list (mismatched digest, absent resource, symlink outside the authorized root, revoked managed ID). OCD-2a: flag any representation that bakes a root policy into the file shape.

## Disagreements with sibling cards

- OCD-2 owns clock and identity invariants. If OCD-2 defines placement identity differently from the occurrence-style separation reused here (placement position versus definition-local position, per the OCD-1 trace), pins and local overrides in this file attach to OCD-2's placement identity instead. The rules' behaviour in maps 1–4 is unchanged under either attachment, but the stored shape is not OCD-3's to settle.
- OCD-4 owns producer boundaries. This file assumes a producer's named media inputs are asset references of the same kinds (file, managed ID, optionally pinned), resolved by the same R1–R12. If OCD-4 mints a separate input-reference shape, the duplication must be reconciled at OCD-2a; two reference systems for one slot would break map 3's conflict rule.
- Grammar surface is not claimed here. OTIO in particular has no native family-default or digest-pin concept, so OCD-3 expects `requires convention` or `export only` there until OCD-2a proves otherwise. Nothing in this file pre-judges that result.

## Claims left

- No resolver exists in this card and none was run. Every resolution result above is a hand-derived expectation from the stated rules, not an observed product behaviour.
- Café digests `D7` and `D8` are symbolic. The only real digest values used are the two OCD-1 inventory quotes, used for format checking only.
- No media was decoded, no producer executed, no publication written. Installed-tuple parity and migration behaviour belong to Release 19.
- Independently sampled mains and missing install evidence stay flagged exactly as in OCD-1; this file adds no joined-tuple claim.

## Proof

Focused proof for this card is the rule set R1–R12 plus the four hand maps: a second person can take the Café twice numbers, apply each hand change, and recompute every expected range, source label, gap frame and sample count from this file alone (96 − 24 = 72; output 71 → source 95; output 131 → source 83; 144 / 24 × 48,000 = 288,000), and can check the digest format against the two quoted 64-hex-character values from the OCD-1 inventory. Each map names its expected diagnostics, including the empty-diagnostic cases, so a checker that disagrees has a concrete value to fail on. Open choices C1–C8 are flagged for OCD-2a rather than settled silently.

Local docs checks for this file (venue check only; the records PR documentation-tests shards are the proof venue, so a local pass is not the proof):

```bash
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_check_docs.py
PYTHONDONTWRITEBYTECODE=1 /workspace/scratch/astrid-env/bin/python -m unittest discover -s scripts -p test_document_structure.py
```
