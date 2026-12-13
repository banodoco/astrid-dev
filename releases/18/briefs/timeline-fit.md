# Lane brief — Timeline fit and finish

**Lane:** timeline-fit
**Releases:** 18
**State:** prepared, three queued plans on the existing Astrid product
**Go:** Pending
**Orchestrator:** route S, hosted, session unassigned, signing `timeline-fit-orchestrator`
**Reviewer:** a fresh independent read-only high-judgment reviewer per stop, requested by the orchestrator
**Board:** `board: lane timeline-fit`, open and link at launch

## Outcome

Trim the second use of a shot, edit its graphic, hear the right mix and open the exported film offline on another machine. The recipient sees exactly what was approved and knows which graphics can be edited. All three projects must work in the same installed build. [Run the final journey](../../../plans/138-portable-producers-in-the-stage/journey.md#joined-replay) before closing the lane.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [136 Shot timing and sound](../../../plans/136-shot-windows-and-sound/plan.md) | 18 | SWN-1 and SWN-2 can start independently after activation | Agent, App and Dev `release/18/plan-136` from each `release/18/main`, pending cut |
| [137 Predictable timeline transfers](../../../plans/137-predictable-timeline-archives/plan.md) | 18 | ARC-1 and ARC-2 can start independently after activation | Agent, App and Dev `release/18/plan-137` from each `release/18/main`, pending cut |
| [138 Local graphics in the Stage](../../../plans/138-portable-producers-in-the-stage/plan.md) | 18 | PG-1 needs the pinned local installation. Only PG-5 requires both earlier landings | Agent, App and Dev `release/18/plan-138` from each `release/18/main`, pending cut |

**Entry gate.** Wait for Release 17 Final under the [early-start ruling](../../18.md#rulings) unless the owner extends it. Reconcile open 125/128 and 126 work with the Lead. Attach pinned, sanitized fixture data and necessary trace excerpts to the card before dispatch. One checkout per worker.

**First dispatch.** Use SWN-1 as the canary, or ARC-1 if SWN-1 is held. After verified first proof, fill up to three slots from the remaining independent starts, prioritizing ARC-1 and PG-1. Fill vacancies with SWN-2 and ARC-2, including when the installation is unavailable. Use the three slots across the lane. Start work against landed inputs as they become available. No barrier between batches.

**Build in parallel.** SWN-2a turns the traces into a reversible request and sound rules. RS1 checks the mapping before SWN-3 through SWN-6 use it. ARC-3 and ARC-5 share fixed selection examples. Serialize ARC-4 behind ARC-3 in the same writer. Check CLI selection in ARC-3b and streamed content in ARC-5a. ARC-4b uses ARC-2 independently. PG-2 and PG-3 share the installed examples. PG-3 checks the existing provider. Send provider defects to 125 or 128. PG-2a follows PG-2 in the panel. Keep unrelated work moving if a route or agreement is missing.

**Joined proof.** The orchestrator checks SWN-7’s edit recipe and decoded references, ARC-6’s archive manifest and remaps, and PG-4’s comparisons and sample cost record. PG-5 consumes all three on the actual landing commits plus the refreshed Plan 138 candidate. After landing, the [Release 18 Qualifier](../qualification.md#timeline-fit-and-finish) runs TF-1 through TF-4 on the frozen installation. Use the same cut, tint, render, transfer and offline reopen. A cached author preview can mask a missing graphic on the recipient. Removing the author workspace exposes it. Block closure on any discrepancy.

**Finish.** Give the [R19 mapping](../../../plans/130-adopt-open-timeline-format/integration.md#release-18-evidence) the exact build, comparison commands, small synthetic fixtures and remaining limitations. R19 repeats these checks on its adopted candidate. No dependency back on R19 or Plan 129. See the [lane rehearsal and sizing](../evidence/timeline-fit.md).

## Queue

[136 tasks](../../../plans/136-shot-windows-and-sound/tasks.md) · [137 tasks](../../../plans/137-predictable-timeline-archives/tasks.md) · [138 tasks](../../../plans/138-portable-producers-in-the-stage/tasks.md)

These tables are the sole queues. Each wait names the evidence required. The orchestrator verifies the input on the consumer branch, removes only the satisfied wait and reruns readiness. A review row goes to the reviewer separately.

## How it runs

**Option:** hosted. One orchestrator supervises one [programmatic deployer](../../../agent/roles/orchestrator/orchestrate-deployer-lane.md#programmatic-check-in) on the same host for all three plans under the [run contract](../../../agent/shared/run-contract.md#routing-and-bindings). No second worker pool.

- **Start.** After [owner launch](../../../agent/shared/workstreams/start-session.md#procedure), confirm the running brief and included plans on Dev main, session and approved bindings, scope decisions, review caps and release eligibility with the [Release 18 Lead](https://github.com/banodoco/astrid-dev/issues/4341). Record exact repository bases, installed Runtime, adapters, tools and machine limits. Check existing holders, unmerged changes and plan readiness. Verify the named assignment, open boards, shared state directory, current scoped permit and provider preflight by [supervised first pass](../../../docs/task-dispatch.md#prepare-a-supervised-first-pass). Complete one supervised canary before filling all three slots.
- **Dispatch.** At most three active tasks, one writer per shared function and one installed replay at a time. Use isolated task branches from the latest verified plan tip. Before every start check the current permit, task readiness, exact test and free capacity. Recover receipts and live holders before a retry. Return missing access or conflicting ownership to the Lead. Keep a blocked unit off the runnable queue.
- **Routes.** Prefer Ember 1.1 Standard with Contributor off for N only during its verified free window. Observe the [cutoff](../../../agent/shared/run-contract.md#muse-ember-route-for-n) including completion margin. Use the [native Astra parent](../../../docs/task-dispatch.md#use-native-codex-subagents) at high for X within approved capacity. Independent reviews use the high-judgment binding. Record actual bindings at launch. Hold unsupported or chargeable routes. No borrowing a Modal budget from another lane.
- **Proof.** Each worker runs the named narrow test on its base and head. The orchestrator verifies original receipts, checks the merged result and obtains full plan CI on the candidate. Carry every `claims left:` entry into the plan PR and qualification. A failed control must be detected. Shared machine unavailable means defer installed steps only. A changed pin invalidates the dependent comparisons. Retain unaffected evidence.
- **Reviews.** Proposed limits are one 136/RS1 and one R per plan. The orchestrator records the range, independent verdict, findings and cap used. Route a correction to the owning plan, replay the failing control and affected joins. Return exhausted limits to the owner. Any new producer permission or cost contract needs a separate scope decision before work on that path.
- **Check-ins.** Follow [check-in](../../../agent/shared/workstreams/check-in.md) using the table below.
- **Merges.** The orchestrator accepts one verified change at a time into its plan branch. Use a forward-merge card where behind. Check the actual merge tree, repin dependencies and repeat affected proof. The Lead lands 136 and 137 in readiness order, one at a time, into each `release/18/main`. Confirm both across all repositories before PG-5. Land 138 after its R. Obtain the Qualifier’s installed verdict before lane closure. Close plans with landing evidence and post a single lane summary.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Reconcile holders, receipts, pending reviews, landed pins, next eligible work, machine wait and measured cost. Flag stalled joins to the Lead | pause or lane closure |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for all three projects, permits, acceptances, joins and status. Record its live session at activation.
- **Deployer:** `timeline-fit-deployer`. Plans: 136, 137 and 138. Reserved role name only until registered at launch. One shared host and ledger. At most 3 open writers and 3 new starts per tick across all routes, within confirmed release capacity. Supervised passes at the parent cadence. Refer proof decisions, holds and reviews to the orchestrator. Link the deployer board at launch. No plan managers.
- **Programmatic dispatch:** on
- **Ember:** on, at most 3 workers within the shared cap. Configuration only. No timer or author while prepared.
- **Plan boards:** open and link 136, 137 and 138 at launch. Keep task receipts on their plan board.
- **Reviewer:** one independent reviewer per [review](../../../agent/roles/manager/review.md), never an author of that work.
- **Advisor:** follow the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** see Owner only.

## Standing rulings

- **Placement:** one prepared R18 lane for the three product projects. Keep the independent format and R19 adoption separate (owner, 13 Dec 2026, [scope request](https://github.com/banodoco/astrid-dev/pull/4428)).

## Context

- **Sizing.** Use the [Sense Check card check](../../../agent/shared/workstreams/sense-check.md#card-check) during rehearsal and revisit changed rows before dispatch. Ask for one observable result, one accountable writer and the smallest proof. Split independently provable changes. Combine repeated setup when the same writer and test suffice. Rate judgment separately from local run time. Recheck X if examples now settle the question. A slow test alone stays N.
- **Cost.** Allow 20–34 engineering days across all plans before parallelism. Include local setup, rendering, clean import and recovery. Track machine wait, CPU, peak memory, disk, wall time and retries separately per the [local checks](../../../plans/138-portable-producers-in-the-stage/journey.md#local-checks). Use one reusable install image with isolated project data and disposable caches. Re-estimate after PG-1. No paid fallback.
- **Skills.** Use [planning](../../../agent/shared/workstreams/plan.md), [Sense Check](../../../agent/shared/workstreams/sense-check.md) and [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests).

## Cut line and coordination

- **Never slips:** correct placement and sound, reviewed bytes, honest fallback, no automatic execution and the combined installed proof for any claim of lane completion.
- **Slips first:** extra producers, browser acceleration and performance polish. If an essential project misses the patch, record the missing proof and hold the affected R19 claim. Keep the lane incomplete until resolved or explicitly rescoped.
- **Other lanes:** agree file ownership with fixes, the holders of 125/128 and the Lead before touching shared files. Verify installed capabilities independently of work still on earlier branches. Reuse 121 guards and 126 status semantics. Bring a shared change through its owner first.
- **CI:** respect release capacity. Use local synthetic fixtures for focused checks. Schedule the agreed full plan checks with the Lead. Local success cannot replace required hosted proof.

## Owner only

Scope, launch, review caps, any paid route, new execution permissions, data migration, publication and changes to the required outcome remain reserved.

## Launch

Proposed for creation by the recorded Release 18 Lead on a Codex host. At activation the Lead verifies the creator identity, confirms the host skills path and appends the orchestrator Remember block per [start a session](../../../agent/shared/workstreams/start-session.md#procedure). The owner sends the completed message only after assignment and go are on main.

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/18/briefs/timeline-fit.md on banodoco/astrid-dev main. Created by session session_011EzfVzMCDZDp8DvVAuAzaV, signing release-18-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and the lane board once open.
