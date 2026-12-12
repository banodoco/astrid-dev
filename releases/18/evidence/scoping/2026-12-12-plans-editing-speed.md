**Date:** 2026-12-12
**Reviewer:** read-only scoping subagent (for `release-18-lead`)
**Sources checked (main / release/17/main):** Dev `cfc4ba19fe`; Agent `3bff5f5358` / `f7efe996f` (release/18/main `fc7f5221`); Runtime `958814ba03` / `6887d5ffa3`; App `ee1c866a92` / `bf30631f04`; VibeComfy `62e8b4aa84` / `e096789c45`; Pinokio `1e4c1e77f0` (not touched by these plans). Plus each plan's records, recorded branches, and boards #2795 and #2696.

# Release 18 scoping: editing, speed, media and docs plans

## Release 17 gates these plans depend on (state today)

- **Plan 121 (commit contract):** nearly done. All rows are merged on `release/17/plan-121` except R1.1, which waits on Plan 38's re-vendor (38-L), and R1.5, which moves to Plan 124's Q5 check. The plan branch is **not in `release/17/main`** (Agent +50 commits, Runtime +26).
- **Plan 63 (dependable saving):** DS-1 to DS-3, US-1 and US-2 are merged on `release/17/plan-63`. Still open: US-PI, US-PH and US-P (undo speed proof, held by the Lead), and R/DS-R (the concurrency verdict that Plan 04 needs). The plan branch is **not in `release/17/main`** (App +26, Agent +11). Plan 63 itself lists "Release 18" leftovers: the rest of CC-5b, CC-5c, CC-3, CC-6, CC-15, CC-16, CC-17, the rest of CC-10, and the CC-5a burst bound. DS-5 and DS-6 also moved here "with Plan 79". **None of these appear in Release 18's Included plans, which is a records gap.**
- **Plan 38 (process identity / host):** in the R17 core lane with 14 open rows. It touches `generic_host.py` and the invocation code that Plan 55 needs.
- **Release 19** contains Plan 102 (one timeline engine). It consumes "accepted 63/75/76/77/89 and Plan 18", plus Plan 129's typed operations.

## Editing chain (75, 76, 04, 18)

**Plan 75 — One acceptor (fast saving)**
- Promise: a one-clip edit on a long timeline is accepted in 300 ms at the median, however long the history.
- Done: nothing on the plan's own rows (FS-0 to FS-6 and CC-1, CC-2, CC-9, CC-11 are all unchecked). Plan 89 landed its cheap parts (Runtime #123, Agent #648, App #400), but the qualifier still measured 13.2/14.2 s for a 300-clip save. Plan 121 US-3 (history-read cost, `48f4a0dd`) is reconciled against CC-2.
- Remaining:
  - Must: FS-0, FS-1, CC-1, CC-2, FS-3a, FS-3b, FS-5, FS-6, CC-11.
  - Should: FS-2, CC-9.
  - Later: FS-4.
- Depends on / blocks:
  - Plan 63's R18 leftovers CC-3, CC-13 and CC-15, which are not allocated anywhere.
  - Plans 63 and 121 landing in `release/17/main`.
  - Collides with Plan 102's commit path (FS-6, "Runtime applies effects", overlaps Plan 102's canonical-commit verification).
- Size: about 24.5 days plus 2 conditional, and it needs re-estimating. The records are stale: they were written against R15, and FS-0's note that "half is in flight" dates from November.
- **Recommendation: BACK BURNER to Release 19, or the first 0.2 speed release.** It is the biggest lever for "editing feels responsive", but it is too large and depends on gates that have not landed.
- **Owner decision:** build FS-3b and FS-6 on today's Python provider, or as part of Plan 102? I recommend sequencing them with Plan 102 and doing only FS-0 and FS-1 (measurement) first.

**Plan 76 — Editing together**
- Promise: a person and an agent edit one timeline at once. Unrelated changes both land, the person keeps their place and sees who changed what, and a real clash parks one change.
- Done: nothing on ET-0 to ET-6. The App still polls every 30 s (`useTimelineQueries.ts:8` on both main and R17). Plan 121 CC-4b (writer identity) supplies part of the groundwork.
- Remaining:
  - Must: ET-0 to ET-6 (ET-4b was promoted to must).
- Depends on:
  - Plan 63's CC-5b leftovers for the editor half.
  - Owner decision D17 for ET-1 and ET-4b.
  - Plan 63/121 landing.
  - Collisions: App history/queue hooks shared with Plan 63, and Agent `commit_session.py`.
- Size: about 12 days. Unassigned; records date from R16.
- **Recommendation: BACK BURNER to R19, alongside Plan 75 and Plan 102.**
- **Owner decision:** D17 (narrow reads by default). I recommend deciding it when Plan 102 is scoped.

**Plan 04 — Concurrent edits**
- Promise: independent writers never silently overwrite or block each other.
- Done: the implementation lives in Plans 63 and 121. Plan 04 has no product work of its own. Its records have no readable Progress table. CE-COMPOSE, CE-REVIEW and CE-PROMOTE are historical.
- Remaining:
  - Must: CE-FINAL (mapped checks plus one sibling-Undo case on Plan 63's final build) and CE-END.
  - Conditional: CE-REPAIR.
- Depends on: Plan 63's DS-R and Plan 124's Q5 check ("concurrent writers, 04 verdict"), both in R17.
- Size: about 1–2 days of verification.
- **Recommendation: BACK BURNER as a credit-only item.** Close it on R17's Plan 63/124 verdict as the 2 Dec ruling says. Take it out of R18's lanes; it needs a slot only if CE-FINAL fails.

**Plan 18 — Timeline editing, Phase A (cut down)**
- Promise: packs ship named timeline commands that any agent can list and run from the CLI, MCP or Python, each one commit and one undo, plus exact frames in one call.
- Done: nothing. There is no `timelines ops` or `timelines send`, no `operation.yaml`, and no `frames.py`. `--frame` still takes a single value on R17 (`domain_timelines.py:1190`). Its proof gates (Plan 121 RS1 and CC-13/14) are merged on the plan branch only.
- Remaining:
  - Must: A0, RS1, A1 to A4, FR-1.
  - Should: A5.
  - Later: Phase B (25–40 days, not scheduled).
- Depends on / collisions:
  - `domain_timelines.py` and the visualize path, which R17 is still changing (#740 one-sheet visualize).
  - Plan 129's "common semantic operations" and Plan 102's "same typed batch". Doing A0 to A3 now risks a second operation contract.
- Size: about 10–11 days must plus 2 should. Unassigned.
- **Recommendation: BACK BURNER to R19 with Plan 102**, so commands are declared once over Plan 129's operations. FR-1 alone (about 1–2 days) could later be a filler card.
- **Owner decision:** confirm that Phase A waits for Plan 129's operation vocabulary. I recommend yes.

## Command speed chain (55, 81, 82, 92)

Measured basis (Plan 112's handoff): a warm `timelines render` takes 17.8 s, and about 5.5 s of it is overhead these plans own:

| Overhead | Time | Owner |
| --- | --- | --- |
| Launcher connection | 1.18 s | Plan 92 GS-1 |
| First pack discovery | about 1.0 s | Plan 82 RA-0b |
| Host claim and client polling | 0.45 s + 1.26 s | Plan 55 LS-7 |
| Unspanned client work plus 36 Runtime calls | 1.2 s + 0.37 s | Plan 81 US-6 |

**Plan 55 — Local speed (LS-7 first half only)**
- Promise: neither the host nor the caller polls, so render, visualize and generation stop paying 0.5–1.7 s of wait.
- Done: the first half exists only on `release/14/plan-55`: Runtime #58 `f3dc970a` (about 2.4k lines) and Agent #384 `6451821e`. **Neither is on any current line.**
- Remaining:
  - Must: re-port LS-7 onto the current line, with render and visualize proof.
  - Should: LS-7.1 and LS-7.2.
  - Later: everything else (LS-9/10/12–20; resident sessions deferred).
- Depends on / collisions: it edits Agent `generic_host.py` and `invocation.py`, and Runtime `service.py` and `store.py`. That collides with Plan 38 (R17 core), Plan 32 F3 (portable SDK and host contract), Plan 121's Runtime store, and Plans 13/83.
- Size: about 4–6 days at route S. The owner is stale (the R14 Lead) and the base is four weeks old.
- **Recommendation: BACK BURNER** until R17 lands and Plan 32's F3 lands.

**Plan 81 — Once per command**
- Promise: each command reads each thing once and says what it waits for.
- Done: US-0 to US-5a, US-7, US-8 and most R1.x rows have landed (for example #487, #500, #505, #527, #551). The content of #514 is on main (its test `tests/sdk/test_timeline_media_once.py` is present; the merge SHA `ac47bea5` is not an ancestor because the branch was rebuilt).
- Remaining:
  - Must: the US-6 remainder (repeated listing, inspection and history reads, and the 1.2 s of unspanned pre-submit work).
  - Open review rows: R1.1, R1.2, R1.9, R1.12, R1.13 and R1.14 are external or attestation leftovers.
- Depends on: Agent `sync.py`, `media_add.py` and `_remote_timeline.py`. These collide with Plan 80 IP-1, Plan 18 and Plan 63's queue.
- Size: about 2–3 days. The owner is stale: "that run ended; Lead to confirm successor".
- **Recommendation: BACK BURNER.** Close Plan 81 with recorded limits and fold US-6 into the consolidated speed lane.

**Plan 82 — Reuse across commands (stage 2)**
- Promise: discovery and prepared templates are reused across commands under the install stamp. Target: about 3 s to queued instead of 5.8 s.
- Done: RA-6 (#620 `4f639cc0`) and RA-1b (#622 `a886351d`) are on main. RA-0a is recorded, but the real-ComfyUI timings are missing. Its prerequisite, Plan 87 RN-4 (PB-7b, `5fb81ae3`), has landed.
- Remaining:
  - Must: RA-0b (about 1.0 s, and it also helps render and visualize).
  - Should: RA-2.
  - Then: R.
- Depends on / collisions: RA-2 touches `comfy_target.py`, `local_server_engine.py` and `entries.py`, which are the same files as the portable-generation lane (Plans 32, 12, 17, 133).
- Size: about 3–4 days. The owner is stale (the R15 orchestrator).
- **Recommendation: BACK BURNER.** In a later speed lane, RA-0b is the cleanest first card. RA-2 waits until portable generation has landed.

**Plan 92 — Generate within a second**
- Promise: `astrid generate` is queued in under 1 s through a resident host and a thin client, which also covers render and visualize.
- Done: nothing.
- Remaining:
  - Must: GS-1 to GS-3, GS-5.
  - Needs a real ComfyUI with models on an owner-approved machine: GS-4a and GS-4.
- Depends on:
  - Plan 82 RA-0b, RA-2 and RA-6.
  - Owner decision D3.
  - `host_bootstrap.py` and `generation/cli.py`, which collide directly with Plan 32/12's engine and host work.
- Size: about 5–6 days plus a live machine.
- **Recommendation: BACK BURNER** to a later 0.2 release, after Plan 82 and portable generation.

**Speed chain overall.** These four plans form a coherent "commands feel fast" outcome. The first slice would be LS-7 port + US-6 + RA-0b: about 8–11 days for roughly 3.5–4 s off a warm render or visualize. But every card lands in host and SDK files that R17 core (Plan 38) and the portable lane (Plan 32 F3) are changing right now. **Owner decision:** merge 55 LS-7, 81 US-6 and 82 stage 2 under one plan with one new owner, and schedule it for R19 or the first 0.2 release. I recommend yes.

## Generation and media

**Plan 37 — Generate-time destination**
- Promise: one `destination` on the generate request makes the result a variant, promotes it, and places it on the timeline, with no follow-up calls.
- Done: nothing. It is a draft, paused by the owner on 9 Nov.
- Remaining:
  - Must: G1 to G6.
  - Owner decisions D1 to D9 and an advisor critique are still open.
- Depends on: Plan 32 T6 (portable lane), and the same boundaries as Plan 92 (ruling of 30 Nov).
- Size: about 5–6 days.
- **Recommendation: BACK BURNER to R19.** It is a natural consumer once Plan 32 lands; the portable outcome already promises "one verified clip in the project".

**Plan 80 — Use media in place**
- Promise: name or drop a file or folder and each clip lands once, checked and placeable. A Mac clone comes later.
- Done: nothing on IP-1 to IP-6. Its prerequisites have landed: Agent `ee2d63f6` (#718/#720) and Plan 79 LM-4/LM-8a/LM-8b in App main (`e84afc57`).
- Remaining:
  - Must: IP-1, IP-4, IP-5, IP-6 (Linux).
  - Phase 2 (cut first): IP-2, RS1, IP-3.
- Depends on:
  - Plan 79 R and Plan 63 DS-6 for folder drops on the timeline.
  - `media_add.py` collides with Plan 81 US-6.
  - The clone route reads host paths, which conflicts with Plan 123's folder-share model inside OpenShell.
- Size: must about 5–6 days; phase 2 about 4–5 days plus a Mac session. Unassigned.
- **Recommendation: BACK BURNER to R19 (CUT-DOWN to the must rows when it runs).** Cut phase 2 until Plan 123's folder shares are designed.

**Plan 79 — Local media of any size**
- Promise: add a clip of any size the Runtime accepts, with the original untouched and interrupted imports recoverable.
- Done: LM-1 (Runtime #141 `59a4bb28`) and LM-2 to LM-8b are all in Agent, Runtime and App main and in `release/17/main`. The App and Agent `release/16/plan-79` branches are ancestors of main; only the Runtime branch merge `8b504c83` is not.
- Remaining:
  - Must: LM-6 (the live proof driver on Dev `task/79/LM-6` `2d71dc77`, 3 Dec) and R.
- Depends on: an owner-approved installed Linux tuple. Plan 63 DS-5 and DS-6 wait for it.
- Size: about 2–3 days.
- **Recommendation: REMOVE from R18's working set.** On 11 Dec the R17 Lead ruled that "LM-6 and its final review remain your R17 continuation" (#2795, comment 7633935813), and the R17 dependable orchestrator is live. Carry it only if it misses R17, along with Plan 63 DS-5 and DS-6.

## Documentation

**Plan 19 — First-principles documentation**
- Promise: a navigable path from Astrid's purpose to its skill, workflows, packs and contracts.
- Done: nothing. Its records have no Progress table and the estimate is TBD.
- Remaining: everything; it waits on a scope agreement.
- Depends on: nothing hard. But the docs would churn while Plans 129, 32 and 17 change the contracts they describe.
- **Recommendation: BACK BURNER (unallocated)**, revisited once Plans 129 and 17 have landed. Plan 17's author journey and Plan 18's A5 already carry the near-term docs.

## Records to fix (Lead, by PR)

- Remove Plan 79 from R18's Included plans, or mark it carry-only. Treat Plan 04 as credit-on-verdict.
- Allocate Plan 63's "Release 18" leftovers explicitly, with Plan 75/76.
- Update the stale owners on Plans 55, 81 and 82.
- The R18 ruling "re-measure using Plan 85's method" needs Plan 85, which is not in R18 and is unassigned. Plan 86 is also gated on Plan 85 MS-2 and Plan 77 SL-7.

**Plan 86 — The timeline feels fast**
- Promise: open, scrub, play and drag each meet a stated time, and the top costs are fixed.
- Done: nothing.
- Remaining:
  - Must: TF-0 to TF-3.
  - Should: TF-4 and TF-5.
  - The fixing half is not yet sized.
- Depends on: Plan 85 MS-2 (queued, unassigned), Plan 77 SL-7, and owner decision D1.
- Size: about 6 days for measuring.
- **Recommendation: BACK BURNER to R19 or the first 0.2 release, paired with Plan 85** as one measurement lane that also records the 0.2 baseline.

## Synthesis

None of these 13 plans should be added to Release 18 now:
- Every editing-chain plan (75, 76, 04, 18) needs Plan 63/121 in `release/17/main`, and neither is there yet. Their designs also overlap Plan 102 (R19) and Plan 129's operations, so building them now risks rework.
- The speed chain (55, 81, 82, 92) is the most coherent and best-measured extra outcome: about 3.5–5.5 s off every warm render, visualize or generate. But it lands in the same host, SDK and generation files as R17 core (Plan 38) and the portable lane (Plans 32 and 12). Adding it would spend owner attention on merge order, not on users.
- Plan 79 already runs in R17. Plan 04 is credit-only.

The smallest coherent R18 keeps its three lanes (portable generation, timeline format, OpenShell). Proposed homes for the rest:
- **R19 or the first 0.2 release:** an editing lane (63's leftovers, 75, 76, 18 with Plan 102) and one consolidated commands-speed lane (55 LS-7 port, 81 US-6, 82 RA-0b, then 92).
- **Later 0.2:** a measurement lane (85 with 86).
- **R19:** Plan 37 after Plan 32; Plan 80's must rows after OpenShell's folder-share design.
- **Unallocated:** Plan 19.

If the owner wants one more R18 lane anyway, the speed cut-down (LS-7 port, US-6, RA-0b) is the best candidate. It should start only after the R17 freeze and the Lead's merge of Plan 32 F3.
