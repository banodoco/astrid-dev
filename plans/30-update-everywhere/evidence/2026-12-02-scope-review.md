# Plan 30 for Release 17: scope review

Advisor: a fresh Claude Opus session, read-only, requested by the Release 17 Lead on 2 Dec 2026. Code read at Agent `7561b364`, App `c53ebecb` on `origin/release/16/main`. The Pinokio repository was not checked out, so `update.js` is unread.

## Summary

1. **The promise:** on every supported setup, Update now either works through the button the creator sees, or Astrid says truthfully why not and what to do. It never says "update" when the creator is already ahead, and never says "up to date" when half of Astrid is old.
2. Plan 29 already built most of the machinery. What remains is three fixes and one proof, not 14 rows.
3. **Must:** old-systemd Update now; truthful direction on the refused and Settings cards (#1848); a fully-local "up to date" that checks both halves; and Pinokio and fully-local proof through the real actions.
4. **Move or demote:** UR-16a (helper schema) leaves Release 17's must list. UR-16b and LA-4 are should. LA-1, 5, 6 and 7 are should or Release 18. Only LA-5 waits on Plan 38.
5. **Size:** the must work is about 8–11 engineer-days plus 2 review rounds. The first three cards don't wait on Plan 38.

## 1. What goes wrong today

- **Ubuntu 22.04 and Debian 12 users can't use Update now.** They get "in-app updates need user systemd 254 or newer" and a terminal command (`update_job.py:63`, `outcome.py:99`). Causes: `--expand-environment=no` (`update_job_platform.py:285`, needs systemd 254) and `systemctl show --timestamp=unix` (`:443`, needs 251).
- **Wrong direction advice (#1848, open).** A healthy Release 15 Runtime was told by the public Release 14 editor that it "needs a newer Astrid". App `ConnectionSection.tsx:24-37` treats any schema digest it doesn't accept as "Runtime older"; `AstridUpdatesSection.tsx:77-79` turns that into the update card; `copy.ts:362-364` says "probably out of date. Update it" without knowing which side is newer.
- **Fully local can falsely report "Astrid is up to date."** `local-update-runner.mjs:130` returns that once the App checkout contains the target, before it looks at the backend half; `localUpdateStatus.ts:52` calls an install "behind" from App Git history alone.
- **Pinokio's own Update action is unproven.** The test row re-runs the installer instead of pressing Pinokio's Update (`scripts/pinokio_row_driver.py:396-397`).
- Minor: the first Update now click after a dead worker only records it (Plan 29 UR-R2.3, deferred to Plan 30 by owner decision 16).
- There is no install telemetry, so how many creators are on old systemd is unknown.

## 2. Already done (in `release/16/main`)

- Plan 29: installation resolver (Agent `2b4038ad1`); run receipt (`7b1ce9367`); fully-local settle (Agent `9b5fd51e9`, App `cf7cf9ed`); fully-local in-page updater (App #210); dead-worker status passthrough (Runtime `c8234fb`); `npm run update` copy.
- Release 16: update harness with rollback and fault injection (Agent `4d9d06e99`); version labels (R16-31-3/4: App `53d7e8db0`, `ac1bad3cf`); pending uploads guarded on reload (LM-5: App `6ac4b9a62`).
- Effect on rows: UR-18b mostly done (`local-update-launcher.test.mjs:651/677`; needs a recorded run on the final candidate); LA-1 partly done; LA-6 partly done; LA-4 folds into UR-16b/17; App #255 no longer Plan 30's; the 13 rows from closed PR #178 (UR-19..31) absorbed, UR-31's broad CI later.
- Fold in: Plan 29's carried Release 17 rows "Settings" (#1848) and "Fully" (App-history "behind") are the same work as UR-17 and LA-2/3; make them Plan 30 rows so one writer owns them.

## 3. What is left

| Workstream | Contents | Mark |
| --- | --- | --- |
| A. Old Linux | UR-15 plus UR-R2.5: Linux uses the owner-only worker file Windows already uses; read the run's finish time with an option systemd 249 supports; escape `$` and `%` in paths; an update started before the change must still finish | must |
| B. Truthful direction | UR-17 plus the "Settings" row: refused, Settings and pill cards say "update" only when the installed release is behind; "ahead" never offers a downgrade; "unknown" offers diagnosis; the minimal part of UR-16b (unknown fields refuse safely; the schema digest doesn't change) | must |
| C. Fully-local truth | LA-3 plus the "Fully" row: "up to date" only when both halves are current; "behind" judged by release number, not Git history | must |
| D. Proof through the real actions | UR-18a: Pinokio's own Update, as assertions inside Plan 10's Linux witness; UR-18b: re-run the existing fixture | must for Linux; other OSes slip first |
| E. Contracts and cleanup | full UR-16b, the LA-4 test, UR-R2.3, LA-1 | should |
| | UR-16a (helper schema) | Release 18 (Plan 09's IU-8 is Release 18) |
| | LA-5 (needs Plan 38), LA-6, LA-7, UR-R2.2 | Release 18 unless cheap |

## 4. First cards

1. **R17-0 records rewrite:** fold in the Settings and Fully rows, record the #178 and LA-4 decisions, move UR-16a.
2. **Old-systemd probe, no product code:** on disposable systemd 249 and 252 hosts, capture what `systemd-run` and `systemctl show` print, how `$` and `%` are expanded, and a legacy-record fixture; these become fixtures for `tests/test_update_job_platform.py`. Book the same disposable host as 38-08U.
3. **Card B:** `CopyRefusedInstructions.tsx`, `copy.ts`, `RuntimeConnectionPanel.tsx`, `RuntimeConnectionPill.tsx`, `ConnectionSection.tsx`, `AstridUpdatesSection.tsx`. Collides with Plan 31's RL-2a/RL-3 (carried to Release 17), which edit the same App update files: Plan 30 writes first.
4. **Card C:** `scripts/local-update-checkout.mjs:144`, `local-update-runner.mjs:130`, `config/vite/localUpdateStatus.ts:52`, plus the launcher tests. Collides with Plan 31 RL-2a on `localUpdateStatus.ts`.

The UR-15 code change comes after card 2. It overlaps Plan 38's 38-08U draft (Agent #697, base `release/16/plan-38`), which touches `outcome.py`, `local_update.py` and the systemd path through update and rollback.

## 5. Dependencies and order

- Release 16 freeze (3 Dec 08:00Z): branch from the frozen `release/16/main`; hosted CI waits until Release 16 is announced.
- Plan 38 38-06/07 gate only LA-5 (and Plan 10's former PIN-3); cards A, B and C don't need them.
- 38-08U: settle it before UR-15's final Linux proof.
- Plan 31: one writer for the shared App update files; Plan 30's card B/C decision logic lands first; RL-3 builds on it.
- Plan 10's Linux witness gates UR-18a's final proof.
- Plan 09 keeps "Linux without a user systemd manager" (IU-9), a different case from old systemd.
- Order: card 1 → cards 2, B and C in parallel → UR-15 code → hosted proof after Release 16 is announced → D with Plan 10 → review.

## 6. The proof that closes it

Hosted CI after Release 16 is announced: one Ubuntu 22.04 row that clicks Update now (reusing `direct-linux-fresh`, whose workflow already starts the user systemd manager, `journey.yml:710-733`; the `ubuntu-22.04` runner, else a disposable VM); the existing 24.04 row as control; focused Agent tests on the captured 249/252 output, a pre-change update and odd path characters; an App matrix of behind / equal / ahead / unknown across installer, Pinokio, local and source installs; a launcher test for a Runtime-older / App-current install. Disposable VM: Debian 12 worker launch and finish, a focused check. Owner's machines: Pinokio's own Update on Linux (in Plan 10's witness); Mac and Windows slip first. Review: UR-R, at most 2 rounds.

## 7. Size and decisions

A 3–4 days, B 2, C 2–3, D 1–2: must about 8–11 engineer-days plus review; with should, 13–16. Cut to Release 18: UR-16a, LA-5, LA-6, LA-7, UR-R2.2, UR-31, and Pinokio's non-Linux witnesses.

Owner decisions (decided 2 Dec 2026 as recommended):
1. One Ubuntu 22.04 hosted row after the probe: yes.
2. Debian 12 as a focused VM check, not a row: yes.
3. UR-16a leaves Release 17 (Plan 09's IU-8 is Release 18): yes.
4. Plan 30 writes the App update decision before Plan 31 RL-3: yes.
5. Cards A, B and C are not custody-gated: the brief says so.
6. Old-systemd (below 254) support stays in scope (Lead, 2 Dec 2026, under the owner's direction).
