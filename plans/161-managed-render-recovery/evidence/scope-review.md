# Scope review — Managed Render Recovery (F54)

31 December 2026 · [Plan](../plan.md) · [Inputs](../inputs.md) · B: [Plan 162 — Dependable Execution Across Astrid](../../162-dependable-execution/plan.md) · C: [Plan 163 — Process Ownership Architecture](../../163-process-ownership-architecture/plan.md)

**What this is.** Two things, kept distinct. **Part 1** records two independent simplification reviews of the **earlier 27-card draft** (AstraCut, OpusCut), commissioned before the owner asked for a standalone staged project; neither read this revision. **Part 2** records the later **scope recheck** of this checkout (`ScopeGate` and `DocJoin`), which read the current `plan.md`, `inputs.md`, `tasks.md` and this file. Their findings are dispositioned into the eight work cards (RR-1 to RR-8) plus `RS1` and `R`. Nothing below approves a card, gate, budget, venue, feasibility or execution, and no finding is closed by this text. The recheck's three corrections are resolved, and a fresh independent review (`ScopeReceipt`, Astra Max) accepts the queued proposal only — no execution, readiness or release approval.

## Part 1 — the two earlier reviews (27-card draft)

### Review 1 — AstraCut: HOLD

Read the draft's source and cards; ran no tests. Four blocking findings, all accepted in substance.

1. **Establish the missing guarantee before repairing it.** Collapse MR-1–3 into one paired regression and overlap check, and do not let the repair proceed without the joined comparison. **Disposition — adopted.** RR-1 is that one card: pin set, affected red on both adapters, and the **observed** joined comparison, plus the reachable helper inventory. RR-4 and RR-5 consume its result; nothing dependent proceeds on the affected-pair red alone.
2. **Retain safety, not a predetermined architecture.** MR-4/5 become one bounded refusal, readiness-withdrawal and fencing card that does not wait on the witness; MR-6/7 become one native feasibility-and-ordering proof before `RS1`; new machinery needs a demonstrated failure of existing custody **and** of simpler supported constraints, then an owner decision. **Disposition — adopted.** RR-2 and RR-3 respectively, and C is gated exactly that way in [inputs.md](../inputs.md#owner-decisions).
3. **Distinguish reachable safety from optional hardening.** The lifecycle contract, the caller migrations, approval-before-resume, one wait consumed once, lost-ACK refusal, cleanup-before-seal and real live-encoder cancellation are safety; fold reachable MR-18/20/21 safety into A; if the permissive-survivor path is reached, its ruling cannot be deferred. **Disposition — adopted, split by concern.** RR-4 holds the guarded launch and settlement on both adapters, and the reachable repair of a helper that can run during a managed render; RR-5 holds ordered cancellation, shutdown and parent-loss refusal; MR-18's inventory sits in RR-1; and MR-20/21 reachable safety is mandatory inside RR-5 **when reached**, with the permissive-survivor ruling taken, from the holder the Lead identifies while coordinating Plans 38 and 54/55, before any retirement edit.
4. **Remove speculative closure dependencies.** Unrelated MR-18–26 work moves behind a reproduced shared failure; the installed smoke, the parallel timing gate, the window **then** the separate film and the frozen requalification stay; both review stops stay at one round each; the narrower closure is reconciled with the original worklist. **Disposition — adopted.** B is trigger-only; RR-6, RR-7 and RR-8 preserve those gates and their order, with the F55 timing gate's green result required before the private window; and [inputs.md](../inputs.md#planning-evidence) records that this project never closes the [#6795 worklist](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8255542500).

### Review 2 — OpusCut: HOLD on the draft, ACCEPT of scope A once its five edits are written in

Read source, ran no tests; line numbers below are from the incident pair and must be re-read at dispatch pins.

**Blocking findings.**

1. **Reuse, do not build, on launch.** `spawn_foreground_scope` already gates exec on the Runtime's acknowledgement, and both render sites bypass it — including at the cross-check ref's head — so the fix is to route both sites through that operation combined with the existing `ProcessCustody`, not to switch to the task-scope helper, whose cleanup only reports detached children. **Disposition — adopted.** RR-4 is specified as reuse of the existing primitives; a new mechanism is C only.
2. **Test the constraint before designing.** One render with no competing admissions or waits, then cancel and drain before sealing; a live encoder otherwise fails the census. **Disposition — adopted.** RR-3 proves the simplest enforceable lifecycle first, concurrent events included, and new ownership design stays in C.
3. **Keep parent loss inside A.** A fresh supervisor checks only the old host PID and not its children, and renders skip the orphan journal, so replacement must be refused until absence is proved; a child that escapes before observation is unprovable, and that stated limit is the owner's to accept or to send to C. **Disposition — adopted.** RR-5 carries parent-loss refusal and retention of ownership, evidence and accounting, and the unprovable case is recorded as a limit rather than as a proof.
4. **Keep MR-18 as one slice.** A helper that can run during a managed render belongs in the first card, because an unadmitted one can trip the census. **Disposition — adopted.** MR-18's reachable half is in RR-1; only a demonstrated repair is conditional.
5. **Closure is an owner decision.** A closes managed render only; the rest is listed as open on #6795. **Disposition — adopted and recorded** in both files.

**Non-blocking findings.**

6. **MR-4/5 are likely a small reorder** — rejection can block closing stdout before readiness is removed; keep the late-writer fence. **Disposition — adopted** into RR-2, which keeps the fence and the bounded reader.
7. **Use one fixture set for MR-2/3.** **Disposition — adopted**; RR-1 owns the portable topologies and the generated pair fixture together, and RR-2 extends rather than duplicates it.
8. **Merge the final requalification into the smoke; avoid throwaway fixtures.** **Disposition — adopted in substance.** RR-8 requalifies on the **permanent** regression rather than a new fixture set, and deletes only what the project itself added; RR-6 stays separate because the installed smoke is the receipt the owner window and closure depend on, and RR-8 runs after deletion.
9. **Keep the cross-check wait for shared-file edits only.** **Disposition — adopted**; RR-1's inventory half runs unpinned and only its joined half and shared-file consumers wait on the accepted landing.

**Not default commitments.** MR-19/20/21: export never uses the warm browser session — only `timeline_visualize` does — so no browser-lifetime work is committed, and no card presupposes a warm path. MR-21's gap is nevertheless real: a fresh lease is admitted over an unconfirmed child, so the reachable safety part is mandatory when reached and the rest is carried separately to whichever holder the Lead identifies. MR-22 to MR-25 are separate user outcomes (post-edit checks, task visibility). MR-26 and the remainder of MR-18 are B on a demonstrated shared failure. **Disposition — adopted**, and the reasons are stated in [inputs.md](../inputs.md#planning-evidence) under "Not default work, and why".

**Kept unchanged.** No automatic restart; no replacement while ownership is uncertain; native macOS receipts; F55 separately owned; the approved window before the film.

### Where the two reviews differ

- **Card count.** OpusCut proposed seven work cards; the accepted structure is eight. OpusCut's single final card splits into RR-6 (installed smoke, the receipt the window and closure depend on) and RR-8 (frozen regression and elegance audit, after deletion, before `R`).
- **Lifecycle split.** AstraCut wanted MR-8–11 collapsed into one contract and MR-12/13 into the caller migrations. The accepted structure keeps every element of that list but splits by concern: RR-4 is launch and settlement, RR-5 is cancellation, shutdown and refusal.
- **Placement options are superseded.** The earlier draft's A/B/C were placement choices (standalone project, rows on Plans 38/87, or an issue plus a contribution request). Placement is settled by the owner's request — a standalone staged project — and **B/C now name expansion triggers**, not placements. No placement, lane, release membership or contribution request is claimed here.
- **The three records.** The owner later asked that B and C also exist as their own records, and they do: [Plan 162 — Dependable Execution Across Astrid](../../162-dependable-execution/plan.md) and [Plan 163 — Process Ownership Architecture](../../163-process-ownership-architecture/plan.md), both `queued`, `Unassigned`, with their own estimates and no entry in priority.md. Recording them is not a placement, an activation or an approval, and it changes no verdict on this page: the triggers in **B** and **C** above and in the crosswalk below are still the only way either opens, and each still needs the owner's decision.

## Part 2 — scope recheck of this checkout

Read-only, at base `e2ed57f7c`; read `plan.md`, `inputs.md`, `tasks.md` and this file. Verdict: **HOLD on this revision** — three blocking corrections and one scheduling note; no expansion and no execution was warranted. A fresh independent review (`ScopeReceipt`, Astra Max) then read this revision and **accepts the queued proposal only**, recording all three corrections resolved; it approves no execution, readiness or release and it replaces the pending-recheck language.

**`ScopeGate` — HOLD.**

1. **Reachable helper repair belongs to RR-4.** The repair had been assigned to a read-only predecessor of RR-4, and the crosswalk assigned it to B. **Disposition — applied.** Inventory stays in RR-1, a demonstrated reachable repair is RR-4's, unrelated helpers are B.
2. **RR-3 needs the combined witness,** or an easier topology can pass `RS1`. **Disposition — applied.** One witness: the detached writer survives parent death, the original waiter disappears, and a fresh supervisor with a fresh lease refuses until absence is proved independently.
3. **The F55 gate precedes the private window.** **Disposition — applied.** Timing preparation stays parallel; its green result is required before the window.
4. **Scheduling note, non-blocking.** Align RR-3's dependency with RR-2's shared test edit, and list RR-5 after RR-4 for `host_bootstrap.py`, without serializing independent preparation. **Disposition — applied as scheduling, not dependency.**

**`DocJoin` — cross-check.** Items touching these two files, all applied: the decision ids carry the date their default applies (D1–D6, 31 December 2026); the roles written as "F55 owner" and "custody contract owner" name the real holder or say no holder is chosen — the shared execution and receipt contract has no assumed holder, and the Lead identifies it while coordinating Plans 38 and 54/55; the F54/F55 finding ids and Plans 54/55 are distinguished once; RR-2's independence is narrowed to the pin, the witness and `RS1`; Plan 55 is added to B; MR-18's home is reconciled; and RR-8's removal is restated so no permanent check is removed.

## Crosswalk — old MR-1 to MR-27 into RR-1 to RR-8, or a conditional B/C

Every **B** row below is now recorded in [Plan 162 — Dependable Execution Across Astrid](../../162-dependable-execution/plan.md) and every **C** row in [Plan 163 — Process Ownership Architecture](../../163-process-ownership-architecture/plan.md). The record changes nothing in this table: the condition and the decider are the triggers, and a row that says B is still unopened until its condition is reproduced and the owner rules.

| Old card | Home | Condition or trigger | Who decides |
| --- | --- | --- | --- |
| MR-1 pin set, sole pin writer | RR-1 | — | — |
| MR-2 portable custody topologies | RR-1 | — | — |
| MR-3 generated Agent pair fixture, affected red and joined comparison | RR-1 | — | — |
| MR-4 readiness withdrawal on both refusal paths | RR-2 | — | — |
| MR-5 bounded pipe logging, holder and control | RR-2 | — | — |
| MR-6 pre-escape witness | RR-3 | one combined witness with MR-7: a detached writer survives parent death, the original waiter disappears, and a fresh supervisor with a fresh lease refuses until absence is proved independently; C only if no legal witness survives, and the affected path then stops | owner |
| MR-7 overlap, order and acknowledgement proof | RR-3 | — | — |
| MR-8 durable recovery and reacquisition | RR-5 | — | — |
| MR-9 scoped launch and gated resume | RR-4 | — | — |
| MR-10 one wait consumed and reported once | RR-4 | — | — |
| MR-11 production order and cancel primitive | RR-5 | — | — |
| MR-12 command entry migration | RR-4 | — | — |
| MR-13 capability entry migration | RR-4 | — | — |
| MR-14 F55 timing gate | RR-7 | consumes the separately owned verified fix and repairs no guard; preparation runs in parallel, but its **green result precedes the private window** | integration custody is the Release Lead `release-19-lead` on push (routing ruling); the candidate is unpushed today, so no author is assumed |
| MR-15 installed managed smoke | RR-6 | receipt mandatory before the window | — |
| MR-16 guarded window | RR-7 | owner receipt, after the safety checks | owner (D5) |
| MR-17 full film | RR-7 | only after MR-16's window receipt | owner (D5) |
| MR-18 other direct helpers | inventory in RR-1, reachable repair in RR-4 | the inventory is free and precedes `RS1`; a demonstrated reachable repair lands in RR-4 after `RS1`; **unrelated helpers are B**, only on a reproduced failure | owner, and the current writer of the shared file |
| MR-19 browser lifetime measurement | not default — B | owner ruling plus a named hosted macOS venue; export never uses the warm session | owner (D3) |
| MR-20 private Node launch migration | reachable safety in RR-5 wherever the render path uses the frame owner; reuse migration is B/C | reachable: refuse a fresh lease until absence is proved; migration waits on the measured lifetime | owner (D3) |
| MR-21 idle and uncertain retirement | reachable safety in RR-5 when reached | a fresh lease is admitted over an unconfirmed child; no retirement edit before the custody ruling | the Lead identifies the accountable holder of the shared execution and receipt contract, coordinating Plans 38 and 54/55 (holding Plan 54 or 55 is not authority over it), then owner |
| MR-22 post-edit checks | B | separate user outcome | owner |
| MR-23 expired-attempt fixture | B | separate user outcome | owner |
| MR-24 MCP and chat surfaces | B | depends on MR-23 | owner |
| MR-25 App surface | B | depends on MR-23 | owner |
| MR-26 conditional consumers and controls | B | reproduced shared failure | owner |
| MR-27 throwaway-fixture removal and frozen requalification | RR-8 | removes only what this project added — no permanent check, fixture or receipt — and requalifies on that frozen state | — |

## Status

The scope recheck has read this revision and its three blocking corrections are applied, and a fresh independent review (`ScopeReceipt`, Astra Max) **accepts the queued proposal only**, recording all three resolved. The owner's later request for the B and C records, and their creation as [Plan 162 — Dependable Execution Across Astrid](../../162-dependable-execution/plan.md) and [Plan 163 — Process Ownership Architecture](../../163-process-ownership-architecture/plan.md), is recorded and reconciled here without re-running a pass: it amends no finding, no verdict and no D-decision, and adds no card, budget, venue, lane, priority or release membership to any of the three plans. The two Part 1 verdicts concern the 27-card draft. Every pass was read-only, and none authorizes execution, a start, a lane, a release placement, a priority or a contribution request. That acceptance is recorded and replaces the pending-recheck language; nothing beyond the queued proposal is approved, and the plan stays `queued`, `Unassigned` and unstarted until the owner says otherwise.
