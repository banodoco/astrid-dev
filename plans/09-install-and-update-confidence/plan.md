# 09 — Install and update confidence

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Both plan and related receipts continue in [Release 18](../../releases/18.md#included-plans). Continue release/18/plan-09 5e637a4790b3e90cac8d5337a2fd29471b1c03f2. Installation, update and rollback. Keep the 09-B3 first-file hold and 09-B4 parked.

> **2 Dec 2026 six-project cut:** Plan 09 retains the direct install/update/rollback/recovery work, downgrade refusal proof credited to Plan 29 A and #2647/#2582 default-pack pin compatibility. Full Plan 10/30 breadth is deferred to Release 18; 09/38/122 and the Qualifier verify existing advertised routes without launching them. No silent reduction of support or weakening of safety. See [Release 17](../../releases/17.md).

> **Release 17 scope locked:** The [scope review](evidence/2026-12-02-scope-review.md) and owner decisions supersede the historical proposal below (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Project:** Install and update confidence

**Goal:** With the normal install on Linux, Windows 11 or an Apple Silicon Mac, install and update safely, roll back automatically on update failure, and uninstall without losing work.

**Status:** active

**Owner:** `fixes-orchestrator` (Release 18 [fixes lane](../../releases/18/briefs/fixes.md); Lead reassignment 20 Dec 2026)

**Estimate:** About 12–16 engineering days of must work, plus about 10 days of should work.

**Waiting on:** R17-0 records can start now; 09-A waits for the Qualifier to release journey files at the Release 16 freeze, and final Mac and Windows proof waits for 38-02 and 38-03. Coordinate 09-B with #697; follow the [hardening lane](../../releases/17/briefs/core.md).

**Vision gaps:** [Platform reliability](../../vision/gaps/F-001-platform-reliability.md) (primary).

**Contributing:** [Astrid development skill](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/start.md).

## Goal and scope

On Linux standard install, Windows 11 direct install and Apple Silicon direct install, a creator can install and update while work runs; a failed update rolls back automatically, preserves projects, media, packs and sign-in, and explains why. Uninstall keeps data and reinstall reopens the project. Other setups are named limits. The [scope review](evidence/2026-12-02-scope-review.md) records the evidence and decisions. (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9))

**Release 17 must:** the support matrix; hosted Mac and Windows update, forced rollback, second update and uninstall/reinstall proof; a free-space check on each disk before download and enforced disk limits throughout App bootstrap and Agent installation; Windows locked-file and service-stop handling; safe permanent refusal of Windows Release 0; lived-in Releases 15 and 16 on all three routes, existing Release 13 rows, and Release 10 Hivemind on Linux. Preserve the existing shared transaction.

**Should:** IU-13 schema lock handoff; UR-15g/h and, after Plan 38, UR-15d/i; block silent downgrades; pruning, IU-10, IU-21 and the remaining IU-20. No workspace schema change merges into `release/17/main` until IU-13 passes; if none is planned, IU-13 remains a should.

**Release 18:** IU-8, IU-9, IU-12 (folded into Plan 38's 38-03), IU-16 to IU-19, the legacy-conversion draft, #818, #825 and #2580. Default packs are Plan 30's decision; do not reinstall a default the user removed.

## Historical proposal and prior work

The accepted scope above supersedes conflicting historical descriptions below.

## What we build on

Start from the current `release/16/main` heads for each affected product repository, with the observed refs and SHAs recorded in [inputs.md](inputs.md). Re-fetch the refs when a product task starts and merge forward if Release 16 moves. Recover Plan 08's verified predecessor output and retained donor evidence before any task relies on it; a stand-in update is not a real version migration. Plan 38's `core.py`/`outcome.py` overlap is coordinated by function with Agent #697; the core brief's one-writer rule controls. See [inputs.md](inputs.md).

### Proposed legacy-to-standalone conversion

The separately [paused conversion draft](legacy-conversion/plan.md) describes moving a qualified existing legacy installation to standalone at the same data-root path. Its [task cards](legacy-conversion/tasks.md) reuse this plan's IU-1 transaction and IU-13 lock handoff and retain the existing ownership guards. It is a proposed extension, not a change to this plan's current release scope or permission to resume the paused installation; reconcile its ownership and shared surfaces before dispatch.

## Sequence

R17-0 reconciles the accepted Release 17 scope, evidence and task records. 09-B proceeds after that record and one-writer coordination with Agent #697. 09-C may prepare its Windows locked-file journey after R17-0, with its final proof after Plan 38 38-03. 09-A takes the journey files from the Release 16 Qualifier at the 3 Dec 08:00Z freeze; hosted execution follows the Release 16 announcement. Final Mac and Windows proof follows Plan 38 38-02/03. Retained UR-15d/i witnesses follow Plan 38's Agent changes in 38-06/07. The final independent review follows all three tasks. Full gates and focused proof are in [tasks.md](tasks.md).

## Phase 2: upgrade-safe installed state

On 12 Nov a Release 1 user's update to Release 12 failed and rolled back. Release 1 had downloaded Hivemind into the user's home folder at sign-in. Release 11 made Hivemind built in, and the duplicate stopped the pack host. Every user who signed in on Release 1, 9 or 10 is affected. The 11-row matrix missed it because it starts from three hand-picked releases with an empty home folder.

Reviews by Astra (with 14 Luna probes) and Fable agreed: this is structural, not a one-off. The category is **incomplete installation-state transitions**: a release moves who owns something without reconciling what older releases left behind, the code that still reads it, and what rollback needs. Two design flaws make it likely:
- ownership is reconstructed separately by each consumer instead of being decided once;
- updates check only the workspace schema, while the product also reads state outside the workspace.

The design keeps the concepts few:
- **One invariant:** Astrid's own code lives only inside the versioned root; anything outside is user data or cache, and never authoritative or fatal.
- **One derived set** of product pack ids.
- **One tombstone list** for legacy product state, retired with version pruning.
- **One gate** that updates from every published release, lived-in and hostile.

IU-14 ships first, in Release 13 (owner, 12 Nov); then the gate (IU-15), before the refactor it protects (IU-18). [Phase 2 evidence](inputs.md#phase-2-upgrade-safe-installed-state).

## Completion

Under [D9](inputs.md#owner-decisions), prove the shipped installers and Agent enforce the aggregate file budget on each destination before writing. Measure directory and filesystem metadata separately and include that allowance once in the same revision’s capacity total. Include allocations that disappear between observations. Prove normal installation and recovery still work. Keep the App pin blocked until all five targets have measured receipts on one eligible revision.

On the frozen candidate, hosted evidence on all three routes records each stage: install the current release, create lived-in state, update while busy, force failure and rollback, check the project, update again, uninstall keeping data, reinstall and reopen. Also prove the Windows locked-file case, Linux Release 10 Hivemind, and disk refusal before download. One attended Windows 11 non-admin Defender-on run and one Apple Silicon Mac run use the same script and capture service-manager output; an early diagnostic session and final sessions are batched with Plans 10, 30 and 80. Every matrix cell passes or is a named limit; one independent review round closes the work.

## Read next

- [tasks.md](tasks.md): task index, routes, dependencies, acceptance, and progress.
- [inputs.md](inputs.md): repositories, starting identities, predecessor/donor inputs, and evidence limits.


## Proposed Release 16 scope reconciliation (25 November 2026)

This is a proposed scoping amendment from [SYN-01](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md); scope, execution and publication remain subject to the existing independent reviews and owner decisions. Existing task progress, accepted decisions and historical evidence remain unchanged. Where historical sequencing differs, the following describes the proposed R16 task-level sequencing; it does not change existing delivery authority.

retain native Windows/macOS/Linux, all genuinely published origins, repair/removal, lived-in update and rollback. Replace any replacement-installer implication with completion of the existing transaction. Define successful update as an actually usable selected realm with preserved accepted/pending work, packs, environment and choices. Retain explicit unknown Windows R0 decision rather than deleting Windows or asserting an unproved origin.
