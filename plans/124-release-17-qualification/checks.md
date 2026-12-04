# Checks — Release 17 qualification

**Standing task:** QP-1

This board is the authoritative 0.1 shipping bar. The [release qualification workstream](../../agent/shared/workstreams/release-qualification.md) defines the procedure; [plan](plan.md) and [inputs](inputs.md) hold authority. The Lead starts an independent Qualifier after Release 16 completion and owner go. Reuse [Release 16 checks](../115-release-16-qualification/checks.md); no row below is claimed passed.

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
| Q1 | Whole-run regression comparison and required gates on frozen tuple; expiring quarantines dispositioned | 1 | Plan 115 rows 1a–d; 31; retained 39/91 shipping selectors | re-run | served reference and frozen tuple pending; [VibeComfy candidate logs recovered](../../releases/17/evidence/cut-baseline-2026-12-03/vibecomfy-reference.md) | open: cut comparisons recorded with limits; frozen run not done |
| Q2 | Fresh install and supported engine readiness: existing and no usable target, exact-plan setup, real compute and first result visible in editor; interrupted install/download resumes or refuses truthfully | 1 | Plans 93/94 C/D/I/J, R16 landed Plan 90 producer, 09; #581/#2300/#1731 | re-run | actual support matrix, R16 producer and hardware authority pending | not run yet |
| Q3 | Direct install update/rollback/re-update; lived-in state, space and refusal; uninstall/reinstall; no orphan processes or another install stopped; default pack exact pin compatibility. Verify existing supported Pinokio/fully-local routes, explicitly disposition unqualified routes | 1 | 09/38, R16 publisher and prior 29/31/10/30 witnesses where applicable; #2647/#2582/#825 | re-run | owner support matrix, native venues and prior-release reference pending; full 10/30 programme deferred | not run yet |
| Q4 | Generate/import existing advertised workflows, default H3/NKD, correct metadata and exact admitted output; no unsupported new capabilities advertised | 1 | 66/67, 93/94, 79 and existing media paths, 38/122; #2324 | re-run | original cut lacked default-NKD pin; [landed App source pins both packs](../../releases/17/evidence/forward-baseline-2026-12-04/app/README.md); served reference and installed qualified routes pending | unqualified: landed source pin is not installed generation proof; publication and installed confirmation pending |
| Q5 | Real editor and Agent mutations, add-only, concurrent writers, truthful commit outcomes, ordered Undo/Redo, refused/unknown save recovery and large timeline preserved across restart | 1 | 63/121 (04 verdict), existing media paths; 115 row 4, #1246/#1402/#732/#1347/#2284/#1793/#1521 | re-run | join exact parity/soak and real-route sweep; large-media saving path unqualified pending Plan 79; DS-5/DS-6 carried to R18 in [#2789](https://github.com/banodoco/astrid-dev/pull/2789) per [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7396111856); no R17 claim for that path | open: frozen R17 independent saving proof not run; large-media path unqualified |
| Q6 | Actual substantial project preview, seek, render and export correct authored result; supported launch on Mac/Linux/Windows where advertised; retry after preview failure | 1 | 87 prior heavy render, 79, 122 I2–I4/I8–I11; #1469/#1500 | re-run | reverify reports against installed build; no wrong output | not run yet |
| Q7 | Failed/cancelled/lease-lost task and unclean restart recover through supported route; next task works, scratch/custody and queued intent accounted, no unauthorized stop or replay | 1 | 38, existing Pinokio proof, 122 task recovery cause #1514/#1472/#1473/#1474/#1475/#1502 | re-run | existing proof map first; missing leg becomes bounded new row after QP-3 | not run yet |
| Q8 | New OpenShell sandbox and extensions | 3 | 15/123 deferred to Release 18 | N/A | Not shipped or advertised by Release 17; existing security/custody gates remain in Q3/Q7/Q9 | not run yet |
| Q9 | Paid safety even if experimental: no unconsented claim, bounded expiry/cancel/release and truthful failure, no duplicate charge or unsafe retry | 1 | 94-P, existing paid-lifecycle/38, audit paid-safety cause | re-run | no-spend negatives and code-path proof only; no paid runs | not run yet |
| Q10 | Integrated cold → create → save → reopen → render → update → reopen journey and one substantial real project, all named applicable supported matrix legs | 1 | joined applicable Tier 1 Q2–Q7 and Q9, prior Plan 115 and existing direct/Pinokio journeys | re-run | QP-3 maps any missing seam; run native repeat where timing sensitive | not run yet |
| Q11 | Exact served version/manifest, no harm and owner go | 1 | existing R16 Plan 31 publication path, Qualifier judgement and Lead | re-run | freeze and separate owner decision pending | not run yet |
| Q12 | Non-blocking friction, reporting and prior-release speed comparison | 2 | 122, 115 Tier 2; 85 method | re-run | note limitations, don't demand 0.2 targets | not run yet |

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

## H3 qualification join

Per the [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7412073572), H3 does not gate the freeze or Plan 124 merely by being in scope. H3 plans or rows landed on `release/17/main` by freeze join the candidate and the core bar: exact receipts, no harm on supported journeys and no advertised capability that is unqualified. Unlanded rows make no R17 claim. Q4's installed regression checks cover existing R16 single-pass and default NKD promises; a new H3 capability joins Q4 only if landed, with CPU, fixture or code-path evidence. GPU or generation-output proof is **unqualified-live**, not advertised as qualified and not blocking under the $0/no-GPU ruling. Each closing H3 plan sends exact SHAs, selectors and unqualified-live or unqualified-native limits through the H3 orchestrator to #2757. Hosted macOS/Windows proof follows the [job-order attestation](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7409054807); what those runners cannot exercise is unqualified-native. Plan 107 is owner-held and outside the candidate unless that hold is lifted. The support matrix remains unchanged.

## Named unproved limits

- **Q5 / Plan 121 recovery:** Successful retry after an actual conflict-record fsync failure in one history is unproved. Per the [Lead decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7410690278), Release 17 closure does not require that combined claim. Two separate repository-owned test obligations remain: an untyped same-head fsync failure with no save, followed by a successful exact-body and exact-key retry with the suffix completing; and a real attributable moved conflict with fsync failure, exact restart custody and an exact-body and exact-key retry that remains in conflict, without the restore probe clearing the historical conflict. Both require their specified controls and evidence; neither is marked passed here. This limit is not a claim that the combined success is impossible, a support withdrawal, or a waiver of supported harm.

## Verdict

No verdict yet. On the frozen candidate the independent Qualifier records Tier 1 evidence, any unadvertised-route limits and Tier 2 dispositions, with the Lead's recommendation and separate owner approval. Release 17 is the 0.1 milestone only when this bar is actually met.
