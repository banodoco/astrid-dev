# Inputs — Recorded boundaries and an offline generation harness

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — Release 17 scope as recorded in D1 (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)). The owner asked on 12 Nov that "the updated plan is on main" after asking whether this structural work was set for the next release and captured as a project; that recorded the plan before the Release 17 decision.

**Prior art:**
- [structural-runpod-design.md](../../releases/13/structural-runpod-design.md) (12 Nov, 01:45 UTC) is the design this plan completes.
  - Its §1 traces six paid-run failures to one mechanism: a typed fact flattened at a boundary that tests faked with shapes RunPod never returns.
  - Its §5 (piece B) defines the recording, scrubbing and replay rules.
  - Its §7 (piece D1) defines the harness.
- Already built in the Release 13 rehearsal: s1–s3 (`ad7723a8`, `ae0f284d`, `c474563d`, `4696668d`), the reason slice C1, the provider gate `f0535fef`. `tests/providers/test_provider_contract.py` exists, but there is no `tests/providers/recorded.py` loader.
- 12 Nov live evidence (Release 13 decision log on branch [`r13-progress/decision-log`](https://github.com/banodoco/astrid-dev/blob/r13-progress/decision-log/releases/13/decisions.md), entries 12:41 to 13:00 UTC; it reaches `main` with the Release 13 record):
  - **Rejected failure publication:** a project task's failure with an empty log was refused. Runtime `runtime_protocol/service.py:9294-9321` treats an existing ownerless object as unproven even when its inline bytes are hash-verified. The Agent's `generic_host.py` reconcile loop (about 11590) then replayed the rejected `fail` forever, holding the GPU reservation and the executor's slot.
  - **Silent CLI:** `astrid/sdk/invocation.py:_runpod_generation_policy` read `task["spec"]["inputs"]`; the Runtime returns `spec.spec.inputs`. The fixture at `tests/packs/runpod/test_pack_actions.py:336` used the flat shape.
  - **Hidden wait reason:** the Runtime `_claim_task` reports only the first blocker (`store.py` about 4392-4419), so `insufficient_storage` hid the held slot.
- `tests/integrations/test_remote_machine_cpu.py -m integration` fails 24 of 25 tests on the unchanged base `b306b2be` with `ASTRID_RUNTIME_CHECKOUT` set ("target status task failed"); without it, 24 setup errors. Diagnosed 12 Nov: it is not environmental. Every failure is the same rejected publication: `runpod.setup` runs with no project and settles empty logs, then `runpod.status` under a project publishes the same empty-log digest inline and the Runtime refuses it (`service.py:9297-9321`). Agent `83eaa2402` (declared logs as task outputs, 12 Nov) introduced the trigger; stubbing `_log_outputs` makes the first test pass. CI has never run this file: Agent `main` lacks it, and the int/32 lanes run (42806140544) died in setup. So this journey, one of the integration tests that run the real Runtime, would have caught the 12 Nov stuck-task bug offline had it run anywhere. Evidence is manager execution, not code inspection: the 24/25 result on `b306b2be` with `ASTRID_RUNTIME_CHECKOUT` at `42ae24af`, the `_log_outputs` stub rerun, and the CI runs cited; the commands are in the decision log.
- Related plans:
  - [Plan 39](../39-green-mains/plan.md) (paused) owns CI greenness in general;
  - [Plan 34](../34-real-gpu-proof/plan.md) owns live GPU proof;
  - [Plan 40](../40-machine-lifetime-controls/plan.md) owns machine retention, and its deferred item "a provider-side or pod-side cap that holds when no host runs" is the prerequisite for retaining machines across a host restart.

**Approach:** Build on what exists:
- the CPU journey, which already runs the real Runtime;
- the four RunPod recordings and their loader in `tests/providers/`;
- the journey's existing stock, killed-pod, cancellation and receipt tests.

Alternatives considered:
- **(a)** Keep fixing each boundary bug as found. Cheapest now, but every 11–12 Nov boundary bug was found only on a paid pod.
- **(b)** A full simulator of RunPod and the Runtime. Larger, and it drifts like hand-written fakes do.
- **(c)** Contract tests against live services in CI. Needs credentials and paid pods.
- **(d)** A replaying Runtime fake. Not needed while the real Runtime runs in the journey.

Recorded RunPod shapes, plus the real Runtime in a runnable journey, is the smallest approach that ties tests to real shapes.

**Challenge:** Reviewed — recorded in [References](./inputs.md#references): required for a cross-repository contract; an independent critic (Codex Astra, 12 Nov; read-only, checked claims against the Agent, Runtime and in-flight diffs) returned ACCEPT WITH CHANGES.
- **Accepted:**
  - fold the terminal-state contract into the matrix's expected-outcome table; it adds no semantics;
  - drop the silent-loop lint (a separate enforcement project);
  - extend the existing recordings and loader instead of new ones;
  - use the real Runtime, with no replaying Runtime fake;
  - assign the fixture ratchet to RB-2; drop engine recordings to follow-ups;
  - enumerate the coverage instead of "every boundary";
  - storage and slot rows unblock before asserting; kept machines end idle or stale;
  - fix the conftest path; coordinate with Plan 39;
  - RB-1 needs the inline-proof fix, not reconciliation alone;
  - list exact fixtures; RB-4 depends on RB-3;
  - D2 is inherited from Plan 40, not pending;
  - "committed phase 2" becomes "candidate follow-ups";
  - correct the "only test" claim and the decision-log link;
  - name the in-flight donors as uncommitted.
- **Not taken:** status stays `queued`, which is the catalog's state for a recorded, not-started plan; it grants no authority.

**Proof and limits:** See [plan.md](plan.md#completion). The matrix proves behaviour only against recorded shapes. Shapes the services have never returned are not covered, so recordings must be refreshed when a provider or Runtime changes, and the ratchet makes a missing recording a test failure, not a silent pass.

**Review rounds:** Recommend one round at the end (S route): the matrix pins user-visible end states across two repositories. No review stop: no new contract is designed here.

**Run start:** Pending — out of Release 18 and not started (owner, 12 Dec 2026). Its Release 17 [green brief](../../releases/17/briefs/green.md) is retired, and nothing runs until a later release places the plan and its owner gives a go.

## Owner decisions

- **D1. Placement.**
  - Options:
    - **(a)** The whole plan inside Release 13, before its gate. About 4–5 worker-days; the candidate slips.
    - **(b)** RB-1 (the journey on the offline CPU harness) plus minimal regressions in Release 17; RB-2 to RB-4 (strict replay, ratchet, full matrix) follow, moving to Release 18 first if time is short.
    - **(c)** All after Release 13.
  - **Decided, refreshed for Release 17 (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):** option (b)'s shape. The 12 Nov bugs would have been caught by the journey alone.
- **D2. Release 13 follow-ups (13 Nov).** Add RB-5 to RB-13 to this plan as the post-Release-13 work, and mark the "real pod agent and no-op CPU engine" follow-up superseded.
  - Options: **(a)** accept as written; **(b)** accept the dry-pod rows only and keep the lease rows with the machines plan; **(c)** decline.
  - **Recommendation: (a).** The rows are copied from two plans that already name their scope and proof.
  - **Approved by the owner, 16 Nov 2026**, on the pull request that adds these rows. Answer: (a), accept as written.
- **Inherited, not pending:** machines are released on host shutdown or restart (Plan 40 D12; D13 keeps it). Keeping them needs Plan 40's deferred pod-side cap.

## 13 Nov 2026: Release 13 follow-ups

**Where this came from.** Release 13's live runs failed on declarations (a music template with four null model digests; the SFX requirement rendered differently on the pod than on the host) and on a paid job killed by a host that could not hear the Runtime for one lease while the Runtime still held it. Two plans came out of that and each ends with work after Release 13:
- the [dry-pod plan](https://github.com/banodoco/astrid-dev/blob/r13-progress/decision-log/releases/13/briefs/dry-pod-plan.md), section 3, "After R13": tasks DP-4 to DP-9, now RB-5 to RB-10;
- the [lease-liveness plan](https://github.com/banodoco/astrid-dev/blob/r13-progress/decision-log/releases/13/briefs/lease-liveness/plan.md), section 4: T6 and the fault-matrix, lint and timing items, now RB-11 to RB-13.

Both are on the branch `r13-progress/decision-log` and reach `main` with the Release 13 record. Their Astra reviews:
- dry-pod: one Astra run at high effort, verdict "reject as written" on the first draft; the plan is the revision and has had no second review. The Luna helper spawns are unverified;
- lease-liveness: Astra's report (`astra-report.md` in that folder) is the source of its facts. Nothing in it was run live.

**What changes in this plan.**
- The candidate follow-up "a real pod agent and a no-op CPU engine" is superseded by RB-5 to RB-10 (dry-pod plan §3); RB-1 to RB-4 are unchanged.
- RB-12 extends RB-4's matrix and promotes the silent-wait lint, which the earlier challenge dropped from this plan, to a commitment for abort sites only, as the lease plan asks.
- The Release 13 slices of both plans (DP-1 to DP-3, T1 to T5) are not rows here; RB-5, RB-6 and RB-11 depend on them.
- Route, owner lane, scope, dependencies and proof are copied from the source plans. Where a source gives none (RB-11 route, RB-12 and RB-13 proof files) the row says so.

**Owner decision:** D2 approved by the owner on 16 Nov 2026 (see [Owner decisions](#owner-decisions)).

## Source identities

- **Agent:** Release 13 rehearsal `scratch/r13-rehearsal` at `dd5bc82236b59e8bcbd1662e8886552d45cda731`.
  - Committed donor: `r13/keep-warm` `d072cf5da8ad271cfa281e52e78c2dfb7346829a`.
  - In-flight donors that are still uncommitted working-tree diffs at writing: `r13/terminal-reconcile`, `r13/cli-wait-visibility`.
- **Runtime:** `42ae24aff8d2cb854f874ce134161077a3ba3641`, plus the in-flight, uncommitted `r13/inline-output-proof`.
- **runpod-lifecycle:** `f2948817eeb94af8dee76be21f6d673724f1606e`.
- **VibeComfy:** `c7a47e36d6fe27518c438ddaf911ae261dbc5693`.
- **Destination:** Agent and Runtime `main` through the Release 13 or a later candidate, per D1.
- **Each task card records its exact base and donor SHAs at dispatch.**

## References

- [Release 13 structural design](../../releases/13/structural-runpod-design.md)
- Release 13 decision log: branch `r13-progress/decision-log`
- Critique: manager scratch `briefs/wave3/critique-plan50.log` (12 Nov)
