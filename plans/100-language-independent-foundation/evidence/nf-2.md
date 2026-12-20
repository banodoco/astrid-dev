# NF-2 — Capture black-box reference and negative cases

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Architecture proposal](../architecture.md) · `NF-1` contract draft (`records/19/plan-100-nf-1`) · [Lane brief](../../../releases/19/briefs/timeline-integration.md)

**Row:** `100 NF-2` (route `X`, depends on `NF-1`). **Deliverable:** the **black-box reference and negative-case specification** for the R19 seam — the executable neutral-actor journey the release reuses, and the planted rejection cases the lane freezes as the cross-engine conformance corpus before Release 20's Rust+WASM cutover. Plan 102 `TE-1` consumes §4 as its frozen fixture corpus; Plan 103 runs the same suite, not a rewritten weaker one.

**Authority (read-only, records only).** Owner go recorded 20 Dec 2026 in [the lane brief](../../../releases/19/briefs/timeline-integration.md); Dev-only, `$0`. Produced by **direct ref read at the pinned tuple** — no product working tree was modified and **no product test was executed** to produce this record (execution needs the R19 branch cut and the lane's dispatch gate). `tasks.md` is **not** ticked and Plan 100 `Status` stays `queued`. The commands in §6 are **recorded for the future proof run, not run here**. Nothing here authorizes code, a probe, a machine or a migration.

## 1. R19 candidate tuple (the pins this record cites)

Verified read-only on 20 Dec 2026 by direct ref read:

| Repository | Ref | Commit |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `release/19/main` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-agent` | `release/19/main` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-app` | `release/19/main` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/astrid-dev` | `main` | `24f6770af81ab12a2d7b08d2a757de8bf089546b` |
| Otto (pinned dependency) | `otto.toml` | `d0eb3775714513accd155825ba89aaab6acbc8ee` |

The three product tips are still the Release 18 forward-merge heads: no Release 19 product commit has landed, so the subjects below are **R18-era product code**, the correct subject for an R19 read-only freeze. (`NF-1` recorded `astrid-dev main = f48ce761…`; Dev advanced to `24f6770a…` in records only.) Every agent-side line number below is resolved **at `895d7695`**, not copied from earlier drafts — see §7.1 for the numeric drift.

## 2. What NF-2 covers — and what it does not

Two halves, both grounded in code that already exists at the pin:

**(a) Black-box reference.** The neutral, non-Astrid actor journey (`workspace.v1`) that proves the contract without reading core internals — the subject Plan 103 replays for the second-domain witness.

**(b) Negative corpus.** The planted refusal cases — reader-dependent rejection at timeline write admission (the R19 freeze target), plus the Runtime task/lease/custody negatives — each with its exact input, expected refusal code/reason and the source/test that already pins it.

**Out of scope (Release 20).** Implementing the protocol, the Rust+WASM cutover (`130 AOT-6` + `102 TE-2+`), and any deletion of the competing mutation paths. R19 freezes the corpus read-only ([R19 Ruling — Move A](../../../releases/19.md#rulings)).

## 3. Black-box reference — the neutral second-product actor

The runtime already ships an executable neutral actor that imports **only** the generated client (`conformance/fake-second-product.ts`: *"imports only the generated client"*), plus its declared journey and recorded wire responses.

### 3.1 Declared journey — `conformance/second-client-core-v1.yaml`

`fixture: second-client-core-v1`, `protocol: workspace.v1`, actor `language: typescript`, `product_name: neutral-gallery`, `forbidden_symbols: [Astrid, astrid, pack, thread]`. Ten steps:

| # | Step id | Operations | Assertion |
| --- | --- | --- | --- |
| 1 | `health` | `GET /v1/health` | `status=ok`, `protocol=workspace.v1` |
| 2 | `scoped-handshake` | `POST /v1/handshake` | scoped `actor_id`, `realm_id`, `schema_digest`; requested scopes honored |
| 3 | `project-create-read-list` | `POST /v1/projects` → `GET` project, `GET` projects | `version=1`, same `project_id`, created project listed |
| 4 | `managed-object-get-head-range-etag` | `POST /v1/objects` → `GET`/`HEAD`/ranged `GET` | sha256 digest, strong ETag, `Accept-Ranges=bytes`, inclusive `Content-Range`, `206` |
| 5 | `timeline-shot-reference-create-read-update` | create/read timeline, shot, reference; `PATCH` timeline | opaque ids, optimistic version `1→2`, neutral fields only |
| 6 | `register-capability-executor` | `POST /v1/capabilities`, `POST /v1/executors` → `GET` | `workspace.v1`, resource keys, truthful readiness, `render.neutral` registered |
| 7 | `task-cancel-retry` | `POST /v1/tasks`, `…/cancel`, `…/retry` | deterministic cancelled→queued transitions |
| 8 | `task-run-events` | run task → `GET` run/task/events | capability digest pinned, durable cursor, monotonic `sequence` |
| 9 | `claim-heartbeat-fenced-settlement-cas-output` | `claim`, `heartbeat`, `settle` w/ inline output | `lease_id`+fence required, output bound to project, `succeeded`, duplicate settle rejected |
| 10 | (worker-administration tail in `fake-second-product.ts`) | worker registration/execution scopes | `worker:register`/`worker:execute` honored |

### 3.2 Supporting artifacts

| Artifact | Role |
| --- | --- |
| `conformance/fake-second-product.ts` | Runnable neutral actor; imports only `packages/typescript/src/generated.js` |
| `conformance/typescript/generated.ts`, `contract-metadata.ts`, `smoke.ts` | Generated TS client and its metadata/smoke harness |
| `conformance/responses/*.json` | Ten recorded wire responses (see §5.2) |
| `conformance/fixtures/*` | Fifteen product-neutral fixtures, incl. `canonical-timeline-parity.json`, `visual-boundary-v1.json`, `visual-seam-cases-v1.json`, `visual-seam-old-closure.json.gz.base64`, `settlement.json`, `event.json` |

### 3.3 Runtime tests that already execute the reference (to reuse)

| Test | Pins |
| --- | --- |
| `tests/test_second_client_e2e.py::test_second_client_core_journey_is_executable` | The ten-step journey, end to end |
| `tests/test_contract_fixtures.py::test_shared_fixtures_are_canonical_json_and_product_neutral` | Fixtures are canonical JSON, product-neutral |
| `tests/test_contract_fixtures.py::test_python_and_typescript_operation_indexes_are_identical` | Python/TS operation indexes identical |
| `tests/test_contract_fixtures.py::test_fake_actor_has_no_product_shaped_symbols` | Actor's `forbidden_symbols` hold |
| `tests/test_recorded_responses.py` (six cases, §5.2) | Recorded responses committed, byte-identical on re-record, schema-shaped |

Plan 103 replays **this** suite (plus §4), not a re-derived weaker one.

## 4. Negative corpus — reader-dependent rejection (the R19 freeze target)

This is the exact boundary R19 freezes: **write admission refuses a commit that would turn a timeline the readers can open into one they cannot**, so Release 20's swapped engine admits and refuses the same commits.

### 4.1 Re-resolved rejection sites at `astrid-agent@895d7695`

`astrid/sdk/timeline/commit.py`:

| Symbol | Lines | Role |
| --- | --- | --- |
| `reader_problem(service, document)` | **1065–1087** | Projects the closure through `reader_view` (no renderer import) and returns the refusal reason, or `None` |
| `_check_readers(service, document, baseline_document, base, current)` | **1090–1106** | Raises `CommitRejected` (`reason="unreadable_result"`, `invalid=True`, `status="invalid"`, `hint`, `suggested_command="timelines visualize"`) at **1101–1106** |
| call site `_check_readers(...)` | **1556** | Inside `RuntimeCommitService.commit`; baseline chosen at 1547–1555 |
| `_failure(...)` | **423** | Builds the stable failure envelope |
| `CommitRejected` import | **1096**, **1270** | From `runtime_protocol.timeline_commit` |
| Other `CommitRejected` raises | 1331, 1334, 1340, 1349, 1584, 1587, 1590, 1603 | restore/`stale_head`/`history_unavailable`/`unsupported_operation`/`head_busy`/`invalid_document`/command-error mapping |

**Baseline rule (§1547–1555).** The gate compares the candidate against a baseline: the source revision when the commit is a single `timeline.duplicate`, otherwise `bundle` (base) or `head_bundle`. The docstring is explicit: *"A timeline that is already unreadable may still be edited (for example, undone back to a readable revision); the gate never makes it worse."*

### 4.2 The rejection is at write admission — not the Runtime seam

Confirmed against the ruling ([R19 Ruling — R20 conformance invariant](../../../releases/19.md#rulings)):

- **Site of refusal:** `astrid-agent` `commit.py` `_check_readers` (above), reached through the `astrid-v1` synchronous provider.
- **Not the seam:** `astrid-runtime@889a4159` `runtime_protocol/timeline_commit_provider.py` only **loads and validates the provider ABI** (`provider_id == "astrid-v1"`, `interface_version == 1`, synchronous `commit(context, port)` of arity 2). It imports the selected provider lazily and raises `TimelineCommitUnavailable` (`code="not_ready"`, 503) when none is installed. It performs **no** reader/render rejection.

The three readers share one projection: `astrid/core/timeline/reader_projection.py` — `translate_media_selectors` (line 62), `reader_view` (line 214), `check_reader_projection` (line 242), raising `ReaderProjectionError` (`code="unreadable_timeline"`, line 35). Render, visualize and Runtime capture admission all consume this one projection, so a single gate covers all three.

### 4.3 Stable refusal vocabulary and envelope

`astrid/sdk/timeline/_commit_errors.py` defines the closed sets the fixtures must pin:

- `_INVALID_REASONS` (14): `ambiguous_ref`, `capture_mismatch`, `idless_list_address`, `invalid_commands`, `invalid_document`, `invalid_edit_command`, `invalid_path`, `invalid_steps`, `managed_closure_write`, `outside_closure`, `previous_value_mismatch`, `unsupported_operation`, `unsupported_operation_version`, `unsupported_version`, plus the `invalid_*`/`unsupported_*` prefix rule in `is_invalid`.
- `_REFUSED_REASONS` (5): `head_busy`, `history_unavailable`, `idempotency_mismatch`, `not_pristine`, `stale_head`.
- `_HINTS` / `_COMMANDS`: the per-reason `hint` and `suggested_command` strings.

Envelope fields (`_details`): `status`, `reason`, `code`, `path`, `hint`, `suggested_command` (+ `conflicts`, `invalid` where applicable). The same envelope appears on the wire — `conformance/responses/commit_conflict_409.json` carries `status="refused"`, `reason="stale_head"`, `suggested_command="timeline show"`.

Readable wording is a second, frozen contract (`_commit_wording.py`): `_STATUS` maps `invalid`/`conflict`/`refused`; `_REASONS["unreadable_result"] = ("Render and visualize could not open the timeline after this edit; nothing was committed", "Select clip media through a registry asset (clip.asset), then commit again.")`.

### 4.4 The frozen cross-engine conformance cases

Plan 102 `TE-1` freezes these as the differential corpus. Each row names the planted input, the expected refusal and the source/test that already pins it.

| Id | Planted input | Expected result | Anchor |
| --- | --- | --- | --- |
| **R1** | Clip selects media by `media_id` only; registry has no matching asset | `ReaderProjectionError` — `unknown key 'media_id'` | `reader_projection.translate_media_selectors(strict=False)` + `check_reader_projection`; test `test_unresolvable_selector_is_left_for_the_strict_check` |
| **R2** | Clip `asset = "missing-asset"` (not a registry key) | `reason="unreadable_result"`, `status="invalid"`, message contains `missing-asset` and `Nothing was committed` | `reader_problem` non-`None`; test `test_commit_gate_refuses_a_result_no_reader_can_open` |
| **R3** | Registry `meta` is non-object, or carries an unknown key | `RuntimeErrorBase` with `details['reason'] == 'unreadable_result'`; store `iterdump()` unchanged | test `test_registry_meta_projection_does_not_admit_invalid_registry` (`invalid-meta`, `unknown-registry-key`) |
| **R4** | Baseline × candidate readability matrix: readable→readable (**accept**), readable→unreadable (**refuse**), unreadable→unreadable (**accept**), unreadable→readable (**accept**) | Accept/refuse exactly as stated | `_check_readers` "never makes it worse" rule; same test, lines 342–344 |
| **R5** | Single `timeline.duplicate` whose source is unreadable, copied to a readable destination | **Accept** (a copy is as readable as its source) | `commit.py` 1549–1555 |
| **R6** | Commit that turns a readable timeline unreadable | Refusal wording `headline` starts "Render and visualize could not open the timeline", `fix` mentions `clip.asset` | test `test_commit_gate_refusal_has_readable_wording`; `_commit_wording._REASONS` |
| **R7** | Unreadable result reached via `PATCH` on the canonical document | Refused; no store mutation | `test_headless_root_mirror_effects.py` line 198 |

A cross-engine implementation passes R1–R7 only if it admits and refuses **exactly** these — with the same `reason`, `status` and `path` (the wording is human-facing and may be reformatted; the machine fields may not).

### 4.5 Existing focused tests that pin §4 (reuse, do not rewrite)

| Repository | Test | Pins |
| --- | --- | --- |
| astrid-agent | `tests/sdk/test_timeline_reader_roundtrip.py::test_unresolvable_selector_is_left_for_the_strict_check` (306) | R1 |
| astrid-agent | `…::test_commit_gate_refuses_a_result_no_reader_can_open` (320) | R2, R4 |
| astrid-agent | `…::test_commit_gate_refusal_has_readable_wording` (347) | R6 |
| astrid-agent | `…::test_commit_gate_view_matches_what_render_reads` (356) | Reader view == render view |
| astrid-agent | `tests/editing_conformance/test_headless_root_mirror_effects.py::test_registry_meta_projection_does_not_admit_invalid_registry` (189) | R3, R7 |
| astrid-runtime | `tests/test_visual_seam_admission.py`, `tests/test_visual_seam_shared_cases.py` | Boundary vectors byte-for-byte; historical pinned closure digest-verified |
| astrid-runtime | `tests/test_recorded_responses.py` | Recorded refusal responses (see §5.2) |

## 5. Runtime-side negatives (task / lease / custody / transport)

### 5.1 Lease and custody conformance — `tests/test_a5_runtime_conformance.py`

| Test (line) | Planted fault | Expected |
| --- | --- | --- |
| `test_a5_crash_reclaim_fences_old_attempt_and_publishes_new_output` (88) | Leased attempt crashes; successor reclaims | Old attempt fenced; new output published |
| `test_a5_expired_attempt_requires_owner_cede_before_successor_and_stale_fence_is_rejected` (128) | Expired attempt; stale fence used | Owner cede required; stale fence → `LeaseError` |
| `test_a5_duplicate_publish_is_single_writer_and_idempotent` (187) | Duplicate publish | Single writer, idempotent |
| `test_a5_large_synthetic_output_is_hashed_staged_and_promoted` (228) | Large output | Hashed, staged, promoted |

### 5.2 Recorded transport negatives — `conformance/responses/*.json`

| Case | Request | Status / code |
| --- | --- | --- |
| `invalid_cursor_400` | `GET /v1/events?cursor=not-a-cursor` | `400` `invalid_request` |
| `validation_error_422` | `POST /v1/tasks` with empty `capability_id` | `422` `validation_error` |
| `not_found_404` | `GET /v1/tasks/task-does-not-exist` | `404` `not_found` |
| `commit_conflict_409` | Timeline commit from a stale head | `409` `conflict`, `reason="stale_head"`, `status="refused"` |
| `retired_route_410` | Legacy timeline write | `410` `retired_route`, `reason="timeline_commit_required"`, replacement `POST …/commit` |

Pinned by `tests/test_recorded_responses.py`: `test_every_case_is_committed_and_nothing_else`, `test_rerecording_is_byte_identical_to_committed_responses`, `test_committed_files_have_the_documented_shape`, `test_unnormalized_bodies_satisfy_their_contract_schema`, `test_recorded_retirement_and_canonical_conflict_are_distinct`, `test_product_client_preserves_recorded_errors`.

The `retired_route_410` / `commit_conflict_409` pair is the "distinct refusal kinds" witness: a **retirement** (route gone) and a **canonical conflict** (stale head) must remain distinguishable at the client.

## 6. Exact proof commands (recorded for the future run — **not executed here**)

For the R19 proof run once the branches are cut and the lane admits work, from the pinned checkouts:

```bash
# astrid-runtime @ 889a4159 — black-box reference + transport/custody negatives
python3 -m pytest tests/test_second_client_e2e.py tests/test_contract_fixtures.py \
  tests/test_recorded_responses.py tests/test_a5_runtime_conformance.py -q

# astrid-runtime — visual seam boundary vectors
python3 -m pytest tests/test_visual_seam_admission.py tests/test_visual_seam_shared_cases.py -q

# astrid-agent @ 895d7695 — reader-dependent rejection (the §4 freeze)
python3 -m pytest tests/sdk/test_timeline_reader_roundtrip.py \
  tests/editing_conformance/test_headless_root_mirror_effects.py -q
```

The bar is **no new failures by test id** against the pinned baseline; the reader-rejection cases (R1–R7) must be green on the frozen tuple and must not be edited, skipped or loosened to pass.

## 7. Drift, dispositions and handoff

### 7.1 Numeric drift recorded

- The [R19 Ruling](../../../releases/19.md#rulings) cites the rejection site as `commit.py:1065-1106,1557`. At `895d7695` the two functions together still span **1065–1106** (`reader_problem` 1065–1087; `_check_readers` 1090–1106), so the range holds; only the call site moved — it is **1556** here, not 1557. `NF-1` flagged "re-resolve `commit.py` rejection line ranges at `895d7695` before `102 TE-1` fixtures"; this record is that re-resolution. **Freeze by symbol name and reason code, not by line number.**
- `reader_problem` deliberately omits the Node appearance-normalization subprocess (`normalize_appearance=False`) so the gate stays in-process — a fixture must not depend on appearance normalization.

### 7.2 Dispositions

- §3 black-box reference: **reuse** `conformance/*` and the four runtime suites unchanged; no new harness.
- §4 reader rejection: **freeze** R1–R7 as the cross-engine corpus; **keep** the existing agent tests as their executable form.
- §5 runtime negatives: **reuse** the four `a5` cases and the five recorded responses.
- No test is edited, skipped or weakened to produce this record; none was executed.

### 7.3 Open items (unchanged, owner-facing)

`NF-1` §10 `D1–D4` remain open owner calls and are **not** decided here. `NF-3` carries the §3.1 step-8/step-10 batched edit seam and the machine-level handoff boundary; `RS1` reviews the contract/ownership before implementation.

### 7.4 Handoff

- **→ Plan 102 `TE-1`:** §4 R1–R7 are the reader-dependent rejection fixtures to freeze cross-engine; §4.2 fixes the rejection **site** (agent commit admission), not the Runtime provider seam.
- **→ Plan 103:** run §3 and §4 as the conformance baseline; do not re-derive a weaker suite.
- **→ Plan 106:** the source identities here extend `FI-1`'s tuple; feed any drift back asynchronously (non-blocking).

## 8. Authority and limits

Read-only, records only, `$0`. **No** product change, probe, GPU, paid provider, test execution, write cutover or migration was performed to produce this record. R19 ships **no** implementation of the protocol; the atomic Rust+WASM cutover (`130 AOT-6` + `102 TE-2+`) is Release 20. `tasks.md` is not ticked; Plan 100 `Status` stays `queued`. Nothing here authorizes code.
