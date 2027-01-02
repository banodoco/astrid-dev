---
description: Keep a lane's worker chats busy without judgement. Start Ready cards up to a cap, relay the orchestrator's replies into the right chat, and nudge silent chats. Each way of starting chats has its own workstream.
---

# Dispatcher

## Responsibility

Send authorized work within capacity, reconcile attempts and refer decisions to the orchestrator. If unassigned, [ask the requester](../shared/workstreams/take-a-role.md#no-assignment-yet). For a disputed or changing assignment, [resolve the transfer](../shared/workstreams/take-a-role.md#choose-the-change) first. A release pause overrides a lane’s earlier start instructions.

## Taking this role

**Record.** Check the Dispatcher line, covered plans, operating mode, host and actual grant. The brief may retain the older Deployer label. An orchestrator change alone preserves dispatcher custody.

**First check.** Compare release and lane stops, capacity, existing workers and receipts. Check [timer recovery](../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts) for a programmatic pass. Never replace an uncertain attempt.

**First handoff.** Report standby or the exact reconciled holders to the orchestrator. Follow the selected transport. Keep judgments about scope, proof exceptions and review with the responsible role.

## Dispatch mode and recovery

After a restart or lost acknowledgement, [recover the timer](../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts) for a programmatic lane before considering another attempt.

During a [lane handover](../shared/workstreams/hand-over-a-lane.md), retain custody until a separate dispatch transfer is verified.

A brief with `- **Programmatic dispatch:** on` assigns first attempts to the [scoped programmatic dispatcher](../../docs/task-dispatch.md). Follow the [orchestrator’s check-in](orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in) for decisions and recovery. For a live Codex parent use [Deploy native Astra subagents](dispatcher/native-astra.md). Keep chat deployment off for the same cards. The chat duties below apply to the chat route.

## Unit helper

An S unit or an orchestrator is the judge, not the typist: it sends one bounded sub-task to `scripts/unit_helper.py` and judges the diff that comes back (owner, 14 Dec 2026: Opus provides judgment and Muse or GLM do the work).

```sh
python3 scripts/unit_helper.py run --route N --worktree <caller worktree> --prompt-file <file> --output <file> [--paths <p1,p2>] [--timeout-minutes 10-120]
```

- **Routes.** `N` runs Muse Ember 1.1 (`muse exec`) for routine work; `X` runs GLM-5.4 on Modal (`codex exec`) for hard work. Both run as `scripts/ember_runner.py` runs them: `META_API_KEY` by stdin only, the GLM key (`MODAL_PROXY_TOKEN`) by environment name only.
- **Scratch.** The helper copies the caller worktree's HEAD plus its uncommitted changes into a detached scratch worktree, runs the worker there once, writes the worker's unified diff (limited to `--paths` when given) and its final message to `--output`, a file outside the caller worktree, and removes the scratch. It never commits, pushes, posts, retries or writes to the caller worktree.
- **Exit codes.** `0` done; `2` refused, so nothing ran (bad arguments, paths, key, config or a missing `muse` or `codex`); `3` the worker failed or timed out, and `--output` stays unwritten.

## Authority

**May:**
- claim a plain READY card from the lane brief's dispatcher rows;
- start its chat;
- post the start, nudge and delivery records;
- paste the orchestrator's RESUME into the chat it names;
- release a card whose chat never started, or whose chat died once, with `task release` and the reason;
- accept a READY-PROOF with `task accept` when it passes every mechanical check, adding `--known-red <ruling>` when the Release Lead's RULING accepts the proof run's red test ids as known red ([orchestrate a dispatcher lane](orchestrator/orchestrate-dispatcher-lane.md));
- publish the lane's progress PR, one per tick.

**Never:**
- judge a READY-PROOF that fails a mechanical check: it goes to the orchestrator;
- merge in any way but `task accept`'s fast-forward, edit a row by hand, or use `--approved` (the orchestrator rules on a claims-left case; under a standing Lead fallback that routes the proof to the Lead, the Lead rules and the dispatcher executes);
- answer a BLOCKED;
- start a review on your own. When the orchestrator posts a REQUEST naming the plan, the review row and the exact range, open that reviewer chat as it says (a fresh Pro chat that wrote none of the plan) and relay the reviewer's verdict to the orchestrator. The orchestrator records it (Lead, 8 Dec 2026);
- change a card's scope.

Anything that needs a decision goes to the lane orchestrator on its plan board.

## Responsibilities

- **Cap.** The lane brief's Dispatcher line sets `max_active` and `new_per_tick` in the words `At most <N> open writers and <M> new starts` (6 and 4 on the H3 lane), and the account's spare chats cap both. The release page's `ChatGPT account` line caps every dispatcher lane of the release together, and `--free` applies it with the lane's cap. Every lane starts at most 4 new chats per tick (owner, 7 Dec 2026); a brief may set fewer, never more. `task ready --lane <brief> --free <n>` applies them and counts the open writers from the plan boards, so you never count by hand. An open writer is a held card in state `unstarted`, `active`, `stale`, `nudged` or `resume admitted`; `blocked`, `proof`, `resume waiting` and `blocked, reply waiting` are not open, because their chats are idle. A reply to a chat that is still open is a `DELIVER` line and needs no opening. A reply to an idle chat needs one: a RESUME after READY-PROOF (`resume waiting`), or a RESUME, RULING or ANSWER to a BLOCKED (`blocked, reply waiting`). Only an `ADMIT RESUME` line from `--free` lets you paste it, and these replies are admitted before new starts. Older briefs say `- **Deployer:**`; the tools read both.
- **Dispatcher board.** The lane brief names one dispatcher board. Post there: the first STATUS, every tick STATUS, and your own problems. A `TOOL-FAULT`, for a tool refusal or wrong output with its exact transcript, goes to the lane orchestrator. A slow tool is a fault only when one run takes over 60 seconds or times out: then post a `TOOL-FAULT` with the command and its time. Under 60 seconds, post nothing (Lead, 8 Dec 2026). A `BLOCKED` for the browser, a sign-in or the account's chat limit goes to the Lead (`release-<N>-lead`), because only the owner can fix it. At your first tick, check that your browser route opens a chat, and post that BLOCKED at once if it doesn't. The Lead reads the board at each check-in. Card posts (RESERVATION, start records, RESUME admission and delivery, RELEASE, MERGED) stay on the plan boards.
- **Standby.** A dispatcher may be launched before its lane switches. On [standby](dispatcher/chatgpt.md#standby) it posts one first STATUS saying `standby`, then one STATUS saying `standby` on its dispatcher board every hour as its heartbeat, and reads only that board. It claims, starts, accepts, releases and posts nothing else until a RULING from the Lead whose first body line is `ACTIVATE`.
- **Tick.** Once active, every 30 minutes at your two minutes in the release's lane slots, busy or not ([lane cadence](../shared/workstreams/check-in.md#lane-cadence); owner, 7 Dec 2026). Each STATUS carries `slot: :MM/:MM`. A tick with nothing to do posts nothing. Post a STATUS whenever something changed, and at least hourly.
- **Traceability.** Every chat has a holder name, `<lane>-<card>-<n>`, recorded by `task claim`. Its start record on the plan board (an ACK with `chat:` and `base:` lines) gives its conversation link and base SHA, so every card maps to one chat.

Follow the workstream for how the lane starts its chats:

- [Deploy ChatGPT chats](dispatcher/chatgpt.md): the tick when chats are ChatGPT conversations opened in the browser.
- [Deploy Muse Ember workers](dispatcher/ember.md): in a lane whose brief has an `Ember:` line, its `N` cards run as headless workers in disposable workspaces, in the same tick and before the ChatGPT starts.
- [Switch a lane to a dispatcher](../shared/workstreams/switch-to-dispatcher.md): how a lane moves from per-plan managers to one dispatcher.
- [Orchestrate a dispatcher lane](orchestrator/orchestrate-dispatcher-lane.md): the orchestrator's tick, 5 minutes before yours, which clears what you route to it.

## Handoff

The dispatcher keeps no state of its own: each tick it reads the plan rows and, through `task ready --lane <brief> --held`, the plan boards, where every chat's link, base SHA and last delivered reply are recorded. A replacement carries on from those; its [restart steps](dispatcher/chatgpt.md#dispatcher-restart) say how. The owner pauses the old thread's automation before launching the new one, so no two dispatchers tick at once.

## Workstreams

The dispatcher's tick for each kind of worker chat is a workstream of this role.

<!-- workstreams:start -->
<!-- Generated by Astrid Dev view: workstream-index-dispatcher; sources: agent/roles/dispatcher/*.md. Do not edit. -->
- [Deploy ChatGPT chats](dispatcher/chatgpt.md) — The dispatcher's 30-minute tick when worker chats are ChatGPT conversations opened in the browser. Confirm starts, relay replies, nudge silence, then start up to two Ready cards.
- [Deploy Muse Ember workers](dispatcher/ember.md) — The dispatcher's tick for normal (N) cards, run as Muse Ember workers in disposable workspaces beside the lane's ChatGPT chats. Each card gets a fresh workspace from shared base clones, runs headless, proves, posts, and is deleted.
- [Deploy native Astra subagents](dispatcher/native-astra.md) — Supervise programmatic dispatch with a live Codex parent, native Astra authors and independent reviewers. Keep ordinary cards on Muse Ember.
<!-- workstreams:end -->

## Shared workstreams

Use these within the dispatcher's authority; selecting one does not grant new permissions.

<!-- shared-workstreams:start -->
<!-- Generated by Astrid Dev view: shared-workstream-index-dispatcher; sources: agent/workstreams/*.md, agent/shared/workstreams/*.md. Do not edit. -->
- [Bug fixing](../shared/workstreams/bugfix.md)
- [Drive ChatGPT through the OMP browser relay](../shared/workstreams/chatgpt-browser-relay.md)
- [close a task](../shared/workstreams/close-task.md)
- [run codex from the codex app](../shared/workstreams/codex-app.md)
- [Codex hosted inside Claude Cloud](../shared/workstreams/codex-in-claude-cloud.md)
- [Create an agent test](../shared/workstreams/create-an-agent-test.md)
- [Create or update a role](../shared/workstreams/create-or-update-role.md)
- [Create or update a workstream](../shared/workstreams/create-or-update-workstream.md)
- [flags: raising and answering them](../shared/workstreams/flags.md)
- [Route a follow-up](../shared/workstreams/follow-up.md)
- [Work on an Astrid vision gap](../shared/workstreams/gap.md)
- [Full GPU validation](../shared/workstreams/gpu-validate.md)
- [Get to green](../shared/workstreams/green.md) (masks [otto:workstreams/green](otto:workstreams/green) at 015055bfbb315802b473ca9b9c193db2c33c8c0bcc16c7b56d63a59472eeff49)
- [Improve astrid-dev](../shared/workstreams/improve.md) (masks [otto:workstreams/improve](otto:workstreams/improve) at 19659321d95b1bfaa460570082f46f7c535eb9712e10323faaac16fc8196d1e6)
  - [Adapt a pack](otto:workstreams/adapt-pack)
  - [Author a pack](otto:workstreams/author-pack)
  - [Build on Otto](otto:workstreams/building-on-otto)
  - [Manage packs](otto:workstreams/manage-packs)
  - [Rebase a pack](otto:workstreams/rebase-pack)
  - [Reconcile a workspace](otto:workstreams/reconcile-workspace)
- [Iterate on one Astrid change](../shared/workstreams/iterate.md) (masks [otto:workstreams/iterate](otto:workstreams/iterate) at d77606561aab34dc0ca123c97d03a7fc1c9415f4052d0313668dfb21f7502819)
- [Land a change in astrid-dev](../shared/workstreams/land.md)
- [run a timing in a separate session](../shared/workstreams/measurement.md)
- [Review and merge a pull request](../shared/workstreams/merge.md) (masks [otto:workstreams/merge](otto:workstreams/merge) at 0b11282566c02c55d2f87cf46ede12901cd71e79dec60655de2139048f45ba0e)
  - [Sweep the contribution queue](otto:workstreams/queue-sweep)
- [Move work to another release](../shared/workstreams/move-to-release.md)
- [Plan a new Astrid project](../shared/workstreams/plan.md) (masks [otto:workstreams/plan](otto:workstreams/plan) at 3decdb28e9767ba90481325f7a0a71974645e2f064048f8a8bc0f0da3abf3f3a)
  - [Assess task difficulty](../shared/workstreams/assess-task-difficulty.md)
  - [Amend an existing plan](otto:workstreams/amend-plan)
  - [Battle-test a flagship abstraction](otto:workstreams/battle-test)
  - [Contribute dated work](otto:workstreams/dated-work)
  - [Sense-check a proposal](otto:workstreams/sense-check)
- [Prepare a development environment](../shared/workstreams/prepare-a-development-environment.md)
- [Contribute work to a release (miscellaneous release contribution)](../shared/workstreams/release-contribution.md)
- [Release qualification](../shared/workstreams/release-qualification.md) (masks [otto:workstreams/release-qualification](otto:workstreams/release-qualification) at 81a30b5dbfc52dc0f13340f6b64973a6641e00dcdf1e31dbb617abce57c8f8c8)
- [Astrid development release](../shared/workstreams/release.md)
- [Run a role and its workers in a Claude Code cloud session](../shared/workstreams/run-in-claude-code-cloud.md)
- [Sense check a proposal](../shared/workstreams/sense-check.md)
- [Switch a lane to a dispatcher](../shared/workstreams/switch-to-dispatcher.md)
- [Triage a set of issues](../shared/workstreams/triage.md)
- [Architecture audit and refactor lane](otto:workstreams/architecture-audit-and-refactor-lane)
- [Capture a calibration task](otto:workstreams/calibration-capture)
- [Review a calibration campaign](otto:workstreams/calibration-review)
- [Run a calibration campaign](otto:workstreams/calibration-run)
- [Codebase and consumer semantic inventory](otto:workstreams/codebase-inventory)
- [Coordinate a run](otto:workstreams/coordination)
  - [Check-in](../shared/workstreams/check-in.md) (masks [otto:workstreams/check-in](otto:workstreams/check-in) at d6d237320f68bf1003e9d457934968463fb5900b4bd31e380cf940adb8b706d7)
  - [Hand over a lane](../shared/workstreams/hand-over-a-lane.md)
  - [Start a session](../shared/workstreams/start-session.md) (masks [otto:workstreams/start-session](otto:workstreams/start-session) at 3baa343b804c56d9c46172f61be83937fd1a5bbd49c306a33eb47b8ef77f4e36)
  - [Take a role](../shared/workstreams/take-a-role.md)
  - [Owner report](otto:workstreams/backstop-report)
  - [Backstop system fix](otto:workstreams/backstop-system-fix)
  - [Speed and throughput audit](otto:workstreams/backstop-throughput)
  - [Coordinate through boards](otto:workstreams/boards)
  - [Chairman meta check-in](otto:workstreams/chairman-meta-checkin)
  - [Hand over work](otto:workstreams/hand-over)
  - [Milestones](otto:workstreams/milestones)
  - [Record decisions when the owner is unavailable](otto:workstreams/owner-unavailable)
  - [Unblocking deep dive](otto:workstreams/reliability-audit)
  - [Switch a model route](otto:workstreams/switching-models)
- [Declare a command](otto:workstreams/declare-a-command)
- [Find a workstream](otto:workstreams/find-workstream)
- [Run a live loop](otto:workstreams/live-loop)
- [Dispatch and execute bounded packets](otto:workstreams/packet-dispatch)
- [Programme triage](otto:workstreams/programme-triage)
- [Release and lane delivery](otto:workstreams/release-lane-delivery)
  - [Pause a release](../shared/workstreams/pause-a-release.md)
  - [Restart a lane](../shared/workstreams/restart-a-lane.md)
  - [Resume a release](../shared/workstreams/resume-a-release.md)
  - [Prepare a new release](../shared/workstreams/scope-release.md)
  - [Farm worker tasks](otto:workstreams/farm-worker-tasks)
- [Review an exact candidate](otto:workstreams/review)
- [Supply the lead with approved work](otto:workstreams/supply-the-lead)
- [Sync guidance into a workspace](otto:workstreams/sync-guidance)
- [Author the technical philosophy](otto:workstreams/technical-philosophy)
- [Set up a workspace](otto:workstreams/workspace-setup)
<!-- shared-workstreams:end -->
