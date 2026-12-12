# Release 18 issue triage (scout pass): 12 Dec 2026

This is a read-only scout pass under [Triage](../../../../agent/shared/workstreams/triage.md) steps 1–4 and 6. No issue was commented on, labelled or closed. The rows are evidence to check, not a verdict. The evidence base is product `origin/release/17/main` (Agent `f7efe996f`, Runtime `6887d5ff`, App `bf30631f0`, VibeComfy `e096789c`), because Agent `origin/main` (`3bff5f535`, 10 Dec) lags it and Agent `release/18/main` (`fc7f52217`) was cut from it. A fix on `release/17/main` closes its issue only when Release 17 lands, so those rows are verify-and-close.

## Intake

The cutoff is 2026-11-25. `releases/17.md` records no cut date: scoping began 30 Nov, launch on 2 Dec, and the R17 triage covered `release:17` only. All queries use `gh api -X GET search/issues`, with `per_page=100` and pages read until a page came back short.

| Query (`repo:banodoco/astrid-dev is:issue is:open …`) | Count |
| --- | --- |
| `label:release:18` | 3 |
| plan labels for the 35 included plans (from all open issues) | 62 (61 non-board) |
| `label:bug created:>=2026-11-25` | 60 |
| `label:observation created:>=2026-11-25` | 43 |
| `label:usertest created:>=2026-11-25` | 2 |
| **Set, deduplicated, `board:` titles removed** | **166** |
| all open issues / without `board:` | 675 / 604 |
| `label:release:17` (open, non-board) | 100: 42 in the set, 58 outside it |

Only these included plans have labelled issues: 39 (34), 55 (10), 50 (6), 81 (6), 91 (5), 32 (3), 13 (2), and 17, 20, 37, 80, 29, 04 and 75 (1 each). No issue is labelled for 25, 12, 133, 47, 34, 76, 86, 19, 82, 92, 83, 110, 10, 30, 18, 15, 123, 31, 79, 107 or 129.

## Counts by disposition (166)

| Close | Owned | Decide | Cause | Follow-up elsewhere | Sweep (Fix) |
| --- | --- | --- | --- | --- | --- |
| 39 | 71 | 9 | 10 | 12 | 25 |

The headline is that **30 Close rows were checked as fixed on `release/17/main`** but are still open, and about 20 more `release:17` issues outside the set are in the same state. **Fixes with red tests for about 20 more issues sit on unmerged `release/17/*` contributor branches.** Agent has 40 unmerged topic branches and Runtime 5, including `recast-session-fixes` (46 unpicked commits), `minkhole-session-fixes` (15) and `h3-audio-coverage` (21). None has an open PR.

## Issues

Legend: Real is Y, N or ? (unknown). H marks harm-class. A/R/App/VC/Dev stand for astrid-agent, astrid-runtime, astrid-app, VibeComfy and astrid-dev. A check fails today unless the row is Close.

### Close: fixed on `release/17/main` or superseded (39)

| Issues | Evidence | Check |
| --- | --- | --- |
| #3264 #3265 #3267 #3268 #3269 #3270 #3271 #3272 #3273 #3274 #3275 #3276 #3277 (items 1–6) #3287 #3314, umbrella #3420 | 2084-frictions merged into r17 main ([Agent #760](https://github.com/banodoco/astrid-agent/pull/760), Runtime branch merged); for example `d97a65cb1` stall watchdog, `d2835ba64` progress deadline, `757d8007c` reused-id refusal, `faaa006f8` FFmpeg silent audio | Each issue's red test passes on r17 main |
| #2586 #2991 #2992 #2993 | Minkhole/Retake bring-in `bbb797524`, `78b92565b`; Runtime `7584cda03` | `run-astrid python` exists; skill view names `run-astrid` |
| #3003 #3004 #3005 #3062 #3290 #3291 #4069 | Agent PRs #740, #741, #742, #744, #755, #756, #779 on r17 main | PR tests |
| #3288 #3289 | App `3de9fdba1` (#438), `4ed3e0780` (#439) | App tests |
| #2579 | Plan 122 I3 `c185e96f6` is an ancestor of r17 main | I3 kept test |
| #2724 #2725 #2726 | Historical Plan 87 notes, no current reproduction (as their own text says) | Verify once on R17, close if not reproduced |
| #3472 | Its author's correction: "not a proven bug" | — |
| #2058 #2059 #2060 #2061 #2063 | Release 16 pre-dispatch sense checks; Release 16 is Final | — |

Residuals moved to Sweep: #3005 (validate's skip list, `authoring_only`), #3277 item 7 (claims-left), #3004 (performance of abutting caption windows, as a follow-up).

### Sweep candidates (25)

| # | Title (short) | Real | Repo / area | Fixed-check | Notes |
| --- | --- | --- | --- | --- | --- |
| 3756 | Minkhole session umbrella | Y: branch out of r17 main | R+A timeline store, boundary, SDK, pack git | Split into 5 rows, one per item test: `test_edit_after_undo_to_existing_shot_revision_is_accepted`, `test_launcher_wait_outlasts_runtime_admission`, `tests/sdk/test_shot_track_on_top.py`, `tests/core/pack/test_git_environment.py`, service data-root guard | **H** (edits refused after undo; Runtime won't start after cold reboot; a second Runtime takes over services). Item 6 (`.astrid/2`) → Decide; item 4 → H3 |
| 3760 | Placed clips in FFmpeg, SDK labels (#2675, #2296, #3750) | Y: `test_ffmpeg_placement` is absent from r17 main; branch `release/17/minkhole-frictions` is **not on origin** | A rendering/ffmpeg, SDK; App test | `test_ffmpeg_placement`, `test_function_media_label` | **H** (a film with a placed clip and a Python element cannot render). Locate the branch first |
| 3750 | Singular `timeline` hint | Y: `hivemind.py:253` | A gateway | `tests/test_hivemind_family_hint.py` | Part of #3760 |
| 3292 | `add_shot` end not snapped | Y: branch unmerged | A SDK | Abutting off-grid shots commit | `release/17/add-shot-snap-end` |
| 3293 + 3303 | text-card params; two definitions | Y: rendering `element.yaml` lacks anchor/offsetX; local copy still exists | A packs/rendering | `Clip.set(anchor=…)` accepted; one definition resolves | `text-card-params` |
| 3294 (+3005 residual) | `packs validate` hides imports | Y: branch unmerged | A pack loader | validate lists `path:line imports` | `packs-validate-imports` |
| 3295 | Hints suggest removed `--view` | Y: `cli_working.py:369`, `cli_visualize.py:592` | A timeline CLI | Every suggested command parses | `show-footer-hint` |
| 3296 | `\| head` reports "bug" | Y: gateway `__init__.py:107` catches broadly, no BrokenPipe handling | A gateway | `astrid --help \| head` exits quietly | `cli-broken-pipe` |
| 3297 | `python -m astrid packs` unknown | Y: `__main__.py` bypasses `console.py:145` | A | `python -m astrid packs --help` exits 0 | `python-m-astrid-verbs` |
| 3298 | `restart` re-enables hosted door | Y: Runtime `cli.py:197` defaults the origin | R CLI | restart keeps `--hosted-origin off` | `restart-local-editor-url` |
| 3299 | `status` with no Runtime → unstructured bug | ? | A gateway | Message names no Runtime and a start command | |
| 3301 | Sign-in line names a missing launcher | Y | A chat bridge | Source setup gives a valid hint | `acp-dev-local` (A+R) |
| 3284 | CLI user gets SDK advice | Y: `_commit_wording.py:49` | A SDK/CLI | Structural error-code → CLI action test | |
| 3285 | Minor docs (guide names `release/16/main`) | Y: `run-from-source.md:5` | A docs | agent-test case | |
| 3300 | Editor media idle timeout at 60 s | ? | R proxy / App | Large `/v1/objects` streams without idle abort | Related #1433 |
| 3434 | Linked `remotion/node_modules` refused late | Y (half open, per #3420 comment) | A rendering | Refused before queue | |
| 3435 | Launch-validation race for visualize worker | Y: `58fd37134` unmerged | A rendering | Red test on the branch | Via #3574 |
| 3471 | Generated media refused by handle | Y: `3b2d30ea9` unmerged | A SDK | `tests/sdk/test_media_handles.py` | Via #3574 |
| 3573 | Retake skills: stills, golden path | Y: unmerged | A docs | agent-test | Via #3574 |
| 3474 | Skills never say to follow a task | ? | A skills | agent-test | |
| 4301 | Embedded live scene listed missing | Y: `sdk/timeline_import.py:329` | A import | Embedded scene not in `missing_effects` | Candidate `fix/4301-embedded-scene-import` |
| 2293 | FFmpeg refuses SDK static hold + bounds | ? (#741 may cover it) | A ffmpeg | Verify first | |
| 583 | `--inputs-json` drops `--edit` | ? | A generation CLI | Merged inputs reach `image_ref` | plan:55, outside LS-7 |
| 855 | Five VibeComfy default workflows don't compile | ? | VC | Compile against target schemas | plan:55; possibly **H** |

### Owned (71)

| Issues | Owner | Note |
| --- | --- | --- |
| 578 585 606 611 612 613 633 636 647 733 805 806 807 809 910 925 964 971 984 1002 1006 1007 1011 1127 1130 1158 1290 1291 1313 | Plan 39 (13 for #1290/#1313) | R12–R15 era; the held lane should stale-check them first. Several are probably obsolete |
| 621 637 785 1307 2456 1367 3279 3280 3302 4302 2812 | Plan 91 (Agent green) | #4302: `test_timeline_transfer_actions.py:282`, `test_timeline_export.py:141` call the retired route |
| 3286 | Plan 39 Runtime green | StaleOwnerTests |
| 575 576 577 | Plan 50 | |
| 1292 1293 1320 1369 | Plans 81/75 | #1320 visualize lease closed: verify |
| 588 593 601 3621 3637 | Plan 32 (portable generation) | #3637: a warm H3 take is 290 s, 12% sampling |
| 3819 | Plan 133 | Motivating evidence |
| 586 / 3082 | Plan 17 (VibeComfy) | |
| 581 | Plan 20/37 (R17 Plan 94 verifies) | |
| 1412 | Plan 80 | `91acdb3a4` partial; oversize probe left |
| 2810 | Plan 29 | **H** broken update (safe stop) |
| 2057 | Plan 04 | |
| 2567 | Plan 86 | |
| 2345 | Plan 92 | |
| 3570 3571 3473 4068 | H3 lane, Plan 107 | Fixes on `h3-*` branches |
| 2582 2587 2596 2608 4267 | Release 17 (09, 121, 128) | Carry if R17 does not land them. #2587 is **H** |

### Decide (9)

#2584 (`down` authority; also #3883), #2811 (feed or remove the Vision roadmap), #4280 (Plan 84 scope), #1396 (public understanding contract), #3588 (short media ids, a 3-repo contract; branch `media-short-ids` exists), #3612 (CPU transcription path), #3833 (executor concurrency vs paid idle), #1141 (authorize the 1.001 s expectation), #590 (Plan 50 scope).

### Cause (10)

| Cause | Symptoms | Existing note | Kind |
| --- | --- | --- | --- |
| Render provenance / launch-bound pack identity | #3882 **H**, #3885 **H**, #3886 **H** (+#1469 outside the set) | none; needs a new `idea` | Contract: render records pack revision and renderer |
| Task / Runtime recovery after kill or restart | #3884 **H**, #3883 **H**, #3467 **H** (+#1514 group) | #1514 | Lifecycle contract |
| Store contention during long jobs | #3468 **H** (a second cause was found after `ac42accc`) | none | Store read fence |
| Paid machine lifecycle | #3572 **H**, #3469 (money) | #627/#642; Plan 94-P moved to R18 on 12 Dec | Paid lifecycle |
| Element design size | #3803 **H** (all 8 Python renderers; 2 hard-fail) | none | Element contract |

### Follow-up elsewhere (12)

#610 #896 #907 #948 #955 #975 #1017 (Plan 55 phases outside the R18 LS-7 slice); #1952 #2414 #2034 (real Windows hardware: Plan 124/94); #2742 (Dev task-claim header, now with Otto adoption's `task claim` family); #3622 (H3 exposure flicker: idea for the H3 lane).

## Synthesis

**Cause groups.** (1) *Unlanded contributor work*: about 20 issues whose fixes and red tests exist on unmerged branches (#3574 recast, #3756, #3760, plus 8 single-topic branches). This is a process gap, not a product cause: film-making sessions file and fix, but nothing routes the bring-in after the owner places it. (2) Render provenance: 3 harm issues. (3) Runtime recovery after kill or restart: 3–4 harm issues, overlapping the existing #1514. (4) Paid lifecycle. (5) Element design size. (6) CLI/SDK message and hint polish (#3284 #3295 #3296 #3297 #3299 #3301 #3750): independent and cheap.

**Top harm-class items.** #3756 (undo makes a shot uneditable; Runtime refuses a cold start; a second Runtime takes over services); #3882/#3886/#3885 (delivered film differs from the approved one or cannot be re-rendered); #3467 (container restart deadlocks the Runtime); #3572/#3469 (claimed RunPod machine lost or deadline shortened); #3760/#2675 (a film cannot render); #3803 (no `astrid_video` output above 720p); #3884/#3883 (render custody); #3468 (saves stall during GPU jobs); #2810/#2587 (update).

**Stale clusters outside the set** (438 non-board issues; 246 not updated since 28 Nov). 90 carry only `release:14/15/16` labels. Plans 122 (done) and 59, 40 and 48 (done) still have 22, 12, 4 and 3 open labelled issues. Probable duplicates: #3005/#3294, #2584/#3299/#3883, #2293/#3004/#3271/#2675, #3293/#3303, #3473 and #3756 item 4, #3269/#3270.

**Recommendation: yes, run a "Release 18 friction sweep"** from `templates/project/sweep/` with one manager in **its own small lane**. It touches Agent CLI/SDK/timeline/rendering files that no running R18 lane owns: portable generation is generation and machines, timeline-format is standalone, and green/host are held. Sharing those lanes would block on their reservations. Plan 18/75/76 files overlap, but none of those plans has started.

- **Rows: about 30** at the start. The 25 Sweep issues, with #3756 split into about 5 and #3760 into about 2, make about 30. About half are bring-in rows (make the branch's own test red on `release/18/main`, merge, prove), and half are fresh N-route fixes. Add one verify-and-close batch row for the 39 Close issues plus the about 20 fixed R17 issues outside the set, run when Release 17 lands on `main`.
- **Repos:** Agent (about 22 rows), Runtime (about 5: #3298, #3756 items 1/2/8, #3300), App (2), VibeComfy (1), Dev docs/agent-tests (2).
- **Owner first:** place the #3574 recast umbrella (unlabelled and outside this query, 46 commits). Its paid-lifecycle parts go to the Cause/94-P route, not the board. Also decide #3756 item 6 (`.astrid/2`).
- **Release 17 leftovers:** include them, but only through the Release 17 follow-up route at its freeze. Of the 58 `release:17` issues outside the set, about 20 have referencing commits on r17 main (#2669–#2703, #2990, #3006, #966…). Those are verify-and-close. The bounded ones R17 won't fix (for example #2671, #2672 residuals, #3006 if it is not fixed) become rows. The Plan 122 causes (#1514, #1793/#1521, #1469/#1500, #627/#642, #581 group) stay causes and are not rows.
