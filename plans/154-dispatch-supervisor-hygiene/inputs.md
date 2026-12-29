# Inputs — Dispatcher and supervisor hygiene

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the owner requested immediate local execution on 29 December 2026. The accountable Codex session is the sole starter. This uses the documented dev-only route outside [Release 20](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8191960760). See D2.

**Prior art:** [#6612](https://github.com/banodoco/astrid-dev/pull/6612) consolidated the Chairman's three host concerns. [#6479](https://github.com/banodoco/astrid-dev/pull/6479) bounded overlong passes. [#6579](https://github.com/banodoco/astrid-dev/pull/6579) improved failed relay reporting. The [dispatcher](../../scripts/task_dispatch.py) already retains uncertain custody and limits proven-dead retries. The [overlap test](../../scripts/test_task_dispatch.py) deliberately admits another pass after the first releases admission.

**Approach:** Extend the existing dispatcher under its permit and custody checks. Use one recovery operation per attempt and reconcile its observable effects. Keep task status, worktree safety, process evidence and board ownership separate. Reuse [Otto recovery](https://github.com/banodoco/otto/blob/091db5db/otto/hosts/worker_recovery.py) only for matching semantics. Join Otto Pulse through a versioned redacted observation.

**Challenge:** Reviewed — the independent Astra Max critique recorded in [#6612](https://github.com/banodoco/astrid-dev/pull/6612) found that a lifetime lane lock could starve an unrelated task and that a live reply differs from an exited attempt's restart. [The acceptance cases](tasks.md#integrated-proof) require a newly eligible sibling and separate proof of movement. A simultaneous parent report alone does not establish duplicate work.

**Proof and limits:** The silent-exit witness used fake time, simulated handoff files and the exact native waiter from [12b8939c](https://github.com/banodoco/astrid-dev/commit/12b8939c1bf90478115c1e25baa3a6696cb637c0). Exit at second 27 left 2,673 simulated seconds before the default 2,700-second timeout. The live exit cause and effective budget remain unverified. A failed relay with a written reply was rejected promptly. Empty exits and unclaimed expiry need separate tests.

**Review rounds:** Bounded local run. RS1 maximum 1 round after DH-3a and DH-3c. R maximum 1 round on the integrated candidate. Record one verdict and bounded remediation per stop under the [run contract](../../agent/shared/run-contract.md). A planning sense check does not consume an implementation stop.

**Run start:** Single owner-authorized local implementation and offline proof only.

- **Go:** The owner requested “get plan 154 launched” in the private Codex session on 29 December 2026. See [D2](#owner-decisions).
- **Covers:** DH-1 through DH-6 including DH-3a through DH-3d and the two local review stops RS1 and R.
- **Plan SHA:** `47d93967c2e88258510580efa028b920a99b9124`. Refresh the candidate against main before handoff.
- **Accountable:** `reliability-20261229` is the local name for the existing Codex host session managing this plan in workspace-write mode. One starter coordinates shared dispatcher files and both Otto proofs.
- **Workers:** Codex native workers in the same workspace. The initial Cloud session reported a ChatGPT login. Runtime access failed before a real Codex dispatcher run could be verified. Use Luna for normal work, Terra for X, Sol for S and independent Astra Max for each local review.
- **Release and landing:** astrid-dev-only on `project/154-dispatch-supervisor-hygiene` from main. Submit any later promotion through the normal protected review process.
- **May do alone:** Coordinate local attempts using the Otto ledger and Astrid admission and native handoff tools, implement scoped changes, run disposable tests and record evidence. The owner session is the only local launch authority.
- **Needs the owner:** Any fleet launch, production change, new paid capacity or extension beyond the local window. Reconcile existing attempts before any transfer.
- **Advisor:** none.
- **Check-ins:** Hourly in the accountable session and on each material transition during the original window through 22:15 UTC on 29 December 2026. The owner then requested continued manual dispatch in this session under D3. No additional service or live board claim.

## Owner decisions

- D1 — **Decided 29 December 2026:** Prepare the complete engineering plans including supervisor and cleanup work, recovery and the evidence handoff, GitHub efficiency and one holistic planning review. The request covers planning only.
- D2 — **Decided 29 December 2026:** Start the bounded local implementation with the existing Codex session acting as orchestrator. Use the dispatcher and native workers. Preserve external ownership and the separate deployment decision.

- D3 — **Decided 29 December 2026:** Continue assigning bounded development tasks manually while the dispatcher is unavailable. The same starter keeps custody. Coordinate with [Otto reliability](https://github.com/banodoco/otto/issues/1243) and [the paired reader](https://github.com/banodoco/otto/pull/1239). Keep this plan outside product releases. Reconcile outstanding work before any transition to automatic starts.

## Development evidence

[The 24 test groups on `baa5ad71`](https://github.com/banodoco/astrid-dev/actions/runs/52627218458) passed after the RS1 corrections. The next candidate adds guarded reconciliation and a read-only cleanup inspection. Recovery requires a separate authorized board release for replacement. Uncertain launches and retained work stay held. Neither cleanup nor automatic recovery is enabled on a live host. The [late native reply fault](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8202054558) is routed separately and needs a fresh overlap check before integration.

## Planning history

The same independent Astra Max reviewer checked all six findings after revision on 29 December 2026 and accepted the engineering design for planning. The planning review consumed neither implementation stop. This revision renumbers the original proposed Plan 153 to 154 because [draft #6333](https://github.com/banodoco/astrid-dev/pull/6333) already uses 153. The [original routing record](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8191820818) identifies this project by #6612. [Plan 152](../152-supabase-to-azure/plan.md) remains independent.

### Regression evidence for work that never starts

In Steerable Motion, [142/R1.12's released holder](https://github.com/banodoco/astrid-dev/issues/4871#issuecomment-8195015788) left a [retained RECONCILE receipt](https://github.com/banodoco/astrid-dev/issues/4871#issuecomment-8198243301). The 19:54:57 UTC pass selected the card first. The receipt was archived at 20:03:45. The [20:16 retry deferred on admission](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8199020560) while a different card entered the lane. The promised fallback and a separate diagnostics report establish neither a worker start nor recovery.

Keep the carried mailbox run `r18-steerable-motion` distinct from managed run `release-19`. The lane assignment is `steerable-motion-orchestrator` on #4869. The task board is #4871. The dispatcher session in the permit is a separate identity. Use the [observer contract](https://github.com/banodoco/otto/pull/1232) in the paired proof. A successful synthetic continuation tests the rule without making a production claim.

## Source identities

| Repository / ref | Exact commit | Role |
| --- | --- | --- |
| banodoco/astrid-dev main | `12b8939c1bf90478115c1e25baa3a6696cb637c0` | Dispatcher, handoffs, permit and readiness checks at planning time |

The original draft used [7ab24193](https://github.com/banodoco/astrid-dev/commit/7ab24193e600a06e14460b01dc32693849e4e706). Planning observations use Astrid Dev `12b8939c` with Otto `05ebd45e`. Capture the approved pin, catalogue, loaded interpreter, supervisor source location, ownership and revision before patching. The host script is unconfirmed. Escalate that portion through the Chairman if fleet-owned. Keep the worktree and log locations private.

### DH-1 source readback

| Source | Revision | Observation |
| --- | --- | --- |
| Astrid Dev | `9b9e24cd644bdf7194c491401df05a843a865508` | [Dispatcher, handoff and worker callbacks](../../scripts/task_dispatch.py), [worktree retention](../../scripts/ember_runner.py), [board admission and ACK](../../scripts/otto_dev.py), [host contract](../../docs/task-dispatch.md) |
| Otto | `22f3d7493498bfac91f616be558d1e223836cf3c` | Declared by [otto.toml](../../otto.toml). The software catalogue is version `1` with SHA-256 `9381fe019a9b080d68798c8cfcc2ddfcd40d9d7dc4bd3402703798834920fb20`. |
| Worker-host supervisor | Unverified | The [host report](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8188487748) records a skipped checkout refresh on an active pass, followed by installation of the older Otto pin from the stale checkout. The [native fault](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8189588306) names an external relay wrapper and a host cron wake. Neither identifies the active supervisor executable, interpreter, installed revision, catalogue readback or cleanup timer. |

The worker-host schedule and parent wake have independent owners and evidence. The dispatcher installs neither. The lane orchestrator observes the authorized worker timer and its own wake. The Chairman owns the decision to identify the controller and cleanup schedule owners, obtain the active executable and deployed pin pair, and obtain an exact owner-side proof command or rule the fleet portion held. DH-2 and DH-4 can prove repository safeguards offline. Fleet proof remains open until that readback.

A pass reads grants and board frontier, applies capacity and transport filters, checks the permit and native-consumer readiness, writes CLAIMING before posting the board reservation, then writes CLAIMED. Execution starts after admission unlocks. The worker ACK acknowledges its base, and the native producer publishes a fresh prompt and waits for take and reply. The relay takes once and journals the result. At the pinned baseline the producer reads the terminal journal only after a reply exists. A silent exit has no reply to trigger that check. The worker returns RECONCILE on a rejected handoff and retains its worktree. The prompt directory is disposable.

The partial recoveries are independent obligations. Steerable Motion retained a board holder after local archive. Agent Green recorded board RELEASE while local RECONCILE still held admission. Read the expected holder and reservation from the board, then read the current local receipt and attempt evidence, before deciding which effect remains. The later regrant or deferral in either case supplies no matching worker start. See the [local archive](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8192288154), [remaining holder](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8192958876), [board release](https://github.com/banodoco/astrid-dev/issues/4932#issuecomment-8192757130), and [remaining receipt](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8194042760).

Freeze the PRC-1 fixture with workspace, lane, plan and card, mailbox run, canonical board run, board, holder, authoritative generation, attempt and operation ID. The source must retain observation time, producer revision and original due time. For a missed start include the eligible frontier before filters, schedule state and last witnessed fire, grant and admission decision, and optional reservation, receipt and handoff evidence. Use the Steerable Motion 142/R1.12 priority deferral and a separate eligible card with no worker row. Keep evidence of process, charge, permission, working state, pushed head and proof optional when their sources are unavailable. Portable records use redacted evidence references and record the missing source, responsible owner and next recheck. Synchronize exact field names and digest with Otto PRC-1 before DH-5.

The offline DH-1 command is `python3 -m unittest discover -s scripts -p 'test_task_dispatch.py' -k native_reply` from the exact checkout under its pinned interpreter. Repository readback is complete. Installed interpreter and host proof are unverified, and the offline command awaits an execution environment.

## First implementation review

The independent Astra Max review of [22120a02](https://github.com/banodoco/astrid-dev/commit/22120a027a7684f533b7ad03c839c77c526fe192) against [9b9e24cd](https://github.com/banodoco/astrid-dev/commit/9b9e24cd644bdf7194c491401df05a843a865508) returned **HOLD**. This read-only review used the one RS1 round. The four bounded corrections in [tasks](tasks.md) cover terminal output, the authoritative reservation across controllers, holder reuse and ambiguous handoffs. Record test evidence for each correction before enabling recovery. The final review remains separate.

An isolated native relay probe on a different host reported a matching answer through Bedrock. A subsequent inventory attempt ended in a provider or client failure with exit code 1. Its execution effects remain unknown. Neither result proves subscription-backed dispatch or authorizes a duplicate launch. Reconcile the original attempt before retrying. No fleet recovery or rollout is enabled by this change.

## References

- [Host pin rollback](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8188487748) · [Disk hygiene](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8187579845) · [Host trace](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8190157448).
- [Silent author exit](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8189588306) · [Local archive](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8192288154) · [Outstanding board holder](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8192958876) · [Expiry before take](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8193206915).
- [Agent Green released its board holder](https://github.com/banodoco/astrid-dev/issues/4932#issuecomment-8192757130). [Local state still blocked admission](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8194042760). [Archive and grant were later reported](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-8194351405), with admission deferred.
- [Portable Generation](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8194043862) received a ruling to examine existing heads and recover six exited holders. An admitted reply cannot wake a departed one-shot process.
- [Otto project records](https://github.com/banodoco/otto/pull/1216) and [review registration](https://github.com/banodoco/otto/pull/1215) cover the matching [recovery contract and acceptance tests](https://github.com/banodoco/otto/blob/439399a51bee87223cf22a7acb94ad5d6acb7582/dev/projects/pulse-recovery/programme.md) and GitHub efficiency work. [Dispatcher runbook](../../docs/task-dispatch.md) · [Strategy](../../strategy.md).
