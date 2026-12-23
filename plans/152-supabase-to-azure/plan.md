# Migrate hosted Supabase projects to Azure

**Project:** Migrate hosted Supabase projects to Azure

**Goal:** Creators keep their accounts, access, files and Hivemind workflows through a move of all hosted Supabase projects to Azure.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 3–5 engineering days for feasibility, provisionally 25–50 total for self-hosting without automatic failover.

**Waiting on:** Authorization for a synthetic pilot, then an architecture decision and separate cutover approval per project.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision role:** Foundational enabler — preserve existing shared services and their permission boundaries across a hosting change.

## Outcome and scope

Cover every project in the owner's Supabase inventory, including consumers outside Astrid. Reconcile previews, retired endpoints and separately administered deployments with each service owner. Account for databases, extensions, identity, authorization, files, APIs, functions, realtime channels, jobs, callbacks and client updates. Keep each project's administration, keys, logs and recovery independent.

Preserve Astrid's local project custody and existing Hivemind behavior. Moving local projects to the cloud, changing the knowledge protocol and building new product features are outside this scope.

## Existing work and decision

[Planning evidence](inputs.md#planning-evidence) identifies installed clients and related plans. First test the upstream Supabase stack on isolated infrastructure to minimize client changes. Compare staying hosted and replacing individual services with managed Azure components. A failed feasibility test returns a decision to the owner and leaves production intact.

## Sequence and readiness

1. **Feasibility (3–5 days).** Use generated fixtures, a local disposable stack and fake providers. Demonstrate identity continuity, denied access, file retrieval, client compatibility, retry safety and recovery. Price the design after sponsorship expires.
2. **Prepare and rehearse (16–35 more days, provisional).** After design approval, reproduce isolated environments, adapt clients and integrations, and prove backups and rollback for each project. Price and schedule redundant hosting or a native rewrite separately if required.
3. **Move and verify (6–10 more days, provisional).** After approval for each change window, move one project at a time. Observe a full operating cycle, including delayed callbacks, before the next switch. Account separately for the calendar time needed to retire old links.

[Tasks](tasks.md) are a queued draft. This record grants no execution, spending, production access, change to a release or authority to retire services.

## Interfaces and handoff

The operator keeps a restricted manifest of project owners, source revisions, schema and extension versions, image digests, installed client versions, endpoint contracts, provider cursors and restoration keys' custodians. Each rehearsal produces a versioned recovery procedure and reconciliation report. Public evidence uses synthetic examples and redacted pass or fail results only. Resolve old third-party URLs through client updates, continued service or an explicit owner decision on remaining breakage.

## Completion

For every inventory entry, prove migration or record its approved disposition. Returning users recover the same data. Unrelated users cannot access it. Fresh and upgraded clients can search, contribute and open media with the old origin blocked. Reconcile rows, file checksums and permissions, including changes and deletes. Demonstrate no lost accepted writes or duplicate external actions, recovery inside agreed targets and an independent restore. Retire hosted resources only after explicit approval and verify the resulting invoice. A pilot alone does not close this project.
