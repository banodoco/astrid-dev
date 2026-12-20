# NF-3 — Design worker, lifecycle and timeline boundaries

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Architecture proposal](../architecture.md) · [NF-1 contract draft](nf-1.md) · [NF-2 (PR #5195)](https://github.com/banodoco/astrid-dev/pull/5195) · [Lane brief](../../../releases/19/briefs/timeline-integration.md)

**Row:** `100 NF-3` (route `X`, depends on `NF-1`). **Deliverable:** freeze the `NF-1` §5–§7 material as **versioned schemas + an ownership table + a native-handle ABI + the batched edit seam + a backward-compatibility matrix**, so `RS1` and `102 TE-1` reference one written boundary instead of prose.

**Authority (read-only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only, `$0`. This record *describes* the R19 seam; it **changes no product code, schema, test, fixture or assertion**. R19 ships no implementation (no Rust+WASM core, no second writer, no migration); the atomic cutover (`130 AOT-6` + `102 TE-2+`) is Release 20 ([R19 Ruling — Move A](../../../releases/19.md#rulings)).

## 0. Pin (the tuple this design cites)

Verified by direct read-only checkout on 20 Dec 2026 (not a working tree of record):

| Repository | Ref | Commit |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `main` | `c93bb92838e04be94da0be3c421b3f5842291d69` |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` |

The runtime↔agent seam is pinned **by digest**: `astrid-agent@895d7695` `runtime.lock.json` maps runtime contract sources into the agent tree by `sha256` (e.g. `astrid/core/timeline/schema/timeline-config.schema.json ← contract/schemas/timeline-config.schema.json @ sha256:599f6fc2…`, `conformance/responses/commit_conflict_409.json @ sha256:e06c5818…`). A runtime whose `contract/` bytes hash differently from the agent lock is a **detectable mismatch**; every lane crossing this seam checks the lock first.

## 1. Versioned schemas (what R19 freezes)

The protocol already exists in `astrid-runtime@889a4159` under `contract/`; NF-3 names its **versions and their negotiation** rather than inventing syntax. The R19 freeze is the *shape and version identity*, not an implementation.

| Surface | Schema (runtime `contract/schemas/`) | Version marker | Role |
| --- | --- | --- | --- |
| Handshake | `handshake.json` / `handshake-response.json` | `protocol: "workspace.v1"` (const) | Required before any non-health op; scopes are requested here. |
| Request envelope | `envelope.json` | — (fields `idempotency_key`, `expected_version`) | Per-request idempotency + optimistic-concurrency precondition. |
| Edit command | `edit-command.json` | `EditCommand.schema_version == 1` | **M0 canonical command schema** — *"Agent semantic source; Runtime byte-identical pinned projection."* |
| Commit ABI | `timeline-commit.json` ("Timeline commit ABI 1") | `$defs.CommitRequest`, `HeadPin{revision_id,publication_id}` | The slim provider ABI the runtime door validates. |
| Durable document | `document.json` | `schema_version == 1`, opaque `version ≥ 1` | Canonical persisted resource state + revision token. |
| Observation event | `event.json` | — | Durable event: `event_id, sequence, cursor, event_type, aggregate_type, aggregate_id, payload, occurred_at`. |
| Task/worker | `task.json` | `version`, `idempotency_key`, `lease_fence`, `lease_expires_at`, `runtime_epoch`, `waiting_reason`, `stuck`, `result` | Lease/fence lifecycle for a bounded worker. |
| Timeline config | `timeline-config.schema.json` | provenance pins package `@banodoco/timeline-schema@0.0.2` (`source_commit 242f9c43…`, `sha256:599f6fc2…`) | Runtime **materializes** this package's schema; there is **no second hand-maintained config definition**. |

### 1.1 Version-negotiation rule (frozen)

- The protocol version lives in the **handshake**, not in ad-hoc tuning: a client that cannot complete `workspace.v1` is refused at the seam.
- `schema_version` is **explicit per command/document** (`EditCommand.schema_version == 1`, document `schema_version == 1`). An unsupported version is a **refusal** (`unsupported_version` / `unsupported_operation_version` in `astrid/sdk/timeline/_commit_errors.py`), **never silently substituted or coerced** — matching the run contract's "resolve unavailability explicitly, never silently substitute" rule.
- **Finite JSON only.** Transport rejects duplicate keys and non-finite numeric tokens *before* schema validation (`edit-command.json` `$defs.JSON`). This is the pre-validation gate, not a schema rule.
- **Canonical identity.** Content identity is `sha256:<64-hex>` (`Digest`); content-addressed storage is `cas/sha256/<first-two>/<remaining>`; request hashing is over canonical JSON (sorted keys, compact separators, UTF-8).

## 2. Ownership table (core-owned vs domain-owned)

One writer; no untrusted engine writes canonical storage or mints authority. This is the table `NF-6` falsifies against a bounded non-video witness.

| Concern | Owner | Evidence / seam |
| --- | --- | --- |
| Stable resource identity, domain/type, schema version | **Core** | `contract/schemas/*`; `envelope.json` carries identity + revision |
| Authoritative revision, optimistic concurrency | **Core** | opaque `version`; `expected_version` precondition (mismatch = refusal) |
| Idempotency / retry exclusion | **Core** | `envelope.idempotency_key`; `runtime_protocol/idempotency.py`; per-scope exclusion in the commit store |
| Permissions / scoped grants | **Core** | `handshake.json` requested scopes; `runtime_protocol/auth.py`; denial **fails closed** |
| Transactional publication, CAS, event history | **Core** | `runtime_protocol/timeline_commit_store.py`, `…_execution.py`, `cas.py` |
| Task lease / fence / recovery | **Core** | `task.json`; `runtime_protocol/stuck_task.py`, `cancellation.py`, `lifecycle.py` |
| **Durable acceptance & retry exclusion** of a timeline commit | **Runtime (core)** | `runtime_protocol/timeline_commit_port.py`: *"Semantic execution belongs to Agent; durable acceptance and retry exclusion belong to the commit store and coordinator. No renderer participates here."* |
| **Semantic execution** of timeline edits (validate, rebase, inverse) | **Domain (Agent)** | `astrid-agent@895d7695` `astrid/sdk/timeline/commit.py` (`RuntimeCommitService.provider_id = "astrid-v1"`) |
| Reader-dependent **write admission** (reject an unrepresentable result) | **Domain (Agent)** | `commit.py` `reader_problem` L1065, `_check_readers` L1090, call site L1556 |
| Data representation, validation, edit/undo/conflict rules, renderer inputs | **Domain** | `edit-command.json` `$defs` (clip/track/shot/placement commands) |
| What a brush stroke, ripple trim or 3D transform **means** | **Domain** | The core does **not** know; no timeline semantics leak into the envelope |

**Rule (frozen):** a domain may expose native/WASM/local bindings for **preview/calculation only**; final edits still go through the **one** authoritative commit path. R19 keeps the **current writer** (Python `commit.py` semantics). No Python `TimelineConfig ↔ open-format` shim, no second store, no TypeScript executor.

## 3. Native-handle ABI (worker/lifecycle boundary)

The seam that lets the neutral Runtime host a trusted semantic provider without depending on Agent, and that hands a bounded worker a **handle — never a path**.

### 3.1 Provider ABI (versioned, digest-checked)

`runtime_protocol/timeline_commit_provider.py` fixes the startup ABI:

```
PROVIDER_ID       = "astrid-v1"
INTERFACE_VERSION = 1
PROVIDER_FACTORY  = "astrid.sdk.timeline.commit.create_runtime_commit_service"
```

`validate_timeline_commit_provider()` refuses unless, **exactly**: `provider_id == "astrid-v1"`, `interface_version == 1`, `contract_digest == SCHEMA_DIGEST`, and `commit` is a **synchronous, two-argument** callable. `SCHEMA_DIGEST` is generated (`runtime_protocol/contract_metadata.py`, `sha256:8680169…`), and `PROTOCOL = "workspace.v1"`. Import of the provider is **deferred until a daemon opts into the trusted `astrid` profile** — the neutral runtime has no Agent dependency.

**Frozen ABI rules:**
1. Provider identity + interface version + contract digest are **all** mandatory; a mismatch is a `ValidationError`, never a fallback.
2. The commit call is **synchronous and positional-only-shaped** (two required params); an async or arity-mismatched provider is refused.
3. The runtime resolves the provider through a **loading seam**, never by importing Agent at module scope.

### 3.2 OS handle transfer (minimal, reviewed, per-platform)

The lifecycle/worker boundary transfers a **capability handle**, not a re-openable path:

- **POSIX / Linux:** descriptor-relative operations (`dirfd.py`): the validated parent directory fd is the authority; paths are for receipts only and are never re-opened for a material write. A worker token is **observation-only** (`linux_process_binding.py`): `pid, uid, /proc start ticks, PID-namespace inode`; custody holds a **pidfd** through verification and signalling and never re-opens a PID from token words. Exec does not change pid/start-ticks (`ROTATES_ON_EXEC = False`).
- **macOS:** `darwin_process_binding.py` (kernel audit token) — the platform-neutral token the Linux provider emulates.
- **Windows:** `windows_handoff.py`, `windows_worker_bootstrap.py`, `windows_security.py` — a CRT "fd" owns a native Win32 handle; `NtCreateFile` opens children relative to the handle, checked for reparse points, final-path containment and native file identity (volume serial + 64-bit file index).
- **nft C helper:** `runtime_protocol/custody_admit.c` is the single native admission shim; `custody_witness.py` / `native_owner_peer.py` gate trust.

### 3.3 Worker lifecycle (frozen invariants)

| Invariant | Source |
| --- | --- |
| A worker holds a **lease with a fence**; a stale fence or superseded `runtime_epoch` is a **refusal/reconciliation**, never a licence to proceed | `task.json`, `runtime_protocol/stuck_task.py` |
| **No direct database access** by a worker or client; no legacy task-table fallback | `timeline_commit_port.py`; `document.json` (`additionalProperties` discipline) |
| Admission is **fail-closed** on missing/stale/out-of-scope grants | `auth.py`; `handshake.json` requested scopes |
| Preview is a **distinct status with a null receipt** — never mistakable for a commit | `commit-v2.md`; `NF-1` §3.3 |
| Replay of a committed `idempotency_key` returns the **original receipt**, no second effect | `envelope.json`; per-scope exclusion in the commit store |

## 4. The batched edit seam (Plan 102 `TE-1` boundary)

Plan 130 owns representation and read/render adapters; Plan 102 owns **edit dispatch and preview**. NF-3 freezes the seam between them:

- **Batched immutable input → pure result.** The provider takes a **batch** of typed commands against bounded immutable state and returns **one canonical result** (`edit-command.json` `$defs.CommandBatch`: `minItems: 1`, array of `EditCommand`). It is not chatty per-leaf IPC and not a second database writer.
- **`CommandBatch` composition rule (frozen):** a `timeline.restore` command must be the **sole** command in the batch (`maxItems: 1`); nested restore is also forbidden by provider semantic validation. The closure is immutable (`CommitContext → Manifest → CanonicalDocument`); restore requires **both current head pins** (`HeadPin{revision_id, publication_id}`).
- **Proof-bearing command metadata.** `BatchMetadata` carries `source{via∈{cli,python,app,script,sheet}, detail}`, `label`, `rationale`, `group_id`; `MergeMode ∈ {fields, atomic}`. `CommitRead` records `field`/`collection` reads with a `TokenPath`, so the batch is **auditable** (what it read, what it wrote, what it expected). `Commit-v2.md` fixes `merged` as the v2 success spelling (historical `rebased` replays unchanged).
- **Single-use edit example (illustrative, no product change).** The Plan 136 single-use edit shows exactly what crosses the batch interface: **placement ID, exact source time, approved basis, and affected IDs** — carried as immutable inputs, returned as a pure result. This is a worked example, **not a dependency**; no wait for product changes.
- **Runtime remains the sole commit authority.** Agent computes semantics (`commit.py`); Runtime accepts durably (`timeline_commit_port.py` / `…_store.py` / `…_execution.py`). `NF-1` §7 is the provider-layer statement of this seam; §4 here is the batch-shape statement.

## 5. Backward-compatibility matrix (R19 freeze)

The frozen rule is **add-only at the seam, refuse-don't-coerce at the version boundary**.

| Case | R19 behaviour (frozen) | Evidence |
| --- | --- | --- |
| Existing project on the current reader/writer | **Unchanged.** R19 does not migrate the writer; the Python `commit.py` path stays authoritative. | R19 Ruling — Move A |
| New v2 acceptance / preview | Success spelling is `merged`; `rebased_onto` is the existing head-pin field | `contract/commit-v2.md` |
| Historical accepted receipt spelling `rebased` | **Replays unchanged**: same result, request hash, event chain, records digest, `rebased_onto`; `_verify_accepted()` recognises **both** `rebased` (historical) and `merged` (new) for a non-base landing; `accepted` still requires the base landing | `contract/commit-v2.md` |
| Unsupported protocol/schema version | **Refused at the seam** (`unsupported_version` / `unsupported_operation_version`); never silently ignored or substituted | `_commit_errors.py`; `NF-1` §6 |
| A reader/renderer cannot represent the result | Refused at **write admission** (`unreadable_result`), *unless* the baseline was already unreadable (the gate never makes it worse) | `commit.py` `_check_readers` L1090, call site L1556 |
| Client/runtime **contract digest** mismatch | Loader refuses (`ValidationError`); every crossing checks `runtime.lock.json` first | `timeline_commit_provider.py`; `runtime.lock.json` |
| Coexistence during R19 | Only **one** mutation path is authoritative (Agent `commit.py`); the additive surface is schemas/fixtures, **not** a second executor | R19 Ruling — no-split-write-path |
| Removal of competing paths (`timeline-mutation-engine.ts`, `element-adapter.ts` dispatch, Python `commit.py` mutation semantics) | **Release 20**, only after differential equivalence against the frozen `102 TE-1` fixtures | R19 Ruling — Move A |

## 6. Open owner calls carried forward (recorded, not decided)

Same set as `NF-1` §10, unresolved by NF-3: **D1** cross-repo boundaries/compat floor; **D2** worker/timeline ABI (versioned typed command/receipt contracts + minimal reviewed OS handle transfer; **reject direct DB access** — NF-3 §3 implements the design intent); **D3** ownership/reuse disposition for Plans 38/50/83; **D4** the one minimal non-video witness (§2, `NF-6`).

## 7. Proof limits — what this record is not

- **Source-freeze only.** No product test, benchmark, probe, GPU, paid provider, tracked-product edit, assertion/fixture change or migration was run. Facts are read from the pinned checkouts above.
- **Not a run pin or release assignment.** Product repositories stay read-only; R19 freezes the seam.
- **No implementation claim.** The Rust+WASM core, native handle ABI code and the atomic cutover are Release 20; the design intent here does not authorise code.
- **No inference** of platform/GPU/migration support from a file's presence.

## 8. Handoff

- **To `RS1` (S):** critique the ownership split (§2), the provider ABI/version negotiation (§1.1, §3.1) and the batched seam (§4) before downstream implementation.
- **To `102 TE-1`:** §4 is the batch interface `TE-1` exercises; §5 rows 6–7 are the refusals its frozen reader-dependent rejection fixtures must reproduce cross-engine.
- **To Plan 130:** §4's batch shape is what the staged conversion/read/render candidates produce and consume; no dependence on `AOT-4/5` beyond the existing boundary.
- **To the orchestrator:** `NF-3` completeness is the versioned schema list (§1), the version-negotiation rule (§1.1), the ownership table (§2), the native-handle/provider ABI (§3), the batched edit seam (§4) and the backward-compatibility matrix (§5).
