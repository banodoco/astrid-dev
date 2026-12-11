# Timeline dispatch on standby

[Release 18 build](briefs/timeline-format.md) · [Release 19 integration](../19/briefs/timeline-integration.md) · [Scope PR](https://github.com/banodoco/astrid-dev/pull/4053)

**Stopped by owner on 11 December 2026.** The scope is merged. Both lanes remain prepared. No active timers, boards, reservations or worker starts. The routing lines in the briefs describe the proposed deployment. Start requires a new owner instruction.

## One orchestrator and two dispatchers

Use one accountable Codex session with a separate mailbox per lane, one dispatcher session per brief and no plan managers. After authorization set these three recurring tasks on a host with the required tools and persistent run records. Keep one scheduler per role. Each invocation resumes its own identity and reads the last processed board comment before acting. Record the schedule ID, next run and first successful STATUS. Disable a lane’s timer on pause or closure and stop the shared timer when neither lane is running.

| Session | Proposed Berlin time | Assignment |
| --- | --- | --- |
| Shared timeline orchestrator | Every 30 minutes at :23 and :53 | Sign as `timeline-format-orchestrator` and `timeline-integration-orchestrator` on their respective boards. Review both queues, decide exceptions and unblock work each pass. Give the owner one combined hourly summary at :53. |
| `timeline-format-deployer-manager` | :00, :10, :20, :30, :40, :50 | Plan 129 only. Own reservations, deliveries and proof intake for the standalone format. |
| `timeline-integration-deployer-manager` | :05, :15, :25, :35, :45, :55 | Plans 130 and 102 only. Sequence shared files and pin the same package and product revisions. |

The two ten-minute schedules are programmatic passes, staggered by five minutes. They add no browser or agent heartbeats. Keep the [30-minute role check-ins](../../agent/shared/workstreams/check-in.md#lane-cadence) separate. A dispatcher may refill available slots during its pass after reconciling receipts. Skip a duplicate wake while its prior pass is live. A stop takes precedence over a stale admission. Do not wait for the hourly report to surface lost work, conflicting reservations or a decision that stops the critical path.

## Model binding and capacity

Record these requested families and proposed effort settings in the actual [run template](../../agent/shared/run-contract/run.yaml) after verifying availability on the selected host.

| Work | Worker | Handling |
| --- | --- | --- |
| N | `muse-ember-1.1` | Muse Code Standard mode with Contributor mode off. Use the [Ember runner](../../scripts/ember_runner.py) only for an admitted single-repository card on an isolated workspace. |
| X | `gpt-6.3-astra` high | Fresh bounded author with the original scope, assertions and proof. |
| S | `gpt-6.3-astra` xhigh | Fresh bounded author for the named design decision or implementation. |
| RS1 and R | Independent `gpt-6.3-astra` xhigh | The orchestrator starts these reviews within the accepted budget. No author reviews their own work. |

If a model or venue is unavailable, leave the card unclaimed and identify the missing capability. A second Ember failure goes to the orchestrator for an explicit X escalation. Keep the existing branch and attempt history. Route changes never add review rounds.

Three simultaneous disjoint tasks and three starts per pass **per lane across both models**, subject to lower account, host and provider limits. The CLI counts Ember separately. Compute remaining combined capacity before every claim, including open, in-flight and unresolved stale holders. A zero value for `--free` alone cannot stop Ember. Recheck global capacity and reservations on each claim. Keep one writer per function, including shared manifests and lockfiles. No concurrent work on the same board transition.

## Activation checklist

1. Re-read main, [start-session](../../agent/shared/workstreams/start-session.md) and the [deployer lane instructions](../../agent/roles/orchestrator/orchestrate-deployer-lane.md). Confirm the owner's exact authorized tranche, Lead, review limits and exclusions. Assign actual session identities. Record a running brief with its go on main before enabling its timer. Preserve any consumed review counts.
2. On the chosen host verify the checkout, pinned Otto, access to the named repositories and boards, exact branches and proof selectors. Confirm Muse Standard-mode authentication using the approved provider configuration and check the [Ember setup](../../agent/roles/deployer/ember.md) on that host. An installed binary or a local credential receipt does not verify provider access, inherited worker identity or billing. Check the current terms before starting. The [run contract](../../agent/shared/run-contract.md#muse-ember-route-for-n) records a free window ending 15 Dec 2026 at 23:59 Pacific. Prevent paid continuation without owner approval.
3. Reconcile existing holders first. Open each lane and deployer mailbox once. Record their links, then use the readiness and claim transitions for each eligible plan. Link the plan boards in the brief. Each proposed review budget is one RS1 and two R rounds, subject to agreement. Refresh task waits from evidence. A row marked waiting stays waiting even after a prerequisite lands.
4. Verify exact source and destination mappings before admitting a card. A records-only result belongs in astrid-dev. For 129 record the independent repository and base at OCD-6 before any implementation. For 130 and 102 distinguish read dependencies from writable repositories. Name each product base explicitly. Never give a multi-repository write to the single-repository runner.
5. On explicit activation run one supervised pass per ready dispatcher. Verify board receipts, exact worker IDs, claim exclusivity and provider mode before filling the queue. No live conversion, publication, paid execution or product rollout follows from an orchestration go.

## Dispatch and intervention

The programmatic dispatch line selects the worker route. Both lanes still require explicit activation. Follow the [orchestrator check-in](../../agent/roles/orchestrator/orchestrate-deployer-lane.md) after the dispatcher change lands. Use a clean, fast-forwarded main for each pass. Build product changes from the current recorded plan branch and records from astrid-dev main. Pin an exact reviewed base with `base_sha` when required. Reconcile and retest after a tip changes.

For an unexpected blocker, record the repair and its dependencies by progress PR. Add the approved repair to the permit after it lands. Set `first` to that plan/card for the next eligible slot and remove it after admission. Keep a merge or owner decision with the authorized role. A priority hint cannot bypass a wait, review, capacity limit or existing holder.

Use `scripts/task_dispatch.py` only after its separate review and merge. Preview the assigned lane with `--lane timeline-format` or `--lane timeline-integration`. A preview does not authorize execution. For an authorized pass allow only the approved cards, repository and literal paths. Keep one shared state directory and observe the combined limits above. Leave retries, resumed holders and conflicting or missing receipts to the orchestrator.

Before releasing a wait, check each cross-plan closure on main and match the accepted evidence and pins. For an external condition, record `checked by hand (<name>, <date>: <evidence>)` in Depends on only after verification. Clear the corresponding waiting cell to `[ ]` by progress PR. Preserve review counters. Use `task ready <plan>` for review stops and manual checks, then `review start` and `review verdict` with a fresh reviewer and exact ranges. Resolve findings within the agreed rounds before releasing dependents.

A records PR needs green documentation tests and separate inspection of the promised evidence. For a records landing on main retain the original worker READY-PROOF with `--ready-proof`, the green PR-head run, the ruling and the actual landing SHA for review. Resolve the plan completion route before using a direct records landing. Automatic plan completion still expects task merges and a merged plan PR per repository. A worker's READY-PROOF leaves acceptance, merge and closure to the authorized roles. Product work needs an exact focused selector and the agreed hosted proof on its own branch. Split multi-repository writes or return them to the orchestrator.

## First passes

**Release 18.** Run OCD-1 alone after design authorization. Inventory source pins, original ownership, tests and installed evidence separately. Trace one shot through the sheet, edit provider and compositor. Keep product checkouts read-only. Confirm the proposed evidence file in each card before dispatch. After acceptance split OCD-2 (Astra), OCD-3 (Ember) and OCD-4 (Astra) across disjoint evidence files. Rejoin for OCD-2a and OCD-5. Hold implementation at the v0 decision.

**Release 19.** While 129 runs, prepare the read-only compatibility inventory, sample projects, proposed selectors and external handoffs. Trace one Python and one JavaScript source with two placements, distinct controls and a changed media input. Record inspection, editing, rerendering, stale proxies and undo separately across App and Agent. Check Plans 125, 126 and 128 by installed version. Bring missing control edits back to the owner as explicit coverage gaps. Preparation cannot pass AOT-1. Start AOT-1 alone after the reviewed OCD-12 package and product baseline arrive. Then overlap AOT-2 with TE-1 after the reviewed Plan 100 NF-3 boundary and Plan 106 investigation are verified. Respect the [remaining joins](../../plans/130-adopt-open-timeline-format/integration.md).

## Scheduler prompts to use after authorization

**Shared orchestrator**

> Read both timeline briefs from banodoco/astrid-dev main. Work only on running lanes with recorded owner go. Reconcile task pulse over the last hour, held cards, proofs, decisions, failures and branches. Resolve or escalate every blocked card. Update authorized readiness records, assign independent reviews and verify the 129 to 130 to 102 handoffs. Post a short STATUS for each active lane every pass. Once an hour give the owner a combined report of closed work, running tasks by actual model, open capacity, blockers, next dispatch and decisions needed. Pause on a stop instruction. Never claim product success from planning evidence.

**Each dispatcher uses its own lane and session from the table**

> Read the assigned brief from main. Exit before claiming anything unless the lane is running, its go covers this work and this session is the named deployer. Reconcile held work and outstanding deliveries before considering new starts. Use task ready with the lane and actual spare capacity. Confirm dependencies, review status, eligible repositories, branch head, model availability and combined capacity. Reserve once, verify the reservation, start one bounded worker and record its actual identity and base. Collect exact proof and relay exceptions to the orchestrator. Never advance past a review stop or substitute models silently. Record starts, holds, failures and remaining slots. Stop on pause or closure.
