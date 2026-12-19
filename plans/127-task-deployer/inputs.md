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

**Challenge:** Reviewed — Astra sense check, ACCEPT WITH CHANGES on `ba2c1386d4a0afa4288207d6718b691df0a08c31` after re-checks of the HOLD on `641978e2`; every finding adopted ([report](evidence/sense-check.md)).

**Proof and limits:** A focused test per row through the public CLI, then one day on the H3 lane against the measures in [plan.md](plan.md#completion). Not shown: lanes other than H3, and chat creation without a browser.

**Review rounds:** R at most 1 round, after DP-6, on all rows together. No RS1: nothing user-facing builds on an intermediate result.

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits. **Go:** Owner, 6 Dec 2026, in the [Release 17 Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9): "I think we should just deploy haikus and sonnets to build out this task. The kind of the plan 127 stuff." **Covers:** DP-1 to DP-6 and R. **Plan SHA:** `33bf11ac3c96f6d16c6ee6812b19f19a01bcad10`. **Accountable:** Claude session `release-17-lead` (`session_011EzfVzwqZJRctZ5jAQnQc9`), manager and run owner; route X, since DP-1 to DP-3 change shared guards. **Workers:** Claude cloud sessions, Sonnet for DP-1, DP-2, DP-3 and DP-6, Haiku for DP-4 and DP-5, one card each. **Release and landing:** astrid-dev: `release/17/plan-127` into main; task branches `task/127/<id>`. **May do alone:** claim, judge, merge task branches into the plan branch, close cards, and open the plan PR. **Needs the owner:** nothing beyond this go. **Advisor:** none. **Check-ins:** Hourly, 60 min, within the Lead's own check-ins; additions: none; until plan complete.

**Readiness:** 2026-12-06 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:52e95e5c6915587896c30447e90bf2112c6d78312d758d6b506c4e1bb4d93b55
- **Board:** https://github.com/banodoco/astrid-dev/issues/3176

## Owner decisions

Inherits every rung above ([brief ladder](../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this plan adds or narrows.

Record plan rulings in the [ruling format](../../agent/shared/run-contract.md#coordination-boards-and-check-ins). Number each decision the owner must make (`D1`, `D2`, …) with the options, your recommendation, and the [default and the date it applies](../../agent/shared/workstreams/flags.md#raising-a-flag); when decided, rewrite it as a ruling-format bullet. If there are none, write `None` and keep the heading.

- **D1 Where it runs.** Ruled: the H3 lane, already running a deployer from documents (owner, 6 Dec 2026, Lead session).
- **D2 Caps.** Ruled: `max_active` 6 and `new_per_tick` 2 for one lane; a per-lane cap only when a second lane joins (owner's numbers, 6 Dec 2026).

## Source identities

Before code work, record the actual repository/ref/SHA, retained changes, base versus donors, and intended integration destination: for a plan in Release 14 or later, its plan branch in each repository it changes ([branches](../../agent/shared/pipeline.md#branches-and-pull-requests)). Never guess or confuse historical snapshots with the current source.

## References

Link supporting research, reviewer notes or the owner's decision when readers need the detail. Keep credentials, private logs and machine-specific data out of this pack.
