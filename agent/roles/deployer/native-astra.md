---
description: Supervise programmatic dispatch with a live Codex parent, native Astra authors and independent reviewers. Keep ordinary cards on Muse Ember.
---

# Deploy native Astra subagents

**R17 exception.** In Dependable, H3 and Core follow the [supervised trial](../../../docs/task-dispatch.md#r17-supervised-trial) before using any example below. Keep the existing named parent and cadence. X uses native Astra low and S uses native Astra high. Include the [bounded Luna instruction](../../../releases/17.md#release-17-worker-routes). Confirm an actual start with `--confirm-native` and the real agent ID before the ACK and reply. The parent cannot grant its own approval.

## When to use

Use this [deployer](../deployer.md) workstream for an authorized lane or one of its plans. One Codex parent handles Astra launches and checks the results. A separate timer can run Ember. Both consume the same Otto task rows, reservations and capacity. The parent must have native delegation, access to the worker host and permission to launch subagents.

**First visit:** use the [Astrid prompt](#prompt-for-an-astrid-dev-agent) to operate an existing lane or the [Otto prompt](#prompt-for-an-otto-agent) to port the approach. Reading this guide grants no lane authority. Until the [dispatcher PR](https://github.com/banodoco/astrid-dev/pull/4065) is on main, use the PR revision for inspection and disposable tests only.

## Outcome

Every worker has one holder, one base and one proof trail. A replacement parent can determine what is running, what needs a decision and which work is safe to start.

## Inputs

The active brief, plan records, board cursors, approved limits, state directory, current permit, host access and native model list.

## Procedure

### First check

1. Read the brief on current main, its go, limits, boards, actual session identities and accepted review budget. Verify the [run contract](../../shared/run-contract.md) and [host setup and permit](../../../docs/task-dispatch.md#prepare-a-supervised-first-pass). Resolve a missing or outdated record before claiming. Check the actual scheduler and host. An empty local state directory proves nothing about another host.
2. On the same host select the lane, its brief path, the shared state directory and a permit outside the checkout. Use a clean controller at current main and separate base clones. In the permit set `"astra_transport": "native"` and the approved `"astra"` model. Check the parent can spawn that exact model at high and xhigh. Keep credentials out of the permit.
3. Start with read-only checks. Set the shell variables to the real values from the brief and host. For one plan replace `--lane "$LANE"` on dispatcher passes with `--plan "$PLAN"`. Continue checking sibling holders.

```sh
python3 scripts/task_dispatch.py --inspect --lane "$LANE" --state-dir "$STATE"
python3 scripts/task_dispatch.py --status --state-dir "$STATE"
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE"
python3 scripts/astrid_dev.py task pulse --lane "$BRIEF" --hours 1
python3 scripts/astrid_dev.py task ready --lane "$BRIEF" --held
```

If the mode is plan managers or chat deployer, use that role's procedure. If the lane is prepared, paused or waiting on authority, report the missing condition and keep the worker queue closed.

### Run one supervised pass

| Work | Who acts | Boundary |
| --- | --- | --- |
| N | Muse Ember Standard | Ordinary pass without `--native-astra`, within the approved usage window. |
| X / S | Fresh native Astra at high / xhigh | Active parent takes each prompt and owns its reply until the process returns. |
| RS or R | Fresh independent Astra at the approved review effort | Read-only against exact ranges after an authorized review start. No author permit. |
| Blocker, integration or scope decision | Orchestrator | Resolve within authority or route to the named decision maker. |

Reserve capacity for due reviews first. Count live, unstarted and uncertain writers across providers. Use one start on the first pass. Do not run competing schedulers for a lane.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --native-astra "$MODEL" --preflight "$PERMIT" --limit 1
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --native-astra "$MODEL" --execute "$PERMIT" --limit 1
```

Confirm the prepared card, scope and base before executing. Keep the executing process alive. Immediately read `--status` in a second terminal and identify this pass’s waiting native holder by lane, plan, card and base. Use a new short agent name. Take once.

```sh
python3 scripts/task_dispatch.py --state-dir "$STATE" --take-native "$HOLDER" --agent "$NAME"
```

Launch a fresh native subagent with that name, returned model, effort, instructions and absolute worktree. Tell it to verify the base, stay in scope, run the focused checks and leave edits uncommitted. Keep the original final message in a private file outside the checkout. Only after the worker stops, relay it verbatim.

```sh
python3 scripts/task_dispatch.py --state-dir "$STATE" --reply-native "$HOLDER" --agent "$NAME" < "$FINAL_MESSAGE"
```

A successful author reply has one `COMMIT <file>` line per changed file and a final `Proof: <selectors>` line. Never manufacture a success reply. Confirm the original pass exit, receipt, task tip and board post. The runner handles commit, push and proof. A submitted reply alone proves none of them. The 45-minute default includes testing. Do not wait until the next check-in to deliver a reply.

### Repeat the check-in

Use the approved brief cadence. For a 15-minute parent, schedule a single recurring check-in per shared parent, verify the first wake and keep separate cursors per lane. Do not start a second parent if the prior pass is still active. Use the [programmatic check-in](../orchestrator/orchestrate-deployer-lane.md#programmatic-check-in) each time.

- Check liveness, holder, board, worktree, remote branch, build result, claims left and destination tip. Preserve uncertain work. A lost reply, duplicate take or missing host requires reconciliation. Never replace a potentially live writer.
- Check whether the task actually meets its outcome, including what the tests leave unproved. Integrate and reprove if the destination moved. A sense check cannot close a [formal review](../manager/review.md). Start only a due, budgeted round. Record the independent verdict once. Route HOLD findings back through the plan.
- For an in-scope repair, land its row and dependencies through a progress PR. Then permit it and set `first` for the next eligible slot. Remove the hint on admission. Keep unrelated work moving.
- Record actual starts, closures, blocked causes, proof gaps, next owner, next check and board cursors. Escalate decisions promptly. Stop the relevant admissions on hold or closure. Retire the shared schedule after its last lane ends.

## Completion

Every admitted holder has an outcome or a named recovery owner. The next parent can resume from the recorded evidence and cursors.

## Prompt for an Astrid Dev agent

> Use banodoco/astrid-dev as the source of truth. Read agent/roles/deployer/native-astra.md, docs/task-dispatch.md and the current brief for <lane or plan>. Act as the native Astra deployer and sense-checker for that scope only. First inspect the mode, owner go, scheduler, existing parent, host, permit, reservations, dependencies, bases and review limits. If already supervised, coordinate with that parent and do not duplicate it. With delegated authority, run a supervised first pass and use the approved check-in cadence. Keep N on Ember Standard, launch fresh native Astra X high and S xhigh, and use separate read-only reviewers on authorized exact ranges. Stay with each take/reply through proof. Preserve uncertain work, resolve blockers and report evidence and the next decision. If anything is missing, give the precise blocker and continue safe preparation. Do not infer permission to spend, publish or expand scope.

## Prompt for an Otto agent

> Work in banodoco/otto. Read banodoco/astrid-dev PR #4065, especially agent/roles/deployer/native-astra.md, docs/task-dispatch.md, scripts/task_dispatch.py, scripts/ember_runner.py and their dispatch tests. Pin the reviewed revision. Map the behavior onto Otto’s current task, claim, review and proof APIs. Propose and implement the smallest reusable handoff in an isolated branch within your authority. Keep one task source and one reservation per attempt. Separate provider-neutral admission, bounded workspaces, exclusive take/reply, recovery and exact-head evidence from Astrid’s boards, paths, provider bindings, billing rules and schedule. A live parent must launch native subagents. Keep reviews independent. Test two projects sharing a card ID, simultaneous parents, lost replies, moved bases, failed proof and a HOLD returning to the queue with local fixtures. Report the patch, commands, results, compatibility and how Astrid can adopt it. Do not activate production lanes, replace existing workflows, release packages or use paid providers.
