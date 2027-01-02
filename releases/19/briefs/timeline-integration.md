# Lane brief — Integrate the open timeline in Astrid

**Lane:** timeline-integration
**Releases:** 19
**State:** running — opened 20 Dec 2026 (owner go); `$0` CPU-only product writes authorized 21 Dec 2026 (`102/TE-1`, `130/AOT-3..5`, `75/FS-0/FS-1`)
**Go:** Owner go recorded 20 Dec 2026 (early-start parallel with Release 18) on a dedicated Release 19 AWS host; expanded 21 Dec 2026 ([#5140#issuecomment-7912320569](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912320569)): approved under the same `$0` CPU-only terms as `generation-speed` — `102/TE-1` rejection fixtures, `130/AOT-3..5` read-only staging, and `75/FS-0/FS-1` baselines are authorized to start product writes targeting `release/19/plan-102`, `release/19/plan-130`, and `release/19/plan-75` (no paid GPU / external spend; no live write cutover beyond the Release 19 read-only gate).
**Orchestrator:** `timeline-integration-orchestrator` on the dedicated Release 19 AWS Lead host (owner appointment, 20 Dec 2026); read-only preparation continues on Claude Code session `session_011EzfW1MVLxeEpteTpQCJqb`. Owns read-only preparation and cross-repository sequencing.
**Reviewer:** fresh independent reviewers under the [review workstream](../../../agent/roles/manager/review.md). Use `plan_judgment` for planning sense checks and `completion_reviewer` for final R.
**Board:** [#4076, `board: lane timeline-integration`](https://github.com/banodoco/astrid-dev/issues/4076) · [Release 19 Lead board #5140](https://github.com/banodoco/astrid-dev/issues/5140)

## Lane North Star

- **North star:** A creator reopens a supported project, inspects the same shot from the editor or CLI, and converts it to the open format on an authorized copy, reading and rendering identically — read-only in Release 19, with Runtime the single writer.
- **Proof it moved:** Real executable contracts and perf baselines, never records: the frozen `102 TE-1` rejection fixtures refuse an unsupported edit, and [one edit across Astrid](../../../plans/130-adopt-open-timeline-format/authoring.md) passes on copies with the original preserved.
- **Not this lane:** A records-only loop, a second implementation of timeline semantics, or the writer cutover — `130 AOT-6`, `102 TE-2+` and cross-client write and undo are Release 20.

## Outcome

A creator can reopen a supported project, inspect the same shot from the editor or CLI, and convert it to the open format on an authorized copy, reading and rendering identically to today. Release 19 proves this **read-only**: the `130 AOT-1…AOT-5` staging/conversion rehearsal, the Plan `100` minimal v1 protocol and the frozen `102 TE-1` cross-engine rejection fixtures. Runtime remains the single writer. A failed conversion preserves the original and any accepted newer work. **Cross-client authorized edit and undo, the `130 AOT-6` write cutover and the `102 TE-2+` engine swap all ship in Release 20** (an atomic `130 + 102` cutover onto one Rust+WASM core); Release 19 does not migrate the writer.

**Acceptance journey.** Follow [one edit across Astrid](../../../plans/130-adopt-open-timeline-format/authoring.md) on **copies only**: convert a hand-edited file, confirm the guarded placement read, the live editor readback and the exported render match the prior publication, and confirm the frozen `102 TE-1` rejection fixtures refuse an unsupported edit. Prove fresh creation and archive transfer as reads too. Agree the minimum at AOT-3. Return missing operations or a proposed scope reduction to the owner. The authorized **write** journey (SDK undo, cross-client edit, re-export) is a Release 20 rehearsal, not an R19 claim.

The lane owns integration, migration, production rendering and product edit cutover. It consumes one engine. It does not own another implementation of timeline semantics. **Move A:** the lane commits to **one portable Rust+WASM timeline authority** — native in Runtime/CLI and compiled to WASM for speculative Browser preview — and Release 19 stays read-only, freezing only the `102 TE-1` command corpus and reader-dependent rejection fixtures before Release 20 deletes the competing mutation paths under the exit gates in the [Release 19 Rulings](../../19.md#rulings). The provisional combined effort for Plans 130 and 102 is 45–75 engineering days, central 60, excluding upstream work, approvals and pilot observation. Two independent multipliers then join the lane, each with its own plan figure: Plan 86 (about 6 days for the measuring half; the fixing half is estimated only once the measurement ranks the costs) and Plan 76 (about 12 engineering days), so the lane's combined figure is re-sized with the owner before any launch.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [130 Adopt the open timeline](../../../plans/130-adopt-open-timeline-format/plan.md) | 19 | AOT-1 needs the accepted OCD-12 package, product baseline and run scope. R19 runs AOT-1 to AOT-5 and stops at the read-only AOT-4/5 migration rehearsal; AOT-6, AOT-7 and the atomic Rust+WASM cutover are Release 20. | `banodoco/astrid-runtime: release/19/plan-130`; `banodoco/astrid-agent: release/19/plan-130`; `banodoco/astrid-app: release/19/plan-130`; `banodoco/astrid-dev: release/19/plan-130` |
| [102 One timeline engine](../../../plans/102-one-timeline-engine/plan.md) | 19 | TE-1 needs the same standalone version and product pins plus the reviewed Plan 100 editing boundary, and freezes the TE-1 command corpus and reader-dependent rejection fixtures. TE-2 and later are Release 20. | `banodoco/astrid-runtime: release/19/plan-102`; `banodoco/astrid-agent: release/19/plan-102`; `banodoco/astrid-app: release/19/plan-102`; `banodoco/astrid-dev: release/19/plan-102` |
| [86 The timeline feels fast](../../../plans/86-the-timeline-feels-fast/plan.md) | 19 | **Complete 2 Jan 2027 — R19 acceptance recorded: `Status: done` on `astrid-dev@d96cf0d7a8`, completion review [#7056](https://github.com/banodoco/astrid-dev/pull/7056), plan PR `banodoco/astrid-app#609` (`c281aeae809d`); the only row carried out of R19 is `TF-0`, to R20 (owner D2, 29 Dec 2026).** The measuring half (TF-1 to TF-4) runs in parallel, and the fixing half (the numbered `TF-4.x` rows, written once the owner sets D1) sequenced right after Plan 130's AOT-5c. **D1 is accepted (owner, 31 Dec 2026, `#6786`); `TF-4`'s three outcome items — the ranking (`#6741`, `6a1d6cda57`), the owner's scenario times (`inputs.md#owner-decisions`) and the `TF-4.1`–`TF-4.9` rows — are all delivered, and the fixing half (≈7 d, `$0` CPU) ran in R19.** | `banodoco/astrid-app: release/19/plan-86`; `banodoco/astrid-dev: release/19/plan-86` |
| [75 One acceptor (fast saving)](../../../plans/75-fast-saving/plan.md) | 19 | Keep the executable performance baselines, representative corpus and regression thresholds (its FS-0/FS-1 rows); they gate `102 TE-1`. Cut the disposable structural rewrite (Astra finding 2). | `banodoco/astrid-agent: release/19/plan-75`; `banodoco/astrid-runtime: release/19/plan-75`; `banodoco/astrid-app: release/19/plan-75` |
| [106 Investigate the creative foundation](../../../plans/106-creative-foundation-investigation/plan.md) | 19 | A **non-blocking read-only source/authority trace**: FI-6/7/8 are source inspection plus a written disposition, no consumer waits on them, and there is no authorization step (Astra finding 2). Dev-only. | `banodoco/astrid-dev: release/19/plan-106` |
| [100 A language-independent foundation](../../../plans/100-language-independent-foundation/plan.md) | 19 | Freeze the minimal v1 revisioned operation-and-observation protocol (`NF-1…NF-3`) as the lane's R19 contract draft; `NF-1` starts immediately and Plan 106 feeds findings in asynchronously as a non-blocking read-only trace, so no consumer waits on it. Cross-client write/undo and the machine-level handoff with Plan 101 are Release 20. | `banodoco/astrid-dev: release/19/plan-100` |
| [126 Timeline statuses](../../../plans/126-timeline-statuses/plan.md) | 19 | Receiving branches cut at immutable R18 heads (`R19-TI-PLAN126-RECEIVING-CUT-AND-ORDER`). One author for R18-TAGS and one R1.5 lock holder in this lane. Forward-merge `release/19/main` (`--no-ff`) and run `$0` CPU donor/fill-by-tag checks on isolated copies (no `astrid-marketing` write without owner approval). Landing order Runtime → Agent (+ dedicated owner-approved `R1.5` pin) → App, held behind Plan 38 `38-LAND` and Plan 125/`EA-2f`, keeping EX-1, SM-7a before SM-7b, and spent RS1 (2/2) / R (1/1) rounds. [R18 evidence #3162](https://github.com/banodoco/astrid-dev/issues/3162). | `banodoco/astrid-agent: release/19/plan-126`; `banodoco/astrid-app: release/19/plan-126`; `banodoco/astrid-runtime: release/19/plan-126` |
| [138 Local graphics in the Stage](../../../plans/138-portable-producers-in-the-stage/plan.md) | 19 | Held for $0 intake. Only R19-CC1, after both Plan 128 and 125/EA-2f land. Keep 34 closed tasks, the Release 18 TF-4 and partial TF-3 limitations and the recipe handoff to Plan 130. The provisional App entry grants no additional code scope. [R18 evidence #4452](https://github.com/banodoco/astrid-dev/issues/4452). | `banodoco/astrid-agent: release/19/plan-138` @ `ffe5dcab40`; `banodoco/astrid-app: release/19/plan-138` @ `ae934aeeb4` (records land on astrid-dev `main`) |

The astrid-dev rows are provisional records destinations only. Planning PRs target main. Record actual repository paths and base SHAs in each plan before dispatch. Before cutting a branch, compare shared contracts, pins and locks per the [base rules](../../../agent/shared/workstreams/plan.md#write-the-task-list). Record each overlap and base in both inputs files. Plan 130 starts first. Its staged conversion and read/render candidates unblock the clients in 102. **Release 19 stops at the read-only 130 AOT-4/5 migration rehearsal and the 102 TE-1 contract/reader-dependent-rejection fixture freeze; Release 20 exclusively owns 102 TE-2+ and 130 AOT-6 (with old-path deletion through AOT-7) as one atomic Rust+WASM cutover onto one portable Rust semantic core, with zero bidirectional Python write shim.** Waiting for all of 130 before starting 102 would deadlock. Plan 75 supplies the executable save baselines, representative corpus and regression thresholds that gate `102 TE-1`, and Plan 106 is a **non-blocking read-only source/authority trace** no consumer waits on (Astra finding 2); both sit in this lane. Plan 86's measuring half runs beside 130 and its fixing half sequences right after AOT-5c, so the feel of the timeline is measured and fixed on the same read path 130 delivers. Plan 76's editor half follows the dependable-save base (Plan 63's CC-4, CC-4b and CC-5b) and hands its co-editing seam into the molten-workspace witness; it is owned here so it is not orphaned.

**External dependency.** Ask the [Plan 106 investigator](../../../plans/106-creative-foundation-investigation/tasks.md) for accepted editing and clock findings as they land. Ask the [Plan 100 owner](../../../plans/100-language-independent-foundation/tasks.md) for the versioned batched edit interface, NF-2 evidence and reviewed NF-3 boundary. Distinguish a reviewed interface for TE-1 reference work from operational readiness. Record Plan 100’s ruling on NF-5 and the independent client and worker proof before activation. In the absence of an accepted operational boundary, keep the current writer. Plan 106 sits in this lane as a non-blocking read that feeds Plan 100’s `NF-1` asynchronously; Plan 100’s minimal v1 protocol (`NF-1..3`) is explicit `timeline-integration` custody in R19, and no consumer waits on 106. If absent, keep TE-1 waiting, continue eligible 130 staging and escalate the date to the Lead. AOT-6 is Release 20 scope and cannot proceed on an unreviewed provider.

See the [read-only preparation checklist](../evidence/timeline-preparation.md) for missing pins and the repeated placement test.

## Queue

- [130 conversion, readers, renderers and qualification](../../../plans/130-adopt-open-timeline-format/tasks.md)
- [102 provider, clients and installed parity](../../../plans/102-one-timeline-engine/tasks.md)
- [86 timeline-feels-fast harness, scenarios and fixes](../../../plans/86-the-timeline-feels-fast/tasks.md)
- [75 executable save-baseline, corpus and threshold rows](../../../plans/75-fast-saving/tasks.md)
- [106 creative-foundation source and authority read rows](../../../plans/106-creative-foundation-investigation/tasks.md)
- [100 language-independent contract draft, conformance and worker rows](../../../plans/100-language-independent-foundation/tasks.md)

The [candidate and recovery contract](../../../plans/130-adopt-open-timeline-format/integration.md) defines the evidence passed between queues.

## How it runs

**Option:** hosted with one [deployer](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability. Open the board and post the checks including artifact hashes, product pins, pending external dependencies and the recovery owner.
- **Board posting (R207 / Release 19 Lead ruling, 20 Dec 2026; canonical `[bot]` login, 29 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9[bot]"` before any Otto board command (`mkdir -p "$HOME/.local/state/astrid-dispatch"` once if absent; one shared store, never reset or replace a live one). Verified against pinned otto `otto.effects.board_binding()`.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Start AOT-1 alone. After AOT-1, overlap TE-1 with AOT-2 if the Plan 100 boundary is ready. Allow three disjoint tasks total across both plans. Stagger changes to the same SDK, manifest, provider, fixture or lockfile. Plan 130 owns representation and read/render adapters. Plan 102 owns edit dispatch and preview. Sequence each shared path through its 130 candidate before the corresponding 102 change.
- **Proof.** The orchestrator verifies each focused case on the merged task tree. Use synthetic or reconstruction-safe fixtures on isolated copies. The orchestrator proves the integrated candidate in the approved installed environment. Give the release qualifier the exact pins and claims for platform, migration, output, performance and recovery checks.
- **Reviews.** 130 RS1 protects the mapping and rollback design. 102 RS1 protects the transaction boundary. 102 R validates the TE-1 contract and reader-dependent rejection fixture freeze; the Release 20 cutover re-reviews TE-2+ and AOT-6. 130 R assesses the final combined result. Reopen affected evidence on any changed pin. Record the agreed maxima in inputs before claiming work. Planning checks do not replace these reviews.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). After delegation the orchestrator merges task branches. Pin 130 staging branches at AOT-4/5. Test 102 with those pins in an isolated combined candidate using the agreed dependency overrides or a disposable integration merge. For overlap, use the actual pinned 130 base in 102, then forward-merge any revised dependency and reprove it before landing. The temporary merge alone is insufficient. Keep the two plan diffs reviewable. No unreviewed staging branch lands to unblock a test. Keep default behavior on the current route until joint proof. After both acceptances the Lead lands backward-compatible 130 support first, then 102 against that exact base, before any activation. Recheck the merged tuple. If 130 cannot stand alone, hold both for a revised landing plan. Release 19 retires no path; the only deletions are the Release 20 exit gates in the [Release 19 Rulings](../../19.md#rulings), which run through AOT-7's retirement ledger after the frozen fixtures prove differential equivalence.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below once running.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Current candidate pins, next join and any recovery risk | Lane closes or pauses |
| Programmatic dispatch | When authorized, every 10 min at :05 and ten-minute intervals thereafter | Recover holders first, then admit eligible work | Lane closes or pauses |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for 106, 100, 75, 130, 102 and 86 plus the gated intake of 126 and 138 (76 deferred to Release 20), signs as above. One shared session handles the lane's plans using the separate plan identities. After activation it owns decisions, independent reviews and the final evidence package. It may merge tasks into their plan branch within delegated scope.
- **Deployer:** `timeline-integration-deployer-manager`. Plans: 100, 75, 130, 102, 86. At most 3 open writers and 3 new starts per tick. Count Ember and Astra together against these limits. Dispatch eligible ordinary cards and relay replies. Refer exceptions, reviews and multi-repository proofs to the orchestrator. Use `board: lane timeline-integration deployer` once opened. No plan managers.
- **Programmatic dispatch:** on
- **Authority generation:** 1
- **Authority release:** 19
- **Authority board:** https://github.com/banodoco/astrid-dev/issues/4076
- **Authority dispatcher:** `timeline-integration-deployer-manager`
- **Authority principal:** `ec2:i-0696339a7844f2720`
- **Authority session:** `timeline-integration-orchestrator`
- **Authority activation:** https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912320569
- **Authority approval:** https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8259817830
- **Authority repos:** banodoco/astrid-dev, banodoco/astrid-agent, banodoco/astrid-app, banodoco/astrid-runtime
- **Authority routes:** N=ember
- **Authority spend:** ledger=timeline-integration; paid_gpu=none; publication=none
- **Authority actions:** claim, reserve, spawn, relay, push, pr, proof, reap
- **Authority exceptions:** none
- **Ember:** on, at most 3 workers. Routing declaration only. Hold all starts until the lane is running, the owner has authorized work and the host passes preflight.
- **Reviewer:** the orchestrator obtains independent findings and records their disposition before releasing dependent work.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane scope, branch ordering and qualification.
- **Owner:** retains the decisions under Owner only. Owner approved at most one RS1 and two R rounds per plan on 12 Dec 2026. Only reviews within the current scope may start.

- **Manager board, Plan 106:** https://github.com/banodoco/astrid-dev/issues/5230

- **Manager board, Plan 100:** https://github.com/banodoco/astrid-dev/issues/5256

- **Manager board, Plan 75:** https://github.com/banodoco/astrid-dev/issues/5270

- **Manager board, Plan 86:** https://github.com/banodoco/astrid-dev/issues/5279

- **Manager board, Plan 130:** https://github.com/banodoco/astrid-dev/issues/5303

- **Manager board, Plan 102:** https://github.com/banodoco/astrid-dev/issues/5446

- **Manager board, Plan 138:** https://github.com/banodoco/astrid-dev/issues/6304

- **Manager board, Plan 126:** https://github.com/banodoco/astrid-dev/issues/6320

## Standing rulings

- **`R19-TI-86-TF0-TO-R20` (owner, 29 Dec 2026, [#4076/8201573456](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8201573456)).** `86/TF-0` (needs `85 MS-2` + `77 SL-7`) moves out of R19 to R20; Plan 86 continues in R19 unblocked — `TF-0` is dropped from the R19 cut and carried to R20.

- **`R19-TI-86-TF48-TF49-PROOF-VENUES` (release-19-lead, 31 Dec 2026, [#5140/8246507496](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8246507496)).** `TF-4.1..4.7`/`4.9` `N`-route re-bind confirmed within `$0` fleet authority. **`TF-4.8`** approved `$0` venue: `i-0696339a7844f2720` or GitHub-hosted `ubuntu-latest` (`focused-proof.yml`) with a write-accepting Runtime (real local `astrid-runtime` or write-accepting test Runtime harness clearing `fakeWorkspaceRuntime.ts` HTTP 500 on `/commit`). **`TF-4.9`** approved `$0` venue: GitHub-hosted `ubuntu-latest` (`channel: 'chrome'`) or `macos-latest` with write-accepting Runtime; if headless hosted Chrome still lacks H.264 WebCodecs, keep the honest stand-in per Owner D1 without holding `TF-4.1..4.7` or `TF-5`, and escalate only that concrete refusal.


- **`R19-TI-MINKHOLE-WITNESSES-DISPOSABLE` (owner, 29 Dec 2026, [#4076/8201574242](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8201574242)).** The 24 fill-by-tag witnesses (`140/SM-7b` → `SM-10a`, `/tmp`-only conversions in `plans/126-timeline-statuses/evidence/r18-tags/REHEARSAL.md`) are disposable rehearsal copies only; `astrid-dev#6403` already merged; real `astrid-marketing` donor writes stay owner-gated.

- **Integrated Release 19 Runtime → Agent → App pin trio landed (`R19-TI-1142-BEFORE-1066` / `R19-TI-AGENT-RUNTIME-PIN-BEFORE-APP589`):** Both pin PRs are certified clean and merged `--no-ff` onto `release/19/main` — `banodoco/astrid-agent#1142` (`4688eb0999`, [diff](../evidence/pr-1142-baseline-diff.md)) then `banodoco/astrid-app#589` (`c703586943`, [cert](../evidence/app-589-runtime-pin-landing-cert.md)) — establishing the landed trio `Runtime 7bc42ec217` (`SCHEMA_DIGEST sha256:3b296494`) / `Agent 4688eb0999` / `App c703586943` (`LEGACY_RUNTIME_SCHEMA_DIGESTS=[]`). Standing rule: an App release pin names only a landed `astrid-agent:release/19/main` commit, never a plan or proof branch head; regenerate the final joined trio after `142/R1.5b` lands (release-19-lead, 28 Dec 2026, [#4076#issuecomment-8156920665](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8156920665)). **Timing superseded by `R19-TI-APP-REPIN-BATCHED-AT-QUALIFICATION`** (release-19-lead, 31 Dec 2026, [#5140#issuecomment-8244181977](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8244181977)): do **not** open the next App release pin / joined-trio regeneration on `astrid-agent#1153` merging alone; hold it until the owner `--no-ff` wave (`astrid-agent#1156` → `#1153` → `#1154` → `#1157`, `astrid-runtime#224`) **and** `38-LAND` (`astrid-agent#1112`) land on `release/19/main`, or Release 19 qualification/freeze starts. An App-repin lane repins when qualification starts and again only if an upstream moves.

- **`R19-APP568-HOLDER-TRANSFER-TO-TI` (release-19-lead, 28 Dec 2026, [#5140#issuecomment-8149391406](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8149391406), [#4076#issuecomment-8149392619](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8149392619)).** Exclusive write custody of `banodoco/astrid-app#568` (`release/19/plan-35-land`) transfers from `fixes-orchestrator` to `timeline-integration-orchestrator` (`#568` → `#589` landing order stands): confirm head still `e3d76b3e83`, `--no-ff` forward-merge `release/19/main@baa0904f14` keeping `#590`'s `EditorRuntimeProvider.tsx` wrapper and porting `#568`'s 3 `useVideoEditorRuntime`/`draftRuntime` lines into `EditorRuntimeRoot.tsx`, apply the test-only `expected_authority` binding at `direct-journey.spec.ts:466`, push for Lead `--no-ff` merge, then forward-merge and repin `#589` (`7bc42ec217`).

- **`R19-TI-PLAN126-RECEIVING-CUT-AND-ORDER` (release-19-lead, 27 Dec 2026, [#4076#issuecomment-8131811708](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8131811708)).** Cut all three `release/19/plan-126` receiving branches from immutable `release/18/plan-126` heads (`astrid-agent@0c00e8ff03`, `astrid-runtime@56fd5cd09a`, `astrid-app@a19f08f03d`); confirmed coordinated 3-repo landing order `Runtime (LAND-R) → Agent (LAND-A + dedicated owner-approved R1.5 pin) → App (LAND-P)` held behind Plan 38 `38-LAND` and Plan 125/`EA-2f`; cleared `$0` CPU forward-merge and isolated-copy `R18-TAGS` fill-by-tag verification (no `astrid-marketing` write before owner go).

- **R19 intake for 126 and 138, 27 Dec 2026.** The receiving orchestrator owns the intake under [the handoff](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8109439899). Keep each plan out of the dispatcher list until its canonical board exists, its checked claim is linked in Roles and prior custody is reconciled. Add that plan only with the verified link. Keep holds and capacity limits in force.

- **Runtime `#190` cross-repo reconciliation hold (`R19-RUNTIME-190-RECONCILIATION-HOLD`):** Hold `banodoco/astrid-runtime#190` unmerged as an R18→R19 cross-repo local-execution reconciliation behind Plan 38 (`fixes`, commit `d0dcd6818` Linux `process_binding`), the Linux `409` `prepared`-frame value mismatch (`local_worker_composition.py:484`), and the macOS post-200-OK crash; do not duplicate Plan 38 onto `release/19/main` or edit frozen `release/19/main` workflows; capture the exact `409` differing field locally and the untruncated macOS `runtime.log` on a disposable `$0` proof branch, file one tracking issue in `astrid-dev`, and park silent (release-19-lead, 24 Dec 2026, [#4076/8044850513](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-8044850513)).

- **AWS fleet direct execution:** On AWS fleet hosts where no local deployer timer runs, the fleet parent tick is the wake path and the orchestrator executes eligible lane work directly (single-writer or bounded in-tick subagents); do not enable a local deployer timer without owner direction (release-19-lead, 21 Dec 2026; restated 22 Dec 2026). The 21 Dec read-only Dev-repair ordering it named is complete — all currently authorized R19 `$0` CPU rows in this lane are closed (release-19-lead, `#4076/7953370772`).

- **Owner, 13 Dec 2026.** The [R19 handover](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-7664048304) moves read-only coverage to the serving R18 session. Codex stopped its reminder at 01:59:57 UTC. Use the existing Claude check-in with a separate #4076 cursor. Acknowledge the handover and answer the [owner’s integration question](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7664051278) there. Verify the next scheduled pass before marking the transfer complete. This supersedes the earlier supervision assignment only. Keep both product queues closed. No new timer, worker, review, spend or product action is authorized. Do not restart Codex without owner direction.

- **Owner, 12 Dec 2026.** Supersedes the 11 December hold only within the Go above. The original Codex supervision assignment ended on 13 December. N stays on Ember Standard. X and S use native Astra at high and xhigh. Keep reviewers independent. No paid use or publication.

- **Placement only:** adopt the output of the [independent build](../../18/briefs/timeline-format.md) in a single product lane (owner, 11 Dec 2026).

- **Move A — one Rust+WASM timeline authority, read-only in R19 (owner, 19 Dec 2026).** The lane commits to **one portable Rust semantic core** (native Runtime/CLI plus WASM Browser preview) and Release 19 stays read-only: the `130 AOT-1…AOT-5` staging/speculation rehearsal and the `102 TE-1` command-corpus and reader-dependent rejection fixture freeze, with **zero bidirectional Python `TimelineConfig ↔ open-format` shim**. Release 20 cuts `130 + 102` over atomically and deletes the competing mutation paths (`timeline-mutation-engine.ts`, the `element-adapter.ts` dispatch and the Python `commit.py` mutation semantics) only after differential equivalence against those frozen fixtures. Canonical statement in [Release 19's Rulings](../../19.md#rulings).

## Context

- [Independent lane sense check](../evidence/timeline-integration.md) and [cross-release check](../evidence/timeline-handoff.md) cover the prepared design only. The [foundations review and recheck](../evidence/timeline-foundations.md) record six additional proof requirements.
- [Independent handoff](../../../plans/129-open-creative-documents/acceptance.md) and [ownership](../../../plans/129-open-creative-documents/end-state.md). Escalate missing semantics upstream. Retain the old reader when capability coverage is incomplete.
- [Qualification](../../../agent/shared/workstreams/release-qualification.md) owns the release matrix. [Plan 126](../../../plans/126-timeline-statuses/plan.md) supplies status semantics. Pin shipped combinations from [125](../../../plans/125-element-runtime-adapters/plan.md) and [128](../../../plans/128-pack-renderers-assembled/plan.md) rather than assuming adapter availability.

## Cut line and coordination

- **Never slips:** a successful **read-only** conversion rehearsal on the agreed scope (`130 AOT-1…AOT-5`), the Plan 100 minimal v1 protocol, the executable `75`/`86` baselines and the fast-timeline fixes, the single guarded writer left untouched, preservation and restore of old and new work, output and audio parity, measured responsiveness, visible rejection of unsupported edits through the frozen `102 TE-1` fixtures, and a verified read-only rollback. **The cross-client authorized edit/undo journey and the `130 AOT-6` / `102 TE-2+` atomic Rust+WASM cutover are Release 20 and are not R19 obligations.**
- **Slips first:** deletion, optional adapters and broader migration cohorts. Keep existing projects on their current reader when the evidence is insufficient. Report the resulting limitation and seek scope approval.
- **Other lanes:** the Lead owns release pins and tester distribution. Reuse 63, 75, 76, 77, 86, 88 and 89 fixtures and accepted thresholds. Coordinate exclusive heavy runs and record workload and machine details. Plan 103 receives the proven transaction interface only.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally. Stagger integrated checks with other lanes and record the exact revision under test. A busy runner is a wait, never evidence.

## Owner only

- Start, release bases, support and review budgets, legacy compatibility exceptions, spending, migration cohorts, any live write or default change, rollback risk, retirement and publication. A successful comparison on copies grants no live rollout authority.

## Launch

Use the dedicated Release 19 AWS host for the Day-1 safe launch set and the existing Claude session for the read-only preparation. The following pointer is for recovery only. Confirm the current scope and existing holder before resuming. The Release 19 Lead is `release-19-lead` (owner appointment, 20 Dec 2026). Route reserved decisions to the owner.

```text
Follow the astrid-dev-orchestrator skill from the banodoco/astrid-dev checkout. Your brief is releases/19/briefs/timeline-integration.md on banodoco/astrid-dev main. Verify the owner ruling and current activation record and sign as timeline-integration-orchestrator.
```

## Status

Read `python3 scripts/astrid_dev.py release status 19` and the lane board once opened. Progress lives in the linked task tables.
