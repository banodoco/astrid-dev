---
description: Every six hours on a release above the complexity threshold, have a fresh session read the whole release's facts and name the patterns the Lead misses from inside it, then route one change per pattern and check that the last ones worked.
---

# zoom-out: the release seen from above

## When to use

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
- any unit has not moved for 6 hours.

The cadence and its end condition sit in the release page's Check-ins table. Scheduling follows [check-in](../../shared/workstreams/check-in.md#schedule-and-resume).

## Outcome

One `ZOOM` post on the Lead board, and at most one change per pattern, routed the same cycle. Each earlier change is marked as having worked or not.

## Inputs

- `python3 scripts/boards.py health <N> --hours 6`.
- `python3 scripts/astrid_dev.py release status <N> --check`.
- The release page.
- Each lane board since the last zoom-out.
- CI runs and their real durations.
- The Lead's own decisions and the owner's messages over the window.
- The previous `ZOOM` post.

## Procedure

Gather the facts, hand them to a fresh reviewer with the questions below, judge what comes back, route one change per pattern, and post.

## Completion

The `ZOOM` post is on the Lead board, each pattern's change has gone out, and the previous zoom-out's changes have each been marked worked or not.

The governing idea: **the Lead cannot see the patterns it is part of.** It answers requests one at a time, so a shared cause behind five stalls looks like five separate problems, and the Lead's own delays never show up as stalls. The zoom-out separates the looker from the doer. A session that ran none of the release reads computed facts, not the Lead's account of them.

## Steps

About 20 minutes.

1. **Gather facts, not a narrative.** Run the two commands under Inputs, and list for every active plan its last movement and what it waits on. Add the Lead's decisions and deferrals from the window. Quote ids and times; leave out reasons and opinions.
2. **Hand the facts to a fresh reviewer.** Use one high-judgment subagent of this session that wrote none of the release ([routes](../../shared/run-contract.md#routing-and-bindings)). It reads only, posts nothing and messages no one. Ask it each lens below, in at most 400 words, with ids for every claim:
   - **Flow:** what has not moved in 6 hours, grouped by what it waits on. A shared venue, dependency, rule or host is the cause above the stalls ([one cause above it](adherence.md#steps)).
   - **Convergence:** each repeating loop, such as the same failure, review rounds, reruns or chat retries, and whether its gap is shrinking or circling.
   - **Date:** with the remaining work and real CI durations, does the freeze still hold? Which cut-line decision falls due next, and by when must it be made?
   - **The Lead as bottleneck:** requests waiting on the Lead, decisions it deferred, and owner decisions pending without a default ([flags](../../shared/workstreams/flags.md)).
   - **Coupling:** pins, branches, machines or reviewers that more than one plan depends on.
   - **Noise:** posts per merged unit, and flags that could have been decided a level lower.
   - **Drift:** where the release page no longer matches reality. For example, a ruling recorded only on a board, a missing Check-ins table, or a scheduled prompt that holds content instead of a [pointer](../../shared/workstreams/check-in.md#schedule-and-resume).
   - **Qualifier**, at every zoom-out while one is running (owner, 5 Dec 2026): rabbit holes, and whether its cost is still worth the value against the date.
3. **Check the last zoom-out.** For each change the previous `ZOOM` routed, did the signal it targeted move? A change that did not work is this cycle's first pattern. Look for a different cause; do not repeat the change.
4. **Judge and rank.** Keep the reviewer's patterns that the facts support, and rank them by harm to the release times likelihood. Keep at most three.
5. **Route one change per pattern, this cycle:**
   - a ruling on the lane's board (at most one `DECISION` per lane board);
   - a correction to one session;
   - a rule fix through [improve](../../shared/workstreams/improve.md);
   - or a `meta` issue.

   Tell the owner only about a pattern that threatens the date or needs the owner's authority.
6. **Post `ZOOM`** on the Lead board in at most 10 lines:
   - the governing thought;
   - the top patterns, each with its evidence ids and its change;
   - the previous changes, each marked worked or not;
   - the next decision that falls due, and when.

## Limits

- It changes no plan code, and it does not redo a lane's work. It routes changes to whoever owns them.
- The reviewer reads only. Judging and routing are the Lead's.
- A finding about the owner's own decisions goes to the owner as a question.
- It does not replace the [deep audit](adherence.md), which judges each session against its own role.
