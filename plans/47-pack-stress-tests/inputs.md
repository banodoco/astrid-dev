# Inputs — Prove demanding frontend and backend packs

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — the owner requested a populated Release 18 lane and independent Astra reviews on 11 Dec 2026. Confirm the bounded scope, sequencing and review limit before activation. Next: owner records the selected slice and any exceptions before dispatch.

**Prior art:** Agent `astrid/core/pack/transaction.py` already validates staged extensions. `tests/core/extensions/test_installed_provider_host.py` installs a real Git group for H3. Recipe discovery in `astrid/core/generation/engine_recipe.py` currently scans bundled roots. Coverage must exercise distinct installed roots, the registered key and a worker-visible pinned recipe. [Earlier records](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/47-pack-stress-tests) retain the full original scope, decisions and outstanding work.

**Approach:** Prefer two very small external packs over another bundled special case. Build the pack fixtures in ordinary v3 format from public [authoring guidance](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/docs/packs/creating-packs.md). Splitting the author from the installer makes undocumented expectations visible. Never relax path or admission checks.

**Challenge:** Independent Astra planning review in [evidence](evidence/sense-check.md). Resolve any blocking findings before readiness.

**Proof and limits:** Local Git repositories, temporary projects and offline CPU execution only. The Qualifier repeats the journey on an installed candidate. Defer performance, broad pack-store availability and the live matrix. No new release rights.

**Review rounds:** Pending — propose R (at most 1) for the author and rollback boundary. Planning critiques do not consume execution rounds.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

## Owner decisions

- D1 — Pending. Recommend only the backend generation slice for Release 18, retaining the original broader [frontend and mixed scope](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/47-pack-stress-tests/plan.md). Use a fresh author who wrote neither integration.
- D2 — Pending. Require the candidate’s existing approved install route. If installed executable entries cannot be admitted, report the exact missing capability and route it to the relevant owner before claiming success. No sideloading or private imports.

## Source identities

Planning references only. [Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. Reconcile on the actual Release 18 base under R18-0. Record astrid-agent `release/18/main` and `release/18/plan-47` SHAs, retained upstream commits, fixture identities and proof commands before affected work. Land through that plan branch into the release branch. None cut by this proposal.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)
