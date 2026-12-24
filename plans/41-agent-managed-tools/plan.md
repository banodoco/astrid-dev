# 41 — Agent-created tools that stay maintained

**Project:** Agent-created tools that stay maintained

**Goal:** Let an agent add a creative tool using established pack/extension contracts, test it on real work and maintain it through changes without overriding the creator's control.

**Status:** done

**Owner:** molten-workspace-orchestrator

**Target milestone:** 0.3

**Estimate:** None left.

**Waiting on:** —

**Start:** [Astrid development skill](../../agent/start.md) and [shared run contract](../../agent/shared/run-contract.md). [Inputs](inputs.md) · [Tasks](tasks.md). The [catalog](../index.md) owns priority, status and owner.

**Vision gaps:** [LS-005 — Agent-created tools that stay maintained](../../vision/gaps/LS-005-agent-managed-tools.md) (primary).

## Goal and scope

Let an agent add a creative tool using established pack/extension contracts, test it on real work and maintain it through changes without overriding the creator's control.

**Included:** Agent author/adapt/verify/test/update proposals, version tracking, compatibility checks and safe rollback for creator-approved tools.

**Draft refinement (26 November 2026):** The agent can modify a supported existing tool through declared extension slots and behaviors, create a whole new React/TypeScript creative tool with optional Python/backend capabilities, and open or select it as an alternative view of the same authoritative resource. Make this a genuine live creative workflow: edit scoped source, compile/test, preview, register, activate within the creator's established trust/grant scope, modify again while in use, and restore the prior working version. The normal route does not require a Rust rebuild, base app rebuild or page reload. If an incompatible change needs a scoped backend restart or explicit migration, surface it truthfully. Default creative views should progressively use the same public extension contracts, not privileged private access; the first witness is one independently authored alternate view, not conversion of every built-in tool. No extension may create a second authority for a timeline, canvas, database or resource history. See [native foundation design](../100-language-independent-foundation/architecture.md#agent-authored-tools-and-replaceable-default-interfaces).

**Boundary:** No silent arbitrary code execution or unchecked self-updates; reuse trusted pack installation and authorization. Respect Plan 78's existing trusted local authoring scope and digest-pinned render behavior; do not present it as a sandbox. New grants/trust elevation require approval, untrusted code needs the independently reviewed isolation/bridge owned with Plan 15, and ordinary open/arrange operations remain Plan 46. Plan 100 owns the resource/operation boundary, Plan 101 local/hosted delivery, Plan 47 demanding pack qualification and Plan 57 extension state/migration policy. No competing pack manager.

## Owner amendments (19 Dec 2026)

The founder's amendments make the loop uncoupled and low-ceremony; where they differ they **supersede** the "proposed activation" and per-edit approval wording above. The outcome, the LS-005 acceptance and the 41-1…41-5 order are preserved.

1. **Unwelded dynamic tool host.** The host that mounts an agent-authored tool is **not welded to the App bundle**: a compatible frontend edit hot-swaps with **zero App bundle coupling, zero App re-render and zero App restart**, through **one content-addressed tool admission and loading path backed by one manifest authority** (the Plan 78 digest-verified compiled-ESM loader), not the App's two pipelines. Only a genuinely incompatible change (Rust/native, or a scoped backend restart or migration) surfaces that truthfully; it is never the normal route. The App mounts one stable host seam.
2. **One-step live loop, low ceremony, inside existing grants.** The normal loop is **edit → verify → atomic swap**, with **automatic rollback on crash**, all inside the creator's already-granted trust scope: no per-edit approval, no relaunch, no extra ceremony. A swap is atomic — the previous working tool stays live until the new one mounts cleanly, and a failed build or mount reverts automatically. **Heavy ceremony — an explicit approval — triggers only when a tool requests a brand-new capability or permission**; new grants and trust elevation stay with [Plan 15](../15-openshell-safe-execution/plan.md) and the reviewed bridge. **Swap only when the artist is not mid-drag or mid-tweak, and preserve their parameter values across the swap** — a hot swap never resets a slider the creator just set.
3. **Generation-scoped abort on the host.** Each activation carries a **generation token and an `AbortSignal`**; rolling back or superseding a crashing tool automatically disposes that generation's listeners and timers and rejects any late callback whose token is stale. The agent never hand-writes teardown, and a stale-generation callback can never write into the live tool.
4. **R19 witness is one trusted-local Plan 78 witness (Gemini Helium).** Release 19 proves the loop on the single trusted-local [Plan 78](../78-live-custom-element-editing/plan.md) pack-authoring witness — no sandbox, digest-pinned render. The hosted delivery ([Plan 101](../101-native-astrid-application/plan.md) and [Plan 47](../47-pack-stress-tests/plan.md)) and the Plan 15 backend execution-elevation paths are **deferred to Release 20**: card 41-5 is rescoped for R19 to the local witness, and 41-5's cross-repository and hosted rows are marked deferred and gate no R19 acceptance.
5. **One host, one admission path (Astra codebase ground truth).** The host seam already exists twice; R19 **unifies the App's two existing pipelines onto one content-addressed admission and loading path (Move B)**, rather than inventing a third or keeping both: `astrid-app/src/tools/video-editor/runtime/admittedElementLoader.ts:8-12` loads a [Plan 78](../78-live-custom-element-editing/plan.md) digest-verified compiled ESM, while `astrid-app/src/tools/video-editor/runtime-components/DynamicComponentRegistry.ts:73-92` compiles source in place. In-place edits currently do not refresh live because the Agent caches element roots by timestamp (`astrid-agent/astrid/core/element/registry.py:327-346,502-505`); fixing that cache is what makes `edit → verify → atomic swap` refresh the live tool with no App restart.

6. **Containment is owned, not deferred (Gemini 4 Neon's Molten failure-containment blind spot).** A failed agent-authored extension must never strand the creator: **UI error boundaries plus a 1-click safe-mode revert** are an **owned Plan 41 exit gate** for the scoped-grant auto-swap, not a downstream follow-up ([liquid-software pillar](../../vision/pillars/liquid-software.md#real-time-functionality)). The atomic swap's automatic rollback is the first line of defence; the host error boundary plus the one-click revert restore the last known-good tool — and layout — even when a crash escapes it, without an App restart or lost project state.

**Move B — one admission and loading path (owner, 19 Dec 2026).** The App must not run two tool pipelines. Plan 41 migrates **every** `DynamicComponentRegistry.ts:50-119` consumer onto the unified content-addressed loader over one manifest authority — the batch admission, schema lookup and built-in precedence call sites Opus found in live `astrid-app`: `DynamicEffectRegistry.ts:7`, `DynamicSequenceRegistry.ts:12`, the mount site in `effects/index.tsx:102`, and the **DB-stored user effect/sequence source** loaded at `sequences/registry.ts:274` (stored user source moves onto the unified loader, not just built-ins) — and **DELETEs `DynamicComponentRegistry.ts`** as a Plan 41 exit criterion through the retirement ledger, not by keeping a compatibility shim. Thin runtime projections stay: live HMR and exactly-once disposal (`runtime/clipTypeRegistrationService.ts:7-9`), provider-scoped subscriptions (`ClipTypeRegistry.ts:158-170`) and Python discovery/cache invalidation (`astrid-agent/astrid/core/element/registry.py:161-191,320-330`); the registries are **not** collapsed into one god-object. Canonical statement in [Release 19's Rulings](../../releases/19.md#rulings).

**Cross-plan ruling.** There is **one `⌘Z` timeline undo stack**. A tool rollback is a **1-click version revert**, not an undo-stack entry, and layout has no stack of its own; so reverting or rolling back a tool never undoes a timeline edit or a layout change, and `Cmd+Z` never resurrects a broken tool. The canonical statement is in [Release 19's Rulings](../../releases/19.md#rulings).

## What this builds on

[Plan 06 packs](../06-packs/plan.md), [Plan 17 extension points](../17-vibecomfy-extensibility/plan.md), [Plan 78 live custom-element editing](../78-live-custom-element-editing/plan.md) and [Plan 100 shared contracts](../100-language-independent-foundation/plan.md). These are foundations to verify at current source revisions, not proof of a deployed result. Prefer reusing them over inventing another runtime or state owner.

## Proposed sequence

1. Identify missing agent-facing operations in current pack authoring, tests and updates.
2. Implement narrow create/adapt/test/preview and proposed activation using existing extension interfaces.
3. Track dependency versions and propose tested repairs when upstream changes.
4. Demonstrate initial tool creation, real creative use and a clean automatic rollback (no forced breaking-update or refusal demo).
5. Prove an agent-authored entire React tool and a supported extension/alternate view over an existing real resource, with live update, Plan 46 open/bind, preserved canonical history and return to default; coordinate local and hosted witnesses with Plans 101/47.

## Interfaces and handoff

Before product work, pin actual accepted base/donor revisions, implementation owners and dependencies. Consume existing pack/component/project contracts; produce a tested contract or working artifact and link exact product PRs. Never infer authorization from a draft.

## Completion

Demonstrate initial tool creation, real creative use and a clean rollback. A real user requests a lighting or character tool; the agent extends an existing view, authors a complete tool with typed capability, opens it, modifies it live, switches to/from a compatible alternate resource view, and reads back the same project/revisions. A broken build or mount retains the working version; denied or broadened capability cannot silently activate; no main app/Rust rebuild for compatible frontend edits. Record actual installed local/hosted evidence, trust limits and failure cases. Record integrated candidate identity, real creator/agent outcomes and meaningful negative cases. Completion does not automatically close the associated vision gap.

**Containment exit.** Done only when a deliberately crashing or hanging agent-authored tool is contained by the host **error boundary** and the artist restores the last working version in **one click (safe-mode revert)** — no App restart, no lost project state — proven on the same single trusted-local [Plan 78](../78-live-custom-element-editing/plan.md) witness. A failed extension never strands the creator ([liquid-software pillar](../../vision/pillars/liquid-software.md#real-time-functionality)).

**Move B exit.** The unified admission and loading path is done when `DynamicComponentRegistry.ts` is deleted and **every** consumer — `DynamicEffectRegistry.ts:7`, `DynamicSequenceRegistry.ts:12`, `effects/index.tsx:102` and the DB-stored user effect/sequence source at `sequences/registry.ts:274` — runs on the one content-addressed loader over one manifest authority, with the thin HMR/disposal, subscription and Python-discovery projections described in the Owner amendments preserved.

**Authorization:** Draft, unassigned, queued. Starting it is the lane's ordinary go under the [run contract](../../agent/shared/run-contract.md), not a separate owner-decision gate; the focused checks stay.

**Completion evidence:** sanctioned records close under Lead DECISION `R19-MW-41-COMPLETE-RECUT-ROUTE` ([#5141/8039060359](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8039060359)); product code landed on `release/19/main` as [banodoco/astrid-app#559](https://github.com/banodoco/astrid-app/pull/559) (`873cd0195573016df0c0d14215a02a43922a3372`) and [banodoco/astrid-agent#1041](https://github.com/banodoco/astrid-agent/pull/1041) (`de7ae908aa0a4c2d15ef8ae2eea185c374dc7007`); all `R`/`RS1` rows closed with recorded verdicts (`#5500`); the `plan complete` transition still refuses only on the `scripts/otto_dev.py:7853-7877` recut-ancestry requirement — a clean `git cherry-pick -x` recut (`#559`) cannot preserve the pre-recut `851d235bde` commit ancestry that check demands — so closure is recorded here.
