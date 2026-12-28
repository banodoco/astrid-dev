# Lane brief — Timeline fit and finish

**Lane:** timeline-fit
**Releases:** 18
**State:** done — Plans 136 and 137 are `Status: done` and merged in published Release 18 (`0.1.2`); Plan 138 residual `R19-CC1` carried to Release 19 [timeline-integration](../../19/briefs/timeline-integration.md) ([#4076/8107911718](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8107911718)) (Release 18 Lead, [R361.1](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-8150601796), 28 Dec 2026).
**Go:** owner, 13 Dec 2026: the owner asked the Release 18 Lead to bring this lane into Release 18 with a Sonnet orchestrator: "id like to create a new orchestrator - sonnet level - who's deploying the tasks in this lane … it should be muse ember 1.1 for normal, glm 5.4 for xhard, and opus 5.5 for shard" ([Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)), under the owner's standing permission to the Lead; recorded by `release-18-lead`. The go confirms the [scope request](https://github.com/banodoco/astrid-dev/pull/4428), its defaults and its four review limits, and covers this brief as written. The owner's launch message to the orchestrator session starts the run; nothing is dispatched before it.
**Orchestrator:** [Terra on Codex Cloud](codex://threads/6b20d3e4-912c-83ed-955e-4b8ea636005f) (`6b20d3e4-912c-83ed-955e-4b8ea636005f`), signing `timeline-fit-orchestrator` under the [personal assignment](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725005723) [verified by the Lead](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725102702) on 15 Dec 2026. Preserve the previous host `session_011EzfW3SABzR8hdbAU5mw5P`, its records and any unresolved work. No new grants to the former holder. Served live on EC2 host `i-034273ed68e01968a` for the role token `timeline-fit-orchestrator`, recorded under [R231.1](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-7902634256).
**Reviewer:** a fresh independent read-only Claude Opus 5.5 subagent per stop, never an author of the work reviewed, requested and recorded by the orchestrator under the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane timeline-fit`](https://github.com/banodoco/astrid-dev/issues/4449) · plan boards [136](https://github.com/banodoco/astrid-dev/issues/4450) · [137](https://github.com/banodoco/astrid-dev/issues/4451) · [138](https://github.com/banodoco/astrid-dev/issues/4452)

## Lane North Star

- **North star:** A creator trims a second use of a shot, edits its graphic, hears the right mix and opens the exported film offline on another machine, with the recipient seeing exactly what was approved.
- **Proof it moved:** The [joined replay](../../../plans/138-portable-producers-in-the-stage/journey.md#joined-replay) on one installed build, with all three projects working in it and the editable graphics named.
- **Not this lane:** A per-project demo, or closing the lane without the joined replay.

## Outcome

Trim the second use of a shot, edit its graphic, hear the right mix and open the exported film offline on another machine. The recipient sees exactly what was approved and knows which graphics can be edited. All three projects must work in the same installed build. [Run the final journey](../../../plans/138-portable-producers-in-the-stage/journey.md#joined-replay) before closing the lane.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [136 Shot timing and sound](../../../plans/136-shot-windows-and-sound/plan.md) | 18 | SWN-1 and SWN-2 can start independently after activation | `banodoco/astrid-agent: release/18/plan-136`; `banodoco/astrid-app: release/18/plan-136`; `banodoco/astrid-dev: release/18/plan-136`; `banodoco/astrid-runtime: release/18/plan-136`; each cut 13 Dec 2026 from its `release/18/main` (the Runtime branch on the Lead's V5 ruling, [#4341](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7672212378)) |
| [137 Predictable timeline transfers](../../../plans/137-predictable-timeline-archives/plan.md) | 18 | ARC-1 and ARC-2 can start independently after activation | `banodoco/astrid-agent: release/18/plan-137`; `banodoco/astrid-app: release/18/plan-137`; `banodoco/astrid-dev: release/18/plan-137`; each cut 13 Dec 2026 from its `release/18/main` |

**Entry gate.** Early start, on the fixes lane's terms: land only into `release/18/main`, Release 17's CI and machines first, and rows on files Release 17 holds wait for its freeze. Installed steps (PG-1's pinned installation, TF-1 to TF-4) wait for an installed candidate. Reconcile open 125/128 and 126 work with the Lead. Attach pinned, sanitized fixture data and necessary trace excerpts to the card before dispatch. One checkout per worker.

**First dispatch.** Use SWN-1 as the canary, or ARC-1 if SWN-1 is held. After verified first proof, fill slots from the remaining independent starts with no per-lane cap (owner, 16 Dec 2026), prioritizing ARC-1 and PG-1. Fill vacancies with SWN-2 and ARC-2, including when the installation is unavailable. Start work against landed inputs as they become available. No barrier between batches.

**Build in parallel.** SWN-2a turns the traces into a reversible request and sound rules. RS1 checks the mapping before SWN-3 through SWN-6 use it. ARC-3 and ARC-5 share fixed selection examples. Serialize ARC-4 behind ARC-3 in the same writer. Check CLI selection in ARC-3b and streamed content in ARC-5a. ARC-4b uses ARC-2 independently. PG-2 and PG-3 share the installed examples. PG-3 checks the existing provider. Send provider defects to 125 or 128. PG-2a follows PG-2 in the panel. Keep unrelated work moving if a route or agreement is missing.

**Joined proof.** The orchestrator checks SWN-7’s edit recipe and decoded references, ARC-6’s archive manifest and remaps, and PG-4’s comparisons and sample cost record. PG-5 consumes all three on the actual landing commits plus the refreshed Plan 138 candidate. After landing, the [Release 18 Qualifier](../qualification.md#timeline-fit-and-finish) runs TF-1 through TF-4 on the frozen installation. Use the same cut, tint, render, transfer and offline reopen. A cached author preview can mask a missing graphic on the recipient. Removing the author workspace exposes it. Block closure on any discrepancy.

**Finish.** Give the [R19 mapping](../../../plans/130-adopt-open-timeline-format/integration.md#release-18-evidence) the exact build, comparison commands, small synthetic fixtures and remaining limitations. R19 repeats these checks on its adopted candidate. No dependency back on R19 or Plan 129. See the [lane rehearsal and sizing](../evidence/timeline-fit.md).

## Queue

[136 tasks](../../../plans/136-shot-windows-and-sound/tasks.md) · [137 tasks](../../../plans/137-predictable-timeline-archives/tasks.md) · [138 tasks](../../../plans/138-portable-producers-in-the-stage/tasks.md)

These tables are the sole queues. Each wait names the evidence required. The orchestrator verifies the input on the consumer branch, removes only the satisfied wait and reruns readiness. A review row goes to the reviewer separately.

## How it runs

For a restart, recover the [claim and proof inventory](../evidence/restart-review.md) and verify dispatcher custody separately. Follow [Launch the queue](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Supervise native X and S handoffs with the approved host. Pass GLM the verified worktree, prompt file, shared ledger, ceiling, holder label and output path. Never substitute an unattended provider for a metered attempt.

**Option:** hosted with one [programmatic dispatcher](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). Terra supervises all three plans. The existing deployer retains its ledger pending custody verification. No managers, second worker pool or product authorship by the orchestrator.

- **Start.** After [owner launch](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue), confirm the running brief and included plans on Dev main, session and approved bindings, scope decisions, review caps and release eligibility with the [Release 18 Lead](https://github.com/banodoco/astrid-dev/issues/6098). Record exact repository bases, installed Runtime, adapters, tools and machine limits. Check existing holders, unmerged changes and plan readiness. Reuse the lane and plan boards, verify the dispatcher's assignment, state directory and provider preflight (`muse` and `omp`) by [supervised first pass](../../../docs/task-dispatch.md#prepare-a-supervised-first-pass), and complete one canary card before filling the slots.
- **Dispatch.** No cap on open writers across the lane (owner, 16 Dec 2026), one writer per shared function and one installed replay at a time. Use isolated task branches from the latest verified plan tip. Before every start check the current permit, task readiness, exact test and free capacity. Recover receipts and live holders before a retry. Return missing access or conflicting ownership to the Lead. Keep a blocked unit off the runnable queue.
- **Routes** (owner, 13 Dec 2026). `N`: Muse Ember 1.1 Standard (`muse-ember-1.1`, Contributor mode off) through `scripts/ember_runner.py` with a clean per-run HOME ([Ember workers](../../../agent/roles/dispatcher/ember.md)). Its free window ends 16 Dec 2026 07:59 UTC; no new start at or after 07:14 UTC, rechecked before each start. After it, no paid Ember; new `N` starts use DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash` (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)), with the permit's `deepseek_ceiling` 100000 (releases/18.md, DeepSeek Flash ruling), the ledger reserve and the uncertain-charge hold. `X` stays GLM. `X`: GLM-5.4 on Modal through `scripts/glm_runner.py run`, which reserves before each start and settles from usage; the key is the environment secret `MODAL_PROXY_TOKEN`, by name only, and the endpoint comes from `GLM_BASE_URL` and `GLM_MODEL`. No USD ceiling on lane GLM spend (owner, 16 Dec 2026); stop GLM work and report on an unknown charge. The reserve before each start and settlement from usage above still apply. `S`: a fresh Claude Opus 5.5 subagent on a verified Claude worker host (model `opus`), one per card, verified from the tool result, continued only by SendMessage to its exact ID. Reviews: Opus 5.5 as Reviewer above. Hold any other route.
- **Proof.** Each worker runs the named narrow test on its base and head. The orchestrator verifies original receipts, checks the merged result and obtains full plan CI on the candidate under the Lead's [CI ruling](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7664836679). Carry every `claims left:` entry into the plan PR and qualification. A failed control must be detected. Shared machine unavailable means defer installed steps only. A changed pin invalidates the dependent comparisons. Retain unaffected evidence.
- **Reviews.** Proposed limits are one 136/RS1 and one R per plan. The orchestrator records the range, independent verdict, findings and cap used. Route a correction to the owning plan, replay the failing control and affected joins. Return exhausted limits to the owner. Any new producer permission or cost contract needs a separate scope decision before work on that path.
- **Check-ins.** Follow [check-in](../../../agent/shared/workstreams/check-in.md) using the table below.
- **Merges.** The orchestrator accepts one verified change at a time into its plan branch. Use a forward-merge card where behind. Check the actual merge tree, repin dependencies and repeat affected proof. The Lead lands 136 and 137 in readiness order, one at a time, into each `release/18/main`. Confirm both across all repositories before PG-5. Land 138 after its R. Obtain the Qualifier’s installed verdict before lane closure. Close plans with landing evidence and post a single lane summary.
- **Host board env.** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9"` before any Otto board-writing transition (`review verdict`, `task accept`, `task release`, `plan claim`) or any other board command; without them Otto refuses at effect preparation (`cannot prepare effects: configure OTTO_BOARD_SEND_STORE …`). The earlier `review verdict 138 R` refusal was this provisioning gap, not a broker defect. `gh issue comment` is the transport on this host (Lead, R207, 20 Dec 2026).

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | Reconcile holders, receipts, pending reviews, landed pins, next eligible work, machine wait and measured cost. Flag stalled joins to the Lead | pause or lane closure |

## Roles

- **Orchestrator:** accountable for 136 and 137, their permits, acceptances, joins and status. Retain the Release 18 evidence for 138. Record its live session at activation.
- **Dispatcher:** `timeline-fit-deployer`. Plans: 136, 137. Host: `i-034273ed68e01968a`, recorded at activation under [R163](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7874162737): it shares the host with Steerable Motion and keeps a separate state directory for this lane at `~/.local/state/astrid-dispatch/timeline-fit`. The retained Claude Code host `session_011EzfW3SABzR8hdbAU5mw5P` is not serving; preserve its records and start no writer there. That dispatcher starts the Plan 138 `R` S-route reviewer. No cap on open writers and no cap on new starts per tick across all routes (owner, 16 Dec 2026). First pass limit one. Claims, starts and READY-PROOF receipts go on the plan boards; proof decisions, holds and reviews stay with the orchestrator role. No plan managers.
- **Programmatic dispatch:** on
- **Dispatch routes:** `N` authors through `scripts/ember_runner.py`, `X` through `scripts/glm_runner.py`, `S` through Opus subagents, under the same dispatcher.
- **Permit at activation:** write one expiring local permit for `timeline-fit-deployer`, outside the checkout. Grant each READY card explicitly, or set `grant_ready: true` with `grant_defaults.claims_left` (what the hosted runs leave unproved) and a `grant_defaults.paths` entry for each repository's short name; a permit that sets `grant_ready` and omits either field fails the pass before anything starts ([grant every READY card](../../../docs/task-dispatch.md#grant-every-ready-card)).
- **Ember:** on, inside the free window.
- **Plan boards:** reuse #4450, #4451 and #4452 after verification. Keep task receipts on their plan board.
- **Reviewer:** one independent reviewer per [review](../../../agent/roles/manager/review.md), never an author of that work.
- **Advisor:** follow the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run).
- **Owner:** see Owner only.

- **Manager board, Plan 136:** https://github.com/banodoco/astrid-dev/issues/4450

- **Manager board, Plan 137:** https://github.com/banodoco/astrid-dev/issues/4451

- **Manager board, Plan 138:** https://github.com/banodoco/astrid-dev/issues/4452

## Standing rulings

- **Lane closed — end condition met (`R361.1`):** `State: done` is terminal and the `timeline-fit` lane is closed (Release 18 `0.1.2` published; Plans 136 and 137 `Status: done` and merged; Plan 138 residual `R19-CC1` handed to Release 19 `timeline-integration` at [`#4076/8107911718`](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8107911718); zero R19/R20 references to `i-034273ed68e01968a`); the relay operator (`owner-proxy` / `@peteromallet` / Chairman) is authorized to disable `astrid-r18-timeline-fit-1h` and `astrid-r18-timeline-fit-board-wake-canary`, reclassify `i-034273ed68e01968a` to `orphan`, and stop `i-034273ed68e01968a`, and until stop any surviving wake posts only a 1-line idle heartbeat on `#4449` with zero workers, timers, writes, PRs or re-escalations (Release 18 Lead, 28 Dec 2026, [`#4449/8150601796`](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-8150601796)).

- **Plan 138 handoff, 27 Dec 2026.** The R19 receiving lane is [timeline-integration](../../19/briefs/timeline-integration.md). Preserve [R18 evidence #4452](https://github.com/banodoco/astrid-dev/issues/4452), custodies, holds and review counts. The following R18 entry is historical only.

> | [138 Local graphics in the Stage](../../../plans/138-portable-producers-in-the-stage/plan.md) | 18 | PG-1 needs the pinned local installation. Only PG-5 requires both earlier landings | `banodoco/astrid-agent: release/18/plan-138`; `banodoco/astrid-app: release/18/plan-138`; `banodoco/astrid-dev: release/18/plan-138`; each cut 13 Dec 2026 from its `release/18/main` |

- **Early start and routes (owner, 13 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)):** the lane runs now under the Entry gate's early-start terms, on the Routes above.
- **Placement:** one R18 lane for the three product projects. Keep the independent format and R19 adoption separate (owner, 13 Dec 2026, [scope request](https://github.com/banodoco/astrid-dev/pull/4428)).
- **Dispatcher custody (Lead, 19 Dec 2026, [R163](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7874162737)):** host `i-034273ed68e01968a` holds the timeline-fit dispatcher custody, sharing the host with Steerable Motion and keeping a separate state directory per lane; that dispatcher starts the Plan 138 `R` S-route reviewer.
- **Focused-proof commit trailers (orchestrator, 22 Dec 2026):** every dispatched writer ends its last commit with exactly one `Proof:` trailer holding the card's bare selector(s) — pytest node ids or Vitest file paths, space-separated — never a command, flags, quoting or shell syntax; the dispatch prompt quotes the card's bare selector, not the whole command, and hosted `focused-proof.yml`/the Agent proof workflow builds the command (recurrence: `R1.11`, `R1.1b-app`, `R1.3`, `R1.9`, [#4449](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-7936678275)).
- **Plan 138 residual carry to Release 19 (owner, 27 Dec 2026, [RULING](https://github.com/banodoco/astrid-dev/issues/4449#issuecomment-8107585236)):** option (b) of [`R342.1`](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-8018733808). All **34 closed Plan 138 rows and their evidence are preserved**; `TF-4` and the Remotion clip-copy half of `TF-3` stay **`not supported on frozen R18 candidate`** (never `passed`, no installed acceptance claimed). The remaining Remotion clip-copy support, a real registered descriptor and the real TF-3/TF-4 recipe are carried as **one R19 Timeline Integration item after Plan 128 and 125/EA-2f**, handed over with the exact fixture, refusal and expected replay ([`#4076/8107687759`](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8107687759), [`#5140/8107688421`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8107688421)). No R18 source or release-approval change.

## Context

- **Sizing.** Use the [Sense Check card check](../../../agent/shared/workstreams/sense-check.md#card-check) during rehearsal and revisit changed rows before dispatch. Ask for one observable result, one accountable writer and the smallest proof. Split independently provable changes. Combine repeated setup when the same writer and test suffice. Rate judgment separately from local run time. Recheck X if examples now settle the question. A slow test alone stays N.
- **Cost.** Allow 25–40 engineering days across all plans before parallelism (20–34 at launch, plus 4–6 for the Plan 136 re-scope after RS1, approved by the Lead 13 Dec 2026, [#4341](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7669266862)). Include local setup, rendering, clean import and recovery. Track machine wait, CPU, peak memory, disk, wall time and retries separately per the [local checks](../../../plans/138-portable-producers-in-the-stage/journey.md#local-checks). Use one reusable install image with isolated project data and disposable caches. Re-estimate after PG-1. No paid fallback.
- **Skills.** Use [planning](../../../agent/shared/workstreams/plan.md), [Sense Check](../../../agent/shared/workstreams/sense-check.md) and [the pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests).

## Cut line and coordination

- **Never slips:** correct placement and sound, reviewed bytes, honest fallback, no automatic execution and the combined installed proof for any claim of lane completion.
- **Slips first:** extra producers, browser acceleration and performance polish. If an essential project misses the patch, record the missing proof and hold the affected R19 claim. Keep the lane incomplete until resolved or explicitly rescoped.
- **Other lanes:** agree file ownership with fixes, the holders of 125/128 and the Lead before touching shared files. Verify installed capabilities independently of work still on earlier branches. Reuse 121 guards and 126 status semantics. Bring a shared change through its owner first.
- **CI:** dispatch hosted runs when no `banodoco` Actions job is queued (Lead [RULING 7664836679](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7664836679)). Use local synthetic fixtures for focused checks; full CI runs only for a plan landing.
- **Agent-green:** Plan 91 owns the 21 failing `tests/editing_conformance/` fork-binding cases on `release/18/main`. SWN-1 and SWN-3 extend that folder: reserve functions with agent-green on its board before dispatch. Local success cannot replace required hosted proof.

## Owner only

Launch, review caps beyond those recorded, any paid route other than GLM on the Routes terms, new execution permissions, data migration, publication and changes to the required outcome remain reserved.

## Launch

The owner personally appointed this thread for recovery and directed eligible work once custody, exclusions and scoped RESUME are verified. No repeat request for appointment. Verify the corrected #4641 pin and popup behavior against SWN-11. Preserve the existing R1.3 holder. Check the single dispatcher on its serving host before authorizing any writer.

Each hour verify what advanced, resolve routine blockers and check the effect. Escalate shared or authority gaps immediately to [the Lead](https://github.com/banodoco/astrid-dev/issues/6098) with evidence and the next UTC check. Continue unaffected work. Retain all other worker, review and spending limits.

**First turn after launch.** Set or reuse your check-in and post STATUS immediately. Start or verify the dispatcher now using [Launch the queue](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Preserve a retained controller and verify its next receipt. For a new controller reconcile the first supervised pass before enabling repeats. Report a specific hold and next action for any blocked work. Continue eligible work now.

Use this role and brief pointer inside the complete owner launch.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/timeline-fit.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Set up or verify the dispatcher immediately. Never race a retained controller.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and #4449.
