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

## Systemic findings, ranked

| # | Cause | Route | Fix / Reference |
|---|---|---|---|
| 1 | **Carried work loses live owners at release close (recurred from Release 16).** `release status 18` shows three carried plans with `Lane: —` and retiring/R17 owners (`Plan 124` → `r17-qualifier`, `Plan 127` → `release-17-lead`, `Plan 31` → `dependable-orchestrator`), while carried lanes `core` (`#2686`), `h3` (`#3900`), and `dependable` (`#2795`) have been silent since 17 Dec with no R18 confirmation after R17 closed. | Rule + check + tool | [#2806](https://github.com/banodoco/astrid-dev/issues/2806) (recurred; raised to rank 1) |
| 2 | **Fleet worker GitHub App broker lacks `pull_requests: write` and `actions: write`.** `github-worker.py` exits 4 on `gh pr merge`/`review`/`close` and `gh run rerun`, and returns `Resource not accessible by integration` on `createPullRequest` and PR `addComment`. Caused ~12 h of the ~14 h 35 m wait on 100%-green `#5078`, held `#4875`/`#4709`/`#5076`/`#5000`, and forced 9+ branch-only fallback turns across R18 lanes (`#4341`). | Environment | Escalated on [`peteromallet/2nd-Renaissance-Man#1#7858822982`](https://github.com/peteromallet/2nd-Renaissance-Man/issues/1#issuecomment-7858822982); owner question 1 |
| 3 | **Live cut-and-carry violates assumptions in `release.md`, `move-to-release.md`, and `release_branches.py`.** `release_branches.py check 17` still flags 110 lines (unrecorded topic branches, uncut placeholders, `open` rows-move plan branches); `plan move` refuses own-release markers (`T5`); `task flow` defaults to the lowest Draft until Final (`T6`); long-lived plan branches drifted 100–500 commits behind and cross-merged sibling plans (`125` + `128`). Catalogued in [cut-and-carry.md](cut-and-carry.md) §§5 & 9 (`T1`–`T6`, `A1`–`A3`, `B1`–`B5`). | Rule + check + tool | [cut-and-carry.md](cut-and-carry.md) §§5 & 9; file follow-up `meta` sweep for R18 open |
| 4 | **Native hardware qualification legs lacked named machines or an explicit waiver trigger.** Release 17 waited ~47.5 h after Linux QP-4 passed before owner ruling `#7854644710` waived native Apple Silicon Mac and Windows 11, while hosted macOS/Windows CI timing flakes required four separate owner exception decisions in [decisions.md](decisions.md) (`#4532`, `#4881`, `#5006`). | Environment + rule | [decisions.md](decisions.md); owner question 2 |
| 5 | **6-shard `astrid-dev` CI (~2 h) and transient `env/otto-setup.sh` GitHub connect timeouts slowed record merges.** `#5078` ran ~2 h on 6 shards; `#5076` and `#5083` failed jobs on transient `github.com:443` timeouts during `env/otto-setup.sh`. | Already fixed / tool | [#4939](https://github.com/banodoco/astrid-dev/pull/4939) (12 shards); [#5076](https://github.com/banodoco/astrid-dev/pull/5076) + Lead fix `lead/fix-5076-remote-tip-fallback@b4542f8d` |
| 6 | **Mid-release route and Otto package transitions without clean host venv bootstrap.** Free Muse Ember ended 16 Dec 07:59Z mid-qualification ([cut-and-carry.md](cut-and-carry.md) §8.11); `#5073` rollback failed skill build until `#5074` (`a66b18d2`); fresh fleet workers hit missing pinned Otto venvs (`2nd-Renaissance-Man#1#7865967242`). | Environment + rule | [#5074](https://github.com/banodoco/astrid-dev/pull/5074); `setup/omp-setup.sh` venv bootstrap escalated to Chairman |
| 7 | **Post-publication cleanup (closing superseded `release/17/*` PRs and queuing `release/17/main` → `release/18/main` forward-merges) has no automated checklist gate.** Eight product PRs remain open against `release/17/*`, and all four product repos' `release/18/main` branches have not yet forward-merged published `release/17/main`. | Rule + check | Handover table below; add post-publish check to `release.md` |

## Already fixed during the release

- 12-shard `astrid-dev` CI (`documentation-tests (0..11)`): [#4939](https://github.com/banodoco/astrid-dev/pull/4939).
- Otto package recovery (`a66b18d2`): [#5074](https://github.com/banodoco/astrid-dev/pull/5074) (superseded conflicted `#5073`).
- `ci_compare.py` leading-slash REST path fix: [#5087](https://github.com/banodoco/astrid-dev/pull/5087).
- `release_contributions.py` VibeComfy and unknown-repo tracking: [#5090](https://github.com/banodoco/astrid-dev/pull/5090).
- Offline-proved Lead fixes pushed and verified clean on `main` (`fe76176f`), awaiting merge-capable host: `lead/fix-5076-remote-tip-fallback` (`b4542f8d`, for [#5076](https://github.com/banodoco/astrid-dev/pull/5076)) and `lead/fix-5000-lane-query-path-literal` (`32900768`, for [#5000](https://github.com/banodoco/astrid-dev/pull/5000)).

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

Posted to the Release 18 Lead board (`#4341`) for owner confirmation of every carried item. **Retire no session or schedule that holds this work until `release-18-lead` confirms each owner on `#4341` and the owner answers the questions below.**

| Item | Carried scope | Recorded in [releases/18.md](../18.md) | Live status / Gap |
|---|---|---|---|
| `core` lane (`#2686`) | Plans 09, 63 (whole); Plans 38, 121, 94 (rows) | Yes (`core-orchestrator`, paused) | **GAP:** silent since 17 Dec 19:44Z; needs R18 Lead confirmation (resume, reassign, or keep parked) |
| `h3` lane (`#3900`) | Plan 107 (whole); Plans 66, 67, 116, 126 (rows) | Yes (`h3-orchestrator`) | **GAP:** silent since 17 Dec 21:20Z; R18.md still says R17 lane holds until R17 closes |
| `dependable` lane (`#2795`) | Plans 79, 87, 90, 93, 125, 128, 132 (rows) | Yes (`dependable-orchestrator`) | **GAP:** silent since 17 Dec 21:40Z; R18.md still says R17 lane holds until R17 closes |
| `fixes` lane (`#4423`) | Plan 35 carried rows (`S35-2b3`, `S35-2dL`, App, CLI) | Yes (`fixes-orchestrator`) | **Confirmed live** (`orchestrator@i-08f6c995931bfd254` active on `#4341`) |
| Plan 124 | `QG-8` plus unrun `QJ-3`, `QJ-4`, `QJ-5`, `Q7-A`, `Q7-B` | Yes (`QG-8` line), **Lane: `—`** | **GAP:** recorded owner is R17 `r17-qualifier`; needs R18 owner |
| Plan 127 | `DP-7`, `DP-8` (Dev `main` tooling) | Yes, **Lane: `—`** | **GAP:** recorded owner is retiring `release-17-lead`; R18 Lead must name session |
| Plan 31 | `O-1`, `O-2`, `RL-0`..`RL-3` | Yes, **Lane: `—`** | **GAP:** recorded owner is R17 `dependable-orchestrator`; R18 Lead decides kept rows |
| Plan 118 | `RC-9` (owner-only proving run) | Yes, **Lane: `—`** | Owner-retained (do not dispatch; `p118-host`/`p118-manager-1` retired) |
| 17→18 forward-merges | `release/17/main` → `release/18/main` in Agent (`4bb39aa8`→`20a90665`), Runtime (`759fa41e`→`889a4159`), App (`3ebdc641`→`b4bd88b4`), VibeComfy (`ebce92ab`→`e096789c`) | Required by R18 Early Start ruling | **Pending:** none of the four product `release/18/main` heads include published R17 yet |
| Known-ledger issues | `#4532`, `#4881`, `#5006` + Mac/Windows hardware waiver | Open in `astrid-dev` | Needs R18 triage / qualification placement |
| Superseded R17 product PRs | `astrid-runtime#174`, `astrid-agent#813/#818`, `astrid-app#463/#452/#450/#449/#448` | Still open on GitHub | **Pending closure** by merge/PR-authorized host |

## Previous retrospective (Release 16)

Outcomes for every item filed by the [Release 16 retrospective](../16/retrospective.md):
- [#2806](https://github.com/banodoco/astrid-dev/issues/2806) (moved work loses its owner): **Recurred** (open; Plans 31/124/127 un-laned and carried R17 lanes unconfirmed in R18 — raised to finding #1).
- [#2807](https://github.com/banodoco/astrid-dev/issues/2807) (publication checks run after merge): **Open, not hit** (`#5078` merged cleanly with prior owner waiver `#7854644710` and `release_record.py verify 17` exited 0).
- [#2808](https://github.com/banodoco/astrid-dev/issues/2808) & [banodoco/otto#98](https://github.com/banodoco/otto/issues/98) (board comment cap warning): **Open, not hit** (still open; no R17 board hit 2,500 comments).
- [#2814](https://github.com/banodoco/astrid-dev/pull/2814) (R16 retro rule fixes): **Fixed** (merged 4 Dec 2026 14:17Z; R17 Railway deploy succeeded within 2 minutes of App `main` promotion).
- Product issues [#2810](https://github.com/banodoco/astrid-dev/issues/2810), [#2811](https://github.com/banodoco/astrid-dev/issues/2811), [#2812](https://github.com/banodoco/astrid-dev/issues/2812): **Open** (all three remain open for R18 triage/sweep).

## Questions for the owner

1. **Fleet broker permissions (`pull_requests: write` / `actions: write`):** Will Lead/orchestrator fleet hosts receive `pull_requests: write` (or a merge-capable broker path) so green PRs (`#4875`, `#4709`, `#5076`+`b4542f8d`, `#5000`+`32900768`, and this retrospective branch `lead/r17-retrospective`) do not stall waiting on manual merges?
2. **Release 18 native Mac & Windows 11 qualification:** Should Release 18 assign named native Apple Silicon Mac and Windows 11 hardware before its cut, or keep those legs explicitly waived/unqualified pending hardware?
3. **Carried Release 17 lanes (`core`, `h3`, `dependable`) and un-laned Plans 31, 124, and 127:** Confirm whether `release-18-lead` should fold these into active Release 18 lanes now or keep them parked while Release 18 focuses on Portable Generation, Timeline Fit, and Steerable Motion.
4. **Post-publication cleanup and R17 retirement:** Confirm closing the eight superseded open `release/17/*` product PRs (`astrid-runtime#174`, `astrid-agent#813/#818`, `astrid-app#463/#452/#450/#449/#448`) and retiring all Release 17 Lead, lane, and Qualifier check-in schedules once `release-18-lead` confirms the handover table.
