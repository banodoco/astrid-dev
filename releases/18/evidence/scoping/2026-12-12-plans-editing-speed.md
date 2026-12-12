**Date:** 2026-12-12
**Reviewer:** read-only scoping subagent (for `release-18-lead`)
**Sources (main / release/17/main):** Dev `cfc4ba19fe`; Agent `3bff5f5358` / `f7efe996f` (release/18/main `fc7f5221`); Runtime `958814ba03` / `6887d5ffa3`; App `ee1c866a92` / `bf30631f04`; VibeComfy `62e8b4aa84` / `e096789c45`; plan records; boards #2795 and #2696.

# Release 18 scoping: editing, speed, media and docs plans (75, 76, 86, 37, 19, 55, 81, 82, 92, 04, 18, 80, 79)

## Release 17 gates, as of today

- **Plan 121:** every row is merged on `release/17/plan-121` except R1.1, which waits on Plan 38's re-vendor (38-L). The branch is **not in `release/17/main`** (Agent +50, Runtime +26 commits).
- **Plan 63:** DS-1 to DS-3, US-1 and US-2 are merged on the plan branch. Still open: US-PI, US-PH and US-P (undo speed proof), and R/DS-R (the concurrency verdict). The branch is **not in `release/17/main`** (App +26, Agent +11).
- **Records gap:** Plan 63 names its own "Release 18" rows (the rest of CC-5b, CC-5c, CC-3, CC-6, CC-15, CC-16, CC-17, the rest of CC-10, and DS-5/DS-6). None of them are in R18's Included plans.
- **Plan 38** (R17 core, 14 rows open) owns the execution host files that the speed chain edits.
- **Release 19's Plan 102** consumes "accepted 63/75/76/77/89 and Plan 18", plus Plan 129's typed operations.

## Editing chain: 75, 76, 04, 18

**75 — One acceptor (fast saving).**
- Promise: a one-clip edit is accepted in 300 ms at the median, whatever the history length.
- Done: none of the plan's rows. Plan 89 removed the cheap costs (Runtime #123, Agent #648, App #400). The R16 qualifier still measured 13.2–14.2 s per 300-clip save. Plan 121 US-3 (`48f4a0dd`) covers part of CC-2.
- Remaining:
  - Must: FS-0, FS-1, CC-1, CC-2, CC-11, FS-3a, FS-3b, FS-5, FS-6.
  - Should: FS-2, CC-9.
  - Later: FS-4.
- Gates: Plan 63's unallocated CC-3, CC-13 and CC-15, and Plans 63/121 landing. FS-6 overlaps Plan 102's commit verification.
- Size and records: about 24.5 days, unestimated since Plan 89. Records are stale (R15 base).
- **BACK BURNER → R19 / first 0.2 speed release.**
- Owner decision: build FS-3b and FS-6 on today's provider, or inside Plan 102? I recommend Plan 102, with only FS-0 and FS-1 (measurement) earlier.

**76 — Editing together.**
- Promise: a person and an agent edit at once without blocking, overwriting or surprises.
- Done: none of ET-0 to ET-6. The App still polls every 30 s (`useTimelineQueries.ts:8` on main and R17).
- Remaining: must ET-0 to ET-6.
- Gates: Plan 63's CC-5b leftovers, owner decision D17 (for ET-1 and ET-4b), and Plans 63/121 landing. Shares App history/queue hooks with Plan 63.
- Size and records: about 12 days. Unassigned.
- **BACK BURNER → R19 with Plans 75 and 102.**
- Owner decision: D17. Decide it when Plan 102 is scoped.

**04 — Concurrent edits.**
- Promise: independent writers never silently overwrite or block each other.
- Done: the implementation lives in Plans 63 and 121. Plan 04 has no Progress table.
- Remaining:
  - Must: CE-FINAL (mapped checks plus a sibling-Undo case on Plan 63's final build) and CE-END.
  - Conditional: CE-REPAIR.
- Gates: Plan 63 DS-R and Plan 124's Q5 check, both in R17.
- Size: about 1–2 days.
- **BACK BURNER (credit-only).** Close it on R17's Plan 63/124 verdict, as the 2 Dec ruling says. It needs work only if CE-FINAL fails.

**18 — Timeline editing, Phase A.**
- Promise: packs ship named timeline commands that any agent can list and run (CLI, MCP, Python), each one commit and one undo, plus exact frames in one call.
- Done: nothing. There is no `timelines ops`/`send`, no `operation.yaml`, no `frames.py`. `--frame` still takes a single value (R17 `domain_timelines.py:1190`).
- Remaining:
  - Must: A0, RS1, A1 to A4, FR-1.
  - Should: A5.
  - Phase B is not scheduled.
- Gates: Plans 121 and 63 landing. `domain_timelines.py` and the visualize path are still changing in R17 (#740). It overlaps Plan 129's semantic operations and Plan 102's typed batch, so doing it now risks a second operation contract.
- Size: about 10–11 days must plus 2 should.
- **BACK BURNER → R19 with Plan 102.** FR-1 alone (about 1–2 days) could be a later filler card.
- Owner decision: confirm that Phase A waits for Plan 129's operations. I recommend yes.

## Speed chain: 55, 81, 82, 92

Plan 112 measured a warm `timelines render` at 17.8 s. About 5.5 s of that is overhead these plans own:

| Overhead | Time | Owner |
| --- | --- | --- |
| Launcher connection | 1.18 s | Plan 92 GS-1 |
| First pack discovery | about 1.0 s | Plan 82 RA-0b |
| Host claim and client polling | 0.45 s + 1.26 s | Plan 55 LS-7 |
| Unspanned client work plus 36 Runtime calls | about 1.6 s | Plan 81 US-6 |

**55 — LS-7 first half.**
- Promise: neither the host nor the caller polls.
- Done: only on `release/14/plan-55`: Runtime #58 `f3dc970a` (about 2.4k lines) and Agent #384 `6451821e`. **Neither is on any current line.**
- Remaining:
  - Must: re-port onto the current line, proved on render, visualize and generation.
  - Should: LS-7.1 and LS-7.2.
  - Everything else stays deferred.
- Collisions: `generic_host.py` and `invocation.py`, and Runtime `service.py`/`store.py`. Those are Plan 38 (R17), Plan 32 F3 (portable), Plan 121's Runtime store, and Plans 13/83.
- Size and records: about 4–6 days at route S. The owner is stale (the R14 Lead) and the base is four weeks old.
- **BACK BURNER.**

**81 — Once per command.**
- Done: US-0 to US-5a, US-7, US-8 and most R1.x rows (for example #487, #500, #505, #527, #551). The content of #514 is on main: its test `tests/sdk/test_timeline_media_once.py` is present, although merge `ac47bea5` is not an ancestor because the branch was rebuilt.
- Remaining:
  - Must: the US-6 remainder.
  - Open: R1.1, R1.2, R1.9 and R1.12 to R1.14 are external or attestation leftovers.
- Collisions: `sync.py` and `media_add.py`, shared with Plans 80, 18 and 63.
- Size and records: about 2–3 days. The owner is stale: "that run ended".
- **BACK BURNER.** Close Plan 81 with recorded limits and move US-6 into a consolidated speed plan.

**82 — Reuse across commands, stage 2.**
- Done: RA-6 (`4f639cc0`) and RA-1b (`a886351d`) are on main. RA-0a lacks the real-ComfyUI timings. Its prerequisite, Plan 87 RN-4 (`5fb81ae3`), has landed.
- Remaining:
  - Must: RA-0b (about 1.0 s, which also helps render and visualize).
  - Should: RA-2.
  - Then: R.
- Collisions: RA-2 edits `comfy_target.py`, `local_server_engine.py` and `entries.py`, which are portable-lane files.
- Size and records: about 3–4 days. The owner is stale (the R15 orchestrator).
- **BACK BURNER.** RA-0b is the cleanest first card for a later speed lane.

**92 — Generate within a second.**
- Done: nothing.
- Remaining: GS-1 to GS-3 and GS-5. GS-4a and GS-4 need a real ComfyUI with models on an owner-approved machine.
- Gates: Plan 82 RA-0b and RA-2, and owner decision D3. `host_bootstrap.py` and `generation/cli.py` collide directly with Plans 32 and 12.
- Size: about 5–6 days plus a live machine.
- **BACK BURNER → a later 0.2 release**, after Plan 82 and portable generation.

**Chain verdict.** These four make a coherent outcome: "warm commands start 3.5–5.5 s sooner". A cut-down first slice (LS-7 port + US-6 + RA-0b) is about 8–11 days. Every card lands where R17 core and the portable lane are writing now.
- Owner decision: merge 55 LS-7, 81 US-6 and 82 stage 2 into one plan with one current owner, scheduled for R19 or the first 0.2 release. I recommend yes.

## Generation, media, measurement and docs

**37 — Generate-time destination.**
- Promise: the generate request itself says where the result goes: variant, promotion, or timeline position.
- Done: nothing. It is a draft, paused by the owner on 9 Nov; D1 to D9 are open.
- Remaining: G1 to G6.
- Gates: Plan 32 T6 (portable lane), and the same boundaries as Plan 92 (ruling of 30 Nov).
- Size: about 5–6 days.
- **BACK BURNER → R19**, as a consumer once Plan 32 lands.

**80 — Use media in place.**
- Promise: drop a file or folder and each clip lands once, ready to place.
- Done: nothing. Its prerequisites are on main: Agent `ee2d63f6`, and Plan 79's LM-4/8 in App `e84afc57`.
- Remaining:
  - Must: IP-1, IP-4, IP-5, IP-6 (Linux).
  - Phase 2: IP-2, RS1, IP-3.
- Gates and collisions:
  - Plan 79 R and Plan 63 DS-6.
  - `media_add.py` collides with Plan 81 US-6.
  - The clone route's reads of host paths conflict with Plan 123's folder shares inside OpenShell.
- Size: about 5–6 days must; phase 2 is about 4–5 days plus a Mac.
- **BACK BURNER → R19, CUT-DOWN to the must rows.** Drop phase 2 until Plan 123's share design exists.

**79 — Local media of any size.**
- Done: LM-1 (Runtime #141 `59a4bb28`) and LM-2 to LM-8b are in main and in `release/17/main`.
- Remaining: LM-6 (live proof driver on Dev `task/79/LM-6` `2d71dc77`, 3 Dec) and R. It needs an owner-approved installed Linux tuple.
- Size: about 2–3 days.
- **REMOVE from R18's working set.** The R17 Lead ruled on 11 Dec that LM-6 and its review "remain your R17 continuation" ([#2795](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7633935813)); the dependable orchestrator is live. Carry it, with Plan 63 DS-5 and DS-6, only if it misses R17.

**86 — The timeline feels fast.**
- Promise: open, scrub, play and drag each meet a stated time, and the top costs are fixed.
- Done: nothing.
- Remaining:
  - Must: TF-0 to TF-3.
  - Should: TF-4 and TF-5.
  - The fixing half is unsized.
- Gates: Plan 85 MS-2 (queued, unassigned, not in R18), Plan 77 SL-7, and owner decision D1.
- Size: about 6 days for measuring.
- **BACK BURNER → R19 or the first 0.2 release, paired with Plan 85.** Note that R18's ruling to "re-measure using Plan 85's method" also needs Plan 85.

**19 — First-principles documentation.**
- Promise: a navigable path from purpose to skill, workflows, packs and contracts.
- Done: nothing. Scope and estimate are TBD.
- Gates: none hard. Docs would churn while Plans 129, 32 and 17 change the contracts they describe.
- **BACK BURNER (unallocated).** Revisit after Plans 129 and 17. Near-term docs ride with Plan 17's author journey.

## Records to fix (Lead, by PR)

- Remove Plan 79 from R18 (or mark it carry-only). Mark Plan 04 as credit-on-verdict.
- Allocate Plan 63's R18 rows explicitly, alongside Plans 75 and 76.
- Correct the stale owners on Plans 55, 81 and 82.

## Synthesis

No extra lane from these 13 plans belongs in Release 18 now. R17's dependability work (Plans 63, 121 and 38) is merged only on plan branches and is not qualified.
- **Editing chain (75, 76, 04, 18):** consumes exactly that base, and overlaps Plan 102 and Plan 129's operations. Building it now invites rework.
- **Speed chain (55, 81, 82, 92):** the most coherent and best-measured candidate. But it writes the same host, SDK and generation files as R17 core and the portable lane, so it would cost owner attention in merge order, not deliver to users.
- **Plan 79:** already in R17. **Plan 04:** credit-only.

**Smallest R18:** keep the three lanes (portable generation, timeline format, OpenShell). Where the rest goes:
- **R19 or the first 0.2 release:** an editing lane (Plan 63's leftovers, 75, 76, 18 with Plan 102) and one consolidated commands-speed lane (55 LS-7 port, 81 US-6, 82 RA-0b, then 92).
- **Later 0.2:** a measurement lane (Plans 85 and 86).
- **R19:** Plan 37 after Plan 32, and Plan 80's must rows.
- **Unallocated:** Plan 19.

If the owner insists on a fourth R18 lane, use the speed cut-down (LS-7 port + US-6 + RA-0b, about 8–11 days). Start it only after the R17 freeze and the Lead's merge of Plan 32 F3.
