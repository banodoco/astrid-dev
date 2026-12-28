# Release 18 retrospective

Run by the Release 18 Lead (`release-18-lead`, EC2 host `i-0503dacef22a00b64`) on 28 December 2026 after Release 18 (`0.1.2`, Option A) was published to `main`, deployed on Railway (`8890704809`), and verified live at `https://astrid.haus/` (`release_record.py verify 18` exit `0`, `build.json` serving `release: 18` at `fcbaec4fff91e7783064570d19d80219508d1899`, manifest `3dbf61ee8234498514d85459454fc8d9e7fea2564445529a9c872704fd87e899`), following [retrospective](../../agent/roles/leader/retrospective.md). Inputs:

- [releases/18.md](../18.md) (Final, immutable at `97ffc606ea30a49579b4d2991fc80d88cc86fa5d`, `#6318`), [releases/18/decisions.md](decisions.md), [releases/18/release-notes.md](release-notes.md), [releases/18/promotion-runbook.md](promotion-runbook.md), [releases/18/checks.md](checks.md) (`#5728`, `a96b96bc`), and [2026-12-27-approved-13-plan-split.md](evidence/2026-12-27-approved-13-plan-split.md);
- the Lead boards (`#4341` archived at comment cap, `#6098` active), Qualifier board (`#5722`), Release 19 Lead board (`#5140`), Initiative Lead board (`#5476`), lane boards (`#4080`, `#4074`, `#4449`, `#4423`, `#4418`, `#4869`), and Chairman boards (`peteromallet/2nd-Renaissance-Man#1` and `#22`);
- live production verification (`https://astrid.haus/build.json`, `https://astrid.haus/install-manifest.json`, `release_record.py verify 18`), `served-manifest-canary.yml` run `52190508733`, live product `main` heads, open PR queues, `release_branches.py check 18`, [releases/19.md](../19.md), and the [Release 17 retrospective](../17/retrospective.md).

## Governing thought

Release 18 (`0.1.2`) shipped cleanly onto `main` and deployed to Railway production in ~2 minutes with zero harm regressions, `9/9` Modal L40S default generation slots qualified (`$0.286 / $50.00`), and zero-pause Release 19 lane continuity under Option A + B2. Its largest delays were recurring structural friction rather than product defects: broker token permission gaps (`gh pr ready`/`merge`/`close`) requiring owner manual intervention at publication, multi-day qualification rebuild and shard-CI waits after the 24 Dec cut, recurring cut-and-carry record reconciliation across 13 residual plans, host/scheduler machinery faults (`t3.small` OOM, duplicate role-session overlap, board comment-cap cutover), and a stale post-deploy production canary check (`#6345`) caught only after live promotion.

## Timeline and waits (UTC)

| Time | Event | Wait / Cause |
|---|---|---|
| 12 Dec 2026 | Release 18 opened early alongside Release 17 (4 lanes + `agent-green`; OpenShell cancelled same day) | |
| 13 Dec 18:50 | Owner paused Release 18-exclusive work (`#4341/7678100885`) to protect Release 17 qualification; `timeline-fit` and `steerable-motion` added 13–14 Dec | ~35 h pause for R17 cut/qualification |
| 15 Dec 05:39 – 16 Dec | Scoped RESUME (`portable-generation`, then 4 lanes + `steerable-motion`); free Muse Ember window ended 16 Dec 07:59Z → switched to DeepSeek Flash `N`; paid use and caps lifted 16 Dec | Mid-release worker route transition & host re-bootstrap |
| 19 Dec 13:22 – 16:57 | Release 17 published; R18 Lead adopted orphaned R17 plans onto live R18 lanes (`#5098`) and completed all four `release/17/main` → `release/18/main` forward-merges (`R152`) | ~3 h 35 m R17→R18 forward-merge |
| 20 Dec 2026 | Owner handover to EC2 `release-18-lead` (`#4341/7893954267`) and parallel Release 19 early start on dedicated EC2 hosts (`#5140`) | |
| 23 Dec 2026 | Owner Option A + B2 atomic carry ruling (`#4341/7978572360`, `#4341/7996024035`): 10 whole plans + 6 partial plans carried to Release 19 with zero worker pause | |
| 24 Dec 04:14:19 | Release 18 **Cut / Freeze** (`#4341/8020162738`): Runtime `ee56b544d1`, Agent `db6f9b3532`, App `0e1c937072`, VibeComfy pin `d9cdf4dd75` | |
| 26 Dec 03:01 | Lead board `#4341` hit GitHub's comment cap threshold → archived & cut over to `#6098` (`#6099` merged `521cbed7`); Lead host swapped from OOM-prone `t3.small` `i-02bd94893b3803f7c` to `t3.large` `i-0503dacef22a00b64` (`#6098/8084773800`) | Unwarned comment-cap cutover + OOM host swap |
| 26–27 Dec | Option A qualification tuple built (`Runtime 319f9492eb`, `Agent 3e5ee204d1`, `App 787d6f0ca1`), Phase-1 Modal L40S GPU validation passed (`9/9`, `$0.286`), 13-plan carry/pause split reconciled (`#6253` merged 27 Dec 04:05Z; `#6179` superseded by `#6318`) | **~3 d 14 h** from 24 Dec cut to owner `PUBLISH GO` (Option A fixes, hosted `lanes.yml` + `darwin native` runs, and manual carry-plan reconciliation) |
| 27 Dec 18:46:53 | Owner granted exact-SHA Option A `PUBLISH GO` (`#6098/8127783753`) conditional on Condition 1 (`Agent #1126`/`App #584` disposition) & Condition 2 (Qualifier `ACCEPT`) | |
| 27 Dec 19:13:33 | Final PR [`#6318`](https://github.com/banodoco/astrid-dev/pull/6318) opened (13-plan split + `decisions.md`/`release-notes.md`/`promotion-runbook.md` + `releases/18.md` Final) | |
| 27 Dec 20:13:01 | `astrid-r18-qualifier` cleared Condition 2 and posted Verdict **`ACCEPT`** (`#6098/8129448585`, `R360.4` `#5722/8129334668`) | ~1 h 26 m from GO to Qualifier `ACCEPT` |
| 27 Dec 21:28:34 | `@peteromallet` merged Final PR `#6318` (`<FINAL_DEV_SHA>=97ffc606ea30a49579b4d2991fc80d88cc86fa5d`) | ~2 h 15 m from `#6318` open (24-shard CI + owner merge; EC2 broker lacked merge permission) |
| 27 Dec 23:38:13 | `@peteromallet` marked `#5728` ready & merged (`a96b96bc`) and closed superseded Draft `#6179` | **~2 h 10 m** between `#6318` merge and promotion execution (EC2 broker lacked `gh pr ready`/`closePullRequest` and product `main` push/merge) |
| 27 Dec 23:47 – 23:49:14 | Product `--merge` PRs landed in order: Runtime `#211` (`bf2ee05eaf`), VibeComfy `#255` (`da2a237218`), Agent `#1139` (`2f46c6bb8d`), App `#586` (`fcbaec4fff`); Railway production deploy `8890704809` succeeded at `23:49:14Z` | ~2 m from App `main` merge to live `astrid.haus` |
| 27 Dec 23:58:46 – 23:58:54 | Publication receipt posted on `#6098/8133741964` and R19 forward-merge handoff posted on `#5140/8133744321`; `canary` PASS, `vision-page-canary` failed on stale `.astrid-vision` assertion (`#6345`) | |

## Systemic findings, ranked

| # | Cause | Route | Fix / Reference |
|---|---|---|---|
| 1 | **Fleet GitHub App broker lacks `pull_requests: write` (`gh pr ready`, `merge`, `close`) and product push/merge custody (recurred from R17).** Kept 100%-green Draft `#5728` unready, required manual owner merge of `#6318`, left 24 superseded R18 PRs open across 5 repositories, and forced branch-only/handoff workarounds. | Environment | Escalated on `peteromallet/2nd-Renaissance-Man#1/8131318015` (Tier-3 broker permissions); [#5105](https://github.com/banodoco/astrid-dev/issues/5105#issuecomment-8133947190); Owner question 1 |
| 2 | **Live cut-and-carry and `--merge` promotion still contradict `release.md` and `release_branches.py` (recurred from R17).** Option A + B2 left 13 residual plans requiring manual split across `#6253`/`#6179`/`#6318`; `release_branches.py check 18` still emits 268 lines of unrecorded/uncut/carried noise; and Option A required a second consecutive owner waiver (`#6098/8127783753`) of `release.md#promote-or-publish` literal fast-forward wording in favour of `--merge` PRs. | Rule + check + tool | [#5104](https://github.com/banodoco/astrid-dev/issues/5104#issuecomment-8133946132) (recurred) |
| 3 | **Fleet scheduler, board-poster, and host-sizing reliability gaps.** Duplicate concurrent role-session overlap (`d2dd4c01` vs `e1ccfb65` on `i-0503dacef22a00b64`), `board-wake` exit-124 / missing terminal receipts, `otto board post` custody & 105s `unknown` timeouts (`#4418/8133543811`), `t3.small` OOM forcing swap to `t3.large` (`#6098/8084773800`), and `task_dispatch.py --native-parent` futex hangs (`RM#22/8133076700`). | Environment / Chairman | `peteromallet/2nd-Renaissance-Man#22` (`#8130546483`, `#8131341974`, `#8133076700`) & `#1/8131318015` (`chairman-proxy-009`/`010`) |
| 4 | **Post-deploy production checks run too late and break on host CLI drift (recurred from R16 `#2807`).** (a) `served-manifest-canary.yml`'s `vision-page-canary` job (`scripts/quality/check-public-vision-production.mjs:110,215`) failed post-deploy on R18's intentional parked `.astrid-vision` contract because no pre-promotion check exercised it against the candidate build; (b) `scripts/release_gate.py:19 --slurp` failed on EC2 Ubuntu `gh 2.45.0` (`unknown flag: --slurp`). | Product + check + tool | [#6345](https://github.com/banodoco/astrid-dev/issues/6345) (product bug); [#2807](https://github.com/banodoco/astrid-dev/issues/2807); `peteromallet/2nd-Renaissance-Man#22#issuecomment-8131721178` |
| 5 | **Boards hit GitHub's 2,500-comment cap with no automated warning (recurred from R16 `#2808`).** `#4341` reached the cap threshold on 26 Dec and required emergency manual cutover to `#6098`, doc-repoint PR `#6099` (`521cbed7`), and `personal-relay` retargeting. | Check + tool | [#2808](https://github.com/banodoco/astrid-dev/issues/2808#issuecomment-8133945224) (recurred) |
| 6 | **Native Mac, Windows, older-Linux, and installed-App binary qualification gaps remain unresolved (recurred from R17).** Release 18 again shipped with explicit release-note exclusions for macOS/Windows served rollback, non-Ubuntu-24.04 Linux systemd, and the installed-App binary boundary; `#4881` (2-vCPU 120s `lanes.yml` shard 4/4 timeout) recurred on `3e5ee204d1` and required Binding Ruling `R360.4`. | Environment + rule | [decisions.md](decisions.md) §§4–5; [#4532](https://github.com/banodoco/astrid-dev/issues/4532), [#4881](https://github.com/banodoco/astrid-dev/issues/4881), [#5006](https://github.com/banodoco/astrid-dev/issues/5006); Owner question 2 |
| 7 | **Post-publication cleanup and carried-owner snapshot drift lack an automated gate (recurred from R16 `#2806` & R17 `#5105`).** 24 superseded R18 PRs remain open across 5 repos, `timeline-format` host `i-04f6b91b97ad62f87` awaits stop, and carried plans still display retired R17 session strings in generated snapshots until `plan claim` runs. | Rule + check | [#5105](https://github.com/banodoco/astrid-dev/issues/5105#issuecomment-8133947190), [#2806](https://github.com/banodoco/astrid-dev/issues/2806#issuecomment-8133948105); Owner question 3 |

## Already fixed during the release

- 24-shard `astrid-dev` `documentation-tests (0..23)` cut Final PR CI wall time cleanly (`#6318` green 34/34).
- `personal-relay` `global cap` residual cleared `3 → 0` (`peteromallet/2nd-Renaissance-Man#1/8131318015`).
- `scripts/otto_dev.py` `plan complete` parallel per-row landing lookups landed (`#6323`, `d0dcad24`, unblocking Plan 128 completion).
- Lead board cutover `#4341 → #6098` and doc repoint `#6099` (`521cbed7`) plus Lead host `t3.small → t3.large` OOM swap (`i-0503dacef22a00b64`, `#6098/8084773800`).
- Pre-Final explicit custody split for all 16 residual plans landed atomically in `#6253` (`3a8757b2`) and `#6318` (`97ffc606`), avoiding R17's unowned-carry gap at Final.
- Premature `docs/test-a-release.md` flip (`Live now: Release 18`) prevented via `#5476/8132850747` and cleared post-deploy in `#5476/8133943301`.

## Known issues carried

All six owner-accepted Release 18 Known Ledger items in [decisions.md](decisions.md) §4, the three explicit release-note exclusions (§5), and the post-deploy canary bug carry forward:

- **[#6345](https://github.com/banodoco/astrid-dev/issues/6345)** (filed post-publication): `served-manifest-canary.yml` `vision-page-canary` stale assertion (`scripts/quality/check-public-vision-production.mjs:110,215` asserts DOM removal instead of parked `<main class="astrid-vision" hidden inert>`).
- **[#5752](https://github.com/banodoco/astrid-dev/issues/5752) & [#5834](https://github.com/banodoco/astrid-dev/issues/5834):** 38 non-harm Tier-B CI regressions on `astrid-agent` (`0` Tier-A).
- **2 Option A test-only stale Runtime pin literals** on `astrid-agent@3e5ee204d1` (`test_vendor_lock.py:76`, `test_windows_path_budget.py:23,:125`) — fixed verbatim in accepted test-only proof `astrid-agent#1126@9346c511fe` (`52064437191` PASS) to forward-port in R19.
- **[#6120](https://github.com/banodoco/astrid-dev/issues/6120):** `modal_worker.py` packaging defects `M-1..M-3` (fail-closed on R18 `--placement modal`).
- **`F-A`** (`h3_av`/`Steerable-Motion` node provenance mis-declaration, `R316.1`), inherited **`three-products` `:1582`** (`R334.1`/`R351.1`), `astrid-runtime` waived xfail (`test_skip_registry.py`), and `VibeComfy@56b51439` two pre-pytest gate debts (`strict-ready`, `canonical-parity`, deferred to R19).
- **Inherited R17 CI flake issues still open:** [#4532](https://github.com/banodoco/astrid-dev/issues/4532), [#4881](https://github.com/banodoco/astrid-dev/issues/4881), [#5006](https://github.com/banodoco/astrid-dev/issues/5006).
- **Explicit release-note exclusions ([release-notes.md](release-notes.md)):** macOS/Windows served R17→R18 rollback, non-Ubuntu-24.04 Linux systemd (Plan 30 `UR-15`), and installed-App binary boundary / Remotion clip-copy (`Plan 138 Option b`).
- **Post-deploy owner check:** Plan 29 real long-lived install update verification (`@peteromallet`).

## Absorbed (no issue)

- Agent `main` promotion conflict in `.github/focused-proof.py` / `.github/workflows/cr9-joined-editor-proof.yml` resolved cleanly in `#1139` (`d4df8d0b`, `0` product diff vs `3e5ee204d1`, `14/14` self-test PASS).
- Transient GitHub API `HTTP 503` on the first `served-manifest-canary.yml` `canary` attempt cleared on re-run (`52190508733/161390194574` PASS).
- `Agent #1126` and `App #584` accepted as test-only review proof (`R360.1`/`R360.2`) without triggering a redundant App repin cascade.
- Modal L40S Phase-1 GPU proof (`9/9`, `db6f9b3532`) carried forward onto `3e5ee204d1` via zero-pack-diff fallback (`$0` extra spend).
- Immutable Final brief `releases/18.md` (`97ffc606`) verified live against all five published SHAs and left untouched per retrospective limits (`## Branches` rows and `## Plan status snapshot` reflect pre-merge Final state; actual published `main` SHAs live in `#6098/8133741964`).

## Handover

Every unshipped Release 18 item has been audited against [releases/19.md](../19.md) and live lane boards and posted to the Release 19 Lead board (`#5140`) for explicit owner confirmation before Release 18 Lead and Qualifier schedules retire.

| Item | Unshipped / carried scope | Recorded in [releases/19.md](../19.md) | Live accountable owner & status |
|---|---|---|---|
| **Option A + B2 whole-plan carries (10)** | Plans `141, 142, 143, 107` (`steerable-motion`), `91` (`agent-green`), `38` (`fixes`), `17` (`timeline-format`), `25, 47, 145` (`portable-generation`) | Yes (`## Included plans`, `release/19/plan-*`) | **Live in R19** under `release-19-lead` (`#5140`) — 4 active EC2 orchestrators (`i-0329`, `i-0f5b`, `i-08f6`, `i-0eb4`); `timeline-format` host `i-04f6` schedules disabled pending stop |
| **Option A + B2 partial-row carries (6)** | Plans `140` (`SM-5..12,16,18,R`), `09` (`09-B3/B4,R1.2..4`), `30` (`UR-16a..LA-7`), `31` (`RL1b..O-2`), `35` (`S35-2b3..CLI`), `63` (`CC-5a..17`) | Yes (`## Included plans`) | **Live in R19** (`steerable-motion` `#4869`, `fixes` `#4423`) |
| **`#6253` carries (3)** | Plans `125` (`EA-2f..3b,R`), `126` (`RS1.15..LAND-P`), `138` (`R19-CC1` Option b) | Yes (`## Included plans`) | **Live in R19** (`portable-generation` `#4080` for 125/128; `timeline-integration` `#4076` for 126/138); `#6323` merged to unblock `128 → 125` |
| **`#6318` 5 carries (held)** | Plans `67` (`CS-T1,13,15,R`), `87` (`87-I9,03,05,06`), `90` (`WS-3T..WS-3v-WIN`), `116` (`P1-C1..C3`), `121` (`R1.1,R1.5`) | Yes (`## Included plans`, `2026-12-27-approved-13-plan-split.md`) | **Assigned in R19 (`active`, held)** — `steerable-motion` (`67, 116`) & `fixes` (`87, 90, 121`); awaiting `release-19-lead` confirmation of intake/claim |
| **Plan 34 D2 + 7 Pauses (8)** | Plans `34` (`MS2/MS3/Q3/R`), `66` (`R`), `79` (`LM-6,R`), `93` (`CD-5,CD-0L,R`), `94` (`94-G,94-P`), `118` (`RC-9`, owner-only), `124` (R17 archive), `127` (`DP-7/DP-8` live smoke) | Recorded in [2026-12-27-approved-13-plan-split.md](evidence/2026-12-27-approved-13-plan-split.md) (`Status: paused`) | **Named custodians confirmed:** `portable-generation` (`34`), `steerable-motion` (`66, 118` tracking), `fixes` (`79, 93, 94, 127`), `astrid-initiative-lead` `#5476` (`124`), `@peteromallet` (`118/RC-9`) |
| **R18→R19 `main` forward-merges** | `astrid-runtime@bf2ee05eaf`, `VibeComfy@da2a237218`, `astrid-agent@2f46c6bb8d`, `astrid-app@fcbaec4fff` → `release/19/main` + lift R18 CI hold | Handed off in `#5140/8133744321` | **Pending `release-19-lead` execution & receipt** |
| **Known Ledger + `#6345` canary bug** | `#6345`, `#5752`, `#5834`, `#6120`, `#4532`, `#4881`, `#5006`, `Agent #1126` 2-test pin forward-port, `VibeComfy@56b51439` pre-pytest debt | Open issues in `banodoco/astrid-dev` | **Pending `release-19-lead` triage / placement** (e.g. Plan 147 / `fixes` / `agent-green`) |
| **Superseded R18 PRs (24)** | Dev: `#5740, #5580, #5924, #5576, #5735, #5734, #5685, #5328, #5638, #5465`; Agent: `#995, #991, #990, #986, #897, #890, #852, #820, #792`; Runtime: `#184`; App: `#538, #496`; Steerable-Motion: `#116, #111` | Open on GitHub (verified `2026-12-28T00:07Z`) | **Pending closeout** by `@peteromallet` / `owner-proxy` (one-shot command in `#6098/8131722066`) |
| **R18 sessions & schedules** | `release-18-lead` (`i-0503dacef22a00b64`), `astrid-r18-qualifier` (`#5722`), retired `timeline-format` host (`i-04f6b91b97ad62f87`) | Active until handover confirmed | **Retire once `#5140` confirms custody & owner answers questions below** |

## Previous retrospective (Release 17)

Outcomes for every finding and issue tracked in the [Release 17 retrospective](../17/retrospective.md):

- **[#2806](https://github.com/banodoco/astrid-dev/issues/2806)** (carried work loses live owners): **Partially mitigated, residual drift recurred** — `#6253` + `#6318` ensured every carried/paused plan had a named custodian before Final, but generated snapshots still display retired session strings until `plan claim` runs (still open; finding #7).
- **Fleet broker `pull_requests: write` / `actions: write` (`2nd-Renaissance-Man#1/7858822982`):** **Recurred** — still open (`RM#1/8131318015`, Tier-3 broker permissions); blocked `#5728` `gh pr ready`, `#6318` merge, and 24-PR closeout (finding #1).
- **[#5104](https://github.com/banodoco/astrid-dev/issues/5104)** (live cut-and-carry & `release_branches.py` / `release.md`): **Recurred** — open; 268 lines of `release_branches.py check 18` noise and second `--merge` promotion waiver required (finding #2).
- **Native Mac / Windows hardware qualification & CI flakes ([#4532](https://github.com/banodoco/astrid-dev/issues/4532), [#4881](https://github.com/banodoco/astrid-dev/issues/4881), [#5006](https://github.com/banodoco/astrid-dev/issues/5006)):** **Recurred** — all three issues remain open; `#4881` recurred in Option A `shard 4/4` (`R360.4`), and Mac/Windows served rollback again shipped with explicit release-note exclusions (finding #6).
- **6-shard `astrid-dev` CI & `otto-setup.sh` timeouts ([#4939](https://github.com/banodoco/astrid-dev/pull/4939), [#5076](https://github.com/banodoco/astrid-dev/issues/5076), [#5000](https://github.com/banodoco/astrid-dev/issues/5000)):** **Partially fixed** — 24-shard `documentation-tests` resolved the CI wall-time bottleneck cleanly; `#5076` and `#5000` remain open.
- **Host venv bootstrap & mid-release route transitions (`#5074`):** **Fixed** — `tick-prelude.sh` now verifies the pinned Otto install and skills cleanly on every wake (did not recur).
- **[#5105](https://github.com/banodoco/astrid-dev/issues/5105)** (post-publication cleanup gate): **Recurred** — open; 24 superseded R18 PRs remain open and retired schedules/hosts still require manual teardown (finding #7).
- **Carried from Release 16:** **[#2808](https://github.com/banodoco/astrid-dev/issues/2808)** (board comment-cap warning) **Recurred** on `#4341 → #6098` (finding #5); **[#2807](https://github.com/banodoco/astrid-dev/issues/2807)** (late publication checks) **Recurred** on `#6345` `vision-page-canary` and `release_gate.py --slurp` (finding #4).

## Questions for the owner

1. **Tier-3 broker App permissions (`pull_requests: write` for `gh pr ready` / `closePullRequest`):** Should the Lead/orchestrator broker receive `pull_requests: write` (or an explicit `close_pr`/`ready_pr` broker route under `RM#1/8131318015`) so future releases can mark Draft PRs ready and close superseded release PRs without manual owner batches?
2. **Native Mac, Windows, older-Linux, and installed-App binary qualification for Release 19:** Should Release 19 allocate named native Apple Silicon Mac / Windows 11 / Ubuntu 22.04 machines before its freeze, or keep those surfaces explicitly scoped as hosted-CI + release-note exclusions?
3. **Final Release 18 cleanup & retirement:** Please (a) run the 24-PR stale closeout batch from [`#6098/8131722066`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8131722066), (b) confirm Plan 29's post-deploy real-install update check when ready, and (c) authorize stopping retired `timeline-format` host `i-04f6b91b97ad62f87` plus retiring `astrid-r18-lead` (`i-0503dacef22a00b64`) and `astrid-r18-qualifier` schedules once `release-19-lead` confirms custody on `#5140` and this retrospective PR merges.
