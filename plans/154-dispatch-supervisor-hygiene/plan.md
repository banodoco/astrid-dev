# Dispatcher and supervisor hygiene

**Project:** Dispatcher and supervisor hygiene

**Goal:** When a worker exits or a handoff expires, the dispatcher promptly identifies the exact attempt and safely recovers it or names the outstanding decision. Unrelated work can still start. Supervisor refreshes keep the correct Otto pin and preserve live work on disk.

**Status:** active

**Run route:** astrid-dev-only

**Owner:** Codex orchestrator `reliability-20261229`, serving as the dev-only manager for the [bounded local run](inputs.md#planning-evidence)

**Estimate:** Nine delivery cards plus two review stops. Re-estimate after DH-1 locates the supervisor and fixes the integration boundary.

**Waiting on:** Local implementation is in progress. Fleet adoption still needs evidence from the supervisor owner. Do not start a parallel lane or allocate Release 20 capacity.

**Start:** [Astrid agent start](../../agent/start.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Domain map](../../agent/shared/domains.md)

**Vision role:** Foundational enabler — preserve custody, safety and throughput across lanes.

## Outcome and scope

Reconcile one assignment across the board, machine, worker, proof and grant. After a crash the next authorized pass can distinguish completed work, interrupted recovery and a genuinely new attempt. A supervisor can read the remaining obligation from another machine.

Keep the original pin and disk protections. Validate the installed package against the approved checkout and catalogue before opening a pass. Refuse an accidental rollback or unrelated pin. Treat an explicitly approved rollback as a separate recorded operation. Reclaim only known disposable data after checking ownership, age and live references.

Own the dispatcher and its tests here. If the host supervisor lives elsewhere, route the patch to its owner and retain an integration proof requirement here. Otto owns the portable review, recovery decision and GitHub read machinery. No product code, live host change, owner gate, release scope or budget change is part of these records.

## Existing work and decision

[Current dispatch](../../scripts/task_dispatch.py) already locks admission, checks the final take and protects unknown workers and charges. [Relay improvements](https://github.com/banodoco/astrid-dev/pull/6579) report failed authors. The producer still waits for an answer before checking the exit record. Existing tests deliberately allow a second pass after the first claims its work.

Use one authoritative holder and operation per attempt. Keep the ordinary pass, native pass, relay, status, reaper and unrelated workers available. Prevent duplicate execution with fresh identity checks and a durable claim before effects. A local file lock operates on one host. With no authoritative cross-host ownership proof, refuse replacement and report the gap. A stale record alone never grants another writer.

## Sequence and readiness

Start DH-1 independently of Otto PRC-1. Freeze the smallest exchange example before DH-5. DH-3a can fix detection immediately after the source inventory. In parallel establish per-attempt exclusion and the independent pin and cleanup work. RS1 checks the safety boundary before any new automatic retry logic. Integrate both directions of partial recovery, then prove a real producer and consumer in a disposable environment. The [Release 20 answer](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8191960760) recommends dev-only routing. Check [Fixes capacity](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8194004297) with its Lead before assigning.

## Interfaces and handoff

The handoff starts before a worker exists. An independent supervisor pass compares the eligible frontier with expected dispatches before filtering by capacity, active permits or transport. Preserve each original deadline and task identity through changed estimates, a missing worker row, receipt archival and handoffs. Name a disabled schedule, missing or expired grant, dirty checkout, missed take, retained receipt, stale reservation or confirmed admission deferral at its own scope. An unavailable source limits coverage. Record it explicitly.

[Otto Pulse recovery](https://github.com/banodoco/otto/pull/1232) consumes the observation. The dispatcher alone reconciles ownership and retries under existing authority. Require independent evidence of the matching start and task progress before settling a miss. Preserve the same-holder recovery number. An acknowledgement, revised ETA and unrelated lane movement each leave the work open.

For each attempted action expose the stable workspace, run and board run, task, board, holder, generation, attempt and operation ID. Report evidence time, source revision, board reservation, local receipt, relay take or terminal result, process, charge certainty, permission, working state, pushed head and proof. Include missing facts, next permitted action, owner, recheck and success condition. Use verifiable, redacted references. Exclude private paths, raw logs, secrets and environment contents. Bind the observation source independently of worker board subscriptions. Provide a silent-exit fixture for a lane with no worker boards. The checked board report references this observation for the Otto Pulse recovery consumer. A remote supervisor must be able to read it without the worker filesystem.

Handle failures in this order.

1. Observe the matching terminal state promptly. Keep the producer's reply-before-commit guard. Refuse another attempt's journal and protect an exit racing its final reply. A timeout before take must recheck the owner under the handoff lock.
2. Check for saved or pushed work and bind valid proof first. Preserve dirty work, pending proof, uncertain charges, conflicting custody or a live taker. Route unsafe cases with one named next action. Never message a confirmed exited one-shot worker.
3. Re-read expected board holder, local receipt, process, ledger, current head, permit and retry history. Journal the intended operation before effects. Reconcile lost acknowledgements from the authoritative board. Resume only missing authorized steps after interruption. Keep a recoverable record of prior work.
4. Distinguish a live chat reply, a supported same-attempt restart and a fresh replacement. Require confirmed transfer, explicit retry permission and a new authoritative generation before replacement. Key restart and replacement to the same predecessor operation, including the canonical run, holder and authoritative generation. Reconcile a launch with a lost ACK before another effect. Permit at most one automatic recovery of a given failed assignment. Do not let an inherited retry_after grant silently renew automatic recovery. A further failure requires an explicit decision. Reject a late result from a superseded attempt.
5. Verify the actual next start or proof independently. An answer to the worker or a release on the board satisfies only that step. Keep the task unresolved until the promised effect is evidenced.

### Resumes and capacity

For each admitted reply use the brief's existing delivery deadline or, if absent, the next scheduled parent tick after admission. After ACK require matching progress by the promised checkpoint or next parent tick, whichever is earlier. Without a reliable clock or schedule, report a timing gap. The parent records delivery. A missed delivery or ACK without activity raises one exception to its orchestrator. Deduplicate by holder, attempt and reply across ticks. Suppress stale resume recommendations after confirmed exit and reconcile the existing allocation through normal controls. Never subtract the same reservation twice or release it merely because a deadline passed.

## Completion

Record red and green results on exact SHAs, a passing protected sibling test, both interrupted recovery orders, one checked cross-host reader and independent review verdicts. An uncertain state must preserve existing work while exposing the missing fact. A host-owned fix needs readback from its owner. Before any separately approved rollout, rehearse disabling recovery while retaining status and all evidence. Stop on duplicate effects, unsafe release, wrong pin or data loss. No live worker may be killed to prove a case.
