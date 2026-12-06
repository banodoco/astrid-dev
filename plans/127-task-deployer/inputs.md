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

**Approach:** Reuse the row as the queue and the brief, the holder field as "active", and board posts as the done and blocked signals. Add two commands (`deploy status`, `deploy next`), one transition (`task release`), and one role page. Rejected: a separate queue file or per-card brief files, which would be state to keep in sync; and a deployer with judgement, which would duplicate the orchestrator.

**Challenge:** Pending — the owner asked for an independent sense-check for loose ends and over-engineering. Next: Astra sense-check of this draft, recorded here with its report.

**Proof and limits:** A test fixture per command (cap refusal, release returning a card to READY, state from posts). Then the one-day pilot measures in [plan.md](plan.md#completion). Not shown: lanes other than the pilot, and chat creation without a browser.

**Review rounds:** R at most 1 round, after the pilot, on the commands, role pages and pilot report together. No RS1: nothing user-facing builds on an intermediate result.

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

- **D1 Where the pilot runs.**
  - Options: (a) Release 17's H3 lane now, where Plan 68 has no open card and Plan 66 has none ready, so retiring its managers is low-risk; (b) start of Release 18.
  - Recommendation: (a).
  - Default: (a), from Tue 8 Dec 2026 unless the owner says otherwise.
- **D2 Caps.**
  - Options: `max_active` 6 and `new_per_tick` 2 on a 10-minute tick (the owner's numbers); or add a per-lane cap once more than one lane uses the deployer.
  - Recommendation: 6 and 2 for the one-lane pilot; decide a per-lane cap only when a second lane joins.
  - Default: 6 and 2, from the first deployer run.

## Source identities

Before code work, record the actual repository/ref/SHA, retained changes, base versus donors, and intended integration destination: for a plan in Release 14 or later, its plan branch in each repository it changes ([branches](../../agent/shared/pipeline.md#branches-and-pull-requests)). Never guess or confuse historical snapshots with the current source.

## References

Link supporting research, reviewer notes or the owner's decision when readers need the detail. Keep credentials, private logs and machine-specific data out of this pack.
