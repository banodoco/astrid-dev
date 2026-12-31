# Tasks — Fully hosted Astrid V2

**R22-0.** The [cloud-activation orchestrator](../../releases/22/briefs/cloud-activation.md) rewrites the cards to the locked scope after acceptance. Pin each row’s inputs as they become available per [source identities](inputs.md#source-identities). Fix file allowances, tests, provider limits and rollback before dispatching that row.

[Plan](plan.md) · [Inputs and Run start](inputs.md#planning-evidence) · [Qualification](../../releases/22/qualification.md)

**Task ids:** C26-01 through C26-06, RS1 and R. Each row describes proof still owed. C26-01 can run alongside LC-1 after launch. A hosted client must work with the local Runtime absent.

**Test inventory:** [Remote execution and return fixtures](../../releases/22/evidence/scoping/preparation.md#source-comparison), [browser and adoption tests](evidence/r22-scope.md) and the [hosted witnesses](../../releases/22/qualification.md#tier-1).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| C26-01 Trace local custody and accepted remote execution | N | Plan 25 | Read-only App project creation, Agent remote attempts and artifact return, Runtime project and media paths | Map one create, generate and return by identity. Replay the accepted local evidence and mark unproved hosted behavior. | [ ] |
| C26-02 Define hosted storage and operating policy | X | C26-01 | Account and project boundaries, Plan 103 interfaces, provisional placement roles, provider limits and recovery design | Map two accounts and a revoked session. Pin the owner choices for identity, encryption, residency, retention, deletion, quotas and recovery. | [ ] |
| RS1 Review hosted authority and spend (at most 1 round) | S | C26-02 | read-only | Independent privacy, isolation, deployment, cost and recovery review. Deny cross-account access and unapproved transfer or spend in the design. | [ ] rounds used: 0 of 1 |
| C26-03 Save and reopen an isolated project | X | RS1, Plan 105 LC-2 and RS1 accepted | App sign-in and project creation, hosted adapters for transaction, object, access and replay contracts | Two synthetic accounts. Reopen on another device. Check authenticated byte ranges and event cursors, revoke mid-session and deny foreign project, object, job, backup and replay requests before disclosure. Resume a failed upload with matching hashes. | [ ] |
| C26-04 Connect managed agents, generation and rendering | X | C26-03, landed Plan 105 including LC-5 | Agent task and receipt adapters, Runtime permissions, watchdog and spend enforcement | Preview destination, transferred inputs, ceiling and return. Stop an orphaned tool. After remote acceptance lose the provider reply before local acknowledgement. Retain the reservation and refuse resubmission while status is unknown. Use a provider idempotency key or durable lookup to reconcile one job and one charge. Test denial without transfer and cancellation with cleanup. | [ ] |
| C26-05 Complete the browser journey | X | C26-04 | App onboarding, project, timeline and export journeys on supported browsers | Block loopback. Sign in, create, import media, direct an agent, generate, edit, render and close. Reopen on a second device with matching identity, media, history and receipts. | [ ] |
| C26-06 Restore and leave the hosted service | X | C26-03 | Backup and recovery, editable archive, permission revocation, retention and deletion | Restore one of two projects after an interrupted backup. Check that its sibling is unchanged. Export to a fresh local destination without overwrite, disconnect, edit, reopen, revoke remote access and verify deletion, retention, key separation and backup expiry. | [ ] |
| R Review the joined deployment (at most 2 rounds) | S | C26-05, C26-06 | read-only | Require the joined replay on the rendered C26-05 project. Review identity boundaries, incident recovery, charges, measured limits and unsupported cases on the joined candidate. | [ ] rounds used: 0 of 2 |

Start the storage and export test design alongside LC-3/4. Run C26-06 on isolated data after C26-03. Before R, replay its proof on the rendered C26-05 project. The Lead verifies the accepted LC-2 contract at C26-03 and lands 105 before integrated C26-04. Any real data, deployment, migration or provider use needs separate owner approval.
