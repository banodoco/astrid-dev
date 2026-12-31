# Checks — Release 19 qualification

**Standing task:** Q19-1

Single pre-freeze preparation board and shipping bar for Release 19 under [owner ruling `#5140/8246233937`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8246233937) and [release qualification](../../agent/shared/workstreams/release-qualification.md). Pre-freeze preparation is `$0` and preserves `R19-MW-WITNESS-PREP` (`#5141` stays parked; receiving-proof custody remains with `release-19-lead` until explicit freeze transfer). Do not rebuild a full matrix against moving plan heads; reserve Phase 1 and the verdict for the frozen candidate.

## The bar

- **Tier 1 (blocks shipping):**
  - No new failures by ID vs served Release 18 (`0.1.2`), whole run to whole run, in every repository on every claimed OS (`Linux`, `Windows`, `macOS` per `release-qualification.md#os-coverage-of-the-tier-1-bar`); unrun/skipped platforms are explicitly unqualified, never assumed.
  - Every Release 19 promise works on a real installed build of the frozen candidate: **Molten Live Studio** (Plans 24/41/78), **Fast Timeline & Generation** (Plans 86/75/146/132/54/55/37/80), **Open Timeline read-only foundation** (Plans 130/102/106/100), **Steerable Motion** (Plans 140–143/107/157), **Portable Generation** (Plans 25/47/145/128/125), **Fixes** (Plans 38/09/30/35/63/87/90/121/147), **Plan 156** (`#6791`), and **Website journey** (`#595`).
  - Agent writes open in the App; direct R18→R19 update, forced rollback to exact served R18 tuple, and re-update pass twice (`journey.yml`).
  - Zero harm (no data loss/corruption, broken install/update/rollback, wrong output, unsafe spend/custody); separate owner `PUBLISH GO` on exact SHAs.
- **Tier 2:** Non-harm friction (`#6795`, `#6800`, carried R18 Known Ledger), speed targets with explicit venue limits (`Plan 86` D1 stand-ins), or explicit owner-approved release-note exclusions.
- **Tier 3:** Release 20 cutover (`102/TE-2+`, `130/AOT-6..7`, `76`, `86/TF-0`, `18`), optional stretch (`62`, `92`), and unstarted `Plan 39` (placement only).

## Previous-release reference

Served **Release 18 (`0.1.2`)**, published 27 Dec 2026 (`releases/18/decisions.md`, live manifest `3dbf61ee8234498514d85459454fc8d9e7fea2564445529a9c872704fd87e899`):

| Repository | Served R18 head (promoted `main`) | Reference baseline & known comparator notes |
| --- | --- | --- |
| `banodoco/astrid-runtime` | `319f9492eb8ce8237cd335e706cad25509489fe3` (`bf2ee05eaf`) | Full CI (Linux + macOS); **missing `-rA` per-test report** in `ci.yml` (blocked on `Workflows: write` — see risks); 1 waived xfail (`test_skip_registry.py`) |
| `banodoco/astrid-agent` | `3e5ee204d16b82057cf71b2476a3193448f96b43` (`2f46c6bb8d`) | 32-shard CI (`52813830276` on interim R19 base `ffe5dcab40` has ~894 inherited reds — **base red 12h+**), Lanes `52146846097`, `darwin native` `52048626630`, Windows `journey`/`install-guard`/`runtime-retention`; R18 Known Ledger: 38 Tier-B (`#5752`/`#5834`), 2 stale pin tests (`#1126`), `F-A`, `M-1..M-3` (`#6120`) |
| `banodoco/astrid-app` | `787d6f0ca109762384a478ea66fac0c8ac219dfb` (`fcbaec4fff`) | Vitest, `direct-journey.yml`, `home-apple-webkit`, Playwright E2E; inherited `three-products` `:1582` (`R334.1`) + 2 Linux WebKit frame-sampling cases; post-deploy `#6345` `vision-page-canary` stale assertion |
| `banodoco/VibeComfy` | `d9cdf4dd753df61619ce420feb77793715e5018b` (`da2a237218`) | Installed pin V1; `strict-ready` & `canonical-parity` pre-pytest gate debts carried from R18 |
| `banodoco/Steerable-Motion` | `0a9f98e5d621be274ddefa69f405a929ee8fd4a9` | R18 pack baseline; R19 `release/19/main` at `29cd2d7b89` (`Plan 157` base) |
| `banodoco/astrid-pinokio` / `runpod-lifecycle` | `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` / `f96b87bf6f` | Unbranched `main` / `0.3.1.dev0` pin |

## Checklist

| ID | Item | Tier | Covered by | Kind | Gap | State |
| --- | --- | --- | --- | --- | --- | --- |
| Q19-C1 | Whole-run by-ID regression comparison across all 5 repos & claimed OSes (`Linux`, `Windows`, `macOS`) | 1 | `env/baseline-diff.py`, `scripts/ci_compare.py`, R18 reference set | re-run | `astrid-agent` `release/19/main@ffe5dcab40` ~30/32 unit shards red (~894 ids); `astrid-runtime/ci.yml` missing `-rA` (`Workflows: write`); `baseline-diff.py` count-guard open (`#5476`) | pre-freeze mapped; blocked on base repair + `Workflows: write` |
| Q19-C2 | Direct R18→R19 install, update, forced rollback to exact R18 tuple, and re-update (run twice on frozen tuple) | 1 | `journey.yml` (`journey_hosted_update.py`), Plans 09/30/31/35/38 | re-run | Phase 0 dry-run waits on `38-LAND` (`#1112`) + `Plan 30` (`#1157`) landing; macOS/Windows served rollback & non-Ubuntu-24.04 systemd require native proof or explicit R18-style exclusion | not run (Phase 0 held on `38-LAND`) |
| Q19-C3 | Molten Live Studio installed witness (`24/R1.28`, `41` single content-addressed loader & `DynamicComponentRegistry.ts` deletion, `78/RF.1` + `D2`) | 1 | `releases/19/evidence/molten-witness-run-sheet.md`, Plans 24/41/78 | re-run | Freeze work only; preserves `R19-MW-WITNESS-PREP` (`#5141` stays parked, custody stays with `release-19-lead` until freeze transfer) | parked for freeze |
| Q19-C4 | Fast Timeline & Generation (`86` D1 scenarios, `75` baselines, `146` Deployment Pin Registry, `37` destination, `80` media in place, `54`/`55`/`132` speed & custody) | 1 | `measure/results.md`, Plans 86/75/146/37/80/54/55/132 | re-run | `86/TF-4.1..4.9` in flight (`TF-4.8`/`4.9` venues ruled `R19-TI-86-TF48-TF49-PROOF-VENUES`); `Plan 80` `#1153`/`#600` awaiting Owner `--no-ff`; paid GPU rows (`54/SP-21`, `55/LS-1/13/14`, `132/M`) owner-gated | pre-freeze mapped |
| Q19-C5 | Open Timeline read-only foundation (`130` `AOT-1..5`, `102` `TE-1` rejection fixtures, `100` `NF-1..3`, `106` trace, `126`, `138`) | 1 | Plans 130/102/106/100/126/138 | re-run | `126` 3-repo carry held behind `38-LAND` + `125/EA-2f` landing (`runtime#224`); App repin batched at qualification (`R19-TI-APP-REPIN-BATCHED-AT-QUALIFICATION`) | pre-freeze mapped |
| Q19-C6 | Steerable Motion combined installed journey (`140`–`143`, `107`, `157` latent masking, `67`/`116` carries) | 1 | `releases/19/qualification.md#steerable-motion`, Modal `L40S` `$50` cap (`#5140/8245348602`) | re-run | Lane deadlocked on lapsed permit (`05:00Z`) + `i-0329` root-owned `.gitconfig` dead `git push` (`#4869/8246482747`); `140/SM-11` gated on `SM-10b` + permit; `VibeComfy#264` queued for `--no-ff` | blocked on SM permit + `i-0329` push repair |
| Q19-C7 | Portable Generation & Three.js Worlds (`25`, `47`, `128`, `125`, `145` incl. `TH-3a` ref-only scene save-survival) | 1 | Plans 25/47/128/125/145 | re-run | `astrid-runtime#224` (Plan 125) queued for Owner `--no-ff`; `145/TH-3a` (3-repo ref-only scene) + `TH-4b`/`TH-5`/`R` active | pre-freeze mapped |
| Q19-C8 | Process identity, dependable saving, render & recovery (`38-LAND`, `63`, `87`, `90`, `121`) | 1 | Plans 38/63/87/90/121 | re-run | `38-LAND` (`astrid-agent#1112@217de02df`) Astra `ACCEPT`, 32-shard CI `52915388974` running + `38-LAND-render-route` dispatched; gates `63/CC-13`, `87-03`, `121`, `126` | in flight |
| Q19-C9 | Plan 156 Recorder & Pack Kit (`#6791`) + Website Journey Polish (`#595`/`#6397`) + pre-deploy canary check (`#6345`) | 1 | `astrid-agent#1159` + `astrid-app#602`, `astrid-app#595`, `served-manifest-canary.yml` | re-run | `#1159` 1 `fast checks` `test_721` failure + `#602` 5 `vitest` regressions + Plan 156 `R` pending; `#595` HELD on 7 `[vision-webkit-phone]` globe regressions; `#6345` canary check must run pre-promotion | held on CI regressions |
| Q19-C10 | Open H3 (`149`/`151`) & R19 usertest friction / Known Ledger triage (`#6795`, `#6800`, carried R18 ledger) | 2 | Plans 149/151, `#6795` (frictions 1–39), `#6800` (findings 1–19) | re-run | `open-h3` `$0` floor drained, waiting on owner live-loader pins/GPU budget or park-through-freeze; `#6795`/`#6800` labeled `release:19` for pre-freeze triage | pre-freeze mapped |

### Current Release 19 landing PRs tracked

| PR | Scope / Plan | CI / Gate state (as of 2026-12-31T06:45Z) | Next owner |
| --- | --- | --- | --- |
| `astrid-agent#1156` → `#1153` → `#1154` → `#1157` → `#1160` | Merge-failures, Plan 80, focused-proof diag, Plan 30, Plan 91 slash-ids | **5/5 Lead-certified `NEW=0`**, `MERGEABLE/UNSTABLE` (inherited base red) | `@peteromallet` `--no-ff` |
| `astrid-app#600`, `astrid-runtime#224`, `VibeComfy#263`, `VibeComfy#264` | Plan 80 App, Plan 125 Runtime, `#6717` ready_id, Plan 142 | **4/4 Lead-certified `NEW=0`**, `MERGEABLE/UNSTABLE` (inherited base red) | `@peteromallet` `--no-ff` |
| `astrid-agent#1112` | Plan 38 `38-LAND` (`217de02df`) | Astra `ACCEPT`; 32-shard push CI `52915388974` running + `38-LAND-render-route` dispatched | `fixes-orchestrator` → Lead |
| `astrid-agent#1159` + `astrid-app#602` | Plan 156 / `#6791` (paired, Agent 1st) | Draft; Agent unit `NEW=0`, 1 `test_721` fail; App 5 `vitest` fails; `R` pending | `recorder-pack-kit-20261230` → Lead |
| `astrid-app#595` | Website polish (`#6397`, `b4dc134979`) | HELD on 7 new `[vision-webkit-phone]` globe regressions (`163791126359`) | `r19-website-contributor` → Lead |

## Claims and support matrix

### Missing per-test reports, comparator and venue risks (incorporating `releases/18/retrospective.md:11,23-40`)

| Risk class | Exact issue | Pre-freeze mitigation |
| --- | --- | --- |
| **Missing per-test reports** | `astrid-runtime/.github/workflows/ci.yml` omits pytest `-rA` (`Workflows: write` owner-gated); `env/baseline-diff.py` & `scripts/ci_compare.py` fail closed on non-`-rA` jobs and double-count `call`+`teardown` ids (`#5476`). | Land `-rA` workflow patch before freeze (owner grant) and close `astrid-dev:baseline-diff-count-guard-p2` before Phase 0 baseline lock. |
| **Red shared base & actuator gap** | `astrid-agent:release/19/main@ffe5dcab40` has ~30/32 unit shards red (~894 ids) while `otto-lead-gh` merges green-only; 9 certified PRs stalled 12h+ (R18 retro finding #1). | Owner merges the 9-PR `--no-ff` wave or grants inherited-red bypass; repair `release/19/main` base before freeze so frozen CI is legible. |
| **Hosted macOS/Windows congestion & `#4881` timeouts** | Hosted macOS/Windows runners queue-starve at freeze; 2-vCPU `lanes.yml` shard 4/4 hits 120s timeout (`#4881`, R18 retro finding #6). | Pre-verify AWS EC2 Windows offload route (15-min Tier-3 stall trigger per `release-qualification.md:62-64`) and record native OS exclusions explicitly if unrun. |
| **Post-deploy canary & board/read-tool limits** | `vision-page-canary` failed post-deploy in R18 (`#6345`, retro #4); large boards hit GitHub's 2,500-comment cap (`#2808`, retro #5) and Otto's `COMMENT_PAGE_CAP=10` (1,000 comments, `pulse_events.py:1633`); `gh-overlay` latency times out `otto pulse`. | Rehearse `check-public-vision-production.mjs` against candidate build pre-promotion; keep Qualifier on its own fresh board; track Chairman `RM#22` fixes. |
| **Launch gates (`releases/19/qualification.md:21-28`)** | 0/4 Qualifier pre-activation gates completed yet (named proof hosts & submitters, 1-shard canary receipt <=10m, scheduled+event wake job IDs, own-host `gh` read+post). | Satisfy all 4 gates before dedicated Qualifier activation; Lead retains custody at `$0` until then. |

## Verdict

**PENDING — PRE-FREEZE PREPARATION ONLY.** Release 19 is not frozen, no dedicated Qualifier is launched, and no shipping verdict is issued. Phase 1 and the one-page verdict are reserved for the exact frozen Release 19 candidate.
