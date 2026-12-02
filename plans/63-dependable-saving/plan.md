# 63 — Dependable saving

> **Release 17 scope locked:** The [scope review](evidence/2026-12-02-scope-review.md) and owner decisions supersede the historical proposal below (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Project:** Dependable saving

**Goal:** Edit a long timeline without edits being refused or undone on screen; every save attempt has a truthful outcome and work survives reloads, restarts and expired sessions.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 28 engineering days of must work, plus about 6 days of should work.

**Waiting on:** DS-4 waits for Release 16's #2576 fix; DS-5 waits for LM-R. R17-0 rewrites the cards to the accepted scope; follow the [hardening lane](../../releases/17/briefs/hardening.md) for release limits.

**Start:** [Astrid contributor skill](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/start.md) and [domain map](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-001 — Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (primary).

## Outcome and scope

The promise: edit a 300–600-clip timeline with history for a week. Edits are never refused or undone on screen. The badge says Saved, Saving or Needs you; Needs you offers Keep mine or Discard. Reloading, restarting or an expired login loses nothing. Neither an agent nor a person silently overwrites the other. Every save attempt ends as accepted, moved, refused or unavailable. The [scope review](evidence/2026-12-02-scope-review.md) records the residual work and evidence (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Release 17 must:** four outcomes on commit and import, App and Agent decoders with old-Runtime fallback and one fixture also decoded by CLI `--json`; queue edits without declining or undoing them on screen; recover after reload and retry uploads with the same key while the tab is open; separate agent writer identities and preserve two-writer acceptance; synthetic corpus and a real-route sweep of every supported editor gesture and agent operation, including readback and undo, with fixes for red rows capped at about three days. Undo correctness uses the same queue and four outcomes, with no false Saved or dropped press. Plan 04's independent verdict is a Plan 63 row beside DS-R and closes Plan 04.

**Should:** truthful startup verification, exact-attempt custody for authoring bundles and agent guidance. **Release 18:** the rest of CC-5b (one-row rewrite, draft-store and owner deletion, migration and 50 ms measure), CC-5c, CC-3, CC-6, CC-15, CC-16, CC-17, the rest of CC-10, the full CC-5a burst bound, undo speed, and Plans 76 and 18. The 2 s / 4 s speed gate moves to [Plan 75](../75-fast-saving/plan.md).

## Sequence and readiness

DS-1 to DS-3 start now; DS-4 follows Release 16's #2576 fix. Then Runtime CC-4, writer identity and CC-7/CC-13; DS-5 after LM-R, then DS-6. Fix CC-14 red rows as they appear, then soak, DS-R and the Plan 04 verdict. DS-3's import call site is handled by DS-6. R17-0 rewrites the existing task cards; the [lane brief](../../releases/17/briefs/hardening.md) governs execution and proof limits.

## Completion

DS-2 passes without expected reds, covering the four outcomes and queue positions, lost reply, reload, two tabs, 401, `head_busy`, a 10-edit burst and agent clash. App, SDK and CLI decode the shared fixture identically. On synthetic 300- and 616-clip timelines with history, every supported edit kind is accepted, reads back and undoes, without `invalid_records`. The existing Linux real-stack concurrent edit, lost durable ACK, Runtime restart, mixed editing and LM-4 drop cases pass.

The accepted week is a scripted soak: five two-hour sessions on an installed Linux CPU stack with a synthetic 616-clip timeline, human-rate edits and bursts, an agent committing every few minutes, and injected Runtime kill, tab reload, network cut and token expiry. Log every outcome; the final head must equal replayed edits, nothing be refused or undone or sit past the watchdog, and only injected clashes park entries. The owner's week on a copy of a real timeline is optional evidence. DS-R and the Plan 04 verdict must pass. See the [scope review](evidence/2026-12-02-scope-review.md) for details.

## Proposed Release 16 reconciliation — 25 November 2026

Historical proposal; the accepted Release 17 scope above supersedes conflicting wording. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

one truthful authoritative write outcome, durable bounded intent/attempt custody, supported edit/replay/inverse correctness and useful save/restart/undo. Absorb basic P04 implementation, minimum P89 residual and ET-5 attempt custody. One logical authority does not mean one physical row or an unbounded accumulating record. Do not delete authenticated reads or import FS-6 to simplify code.
