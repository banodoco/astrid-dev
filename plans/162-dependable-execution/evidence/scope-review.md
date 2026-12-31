# Scope review — Dependable Execution Across Astrid (Plan 162)

[Plan](../plan.md) · [Inputs](../inputs.md) · [Tasks](../tasks.md)

One independent, read-only review of the **queued proposal** — the three records at their 31 December 2026 revision — by a separate reviewer session (`ReviewExec`). **Verdict: HOLD**, on this record's intake and acceptance rules only; the three-way ownership split (161 the render path, 162 the non-render consumers, 163 any new machinery) was accepted as sound. Every finding is dispositioned below, and the fresh independent recheck (`ExAccept`) has since read this revision in place and **ACCEPTs the queued proposal only**, recording both blocking findings resolved. That acceptance approves no card, gate, budget, venue or readiness, records no plan verdict, and spends no `RS1` or `R` round either.

## Findings and dispositions

**1 — Blocking. Intake and acceptance expanded by default.** EX-1 asked for every consumer rather than the items a report supplies; `R` treated an unactivated journey without reproduction evidence as a finding; EX-7 selected a new module unconditionally and omitted EX-4's retry module. Requested: supplied items only, validation separately authorized before activation, and activated-only acceptance selections that include each case's own new tests, rehearsed as EX-4 closing alone.

**Disposition — applied.** Scope is now the submitted case, item by item: EX-1 validates only what a report supplies; validating and activating are two separate steps (D1); an item with no confirmed failure is a **recorded disposition, never a finding** (tasks header, EX-1, EX-7, `R`); EX-7's selections are built from activated cards only and each names its own module, with EX-4's `tests/packs/timeline/test_cli_verify.py` plus its new `tests/packs/timeline/test_cli_verify_retry.py` given as the case that closes with no other reproduction, plan or module.

**2 — Blocking. The browser proof could pass without browser reuse.** The hosted macOS comparison was discretionary "if the journey requires it" rather than mandatory before a lifetime change, and the oracle admitted a cache hit or a surviving Node.

**Disposition — applied, and strengthened.** The drained-versus-retained comparison on an owner-named hosted macOS venue **and the owner's ruling are mandatory before any retention or disposal change** (EX-3, D3, inputs and tasks); until that receipt and ruling exist the current lifetime stays exactly as it is. The case's oracle is now two uncached captures on the same project and toolchain showing Node **and** browser reuse, the outer task's wait, the next admission, the active stop and idle expiry, each beside a drained control — a cache hit, a `prepare` or a surviving Node alone fails.

**3 — Non-blocking. Comparison oracle.** The post-edit card said "a matching, clean fixture render" without naming the mode or the length.

**Disposition — applied.** EX-4 now exercises **explicit and automatic** comparison against one matching, clean, **full-length managed** fixture render, never a ranged preview; where the managed render is unavailable, that half stays **blocked** against the render path's own owner and does not delay the save, report, retry and single-application proof.

**4 — Non-blocking. Scheduling.** "Disjoint files, run together" overstated parallelism and left `RS1` unencoded as a gate on production edits.

**Disposition — applied.** The critical path and the cards now state **conditional shared-writer ordering**, with `RS1` clearing once **before any production edit** in EX-2 to EX-6, and no new dependency on Plan 161 or Plan 163 anywhere in the record.

## Fresh independent recheck — ACCEPT, queued scope only

A separate reviewer session (`ExAccept`) read this revision — `plan.md`, `inputs.md`, `tasks.md` and this file — and returned **ACCEPT on the queued proposal only**, recording both blocking findings resolved on the record itself rather than on this summary:

- **Finding 1 resolved.** `EX-4` can proceed alone after its own `EX-1` confirmation, its `D1` activation and `RS1` clearance; its selected proof is its own `tests/packs/timeline/test_cli_verify.py` plus the new `tests/packs/timeline/test_cli_verify_retry.py`, with no dependency on `EX-5` parity or on another journey's reproduction; and an unactivated item is a disposition, never a finding.
- **Finding 2 resolved.** `EX-3` with `D3` prohibits any retention or disposal change before the owner-named hosted macOS drained-versus-retained comparison **and** the owner's ruling: two uncached captures showing Node **and** browser reuse, the outer task's wait, the next admission, the active stop and idle expiry, each against a drained control — a cache hit or a surviving Node alone fails. Unavailable managed-render proof stays explicitly blocked rather than substituted.

This acceptance is scope only. It implies no implementation, activation, qualification, readiness, budget, venue, release placement or start, and it spends no `RS1` or `R` round. It replaces the pending-recheck language; the HOLD above remains the record of what was found and corrected.

## Still open, and what would close it

- **No review round has run or is open.** `RS1` and `R` stay unspent until a `review start` under the review workstream opens one, and only a recorded verdict closes it.
- **Unchanged by this review:** both blocking findings were about this record's rules, not about scope, ownership or safety; no card's guarantee was weakened to satisfy them, and no new machinery, plan dependency or safety exemption was introduced.
- **Not reviewed:** the pins, the venue, any spend, feasibility and every card's own proof. Those remain open owner and `RS1`/`R` business.
