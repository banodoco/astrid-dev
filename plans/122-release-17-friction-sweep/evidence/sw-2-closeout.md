# SW-2 closeout evidence — 8 December 2026 UTC

Status: closeout ledger ready for review under [Core ruling #2690/7501939231](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7501939231); not a release qualification verdict. Holder r17-p122-sw2-chatgpt-r1. Base Dev 1f7de5e488dd2a75a0c6e348eec9cebff263a6f7. Scope records only. [Board reservation](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7501064713). [Plan 124 qualification](../../124-release-17-qualification/plan.md) row numbers below refer to its qualification matrix (Q1–Q12). A route is not a pass, closure, or authority to defer an existing supported failure.

## Regression comparison

| Repository | Exact comparison | Observation |
| --- | --- | --- |
| Agent | release/17/main `cbf0d324440a92734e20706ebd139127c8cd3822` vs forward-merged plan `f3a1f271215f8fd2c337fa35c622f0ed27a63e44` | main is the merge base; plan 25 ahead/0 behind; 21 files, +1230/-26, all Plan 122's intended paths (I1, I3, I6, SW-1a, I15, I16) |
| Runtime | R17 cut d4274c6be12eda6662d64c164490edc742fdda34 vs main def73d7c7042cda2d533c5a0756cdd20d897c5cc | 9 ahead, 0 behind, 8 files |
| App | R17 cut 3d3fbe07163083e1b5237842da9e3e387bc8cfe2 vs main bf30631f044350cb0d787000d384cd15fe1775af | 26 ahead, 0 behind, 59 files |

**Corrected Agent tree comparison (R1.2, 8 Dec 2026).** The [R review findings 1 and 2](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7518621597) supersede the earlier 22-ahead/2-behind comparison (main `ce4b4e3e9f61df73cd258545fed5e4e00bdd5abe`, plan `50c70d48b7c72cf35a939b3b49f8b1fc9d1d83bd`, merge base `84602b4d3dc2978f15691ace1acf5449fbe2b5d9`, API capped at 300 files): the I15/I16 merge trees discarded main changes despite recording their ancestry. The review measured 310 files, +5387/-23134 against that old merge base; this was a release-main reversion, not an acceptable scoped delta. [Core's R1.1 receipt](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7520023591) records a real three-way forward merge with the R17 cut as explicit base and `git diff --shortstat origin/release/17/main..f3a1f271` returning **21 files changed, 1230 insertions(+), 26 deletions(-)**, all intended paths. Reproduce in Agent with `git diff --stat cbf0d324440a92734e20706ebd139127c8cd3822 f3a1f271215f8fd2c337fa35c622f0ed27a63e44` (unfiltered, so unrelated paths cannot be hidden). The [exact SHA comparison](https://github.com/banodoco/astrid-agent/compare/cbf0d324440a92734e20706ebd139127c8cd3822...f3a1f271215f8fd2c337fa35c622f0ed27a63e44) independently returns the following complete per-file insertion/deletion counts; its merge base is the named main SHA, and the 21 entries sum to Core's git receipt. Local git is unavailable (DNS), so the per-file figures below are connector comparison data, not a locally executed git command.

```text
.github/workflows/ci.yml                                                    +2/-1
.github/workflows/focused-proof.yml                                         +175/-4
astrid/core/cli/domain_runs.py                                              +7/-3
astrid/core/pack/validate.py                                                +36/-0
astrid/packs/rendering/rendering/renderers/remotion/run.py                  +27/-2
astrid/packs/timeline/cli.py                                                +17/-1
astrid/packs/timeline/docs/SKILL.md                                         +1/-0
astrid/packs/timeline/docs/editing/SKILL.md                                 +1/-1
astrid/packs/timeline/docs/narrated/SKILL.md                                +1/-1
astrid/packs/timeline/docs/references/timeline-cookbook.md                  +5/-0
docs/reference/threejs-renderer.md                                          +8/-4
docs/setup/run-from-source.md                                               +4/-0
docs/timeline-editing-guide.md                                              +4/-2
tests/ci/test_focused_runtime_binding.py                                    +464/-0
tests/core/rendering/test_production_callers.py                             +209/-4
tests/core/test_project_packs.py                                            +52/-0
tests/lanes.py                                                              +1/-0
tests/packs/rendering/test_remotion_attempt_temp.py                         +158/-0
tests/sdk/test_timeline_editing_acceptance_runtime.py                       +9/-3
tests/v10/test_domain_cli_projects_timelines.py                             +10/-0
tests/v10/test_domain_cli_tasks_runs.py                                     +39/-0
21 files changed, 1230 insertions(+), 26 deletions(-)
```

The corrected Agent exact-tip [focused push run 48075593020](https://github.com/banodoco/astrid-agent/actions/runs/48075593020) succeeded: `tests/v10/test_domain_cli_projects_timelines.py` (119), `tests/v10/test_domain_cli_tasks_runs.py` (111), `tests/core/rendering/test_production_callers.py` (24), per Core's R1.1 receipt; not a matching full regression run. The earlier Agent plan run 47953584905 was green on superseded `50c70d48`; historical Agent main CI 47877129365 and Lanes 47877129642 failed, focused 47920605340 failed. Runtime main CI 47583632605 and focused 47634430760 failed. App main Tests 47846647411, Lanes 47846647262 and E2E 47846647282 failed. These are run-level observations, not new-failure ID classification. No comparable full plan run found. Q1 remains open (not an SW-2 gate): matched by-ID comparison remains routed to release qualification (Plan 124). No new failure IDs inferred. The earlier SW-2 structural check exited 0 per [Core receipt](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7517847662); the R1.2 exact-tip structural check (`python3 scripts/astrid_dev.py check`) remains for Core because local checkout is unavailable and Dev's documentation workflow runs on main pushes or PRs, not task-branch pushes. No installed qualification is implied.

Prior scoped evidence: I6 red 47419208911, candidate 47420988061 seven parity/control passes; two broader failure IDs match base 47426277721; sweep-check 47435654448 zero mapped-file regressions, ten pre-existing failing files (file-level only); joined 47509200786 at bd3e310976ffcaca7caf631a9f52a98a432e4269. I3 red 47569876361, candidate 47571501001 green, joined 47575053792 one pass at c185e96f6cb369faaa85e8e21f0c8f8f2d2330a6. I1 joined 807ea0a8d769eb2c43eac7cd7d204791d25f2fa5 run 47603667930: 47 card plus 20 lane passes, same inherited skip-policy red and 80 findings; Core accepted (#2690/7450716820, 7466298597, 7498095738; SW-1 merged 7500685266). Installed no-enqueue and shared guard ownership are not proved. I15 candidate a029a912ae47a40cd8a20eb696e806ae0caa8464 base 2 failed/228 passed, candidate 230 passed/1 deselected; exact joined run 47953584905 success at 50c70d48b7c72cf35a939b3b49f8b1fc9d1d83bd (#2690/7500718752,7500729240). I16 joined e66558db37a98785320386d821ba4dc2948e496a, docs only seven paths +24/-8, six edits, no tests (#2690/7498586216,7497556353). Item 7 explicitly excluded, not fixed.

## Canonical item dispositions

| Item / issue (tracker state read) | Evidence and destination | Qualification |
| --- | --- | --- |
| I1 #2585 closed | SW-1 source accepted; shared I1/I9 lexical guard ownership unresolved, route residual to Release 18 (Core coordination); installed no-enqueue witness outstanding | Q6/Q10 |
| I2 #2584 open | Existing 38/09 restart/time errors; no new down authority; owner decision if residual | Q3/Q6/Q7/Q10 |
| I3 #2579 open | Joined regression selector passes; installed long-root actual render not proved | Q6/Q10 |
| I4 #1433 open | App/Runtime existing preview owner; actual timeout/retry not proved | Q6/Q10 |
| I5 #1397 open | Existing action errors owner; prior in-process repair not proof, no no-egress fixture | Q12; Q7/Q9 if supported recovery or billing harmed |
| I6 #1408 open | Parity symptom 3 joined; CLI/root/traceback residual to existing owner | Q2/Q4/Q10 |
| I7 #2586 open | Lead #2696/7447732221 explicitly removed from 122 to Retake; Runtime 7584cda, Agent bbb797524, release page records joined Retake | Q2/Q10 supported launcher |
| I8 #1253 open | I14-D/87 RN-3 source contract, installed residual not proved; see fresh evidence below; existing Plan 87 RN-3 contract owner; correlation receipt outstanding | Q6/Q10 |
| I9 #2578 closed | Source fix 10d2d49f; installed stitch refusal and denied nonloopback connect/strict audit red 47678454563; Core #2690/7473212668 verify-and-route to Plan 87 87-I9, Chrome hold until 8 Dec 18:00Z, re-claim or R18 only under Lead #2696/7464998401; not a supported-harm waiver | Q6/Q10 |
| I10 #1262 open | Native paused seek, reclassified to 124; no pass | Q6/Q10 |
| I11 #746 closed | Explicit verify-and-route #7473641295 and Core #2690/7473212668; 47598692636/job/145921659400: outcome 1 CPU render credit, 2/3 bounded, two outcome 4 attribution failures and six unsuccessful AF_UNIX name queries (not observed nonloopback IP), strict checker red. Open R18 VibeComfy #3082 multi-sink producer per Lead #2696/7451664143; no further verifier execution; existing supported output remains open | Q4/Q6/Q10; new OpenShell Q8 deferred |
| I12 #581 open | Plan94/R16 90 producer | Q2/Q4/Q10 |
| I13 #2811 open | #3160 Vision focus/tap cause; 16 IDs + setup accepted 47705943733 candidate 01d4b83b, historical 14 failed/2 timed out and observer red; pointer and successful follow-up 47717398003 claims left per #2686/7467571666; historical intake non-freeze gating #2696/7413487073; App #372/#323 coordination | Q12/Q1 |
| I14 #2812 open | I14-D exact Mac 47731209294 and raw Darwin 47686544593 same selector/refusal A 88d49ead7efe203a5c4e3d60931ab11f6b72322c R def73d7c7042cda2d533c5a0756cdd20d897c5cc VibeComfy 9d176376d809e08d4208d1521c205dc69696c92f; current head not covered; existing Plan 87 RN-3 contract owner; correlation receipt outstanding | Q6/Q10 |
| I15 #3274 open | Joined focused above; no installed claim | Q12/Q10 |
| I16 #3277 open | Six docs joined; item 7 scene.package.json vs *.scene.json explicit exclusion #2696/7485480581 | Q12; Q6/Q10 if supported build |

I8/I14 fresh #1253 comment 7482681525, Agent 7624f2ad3: missing ASTRID_REMOTION_VALIDATION_PATH on overview, single frames work, retry works after validation; diagnostic branch 1efd54dbb is not structural repair. Historical host publication vs worker handoff unresolved; correlation/receipt routed to existing Plan 87 RN-3 contract owner with claims left (Core/Lead coordination). Historical non-freeze gating selector is not a waiver of supported render failure.

## Current release-labelled inventory

Live query: repo:banodoco/astrid-dev is:issue is:open label:release:17, topn 200, returned 92 distinct issues. SW-0a historical union 81 (54 initial release-labelled); 53 overlap with union, 39 new, 28 historical not in current query (direct reads below). All returned IDs mapped once. Under [Core ruling #2690/7501939231](https://github.com/banodoco/astrid-dev/issues/2690#issuecomment-7501939231), existing owner routes stand; ambiguous implementation routes explicitly carry to Release 18 as named below, with claims left. This is a ledger routing disposition, not a waiver, tracker change or new owner decision. Any material supported failure remains open in its existing Plan 124 row. No issue label/state changed.

| Issue | Title | Destination / decision needed | Plan 124 row |
| --- | --- | --- | --- |
| [#3420](https://github.com/banodoco/astrid-dev/issues/3420) | 2084 frictions: Release 17 bring-in of fifteen fixes (umbrella) | Lead/2084 combined Agent/Runtime bring-in; #2696/7498875534 | Q1/Q5/Q6/Q7/Q10 |
| [#3298](https://github.com/banodoco/astrid-dev/issues/3298) | bug: `astrid_runtime restart` turns the hosted door back on after `--hosted-origin off` | 122 contributor restart-local-editor-url #2696/7485480581 | Q3/Q7/Q10 |
| [#3297](https://github.com/banodoco/astrid-dev/issues/3297) | bug: `python -m astrid packs` (and engines, machines, action) is "unknown command" | 122 contributor python-m-astrid-verbs | Q2/Q10 |
| [#3296](https://github.com/banodoco/astrid-dev/issues/3296) | bug: piping astrid output into `head` reports "unstructured - this is a bug" | 122 contributor CLI broken pipe/footer hints | Q12; Q6/Q10 if supported |
| [#3295](https://github.com/banodoco/astrid-dev/issues/3295) | bug: `timelines show` and other hints suggest `visualize --view`, which no longer exists | 122 contributor CLI broken pipe/footer hints | Q12; Q6/Q10 if supported |
| [#3294](https://github.com/banodoco/astrid-dev/issues/3294) | bug: `packs validate` hides the undeclared imports it refuses | 122 packs validate imports beside I6 | Q2/Q4/Q10 |
| [#3293](https://github.com/banodoco/astrid-dev/issues/3293) | bug: text-card refuses anchor, offsetX, background and its other styling params, and `add_text` has no subtitle | 122 #2696/7485926880 single core text-card; vendor lock open | Q5/Q6/Q10 |
| [#3292](https://github.com/banodoco/astrid-dev/issues/3292) | bug: `add_shot` snaps the start but not the end, so abutting off-grid shots overlap | 122 add-shot-snap-end | Q5/Q10 |
| [#3291](https://github.com/banodoco/astrid-dev/issues/3291) | bug: a caption added on a new track is hidden under the shot footage | 126 TS-18 #2696/7483045235 | Q5/Q6/Q10 |
| [#3290](https://github.com/banodoco/astrid-dev/issues/3290) | bug: run-from-source never starts chat, `--acp` does nothing, and the editor refuses the Runtime the guide starts | Lead app-intro Agent/App source guide #2696/7483045235 | Q12/Q2/Q10 |
| [#3289](https://github.com/banodoco/astrid-dev/issues/3289) | bug: clicking a shot's footage on the timeline does nothing; the shot tab hides under the ruler; the shot inspector shows no plan | Lead App app-intro #2696/7483045235 | Q5/Q10 or Q12 |
| [#3288](https://github.com/banodoco/astrid-dev/issues/3288) | bug: the Shots panel says "No shots yet" on a timeline full of shots | Lead App app-intro #2696/7483045235 | Q5/Q10 or Q12 |
| [#3277](https://github.com/banodoco/astrid-dev/issues/3277) | observation: documentation gaps found building a three.js world film from source | 122 I16 docs join; item 7 open | Q12/Q6/Q10 |
| [#3274](https://github.com/banodoco/astrid-dev/issues/3274) | observation: `timelines list` shows an empty PROJECT column, and `runs open --no-open` prints "not opened" twice | 122 I15 exact joined focused | Q12/Q10 |
| [#3062](https://github.com/banodoco/astrid-dev/issues/3062) | bug: a Remotion element clip's mediaBindings never reach the element | Lead existing release branches element-media-bindings / element-clips-ffmpeg release page, rendering owner | Q6/Q10 |
| [#3006](https://github.com/banodoco/astrid-dev/issues/3006) | Timeline SDK: visual fade_out/fade_in reject a number of seconds (audio fades accept it)  | Release 18 — timeline fade owner unresolved (Lead/Core context); no new scope | Q5/Q6/Q10 or Q12 |
| [#3004](https://github.com/banodoco/astrid-dev/issues/3004) | bug: one element clip sends the whole timeline to Remotion | Lead existing release branches element-media-bindings / element-clips-ffmpeg release page, rendering owner | Q6/Q10 |
| [#3005](https://github.com/banodoco/astrid-dev/issues/3005) | bug: packs add refuses without naming the imports, and calls a shallow source an ambiguous revision | Lead existing pack-install-reasons branch | Q2/Q4/Q10 |
| [#3003](https://github.com/banodoco/astrid-dev/issues/3003) | observation: timelines visualize has two page designs, and the one any flag picks is unreadable | Lead existing visualize-one-sheet Agent/App branch | Q12/Q6 |
| [#2993](https://github.com/banodoco/astrid-dev/issues/2993) | bug: arrange writes fractional start_ms, and clip.on floors to the frame below while render rounds to nearest | Release 18 — Retake vs 121/126 contract owner unresolved; #2680 context, individual receipt needed | Q5/Q6/Q10 |
| [#2992](https://github.com/banodoco/astrid-dev/issues/2992) | bug: installed skills point at a non-current version's Python because skill views bake sys.executable | Release 18 — Retake vs 09/38 lifecycle owner unresolved; specific receipt needed | Q2/Q3/Q7/Q10 |
| [#2991](https://github.com/banodoco/astrid-dev/issues/2991) | bug: an SDK script run outside the launcher is refused as 'an older Astrid is still running', and the suggested restart cannot fix it | Release 18 — Retake vs 09/38 lifecycle owner unresolved; specific receipt needed | Q2/Q3/Q7/Q10 |
| [#2990](https://github.com/banodoco/astrid-dev/issues/2990) | Ripple edits refuse on shot timelines: no semantic occurrence trim or ripple (ripple_delete, insert_time, close_gap, Cut.shorten) | Release 18 — Retake vs 121/126 contract owner unresolved; #2680 context, individual receipt needed | Q5/Q6/Q10 |
| [#2902](https://github.com/banodoco/astrid-dev/issues/2902) | CC-7e — Retire remaining captured continuation compatibility after native equivalence | Lead H3 Plan70 captured continuation owner | Q4/Q10/Q1 |
| [#2703](https://github.com/banodoco/astrid-dev/issues/2703) | Installer: 90 s startup verification gives up on a Runtime that is still starting, then rolls back | Release 18 — Retake vs 09/38 lifecycle owner unresolved; specific receipt needed | Q2/Q3/Q7/Q10 |
| [#2701](https://github.com/banodoco/astrid-dev/issues/2701) | A Runtime started inside a sandboxed process namespace leaves a foreground record that breaks every later install | Release 18 — Retake vs 09/38 lifecycle owner unresolved; specific receipt needed | Q2/Q3/Q7/Q10 |
| [#2700](https://github.com/banodoco/astrid-dev/issues/2700) | add_shot ids are project-wide; a clash fails the whole commit with a bare "destination_occupied" | Release 18 — Retake vs 121/126 contract owner unresolved; #2680 context, individual receipt needed | Q5/Q6/Q10 |
| [#2699](https://github.com/banodoco/astrid-dev/issues/2699) | Shot media: range exactly equal to the shot length fails the millisecond boundary check | Release 18 — Retake vs 121/126 contract owner unresolved; #2680 context, individual receipt needed | Q5/Q6/Q10 |
| [#2698](https://github.com/banodoco/astrid-dev/issues/2698) | Critical: reusing the same media in two shots in one commit fails ("media edit requires exact Runtime-verified media input") | Release 18 — Retake vs 121/126 contract owner unresolved; #2680 context, individual receipt needed | Q5/Q6/Q10 |
| [#2688](https://github.com/banodoco/astrid-dev/issues/2688) | Plan 38 R17: intermittent custody/census refusals in the 38-06 Agent assembly (needs containment-based coverage) | 38 custody containment,66 for 2324 | Q3/Q4/Q7/Q10 |
| [#2684](https://github.com/banodoco/astrid-dev/issues/2684) | Plan 38 R17 hardening: protect the observer proc view (or per-host cgroup containment) for kernel-thread / ancestry classification | 38 custody containment,66 for 2324 | Q3/Q4/Q7/Q10 |
| [#2680](https://github.com/banodoco/astrid-dev/issues/2680) | Release 16: merge Retake session fixes (agent + runtime branches claude/vibrant-noether-us2vx6) | Lead Retake #2696/7447732221, branches merged in release page | Q1/Q2/Q4/Q5/Q6/Q7/Q10 |
| [#2678](https://github.com/banodoco/astrid-dev/issues/2678) | Test baseline is red on release/16/main; Codex `--out DIR` regression | Release 18 — Retake vs generation owner unresolved; --out regression and by-ID evidence retained | Q1/Q4/Q10 |
| [#2677](https://github.com/banodoco/astrid-dev/issues/2677) | Contact sheet labels and sampling | Release 18 — Retake vs CLI/visualize owner unresolved | Q12/Q6/Q10 |
| [#2676](https://github.com/banodoco/astrid-dev/issues/2676) | Worlds from an installed package: build route and assets | Release 18 — Retake/authoring owner and build route vs new assets scope unresolved | Q6/Q10/Q12 |
| [#2675](https://github.com/banodoco/astrid-dev/issues/2675) | Overlay clips: no position/scale, and an overlay track can be silently invisible | Release 18 — Retake vs rendering owner unresolved; #3291 overlap | Q5/Q6/Q10 |
| [#2674](https://github.com/banodoco/astrid-dev/issues/2674) | Still-image clips: reuse path, launch validation and error hints | Release 18 — Retake vs rendering owner unresolved; #3291 overlap | Q5/Q6/Q10 |
| [#2673](https://github.com/banodoco/astrid-dev/issues/2673) | Finding a clip's source: `media list` pagination and derived_from | Release 18 — Retake/media owner unresolved | Q4/Q5/Q10/Q12 |
| [#2672](https://github.com/banodoco/astrid-dev/issues/2672) | CLI input handling bundle (`status --json`, empty `--edit`, frame-time trims) | Release 18 — Retake vs CLI/visualize owner unresolved | Q12/Q6/Q10 |
| [#2671](https://github.com/banodoco/astrid-dev/issues/2671) | Runtime acquisition lock timeout: wait/retry and say what holds the lock | Release 18 — Retake vs 09/38 lifecycle owner unresolved; specific receipt needed | Q2/Q3/Q7/Q10 |
| [#2669](https://github.com/banodoco/astrid-dev/issues/2669) | Installer: a failed skills refresh reports "Nothing was changed" while changing things | Release 18 — Retake vs 09/38 lifecycle owner unresolved; specific receipt needed | Q2/Q3/Q7/Q10 |
| [#2647](https://github.com/banodoco/astrid-dev/issues/2647) | pin.mjs --check should verify default pack pins against the pinned Agent (pack tree + import proof) | 09 manifest, coordinate 31/93 | Q3/Q4/Q10 |
| [#2608](https://github.com/banodoco/astrid-dev/issues/2608) | Undo refused for a function commit whose first inverse stage is an effect-free media.admit (Runtime empty-stage image) | 121 CC13/14, contract cause, PC1 | Q5/Q10 |
| [#2603](https://github.com/banodoco/astrid-dev/issues/2603) | Cause: timeline commit evidence does not have to agree with the edit that lands (admission, inverse images, retry outcome) | 121 CC13/14, contract cause, PC1 | Q5/Q10 |
| [#2596](https://github.com/banodoco/astrid-dev/issues/2596) | Add-only Timeline.commit of imported clips refused on an installed Release 16 (split from #2576) | 121 CC13/14, contract cause, PC1 | Q5/Q10 |
| [#2587](https://github.com/banodoco/astrid-dev/issues/2587) | observation: no disk-space check before staging a new program version (~3 GB each) | 09-B free space | Q1/Q3/Q10 |
| [#2586](https://github.com/banodoco/astrid-dev/issues/2586) | observation: running SDK scripts needs a hand-built environment; no supported `run-astrid python` entry | Retake explicitly removed I7 | Q2/Q10 |
| [#2584](https://github.com/banodoco/astrid-dev/issues/2584) | observation: first CLI call after a Runtime restart fails once with "neutral runtime bootstrap returned no actor_id"; `astrid-runtime down` refuses | 122 I2/38 | Q3/Q6/Q7/Q10 |
| [#2582](https://github.com/banodoco/astrid-dev/issues/2582) | observation: base manifest's astrid_motion pack pin fails the newer Agent's import check | 09 manifest, coordinate 31/93 | Q3/Q4/Q10 |
| [#2579](https://github.com/banodoco/astrid-dev/issues/2579) | observation: Chromium "Socket path too long" crash when rendering with full Chromium and a long data root | 122 I3 | Q6/Q10 |
| [#2456](https://github.com/banodoco/astrid-dev/issues/2456) | Release 17: Darwin launch validation after the Plan 112 render and visualize waves (and the I4 ETA warm-up guard) | 122/38 Darwin witness Plan91 later | Q6/Q7/Q10 |
| [#2324](https://github.com/banodoco/astrid-dev/issues/2324) | Release 17: one core custody contract for generation jobs (admitted-spec commitment + per-output check), replacing H3's pack-local custody | 38 custody containment,66 for 2324 | Q3/Q4/Q7/Q10 |
| [#2300](https://github.com/banodoco/astrid-dev/issues/2300) | Release 16 standalone generation guide still advertises managed installation | 94/90 producer | Q2/Q4/Q10 |
| [#2284](https://github.com/banodoco/astrid-dev/issues/2284) | Native parent track edits leave divergent track lists and prevent detached save | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#1793](https://github.com/banodoco/astrid-dev/issues/1793) | Runtime: restart after unclean stop refuses the realm because the startup integrity scan times out (23 "interrupted" history rows) | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#1731](https://github.com/banodoco/astrid-dev/issues/1731) | Generate on a workflow with missing custom nodes or models should print the exact install steps; unknown packs and models must be addable with a flag (SAM Audio is the test case) | 94/90 producer | Q2/Q4/Q10 |
| [#1648](https://github.com/banodoco/astrid-dev/issues/1648) | Host-disk guard fails a finished remote job as "failed" and blocks release admission; the generated clip survives and the pod was healthy | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#1521](https://github.com/banodoco/astrid-dev/issues/1521) | Heavy signed realms fail Runtime startup admission: a normal start does not come up | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#1514](https://github.com/banodoco/astrid-dev/issues/1514) | Recovery after a failed or lease-lost task: cancel does not clear the stuck state, and the next task is blocked | 38 #1514 cause | Q7/Q10 |
| [#1502](https://github.com/banodoco/astrid-dev/issues/1502) | bug: an orphaned queued render is claimed after a source-stack restart | 38 #1514 cause | Q7/Q10 |
| [#1500](https://github.com/banodoco/astrid-dev/issues/1500) | bug: render refuses explicit easing on a fade that editor preview accepts | 122 rendering cause/87 prior proof, shipping audit | Q6/Q10 |
| [#1474](https://github.com/banodoco/astrid-dev/issues/1474) | bug: a failed render leaves the managed session slot occupied | 38 #1514 cause | Q7/Q10 |
| [#1475](https://github.com/banodoco/astrid-dev/issues/1475) | bug: failed render scratch is not reclaimed and blocks the next admission | 38 #1514 cause | Q7/Q10 |
| [#1473](https://github.com/banodoco/astrid-dev/issues/1473) | bug: custody cleanup aborts a live render when descendant capture fails | 38 #1514 cause | Q7/Q10 |
| [#1472](https://github.com/banodoco/astrid-dev/issues/1472) | bug: long renders lose the execution lease while the Runtime is unresponsive | 38 #1514 cause | Q7/Q10 |
| [#1469](https://github.com/banodoco/astrid-dev/issues/1469) | bug: editor preview and render use different revisions of the same element pack | 122 rendering cause/87 prior proof, shipping audit | Q6/Q10 |
| [#1450](https://github.com/banodoco/astrid-dev/issues/1450) | A RunPod claim that hits its task deadline leaves a journal that blocks every new claim, and nothing recovers it (Release 15) | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#1433](https://github.com/banodoco/astrid-dev/issues/1433) | Editor preview pack loading times out under load with misleading recovery state | 122 I4 App/Runtime | Q6/Q10 |
| [#1412](https://github.com/banodoco/astrid-dev/issues/1412) | bug: imported videos have no resolution in the registry, so preview and render frame them differently | 63/122 existing media, 80 expansion deferred | Q5/Q6/Q10 |
| [#1408](https://github.com/banodoco/astrid-dev/issues/1408) | bug: project-pack authoring on an installed stack: unreachable CLI, wrong default folder, and validate passes what admit refuses | 122 I6 parity only | Q2/Q4/Q10 |
| [#1402](https://github.com/banodoco/astrid-dev/issues/1402) | bug: all SDK sessions of one actor share one outbox per timeline, so agents block and replay each other | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#1397](https://github.com/banodoco/astrid-dev/issues/1397) | observation: an action failure prints the one useful line under three copies of a traceback | 122 I5 existing action errors | Q12/Q7/Q9/Q10 |
| [#1347](https://github.com/banodoco/astrid-dev/issues/1347) | R15: reload inside the post-ACK recovery-slot cleanup window shows 'version no longer exists' and holds the next edit | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#1307](https://github.com/banodoco/astrid-dev/issues/1307) | observation: three timeline tests fail, and 37 error at setup, on the untouched Release 15 forward base in astrid-agent | 121/63 matching pins,91 broader deferred | Q1/Q5/Q10 |
| [#1262](https://github.com/banodoco/astrid-dev/issues/1262) | bug: editor preview goes black after a paused seek | 124 I10 | Q6/Q10 |
| [#1253](https://github.com/banodoco/astrid-dev/issues/1253) | bug: every timeline render is refused on an installed release | 122 I8/I14-D to existing 87 RN-3 contract owner; correlation receipt outstanding | Q6/Q10 |
| [#1246](https://github.com/banodoco/astrid-dev/issues/1246) | bug: a failed timeline commit can leave the timeline stuck with no supported way to clear it | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#966](https://github.com/banodoco/astrid-dev/issues/966) | bug: an edit made right after the editor shows "Saved" can stay a local draft and never publish | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#825](https://github.com/banodoco/astrid-dev/issues/825) | observation: on macOS, update, restart and uninstall of an autostart-off installation fail with "launchd service configuration is malformed" whenever another Astrid is loaded for the same user | 09/38 isolated Mac custody | Q3/Q7/Q10 |
| [#785](https://github.com/banodoco/astrid-dev/issues/785) | observation: an H3 end-to-end test fails intermittently in Agent CI ("frame coverage does not match"), on pull requests that do not touch it | 124/66 H3 existing fixture,91 later | Q1/Q4/Q10 |
| [#775](https://github.com/banodoco/astrid-dev/issues/775) | A rented machine's spend limit trusts the host clock | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#732](https://github.com/banodoco/astrid-dev/issues/732) | [R14 Editor] A rejected timeline save (400/422/404/405) leaves the editor stuck with no way out | 63/121 save/recovery,38 startup | Q5/Q7/Q10 |
| [#642](https://github.com/banodoco/astrid-dev/issues/642) | Lock-order deadlock between a changed-provider binding and a generation can block release and expiry | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#641](https://github.com/banodoco/astrid-dev/issues/641) | Release of a busy machine depends on the local producer acknowledging cancel | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#637](https://github.com/banodoco/astrid-dev/issues/637) | Plan 39: 133 SDK timeline tests assert a hardcoded Runtime commit that matches neither R12's nor R13's pin | 121/63 matching pins,91 broader deferred | Q1/Q5/Q10 |
| [#627](https://github.com/banodoco/astrid-dev/issues/627) | observation: the legacy runpod.provision and runpod.session actions still rent pods outside `machines claim` | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#621](https://github.com/banodoco/astrid-dev/issues/621) | Plan 39: Pinokio adapter readiness test is flaky (one-shot post-ready process snapshot) | 09/38/122 existing Pinokio readiness,10/91 broader later | Q3/Q7/Q10 |
| [#619](https://github.com/banodoco/astrid-dev/issues/619) | observation: runpod-lifecycle's wait_ready and two SDK-path reads have no deadline and can't be cancelled | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#617](https://github.com/banodoco/astrid-dev/issues/617) | observation: RunPod cede POST retries have no write-ahead journal record, so a crash between a retry and its record leaves custody unknown | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#616](https://github.com/banodoco/astrid-dev/issues/616) | observation: a cancel or timeout during RunPod admission strands a zero-POST journal as allocation_unknown with safe_to_retry=False | 94-P/38 existing paid lifecycle | Q9/Q7/Q10 |
| [#607](https://github.com/banodoco/astrid-dev/issues/607) | bug: astrid generate can't reach cloud- or provider-only catalog entries: --placement always routes to the ComfyUI path | 94/90 producer | Q2/Q4/Q10 |
| [#581](https://github.com/banodoco/astrid-dev/issues/581) | observation: A fresh install cannot generate until someone creates a project: the first `generate` is refused with "project is required for generation", and neither the RunPod skill nor the generate... | 94/90 producer | Q2/Q4/Q10 |

## Historical union absent from current open-labelled query

Direct reads, not inferred closed from search absence.

| Issue | State | Destination | Q |
| --- | --- | --- | --- |
| #746 | closed | I11 verify-and-route | Q4/Q6/Q10 |
| #584 | open | 09 engine receipt | Q2/Q3 |
| #579 | open | 09 engine upgrade | Q2/Q3 |
| #2138 | open | 38 Darwin custody | Q3/Q6/Q7 |
| #808 | open | 38 custody | Q3/Q7 |
| #1952 | open | 93/94 Desktop Windows | Q2/Q4 |
| #2585 | closed | I1 | Q6/Q10 |
| #2057 | open | 63/04 separate verdict | Q5 |
| #2595 | closed | 121 inverse | Q5 |
| #2580 | closed | R16 owner/09 pin update | Q3 |
| #2578 | closed | I9 | Q6/Q10 |
| #2576 | closed | 121/63 admission | Q5 |
| #2567 | open | 121 undo | Q5/Q12 |
| #2293 | open | R16 112/renderer FFmpeg SDK | Q6/Q10 |
| #2583 | closed | R16 browser cache/09 | Q3/Q6 |
| #2581 | closed | R16 proxy/09 | Q3 |
| #2414 | open | R16 93/94 | Q2/Q4 |
| #2649 | open | R16 owner/122/94 exports | Q6/Q12 |
| #2644 | open | R16 owner/94/122 reserve refusal | Q6/Q7 |
| #2629 | open | R16 Vision | Q12 |
| #2606 | open | R16 chat attachments | Q4/Q10/Q12 |
| #2308 | open | R16 Plan67 | Q4/Q9 |
| #2269 | open | R16 App test | Q1/Q6 |
| #2257 | open | R16 custody test | Q1/Q9 |
| #2059 | open | R16 Plan79 streaming | Q4/Q5/Q6 |
| #1690 | open | Plan77 integrity/63/121 | Q5/Q7 |
| #1657 | open | Plan77/121 undo availability | Q5 |
| #1507 | open | R16 Plan77 App initialization/94 | Q2/Q5/Q10 |

## Additional accepted bring-ins not yet release-labelled

Lead #2696/7498875534 and umbrella #3420 accept 2084 fifteen fixes; #3274/#3277 in live inventory. Remaining thirteen directly read open. Owner/Lead must reconcile missing release labels and exact combined join receipts (not done by SW-2).

| Issue | Existing route | Q |
| --- | --- | --- |
| #3264 | import-scene false failure after commit 63/121 | Q5/Q10 |
| #3265 | deleted clip reuse retry 121 | Q5 |
| #3267 | archive startup 121/122/38 | Q5/Q7/Q10 |
| #3268 | structured body limit 121 | Q5/Q7 |
| #3269 | render cap 87 | Q6 |
| #3270 | attempt deadline 87 | Q6/Q7 |
| #3271 | FFmpeg refuses own output 87 | Q6 |
| #3272 | SDK docs 121 | Q12/Q5 |
| #3273 | world compression/size Lead contributor | Q12/Q6 |
| #3275 | import-scene clip name Lead contributor | Q12/Q5 |
| #3276 | source manifest workspace start hint Lead Runtime contributor | Q2/Q7 |
| #3287 | editable identity/restart loop Lead Runtime/Agent | Q3/Q7/Q10 |
| #3314 | world source window Lead contributor | Q5/Q6 |
| #3434 | Release 18 — later umbrella comment 7499897658: deps hint fixed, linked node_modules remains open; placement unresolved | Q6/Q7 |
| #3435 | Release 18 — later umbrella comment: validation restart hint; placement/receipt unresolved | Q6/Q7 |

#3436/#3437 explicitly design-first, not on branch; no scope addition. App-intro #3292/#3294–3298 accepted #2696/7485480581; #3293 single core source delegated #2696/7485926880; prior manager #2690/7488148453 six refs absent, vendor-lock outstanding, receipts needed. #3288–3291 Lead bring-in #2696/7483045235, #3291 coordinate 126 TS-18. Existing scope, not SW-2 product edits.

## Claims left

- Q1 matched by-ID proof (Plan 124/qualification): unmatched: Agent plan 50c70d48 has focused run 47953584905 green only; Runtime/App exact-main runs red; by-ID comparison routed to release qualification (Plan 124).
- Residual owner routes and receipts: shared I1/I9 guard ownership routed to Release 18 (Core coordination); #1253/I14-D correlation to existing Plan 87 RN-3 owner; app-intro and 2084 receipts to existing contributor/Lead and named plan owners. Ambiguous issue routes explicitly named for Release 18: #3006, #2993, #2992, #2991, #2990, #2703, #2701, #2700, #2699, #2698, #2678, #2677, #2676, #2675, #2674, #2673, #2672, #2671, #2669, #3434, #3435. No issue labels or states changed.
- Installed qualification: each Q2–Q10 material supported failure remains open in its stated qualification row. Structural check run by core-orchestrator, not this author; no local checkout or push run required under the ruling.

 Keep unresolved material supported behavior in Q2–Q10 (especially Q6 installed rendering and Q7 recovery, not Q8 deferred OpenShell). Q11 publication and Q12 nonblocking friction are not waived. No new GPU/paid live proof, no new OpenShell scope. All destinations are proposed/verified existing routes as indicated, not a new owner decision or authority to declare release ready.
