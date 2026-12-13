# Hand one Astrid lane to Claude Code Cloud

**Proposed setup, 12 December 2026.** In this example the owner selects Claude Sonnet for one lane. Verify the current registration before opening a session. The current Lead still runs the release. Sonnet will decide priorities, clear dependencies, assess proof, answer requests and escalate exceptions. The existing dispatch parent keeps execution until an authorized replacement has passed its own handover.

Start with [Hand over a lane](../../agent/shared/workstreams/hand-over-a-lane.md). Use this sheet for the specific Cloud setup. The blank fields below belong in the lane's records. Nothing in this packet grants a launch, changes a hold or extends a budget.

## 1. Prepare the record with the serving Lead

Copy the actual active brief path from the release. An older release directory may still hold the active brief. Resolve differences between the brief, the latest rulings and the deployer's plan list before selecting cards.

| Record | Fill from current evidence |
| --- | --- |
| Release, lane and current main SHA | … |
| Brief path, scope, exclusions, owner go and holds | … |
| Lead, lane and plan board URLs, latest cursors | … |
| Source and Cloud sessions, hosts and sign-offs | … |
| Duties moving, staying or held | … |
| Dispatch mode, named parent, authorized plans, capacity and shared state owner | … |
| Check-in depths, schedules, time zones, stop condition and rollback owner | … |
| Approved model bindings, spend cap, remaining budget, expiry and review allowance | … |
| Last signed events, outstanding replies and owner decisions with UTC deadlines | … |

### Choose who starts the workers

**Preferred for a dedicated lane.** Sonnet drives the lane and acts as its named deployer on Cloud after both duties are approved and transferred. Record the same session in both roles, with explicit plans, caps, exceptions and check-in responsibilities. One parent owns takes, replies and recovery. No second dispatcher timer covers those cards. Keep independent review separate.

**For a shared dispatcher.** Move orchestration alone. Sonnet makes decisions and addresses the serving parent on the board. The parent stays with all overlapping scopes and the authoritative ledger. If Cloud already holds the duty, reconcile the existing session and skip duplicate setup.

**Existing example.** The [Core brief](https://github.com/banodoco/astrid-dev/blob/34c56bc70ec3ac34814b3277129960c237880935/releases/17/briefs/core.md) records a Cloud orchestrator doing both jobs. Use it for role structure only. The [R17 route table at that revision](https://github.com/banodoco/astrid-dev/blob/34c56bc70ec3ac34814b3277129960c237880935/releases/17.md#release-17-worker-routes) still names Astra for X/S. Reconcile conflicting or older records with the serving Lead before using this profile.

## 2. Record this lane’s proposed bindings

| Duty | Requested route | Evidence needed before use |
| --- | --- | --- |
| Orchestration | Claude Sonnet in Claude Code Cloud | Confirm the selected Sonnet model, session identity, board access and scheduled wake. Keep the parent on Sonnet. |
| N — normal and ordinary hard | Muse Ember Standard with Contributor off | Confirm Ember enabled, Meta access, usage window, cost and shared capacity. |
| X — extra hard | GLM-5.4 via Modal | Confirm the approved endpoint, exact model, supervised runner and proof return in the worker context. |
| S — super hard | Fresh native Claude Opus subagent | Confirm the Cloud parent can select and verify Opus, delegate one bounded card and recover its result. |

Record resolved IDs, supported efforts and authorization in the run's bindings and the lane brief. Keep taste and independent review on their separately approved routes. An author cannot review their own work. Do not copy R17's budget into another lane.

**Current dispatch limit.** Astrid's [dispatcher](../../docs/task-dispatch.md) supports Ember for N and Astra for X/S. Its native handoff is specific to Codex. Changing a model name or passing GLM or Opus through `--native-astra` will not implement this profile. Never start a second runner for a card that the dispatcher can still take.

If X/S lack an approved path, Sonnet gives the Lead a precise request. Name the affected cards, proposed parent, allowed models, budget, exclusions from the existing queue, reservation owner, recovery path and rollback. Require a supported path with exclusive claim, isolated checkout, matching base, exact-head proof and a single result recorded against the original holder. Until then hold those new starts. Continue independent authorized work through the existing parent.

Configure `META_API_KEY` and `MODAL_PROXY_TOKEN` only in the approved worker environment. Keep the Modal endpoint scoped to the GLM worker. Use the Cloud session's authorized Claude access for Sonnet and Opus. Never copy secrets, session files or login stores into this packet, board posts or the repository.

## 3. Give the incoming session this standby prompt

Use a fresh Sonnet session with the repo and the linked workstream. Replace the angle-bracket fields. This is a read-only preparation request.

```text
Prepare to take over only <lane> on release <number> as Claude Sonnet in Claude Code Cloud. Remain on standby. Read agent/shared/workstreams/hand-over-a-lane.md, the live release, <active brief path>, the orchestrator role, current rulings and the source HANDOVER at <link>. Preserve owner stops. Leave the Lead, other lanes and incumbent dispatch parent in place.

Before cutover, fill the standby comparison in docs/handoffs/lane-transfer-records.md. Match the incumbent’s dated receipts and next decision against the zero-worker preview. List every difference and hold the affected duty until explained. Return to me a comparison of the source and destination, including each duty's actual owner, outstanding claims, unanswered decisions, missing evidence, routes, costs and the first safe decision. For each gap give the responsible actor, action and next UTC check. Report what cannot be independently verified. Do not post, schedule, claim, launch, resume, push, spend or change any record. Wait for the owner's formal launch.
```

## 4. Cut over and drive the lane

1. Follow the [source and acceptance forms](lane-transfer-records.md). Require proof the old lane writer has stopped, the approved brief on main names the successor, and the original parent is accounted for. A shared parent stays on the serving host.
2. The owner sends the filled [launch template](../../agent/shared/workstreams/start-session.md#procedure) personally only after those checks pass. Recheck the [current launch instructions](../../agent/shared/workstreams/start-session.md) for drift. Keep the profile in the brief, outside the launch line.
3. Sonnet sets its check-ins from the live brief and addresses its first STATUS to the Lead before taking decisions. Review the oldest unanswered request and any late proof first. Reconcile held and free cards with actual capacity. For each independent eligible card, dispatch once if you hold that duty, or instruct the serving parent once. Match the return to the original holder before accepting proof. Escalate a dependency that leaves a slot idle with a concrete next action, owner and UTC deadline.
4. Verify each wake and the next scheduled pass. After a restart, recover the last cursors, active jobs, unconsumed replies and exact proof from durable records. Check the surviving schedules before creating any. If anything disagrees, hold that scope and reconcile both hosts. Record partial transfer until verified.
