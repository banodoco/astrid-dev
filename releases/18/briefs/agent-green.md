# Lane brief — Agent green

**Lane:** agent-green
**Releases:** 18, continuing in 19
**State:** running — [scoped RESUME, Lead, 15 Dec 2026](../../18.md#rulings) under the owner's conditional restart. Former Claude holders are excluded; recover lost local work from the inventory. Holds named below and in the plans stay in force.
**Go:** owner, 13 Dec 2026: standing permission to the Release 18 Lead to do whatever the release needs ([Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)), recorded by `release-18-lead`. The go covers this brief as written: its routes, limits, Muse window, GLM spend terms and the Early start and Harm fixes rulings. Files that Release 17's open plans touch wait for its freeze, per the Agent green ruling. The owner's launch message to the orchestrator session starts the run; nothing is dispatched before it. **Launch go (owner, 12 Dec 2026, [orchestrator session](https://claude.ai/code/session_011EzfW1Q39aQizUKk6oj8ba)), verbatim:** "Drive the agent-green lane (Plan 91) as far and as fast as you can without asking me." Without asking: dispatch Muse Ember 1.1 (`N`), GLM-5.4 on Modal (`X`) and Opus subagents (`S`) on the routes, with no cap on concurrent Muse workers while the free window lasts; GLM spend with no USD ceiling (owner, 16 Dec 2026); cut, push to and merge into astrid-agent `release/18/plan-91` and `task/91/*`, and astrid-dev `release/18/plan-91`; merge task branches into the plan branch after the Opus review passes; open and merge on green astrid-dev records PRs touching only `plans/91-agent-main-green/` and this brief; open and post on the lane board, and run hosted Agent CI within the Early start pause rule; let Muse author fixes before AG-1 and RS1, as long as nothing lands until those gates pass; agree the `ci.yml` split with Release 17 core on #2686; make every planning, priority, routing and card-splitting decision inside this brief; land into astrid-agent `release/18/main` once the Release 18 Lead posts a landing DECISION for that range on #4341. Still the owner's: anything on `release/17/*` or any main branch; publication; spend on an uncertain charge; new credentials; required-check settings; adding or dropping plans; loosening the anti-hiding bar (never).
**Orchestrator:** EC2 host `i-0f5ba4fcf5c3b74ef`, signing `agent-green-orchestrator` under the [personal assignment](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725021856) [verified by the Lead](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7725106378) on 15 Dec 2026; supervising from this host since 20 Dec 2026 (retired former [Terra on Codex Cloud](codex://threads/6b20d412-3408-83eb-a09f-f89eeb81e063) thread `6b20d412-3408-83eb-a09f-f89eeb81e063`). Preserve the previous host `session_011EzfW1Q39aQizUKk6oj8ba`, its records and any unresolved work. No new grants to the former holder.
**Reviewer:** a fresh independent read-only Claude Opus subagent or session per batch and per review row, never an author of the work reviewed, requested and recorded by the orchestrator under the [review workstream](../../../agent/roles/manager/review.md).
**Board:** [`board: lane agent-green` #4418](https://github.com/banodoco/astrid-dev/issues/4418), the orchestrator's board, opened at launch. It also serves as Plan 91's board.

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the agent-green lane runs. Its plan, order, rulings and limits live here; the [release page](../../18.md) and Plan 91's `tasks.md` link to it and never copy it. It replaces the retired [Release 17 green brief](../../17/briefs/green.md) for Plan 91 only.

## Lane North Star

- **North star:** A red Agent check means a new regression: every job of the Agent's `CI` and `Lanes` workflows is green on `release/18/main`, and on `main` once Release 18 is published, and stays green.
- **Proof it moved:** The job run list on the candidate head, with each former failure fixed at its cause, retired or made redundant under D5 with a citation, or left visibly red on the ceiling with an issue.
- **Not this lane:** Hiding a failure — an inflated ceiling, a skipped or deselected test, or a green summary over red ids.

## Outcome

A red Agent check means a new regression. Every job of the Agent's `CI` and `Lanes` workflows is green on `release/18/main`, and on `main` once Release 18 is published, and stays green; `Chat service` and the two Windows workflows stay green. Each failing test is fixed at its cause, retired or made redundant under D5 with a citation, or left visibly red on the ceiling with an issue. Nothing is hidden. The ceiling is empty or holds only owner-accepted D3 and D6 entries, and the required checks are listed for the owner to turn on.

The [10 Dec Agent `main` run](../evidence/scoping/2026-12-12-plans-infra-green-install.md#ci-today) failed about 777 unit tests (326 errors, 13 on darwin) and every integration shard and opt-in, roughly flat since 24 Nov (1,874 failing ids, about 150 causes). Plan 39 (Runtime and App) stays out until the Agent proves the method.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [91 Agent main green](../../../plans/91-agent-main-green/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-91`, FF'd to `a4985de4c3`); continue uninterrupted under `release-19-lead` (`#5140`) targeting `release/19/plan-91`. | astrid-agent: `release/19/plan-91` |

These are the lane's phases; R18-0 maps the plan's tasks onto them.

- **Phase 0, at launch.** R18-0: cut the plan branch, then carry draft [Agent #618](https://github.com/banodoco/astrid-agent/pull/618) (AG-1, head `c2d423de` on `claude/happy-tesla-3ldban`) forward onto it by merge (Early start keeps the old branch and #618). Re-measure every `CI` and `Lanes` job on the base by distinct (job, test id), from complete `-rA` logs, counting each job's tests ([green §2](../../../agent/shared/workstreams/green.md#2-measure)). CI [49029954194](https://github.com/banodoco/astrid-agent/actions/runs/49029954194) and Lanes [49029979782](https://github.com/banodoco/astrid-agent/actions/runs/49029979782) (on `f7efe996`, running 12 Dec) serve if every job has a usable result; otherwise dispatch under the pause rule. Seal the result as `ci/agent-ceiling.tsv`, keyed by job family. Refresh the cause triage with `evidence/cluster_failures.py` and `evidence/make_wave_c.py`. Re-sort the prune pass and Waves A–C, and mark each card free or held against Release 17's files. Rewrite the cards in `tasks.md`, then publish the evidence under `plans/91-agent-main-green/evidence/release-18-f7efe996/` and post STATUS.
- **Phase 1.** Fix the free cards in wave order: AG-P1 and AG-P2 first, then Wave A, RS1 (AG-1, AG-A8 and AG-A9, if free), Wave B, then Wave C from RS1's regenerated list.
- **Phase 2.** After Release 17's freeze, merge `release/17/main` forward and re-measure the held files. Then run the held cards in the same wave order. AG-A8, AG-B7 and AG-B10 (Plan 121's selectors), the Plan 38 custody tests (D3) and the installer cards AG-A5 and AG-B5 (Plan 09) are expected here.
- **Phase 3.** AG-2 lists the required checks (D4), and the owner turns them on. AG-10's three green nights then one green run on `release/18/main`, then the final R.

**Critical handoffs.** Phase 0's sealed ceiling is the artifact every batch compares with; its first consumer is AG-1's injected-failure review. RS1's verdicts on the gate, the clip-data decision (D13) and the frame-rate contract (D8) gate Wave C's regeneration. Release 17's freeze gates Phase 2. Its focused replay is the held files' re-measure on the merged-forward base.

**Rehearsal and early work.** No [lane rehearsal](../../../agent/shared/workstreams/sense-check.md#rehearse-a-lane) verdict yet; the Lead links one here before asking for the go. The early start is recorded under Standing rulings ([early work](../../../agent/shared/workstreams/scope-release.md#decide-what-can-start-early)).

## Queue

[Plan 91 tasks](../../../plans/91-agent-main-green/tasks.md). Its first line asks for the R18-0 rewrite to this brief and Phase 0's results.

## How it runs

**Restart.** Reconcile the 137 parked branches and cancelled checks with the sealed failure inventory before admitting new authors. Preserve the AG-1 gate and independent batch reviews. No per-lane writer cap applies (owner, 16 Dec 2026). Paid DeepSeek Flash and GLM use is approved for this lane (owner, 16 Dec 2026, [decision](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773016293), [direction](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773161323)): any "no new paid use", "no paid route", "$333 GLM ceiling" or "no spend" instruction in the lane's thread is superseded ([start by default](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7773101627)). Follow [direct supervision and reporting](../evidence/role-handoffs.md#dispatch-and-reporting). No extra manager or dispatcher session: the orchestrator's own session is the dispatcher (Roles).

**Option:** hosted, direct orchestration. The orchestrator manages Plan 91 itself and runs one worker per card on the routes below through the programmatic dispatcher under its own session. There are no managers and no separate dispatcher session.

- **Routes.** The orchestrator plans, splits, dispatches, verifies and decides; it does not write the code. Muse Ember 1.1 does the heavy lifting: work is split into `N` cards wherever possible, and a card goes to `X` or `S` only when it cannot be made `N`, with the reason on the card. `N`: Muse Ember Standard (`muse-ember-1.1`, Standard mode, Contributor mode off), through the approved host within the lane’s branch and proof rules ([run contract](../../../agent/shared/run-contract.md#muse-ember-route-for-n), [Ember workers](../../../agent/roles/dispatcher/ember.md)). Its free window ends 16 Dec 2026 07:59 UTC; no new start at or after 07:14 UTC, rechecked before each start. After it, no paid Ember; new `N` starts use DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash` (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)), with the permit's `deepseek_ceiling`, the ledger reserve and the uncertain-charge hold. `X` stays GLM. `X`: GLM-5.4 on Modal, driven by oh-my-pi (`omp`) through `scripts/glm_runner.py`, which reserves before each start and settles from usage; its key is the environment secret `MODAL_PROXY_TOKEN`, by name only, and its endpoint comes from the environment's `GLM_BASE_URL` and `GLM_MODEL`. Modal settings apply only to the GLM subprocess, never to Claude. `S`: a fresh native Claude Opus subagent on a verified Claude worker host, one per card, verified as Opus from the host's tool result, continued only by SendMessage to its exact ID. Reviews: a fresh independent read-only Opus subagent or session, never an author of the work reviewed. For GLM apply the [current release ruling](../../18.md#rulings). Reconcile all prior charges and wait for resumed STATUS and the applicable spending terms before any paid attempt; the owner's 16 Dec 2026 approval under Restart fixes them for DeepSeek Flash and GLM. Hold unknown charges. Claude uses the owner's Claude capacity; Muse is free only inside its window.
- **Start.** After the [handoff and resume checks](../evidence/restart-review.md) and owner launch, follow [direct supervision](../../../agent/roles/orchestrator/supervise-check-in.md). Verify astrid-dev main carries this brief with State `running` and the go, and that Plan 91 is in [Release 18's Included plans](../../18.md#included-plans). Check the heads: `f7efe996`, `release/18/main`, `release/16/plan-91` and #618. Check whether Release 17 has frozen, and whether a Release 17 landing or qualification run is queued. Reuse #4418 and its cursor. Report recovered work, proof gaps, the next eligible batch and the verified check-in schedule in the first STATUS. Leave #1826 retired.
- **Dispatch.** The orchestrator alone dispatches, on each card's route (Routes). Run open writers with no per-lane cap (owner, 16 Dec 2026), one card per worker and one writer per function. A held card waits for Phase 2 and is never split to dodge the hold. Before a card touches a file another Release 18 lane reserves, post the function list on that lane's board and the [Lead board #4341](https://github.com/banodoco/astrid-dev/issues/4341). Workers follow the [triage rules](../../../plans/91-agent-main-green/tasks.md#triage-rules) and never touch the ceiling. A card at twice its size stops: `N` moves to `X`, and `X` to `S` or the owner (rule 6).
- **Proof.** Workers iterate and prove with local pytest in their own workspaces: `bash scripts/worker-env/agent-setup.sh`, then `bash scripts/worker-env/agent-pytest.sh -q -rA <files>` on the card's files. Each card's ids are red on the base and green on the task head, and `baseline-diff.py` over files importing the changed code shows no new failure. Hosted CI only confirms by id. After up to five accepted cards, the orchestrator dispatches full `CI` and `Lanes` on `release/18/plan-91` and compares them with the ceiling by `env/baseline-diff.py`. A new or missing id fails the batch; NO-RESULT is never a pass. Env and flaky cards the container cannot reproduce are confirmed in their batch, or by one `tests` and `repeat` dispatch of their own ids where rule 3 needs 20 trials. Only the orchestrator edits the ceiling, and only to remove ids that passed in a hosted batch run.
- **Reviews.** Each batch gets a fresh independent read-only Opus review on the exact batch range, before its cards stay merged. The reviewer checks each change for hiding: a loosened or deleted assertion, a skip, xfail or deselect, a widened deadline, timeout or retry, a stub or default input, ceiling growth, or a deletion without a D5 citation or covering test. Each deletion list gets the D5 check. A finding reverts or reworks its card. Plan review rows: RS1 at most 1 round, final R at most 2 rounds. The orchestrator records rounds used and turns findings into R rows or recorded declines.
- **Check-ins.** Follow [check-in](../../../agent/shared/workstreams/check-in.md) using the table below.
- **Host env (R207, 20 Dec 2026).** Every host sets `OTTO_BOARD_SEND_STORE=$HOME/.local/state/astrid-dispatch/board-send.sqlite3` and `OTTO_BOARD_POSTER=astrid-worker-c954b8f9` before any board command.
- **Merges.** The orchestrator owns [task acceptance](../../../agent/shared/pipeline.md#branches-and-pull-requests). It merges cards into `release/18/plan-91`, reverts any card whose batch shows a new failure, and merges `release/18/main` forward. It opens the plan PR into `release/18/main`. The Lead lands it after RS1 and at each phase's end, each with a by-id CI comparison, and never into `release/17/*`.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | ceiling count and ids cleared; batch run in flight; Release 17 freeze and any queued Release 17 landing or qualification run; held-file list changes; product-bug issues filed | lane done |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for Plan 91 ([who answers for a run](../../../agent/shared/run-contract.md#who-answers-for-a-run)). Without asking, it may: cut and merge forward the plan branch; dispatch hosted runs within the pause rule; ratchet the ceiling down; split or re-route a card; move a card between Phases 1 and 2 as the held-file list changes; and edit Plan 91's records.
- **Execution mode:** direct — the orchestrator holds the manager duties for Plan 91 itself; there is no separate manager.
- **Plan board, Plan 91:** https://github.com/banodoco/astrid-dev/issues/4932
- **Plan boards:** Plan 91's task claims, reservations, receipts and MERGED markers go on its plan board above; lane status stays on #4418. Mailbox #1826 takes no new work.
- **Dispatcher:** `agent-green-orchestrator`. Plans: 91. No cap on open writers and no cap on new starts per tick (owner, 16 Dec 2026).
- **Programmatic dispatch:** on
- **Ember: on**
- **Workers:** one per card on its route (Routes): DeepSeek V4.1 Flash for `N` after the Muse window (R79), GLM-5.4 for `X`, an Opus subagent for `S`.
- **Reviewer:** one fresh independent read-only Opus reviewer per batch and per [review](../../../agent/roles/manager/review.md) row, never an author of the work reviewed.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run); the Lead for cross-lane and release decisions.
- **Owner:** see Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

- **Fifth lane, on Claude:** Plan 91 is back in Release 18 as its own lane. Opus orchestrates, re-measures, sorts causes and reviews every batch for hiding; workers follow the lane's Routes. Release 17's files wait (below), and the old STOP on #1826 is lifted. The owner's words: "Yes, fifth lane now" ([Plan 91 inputs](../../../plans/91-agent-main-green/inputs.md#owner-decisions); owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Claude-hosted routes:** the orchestrator is a Claude Code Opus cloud session in the owner's worker cloud environment, created by the Lead; the owner specs the lane with it before the go. Opus uses Muse Ember 1.1 for the heavy lifting; workers and reviews follow Routes, replacing Sonnet and Opus workers. The owner's words: "Opus for both"; "Opus always uses Muse for the heavy lifting — Ember 1.1" (owner, 12 Dec 2026, [session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Early start:** Release 18 opens while Release 17 is unpublished. This lane lands only into astrid-agent `release/18/plan-91`, then `release/18/main`, never `release/17/*`. It bases on `f7efe996`, merging forward and preserving `release/16/plan-91` at `514499debc902643a03aee3f0ed68b710c5d3ead` and draft #618. Release 17's CI comes first: pause this lane's hosted runs while a Release 17 landing or qualification run is queued, and stop if Release 17's Lead reports contention. When Release 17 publishes, merge `release/17/main` forward and re-measure the affected files (owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Release 17's files wait:** Phase 2 holds any file touched by Release 17's open Plans 38, 121, 63, 09, 94 and 122, or by the dependable and H3 lanes' Agent work. Phase 0 records the list from those plans' open Agent branches against `release/17/main` and their open rows' scopes, refreshed before each batch (owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Product bugs:** a bug found is filed as an issue. A harm-class bug (data, install or update damage, a film that cannot render) goes first to Release 17's Lead on [#2696](https://github.com/banodoco/astrid-dev/issues/2696). Any other goes to Release 18's sweep ([Plan 135](../../../plans/135-release-18-friction-sweep/plan.md)) through the fixes lane's board. Its ids stay visibly red on the ceiling with the issue link under D6 (owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Anti-hiding bar:** unchanged. No loosened assertion, skip, xfail, widened deadline, stub input or growing baseline. A change to an assertion's meaning, a product deadline (D14) or a Runtime release (D8) is the owner's (owner, 24 Nov 2026; restated 12 Dec 2026).
- **Known red:** none ruled yet. Phase 0's ceiling is the lane's known-red list until it is empty.
- **Proof venue — read-only diagnosis cards and integration-marked whole files:** (a) Read-only diagnosis cards (`AG-*d`, `AG-*w`, `AG-WC-reg`, `AG-WC-CA21`, `AG-G1-DARWIN-D1`) carry `nothing is pushed` in Scope and close proof-only via `task close 91 <card> --receipt <comment-url>` once an accepted `#4932` receipt records the exact `release/19/plan-91` base SHA, reproducible failure output (local worker env or hosted `ci.yml`/`lanes.yml`/`focused-proof.yml` log) reproducing the pinned red IDs and any shifted first-failure boundary, and the per-ID `file:line` verdict; never merge diagnosis docstrings or unreviewed fixture edits onto `release/19/plan-91` (run directly via bounded read-only `N` helper after `task claim` until `task_dispatch.py:eligible()` skips `_dev_pushes_nothing(row)`, tracked in [RM#1/8026552365](https://github.com/peteromallet/2nd-Renaissance-Man/issues/1#issuecomment-8026552365)). (b) Naming a `pytestmark = pytest.mark.integration` file whole when it is not in `.github/focused-proof.py`'s `OFFLINE_CPU_INTEGRATION_FILES` or `tests/packs/*/focused-proof.json` is a card-record error owned by the orchestrator: list exact `::node` selectors (triggering `-m ''`) or prove on hosted `lanes.yml` `workflow_dispatch` (release-19-lead, 24 Dec 2026, [#5140/8026241143](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8026241143)).

## Context

- **Decisions and their reasons:** the [infrastructure, green and install scoping](../evidence/scoping/2026-12-12-plans-infra-green-install.md#plan-91-agent-main-green) gives the CI state, collisions and size (55–72 engineering days); the fifth-lane decision supersedes its back-burner advice. [Plan 91 inputs](../../../plans/91-agent-main-green/inputs.md#owner-decisions) hold D1–D15 and the planning evidence. The [AG-0 measurement](../../../plans/91-agent-main-green/evidence/release-15-514499de/README.md) and the [critique](../../../plans/91-agent-main-green/evidence/critique.md) are the method's record.
- **Skills:** [get to green](../../../agent/shared/workstreams/green.md) (mode B), [iterate](../../../agent/shared/workstreams/iterate.md), the [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), the [run contract's routing](../../../agent/shared/run-contract.md#routing-and-bindings), [Deploy Muse Ember workers](../../../agent/roles/dispatcher/ember.md) and the [review workstream](../../../agent/roles/manager/review.md). Plan 91 writes `cluster_failures.py` and `make_wave_c.py`, which belong in `env/` next.

## Cut line and coordination

- **Never slips:** the anti-hiding bar, and a ceiling that only falls. No batch lands new or missing red on `release/18/main`.
- **Moves first:** the long tail and Phase 3 (Wave C rows still open, AG-10 and the final R), carried to a later release with the ceiling still in force. The lane gates nothing in Release 18's qualification.
- **Release 17:** Plan 121 owns the commit-contract repairs in `sync.py` failure handling and `_commit_patch.py` inverse images. AG-A8, AG-B7 and AG-B10 supply failing selectors and verify the joined result after the freeze. Plan 38 owns the custody and host-spawn tests (D3). Plan 09 holds the installer files.
- **Portable generation:** Plan 32 holds the machine-host files: `astrid/core/execution/{generic_host,machine_host,machine_attempts,machine_run,target_provider}.py`, `astrid/sdk/{generation,invocation}.py` and `machine_protocol.py`. A card that needs them (AG-B11 at least) posts its function list on [#4080](https://github.com/banodoco/astrid-dev/issues/4080) and waits for agreement.
- **Fixes:** Plan 135's Agent rows and Plan 30's installer and update rows are the fixes lane's. Overlaps are settled function by function on each other's boards, and the Lead rules disputes.
- **CI:** Release 17's runs first, then the other Release 18 lanes. No fixed cap on hosted runs: dispatch when no `banodoco` Actions job is queued, and pause while a Release 17 job has waited over 5 minutes. The speed-up cards AG-S1 to AG-S3 (24 unit splits, focused-proof fan-out, slow-tail diagnosis) run ahead of fix cards and change no test's selection or assertions (Lead [RULING 7664836679](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7664836679), 13 Dec 2026). Once AG-1 works, every completed `release/18/main` run is also compared with the ceiling (D7).

## Owner only

- Scope, including Plan 39's entry and any change to the support line (D5).
- Money, including any paid runner.
- Required-check settings and branch protection (D4).
- Credentials.
- The plan's reserved calls: D3 and D6 ceiling acceptances, D8's Runtime release, D14's product deadlines, and the go on this brief.

## Launch

The owner personally appointed this thread for recovery and directed eligible work once custody, exclusions and scoped RESUME are verified. No repeat request for appointment. Account for the 137 reported heads, separate cancellations from failed runs and compare failing IDs by job and SHA. Preserve independent Opus reviews and the batch gates. Run the lane's programmatic dispatcher from your own session; start no separate dispatcher session.

Each hour verify what advanced, resolve routine blockers and check the effect. Escalate shared or authority gaps immediately to [the Lead](https://github.com/banodoco/astrid-dev/issues/4341) with evidence and the next UTC check. Continue unaffected work. Retain all other worker, review and spending limits.

**First turn after launch.** Set or reuse your check-in and post STATUS immediately. Supervise the existing batch inventory directly and take its first eligible action. Keep the generic worker timer off. Report a specific hold and next action for any blocked work. Continue eligible work now.

Use this role and brief pointer inside the complete owner launch.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/agent-green.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Supervise the existing list directly.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and this lane's board. Do not keep a second copy here.
