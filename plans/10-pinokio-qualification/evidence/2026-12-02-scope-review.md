# Plan 10 for Release 17: scope review

Advisor: a fresh Claude Opus session, read-only, requested by the Release 17 Lead on 2 Dec 2026. Sources: `pinokio-qualification` docs in astrid-pinokio (read by git clone; issue #11's body was not readable), current upstream pinokiod, product code at `origin/release/16/main`, and the dev records.

## Summary

1. The plan's central requirement can't be delivered by Astrid. Pinokio's own engine won't let an app refuse its Stop or Quit, and that is still true in Pinokio's latest release (8.4.1, 23 Nov). As written, Plan 10 is set up to end in "needs".
2. Change the promise to what Astrid controls: Astrid's own Stop button refuses while work is running; if Pinokio kills Astrid anyway, no work is lost and the next Start recovers; a fully-local Update never leaves a mismatched editor and Runtime; the real Pinokio app works on each OS.
3. Much already exists from Plan 07, Runtime and launcher work before Release 16, and Plan 29. Drop the separate "direct custody" provider (PIN-3).
4. The must work is about 7–10 engineering days, plus about 3 hours on the owner's machines. It hardly depends on Plan 38 once PIN-3 is dropped.
5. Five owner decisions (D1–D5).

## 1. The promise, and what creators hit today

"In Pinokio, on Windows, macOS and Linux, hosted or fully local, you can install, start, stop, update and uninstall Astrid without losing work: Astrid's Stop and Update refuse while it is busy, and tell you why; if Pinokio is quit or force-stopped anyway, your work is intact and the next Start recovers cleanly; a failed or interrupted Update leaves you on a working version; Uninstall keeps your data unless you type DELETE."

Today:
- **Pinokio kills Astrid even when Astrid refuses to stop.** Its engine runs Astrid's stop step, ignores a refusal and kills the processes; Quit skips that step (`docs/INTERFACE.md:130-134`, `docs/VALIDATION.md:55`). Current upstream pinokiod `ad3435c` (8.4.1) still runs the stop step, then kills unconditionally (`kernel/api/index.js:640-662`, error swallowed around line 2168).
- **Fully-local Update can leave a mismatched pair.** In the launcher, `pinokio/lib.js:478-493` at main `1e4c1e77` installs the new editor first; if the installer step then fails or is killed, the creator has a new editor with the old Runtime. There is no rollback to the old pair.
- **Never checked natively:** the real Pinokio app on Linux or Windows (only Mac by hand, 5 Nov); fully local on real machines (App `docs/fully-local-update.md:67-69` "written, not run"; Agent `scripts/journey_matrix.py:121-129` deferred); the busy-Stop test isn't exercised on every run.
- **Open reports:** astrid-pinokio#11 "Install fails" (open since 5 Nov); misleading messages on Pinokio-managed installs (astrid-dev#799, #815); flaky Pinokio tests (#621, #1920).

## 2. Already done

- Plan 07 (done 7 Nov): hosted backend rows pass on all three OSes (run 42421306190; Agent `709492fa`, App `915bfa84`, Runtime `f4c7a462`, launcher `d15c58b5`).
- Launcher: "never force-stop" (`907a19b`); consent fix (`1e4c1e77`); Update stages its candidate before replacing anything; Uninstall keeps data and the delete option needs DELETE typed.
- Runtime refuses to stop while busy (`98fa95d7`, `cef28619`, `f27ff701`; `bootstrap.py:108`), and Astrid's Stop menu item honours that.
- Plan 29 (Release 16): UR-5 (App #203), UR-6 (App #206), UR-9 (fully-local Update now), UR-11 (Pinokio reported as "managed elsewhere").
- Agent installer already has a Pinokio custody piece and update adapter (`custody.py`, `app_update.py:186-200`, `local_update.py:429-439,576-598`).

Effect on rows: PIN-0 small (records only); PIN-1 mostly done (paired recovery left); PIN-2 (engine veto) moot as a deliverable, recorded as an upstream limit; PIN-3 superseded, dropped; PIN-PROMOTE superseded by Plan 31's single publication; pre-main obsolete; old-launcher compatibility and Windows pre-fix install records moot.

## 3. What is left

- **A. Paired recovery for fully-local Update (must).** A durable record before the editor is swapped; roll back if the installer step fails or is killed; recover on the next Start or Update.
- **B. Safe when killed while busy (must).** A deterministic long-running busy task; a Linux run through the real engine (busy, Stop and Quit, restart; data root intact, no stray processes, port free, lock released); plain words for what Quit does while Astrid is busy.
- **C. Qualification rows.** Must: Linux hosted, Linux fully local, and the Mac/Windows hosted rows on the Release 17 tuple. Should, slips first: Mac/Windows fully-local CI rows. Should: run every step even after a failure with full logs; a script that builds the test candidate; a shared helper for Windows private records; a per-OS "other Runtime unchanged" check.
- **D. Later (Release 18):** an upstream veto proposal to Pinokio; a hosted row that drives the Pinokio GUI; the custody provider.

## 4. First cards

1. **PIN-0′ records (now):** rewrite the plan around this promise and cut PIN-3; record the served launcher (`1e4c1e77`), the pinned engine (pinokiod `add4a674`, 8.1.1) against current upstream (`ad3435c`, 8.4.1, no veto) and the owner's installed Pinokio version.
2. **PR-1 paired recovery:** astrid-pinokio `pinokio/lib.js` (`updateLocal`), `pinokio/update-stage.mjs`, `tests/launcher.test.mjs`. No Release 16 collision. Stay on the launcher side: Plan 09 owns `local_update.py`.
3. **KS-1 kill-while-busy witness:** astrid-pinokio `.github/venue/linux.sh` and `r21-real-engine.sh`; Agent `scripts/pinokio_row_driver.py` (Plan 10 is its only writer; Plan 30 UR-18a reuses it). Leave `scripts/pinokio_platform_adapter.py` alone until 38-06 lands.
4. **RB-1 row robustness:** `journey.yml`, `check_journey_evidence.py`. Collides with Release 16's update-journey changes of 30 Nov (`e75fd2730a`, `9797bdc7b5`): start after the freeze and the announcement.

## 5. Dependencies and order

- Plan 38 gates only the Mac/Windows stray-process checks (38-02/03, Release 17 carried rows) and edits to the adapter script; Linux can use the Runtime provider already landed (38-01 `191964bd`, 38-04 `7cf6f4aa`).
- Plan 09: one update transaction; PR-1's design is agreed with Plan 09's owner.
- Plan 30: UR-18a needs KS-1's driver.
- Plan 63: a kill-during-save witness waits for DS-4; the must witness uses render or generation as the busy task.
- Plan 31: carries the launcher's exact SHA in the release record.
- Order: PIN-0′ now → PR-1 and KS-1 written in parallel, proved locally → after the announcement: RB-1, Linux rows, then Mac/Windows rows → one owner machine session per OS, batched with Plans 09 and 30 → PIN-END.

## 6. Proof that closes it

Hosted CI: Linux hosted and fully-local rows green, plus Mac/Windows hosted rows, on the exact tuple, with the busy refusal actually happening on every run. Linux real-engine run (hosted Ubuntu or RunPod CPU, pinned to the recorded Pinokio version): kill-while-busy recovery and an interrupted fully-local Update ending on a coherent pair. Owner's machines, about an hour each: on Windows and Linux, Install, Start, Stop while busy (refusal shown), Quit while busy then reopen (work intact), Update, Uninstall (data kept); on Mac, one fully-local Update. Written limits: the engine-level veto, the Pinokio versions tested, and the fully-local OSes not run.

## 7. Size and decisions

Must 7–10 engineering days, about two calendar weeks; should adds 3–5. Mac/Windows fully-local CI rows move to Release 18 if they slip.

Owner decisions (decided 2 Dec 2026 as recommended):
- D1. Reframe the promise to safe-when-killed plus Astrid's own Stop refusal; record the engine veto as a limit. An upstream proposal is later and the owner's contact.
- D2. Drop PIN-3; build no custody here.
- D3. Full Linux coverage; Mac and Windows get hosted rows plus the owner's hand checks; Mac/Windows fully local is "should".
- D4. Launcher publication: astrid-pinokio `main` is what Pinokio users get immediately, so Plan 10's launcher changes land on `release/17/plan-10` and fast-forward `main` only at publish, with Plan 31 recording the SHA.
- D5. State "tested with" the Pinokio version on the owner's machines.
