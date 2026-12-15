# Release 17 handoff

> **15 December transfer.** Check the [preparer’s board handover](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7723042390) and later replies. Start with [Lead recovery on Codex](lead-schedule.md), the [current assignments](../17.md#lane-slots) and the [cut decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7721998728). Check for newer posts. Previous starts and dispatcher activations grant no new authority.

## Find your first action

After explicit reactivation of your role, use the [release page](../17.md) for scope and the relevant brief below for authority. Check the latest board messages, holders, actual tips and open PRs before relying on any dated example. If the board contradicts the brief, stop only that action and have the accountable role reconcile both. Record the correction in its original home.

| Role | First decision or action | Evidence the Lead checks |
| --- | --- | --- |
| [Lead](lead-schedule.md) | Verify succession, both schedules and current coverage. Act on cut risks and unresolved landings now. | Current release heads, decisions, receipts and the next check for each hold. |
| [Core](briefs/core.md) | Check coverage exception and the Plan 38 split against [handover](https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-7721034116). | Preserve 09 and 63 and the 121 dependency. |
| [H3](../16/briefs/h3.md) | Check Plan 126 Runtime before Agent and App against [handover](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7721039938). | Exact tested heads or carry. Keep RS1.15 held. |
| [Dependable](../16/briefs/dependable.md) | Reconcile [handover](https://github.com/banodoco/astrid-dev/issues/3168#issuecomment-7721036599), Plan 90 closure and WS-12/16 with the actual hosts. | Preserve work and check evidence before the cut. |
| [Worker](../../agent/roles/worker.md) | Match the current reservation, precise scope, allowed files, base and evidence required by the task row. Continue the named branch. | READY-PROOF with exact tip, focused result, unproved claims and evidence per repository, or BLOCKED with the decision needed. |
| [Reviewer](../../agent/roles/manager/review.md) | Check the declared stop, remaining budget, independence and exact range before reviewing. | A verdict tied to that range, concrete findings and the recipient of each repair. No extra round from a session change. |
| [Qualifier](../../plans/124-release-17-qualification/tasks.md) | On authorized launch, reconcile QP-1 and QP-2 against the served baseline and agreed support matrix. QP-3 needs stable landings. QP-4 needs the frozen candidate and approved venues. | [Installed evidence](../../plans/124-release-17-qualification/checks.md) per supported journey, failures routed and unqualified claims visible. |
| [Owner](../17.md#waiting-on-the-owner) | Decide activation, scope, access, money, machines and publication separately. | One bounded question with the Lead’s recommendation, evidence and consequence of waiting. |

## Lead checks and intervention

Use the [existing slots](../17.md#lane-slots) and boards. Record the latest message actually read on each relevant board. A timer firing does not demonstrate that the role consumed the wake. Check the session turn, read position and resulting action or justified wait. Report two missed slots to the owner. Never start a second writer to repair a missing acknowledgment.

- **At takeover** verify previous sessions and schedules stopped. Confirm the reopened Dependable board and the H3 exception before dispatch. Confirm the machine has the Otto commit pinned in `otto.toml`. A stale installation can reject this workspace before the first read.
- **Before dispatch** use [the lane procedure](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [the deployer tick](../../agent/roles/dispatcher/chatgpt.md). Reconcile both the lane and plan board, including card-specific holds. An admitted row still needs authority. A blocked or proof-stopped chat needs an admitted resume before a new send. Check actual delivery before retrying when GitHub is unavailable.
- **Before calling a lane idle** check unprocessed proofs, review rows, release PRs, accepted work still awaiting integration and owner-gated evidence. Give each wait one next actor and the specific event that releases it. If a core decision waits beyond one check-in, take it at the next Lead check within existing authority. Route unresolved tool faults to the Lead with command, current head and refusal.
- **Before counting a landing** verify each repository against the release branch. Compare the exact run to the current complete base by test ID. Check new and missing IDs separately and honor required gates. Refresh evidence when a head moves. A card tick, a plan merge, release integration and installed qualification are four different results.

## What the readers can tell you

From the checkout, `python3 scripts/release_owed.py 17` or `python3 scripts/release_owed.py 17 --lane core` reads local records only. It highlights done plans with open records, explicit landing rows and named waits. It does not interpret every prose dependency. Check for already-landed work, inactive placeholders and missing records. The 113 and 117 entries are independent Workspaces deliveries. The 68 record needs reconciliation against the existing Agent and VibeComfy evidence. The output cannot grant a start or prove a merge.

After reactivation, use the existing `python3 scripts/astrid_dev.py` commands. Substitute the current brief path for BRIEF and actual spare chat count for N.

| Question | Read | If the evidence differs |
| --- | --- | --- |
| Who has the move? | `task ready --lane BRIEF --held` and the relevant board posts | Preserve the holder. Inspect the existing conversation and exact reply before any retry. |
| What can open? | `task ready --lane BRIEF --free N` | Read current exceptions and route limits. A delayed ACK, a hold or a closed board needs reconciliation before action. |
| What actually moved? | `task pulse --lane BRIEF --hours 1` and `task flow` | Compare starts, acceptances, unresolved blocks and actual release commits. ChatGPT and Ember have separate capacity. |
| What still needs integration? | Local owed report plus the [Branches table](../17.md#branches), open PRs and [branch verifier](../../scripts/release_branches.py) | Treat stale or unavailable data as unknown. Only a verified head and ancestry settle the question. |

Follow the [hourly Lead procedure](../../agent/roles/leader/run-a-lead-check-in.md). Verify one-hour and three-hour starts and acceptances, then give the owner the progress report. After each product landing compare full post-merge CI with the release baseline even if PR checks passed. The hour’s update belongs in the existing STATUS. For each exception give the item, last verified evidence, next actor, condition for acting and expected receipt. Persist decisions in the release page, brief or task row that governs them. These checks do not add a review stop.
