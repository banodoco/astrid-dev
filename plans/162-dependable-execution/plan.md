# Dependable Execution Across Astrid

**Project:** Dependable Execution Across Astrid

**Goal:** On the revisions this record pins, a creator's non-render journey — a helper launch, a warm browser or frame-owner lease, a post-edit comparison, a task they are watching, or an opt-in warm generation — completes or stops with one honest, evidenced outcome, and no journey is quietly downgraded to look green.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD — conditional per submitted case: about 8–13 engineering days in total **if** every phase is activated, plus the D3 comparison and ruling. Nothing is scheduled and the cards are not all implemented.

**Waiting on:** the Lead's base decision for the shared execution package; a confirmed failure per submitted item; the owner's D1–D5.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision gaps:** [Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary).

## Outcome and scope

**The story.** The managed render is one consumer of Astrid's execution and custody machinery, not the only one. A creator also watches the same machinery from outside a render: a helper spawned beside an ordinary task, a browser or frame-owner kept warm between tasks, a comparison after an edit is saved, a task they are following in the SDK, CLI, MCP tool, chat or App, and an opt-in warm generation. Where one of those journeys fails for the same reason the render path failed, the creator deserves the same honesty: the journey either works or it stops with a reason, and it never reports success it cannot prove.

**In code.** The failures this project would repair live in the shared execution package (`astrid-agent/astrid/core/execution/*`) and the runtime protocol services the render path also uses. **An item becomes work only after its own supplied failure is confirmed on the pinned pair** ([tasks.md](tasks.md), `EX-1`) **and the owner activates it** (D1). Inventory alone opens nothing.

**Scope is the submitted case, and not all at once.** The seven cards are a programme, not a batch: **the scope is whatever a submitted report supplies** — EX-1 validates only those items, an item with no confirmed failure is a recorded disposition and never a finding, and a case that needs only EX-4 closes on EX-4's own files, with no other reproduction, plan or module required. An activated case is worked and the rest are recorded as unactivated, never dropped and never assumed fixed. Indicative effort, conditional on activation — reproduction and pin record about 1–2 days; helpers about 1–2; warm browser and lease disposal about 2–3, plus the D3 comparison and ruling, which are mandatory before any lifetime change; the post-edit comparison and its retry about 1–2; cross-surface reconciliation parity about 1–2, plus the App leg on its own runner; opt-in generation and the Wan controls about 1–2; acceptance about 1. **This project writes no pin file and re-pins nothing:** `EX-1` records the pins read-only.

**Boundaries.** Not the render path: [Plan 161](../161-managed-render-recovery/plan.md) owns the managed macOS render, its pin writer on its own plan branch, its stage oracles and its review rounds, and this project repairs none of them and claims no pin-writer role of its own. Not new process-ownership machinery: [Plan 163](../163-process-ownership-architecture/plan.md) is the only home for that, and no card here presupposes it. **Cross-cutting issues are never fixed inside a journey card** — a shared contract, lifetime or ownership change is activated separately, on its own reproduced failure and an explicit owner ruling (D4); until then the affected path is **held**, never weakened. No card here repairs an F55 timing guard or resolves a `#6795` worklist item.

## Existing work and decision

The source is the public [#6795 worklist](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8255542500): its tasks 5, 6, 9, 10 and 11 and its browser paragraph are the non-render consumers, kept separate by the [routing ruling](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8252425083), which also states that **no prior plan is assumed to cover F54**.

Retain and extend, do not re-derive: the journeys already fail through code that exists (`astrid/core/execution/reconciler.py`, `warm_hold.py`, `remotion_frame_owner.py`, `astrid/sdk/timeline/check.py`, `astrid/mcp_server.py`), and the existing tests named in [tasks.md](tasks.md) already pin most of the behaviour. The smallest sound approach is **reproduce, then repair the one journey through the operation that already exists on the pinned pair** — no second mechanism, no new convention, no broad audit.

Alternatives rejected, with the reason: **absorb 161's or 163's rows** — duplicates two live records; **route each consumer to its existing plan holder** — no plan owns the post-edit comparison and the worklist names no holder for the whole journey set; **a sweep plan** — a sweep needs known-failing checks, which is exactly what this project has not yet established, and writing one would be the broad audit that is out of scope; **do nothing** — the routing keeps these findings open and unowned. Full evidence, the challenge decision and the limits are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

`EX-1` **validates the reproduction that arrives** — from an incoming report or the worklist evidence, so nothing here waits for Plan 161 to complete — and records the pin set **read-only**, holding no pin-writer role and competing with no writer; nothing else starts before its evidence exists. `RS1` reads that evidence once, before any production file changes. Then the activated cards run under conditional shared-writer ordering — helpers, warm browser and lease disposal, the post-edit comparison, cross-surface reconciliation parity, and the opt-in generation and Wan controls — followed by `EX-7`'s acceptance of the activated cases and `R`. Cards that share a file are ordered in [tasks.md](tasks.md#shared-writers-and-scheduling-order). Readiness constraints: `$0` CPU fixtures on generated media, public pinned revisions only, no owner project or media, no broad suite. Unresolved: D1 to D5; the Lead's single base decision for the shared package, taken with 161 rather than stacked on it. Reading this plan authorizes nothing.

## Interfaces and handoff

**Consumes** the shared execution and receipt contract that [Plans 54 and 55](../../releases/19.md#rulings) implement behind their own transports (Move D) — holding those plans is not authority over that contract, and the Lead identifies its actual holder — plus the frozen `runtime_protocol/services.py` surface it shares with them. This project **shares files** with Plans 38, 87 and 161; none of them is a dependency of a card here, and where a card's repair would change what they own, the card stops and asks that holder (D4).

**Produces**, per activated journey, a reproduced failure on a pinned pair, the repair through the existing operation, and a receipt naming the exact revisions; plus one parity statement for task state across SDK, CLI, MCP, chat and App. Unresolved compatibility limits: the App surface is not pinned by this record and is identified at dispatch, and the record cites no authorized base of its own. No merge or publication authority.

## Completion

Measurable acceptance, for the submitted case only: on the frozen pinned pair, each **activated** item completes on generated fixtures and runs its own module, and each unactivated item is recorded as a disposition with its reason — an item whose failure does not reproduce is returned to the owner, not counted green and not treated as a finding, and no card passes by finding nothing. Then the negative cases: a failed capture after a save reports the comparison as not captured with the edit applied once; an uncertain lease keeps ownership instead of reporting an end; a task surfaces as unresolved rather than terminal. Limits: fixtures prove code, not macOS; any hosted comparison is a separate owner-named receipt (D3); the App half is proved where it runs. This record carries no release placement, priority, budget or publishing authority.
