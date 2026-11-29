---
description: Qualify a release against its served baseline and installed user journeys with an evidence-backed verdict.
---

# Release qualification

## When to use

Every release, from the day its scope is agreed.

## Outcome

By the freeze, a one-page verdict on whether the candidate meets the release's bar, with evidence.

## Inputs

The brief, `run.md`, the served release's runs and heads, each plan's proof.

## Procedure

Write the bar, map coverage, build only gaps, re-run the rest on the frozen candidate.

## Completion

Every row of `releases/<N>/qualification.md` is closed by evidence and the Lead holds the verdict.

## Who

One **Qualifier** session per release reports to the release [Lead](../../roles/leader.md). It has its own board, `board: release <N> qualification`, and rolling ChatGPT queue ([rolling queue](../../roles/leader/lane-orchestrators.md#rolling-queue)). Its host (where it runs, and the workstream that sets it up) is named in the release's `qualification.md` and in its launch message, so a session started anywhere else knows at once. Its launch message is a short pointer to this page and the release's `qualification.md`; [check-ins](../run-contract.md#coordination-boards-and-check-ins) follow the run contract. It reports; acceptance is the Lead's recommendation and the owner's call.

**What it reads and where it writes.** At each check-in it lists the open and merged pull requests into `release/<N>/main` itself; GitHub is the record of what is landing, so nobody relays it. A plan PR opening is its cue to write that plan's row. It reports to the Lead on the Lead's board (one line per landing: pass, fail, or the new failure ids), and sends a failure in a plan's code to that plan's lane board, or to its manager's board outside a lane. The Lead answers on the qualification board.

## The bar

Each release records its bar in `releases/<N>/qualification.md` ([Release 15's](../../../releases/15/qualification.md) is the model).

- **Tier 1 blocks shipping:**
  - no new failures against the published previous release, by id, whole run to whole run, in every repository;
  - each promise of the release works on a real installed build of the frozen candidate;
  - Agent writes open in the App;
  - update from the previous release, plus rollback;
  - nothing harmful;
  - the owner's go on exact SHAs.
- **Tier 2** should pass, or ship as a known issue with the owner's OK.
- **Tier 3** is not this release.

**Rolled back** means the product's own rollback, not a reinstall, restores the previous release's exact App, Agent and Runtime versions. Its Runtime starts and opens a project saved under the new release, timeline identical wherever it can represent it; one edit saves; updating again works.

## The coverage map is the backlog

Each checklist row has **Covered by** (plan, task, evidence), **Gap** and a kind:
- **re-run:** the plan's own tool, wrapped, on the candidate, so numbers stay comparable (same method);
- **new:** a gap nobody covers; only these are built;
- **N/A:** with the reason.

Order rows by user harm, then freeze risk. Name the row before writing any script; a re-run row needs no new code. A new row is a no-network packet, or stays with the Qualifier (installed runs, hosted CI, harm).

## Phases

Each part starts when what it depends on stops moving:

- **With the scope:** the bar. It depends only on the release's promises, so writing it first lets each plan aim at it; a scope change edits it.
- **Phase 0**, any time after: each repository's previous-release reference set (it never changes), and the journeys whose inputs are stable, such as update and rollback from the previous release. Dry-run them on each landing.
- **When a plan's PR into the release branch opens:** that plan's row, written against its completion list, and run when it lands. A check written against code still moving is rewritten later.
- **The freeze** is the cut minus the time for a full Phase 1, one fix and a re-run; the Lead sets it from that, not from the calendar.
- **Phase 1**, on the frozen candidate: everything, timing-sensitive journeys twice, then the one-page verdict.

## Autonomy

The Qualifier orders its own backlog, cuts its own packets, and takes free CI slots, landing gates first. It escalates only landing into the release branch, a failure it judges harmful, freeze risk, and disagreement with a plan's numbers (post both numbers). It never fixes plan code; findings go to the owning plan's board.

## Lessons from Release 15

- Check which version is actually installed before trusting a measurement: the App's pins can install another plan's Runtime.
- Rebuild fixtures from a recipe in a repository; never hold one only in a session's container.
- Forward the previous release's harness fixes, or its journey workflows cannot pass.
