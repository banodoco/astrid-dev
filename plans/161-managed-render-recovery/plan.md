# Managed Render Recovery

**Project:** Managed Render Recovery

**Goal:** A managed macOS render stops honestly: the next job after a clean or cancelled render; refusal after a lost host until retirement is proved.

**Status:** queued

**Owner:** Unassigned

**Estimate:** A only — about 12–15 engineering days, by card. B and C are separate records ([Plan 162 — Dependable Execution Across Astrid](../162-dependable-execution/plan.md), [Plan 163 — Process Ownership Architecture](../163-process-ownership-architecture/plan.md)), which activates and authorizes neither.

**Waiting on:** the `38-LAND` landing RR-1 reconciles first; an accepted execution base ([D7](inputs.md#owner-decisions) — proposed, not assigned); a fresh-supervisor witness before RS1; the separately owned F55 fix; RS1/R one round each, pending D2.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision gaps:** [Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary).

## Outcome and scope

**The story.** A finished 8:18 film (11,953 frames) was asked for as a managed macOS render. The managed attempt that failed was a seven-second preview, not the film: accepted, claimed and heartbeating, then the pack host vanished and nothing was read back. The film was finished by hand — local FFmpeg over the saved v10 SDK readback ([7a evidence](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8257793501)).

**In code.** Both managed launch sites open a private session before broker registration, so tracking sends `admit` where the Runtime requires a host-shared group and session; existing primitives already gate exec on acknowledgement and track custody — reuse them.

**Boundaries.** The owner asked for three records: **A** this plan, **B** [Plan 162 — Dependable Execution Across Astrid](../162-dependable-execution/plan.md), **C** [Plan 163 — Process Ownership Architecture](../163-process-ownership-architecture/plan.md). Recording B and C authorizes neither; **A** is a requested project scope, not a go (D1): the dependable managed macOS render only. **B** needs a reproduced shared failure plus its own decision; **C** (D4) new machinery only where existing primitives *and* enforceable constraints are demonstrably insufficient, on an owner decision. A process-ownership redesign is not in scope. If A needs a weakened guarantee, stop it.

## Existing work and decision

Prior work: the incident pair; 7a CPU stand-in custody evidence; the [#6795 worklist](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8255542500), open and unassigned; the [routing](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8252425083), keeping F54 open for a post-land cross-check. Plan 38 (held by `fixes-orchestrator`) owns process identity and custody and Plan 87 (`dependable-orchestrator`) the render path, while Plans 54/55 implement one shared execution receipt contract (Move D) behind separate transports — plan ownership is not authority over that shared contract, and the Lead identifies its actual holder, coordinating Plans 38 and 54/55. F54/F55 are #6795 findings, not Plans 54/55; the F55 fix is separately owned ([inputs.md](inputs.md)).

Reviews: one HOLD on the earlier local draft; the other HOLD on the draft, ACCEPT on scope A once its edits are written in; the scope recheck's three corrections are applied, and a fresh independent review (`ScopeReceipt`, Astra Max) **ACCEPTs the queued proposal only**, recording all three resolved. Findings folded in: prove the missing guarantee before repairing, test the simplest enforceable constraint before designing ownership, keep reachable parent-loss safety in A. No execution, readiness or release approval is accepted here. The owner's later request for the three records ([inputs.md](inputs.md#owner-decisions)) adds no new review: it records the same boundaries as their own files and leaves every verdict, HOLD and D-decision in this plan as it stands.

## Sequence and readiness

[tasks.md](tasks.md) is authoritative. **RR-1** pins the pair as sole pin writer; nothing dependent starts before its accepted pin. **RR-2**/**RR-3** are independent of the pin, witness and RS1 for their fixtures and receipts, though RR-2's shared `services.py` write waits on the accepted aligned pair ([D7](inputs.md#owner-decisions)); RR-3's combined witness — detached writer survives parent death, the waiter disappears, a fresh supervisor and lease refuse until absence is proved — lands before **RS1** (D2). Three proofs stay separate: affected red, pre-repair joined comparison, repaired green. **RR-4** carries the demonstrated repair after RS1; **RR-5** waits on RS1, RR-2, RR-4; **RR-6** is the installed smoke; **RR-7**'s timing check runs in parallel but must be green before the private window, then the film, then a next job on the same pack-host launch identity, with separate receipts (D5); **RR-8** audits the frozen result before **R**. Cancellation and host loss are proved separately. Effort: ~3/1/1/4/3/1 days (RR-7 unestimated).

**Execution base — proposed, not assigned.** [D7](inputs.md#owner-decisions) holds the proposal; it assigns nothing, and the dated `#1112` observation is in [inputs.md](inputs.md#source-identities). Once a run is authorized, investigation and general fixture preparation run in parallel **before** the upstream pin is taken — preparation only, never production edits.

## Interfaces and handoff

Consumes the reconciled landing and pins, the separately owned F55 fix and the shared execution receipt contract Plans 54/55 implement (Move D), held by whoever the Lead identifies while coordinating Plans 38 and 54/55. Produces one launch/registration/cleanup/waiter operation for both managed entrypoints, refusal and retirement behaviour across a lost host and a fresh supervisor, a portable CPU fixture and the owner receipts. No merge or publication authority.

**Handoff to B and C.** Qualifying B or C is their own evidence plus an owner decision, never a queue entry and never something A owes them; what A may pass on and what neither record may touch are in [inputs.md](inputs.md#planning-evidence) and [tasks.md](tasks.md#scope-boundaries-and-closure). **Priority:** none claimed for any of the three — no entry in [priority.md](../priority.md). **A** is placed in the Release 19 `fixes` lane on the owner's direction ([`R19-FIXES-PLAN-161-PLACEMENT`](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-8262575515)), which records where it runs and starts nothing; **B** and **C** stay unplaced.

## Completion

Measurable acceptance: the fixture is red pre-repair and green after on both adapters — admit, settle, cancel, next job on the same launch after a clean or cancelled render, readiness withdrawn before cleanup, refusal after host loss until retirement is proved — then the native macOS joined run on the final pinned candidate; three owner legs, separately and in that order — a window receipt (managed readback, full decode 1280×720, 170 frames, `[235,405)`, cuts at output frames 20 and 166), then a full-film receipt (11,953 frames, ~8:18), then a next job on the same pack-host launch identity — with none of the three falling back to a fixture, a smaller render, a draft or RC render, a local patch or the hand FFmpeg readback that finished the film. Limits: fixtures prove code, not macOS. Items beyond A stay open on #6795, and completion here closes nothing in Plan 162 or Plan 163: each record has its own outcome, evidence and owner decision.

**General, not film-specific.** No production branch is cut for a particular film: the cards build general reliability — one honest managed-render outcome — the fixtures stay general, and the owner's acceptance is still required ([D5](inputs.md#owner-decisions)).
