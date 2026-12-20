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
| `expected_version` | no | integer `≥ 1` | Optimistic-concurrency precondition, compared against the resource's opaque `version`. A mismatch is a refusal, not a silent overwrite. |

`contract/README.md` states the rule directly: *"Every state-changing request carries an idempotency key and mutating resources expose an opaque `version` for optimistic concurrency."* A client must complete the **handshake** (`contract/schemas/handshake.json` / `handshake-response.json`) before any non-health operation.

### 3.2 Operation shape (draft)

```
Operation {
  op:            canonical operation id (domain-owned; e.g. timeline.commit)
  resource:      { kind: <domain type>, id: <stable identity> }   # §8
  expected_version: <opaque revision>          # §5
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

1. **One ordered history per aggregate.** `sequence` is the total order; `cursor` is opaque and resumable. Cursors belong to their collection/identity/filter set — changing any of them raises an error rather than silently reinterpreting the cursor (the runtime's object-cursor rule, `contract/README.md`).
2. **The editor and the agent observe the same outcome.** A commit and its refusal reach both through the same event/readback surface; there is **no second observation path** a client can subscribe to that disagrees.
3. **Settlement, output provenance, receipts and event history are Runtime-owned** and are the canonical readback surface (`contract/README.md`, "Astrid binding"). Product clients **must not bypass this boundary** with a direct database client or a legacy task-table fallback.
4. **Transport does not equal authority.** An event is an observation; it grants nothing. The presence of an event is not authorization to act on it.

## 5. Revision, idempotency, and canonical serialization

**Opaque revision.** Every mutating resource exposes an opaque `version` (`document.json`: `version ≥ 1`; `task.json`: `version`). Clients treat it as an opaque token, never a counter they compute. Comparison against `expected_version` (§3.1) is the optimistic-concurrency check; a mismatch is a **refusal**, never a silent rebase or overwrite.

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
