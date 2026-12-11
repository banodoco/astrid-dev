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
3. **Take the role.** Post a STATUS on the Lead board naming your session, and record it in the Lanes table's Lead row in your first PR.
4. **Schedule your check-ins** from the Check-ins table, one pointer each ([check-in](../../shared/workstreams/check-in.md#schedule-and-resume)), and stop the previous session's ([your host's notes](../../shared/workstreams/run-in-claude-code-cloud.md)).
5. **Pick up open pull requests** you or the previous Lead opened: merge each once its checks pass.
6. **Run a check-in** now.

## Completion

Your session is on the Lanes table's Lead row, your check-ins are scheduled and the previous ones stopped, and your first STATUS is on the Lead board.

## Leaving the role

Keep the release page current as you go; at handover there is then nothing to write but a [HANDOVER](../../shared/workstreams/hand-over.md) post naming your open pull requests and anything waiting on a reply.
