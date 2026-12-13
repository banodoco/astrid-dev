# Inputs — Shot ideas to tasks

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending: the owner described the end state on 13 Dec 2026, in their chat with the Release 18 Lead. Multiple shots or ideas, each with several assets and general instructions, linked to pending tasks. When a task finishes, its generation is linked to that idea and shot. The front end can filter by state, choose one, or add it to the timeline. This plan writes that down. Next: the owner confirms scope, D1 and D2.

**Prior art:** Partly inspected on 13 Dec 2026 (Agent `release/18/main` c4253d8d; astrid-dev `main` c960e6db).

- `astrid/sdk/shot_plan.py` stores one plan per shot at `payload.metadata.plan`. Takes already accept `generation: run-…`, but only through a manual `--add-take`.
- `astrid/core/generation/cli.py` `--from-shot` fills a recipe from a shot but writes nothing back.
- [Plan 126](../126-timeline-statuses/plan.md) (Release 17) replaces inputs with one list including `make` items, adds steps, makes takes clips, and promotes one take to `output` (TS-17).
- [Plan 66](../66-h3-composable-core/plan.md) cut automatic take recording until writeback rules exist.
- [Plan 37](../37-generate-time-destination/plan.md) (paused to Release 19) targets timeline time and track, not shots.
- [Plan 131](../131-media-short-ids-follow-up/plan.md) gives `run:` and `task:` short ids.
- [#4325](https://github.com/banodoco/astrid-dev/issues/4325) is the fullest statement of the request.

Next, SI-1 must establish whether the Agent has a pending or queued task record today, and where it would live.

**Approach:** Pending: the draft extends Plan 126's plan with ideas and records links on the take rather than in a new store, so the timeline revision stays the one record. The alternative is a separate task table keyed by shot and idea. Next: SI-1 compares the two and recommends one.

**Challenge:** Pending: async writeback into a timeline that the creator is also editing is the risk Plan 66 named. Next: an independent critique of SI-2's writeback rules before SI-3.

**Proof and limits:** Pending: see [plan.md](plan.md#completion). Next: SI-1 turns it into exact commands.

**Review rounds:** Pending: recommend RS1 after SI-2, plus 2 final rounds, because writeback reaches users' timelines. Next: the owner confirms.

**Run start:** Pending: no run is authorized. Next: the owner's go, through a release lane (D2).

## Owner decisions

- **D1: Who writes from the editor.** Plan 126 keeps the App read-only for plans, and the agent writes. Options:
  - (a) "use this one" and "add to timeline" put a ready command in the chat box for the agent to run;
  - (b) the App calls the same Agent commands directly for these two actions only;
  - (c) read-only, with filter and links only.

  Recommendation: (b). These are the two actions the owner asked for, and they reuse the agent's own commands and checks. Default if not decided by 20 Dec 2026: (a).
- **D2: Release.** Options:
  - (a) SI-1 and SI-2 now as Release 18 prep (read-only), with code in Release 19;
  - (b) all in Release 18 after Plan 126 lands.

  Recommendation: (a). Release 18 is past its midpoint and Plan 126 has not landed yet. Default if not decided by 16 Dec 2026: (a).

## Source identities

Read for this draft:

- astrid-agent `release/18/main` c4253d8d;
- astrid-dev `main` c960e6db.

No code work yet. Before SI-3, record the Runtime, Agent and App release and plan branches for the release chosen in D2, and Plan 126's accepted sha on that release.

## References

- [#4325](https://github.com/banodoco/astrid-dev/issues/4325): multiple planned generations per shot, with task links and take feedback.
- [#841](https://github.com/banodoco/astrid-dev/issues/841), [#751](https://github.com/banodoco/astrid-dev/issues/751), [#3573](https://github.com/banodoco/astrid-dev/issues/3573).
- [Plan 126](../126-timeline-statuses/plan.md), [Plan 66](../66-h3-composable-core/plan.md), [Plan 37](../37-generate-time-destination/plan.md), [Plan 131](../131-media-short-ids-follow-up/plan.md).
