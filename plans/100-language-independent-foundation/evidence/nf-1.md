# NF-1 — Draft the R19 contract: the minimal v1 revisioned operation-and-observation protocol

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Architecture proposal](../architecture.md) · Plan 106 handoff (`FI-1`, `records/19/plan-106-fi-1`) · [Lane brief](../../../releases/19/briefs/timeline-integration.md)

**Row:** `100 NF-1` (route `N`, no blocking dependency; Plan 106 feeds findings in asynchronously). **Deliverable:** the R19 contract draft — the **minimal v1 revisioned operation-and-observation protocol** the lane freezes read-only, plus the source pin, the drift disposition, the negative-fixture corpus it seeds, and the open owner calls it leaves standing. This is the contract Plan 102 `TE-1` references and Plan 103 runs.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only, `$0`. **No product change, probe, GPU, paid provider, test execution, write cutover or migration** was performed to produce this record. R19 ships **no** implementation of this protocol: the brief freezes the `106 → 100` seam read-only, and the atomic Rust+WASM cutover (`130 AOT-6` + `102 TE-2+`) is Release 20 ([R19 Ruling — Move A](../../../releases/19.md#rulings)). Nothing here authorizes code.

## 1. R19 candidate tuple (the pins this draft cites)

Verified read-only on 20 Dec 2026 by direct ref read (not from a working tree):

| Repository | Ref | Commit |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `main` | `24f6770af81ab12a2d7b08d2a757de8bf089546b` |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` |

The three product tips are still the **Release 18 forward-merge heads**: no Release 19 product commit has landed, matching the read-only gate. The contract subjects below are therefore **R18-era product code**, which is the correct subject for an R19 read-only freeze. `FI-1` records the same tuple with `astrid-dev main = f48ce761…`; `astrid-dev` advanced to `24f6770a…` (records only) since.

The runtime↔agent seam is pinned **by digest, not by hope**: `astrid-agent@895d7695` `runtime.lock.json` maps runtime contract sources into the agent tree by `sha256` (for example `contract/schemas/timeline-config.schema.json → sha256:599f6fc2…`). A runtime whose `contract/` files hash differently from the agent lock is a mismatch the loader can detect. **Every lane crossing this seam checks the lock first.**

## 2. What "minimal v1" is — and is not

The R19 contract draft freezes **one protocol**: a *revisioned operation* (typed intent → validated atomic commit → receipt) plus its *observation* (a durable, cursor-resumable event stream) over a *versioned resource* whose canonical state is owned by exactly one writer. It is the `106 → 100` seam, not the whole architecture:

**In scope for R19 (freeze only — no implementation):**
- The operation/observation wire shape, revision/optimistic-concurrency semantics, idempotency, canonical serialization/digests, error vocabulary, and event cursor/resume.
- The **batched immutable-input / pure-result** timeline provider boundary Plan 102 consumes (NF-3 detail).
- The minimal shared **resource/operation envelope** that a bounded non-video witness can implement without a core fork (NF-6).

**Out of scope (Release 20; keep the current writer):**
- Any Rust+WASM implementation, any second persistence writer, any migration.
- The `130 AOT-6` write cutover and the `102 TE-2+` engine swap (one atomic cutover onto one portable Rust semantic core).
- Removing `timeline-mutation-engine.ts`, the `element-adapter.ts` dispatch, or the Python `commit.py` mutation semantics.
- Plan 24's workspace layouts, which stay App-local over persistent `<video>` slots and never route through this envelope ([R19 Ruling — Move C](../../../releases/19.md#rulings)).

The frozen **no-split-write-path rule** governs: R19 ships **zero bidirectional Python `TimelineConfig ↔ open-format` shim** ([R19 Ruling](../../../releases/19.md#rulings)).

## 3. The operation — a revisioned request that commits atomically

The protocol already exists in `astrid-runtime@889a4159` under `contract/`; NF-1 narrows and names it rather than inventing syntax.

### 3.1 Request envelope

`contract/schemas/envelope.json` ("Request metadata") is the whole envelope. It is deliberately tiny:

| Field | Required | Shape | Meaning |
| --- | --- | --- | --- |
| `idempotency_key` | **yes** | string `^[A-Za-z0-9][A-Za-z0-9._~-]{0,255}$` | Every state-changing request carries one; a retry with the same key resolves to the same receipt, never a second commit. |
| `expected_version` | no | integer `≥ 1` | Optimistic-concurrency precondition, compared against the resource's opaque `version`. A mismatch is a refusal, not a silent overwrite. **Document-tier only:** a *timeline* commit carries the explicit `(base_revision_id, base_publication_id)` pair instead — the two wire mappings are separated in `RS1.4` below (FI-2 §3.4, §5 item 3). |

`contract/README.md` states the rule directly: *"Every state-changing request carries an idempotency key and mutating resources expose an opaque `version` for optimistic concurrency."* A client must complete the **handshake** (`contract/schemas/handshake.json` / `handshake-response.json`) before any non-health operation.

### 3.2 Operation shape (draft)

```
Operation {
  op:            canonical operation id (domain-owned; e.g. timeline.commit)
  resource:      { kind: <domain type>, id: <stable identity> }   # §8
  expected_version: <document-tier integer revision>   # §5; timeline commits use the base pair (RS1.4 below)
  idempotency_key:  <envelope.idempotency_key> # §3.1
  actor_scope:      <scoped grant + actor/session identity>       # §3.4
  input:            <immutable, domain-typed payload>             # §7
}
→ Result { data: <canonical result>, receipt: <receipt | null> }
```

The operation is **typed** and **validated before publish**: `contract/README.md` and the timeline-commit ABI fix the rule that *"Acceptance validates finite JSON, closure identity and recorder consistency separately; types alone do not grant authority."* Only finite JSON enters validation; transport rejects duplicate keys and non-finite numeric tokens **before** schema validation (`edit-command.json`, `$defs.JSON`).

### 3.3 Result and receipt

The result preserves the **`{data, receipt}`** envelope. A **preview** operation is a first-class distinct status with a **null receipt** — an uncommitted projection is never mistakable for a commit. This is the existing `contract/README.md` commit-ABI rule; NF-1 freezes it as the operation result contract. "Accepted" is not "visible": a client-acknowledged command is **not** proof a view or render reflects it (§4).

### 3.4 Authority and grants

`actor_scope` carries the scoped grant and actor/session identity. The architecture proposal ([§ Agent and execution](../architecture.md)) is the design intent: the core owns durable session identity, scoped project/context references, admitted tasks, receipts and permissions; **agents do not get unrestricted shell/network/credential authority.** A denied, stale or out-of-scope operation **fails closed** with an observable contract error (§6).

## 4. The observation — a durable, resumable event stream

`contract/schemas/event.json` ("Durable event") is the observation side. Its fields are the minimum observation vocabulary:

| Field | Shape | Meaning |
| --- | --- | --- |
| `event_id` | string | Stable identity of this observation. |
| `sequence` | integer `≥ 1` | Total order of the aggregate's history. |
| `cursor` | string | Opaque resume token; a client reads forward from its last cursor. |
| `event_type` | `^[a-z][a-z0-9_.-]{0,127}$` | Canonical observation type. |
| `aggregate_type` / `aggregate_id` | string | The resource the observation is about (§8). |
| `payload` | object (open) | The observation body. |
| `occurred_at` | `date-time` | When it happened. |

**Rules the draft freezes:**

1. **One ordered history per aggregate — where a stream exists.** `sequence` is the total order; `cursor` is opaque and resumable. Cursors belong to their collection/identity/filter set — changing any of them raises an error rather than silently reinterpreting the cursor (the runtime's object-cursor rule, `contract/README.md`). **Scope note (`RS1.4`):** three streams exist today (`events`, `timeline_events`, `shot_text_binding_events`) with no single subscription contract, and the generic project document has **no** event append or history at all — see `RS1.4` below (FI-2 §2, §4.1, §8.4).
2. **The editor and the agent observe the same outcome.** A commit and its refusal reach both through the same event/readback surface; there is **no second observation path** a client can subscribe to that disagrees.
3. **Settlement, output provenance, receipts and event history are Runtime-owned** and are the canonical readback surface (`contract/README.md`, "Astrid binding"). Product clients **must not bypass this boundary** with a direct database client or a legacy task-table fallback.
4. **Transport does not equal authority.** An event is an observation; it grants nothing. The presence of an event is not authorization to act on it.

## 5. Revision, idempotency, and canonical serialization

**Opaque revision.** Every mutating resource exposes an opaque `version` (`document.json`: `version ≥ 1`; `task.json`: `version`). Clients treat it as an opaque token, never a counter they compute. Comparison against `expected_version` (§3.1) is the optimistic-concurrency check; a mismatch is a **refusal**, never a silent rebase or overwrite. **Tier note (`RS1.4`):** this integer precondition is the **document tier** (`document.json`; `service.py:5503`); the **timeline** commit path does not carry it — it carries the explicit `(base_revision_id, base_publication_id)` pair (FI-2 §3.4, §5 item 3). `RS1.4` below separates the two mappings rather than generalising the integer.

**Idempotency.** A state-changing request is identified by its `idempotency_key` (§3.1). A replay returns the original outcome (same receipt); it never produces a second commit. `task.json` carries the same `idempotency_key`, so a worker can re-claim/re-settle safely across a crash.

**Canonical serialization / digests.** The contract fixes a canonical form for identity and receipts:
- Only **finite JSON** enters validation; duplicate keys and non-finite numeric tokens are rejected by transport first (`edit-command.json`, `$defs.JSON`).
- Content identity uses **`sha256:<64-hex>` digests** (`Digest` definition), and content-addressed storage lives at `cas/sha256/<first-two>/<remaining-digest>` (`contract/README.md`).
- Durable output bytes are CAS objects; **managed-output rows are the portable readback identity**, and scratch/settlement staging paths are not public result paths.

**Cancellation, crash and expiry.** `task.json` carries `lease_fence`, `lease_expires_at`, `runtime_epoch`, `waiting_reason`, `stuck` and `result`. A stale fence, an expired lease, or a mismatched `runtime_epoch` is a **refusal or reconciliation**, not a license to proceed; the protocol fixes *that they are observable*, while the exact reconciliation is NF-3 detail.

## 6. Observable contract errors (minimum vocabulary)

The draft freezes the *existence and meaning* of these refusal classes, not their transport codes (codes are re-resolved at the pin). Each is observable — the caller can distinguish it from success:

| Class | When | Guarantee |
| --- | --- | --- |
| **Precondition / conflict** | `expected_version` ≠ current `version` | No write; caller re-reads and retries. (The runtime's commit-conflict fixture is `conformance/fixtures/…/commit_conflict_409.json`.) |
| **Unauthorized / out-of-scope** | grant missing, stale or not covering the target | **Fails closed**; no partial effect. |
| **Stale fence / epoch** | worker lease fence or `runtime_epoch` superseded | No settlement; the newer holder owns the result. |
| **Duplicate receipt** | replay of a completed `idempotency_key` | Returns the original receipt; no second effect. |
| **Incompatible version** | client/runtime protocol or schema version unsupported | Refused at the seam; **never silently substituted** (the run contract's resolution rule). |
| **Unsupported domain edit** | operation the domain engine does not admit | Refused at **write admission** (see §9). |

## 7. The timeline provider seam (Plan 102 `TE-1` boundary)

Plan 130 owns representation and read/render adapters; Plan 102 owns **edit dispatch and preview**. Their seam is the boundary NF-1 names for `TE-1`.

- **Agent-owned command schema, Runtime byte-identical pin.** `contract/schemas/edit-command.json` is the **M0 canonical command schema, schema_version 1** — *"Agent semantic source; Runtime byte-identical pinned projection."* The slim provider ABI 1 is a **separate** Runtime contract (`contract/schemas/timeline-commit.json`, "Timeline commit ABI 1"). Nested `TimelineConfig` and clip semantics belong to the pinned `@banodoco/timeline-schema` package; Runtime materializes that package's JSON Schema and references it — there is **no second hand-maintained config definition**.
- **Batched immutable input → pure result.** The provider contract is a **batch of typed commands against bounded immutable state → one canonical result**, not chatty per-leaf IPC and not a second database writer. The commit closure is immutable (`CommitContext` → `Manifest` → `CanonicalDocument`); restore requires **both current head pins** (`HeadPin`).
- **Runtime remains the sole commit authority.** `astrid-agent/astrid/sdk/timeline/commit.py` holds the mutation semantics today; Runtime loads it through `runtime_protocol/timeline_commit_provider.py` (provider-loading seam) and `timeline_commit_port.py` (scoped store access). The architecture proposal fixes the target: extract **pure deterministic editing rules**; keep Runtime the one writer; a WASM/native binding is optional for *preview/calculation* only, **never persistence and never an alternate authority**.
- **Single-use edit example (illustrative, no product change).** The Plan 136 single-use edit shows what crosses the batch interface: **placement ID, exact source time, approved basis, and affected IDs** — the batch carries these as immutable inputs and returns a pure result. No wait for product changes; this is a worked example, not a dependency.

## 8. Minimal resource/operation envelope (cross-domain)

The envelope NF-1 freezes is the **smallest shared contract that real timeline behaviour plus one bounded non-video witness justify**:

**Shared (core-owned):** stable resource identity, domain/type and schema version; authoritative revision; typed asset/resource references; permissions; declared operations; transactional publication; revision/receipt/event infrastructure; dependency graph; grants; storage/CAS; tasks and recovery.

**Domain-owned:** the resource's **data representation, validation, edit and undo/conflict rules, renderer inputs and extension capabilities.** The core **does not know** what a brush stroke, ripple trim, 3D transform or MIDI quantisation means.

**One envelope, no untrusted writer.** A shared operation envelope names resource identity, expected revision, idempotency key and actor scope; the domain computes a candidate change against bounded immutable state; the core validates authority and preconditions and **atomically commits**. *No untrusted engine may write canonical storage or mint authority.* A domain may expose optimized native/WASM/local bindings for **preview**; final edits still go through the one authoritative commit path (`architecture.md`, "Creative domains").

This is the abstraction NF-6 falsifies: a canvas layer/mask or structured 3D scene must implement it **without a core fork** and **without inheriting timeline semantics**. Plan 24's layouts remain App-local (Move C) and carry **zero** R20 dependency.

## 9. Negative / rejection fixtures this draft seeds (feeds `102 TE-1`)

The R19 conformance invariant is a **fixture freeze**, not an implementation. Today, reader-dependent render/visualize rejection is enforced at **write admission** in `astrid-agent/astrid/sdk/timeline/commit.py` — the Runtime `runtime_protocol/timeline_commit_provider.py` is only the provider-loading seam, **never the rejection site** ([R19 Ruling — R20 conformance invariant](../../../releases/19.md#rulings)). Line ranges cited in that ruling (`commit.py:1065-1106,1557`) **must be re-resolved at the §1 pin** before any fixture is written; they have moved since the 26 Nov reading.

NF-1 seeds the **minimum rejection corpus** (the `102 TE-1` freeze) — each case is (input, expected refusal class from §6, observable oracle):

1. **Unsupported domain edit** — an operation the reader/renderer cannot represent → refused at write admission.
2. **Stale revision** — `expected_version` behind current → conflict, no write.
3. **Unauthorized grant** — actor scope missing/stale → fail closed.
4. **Duplicate receipt** — replay of a committed `idempotency_key` → original receipt, no second effect.
5. **Incompatible version** — unsupported protocol/schema version → refused at the seam.

Release 20's Rust+WASM engine **must admit and refuse the same commits** — differential equivalence against *these frozen fixtures* is the exit gate for deleting the competing mutation paths. NF-2 turns this list into the named black-box reference/negative cases; the `conformance/` tree (`second-client-core-v1.yaml`, `fake-second-product.ts`, `typescript/`, `responses/`) is the shared subject.

## 10. Drift disposition and open owner calls

**Fold-in (asynchronous, non-blocking).** Plan 106 is a read-only trace that feeds this row: `FI-2` (identities/operations), `FI-3` (view replaceability), `FI-4` (one contribution declaration), `FI-5` (state recovery), `FI-6` (extension trust), `FI-7` (rendering), `FI-8` (local/remote worker, Pinokio). None blocks `NF-1`; each is folded in with evidence as it lands. The §1 tuple + §3 lock digests are the pin the draft cites; **no finding needs to wait on an FI lane.**
**RS1 round-1 correction (21 Dec 2026).** The FI-2…FI-10 evidence is already present on this head (it landed before the RS1 review), so the fold-in is no longer merely prospective: the material items the §10 lanes promised are dispositioned, with sources and dispositions, in `RS1.9` below.

**Open owner calls (out of NF-1's authority — recorded, not decided):**
- **D1** — cross-repo boundaries and compatibility floor (recommend: current supported release + next candidate; no historical versions by default).
- **D2** — worker/timeline ABI: versioned typed command/receipt contracts + minimal reviewed OS-specific handle transfer; **reject direct DB access**.
- **D3** — ownership/reuse disposition for Plans 38, 50, 83 before any scope change.
- **D4** — the one minimal non-video resource witness (§8; coordinate Plans 46/57).

**Evidence deficits (named, with oracle):** the **installed/shipped tuple is unverified** (this read-only host has no installed deployment; oracle = compare resolved versions and `contract/` digests against `runtime.lock.json` on a machine running the installed build), and **`banodoco/pinokio` is unreadable** on this host (broker repo selection). Both carry forward from `FI-1`.

## 11. Proof limits — what this record is not

- **Source-freeze only.** No product test, benchmark, probe, GPU, paid provider, tracked-product edit, assertion change, user-project access or implementation task was run.
- **Not a run pin for product work**, and not a release assignment. The product repositories stay read-only.
- **No inference** of GPU, platform, migration or security support from source inspection. A large file, many registries or an internal import is a clue, not a defect.
- **No cutover authority.** R19 freezes the seam; Release 20 performs the atomic cutover under the exit gates in the R19 Rulings.

## 12. Handoff

- **To `NF-2` (X):** turn §9 into the named black-box reference + negative cases against §1 SHAs and the `conformance/` fixtures; exact tuple and outputs.
- **To `NF-3` (X):** freeze §5–§7 as versioned schemas + ownership table + native-handle ABI + batched edit seam + backward-compatibility matrix.
- **To `RS1` (S):** independent critique of source, authority, parity/negative evidence and Plan 38/50/83 overlap **before** downstream implementation tasks.
- **To Plan 102 `TE-1`:** §7 is the provider seam; §9 is the rejection-fixture corpus it freezes read-only.
- **To the orchestrator:** `NF-1` completeness is the source pin (§1), the frozen operation/observation/revision semantics (§3–§5), the error vocabulary (§6), the provider seam (§7), the cross-domain envelope (§8), the seeded rejection corpus (§9), the drift/open-call disposition (§10) and the limits (§11).

## RS1 round-1 repair (orchestrator, 21 Dec 2026)

This section resolves RS1 round-1 findings **4, 5, 7 and 9** from the HOLD verdict ([`plan-100-reviewer` #5256#issuecomment-7896661713](https://github.com/banodoco/astrid-dev/issues/5256#issuecomment-7896661713)). It is records work only: **no product source, test, fixture or assertion was read or changed at this host** — the three product repositories are not checked out here. Every product claim below restates the §1 pin, `NF-3` §§0–1, and Plan 106 `evidence/fi-2.md` / `fi-10.md`, and is **`unverified at this host`** where it rests on a product line rather than on the RS1 verdict itself. The named oracle is the pinned checkout plus `astrid-agent/runtime.lock.json` and `contract/artifacts.json --check`.

### RS1.4 Document vs timeline wire mappings

The reviewer is right that `NF-1` §§3–5 generalised **one** mechanism over **two** different surfaces. There is no single revision/observation contract today; there are two wire shapes, and the generic document tier is the weaker one. Both tables are `unverified at this host` (oracle: `astrid-runtime@889a4159` `contract/schemas/*`, `runtime_protocol/{service,server,timeline_commit_execution}.py`).

**(a) Generic document operations** (`document.json`; `POST /v1/projects/{id}/documents`, `GET/PATCH /v1/projects/{id}/documents/{document_id}`):

| Dimension | Document tier today |
| --- | --- |
| Routing identity | `{project_id, document_id}` in the path; `kind` is a body field, not a route segment. |
| Version / base field | Integer `version ≥ 1`, compared against caller-supplied `expected_version` (mismatch → `ConflictError`). |
| Receipt identity | Idempotency row + receipt written by `_command_record`; `update_document` passes **no** `event_ids`/`primary_stream_id`. |
| Concurrency + replay precedence | `version` compare, then write; **no** durable idempotency lookup before the compare and **no** CAS. |
| Refusal representation | `ConflictError` on version mismatch; **no** typed `{status, base, current, conflicts[]}` refusal value. |
| Event derivation / cursor scope | **None.** No revision table, no event append, no document-change cursor; the App's own comment says the consumer catches up by versioned read. |

**(b) Timeline commit operations** (`/v1/projects/{p}/timelines/{t}/commit`, `edit-command.json` + `timeline-commit.json`):

| Dimension | Timeline tier today |
| --- | --- |
| Routing identity | One route; route/body identity (`project_id`, `timeline_id`) must agree, plus one `Idempotency-Key` and a captured publisher identity. |
| Version / base field | An explicit **base pair** — `base_revision_id` + `base_publication_id` — **not** an integer `expected_version`. |
| Receipt identity | `MutationReceipt {receipt_id, command_kind, project_seq[], event_ids[]}`; store writes `parent_composition_revisions` + `parent_composition_heads` + `timeline_commit_history`. |
| Concurrency + replay precedence | **Durable idempotency lookup precedes any CAS/head comparison**, inside an in-process advisory lock on the request identity; a recorded result is returned without re-execution. |
| Refusal representation | A typed refusal carrying `status ∈ {conflict, refused, invalid}` with `base`, `current`, `conflicts[]`, `code`, `hint`, `suggested_command`; `CommitRejected`/`StaleHead`; the App classifies on `status`/`reason`/HTTP only. |
| Event derivation / cursor scope | Derived after the closure passes (`Recorder`/`DomainEvent`), across **three** streams (`events`, `timeline_events`, `shot_text_binding_events`) with **no** single subscription contract. |

**Reconciliation against Plan 106 `fi-2.md`** (the reviewer's cited lines):
- base revision/publication pair — [`fi-2.md:103`](../../106-creative-foundation-investigation/evidence/fi-2.md) (§3.4, "an explicit base pair … rather than an integer version"), `fi-2.md:162` (§5 item 3: integer `expected_version` "should stay a **document-tier** mechanism"), `fi-2.md:45` (§2 timeline row).
- idempotency lookup **before** head comparison — `fi-2.md:91` (§3.3 execution/replay: "durable idempotency lookup **before** any CAS comparison"), `fi-2.md:112` (§3.5 exact replay).
- multiple event streams — `fi-2.md:41` (§2 durable-event row: "three separate streams"), `fi-2.md:223` (§8.4 "No public document-change event cursor … Three event streams exist").
- generic document updates with **no** event append or history — `fi-2.md:127-129` (§4.1 versioning / history / `doc.patch` cannot address a project document).

**Identical retry after head advance.** Same `Idempotency-Key`, same bytes, head moved: the durable idempotency lookup fires **first** and returns the **recorded** result unchanged — no second commit, no rebase of the stored outcome (`fi-2.md:91`, `:112`). This is the only tier where a durable replay lookup exists.

**Changed request under the same key.** Same `Idempotency-Key`, different payload: refused by the request-hash guard (`fi-2.md:91`) — a replay must be byte-identical; a changed request is not a replay. **`proposed (not present at the pin)`:** a refusal class named `changed_request_under_key`, distinct from `stale_head`, is not a recorded refusal code at the pin.

**Observations that do not exist today** (must not be read as shipped): a document-change event cursor or subscription; a revision table for the generic project document; an `event_ids`/`primary_stream_id` on a document update; a single cross-stream subscription contract; a durable idempotency lookup on the document tier. **`proposed (not present at the pin)`:** a unified observation envelope spanning documents and timelines is a target shape, not an observed one.

**Resolves:** RS1.4

### RS1.5 Schema identities and compatibility coverage

The gap is coverage, not contradiction. This subsection copies the identities and digests the evidence already records and adds only the missing mappings. **Digest values are reproduced from the named record and were not re-computed here → `unverified at this host`; oracle:** `astrid-runtime@889a4159` `contract/artifacts.json --check` and `astrid-agent@895d7695` `runtime.lock.json`.

**Exact schema identities (recorded):**

| Surface | Schema identity at the pin | Version marker | Recorded digest | Source |
| --- | --- | --- | --- | --- |
| Handshake | `contract/schemas/handshake.json` / `handshake-response.json` | `protocol: "workspace.v1"` (const) | *not recorded* → `to be captured at the pin — missing fixture` | NF-3 §1 |
| Request envelope | `contract/schemas/envelope.json` | fields `idempotency_key`, `expected_version` | *not recorded* | NF-1 §3.1 |
| Edit command | `contract/schemas/edit-command.json` = `astrid/core/timeline/schema/edit-command.schema.json` (byte-identical) | `EditCommand.schema_version == 1` | `sha256:66b2990f50c6e6b4adf6ba7d80971b5076f1f557515cdd0f77e394cdaaaa74b7` (full; FI-2 §1) | NF-1 §7, NF-3 §1 |
| Commit ABI | `contract/schemas/timeline-commit.json` ("Timeline commit ABI 1") | `$defs.CommitRequest`, `HeadPin{revision_id,publication_id}` | *not recorded* | NF-3 §1 |
| Durable document | `contract/schemas/document.json` | `schema_version == 1`, opaque `version ≥ 1` | *not recorded* | NF-1 §5, NF-3 §1 |
| Observation event | `contract/schemas/event.json` | — | *not recorded* | NF-1 §4, NF-3 §1 |
| Task/worker | `contract/schemas/task.json` | `version`, `idempotency_key`, `lease_fence`, `lease_expires_at`, `runtime_epoch` | *not recorded* | NF-1 §5, NF-3 §1 |
| Timeline config | `contract/schemas/timeline-config.schema.json` ← package `@banodoco/timeline-schema@0.0.2` (`source_commit 242f9c43…`) | provenance pin | `sha256:599f6fc2…` (**truncated in the record**) | NF-1 §1, NF-3 §0/§1 |
| Loader contract digest | `runtime_protocol/contract_metadata.py` `SCHEMA_DIGEST` | equal to `_REVIEWED_CONTRACT` (`timeline_commit_validation.py:31`) | `sha256:8680169…` (**truncated**) | NF-3 §3.1; FI-2 §3.4 |
| Commit-conflict fixture | `conformance/responses/commit_conflict_409.json` | — | `sha256:e06c5818…` (**truncated**) | NF-3 §0 |

Three rows carry only a **truncated** digest (`599f6fc2…`, `8680169…`, `e06c5818…`): the full 64-hex values are `to be captured at the pin — missing fixture`. The cross-evidence md5 re-check in FI-10 §1.2 (`contract/artifacts.json` `ad7cf23b…`, `timeline_commit_types.py` `da95968f…`) uses a *different* hash function and does **not** satisfy the `sha256:` identity requirement.

**Operation → negotiated versions and outcome:**

| Operation | Protocol negotiation | Schema version | Outcome today |
| --- | --- | --- | --- |
| Health | none | — | allowed before handshake |
| Handshake | `workspace.v1` const | — | must succeed before any non-health op |
| Generic document create/update | post-handshake | `document.json` `schema_version == 1` | integer `expected_version` compare; no idempotency-first lookup |
| Timeline commit | post-handshake | `edit-command.json` `schema_version == 1`; `timeline-commit.json` ABI 1 | base pair + idempotency-first replay |
| Preview | post-handshake | same | distinct status, **null receipt**; legal only for `dry_run` |
| Unknown op | post-handshake | envelope only | passes the envelope; requires an installed registered schema/handler (`edit-command.json:965`), else refused at write admission (NF-1 §6) |
| Unsupported version | post-handshake | — | refused at the seam (`unsupported_version` / `unsupported_operation_version`); never coerced |

**Representative canonical byte→digest vectors** (over canonical JSON — sorted keys, compact separators, UTF-8, per NF-3 §1.1):

| # | Artifact | Canonical bytes | Expected digest | Status |
| --- | --- | --- | --- | --- |
| V-1 | `contract/schemas/edit-command.json` | `to be captured at the pin — missing fixture` | `sha256:66b2990f…74b7` (recorded, FI-2 §1) | vector **missing** |
| V-2 | `contract/schemas/timeline-config.schema.json` | `to be captured at the pin — missing fixture` | `sha256:599f6fc2…` (recorded, truncated) | vector **missing** |
| V-3 | `conformance/responses/commit_conflict_409.json` | `to be captured at the pin — missing fixture` | `sha256:e06c5818…` (recorded, truncated) | vector **missing** |

No record in this lane states the canonical **bytes** behind any digest, and no cross-language number or string-escaping rule is specified beyond "sorted keys, compact separators, UTF-8" — which, as the reviewer notes, does not by itself fix rounding or escaping behaviour. Both are `to be captured at the pin — missing fixture`.

**Incompatible client/worker/provider combinations:**

| Client / worker | Runtime / provider | Result |
| --- | --- | --- |
| `workspace.v1` client | `workspace.v1` runtime | negotiated |
| pre-`workspace.v1` client | any runtime | refused at handshake |
| provider interface ≠ 1 | `INTERFACE_VERSION = 1` loader | `ValidationError` (refused, no fallback) |
| provider `contract_digest` ≠ `SCHEMA_DIGEST` | loader | `ValidationError` |
| neutral runtime (no provider) | non-replay commit | `503 TimelineCommitUnavailable`, `reason: runtime_unavailable` |
| historical `rebased` receipt | v2 reader | **accepted** — replays unchanged (`_verify_accepted` recognises both `rebased` and `merged`) |

**Unknown-operation handling:** the envelope is admitted as opaque finite JSON; the operation requires an **installed registered schema/handler** — `edit-command.json:965`: *"Unknown operations pass the envelope only and require installed registered schemas/handlers"* — otherwise refused at write admission. Six registry ops (`media.admit`, `timeline.duplicate`, `timeline.restructure`, `occurrence.fork`, `occurrence.place-shared`, `clip.duplicate-media`) sit outside the 30-op published union today (FI-2 §2; FI-10 L-24).

**Three distinct failures** (the previous matrix conflated them):

| Failure | Site | Observable |
| --- | --- | --- |
| **Handshake negotiation failure** | `handshake.json` / `workspace.v1` | client refused before any non-health op |
| **Loader contract-digest mismatch** | `validate_timeline_commit_provider` (`contract_digest == SCHEMA_DIGEST`) | `ValidationError` at provider load |
| **Vendoring mismatch** | `astrid-agent@895d7695` `runtime.lock.json` vs runtime `contract/` bytes | byte/`sha256` disagreement between the vendored copy and the source |

**Unresolved compatibility-floor choice → `D1`** (owner call; NF-1 §10 / NF-3 §6): which historical protocol/schema versions remain supported. The recommendation stands — current supported release + next candidate, no historical versions by default — and is **not decided here**.

**Resolves:** RS1.5

### RS1.7 Worked single-use edit across the batch seam

`NF-1` §7 and `NF-3` §4 repeated the four nouns without a request/result. One concrete worked example follows, in the §7 style — **illustrative, no product change, no shim, single writer**. The command is `clip.trim` (the traced exemplar, FI-2 §§3.1–3.3); every shape is grounded in the cited pin and is `unverified at this host` (oracle: `astrid-runtime@889a4159`).

```
Before:  occurrence parent/clip:9f21…   source = <cas sha256:…>
         head = (revision_id: rev:<r0>, publication_id: pub:<p0>)

Input (batched immutable input; one batch = one commit):
  op:                  "clip.trim"                          # domain-owned op id
  resource:            { kind: "occurrence", id: "parent/clip:9f21…" }   # stable placement identity
  base_revision_id:    "rev:<r0>"                           # approved basis
  base_publication_id: "pub:<p0>"                           # approved basis
  args: { in_s:  "12.500000",    # exact source time, six-decimal seconds (unit: s)
          out_s: "18.250000" }   # frame maths stays rational (Fraction); these are the wire form
  dependencies:        [ occurrence:9f21… @ rev:<r0> ]      # dependency basis
  idempotency_key:     "<opaque key>"
  actor_scope:         <scoped grant>

Result (pure; one canonical result, no side write):
  status:              "merged"                             # base landing; historical spelling "rebased" still replays
  current:             { revision_id: rev:<r1>, publication_id: pub:<p1> }
  affected_ids:        [ "occurrence:9f21…", "shot:<sid>" ]  # deterministic; caller never rebuilds
  receipt:             { receipt_id: <id>, command_kind: "clip.trim",
                         project_seq: [ … ], event_ids: [ … ] }

Stale-basis refusal (same input, head advanced to rev:<r2>/pub:<p2>):
  → refusal { status: "conflict", reason: "stale_head",
              base:    { revision_id: rev:<r0>, publication_id: pub:<p0> },
              current: { revision_id: rev:<r2>, publication_id: pub:<p2> },
              conflicts: [ … ], code: …, hint: …, suggested_command: … }
    no write; caller re-reads (NF-1 §6)
```

**Who captures, who computes, who validates and publishes:**

| Stage | Owner | Content |
| --- | --- | --- |
| **Captured by Runtime** | Runtime (core) | route/body identity agreement, the single `Idempotency-Key`, publisher identity; the durable idempotency row; the accepted closure, receipt and event history. |
| **Computed by the semantic provider** | Domain (Agent) | the pure result — `in_s`/`out_s` resolved against the registry source duration, `affected_ids`, `status`, dependency re-check and the reader-dependent admission decision. |
| **Exclusively Runtime's** | Runtime (sole writer) | precondition/concurrency check, transactional publication, CAS writes, receipt minting, event append, refusal rendering. No engine — native, WASM or TypeScript — writes canonical storage or mints authority. |

The batch is **immutable input → pure result**; the provider holds no store and writes nothing. Runtime stays the **one writer**; preview is a distinct status with a **null receipt**, never a commit. **No Python `TimelineConfig ↔ open-format` shim** is introduced ([R19 Ruling — no-split-write-path](../../../releases/19.md#rulings)).

**Resolves:** RS1.7

### RS1.9 Plan 106 finding-to-contract disposition

`NF-1` §10 promised asynchronous incorporation but listed future lanes; the FI-2…FI-10 evidence already sits on this head. Dated disposition (21 Dec 2026) — every FI line cite is `unverified at this host` (oracle: the pinned `banodoco/astrid-dev` records tree; the Plan 106 evidence is read here as records, not product source):

| Item | FI source (file:line) | Disposition | Contract section |
| --- | --- | --- | --- |
| One-sided edit-schema enforcement (two byte-identical `edit-command` copies, Agent side unpinned) | [`fi-2.md:23`](../../106-creative-foundation-investigation/evidence/fi-2.md) (§1); [`fi-10.md` F-5 / L-23](../../106-creative-foundation-investigation/evidence/fi-10.md) | **contradicted** — the one-owner reading ("the Runtime keeps no copy") is false at the pin; only the Runtime `artifacts.json --check` lane enforces | §7; RS1.5 |
| Six registry ops absent from the published union (`media.admit`, `timeline.duplicate`, `timeline.restructure`, `occurrence.fork`, `occurrence.place-shared`, `clip.duplicate-media`) | `fi-2.md:58` (§2); `fi-10.md` L-24 | **incorporated** — unknown-op handling named | RS1.5; §6 |
| Lagging Agent lock (`source_commit: 759fa41e…`, two commits behind the tuple) | `fi-10.md` §2 (agent vendored-contract row); FI-8 §3.1–§3.2; F-12 | **deferred to owner** — manifest/lock identity, Plans 146/62/101 | §1; RS1.5 |
| Missing neutral commit witness (second-client fixture does not exercise trim/commit) | `fi-2.md:225` (§8.6); `fi-10.md` F-17 | **deferred to `NF-2`** — close the commit-path corpus, do not assume it | §9; §12 |
| Absent generic-document history / event path (no revision table, no event append, `doc.patch` cannot address a document) | `fi-2.md:128` (§4.1), `fi-2.md:223` (§8.4); `fi-10.md` F-19 | **incorporated as a gap; deferred to `NF-3`/`NF-6`** | §4; RS1.4 |
| Declared extension permissions vs enforced Runtime grants (`disclosure_only`, no sandbox; grant ledger unwired) | `fi-10.md` §2 (trust row), F-10, F-11; FI-6 §2.4/§3.2/§4.4 | **incorporated as the honest statement**; enforcement **deferred to Plans 15/123** | §3.4; §6 |

**Two framing statements the reviewer required:**

- **Matching bytes is not an enforced bidirectional pin check.** The runtime↔agent seam is pinned by `sha256` in `runtime.lock.json`, and the loader refuses a provider whose `contract_digest ≠ SCHEMA_DIGEST` — but that is a **one-directional** check at *load* (Runtime validating the provider). Nothing enforces that the Runtime's own `contract/` bytes equal the Agent's vendored copy in **both** directions, and the recorded lock `source_commit` (`759fa41e…`) is already behind the candidate tuple. The Agent-side pin is **not** real today (FI-2 §1/§6; FI-10 L-23).
- **Unreviewed status retained.** The Plan 106 FI-10 pack is a **decision brief**, not an accepted decision: RS1 states "FI-10's presence is not evidence of accepted independent review." Its D-1…D-10 items remain **`unreviewed`**, and `D1`–`D4` remain open owner calls (§10). Recording a disposition here accepts no decision pack.

**Resolves:** RS1.9
