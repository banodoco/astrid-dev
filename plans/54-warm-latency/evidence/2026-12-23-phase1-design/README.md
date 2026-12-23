# Plan 54 SP-2 — Phase 1 design: the resident execution boundary on a rented machine

[Plan](../../plan.md) · [Inputs](../../inputs.md#planning-evidence) · [Tasks](../../tasks.md) · [Round 0](../2026-12-08-h3-remote-round0/README.md)

Card **SP-2** (`tasks.md`): which execution boundary stays resident (D8); what the per-job reset is for and whether it can be per claim or skipped when clean; admission and reconciliation by an idempotent request key; what completes before success is reported; cancellation; a second admission while one runs; a crash of the warm executor. This is a design note; it contains no product code and changes none.

Every claim below carries a `path:symbol` or `path:line` from **astrid-agent `release/19/plan-54` at `2d9654f22`**, or is marked estimate/inference. Where a line number drifts from the pack's Release 13 numbering (`f948327b3f89` / `ee14644a4`), the symbol is authoritative.

## D8 — which execution boundary on the machine stays resident

**Ruling: shape A — a kept-warm job runner (a supervised child process) beside today's direct execution.** The machine's Runtime host stays the one admission and settlement authority; the runner is a capability it launches, exactly as the Wan adapter is today, not a second custodian.

The three shapes named in [plan.md](../../plan.md) ("Existing work and decision") and their fatal facts:

- **(A) A kept-warm job runner beside today's direct execution.** *Chosen.* Astrid already has this pattern running: the host keeps a managed child process warm between settled tasks and states exactly what idle release does to it — `astrid/core/execution/generic_host.py:_WARM_SESSION_ADAPTERS` (`:1088`, `_ManagedWanChildAdapter: "child process ended"`), resolved by `_warm_session` (`:7031`) and spawned per capability by the dedicated-child launcher (`:10754`). Phase 1 adds a generation adapter beside the Wan one. No new port, no lifecycle change, no second custodian.
- **(B) The machine's Runtime host with a reset that preserves it.** *Rejected.* Today's pod job does not run the generation through the pod's Runtime at all: it runs in the shell job's own process — `astrid/core/generation/local_job.py:run_job` (`:79`) executing in-process, driven by `astrid/packs/vibecomfy/local_job.py:252` calling `preparation.prepare(...)`. Worse, the reset *replaces the Runtime owner and rotates its credentials* (`astrid/packs/runpod/pod_reset.py:reset` `:286`; "Replacement rotates credentials" `:325`), so nothing kept warm under that Runtime survives a job. B is therefore a custody change and a new integration at once; it is what the stopped note proposed and the review stopped.
- **(C) A new supervised service on its own port.** *Rejected.* The engine endpoint addresses one port — `astrid/core/generation/engine_endpoint.py:346` binds the session to `http://127.0.0.1:{recipe.start.port}`, and the prepared endpoint is built from `runpod_lifecycle.https.PORT` (`:399-407`) — and the engine supervisor holds one engine. A second service means new work in the external lifecycle package for no benefit over a child of the host that is already there.

Inside shape A, the executor runs in its **own child process**, not in the host process (the stopped note's open decision 1, option A): this keeps signal custody and arbitrary pack code in a per-job process while the child outlives a job (`generic_host.py:_WARM_SESSION_ADAPTERS` `:1088`, `astrid/core/generation/managed_preparation.py:ManagedEnginePreparation` docstring `:433`).

### The rented-job transport to the kept-warm child, and cancellation and second admission on it

Shape A is only real if a rented job reaches the child. Naming both calls, in both directions:

- **Today (the mechanism SP-3 replaces).** `machine.py:_start` (`:987`) builds the job's one pod command with `generation_command(job.entry, remote_root, …)` (`:483`) and launches it as a **detached one-shot pod job**: the exact detached identity is checkpointed before launch, then `started = ops.job_start(command, job_id=job_id)` (`:1119`). That command runs `POD_VENV/bin/astrid generate <entry> --placement local --job …` (`astrid/core/generation/cli.py:_job_command` `:829`), which calls `astrid/core/generation/local_job.py:run_job` (`:79`) **in the job's own process** — not through a resident host.
- **The transport SP-3 builds.** The same pod command is carried to the **resident pack host on the pod** and admitted there under the job's idempotency key — `generic_host.py:claim_next(..., idempotency_key=…)` (`:5399`) or `claim_delegated_child(…)` (`:5414`) — in place of a one-shot job. The host serves it through a **generation warm session**: a generation adapter registered beside `_ManagedWanChildAdapter` (`:773`) in `_WARM_SESSION_ADAPTERS` (`:1088`), resolved by `_warm_session` (`:7031`) and spawned once by the dedicated-child launcher `invoke_capability` (`:10737`) — the same seam the Wan adapter already uses. **SP-3 builds both the transport and the adapter**; no new port, no lifecycle change, no second custodian.
- **Cancellation, restated on that mechanism.** Today cancellation stops the detached job: `machine.py:_release_impl` calls `lease.claim.ops.job_cancel(pending["id"])` and checkpoints the stopped state (`:1773-1775`). Under the warm transport the job is a **host task**, so cancellation is the host-task cancel `generic_host.py:cancel_task` (`:13968`, propagated keyed `cancel-{task_id}` at `:5809`) on the admitted warm task, **not** a detached-job `ops.job_cancel`. `MachineRunCancelled` (`machine.py:1896-1907`) and the "unknown stop is classified unsafe" rule (`machine.py:1778`) are unchanged, and **SP-5's cancel test cites the host-task cancel**, not `ops.job_cancel`.
- **A second admission, restated on that mechanism.** With the job carried to the host, concurrency is the host's session slot: `_session_task_lock` (`generic_host.py:6519`, acquired non-blocking at `:7003`, released at `:7023`). A second admission is refused or queued by the host (never two engines on one machine), which is the *A second admission while one runs* ruling below.

## The per-job reset: what it is for, per claim vs skipped when clean

**What it is for.** The pod belongs to one account and is destroyed at release; within a lease the reset separates one job from the next (Plan 32 T5f, "a warm pod keeps no job's data", [round 0](../2026-12-08-h3-remote-round0/README.md#the-reset)). It restores the empty-realm template in place (`astrid/packs/runpod/pod_reset.py:reset` `:286`, `take_template` `:121`, `replace_realm` `:197`) and sweeps the run and job folders (`sweep` `:216`), under an exclusive lock so it never overlaps a job (`reset_lock` `:69`).

**Per claim, or skipped when clean: neither, in this design.**

- It **cannot be per claim**: the job changes the machine's Runtime state (it admits a task, writes realm rows and stores objects). `realm_job_rows` (`pod_reset.py:102`) counts exactly that job-attributable state — the five job tables `JOB_TABLES = ("projects", "tasks", "runs", "events", "objects")` (`pod_reset.py:47`) plus the CAS object files (`:102-116`) — and `take_template` refuses to make a template from a realm that holds any of it (`:133`).
- It **cannot yet be skipped when clean**. Skipping was reviewed and kept out of Release 13 on custody grounds ([inputs.md](../../inputs.md#planning-evidence)); a later attempt must first satisfy all five recorded requirements, quoted verbatim: **(1) full state coverage** (the proposed five-table count misses user preferences and app state, `runtime_protocol/service.py:4789, 4847`); **(2) a drain fence** (the counts are read without one); **(3) a rotation test** (skipping also skips the Runtime-worker shutdown and credential rotation, `runtime_protocol/daemon.py:1292, 1312`); **(4) a missing table treated as dirty**; and **(5) a test that the count is taken inside the lock**. This design does not claim any of the five.

**What the design does instead.** Keep the reset, always, but move it off the caller's wait: settle first, reset in the background. The [round 0](../2026-12-08-h3-remote-round0/README.md#result) evidence prices the caller's wait for the reset at about 13 s per warm take ("release" 13 s; "the task settles only after this"). Deferring needs no skip. The read-only count stays as a diagnostic.

**Evidence: the per-job realm counts.** The count is taken by `realm_job_rows` (`pod_reset.py:102`) over the five tables above plus CAS files. Release 13's live run recorded a read-only `realm_rows_before` per cell before each reset, and the count is the diagnostic that would decide "skip when empty" — `r13-progress/decision-log releases/13/decisions.md:2162, 2218`. **UNVERIFIED:** the per-cell numeric counts are not present in any reachable astrid-dev or astrid-agent artifact (searched `plans/`, `releases/` and all local refs); the repository records the diagnostic's name and that the reset always ran, not the numbers.

## Admission and reconciliation by an idempotent request key

- **Admission carries the key.** The host admits a task under a caller-supplied idempotency key: `astrid/core/execution/generic_host.py:claim_next(..., idempotency_key=...)` (`:5399`) and `claim_delegated_child(..., idempotency_key=...)` (`:5414`) pass it to the Runtime's `claim_task`. On a paid machine the key is mandatory: `astrid/sdk/invocation.py:_paid_machine_key` (`:2618`) raises `"paid execution requires the approved call's idempotency key"` (`:2634`), and `_refuse_per_call_lease` (`:2578`) refuses lease/keep-warm/idle on a per-call machine.
- **Settlement and failure reuse derived keys.** `settle-{attempt_id}-{fence}` (`generic_host.py:5617`) and `fail-{attempt_id}-{fence}` (`:5672`). The key is persisted with the admitted task *before* submission, so the durable record, not the caller's memory, is the reference.
- **Reconciliation of an unknown outcome.** `astrid/core/execution/reconciler.py:ExecutionReconciler` (`:288`) reconciles a lost acknowledgement: it refuses when the durable task's key does not match admission — `"durable task idempotency key does not match admission"` (`:385-387`) — and re-settles under `settle-{attempt_id}-{fence}` (`:764`). The key travels in the shared execution request (see *Move D*).
- **Ruling.** The warm executor never invents a second key; an unknown outcome reconciles the existing submission (never a second job). This is the STOPPED-review requirement "an idempotent request key stored before submission" ([inputs.md](../../inputs.md#planning-evidence)).

## What completes before success is reported

Ruling: **only filesystem and realm clean-up may follow the result; drainage, settlement, idle expiry, the watchdog deadline and the host timer complete before success is reported** (Release 13 W-C ruling, `r13-progress/decision-log releases/13/decisions.md:2161`).

- **Drainage.** The prompt is drained before the engine lock is released: `astrid/core/generation/managed_preparation.py:ManagedEnginePreparation.close(worker_drained=...)` (`:485`; "cannot establish that a request has drained" `:495-496`; the host passes `worker_drained=command_cleanup_error is None and not self._active_processes`, `generic_host.py:13838`).
- **Settlement.** The task settles (keyed, above) on the host before release (`generic_host.py:5617`).
- **Idle expiry.** Armed and re-armed under the owner lock: `astrid/packs/runpod/worker_owner.py:keep()` sets `idle_expires_at` (`:805`); `_arm` (`:283`) releases the warm hold with `idle_seconds=max(0, idle_expires_at - clock())` (`:295`).
- **Watchdog deadline.** `worker_owner.py:_sync_deadline` (`:258`) publishes `min(idle_expires_at, paid_expires_at)` through `astrid/packs/runpod/pod_watchdog.py:sync_deadline` (`:314`) → `write_deadline` (`:280`) → `publish` (`:228`), so the pod stops itself at its deadline independent of the host.
- **Host timer.** `worker_owner.py:_arm` arms `self.deadline_timer = self.timer(max(0, paid_expires_at - clock()), _expire("paid_deadline", ...))` (`:297-298`); a `PodWatchdogError` there releases with `reason="watchdog_unavailable"` (`:265`).

[plan.md](../../plan.md) §3 cites these as `worker_owner.py:640, 794-798` and `pod_watchdog.py:303-310`; the symbols above are the same code at `2d9654f22`. **A failed deferred reset releases the machine at once**, not at the next job: `astrid/packs/runpod/machine.py:_release_impl`, "any failed reset must release the exact pod" (`:1919`), sets `warm, reason = False, "reset_failed"`.

## Cancellation

- The host cancels the **exact checkpointed job** through the machine's Runtime: `machine.py:_release_impl` calls `job_cancel(pending["id"])` and checkpoints the stopped state (`:1773-1775`); `MachineRunCancelled` is the typed signal (`machine.py:1896-1907`).
- The executor interrupts its own prompt and drains, as the attached path does (`managed_preparation.py:close` `:485`); a cancel never stops another job's prompt — the same rule Plan 55's RS1.2 states for the managed engine (`plans/55-local-speed/tasks.md` row RS1.2).
- A cancel whose stop cannot be verified is classified unsafe and reaches exact release: `machine.py:_release_impl` ("Unknown stop is classified unsafe below") (`:1778`).

## A second admission while one runs

- **Refused or queued by the machine's Runtime; never run concurrently on one engine.** The engine supervisor holds one engine, and the host serialises the session slot under a lock: `generic_host.py:_session_task_lock` (`:6519`, acquired non-blocking at `:7003`, released at `:7023`).
- Input staging for the next job during the current one is left out of this design: [round 0](../2026-12-08-h3-remote-round0/README.md#ranked-changes-mapped-to-plan-54) ranks it change 11 (3 to 5 s, "a custody design") under SP-4/SP-22.

## Crash of the warm executor

- A crash **between jobs** ends the child: `_WARM_SESSION_ADAPTERS` maps the managed adapter to `"child process ended"` (`generic_host.py:1088-1089`); the slot is released (`_release_idle_session` `:7048`) and the next job starts it once, else takes the verified path. Nothing is left holding the engine lock.
- A crash **mid-job** is an unknown outcome for a job that was **already submitted**, so it is **reconciled, never resubmitted**. The next admission reconciles by the request key under `settle-{attempt_id}-{fence}`/`fail-{attempt_id}-{fence}` (`generic_host.py:5617, 5672`; `reconciler.py:385-387`), and **only positive "nothing queued" evidence permits a resubmit** — this is fall-back case 9 and `tasks.md` SP-42. If reconciliation cannot establish that nothing was queued, the machine is released and the **next** job claims fresh on the verified path; the crashed request is never run a second time. The stopped note's requirement — "nothing is left holding the engine lock" — is the session-slot release (`:7048`) plus custody in `engine_custody.py`.

## Move D — one shared execution request, content-digest, receipt and lifecycle contract

This design **sits behind one door** with Plan 55, landed first as row **SP-0a** ([tasks.md](../../tasks.md), merged `3ebb3f7f2`): `astrid/sdk/execution_request.py` (`ExecutionRequest` `:335`, `ExecutionLifecycle` `:303`, `ExecutionInput.digest` `:211`/field set `:46`, `_REQUEST_FIELDS` `:41`, `_LIFECYCLE_MODES = {"terminate","keep_warm","leave_running","reuse_or_start_owned"}` `:22-23`) and `astrid/core/execution/execution_contract_helpers.py:normalize_execution_request`.

- Plan 54 implements the **rented transport**; Plan 55 implements the **local transport** against the same contract (`plans/55-local-speed/tasks.md` Move D row). There is no second resident-executor design, and this is explicitly not a replayable Plan 100 document edit log.
- Admission, settlement and the reset are expressed through that contract; the lifecycle modes live in `_LIFECYCLE_MODES` and are enforced at the caller boundary by `invocation.py:_refuse_per_call_lease` (`:2578`), so a per-call managed machine refuses lease/keep-warm/idle.

## Falls back to the verified path

Each case below is a case SP-5's focused proof must cover ([tasks.md](../../tasks.md) SP-5). A case decided **before** submission takes today's verified cold path; **case 6 (a mid-job crash) and case 9 (an unknown submission outcome) reconcile the existing submission and never resubmit** — only positive "nothing queued" evidence permits a resubmit (`tasks.md` SP-42).

1. No warm attestation, or it does not cover the workflow's requirements (`inputs.md` D2; `evidence/2026-12-08-h3-remote-round0/README.md#the-attestation-stamp-and-d2`).
2. Supervisor/engine incarnation differs from the attested one (`astrid/core/generation/engine_custody.py` supervision marker; `astrid/packs/runpod/remote_placement.py:682` binds the attestation to `operation_id`).
3. A new workflow requirement (a changed model witness or required node; `tasks.md` SP-7).
4. The attestation is absent, corrupt, or voided by a node install, a pod restart or an engine restart ([round 0](../2026-12-08-h3-remote-round0/README.md#the-attestation-stamp-and-d2)).
5. The warm executor is not running or does not answer within a short bound (start it once; then fall back).
6. The warm executor crashed mid-job: the outcome is unknown. **Never resubmit** — reconcile the existing submission by the request key (`generic_host.py:5617, 5672`; `reconciler.py:385-387`); only positive "nothing queued" evidence permits a resubmit (case 9, `tasks.md` SP-42). If reconciliation cannot establish that, release the machine and take the verified path on the **next** claim — never a second run of this job.
7. A changed machine identity invalidates cached provider facts (`tasks.md` SP-7).
8. The per-job reset failed: the machine is released at once (`machine.py:_release_impl` `:1919`); the next job claims fresh.
9. Unknown submission outcome (connection lost after submit): **never resubmit** — reconcile the existing submission by the request key; only positive "nothing queued" evidence permits a resubmit (`tasks.md` SP-42).
10. Cancellation whose stop cannot be verified (`machine.py:_release_impl` `:1778`).
11. A second admission the Runtime refuses while one runs (queued → wait; refused → verified path on the next claim).
12. A dirty node/install marker between jobs voids the attestation (`tasks.md` SP-18).
13. Caller and resident side disagree on version (Plan 55 LS-10 rule, shared by this design).
14. The **cached verification's witness** is missing, low-resolution or differs — the resolved file identity, size and high-resolution mtime/ctime bound by `tasks.md` SP-41 (`astrid/packs/runpod/attestation.py`, the cached-verification compare on `release/19/plan-132` `CT-5`). A same-name swap and an in-place edit each change the witness and re-verify; a matching identity, size and mtime reuses the cache; missing or low-resolution metadata re-verifies; immutable verified storage, or fresh hashing where exact provenance demands byte identity, is used rather than a witness. Plan 55's local cached verification consumes the same witness.

Count: **14** fall-back cases.

## The stopped review's blocking findings, answered

Source: [inputs.md](../../inputs.md#planning-evidence), *Review stop on the resident-host note*; the note itself is `r13-progress/decision-log releases/13/briefs/warm-tier2-resident-host.md`.

1. **"Today's pod job runs the generation in the shell job's own process, not through the pod's Runtime"** (`astrid/core/generation/local_job.py:79-96`; `astrid/packs/vibecomfy/local_job.py:252`). Answered: D8 rejects shape B and adopts shape A — a kept-warm child of the host (`generic_host.py:_WARM_SESSION_ADAPTERS` `:1088`), so no assumption is made that the generation already runs through the pod's Runtime.
2. **"the per-job reset replaces the Runtime owner and rotates its credentials, so nothing kept warm under it survives"** (`pod_reset.py:reset` `:286`, "Replacement rotates credentials" `:325`). Answered: the kept-warm boundary is the host's child process, not the Runtime; the reset may still run, deferred off the caller's wait, and no state is assumed to survive it.
3. **"settlement, the idle expiry, its watchdog deadline and the host timer must complete before success is reported"** (`worker_owner.py:640, 794-798`; `pod_watchdog.py:303-310`). Answered: *What completes before success is reported* above names each — settlement (`generic_host.py:5617`), idle expiry (`worker_owner.py:805`), watchdog deadline (`pod_watchdog.py:sync_deadline:314`), host timer (`worker_owner.py:297-298`) — and the W-C ruling that only filesystem and realm clean-up may follow the result.
4. **"a failed reset must release the machine at once as today"** (`machine.py:1508-1516, 1568` at the R13 revision). Answered: the deferred path releases at once on failure (`machine.py:_release_impl` "any failed reset must release the exact pod" `:1919`), and fall-back case 8 names it.
5. **"reconciling an unknown outcome needs an idempotent request key stored before submission."** Answered: *Admission and reconciliation* above — the key is admitted and persisted with the task (`generic_host.py:claim_next` `:5399`) and reconciliation refuses a mismatched durable key (`reconciler.py:385-387`), never submitting a second job; fall-back cases 5, 6 and 9 name the paths.

## Provenance

- **Card:** this note satisfies Plan 54 card **SP-2** ([tasks.md](../../tasks.md)), whose proof is "The note answers each blocking finding of the stopped review (inputs.md) and names every case that falls back to the verified path."
- **Supersedes:** the stopped prior note `r13-progress/decision-log releases/13/briefs/warm-tier2-resident-host.md` (STOPPED AT REVIEW, 01:00 UTC 15 Nov 2026), kept as the record of that attempt.
- **Code revision read:** `astrid-agent release/19/plan-54` = `2d9654f22`. Pack cross-links: [../plan.md](../../plan.md), [../inputs.md#planning-evidence](../../inputs.md#planning-evidence), [../tasks.md](../../tasks.md), [../evidence/2026-12-08-h3-remote-round0/README.md](../2026-12-08-h3-remote-round0/README.md).
- **Review:** reviewed by **RS1** ([tasks.md](../../tasks.md) row RS1), at most 2 rounds; its findings become rows `RS1.<n>`, and SP-3 to SP-6 depend on it.
- **Revision R1** (`54/SP-45`, 23 Dec 2026): clears the RS1 round-1 blocking findings — (RS1.1) the rented-job transport to the kept-warm child and cancellation/second admission restated on it; (RS1.2) a mid-job crash reconciles and never resubmits, requiring positive "nothing queued" evidence, case 6 aligned with case 9 and SP-42; (RS1.3) the warm cached verification is bound to the resolved file identity, size and high-resolution mtime/ctime, naming SP-41. Non-blocking findings RS1.4 and RS1.5 remain open rows.
