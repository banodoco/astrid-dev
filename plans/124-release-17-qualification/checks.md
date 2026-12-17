# Checks — Release 17 qualification

**Standing task:** QP-1

This board is the authoritative 0.1 shipping bar. The [release qualification workstream](../../agent/shared/workstreams/release-qualification.md) defines the procedure; [plan](plan.md) and [inputs](inputs.md) hold authority. The Lead starts an independent Qualifier after Release 16 completion and owner go. Reuse [Release 16 checks](../115-release-16-qualification/checks.md); partial evidence below does not constitute an overall qualification verdict.

## The bar

**Tier 1 — blocks 0.1 shipping:** no new failures by ID vs the served Release 16 reference, every supported installed journey works, Agent writes reopen correctly in the editor, previous-release update/rollback restores exact versions and preserves work, no loss/corruption/wrong output/unsafe billing or custody, and the owner's separate approval names exact SHAs. A broken existing supported capability is not acceptable merely because the defect is inherited. Reproduce historical reports first; no changed assertion, safety check or missing id is hidden.

The integrated acceptance journey: a person on a supported fresh install sets up Astrid and generation using the documented flow, generates and imports media, edits a substantial real project with an agent, saves and reopens after clean and interrupted runs, recovers from a refused/failed task and a retry, renders and exports the correct project, updates/rolls back/re-updates without losing data. Run all materially applicable legs across advertised OS/install/engine combinations; Use CPU, fixture, code-path and recorded evidence for GPU-dependent work; mark live-GPU qualification unqualified-live, not done in Release 17, without blocking completion. Do not claim CPU proof is native GPU proof. OpenShell is deferred to Release 18; no new sandbox path is advertised in 17. Revalidate existing supported behavior and explicitly mark any unqualified Pinokio/fully-local or other routes; owner approves the support matrix before launch.

**Tier 2:** broader non-harm friction, performance measurements against prior release, non-required hardware breadth (record NOT RUN rather than claiming support). Known limits require Lead recommendation and owner agreement.

**Tier 3:** complete green CI programme, host modularisation, new H3, Three.js, speed, richer collaboration, OpenShell 15/123, broader 10/30 installation/Pinokio qualification and 80/18 conveniences. RunPod stays experimental; money safety and accurate outcomes remain Tier 1 for any available paid route.

## Previous-release reference

At Release 16 publication record its served manifest, checks and exact heads; no frozen reference is claimed yet. Use full job logs and retained by-ID sets, with approved comparator limitations explicitly recorded.

| Repository | Previous-release head | Reference set |
| --- | --- | --- |
| astrid-agent | pending Release 16 Final | full CI and Lanes by ID; Plan 115 |
| astrid-runtime | pending | full CI by ID |
| astrid-app | pending | tests/Lanes/E2E, Vitest ids where available |
| VibeComfy | pending | matching fast suite by ID and required hosted checks |
| astrid-pinokio and any shipped pack / tool pin | pending | exact published identity, required journey/pack checks |

## Checklist

| ID | Item | Tier | Covered by | Kind | Gap | State |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | Whole-run regression comparison and required gates on frozen tuple; expiring quarantines dispositioned | 1 | Plan 115 rows 1a–d; 31; retained 39/91 shipping selectors | re-run | frozen tuple and served reference recorded; comparator limitations, inherited failures, missing IDs and unrun cases remain | 16 Dec frozen comparison complete within the stated limits; [re-cut disposition](../../releases/17/evidence/qualification/2026-12-16-qp3-recut-disposition.md). Agent Linux CI vs served: 0 new, 969 inherited, 119 fixed, 66 missing; Lanes vs reviewed: 0 new, 843 inherited, 1 fixed, 0 missing. Darwin and Windows have only the named pair-specific owner dispositions; missing and skipped IDs remain visible. App Vitest: 0 new vs served; E2E: 87 inherited occurrences, four visual cases unrun; Lanes 5/5. Served App build `ee1c866a` is distinct from manifest metadata; reference and full limitations are in the disposition. The [15 Dec interim buckets](../../releases/17/evidence/qualification/2026-12-15-q1-independent-ids.md) remain historical, not the frozen verdict. |
| Q2 | Fresh install and supported engine readiness: existing and no usable target, exact-plan setup, real compute and first result visible in editor; interrupted install/download resumes or refuses truthfully | 1 | Plans 93/94 C/D/I/J, R16 landed Plan 90 producer, 09; #581/#2300/#1731 | re-run | supported route and hardware proof pending; Linux CPU refusal and generation remain open | Partial Linux frozen lifecycle receipts: [fresh 1 and 2](../../releases/17/evidence/qualification/2026-12-16-qp4-linux-lifecycle.md) verify the scoped installed App/Agent/Runtime tuple and two audio tasks in separate epochs. They do not prove continuous same-incarnation service, actual target discovery, no-target refusal or generation output. Next-number update is a stand-in. Final updater disappearance not observed. The earlier #813 diagnostic pair and service-clock concern are historical evidence, not this frozen tuple. Mac/Windows unqualified pending native hardware; Q2 not passed. |
| Q3 | Direct install update/rollback/re-update; lived-in state, space and refusal; uninstall/reinstall; no orphan processes or another install stopped; default pack exact pin compatibility. Verify existing supported Pinokio/fully-local routes, explicitly disposition unqualified routes | 1 | 09/38, R16 publisher and prior 29/31/10/30 witnesses where applicable; #2647/#2582/#825 | re-run | remaining lifecycle, supported routes, native venues and independent final-updater exit remain pending | Partial frozen Linux evidence: [four serial lifecycle receipts](../../releases/17/evidence/qualification/2026-12-16-qp4-linux-lifecycle.md) include two fresh and two rollback/re-update jobs. Both rollbacks restore the scoped R16 tuple and saved revision and preserve the later edit through re-update, within documented projection exclusions. Final updater disappearance was not independently observed; faulted-unit cleanup is a separate observation. Fresh next-number update is a stand-in, not R16-to-R17 proof. Refusal, repair/removal, other routes and native legs remain open; Q3 not passed. The [13 Dec readiness](../../releases/17/evidence/qualification/qp3-verdict-lines-2026-12-13.md) is historical. |
| Q4 | Generate/import existing advertised workflows, default H3/NKD, correct metadata and exact admitted output; no unsupported new capabilities advertised | 1 | 66/67, 93/94, 79 and existing media paths, 38/122; #2324 | re-run | original cut lacked default-NKD pin; [landed App source pins both packs](../../releases/17/evidence/forward-baseline-2026-12-04/app/README.md); served reference and installed qualified routes pending | unqualified: landed source pin is not installed generation proof; publication and installed confirmation pending |
| Q5 | Real editor and Agent mutations, add-only, concurrent writers, truthful commit outcomes, ordered Undo/Redo, refused/unknown save recovery and large timeline preserved across restart | 1 | 63/121 (04 verdict), existing media paths; 115 row 4, #1246/#1402/#732/#1347/#2284/#1793/#1521 | re-run | join exact parity/soak and real-route sweep; large-media saving path unqualified pending Plan 79; DS-5/DS-6 carried to R18 in [#2789](https://github.com/banodoco/astrid-dev/pull/2789) per [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7396111856); no R17 claim for that path | open: frozen R17 independent saving proof not run; large-media path unqualified |
| Q6 | Actual substantial project preview, seek, render and export correct authored result; supported launch on Mac/Linux/Windows where advertised; retry after preview failure | 1 | 87 prior heavy render, 79, 122 I2–I4/I8–I11; #1469/#1500 | re-run | reverify reports against installed build; no wrong output | interim App `7a259204`: 36 timeline and 3 export failure occurrences inherited vs cut; five viewing-parity titles occur once in each registering spec: `player-export-frame-parity.spec.ts` (`ORIGINAL_640`) and `player-export-normal-profile-native1920.spec.ts` (`NORMAL_PROFILE_NATIVE1920`). All ten AP-12 cases remain venue-blocked by the browser-lock marker before product assertions; neither profile is proved passing. Current Lanes quick-journey passed. Fake-route, publisher and browser-lock clusters are routed; object abort cause and installed impact remain open. Real-project render and frozen-candidate proof NOT RUN; [15 Dec readiness](../../releases/17/evidence/qualification/2026-12-15-qp3-readiness.md) |
| Q7 | Failed/cancelled/lease-lost task and unclean restart recover through supported route; next task works, scratch/custody and queued intent accounted, no unauthorized stop or replay | 1 | 38, existing Pinokio proof, 122 task recovery cause #1514/#1472/#1473/#1474/#1475/#1502 | re-run | existing proof map first; missing leg becomes bounded new row after QP-3 | interim Agent `6f8d0f18`: all eight historic Q7 witness IDs still fail and are inherited by the served CI comparison; Runtime prior witnesses 313 passed. IDs and limits in [15 Dec readiness](../../releases/17/evidence/qualification/2026-12-15-qp3-readiness.md); installed frozen recovery receipt NOT RUN; [separate proposed cancellation and restart specifications](../../releases/17/evidence/qualification/2026-12-17-q7-missing-witnesses.md) are records only, outside active dispatch |
| Q8 | New OpenShell sandbox and extensions | 3 | 15/123 deferred to Release 18 | N/A | Not shipped or advertised by Release 17; existing security/custody gates remain in Q3/Q7/Q9 | not run yet |
| Q9 | Paid safety even if experimental: no unconsented claim, bounded expiry/cancel/release and truthful failure, no duplicate charge or unsafe retry | 1 | 94-P, existing paid-lifecycle/38, audit paid-safety cause | re-run | no-spend negatives and code-path proof only; no paid runs | partial frozen no-spend controls; four inherited unit and 15 inherited integration failures remain visible, applicable composition/cleanup and retry evidence unproved. [Q9 evidence and limits](../../releases/17/evidence/qualification/2026-12-17-q9-no-spend.md); rental is excluded from the supported R17 journey ([scope decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7804444156)), but [installed discovery advertised it](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7797852324) and disabled status is unproved; no live billing proof |
| Q10 | Integrated cold → create → save → reopen → render → update → reopen journey and one substantial real project, all named applicable supported matrix legs | 1 | joined applicable Tier 1 Q2–Q7 and Q9, prior Plan 115 and existing direct/Pinokio journeys | re-run | QP-3 maps any missing seam; run native repeat where timing sensitive | NOT RUN, gated on the cut and QJ-1; see [qp3-verdict-lines-2026-12-13](../../releases/17/evidence/qualification/qp3-verdict-lines-2026-12-13.md) |
| Q11 | Exact served version/manifest, no harm and owner go | 1 | existing R16 Plan 31 publication path, Qualifier judgement and Lead | re-run | freeze and separate owner decision pending | readbacks done, final read NOT RUN; see [qp3-verdict-lines-2026-12-13](../../releases/17/evidence/qualification/qp3-verdict-lines-2026-12-13.md) |
| Q12 | Non-blocking friction, reporting and prior-release speed comparison | 2 | 122, 115 Tier 2; 85 method | re-run | note limitations, don't demand 0.2 targets | NOT RUN, limit stated; see [qp3-verdict-lines-2026-12-13](../../releases/17/evidence/qualification/qp3-verdict-lines-2026-12-13.md) |
### Rulings

- Reproduce old issue reports on the exact installed Release 16 base before assigning repairs, then reprove on Release 17 candidate. Credit actual existing fixes. See the [audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md).
- Every PASS needs an exact tuple, test/command, machine and receipt. CPU/simulated PASS is not a native PASS; missing/unrun is not PASS. A named limit removes an advertised promise only by explicit owner decision. No supported harm or false ready/saved result waived.
- No new hardware, spending, publication or credentials are authorized. Do not use the owner's machines without specific approval. Freeze is set from evidence needs rather than a date alone.

## Claims and support matrix

| Claim or matrix row family | Owner and proof join |
| --- | --- |
| Linux standard install and local supported GPU route (proof-only; unqualified-live) | hardening 09/94 and R16 Plan 90 producer; Q2/Q3/Q4/Q6/Q7/Q10 |
| Windows 11 direct and portable where advertised; macOS Apple Silicon direct | hardening 09/38/94; native real-machine cells Q2/Q3/Q6/Q10, explicit no-local-GPU route if applicable |
| Pinokio hosted and fully local by OS | Existing support/no-regression verification by 09/38/122 and Qualifier; full 10/30 programme deferred; owner must explicitly approve any unqualified-route limit |
| Existing ComfyUI Desktop, Portable, Git and Pinokio | 93/94; Q2/Q4, each named supported route separately |
| NVIDIA RTX 20/30/40/50 cells on Windows/Linux | 94-I records eight cells PASS/FAIL/NOT RUN and exact compute configuration; only agreed and proved supported cells advertised |
| Saving, concurrent writers, existing media and Undo/Redo | 63/121 (04 verdict), 122; Q5/Q10, actual installed project; new Plan 80 work deferred |
| OpenShell Linux x86_64 KVM preview and extensions | 15/123 deferred to 18, Q8 Tier 3; no Release 17 sandbox claim |
| RunPod experimental and any available paid route | 94-P/38; Q9, no-spend negatives and code-path proof only |
| Every plan's remaining claims | Qualifier records each at plan PR landing, maps to row or asks for named support decision |

### Initial support and proof inventory (3 Dec 2026)

These are required or existing routes, not passes. Native machine availability and exact version are open where unspecified; each cell needs its own exact tuple, receipt and venue. The matrix does not authorize removal of support.

| Route / claim | Checklist join | Present disposition |
| --- | --- | --- |
| Linux standard direct install, update, rollback, repair and removal | Q2/Q3/Q10 | Required; Linux hosted CPU may be used, real installed receipts pending. |
| Windows 11 direct and Apple Silicon macOS direct | Q2/Q3/Q6/Q10 | Required; native venues and receipts pending; no new machine authorized. |
| Linux CPU and existing compatible ComfyUI; H3/NKD and existing workflows | Q2/Q4/Q6/Q7/Q10 | Required; actual compute and admitted output pending. CPU is not GPU proof. |
| Existing Desktop, Portable, Git and Pinokio ComfyUI environments; managed Windows/Linux setup | Q2/Q4/Q10 | Required applicable routes separately; one Windows managed route, not both. Setup through requirements preview remains in scope. The 94-J apply-dependent end is **unqualified, waits for Plan 90 in Release 18**; do not call preview apply ([Lead](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7383909372)). |
| NVIDIA RTX 20/30/40/50 on Windows and Linux | Q2/Q4/Q6/Q10 | Eight live cells NOT RUN; unqualified-live; no GPU authority. |
| Existing Apple Silicon MPS | Q2/Q4/Q6/Q10 | Live GPU unqualified; no managed Mac provisioning claim. |
| Genuine Pinokio hosted and fully local, and other existing install/update routes | Q3/Q7/Q10 | Existing must not regress; full programme deferred. Mark unproved routes unqualified; no support withdrawal without owner decision. |
| Experimental RunPod and other available paid routes | Q9 | Existing must not regress; no-spend negatives and code-path proof only. Consent, cost, expiry and cleanup safety remain required. |
| Agent writes, save, concurrency, undo/redo, media and substantial project | Q5/Q6/Q7/Q10 | Required on installed candidate; parity, recovery and render receipts pending. |
| Other OS/versions, vendors, combinations; OpenShell | Q8 | Unqualified where not proved; OpenShell new work Tier 3/deferred. No blanket VRAM floor. |

#### Existing environment routes

Each route requires its own applicable installed receipt. No route is passed by this inventory; the platform and venue for each receipt remain to be established.

| Existing environment | Q2 discovery / readiness | Q4 existing workflow / output |
| --- | --- | --- |
| ComfyUI Desktop | pending | pending |
| ComfyUI Portable | pending | pending |
| ComfyUI Git | pending | pending |
| ComfyUI in Pinokio | pending | pending |

#### NVIDIA live proof cells

No live GPU venue is authorized. Every cell is **NOT RUN / unqualified-live**; no compute configuration or result is inferred. This is a proof disposition, not a withdrawal of support.

| OS | RTX 20 | RTX 30 | RTX 40 | RTX 50 |
| --- | --- | --- | --- | --- |
| Windows | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| Linux | NOT RUN | NOT RUN | NOT RUN | NOT RUN |

### Draft support matrix, QP-2 (12 Dec 2026): SIGNED AS WRITTEN by the owner on 13 Dec 2026, not a verdict

**Signature:** `DECISION (owner, QP-2): sign as written`, recorded by the Lead in #2757 comment 7678099339 (reply to the decision request, #2696 comment 7672500309). Answers 1, 2, 3, 5 and 6 stand as recommended. Answer 4: the owner names the Mac and Windows machines separately for about 15 to 16 Dec; if none is named by the freeze, the native-only legs stay *unqualified, pending native* in the matrix and the release notes, and do not block the cut.

Status words, kept apart on purpose:

- **Required**: proof is required; it is not a pass.
- **Unknown**: no fact is recorded.
- **NOT RUN**: the R17 proof was not attempted.
- **Unqualified-live**: needs a live GPU or paid run that is not authorized.
- **Unqualified-native**: a hosted runner cannot exercise it. Per the [Lead ruling](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7659289499) (item 5) such a cell is shown as *pending a native run*, arranged by the Lead with the owner; it is not treated as withdrawn.
- **Unqualified-marked**: not proved at verdict time, not advertised as qualified, support not withdrawn.

No row withdraws or weakens existing support; a support reduction still needs owner approval (D3). Proof venues below are proposals to the owner; no machine is authorized beyond what the rulings name.

| Cell | Class | Proof venue (QP-3) | Today |
| --- | --- | --- | --- |
| Linux standard direct install; update, forced rollback, re-update, repair and removal; lived-in state and refusal witnesses | qualified-required | Real installed receipts on a Linux venue the Lead names (no machine is authorized yet); hosted Linux CPU may supplement | NOT RUN. Distro and version unknown. |
| Windows 11 direct and portable where advertised; same lifecycle legs and witnesses as Linux (forced rollback, lived-in state, refusal) | qualified-required | Hosted Windows jobs under the [job-order attestation](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409054807); legs hosted runners cannot exercise are unqualified-native (pending native) | Hosted legs NOT RUN; native legs unqualified-native. Runner version unknown until a job is read. |
| Apple Silicon macOS direct; same lifecycle legs and witnesses | qualified-required | Hosted macOS jobs where they can exercise it (runner architecture recorded when read); the rest unqualified-native (pending native) | Hosted legs NOT RUN; native legs unqualified-native. |
| Linux CPU and existing compatible ComfyUI; default H3/NKD and existing generation workflows | qualified-required | Same Linux venue, CPU only: actual output and no-usable-target refusal | NOT RUN. CPU is not GPU proof. |
| Existing ComfyUI Desktop, Portable, Git and Pinokio environments, each separately; managed Windows/Linux setup | qualified-required where applicable | Per route on the OS where it exists; one Windows managed route, not both. Setup through requirements preview is in scope; the 94-J apply-dependent end is **unqualified, waits for Plan 90 in Release 18** (do not call preview apply; [Lead](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7383909372)) | The eight Q2/Q4 cells in "Existing environment routes" above: NOT RUN; applicable OS per route unknown until the owner names it. |
| Genuine Pinokio hosted and fully local by OS, and other existing install/update routes | existing-must-not-regress | Existing proof map first (09/38/122); full 10/30 programme deferred | Existing proof map: NOT RUN (QP-3). Which prior legs are proved: unknown. Any leg still unproved at verdict: unqualified-marked, not withdrawn. |
| NVIDIA RTX 20/30/40/50 on Windows and Linux (eight cells) | proof-only; unqualified-live | No live venue. Code-path, CPU, fixture and prior recorded evidence only | All eight cells NOT RUN. No GPU authority. |
| Existing Apple Silicon MPS | proof-only; unqualified-live | No live venue. Code-path, CPU, fixture and prior recorded evidence only; existing compatible environment, no managed Mac provisioning claim | NOT RUN. |
| RunPod experimental and other available paid routes | existing-must-not-regress | No-spend negatives and code-path proof only: consent, cost, expiry, cleanup | No-spend negatives NOT RUN; live paid leg unqualified-live. No paid run. |
| Agent writes, save, concurrent writers, undo/redo, existing media, substantial-project render and export, failed/cancelled-task recovery | qualified-required | Installed candidate: 63/121 parity, 122 receipts, render and recovery receipts | NOT RUN on a frozen candidate. The large-media saving path stays unqualified (Plan 79; DS-5/DS-6 carried to R18, [#2789](https://github.com/banodoco/astrid-dev/pull/2789)); the named limits in "Named unproved limits" below stand. |
| OpenShell Linux x86_64 KVM preview and extensions | unqualified (Tier 3) | None; deferred to Release 18 | No R17 claim. |
| Other OS, versions, vendors and combinations | unqualified-marked | None | Not advertised as qualified; no support withdrawal inferred; no blanket VRAM floor. |
| Every plan's remaining claims | per claim | Recorded at plan PR landing; mapped to a row or sent for a named support decision | See the QP-1 reconciliation (PR #4329) once merged. |

Served Release 16 manifest readback of 12 Dec (a manifest readback only: not an installed tuple, not a by-ID reference; the Previous-release table above still reads pending for that reason): Agent `d6e0ef6334ec20598eb9a6d9c290989dde7bd727`, Runtime `d4274c6be12eda6662d64c164490edc742fdda34`, VibeComfy `c6c897c24556cadf6b36b0ec2e8235bcfad3600c`, lifecycle `9f88ef7640bc664f697112d966ecefa123d44340`, source `0b92279147d42f8d3b9300cbf0fef6534d54db63`, manifest release 16 / version 0.1.0, packs `astrid_motion` and `h3_nkd_steering` at poms_packs `81dcf0b499217532140b3392b723b28575e6f7af`; Pinokio identity not read. The live manifest's `app.sha` is `a35281c41a54a252273404752f326bc66d59ec46`. No R16 record carries that full SHA; it is also the R17 forward-baseline App head and the `app.sha` still in the `release/17/main` manifest, and its short form appears only as an inherited-from parent in the R16 retrospective. That is a finding, not a pass (see [qp2-baseline-2026-12-12](../../releases/17/evidence/qualification/qp2-baseline-2026-12-12.md)). The `release/17/main` App manifest pins Agent `a2551e02d559eecd88e80ab78c466f5617828111` and VibeComfy `9d176376d809e08d4208d1521c205dc69696c92f`, which differ from the served values.

#### Decisions the owner needs

1. Which App SHA is "the served Release 16 App": the live-manifest `a35281c4`, or a recorded App SHA. The records name `3d3fbe07163083e1b5237842da9e3e387bc8cfe2` (shipping tuple), `ae34bed22a2d12cfc9b27b79cdc91d71623aaba7` (NKD successor), `3fa332ac` (publication), `49c6cf26` (candidate manifest commit), `f5ac9a2f3625b78b3de78bdcb5a3b0dd622556d2` (embedded candidate manifest) and `5aeb9dfb878a3b65955192d4dadf6ffc737c4f34` (Phase 1 freeze).
2. Which OS each existing environment route (Desktop, Portable, Git, Pinokio) is advertised on, so each pending cell gets one venue.
3. Which Windows managed route is selected (one, not both).
4. Native Mac and Windows runs for the unqualified-native cells: the Lead arranges them with the owner; the owner names the machines and the time.
5. Which Linux venue takes the installed receipts.
6. Accept the by-ID reference limits in [qp2-baseline-2026-12-12](../../releases/17/evidence/qualification/qp2-baseline-2026-12-12.md): no retained served per-ID pass/fail file for any repo. Agent has only the 43-ID served-only-absences list, unit and Darwin counts and log hashes for run `47052288252`, with no served Lanes run; Runtime, App, VibeComfy and poms_packs have no served run recorded.

### Named witnesses (12 Dec 2026)

Q7 (failed, cancelled or lease-lost task recovery), by test file, per Lead RULING [#2696 7661787075](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7661787075): Runtime `tests/test_runtime_lease_expiry_reads.py`, `tests/test_fail_closed_g28.py`, `tests/test_runtime_child_delegation.py`, `tests/test_a5_runtime_conformance.py`; Agent `tests/integrations/test_generic_host_runtime_restart.py`, `tests/core/execution/test_bug14_settlement_liveness.py`, `tests/core/execution/test_fail_closed_g28.py`, `tests/core/execution/test_generic_host_child_bridge_d18.py`, `tests/core/execution/test_delegated_publication_transport_g31.py`. At agent `f7efe996` eight of these fail and all eight are in the inherited 90; Q7 is red with inherited failures by id. The full map of the other named witnesses is in [qp3-witness-map-2026-12-12](../../releases/17/evidence/qualification/qp3-witness-map-2026-12-12.md).

## H3 qualification join

Per the [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7412073572), H3 does not gate the freeze or Plan 124 merely by being in scope. H3 plans or rows landed on `release/17/main` by freeze join the candidate and the core bar: exact receipts, no harm on supported journeys and no advertised capability that is unqualified. Unlanded rows make no R17 claim. Q4's installed regression checks cover existing R16 single-pass and default NKD promises; a new H3 capability joins Q4 only if landed, with CPU, fixture or code-path evidence. GPU or generation-output proof is **unqualified-live**, not advertised as qualified and not blocking under the $0/no-GPU ruling. Each closing H3 plan sends exact SHAs, selectors and unqualified-live or unqualified-native limits through the H3 orchestrator to #2757. Hosted macOS/Windows proof follows the [job-order attestation](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409054807); what those runners cannot exercise is unqualified-native. Plan 107 is owner-held and outside the candidate unless that hold is lifted. The support matrix remains unchanged.

## Named unproved limits

- **Q5 / Plan 121 recovery:** Successful retry after an actual conflict-record fsync failure in one history is unproved. Per the [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7410690278), Release 17 closure does not require that combined claim. Two separate repository-owned test obligations remain: an untyped same-head fsync failure with no save, followed by a successful exact-body and exact-key retry with the suffix completing; and a real attributable moved conflict with fsync failure, exact restart custody and an exact-body and exact-key retry that remains in conflict, without the restore probe clearing the historical conflict. Both require their specified controls and evidence; neither is marked passed here. This limit is not a claim that the combined success is impossible, a support withdrawal, or a waiver of supported harm.

## Verdict

No verdict yet. On the frozen candidate the independent Qualifier records Tier 1 evidence, any unadvertised-route limits and Tier 2 dispositions, with the Lead's recommendation and separate owner approval. Release 17 is the 0.1 milestone only when this bar is actually met.
