# Inputs — Migrate hosted Supabase projects to Azure

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — On 23 December 2026 the owner specified “All our Supabase projects” and requested that the migration be added to astrid-dev. This authorizes a queued project record only. Keep the owner's assessment, project roster, invoices, configuration and operational evidence private. Next: confirm the pilot scope before any execution.

**Prior art:** [Plan 22](../22-hivemind-protocol/plan.md) addresses interoperability, [Plan 23](../23-agent-learning-integration/plan.md) covers learning and contributions, and [Plan 26](../26-fully-hosted-v2/plan.md) addresses hosting creative workspaces. None owns the existing service migration. The [Astrid executor](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/astrid/core/hivemind/executors/_common.py#L39-L43) and [VibeComfy client](https://github.com/banodoco/VibeComfy/blob/8251cd13aaf166b87e9e3ab0c4916f360960a9b1/vibecomfy/executor/hivemind_clients.py#L34) carry endpoint defaults. A server switch alone cannot update installed versions. Trace search, authentication and contributions end to end on supported builds.

**Approach:** Reuse the [upstream distribution](https://github.com/supabase/supabase/blob/07a78f441afb0143be3be1a6e1976f3484bb083e/docker/docker-compose.yml) and [restore procedure](https://supabase.com/docs/guides/self-hosting/restore-from-platform) in isolation first. Verify database versions and service migrations separately. A database export omits media bytes and cannot reproduce external registrations. [Self-hosting](https://supabase.com/docs/guides/self-hosting) transfers upgrades, backups and recovery to the operator. [Azure's extension list](https://learn.microsoft.com/en-us/azure/postgresql/extensions/concepts-extensions-versions) and role constraints require a separate compatibility decision for managed PostgreSQL. Staying hosted avoids that work. An Azure-native replacement adds identity, authorization, file delivery, worker and API changes.

**Challenge:** Reviewed — [Independent review](evidence/sense-check.md) accepted queueing. Incorporated all three suggestions on expired links, recovery after lost acknowledgement and separate retirement.

**Proof and limits:** Use synthetic accounts, scoped search, denied private access, changed objects and a fake provider that accepts an action just before worker failure. Source inspection cannot show current traffic, production recovery time or effective access. Reconcile those privately before any cutover.

**Review rounds:** Propose one design review after the pilot and one final review of the integrated evidence. Require a separate readiness check per deployment before live writes.

**Run start:** Pending — no run, release placement or infrastructure changes authorized.

**Check-ins:** Pending assignment.

## Owner decisions

- **D1.** Keep hosted, run compatible isolated stacks on Azure, or replace services individually. Recommend a synthetic compatibility pilot first. Default from 23 December 2026 until decided is to stay hosted.
- **D2.** For each deployment agree custody, budget without sponsorship, availability, recovery and outage targets, support for old clients and link retirement. Recommend a timed maintenance window if rehearsals fit. Otherwise replan replication or defer. From 23 December 2026 each live move and final retirement remains on hold until approved.

## Source identities

Planning baseline is [astrid-dev 63a21ffd](https://github.com/banodoco/astrid-dev/commit/63a21ffd38e88d016fe485ce43cbee4fe9da19aa). The linked code snapshots are evidence only. Before dispatch record each actual source and target revision, deployment owner, overlapping work, approved destination and proof commands. No product branch or release selected.

## References

[Strategy](../../strategy.md) · [Hivemind interoperability](../../vision/gaps/CI-002-federated-knowledge.md) · [Storage migration](https://supabase.com/docs/guides/storage/management/download-objects) · [PostgreSQL logical replication limits](https://www.postgresql.org/docs/15/logical-replication-restrictions.html)
