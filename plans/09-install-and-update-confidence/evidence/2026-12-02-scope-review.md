# Plan 09 for Release 17: scope review

Advisor: a fresh Claude Opus session with Codex Luna helpers, read-only, requested by the Release 17 Lead on 2 Dec 2026. Code read at Agent `7561b36422`, Runtime `1c90c743` and App `c53ebecb6`, all on `origin/release/16/main`.

## Summary

1. **The promise:** with the normal install on Linux, Windows or a Mac, a creator can install, update, get back to the old version automatically when an update fails, and uninstall, without losing work. Every other setup is a named limit.
2. **Most of the update machinery is already built:** one shared update transaction, the Update now button (Plan 29) and the Hivemind hotfix (IU-14). Missing: proof on Mac and Windows, a free-disk check before an update, and Windows locked-file handling.
3. **Size:** the must work is about 12–16 engineer-days. The ownership refactor (IU-16 to IU-19), the typed contract (IU-8) and the extra platform variants (IU-9) move to Release 18.
4. **First cards:** records and the support matrix, the rollback test on Mac and Windows, a disk check, and a Windows locked-file test.
5. **Gates:** no hosted runs until Release 16 is announced; Plan 38's Mac and Windows backends (38-02 and 38-03) before the final proof; Agent #697 edits the same installer files; the real machines are the owner's.

## 1. The promise, and what creators hit today

On three routes (Linux standard install, Windows 11, Apple Silicon Mac): install, and update from the current release while work is running; if the update fails, it rolls back automatically, keeps projects, media, packs and sign-in, and gives a plain reason; uninstall keeps data, and a reinstall reopens the project.

Today:
- Windows and macOS ship unqualified in Release 16; their proof was deferred to Release 17 (`releases/16.md`, Support scope).
- The forced-rollback test runs only on Linux (the `update_rollback` job in `journey.yml`, on `ubuntu-24.04`); its fault injector is a Linux-only prototype (`scripts/journey_update_fault.py`).
- Running out of disk: a fresh install ran out of space partway through and reported "Remotion npm ci failed" (#1729). The only free-space check covers the backup (`backend.py:1330`). Old version folders are never pruned (`installation.py:241-254`).
- Windows: the Release 13→14 update failed (#1230, still open); a fresh install shows nothing for 219 seconds (#2287); long paths and an unclear folder-permission refusal (#672, #675).
- Mac: a real-Mac update never passed (astrid-agent #167), and having two installs breaks update and uninstall (#825).

## 2. Already done, superseded or moot

- **IU-1 is done.** Every route goes through one function, `_run_update_transaction` (`core.py:565`): install line `core.py:880`; local update `local_update.py:544`; Pinokio `app_update.py:607`; update job `update_job.py:2366`. `custody.py` stays because Pinokio uses it. Only a short trace card is left.
- **IU-5 is superseded.** Plan 29 took it over; Plans 30 and 10 cover Pinokio and fully local.
- **IU-14 has landed.** Donor `4d9c8e447` is an ancestor of Release 16 main (`source_setup.py:363-374`). Close it once its assertions are checked.
- **IU-20 has mostly landed** through Plan 29's UR-15a, b, f and k (`7b1ce9367`, `a24c26f8b`). Left: the App's "updating" state and the Mac and Windows wording.
- **IU-3's Release 1 starting point is moot.** The required floor is 15, and the existing journey rows cover Releases 9, 11 and 13.
- **IU-END is obsolete as written.** It hands off to the Release 17 candidate under Plan 31 instead of promoting to `pre-main`.

## 3. What is left

- **A. Prove the three routes (must).** IU-0: the support matrix. IU-2 and IU-3: on macOS and Windows, update from the current release (15 or 16) while busy, then force a rollback, then update again; this extends the Release 16 Qualifier's Linux test (#2321). IU-6: uninstall, then reinstall.
- **B. Close the real gaps (must).** A free-space check on each disk before any download (#1729). IU-4: Windows locked files and the order services are stopped in. IU-7: record the owner's decision.
- **C. Lived-in state (must, cut down).** IU-15 covers only Releases 15 and 16 with a project, a pack, sign-in and media, on all three routes; and a Release 10 Hivemind setup, on Linux.
- **D. Should.** IU-13: the lock handoff for an update that changes the workspace schema, on the direct route. Rollback and second-Runtime fixes carried over from Plan 29: UR-15g (a stale process ID wrongly counted as live, `installation.py:107`); UR-15h (rollback after a retired leftover from Release 0); UR-15d and UR-15i (the one-Runtime check on every route; needs Plan 38). Row A: block silent downgrades (today `update_required` allows any explicit update, even to an older release, `core.py:240-251`). Pruning old versions, IU-10, IU-21, and the rest of IU-20.
- **Later (Release 18):** IU-8, IU-9, IU-12 (folded into Plan 38's 38-03), IU-16 to IU-19, the legacy-conversion draft, #818, #825 and #2580.

## 4. The first cards

1. **09-R0, records (now, no collisions):** freeze the Release 16 versions at the freeze; build the matrix from the existing journey rows; close IU-1, IU-5 and IU-14; rewrite the cards to this cut; record IU-7.
2. **09-A, the rollback test on Mac and Windows:** run the `update_rollback` job on `macos-15` and `windows-2022`; for the forced failure, use a stand-in release that fails its health check after the switch, built with the existing UR-12 tooling (works on any OS, unlike the Linux-only injector); add a busy task during the update, and an uninstall-and-reinstall step. Files: `journey.yml`, `journey_hosted_update.py`, `journey_update_forced.py`, `journey_update_receipts.py`, `journey_matrix.py`. Collision: the Release 16 Qualifier owns these files until the freeze on 3 Dec at 08:00Z.
3. **09-B, the disk check:** `core.py` (the staging step), `backend.py`, `installation.py:190`, `outcome.py`. Collision: Agent #697 (Plan 38's 38-08U, carried into Release 17) edits `core.py`, `backend.py`, `cli.py`, `outcome.py` and `service.py`. Reserve one writer per function.
4. **09-C, Windows locked file:** `scripts/windows_update_journey.py`. Write it now; run it again after 38-03 (Runtime #132) lands.

## 5. Dependencies and order

- Records and the 09-B code now; 09-A and 09-C after the freeze; hosted runs after Release 16 is announced.
- Plan 38: 38-06 and 38-07 gate UR-15d and UR-15i; 38-02 (Runtime #131) and 38-03 gate the final Mac and Windows proof (run the tests earlier as a diagnostic).
- Plan 10: marking IU-1 done unblocks its PIN-1.
- Plan 30 owns old systemd, Pinokio, fully local and default packs (#1525).
- Plan 79: add its streamed media to the lived-in setup.
- The green lane's test pruning waits for IU-7, IU-13 and IU-15, so do IU-7 early.
- Schema: Releases 15 and 16 both use workspace schema 33 (`runtime_protocol/store.py:50`); the Runtime still refuses the installer's lock (`operator_upgrade.py:209-223`), so the IU-13 problem stays hidden until a release changes the schema.

## 6. The proof that ends it

Hosted, on the frozen candidate, on all three OSes, one script with a receipt per stage: install the current release; build a lived-in project; update while busy; force a failure, roll back, check the project; update again; uninstall, keeping data; reinstall and reopen. Plus the Windows locked-file run, the Linux Release 10 Hivemind run, and a check that the disk test refuses before any download. Owner's machines: one attended run each on Windows 11 (non-admin, Defender on) and an Apple Silicon Mac, using the same script, capturing service-manager output for IU-10. Close-out: every matrix cell passes or is a named limit, then one independent review round.

## 7. Size and decisions

Must 12–16 engineer-days (about 3 calendar weeks); should about 10 days; Later to Release 18.

Owner decisions (decided 2 Dec 2026 as recommended):
1. The three-route cut: Linux standard install, Windows 11 direct install, Apple Silicon direct install; everything else a named limit. (Linux with systemd below 254 is Plan 30's, which keeps it.)
2. IU-7 (Windows Release 0 upgrade): a permanent, safe refusal.
3. Releases 15 and 16 update safely on all routes, plus the existing Release 13 rows and Release 10 Hivemind on Linux; older versions a named limit.
4. No workspace schema change merges into `release/17/main` until IU-13 passes; if none is planned, IU-13 stays a should.
5. Machines: one Windows and one Mac session after 38-02, 38-03 and the candidate freeze, plus one early diagnostic session, batched with Plans 10, 30 and 80.
6. Default packs (#1525): Plan 30 decides; recommended: never reinstall a default the user removed.
