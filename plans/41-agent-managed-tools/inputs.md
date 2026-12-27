# Inputs — Agent-created tools that stay maintained

[Plan](plan.md) · [Tasks](tasks.md)

**Run start:** Lane [molten-workspace](../../releases/19/briefs/molten-workspace.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); starts after Plan 24's component/slot definition (Move B), with no engine freeze. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

## Planning evidence

**Scope decision:** Accepted — the owner accepted Plan 41's scope, its Founder Amendment (unwelded dynamic host, one-step live loop inside existing grants, generation-scoped abort, R19 = the single trusted-local [Plan 78](../78-live-custom-element-editing/plan.md) witness), Move B (`DynamicComponentRegistry.ts` deletion), the containment exit and the early-start go across 19–20 Dec 2026 ([Release 19 Rulings](../../releases/19.md#rulings), PR #5144; [lane brief § Standing rulings](../../releases/19/briefs/molten-workspace.md)). Accountable owner: the lane orchestrator, `molten-workspace-orchestrator`, under the lane brief.

**Prior art:** [Plan 06 packs](../06-packs/plan.md), [Plan 17 extension points](../17-vibecomfy-extensibility/plan.md), [Plan 78](../78-live-custom-element-editing/plan.md) (trusted local pack source, digest-pinned revision, compile/admit and live edit, not general sandbox). App source observation at `cc1d48f0`: `DynamicComponentRegistry` compiles source in place with subscriptions and async registration, while `admittedElementLoader` loads a Plan 78 digest-verified compiled ESM; the Agent's Python element registry caches element roots by timestamp. [Shared architecture](../100-language-independent-foundation/architecture.md#agent-authored-tools-and-replaceable-default-interfaces) records requirements and ownership.

**Approach:** Accepted — unify the App's two existing tool pipelines onto the Plan 78 content-addressed admission and loading path over one manifest authority (Move B), deleting `DynamicComponentRegistry.ts` rather than inventing a third or keeping both. The mounted tool hot-swaps with zero App bundle coupling, re-render or restart inside existing grants; a generation token plus `AbortSignal` disposes a superseded generation, and a bad build or mount reverts automatically. The R19 witness is the single trusted-local Plan 78 pack-authoring witness; hosted delivery (Plans 101/47) and Plan 15 execution-elevation defer to Release 20.

**Challenge:** Not needed — no separate challenge before row `RS1` of [tasks.md](tasks.md), which performs the independent check under the [run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries): this is agent-authored code admission with cross-repo risk (the App loader plus the Agent's element cache), and the check (source identities, the two-pipeline inventory, alternative reuse and deletions, dependency and ownership map, overlap with accepted plans, and negative/refusal proof) is owed there. This author is not an independent reviewer.

**Proof and limits:** Accepted — verified live bases at dispatch (23 Dec 2026): `banodoco/astrid-app` `release/19/plan-41` @ `e7ad73e88d` (cut from `release/19/plan-24`, which holds Plan 24's component/slot definition), `banodoco/astrid-agent` `release/19/plan-41` @ `895d7695`. Success, refusal and recovery are the plan's `## Completion` (real create/adapt/use/rollback; a denied capability refuses; a crashing tool is contained by the host error boundary and restored by a one-click safe-mode revert), proven on the trusted-local Plan 78 witness; no hosted or Plan 15 path claims R19 acceptance.

**Review rounds:** RS1 at most 1 round on the author/test/update boundary and trust scope, then R at most 2 rounds on the integrated result (total at most 3). (`release-19-lead` delegated recording, 21 Dec 2026; matches the owner's recorded Release 19 cap `RS1<=1, R<=2` and the [lane brief § Reviews](../../releases/19/briefs/molten-workspace.md).)

**R19 witness tuple (re-pinned 26 Dec 2026):** `astrid-app` `release/19/main` @ `1b0933371d` · `astrid-agent` `release/19/main` @ `d459c13c` · `astrid-runtime` `release/19/main` @ `fb305cc0`; Plan 41's product code is landed on this tuple, which the lane's freeze witness runs on — see the [molten witness run-sheet](../../releases/19/evidence/molten-witness-run-sheet.md) (release-19-lead DECISION `R19-MW-WITNESS-PREP`, 26 Dec 2026).

**Readiness:** 2026-12-23 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; [x] plan branches open at the pinned bases (`astrid-app release/19/plan-41 @ e7ad73e88d`, `astrid-agent release/19/plan-41 @ 895d7695`) with card `41-1` as the first dispatch; sources sha256:fbc229d5eee496f2845fb7f9ab3e220d78c87bd1c791d302dd0902693f55ce68
## Owner decisions

Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)).

- **D1 Scope, Founder Amendment, Move B and the containment exit.** Decided 19–20 December 2026: Plan 41's scope, its unwelded one-step host loop, the Move B unification (deleting `DynamicComponentRegistry.ts`), the owned containment exit and the early-start go are accepted. Source: [Release 19 rulings](../../releases/19.md#rulings); PR #5144; [lane brief](../../releases/19/briefs/molten-workspace.md) § Standing rulings; plan.md § Owner amendments 1–6.
- **D2 R19 review cap.** Recorded 21 December 2026: `RS1` at most 1 round on the author/test/update boundary and trust scope, then `R` at most 2 rounds on the integrated result; recording delegated to `release-19-lead`. Source: [Release 19 rulings](../../releases/19.md#rulings); [lane brief](../../releases/19/briefs/molten-workspace.md) § Reviews.
- **D3 Hosted delivery and execution elevation deferred.** Decided 19 December 2026: hosted delivery (Plans 101/47) and the Plan 15 execution-elevation paths defer to Release 20 and gate no R19 acceptance. Source: plan.md § Owner amendments 4–5.

## Source identities

At execution record actual App, Agent, Runtime, Hivemind and astrid-dev SHAs as applicable. Do not treat these proposed links as verified implementation readiness.
