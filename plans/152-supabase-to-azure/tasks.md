# Tasks — Migrate hosted Supabase projects to Azure

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** AZ-1 through AZ-12. **Critical path:** AZ-1 and AZ-2 in parallel → AZ-3 and AZ-4 → AZ-5 → RS1 → AZ-6 and AZ-7 → AZ-8 → AZ-9 → AZ-10 → AZ-11 → AZ-12 → R.

**Test inventory:** Planning only. No product tests changed. Before dispatch pin the harness, client test paths and focused commands for each supported revision. Split AZ-6 through AZ-12 by project and service in the restricted implementation record. Keep this table as the public index. Start the next approved switch after AZ-11 passes for the preceding deployment. AZ-12 can wait for old links independently.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AZ-1 Map the estate | N | — | Restricted inventory and service owners | Match every project and preview to clients, jobs, callbacks, storage, privileges and disposition. Flag unknown owners and writers. | [ ] |
| AZ-2 Build isolated pilot | N | — | Local upstream stack and generated fixtures | Rebuild from pinned images without live credentials. Block external effects and capture attempted outbound requests. | [ ] |
| AZ-3 Prove client continuity | N | AZ-1, AZ-2 | Synthetic identity, API and media tests | Test returning and revoked users, scoped search, contribution, expired media link renewal, large file ranges and denied private reads with old origin blocked. | [ ] |
| AZ-4 Prove recovery and replay | X | AZ-1, AZ-2 | Crash recovery fixtures and fake provider | Lose the acknowledgement after acceptance and restart on another host. Reconcile a durable operation ID with a provider receipt before replay. Require one effect and quarantine unknown outcomes. Verify restored files including deletes. | [ ] |
| AZ-5 Record go or stop recommendation | N | AZ-3, AZ-4 | Pilot report and cost comparison | Include setup, on-call, overlap, post-credit costs, recovery gaps and the option to stay hosted. | [ ] |
| RS1 Review pilot and design | S | AZ-5 | Read-only, one proposed round | Challenge access, retry and restore proof. Require D1 and explicit build authority before preparation. | [ ] |
| AZ-6 Prepare isolated destination | N | RS1 | Approved infrastructure, secrets and backup definitions | Restore database, files, configuration and permissions to an empty target with jobs disabled. Verify keys and independent recovery. | [ ] |
| AZ-7 Prepare compatible clients | N | RS1 | Client configuration, old links, handlers and callback routing | Test fresh and upgraded builds, expired-link refresh and retry with the old origin blocked, sign-in redirects, subscriptions, provider signatures and rejected requests against fixtures. | [ ] |
| AZ-8 Rehearse the full transition | X | AZ-6, AZ-7 | Isolated migration and rollback procedure | Time two authorized rehearsals. Fence every writer including Auth. Reconcile file deltas, sequence positions and buffered events. Demonstrate rollback before and after new writes. | [ ] |
| AZ-9 Verify readiness | N | AZ-8 | Per-project change record | Compare measured recovery and outage with D2. Require named operator, backup, abort deadline, reconciled actions and explicit window approval. | [ ] |
| AZ-10 Switch one deployment | X | AZ-9 | Approved change window and single-writer handoff | Freeze, drain, copy and verify before accepting writes. Restart workers once. After a target write, fence both sides and reconcile before any reversal. | [ ] |
| AZ-11 Verify the move | N | AZ-10 | Observation and recovery report | Observe a full cycle, reconcile provider effects and old traffic, prove fresh recovery and document remaining link dependencies. | [ ] |
| AZ-12 Retire hosted resources | N | AZ-11 | Separately approved shutdown | Resolve outstanding links and retention duties, verify no dependent traffic remains, then confirm approved shutdown and billing changes. | [ ] |
| R Review rounds | S | all other tasks | Read-only, one proposed round | Verify complete roster, client continuity, denials, recovery and approved dispositions against the final revisions. | rounds used: 0 of 1 |

If the pilot fails, retain current service and return the evidence to the owner. Never progress on an unresolved permission difference, unexplained provider effect or unaccounted writer.
