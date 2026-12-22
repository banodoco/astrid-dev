# AOT-4 — Stage reversible conversion

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Candidate contract](../integration.md) · [Authoring journeys](../authoring.md) · [Lane brief](../../../releases/19/briefs/timeline-integration.md) · [AOT-3](aot-3.md) · [AOT-4a](https://github.com/banodoco/astrid-agent/pull/913) · [AOT-4b](https://github.com/banodoco/astrid-agent/pull/921)

**Row:** `130 AOT-4` (route `X`, depends on `AOT-4b`). **Deliverable:** the per-revision **checkpoint** model and separate output location for the staged conversion; the **before/after inventory** format; **restart and rollback instructions**; the **interruption/recovery custody state map** ([AOT-3 §4.7](aot-3.md#47-history-undo-and-pending-custody) **unresolved** item, owner `AOT-4`); and the runtime **writer-compatibility** rule for Plan 102 `TE-3`. The product half — the executable conversion candidate — is a focused read-only Agent card on `release/19/plan-130` (see §6); this record fixes its route, boundary and acceptance.

**Authority (records-only, read-only).** Owner `$0` CPU-only product-write GO, 21 Dec 2026 ([#5140#issuecomment-7912320569](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912320569)): `130/AOT-3..5` **read-only staging**. This record changes **one records file** — no product code, fixture, test, oracle, lock, shim or writer, and no `tasks.md` row (ticked by a separate records PR). Release 19 remains read-only; Runtime stays the single guarded writer ([R19 Rulings](../../../releases/19.md#rulings)).

**Pinned tuple (all rules below are stated against these; a pin change reopens them).**

| Component | Pin |
| --- | --- |
| `banodoco/astrid-runtime` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `857acedc05305576a2d998579e697004e46068ee` |
| Independent target | `banodoco/teimlein` `771cdf80dbcda29e18d2cda9bd1fbb2dca73332e` (tag `69596fb7`) |

**Boundary inherited from AOT-3.** Storage route **(b)** — read-only adapters over the current store; the Runtime keeps `parent_composition_revisions.payload_json` + `commit_manifest_json` and the append-only `timeline_commit_history`. No literal-text canonical file, **zero bidirectional `TimelineConfig ↔ open-format` shim**, no in-place conversion (route (c)) in R19. AOT-3's three refusals are inherited verbatim (never "drop the new store"; never treat the `canonical_cutover` tombstone as a backup; never re-emit a historical digest over changed bytes).

---

## 1. What AOT-4 stages, and what it does not

`AOT-4a` (export a copy) and `AOT-4b` (detached reopen + compare) are merged; both are **read-only** and produce no project-scoped write. `AOT-4` composes them into a **per-revision conversion rehearsal on disposable copies**: export → convert → import → reopen, with a checkpoint after every persistent step, into a **separate output location**, and a **verified backup** of the original head and history.

| In R19 scope (authorized) | Explicitly **not** (Release 20) |
| --- | --- |
| Read each authored revision + dependency closure through the AOT-3 read set (`inspectTimeline`, `getProjectTimelineRevision`, `listTimelineHistory`, `diffTimeline`). | Any write to `payload_json`, any digest re-emission, any `createTimeline`/`importTimeline`/`createTimelineView`/`commitTimeline` on a project. |
| Stage the converted copy into a **separate directory**; keep the original head and history byte-identical. | In-place conversion (route (c)) or any live writer cutover. |
| Record before/after inventories and a restartable checkpoint log; emit restart/rollback instructions. | Installed rollback/restore, backup-set productisation, creator samples — release qualification, R20. |
| Produce the custody state map (§5) and the `TE-3` writer-compatibility matrix (§6). | `AOT-6a`–`AOT-6c`, `AOT-7`, `R`, and the atomic `130 + 102` Rust+WASM cutover. |

---

## 2. Per-revision checkpoint model

Each authored revision converts **independently**, addressed by its immutable pin (`previous_revision_id` chain, AOT-3 §4.7). A checkpoint is a small, resumable record — not a re-emitted document:

| Field | Meaning | Rule |
| --- | --- | --- |
| `source_revision_id` | the authored revision converted | read via `getProjectTimelineRevision` → `source_revision_closure` (`runtime_protocol/timeline_commit_store.py:1622-1642`); never mutated |
| `source_head_digest` | SHA-256 of the exported original bytes | captured **before** conversion; re-checked after (must be identical, or stop) |
| `output_dir` | the **separate** staging root | outside every project root; a checkpoint never writes inside a served tree |
| `step` | last completed persistent step | one of `exported`, `converted`, `imported`, `reopened`, `compared`; monotonic |
| `converted_digest` | digest of the converted representation | **distinct identity**, not a re-emission of `source_head_digest` (AOT-3 §3 refusal 3) |
| `id_remap` | legacy→converted identity ledger | the AOT-4b remap table; used for every reverse comparison |

A checkpoint is written **only after** its step's artifacts are durable in `output_dir`. A step that fails leaves the previous checkpoint intact and performs no partial write to the source.

---

## 3. Before/after inventory

The conversion records two inventories over the same revision so "unchanged" is falsifiable, not asserted:

- **Before (source):** revision id, head digest, `previous_revision_id`; per-track ids/order; per-occurrence `(track, ordinal, at)`; asset digests; history row count + the append-only guard (`runtime_protocol/history_guards.py:32-55`).
- **After (converted copy):** the same fields from the target representation, plus the `id_remap`, the converted digest, and the set of declared omissions/refusals (AOT-3 §4 codes).

**Invariants (acceptance):** the source inventory is byte-identical before and after the whole rehearsal; the converted inventory is internally consistent (no orphaned references — every `id_remap` target resolves); the history row count is non-decreasing and no row is rewritten. Any divergence is a **stop**, recorded with the exact field, not silently reconciled.

---

## 4. Restart and rollback instructions

**Restart (resume):** read the newest checkpoint in `output_dir`; if `step < compared`, re-run from that step forward against the unchanged source pin. Re-running a completed step is idempotent — the checkpoint `step` guard skips it, so a restart **cannot duplicate history** and cannot create a second converted identity for one `source_revision_id`.

**Abandon:** delete `output_dir` only. The source head, history and media are untouched, so nothing acknowledged can be lost (AOT-3 §3). No reader change, no store change, no pin change.

**Rollback (R19 limit, frozen):** *disable the read adapter and drop its pins.* There is no data rollback in R19 because R19 writes no project data. Installed restore is **outside** R19 evidence (R20 / release qualification).

---

## 5. Interruption/recovery custody state map

This closes the AOT-3 §4.7 **unresolved** item (owner `AOT-4`; R20 execution `TE-3`). States are named over the target's contract §12.3 guard vocabulary (`patch: null` on refusal, empty `changed_ids`, no receipt on `previewed`, `STALE_BASIS` on `expected_*` mismatch, `omissions` for uncarried facts):

| # | State | Meaning | Required response |
| --- | --- | --- | --- |
| S1 | accepted, reply lost | runtime committed A; client saw no receipt | retry the **same** idempotency key: `timeline_commit_store.py:868-879` needs key **+** `request_hash` **+** accepted-history edge; an identical retry returns the stored outcome, a mismatched hash is `idempotency_mismatch` |
| S2 | dependent edit B behind A | B's `expected_*` bases on A | B rebases only if compatible; otherwise `STALE_BASIS` and B stays a draft (no partial apply) |
| S3 | sibling head advance | another writer moved the head | read the new head; never replay onto a stale base; resolve by intersection of effect lists (contract §12.3) |
| S4 | restart mid-conversion | process died between steps | resume from the last checkpoint (§2/§4); idempotent by `step` guard |
| S5 | rollback request | operator reverts | R19: drop the adapter/pins (§4); never rewind accepted history (append-only) |
| S6 | unpreservable field | target cannot carry a value verbatim | `PRESERVATION_REQUIRED` / `UNSUPPORTED_*` coded refusal; block the step, keep the original readable |

**Stop condition (frozen):** a version switch is blocked if custody cannot be proved for the current revision — i.e. S1–S3 cannot be resolved to an accepted-history edge. Report the state and the missing proof; do not guess.

---

## 6. Writer compatibility for `TE-3`, and the product half

**Writer compatibility (rule for `TE-3`).** During any staged conversion window, exactly one guarded writer serves each timeline: the current Python provider behind the Runtime port. A converted copy is **read-only** until the R20 cutover; a stale preview reconciles against the authoritative receipt, and a refusal applies nothing. The Runtime compatibility rules are those frozen by AOT-3 §5 (`RetiredRouteError` for `update_timeline`/`replace_timeline_clip`/`create_timeline_document`/`publish_parent_composition`); `TE-3` enforces them; no second writer and no private client persistence.

**Product half (remaining AOT-4 evidence).** The executable conversion candidate is a focused read-only card on `banodoco/astrid-agent` (branch `release/19/plan-130`, `task/130/AOT-4`), test-only in the AOT-4a/4b/AOT-5 shape: it stages a conversion into a scratch root, interrupts after each persistent step on a disposable fixture, resumes and abandons, and asserts **no duplicate history, unchanged original digests, no orphaned references**. Proven by the hosted `Proof:`/`execution-size` gates; not by this record. `AOT-4` ticks only when that candidate is merged.

---

## 7. Explicit refusals (what this record does not authorize)

1. No product code, fixture, test, oracle, lock, shim or `tasks.md` edit; no media admission, producer execution or render publication.
2. No write to a project root, no digest re-emission, no in-place conversion (route (c)).
3. No reliance on the `canonical_cutover` tombstone as a backup (AOT-3 §3 refusal 2).
4. No `AOT-6*`/`AOT-7`/`TE-2+`/Rust+WASM work; those are Release 20 under separate approval.
5. No installed rollback/restore or creator-sample claim; those are release qualification.

---

## 8. Provenance

- Rules cite the §-0 pins and AOT-3's frozen facts ([AOT-3](aot-3.md)); the custody-map guards cite `runtime_protocol/timeline_commit_store.py:868-879`, `history_guards.py:32-55` and the target contract §12.3, matching [AOT-2 §12](aot-2.md).
- No product repository was modified by this record. A merged records PR is not technical acceptance; any pin change invalidates the dependent rules above until re-fetched.
