---
description: Steps for the Codex app toolkit rows: creating a thread, the hourly automation, opening and naming a ChatGPT chat in Chrome, and resuming one.
---

# run codex from the codex app

## When to use

When a Lead or manager session drives the Codex app and ChatGPT on the web, for the toolkit rows recorded on the Lead board.

## Outcome

A Codex thread, hourly automation or named ChatGPT chat created or resumed exactly as the recorded row says.

## Inputs

The manager brief text, the plan board URL, the task's route mode, the recorded conversation URL and any owner-authorized resume message.

## Procedure

Follow the steps below as recorded; a row not yet recorded is first tried once and then recorded on the Lead board.

## Completion

The session ID or chat name is recorded on the Lead board and the result is checked on screen.

**Environment:** the Codex app and ChatGPT on the web, driven from a Lead or manager session. The steps below are the ones recorded in the `TOOLKIT` comments on the Lead board ([banodoco/astrid-dev#2030](https://github.com/banodoco/astrid-dev/issues/2030)). For Codex Cloud chats, use [separate Codex Cloud sessions](../../roles/orchestrator/codex-cloud-sessions.md) instead.

The rows are the `TOOLKIT` comments on the Lead board. Each row is followed as recorded; a row not yet recorded is first tried once and then recorded on the Lead board.

## Create a thread

Create a session from the Codex app, at the owner's explicit request. Otherwise the owner pastes the `LAUNCH` line into a new thread.

1. Take the launch for the session from [start a session](start-session.md#procedure)'s launch table, with its board already open.
2. Call `create_thread` with `title`, `model` set to the session's route, bound to its Codex model in the [routing table](../run-contract.md#routing-and-bindings), `target={type:projectless}`, and the launch as the `prompt`.

Record the session ID the call returns on your own board.

## Hourly automation

Schedule the hourly check:

1. Call `automation_update` with `kind=heartbeat`, `mode=create`, `destination=thread`, a `name`, `rrule=FREQ=HOURLY;BYMINUTE=17;BYSECOND=0`, and `status=ACTIVE`.
2. Set the prompt. A Lead uses the Lead loop prompt, pointing to its board and the release page `releases/<N>.md`. A ChatGPT plan manager ([run a plan's ChatGPT chats](../../roles/manager/chatgpt-chats.md#start)) uses: "Check-in for `<name>`: follow the Every hour steps of agent/roles/manager/chatgpt-chats.md for Plan `<PP>` under `<brief path>`, reading board #`<n>` from your cursor."

`destination=thread` is required. The recorded example runs at :17 each hour. A brief that sets a 30-minute check-in uses `rrule=FREQ=HOURLY;BYMINUTE=17,47;BYSECOND=0`. Managers on one computer pick different minutes (15 apart is enough), so their wakes do not collide on shared Chrome.

## Open and name a ChatGPT chat

Open a new chat in Chrome and name it:

1. Open a new Chrome tab at `https://chatgpt.com/` and select **Chat**.
2. Open **Select ChatGPT model** and choose the task's route mode: N **High**, X **Extra High**, S **Pro** (only High is recorded: the power slider's arrow keys).
3. Paste the filled task start message and send it.
4. Open **Home** and find the new chat under **Recents**.
5. Choose **Chat actions > Rename**, enter the chat's name, and press Return.

## Resume a ChatGPT chat

1. Open the recorded `chatgpt.com` conversation URL in Chrome.
2. Paste the owner-authorized resume message into **Ask ChatGPT** and select **Send**.
3. Check that the conversation shows the message and **Thinking**.

## Share Chrome

Managers on one computer share one Chrome. They take it in short, exclusive bursts, leasing it on banodoco/astrid-dev#2795, the board the dependable lane's managers already use:
1. Before any Chrome use, read #2795. A `CHROME LEASE` with no release 15 minutes after it was posted has expired (Lead, 5 Dec 2026): post `Chrome lease <comment id> expired` and take your own lease; a holder still mid-burst re-leases after it. If a `CHROME LEASE` there is younger than that and has no later release, set a 5-minute wake-up (`send_later` or the equivalent) and try again then. Keep working on everything that needs no browser meanwhile; never post a HOLD or stop a card because the browser is leased (owner, 1 Dec 2026). A card holds only for a real reason: an unmerged dependency, a file another writer holds on the same branch, or an owner decision.
2. Otherwise post `CHROME LEASE <name>: <purpose>. Please leave shared Chrome untouched until release.`, do one short burst (open or resume the chat, send, release: minutes, not an hour; the chat keeps thinking after you release), then post `Chrome lease <comment id> released` on #2795 and name it in your next STATUS.
3. A draft already in the new-chat composer while you hold the lease is left over from an earlier burst, because a lease is exclusive: clear it, or open a fresh tab, and send your message.
4. A manager that is waiting for work needs no Chrome and takes no lease.

## Not yet recorded

- The exact text of a Lead's hourly automation prompt is not recorded; the comment names only what the prompt points to. The dispatcher's prompt is in step 2 of Hourly automation.
