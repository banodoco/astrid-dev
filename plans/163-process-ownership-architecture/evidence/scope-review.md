# Scope review — Process Ownership Architecture (Plan 163)

[Plan](../plan.md) · [Inputs](../inputs.md) · [Tasks](../tasks.md)

An independent, read-only review of this **queued proposal**, returned by `ReviewOwnership` on 31 December 2026 against this pack's own files at the planning base, with the claims checked against the Agent and Runtime sources rather than against the plan's summary.

**Verdict: HOLD — queued scope only.** The bounded extension was found appropriate, and no generic supervisor and no unconditional dependency was judged justified. Three blocking findings follow, each with its disposition. The verdict accepts no scope, no start, no budget, no venue and no release placement, and it closes nothing; the fresh independent recheck that read the dispositions in this pack has since returned **ACCEPT on the queued scope only**, recorded at the end of this file.

## SR-1 — circular intake (blocking)

**Finding.** The intake gate required PO-1 to reject a missing disproof while PO-2 — which supplies that disproof — depended on PO-1. Intake must require only the **supported lifetime**, the **supplied reproduction** and the **D1 authorization to investigate**; PO-2 must then demonstrate that the **existing custody primitives and the combined simplest enforceable constraints both fail**, **before** PO-3, and if either route works the evidence is returned without building.

**Disposition — applied.** PO-1 records the supported requirement, the supplied reproduction and the D1 authorization only, names who supplied each and waits on no card in any plan. PO-2 is the disproof of **both** routes — no card after it runs if either works — and PO-3 and everything after it exist only past that disproof. D2 (machinery) gates any production change, and no card asserts a dependency it does not need.

## SR-2 — an absent tree is not the original wait (blocking)

**Finding.** The plan promised a restart **with the original wait** after parent death. The Agent contract needs the original child handle (`astrid-agent/astrid/sdk/host_bootstrap.py:485–503` at `ffe5dcab4058388848b3b6169434a2758b4d0d2c`), and Plan 38's [`evidence/2026-12-12-crash-scope.md`](../../38-one-process-identity/evidence/2026-12-12-crash-scope.md) expressly rejects invented waits. PO-3 (before RS1) and PO-6 (after integration) must combine an **escaped writer**, a **lost original waiter**, a **fresh supervisor** and a **fresh lease**; refusal is proved through **failed termination** plus an **independently proved absence**, a **lawful recovery** is distinguished from the **ordinary wait-once positive control**, and if no lawful crash recovery survives, the card **stops for an owner ruling**.

**Disposition — applied.** The "original wait reported once" promise is removed from PO-3, PO-6, PO-7, the plan's Completion and the inputs' Proof and limits. All four conditions are required together in PO-3 and again natively in PO-6; the ordinary wait-once case is kept apart as its own positive control; PO-7 records refusal, lawful recovery and the unresolved case, and the unresolved case stops rather than restarts.

## SR-3 — contradictory handoff (blocking)

**Finding.** The pack said C answered 161's RR-5 "instead of repeating proof", while 161's tasks forbid substitution. C's evidence must be **optional input** — never a ruling, never a replacement for A or B acceptance — and only a **demonstrated dependent path** holds for the applicable decision and proof, with independent work proceeding either way. D6 must assign **one integrating writer** across overlapping files, including 162's EX-3.

**Disposition — applied.** Every "C answers 161's RR-5" and "163 may land first instead of 161" claim is removed from [plan.md](../plan.md) and [tasks.md](../tasks.md); C now states that its result is optional input to the decision that owns the affected consumer, that its acceptance is that plan's to give, and that nothing here waits on or rules for another plan. D6 assigns one integrating writer across the overlapping files, 162's EX-3 among them where the overlap is confirmed.

## Non-blocking observation

The review also noted that the plan's restrictions, stop path and review bounds are appropriately narrow; nothing in them was found to constrain another plan's approved work, and the dispositions above keep them scoped to this plan's own cards.

## What recheck must read

PO-1's three conditions and their sources; PO-2's disproof covering **both** routes with its stop; PO-3's four conditions together with the lawful-recovery rule; PO-6's native rerun of the same four; PO-7's three dispositions; the absence of any substitution claim for another plan's decision; and D6's single integrating writer.

## Fresh independent recheck — ACCEPT, queued scope only

A separate reviewer session (`PoAccept`) read this revision — `plan.md`, `inputs.md`, `tasks.md` and this file — and returned **ACCEPT on the queued proposal only**, recording all three blocking findings resolved on the record itself, in the order the recheck above asked for:

- **SR-1 resolved.** `PO-1` records only the supported requirement, the supplied reproduction and the `D1` authorization, and waits on no card in any plan; `PO-2` remains the disproof of **both** routes — the existing primitives and the combined simplest enforceable constraints — before `PO-3`, and either working route stops the project with its evidence rather than building.
- **SR-2 resolved.** `PO-3` and `PO-6` require an escaped writer, a lost original waiter, a fresh supervisor and a fresh lease **together**; refusal is proved through failed termination plus independently proved absence; the ordinary wait-once positive control stays separate; and an unresolved case stops for an owner ruling instead of restarting.
- **SR-3 resolved.** No substitution claim for another plan's decision survives: C's result is optional input to the decision that owns the affected consumer, its acceptance is that plan's to give, C waits on nothing and blocks nothing, and `D6` assigns one integrating writer across the confirmed overlaps, 162's `EX-3` among them.

This acceptance is scope only. It implies no activation, implementation, qualification, readiness, budget, venue, release placement or start, and it spends no `RS1` or `R` round.
