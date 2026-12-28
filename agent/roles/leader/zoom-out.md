---
description: Every six hours on a complex release, count the cards that finished, trace the rest through the logs to what blocked them, have a fresh session name the structural causes, and route one change per cause.
---

# zoom-out: the release seen from above

## When to use

**Which release?** Verify the current assignment and that release's Check-ins table first. If neither a release nor an assignment is identified, explain the general steps and ask for the release number. Do not select a release by cadence or reuse another release’s reviewers, board or times.

Every 6 hours while the release is above the **threshold**:
- two or more lanes;
- four or more active plans;
- or more than a day to the freeze.

The owner confirmed this threshold on 5 Dec 2026.

Below the threshold, the [hourly check-in](../../shared/workstreams/check-in.md#hourly) is enough.

Run it at once, whatever the cadence, in these cases:
- a lane has launched;
- the freeze is 24 hours away;
- the owner has stepped in;
- any unit has not moved for 6 hours;
- an active plan has ticked no row and closed no card on its board in 24 hours (`no-output` in the health command);
- three or more sessions were silent at the same moment (`silence`, its "at once" line).

The cadence and its end condition sit in the release page's Check-ins table. Scheduling follows [check-in](../../shared/workstreams/check-in.md#schedule-and-resume). The zoom-out has its own scheduled pointer. A clause about it inside the hourly prompt is not a schedule: in Release 17 that ran 2 of about 10 zoom-outs, and the core lane's day without output went unseen (5 Dec 2026).

## Outcome

One `ZOOM` post on the Lead board that opens with the count of cards done, names the structural causes behind the cards that were not, and routes at most one change per cause the same cycle. Each earlier change is marked as having worked or not, by whether its cards moved.

## Inputs

- `python3 scripts/boards.py health <N> --hours 6`, on a freshly pulled `main`. Its `output` signal lists the cards ticked done in the window per active plan and the total, counting a card the plan's board closed in that window whether or not its tick has reached `main`; `no-output` and `silence` give each plan's 24-hour stall and every silence gap.
- `python3 scripts/astrid_dev.py release status <N> --cards` (a Draft page holds no plan status snapshot).
- The release page.
- Each lane board since the last zoom-out.
- CI runs, their real durations and their logs.
- The transcripts of the sessions that worked the release's cards, where they can be reached.
- The Lead's own decisions and the owner's messages over the window.
- The previous `ZOOM` post.

## Procedure

Count the cards that finished, trace the ones that did not through the logs to what blocked them and what would unblock them, have a fresh reviewer name the structural causes behind those blocks, route one change per cause, and post.

## Completion

The `ZOOM` post is on the Lead board, each card's unblock action and each cause's change has gone out, and the previous zoom-out's changes have each been marked worked or not.

The governing idea: **the Lead cannot see the causes it is part of.** It answers requests one at a time, so a shared cause behind five stalls looks like five separate problems, and the Lead's own delays never show up as stalls. The zoom-out separates the looker from the doer. A session that ran none of the release reads computed facts, not the Lead's account of them. Grounding every cause in named cards keeps the zoom-out from turning into commentary.

## Steps

Apply [the independent checks](../../shared/workstreams/check-in.md#verify-the-level-below) in order. When the release assigns a Deep Dive, use its log in place of the ordinary ZOOM post below.

About 20 minutes. Keep it grounded: every claim names a card, and every card names its evidence.

1. **Count what finished.** Run `python3 scripts/boards.py health <N> --hours 6 --only output` on freshly pulled main: the cards ticked done in the window, per active plan, and the total. Add tasks merged and anything landed on each repository's `release/<N>/main`. This number leads the `ZOOM` post; activity (posts, proofs, reruns) is not output. On 5 Dec 2026 the core lane posted about 320 times in a day and ticked no card.
2. **Trace the cards that did not finish through the logs.** For every active plan, the cards that were claimed, in review or next in line during the window and did not finish. Follow each card's trail through the logs: its board posts, its PR's timeline, its CI runs and their logs, and the transcripts of the sessions that worked it, where they can be reached (cloud sessions through their events; local threads through the host that runs them). Note where the hours went: working, waiting, rerunning, retrying, or silent. One row each:

   | Card | Blocked by (post, run or PR id) | What would unblock it | Who can do that |
   | --- | --- | --- | --- |

   "Blocked by" is what the logs show, not what the board's last line claims: a stale note is itself a finding. Also note what the logs show that no card does: sessions busy on work no card names, the same failure across plans, a host or scheduler going quiet. Do the unblock actions that are yours now, and route the others in step 6.
3. **Find the structural causes.** Hand the count, the table and the log trails to a fresh reviewer: one high-judgment subagent of this session that wrote none of the release ([routes](../../shared/run-contract.md#routing-and-bindings)). It reads only, posts nothing, messages no one, and may re-derive any fact from git, the boards, CI and the session logs: take the holistic view, with the cards as the anchor, not the limit. In at most 400 words, with ids, it groups the blocks by the one cause above them ([one cause above it](adherence.md#steps)) and names, for each cause, the cards it explains and one change that removes it. Causes to look for:
   - **Venue or host:** one machine, runner, scheduler or lease that several cards wait on; sessions silent at the same moment share one.
   - **Dependency:** a pin, branch or plan that several cards wait on, and its fallback.
   - **Gates:** a requirement added above a card's own row: a review outside the plan's review rows, broad proof (another OS, a full suite, a joined or cross-repository run) on a single task, or a proof-only wrapper. Also guidance documents that disagree, where sessions pick the stricter reading. Name who added it, the Lead included. Breadth belongs to the Qualifier ([who proves what](../../shared/pipeline.md#who-proves-what)).
   - **Decisions:** requests waiting on the Lead or the owner, and owner decisions pending without a default ([flags](../../shared/workstreams/flags.md)).
   - **Loops:** the same failure, review round, rerun or retry repeating with a gap that is not shrinking.
   - **Tools:** a claim, close or check refused for a tool reason; fix the tool, not the records.

   Then, briefly: does the freeze date still hold given the count, and which cut-line decision falls due next? Where the release page no longer matches reality, and, while a Qualifier runs, whether its cost is still worth it (owner, 5 Dec 2026)?
4. **Check the last zoom-out.** For each change the previous `ZOOM` routed, did its cards move? A change whose cards did not move is this cycle's first cause. Look for a different cause; do not repeat the change.
5. **Rank.** Keep the causes the evidence supports, ranked by cards blocked times how long. Keep at most three.
6. **Route, this cycle:** each card's unblock action to the one who can do it, and one change per cause:
   - a ruling on the lane's board (at most one `DECISION` per lane board);
   - a correction to one session;
   - a rule or tool fix through [improve](../../shared/workstreams/improve.md);
   - or a `meta` issue.

   Tell the owner only about a cause that threatens the date or needs the owner's authority.
7. **Post `ZOOM`** on the Lead board in at most 10 lines:
   - the count: cards done in the window, out of how many active plans moved;
   - the top causes, each with the cards it blocked and its change;
   - the previous changes, each marked worked or not by whether their cards moved;
   - the next decision that falls due, and when.

## Limits

- It changes no plan code, and it does not redo a lane's work. It routes changes to whoever owns them.
- The reviewer reads only. Judging and routing are the Lead's.
- A finding about the owner's own decisions goes to the owner as a question.
- It does not replace the [deep audit](adherence.md), which judges each session against its own role.
