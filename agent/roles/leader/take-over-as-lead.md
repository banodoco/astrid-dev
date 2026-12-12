---
description: Take over as a release's Lead from a link and nothing else, and leave the role so the next Lead can do the same.
---

# Take over as Lead

## When to use

When the owner asks a new session to take over as a release's Lead, and before an outgoing Lead stops.

## Outcome

One Lead, running the release's check-ins from its master document, with nothing it needs held in a previous session's memory.

## Inputs

The release page `releases/<N>.md`, the Lead board, the lane boards, and the open pull requests.

## Procedure

Everything a Lead needs lives in the release page and on the boards: if it isn't there, it isn't in force. Read in this order, then act.

1. **Read the release page** as a newcomer: Rulings (what you may do alone), Waiting on the owner, Lanes, Check-ins.
2. **Read the Lead board** from the last Lead STATUS, ZOOM or HANDOVER, and each lane board's latest STATUS.
3. **Verify the transfer** under [Hand over a release](../../shared/workstreams/hand-over-a-release.md). Confirm the owner's decision, the previous Lead's stop and your registration in the Lanes table before acting.
4. **Schedule your check-ins** from the Check-ins table, [one pointer per depth](../../shared/workstreams/check-in.md#schedule-and-resume). Follow [session startup](../../shared/workstreams/start-session.md#procedure) before your first STATUS. On the Lead board acknowledge the handoff, name your session, list the configured schedules and distinguish any unverified wake. Confirm actual fires before relying on them. On [Claude Code](../../shared/workstreams/check-in.md#claude-code) check which tasks resume and when they expire.
5. **Pick up open pull requests** you or the previous Lead opened: merge each once its checks pass.
6. **Run a check-in** now.

## Completion

Your session is on the Lanes table's Lead row, your check-ins are scheduled and the previous ones stopped, and your first STATUS is on the Lead board.

## Leaving the role

Keep the release page current as you go; at handover there is then nothing to write but a [HANDOVER](../../shared/workstreams/hand-over.md) post naming your open pull requests and anything waiting on a reply.
