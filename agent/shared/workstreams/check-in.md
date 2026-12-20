---
parent: otto:workstreams/coordination
description: Run and resume a role's scheduled check-ins from its master document and board.
---

# Check-in

## When to use

At a Lead, orchestrator, manager or Qualifier's scheduled check-in, and when resuming its session.

## Outcome

Requests are answered, work moves, and a replacement can resume.

## Inputs

The launch line, master document and its Check-ins, applicable rulings on the [brief ladder](release.md#keep-the-releases-records), boards, and plans' `tasks.md` files.

## Procedure

**Advance the work on the first turn and every return.** Use the current task list and board changes as your queue within the assignment. For each actionable item, do the work or verify what the delegated process actually achieved. Before waiting, ask “What could I finish if the answer came an hour from now?” Do it now. Try an independent source when one route fails. A scheduled wake is a backstop, never a reason to postpone available work.

Record the result and proof or the exact obstacle, attempts, recommendation, decision maker and next trigger. Send the unresolved decision to its owner now. Reuse an existing escalation while its commitment holds. The supervisor clears shared obstacles and verifies progress resumed. Preserve deliberate holds and healthy work in flight. If nothing actionable remains, record why and when that changes. Never manufacture activity or bypass a gate.

### Coordinate on GitHub

At launch, takeover and **every wake**, work the existing [GitHub issue boards](../run-contract.md#coordination-boards-and-check-ins) before collecting totals. Use the same route whenever you need another role between wakes. Assume separate machines with no shared chat.

Check the issue and the addressee separately before sending.

| Message | GitHub issue | Address to | When |
| --- | --- | --- | --- |
| New escalation from a lane | Lead | Lead | Immediately |
| New direction from the Lead | Affected lane | Its orchestrator | Immediately |
| Answer, updated evidence or missed deadline | Issue with the original ask | Other party, with `reply_to` | On discovery |
| Lane STATUS | Own lane | Lead | At operational launch and when the hour is due |

An exchange between reports needs only the directed comment. Do not send an extra STATUS or address one to yourself. At the next reporting deadline include the exchange link and outcome.

1. **Read.** Match boards and current recipients to the release and brief. Read full comments [by cursor](#choose-the-evidence) on your own issue, the issues you supervise and any issue carrying a request you still need answered. A lane includes its Lead issue. Check earlier open links even if a newer post advanced the cursor. On transfer pick up requests to the outgoing holder.
2. **Act and address.** Resolve what you own. For each action someone else must take, post a signed comment on **their** issue now. A lane asks on the Lead issue. The Lead directs each affected orchestrator on that lane’s issue, linking any shared ruling. Include the action, evidence, what can continue and when you need a result in UTC. Ask for the result on the same issue. A general STATUS or a private chat leaves that handoff incomplete.
3. **Reply and verify.** Answer on the issue where the request appeared, addressed to the requester, with `reply_to` set to the original comment ID. Give the decision or action and its evidence, or name the next actor and check time. Verify the posted comment and keep its link. The requester reads the answer there, acts within scope and reports the requested proof against the same exchange. Check the effect before closing. Match proof to the request. A fresh start receipt can prove delivery while the card still awaits review. If instructions change, add a linked comment so a cursor reader sees the change.
4. **Carry forward.** Before reporting a wait after a post or long task, reconcile each open decision against the latest replies and edits on the request and affected boards. Read from the last verified cursor, including replies that crossed your own update. Match by request, addressee and scope even if the reply lacks a link. Apply and acknowledge a matching answer this turn. If the read is incomplete, check the relevant tail or thread directly and report any remaining uncertainty. In your own STATUS when due and in any HANDOVER, keep unresolved links, next actor, deadline and per-issue cursors. Chase missed commitments on the existing exchange. If posting fails, verify whether it landed before retrying and flag any remaining delivery gap.

Act when you see a message. The hourly report catches missed work. GitHub does not guarantee a wake. If the deadline precedes the next wake, use the [urgent route](../run-contract.md#coordination-boards-and-check-ins) with the comment link and arrange a timely check. Respect pauses, slot limits and spending authority.

### Choose the evidence

Read the governing release and brief before acting. Run from astrid-dev main with the pinned Otto environment. In this table, prefix `task` and `release` with `python3 scripts/astrid_dev.py`. Use the actual release number and the root-relative brief path. `task --help` and `release --help` list the commands.

| Question | What to read | What to do with it |
| --- | --- | --- |
| Who owns this work? | `python3 scripts/boards.py roster <N>` and the current brief | Verify assignments, host and dispatcher board against Roles. |
| What did they actually say? | `python3 agent/shared/run-contract/inbox.py banodoco/astrid-dev <issue> --after <comment-id>` per board | Full comments, including task posts. Start with the complete previous cursor line. Replace only IDs that advanced. Keep unchanged boards, including the Lead board, even on an empty read. Record `cursor: #9200=90 #4341=80` with actual IDs. |
| What moved? | `task pulse --release <N> --hours 1` for dispatcher lanes, adding `--lane <brief>` to narrow it | Report each lane’s distinct cards. Window totals count events. The default window is three hours. A single-lane view cannot establish release totals. |
| Is the queue moving now? | `task flow --release <N> --lane <brief>` | Inspect live holders, READY depth, spare capacity, last start and acceptance. Timing statistics default to 24 h. Omit the lane for account context. Verify the brief belongs to this release. |
| Which card needs me? | `task ready <plan>` and `task ready <plan> --held` for an active plan | Check dependencies, review rows, holders and the exact post requiring a response. Reconcile with actual receipts before changing custody. |
| No dispatcher? | [Manager supervision](../../roles/orchestrator/supervise-check-in.md), plan boards, task rows, PRs and CI | Account for manager-led plans separately. They do not appear in release pulse. Count verified starts and acceptances on their boards. Report missing evidence as unknown. |

Use only the tools for your role and mode. On an ordinary wake, read the current grant and continue. Never replay a RESUME, set up a second timer or issue a claim because a report shows an inactive queue. For a manager lane skip lane pulse and flow. If the owner asks a direct question, answer it in the requesting conversation.

**Posting.** Follow the [board rules](../run-contract.md#coordination-boards-and-check-ins). For a non-plan board with saved identity, check `python3 scripts/boards.py --as <your-mailbox> whoami` and use the same `--as` for posts (or set `ASTRID_BOARD_IDENTITY` for this session). Preview a lane report with `python3 scripts/boards.py post --board <lane-issue> --to <lead> --type STATUS --file <body> --dry-run`. Resolve preview warnings about missing counts or cursors. Verify the destination, header, [flags](flags.md#counts) and each numeric cursor yourself before posting once under authority. For an escalation change the board to the Lead issue and use the applicable type. For a directed message set `--to <mailbox>` and the verified `--to-session <id>` when known. For replies keep the original issue number and include `--reply-to <comment-id>`. Remove `--dry-run` to send. Verify the returned ID on the issue. The optional `boards.py inbox --all --peek` shows previews only. Without `--peek` it advances saved cursors even for filtered posts.
**The body is a file, never a shell string.** Write the post with the Write tool and pass it by path (`--file <path>`, or `gh issue comment --body-file <path>`); never build it with a heredoc or `$(cat <<'EOF' …)`, which mangles the canonical header and the numeric cursors your reader depends on. Address a role by its mailbox token in `to:` and `to_session:` — `release-19-lead`, `fixes-orchestrator` — never a raw `session_*` id and never a retired holder. Post `CLAIM` and `STATUS` on your own board, and `type: RULING` only on the board whose decision you own ([board rules](../run-contract.md#coordination-boards-and-check-ins)).

### Schedule and resume

The scheduler holds a pointer, never content. Each depth a role runs has its own scheduled pointer at its own cadence; a deeper depth is never a clause in a shallower prompt. Each scheduled prompt is exactly one line, with the depth, sign-off, applicable section and file path filled in:

```text
<Hourly|Zoom-out|Deep> check-in as <sign-off>: follow agent/shared/workstreams/check-in.md and the <Check-ins section or Run start> of <file path> on banodoco/astrid-dev main.
```

Use the master document’s named depths, including any release-specific review in place of a default. When changing hosts translate the UTC slots, check which required helpers are available, and surface gaps without changing the approved route. Set cadence, end condition and additions in the master document's Check-ins table or plan Run start line. At the plan level, customise the manager's check-in with the one line in `inputs.md` Run start. On another machine, follow the launch line to the master document (scope, order, rulings and Check-ins), then the board's last own STATUS (`cursor:`), and the outgoing session's HANDOVER if it posted one, then the plans' `tasks.md`; recreate the scheduled check-ins from these pointers. Verify the replacement in the [role’s authoritative record](take-a-role.md#find-your-role). The Lead records a lane transfer. Never copy scheduler state between machines or claim a recurring check-in is live before a test wake actually fires.

### Switch from transfer to operations

An appointed holder receiving the owner’s personal launch starts or reuses the authorized session check-in immediately, even if worker admission is blocked. Until clearance, check the Lead issue, advance independent work and verify the outstanding change. Report there if the lane board has yet to open. Respect explicit scheduling stops. Preparation alone grants no timer. Never extend an expired transfer grant.

In the receiving thread, **list schedules again**. Match target, enabled state, interval, next fire and stops. Retire a remaining transfer reminder once its replacement is verified and check for duplicates. On failure preserve authorized coverage within its expiry and report the gap. Reuse supervision at activation. Preserve the existing dispatcher.

For a new **or reused** job post initial **STATUS** immediately, even while admission is held. Give the ID, target, cadence, next wake, actual stop conditions, flags and cursors. Verify the first actual fire when due.

### Host setup and proof

Use the actual host's session-scoped scheduler, one pointer per depth. The versions below are the tested reference setup; upgrade them deliberately, not by copying another machine's state.

#### Codex app

At authorized launch, check this thread for an existing [heartbeat](codex-app.md#hourly-automation). Reuse it or create one with the pointer above at the brief’s cadence. Record its identifier, next wake and stop condition in the first STATUS. Verify an actual firing, then cancel at the end condition. If unavailable, follow [waking and urgency](../run-contract.md#coordination-boards-and-check-ins). Keep worker timers off during a pause.

This wakes the orchestrator. A [dispatcher pass](../../../docs/task-dispatch.md#parent-check-every-30-minutes) exits after one batch. Separately verify the authorized worker host's schedule, last run and receipts. Neither a heartbeat nor a successful manual preview proves batch scheduling.

#### Oh My Pi

On macOS or Linux with [Bun](https://bun.sh/), install OMP and the scheduler, then check the plugin:

```sh
bun install -g @oh-my-pi/pi-coding-agent@17.4.0
omp plugin install npm:@jl1990/pi-scheduler@0.8.0
omp plugin doctor
```

Start a new OMP session, or run `/reload` in an existing one. Use a six-field cron expression for an exact local-time minute, or an interval when the minute does not matter:

```text
/schedule prompt cron 0 0 52 * * * :: <one-line pointer>
/schedule prompt every 1h :: <one-line pointer>
```

The default scope is `session`. Use the `schedule_task` tool's `cwd` or `global` scope only when sharing is intentional. `/schedules`, `/schedules history` and `/schedule-cancel <id>` manage the tasks. Prove the wake with `/schedule notify once 1m :: Scheduler proof for <sign-off>` and observe it before relying on recurrence. Keep a scheduler-enabled OMP process running; overdue one-shot/interval tasks run on restart and cron catch-up is bounded. State defaults to `~/.pi/agent/state/scheduler/tasks.json`; recreate it from the master document on another machine rather than copying it. See the [scheduler contract](https://github.com/jl1990/pi-scheduler#readme).

#### Claude Code

Install or update Claude Code, then verify it; `/loop` is bundled and needs no plugin:

```sh
curl -fsSL https://claude.ai/install.sh | bash
claude --version
```

Inside the Claude Code session, use `/loop` for an ordinary interval:

```text
/loop 1h <one-line pointer>
```

For an exact minute, ask Claude to use `CronCreate` with recurring five-field cron `52 * * * *` and the one-line pointer. Ask Claude to list or cancel its session tasks. Prove the wake with `in 1 minute, confirm the scheduler for <sign-off>` and observe it. Claude Code fires tasks only while the session is running and idle, does not catch up missed fires, jitters recurring tasks, and expires recurring tasks after 30 days in the current contract. Resume restores eligible `CronCreate` tasks, but rerun a self-paced `/loop` after resume; never assume restoration means a missed run happened. See the current [scheduled-task contract](https://code.claude.com/docs/en/scheduled-tasks), including version-specific limits.

In a Claude Code **cloud** session, `/loop` and `CronCreate` die with the container. Use a server-side scheduled task bound to the session instead, which wakes it even after a reclaim, and keep it busy between wakes: [run in a Claude Code cloud session](run-in-claude-code-cloud.md#wake-and-stay-awake).

### Lane cadence

When Roles says `- **Programmatic dispatch:** on`, schedule the [orchestrator check-in](../../roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in) at the brief’s cadence (default 30 minutes, 15 minutes when explicitly authorized). A shared orchestrator uses one pointer to the briefs and keeps separate board cursors and STATUS posts per lane. The [programmatic dispatcher](../../../docs/task-dispatch.md) runs as a command on the brief’s own schedule. Leave chat deployment off.

In a lane run by a chat dispatcher, its orchestrator and dispatcher each check in **every 30 minutes at their own two minutes**, set in the release's lane slots, busy or not (owner, 7 Dec 2026).
- **Order:** the orchestrator's slot is 5 minutes before its dispatcher's, so its answers are on the board when the dispatcher acts.
- **No collisions:** no two roles share a minute, so their Chrome and GitHub use never coincide.
- **Scheduling:**
  - A Claude Code session can use `/loop` or `CronCreate` for sub-hour schedules; request `<a>,<b> * * * *` for its two minutes. Recurring tasks can be jittered, so verify actual fires before claiming collision-free slots; if the host cannot preserve them, use a verified alternative or name the manual receiver.
  - A Codex-app dispatcher sets its automation to its two minutes (`BYMINUTE=<a>,<b>`).
  - An Antigravity dispatcher sets one scheduled task with cron `<a>,<b> * * * *`.
  - Nothing checks in between its two minutes: a heartbeat every 10 minutes lands on other roles' minutes and shares their Chrome. A dispatcher uses the browser only within its own tick, in its own tabs (owner, 8 Dec 2026). The tick is the one the host fired for its slot, even when it starts late: Antigravity starts ticks up to about 10 minutes after their minute. A late tick still delivers and starts everything due, and then stops. It never waits for a later window.
- **Each STATUS** names its `slot: :MM/:MM`.
- **Wake:** a message sent to the session (`send_message`, the Lead or owner in chat) still wakes it at once.

### Hourly

[Coordinate on GitHub](#coordinate-on-github) first. Send each instruction and answer before summarizing the hour.

**Release Lead.** [Run a Lead check-in](../../roles/leader/run-a-lead-check-in.md) now. Trace missing progress, act, verify and report once. During a paused transfer follow [the transfer check](../../roles/leader/take-over-as-lead.md#during-the-transfer) instead. Use the shared board and validation steps below for the same check-in.

For a dispatcher lane, [supervise at every wake](../../roles/orchestrator/orchestrate-dispatcher-lane.md#supervise-the-lane). Run the hourly steps once when due, including just one lane STATUS. Use the same wake path even at a faster cadence.

Pull main, re-read your master document, [choose the evidence](#choose-the-evidence), verify each REQUEST, BLOCKED, TOOL-FAULT and QUESTION has an answer and check the effect of earlier actions. Post a [STATUS](../run-contract.md#coordination-boards-and-check-ins) on your own board: a shell-capable recorded manager filing on its plan board uses `submit status` with the complete board document (see [workflow commands](../../../docs/workflow-transitions.md)); a Lead, lane orchestrator or Qualifier posting to its own non-plan board follows the existing board procedure. ChatGPT workers post their milestone documents directly and set no check-in. Run `python3 scripts/astrid_dev.py check` and `python3 scripts/astrid_dev.py sync`; once daily read the master document as a newcomer, deleting completed material and shortening what has grown.

- Orchestrator with a [dispatcher](../../roles/orchestrator/orchestrate-dispatcher-lane.md) or [plan managers](../../roles/orchestrator/supervise-check-in.md)
- [Manager](../../roles/manager.md#the-answer), including its [ChatGPT loop](../../roles/manager/chatgpt-chats.md#every-hour)
- [Qualifier](release-qualification.md)

### Depths

| Depth | Default | Procedure |
| --- | --- | --- |
| Hourly | All roles, 60 min, faster only as the role's Check-ins set it ([lane cadence](#lane-cadence)) | Shared loop and role links above |
| Zoom-out | Lead, 6 h above the threshold | [Zoom-out](../../roles/leader/zoom-out.md); an orchestrator runs it over its own lane when its Zoom-out row has a cadence, not `off` |
| Deep | Lead, 24 h | [Adherence deep audit](../../roles/leader/adherence.md#steps), also on the occasions named there |

## Completion

The role has acted, verified the comments that others need, carried open requests forward, and recorded cursors and flags; its scheduler contains only the pointer and can be recreated from the master document.
