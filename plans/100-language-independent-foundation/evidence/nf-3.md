# NF-3 — Design worker, lifecycle and timeline boundaries

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Architecture proposal](../architecture.md) · [NF-1 contract draft](nf-1.md) · [NF-2 contract draft (PR #5249, merged)](https://github.com/banodoco/astrid-dev/pull/5249) · [Lane brief](../../../releases/19/briefs/timeline-integration.md)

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
| Stable resource identity, domain/type, schema version | **Core** | `contract/schemas/document.json` (`schema_version == 1`, opaque `version ≥ 1`) and the timeline commit ABI (`timeline-commit.json` `HeadPin{revision_id, publication_id}`). `envelope.json` carries **neither** identity nor revision — its only fields are `idempotency_key` and optional `expected_version` |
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
- **To `102 TE-1`:** §4 is the batch interface `TE-1` exercises; §5 **row 5** (a reader/renderer cannot represent the result, refused at write admission) is the refusal its frozen reader-dependent rejection fixtures must reproduce cross-engine. Rows 6–7 cover contract-digest mismatch and R19 coexistence, not reader rejection.
- **To Plan 130:** §4's batch shape is what the staged conversion/read/render candidates produce and consume; no dependence on `AOT-4/5` beyond the existing boundary.
- **To the orchestrator:** `NF-3` completeness is the versioned schema list (§1), the version-negotiation rule (§1.1), the ownership table (§2), the native-handle/provider ABI (§3), the batched edit seam (§4) and the backward-compatibility matrix (§5).

## RS1 round-1 repair (orchestrator, 21 Dec 2026)

Resolves the RS1 round-1 HOLD for `NF-3` (reviewer `plan-100-reviewer`, verdict [banodoco/astrid-dev#5256](https://github.com/banodoco/astrid-dev/issues/5256#issuecomment-7896661713)). No product repository is checked out on this host, so every product path, symbol and line below **restates the record at the §0 pin** or is marked **unverified at this host** with its oracle named. No product fact is asserted as verified here. The in-place corrections for RS1.4 and RS1.11 are at §2, §8 and the navigation line.

### RS1.4 (nf-3) Shared revision and observation attribution

Fixed in place at §2 (row *"Stable resource identity, domain/type, schema version"*): identity and revision are **not** carried by `envelope.json`, whose only fields are `idempotency_key` and optional `expected_version`. They live in `document.json` (`schema_version == 1`, opaque `version ≥ 1`) and the timeline commit ABI (`timeline-commit.json`, `HeadPin{revision_id, publication_id}`).

Document updates and timeline commits are distinct wire surfaces at the pin:

| Surface | Routing identity | Version / base | Receipt identity | Concurrency & replay precedence |
| --- | --- | --- | --- | --- |
| Generic **document** update | `document.json` + resource triple `{project_id, kind, id}` | `schema_version == 1`; opaque `version ≥ 1`; `expected_version` precondition | `MutationReceipt` | idempotency by `idempotency_key`; `expected_version` mismatch is a refusal |
| **Timeline commit** | `timeline-commit.json` `$defs.CommitRequest` + `HeadPin{revision_id, publication_id}` | base revision/publication pair | `MutationReceipt` + `event.json` | **idempotency lookup precedes head comparison**; an identical retry resolves to the recorded result |

**Proposed, not observed.** Folding both into one interoperable wire contract — routing identity, event derivation, cursor scope, and the generic-document history/event path that does **not** exist today (FI-10 F-19) — is **not asserted here**; it is open owner call **D1**. Every "one protocol" statement stays prospective until D1 is decided.

**Resolves:** RS1.4 (nf-3 part — the §2 attribution error; the NF-1 wire-mapping half stays in `nf-1.md`).

### RS1.5 (nf-3) Schema identities and operation→version map

Schema identities with the digests already recorded in §0/§1 (copied verbatim; a trailing `…` is as written in this record, not elided here):

| Surface | Exact schema id | Recorded digest | Negotiated version | Unknown-op behaviour |
| --- | --- | --- | --- | --- |
| Handshake | `contract/schemas/handshake.json` / `handshake-response.json` | not recorded in §0/§1 — **unverified at this host** | `protocol: "workspace.v1"` (const); required before any non-health op | a client that cannot complete `workspace.v1` is **refused at the seam** |
| Request envelope | `contract/schemas/envelope.json` | not recorded in §0/§1 — **unverified at this host** | — (fields `idempotency_key`, optional `expected_version` only) | carrier, not an operation |
| Edit command | `contract/schemas/edit-command.json` | not recorded in §0/§1 — **unverified at this host** | `EditCommand.schema_version == 1` | unsupported op/version → refusal (`unsupported_version` / `unsupported_operation_version`) |
| Timeline commit ABI | `contract/schemas/timeline-commit.json` ("Timeline commit ABI 1") | conformance response `conformance/responses/commit_conflict_409.json @ sha256:e06c5818…` (§0) | `$defs.CommitRequest`, `HeadPin{revision_id, publication_id}` | conflict lands on the `commit_conflict_409` path (recorded digest) |
| Durable document | `contract/schemas/document.json` | not recorded in §0/§1 — **unverified at this host** | `schema_version == 1`; opaque `version ≥ 1` | unsupported `schema_version` → refusal |
| Observation event | `contract/schemas/event.json` | not recorded in §0/§1 — **unverified at this host** | — | — |
| Task/worker | `contract/schemas/task.json` | not recorded in §0/§1 — **unverified at this host** | `version`, `lease_fence`, `lease_expires_at`, `runtime_epoch`, `waiting_reason`, `stuck`, `result` | stale fence / expired lease / mismatched `runtime_epoch` → refusal or reconciliation (RS1.6) |
| Timeline config schema | `contract/schemas/timeline-config.schema.json` (package `@banodoco/timeline-schema@0.0.2`, `source_commit 242f9c43…`) | `sha256:599f6fc2…` (§0, §1) | package version is the only config definition; no second hand-maintained copy | — |
| Provider / loader | `runtime_protocol/timeline_commit_provider.py`, `runtime_protocol/contract_metadata.py` | `SCHEMA_DIGEST = sha256:8680169…` (§3.1) | `provider_id == "astrid-v1"`, `interface_version == 1` | loader refuses (`ValidationError`) unless id + interface version + contract digest **all** match |

**Three mismatch mechanisms the §5 matrix conflated — now separated:**

| Mechanism | Detected where | Refusal | Not to be read as |
| --- | --- | --- | --- |
| **Handshake / protocol negotiation** | client ↔ door (`handshake.json`) | client cannot complete `workspace.v1` → refused at the seam | a digest check |
| **Loader / provider** | server-side `validate_timeline_commit_provider()` | `provider_id` / `interface_version` / `contract_digest` mismatch → `ValidationError` | client version negotiation |
| **Vendoring / pin** | `runtime.lock.json` vs runtime `contract/` bytes | different `sha256` → detectable mismatch; every lane checks the lock first (§0) | a wire failure |

**Operation → version → outcome.** Every operation carries `EditCommand.schema_version == 1` or document `schema_version == 1`; an unsupported version is **refused, never coerced** (§1.1). **Unknown operations still pass the envelope** (opaque finite-JSON `args`) and are refused only at the op union / write admission (FI-10 L-24: "unknown ops still pass the envelope"). Representative canonical byte/digest vectors are **not** supplied by this record.

**Open compatibility floor — owner call D1.** The supported client/worker/provider combination set, canonical **number and escaping** behaviour across languages (§1.1 fixes only sorted keys, compact separators and UTF-8), and the historical-version floor are **unresolved** (D1, §6; NF-1 §10). Canonicalization oracle: `runtime_protocol/canonical_schema.py` at the §0 runtime pin — **unverified at this host**.

**Resolves:** RS1.5

### RS1.6 Native-handle ABI and worker lifecycle state machine

§3.2 is an **inventory**; this section states the **producer/consumer obligations** (handle ABI `interface_version == 1`, §3.1), the **lifecycle state machine**, and the **reacquisition prohibition**. Platform cells not evidenced at this host are marked **unverified at this host** with their oracle.

**(a) Versioned producer/consumer handle obligations.** Producer = custody/Runtime; consumer = the bounded worker; the handle ABI version is the §3.1 `INTERFACE_VERSION = 1`.

| Platform | Transfer mechanism | Native identity | Rights | Lifetime | Duplication / inheritance | Verification before import | Release | Fail-closed path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Linux / POSIX** | descriptor-relative `dirfd.py`; validated parent dir fd is the authority; worker token is observation-only (`linux_process_binding.py`); custody holds a **pidfd** | `pid, uid, /proc start ticks, PID-namespace inode`; `ROTATES_ON_EXEC = False` | handle-scoped; no ambient path authority | for the worker's bounded task | inherited only through the explicit fd; exec does not rotate pid/start-ticks | custody verifies the pidfd **before** import; paths are for receipts only | close fd at task end | missing/stale token → refuse; no path re-open |
| **macOS** | `darwin_process_binding.py` (kernel **audit token**) — the platform-neutral token the Linux provider emulates | audit token | **unverified at this host** | **unverified at this host** | **unverified at this host** | **unverified at this host** | **unverified at this host** | **unverified at this host** |
| **Windows** | `windows_handoff.py`, `windows_worker_bootstrap.py`, `windows_security.py`; a CRT "fd" owns a native Win32 handle | volume serial + 64-bit file index | **unverified at this host** | **unverified at this host** | **unverified at this host**; children opened via `NtCreateFile` relative to the handle | reparse-point, final-path-containment and native-identity checks before import | **unverified at this host** | containment / reparse failure → refuse |
| **nft C helper** | `runtime_protocol/custody_admit.c` — the single native admission shim; `custody_witness.py` / `native_owner_peer.py` gate trust | **unverified at this host** | **unverified at this host** | **unverified at this host** | **unverified at this host** | **unverified at this host** | **unverified at this host** | trust-gate refusal |

*Oracle for every macOS / Windows / nft cell marked unverified:* read `runtime_protocol/{darwin_process_binding,windows_handoff,windows_worker_bootstrap,windows_security,custody_admit.c}.py` at the §0 runtime pin plus the per-OS launch proofs (`tests/test_{linux_service_launch,darwin_service_l9}.py`), on the real platform. Neither platform was contacted here.

**(b) Worker lifecycle state machine** (`task.json` + `stuck_task.py`, `cancellation.py`, `lifecycle.py`; nf-1 §5):

| From | Transition | Observable outcome |
| --- | --- | --- |
| — | `claim` (presents `LocalWorkerProfile` + `idempotency_key`) | task record carries `lease_fence` + `runtime_epoch` |
| `claim` | `heartbeat` (renew before `lease_expires_at`) | `lease_expires_at` advances; lease stays valid |
| `heartbeat` | `cancellation` (`cancellation.py`) | terminal cancelled state + receipt; **no second effect** |
| `heartbeat` | `settlement` | receipt (v2/v3/v4) written; a replay of the same `idempotency_key` returns the **original receipt** |
| `heartbeat` | `expiry` (`lease_expires_at` passes) | lease invalid; a late write is **refused** (stale fence) |
| `heartbeat` / `claim` | `crash` (process dies) | `stuck_task.py` marks `stuck`; the dead owner is detected by fence / epoch |
| `crash` / `expiry` | `restart` (new `runtime_epoch`) | prior-epoch tasks superseded; a stale-fence write is **refused or reconciled**, never a licence to proceed |
| any non-terminal | `reconciliation` | re-claim under a **fresh fence**, or a recorded refusal; `idempotency_key` guarantees no duplicate effect |

**Exact reconciliation (the item §3.3 left as the bare word).** A superseded / stale / expired / crashed task is reconciled by **re-claiming under a fresh `lease_fence`**, never by re-opening the old lease: because a replay of a committed `idempotency_key` returns the original receipt (nf-1 §5), a re-claim either resolves to that receipt (already settled) or proceeds under the new fence (never settled). The **algorithm** itself — who re-queues, how `stuck` clears, remote-activation tombstones — is Runtime-internal and **unverified at this host**; oracle = `runtime_protocol/stuck_task.py`, `cancellation.py`, `lifecycle.py`, `remote_worker_activation.py` at the §0 runtime pin.

**(c) Frozen reacquisition prohibition.** A worker may **not** reacquire authority by **path or PID**: a descriptor/handle validated by custody is the **only** authority; token words (`pid, uid, start ticks, inode`; audit token; Win32 identity) are **observations**, never a re-open. A worker holding only token words must be **re-admitted by custody**, not self-serve. Paths are for receipts only and are never re-opened for a material write (§3.2).

**(d) Platforms lacking evidence.** macOS, Windows and the nft C helper custody paths are recorded as **unqualified / unverified at this host**; only Linux is evidenced in §3.2. This is an evidence deficit, not a support claim.

**Resolves:** RS1.6

### RS1.8 Targeted workspace-session ownership

The targeted workspace-session boundary `tasks.md:13` requires (absent from §1–§2). The conventions are the ones `architecture.md` "Agent-controlled interface" already states, **restricted by Move C**.

- **Shared target-ID + permission conventions.** A workspace operation names a **target** — `{session, client, window}` — plus the requested action and scoped grant. Plan 100 and Plan 24 share **only target IDs and permission conventions** (Move C): no document identity, no revision, no commit path.
- **Selected session/client/window.** The Runtime/session service routes a validated request to the **selected** client; the React shell resolves the installed component and mounts/updates the view (`architecture.md`:97). An accepted command is **not** proof that a view is visible.
- **Acknowledgement vocabulary.** `applied` / `refused` / `disconnected` / `unavailable` — the four acknowledgements `architecture.md`:97 fixes; "accepted" is none of them.
- **Headless.** With no selected/attached client the acknowledgement is **`unavailable`**; never a silent queue, redirect or window reopen.
- **Revoked grants.** A missing / stale / out-of-scope or revoked grant **fails closed** (§2, §3.3) — no partial mount, no retry loan.
- **No silent retargeting.** No redirect to another device, no reopen of a closed window, no focus theft, no queueing (`architecture.md`:97).

**Decision table — App-local layout requires nothing from Plan 100 (Move C, [releases/19.md:104](../../../releases/19.md)):**

| Concern | Plan 24 (App-local) | Plan 100 document / revision / commit required? | R20 dependency? | Undo |
| --- | --- | --- | --- | --- |
| Open / close / dock / resize / focus a view | synchronous App-local op over a persistent mounted `<video>` slot | **No** | **No** | — |
| Rearrange panels conversationally | App-local; 1-step *"restore prior layout"* | **No** | **No** | App-local `Esc` snap-back, **not** `⌘Z` |
| Persist a layout | App-local layout model | **No document identity, no revision, no commit** | **No** | App-local |
| Target IDs / permissions | shared conventions with Plan 100 | — (IDs / permissions only) | **No** | — |
| Full Screen | hide-siblings, App-local | **No** | **No** | `Esc` / toggle |

**Superseded for Plan 24.** The historical *revisioned* layout proposal — `architecture.md`'s "Canonical saved layouts/presets and resource bindings are versioned through the workspace authority" (line 84) and the "expected layout revision if persistent" wording (line 97) — is **superseded for Plan 24** by Move C ([releases/19.md:104](../../../releases/19.md)); it must not be applied to Plan 24. (`architecture.md` is not edited by this record; this line is the disposition.)

**Resolves:** RS1.8

### RS1.10 Private-authority ownership table

Dependency-by-dependency disposition of the private `runtime_protocol.*` seam (FI-8 §4 importer rows; FI-10 F-13, L-30–L-32). **No new identity, installation, credential or database authority is created** — every row reuses an existing owner or moves an import behind the already-existing verified-host-launch allow-list.

| Import/accessor | Source (file:line) | Existing owner | Allowed public replacement / justified local primitive | Removal criterion | Exact guard / negative proof |
| --- | --- | --- | --- | --- | --- |
| `runtime_protocol.platform`, `platform.owner_only`, `platform.spawn_tree`, `runtime_protocol.dirfd`, `platform.windows_security._handle`/`_validate_handle`, `platform.process_control.configure_from` | `astrid/core/execution/platform_helpers.py:12-13,18,32,71,91` | Runtime `runtime_protocol/platform.py`; **Plan 38** owns process identity / peer custody | `platform.{owner_only, spawn_tree, process_identity}` + a capability probe; the private `windows_security._handle` / `process_control` surface needs no public form if the Agent stops opening handles itself | Agent host module imports no private `runtime_protocol` name | planted private import fails the guard |
| `platform.process_identity`, `platform.ClassEvidenceCapError`-family | `astrid/core/execution/guards.py:22` | Runtime; **Plan 38** | the same `process_identity` observation + a documented error base | module-scope import removed | planted private import fails the guard |
| `runtime_protocol.platform` | `astrid/core/_shared/boot_manifest.py:20-31` | Runtime; **Plan 38** owns boot-manifest hash | `platform` only (as imported); no ownership transfer | import stays public-only | no private symbol imported |
| `runtime_protocol.source_identity.validate_checkout_root` | `astrid/core/action_cli.py:99-103` | Runtime `runtime_protocol/source_identity.py`; **Plan 38** owns source closure | public `source_identity.validate_checkout_root(root, manifest_url) -> SourceIdentity` | reached only through the public name | grep shows no private `runtime_protocol.` reach |
| `runtime_protocol.storage.free_disk_floor_bytes`, `platform.owner_only`, `runtime_protocol.errors.ConflictError` | `astrid/core/pack/{cli_manage,discovery}.py:435-503`, `:159-164,392-397` | Runtime `storage` / `errors` | `storage.free_disk_floor_bytes(path)` + error taxonomy (`ConflictError` is the natural public name) | imports resolve to public names | guard: no private resolution |
| `runtime_protocol.platform` (`--append-log`) | `astrid/installer/cli.py` | Runtime; install/update path owned by Plans 29/30 (outside this table's Plan 38/50/83 set) | log-path helper, or drop the import and own the log path in the installer | installer imports no private name | guard: no private resolution |
| `platform.process_identity`, `platform.private_directory`, `platform.durable_replace`, `platform.lock_file` | `astrid/installer/core.py`, `launcher.py`, `service.py` | Runtime `runtime_protocol/platform.py` (these are the only primitives `paths.py` uses) | the same four primitives **declared as the Runtime platform contract** | installer imports the declared contract only | guard: no private resolution |
| `runtime_protocol.external_pack_sources.{_validate_grants,_capture,_read_state,_state_path}` (**L-32** four underscore names) | `astrid/packs/runpod/worker_staging.py:1-63` | Runtime `runtime_protocol/external_pack_sources.py`; **Plan 50** owns the RunPod / remote staging boundary | one public accessor `external_pack_sources.grants_for(pack_root)` returning an **immutable grant set** | the Agent imports **no** private name (L-31/L-32) | guard catches the planted private import; **one** production grant path |
| **L-31** module-scope imports (`platform_helpers.py`, `guards.py`) | as above | Runtime + **Plan 38** / **Plan 83** | **move** behind the verified-host-launch allow-list (`runtime_protocol/verified_host_launch.py`) | the host never imports `runtime_protocol` at module scope | the guard catches a planted private import |
| `astrid/core/execution/generic_host.py` (isolated host) | loaded by `verified_host_launch.py` via its isolated source loader | Runtime; **Plan 83** owns host modularity | **none — keep as-is** (correct dependency direction) | stays import-free of `runtime_protocol` | host module remains clean |
| **L-30** install policy / transaction / rollback, platform primitives, process custody, worker placement flag, contract manifest + generated clients | `astrid/installer/*`, `runtime_protocol/platform.py`, `astrid_runtime/{bootstrap,runtime_boundary}.py`, `runtime_protocol/cli.py`, `contract/artifacts.json` | Runtime; Plans 29/30 (installer), **Plan 38** (custody/identity), **Plan 83** (host) | **reuse / retain** — one installer, one rollback, one custody contract, placement as a `--worker-profile` flag | n/a (retain) | negative proof: no second installer, custody contract, credential store or placement path exists |

**Planted-private-import scenario (guard negative proof).** A CI/guard check plants a private `runtime_protocol` import into an Agent host module (`platform_helpers.py` / `guards.py`) and asserts the build **fails** — the one-implementation guard Plan 38 already names. Expected: a refusal naming the offending import; **unverified at this host** (no product repo checked out). Oracle: Plan 38's guard test plus `astrid/core/execution/generic_host.py`'s "never import `runtime_protocol`" contract.

**Denied / stale-worker scenario (fail-closed negative proof).** A worker presenting a **denied**, **stale-fence**, **expired-lease** or **revoked** grant is **refused** before queue (`WORKER_ACTOR = astrid-pack-host` + `WORKER_SCOPES`, a non-product actor; `remote_worker_activation.py` tombstone / TTL) — and removing the semantic provider degrades non-replay commits to `503 runtime_unavailable` (FI-10 F-22), never a silent reset. Expected: a refusal with a machine-readable reason and no unintended effect; **unverified at this host**. Oracle: `runtime_protocol/{door,daemon,remote_worker_activation}.py` at the §0 runtime pin.

**D3 → concrete recommendation.** Per FI-8 §11: **Plan 38** owns process identity / peer custody / source closure; **Plan 83** owns host modularity (the isolated host keeps its one-way dependency); **Plan 50** owns the RunPod / remote staging boundary that consumes the grant accessor; **Runtime** owns `platform`, `source_identity`, `storage`, `errors`, `external_pack_sources` and custody. Residual work is the two module-scope imports (L-31), not a new identity, installer, credential or database.

**Resolves:** RS1.10

### RS1.11 (nf-3) Evidence status and handoff references

Two stale references fixed in place: the navigation line now links the **merged** NF-2 record **PR #5249** (not the superseded draft #5195); §8 now names **§5 row 5** (a reader/renderer cannot represent the result) as the reader-rejection refusal, and states that rows 6–7 are contract-digest mismatch and R19 coexistence, not reader rejection.

**Resolves:** RS1.11 (nf-3 part)
