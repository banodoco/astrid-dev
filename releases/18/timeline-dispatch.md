# Timeline dispatch and supervision

[Release 18 build](briefs/timeline-format.md) · [Release 19 integration](../19/briefs/timeline-integration.md) · [Scope PR](https://github.com/banodoco/astrid-dev/pull/4053)

**Release 18 is paused.** The [release ruling](../18.md#rulings) overrides the 12 December launch. The owner authorized Plan 129 through OCD-12 and read-only preparation for 130 and 102. On 13 December the Lead moved 12 and 17 to timeline-format under owner delegation. The [lane brief](briefs/timeline-format.md#standing-rulings) separates their Agent permissions and GLM accounting from 129’s independent [public development upstream](../../plans/129-open-creative-documents/inputs.md#owner-decisions). No migration or publication.

## Supervision and dispatcher custody

Claude Code `session_011EzfW1MVLxeEpteTpQCJqb` owns [format #4074](https://github.com/banodoco/astrid-dev/issues/4074) and read-only [integration #4076](https://github.com/banodoco/astrid-dev/issues/4076). The owner moved the remaining preparation and stopped the Codex reminder on 13 December at 01:59:57 UTC. See the [R19 handover](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-7664048304). Keep separate board cursors. The proposed Codex Terra handover moves R18 orchestration only once verified. Leave the R19 watch with the incumbent and its dispatcher off. The existing [R18 dispatcher](https://github.com/banodoco/astrid-dev/issues/4075) retains custody unless separately transferred. No R18 schedule runs during the pause.

| Session | Proposed Berlin time | Assignment |
| --- | --- | --- |
| Assigned orchestrators | Hourly for Release 18 when authorized. Preserve the separate Release 19 watch. | Sign as `timeline-format-orchestrator` for R18 and `timeline-integration-orchestrator` for the separate read-only R19 watch. |
| `timeline-format-deployer-manager` | :00, :10, :20, :30, :40, :50 | Plans 129, 12 and 17. Own reservations, deliveries and proof intake on #4084, #4088 and #4090 respectively. Preserve 129’s final receipt. |
| `timeline-integration-deployer-manager` | :05, :15, :25, :35, :45, :55 | Off during preparation. Plans 130 and 102 need separate activation. |

The two ten-minute schedules are programmatic passes, staggered by five minutes. They add no browser or agent heartbeats. Keep the [parent check-ins](../../agent/shared/workstreams/check-in.md#lane-cadence) separate. A dispatcher may refill available slots during its pass after reconciling receipts. Skip a duplicate wake while its prior pass is live. A stop takes precedence over a stale admission. Do not wait for the hourly report to surface lost work, conflicting reservations or a decision that stops the critical path.

## Model binding and capacity

Use the [plan-specific rulings](briefs/timeline-format.md#standing-rulings). Plans 12 and 17 each allow one final review. Plan 129 used its one RS1 and both R rounds. Use a fresh independent read-only Opus reviewer for each authorized review. R19 has no active worker or review route.

If a model or venue is unavailable, leave the card unclaimed and identify the missing capability. A second Ember failure goes to the orchestrator for an explicit X escalation. Keep the existing branch and attempt history. Route changes never add review rounds.

Three simultaneous disjoint tasks and three starts per pass **per lane across all routes**, subject to lower account, host and provider limits. Count Ember, other authors and unresolved holders together across all three R18 plans before each claim. Stop admissions at the scheduler as well as the queue when paused. Recheck global capacity and reservations on each claim. Keep one writer per function, including shared manifests and lockfiles. No concurrent work on the same board transition.

### Plans 12 and 17 on Agent

Use the [Agent ruling](briefs/timeline-format.md#standing-rulings) and verify each approved author binding before admission. Preserve a separate uncapped GLM ledger for 12 and 17 on #4075, reserving USD 10 per attempt and reconciling actual charges. Never draw on 129’s balance. Check Agent access, `release/18/plan-12` and `release/18/plan-17` and their respective `task/12/*` and `task/17/*` branches. Refer the network-block proof exception to the orchestrator for replay. The hosted by-ID comparison and Lead-controlled merges remain required.

### Plan 129 on Claude Code

Apply the [owner ruling](briefs/timeline-format.md#standing-rulings) to new author assignments after the [lane handover](../../agent/shared/workstreams/hand-over-a-lane.md). Verify the named deployer, exclusive reservations, old writer stop and actual worker bindings before the first take. Moving orchestration alone leaves dispatch with its existing parent. Preserve the R19 read-only watch and the separate independent review route.

| Card | Worker | Verify before accepting a result |
| --- | --- | --- |
| N | Muse Ember 1.1 Standard | Existing Ember runner, Contributor off, free window checked at every start |
| X | GLM-5.4 via Modal | Run one isolated attempt through oh-my-pi with `scripts/glm_runner.py` and reserve USD 10. Verify the actual model, holder and cost receipt |
| S | Fresh Claude Opus subagent | One bounded card per subagent. Verify Opus and the returned agent ID, then recover that same ID for follow-up |

Use [explicit X and S bindings](../../docs/task-dispatch.md#bind-x-and-s-per-route) only where the approved transport, exact model, effort and accounting are supported. Never pass GLM or Opus through `--native-astra`. Verify one authorized claim, isolated checkout, pinned base and exact-head proof returned to the original holder. Hold any unsupported route and report it on [#4074](https://github.com/banodoco/astrid-dev/issues/4074). No fallback or extra queue.

**Plan 129 Modal budget (USD 1,000 cumulative).** The serving deployer tracks one [Plan 129 cap](briefs/timeline-format.md#standing-rulings) on [#4075](https://github.com/banodoco/astrid-dev/issues/4075). Before each X start or retry, reserve its enforceable maximum against the cap less settled charges and all outstanding reservations. Serialize updates by holder and attempt. Reconcile against provider usage before releasing any balance. Carry totals and open reservations through handover. If cost is unknown, the limit cannot be enforced or the remaining balance is insufficient, hold X and report the blocker. Keep independent eligible work moving.

## Activation checklist

1. Re-read main, [start-session](../../agent/shared/workstreams/start-session.md) and the [deployer lane instructions](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md). Confirm the owner's exact authorized tranche, Lead, review limits and exclusions. Confirm the Lead’s registration of actual session identities, owner launch, applicable RESUME and [lane recovery](briefs/timeline-format.md#recovery). Record a running brief with its go on main before enabling its timer. Preserve any consumed review counts.
2. On the chosen host verify the checkout, pinned Otto, access to the named repositories and boards, exact branches and proof selectors. Confirm Muse Standard-mode authentication using the approved provider configuration and check the [Ember setup](../../agent/roles/dispatcher/ember.md) on that host. An installed binary or a local credential receipt does not verify provider access, inherited worker identity or billing. Check the current terms before starting. The [run contract](../../agent/shared/run-contract.md#muse-ember-route-for-n) records a free window ending 15 Dec 2026 at 23:59 Pacific. Allow the full 45-minute grant before expiry. Prevent paid continuation without owner approval.
3. Reconcile existing holders, checks and receipts on both hosts first. Verify that only timeline-format covers 12 and 17 and that portable-generation has no surviving writer or grant for either. Refresh the permit against the current brief. Use existing boards. Preserve agreed limits and consumed counts. Refresh task waits from evidence. A row marked waiting stays waiting even after a prerequisite lands.
4. Verify exact source and destination mappings before admitting a card. A records-only result belongs in astrid-dev. For 129 preserve the verified `banodoco/teimlein` candidate on `release/18/plan-129`, repository ID `1494226986`, public visibility and free standard hosted CI evidence. For 130 and 102 distinguish read dependencies from writable repositories. Name each product base explicitly. Never give a multi-repository write to the single-repository runner.
5. On explicit activation run one supervised pass per ready dispatcher. Verify board receipts, exact worker IDs, claim exclusivity and provider mode before filling the queue. No live conversion, publication, paid execution or product rollout follows from an orchestration go.

## Dispatch and intervention

The programmatic dispatch line selects the dispatch mode. Each lane needs separate authority. Follow the [orchestrator check-in](../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) for each authorized pass. Use a clean, fast-forwarded main for each pass. Build product changes from the current recorded plan branch and records from astrid-dev main. Pin an exact reviewed base with `base_sha` when required. Reconcile and retest after a tip changes.

For an unexpected blocker, record the repair and its dependencies by progress PR. Add the approved repair to the permit after it lands. Set `first` to that plan/card for the next eligible slot and remove it after admission. Keep a merge or owner decision with the authorized role. A priority hint cannot bypass a wait, review, capacity limit or existing holder.

Use `scripts/task_dispatch.py` to preview the assigned lane with `--lane timeline-format` or `--lane timeline-integration`. A preview does not authorize execution. For an authorized pass allow only the approved cards, repository and literal paths. Keep one shared state directory and observe the combined limits above. Leave retries, resumed holders and conflicting or missing receipts to the orchestrator.

Before releasing a wait, check each cross-plan closure on main and match the accepted evidence and pins. For an external condition, record `checked by hand (<name>, <date>: <evidence>)` in Depends on only after verification. Clear the corresponding waiting cell to `[ ]` by progress PR. Preserve review counters. Use `task ready <plan>` for review stops and manual checks, then `review start` and `review verdict` with a fresh reviewer and exact ranges. Resolve findings within the agreed rounds before releasing dependents.

A records PR needs green documentation tests and separate inspection of the promised evidence. For a records landing on main retain the original worker READY-PROOF with `--ready-proof`, the green PR-head run, the ruling and the actual landing SHA for review. Resolve the plan completion route before using a direct records landing. Automatic plan completion still expects task merges and a merged plan PR per repository. A worker's READY-PROOF leaves acceptance, merge and closure to the authorized roles. Product work needs an exact focused selector and the agreed hosted proof on its own branch. Split multi-repository writes or return them to the orchestrator.

## First passes

**Release 18.** After authorization, [recover the parked E1 proof](briefs/timeline-format.md#recovery) first. Check all landing, replay and custody conditions before lifting waits. Hold 17 through W4. Reconcile 129’s final handoff without restarting its queue.

**Release 19.** Prepare the read-only compatibility inventory, sample projects, proposed selectors and external handoffs. Trace one Python and one JavaScript source with two placements, distinct controls and a changed media input. Record inspection, editing, rerendering, stale proxies and undo separately across App and Agent. Check Plans 125, 126 and 128 by installed version. Bring missing control edits back to the owner as explicit coverage gaps. Preparation cannot pass AOT-1. Start AOT-1 alone only after separate owner authorization, the reviewed OCD-12 package and the product baseline. Then overlap AOT-2 with TE-1 after the reviewed Plan 100 NF-3 boundary and Plan 106 investigation are verified. Respect the [remaining joins](../../plans/130-adopt-open-timeline-format/integration.md).

## Check-ins

Use one check-in per authorized duty at the cadence above. During handover verify which reminders, pending wakes and manual passes belong to each role. Preserve the incumbent’s read-only R19 watch. Verify the outgoing R18 duty stopped and the replacement’s first STATUS and next wake after launch. Do not duplicate timers. Report cross-lane handoffs and unresolved decisions to the Lead. Stop a lane’s passes when it pauses or closes.

For Plan 129 preserve [the editing and OTIO decision](briefs/timeline-format.md#editing-and-otio) and the three OCD-9c interoperability findings with the accepted package.

Use a clean main checkout per authorized controller and preserve the serving dispatcher’s shared state directory and base clones. Run preflight before enabling a timer. Native handoffs require a live supervising parent. No unattended native launches.
