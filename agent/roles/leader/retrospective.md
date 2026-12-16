---
description: After a release is published, find where its process lost time or safety, file each systemic friction where it gets fixed, and hand every unshipped item to a live owner in the next release.
---

# retrospective: after a release is published

## When to use

Once the release is served and recorded ([publish](../../shared/workstreams/release.md#promote-or-publish), steps 4 to 6), before the Lead's session retires. Also when the owner asks for one on a release that stalled or was abandoned. One per release.

## Outcome

One page, `releases/<N>/retrospective.md`. Every systemic finding has an issue, every unshipped item has a live owner in the next release, and every issue the previous retrospective filed has an outcome.

## Inputs

- The Lead's session transcript. In Claude Code this is the session's `.jsonl` under `~/.claude/projects/`. Read other sessions' transcripts through the host's event listing where it allows that.
- The release's boards (Lead, lanes, Qualifier) over the release window.
- `releases/<N>.md` with its rulings, and `releases/<N>/decisions.md` where it exists.
- The pull requests, CI runs and holds.
- The owner's messages.
- The previous release's retrospective.

## Procedure

Rebuild the timeline, mine the logs for friction with cheap helpers, sort and route each finding, audit the handover, close the loop on the last retrospective, file, report.

## Completion

The page is merged and linked from the Lead board. Every systemic group has an issue, or a comment on an existing one. The next release's Lead has the handover table on its board and has confirmed each owner. The owner has the questions only they can answer.

The governing idea: **the release was a test of the process.** Each of these shows a gap in the process:
- the owner had to step in;
- a session waited on another;
- a check refused late;
- an agent worked around a rule or a tool.

The retrospective sorts what the agent rightly absorbed from what the next release will hit again. It then puts each recurring gap where it gets fixed.

## Steps

The helpers are cheap (`N`) and read-only. Each one quotes times, comment ids and SHAs for every claim. The sorting and routing are the Lead's, or one high-judgment session's ([routes](../../shared/run-contract.md#routing-and-bindings)). Steps 1, 2, 4 and 5 run side by side.

1. **Rebuild the timeline.** Give each milestone its planned and actual time:
   - open and branch cut;
   - each plan landed;
   - freeze and qualification verdict;
   - the go, and the Final merge;
   - each push, the deploy, served verified, announced.

   Mark the longest waits, and name who or what was waited on. Waiting between sessions is what makes a release slow ([Lead responsibility 7](../leader.md#always-lead-responsibilities)), so the waits are the first findings.
2. **Mine the logs.** Split the transcript and the boards into windows small enough for one helper each, about a day. Each helper returns a table: time, kind, what happened, ids, the cost in time or risk, and how it ended. These are the kinds to look for:
   - **Owner step-in:** a correction, an override, a late or out-of-order approval, or a question a recorded default could have answered.
   - **Refusal:** a check, gate, permission or tool said no. Record what happened next.
   - **Repeat:** the same step done twice, such as a rerun, a review round past the first or a resent message.
   - **Workaround:** a generated record edited by hand, a manual step where a command refused, or a rule bent to keep moving.
   - **Silence:** a request unanswered past its limit, a session that stopped reporting, or a check-in that kept firing with nothing to do.
   - **Surprise:** something no document predicted, such as a deploy that did not fire or a board at its comment cap.
3. **Sort.** Group the findings by cause before routing any ([synthesize](../../shared/workstreams/improve.md#synthesize-dont-react)), then give each group one route:
   - **Absorbed:** a one-off that the session caught and fixed in the moment, under clear guidance. Record it in one line. If an earlier retrospective or a `meta` issue records the same thing, it is not a one-off.
   - **Already fixed:** a fix landed during the release. Link it, and check that work after the fix did not hit the problem again.
   - **Rule:** Dev guidance is missing, unclear, or has two homes. The home comes from [improve's table](../../shared/workstreams/improve.md#where-things-go).
   - **Check or tool:** a Dev check refused too late, or a Dev script forced a workaround.
   - **Otto:** a workspace with no Astrid in it would have hit this too, whether through Otto's package or a rule Dev links to ([Dev or Otto](../../shared/workstreams/improve.md#dev-or-otto)).
   - **Product:** a defect in Astrid itself, found along the way.
   - **Environment:** a host, setting, permission or credential outside the repositories, such as a deploy that did not fire. Only the owner can change it, so it is a question naming the setting, not a rule.

   Rank the groups by cost times the likelihood that the next release meets them.
4. **Audit the handover.** List everything the release did not ship:
   - every included plan's open rows;
   - every row moved out;
   - every known-ledger entry and known issue;
   - every open branch;
   - every session still running.

   Check each item against the next release's page and its live boards. It needs a Moved in entry with a `continue` ref or "fresh start", and a named accountable owner who is running, under an orchestrator or the Lead. Items that fail this become findings:
   - a "moved to Release M" with no entry in M;
   - an M with no Lead;
   - an owner whose session has retired.

   Route these findings in step 3 like any other. Where no check caught them, that is a Dev check finding.

   This re-checks [hand over at release close](../../shared/workstreams/move-to-release.md#hand-over-at-release-close) against what is actually running, not only the page. Post the table on the next Lead's board, ask for each owner's confirmation, and retire nothing until the work it holds has a confirmed new owner.
5. **Close the loop.** Give each issue the previous retrospective filed one outcome:
   - **Fixed:** link the fix.
   - **Recurred:** the fix did not work, so raise its rank.
   - **Open, not hit:** leave it as it is.

   If there is no previous retrospective, the page says so.
6. **File.** Before each issue, search first ([filing](../../../docs/contribution-workflow.md#issues)) and comment on an existing issue rather than file a duplicate. File one issue per group, not per symptom. Each issue gives what happened with ids, the cost, Source `Release <N> retrospective`, and the proposed fix at its home. File each route here:

   | Route | Where |
   |---|---|
   | Rule, check or tool | A `meta` issue. A change to what a check accepts is its own announced change ([improve](../../shared/workstreams/improve.md#steps), step 4). |
   | Otto | An issue on [Otto](https://github.com/banodoco/otto/issues) with a reproduction that has no Astrid in it, plus a linked `meta` issue when Dev needs a local workaround meanwhile ([Dev or Otto](../../shared/workstreams/improve.md#dev-or-otto)). |
   | Product | A `bug` or `observation`, for the next Lead's [triage](../../shared/workstreams/triage.md). |
   | Environment | A question for the owner in the report, naming the setting and who can change it. |

   A small rule gap may be fixed at once through [improve](../../shared/workstreams/improve.md). Otherwise the issue is enough: the next Lead sweeps open `meta` issues at release open ([Lead responsibility 10](../leader.md#always-lead-responsibilities)).
7. **Report.** Write `releases/<N>/retrospective.md` with:
   - the governing thought;
   - the timeline and its waits;
   - the ranked groups, each with its route and issue link;
   - the absorbed findings, one line each;
   - the handover table;
   - the outcomes from the last retrospective;
   - the owner's questions.

   Post the link and the questions on the Lead board, and tell the owner. Keep one check-in running until every step 4 item has a confirmed owner and the owner has answered. Then delete every scheduled check-in the release created, whether the Lead's, a lane's or the Qualifier's, and the Lead may retire.

## Limits

- It reads and files. It never changes product code, and it changes a rule only through improve.
- It never edits the Final brief ([publish](../../shared/workstreams/release.md#promote-or-publish), step 6). A stale fact in the brief is recorded on the retrospective page.
- It judges the process, not sessions. A session that followed clear guidance into a bad result is a rule finding. A session that departed from clear guidance is an actor error, recorded once.
- A finding about the owner's own decisions goes to the owner as a question.
- Quote only the lines that matter. Never publish a raw transcript ([run contract](../../shared/run-contract.md#actual-route-provenance)).
