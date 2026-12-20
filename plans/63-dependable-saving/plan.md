# 63 — Dependable saving

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Both plan and related receipts continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-63 9bfbce193389b8acf81aac885d8f76a2fb924894. Saving and recovery, including the Plan 04 verdict. Preserve both CC-13 results and the four blockers.

> **2 Dec 2026 six-project cut:** Plans 63 and 121 are the only saving implementation projects. Preserve Plan 04's two-writer verdict and credit it to its later record; no separate manager. Keep existing media correctness (#1412 if reproduced, coordinate 122) and commit/undo proofs; defer new Plan 80 and 18 capabilities. See [Release 17](../../releases/17.md).

> **Release 17 scope locked:** The [scope review](evidence/2026-12-02-scope-review.md) and owner decisions supersede the historical proposal below (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Project:** Dependable saving

**Goal:** Edit a long timeline without edits being refused or undone on screen; every save attempt has a truthful outcome and work survives reloads, restarts and expired sessions.

**Status:** active

**Owner:** fixes-orchestrator

**Estimate:** About 23–29 engineering days, including undo speed, an estimate.

**Waiting on:** DS-3 consumes Plan 121's DS-4 reply fixture; DS-5 waits for LM-R. R17-0 rewrites the cards to the accepted scope; follow the [core lane](../../releases/17/briefs/core.md) for release limits.

**Start:** [Astrid contributor skill](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/start.md) and [domain map](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-001 — Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (primary).

## Outcome and scope

The Agent and Runtime contract portions of DS-4, CC-4/4b, CC-3 and inverse images in CC-13/14 moved to [Plan 121](../121-timeline-commit-contract/plan.md) (owner, 2 Dec 2026). The App portions, Keep-mine cases, undo correctness, corpus and edit-kind sweep, Plan 04 verdict, DS-R and soak remain here; the soak proves both plans together.

The promise: edit a 300–600-clip timeline with history for a week. Edits are never refused or undone on screen. The badge says Saved, Saving or Needs you; Needs you offers Keep mine or Discard. Reloading, restarting or an expired login loses nothing. Neither an agent nor a person silently overwrites the other. Every save attempt ends as accepted, moved, refused or unavailable. The [scope review](evidence/2026-12-02-scope-review.md) records the residual work and evidence (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Release 17 must:** four outcomes on commit and import, App decoder with old-Runtime fallback consuming Plan 121's reply fixture; queue edits without declining or undoing them on screen; recover after reload and retry uploads with the same key while the tab is open; preserve two-writer acceptance with Plan 121; synthetic corpus and a real-route sweep of every supported editor gesture and agent operation, including readback and undo, with fixes for red rows capped at about three days. Undo correctness uses the same queue and four outcomes, with no false Saved or dropped press. The queue carries named commands, payload-neutral and preserving command identity. Undo/Redo shows eligible changes immediately, queues repeated presses in order and prepares history off the press path; the [speed proof](tasks.md) gates it at 100 ms p95. Plan 04's independent verdict is a Plan 63 row beside DS-R and closes Plan 04.

**Should:** truthful startup verification, exact-attempt custody for authoring bundles and agent guidance. **Release 18:** the rest of CC-5b (one-row rewrite, draft-store and owner deletion, migration and 50 ms measure), CC-5c, CC-3, CC-6, CC-15, CC-16, CC-17, the rest of CC-10, the full CC-5a burst bound, and Plan 76. Plan 18 phase B is not scheduled. The 2 s / 4 s speed gate moves to [Plan 75](../75-fast-saving/plan.md).

## Sequence and readiness

DS-1 to DS-3 start now; DS-3 consumes Plan 121 DS-4's reply fixture. Then CC-7/CC-13; DS-5 after LM-R, then DS-6. Fix CC-14 red rows as they appear, then soak, DS-R and the Plan 04 verdict. DS-3's import call site is handled by DS-6. R17-0 rewrites the existing task cards; the [lane brief](../../releases/17/briefs/core.md) governs execution and proof limits.

## Completion

DS-2 passes without expected reds, covering the four outcomes and queue positions, lost reply, reload, two tabs, 401, `head_busy`, a 10-edit burst and agent clash. App, SDK and CLI decode the shared fixture identically. On synthetic 300- and 616-clip timelines with history, every supported edit kind is accepted, reads back and undoes, without `invalid_records`. The existing Linux real-stack concurrent edit, lost durable ACK, Runtime restart, mixed editing and LM-4 drop cases pass.

The accepted week is a scripted soak: five two-hour sessions on an installed Linux CPU stack with a synthetic 616-clip timeline, human-rate edits and bursts, an agent committing every few minutes, and injected Runtime kill, tab reload, network cut and token expiry. Record intended gestures before dispatch and log every outcome; stall the first ACK and press Undo twice, requiring two ordered inverses, expected per-ID readback and truthful badge transitions. Supported red rows remain open if the three-day repair cap expires. The final head must equal replayed edits, nothing be refused or undone or sit past the watchdog, and only injected clashes park entries. The owner's week on a copy of a real timeline is optional evidence. DS-R and the Plan 04 verdict must pass. See the [scope review](evidence/2026-12-02-scope-review.md) for details.

## Interfaces and handoff

**Historical target interfaces below:** The Release 17 must list above governs current consumers; the registry and batch are historical targets; the Release 17 queue carries named commands. Release 16 is the current starting input; re-pin at setup.

**Consumes (historical target):** `release/15/main` of each product repository at the cut (identified by SHA at CC-5a, in [inputs.md](inputs.md#source-identities)), including N1 to N12, the `_reference_basis` fix, Runtime #61 to #63 and #65, App #299 to #300, `release/14/save-recovery-2`, `release/14/quick-edits`, the model-test seed and the Agent's baseline rule from #842.

**Produces,** for Plans 18, 64 and 65 and for every later gesture: (1) the corpus and its manifest, and the Agent's ratchet mechanism (CC-7); (2) the rule registry (names carry an owner prefix, `core.<rule>`; `findings(document)` is a pure function of the document, so a pack's rule can run in the Runtime provider process under the same gate) and the generated rules-by-legacy-shapes grid; (3) `outcome` on the commit and import replies (set by the Runtime and by the Agent's `failure()` through one table), the App's one decoder, `send(): Outcome`, the Agent client's reading of it (the `--json` envelope carries `outcome`, so MCP gets it through the bridge), and **one fixture of canned replies with the expected outcome each, kept in the Agent and pinned by the App, which both clients must decode identically**; `sendIntent` in Plan 18 is `send` with a command payload, not a second send function; (4) the one queue row with its opaque payload, the batch, the parked entry, and the model test, which speaks only of rows and outcomes, never of `doc.patch` shapes; (5) one write-time admission function for registry and catalog entries; (6) the guidance paragraph for agents, in the Agent's timeline skill and linked from the other skills and astrid-dev's. Limits: Runtime schema bumps still need a paired App pin.

## Target architecture (Release 18 and the plans that link here)

Release 17 delivers the must list above; the full architecture below is the target Plans 75 and 76 build toward, with Plan 18 phase B unscheduled (owner, 2 Dec 2026). It is stated once here and the other plans link to it.

**The four plans, their order and what each owns** (solid arrows: cannot start product code before):

```
A. Plan 63 Dependable saving (this plan) ───────►  C. Plan 76 Editing together
      │   the queue, four outcomes, batch, rule gate        narrow reads, notice, bundle survives `moved`
      │
      ▼
D. Plan 18 Extensible editing                  B. Plan 75 Fast saving   (after the dependable-save base;
      after A's R0 and the owner's week              consumes A's corpus, CC-7)
```

- **A, this plan, first (about 39.5 days):** the person's own quick edits, one queue, four outcomes for every writer, a refusal or clash that parks itself, rules signed by what they read, and the Agent-to-Runtime proof (every edit kind accepted through the real route, one record shape per effect kind, a read is an address). It owns the corpus (CC-7) and the edit-kind harness (CC-13), which B and D also use.
- **B, [Plan 75](../75-fast-saving/plan.md) "One acceptor" (Fast saving), after the dependable-save base** (about 24.5 days plus about 2 conditional; the two-stage split is gone; target 300 ms): CC-1, CC-2, CC-9 and CC-11 moved there with their ids, plus stored findings, validation of what the change touches, one commit at a time and the Runtime applying effects.
- **C, [Plan 76](../76-editing-together/plan.md) Editing together, after A** (about 12 days): an agent beside a person.
- **D, [Plan 18](../18-timeline-editing/plan.md) Extensible editing** (about 62 days plus 8.5 optional), **re-phased: agents and packs first (about 18 days, no App code, after this plan's server track), then editor gestures (about 44 days, after this plan's R0 and the owner's week).** The alternate view is deferred; a pack-op proof replaces it.

**The end state.** The owner edits "Almost Ready" for a week and meets no stuck state, and the fast-edit property below passes in the model test and on the staging stack. Two ideas, no dependency between them: **idea A, on the App: one home and four outcomes** (the screen is the person's document; an unsettled change has one home; a reply has one of four meanings named by the server, for every writer), and **idea B, on the Agent and Runtime: a settled head** (a check judges only what a change introduces, and the server derives what a change wrote and relied on).

**The target architecture, stated once (the other three plans link here and do not copy it).**

1. **Effect list** (the Agent produces, the Runtime stores): the one representation of an edit; ordered writes of `(address, before, after)` in a closed set of kinds; a read is an address, never a value. It is the patch, the write set, the read set, the inverse and the history record.
2. **Command** (the Agent's registry): a named function from head, selector and arguments to an effect list. A raw patch is the identity command. Packs register commands here. Ops are open; effects are closed.
3. **Acceptor** (the Runtime): one commit at a time per timeline. It applies the effect list and compares nothing the provider already computed.
4. **Proof rule** (stated once, checked in the Agent): nothing relied on or written was changed by another writer since the named head, and no new finding. A writer's own earlier queued records do not count as another writer.
5. **Head** (the Runtime): immutable history; the head's findings stored with it (a cache keyed by rule-set version).
6. **Identity and binding** (the Runtime): ids, revisions, object digests, keys. The only thing the Runtime checks about a provider's answer.
7. **Rule registry** (the Agent): pure `findings(document)`, under the delta gate. Packs register rules here.
8. **Outbox** (each writer): ordered records with an opaque payload, sent as a batch; parked entries live in the same row. A record holds a patch, never a whole document.
9. **Four outcomes** (set where each reply is built): the only thing a client branches on.
10. **Client policy on `moved`** (each client): an agent runs again (at most three times); a person's change parks with everything queued behind it, and its two buttons are **Keep mine** and **Discard**. Nothing is ever re-applied automatically.
11. **Undo** (a command): `timeline.inverse` of the writer's own record; a queued edit is removed from the queue; the snapshot stacks go on the Runtime-backed path.
12. **Preview** (the App): a disposable local picture of a gesture; never a judge.

Who decides what: the Agent decides what an edit means and what it wrote and relied on, by running it; the Runtime applies it and checks identity; the App previews and queues. **Where a fact is still held twice** (and why it stays): what an edit means (the handler, and the editor's preview, for instant feedback); how an effect is applied (the recorder, and the applier, held together by one test: applier(effects, base) equals the provider's document on every matrix row); bindings and identities (about 158 sites, ending only if the Runtime allocated identities itself, which no plan proposes: the largest remaining duplication); the inverse (stored `before` values and the Runtime's inverse-stage code, left alone, a candidate once the applier is proven); the outcome of a reply (the App's decoder and the Agent's client, one pinned fixture); old-Runtime fallbacks (give both an end date); the command schema (the Agent's registry, generated App constants, one direction); the queue (the editor's outbox and the Agent's pending record, one contract, two implementations); a `before` value in a raw patch (an address only, CC-16); edit kinds (`EDIT_KINDS` in the App and the Agent's registry, until Plan 18's TL-5 generates one from the other).
## Proposed Release 16 reconciliation — 25 November 2026

Historical proposal; the accepted Release 17 scope above supersedes conflicting wording. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

one truthful authoritative write outcome, durable bounded intent/attempt custody, supported edit/replay/inverse correctness and useful save/restart/undo. Absorb basic P04 implementation, minimum P89 residual and ET-5 attempt custody. One logical authority does not mean one physical row or an unbounded accumulating record. Do not delete authenticated reads or import FS-6 to simplify code.
