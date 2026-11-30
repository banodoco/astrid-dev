Reviewer: Fable; reviewed commit: de82699782410d315bae86aa7dafb2e1a560c6ea; date: 30 Nov 2026.
# Sense check 1 — Release 17 lane sequencing (Fable, with Codex Luna helpers)

**Verdict: HOLD** — on three one-line record fixes (findings 1–3), not on the direction. The five-lane split and the Early-work ruling are sound; once those lines are fixed, all three new lanes can get their go today.

**Reviewed commit:** astrid-dev `main` `de82699782410d315bae86aa7dafb2e1a560c6ea`. Product branch heads read through the GitHub API on 30 Nov: Agent `release/16/main` `b9e7ea4b`, Runtime `7e0a7eb2`, App `50c65a17`.

**Not verified:** VibeComfy and astrid-pinokio branches (no access from this session). The per-card file scopes for Plans 09, 30 and 10 come from helper reads that were only spot-checked.

Reviewer: a fresh Claude Fable session that wrote none of the proposal, with eight Codex Luna read-only helpers (r16, install, save, host, green, h3, ws90, rules). Requested by the Release 17 Lead, 30 Nov 2026.

## Sequencing proposal

| Lane / plan | Start | Gate, and what runs |
| --- | --- | --- |
| **green — 39 GM-Q** | **Now, first** | Needs only D14 and D15. The App's four quarantine entries expire 8 Dec, the Runtime's nine on 12 Dec. |
| green — 39 GM-0 to GM-5 baselines | Now, on the remaining decisions | Re-base the cards first; hosted full runs wait for the CI hold to lift. |
| green — 91 | Now for the merge-forward and AG-1 locally | Needs the owner to lift the STOP on #1826. Full Agent CI and Lanes runs after Release 16 is published. |
| green — 50 | After a re-asked D1 | Its D1 options still name Release 13. Slips first. |
| **host — 13** map refresh and new pinning tests | Now | Only functions outside Plan 38's write set. One manager, two writers. |
| host — card Plan 83; owner accepts EX-3 | Now | Paper only. EX-3's re-estimate (30–43 days) is already recorded. |
| host — first move (83 EX-4) | When 38-07 and 38-06 merge to Agent `release/16/main`, or at the freeze (3 Dec 08:00Z), whichever is first | The brief says "after Release 16 cut"; this gains one to two days. Lands after `release/17/main` exists. |
| host — 83 EX-5 to EX-7 | After EX-4 lands | One extraction in flight at a time. |
| host — 83 EX-8, RS2, EX-9 | After 38-12 and 38-13 | EX-8 depends on Plan 38. |
| **hardening — 63** DS-2, DS-3, DS-4 | Now, after the owner reads the plan | Three writers on day one, in disjoint files. |
| hardening — 63 DS-1, DS-5, DS-6 | When Plan 79 LM-4 merges to App `release/16/main`, or slips | They share `timelineLocalSaveHandoff.ts` and `dataProvider.ts` with LM-4. |
| hardening — 04 | Card now; run after 63 DS-R | Its CE-FINAL selectors are stale (Plan 63 R0). |
| hardening — 90 | Now, once D1, D2 and D-SYN-3 are accepted | VibeComfy and Agent generation files; no overlap found. |
| hardening — 09 IU-0, IU-1; 30 UR-16a/b, UR-17, LA-rows; 10 PIN-0 | Now | Independent of custody. |
| hardening — 09 IU-5/8/12/20; 10 PIN-3/4; 30 UR-18 final proof | After 38-06 and 38-07 merge, then real machines | As the brief says. |
| hardening — carried 29, 31, 38 rows | Release 17 open, by hand-over | 38-12 also needs Plan 38's D1. 38-14 needs Release 17's frozen tuple. |
| **H3 — 68 CC-4** | Now, in idle Chrome-lease slots | Root of the chain 68 CC-4 → 70 CC-7a → 7b/7c → 7d → 107. |
| H3 — 68 remainder, 70 | From the freeze | Release 16's H3 units are frozen, so the lease is free. |
| H3 — 67 CS-3, CS-8, CS-9, CS-13 | After 68 CC-4 and CC-11, 70 CC-12 | Per each card's Depends. |
| H3 — 107 | After 66 CC-13b and CC-14, 70 CC-7d, 67 CS-13 | Drop "after green and host" (finding 9). |
| **workspaces — 113, 114** | Running | DD-5 rename in a named window after Release 16 is Final (finding 5). |

**Maximum safe parallelism.**
- **Until the freeze:** about 9 Release 17 managers and about 13 writers.
  - hardening: 4 managers (63, 90, 09, 30; Plan 10 read-only), about 6 writers.
  - green: 2 managers, 2 writers.
  - host: 1 manager, 2 writers.
  - H3: 1 writer on Release 17 work.
  - workspaces: 2 managers.
- **Hosted CI before publication:** no Release 17 full `ci.yml` runs. Focused dispatches only when fewer than two Agent runs are active. The three new lanes are hosted, so authors prove locally in their containers and never touch the Chrome lease.
- **Freeze to publication:** authoring and local proof only (finding 4).
- **After publication:** the lane procedure's four writers per repository per lane. The binding limit becomes two full Agent runs, so about two Agent plan landings in flight at once, one merge at a time.

**Cutting `release/17/main`.** Early branches merge `release/16/main` after every Release 16 landing and at the freeze, not once at the end. Then `release/17/main`, cut at the published commit, merges as a no-op, and only focused proof repeats.

**First landings, in order:**
1. 39 GM-Q.
2. 91 AG-1 and 39's baselines.
3. 63's slice.
4. Host extractions, one at a time.
5. Everything else as ready.

## Findings

**1. The early-work base does not exist in two repositories. Blocking: yes.**
- **What:** `releases/17.md` Early work and each brief's "base `release/16/main`". astrid-dev and astrid-pinokio have no `release/16/main` (`releases/16.md:110,112` say "not yet cut"; the API confirms astrid-dev has only `release/16/plan-31`). Plans 39, 91, 50 and 13 have astrid-dev rows; Plan 10 has a pinokio row.
- **Impact:** an orchestrator told to "verify bases" stops on day one.
- **Fix:** add to the ruling: "where a repository has no `release/16/main`, cut from `main`; astrid-dev record changes go to `main` by ordinary PR."

**2. Plan 39's start cell is stale and gates the one dated hazard. Blocking: yes.**
- **What:** `releases/17/briefs/green.md:21` says "Runtime quarantine expires 1 Dec". On Runtime `release/16/main` all nine entries read `expires="2026-12-12"` (38-Q landed).
- **The live date is the App's:** `config/testing/direct-journey-expected-failures.json` on App `release/16/main` has `"expiry": "2026-12-08"`. Plan 39 D14 says that after expiry `npm run test:app` stops at its guard and reports no Vitest results.
- **Impact:** from 9 Dec every App branch in every lane (63, 04, 09, 30, 10) loses App proof. Release 16 does too if its publication slips past 8 Dec.
- **Also stale:** Plan 39's `tasks.md:5` still bases on `release/15/main` and `release/16/plan-39`, and its plan says "nothing starts" until D12–D32 are confirmed.
- **Fix:** the start cell reads "GM-Q now on D14 and D15 alone; App entries by 8 Dec, Runtime by 12 Dec; the rest after the other decisions; re-base the cards to Release 17". If `release/17/main` does not exist by 7 Dec, GM-Q lands in `release/16/main` as maintenance, as 38-Q did.

**3. The Lanes table contradicts the brief on save order. Blocking: yes (trivial).**
- **What:** `releases/17.md` Lanes row says "09, 10, 30, 90, 04 then 63". `hardening.md` says 63 precedes 04, and Plan 63's R0 row shows 04's selectors are stale.
- **Fix:** "90, 63 then 04, 09, 30, 10".

**4. The freeze CI hold is missing from the ruling. Blocking: no.**
- **What:** `release.md:155`: "From the freeze until the release is announced, runs that do not serve this release wait." The Early-work ruling mentions only the two-run cap.
- **Impact:** Release 17 lanes dispatch hosted runs on 3–4 Dec and get cancelled, or delay Release 16's qualification.
- **Fix:** add "no Release 17 hosted runs from 3 Dec 08:00Z until `R16 published`; prove locally and queue."

**5. The Plan 114 rename has no window that can occur. Blocking: no.**
- **What:** Plan 114 D2 (`inputs.md:63`, `workspaces.md:99`) lands DD-5 "at a moment with no lane run in flight". With five lanes and Release 16 running, that moment never comes. Every lane is carding in `plans/<NN>/tasks.md` this week.
- **Also:** DD-2c rewrites `release_status.py` and `release_branches.py`, which Release 16's freeze and Plan 31's R16-31-6 use.
- **Impact:** the rename stalls, or it breaks open record PRs and Release 16's publication tooling.
- **Fix:** rule that DD-2c and DD-5 do not land between 2 Dec and Release 16 Final. DD-5 takes a named one-hour window after Final: lanes merge or park astrid-dev PRs touching `plans/`, then pull.

**6. Branches named `release/16/plan-NN` cannot land in `release/17/main`. Blocking: no.**
- **What:** Agent `ci.yml:640` (`landing reference`) requires the head to match `^release/17/`. Plans 68, 70 and 91, and any Plan 67 extras that miss the 2 Dec cut-off, live on `release/16/plan-*`. `h3.md:66` says they "land into `release/17/main`".
- **Fix:** add to the ruling: "at open, cut `release/17/plan-<PP>` at the head of each continued `release/16/plan-<PP>`."

**7. Plan 13 has no Release 17 cards, and its never-slips line is already met. Blocking: no, but fix before the host launch.**
- **What:** Plan 13's 16 rows are all ticked (`plan.md:71`). The "first measured extraction" (EX-2) and EX-3 landed in Release 15. The Cut line still says "Never slips: Plan 13's first measured extraction".
- **Impact:** the host lane has nothing dispatchable, and "13 then 83" waits on a landing that already happened.
- **Fix:** Plan 13's Release 17 rows are the map refresh and wider pinning tests. Its measured move is Plan 83 EX-4. The owner accepts EX-3 now so Plan 83 is carded in parallel. The Cut line reads "the next measured extraction (EX-4)".

**8. `generic_host.py` and `custody_broker.py` are written from three lanes. Blocking: no.**
- **Writers:**
  - Release 16: 38-06 (birth readers), 38-07 (`_selected_birth_matches`, peer, signal, identity and lifetime paths), 38-06-R2.1 to R2.5.
  - green: Plan 91 AG-B11 (`generic_host.py:12151`, `_child_bridge.py`).
  - hardening: 38-13.
  - host: EX-4 to EX-9.
- **Guard:** Plan 13's growth guard forbids the file gaining lines.
- **Impact:** pinning tests written now would pin behaviour that 38-07 deliberately changes. Later, additions from other lanes trip the guard or conflict with a move.
- **Fix:** one ruling: host-orchestrator sequences both files for Release 17. Other lanes post their function list on the host board and land in the slot given. Until 38-07 merges, new pinning tests exclude Plan 38's functions.
- **Correction:** the host brief's "Plan 66 custody repair touches the host" is unsupported. No Plan 66 card writes the host. #2324 is labelled plan:38 and plan:66 and has no Release 17 owner; name one.

**9. Plan 107's "after the green and host work" clause is unnecessary. Blocking: no.**
- **What:** `releases/17.md` Rulings, Plan 107.
- **Why:** 107 writes `astrid/packs/h3_av`, not the host. Its real gates are 66 CC-13b and CC-14, 70 CC-7d and 67 CS-13. It sits at the end of the longest chain in the release, and it moves out first.
- **Fix:** delete the clause; the CI cap already rations runs. Start 68 CC-4 now.

**10. The save-path collision is named only inside Plan 63. Blocking: no.**
- **What:** three cards write `timelineLocalSaveHandoff.ts`: Plan 79 LM-4 (lines 705–720, open in Release 16), Plan 63 DS-1 and DS-5, and Plan 39 AP-17 (lines 738–739, green lane). DS-6 and LM-4 also share `dataProvider.ts`. Plan 35 has nothing open there.
- **Fix:** add to the hardening brief: "DS-1, DS-5 and DS-6 after LM-4 merges or slips". Settle Plan 39's D30 now: AP-17 goes to Plan 63's manager, and check first whether LM-4 already fixes #252.

**11. The briefs' unit cap is tighter than the rules they cite. Blocking: no.**
- **What:** "at most two units in flight per plan" in every brief. Plan 63 says DS-1 to DS-4 start together on day one. The lane procedure allows four writers per repository.
- **Fix:** "first unit alone, then the parallelism pass's limit".

**12. Hardening start cells omit decisions and carding. Blocking: no.**
- Plan 90: D1, D2 and D-SYN-3 are pending, and its `tasks.md:3` reconciliation is a draft.
- Plan 63: D10 is open.
- Plan 09: IU-7 needs the Windows R0 choice.
- Plans 09, 30 and 10 carry "Proposed Release 16 scope reconciliation" drafts. Release status reads 09, 10 and 04 as having no Progress table.
- Plan 38's D1 gates 38-12.
- **Fix:** one decision sheet with recommendations, answered once. The first unit in each plan is "accept the reconciliation and re-base the cards".

**13. Plan 91's "coordinated move" is undefined. Blocking: no.**
- **What:** no plan file defines it. The STOP on #1826 stands (`releases/16.md` Rulings).
- **Fix:** define it as: the owner lifts the STOP, merge `release/16/main` into `release/16/plan-91`, the re-cut of finding 6, and no full CI before publication.

**14. Real machines have no queue. Blocking: no.**
- **Release 16 needs:** a Windows machine with Desktop and a tester (93 CD-5, CD-0L), and a real Linux stack (79 LM-6).
- **Release 17 needs:** 38-02 (macOS), 38-03 (Windows), 38-08U (systemd), 38-10, 09 IU-2/3/4/9/15, Plan 10's six witnesses, and Plan 29's rows.
- **Fix:** hardening-orchestrator keeps one booking table and batches one session per operating system, after 38-07 lands and each row's script is ready.

**15. Small record errors. Blocking: no.**
- `green.md:63` and `host.md:63` say "dependable" where they mean hardening.
- Plan 67's Moved-in rows show `—` for Continue from.
- The Release 17 status snapshot still lists Plans 55, 81, 82 and 92.

## The lane split itself

- **Necessity:** five lanes are justified. The three new ones are hosted, so they cost no Chrome lease and little CI before publication.
- **Ownership:** the gaps are the host files (finding 8), AP-17 (finding 10) and #2324.
- **Simplicity:** drop finding 9's clause. Treat Plan 13's remainder plus EX-4 as one queue.
- **Experience and cost:** hardening is the heavy lane: nine plans after the hand-over, all the real machines, and most of the owner's decisions. Keep it to at most four active managers and run 90 as filler. The owner will follow about nine conversations through the freeze, so stagger the launches a few hours apart: green, then host, then hardening.
- **Correctness:** findings 1, 2, 4 and 6 are the failure cases the ruling misses.
- **Sequencing:** the dependencies in the briefs are real. The better order is in the table: GM-Q first, the host's first move at 38-07 or the freeze instead of the cut, and 68 CC-4 now.
