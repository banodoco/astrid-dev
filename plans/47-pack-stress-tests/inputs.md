# Inputs — Prove demanding frontend and backend packs

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — on 12 Dec 2026 the owner opened all seven offline builds including Release 18 product branches in Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([lane board #4080](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805)). Plan 47 covers the installed backend generation proof. The owner allows engineering on reviewed F3 and prior evidence before full T8, with a bounded API 1 adapter. Retain all final checks. No GPU, paid use, deployment or publication.

**Prior art:** Agent `astrid/core/pack/transaction.py` already validates staged extensions. `tests/core/extensions/test_installed_provider_host.py` installs a real Git group for H3. Recipe discovery in `astrid/core/generation/engine_recipe.py` currently scans bundled roots. Coverage must exercise distinct installed roots, the registered key and a worker-visible pinned recipe. [Earlier records](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/47-pack-stress-tests) retain the full original scope, decisions and outstanding work.

**Approach:** Prefer two very small external packs over another bundled special case. Build the pack fixtures in ordinary v3 format from public [authoring guidance](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/docs/packs/creating-packs.md). Splitting the author from the installer makes undocumented expectations visible. Never relax path or admission checks.

**Challenge:** Reviewed — [Independent Astra planning review](https://github.com/banodoco/astrid-dev/blob/3b4340b83890817ddd1398fa64a5e13b2e2f9a2f/plans/47-pack-stress-tests/evidence/sense-check.md) accepted the corrected plan after separating IP2 worker proof from IP4 installation, checking test selection and adding committed rollback.

**Proof and limits:** Local Git repositories, temporary projects and offline CPU execution only. The Qualifier repeats the journey on an installed candidate. Defer performance, broad pack-store availability and the live matrix. No new release rights.

**Review rounds:** The owner accepted the proposed R (at most 1 round) on 12 Dec 2026. A fresh independent Astra Extra High reviewer checks the integrated slice. Planning critiques consume none. Check author independence and rollback.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:b57aba4e1c6489361bc8efb8d95d8d20f67f114b6a1f7b1ac4e9bfee9a640495
## Owner decisions

- D1 — The owner opened only the backend generation slice here, retaining the original broader [frontend and mixed scope](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/47-pack-stress-tests/plan.md). The orchestrator requires a fresh author who wrote neither integration.
- D2 — The orchestrator chose the candidate’s existing approved customer install route within that scope. Verify the actual installer, public API and admission policy on the release base before IP1. If installed executable entries cannot be admitted, report the exact missing capability and route it to the relevant owner before claiming success. No sideloading or private imports.

## Source identities

Planning references only. [Agent](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234) at `fc7f52217183ef595262af63df6bab43e8863234`, [Dev](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866) at `373d248fbb6457a37170905d624946ec2943c866`. Reconcile on the actual Release 18 base before product work. Record astrid-agent `release/18/main` and `release/18/plan-47` SHAs, retained upstream commits, fixture identities and proof commands before affected work. Land through that plan branch into the release branch. Agent `release/18/main` and `release/18/plan-47` were cut and verified on 12 Dec at `fc7f52217183ef595262af63df6bab43e8863234`. Recheck both before admission. Use Dev main via PR for the R18-0 audit. If either Agent ref is absent, record the available source and the missing pins. Verify both refs and repeat the audit against the approved release base before IP1.

## References

[Lane integration decisions](../../releases/18/briefs/portable-generation.md#plans-and-order) · [Closure route](../../vision/gaps/F-008-portable-generation.md#route-to-closure) · [Planning review](evidence/sense-check.md)
