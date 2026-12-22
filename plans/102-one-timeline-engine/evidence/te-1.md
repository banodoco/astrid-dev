# TE-1 — Record current edit behavior and freeze the command corpus and reader-dependent rejection fixtures

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Lane brief](../../../releases/19/briefs/timeline-integration.md) · [Candidate and recovery contract](../../130-adopt-open-timeline-format/integration.md) · [Authoring journeys](../../130-adopt-open-timeline-format/authoring.md)

**Row:** `102 TE-1` (route `N`). **Deliverable:** the reference command corpus (original basis, reads, result, inverse and receipt expectations, performance baseline where known) and the **frozen reader-dependent rejection fixtures** at `astrid-agent` `astrid/sdk/timeline/commit.py:1065-1106` with the call site at `:1556`. `TE-2` onward (the Rust+WASM core) is Release 20.

**Authority (read-only here).** Owner `$0` CPU-only product-write go recorded 21 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md) and [inputs](../inputs.md#planning-evidence). This record **describes** the R19 seam and the frozen rejection behavior; the product half is a focused, assertion-only Agent test on `task/102/TE-1` into `release/19/plan-102`. No provider cutover, no migration, no second writer. R19 keeps the current Python writer ([R19 Ruling — Move A](../../../releases/19.md#rulings); `NF-3` §2/§5).

## 0. Pin (the tuple this record cites)

Re-resolved by direct read-only checkout on 21 Dec 2026 (worktrees of `.pin-ag`/`.pin-rt`, not the shared checkouts):

| Repository | Ref | Commit |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `main` | records branch base (this file's PR head) |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` |

The Runtime↔Agent seam is pinned **by digest**: `astrid-agent@895d7695` `runtime.lock.json` maps runtime `contract/` sources into the agent tree by `sha256` (e.g. `astrid/core/timeline/schema/timeline-config.schema.json @ sha256:599f6fc2…`). A runtime whose `contract/` bytes hash differently from the agent lock is a **detectable mismatch**; every lane crossing this seam checks the lock first (`NF-3` §0).

**The Runtime's `timeline_commit_provider.py` is only the provider-loading seam**, not a semantic engine: `PROVIDER_ID = "astrid-v1"`, `INTERFACE_VERSION = 1`, `PROVIDER_FACTORY = "astrid.sdk.timeline.commit.create_runtime_commit_service"`. `validate_timeline_commit_provider()` refuses unless `provider_id`/`interface_version`/`contract_digest` all match **and** `commit` is a synchronous, two-argument callable; the Agent import is deferred until a daemon opts into the trusted `astrid` profile. The reader-dependent rejection lives in the **Agent** provider (`astrid/sdk/timeline/commit.py`), which Runtime loads — see §2.

## 1. Reference command corpus

The frozen registry is the Agent native command engine `operations()` in `astrid/sdk/timeline/commands.py:29-115` over the Runtime contract schema `contract/schemas/edit-command.json` (`$defs.EditCommand.schema_version == 1`; `$defs.CommandBatch` `minItems: 1`, and `timeline.restore` must be the **sole** command, `maxItems: 1`). Each row states the **original basis/source**, the **reads** the command carries (caller-supplied `CommitRead` field/collection guards on a `TokenPath`, per `NF-3` §4), the **result**, the **inverse**, and the **receipt expectation**. A cell marked **pending** is not yet measured or is not yet available at the pin; it is not invented.

Notation: the executor is pure (`execute()` → `Plan`); the commit path is `RuntimeCommitService.commit()` (`commit.py:1269`), which compiles the plan, validates the candidate, runs the **reader gate** (§2), and hands the prepared records to the Runtime's `RuntimeCommitPort` (`accept`/`preview`). Success spelling is `merged` for a disjoint landing, `accepted` for a base landing (`commit-v2.md`), with historical `rebased` replayed unchanged.

| # | Command (op) | Original basis / source | Reads | Result | Inverse | Receipt expectation | Performance baseline |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | `doc.patch` | `_doc_patch.patch` — guarded payload patch (`commands.py:75`) | caller-supplied field/collection reads; `before` previous-value guards | new canonical payload + mirror sync | `present`/`ABSENT` inverse per change (writes recorded) | one publication; `records.commands[*].writes` is the inverse image | **pending** (FS-0 spans unmeasured, §4) |
| C2 | `clip.move` | `capture.move` (`capture.py`); legacy `timeline_editing.move` (`timeline_editing.py:351`) | parent clip `at`/`track` field reads | clip re-timed/re-tracked | move back to the read `at`/`track` | `merged`/`accepted`; `undo_steps` for grouped undo | **pending** |
| C3 | `clip.trim` | `_trim_commands.capture_clip_trim` / `clip_trim` (`commands.py:106`) | source-in/out and `at`/`hold` reads | trimmed clip (exclusive end) | re-extend to the read bounds | one publication; guarded per-step inverse | **pending** |
| C4 | `clip.split` | `_split_commands.clip_split` (`commands.py:107`) | target clip interval read | two clips | `occurrence.delete`+re-place (guarded) | one publication; caller-visible id map | **pending** |
| C5 | `clip.delete` | `_delete_commands.delete` (`commands.py:97`) | collection membership read | item removed | re-add the read item | one publication | **pending** |
| C6 | `clip.set` / `clip.set-params` / `clip.set-element` | `_clip_scalar_commands.clip_set`, `_scalar_commands.clip_set_params`, `clip_set_element` (`commands.py:103-110`) | scalar/param field reads | scalar/param/effect setters | previous-value restore | one publication | **pending** |
| C7 | `clip.swap-media` / `occurrence.swap-media` | `native_parent_media_commands.parent_swap_media`, `native_occurrence_media_commands.swap_media` (`commands.py:99-101`) | media admission + binding reads | new asset bound | re-bind the read asset (guarded) | one publication; media dependency in the manifest | **pending** |
| C8 | `occurrence.create` / `occurrence.duplicate` / `occurrence.delete` / `occurrence.fork` | `native_occurrence_*.{occurrence_create,occurrence_duplicate,occurrence_delete,occurrence_fork}` (`commands.py:82-94`) | occurrence/placement collection reads | occurrence identity (+ `INTENT` guard) | `occurrence.delete`/re-place | one publication; fresh caller-supplied IDs | **pending** |
| C9 | `occurrence.place-shared` | `native_occurrence_shared.occurrence_place_shared` (`commands.py:95`) | shared-source read + reservation | shared occurrence | collapse inverse (`OCCURRENCE_INTENT`) | one publication; reverse equal to source | **pending** |
| C10 | `placement.create` / `placement.move` / `placement.unplace` | `native_placement_commands.*` (`commands.py:85-90`) | placement collection reads | placement added/moved/unplaced | unplace/create/move-back | one publication | **pending** |
| C11 | `track.create` / `track.set` | `capture.track_create`, `_scalar_commands.track_set` (`commands.py:102-108`) | track collection reads | new/updated track | `track.*` inverse | one publication; a created track without a label is labelled with its id (reader-safe, §2 R6) | **pending** |
| C12 | `shot.set` / `shot.pool` / `occurrence.add-media` | `_shot_commands.shot_set`, `native_shot_pool_commands.shot_pool`, `native_occurrence_media_commands.add_media` (`commands.py:91-109`) | shot/pool/media reads | updated shot/pool/media | previous-value/inverse | one publication | **pending** |
| C13 | `timeline.init` | `native_initialize.initialize` (`commands.py:80`) | `not_pristine` guard | initialized timeline | — (create) | one publication; `not_pristine` refusal on a non-empty timeline | **pending** |
| C14 | `timeline.duplicate` | `native_timeline_duplicate.duplicate` (`commands.py:78`) | source closure read | independent copy | — | one publication; the **reader baseline is the copy's source**, not the empty destination (§2 R4) | **pending** |
| C15 | `timeline.restructure` | `native_restructure.restructure` (`commands.py:79`) | structure reads | restructured timeline | inverse restructure | one publication | **pending** |
| C16 | `timeline.restore` | schema-gated sole command (`edit-command.json` `$defs.CommandBatch`) | **both** current head pins `HeadPin{revision_id, publication_id}` | restored revision closure | — | one publication; nested restore refused by provider semantic validation (`NF-3` §4) | **pending** |
| C17 | `timeline.inverse` | `_root_inverse`/`inverse.py` (`commands.py` emits `undo_steps`) | accepted-history reads | guarded inverse of named publications | the forward edit | one publication; `undo_of` names the reverted publications | **pending** |
| C18 | `media.admit` / `clip.add-media` | `native_media_admission.admit`, `native_parent_media_commands.add_media` (`commands.py:76,112`) | media admission reads | admitted media binding | — | one publication; media dependency closure | **pending** |
| C19 | `producer.guard` | `producer.producer_guard` (`commands.py:115`) | producer fence/epoch reads | fence check only | — | one publication; `producer fence and epoch must be positive integers` | **pending** |

**Legacy scalar/edit helpers (representative, not registry ops).** `astrid/sdk/timeline_editing.py` exposes the code-first editing surface used by the SDK/CLI before the native registry: `add_track` (`:161`), `add_shot` (`:202`), `place_media` (`:216`), `replace_media` (`:271`), `duplicate` (`:289`), `remove` (`:317`), `move` (`:351`), `sequence` (`:369`), `align` (`:384`), `fit_duration` (`:400`), `reorder_layers` (`:416`), `move_occurrence_group` (`:628`). These are the "representative legacy operations" the R20 core must keep equivalent; their per-op reads/result/inverse are the same semantics as the C-rows above and are **pending** a measured baseline.

**Negative cases (corpus).** The request/base failures the corpus must reproduce are the stable reason sets in `astrid/sdk/timeline/_commit_errors.py:9-31`: **invalid** — `ambiguous_ref`, `capture_mismatch`, `idless_list_address`, `invalid_commands`, `invalid_document`, `invalid_edit_command`, `invalid_path`, `invalid_steps`, `managed_closure_write`, `outside_closure`, `previous_value_mismatch`, `unsupported_operation`, `unsupported_operation_version`, `unsupported_version`; **refused** — `head_busy`, `history_unavailable`, `idempotency_mismatch`, `not_pristine`, `stale_head`; plus the conflict set (`selection_changed`, `dependency_changed`, `atomic_scope_changed`, `binding_changed`, `value_conflict`). Unsupported protocol/operation versions are **refused, never coerced** (`NF-3` §1.1/§5). The plan-121 reply/inverse corpus (`contract/commit-v2.md`) is the receipt-side oracle to pin against the installed pair (`tasks.md` §Proof boundaries); it is **pending** an installed-pair run at R19 (no product write here).

## 2. Reader-dependent rejection corpus (FROZEN)

Frozen sites (verified in `astrid-agent@895d7695`, `astrid/sdk/timeline/commit.py`, md5 `820cdbb9833dcb30b9687514e443b5c3`):

- **`reader_problem(service, document)` — `commit.py:1065-1088`.** Projects the closure through the readers' shared parent-composition projection (`service.project_capture(document, normalize_appearance=False)`) and render's normalization (`reader_view`), then the readers' own strict timeline/registry schemas (`check_reader_projection`). The renderer itself is never imported. Returns `None` when readable; otherwise the readers' message.
- **`_check_readers(service, document, baseline_document, base, current)` — `commit.py:1090-1106`.** Raises `CommitRejected(_failure("unreadable_result", …))` **iff** the result is unreadable **and** the baseline is readable ("the gate never makes it worse").
- **Call site — `commit.py:1556`** (`_check_readers(self, document, baseline_document, base, current)`), immediately before the prepared records are captured for the Runtime. `baseline_document` is the base/head bundle's runtime document; for a single `timeline.duplicate` record it is the **source** revision closure (`commit.py:1549-1555`).

The readers' shared projection is `astrid/core/timeline/reader_projection.py`: `reader_view` (`:214`), `check_reader_projection` (`:242`), `translate_media_selectors` (`:62`), `ReaderProjectionError` (`:35`). The failure is worded by `astrid/sdk/timeline/_commit_wording.py:23` (`unreadable_result` → headline *"Render and visualize could not open the timeline after this edit; nothing was committed"*, fix *"Select clip media through a registry asset (clip.asset), then commit again."*).

The frozen cases R20 must match, cross-engine:

| # | Case | Condition at the frozen site | Frozen outcome |
| --- | --- | --- | --- |
| R1 | **Reader cannot open the result; base readable** | `reader_problem(result) is not None` and `reader_problem(baseline) is None` | `CommitRejected`; `details.status == "invalid"`, `details.reason == "unreadable_result"`, `message` contains the readers' problem text + `"Nothing was committed."`, `details.hint == "Select clip media through a registry asset (clip.asset), then commit again"`, `details.suggested_command == "timelines visualize"`, invalidity true |
| R2 | **Readable result** | `reader_problem(result) is None` | no raise (commit proceeds) |
| R3 | **Already-unreadable base** ("never make it worse") | `reader_problem(baseline) is not None` | no raise, whether the result is readable (repair/undo) or still unreadable |
| R4 | **Copy of an unreadable source** | single `timeline.duplicate` record; baseline = the **source** closure | copy of an unreadable source stays allowed; a copy of a **readable** source that comes out unreadable is refused (R1) |
| R5 | **Readers' own projection error** | `reader_view`/`check_reader_projection` raises `ReaderProjectionError` (e.g. a clip whose `asset` is missing from the registry, an unknown media key) | `reader_problem` returns `str(exc)` verbatim (the readers' message) |
| R6 | **Non-`ReaderProjectionError` projection failure** | any other `Exception` inside the projection | `reader_problem` returns `"render and visualize cannot project the result: {exc}"` |

**Cross-engine note.** R1–R4 are the write-admission gate (`NF-3` §5 row 5 — *"A reader/renderer cannot represent the result"*). R5–R6 fix `reader_problem`'s two error mappings. Rows 6–7 of `NF-3` §5 (contract-digest mismatch, R19 coexistence) are **not** reader rejection and are out of scope here.

## 3. Frozen cross-engine rejection fixtures (product)

The product half of this card is the assertion-only Agent test on branch `task/102/TE-1` (base `release/19/plan-102` @ `895d7695`), extending the existing reader gate tests in `tests/sdk/test_timeline_reader_roundtrip.py` (the file that already owns `test_commit_gate_refuses_a_result_no_reader_can_open`, `_check_readers`, `reader_problem`). New frozen fixtures pin:

- the **exact failure envelope** for R1 (`code`/`status`/`reason`/`hint`/`suggested_command`/invalid flag/message) and the R2/R3 **never-worsens truth table**;
- **R5/R6** `reader_problem` error mapping (readers' verbatim string vs the generic wrapper);
- **R4 wiring at the call site (`commit.py:1556`)** by driving a **real provider commit** through the detached Runtime harness with the readers' strict `check_reader_projection` simulating a result it cannot represent, asserting the refusal and an **unchanged head**.

No existing assertion is edited, skipped, loosened or deleted.

## 4. Performance baseline (Plan 75 FS-0/FS-1)

Inherited gates `75 FS-0` (permanent commit stage spans + size fields on the Runtime `timeline_commit_timing` line) and `75 FS-1` (measure from the editor: gesture end → browser-kept → send → accept, at 3 and 300 history entries and during an import, on the one-clip "Almost Ready" corpus). **Both are `[ ]` unmeasured at the pin** (`plans/75-fast-saving/tasks.md:17-18`). The R19 qualifier supplies the installed numbers; **this record records no performance number and invents none**. The FS-1 handoff oracle is `hooks/useTimelinePersistence.ts` + `commands/localSaveSession.ts` (App) and the Runtime timing line (read). The prior `FS-0` bisection figures (3.74 s on Almost Ready vs 0.22 s on one clip; `validate_final_candidate` ≈ 2.2 s ≈ 60%) are the plan's cited figures, **not re-measured here**.

## 5. Proof limits — what this record is not

- **Source freeze + focused assertions only.** No provider cutover, no migration, no second writer, no GPU/paid provider, no full-suite run. The product half is a focused Agent test (see §3); facts are read from the pinned checkouts in §0.
- **Not a run pin.** The Runtime and App stay read-only; the Agent change is assertion-only on the plan-102 branch.
- **Pending, stated rather than invented:** the per-op performance baseline (§1, §4), the FS-0/FS-1 measured gates (§4), and the installed Plan-121 reply/inverse corpus run (§1).
- **No implementation claim.** The Rust+WASM core and the atomic cutover are Release 20 (`TE-2+`); the frozen fixtures here are the conformance oracle R20 (and the `TE-6a/b/c` deletion exit gates) must match.

## 6. Handoff

- **To `TE-2` (R20):** §2 is the frozen reader-dependent rejection oracle the one portable core must reproduce; §1 is the command corpus to map onto one pure operation batch.
- **To `RS1`:** §1 (batched command shape) and §2 (write admission) are the boundary statements `NF-3` §4/§5 reference.
- **To the orchestrator:** `TE-1` completeness is §1 (corpus) + §2 (frozen reader-dependent rejection) + §3 (product fixtures), with §4/§5 limits.
