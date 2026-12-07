# Plan 63, dependable saving: what it needs to be now

Advisor: a fresh Claude Opus session, read-only, requested by the Release 17 Lead on 2 Dec 2026. Code facts read at App `release/16/main` `c53ebecb6`, Agent `7561b3642` and Runtime `1c90c743`; issue states read on 2 Dec. No tests were run.

## Summary

1. The promise: on a long timeline, an edit is never refused or undone on screen. Every save attempt, from the editor or an agent, ends as accepted, moved, refused or unavailable. Reloads, restarts and expired sessions lose nothing, and neither writer overwrites the other without being asked.
2. Releases 15 and 16 already delivered history safety, the progress watchdog, verified opening, the upload reload guard and placement of dropped video (LM-4). The structural rewrite in Plan 63 is not needed to keep the promise and moves to Release 18.
3. What is left is about 28 engineering days of must work in five workstreams, plus about 6 days of should work. The original plan was 39.5 days.
4. DS-1 to DS-4 are the right first four. Fix three things before they start: one stale premise, one missing call site, and one clash with the #2576 fix on the Agent.
5. Plan 04 becomes an acceptance row inside Plan 63 (about 2 days). Its implementation, writer identity, already belongs to Plan 63.

## 1. The user-facing promise, and what creators hit today

**The promise:** "Edit a 300–600-clip timeline with history for a week. Your edits are never refused or undone on screen. The badge always says Saved, Saving or Needs you, and Needs you always offers Keep mine or Discard. Reloading, restarting or an expired login loses nothing. An agent never silently overwrites you, and you never silently overwrite an agent."

**Failure modes that still exist:**
- **Edits refused and undone on screen.** `append` throws `LocalSaveDeclined` while the session is in conflict, error or replay (`localSaveSession.ts:449–454`); the handoff turns the throw into a refusal (`timelineLocalSaveHandoff.ts:1087`). Issues: app#253, #732, #1427.
- **Stuck after a reload.** #1347 / app#254: a reload just after a save is accepted holds the next edit. The fix, App PR #363 (`4be44de85`), is still open against an R14 branch and has never been ported.
- **An expired login takes work off the save path.** `PERMANENT_REJECTION_KINDS` includes `authorization` (`localSaveSession.ts:85`), so a 401 or 403 is treated as permanent.
- **Agent saves misclassified.** The Runtime's `HeadBusyError` sends `details.status: "refused"` (`errors.py:92–103`); the Agent's `sync.py:1152` files it as a pending `CommitRefused`, so "busy, try again" becomes a refusal. #2576: a real admission refusal is reported as "the timeline kept changing… ran 3 times", and each rerun adds another `pc_…` pending record.
- **Agent overwrite or blocking.** #1402: all SDK sessions of one actor share one outbox, so agents replay and block each other.
- **Undo.** #1932: Ctrl+Z does nothing on 300–616 clips. #2567: undo is slow and a second press is dropped. #2553 (double undo refused) is fixed by App #422.
- **Slow saves.** #1908 / #1939: 6.23 s in the Plan 89 harness against 13–14 s measured by the Qualifier.
- **Restart refuses the realm.** #1793.
- The 16 incidents from November are in `plans/63-dependable-saving/inputs.md`.

## 2. What is already done

- **Release 14, recorded as DS-0:** the screen adopts the server's document only when the queue is empty (`pump`); a moved head is rebased (`rebaseOntoLatest`); permanent refusals park with Copy and Discard; Keep and Latest on a conflict.
- **Plan 77:** Runtime #81 `86e1b832`, #109 `24e2c929`; App #375 `f10d6641` (verified opening).
- **Plan 89:** Runtime #123 `336c9af3` (immutable history triggers, covering index, deferred startup check, subtree memo); Runtime #108, #115, #118 and #120; Agent #648 `23ace564`; App #400 `2a842fc7` (120 s progress watchdog and save timing marks).
- **Plan 88:** Agent #612 `514499de` (media swap and legacy timing rules).
- **Release 16:** Plan 79 LM-1 (Runtime #141 `59a4bb28`); LM-4 (`1fd36d0ef`, `6311ef027`, `20d8de26b`), now in R16 main; LM-5 `1a2c9585` (upload reload guard, closes app#255); App `6976b017c` (failed drops are parked); App #422 `32c869cf4` (double undo, #2553); `03f506242` (trim and row saves).
- **Agent:** exact flight, key, fence and late-ACK settlement already exist in `sync.py`.
- **Plan 35:** 11 packets landed.

**Effect on Plan 63's rows:**
- **Done or moot:** DS-0; CC-1, CC-2, CC-9 and CC-11 (Plan 89 and Plan 75); the CC-4b core; the watchdog part of CC-5b; the reload-guard part of CC-10; the R14 stop-gap; the CE-REF rebuild.
- **Superseded:** CC-3 as written (the 25 Nov amendment says no registry and no blanket grandfathering). CC-8 was already cut.
- **Later, Release 18:** CC-5b rest, CC-5c, CC-3, CC-6, CC-15, CC-16, CC-17, CC-10 rest, the full 20-edits-a-second burst property in CC-5a, and Plans 75, 76 and 18.

## 3. What is actually left

**A. The four named outcomes.** Must: DS-3 (one decoder in the App); DS-4 (the Agent reads outcomes; `head_busy` is resent with the same key); one shared reply fixture, with the CLI `--json` envelope decoding it the same way; CC-4 in the Runtime (an `outcome` field on commit and import error replies, plus App and Agent pin updates; decoders fall back to today's fields until it lands).

**B. Nothing refused, nothing undone.** Must: DS-2 (the model test), DS-5 (`append` never throws; the parked entry keeps Keep mine and Discard), DS-1 (the #363 port).

**C. Recovery after a reload, crash or restart.** Must: DS-1 and DS-2's reload cases; DS-6 (an upload is retried with the same key while the tab is open). Should: the Runtime shows a truthful "verifying" state instead of refusing at startup (#1793). Later: a full migration of stored work, only needed if the draft store is deleted.

**D. Editor and agent writing together.** Must: separate writer identity for agents of the same actor (#1402, the rest of CC-4b), and the Plan 04 verdict. Should: exact-attempt custody for the authoring bundle (ET-5); CC-12, the guidance paragraph (0.5 day).

**E. Every edit kind saves.** Must: CC-7, the corpus, built by reusing App #397's large-shots builder and the Runtime film fixture, synthetic only (D10); CC-13, narrowed: every supported editor gesture and agent op goes through the real route, is accepted, reads back and undoes; CC-14: fix the red rows, capped at about 3 days (#2576, #2284 and #2530 are likely candidates). Should: undo goes through the same queue, ends in one of the four outcomes and never shows a false Saved (#2567, #1932). Undo speed is Release 18.

## 4. The first cards

DS-1 to DS-4 are the right four: small, independent, and aimed at the failures above.

| Card | What it does | Files | Collision this week |
|---|---|---|---|
| DS-1 | Port #363 so an accepted save leaves no stale recovery draft | 10 App files: `commitOutbox.ts`, `localSaveSession.ts`, `timelineDraftIndexedDb.ts`, `useTimelinePersistence.ts`, `useTimelineSave.ts`, `timelineLocalSaveHandoff.ts`, `shotTimelineDataProvider.ts`, plus #363's 3 tests | `timelineLocalSaveHandoff.ts` has changed since #363 was written (LM-4, `03f506242`, `beee886c9`), so this is a rewrite of the port, not a cherry-pick. LM-6 and LM-R are proof-only, but an LM-R repair would land in this seam. Keep DS-1 on the R17 early branch. |
| DS-2 | Model test, test code only; failing cases registered as expected red | new `commands/saveModel.test.ts` | None |
| DS-3 | Total App decoder; 401 and 403 become unavailable | `client.ts`, the `localSaveSession.ts` `pump` catch, `commitSession.ts`, `bootstrapInitialization.ts`, a fixture | The card misses a fourth call site, `dataProvider.ts:1630/1637` (the import path); leave it to DS-6, because `dataProvider.ts` is shared with Plan 79. The App already retries `head_busy` (`client.ts:350–356`), so DS-3's real change is the auth handling and totality. |
| DS-4 | Agent outcomes; `head_busy` keeps the flight and is resent | `sync.py` failure branch, `_commit_errors.py`, `_commit_wording.py`, a fixture | Collides with the #2576 fix, which belongs in exactly these files (Agent branches `release/16/fix-2576` and `fix-r16-friction`). Decided: DS-4 starts after Release 16's #2576 fix lands. DS-4 owns the shared fixture. |

Release 16 limits: its freeze is 3 Dec 08:00Z, and no Release 17 hosted product CI runs until Release 16 is announced, so prove all four locally. Next: Runtime CC-4 after the announcement; DS-5 only after LM-R closes, because it rewrites the `capture` guards; writer identity and CC-7/CC-13 alongside DS-5.

## 5. Plan 04

Once Plan 63 lands, Plan 04 needs three things: map CE-FINAL's 7 SDK and 8 hosted cases to current tests (six SDK selectors no longer exist); run the cooperative-limit case; get an independent CE-END verdict. About 2 days. Its implementation work, writer identity (#1402), is already Plan 63's. Decided: fold it in; the verdict is a Plan 63 row next to DS-R, and Plan 04 closes on it. Keep its two-writer acceptance intact (#2057).

## 6. The proof that ends it

1. DS-2 is green with nothing left on the expected-red list: four outcomes × three queue positions, a lost reply, a reload, two tabs, a 401, `head_busy`, a 10-edit burst and an agent clash.
2. The App, the SDK and the CLI `--json` decode the one reply fixture identically.
3. The edit-kind sweep on the synthetic 300- and 616-clip timelines with history: every supported kind is accepted, reads back and undoes; `invalid_records` never appears.
4. The existing Linux real-stack runs pass: "concurrent edit: the App", "M1 lost durable ACK", "Runtime restart with the App open" and "M2 mixed editing", plus LM-4's drop cases.
5. **The soak, as the "week of editing":** five 2-hour sessions on an installed Linux CPU stack against a synthetic 616-clip timeline. Playwright drives human-rate edits with bursts while an agent process commits every few minutes. Faults are injected: kill the Runtime, reload the tab, cut the network, expire the token. Every attempt's outcome is logged. It passes when the final head equals the replayed edits, nothing was refused or undone, nothing sat past the watchdog, and the only parked entries came from injected clashes. The owner's own week on a copy of a real timeline stays optional evidence.
6. DS-R and the Plan 04 verdict.

## 7. Size, order and decisions

**Size:** about 28 engineering days of must work: A (outcomes) ~6.5; B (DS-1, DS-2, DS-5) ~7; C (DS-6) ~1; D (writer identity and Plan 04) ~4.5; E (corpus, sweep, capped fixes) ~7; soak and review ~3. Should work adds about 6 days. With 3–4 writers that is about 3 calendar weeks, plus the soak week.

**Order:** DS-1 to DS-3 now; DS-4 after Release 16's #2576 fix. Then Runtime CC-4, writer identity and CC-7/CC-13. Then DS-5 after LM-R, then DS-6. CC-14 fixes as rows turn red. Soak, then DS-R and the Plan 04 verdict.

**Defer to Release 18:** CC-5b rest (the one-row rewrite, deleting the draft store and owners, migration, the 50 ms measure), the CC-5c batch, CC-3, CC-6, CC-15, CC-16, CC-17 and the 2 s / 4 s gate (with Plan 75), the full burst bound in CC-5a, and Plans 76 and 18.

**Owner decisions (decided 2 Dec 2026 as recommended):**
- (a) Accept this scope and the Release 18 deferrals, including moving the speed gate (decision 5) to Plan 75. Yes.
- (b) The Runtime's `outcome` wire field this release, with fallback decoders until it lands (decision 2). Yes.
- (c) Tests that assert a decline may be rewritten to assert queueing (decision 7). Yes.
- (d) A scripted synthetic soak counts as the "week". Yes.
- (e) Fold Plan 04 into Plan 63. Yes.
- (f) D11: a raw patch on a moved head is "moved" (rebased and saved), not "refused".
- (g) Undo correctness is in the must list (through the same queue, four outcomes, no false Saved, no dropped press); undo speed is Release 18.
- (h) DS-4 starts after Release 16's #2576 fix lands; DS-1 to DS-3 start at once.

Records gaps for R17-0: the stale LM-4 note in the reconciliation, DS-3's missing call site, and the undefined decisions 2, 5 and 7.
