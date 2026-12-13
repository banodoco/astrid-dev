# Shot ideas to tasks

**Project:** Shot ideas to tasks

**Goal:** A creator lists several ideas for a shot, each with its own assets and instructions, turns any idea into a pending task, and sees the generation that comes back attached to that idea and that shot. They can filter by state, choose a take, or put it on the timeline.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD (rough first guess: 8 to 12 engineering days across Runtime, Agent and App once Plan 126 has landed)

**Waiting on:** Plan 126 (Timeline statuses) reaching Release 18; the owner's decisions D1 and D2 in [inputs.md](inputs.md#owner-decisions)

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [AA-001 — sustained creative work](../../vision/gaps/AA-001-sustained-creative-work.md) (primary), [F-003 — creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

## Outcome and scope

Release 17's [Plan 126](../126-timeline-statuses/plan.md) gave each shot a plan: one list of inputs (`media`, `clip`, `from`, or `make` for something still to be made), optional steps, and takes that point at clips. Approving a take makes it `output`, and the others become `draft`. What is missing is the link between planning a generation and running it. Nothing turns a planned item into a task. A take can carry `generation: run-…`, but only if someone types it in. Nothing shows which ideas are still pending, which have run, which failed, and which one is in use.

When this is done:

- **Ideas on a shot.** A shot plan holds any number of named ideas. Each idea has a stable id (`i1`, `i2`, …), a short name, general instructions, its own inputs (Plan 126's input list, so assets can be shared or overridden), and optionally a recipe and fills ([Plan 66 templates](../66-h3-composable-core/plan.md)). Each idea keeps a revision number so that every attempt records the version it ran.
- **Pending task per idea.** `astrid timelines shots idea submit <shot> <idea>` creates a pending task from the idea without spending compute. `--run` (or a later `idea run`) submits it. Running a generation by hand links back with `--for-shot <shot> --idea <idea>`, and `idea link <shot> <idea> <run>` attaches a run made earlier. The parameters can still be typed by hand: the link is what makes it programmatic.
- **Generation lands on the idea.** When a linked run finishes, its output is added to that idea as a `draft` take with the run id, the idea id and the idea revision. A failed run is recorded as a failed attempt. A retry adds an attempt. Submitting the same idea and revision twice is refused unless `--again` is given.
- **Done, said by the creator.** The creator can mark an idea `done` (and undo it), with an optional note. This is the one stored state: "it has a generation" is not the same as "this idea is finished". The list and the editor can show done ideas only, or hide them.
- **States, derived, not stored.** Each idea shows one state: `planned`, `pending`, `queued`, `running`, `failed`, `generated`, `selected` (its take is the shot's `output`) or `on timeline`. `astrid timelines shots idea list` filters by state, shot and timeline.
- **In the editor.** The shot's plan card lists its ideas, each with its attempts and takes as thumbnails, and has a state filter across the timeline. From a take, the creator can **use this one** (Plan 126's approval, TS-17) or **add to timeline** (Plan 126's placement, TS-18). How the App performs these two actions is decision D1.

**Deferred:** review comments and frame-specific feedback on ideas or takes, and side-by-side comparison, both from [#4325](https://github.com/banodoco/astrid-dev/issues/4325). Also deferred are placing a generation at a timeline time or track ([Plan 37](../37-generate-time-destination/plan.md), paused to Release 19) and automatic placement after generation (the post-generation placement work).

## Existing work and decision

This builds on Plan 126 and changes none of its rules: takes are still clips, approval still promotes one take, and the agent stays the plan's writer unless D1 says otherwise. [Plan 66](../66-h3-composable-core/plan.md) deliberately left out automatic take recording on shots. Its critique asked that writeback after async completion, failure, retry and concurrent edits be defined first, so SI-2 defines those rules before any code. [Plan 131](../131-media-short-ids-follow-up/plan.md) short ids let a plan input name a `run:` or `task:` output; this plan reuses those ids for the link. The full request is in issue [#4325](https://github.com/banodoco/astrid-dev/issues/4325), and this plan takes its core: several ideas per shot, pending before compute, task links and take writeback, a state filter, and choosing a take. Related issues: [#841](https://github.com/banodoco/astrid-dev/issues/841), [#751](https://github.com/banodoco/astrid-dev/issues/751) and [#3573](https://github.com/banodoco/astrid-dev/issues/3573). Evidence and the open decisions are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

SI-1 (design, read-only) can start now. Code waits for Plan 126 to reach Release 18, because the idea list extends its input list and its take statuses. After SI-2, Runtime schema (SI-3) goes first, then the Agent work in parallel: commands (SI-4), linking and writeback (SI-5), and list and filter (SI-6). The App card (SI-7) follows SI-3 and SI-6. Minkhole (SI-8) proves the whole flow. See [tasks.md](tasks.md). Recording this plan does not authorize implementation. Release placement is D2.

## Interfaces and handoff

**Consumes:** Plan 126's shot-plan shape (input list, steps, takes, TS-17 approval, TS-18 placement) at its accepted sha on Release 18; Plan 66 recipe fill (`--from-shot`); Plan 131 short ids; the Agent's generation run records (`run-…`).

**Produces:**

- idea ids on a shot plan;
- a pending-task record per idea attempt;
- the `idea submit/run/link/list` commands;
- a take with `generation`, `idea` and `idea_rev` set by writeback;
- the derived idea state;
- the App plan card's idea list and filter.

Other plans (post-generation placement, Plan 37, review comments) can build on the idea id and the take's run link.

## Completion

On the Minkhole cut, one shot has three ideas: an image-only generation, a masked variation, and one run by hand.

- All three show as `pending` before any compute.
- Two are submitted and one is linked by hand. Each finished run appears as a `draft` take on its own idea, with its run id.
- One run is made to fail. It shows `failed`, and a retry adds a second attempt to the same idea.
- Filtering the timeline by `generated` lists exactly those takes. Marking one idea `done` and filtering by `done` lists only that idea.
- Choosing one makes it `output`, and its idea shows `selected`. Adding another to the timeline shows `on timeline`.

**Negative cases:**

- submitting the same idea revision twice is refused;
- a run linked to an idea that was deleted, or whose shot is gone, is kept as an orphan record and not written onto another shot;
- two runs finishing at once on the same shot both land, with no lost writes.

The proof is local plus one hosted generation per route used. It says nothing about review comments or comparison views.
