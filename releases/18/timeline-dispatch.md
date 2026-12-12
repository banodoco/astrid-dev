# Timeline dispatch and supervision

[Release 18 build](briefs/timeline-format.md) · [Release 19 integration](../19/briefs/timeline-integration.md) · [Scope PR](https://github.com/banodoco/astrid-dev/pull/4053)

**Owner launch, 12 December 2026.** The shared Codex parent supervises the complete independent Plan 129 build under the [current format Go](briefs/timeline-format.md) and read-only preparation for Plans 130 and 102. This supersedes the earlier hold for that scope only. At most one RS1 and two R rounds per plan. OCD-7 is complete. [D13](../../plans/129-open-creative-documents/inputs.md#owner-decisions) records the public development upstream and the verified free proof route. Only the [Plan 129 Modal exception](briefs/timeline-format.md#standing-rulings) permits spending. No migration or publication. The [native Astra workstream](https://github.com/banodoco/astrid-dev/blob/d2c372aa921f19d5f4414b33388ac9a72d3ff42b/agent/roles/deployer/native-astra.md) was published first.

## One orchestrator and two dispatchers

One Codex parent, `timeline-parent-20261212`, supervises [format #4074](https://github.com/banodoco/astrid-dev/issues/4074) and [integration #4076](https://github.com/banodoco/astrid-dev/issues/4076) separately. The [format deployer #4075](https://github.com/banodoco/astrid-dev/issues/4075) handles reservations after admission. The 15-minute parent schedule is configured. Verify actual wakes separately. Worker timers are conditional on passing the checks below. Keep the integration timer off during preparation.

| Session | Proposed Berlin time | Assignment |
| --- | --- | --- |
| Shared timeline orchestrator | Every 15 minutes | Sign as `timeline-format-orchestrator` and `timeline-integration-orchestrator` on their respective boards. Review both queues, decide exceptions and unblock work each pass. Report meaningful changes and decisions promptly. |
| `timeline-format-deployer-manager` | :00, :10, :20, :30, :40, :50 | Plan 129 only. Own reservations, deliveries and proof intake for the standalone format. |
| `timeline-integration-deployer-manager` | :05, :15, :25, :35, :45, :55 | Plans 130 and 102 only. Sequence shared files and pin the same package and product revisions. |

The two ten-minute schedules are programmatic passes, staggered by five minutes. They add no browser or agent heartbeats. Keep the [parent check-ins](../../agent/shared/workstreams/check-in.md#lane-cadence) separate. A dispatcher may refill available slots during its pass after reconciling receipts. Skip a duplicate wake while its prior pass is live. A stop takes precedence over a stale admission. Do not wait for the hourly report to surface lost work, conflicting reservations or a decision that stops the critical path.

## Model binding and capacity

Until execution transfers, the serving Codex parent uses the following routes. Record these model bindings in the actual [run template](../../agent/shared/run-contract/run.yaml) after verifying availability on the selected host.

| Work | Worker | Handling |
| --- | --- | --- |
| N | `muse-ember-1.1` | Muse Code Standard mode with Contributor mode off. Use the [Ember runner](../../scripts/ember_runner.py) only for an admitted single-repository card on an isolated workspace. |
| X | `gpt-6.3-astra` high | Fresh bounded author with the original scope, assertions and proof. |
| S | `gpt-6.3-astra` xhigh | Fresh bounded author for the named design decision or implementation. |
| RS1 and R | Independent `gpt-6.3-astra` xhigh | The orchestrator starts these reviews within the accepted budget. No author reviews their own work. |

If a model or venue is unavailable, leave the card unclaimed and identify the missing capability. A second Ember failure goes to the orchestrator for an explicit X escalation. Keep the existing branch and attempt history. Route changes never add review rounds.

Three simultaneous disjoint tasks and three starts per pass **per lane across all routes**, subject to lower account, host and provider limits. The CLI counts Ember separately. Compute remaining combined capacity before every claim, including open, in-flight and unresolved stale holders. A zero value for `--free` alone cannot stop Ember. Recheck global capacity and reservations on each claim. Keep one writer per function, including shared manifests and lockfiles. No concurrent work on the same board transition.

### Plan 129 on Claude Code

Apply the [owner ruling](briefs/timeline-format.md#standing-rulings) to new author assignments after the [lane handover](../../agent/shared/workstreams/hand-over-a-lane.md). Verify the named deployer, exclusive reservations, old writer stop and actual worker bindings before the first take. Moving orchestration alone leaves dispatch with its existing parent. Preserve the R19 read-only watch and the separate independent review route.

| Card | Worker | Verify before accepting a result |
| --- | --- | --- |
| N | Muse Ember 1.1 Standard | Existing Ember runner, Contributor off, free window checked at every start |
| X | GLM-5.4 via Modal | One isolated Codex CLI worker using the Modal provider for that process only. Verify the actual model, holder and cost receipt |
| S | Fresh Claude Opus subagent | One bounded card per subagent. Verify Opus and the returned agent ID, then recover that same ID for follow-up |

The [current dispatcher](../../docs/handoffs/2026-12-12-cloud-lane.md) has an Astra-specific X/S path. Never pass GLM or Opus through `--native-astra`. Before using the Claude routes, exclude those cards from the old queue and verify a single authorized claim, isolated checkout, pinned base and exact-head proof returned to the original holder. Hold any unsupported route and report it on [#4074](https://github.com/banodoco/astrid-dev/issues/4074). No fallback or extra queue.

**Modal budget.** The serving deployer tracks one [Plan 129 cap](briefs/timeline-format.md#standing-rulings) on [#4075](https://github.com/banodoco/astrid-dev/issues/4075). Before each X start or retry, reserve its enforceable maximum against the cap less settled charges and all outstanding reservations. Serialize updates by holder and attempt. Reconcile against provider usage before releasing any balance. Carry totals and open reservations through handover. If cost is unknown, the limit cannot be enforced or the remaining balance is insufficient, hold X and report the blocker. Keep independent eligible work moving.

## Activation checklist

1. Re-read main, [start-session](../../agent/shared/workstreams/start-session.md) and the [deployer lane instructions](../../agent/roles/orchestrator/orchestrate-deployer-lane.md). Confirm the owner's exact authorized tranche, Lead, review limits and exclusions. Assign actual session identities. Record a running brief with its go on main before enabling its timer. Preserve any consumed review counts.
2. On the chosen host verify the checkout, pinned Otto, access to the named repositories and boards, exact branches and proof selectors. Confirm Muse Standard-mode authentication using the approved provider configuration and check the [Ember setup](../../agent/roles/deployer/ember.md) on that host. An installed binary or a local credential receipt does not verify provider access, inherited worker identity or billing. Check the current terms before starting. The [run contract](../../agent/shared/run-contract.md#muse-ember-route-for-n) records a free window ending 15 Dec 2026 at 23:59 Pacific. Prevent paid continuation without owner approval.
3. Reconcile existing holders first. Open each lane and deployer mailbox once. Record their links, then use the readiness and claim transitions for each eligible plan. Link the plan boards in the brief. Preserve agreed limits and consumed counts. Refresh task waits from evidence. A row marked waiting stays waiting even after a prerequisite lands.
4. Verify exact source and destination mappings before admitting a card. A records-only result belongs in astrid-dev. For 129 explicitly set the implementation permit to `banodoco/teimlein` and pin the verified `release/18/plan-129` base. Check repository ID `1494226986`, public visibility and free standard hosted CI before dispatch. For 130 and 102 distinguish read dependencies from writable repositories. Name each product base explicitly. Never give a multi-repository write to the single-repository runner.
5. On explicit activation run one supervised pass per ready dispatcher. Verify board receipts, exact worker IDs, claim exclusivity and provider mode before filling the queue. No live conversion, publication, paid execution or product rollout follows from an orchestration go.

## Dispatch and intervention

The programmatic dispatch line selects the worker route. Both lanes still require explicit activation. Follow the [orchestrator check-in](../../agent/roles/orchestrator/orchestrate-deployer-lane.md) after the dispatcher change lands. Use a clean, fast-forwarded main for each pass. Build product changes from the current recorded plan branch and records from astrid-dev main. Pin an exact reviewed base with `base_sha` when required. Reconcile and retest after a tip changes.

For an unexpected blocker, record the repair and its dependencies by progress PR. Add the approved repair to the permit after it lands. Set `first` to that plan/card for the next eligible slot and remove it after admission. Keep a merge or owner decision with the authorized role. A priority hint cannot bypass a wait, review, capacity limit or existing holder.

Use `scripts/task_dispatch.py` only after its separate review and merge. Preview the assigned lane with `--lane timeline-format` or `--lane timeline-integration`. A preview does not authorize execution. For an authorized pass allow only the approved cards, repository and literal paths. Keep one shared state directory and observe the combined limits above. Leave retries, resumed holders and conflicting or missing receipts to the orchestrator.

Before releasing a wait, check each cross-plan closure on main and match the accepted evidence and pins. For an external condition, record `checked by hand (<name>, <date>: <evidence>)` in Depends on only after verification. Clear the corresponding waiting cell to `[ ]` by progress PR. Preserve review counters. Use `task ready <plan>` for review stops and manual checks, then `review start` and `review verdict` with a fresh reviewer and exact ranges. Resolve findings within the agreed rounds before releasing dependents.

A records PR needs green documentation tests and separate inspection of the promised evidence. For a records landing on main retain the original worker READY-PROOF with `--ready-proof`, the green PR-head run, the ruling and the actual landing SHA for review. Resolve the plan completion route before using a direct records landing. Automatic plan completion still expects task merges and a merged plan PR per repository. A worker's READY-PROOF leaves acceptance, merge and closure to the authorized roles. Product work needs an exact focused selector and the agreed hosted proof on its own branch. Split multi-repository writes or return them to the orchestrator.

## First passes

**Release 18.** The investigation, RS1 corrections and comparison are complete. [Owner approval](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7651951585) covers the standalone build. The contract, clock, identity and reference corpus passed the [combined checks](https://github.com/banodoco/teimlein/actions/runs/49030947004) at the [verified plan tip](https://github.com/banodoco/teimlein/tree/20f5a6537f0402b6d1bc69a664514d45ac35d750). Follow the [parallel work agreement](briefs/timeline-format.md#parallel-work-on-text-inspection-and-rendering) for OCD-8, OCD-9a and OCD-10a only. Keep later waits until verified integration. Rejoin for the demo and final review. Never publish without separate approval.

**Release 19.** While 129 runs, prepare the read-only compatibility inventory, sample projects, proposed selectors and external handoffs. Trace one Python and one JavaScript source with two placements, distinct controls and a changed media input. Record inspection, editing, rerendering, stale proxies and undo separately across App and Agent. Check Plans 125, 126 and 128 by installed version. Bring missing control edits back to the owner as explicit coverage gaps. Preparation cannot pass AOT-1. Start AOT-1 alone after the reviewed OCD-12 package and product baseline arrive. Then overlap AOT-2 with TE-1 after the reviewed Plan 100 NF-3 boundary and Plan 106 investigation are verified. Respect the [remaining joins](../../plans/130-adopt-open-timeline-format/integration.md).

## Check-ins

Use one shared parent pointer every 15 minutes. Read both active briefs on main, reconcile each lane separately and use its own sign-off and board. Report cross-lane handoffs and unresolved decisions to the Lead. Verify both actual wake times. Stop a lane’s passes when it pauses or closes.

For Plan 129, apply [the editing and OTIO decision](briefs/timeline-format.md#editing-and-otio) at each handoff. Check the relevant worker scope and proof before dispatch and the actual result before acceptance. At OCD-9c, verify the three interoperability findings before lifting dependent waits.

> Hourly check-in as shared timeline orchestrator: follow agent/shared/workstreams/check-in.md and the Check-ins section of releases/18/timeline-dispatch.md on banodoco/astrid-dev main.

When eligible, the two staggered ten-minute Ember timers invoke the script directly under their respective lane permits. They open no chats and perform no agent check-ins. Each uses its own clean main checkout, the same state directory and shared base clones. Run preflight before enabling a timer. Keep unrelated work moving when another lane needs recovery.


For the Codex parent only, set `"astra_transport": "native"` in each Astra permit. An active Codex parent runs the supervised `--native-astra` pass and handles take/reply through proof. Never schedule an unattended native pass. Confirm the actual model and effort, preserve uncertain work, verify the current destination and exact run, then record the next owner and per-board cursors. Stop author admission at the current brief’s scope limit, and stop the corresponding timer on pause or closure. Retire the shared parent when both scopes finish or the owner stops it.
