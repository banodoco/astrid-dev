---
description: Steps for the Codex app toolkit rows: creating a thread, the hourly automation, opening and naming a ChatGPT chat in Chrome, and resuming one.
---

# run codex from the codex app

## When to use

When a Lead, orchestrator or manager session drives the Codex app and ChatGPT on the web, for the toolkit rows recorded on the Lead board.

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
2. For an orchestrator use the [one-line pointer](check-in.md#schedule-and-resume) naming the brief’s Check-ins section, with the stop condition there. A Lead uses the Lead loop prompt, pointing to its board and the release page `releases/<N>.md`. A ChatGPT plan manager ([run a plan's ChatGPT chats](../../roles/manager/chatgpt-chats.md#start)) uses: "Check-in for `<name>`: follow the Every hour steps of agent/roles/manager/chatgpt-chats.md for Plan `<PP>` under `<brief path>`, reading board #`<n>` from your cursor."

`destination=thread` is required. The recorded example runs at :17 each hour. A brief that sets a 30-minute check-in uses `rrule=FREQ=HOURLY;BYMINUTE=17,47;BYSECOND=0`. Managers on one computer pick different minutes (15 apart is enough) to spread their load.

## Open and name a ChatGPT chat

Open a new chat in Chrome and name it, through the [OMP browser relay](chatgpt-browser-relay.md), in your own thread's tabs ([Share Chrome](#share-chrome)):

1. Open a new background tab at `https://chatgpt.com/` and select **Chat**.
2. Open **Select ChatGPT model** and choose the task's route mode: N **High**, X **Extra High**, S **Pro** (only High is recorded: the power slider's arrow keys).
3. Paste the filled task start message and send it.
4. Open **Home** and find the new chat under **Recents**.
5. Choose **Chat actions > Rename**, enter the chat's name, and press Return.

## Resume a ChatGPT chat

1. Open the recorded `chatgpt.com` conversation URL in a new tab of your own, through the [OMP browser relay](chatgpt-browser-relay.md).
2. Paste the owner-authorized resume message into **Ask ChatGPT** and select **Send**.
3. Check that the conversation shows the message and **Thinking**.

## Share Chrome

Managers on one computer share one Chrome without a lease (Lead, 5 Dec 2026, after the [concurrency test](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7441856862): two threads sent one second apart, each in its own tab group, and each chat got exactly its own message).
1. Drive Chrome only through the [OMP browser relay](chatgpt-browser-relay.md), never Computer Use (screen and mouse control), which is one at a time.
2. Work only in tabs your own thread opened: open a new tab for each chat you start or resume, and never type into a tab another thread opened.
3. Text already in a message box you did not type belongs to someone else: open a fresh tab and send there.
4. If two messages ever land in one chat, or a tab is taken over, post it on #2795 with both chat URLs; the Lead restores the lease rule.

## Not yet recorded

- The exact text of a Lead's hourly automation prompt is not recorded; the comment names only what the prompt points to. The dispatcher's prompt is in step 2 of Hourly automation.
