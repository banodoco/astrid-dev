# Inputs: Install and update confidence

> **Release 17 scope locked:** Owner decisions below supersede conflicting historical proposals.

[Plan](plan.md) · [Tasks](tasks.md)

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits.

- **Check-ins:** Every 30 minutes at :03 and :33; additions: Release 16 capacity and machine bookings; until the core lane closes.

## Planning evidence

**Scope decision:** Accepted — Keep the Linux standard, Windows 11 direct and Apple Silicon direct routes, with other setups as named limits; preserve Releases 15 and 16 update safety and the named Release 13 and Linux Release 10 journeys. [Owner decision, 2 Dec 2026](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9); [scope review](evidence/2026-12-02-scope-review.md).

**Prior art:** Plan 29 established the shared update transaction and hosted route work; Plan 38 owns process and lifetime-lock prerequisites; the Release 16 Qualifier owns the current journey files through freeze. [Plan 29](../29-update-and-release/tasks.md); [Plan 38](../38-one-process-identity/tasks.md); [Release 16](../../releases/16.md); [Release 17 core brief](../../releases/17/briefs/core.md).

**Approach:** Preserve the existing shared update transaction. Reconcile the task list to the accepted three-route cut, reuse the Release 16 journey and evidence machinery, add the missing per-volume free-space refusal and pack/Agent pin compatibility proofs, and keep hosted work behind its handoff and announcement gates.

**Challenge:** Reviewed — The independent scope review and relevance review found Plan 09 still needed, but smaller; they retain rollback, migration, preservation and process-ownership proof while naming unsupported routes. [Plan 09 scope review](evidence/2026-12-02-scope-review.md); [independent relevance review](../../releases/17/evidence/scoping/2026-12-02-relevance-09-30-10-80-terra.md).

**Proof and limits:** The frozen candidate must pass the supported-route journey, rollback, second update, uninstall/reinstall, disk refusal, Windows locked-file and lived-in-state checks; every uncovered matrix cell remains a named limit. Release 17 permits focused local proof before announcement, then hosted proof after announcement. Live GPU and paid venues are excluded; machine sessions require the brief's separate booking authority. [Plan 09 scope review](evidence/2026-12-02-scope-review.md); [core brief](../../releases/17/briefs/core.md).

**Review rounds:** R at most 1 round plus one pre-approved spare; total budget 2 rounds; 0 used. Owner confirmed the declared limit and spare on 3 Dec 2026. [Owner decision](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9); [core brief](../../releases/17/briefs/core.md#review-limits).

**Readiness:** 2026-12-03 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:76d7ce1f5c19d569e1666ded502f74c14cd0e1a5a88ca0d93bf658937af128fa
## Owner decisions

- **D1 — Supported routes:** Linux standard, Windows 11 direct and Apple Silicon direct; all other setups are named limits. Old systemd belongs to Plan 30. (Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9).)
- **D2 — Windows Release 0:** permanently refuse the upgrade safely. (Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9).)
- **D3 — Served origins:** preserve safe updates from Releases 15 and 16 on all supported routes, plus existing Release 13 rows and Release 10 Hivemind on Linux; older versions are named limits. (Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9).)
- **D4 — Workspace schema:** no schema-changing update merges into `release/17/main` until IU-13 passes; if no such change is planned, IU-13 remains a should. (Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9).)
- **D5 — Machine sessions:** one Windows and one Mac session follow 38-02, 38-03 and candidate freeze; one early diagnostic session is batched with Plans 10, 30 and 80. Booking remains subject to separate machine authority. (Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9).)
- **D6 — Default packs:** Plan 30 owns #1525; never reinstall a default pack the user removed. (Owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9).)
- **D7 — Manifest capacity inputs:** `pin.mjs` emits revision-bound per-target peak bytes; the Agent installer requires the fields with no backward-compatibility fallback and checks the actual selected destination volume. (Owner, 5 Dec 2026, [decision](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7440666100); Core, [proof requirements](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7441268969).)
- **D8 — 09-B task order:** split the producer and consumer into 09-B1 (App `pin.mjs`) then 09-B2 (Agent installer); keep the same holder and reserve one card at a time. 09-B1 uses App `release/17/plan-09` cut from `release/17/main` at `3fa332aceb546bbae3a71a951b899c724e66c014`. (Lead, 5 Dec 2026, [ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7441478381).)
- **D9 — Disk limits before writing** (12 Dec 2026, [owner approval](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7644020196)). Extend R1.2 to the shipped App installers and Agent storage writers. Bound simultaneous allocations on each destination before a write can exceed the revision-bound allowance, including temporary downloads, expansion, children and caches. Reject incomplete accounting. Keep D7, the App pin block, the five-target proof on one eligible revision and separate attended Windows qualification. No new matrix, paid venue or publication approval.
  - **12 Dec clarification.** The owner approved measuring directory and filesystem metadata separately while retaining enforced limits on file writes. See the [D9 metadata decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7653442054). Measure metadata independently for each destination and bind its allowance to the same eligible revision. Include it once in the capacity total. Identify the first directory charge explicitly and disclose that the actual charge may be known only after creation. This exception covers no file payload. Temporary downloads, expansion, children, backups and caches still require aggregate physical limits before allocation. Reject missing coverage. Preserve cold setup, overlapping updates and one-unit-short refusal on each destination.

**Historical 09-B receipts, not proof for 09-B1 or 09-B2:** Agent `47517439404` passed 8/8 on Agent `075f20cdac8ad27a0ca8ced28d0e3a239e7c761b` with Runtime lock/source `d4274c6be12eda6662d64c164490edc742fdda34`. Agent `47527437266` passed 8/8 on Agent `7b4956f7d2372961d23de22cb8eaaa7504d83545`, parent/base `1839ec9bbdcdbb99f11070a4be0eebb1a6ff4bf4`, and the same Runtime lock/source `d4274c6be12eda6662d64c164490edc742fdda34`. Both receipts are bounded to their exact Agent/runtime inputs; neither establishes selected-volume capacity or an installed compatibility tuple. Exact motion identities/selectors: [#2687/7440655519](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7440655519).

## Starting code

R17-0 records the observed `release/16/main` refs below. Re-fetch each ref when the first product task needs it, cut the plan branch from that current head, and merge forward if the Release 16 branch moves. The older `pre-main` destination and Plan 08 R1 starting origin are historical; neither is an R17 base or supported-origin proof. Confirm retained product work and custody at task start.

| Repository | Starting branch + SHA | Retained work / donor SHAs / unpublished changes | Verified predecessor output | Candidate branch | Intended destination |
|---|---|---|---|---|---|
| astrid-agent | `release/16/main` at `33671fda8d970441fdf575be5f3cc40e50ab42a7` (fetched 3 Dec 2026; clean checkout) | No changes made in the preparatory checkout; verify retained donor commits and custody before the first product task | Served Release 15/16 journey inputs and Linux Release 10 Hivemind evidence; refreeze at task start | Create-only `release/17/plan-09` | `release/17/plan-09` |
| astrid-runtime | `release/16/main` at `6312cb56f92127f799df59095edc6c462f205239` (fetched 3 Dec 2026; clean checkout) | No changes made in the preparatory checkout; verify retained donor commits and custody before the first product task | Served Release 15/16 journey inputs; refreeze at task start | Create-only `release/17/plan-09` | `release/17/plan-09` |
| astrid-app | `release/16/main` at `5aeb9dfb878a3b65955192d4dadf6ffc737c4f34` (fetched 3 Dec 2026; clean checkout) | No changes made in the preparatory checkout; verify retained donor commits and custody before the first product task | Served Release 15/16 journey inputs; refreeze at task start | Create-only `release/17/plan-09` | `release/17/plan-09` |

The recorded source observations came from fresh clean checkouts; they do not establish custody of any work that may appear before a task starts. Confirm branches and existing run state before use. The current shared Agent functions are coordinated with Plan 38's 38-08U / Agent #697, one writer per function; Plan 01's older `cli.py`/`backend.py` overlap is not in this Release 17 queue.

## References and evidence

| Source | What it establishes | Identity or link | Limits / missing information |
|---|---|---|---|
| Plan 08 Release 1 | Historical five-row gate and update step | [Plan 08](../08-release1-install-update/plan.md), [inputs](../08-release1-install-update/inputs.md), [tasks](../08-release1-install-update/tasks.md) | The R1 stand-in is not a current supported-origin proof; Release 17 uses served Releases 15/16 and the named Linux Release 10 Hivemind case. |
| Plan 01 installer consent | Historical shared installer-file sequence | [Plan 01](../01-installer-consent/plan.md), task I-02 | It is not in this Release 17 queue; re-check only if current sources expose a shared-function collision. |
| Per-OS coverage baseline | Path × OS matrix classified real, mocked, or absent | R17-0 from current journey rows and the accepted three-route scope | Refresh against the frozen Release 16 candidate and Qualifier receipts; do not treat mocked evidence as native coverage. |
| Runtime CLI schema and installer/service routes | Contract, update entry points, platform-specific behaviors named in scope | Source paths and line references in the original plan: `astrid/installer/local_update.py`, `update_job.py`, `app_update.py`, `custody.py`, `service.py` (~110–127 and ~972–983) | Source identities are not frozen; inspect at task start. |

## Constraints

Preserve user data and the last working version on failed or unsupported operations. Use real hosted tests for supported user paths; mocked coverage does not satisfy the OS/path matrix. Pinokio remains in Plan 07 and pack install/update/rollback remains in Plan 06 PK-9. Follow the shared [run contract](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/shared/run-contract.md) for identity, routes, checks, review, and publication. No plan authorizes execution; preserve existing authority and review limits.

The separately paused [legacy-to-standalone conversion draft](legacy-conversion/inputs.md) records the mixed-owner incident, the independent design critique, and its unresolved recovery-admission policy. Its proposed extension does not change the authority or prior evidence of this plan.

## Phase 2: upgrade-safe installed state

| Source | What it establishes | Identity or link | Limits |
|---|---|---|---|
| User incident, 12 Nov | R1 (Agent `7247ea92`, Runtime `9fc53b77`) → R12 update fails: `PackValidationError: external pack id 'hivemind' conflicts with a core pack`, pack host exit 1, rollback | Sanitized install.log traceback; R12 Agent `0e1543e0` `astrid/core/pack/ownership.py:43` | One machine; the affected group is derived from code, not measured |
| Release lineage | Login provisions a managed Hivemind in R1, R9 and R10; core Hivemind plus the fatal conflict exist in R2–R8, R11 and R12; R2–R8 were a parallel line merged at R11 | App `public/install-manifest.json` history; Agent `auth.py`, `source_setup.py`, `discovery.py` and `ownership.py` at each release SHA | — |
| CI reproduction without login | R1 → R12 updates cleanly when no managed Hivemind exists | astrid-agent `scratch/r12-r1-update-repro` `377b7af1`, run 43214297253 | Seeded data only |
| Reviews | Category, flaws and minimal design; R12 sign-in depends on the legacy checkout; dirty or deleted legacy copies also fail | Astra rounds 1–3, 14 Luna probes, Fable review (12 Nov); Fable reproduced the failure and confirmed a set-aside restores the host | Read-only reviews; the credential-store continuity of a new helper is unverified |


## Proposed Release 16 scope reconciliation (25 November 2026)

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

**D-SYN-1 — proposed, not accepted:**

Adopt a bounded R16 gate: every **effective required status on the exact candidate** must pass; every retained positive/negative release journey must pass; no known harm, supported-path failure, new/lost failure, or unclassified failure may be accepted. Build a complete executed inventory against the actually served predecessor, with repository, job family, OS/architecture, selector/configuration and full test identity. Combine shards within each job family; shard is provenance, not identity. Preserve duplicate/subtest accounting explicitly. Missing/skipped/cancelled/not-collected cases, newly quarantined cases and absent proof are not passes. Formerly-red disappearing cases need a documented removal/equivalence decision, just as formerly-green missing cases do.

An **actually executed, nonrequired inherited red** may remain only with a named, evidence-backed nonharm classification, owner acceptance, and a later owner/task. Candidate-equal or old does not mean harmless. In particular, the latest #2002 descriptor and occurrence-precondition groups remain unclassified until investigated. No change to assertions, required names, gates, bypass rules or job selection merely to produce this result. P91's full green cleanup remains R17. If the actual protection or owner policy instead demands all jobs green, that is binding: fund the minimum required repairs or hold R16. Record this choice in P31 inputs and remove contradictory literal all-green wording only through the approved canonical amendment.

P31 stays in R16. RL-3 visible 0.1.0 and final review precede the first authorized Final transition. Keep the legacy integer for order and required floor; semantic display is a validated mapping. Carry forward the **actual published floor** (15 if the present R15 candidate publishes, otherwise the then-served floor); minor does not mean required. Floor 16 needs an explicit reason and mixed-version/migration proof. Preserve RL-3's primary-UI fallback **“an earlier version”** for unmapped legacy releases, with exact legacy integer in diagnostics/records; do not invent public semantic versions. P58's existing record reader/generator is the only strategy/publication record home.

**D-SYN-4 — proposed, not accepted:**

Keep Windows, macOS, Linux and genuine Pinokio hosted/local; RunPod remains experimental with mandatory consent, cost and cleanup safety. Use the [proposed SYN support and negative matrix](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md#7-exact-support-negative-and-preservation-matrix) with the task/owner mapping in [the release acceptance record](../../releases/16.md#proposed-support-and-negative-acceptance). Select one maintainable managed Windows route after ER-0 compares the existing Portable adapter and recipe by actual provenance, custody and rollback work. Linux stays; existing Apple Silicon/MPS support does not promise managed macOS provisioning. No universal BF16 or literal `sm_89` requirement; prove the actual operator/dtype and compatible wheel on each representative cell.

Retain P38's minimal common role ABI C1/C2/R2 because one-home role authority is in the requested outcome and owner-requested source history. Reconcile the still-open D1 wording explicitly. Design/inventory can start early; landing follows the internal phase-one checkpoint. If the reviewed source proves that outcome requires a substantially larger redesign, request an owner scope decision before dispatching that expansion. It never gates independent lanes merely to create concurrency.

Carry P52/P53's recorded R16 move explicitly. Recommendation: complete bounded existing product-facing residuals and their prepublication proof in this shipment, while owner issue-transfer administration and genuinely post-live observation remain separately named closure tasks. Do not claim all adjunct tasks complete or silently call them nonproduct. If the owner intends every administrative closure to block the product go, add that specific gate and owner availability; do not create a circular “live page before publication” dependency. §4.17 gives exact rows.

The proposed transition depends on D-SYN-1/4, an actual origin inventory, per-volume peak-space accounting and operation/lifetime-lock handoff. Quarantine optional packs and refuse missing required packs; preserve defaults, tombstones and credentials. Rollback after new work requires explicit preservation. The required floor is the actual published floor, not an assumed historical 14. Bootstrap refusal may leave bounded owned tool/cache/log preparation unless moved earlier: source currently writes before validating pins; it cannot be described as literally zero filesystem writes.
