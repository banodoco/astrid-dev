# TE-2 — Rust+WASM provider contract (UNMERGED PRE-STAGE DRAFT)

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [TE-1 frozen corpus](te-1.md) · [AOT-3 approved boundary](../../130-adopt-open-timeline-format/evidence/aot-3.md) · [Plan 100 NF-3](../../100-language-independent-foundation/evidence/nf-3.md) · [Authoring journeys](../../130-adopt-open-timeline-format/authoring.md) · [Candidate contract](../../130-adopt-open-timeline-format/integration.md) · [Release 20](../../../releases/20.md)

> **UNMERGED WRITTEN CONTRACT DRAFT — DO NOT MERGE, RELEASE READINESS UNCHANGED.**
> Authored at `$0` existing seat capacity by `release-20-lead` (`i-018c5d1b1bf64e3c0`) strictly under the owner's narrow written pre-stage exception ([`#5819/8107945316`](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8107945316) and [`#5819/8115889513`](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8115889513), 27 Dec 2026).
> - **Authorized here:** unmerged written draft of Plan 102 `TE-2` against reviewed `TE-1`, `AOT-3` and `NF-3` evidence, stating missing placement trim and unsupported operations as explicit gaps.
> - **Explicitly NOT authorized:** zero product code, zero fixture edits, zero release-branch writes, zero merge, zero added capacity, zero change to Gate 0, Release 19 publication requirement, `releases/20.md` Draft status, or `plans/102-one-timeline-engine/tasks.md` (`TE-2` stays `[ ]` and `RS1` stays unstarted until Release 20 opens).

**Row:** `102 TE-2` (route `X`, depends on `TE-1`, `130 AOT-3`). **Draft owner:** `release-20-lead` (`i-018c5d1b1bf64e3c0`) for pre-stage drafting; hands off to `rust-timeline-cutover-orchestrator` and independent `RS1` reviewer (`S`, max 1 round) after Gate 0 and owner launch.

---

## 0. Reviewed inputs and reused material

No new product semantics are invented here. Every boundary, error code, pin and gap below is grounded in reviewed Release 19 / Plan 129 records:

| Input record | Reviewed status / pin | Reused for `TE-2` |
| --- | --- | --- |
| [`102 TE-1`](te-1.md) | Merged R19 freeze (`astrid-runtime@889a4159`, `astrid-agent@895d7695`, `astrid-app@857acedc`) | Command corpus C1–C19, legacy `timeline_editing.py` helpers, `_commit_errors.py` negative taxonomy, **frozen reader-dependent rejection oracle R1–R6** (`commit.py:1065-1106,1556`). |
| [`130 AOT-3`](../../130-adopt-open-timeline-format/evidence/aot-3.md) | Merged R19 (`astrid-dev#5455` `138c46e6`, post-`RS1` ACCEPT) | Selected storage route (b) + recovery limits (§3), authored→target→reverse field map (§4), command mapping handoff (§5), `RS1.1`–`RS1.15` dispositions (§6), gap ledger (§7). |
| [`100 NF-3`](../../100-language-independent-foundation/evidence/nf-3.md) | Merged R19 (post-`RS1` round-1 repair) | Versioned schemas (§1), core vs domain ownership (§2), provider ABI (`PROVIDER_ID`/`INTERFACE_VERSION`/`SCHEMA_DIGEST`, §3.1), batched edit seam (§4), compatibility matrix (§5). |
| [`129 OCD-12 reissue-1`](../../129-open-creative-documents/evidence/ocd-12-reissue-1.md) | Merged R18 (`banodoco/teimlein@771cdf80`, tag `open-timeline-0.0.0.dev0` at `69596fb7`, archive SHA-256 `2fbdd801…`) | Target `spec/contract.md` (§§3–13), rational clock, target op catalogue (`trim_use`, `set_pin`, `clear_pin`, `set_default`, `annotate`), target error codes. Provisional (`schema_version 0`). |
| [`authoring.md`](../../130-adopt-open-timeline-format/authoring.md) & [`integration.md`](../../130-adopt-open-timeline-format/integration.md) | Governing R19/R20 contracts | Five minimum journeys (J1–J5), four Runtime outcomes (`Accepted`/`Moved`/`Refused`/`Unavailable`), missing-operation stop, interruption drill. |

---

## 1. Architecture — one portable Rust semantic core (Move A)

Plan 102 (`TE-3a`) is the **sole builder** of one portable Rust semantic core (`open-timeline-core`), with **zero second semantic engine** and **zero bidirectional Python `TimelineConfig ↔ open-format` shim**:

1. **Native target (Runtime / CLI authority path):** Compiled native library loaded behind the existing Runtime loading seam (`runtime_protocol/timeline_commit_provider.py`), replacing the Python semantic executor in `astrid/sdk/timeline/commit.py` while keeping `commit.py` as a thin I/O + provenance/hydration/ancestry adapter (`TE-6c`).
2. **WASM target (Browser speculative preview):** The **exact same Rust crate** compiled to WebAssembly (`wasm32`) for optimistic local gesture previews in `astrid-app`, replacing `timeline-mutation-engine.ts:175-211,266-271` (`TE-6a`) and `element-adapter.ts:212-385` mutation dispatch (`TE-6b`).
3. **Coarse-grained ABI (no per-leaf IPC, no direct DB access):**
   - Runtime validates provider startup via `validate_timeline_commit_provider()` (`NF-3` §3.1): `provider_id`, `interface_version` (`1` for v1 ABI or explicitly version-bumped with lockstep contract digest — never silently coerced), `contract_digest == SCHEMA_DIGEST`, and a **synchronous, two-argument** `commit(request, port)` entry point.
   - The Rust core receives one **immutable batch snapshot** (base document + dependency/closure facts + caller `CommitRead[]` + `EditCommand[]` + `BatchMetadata` + `MergeMode`) and returns one **pure structured result** (`CandidateOutcome` or `CommitRejected`).
   - Transport enforces **finite JSON only** (rejecting duplicate keys and non-finite floats before schema validation, `NF-3` §1.1) and canonical identity (`sha256:<64 lowercase hex>`).

### 1.1 Authority and preview invariants (non-negotiable)

| Invariant | Native (Runtime commit path) | WASM (Browser preview) |
| --- | --- | --- |
| Write canonical storage / SQLite / CAS | **Runtime core only** (`timeline_commit_store.py` / `timeline_commit_port.py`). The Rust core **cannot** write storage. | **Forbidden** (pure memory transform only). |
| Mint receipt / advance revision / publish event | **Runtime core only**, after authorization, idempotency, head check and durable accept. | **Forbidden** (`status: "previewed"`, `receipt: null`). |
| Grant access / admit media / invoke producers | **Forbidden** in semantic core; Runtime checks scopes/grants (`auth.py`) and media admission separately. | **Forbidden** (`authoring.md`: parse, format, inspect and local preview never execute a producer, import media or start a job). |
| `Saved` indicator & reconciliation | Authoritative `MutationReceipt` + `HeadPin{revision_id, publication_id}` defines saved state. | Speculative preview only; **must** reconcile on `Accepted`/`Moved`/`Refused`/`Unavailable` against authoritative receipt prefix. |
| Version negotiation | `workspace.v1` + `EditCommand.schema_version == 1`; unsupported protocol/op/version **fails closed** (`unsupported_version` / `unsupported_operation_version` / `unsupported_operation`). | Same fail-closed rules; never coerces unknown ops or falls back to a retired TS/Python writer. |

---

## 2. Pure operation batch contract

### 2.1 Batch inputs and guards

| Field | Contract |
| --- | --- |
| `basis` | `HeadPin{revision_id, publication_id}` (and `expected_version` on document envelope). Restores require **both** current head pins (`TE-1` C16; `NF-3` §4). |
| `idempotency_key` + `request_hash` | Canonical JSON SHA-256 of request. **Idempotency lookup precedes head comparison** (`NF-3` RS1.4; `AOT-3` §4.7 `timeline_commit_store.py:868-879`): same key + same `request_hash` + accepted history returns the original receipt; same key + different `request_hash` returns `idempotency_mismatch`. |
| `reads: CommitRead[]` | Caller-supplied `field` and `collection` guards over `TokenPath` (`NF-3` §4). Distinguishes **omitted** read vs **empty** read vs explicit `null` / `""` / `0` / `0.0` / `false` / `[]` (`authoring.md`; `AOT-3` §4.5). |
| `commands: EditCommand[]` | `minItems: 1`, `schema_version == 1`. **`timeline.restore` must be the sole command (`maxItems: 1`)**; nested restore is rejected (`NF-3` §4). |
| `metadata: BatchMetadata` | `source{via ∈ {cli, python, app, script, sheet}, detail}`, `label`, `rationale`, `group_id`; `merge_mode ∈ {fields, atomic}`. |
| `immutable_closure` | Base document, resolved track/occurrence/shot/asset closure, and (for `timeline.duplicate`) the **source** revision closure (`TE-1` §2 R4). |

### 2.2 Pure batch output and inverse data

- **On valid candidate:** returns normalized candidate document, `changed_ids`, per-command `writes` carrying exact `present`/`ABSENT` inverse images (preserving `0`, `0.0`, `false`, `null`, `""`, `[]` and opaque `extensions`/`note` tri-state), `undo_steps` (guarded inverse batch with `undo_of` naming reverted publications), `omissions` (explicitly listing any uncarried/read-only facts per `teimlein` contract §12.3), and required media dependency closure.
- **On rejection:** atomic — **`patch: null`, `changed_ids: []`, zero partial writes, unchanged head**, plus structured `CommitRejected` envelope (`code`, `status ∈ {"invalid", "refused", "conflict"}`, `reason`, `message`, optional `hint` / `suggested_command`, `target`).

### 2.3 Authoritative validation and frozen reader-dependent rejection oracle (`TE-1` §2)

Before Runtime accepts a prepared candidate, the provider runs authoritative schema/semantic validation followed by the **frozen reader-dependent admission gate** (`astrid-agent@895d7695` `commit.py:1065-1106,1556`). The Rust core **must** reproduce all six cases byte-for-byte in envelope semantics (exit gate for `TE-6a/6b/6c`):

| Case | Condition | Required cross-engine outcome |
| --- | --- | --- |
| **R1** | `reader_problem(result) is not None` AND `reader_problem(baseline) is None` | `CommitRejected`: `details.status == "invalid"`, `details.reason == "unreadable_result"`, `message` carries readers' problem text + `"Nothing was committed."`, `details.hint == "Select clip media through a registry asset (clip.asset), then commit again"`, `details.suggested_command == "timelines visualize"`, head unchanged. |
| **R2** | `reader_problem(result) is None` | Gate passes; commit proceeds to Runtime durable acceptance. |
| **R3** | `reader_problem(baseline) is not None` ("never make it worse") | Gate passes whether result repairs readability or stays unreadable. |
| **R4** | Single `timeline.duplicate` record | `baseline` is the **source** revision closure, not the empty destination (copy of unreadable source allowed; copy of readable source that becomes unreadable refused via R1). |
| **R5** | Projection raises `ReaderProjectionError` (e.g. missing registry `clip.asset`, unknown media key) | `reader_problem` returns the readers' message verbatim. |
| **R6** | Any other projection error | `reader_problem` returns `"render and visualize cannot project the result: {exc}"`. |

### 2.4 Product command corpus mapping (`TE-1` §1 C1–C19 → pure operation batch)

Every registry operation at `astrid-agent@895d7695` (`commands.py:29-115`) maps into the pure batch executor; legacy helpers in `astrid/sdk/timeline_editing.py` (`add_track`, `add_shot`, `place_media`, `replace_media`, `duplicate`, `remove`, `move`, `sequence`, `align`, `fit_duration`, `reorder_layers`, `move_occurrence_group`) lower strictly to these same typed commands (zero separate mutation path):

| Corpus ID | Command(s) | Read guards & semantic rules | Inverse & receipt contract | Clock / AOT-3 constraints |
| --- | --- | --- | --- | --- |
| **C1** | `doc.patch` | Caller `field`/`collection` reads + `before` previous-value guards | `present`/`ABSENT` per write; preserves opaque `extensions` and `0`/`0.0`/`null`/`""`/`[]` | Must refuse lossy rounded-float clock overwrite (older-reader stop, §5 #4). |
| **C2** | `clip.move` | Parent clip `at`/`track` reads | Move back to read `at`/`track`; `undo_steps` grouped; `merged` (disjoint) / `accepted` (base) | Exact rational clock authority; no rounded double reconstruction (`AOT-3` §4.2). |
| **C3** | `clip.trim` | Source-in/out + `at`/`hold` reads | Re-extend to read bounds (exclusive end) | **Source/clip trim only — NOT placement-only trim (`trim_use`, see §4 J3 & §5 #1).** |
| **C4** | `clip.split` | Target clip interval read | Guarded `occurrence.delete` + re-place; caller-visible id map | Exact rational split point. |
| **C5** | `clip.delete` | Collection membership read | Re-add read item | Unchanged head on missing/moved target. |
| **C6** | `clip.set` / `clip.set-params` / `clip.set-element` | Scalar/param/effect field reads | Previous-value restore | Reject unsupported required effects (`UNSUPPORTED_EFFECT`) and `meta_limit_exceeded`. |
| **C7** | `clip.swap-media` / `occurrence.swap-media` | Media admission + binding reads (`sha256:<64hex>` / `managed:<id>`) | Re-bind read asset; manifest carries media dependency | Refuse remote URL assets; recheck project association at commit (`AOT-3` §4.4). |
| **C8** | `occurrence.{create,duplicate,delete,fork}` | Occurrence/placement collection reads + `INTENT` guard | `occurrence.delete` / re-place; fresh caller-supplied IDs | Depth-1 definition nesting only (`NESTING_TOO_DEEP` / `REFERENCE_CYCLE`, `AOT-3` §4.1). |
| **C9** | `occurrence.place-shared` | Shared-source read + reservation | Collapse inverse (`OCCURRENCE_INTENT`); reverse equals source | Preserves shared vs forked distinction (`J3`). |
| **C10** | `placement.{create,move,unplace}` | Placement collection reads | Unplace / create / move-back | **No `placement.trim` / `trim_use` exists at the pin (§5 #1).** |
| **C11** | `track.{create,set}` | Track collection reads | `track.*` inverse; unlabeled created track receives its `id` as label (reader-safe) | Track id grammar `[a-z][a-z0-9_-]*`; legacy `role` quarantined (no silent alias to Plan 126 `status`, §5 #6). |
| **C12** | `shot.{set,pool}` / `occurrence.add-media` | Shot/pool/media reads | Previous-value / inverse | No silent default mutation into historical bytes (§5 #2). |
| **C13** | `timeline.init` | `not_pristine` guard | Create (no inverse); refuses non-empty timeline with `not_pristine` | Idempotent recovery on interrupted init (`J1`). |
| **C14** | `timeline.duplicate` | Source closure read | Independent copy; **reader gate baseline = source closure (R4)** | Distinct identity for intentional copy (`authoring.md`). |
| **C15** | `timeline.restructure` | Structure reads | Inverse restructure | Atomic batch; zero partial writes on failure. |
| **C16** | `timeline.restore` | **Sole command (`maxItems: 1`)** + both current `HeadPin{revision_id, publication_id}` | Restores revision closure; nested restore refused | Preserves append-only `timeline_commit_history` (never rewinds history). |
| **C17** | `timeline.inverse` | Accepted-history reads | Guarded inverse of named publications (`undo_of`) | Wrong/stale inverse must fail closed (`TE-5a` oracle). |
| **C18** | `media.admit` / `clip.add-media` | Media admission reads | Admitted media binding + dependency closure | Admission stays Runtime-authorized; never triggered by preview/parse. |
| **C19** | `producer.guard` | Producer fence/epoch reads | Fence check only (`fence` & `epoch` positive integers) | Fails closed on stale fence/epoch (`NF-3` §3.3). |

**Retired writers (explicitly excluded — `AOT-3` §4.7):** `update_timeline`, `replace_timeline_clip`, `create_timeline_document`, `publish_parent_composition`, legacy `create_shot`/`_update_shot_state` all return `RetiredRouteError`. No command or client path may fall through to a retired writer.

---

## 3. All four Runtime outcomes and preview reconciliation

Maps all four outcomes from [`authoring.md#keep-pending-work-through-a-change-of-version`](../../130-adopt-open-timeline-format/authoring.md#keep-pending-work-through-a-change-of-version) across Runtime, Python/CLI clients and WASM Browser preview:

| Runtime outcome | Runtime wire & store behavior | Client & WASM preview reconciliation | Forbidden behavior |
| --- | --- | --- | --- |
| **`Accepted`** (`accepted` on base, `merged` on disjoint landing; historical `rebased` replays unchanged) | Durable atomic commit, one publication, receipt + `event.json` emitted. Replay of identical `(command_kind, aggregate_id, idempotency_key)` + matching `request_hash` returns the **original receipt** without a second publication. | Advance authoritative head to receipt `HeadPin`; rebase/clear speculative WASM preview onto accepted document; advance `Saved` indicator **strictly to the acknowledged prefix** (including coalesced edits); preserve selection/playhead/scroll on remote edits. | Never duplicate publication on retry; never mark unacknowledged local preview as `Saved`. |
| **`Moved`** (`conflict` — `stale_head`, `selection_changed`, `dependency_changed`, `atomic_scope_changed`, `binding_changed`, `value_conflict`, target `STALE_BASIS`) | Zero writes; head unchanged; returns conflicting actor/change summary (`commit_conflict_409`). | Discard/reconcile stale WASM preview against current authoritative head; show who changed the target and what changed; park conflicting intent and dependent queued edits; follow [Plan 76](../../76-editing-together/plan.md) for fresh proposals or disjoint re-submission. | **Never** silently replay an overwrite; **never** keep a stale preview visible as accepted. |
| **`Refused`** (`invalid` / `refused` — `TE-1` `_commit_errors.py` invalid & refused sets incl. `unreadable_result` R1, `idempotency_mismatch`, `not_pristine`, `unsupported_operation`, `unsupported_operation_version`, `unsupported_version`, `outside_closure`, `managed_closure_write`, `previous_value_mismatch`, `ambiguous_ref`, `meta_limit_exceeded`, target `INVALID_SCHEMA`/`INVALID_TIME`/`NESTING_TOO_DEEP`/`REFERENCE_CYCLE`/`UNSUPPORTED_EFFECT`/`UNSUPPORTED_PRODUCER`/`PRESERVATION_REQUIRED`, auth/scope denial) | Terminal; zero partial writes; head unchanged; returns coded reason, target and fix hint. | Revert speculative WASM preview to authoritative head; surface terminal reason and target; keep caller's draft editable for explicit correction. | **No conflict retry** on terminal `Refused`; never coerce/downgrade unsupported versions; never fall through to a retired publisher. |
| **`Unavailable`** (`head_busy`, `503 runtime_unavailable`, transport timeout / dropped connection / lost reply) | Commit outcome is **unknown** to the caller when a reply is lost (may have committed or not). Removing the semantic provider degrades non-replay commits to `503 runtime_unavailable` (`NF-3` RS1.10). | Follow decoded service retry policy; **recover the exact outstanding request `A` using its original `(idempotency_key, request_hash, payload)` before issuing dependent `B` or any replacement**. Keep `B` ordered or parked with actionable status if custody is uncertain. | **Never** invent success or rejection on a lost reply; never mint a fresh `idempotency_key` before recovering `A`; block version switch if pending custody cannot be proved (`AOT-3` §4.7). |

---

## 4. Minimum journeys mapping (`J1`–`J5`)

Every minimum journey from [`authoring.md`](../../130-adopt-open-timeline-format/authoring.md#agree-what-works-before-building) and [`AOT-3` §2](../../130-adopt-open-timeline-format/evidence/aot-3.md#2-owner-approved-minimum-migration-journeys) is mapped to an exact command/atomic decomposition or an **explicit missing-operation stop**:

| Journey | Required observable outcome | Command / atomic decomposition in `TE-2` | Status at reviewed pin |
| --- | --- | --- | --- |
| **J1 — New timeline & imported copy** | First edit, durable save, close, reopen, edit again; interrupted init/import recovers cleanly with one intended timeline. | `create_timeline` / `import_timeline` (Runtime `@_durable_mutation` with `idempotency_key`) → `timeline.init` (C13) → guarded edit batch (e.g. C2/C6/C8) → reopen & edit. Lost-reply recovery replays original `idempotency_key` + `request_hash`. | **Mappable** (detached read/import staged in R19 `AOT-4b`; live write/reopen executes in R20 `TE-4a`/`TE-4`/`AOT-6a`). |
| **J2 — Ordinary parent clip** | Move a parent clip and undo from a different client. | Client 1 submits `clip.move` (C2) with `at`/`track` reads → `Accepted` (`HeadPin` + `undo_steps`); Client 2 submits `timeline.inverse` (C17) referencing the publication → restores exact prior `at`/`track` on append-only history. | **Mappable** (executes in R20 `TE-4`/`TE-5a`). |
| **J3 — Repeated shot (Café twice: shorten second placement only by 12 frames)** | Second Café placement `C0/picture/u2` trimmed from `72` to `60` frames (exclusive end `144 → 132`, black `[132,144)`, first Café, shared source `[24,84)` and `C0/music/score` unchanged) via hand-edited text and App gesture. | **BLOCKED — MISSING OPERATION (`trim_use`).** Target semantics exist in `banodoco/teimlein` `spec/contract.md` §12.2 (`trim_use(target="C0/picture/u2", duration=60f, expected_duration=72f)`), **but neither a product command in `commands.py` nor an App occurrence-window gesture (`shotCompositionTiming.ts` / `timelineLocalSaveHandoff.ts`) exists at the pin.** `clip.trim` (C3) edits source bounds and **cannot** substitute (`authoring.md:23`). | **EXPLICIT GAP / HARD CUTOVER STOP** (§5 #1). Requires new `occurrence.trim_use` (or `placement.trim`) command in registry (`TE-2`/`TE-4a`) + App gesture (`TE-4`) before cutover; until then, text edit stays an exportable labelled draft. |
| **J4 — Current, pinned and historical views** | Change a shared working shot default through an authorized operation; only following uses update; pinned uses and earlier publications keep original dependencies. | **BLOCKED — MISSING OPERATIONS (`set_pin`, `clear_pin`, `set_default`).** Target defines `set_pin` / `clear_pin` (local placement pin) and `set_default` (owner-authorized `(definition, family)` default update, `target: null`), with resolved defaults kept strictly in a **derived** view, never written into historical bytes. **Absent from `commands.py` at the pin.** | **EXPLICIT GAP / MISSING-OPERATION STOP** (§5 #2). Requires guarded registry commands (`TE-2`/`TE-4a`/`TE-4`) and explicit owner authority for `set_default`. |
| **J5 — Installed extension commands** | Run one named pack command via CLI, MCP and Python on reset copies (discovery, dry-run, commit, undo, coded refusal); trace App extension patch through same provider. | **UNSUPPORTED AT PIN (EXPLICIT REFUSAL).** Zero shipped pack/CLI/MCP extension commands exist at the R19 tuple (`AOT-3` §2 J5). Unknown operations pass the finite-JSON envelope (`NF-3` RS1.5) and **must** fail closed with `unsupported_operation` at op union / write admission. | **EXPLICIT GAP / REFUSAL** (§5 #3). Held until Plan 41 / R20 `TE-4a` ships an installed pack command. |

---

## 5. Explicit gap and unsupported-operation ledger

Per [`#5819/8115889513`](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8115889513) and `authoring.md:23`, every missing or unsupported operation is recorded here as a named stop rather than approximated or silently omitted:

| # | Gap / unsupported operation | Exact evidence at reviewed pin | Owner & route | Stop condition |
| --- | --- | --- | --- | --- |
| **1** | **Missing placement-only trim (`trim_use`, J3)** | `astrid-agent@895d7695` `commands.py:29-115` has no placement-trim op (`clip.trim` is source trim); `astrid-app@857acedc` `shotCompositionTiming.ts:134-143` lacks `authored` cap and `timelineLocalSaveHandoff.ts:28-34` lacks `occurrence-window`/`duration_ms` (`AOT-3` RS1.6). | Registry command spec: `102 TE-2` → implementation: `102 TE-4a` + App gesture `102 TE-4` (portable spec already in `129` contract §12.2). | **Hard cutover stop:** no edit cutover without a real placement-only success (`144 → 132`, first use & source & score unchanged). A move, source trim or refusal cannot pass J3; removing J3 requires explicit owner scope reduction. |
| **2** | **Missing `set_pin`, `clear_pin`, `set_default` (J4) and `annotate` commands** | Absent from `commands.py` (`AOT-3` §5, RS1.10). | `102 TE-2` (schema/contract) → `102 TE-4a`/`TE-4` (product); `set_default` is owner-authorized write. | No default change, placement pinning or timeline note writes until guarded commands exist; resolved defaults never rewrite historical bytes. |
| **3** | **No shipped extension/pack commands (J5)** | No installed pack/CLI/MCP extension command at R19 tuple (`AOT-3` §2 J5). | `102 TE-4a` + Plan 41. | Unknown ops fail closed with `unsupported_operation`; zero J5 claim until shipped. |
| **4** | **Lossy clock & integer `duration_ms` older-reader stop** | Legacy `at` rounds to 3 decimals (`0.0208`@24fps → frame 0 vs dumped `0.021` → frame 1, `banodoco_composer.py:263-272`); `duration_ms` cannot represent `1001/24000` s (`AOT-3` §4.2, RS1.8). | `102 TE-2`/`TE-3` (rational clock authority + older-reader stop); `AOT-5d`/`TE-3` (100 single-frame increment test). | Rust core uses exact rational time; **refuse** any write that would silently round exact rational timing through a legacy ms/3-decimal projection. |
| **5** | **Non-default `source_offset_json` / `speed_json` writer restriction** | `_assert_internal_edit_supported` (`authoring_bundle.py:843-873`) restricts edits to default `source_offset`/`speed` (`AOT-3` §4.2). | `102 TE-2`/`TE-3a` (retain read-only quarantine; refuse non-default writes unless explicitly scoped). | Preserve non-default values read-only; refuse non-default mutation with coded error. |
| **6** | **Plan 126 `status` (`output`/`draft`/`guide`) vs legacy `tracks[*].role`** | Plan 126 status model is absent at the `AOT-1` pin and refuses aliasing `role` (`AOT-3` §4.3, RS1.9). | `130 AOT-5a` + Plan 126; owner convention required before conversion. | **No silent alias** from `role: "source"` to `status`; retain `role` read-only until Plan 126 lands and owner approves mapping. |
| **7** | **V7 explicit bus, bus-gain rule & picture-mute / `muted` convention** | V7 not delivered in R18 (`integration.md:48`; `AOT-3` §4.6, §7). | `130 AOT-5a` + Plan 136 Runtime spelling. | Withhold shared-bus and `muted` write claims until Runtime adopts explicit spelling. |
| **8** | **Unsupported renderer/asset/effect features** | `transform_json`, non-default `fit`, non-`gain` effects/transitions, remote URL assets, `metadata.source_window_*`, `app.astrid_render_clock` tail, unexercised `threejs` (`AOT-3` §4.4, §4.6). | `130 AOT-5d` + `102 TE-3a` coded refusals. | Inspection preserves opaque data; unsupported required features return coded `UNSUPPORTED_EFFECT` / `UNSUPPORTED_PRODUCER` / refusal. |
| **9** | **Interruption / recovery custody state map across version switches** | Accepted `A` with lost reply + queued `B` + sibling head advance + restart/rollback not yet mapped across all writers (`AOT-3` RS1.12). | `130 AOT-4`/`AOT-6c` + `102 TE-3`/`TE-4`. | Block version switch whenever pending custody cannot be proved. |
| **10** | **Unmeasured performance baselines (`75 FS-0`/`FS-1`, `86 TF-*`, `88`/`89`)** | `75 FS-0`/`FS-1` are `[ ]` unmeasured at `TE-1` pin (`TE-1` §4; `AOT-3` RS1.14). | Plan 75 / Plan 86 / `102 TE-5b` / Release Qualifier. | Zero speed claim from Rust alone; `TE-5b` must measure against approved baselines on matching hardware/history depths. |
| **11** | **Provisional upstream format (`teimlein@0.0.0.dev0`) & `AOT-FC` HOLD** | `teimlein` is `schema_version 0` provisional (`OCD-12 reissue-1`); Durable-Format Freeze stays `HOLD` until `130 AOT-FC` + `129` golden vectors exist (`releases/20.md` Rulings). | `130 AOT-FC` + upstream Plan 129. | Any archive/tag change reopens `AOT-3` §4 and `TE-2`; no durable-format freeze claim before `AOT-FC`. |
| **12** | **Served-digest live handshake & open owner calls (`102 D1–D3`, `100 D1–D2`)** | Live App/Agent↔Runtime handshake against served digest (`86801699…` on R19 vs `d21fd2df…` on R18) unverified (`AOT-3` RS1.2); canonical number/escaping rules (`NF-3` RS1.5) and `102 D1–D3` pending. | `130 AOT-5` / Qualifier + Owner (`D1–D3`). | Reconcile exact tuple and owner decisions before `TE-3a` code starts. |

---

## 6. Ownership and Release 20 deletion exit gates (`TE-6a`, `TE-6b`, `TE-6c`)

| Layer | Owner | Responsibility |
| --- | --- | --- |
| Workspace storage, CAS, auth, idempotency, concurrency, durable commit & event log | **Runtime core** (`runtime_protocol/timeline_commit_{port,store,execution,auth}.py`, `idempotency.py`, `history_guards.py`) | Sole durable writer and receipt/event authority. Never delegates storage writes to the semantic core. |
| Pure deterministic timeline semantics (native + WASM) | **Plan 102 (`TE-3a`)** — one portable Rust crate | Command validation, rational clock, rebase/merge, inverse computation, reader-gate evaluation (R1–R6), WASM speculative preview. |
| Open format spec, schema, conformance corpus & Python reference oracle | **Plan 129** (`banodoco/teimlein`) | Normative specification & test oracle only — **not** a runtime engine. |
| Representation migration, read/render adapters, rehearsal & retirement ledger | **Plan 130** (`AOT-4..AOT-7`, `AOT-FC`) | Read/render bridges, permanent pre-cutover backup & production-import restore proof, `AOT-7` retirement ledger. |
| Thin clients (App editor, Python SDK, CLI, MCP) | **Plan 102 (`TE-4a`, `TE-4`)** | Capture typed intent + reads, render speculative WASM preview (App), submit batches to Runtime, reconcile receipts. |

**Deletion exit gates (Move A — atomic with `130 AOT-6`/`AOT-7`, only after `102 R`):**
Competing mutation paths are deleted **only** after differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures (R1–R6) and full `TE-5` installed parity hold — leaving zero shims and zero second writers:
- **`TE-6a`:** Delete `astrid-app/src/tools/video-editor/lib/timeline-mutation-engine.ts:175-211,266-271` (keep thin WASM preview delegation, uploading-clip preservation, editor metadata; keep read-only shot-view/shader App projections intact).
- **`TE-6b`:** Delete timeline mutation dispatch in `astrid-app/src/tools/video-editor/runtime/element-adapter.ts:212-385` (keep mounted-editor authority, element catalog ops, and read-only `timeline-domain.ts:368-372,505-520`).
- **`TE-6c`:** Delete Python timeline mutation semantics in `astrid-agent/astrid/sdk/timeline/commit.py` (keep thin provider I/O, inverse-pin provenance, dependency hydration and ancestry verification at `:169-172,302-305,448-452,675-678`).

---

## 7. Remaining dependencies before `RS1` and downstream cards

1. **Gate 0 — Release 19 publication (hard gate, unchanged):** Release 19 must publish with `100 NF-1..3`, `130 AOT-1..5` and the `102 TE-1` frozen fixtures before Release 20 opens or any product branch/code starts.
2. **Release 20 owner launch & `TE-2` formal promotion:** Owner opens Release 20 (`releases/20.md` `Opened:` + lane `Go:`), and `rust-timeline-cutover-orchestrator` promotes/refreshes this unmerged draft against the published Release 19 final SHAs.
3. **Independent `102 RS1` review (`S`, max 1 round):** Must independently critique this contract against `Plan 100`, `Runtime`, the actual published command schema, and the explicit gaps in §5 (especially missing `trim_use` J3 and `set_pin`/`set_default` J4) before `TE-3a` starts.
4. **Owner decisions & upstream gates:** `102 D1–D3` (semantic floor/clock, ABI, perf gates), `100 D1–D2` (wire compat floor / canonicalization), `130 AOT-FC` durable-format contract + `129` golden vectors, and `Plan 75 FS-0`/`FS-1` measured baselines.
