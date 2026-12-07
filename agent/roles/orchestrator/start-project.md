---
description: Prepare an accepted project and hand off its authorized manager launch, including route, review budget and queue readiness.
---

# Start an authorized project

## When to use

When asked to start a project or deliver an outcome without a prepared plan; also when preparing the next item in an authorized queue.

## Outcome

A scoped and approved plan with a verified manager launch and an explicit next action, or a precise blocker awaiting its owner.

## Inputs

The owner's request, strategy, plan and task records, lane brief or Run start, and repository setup and review evidence.

## Procedure

When the lane brief's How it runs names the `chatgpt` option, hand over each plan's Codex-app manager launch instead of this standard whole-project handoff. The manager opens one fresh ChatGPT chat per task and runs the plan's reviews ([run a plan's ChatGPT chats](../manager/chatgpt-chats.md)); you open no chats.

1. **Plan it, or confirm its plan.** Start from [`strategy.md`](../../../strategy.md) and the [catalog](../../../plans/index.md). With no accepted plan, write one with [Plan](../../shared/workstreams/plan.md) (you may plan it yourself) and get the owner's scope decision. A draft plan authorizes nothing, and no manager starts before its plan is merged.
   - **Fix the scope when the run starts.** If the owner adds scope to a running release, say what it reopens (tests, re-pins, review) and offer the next release instead; add it only if the owner decides to.
2. **Check the cloud setup** ([host workstreams](../orchestrator.md#workstreams), [Claude Cloud setup](../../shared/workstreams/codex-in-claude-cloud.md#claude-cloud-setup-no-permission-prompts)) for each repository the plan changes.
3. **Farm it out.** Choose the [manager's route](../orchestrator.md#choose-the-managers-route). For a plan outside a lane, use the [start-session preparation](../../shared/workstreams/start-session.md#prepare-a-plan-run-outside-a-lane). It records the run authority in `Run start` and hands over the manager's start message after that record is merged. In a lane, follow the lane brief and its existing manager handoff.
   **Before you launch a manager, check it can decide alone.** Its cards meet the plan workstream's [card its runner can decide alone](../../shared/workstreams/plan.md) rule, and its `Run start` May do alone lets it correct a card that contradicts verified source while keeping the card's outcome. A manager that has to ask what the plan could have settled is a plan defect, not a question. **Then check its reviews.** The plan passes `python3 scripts/astrid_dev.py check` (`review-limits`): a maximum on every `RS` and `R` row, an agreed `**Review rounds:**` line, and `rounds used: <k> of <n>` current on each row. Follow the [host-specific launch row](../../shared/workstreams/start-session.md#launches-by-host); for an ordinary launch, put the board and review counts in the handoff and link their durable record. Never launch a manager on a plan that fails it.
4. **Check-ins.** Every manager, and you, sets its hourly check-in at start-up by [start-session step 6](../../shared/workstreams/start-session.md#procedure); [check-in](../../shared/workstreams/check-in.md) says what each covers.

### Keep a queue moving

**A queue is yours to keep moving.** For an ordered queue, follow these steps:

- **Prepare the next item before the current one ends:** its cards re-planned against what just landed, and its start message (outside a lane, its `Run start` line too).
- **Get the go once:** one standing go from the owner for the whole queue, given in the manager's session and recorded in the brief's Go (outside a lane, on each `Run start` line). Without it, every item waits for the owner.
- **An item gated on an outside event** (a release publishing, an owner setting) is still built on its plan branch, with only publication to `main` waiting. Say what is gated, and on whom, in every report.

## Completion

The approved plan is ready and its launch has been handed over; queue dependencies and the next gated action are recorded.
