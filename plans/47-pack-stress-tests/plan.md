# Prove demanding frontend and backend packs

**Project:** Prove demanding frontend and backend packs

**Goal:** An author can install, use, update and roll back a separately distributed generation pack while a creator keeps working project media and understandable choices.

**Status:** active

**Owner:** portable-generation-orchestrator

**Target milestone:** 0.3

**Estimate:** 3–5 engineering days for the generation slice only

**Waiting on:** Supervised Plan 34 R18-0 acceptance and cleanup before the Dev audit. IP1 also requires verified Agent release and plan refs and confirmation of the existing approved installer. The producer waits below apply to IP2 and IP4. Frontend and mixed coverage remain separate.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). [Inputs](inputs.md) · [Tasks](tasks.md).

**Vision gaps:** [Demanding pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary) · [Portable generation](../../vision/gaps/F-008-portable-generation.md) (supporting).

**Contributes to closure:** F-004 backend lifecycle and F-008 step E. Verify externally installed engine resources, provider identity and a third-party tool through the public extension system.

## Outcome and scope

Deliver one demanding backend case for Release 18. An author with only the published pack API and documentation adds a separate engine fixture and a separately named provider. Exercise the normal installer, real metadata validation, a worker process, project media, a version transition, interruption and rollback. Use generated inputs and a local transport double. Keep author code independent of the test harness.

Preserve the original frontend-only and combined React tool, alternate view, hosted and native shell, migration and project-data cases (47-1 through 47-5) for later scoping with Plans 41 and 101. Do not mark the wider project done on the backend result. [Earlier records](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/47-pack-stress-tests) retain the full original scope, decisions and outstanding work.

## Existing work and decision

Reuse [Plan 06](../06-packs/plan.md), the existing transaction tests and staged extension checks. Bundled Wan2GP alone cannot demonstrate that installed recipes work. Use a unique fixture pack ID, never replace the bundled pack. Earlier Plan 11 is cancelled. [Plan 128](../128-pack-renderers-assembled/plan.md) remains a separate renderer example. See [the decision record](inputs.md).

## Sequence and readiness

Audit the customer install route on the best available pinned source. Confirm it on the Release 18 base before IP1. Build the installer baseline after R18-0. Wait for landed F3 and W4 before IP2. Run the independent author journey when PG17-4 and M5 have landed. One writer owns the installed-pack fixture. Production fixes return to the owning plan with a minimal reproducer. Follow the [lane landing rule](../../releases/18/briefs/portable-generation.md#plans-and-order) on the [task cards](tasks.md). Verify producer ancestry and digests, replay focused success and refusal cases on the consumer branch and repeat after any pin change.

## Interfaces and handoff

Take pinned F3, W4, M5 and PG17-4 commits from the integrated Agent, plus the public pack reference and exact customer install path. Record before and after inventories, selected recipe origin, effective contribution IDs and digests, task and media identity, rollback state and every undocumented instruction. Give Plan 34 the same installation instructions and an inventory on the joined candidate.

## Completion

An external pack author can complete the journey with no private imports, hidden registration or checkout edits. Disabled and incompatible packs refuse before billing. A failed upgrade leaves the previous choice usable. A successful rollback restores the old selection and preserves already imported media. Mark proof from the source checkout separately from the installed artifact. Retain all other F-004 claims.
