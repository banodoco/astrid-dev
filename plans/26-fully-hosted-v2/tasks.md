# Tasks — Fully hosted Astrid V2

**R22-0.** The [cloud-activation orchestrator](../../releases/22/briefs/cloud-activation.md) rewrites the cards to the locked scope after acceptance. Pin exact heads, file allowances, tests, provider limits and rollback steps before dispatch.

[Plan](plan.md) · [Inputs and Run start](inputs.md#planning-evidence) · [Qualification](../../releases/22/qualification.md)

**Task ids:** C26-01 through C26-06, RS1 and R. Each row describes proof still owed. C26-01 can run alongside LC-1 after launch. A hosted client must work with the local Runtime absent.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| C26-01 Trace local custody and accepted remote execution | N | Plan 25 | Read-only App project creation, Agent remote attempts and artifact return, Runtime project and media paths | Map one create, generate and return by identity. Replay the accepted local evidence and mark unproved hosted behavior. | [ ] |
| C26-02 Define hosted storage and operating policy | X | C26-01 | Account and project boundaries, Plan 103 interfaces, Plan 105 roles, provider limits and recovery design | Map two accounts and a revoked session. Pin the owner choices for identity, encryption, residency, retention, deletion, quotas and recovery. | [ ] |
| RS1 Review hosted authority and spend (at most 1 round) | S | C26-02 | read-only | Independent privacy, isolation, deployment, cost and recovery review. Deny cross-account access and unapproved transfer or spend in the design. | [ ] rounds used: 0 of 1 |
| C26-03 Save and reopen an isolated project | X | RS1, accepted 105 placement contract | App sign-in and project creation, hosted adapters for transaction, object, access and replay contracts | Two synthetic accounts. Reopen on a second device, reject the wrong account and stale grants, recover an interrupted upload and verify media hashes. | [ ] |
| C26-04 Connect managed agents, generation and rendering | X | C26-03, Plan 105 | Agent task and receipt adapters, Runtime permissions, watchdog and spend enforcement | Preview destination, transferred inputs, ceiling and return. Stop an orphaned tool. Lose an acknowledgement and recover one settlement without a second paid submission. | [ ] |
| C26-05 Complete the browser journey | X | C26-04 | App onboarding, project, timeline and export journeys on supported browsers | Block loopback. Sign in, create, generate, edit, render and close. Reopen on a second device with matching identity, media, history and receipts. | [ ] |
| C26-06 Restore and leave the hosted service | X | C26-05 | Backup and recovery, editable archive, permission revocation, retention and deletion | Restore from backup, export to a fresh local project without overwrite, edit offline, revoke remote access and verify deletion against the approved policy. | [ ] |
| R Review the joined deployment (at most 2 rounds) | S | C26-06 | read-only | Independent review of exact candidate, identity boundaries, incident recovery, measured limits, charges, export and unsupported cases. | [ ] rounds used: 0 of 2 |

Start the storage and export test design alongside LC-3/4. The Lead verifies the accepted LC-2 contract at C26-03 and lands 105 before integrated C26-04. Any real data, deployment, migration or provider use needs separate owner approval.
