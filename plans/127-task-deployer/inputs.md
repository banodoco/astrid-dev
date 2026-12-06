# Inputs — Task Deployer

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

A compact record for a **new project's** decision. Bugs and small fixes use their issue/PR evidence instead. The [planning workstream](../../agent/shared/workstreams/plan.md) describes when a deeper independent review is worthwhile. For a draft, use **Pending — why. Next: action**; do not invent a source or approval.

**Scope decision:** Accepted — one deployer session farms out already-prepared cards across lanes, up to a set number of active chats (6), checking in every 10 minutes and starting at most 2 new chats per check-in to stagger them; orchestrators across four or five plans each say what is ready and what is done; kept simple, with no loose ends (owner, 6 Dec 2026, in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)). The reason is the account limits hit by one Codex manager per plan.

**Prior art:** Read on astrid-dev `main` at `9f47c86e4ddb114647733771856f276660e6a216`:
- `scripts/otto_dev.py`: `_dev_task_ready_lines` gives READY/HELD/WAITING/CHECK per card. `_dev_task_claim_guard` and `_dev_claim_effects` record the holder. `_dev_close_role` already lets an orchestrator close where its lane brief grants task merge authority. There is no release or handoff transition for a held card (Plan 94's manager hit this, #2696 7458013110).
- [`agent/roles/manager/chatgpt-chats.md`](../../agent/roles/manager/chatgpt-chats.md): the manager opens chats in the browser, sends the [task start message](../../agent/roles/manager/chatgpt-chats.md#task-start-message) filled from the row, reserves with `task claim`, and on each check-in relays posts, resumes stalled chats and starts at most two new chats.
- `scripts/boards.py`: `post --as`, `inbox`. `scripts/board_health.py`: quiet and unanswered signals by sender.
- Legacy dispatch packets (`releases/<N>/packets/<id>.md`, glossary) were a separate brief file per task. This plan does not bring them back: the row is the brief.

**Approach:** Since this plan was drafted, the H3 lane started running a deployer from documents alone ([pilot](../../releases/16/briefs/h3.md), 6 Dec 2026), and acceptance by fast-forward landed with no new code (Dev #3167). The plan now replaces that pilot's hand-made props with general capabilities in the existing commands: role guards, `task accept`, holder and capacity reads in `task ready`, `task release`, health signals, checkable dependencies and readable recovery posts. Rejected: a deployer-only `deploy` script (the owner asked for general tooling, Lead session 6 Dec 2026); a separate queue file or per-card brief files, which would be state to keep in sync; and a deployer with judgement, which would duplicate the orchestrator.

**Challenge:** Pending — Astra's third pass on the earlier draft (`1ded71ef`) returned HOLD with six blocking findings: actor authority, eligibility, the cap, recoverability, reply delivery and scope. DP-1 to DP-4 and DP-6 answer them in this reshape, and an internal walkthrough against the running H3 process (6 Dec 2026) dropped a row for dependencies `task ready` already resolves and added lane mode, progress-PR publishing and approved acceptance. Astra's fourth pass on `641978e2` found actor authority and scope answered and four blocking cases left: two claimants on one card, a full lane stranding replies, release not cancelling an unpublished reservation, and approval freeing a live writer's slot. DP-1 to DP-5 now settle each. A fifth pass on `625dbe5b` found three of those settled and two left: an interrupted resume paste could be miscounted after a restart, and MERGED did not reply to the RESERVATION. DP-2 and DP-3 now settle both (an unACKed RESUME counts as open and is reconciled before `--free`; MERGED replies to the RESERVATION). A sixth pass on `fece957d` settled both and found reconciliation could paste an unadmitted resume past the cap; DP-3 now records admission with an `admitted:` ACK before any paste. Report: [sense check](evidence/sense-check.md). Reviewed — Astra, ACCEPT WITH CHANGES on ba2c1386d4a0afa4288207d6718b691df0a08c31; its one non-blocking test extension is applied.

**Proof and limits:** A focused test per row through the public CLI, then one day on the H3 lane against the measures in [plan.md](plan.md#completion). Not shown: lanes other than H3, and chat creation without a browser.

**Review rounds:** R at most 1 round, after DP-6, on all rows together. No RS1: nothing user-facing builds on an intermediate result.

**Run start:** Pending — No run is authorized. Next: the owner places the run (recommended: Release 17, H3 lane pilot, after the sense-check). Then record these fields once in this line:

- **Go:** the owner's words, date and link to where they were given.
- **Covers:** phase or task IDs.
- **Plan SHA:** the astrid-dev commit the run starts from.
- **Accountable:** session ID, manager route, permission mode and a one-line reason ([who answers](../../agent/shared/run-contract.md#who-answers-for-a-run)).
- **Workers:** Codex or Claude, and the account check from [start-session step 11](../../agent/shared/workstreams/start-session.md#procedure).
- **Release and landing:** per repository, the release branch and plan branch, or the [landing rule for repositories without release branches](../../agent/shared/pipeline.md#branches-and-pull-requests); or `astrid-dev-only`.
- **May do alone:** what the run may do without asking.
- **Needs the owner:** what still needs the owner's go.
- **Advisor:** session ID or none.
- **Check-ins:** Hourly, 60 min; additions: none; until <end condition> ([check-in](../../agent/shared/workstreams/check-in.md)).

In a [lane](../../agent/shared/glossary.md), write only the pointer form instead: `**Run start:** Lane <lane>: the brief records the owner's go, authority and limits.`, with `<lane>` a relative link to the lane brief; the same **Check-ins:** field follows the pointer.

## Owner decisions

Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this plan adds or narrows.

Record plan rulings in the [ruling format](../../agent/shared/run-contract.md#coordination-boards-and-check-ins). Number each decision the owner must make (`D1`, `D2`, …) with the options, your recommendation, and the [default and the date it applies](../../agent/shared/workstreams/flags.md#raising-a-flag); when decided, rewrite it as a ruling-format bullet. If there are none, write `None` and keep the heading.

- **D1 Where it runs.** Ruled: the H3 lane, already running a deployer from documents (owner, 6 Dec 2026, Lead session).
- **D2 Caps.** Ruled: `max_active` 6 and `new_per_tick` 2 for one lane; a per-lane cap only when a second lane joins (owner's numbers, 6 Dec 2026).

## Source identities

Before code work, record the actual repository/ref/SHA, retained changes, base versus donors, and intended integration destination: for a plan in Release 14 or later, its plan branch in each repository it changes ([branches](../../agent/shared/pipeline.md#branches-and-pull-requests)). Never guess or confuse historical snapshots with the current source.

## References

Link supporting research, reviewer notes or the owner's decision when readers need the detail. Keep credentials, private logs and machine-specific data out of this pack.
