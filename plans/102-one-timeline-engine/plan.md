# One native timeline engine

**Project:** One native timeline engine

**Goal:** People and agents make the same timeline edits through the editor, Python SDK or CLI using the independent open timeline semantic engine, with one authoritative Runtime commit path, responsive previews and dependable history.

**Status:** active

**Owner:** timeline-integration-orchestrator

**Target milestone:** 0.3

**Estimate:** Provisional 15–25 human engineering days (3–5 five-day weeks; central estimate 20) for product edit-provider cutover and qualification. Replaces the prior 30–60 day estimate: the production Rust+WASM core is built here as `TE-3a` over Plan 129's open format specification, schema and conformance corpus; see [Shared end-state and ownership](../129-open-creative-documents/end-state.md).

**Waiting on:** Plan 100's reviewed authoring seam; Plan 129's accepted open format specification, schema, conformance corpus and Python reference oracle; Plan 130's reviewed mapping and staged integration candidate for cutover; independent scope review and release base; pin accepted Plans 63/75/76/77/89 and Plan 88 reference.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [LS-006 — Independent creative foundation](../../vision/gaps/LS-006-independent-creative-foundation.md) (primary) · [Safe user control](../../vision/gaps/F-002-safe-user-control.md) (supporting) · [Sustained creative work](../../vision/gaps/AA-001-sustained-creative-work.md) (supporting)

**Contributes to closure:** LS-006: E3: one deterministic timeline semantics and canonical commits.

**Delivery lane:** [Release 19 · timeline-integration](../../releases/19/briefs/timeline-integration.md). Prepared for planning. The lane brief controls launch and the task table records dependencies.

## Outcome and scope

**Draft proposal — owner agreed the native foundation direction on 26 November 2026 and requested the 2026-12-09 cross-plan revision. Detailed scope, architecture review and the integration base remain pending. No implementation authorized.**

Deliver product editing over **one production Rust+WASM semantic core that Plan 102 alone builds** (`TE-3a`, Release 20). [Plan 129](../129-open-creative-documents/plan.md) owns the **open format specification, schema and conformance corpus** — its Python CLI is strictly a spec/test reference oracle, **not a runtime engine** — so general-purpose time/rounding, composition evaluation, validation and typed operations are specified and conformance-tested there and implemented once, here. This project owns Astrid's authoritative edit-provider integration: map product command batches and dependency closures to the shared engine, compute or verify a deterministic candidate, apply product-specific admission/intent and inverse/history requirements, and retain Runtime's permission, conflict, idempotency, atomic revision, receipt and event semantics. Plan 130 owns the legacy/open document mapping, persistence representation migration, read/inspection and renderer adapters. [Shared end-state and ownership](../129-open-creative-documents/end-state.md) records the proposed boundary and handoff.

Python SDK/CLI/MCP and React/TS SDK submit the same typed batch (project/timeline IDs, expected revision, idempotency and authority context). The authoritative Runtime commits; the shared engine is pure and must not own storage, grants, app workflow or provider calls. **Move A — one Rust+WASM semantic core:** the engine is **one portable Rust semantic core**, native in Runtime/CLI and compiled to **WASM for speculative local preview in the Browser**, over one reviewed coarse-grained ABI. This is not a language-conditional choice: there is no second kernel, no second writer and no per-clip IPC requirement. Browser optimistically updates and reconciles authoritative outcomes, not a separate implementation of editing rules. **Plan 102 (`TE-3a`) is the sole builder of this production core;** Plan 129 supplies only the open format specification, schema and conformance corpus, its Python CLI remaining a spec/test reference oracle. Preserve existing editable fields and behavior, including open extension payloads, shot identity, status, custom elements and renderer inputs. Product-specific commands not expressible in the shared vocabulary must explicitly decompose, use a documented extension or raise an upstream compatibility issue.

**R20 deletion exit gates (Move A).** Release 20 deletes the competing timeline implementations only after **differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures** holds: delete the competing timeline mutation semantics in `astrid-app/src/tools/video-editor/lib/timeline-mutation-engine.ts:175-211,266-271` (retaining thin preview delegation, uploading-clip preservation and editor metadata); delete timeline mutation dispatch in `astrid-app/src/tools/video-editor/runtime/element-adapter.ts:212-385` (retaining mounted-editor authority and element catalog operations), keeping `timeline-domain.ts:368-372,505-520` strictly for read-only shot-view and shader App projections; and delete the Python timeline mutation semantics in `astrid-agent/astrid/sdk/timeline/commit.py` (retaining thin provider I/O, inverse-pin provenance, dependency hydration and ancestry verification at `:169-172,302-305,448-452,675-678`). These deletions run through Plan 130's AOT-7 retirement ledger, not as Release 19 work; the canonical statement is in [Release 19's Rulings](../../releases/19.md#rulings).

Reuse Plans 63/75/76/77/88/89 and Plan 18 behavior and timings. Preserve approved conflict/undo semantics and never weaken copy/compare bounds; profile current candidate and measure real commands/saves. Retire duplicate deterministic rules only after **differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures**; leave Remotion, FFmpeg and dynamic custom rendering in their appropriate services.

Out: a second generic timeline engine beyond the one core built here, legacy document migration or renderer adapter work (Plan 130), all workspace DB authority (Plan 103), a new video renderer, full new editor, rewriting every creative pack, generic timeline semantics for music/3D before requirements exist.

## Existing work and decision

Runtime dynamically loads astrid.sdk.timeline.commit.create_runtime_commit_service; RequestCommitPort mediates in-process Python access, Agent commit.py implements renderer-independent editing. Existing contract/commit-v2 and schemas record rich acceptance/undo/closure semantics. Plan 89 reported copy/compare costs on a historical candidate; Plan 81 found fast individual runtime requests but slow total commands. Optimize algorithms and process reuse independently of language; see [architecture](../100-language-independent-foundation/architecture.md). See [inputs](inputs.md#planning-evidence) for alternatives, review limits and outstanding owner decisions. This is not an authorization to alter accepted existing projects.

## Sequence and readiness

Pin actual supported command/commit schemas and accepted reference, capture deterministic vectors and heavy timeline fixture; consume Plan 129's open format specification, schema and conformance corpus (its Python CLI as the spec/test reference oracle) and Plan 130's reviewed mapping; review the product command/transaction adapter; implement provider and client-preview integration in bounded slices; differential test before swapping the reference provider. Start TE-1 after AOT-1 and the reviewed Plan 100 interface, alongside Plan 130’s mapping. TE-2 waits for AOT-3. TE-4a and TE-4 consume the AOT-4/AOT-5 candidates. TE-5 supplies the integrated edit and performance receipt to AOT-6 after R. Coordinate final old-path deletion with AOT-7. Plan 103 consumes the proven shared engine and product commit boundary for future authority work; no independent DB writes from bindings. The [task outline](tasks.md) is not a dispatch packet. Release 19 placement is recorded. Product bases and run authority remain pending. Re-estimate after the first bounded evidence slice.

## Interfaces and handoff

Consumes Plan 100 authoring boundary, pinned Agent edit-command schema, Runtime timeline-commit contract, timeline-schema package and corpus from Plans 63/75/76/77/88/89. Also consumes Plan 129's versioned open format specification, schema, conformance corpus and operation/evaluation oracles (its Python CLI as the spec/test reference oracle), and Plan 130's approved mapping and staged migrated candidate. Produces Astrid commit-provider adapters, deterministic product command fixtures, wired Python/TS clients and reconciled previews, reference-provider parity receipts and installed save/preview/render evidence. Hand TE-5 candidate and proof to Plan 130 AOT-6. Plan 103 consumes the exact shared library version and commit coordinator contract.

## Completion

- Python SDK, React editor and direct typed client apply identical command corpus against independent roots; compare authoritative projection, revision, inverse/undo, frame/time rounding, nested composition, extension preservation and renderer input/readback. Include real representative timeline edits and render evidence.
- Invalid/stale/conflicting edits return documented outcomes; permission denied, crash during commit, retry with same key and concurrent disjoint writes preserve existing guarantees. Preview has no authority to commit.
- Heavy timeline benchmark records current baseline and candidate, median/tail end-to-end edit/save plus CPU/memory and history growth; no regression against accepted Plans 75/86/89 gates. Do not promise a speedup solely from Rust.
- Cross-language fixtures catch planted rounding or validation drift; generic semantics are defined by Plan 129's open specification and conformance corpus and implemented once in this plan's Rust+WASM core, with no second authoritative edit path after cutover. Retire only proved redundant product edit paths after differential equivalence against the frozen `TE-1` reader-dependent rejection fixtures (the R20 deletion exit gates); coordinate representation retirement with Plan 130. Existing undo/restore/custody tests remain meaningfully covered.

Scope completion is contribution to LS-006, not automatic gap closure; qualify the integrated release separately and record limits.
