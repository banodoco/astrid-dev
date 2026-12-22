# AOT-3 — Record the approved migration boundary

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Candidate contract](../integration.md) · [Authoring journeys](../authoring.md) · [Lane brief](../../../releases/19/briefs/timeline-integration.md) · [AOT-1](aot-1.md) · [AOT-2](aot-2.md)

**Row:** `130 AOT-3` (route `N`, depends on `RS1`). **Deliverable:** the owner-approved minimum migration journeys and the exact read-only implementation scope for `AOT-4a`/`AOT-4b`/`AOT-5a`/`AOT-5b` and for Plan 102 `TE-2`; the selected storage route with its recovery/rollback limit; a field-by-field authored→target→reverse mapping with explicit loss/refusal classes; a per-finding disposition for `RS1.1`–`RS1.15`; and a named owner for every remaining gap.

**Authority (records-only, read-only).** Owner `$0` CPU-only product-write GO, 21 Dec 2026 ([#5140#issuecomment-7912320569](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912320569)): `102/TE-1` rejection fixtures, `130/AOT-3..5` **read-only staging** and `75/FS-0/FS-1` baselines may write to `release/19/plan-*`; **no live write cutover beyond the Release 19 read-only gate**. This record performs none of that: it changes **one records file**, and no product code, fixture, test, oracle, lock or writer. `RS1` round 1 of 1 is complete with a bounded-fix re-check **ACCEPT** ([#7897699931](https://github.com/banodoco/astrid-dev/issues/5303#issuecomment-7897699931) HOLD → [#7906121039](https://github.com/banodoco/astrid-dev/issues/5303#issuecomment-7906121039)); a merged records PR is **not** technical acceptance ([AOT-1 §14](aot-1.md)).

**Pinned tuple (all legacy citations resolve here; verified on this host).**

| Component | Pin | Verified here |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `889a4159bb84699a6be51a7e886291446d3bb938` | local `release/19/main` checkout, `HEAD` == pin |
| `banodoco/astrid-agent` | `895d76957cac23c8628673cfc33094444d6bb571` | local `release/19/main` checkout, `HEAD` == pin |
| `banodoco/astrid-app` | `857acedc05305576a2d998579e697004e46068ee` | cited from [AOT-1](aot-1.md)/[AOT-2](aot-2.md); no checkout on this host |
| `banodoco/astrid-dev` | `main` `d47d197c` (this worktree) | records base |

**Independent target (the mapping target).** `banodoco/teimlein` reissue-1: candidate `771cdf80dbcda29e18d2cda9bd1fbb2dca73332e`, merge/tag `69596fb7058cf59a10dd287aae5ac3275f00e556`, tag `open-timeline-0.0.0.dev0`, archive `open-timeline-0.0.0.dev0.tar.gz` SHA-256 `2fbdd8011067c6ac6240cd021fc04af5e14c4c08668559688c2d45dcde805db0` ([OCD-12 reissue-1](../../129-open-creative-documents/evidence/ocd-12-reissue-1.md), manifest alongside it). §4 below cites the target's own normative sections from `spec/contract.md` at that revision.

**Boundary (Move A).** Release 19 is **read-only**: the `AOT-1…AOT-5` staging/rehearsal and the `102 TE-1` corpus/fixture freeze, with **zero bidirectional Python `TimelineConfig ↔ open-format` shim**. `AOT-6`/`AOT-6a`–`AOT-6c`, `AOT-7`, the `R` write review and the atomic `130 + 102` Rust+WASM cutover (with every deletion) are **Release 20** and are not authorized, scoped or claimed here ([R19 Rulings](../../../releases/19.md#rulings), [lane brief](../../../releases/19/briefs/timeline-integration.md)).

---

## 1. Approved read-only implementation scope

| Card | Exact R19 scope (authorized) | Explicitly **not** in R19 |
| --- | --- | --- |
| `AOT-3` (this record) | Records only. Freeze journeys, storage route, recovery limit, mapping and per-finding disposition. | Any product write, migration, shim, fixture or test change. |
| `AOT-4a` | Read the authored revision and its dependency closure through **`getProjectTimelineRevision` / `inspectTimeline`** (`runtime_protocol/service.py:3693`, `timeline_commit_store.py:1622-1642`); build the portable export into a scratch directory; record archive/profile compatibility (legacy `astrid.timeline/1`, OTIO JSON profile) and ZIP membership against [Plan 137's reviewed selection](../../137-predictable-timeline-archives/tasks.md). Diff head + history before/after to prove the snapshot is unchanged. | No media admission, no producer execution, no `publishTimelineRender`, no re-export of a digest over changed bytes ([§3](#3-selected-storage-route-and-recovery-limit)). |
| `AOT-4b` | Detached import into a **scratch/detached document** on a clean copy: ID remap table, normalized comparison of edits, extension payloads, transcripts, statuses and compiled inputs; rejection rules for duplicate identity, incomplete manifest, unsupported required semantics. | No `createTimeline`/`importTimeline`/`createTimelineView` call against a project — all three are `@_durable_mutation` ([§5](#5-command-mapping-te-2-handoff)). "Prove real saves after the TE join" is R20 (`TE-4`). If a comparison cannot be produced without a durable create, the card **stops and asks**; it does not create. |
| `AOT-5a` | Read-only managed-media/status bridge: host resolver + capability report; separate portable content digest, host association, editable producer source and approved rendered copy; preview-versus-output read comparisons for guides, drafts, masks and audio. Missing required bindings refuse output (already coded at the pin). | No default change, no status write, no byte deletion, no producer invocation, no shared-bus claim (V7 refusal retained). |
| `AOT-5b` | Read adapters and capability listings for revision-pinned show/sheet/SDK/file views; selection → stable-ID resolution; a file edit with no provider operation stays a **labelled draft**. | Inspection must never publish; no committed change, no optimistic write (that is `TE-4`). |
| `AOT-5c`/`AOT-5d`/`AOT-5` | Read-only App inspection, renderer bridges and the combined staged read candidate. | No live render publication, no writer change. |
| Plan 102 `TE-1` | The whole of Plan 102's Release 19: freeze the reviewed command corpus and the reader-dependent rejection fixtures (`astrid-agent astrid/sdk/timeline/commit.py:1065-1106,1557`). | — |
| Plan 102 `TE-2` | **Release 20.** AOT-3 supplies its inputs only: this approved field + command mapping, the permission boundary, per-operation compatibility rules and the recovery design ([integration.md:13](../integration.md)). | No `TE-2` implementation, no Rust+WASM core, no engine swap. |
| `AOT-6*`, `AOT-7`, `R` (write) | Release 20. | All of it. |

**Read-only boundary rule (frozen here).** No R19 read route may carry `@_durable_mutation`. The R19 read set is exactly `inspectTimeline`, `listTimelineCommits`, `listTimelineHistory`, `diffTimeline`, `getProjectTimelineRevision`, `getProjectTimeline`, `listTimelines`. The R19 adapter must not write `payload_json`, must not re-emit a revision digest, and must not call `createTimeline`, `importTimeline`, `createTimelineView` or `commitTimeline`.

---

## 2. Owner-approved minimum migration journeys

The plan's five agreed minimum journeys are [authoring.md:15-21](../authoring.md#agree-what-works-before-building). The owner approved the R19 **read-only** subset ([GO](#aot-3--record-the-approved-migration-boundary)); the writer journeys are **deferred, not cut** — the minimum itself is preserved, and any further reduction needs an explicit owner scope reduction ([authoring.md:23](../authoring.md)). The lane's read-only acceptance journey is the [lane brief's journey](../../../releases/19/briefs/timeline-integration.md): "convert a hand-edited file, confirm the guarded placement read, the live editor readback and the exported render match the prior publication" — on **copies only**.

| # | Agreed minimum journey | R19 read-only discharge | Owner of the R19 result | Write half |
| --- | --- | --- | --- | --- |
| J1 | New timeline and imported copy | Creation and archive transfer **as reads** on a clean copy: one intended timeline, agreed initial tracks, one completed initialization, import report ([AOT-4b](#1-approved-read-only-implementation-scope)). | `AOT-4b` | First edit → durable save → close → reopen → edit again = `TE-4a`/`TE-4`/`AOT-6a` (R20). |
| J2 | Ordinary parent clip | **Potential only.** No R19 claim: the move/undo path is a writer journey. R19 records the read of the parent and the absence of a product command. | — (declared out of R19) | Move + cross-client undo = `TE-4`/`TE-5a` (R20). |
| J3 | Repeated shot (second placement only, −12 frames) | The exact placement-only semantics are named by the target (`trim_use` on `C0/picture/u2`, `duration` 60 frames, `expected_duration` 72 frames → end 144 → 132, nothing targets `C0/music/score`) and the read proof is the App/Agent/target-reader inspection comparison plus the **failing control** at the pin. | `AOT-3` (this record) + `AOT-5c` read comparison | The mounted App gesture and the product command are **missing at the pin** → outstanding **missing-operation stop**, owner `TE-2` (contract) then `TE-4a` (product command). No edit cutover without a real placement-only success. |
| J4 | Current, pinned and historical views | Read the old publication's closure and show pinned versus following uses; the target operations are `set_pin` + `set_default` ([§5](#5-command-mapping-te-2-handoff)). Resolved defaults go to a **derived** representation, never into historical bytes. | `AOT-4a`/`AOT-5a` read; `TE-2` contract | The authorized default change is owner-only and has **no pinned product path** → missing-operation stop, owner `TE-2`, then `TE-4`. |
| J5 | Installed extension commands | **Explicit refusal:** no shipped pack/CLI/MCP extension command exists at the pinned tuple, so nothing can be run and nothing is claimed. | `AOT-5b` (records the refusal) | R20 (`TE-4a`, Plan 41). |

**Named failure control for J3 (frozen).** Second Café use: expected exclusive end **132** versus 144; first use, shared child and score unchanged. At the pin the App has **no** occurrence-window gesture and **no** `duration_ms` handling ([AOT-2 §18](aot-2.md)), so the control **cannot** be produced on the candidate; it stays a stop, not a pass.

---

## 3. Selected storage route and recovery limit

**Selected: route (b) — read-only adapters over the current store.** The Runtime keeps its canonical structured, revisioned payload (`parent_composition_revisions.payload_json` + `commit_manifest_json`, `timeline_commit_history` append-only); no literal-text canonical file is introduced; **zero bidirectional shim** ([R19 Rulings](../../../releases/19.md#rulings)). Read-only at R19 means: read the immutable pins, keep the accepted bytes and the `previous_revision_id` chain untouched, and **refuse to reconstitute any field whose value depends on a live code default** ([AOT-2 §12](aot-2.md)).

| Route | R19 verdict |
| --- | --- |
| (a) Side-by-side storage | **Rejected.** Two digests per revision create divergence risk; the historical-digest gate ("historical hashes keep their original meaning", [tasks.md:13](../tasks.md)) is not satisfiable. |
| (b) Adapters over the current store | **Selected**, read-only, exactly the `AOT-4`/`AOT-5` rehearsal. |
| (c) In-place conversion | **Deferred to Release 20**, gated by the frozen `102 TE-1` reader-dependent rejection fixtures and `AOT-7`'s retirement ledger. Not built, not staged, not simulated here. |

**Recovery/rollback limit (frozen).** In R19 the rollback is exactly: *disable the read adapter and drop its pins*. Nothing is written, so **no acknowledged work can be lost** — and that guarantee holds **only while no writer cutover happens**. Three refusals are explicit:

1. **Never "drop the new store."** It can discard acknowledged newer work.
2. **Never "replay the tombstone reader."** `runtime_protocol/timeline_cutover.py:47-64` calls the completed-cutover row "a small, **non-authoritative** tombstone" and states "the immutable parent-composition head is the **only** serving authority" — it is not a backup and not a recoverable document.
3. **Never re-emit a historical digest over changed representation.** A digest authenticates *the bytes and links it was computed over*; re-emitting an old digest over a converted representation cannot preserve its meaning.

Before any future conversion route is admissible it must name, per route: the untouched historical byte domain, the digest algorithm and serialization, publication and dependency links, a **distinct** converted identity and its verification rule, plus a backup set with integrity checks, a last confirmed head and an isolated restore. Installed rollback/restore, backup sets and live writes are **outside R19 evidence** and belong to release qualification in R20 ([integration.md:34-40](../integration.md)).

---

## 4. Approved authored→target→reverse mapping

Target sections are `banodoco/teimlein` `spec/contract.md` at `771cdf80` (fetched and hashed in [§9](#9-provenance-of-this-record)).

**Classes.** *preserved* — bytes survive target round-trip with an equality oracle. *derived-with-proof* — recomputed by a named pinned rule. *derived-with-loss* — recomputed but the loss is stated and bounded. *quarantined-read-only* — retained and readable, no supported writer may change it on this base. *refused* — a supported path returns a **coded** refusal (no silent drop). The target's own codes are used verbatim: `INVALID_SCHEMA`, `INVALID_TIME`, `MISSING_MEDIA`, `MISSING_DIGEST`, `UNRESOLVED`, `CONFLICTING_SELECTION`, `RANGE_EXCEEDS_MEMBER`, `NESTING_TOO_DEEP`, `REFERENCE_CYCLE`, `STALE_BASIS`, `AMBIGUOUS_TARGET`, `UNSUPPORTED_EFFECT`, `UNSUPPORTED_PRODUCER`, `PRESERVATION_REQUIRED` (contract §§6–12).

### 4.1 Identity and document

| Authored (legacy pin) | Target field | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| `project_id` + `timeline_id` (host identity) | `document_id` (`doc/[a-z0-9]+(-[a-z0-9]+)*`), `film.id` | Portable id issued from a recorded association ledger; a name is never an identity (target `AMBIGUOUS_TARGET`). | Map back through the ledger only; no lookup ⇒ keep legacy identity, do not invent one. | derived-with-proof |
| legacy `title`/`name` | `title` (optional), `name` on use | Display-only; never selects (contract §4.1, §5.2, §8.4). | Copy verbatim; presence/absence preserved. | preserved |
| `shot_revisions` + `internal_timeline_revisions` rows; occurrence `(shot_id, shot_revision_id)` | `definitions[*]` `(id, revision)` + `members` + `body` | One definition level only: film→body is depth 1; a body clip is media (contract §6.4). | Rebuild the legacy pair from the resolved stack name/`metadata.p`; refuse on duplicate `(definition, revision)` (§5.2). | preserved (depth 1) / **refused** `NESTING_TOO_DEEP` / `REFERENCE_CYCLE` (deeper or cyclic) |

### 4.2 Clock and time

| Authored (legacy pin) | Target field | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| authored `output.fps` (float) | `clock.fps` rational `{num,den,unit:"frames_per_second"}` | Exact rational from the decimal text (`astrid-agent astrid/core/rendering/profile.py:139-171`, `Fraction(str(value))`). | Emit the same decimal text; a value not exactly round-trippable is refused, never approximated. | derived-with-proof |
| audio rate / member `sample_rate` | `clock.sample_rate`, member `sample_rate` (integer Hz) | Per-member rate; picture members carry `frames`, audio members `samples` — never two views of one member (contract §4.3). | Legacy float rate restored from the exact integer; unit family mismatch is `INVALID_SCHEMA`. | derived-with-proof |
| authored `at` (seconds, **3-decimal dump**) | `use.in` + placement start (start is **derived**, never stored) | Start is the cumulative sum of item durations in native units (contract §6.3). | Compare recomputed start against legacy bytes; do not reconstruct authored time from a rounded double. | **derived-with-loss** |
| occurrence `placement_json.start_ms` (integer ms) | derived placement start | Integer ms is a **legacy projection** of the exact rational sum (contract §6.1: one boundary, quantised once, times toward later). | Recompute; a mismatch against stored integer ms is the **older-reader stop** — preserve the exact value rather than rewriting bytes. | **derived-with-loss** |
| occurrence `duration_ms` (`INTEGER NOT NULL CHECK > 0`) | `use.duration` / `clip.duration` (rational `frames`/`seconds`/`samples`) | Integer ms → exact rational seconds (`den` 1000) — lossless for integer ms. | Exact only when the rational is a multiple of 1/1000 s. One frame at `24000/1001` fps is `1001/24000` s = 41.7083… ms and **is not representable** in ms. | **derived-with-loss + older-reader stop** (refuse a write that would round) |
| boundary counterexample (frozen control) | — | At 24 fps, authored `at = 0.0208` selects frame 0, while the dumped `0.021` selects frame 1 (`astrid-agent astrid/core/timeline/banodoco_composer.py:48-51,263-272`). | The target's rational clock must not be fed from a rounded display value (contract §5.3: "never reconstruct authored time from a double"). | derived-with-loss (ruled) |
| occurrence `speed_json` | `use.speed` rational `multiplier` | Positive rational required; nonpositive is `INVALID_TIME` before any arithmetic. | Exact rational comparison; no clamping, no epsilon. | preserved |
| occurrence `source_offset_json` | `use.in` / `clip.in` | Default-only at the pin: `_assert_internal_edit_supported` forces the default `source_offset`/`speed` (`astrid-agent astrid/core/timeline/authoring_bundle.py:843-873`). | Non-default is retained read-only and refused as a writer. | quarantined-read-only (non-default **refused**) |

### 4.3 Tracks, items, status, order

| Authored (legacy pin) | Target field | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| `tracks[*].id` + array order | `film.tracks[*].id` + `items` order | Track id grammar `[a-z][a-z0-9_-]*`; resolver output order = array order; no shared item list (contract §4.6). | Order and ids restored verbatim; a name is never a target. | preserved |
| `tracks[*].role` (`output`\|`source`) | `status` (`output`\|`draft`\|`guide`) | **Not a bijection.** The target has no `source`; it excludes non-`output` contributors from render and length (contract §6.5). Plan 126's status model is **absent** at the pin ([AOT-1 §4.2](aot-1.md)) and Plan 126 refuses the old `role` rather than aliasing it. | Legacy `role` is retained read-only; conversion needs an owner-approved convention. | quarantined-read-only (**no silent alias**) |
| legacy `source` track + its clips | (render exclusion) | Exclusion is a **projection**, not a deletion: the stored document keeps the track ([AOT-2 §6](aot-2.md)). | Restore the source track from the projection, never by name. | derived-with-proof |
| occurrence `track` (`TEXT NOT NULL`) | owning track `id` | Map through the track ledger; an invalid segment is `INVALID_SCHEMA` in a document and `MISSING_MEDIA` as an operation target (contract §3.3). | Paths, never display names, address writes. | derived-with-proof |
| occurrence `ordinal` | item order within a track | Stable order; placement path is `<film>/<track>/<item_id>`. | Ordinal restored from index; no reordering by position in a conflict. | preserved |
| derived gaps | `gap` items, `gap/trailing` marked derived | Derive per track only; a track summing long is `INVALID_TIME`; no edit may address a derived gap. | Derived gaps are omitted on the way back (contract §5.2, §6.3). | derived-with-proof |
| occurrence `provenance_json` | `extensions` | Namespace-prefixed key, value preserved verbatim, never interpreted. | Verbatim restore. | preserved (opaque) |

### 4.4 Resources and media identity

| Authored (legacy pin) | Target field | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| canonical media id `sha256:<64 lowercase hex>` | member `digest` | **Format-identical** — `astrid-agent astrid/sdk/media_ids.py:35-57` (`CANONICAL_PREFIX`, lowercase-and-64-hex normalisation) vs contract §4.3 (`sha256:` + 64 lowercase hex). | Exact string round-trip; no normalisation of already-canonical values. | preserved |
| asset selector (`asset`/`asset_id`/`media_id`/`object_id`) | member `id` + `locator` | Locator is either a document-relative path or `managed:<id>` — exactly one form, no URL scheme, no absolute path, no `..` (contract §3.4). A locator grants **no** execution or filesystem rights. | Resolve through the declared resolver only; refusal when unresolved. | derived-with-proof |
| asset registry `content_sha256`, `generationId`/`variantId` | member `digest` + `extensions` | Digest is portable; generator/variant identity is host metadata → extension envelope. | Host metadata restored from extensions, never re-derived. | preserved (digest) / quarantined-read-only (host tiers) |
| host managed-object record (`managed_output_associations`, `managed_output_lifecycle`) | `managed:` resolver declaration | Kept **separate** from portable content: a digest normalises without a project lookup, which is not proof of access or current association ([AOT-2 §23](aot-2.md)). | Re-associate only through a fresh authorized lookup; otherwise keep read-only. | quarantined-read-only |
| transcript/document pins (`document_id`, `version`, `content_digest`) | `extensions` on the owning item | Transcript markers are not target identity; preserved opaquely. | Verbatim. | quarantined-read-only |
| remote asset (`url` with no local `file`) | — | **Refused** both sides: the pinned ffmpeg backend refuses remote assets (`astrid-agent astrid/packs/rendering/rendering/renderers/ffmpeg/support.py:690-709`) and the profiled locator forbids a URL scheme. | — | refused (coded) |
| editor asset metadata (`handle`, `filename`, `pixel_provenance`, `source`, `size`, `size_bytes`) | — | Dropped before the strict validator (`astrid-agent astrid/core/timeline/banodoco_schema.py:434-438`); not portable. | Retained only in the legacy row. | quarantined-read-only |

### 4.5 Extension payloads and notes

| Authored (legacy pin) | Target field | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| top-level `app`, `meta`; per-track/per-clip `app`/`meta`/`params`/`keyframes`/`generation`/`derived_output` | `extensions` | Keys must match `^[a-z][a-z0-9-]*\.[^.\s].*$`; a key colliding with a catalogued field of the same object is `INVALID_SCHEMA`; the reader never interprets values; `0`/`false`/`null`/`""`/`[]` stay distinct (contract §10.2). | Verbatim subtree equality — presence **and** absence of each optional key. | preserved (equality oracle) / **refused** `PRESERVATION_REQUIRED` when OTIO cannot carry a value verbatim |
| `meta` over limits (`META_MAX_*`, `astrid-agent astrid/core/timeline/validators/meta.py:12-15`) | — | Refused at the seam as `meta_limit_exceeded`. | — | refused (coded) |
| notes / annotations | `note` on a use (plain string) | Absent ≠ `""` ≠ present; an editor must not invent, drop or move a note. | Tri-state preserved. | preserved |
| unknown **required** feature (effect/producer outside the declared subset) | `effects`/producer claim | Inspection succeeds; complete validation/render is refused. | Declaration retained in the document. | refused `UNSUPPORTED_EFFECT` / `UNSUPPORTED_PRODUCER` |

### 4.6 Compiled projections and output eligibility

| Authored (legacy pin) | Target field / rule | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| occurrence window, speed, picture-only `source_offset`, `gain`, `muted` | occurrence composition (contract §6.1) | Traced through the **real** compiled path `astrid-agent astrid/core/timeline/shot_composition_projection.py:410-512` (`_occurrence_window`, `_project_clip`: window clipping, `effective_speed`, picture-only offset, gain → volume, mute → volume 0, provenance stamp). | Recompute from the authored occurrence; the composer deep copy alone is **not** the projection. | derived-with-proof |
| per-occurrence `transform_json` (crop/scale/opacity), non-default `fit`, effects, transitions, text params | — | Outside the target's declared renderer subset (`gain` effect only, one nested level, local references, contract §13) and refused by the pinned backend (`ffmpeg/support.py:264-340`). | Retained read-only; no invented approximation. | refused (coded) |
| `gain`, `muted` | `effects` (`gain`) | `gain` maps to the declared `gain` effect; `muted` needs an owner-approved convention (volume 0) — **not** frozen here. | Restore from the effect; absent means absent. | derived-with-proof (`gain`) / quarantined-read-only (`muted`, V7 refusal retained) |
| `output` (`resolution`, `fps`, `file`), `theme_overrides.visual.canvas` | render profile (not the document) | Render profile belongs to the renderer adapter, not the portable document; the pinned backend refuses a non-integer canvas. | Legacy canvas restored from the profile record. | derived-with-proof (profile) / refused (non-integer canvas) |
| `app.astrid_render_clock` tail | — | FFmpeg refuses it (`ffmpeg/support.py:426-431`). | Read-only. | quarantined-read-only |
| `metadata.source_window_*` | — | Refused by the pinned backend (`ffmpeg/support.py:432-439`). | — | refused (coded) |
| renderer id/version (`rendering.ffmpeg` @ 1.1.0, `rendering.remotion` @ 1.0.0, `rendering.threejs` @ 1.0.0) | renderer adapter identity | Declared, not exercised: threejs behaviour is unexercised at the pin. | — | derived-with-proof (declared) / quarantined-read-only (threejs) |

### 4.7 History, undo and pending custody

| Authored (legacy pin) | Target rule | Forward rule | Reverse rule | Class |
| --- | --- | --- | --- | --- |
| `timeline_commit_history` rows + `previous_revision_id`/`previous_publication_id` | append-only basis chain | Immutable, INSERT-only, guarded by three ABORT triggers (`runtime_protocol/history_guards.py:32-55`). | Append-only; never rewound by an undo. | preserved |
| `command_idempotency` (`PRIMARY KEY(command_kind, aggregate_id, idempotency_key)` + `request_hash`) | `basis.basis_id` + operation guards | A key alone is **insufficient**: `timeline_commit_store.py:868-879` requires the key **and** a matching `request_hash` **and** an accepted-history edge. | An identical retry returns the stored outcome; a mismatched hash is `idempotency_mismatch`. | derived-with-proof |
| App outbox / pending placements / local undo | guarded batch semantics | Target: a refusal applies nothing (`patch: null`, every `changed_ids` empty), `previewed` issues no receipt, `expected_*` mismatch is `STALE_BASIS`, `omissions` lists uncarried facts (contract §12.3). | The interruption/recovery **state map** (accepted A with lost reply, dependent B, sibling head advance, restart, rollback) is **not** produced here. | derived-with-proof (guard correspondence) / **unresolved** (custody state map) |
| rejected-writer routes | — | `update_timeline`, `replace_timeline_clip`, `create_timeline_document`, `publish_parent_composition` all call `reject_retired_timeline_writer()` → `RetiredRouteError("legacy timeline writes are retired; submit EditCommands through commitTimeline")` (`runtime_protocol/service.py:465-473,1961-1965,2451-2452,3880`). Legacy `create_shot`/`_update_shot_state` are wrapped in the same refusal. | No fall-through to a retired publisher. | refused (coded) |

---

## 5. Command mapping (TE-2 handoff)

Target operation catalogue: `spec/contract.md` §12.2. Legacy entry points verified at the runtime pin (`runtime_protocol/service.py`).

| Target operation | Target guard/rule | Legacy entry point at pin | R19 route | Disposition |
| --- | --- | --- | --- | --- |
| `trim_use` (`duration`, `expected_duration`) | mismatch → `STALE_BASIS`; end is derived, never stored | **absent** as a product command; `replace_timeline_clip`/`update_timeline` are **retired writers** (`RetiredRouteError`, `service.py:465-473`) | — | **Missing product command** (J3). Owner `TE-2`, then `TE-4a`. |
| `set_pin` / `clear_pin` | local pin on one placement only | **absent** | — | Missing product command (J4). Owner `TE-2`. |
| `set_default` | moves one `(definition, family)` default; `target` is `null` | **absent** | — | Missing product command (J4); owner-only write. Owner `TE-2`. |
| `annotate` | plain `note`, tri-state | **absent** as a timeline command | — | Missing product command. Owner `TE-2`. |
| inspect / show / query / diff (target §12–13) | no execution; parse and format only | `inspect_timeline` (`service.py:3693`) → `inspect_timeline_closure`; `get_project_timeline` (`:3143`, project-scoped identity); `list_timelines` (`:2454`); `list_timeline_commits` (`:3511`); `list_timeline_history` (`:4768`); `diff_timeline` (`:4785`); `getProjectTimelineRevision` → `source_revision_closure` (`timeline_commit_store.py:1622-1642`) | **R** | In scope for R19. |
| guarded atomic batch (commit) | atomic; refusal applies nothing | `commitTimeline` (`service.py:3337`) — the single guarded writer | **C** | Out of R19 read scope; unchanged, single writer. |
| create / import / view materialisation | `@_durable_mutation` + idempotency key + project-owned ingest | `create_timeline` (`:1997`), `import_timeline` (`:2145`), `create_timeline_view` (`:3699-3735`) | **C** | **Never** on an R19 read route. |
| shot catalogue operations | `@_durable_mutation` | `create_project_shot`, `update_project_shot`, `add_shot_item`, `remove_shot_item`, `reorder_shot_items`, `promote_project_shot_candidate` (`:3897-4085`) | **C** | Mutations; not read routes. |
| pipeline-versioned operations not resolved in [AOT-2 §17](aot-2.md) | — | `replace_timeline_clip` (`:1964`, retired writer), `create_timeline` (`:1997`), `get_project_timeline` (`:3143`, **read**), `publish_parent_composition` (`:3879`, retired writer), `create_timeline_document` (`:2451`, retired writer) | R / C / refused | **Resolved here** — the four `?` cells of `RS1.5` are closed; no cell remains `?`. |

**Fixture binding (frozen).** Each row's fixture is the one already pinned: the copied-film fixture (`astrid-runtime tests/test_timeline_commit_film_fixture.py`, two independent restore roots, read-only) as the historical baseline, and the OCD-12 `examples/tiny.json` + the Café-twice trace (`spec/contract.md` §8.5, §12.2) as the target oracle. Real creator copies stay with the Qualifier.

---

## 6. Per-finding disposition (`RS1.1`–`RS1.15`)

| Finding | Disposition | Rule/location that settles it | Owner / residual stop |
| --- | --- | --- | --- |
| RS1.1 legacy schema called the open format | **Resolved by rule** | Target = OCD-12 reissue-1 (`771cdf80`, tag `69596fb7`, archive `2fbdd801…`); `timeline-config.schema.json`, npm `0.0.2` and `vendor/timeline-ops` are **legacy donors** ([AOT-1 §11](aot-1.md)). | Paired legacy↔target artifact comparison still **absent**; `AOT-3` (this record, §4) is the mapping of record. |
| RS1.2 no reproducible tuple | **Resolved by rule + one open stop** | Installed tuple + App accepted-digest update matrix recorded; the §3.1 "cannot return true" conclusion withdrawn (module constants, `supportsFullV2Commit()` is true) ([AOT-1 §12](aot-1.md)). | **Open installed check:** live handshake of the App/Agent against the Runtime **served** digest `86801699…`. Owner `AOT-5` on the installed candidate; escalate to the Release 19 Qualifier. No installed-readiness claim until observed. |
| RS1.3 incomplete consumer inventory | **Resolved as scope narrowing** | Claim narrowed to a source inventory + proof index; captured-output/installed-renderer proof reassigned to `AOT-4`/`AOT-5` ([AOT-1 §13](aot-1.md)). | Residual **D-13** (exhaustive census) — owner `AOT-1` record; oracle `git grep -n <symbol> <pin>` per repo. Non-blocking. |
| RS1.4 durable mutation on a read route | **Resolved by rule** | `createTimelineView`/`importTimeline` are `@_durable_mutation`; `inspectTimeline` is the read ([AOT-2 §16](aot-2.md) + verified `service.py:3693-3735`). | Frozen as §1's read-only boundary rule: no read route carries `@_durable_mutation`. |
| RS1.5 RPC names ≠ operation matrix | **Resolved by rule** | Per-operation matrix in [AOT-2 §17](aot-2.md); the four `?` entry points are **closed here** ([§5](#5-command-mapping-te-2-handoff)) and fixtures bound. | Remaining product commands (`trim_use`, `set_pin`, `set_default`, `annotate`) are missing → `TE-2`. |
| RS1.6 claimed occurrence-window gesture absent | **Resolved by refusal** | At `astrid-app@857acedc`: `shotCompositionTiming.ts` has no `authored` term and `timelineLocalSaveHandoff.ts` has no `occurrence-window`/`duration_ms` ([AOT-2 §18](aot-2.md)). | **Outstanding missing-operation stop** (locked cutover stop, [lane brief](../../../releases/19/briefs/timeline-integration.md)): owner `TE-2` contract → `TE-4a` product command. No edit cutover without a placement-only success. |
| RS1.7 no target/reverse/classes | **Resolved by rule** | [§4](#4-approved-authoredtargetreverse-mapping): every authored field now carries target field, forward rule, reverse rule and class, with the target's own codes. Track-extension sets are non-interchangeable (clip `app` open/unversioned vs track `app` versioned, [AOT-2 §19](aot-2.md)). | Target conformance oracle is the **provisional** `0.0.0.dev0` package (no registry upload, not frozen wire) — any tag/archive change reopens this mapping. Owner `AOT-3` record. |
| RS1.8 lossy clock labelled preserved | **Resolved by rule** | Authored `at` → **derived-with-loss**; exact rational is the sole clock authority (contract §3.1, §5.3, §6.1); the `0.0208`@24 fps counterexample and the `1001/24000` s frame are frozen controls; **older-reader stop** = refuse to write a rounded value ([§4.2](#42-clock-and-time)). | Execution of the 100-increment/absolute-move comparison stays with the authorized later cards (`AOT-5d`/`TE-3`). |
| RS1.9 compiled projections untraced | **Resolved by rule** | Real path is `shot_composition_projection.py:410-512` (window, speed, picture-only offset, gain/mute, provenance) ([AOT-2 §21](aot-2.md)); V7 refusal retained. | Unresolved: Plan 126 status inheritance (absent at pin), App-vs-Agent registry filtering, masks/non-output material. Owners `AOT-5a` (status/bindings) and `AOT-5d` (renderer). |
| RS1.10 default-change journey untested | **Resolved as missing-operation stop** | Target names `set_pin`/`set_default`; the pin has no path and no fixture, and `source_revision_closure` authenticates a *supplied* source pair only ([AOT-2 §22](aot-2.md)). Resolved defaults go to a derived representation, never into historical bytes. | Owner `TE-2` (contract) → `TE-4` (product). The authorized change is owner-only; R19 reads the pinned/following views only. |
| RS1.11 resource/producer identity unmapped | **Resolved by rule + ledger gap** | Four identities separated (portable content, host association, producer source, approved rendered copy); `media_ids.py` normalises a full digest with **no lookup** ([AOT-2 §23](aot-2.md)); V7 refusal retained. | **R18 producer ledger + FI-2/FI-7 mappings absent** → owners `AOT-5d` (SWN-7, PG-5), `AOT-4a` (ARC-6), [Plan 106's FI traces](../../106-creative-foundation-investigation/tasks.md). Stale/revoked/absent-adapter dispositions unresolved. |
| RS1.12 pending-work/undo custody asserted | **Resolved by rule + state-map gap** | Key alone is insufficient: `timeline_commit_store.py:868-879` requires key + `request_hash` + accepted-history edge; the target guard is `basis_id` + `expected_*` → `STALE_BASIS` ([§4.7](#47-history-undo-and-pending-custody)). | Interruption/recovery **state map** unresolved for every supported writer — owner `AOT-4` + `AOT-6c`, execution on `TE-3` (R20). |
| RS1.13 destructive rollback / no backup contract | **Resolved by refusal** | [§3](#3-selected-storage-route-and-recovery-limit): the three refusals, and the per-route byte domain/digest/identity/backup contract a future conversion must state. The tombstone is non-authoritative (`timeline_cutover.py:47-64`). | Installed rollback, backup set and restore are outside R19 evidence → release qualification (R20). |
| RS1.14 no performance inventory | **Resolved as stopped/unresolved** | No baseline receipt exists; gates named by [integration.md:28-32](../integration.md). | Owners: [Plan 75](../../75-fast-saving/tasks.md) `FS-0`/`FS-1` (product-write GO recorded 21 Dec 2026), [Plan 86](../../86-the-timeline-feels-fast/tasks.md) `TF-*`, Plan 88/89 heavy-save and restore gates, plus per-route conversion memory/storage amplification and restore cost. **No candidate measurement is claimed.** |
| RS1.15 provenance inconsistent | **Resolved by rule** | Hash coverage corrected, requirements lock separated from the producer lock, dev pin full-40-hex, `inputs.md` base disposition corrected ([AOT-1 §14](aot-1.md)); this record adds its own fetch provenance ([§9](#9-provenance-of-this-record)) and states that a records merge is not technical acceptance. | — |

---

## 7. Gap ledger

| Gap | Owner (R19) | Oracle / rule | Stop condition |
| --- | --- | --- | --- |
| Live App/Agent↔Runtime handshake against served digest `86801699…` | `AOT-5`, escalate Release 19 Qualifier | `RUNTIME_ACCEPTED_SCHEMA_DIGESTS` at the installed candidate | No installed-readiness claim until observed. |
| Missing placement-only command (`trim_use`) | `TE-2` (contract) → `TE-4a` (product) | Contract §12.2; target Café trace end 144 → 132 | No edit cutover without a real placement-only success. |
| Missing `set_pin`/`set_default`/`annotate` product commands | `TE-2` | Contract §4.5, §4.10, §12.2 | No default change or pinning until a guarded command exists; owner-only write. |
| Plan 126 status semantics absent at pin | `AOT-5a` | [Plan 126](../../126-timeline-statuses/plan.md) (refuses old `role`) | Do not alias `role`; withhold status-inheritance claims. |
| R18 producer ledger (SWN-7, ARC-6, PG-5) + FI-2/FI-7 mappings | `AOT-5d` (SWN-7, PG-5), `AOT-4a` (ARC-6), [Plan 106](../../106-creative-foundation-investigation/tasks.md) FI traces | [integration.md R18 table](../integration.md), [PG-5 journey](../../138-portable-producers-in-the-stage/journey.md) | Withhold affected output/editing claims; preserve last copies without invoking producers. |
| V7 explicit bus, bus-gain rule, picture-mute proposal | `AOT-5a`, escalate Plan 136 | [integration.md:48](../integration.md) | Withhold any shared-bus claim until a Runtime spelling is adopted. |
| Interruption/recovery custody state map | `AOT-4`, `AOT-6c` (R20 execution `TE-3`) | [authoring.md:68-72](../authoring.md), contract §12.3 | Block a version switch if custody cannot be proved. |
| Performance/recovery-cost baselines | Plan 75 `FS-0`/`FS-1`, Plan 86 `TF-*`, Plans 88/89 | [integration.md:28-32](../integration.md) | Missing gates leave the claim unresolved; no speed claim from an unmeasured build. |
| threejs renderer behaviour unexercised | `AOT-5d` | [AOT-1](aot-1.md) D-6 | Declared ≠ available; mark unavailable adapter combinations before `TE-4`. |
| Exhaustive consumer census (D-13) | `AOT-1` record | `git grep -n <symbol> <pin>` per repository | Non-blocking; no claim depends on completeness. |
| Independent target package/bindings/oracle (provisional `0.0.0.dev0`) | `AOT-3` record; upstream Plan 129 | [OCD-12 reissue-1](../../129-open-creative-documents/evidence/ocd-12-reissue-1.md) | Any tag/archive change reopens the §4 mapping and every dependent claim. |

---

## 8. Explicit refusals (what this record does not authorize)

1. No product code, fixture, test, oracle, lock or shim; no plan-row edit (`tasks.md` is ticked by a separate records PR).
2. No writer cutover, no default change, no status write, no deletion of legacy paths or bytes; Runtime remains the single guarded writer.
3. No reliance on the `canonical_cutover` tombstone as a backup or recoverable document.
4. No digest re-emitted over a changed representation; no reconstruction of authored time from a rounded double.
5. No `role: "source"` → `status` alias without an owner-approved convention; no invented source coverage from a missing-media placeholder.
6. No real-project migration, no creator samples, no producer execution, no media admission, no render publication.
7. No `AOT-6`/`AOT-7`/`T2+`/Rust+WASM work; those are Release 20 and require separate approval.

---

## 9. Provenance of this record

- **Legacy citations** were re-resolved on this host against local checkouts at the §-0 pins (`astrid-runtime@889a4159…`, `astrid-agent@895d7695…`): `service.py:465-473,1961-1965,1997,2451-2452,3143,3693-3735,3879-3880`; `timeline_cutover.py:47-64`; `timeline_commit_store.py:868-879,1622-1642`; `history_guards.py:32-55`; `canonical_schema.py:414-429`; `contract_metadata.py:3-6`; `banodoco_composer.py:48-51,263-272`; `shot_composition_projection.py:410-512`; `authoring_bundle.py:843-873`; `media_ids.py:35-57`; `banodoco_schema.py:434-438`; `commit.py:1065-1106,1557`. No product repository was modified.
- **Target citations** were fetched read-only from `raw.githubusercontent.com` at `banodoco/teimlein@771cdf80dbcda29e18d2cda9bd1fbb2dca73332e`:

| Path | Bytes | SHA-256 |
| --- | --- | --- |
| `spec/contract.md` | 61586 | `b8e1b9d295f6ccd72a9bc5c892917b00ef6e2fb165a75d66a48fa6c7a50d7ab0` |
| `examples/tiny.json` | 4615 | `bec8b7a963e46d22f3ad3fd864cefbafaafff0dc7d9cc1bd66fc7f28589755b8` |

The handoff authority remains the **archive** hash `2fbdd8011067c6ac6240cd021fc04af5e14c4c08668559688c2d45dcde805db0`; the per-file hashes above are additive evidence for this record. A changed archive or tag **reopens** this mapping ([OCD-12 reissue-1](../../129-open-creative-documents/evidence/ocd-12-reissue-1.md)).
- **Pin invalidation.** Any change to a §-0 pin or a cited blob invalidates the dependent `RS1`-era claims until re-fetched; a merged records PR is not technical acceptance.
