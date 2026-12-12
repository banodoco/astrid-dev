# OCD-3 — Define asset and placement choices

12 Dec 2026 · [Tasks](../tasks.md) · [Lane brief](../../../releases/18/briefs/timeline-format.md) · [Card check](card-check.md)

## What this records

Proposed resolution and pinning rules for assets, placements and composition alternatives: file references, managed-ID references, immutable (digest-pinned) assets, default-following placement scope (per family) and local placement scope (member choice or pin, per family; trim, position and gain alone do not pin). Four hand maps (Maps 1–4) cover the cases the card names: unrelated local overrides, relocation, a conflicting selection and a missing digest. The first half of Map 3 is also the shared-definition scope case from [Café twice](../acceptance.md#café-twice): pin one use, move the default, only the follower changes. One unnumbered two-level worked example in [Composition alternatives](#composition-alternatives) disambiguates precedence; it is not a fifth map.

([Accepted baseline](https://github.com/banodoco/astrid-dev/blob/998ad05377e778650aa7280d7d138937e5792264/plans/129-open-creative-documents/evidence/ocd-1.md) at `998ad05377e778650aa7280d7d138937e5792264`, read with `git show` from that pin, is the only source baseline used. [Acceptance](../acceptance.md), the shared [end-state](../end-state.md) and the [design principles](../design-principles.md) supply the cases and the boundary rules.)

This file is a records-only design proposal. It implements no resolver, resolves no real media and executes no producer. Surface syntax below is a sketch to test the rules, not a decided grammar; [OCD-7](../tasks.md) freezes any grammar. Open choices are flagged for [OCD-2a comparison](#choices-flagged-for-ocd-2a-and-rs1).

## Shared assumptions

These are taken from OCD-1 and Café twice and are not re-decided here. If OCD-2 settles identity or clock rules differently, the attachment points in this file move with them (see [disagreements](#disagreements-with-sibling-cards)).

- Source, use, revision, resolved asset and rendered output are separate things. A placement (use) refers to a reusable definition; it does not copy it ([tasks OCD-2 scope](../tasks.md)).
- OCD-1 trace distinction reused: occurrence placement `start_ms` 1650 is placement-owned, while clip `clip-2` stays at local `at` 0 inside its definition. Placement-owned facts and definition-owned facts must not be stored in the same place.
- A display name alone never selects. Resolving the display name Café must return both placements as choices; a repeated label is ambiguous, never a silent pick ([acceptance scope and conflicts](../acceptance.md#café-twice)).
- Changing the target after inspection must leave the newer value intact: a stale edit is refused, with no partial write ([acceptance conflicts](../acceptance.md#café-twice)). Resolution below follows the same rule.
- An older publication reopens with its original dependencies ([acceptance scope](../acceptance.md#café-twice)). So a publication must freeze what each placement resolved to as a dependency snapshot. Current defaults must not reach back into an old publication, and a working-document pin must not alter an existing publication. The snapshot records digests and locators; it does not by itself supply or recover bytes at reopen (see [Immutable asset](#immutable-asset-digest-pin)).
- The resource resolver resolves references to admitted resources. It does not own editing or rendering semantics ([design principles boundary table](../design-principles.md#boundary-and-responsibility)). Parse, format, inspect and validate never resolve-and-execute; resolution is a separate, explicit step.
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
| Asset digest pin | A `sha256:` digest over one member's bytes, recorded on a reference. It fixes exactly which bytes a candidate must match. It covers asset content only, not definition structure or other assets. | A locator, a definition revision, or a publication snapshot |
| Definition revision | A versioned identity of a reusable definition's recorded content: its structure and its recorded references, selections and pins. Fixing a revision selects that recorded content; it does not by itself freeze bytes behind floating references inside it. | An asset digest, or a frozen dependency snapshot |
| Frozen dependency snapshot | A publication's closed per-placement record: definition revision, family, member, asset digest and selection source, as resolved at publication. Reopening uses it and ignores working defaults and working pins. It records digests and locators; it is not a byte store. | A working-document pin or selection |
| Resolved asset | The member a placement evaluates to after selection, location and digest checks. | The family, or the display name |
| Placement (use) | One use of a definition in a composition, with its own position, source offset and local overrides. Café-1 and Café-2 are two placements of one definition. | The definition itself |
| Inherited choice (per family) | The placement has no local member choice or pin for this family. R2 determines which shared choice it inherits. Trim, position and gain leave this unchanged. | A guarantee that the family default wins |
| Default-following scope (per family) | R2 reaches the family default only when the placement, selected definition revision and document all lack a choice or pin for that family. | A placement-wide state |
| Local scope (per family) | For one family, the placement carries its own member choice or asset digest pin. It is insulated from that family's default moves, for that family only. | A copy of the definition; insulation for other families |
| Local override | A placement-owned value unrelated to asset identity: trim, source offset, track position, gain. It must survive a change of resolved member (Map 1) and never insulates member identity for any family. | A new definition, or a pin |
| Composition alternative | A revision of a reusable composition definition (for example shot revision 7 versus 8). A placement follows the current revision or fixes one revision. Fixing the revision is not the same as freezing all resolved bytes. | An asset alternative, or a publication snapshot |

The central proposal, choice C1 in [the flagged list](#choices-flagged-for-ocd-2a-and-rs1): locator and asset digest pin are orthogonal. A reference is a locator (file or managed ID) plus an optional asset digest pin. An immutable asset is not a third locator kind; it is a reference whose asset digest pin is present and checked. Locator, asset digest pin, definition revision and frozen dependency snapshot are four separate recorded things; fixing any one does not automatically fix the others. OCD-2a must test this against the disjoint-kinds reading.

## Asset references

Sketch syntax only. Field names are placeholders for OCD-7; the rules under each sketch are the claim being recorded.

### File reference

```text
asset cafe-plate@rev7
  locator file "media/cafe-plate.rev7.mov"
  role picture
  asset-digest-pin sha256:<digest of the rev7 bytes>
```

- The path is relative to the document (its declared base), never to the process working directory. Resolution must give the same result after the folder moves (Map 2).
- Absolute paths are proposed as invalid in the portable profile (choice C2). A host-local profile may accept them only if it says so.
- A digest may be absent on a floating file reference in a working document. If a digest is present, it is checked and a mismatch is a hard failure (rule R4). Presence of the file with a different name is never a substitute.
- The role is declared by the family, not guessed from a file extension.

### Managed-ID reference

```text
asset cafe-plate@rev8
  locator managed "example-namespace/cafe-plate/rev8"   # opaque to the document
  role picture
  asset-digest-pin sha256:<digest of the rev8 bytes>
```

- The document stores an opaque typed identifier. It does not store a host path, a database row or a URL convention. OCD-10e later requires an independent managed-ID resolver for examples; the document must still parse and inspect without one.
- Resolution is delegated to a named resolver in an admitted context ([design principles](../design-principles.md#boundary-and-responsibility): the resolver resolves, it does not edit or render). Without that resolver, without the ID, or with a revoked ID, resolution is `UNRESOLVED`, named in the result. It never falls back to a same-named file.
- Namespace syntax and authority are undecided here (choice C5). The portable claim is only that the ID is opaque, typed and optionally digest-pinned, exactly as a file locator is.

### Immutable asset (digest pin)

- An asset digest pin is `sha256:` followed by 64 hex characters over the candidate bytes of that one member. It covers those asset bytes only; it does not cover definition structure, other assets or placement facts. Format check by hand against OCD-1 inventory values: `e304773208ff96cea0dca545c69cfa3fcb7ef605c01c306017ed8bcfc654a6b5` counts as 10+10+10+10+10+10+4 = 64 hex characters, and `655a9a0d29af5d483056a90495749c6a9e05cb8f8da3c686560f28fc541cac0c` counts the same way. Those two values are quoted from the OCD-1 fixture inventory (26,257 B archive and 10,282 B publishable bundle) and are used here only to fix the format by hand. Café plate digests below are symbolic (`D7`, `D8`) because no café media file exists in this baseline; no digest is invented for it.
- Same pin, different bytes: refused (`DIGEST_MISMATCH`). Different bytes need a new member and a new pin; bytes are never edited in place under an existing pin.
- A pin with no digest is not a pin. A reference that claims immutable scope but carries no digest is `MISSING_DIGEST` (Map 4), never silently treated as pinned and never silently floated forward.
- Historical bytes: a digest identifies and verifies bytes; it cannot recover missing files, and a snapshot is not a byte store. Access to the historical bytes is required at reopen. Three cases, no substitution in any of them: (i) original bytes are supplied by the recorded locator or resolver and match the digest — the placement resolves to the original member; (ii) the bytes are absent — `UNRESOLVED`, and a complete render or publication-shaped read that requires the placement is refused; (iii) bytes are present but do not match — `DIGEST_MISMATCH`, refused. In cases (ii) and (iii) there is no fall-forward to the current default, no nearest-file guess and no same-named substitute. Any later location that supplies matching bytes yields the same asset; a location that supplies no bytes or wrong bytes yields a refusal, not the asset.

## Placement scope: default-following and local

Scope is decided per placement and per family. A placement may follow the default for picture and pin sound, or the reverse. The table reads once per family. An explicit document selection is separate from the family default even when both are stored in the document (C6).

| Scope (for one family) | Stored on the placement | Effect of moving that family's default |
| --- | --- | --- |
| Inherited from the definition or document | No local member choice or asset digest pin for that family. | The winning shared selection under R2 stays in effect. Moving the family default alone leaves the chosen member unchanged. |
| Default-following | No local member choice or asset digest pin, and no definition or document selection for that family. | The placement resolves to the new default for that family. All followers for that family move together. |
| Local asset pin | Member identity plus asset digest pin for that family. | No effect for that family. The placement keeps the pinned member and bytes. |
| Local alternative selection | A chosen member for that family, with or without an asset digest pin. | No effect on the choice for that family. Without a pin the member is named but its bytes are not fixed in the working document; publication must snapshot the resolved digest or refuse under a pinned-only policy (R10). |
| Override only (still inherited) | Trim, source offset, position or gain. No local asset choice and no pin. | The overrides stay unchanged. Identity moves only if R2 reaches the family default (Map 1). An override alone never insulates identity. |

Rules that follow from the acceptance scope case:

- Start with two family-default followers. Pin one use to the original, move the default, and only the follower changes ([acceptance](../acceptance.md#café-twice)). A local pin or choice is a placement-local fact for one family. It is never written into the shared definition, and it never alters an existing publication. Changing a published result takes a new publication.
- Changing the shared plate in a new definition revision changes every use that follows that revision and inherits its plate choice. Trimming one placement never edits the definition. The two operations target different objects and diagnostics must say which object was targeted. A trim, move or gain change leaves the winning selection under R2 intact.
- Local overrides are placement-owned and asset-unrelated. A member change must not rewrite them. The only exception is a capacity failure: if the new member cannot supply the requested source range, resolution reports the range failure (R9). It does not silently clamp the trim to fit.
- Scope is per placement, per family. Pinning Café-1's picture asset says nothing about Café-1's sound, and nothing about Café-2. There is no placement-wide hidden pin, and any document-level selection is explicit and reported like any other scope (R2).

## Composition alternatives

A reusable composition definition has revisions, just as a family has members, but the levels fix different things. First identify the fixed or current definition revision. Its recorded content supplies the composition choice, if any, to [R2](#resolution-and-pinning-rules-proposed), the sole working rule for member selection.

| Working choice | What it fixes | What remains open |
| --- | --- | --- |
| Fix definition revision 7 | Rev 7's recorded locators, selections and asset digest pins. Only references already digest-pinned there fix bytes at this level. | R2 still applies. With no local choice and no recorded member choice or pin, the placement inherits a document selection if present, otherwise the family default. A named member without a digest still selects that member but leaves its bytes floating. |
| Follow definition default | The current revision supplies the recorded content. A new current revision replaces that content wholesale. | R2 applies to each family using the new revision's recorded choices. |
| Document selection (one family) | The member for uses that inherit this document choice under R2 | The family default remains independently editable. Clearing the selection exposes that default for those uses. |
| Placement-local asset pin or selection (one family) | Only that family's member identity and, with a pin, its bytes, for that placement | The definition revision choice and every other family |

If a placement-local pin names a family that the selected definition revision does not have, resolution reports the missing family instead of borrowing another revision's asset.

**Worked example — definition revision and asset choice.** Begin with trimmed Café-2 and no local asset choice. Both picture members are available, match their symbolic digests and supply at least 96 frames. The `cafe-plate` family default stays at member rev 8 / `D8`. The current shot revision 8 records the family with no member choice or pin. Shot revision 7 records a pin to member rev 7 / `D7`. Apply the changes in order. Every row keeps the 12-frame trim, output [72,132) and source [24,84), so output frame 131 still shows source frame 83.

| Working change to Café-2's inputs | Winning member | Source under R2 |
| --- | --- | --- |
| Follow shot revision 8. The document selects member rev 7. | rev 7 / `D7` | `document-selection` wins over the family default even though Café-2 has no local pin. |
| Clear the document selection. | rev 8 / `D8` | `family-default` now wins because all stronger choices are absent. |
| Select member rev 8 in the document. | rev 8 / `D8` | `document-selection` wins even though the member matches the family default. |
| Fix shot revision 7, keeping the document selection. | rev 7 / `D7` | `composition-selection` wins through the revision's recorded pin. |
| Select member rev 8 locally for Café-2 without a digest pin, keeping shot revision 7 fixed. | rev 8 / `D8` | `local-selection` overrides the recorded pin for this placement alone. |
| Replace that local choice with a pin to member rev 8 / `D8`. | rev 8 / `D8` | `local-pin` now requires those exact bytes for Café-2. |

Two variants start from the cleared document selection in the second row. Keeping shot revision 8 and adding a local pin to rev 7 gives `D7` by `local-pin`. Alternatively, if shot revision 7 recorded only the family, fixing that revision without a local choice would still give `D8` by `family-default`. Fixing a revision alone leaves a floating reference floating.

**Publication (R10).** Publishing the latter variant snapshots the resolved `D8` or, under a pinned-only policy, refuses. Only publication freezes the resolved dependencies for all placements at once. A publication read uses its frozen snapshot in place of R2. Neither working choices nor a new publication rewrite an earlier snapshot.

Cycle note: nested composition references must be acyclic for resolution ([acceptance conflicts](../acceptance.md#café-twice) require a cycle case). A cycle is a resolution refusal naming the cycle, not a partial evaluation. Clock and identity invariants for cycles belong to OCD-2; this file claims only the refusal shape.

## Resolution and pinning rules (proposed)

- R1. Parse, inspect, format and validate never resolve media and never execute a producer. Resolution happens only in an explicitly admitted context (render, publish, export, or a named resolve query).
- R2. For each placement and family in a working document, take the first present choice in this order — placement asset pin (`local-pin`), placement member choice (`local-selection`), pin or member choice recorded in the selected definition revision (`composition-selection`), document choice (`document-selection`), family default (`family-default`). Only absence allows the next choice. A failed check never triggers fallback. Fixing a definition revision selects its recorded content without freezing floating references. Trim, source offset, position and gain select no member. Report the winning source (R12). Different choices across scopes are valid (C3). Conflicting choices at the same scope are refused under R7. Publication reads use R10.
- R3. A file locator resolves against the document's declared base, which for a portable example is the document folder. It never resolves against the process working directory, and a display name is never a locator. Querying by display name returns every matching placement; ambiguity is reported, not chosen.
- R4. If an asset digest pin is present, candidate bytes must match it exactly. Mismatch is `DIGEST_MISMATCH`: hard failure for that placement, no substitution, no fall-forward to the default, no nearest-file guess.
- R5. A claimed pin without a digest is `MISSING_DIGEST`. The placement stays in the document, `UNRESOLVED`. Publication of that placement is refused until a digest is supplied (choice C4). A floating reference with no pin claim may resolve by locator alone in a working document; at publication it is either frozen by snapshotting its resolved digest or refused under a pinned-only policy (R10), never published as if already frozen.
- R6. Missing locator targets are `UNRESOLVED` with a named cause: file absent, resolver absent, managed ID absent or revoked. This includes historical bytes absent at reopen: a digest in a snapshot does not substitute for the missing bytes. The placement is retained, other placements are unaffected, and a required unresolved placement refuses a complete render instead of being silently omitted ([design principles](../design-principles.md): never silently omit a required contribution).
- R7. Two different selections at the same scope for the same placement and family are `CONFLICTING_SELECTION`. So is a pin whose digest belongs to no member of the family, or a member whose role does not match the family slot. The edit or resolution that introduces the conflict is refused whole; the document is unchanged.
- R8. Conflicts are checked against the basis the editor inspected. If the target changed after inspection, the stale operation leaves the new value intact ([acceptance conflicts](../acceptance.md#café-twice)). A resolution result therefore names the family default revision and member digest it was computed against.
- R9. An alternative must satisfy the family role and supply the requested source range. If it cannot, resolution reports `RANGE_EXCEEDS_MEMBER` (or the role equivalent). It never clamps, extends or retimes the placement to fit (choice C7 fixes the minimum checks for v0).
- R10. Publication creates a frozen dependency snapshot, per placement: definition revision, family, member, asset digest and selection source, as resolved at the publication moment. Freeze-or-refuse: every required floating dependency the publication includes is frozen by recording its resolved digest in the snapshot; a required placement that is `UNRESOLVED`, `MISSING_DIGEST` or `DIGEST_MISMATCH` refuses publication, and a pinned-only profile additionally refuses any required dependency still floating at publication. Reopening a publication uses exactly that frozen set, ignoring current defaults and working pins (Map 4). The snapshot is immutable: a placement-local pin or default move in the working document never alters an existing publication and takes effect only through a new publication. Reopening identity from the snapshot still requires accessible bytes matching the recorded digest — original bytes resolve, absent bytes are `UNRESOLVED` and mismatched bytes are `DIGEST_MISMATCH`, with no substitution in either failure case. This snapshot, not a definition-revision fix alone, is the mechanism behind the acceptance reopen rule.
- R11. Relocation invariance: the resolved asset depends on the base-relative locator, the resolver namespace and the digest — never on the absolute location of the folder. Moving a self-contained document folder changes no resolution result (Map 2).
- R12. Every resolution result is machine-readable and names: placement id, family, selected member, asset digest (or none), selection source (`local-pin`, `local-selection`, `composition-selection`, `document-selection`, `family-default`, `publication-pin`), status, and the basis revision it was resolved against. A reader must be able to answer "why this asset?" from the result alone.

## Hand maps

Reset for each of Maps 1–4 independently of the worked example. Both uses share definition revision 7, which declares the picture family `cafe-plate` without a member choice or pin. The document makes no separate selection. Neither placement has a local member choice or pin unless a map adds one. Thus R2 initially reaches `family-default` for both uses. Member rev 7 (`D7`) is the initial default. Assume available, digest-matching members with at least 96 frames each (`D7`, `D8`) except where a map varies these conditions. Insufficient source coverage triggers R9. Café-1 starts at [0,72), Café-2 at [72,144), both with source offset 24. Sound is the unchanged [0,144) score, 288,000 samples per channel, in every map.

### Map 1 — Unrelated local override survives a default move

Trim Café-2's end by 12 frames, then move the family default from rev 7 to rev 8. The trim names no member and no digest. With no placement, definition or document selection, both uses still reach the family default. Café-2's media moves to rev 8 with Café-1 while its trim stays unchanged.

| Object | Expected result | Hand check |
| --- | --- | --- |
| Café-1 | [0,72), source [24,96), resolves rev 8 / `D8`, source `family-default` | 96 − 24 = 72 frames fills [0,72); output 71 shows source 95 of rev 8 |
| Café-2 | [72,132), source [24,84), resolves rev 8 / `D8`, source `family-default`; trim override unchanged | 132 − 72 = 60 placed frames, 84 − 24 = 60 source frames; output 131 shows source 83 |
| Gap and score | Gap [132,144) black; score identical, 288,000 samples per channel | 12 gap frames; 144 / 24 × 48,000 = 288,000 |
| Definition | Rev 7 definition not edited by the trim; rev 8 becomes the default member | The trim lives on the Café-2 placement only |

Expected diagnostics: none. The default move changes identity for both followers and changes no placement-owned fact. Any stronger choice under R2 would shield the affected use from that move. If rev 8 held fewer than 96 frames, Café-1's source [24,96) would fail R9 with `RANGE_EXCEEDS_MEMBER` and Café-2's [24,84) might still pass. Neither range would be silently clamped.

### Map 2 — Relocation of the document folder

A self-contained folder `cafe/` holds the document and `media/cafe-plate.rev7.mov`. Both placements select rev 7 by `family-default`. The member's file reference carries the locator `media/cafe-plate.rev7.mov` and digest pin `D7`, which verifies bytes without adding a placement choice. Move the whole folder, layout unchanged, from one absolute root to another. Resolve again from the new location, with a working directory elsewhere.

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
| Café-2 | [72,144), source [24,96), resolves rev 8 / `D8`, source `family-default` | No placement, definition or document selection intervenes. Output 72 shows source 24 of rev 8. |
| Report | Names the overridden default for Café-1 (`local-pin` over `family-default` rev 8 / `D8`, basis recorded) | Cross-scope difference is reported, not an error (R2, R12; choice C3) |

Hand change, second half: a merged or hand-edited document now carries two local pins on Café-1 for the same family: rev 7 / `D7` and rev 8 / `D8`.

| Object | Expected result |
| --- | --- |
| Café-1 | `CONFLICTING_SELECTION` (R7). The change that introduced the second pin is refused whole; Café-1 keeps the single rev 7 / `D7` local pin from the first half. |
| Café-2, gap, score | Unchanged: rev 8 / `D8` by `family-default`, gap state and score as in the first half. No partial write. |
| Same code, other forms | A pin whose digest belongs to no member of `cafe-plate`, or a sound member selected for the picture slot, is likewise `CONFLICTING_SELECTION`, refused whole. |

### Map 4 — Missing digest on a claimed pin

Reset to Map 3 first-half state, then remove the digest from Café-1's rev 7 pin, leaving the claim of pin scope and the file locator, with no digest value.

| Object | Expected result |
| --- | --- |
| Café-1 | `MISSING_DIGEST` (R5). Status `UNRESOLVED`; the placement, its locator and its [0,72) source [24,96) facts stay in the document. It does not fall forward to rev 8 / `D8`, even though rev 8 is the current default and could fill the slot. |
| Café-2 | Unchanged: [72,144), source [24,96), rev 8 / `D8` by `family-default`. |
| Publish and render | Publication of Café-1 refused until a digest is restored; a complete render is refused rather than rendering Café-1 with guessed bytes (R5, R6; choice C4). Parse, inspect and format still work (R1). |

Two contrasts, by hand. (a) Digest present, bytes differ: `DIGEST_MISMATCH` (R4), same refusal, different cause — the pin exists and the candidate bytes are wrong. (b) Historical bytes through a publication snapshot: a publication frozen while the default was rev 7 recorded a frozen dependency snapshot under R10, including `D7` for both placements (selection source `publication-pin`). Reopening that older publication takes its identities from the frozen set, ignoring the current rev 8 default and the working document's lost digest, but the snapshot does not supply the bytes. Original bytes accessible and matching `D7`: both placements resolve to rev 7 / `D7` as published. Historical bytes absent: `UNRESOLVED`, and a complete render or publication-shaped read requiring them is refused. Historical bytes present but mismatched: `DIGEST_MISMATCH`, refused. No case substitutes rev 8 / `D8` or a nearest file, and a new working pin does not alter the existing publication. The working document is not rewritten by the reopen; the publication's frozen set governs publication-shaped reads only when matching historical bytes are actually accessible.

## Alternatives considered

| Alternative | Why it fails a map |
| --- | --- |
| Copy the definition into each placement | Two copies diverge silently; there is no default to move and no pin to keep (acceptance rejects this shape for OTIO). Map 3 has nothing to conflict or to follow. |
| Resolve by display name | Café-1 and Café-2 share the name Café. Selecting by name picks one silently or refuses every edit. R3 requires the name query to return both placements. |
| Floating latest everywhere, no pins | Map 3 first half and the Map 4 snapshot both become impossible: moving the default rewrites the pinned use and every old publication. |
| File paths only, absolute | Fails relocation (Map 2) and cannot name a managed catalog asset without leaking a host path into the document. |
| Managed IDs only | Fails independence: a clean-environment reader with no Astrid catalog cannot resolve a plain local example, contradicting the standalone goal. Map 2 file variant must work with no resolver present. |
| Digest only, no locator | A digest identifies and verifies bytes but does not say where to find them and cannot recover absent bytes. Standalone use then needs a catalog anyway. Locator plus asset digest pin keeps both halves explicit. |
| Silent fallback to the default on any failure | Map 4 Café-1 would quietly become rev 8. That is a wrong-target write with a plausible picture, the failure acceptance blocks outright. |

## Choices flagged for OCD-2a and RS1

Each choice states the recommendation in this file, then what OCD-2a must show on the same edit in all three representations (current sheet and SDK, OTIO with conventions, compact text sketch) before RS1 relies on it. Mark any representation that cannot carry the rule as `requires convention`, `export only` or `refused`, per acceptance.

- C1. Locator and asset digest pin orthogonal, versus three disjoint reference kinds (file, managed-ID, immutable). Recommendation: orthogonal (R1–R12 assume it). OCD-2a: show a pinned managed reference and an unpinned file reference in each representation, or record the loss.
- C2. Absolute file paths invalid in the portable profile, versus allowed with a warning. Recommendation: invalid (Map 2). OCD-2a: check whether the sheet or OTIO sketch can even express the distinction, or whether it must be a convention.
- C3. Cross-scope selection difference reported as `local-pin` over default, versus hard error. Recommendation: report and proceed (Map 3 first half). OCD-2a: verify a fresh reader can answer "why this asset?" from each representation's resolution result (R12).
- C4. Missing digest blocks publication and complete render of that placement, but never parse, inspect or format. Recommendation: as stated (Map 4). OCD-2a: check the draft-preview consequence; a preview that substitutes the default silently violates R5 and must be named as such.
- C5. Managed-ID namespace and authority syntax undecided. Recommendation: treat the ID as opaque and typed in the core; authorities are resolver business. OCD-2a: confirm no representation needs to parse inside the ID to carry selection or asset digest pin semantics.
- C6. Family default declared in the document, versus held in an external catalog. Recommendation: in-document default for the portable profile, so a standalone file carries its own following behaviour; a catalog may still be the resolver behind a managed locator. OCD-2a: test moving the default as a text edit in each representation.
- C7. v0 alternative checks: role match plus source-range capacity (R9). Recommendation: minimum only; geometry, colour and codec equivalence belong to renderer profiles (OCD-4 boundary). OCD-2a: hand it the shorter-rev-8 variant from Map 1 and record refuse-versus-clamp per representation.
- C8. Authorized-root and symlink enforcement is host resolver policy, not document semantics. Recommendation: the working document records locators and asset digest pins only, and a publication snapshot records the frozen set; OCD-10e owns the reject list (mismatched digest, absent resource, symlink outside the authorized root, revoked managed ID). OCD-2a: flag any representation that bakes a root policy into the file shape.

## Disagreements with sibling cards

- OCD-2 owns clock and identity invariants. If OCD-2 defines placement identity differently from the occurrence-style separation reused here (placement position versus definition-local position, per the OCD-1 trace), pins and local overrides in this file attach to OCD-2's placement identity instead. The rules' behaviour in Maps 1–4 is unchanged under either attachment, but the stored shape is not OCD-3's to settle.
- OCD-4 owns producer boundaries. This file assumes a producer's named media inputs are asset references of the same kinds (file, managed ID, optionally pinned), resolved by the same R1–R12. If OCD-4 mints a separate input-reference shape, the duplication must be reconciled at OCD-2a; two reference systems for one slot would break Map 3's conflict rule.
- Grammar surface is not claimed here. OTIO in particular has no native family-default or digest-pin concept, so OCD-3 expects `requires convention` or `export only` there until OCD-2a proves otherwise. Nothing in this file pre-judges that result.

## Claims left

- No resolver exists in this card and none was run. Every resolution result above is a hand-derived expectation from the stated rules, not an observed product behaviour.
- Café digests `D7` and `D8` are symbolic. The only real digest values used are the two OCD-1 inventory quotes, used for format checking only.
- No media was decoded, no producer executed, no publication written. Installed-tuple parity and migration behaviour belong to Release 19.
- Independently sampled mains and missing install evidence stay flagged exactly as in OCD-1; this file adds no joined-tuple claim.

## Proof

Focused proof for this card is the rule set R1–R12 plus the four hand maps, Maps 1–4, and the one unnumbered two-level worked example in [Composition alternatives](#composition-alternatives): a second person can take the Café twice numbers, apply each hand change, and recompute every expected range, source label, gap frame and sample count from this file alone (96 − 24 = 72; output 71 → source 95; output 131 → source 83; 144 / 24 × 48,000 = 288,000), and can check the digest format against the two quoted 64-hex-character values from the OCD-1 inventory. Each of Maps 1–4 names its expected diagnostics, including the empty-diagnostic cases, so a checker that disagrees has a concrete value to fail on. Open choices C1–C8 are flagged for OCD-2a rather than settled silently.

Local docs checks for this file (venue check only; the records PR documentation-tests shards are the proof venue, so a local pass is not the proof). Run both selectors from the repository root with the project virtual-environment interpreter, whose host-local path is not recorded here:

```bash
python -m unittest discover -s scripts -p test_check_docs.py
python -m unittest discover -s scripts -p test_document_structure.py
```
