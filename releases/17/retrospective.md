# Release 17 retrospective

Run by the Release 17 Lead (`lead@i-0b1e795f122534611`) on 19 December 2026 after Release 17 was served and verified on `astrid.haus`, following [retrospective](../../agent/roles/leader/retrospective.md). Inputs:
- [releases/17.md](../17.md), [releases/17/decisions.md](decisions.md), [releases/17/cut-and-carry.md](cut-and-carry.md), and [releases/17/evidence/cut/carry.md](evidence/cut/carry.md);
- the Lead board (`#2696`), lane boards (`#2686`, `#2795`, `#3900`, `#2357`), Qualifier board (`#2757`), Release 18 Lead board (`#4341`), and fleet Chairman board (`peteromallet/2nd-Renaissance-Man#1`);
- live repository refs, open PR queues, `release_record.py verify 17`, `release status 17/18`, `release_branches.py check 17`, and the [Release 16 retrospective](../16/retrospective.md).

## Governing thought

Release 17 shipped safely and deployed to production cleanly within two minutes of the App `main` promotion (`release_record.py verify 17` exit 0, `https://astrid.haus/build.json` serving `release: 17` at `c53bbbb7869a`). Its slowness came from four structural bottlenecks: missing live owners on carried work (recurring from Release 16), fleet worker broker tokens lacking `pull_requests: write` / `actions: write`, live cut-and-carry assumptions missing from release workstreams and checks, and native Mac/Windows qualification waiting two days without named hardware until an owner waiver.

## Timeline and waits (UTC)

| Time | Event | Wait |
|---|---|---|
| 2 Dec 2026 | Release 17 opened (three lanes: core, H3 from 4 Dec, dependable from 4 Dec; workspaces independent) | |
| 15 Dec 12:00 | [Source freeze / noon cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563); [carry inventory](evidence/cut/carry.md) recorded for Release 18 | |
| 16 Dec 18:53:06 | [Source re-cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7782088062) after [Agent #816](https://github.com/banodoco/astrid-agent/pull/816) (18:52:57) and [App #461](https://github.com/banodoco/astrid-app/pull/461) (18:53:06) | ~30 h 53 m resolving QP-3 bindings, typing, observer, and fixture gates |
| 16 Dec 22:37 | [Candidate freeze](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7788066444) and [QP-4 GO](https://github.com/banodoco/astrid-dev/issues/2757#issuecomment-7788083984); four frozen Linux lifecycle legs passed ([receipt](evidence/qualification/2026-12-16-qp4-linux-lifecycle.md)) | |
| 18 Dec 22:06:13 | [Owner waiver & publication GO](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7854644710) waiving native Apple Silicon Mac & Windows 11 legs | ~47 h 29 m waiting on native Mac/Windows hardware or owner waiver |
| 18 Dec 22:27:04 | Final PR [#5078](https://github.com/banodoco/astrid-dev/pull/5078) opened | |
| 19 Dec 13:01:46 | [#5078](https://github.com/banodoco/astrid-dev/pull/5078) merged (`fa973e200a`) | **~14 h 35 m** (~2 h on 6-shard `documentation-tests`, then ~12 h waiting on a merge-capable session because fleet broker lacked `pull_requests: write`) |
| 19 Dec 13:13:56–13:14:45 | Producers promoted to `main` in order: [VibeComfy #242](https://github.com/banodoco/VibeComfy/pull/242) (`8251cd13aa`), [Runtime #176](https://github.com/banodoco/astrid-runtime/pull/176) (`8ec76ce0b7`), [Agent #842](https://github.com/banodoco/astrid-agent/pull/842) (`4b85af5299`), [App manifest #466](https://github.com/banodoco/astrid-app/pull/466) (`3ebdc64168`), [App `main` #467](https://github.com/banodoco/astrid-app/pull/467) (`c53bbbb786`) | ~13 m from Final merge to App `main` |
| 19 Dec 13:16:26 | Railway `Reigh / production` deploy `8687596136` succeeded; `https://astrid.haus/build.json` served `c53bbbb7869a` (`release: 17`); `release_record.py verify 17` exit 0 | ~1 m 41 s (Release 16 deploy stall did not recur) |
| 19 Dec 13:22:32 | Publication receipt posted on `#2696` and `#4341` | |
| 19 Dec 14:20–16:57 | R18 Lead confirmed handover custody ([R149](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7868764903)), adopted orphaned plans onto live R18 lanes ([#5098](https://github.com/banodoco/astrid-dev/pull/5098) `0f7af475`), and landed all four `release/17/main` → `release/18/main` forward-merges ([R152](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7870876201): Agent `#845` `4c534c1ec`, App `#469` `c2a453ca`, VibeComfy `#244` `3aee8b60`, Runtime already current) | ~3 h 35 m from publication receipt to full forward-merge |

## Systemic findings, ranked

| # | Cause | Route | Fix / Reference |
|---|---|---|---|
| 1 | **Carried work loses live owners at release close (recurred from Release 16).** `release status 18` shows three carried plans with `Lane: —` and retiring/R17 owners (`Plan 124` → `r17-qualifier`, `Plan 127` → `release-17-lead`, `Plan 31` → `dependable-orchestrator`), while carried lanes `core` (`#2686`), `h3` (`#3900`), and `dependable` (`#2795`) have been silent since 17 Dec with no R18 confirmation after R17 closed. | Rule + check + tool | [#2806](https://github.com/banodoco/astrid-dev/issues/2806) (recurred; raised to rank 1) |
| 2 | **Fleet worker GitHub App broker lacks `pull_requests: write` and `actions: write`.** `github-worker.py` exits 4 on `gh pr merge`/`review`/`close` and `gh run rerun`, and returns `Resource not accessible by integration` on `createPullRequest` and PR `addComment`. Caused ~12 h of the ~14 h 35 m wait on 100%-green `#5078`, held `#4875`/`#4709`/`#5076`/`#5000`, and forced 9+ branch-only fallback turns across R18 lanes (`#4341`). | Environment | Escalated on [`peteromallet/2nd-Renaissance-Man#1#7858822982`](https://github.com/peteromallet/2nd-Renaissance-Man/issues/1#issuecomment-7858822982); owner question 1 |
| 3 | **Live cut-and-carry violates assumptions in `release.md`, `move-to-release.md`, and `release_branches.py`.** `release_branches.py check 17` still flags 110 lines (unrecorded topic branches, uncut placeholders, `open` rows-move plan branches); `plan move` refuses own-release markers (`T5`); `task flow` defaults to the lowest Draft until Final (`T6`); long-lived plan branches drifted 100–500 commits behind and cross-merged sibling plans (`125` + `128`). Catalogued in [cut-and-carry.md](cut-and-carry.md) §§5 & 9 (`T1`–`T6`, `A1`–`A3`, `B1`–`B5`). | Rule + check + tool | [#5104](https://github.com/banodoco/astrid-dev/issues/5104); [cut-and-carry.md](cut-and-carry.md) §§5 & 9 |
| 4 | **Native hardware qualification legs lacked named machines or an explicit waiver trigger.** Release 17 waited ~47.5 h after Linux QP-4 passed before owner ruling `#7854644710` waived native Apple Silicon Mac and Windows 11, while hosted macOS/Windows CI timing flakes required four separate owner exception decisions in [decisions.md](decisions.md) (`#4532`, `#4881`, `#5006`). | Environment + rule | [decisions.md](decisions.md); owner question 2 |
| 5 | **6-shard `astrid-dev` CI (~2 h) and transient `env/otto-setup.sh` GitHub connect timeouts slowed record merges.** `#5078` ran ~2 h on 6 shards; `#5076` and `#5083` failed jobs on transient `github.com:443` timeouts during `env/otto-setup.sh`. | Already fixed / tool | [#4939](https://github.com/banodoco/astrid-dev/pull/4939) (12 shards); [#5076](https://github.com/banodoco/astrid-dev/pull/5076) + Lead fix `lead/fix-5076-remote-tip-fallback@b4542f8d` |
| 6 | **Mid-release route and Otto package transitions without clean host venv bootstrap.** Free Muse Ember ended 16 Dec 07:59Z mid-qualification ([cut-and-carry.md](cut-and-carry.md) §8.11); `#5073` rollback failed skill build until `#5074` (`a66b18d2`); fresh fleet workers hit missing pinned Otto venvs (`2nd-Renaissance-Man#1#7865967242`). | Environment + rule | [#5074](https://github.com/banodoco/astrid-dev/pull/5074); `setup/omp-setup.sh` venv bootstrap escalated to Chairman |
| 7 | **Post-publication cleanup (closing superseded `release/17/*` PRs, verifying `release/17/main` → `release/18/main` forward-merges, and disabling retired schedules) has no automated checklist gate.** Eight superseded product PRs (+ draft diagnostic `astrid-runtime#160`) remain open against `release/17/*`, and `astrid-r17-lead-3h` stayed enabled in personal-relay after R149 handover confirmation. | Rule + check | [#5105](https://github.com/banodoco/astrid-dev/issues/5105); Handover table below |

## Already fixed during the release

- 12-shard `astrid-dev` CI (`documentation-tests (0..11)`): [#4939](https://github.com/banodoco/astrid-dev/pull/4939).
- Otto package recovery (`a66b18d2`): [#5074](https://github.com/banodoco/astrid-dev/pull/5074) (superseded conflicted `#5073`).
- `ci_compare.py` leading-slash REST path fix: [#5087](https://github.com/banodoco/astrid-dev/pull/5087).
- `release_contributions.py` VibeComfy and unknown-repo tracking: [#5090](https://github.com/banodoco/astrid-dev/pull/5090).
- Orphan plan adoption onto live Release 18 lanes: [#5098](https://github.com/banodoco/astrid-dev/pull/5098) (`0f7af475`).
- Carried tooling and guidance PRs merged on `main`: [#4709](https://github.com/banodoco/astrid-dev/pull/4709) (`25782763`) and [#4875](https://github.com/banodoco/astrid-dev/pull/4875) (`ddf24b0f`).
- Offline-proved Lead fixes pushed and re-verified clean with unit tests + `astrid_dev.py check` against `main` (`932d0f89`), awaiting merge-capable host: `lead/fix-5076-remote-tip-fallback` (`b4542f8d`, for [#5076](https://github.com/banodoco/astrid-dev/pull/5076)) and `lead/fix-5000-lane-query-path-literal` (`32900768`, for [#5000](https://github.com/banodoco/astrid-dev/pull/5000)).

## Known issues carried

All three known-ledger exceptions in [decisions.md](decisions.md) have open issues in `banodoco/astrid-dev`:
- [#4532](https://github.com/banodoco/astrid-dev/issues/4532): hosted macOS audio reconciliation and text-card 120 s timeout flakes (Darwin group expired 16 Dec 23:59Z; Mac remains unqualified pending hardware).
- [#4881](https://github.com/banodoco/astrid-dev/issues/4881): Lanes combined capability parity gate 120 s timeout (`test_every_ready_capability_has_a_passing_family_proof`; all five individual checks passed).
- [#5006](https://github.com/banodoco/astrid-dev/issues/5006): Windows CIM 5 s host recovery timeout (`test_windows_cim_command_observation_returns_current_python_argv`; Windows remains unqualified pending hardware).
- Unrun installed Plan 124 qualification rows (`QJ-3`, `QJ-4`, `QJ-5`, `Q7-A`, `Q7-B`) remain recorded as not run for Release 17 and carried to Release 18 per [Plan 124 tasks](../../plans/124-release-17-qualification/tasks.md).

## Absorbed (no issue)

- QP-3 re-cut on 16 Dec after Agent `#816` and App `#461` preserved exact exception scope and pins.
- Squash-merge reconciliation for Plan 122 Agent (`#794` / `ab439dbd` vs `c7d87d97`) and Plan 90 Agent (`#809` / `363f7e5d` vs `ef7393ac`) recorded in [carry.md](evidence/cut/carry.md) without replay.
- `release_owed.py 17` notes Plan 70 `done` against `open` `astrid-agent` row; Agent 70 shipped via `#796` and `#812` ([carry.md](evidence/cut/carry.md)).
- `releases/17.md` Final brief was verified live against all five published SHAs and left untouched per retrospective limits.

## Handover

Posted to the Release 18 Lead board (`#4341#issuecomment-7868533929`). Release 18 Lead (`session_011EzfVzMCDZDp8DvVAuAzaV`) confirmed custody of every carried item in **[R149](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7868764903)**, adopted orphaned plans onto live lanes in **[#5098](https://github.com/banodoco/astrid-dev/pull/5098)** (`0f7af475`), and landed all four product forward-merges in **[R152](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7870876201)**. Release 17 holding sessions retired at [`#2696#issuecomment-7870309754`](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7870309754).

| Item | Carried scope | Recorded in [releases/18.md](../18.md) | Live status |
|---|---|---|---|
| `core` lane (`#2686`) | Plans 94, 121 (rows); Plans 09, 38, 63 adopted into `fixes` (`#5098`) | Yes (`core-orchestrator`, paused) | **Confirmed parked under R18 Lead custody** (R149) until owner restart/appointment |
| `h3` lane (`#3900`) | Plans 67, 116, 126 (rows); Plans 107, 66 adopted into `steerable-motion` (`#5098`) | Yes (`h3-orchestrator`) | **Confirmed parked under R18 Lead custody** (R149) until owner restart/appointment |
| `dependable` lane (`#2795`) | Plans 79, 90, 93, 125, 128, 132 (rows); Plan 87 adopted into `fixes` (`#5098`) | Yes (`dependable-orchestrator`) | **Confirmed parked under R18 Lead custody** (R149) until owner restart/appointment |
| `fixes` lane (`#4423`) | Plan 35 carried rows (`S35-2b3`, `S35-2dL`, App, CLI) plus adopted Plans 09, 38, 63, 31, 127, 87 (`#5098`) | Yes (`fixes-orchestrator`) | **Confirmed live** (`fixes-orchestrator`) |
| Plan 124 | `QG-8` plus unrun `QJ-3`, `QJ-4`, `QJ-5`, `Q7-A`, `Q7-B` | Yes (`QG-8` adopted into `portable-generation`, `#5098`) | **Confirmed under R18 Lead / `portable-generation` custody** (R149, `#5098`) |
| Plan 127 | `DP-7`, `DP-8` (Dev `main` tooling) | Yes (adopted into `fixes`, `#5098`) | **Confirmed under R18 Lead / `fixes` custody** (R149, `#5098`) |
| Plan 31 | `O-1`, `O-2`, `RL-0`..`RL-3` | Yes (adopted into `fixes`, `#5098`) | **Confirmed under R18 Lead / `fixes` custody** (R149, `#5098`) |
| Plan 118 | `RC-9` (owner-only proving run) | Yes (adopted into `steerable-motion`, `#5098`) | **Owner-retained** (do not dispatch; `p118-host`/`p118-manager-1` retired; R149) |
| 17→18 forward-merges | `release/17/main` → `release/18/main` in Agent, Runtime, App, VibeComfy | Required by R18 Early Start ruling | **Completed (R152):** Agent `#845` (`4c534c1ec`), App `#469` (`c2a453ca`), VibeComfy `#244` (`3aee8b60`), Runtime already current |
| Known-ledger issues | `#4532`, `#4881`, `#5006` + Mac/Windows hardware waiver | Open in `astrid-dev` | **Carried into Release 18** (R149) |
| Superseded R17 product PRs | `astrid-runtime#174`, `astrid-agent#813/#818`, `astrid-app#463/#452/#450/#449/#448` (+ draft diagnostic `astrid-runtime#160`) | Still open on GitHub | **Pending closure** by merge/PR-authorized host |

## Previous retrospective (Release 16)

Outcomes for every item filed by the [Release 16 retrospective](../16/retrospective.md):
- [#2806](https://github.com/banodoco/astrid-dev/issues/2806) (moved work loses its owner): **Recurred** (open; Plans 31/124/127 un-laned and carried R17 lanes unconfirmed in R18 — raised to finding #1).
- [#2807](https://github.com/banodoco/astrid-dev/issues/2807) (publication checks run after merge): **Open, not hit** (`#5078` merged cleanly with prior owner waiver `#7854644710` and `release_record.py verify 17` exited 0).
- [#2808](https://github.com/banodoco/astrid-dev/issues/2808) & [banodoco/otto#98](https://github.com/banodoco/otto/issues/98) (board comment cap warning): **Open, not hit** (still open; no R17 board hit 2,500 comments).
- [#2814](https://github.com/banodoco/astrid-dev/pull/2814) (R16 retro rule fixes): **Fixed** (merged 4 Dec 2026 14:17Z; R17 Railway deploy succeeded within 2 minutes of App `main` promotion).
- Product issues [#2810](https://github.com/banodoco/astrid-dev/issues/2810), [#2811](https://github.com/banodoco/astrid-dev/issues/2811), [#2812](https://github.com/banodoco/astrid-dev/issues/2812): **Open** (all three remain open for R18 triage/sweep).

## Questions for the owner

1. **Fleet broker permissions (`pull_requests: write` / `actions: write` and `github-worker.py` Lead allowlist):** Will Lead/orchestrator fleet hosts receive `pull_requests: write` (or a merge/PR-capable broker path — note `#5101` mentions a broker-side `open_pr` rollout) so green PRs (`#5076`+`b4542f8d`, `#5000`+`32900768`, and this retrospective branch `lead/r17-retrospective`) do not stall waiting on manual merges?
2. **Release 18 native Mac & Windows 11 qualification:** Should Release 18 assign named native Apple Silicon Mac and Windows 11 hardware before its cut, or keep those legs explicitly waived/unqualified pending hardware?
3. **Parked Release 17 carried lanes (`core`, `h3`, `dependable`):** R149 parked their remaining carried rows under Release 18 Lead custody while `#5098` moved Plans 09, 38, 63, 31, 127, 87, 107, 66, 118, and 124 onto active R18 lanes; confirm whether `core`, `h3`, and `dependable` stay parked while R18 focuses on its active lanes or get restarted/reassigned.
4. **Final R17 cleanup & schedule deactivation:** Close the superseded open `release/17/*` product PRs (`astrid-runtime#174/#160`, `astrid-agent#813/#818`, `astrid-app#463/#452/#450/#449/#448`), open/merge `lead/r17-retrospective`, and disable `astrid-r17-lead-3h` in personal-relay (still `On: y` on `2nd-Renaissance-Man#1` after R149 retirement).
