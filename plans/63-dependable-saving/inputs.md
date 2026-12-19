# Inputs — Dependable saving

> **Release 17 scope locked:** Owner decisions below supersede conflicting historical proposals.

[Plan](plan.md) · [Tasks](tasks.md) · [Statements](statements.md)

## Planning evidence

**Split:** The owner accepted reconciliation in [#2603](https://github.com/banodoco/astrid-dev/issues/2603) and asked to consider it as a release project; the Lead moved the Agent and Runtime contract seam to [Plan 121](../121-timeline-commit-contract/plan.md), retaining the App sweep and soak here (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Scope decision:** Accepted — residual saving scope and Release 18 deferrals in the [scope review](evidence/2026-12-02-scope-review.md) (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Origin.** This plan is Plan 18's former Phase 0 (the commit contract), moved here whole on 18 November 2026 with the deltas of the save-category design applied, because the owner asked whether stability should come before extensibility and the answer was that the two are separable and stability goes first. Plan 18 phase 1 puts every gesture on the save path and would inherit every flaw in it; the stable base needs nothing from extensibility. The earlier decision to extend Plan 18 (the main session's, on the advice of the near-instant review, because Plan 18 was queued, unowned and #852 already pointed there) is superseded by this plan: the work now has its own plan, owner and "done", and its release is D9. Sources: the reviews and profiles of 17 and 18 November held by the Release 14 Lead (`fable-near-instant-review.md`, `fable-edit-refusals-deeper.md`, `plan-near-instant-commits.md` Rev 2, `near-instant-facts.md`, `sonnet-commit-profile.md`, `live-check-almost-ready.md`, `sonnet-unnamed-edits-on-shot-timelines.md`) and, new, the save-failures evidence pack, `fable-save-category-design.md`, `fable-stability-sequencing.md` and `sonnet-commit-profile-r14.md`. They are private and not committed, so what matters is restated here as shapes and counts. Nothing in this plan copies content from the owner's timeline.

**Prior art:** The category is already named, traced and partly fixed once ([#839](https://github.com/banodoco/astrid-dev/issues/839), [#842](https://github.com/banodoco/astrid-dev/issues/842) and the incidents below); this plan reuses and does not re-derive. Release 16's code check of 28 November is the `Release 16 slice` in [tasks.md](tasks.md).

- *The incidents.* Sixteen failures of saving on one long-lived timeline in one week (I-1 to I-16, table below). Earlier issues: [#839](https://github.com/banodoco/astrid-dev/issues/839) (the equality bridge), [#842](https://github.com/banodoco/astrid-dev/issues/842) (whole-head re-judging), [#826](https://github.com/banodoco/astrid-dev/issues/826) and [#846](https://github.com/banodoco/astrid-dev/issues/846) (cost), [#732](https://github.com/banodoco/astrid-dev/issues/732) (the stuck state), [#847](https://github.com/banodoco/astrid-dev/issues/847) (the same 400 at first start), Plan 54's principle "verify at a trust boundary once; inside a job, carry the digest" (written for generation jobs, per job and not per history), and `releases/12/decisions.md` (a sticky refusal fixed once at one site). Plan 59's handover records the writer-side lesson: "Data was accepted early and refused late." None made it a mechanism, and no test held a document with a history or with size.
- *The state of the editor.* A change can be in an outbox owner, a session copy, a draft slot and six React flags at once; a reply can be classed nine ways by status code; eight statuses and at least thirteen throws stand between an edit and the queue; there are six save surfaces. Live findings of 18 November (owner's browser on :2400, read from IndexedDB `astrid.command-outbox`; shapes and sizes only): outbox records are 2.6 to 10.6 MB each, because whole before and after documents are stored per intent; two editor sessions on one origin each held a pending intent on the same head, so the second gets `stale_head`, and `useTimelineSave.ts:395-399` reportedly throws when more than one owner has pending work at recovery (unverified: CC-5 reproduces it first).

**The incidents, and the invariant that prevents each** (invariants numbered as in [plan.md](plan.md#outcome-and-scope)):

| Incident | Prevented by | How |
| --- | --- | --- |
| I-1 slow saves, 60 s cut, wait for a replay | 2; and [Plan 75](../75-fast-saving/plan.md) | A cut is `unavailable`: same bytes, same key, replay (here). Work bounded by count is Plan 75's CC-1 and CC-2 |
| I-2 "inputs changed" became permanent | 2 | The server says `unavailable`; the client cannot call it anything else |
| I-3 drop refused because the head moved | 4 | **Covered by Release 14's `release/14/save-recovery-2`, which places a drop onto the current document.** This plan re-checks it in the model test (a drop while the head moves); it is no longer left in Plan 18's TL-10, whose command half only makes the drop a named command |
| I-4 "original verified authoring head is unavailable" | 1, 3 | No second document to disagree with. A moved head is `moved` |
| I-5 "Wait for retained dependent saves" | 3 | Adding to the queue has no precondition. The throw is deleted |
| I-6 banner after reload; Discard does nothing | 1, 3 | One row, one bar, the same before and after a reload. Discard empties the row |
| I-7 409 retried for ever | 4, 2 | The guard no longer fires on lifecycle. An unreadable reply is `refused` |
| I-8 upload fails during a save | 5, 2, 1 | No bulk re-download (N6). A cut upload is `unavailable` and is sent again by the save's backoff loop while the tab is open (CC-10); not resumed across a reload (Plan 18's TL-10) |
| I-9 two tabs block each other | 1 | One row per timeline; both tabs read it; one sends |
| I-10 a commit per keystroke | 1 | One gesture, one record |
| I-11 move refused for an untouched `gap_after_s` | 4 | Signed by its own value, through the delta gate |
| I-12 half association written, then refused | 4 | One admission function for every writer |
| I-13 accepted commit loses its reply (`ENOBUFS`) | 2; N5; Plan 75's CC-9 | The writer survives `ENOBUFS` (N5; its test is Plan 75's CC-9). If a reply is still lost, it is `unavailable` and replays |
| I-14 `/objects/` 503s and stalls | 5 | Bytes once (N6), with a GET-count test (Plan 75's CC-9); the 503s are themselves unproven, and one object reader is filed as an issue |
| I-15 badge stuck on "Saving" | 1 | The badge is the function of the row |
| I-16 stale owner never sent, never dropped | 1, 3 | No owners. A row with nothing to send does not exist |

**Approach:** Two ideas, two tracks. **Idea A (App): one home and four outcomes.** One queue row per timeline with an opaque record payload and a parked entry (CC-5b), four outcomes on the commit and import routes with one decoder (CC-4), an in-memory upload retry (CC-10), and a model test that compares the screen with the row (CC-5a). **Idea B (Agent and Runtime): a settled head, here the rules.** A rule registry and one delta gate (CC-3) so no rule can re-judge an accepted head; one write-time admission (CC-6) so a writer cannot store what a reader refuses; one corpus (CC-7) that runs all of it. The cost half of a settled head (the scaling test, closing what is red, immutable accepted history, transport proof) is [Plan 75](../75-fast-saving/plan.md). The batch (CC-5c) and the burst property are new from the four-questions check. **The type and the model test carry the enforcement; the other layers are dropped:**

1. **The boundary.** `send(request): Promise<Outcome>` is the only function in the save modules that sees an HTTP status. `Outcome` is a four-member union, so a fifth state cannot be written without changing it. A cheap lint, scoped to the save modules (not the page, the placement requester or history), forbids `ApiError`, `.status` and a match on error text.
2. **The model test, one file.** A scripted `send` plays every outcome at every queue position, a lost reply, a reload between any two steps, a second tab, a Runtime that sends no `outcome`, unsaved work already stored in the old shape, and a drop while the head moves. After every step it asserts: adding an edit never throws; what the screen shows equals the function of the row; every record is accepted, parked, or queued behind an `unavailable`; Discard always leaves a saved state, and the next edit saves. It speaks only of rows and outcomes, never of `doc.patch` shapes. A new state or surface cannot be added without this test failing, because the screen is compared with the function.
3. **Server side.** The generated grid: every operation on every corpus head introduces no finding. The corpus gains a selection whose lifecycle advanced between select and commit, and a head with many audio sources. (Counts at 3, 30 and 300 history entries are Plan 75's.) Each error reply from the two routes carries an `outcome`. The only ratchet is the Agent's `_fail` count (and its corpus shape set); a count held at zero is a lint or a test, not a ratchet file.

Alternatives rejected: **the first draft's wider form** (an independent check cut it: `outcome` on every mutating route, a closed reason list with a sync script here, a stored `File` in the queue for uploads, one object reader as a refactor, a ratchet file in each repository, per-clip dependents and Restore/Dismiss; see Challenge); a cache keyed by base revision (every ordinary edit creates a new base, so it only helps retries); a second resolver for the legacy probes called "equivalent" (the pattern the 17 November review named; the collect pass reuses the evaluator and the old probe stays as a test oracle); a clock gate (the owner forbids it); keeping this inside Plan 18 as a phase (superseded: one cause, one home); **pulling TL-5 (the document as head plus queue) in** (it is the heart of Plan 18's command layer and, with TL-6 to TL-11, about 60 days of conversions: it would make "stability" a 90-day project and delay the result now; with the upload half of TL-10 moved in as CC-10, this plan completes its five invariants in the form a person can observe, and what remains for phase 1 is the deletion of one stored copy); doing extensibility first (each conversion would be built against code that is then deleted, every pack rule could refuse an old document, the gesture matrix would be generated twice, and the owner could not edit dependably for the length of phase 1).

**Challenge:** Reviewed — four times, sources below. (1) Plan 18's Phase 0 had an independent review by Opus (merge with edits; 18 November 2026; `opus-phase0-review.md`, held by the Release 14 Lead), and its seven required edits are in this pack; the save-category design and the sequencing note are Fable's. (2) **An independent Fable check of this plan** (`fable-dependable-saving-check.md`, 18 November 2026, held by the Release 14 Lead; read-only, not the author of the design) found the centre right and about nine days of periphery that prevent no incident in the pack or belong to Plan 18, and about three days missing where the stored-shape risk sits. **The main thread accepted its lean version, applied here:** CC-10 cut to an in-memory retry (4 to 1 day; gives up resuming an upload across a reload); CC-9 cut to two tests (4 to 1); CC-8 and the ratchet files outside the Agent removed (about 2 days; a zero count becomes a lint where needed); CC-4 narrowed to the commit and import routes (4 to 2.5), with the closed reason list and sync script moved to Plan 18's TL-4 and TL-2; D15 simplified to "park the refused change with everything queued behind it", two buttons, no Restore or Dismiss, no per-clip dependents; enforcement restated as the type and the model test; the end state restated as two ideas. **Added:** an old-Runtime decoder fallback, migration of owners and drafts already in browsers, the other outbox users (`placementService.ts`, `shotTimelineDataProvider.ts`, timeline creation, placement continuations), a written two-tab rule, the import-behind-a-commit re-measurement, I-3 marked as covered by Release 14's `save-recovery-2`, and (from the main thread) CC-11, immutable accepted history. (3) **An independent Fable check of how agents edit a timeline** (`fable-agent-edits.md`, 18 November 2026, held by the Release 14 Lead; the owner asked "HOW IT WORKS WITH AGENT EDITS VIA ASTRID-DEV, IS THERE ONE CLEAR AND CONSISTENT APPROACH?") found one approach on the wire (every live write ends at one commit route with one validator, one idempotency rule and one server-side rebase; the older publish, patch and replace routes are retired), two in the clients (the editor and the Agent each have their own queue, reply table and words, and read `head_busy` and a reply they do not expect differently), and eight in the guidance. **The main thread accepted its additions, applied here:** `outcome` set in the Agent's `failure()` with one mapping table, the Agent client and `--json` envelope reading it (new CC-4b), one reply fixture both clients must decode identically, two co-editing cases named in the model test and in a Runtime test, one paragraph of guidance (CC-12), and one stated rule for both kinds of writer (statements.md), about 2.5 days on the Agent track. (4) **An independent Fable check of many quick edits** (`fable-quick-edits.md`, 18 November 2026, held by the Release 14 Lead; the owner asked "IS THERE NOW AN ELEGANT APPROACH THAT ACCOMMODATES MANY QUICK EDITS?") found the cause of the burst failures in one step: at every accept the session puts the server's document on screen, which does not hold the edits still queued, and three guards then refuse the next edit (`checkHead`, the same-document check, `replaying`). **The main thread accepted points 2 and 3:** invariant 1 states the rule (while anything is queued the screen keeps the person's own edits; an accept moves only the base; the screen takes the server's document when the queue is empty), CC-5b adds the handoff and a same-field coalescing rule (+1 day), the model test adds the case, and Release 14's `release/14/quick-edits` lands the empty-queue adopt in `pump` as the first step. Unverified until run: whether anything downstream needs the accepted document on screen before the next send (the replay-protocol tests will show), and the save watchdog against a ten-edit burst. Plan 18 got the opaque record payload, the rule owner prefix and purity, and the stale `retryable` wording fixed. Not checked by Fable (open; the last two are now first steps of tasks): which path the Almost Ready animation bundle took (CC-4b's first step); how the editor adopts a head an agent moved while its own queue is empty (CC-5a's first step); whether the Agent's session, given a 409 with no `details.status`, treats it as refused or as unknown (a case in the reply fixture); the sheet path, the transcript commands and `NativeCheckout.publish` callers; no co-editing case was reproduced; and: whether old Runtimes really meet a new hosted editor in practice (if pins always pair them, the fallback shrinks to a test); the Runtime moved-head path for a non-restore commit (a reader suspected `StaleHead` could surface as a 503); whether `shotTimelineDataProvider.ts` and `placementService.ts` are reachable in the shipped editor. Next: the owner's answers. (5) **An independent Fable check of four questions** (`fable-four-questions.md`, 18 November 2026, held by the Release 14 Lead; read-only, nothing built or run; the owner asked whether to split the work into stability, speed, multi-edit robustness and extensibility) found that "multi-edit robustness" is two things: the person's own quick edits are tied to the raw approach (the rule that makes any edit rate safe is this plan's first invariant, so it is not a project) and an agent beside a person is a small project on top of this one. **The main thread accepted the structure: four plans.** A is this plan (about 30 days, with the batch, +3, and the burst property); B is [Plan 75](../75-fast-saving/plan.md) (CC-1, CC-2, CC-9, CC-11 and new work, in parallel); C is [Plan 76](../76-editing-together/plan.md) (about 11.5 days, after A); D is Plan 18, unchanged except for links and what waits for it. The same-field coalescing rule proposed by the quick-edits check is **not built** (the batch replaces it). Unverified until run: that k chained `doc.patch` records can go as k steps of one commit and undo one by one (CC-5c's first check); whether anything downstream needs the accepted document on screen before the next send; the save watchdog against a burst; a refused batch's blast radius. CC-4b and CC-12 stay in this plan (the independent check keeps them in A). (6) **The final recommendations** (`fable-final-recommendations.md`, 18 November 2026, held by the Release 14 Lead; read-only, nothing run) settled the four plans against two reviews, `fable-commit-proof-fit.md` (the "edit refused by commit authentication" class: the proof should be derived in one place, the Agent; CC-13 to CC-16; the Runtime's authenticator is 3,432 lines with 344 `require(` sites, every one refusing with `invalid_records`, and no plan named it) and `fable-end-state-review.md` (the end state is elegant in the editor and has one structural hole, the Agent-to-Runtime proof boundary; the Runtime should apply, not compare). **The owner accepted them** (D9, D15 to D19, D5). Not checked (open): the authenticator classification (about 158 identity sites, about 91 re-check the provider's answer, 63 shape, 28 ordering) is one Haiku reader's; the Agent and App facts are Haiku readers'; whether a pack-owned collection passes the Runtime's ref families; whether one actor may invert another's commit; whether the shadow applier can use the stored records as they are.

**Proof and limits:** Completion is the list in [plan.md](plan.md#completion), each item guarded by a named test. Limits: nothing here was built or run; the stuck states were read from code, the pack and the map. The 30-day estimate is the independent checks' judgment on the plan's own figures (the cost work, 8.5 days, moved to Plan 75; the batch added 3), no more bottom-up than the first draft's 37. Whether `discardScope` can delete a row another tab holds under its Web Lock is unproven (the claim's generation check should fence the stale tab, reported at `commitOutbox.ts:272-273`; the model test's two-tab case must show it).

**Review rounds:** R (R0, including DS-R) at most 1 round; total review budget 1 round. The owner confirms: one final review, with no review stop. DS-R is the narrowed R0, sharing that single budget; it is not an extra round; retain R0’s broader scope unless the owner accepts a cut. Owner confirmed the declared limits on 3 Dec 2026 and pre-approved one additional round for this plan; the Lead may approve further rounds ([source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Run start:** Lane [fixes](../../releases/18/briefs/fixes.md): the brief records the owner's go, authority and limits.

### What Release 14 already ships

The save fixes already merged on Release 14 (N1 to N12, the `_reference_basis` fix, Runtime #61 to #63, App #299 to #300) carry the behaviour (no endless retry, one bar, Discard always works, no lost reply, a drop survives a save); this plan carries the structure. The test for each part: does it change what is stored in the browser, what goes over the wire, or what the owner sees happen to their work? If so, it needs the corpus and the model test under it first, and those are this plan's first tasks.

| Item | What | Where it is in Release 14 | What this plan does with it |
| --- | --- | --- | --- |
| N1 | The selected-media guard signs identity and bytes only (object id, size, media type, variant id); `lifecycle`, `durability` and `provenance` leave the digest | Runtime #61 (merged), `runtime_protocol/timeline_commit_port.py:1047-1065` | End design (invariant 4); CC-3 and CC-6 name the selected-media digest as a signed guard |
| N2 | No 409 is sent again with the same bytes unless the server says so (`head_busy`, `runtime_unavailable`); every other 409 becomes a dischargeable `conflict` | App #299 (merged), `src/integrations/runtime/client.ts` | CC-4 builds the full decoder with a total default, and folds the three `>= 500` copies and the nine-kind classifier into a fallback table for Runtimes that send no `outcome` |
| N3 | Discard is total: `discardScope(scope)` deletes every owner row for the timeline in one transaction, for any state | App, `commands/commitOutbox.ts`, `commands/localSaveSession.ts`, `hooks/useTimelineSave.ts` | End design; `discardScope` becomes "clear the queue row" |
| N4 | One bar replaces the save notice, the recovery banner, the conflict bar, the conflict dialog, the watchdog banner and the shot-preview copy | App, `components/TimelineEditorShellCore.tsx`, `components/ShotTimelinePreview.tsx` | End design; its input changes from six flags to one row (CC-5) |
| N5 | One reply writer for both paths: 64 KiB pieces; on `ENOBUFS` wait for the socket and continue | Runtime, `runtime_protocol/server.py` | End design (invariant 5); the `ENOBUFS` writer test is Plan 75's CC-9 |
| N6 | Warm each object URL once per session | App, `compositions/AudioAnalysisProvider.tsx` | Kept; the GET-count test is Plan 75's CC-9 |
| N7 | Position fields commit at the end of the edit | App, `components/PropertiesPanel/ClipPanelBody.tsx` | End design (one gesture, one record) |
| N8 | While retained saves replay, the edit is declined by the bar, not by exception text | App, `commands/localSaveSession.ts:350`, `:353` | **Stopgap.** CC-5 deletes both throws: a new edit queues behind |
| N9 | An unavailable save retries by itself with backoff; "Try again" retries at once; no owner with nothing to send is kept | App, `commands/localSaveSession.ts` | End design |
| N10 | Health is served without `store._mutex` | Runtime, `runtime_protocol/server.py` | End design; Runtime #62 and #65 also address the import waiting behind a commit, which CC-2 re-measures |
| N11 | `timeline_commit_timing` logged for every commit; `runtime.log` timestamped; the proxy's stderr written to `logs/editor.log` | Runtime, App | End design (evidence) |
| N12 | A failed upload removes its "uploading" placeholder clip | App, `hooks/useExternalDrop.ts` | **Stopgap.** CC-10's retry owns the placeholder as the pending state |
| `release/14/quick-edits` (`ff34621e9`, committed locally) | The empty-queue adopt in `pump` (the server's document is installed only when the queue is empty) and the progress watchdog | App `commands/localSaveSession.ts`, `hooks/useTimelinePersistence.ts` | **This plan's first step;** CC-5b builds on it and finishes the handoff's head checks and the reload path |
| `_reference_basis` fix | The measured 67% of the commit | Agent; the old probe stays as the test oracle | Plan 75's CC-2 starts from the profile and takes what is left |
| Model-test seed | The scripted `send` with the cases true today (Discard, reload, two retained owners, the next edit saves) | App, `commands/localSaveSession.discard.test.ts` | CC-5a grows it first; nothing is thrown away |


What Release 14 does not give: a guarantee that the category cannot come back (see [plan.md](plan.md#outcome-and-scope)). What the owner sees on Release 14 (inferred, not measured): saves in a few seconds, not minutes; a drop during a save works; nothing retries for ever; one bar with Try again and Discard, the same after a reload; Discard always clears.

### What gets deleted

| Deleted | Where | By invariant |
| --- | --- | --- |
| The draft database and everything that reads it | `data/timelineDraftIndexedDb.ts`; `recoveryDraft`, `recoveredAsDirty`, `offerRecovery`, `retryRecoveredDraft`, `discardRecoveredDraft` in `useTimelineSave.ts` | 1 |
| Owners: several rows per timeline, `recoverableOwners`, `recover(ownerId)`, the recovery loop | `commitOutbox.ts:153-157`, `localSaveSession.ts:343-346`, `:431-445`, `useTimelineSave.ts:380-405` | 1 |
| The session's own document copies and the equality bridge | `LocalSave.before` and `after`, `same(...)` at `localSaveSession.ts:357`, `:390`; `replaying` | 1 |
| Six save flags in React | `saveError`, `isConflictExhausted`, `schemaIncompatible`, `watchdogTripped`, `watchdogReason`, `saveStatus` | 1 |
| Five of six surfaces | save notice, recovery banner, conflict bar, conflict dialog, watchdog banner, the shot-preview copy | 1 |
| The upload's one-shot recovery, replaced by the save's backoff loop (CC-10) | `persistMediaImportOperation`, `recoverMediaImportAfterLostAck` (`dataProvider.ts:1718`, `:1735-1765`); the "Failed to save asset" toast | 1, 2 |
| `RuntimeCommitFailureKind` (nine kinds) and its three call-site preludes: **folded into the decoder's private fallback table, not deleted, until old Runtimes are unsupported** | `client.ts:307-345` | 2 |
| `isRuntimeConflict`, `isRuntimeCanonicalPayloadConflict`, `permanentRejectionMessage` | `client.ts:291`, `:352`; `localSaveSession.ts:67-77` | 2 |
| `retryable` as a per-reason flag | Plan 18 TL-4 (the outcome carries it) | 2 |
| Statuses `retry`, `conflict`, `blocked`, `recovery`, `error` as modes | `localSaveSession.ts:30` | 3 |
| `rollback`'s retained-chain branch, `discharge('keep' \| 'latest')`, the single-track-label exception | `localSaveSession.ts:181-206`, `:408-430`, `:88-103` | 3 |
| Every throw that refuses an edit or a send for an earlier state (seven) | `localSaveSession.ts:132`, `:350`, `:353`, `:400`, `:436`; `commitOutbox.ts:496`, `:501` | 3 |
| The whole-record selection digest; the head-equality test on a drop (Plan 18 TL-10 deletes the latter) | `timeline_commit_port.py:1061`; `useAssetManagement.ts:330` | 4 |
| *(not built here; filed as an issue)* Three private fetchers of object bytes and four URL builders | `AudioAnalysisProvider.tsx:149-181`, `useWaveformData.ts:29-50`, `audioAnalysisClient.ts:188`; `client.ts:1216`, `bridgeMediaUrl.ts:41`, `mediaRoutes.ts:27`, `dataProvider.ts:1651` | 5 |

Line numbers are from the 18 November reading and will have moved: re-check against the code at dispatch. Plan 18's TL-12 deletes whatever of this remains when it runs.

### Issue ledger

States were read from the GitHub API on 18 November 2026. "Closes" means the plan's end-state check for it passes and the Lead closes the issue then; the plan does not close issues itself.

| Issue | State now | This plan | How |
| --- | --- | --- | --- |
| [#852](https://github.com/banodoco/astrid-dev/issues/852) the editor sends intent and adopts the head | open | **states it; closes at Plan 18 TL-12** | this plan cannot close it alone: the editor half is Plan 18's TL-3b, TL-5, TL-6 to TL-12; nothing here guards the bridge meanwhile (CC-8 is cut; Plan 18 may add a two-line scan) |
| [#732](https://github.com/banodoco/astrid-dev/issues/732) a rejected save leaves the editor stuck | open (labelled `planned`, `release:14`; owner-blocked) | closes | CC-5b, check P0-3; `release/14/save-rejections` and `rejected-discharge` land the part for `too_large` and both buttons |
| [#842](https://github.com/banodoco/astrid-dev/issues/842) validation re-judges whole heads | closed 17 November | **reopen as the mechanism** | CC-3, check P0-2: the principle ("refused only for problems it introduces or touches") closed after four rules; the registry makes it hold for the next rule. The Lead reopens it with a comment linking this plan when the scope PR merges |
| [#847](https://github.com/banodoco/astrid-dev/issues/847) first start fails with "inputs changed" | open | links | CC-4 logs which component moved and returns `unavailable`; the trace is Plan 61 RB-9 |
| [#839](https://github.com/banodoco/astrid-dev/issues/839) the equality bridge | closed 17 November | links | the interim fix is Release 14's `release/14/edit-refusals`; Plan 18's TL-12 retires the bridge |
| [#720](https://github.com/banodoco/astrid-dev/issues/720) a world on the timeline makes a 413 save that retries forever | open | links | the retry class is CC-4's (`too_large` is `refused`, so never retried); the scene-by-reference removal is Release 14's |
| [#745](https://github.com/banodoco/astrid-dev/issues/745) multi-shot fork rejects valid per-command parents | open, `plan:59` | links | the same habit (re-prove against the original base); Plan 59 owns the fix; CC-3's grid is where a fix adds its row |
| [#769](https://github.com/banodoco/astrid-dev/issues/769) commit accepts properties that render refuses | open | links | Plan 59's asset-admission contract owns "renderable subset"; CC-6 calls it when it lands, and its identity fields are the one definition N1 shares |

### Deferred

| Item | Decision | Reason |
| --- | --- | --- |
| The durable upload record (a stored `File` in the queue) | Deferred to Plan 18's TL-10 | Video sources are large (quota, doubled bytes), and an upload record built before the drop command exists is a guess at its shape. Gives up resuming an upload across a reload |
| The closed reason list, its wording home and sync script | Moved to Plan 18's TL-4 and TL-2 | A reason never decides behaviour under invariant 2; the list serves headlines and the schema script |
| The authoring writer keeps no request if a reply is lost (no outbox, random key) | Deferred to Plan 18's TL-13b | Better solved by sending bundles through the one verb than by a third queue; here it only raises the same four cases (CC-4b). Gives up replaying a lost bundle publish |
| Merging the editor's and the Agent's queue implementations | Not for either plan | They share a contract, not code: a browser tab and a short-lived process cannot share one |
| A ratchet on the equality bridge (the old CC-8) | Cut | It guarded a few weeks before Plan 18 deletes the bridge; Plan 18 may add a two-line scan |

### Named gaps this plan closes

| Gap | Where | Closed by |
| --- | --- | --- |
| **Installed skill copies teach checkout-and-publish as a write path, which the repository calls held** ("the broad checkout publication described below remains held on this base", `rendering/docs/references/document-checkout.md:5-7`; the installed `astrid` skill says "After any timeline edit, publish, then give the user the editor link", `~/.claude/skills/astrid/packs/rendering/SKILL.md:98-100`). The installed skills are also older than the repository's | skills shipped with the Agent | CC-12 (one paragraph in one home; installed copies refreshed from the repository, a release matter) |
| The skills name eight edit routes and disagree on what to do on a stale head and on how to create a timeline | Agent skill files and installed copies | CC-12 |
| No guidance on what to do when the Runtime is unavailable, or on which timeline a test may write to (the owner's rule that test agents never write to the timeline the owner views lives only in a session memory; astrid-dev's `skills/` has no editing or testing guidance) | astrid-dev `skills/`, the Agent's skills | CC-12 |
| No test puts the editor and an agent on one head | model test, Runtime test | CC-5a's two co-editing cases and CC-4's two-writer test |

**Readiness:** 2026-12-03 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:b123bdf291b8d9ff65710440d6674d9b6064a962cedc751a5c05f6514839e506
## Owner decisions

- **Undo speed:** Include Undo/Redo speed in Release 17, with the 100 ms p95 target and proof in [US-P](tasks.md) (owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **One command path:** The queue carries named commands, payload-neutral and preserving command identity, so later editor gestures and pack ops join it ([one-path review](../18-timeline-editing/evidence/2026-12-02-one-path-review.md), owner, 2 Dec 2026, [source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

The [undo-speed review](evidence/2026-12-02-undo-speed-review.md) supersedes its proposed status where the owner decided the target. Related: [#2567](https://github.com/banodoco/astrid-dev/issues/2567), [#1932](https://github.com/banodoco/astrid-dev/issues/1932), [#826](https://github.com/banodoco/astrid-dev/issues/826).

**Release 17 decisions** (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):

- Accept the [scope review](evidence/2026-12-02-scope-review.md) scope and Release 18 deferrals; the 2 s / 4 s speed gate (decision 5) moves to Plan 75.
- Decision 2: add the Runtime `outcome` wire field this release, with fallback decoders until it lands.
- Decision 7: tests asserting a decline may be rewritten to assert queueing.
- A scripted synthetic soak counts as the week; Plan 04 folds into Plan 63, with its verdict beside DS-R and Plan 04 closing on it.
- Undo correctness is must work through the same queue and four outcomes, with no false Saved or dropped press. The scope review's initial Release 18 speed deferral is superseded by the subsequent owner decision above: US-1/US-2/US-P and the 100 ms p95 target are Release 17 must work.
- DS-1 and DS-2 may dispatch after R17-0 under reservations; DS-3 consumes Plan 121 DS-4's exact reply fixture (hash recorded; no parity/landing without it). Plan 79 LM-R gates DS-5, which gates DS-6. Retain the single R0/DS-R/CE-END/CE-REVIEW review (0 of 1 used, one spare).


Decision ids keep the numbers they had in [Plan 18](../18-timeline-editing/inputs.md#owner-decisions) so references stay valid. D15 is new.

**D9 — Decided, 18 November 2026: Release 15, for all four plans.** Source: the owner, accepting the final recommendations (`fable-final-recommendations.md`, section 5.4; held by the Release 14 Lead) on 18 November 2026, as relayed by the coordinator. Earlier the same day, in chat, she had asked "SO DO WE HAVE A STABILITY PROJECT? HAVE WE PUSHED OUR CURRENT WORK TO E.G. RELEASE/15/MAIN SO IT CAN BUILD ON TOP", corrected the release ("SORRY, FOR RELEASE 14 I MEANT") and then said "DONT DO THE STABILITZ ONE, JUST ADD IT TO ASTRID-DEV"; and about the week's failures: "get it fixed now and PROPERLY fixed in the follow up plan". The "now" is Release 14's stop-gap (about 3 to 4 days: Runtime #66 and App #308 landed, a one-off sweep of every edit kind, what an ordinary session hits, and the speed bisection); this is the follow-up. Why Release 15: the plans change what is stored in the browser and what goes over the wire, so they need the corpus, the edit-kind harness and the model test first and should not ride the release that is mid-publish. **One decision for all four plans** ([Plan 75](../75-fast-saving/inputs.md#owner-decisions), [Plan 76](../76-editing-together/inputs.md#owner-decisions) and [Plan 18](../18-timeline-editing/inputs.md#owner-decisions) point here). The plans are listed under Included plans in `releases/15.md`, with branch rows marked "not yet cut"; no branch is cut until the owner says go.

**D10 — Decided (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):** synthetic documents to the recorded shapes and counts, no owner content; no anonymised export for now.

**D11 — Decided:** A raw patch on a moved head is `moved`, rebased and saved, rather than `refused` (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**D12 — Main-session ruling, to confirm: the contract is checked by counts, with no clock.** Per the owner's rule that tests carry no time limits. Live wall time is recorded as evidence only.

**D13 — Session ruling, 18 November 2026** (updated after the Opus review, "merge with edits", and the coordinator's ruling, both weighed): one rule home (CC-3's registry; `validate_final_candidate` runs the registered rules under the delta gate, no second list), and (revised on 18 November 2026) the closed reason list owned by the Agent with one wording home is Plan 18's TL-4, with its sync script in TL-2; CC-4 here sets `outcome` where the Runtime builds the errors on the commit and import routes. On registration, the phase 1 session wanted one shared door for ops and rules and Opus wanted none here; the middle path is that CC-3 builds `register_rule` for built-in rules only and drops the shared `op` kind. When packs gain registration (Plan 18's TL-1 designs it, TL-3r builds it), pack rules go through that same extension surface, under the same delta gate, calling CC-3's `register_rule`: there is never a second door. There is no ratchet on the equality bridge (CC-8 is cut).


**D15 — Decided, 18 November 2026: a refused change is parked with everything queued behind it; two buttons, Keep mine and Discard.** Source: the owner, accepting the final recommendations (section 5.4) on 18 November 2026, as relayed by the coordinator; the button names are the owner's (the recommendation called the first one Keep mine). On `refused`, the record and everything queued behind it are parked together as one entry in the same row; the document returns to the head plus what is left; the bar keeps its two buttons for every state: **Keep mine** (queue the entry on the current head) and **Discard**. A refused batch is resent step by step once. Earlier options, withdrawn: remove the change and its per-clip dependents and list them with Restore and Dismiss (per-clip dependents are the job of named commands, which is Plan 18; a second pair of buttons gives one bar two vocabularies); leave it visible and marked. **It gives up:** an unrelated edit made in the second or two behind a refused one is parked with it, and one press brings it back. Plan 18's TL-1 inherits this rule rather than deciding it again.

**D16 — Decided, 18 November 2026: a clash follows the same rule as a refusal.** (Source as D15.) A person's clashing change parks with everything queued behind it and is **never re-applied automatically**; Keep mine is the person overwriting on purpose; a delete after an agent's edit to the same clip parks the same way. This **cuts Plan 18's automatic re-apply and "a delete beats an edit"** (Plan 76 says "nobody overwrites without being asked"; the two cannot both stand). An agent reads again and runs again, at most three times, then reports. A writer's own earlier queued records do not count as another writer (`basis: {after: id}`); TL-1 settles it.

**D17 — Decided, 18 November 2026: an agent's edit relies only on what its commands read and wrote; relying on the whole timeline is opt-in.** (Source as D15.) Derived, never declared: a named command's recorded reads and writes; a function commit's union of its commands'; a document publish's diff; the editor's document patch's written addresses. `reads="timeline"` stays the one opt-in (a ripple, "tighten the intro"). **The accepted risk:** a function that reads widely, writes narrowly and does not opt in can land on a head where its premise changed; the rule gate still refuses an invalid result, so what gets through is a valid edit made on slightly old information. The answer is the "who and what" line with one-click undo of an agent's commit, which Plan 76 makes a must (ET-4b).

**Numbering note:** D17, D18 and D19 are labels given here in place of the recommendations' "New" rows (D16 likewise); the decisions are the owner's, the numbers are this pack's.

**D18 — Decided, 18 November 2026: Plan 18 runs agents and packs first, then editor gestures.** (Source as D15.) Phase A (about 18 days; Agent and Runtime only, no App code) starts after this plan's server track and does not wait for R0 or the owner's week; phase B (editor gestures, about 44 days) waits for R0 and the week.

**D19 — Decided, 18 November 2026: the speed target is 300 ms, with no conditional stage.** (Source as D15.) 300 ms at the median from gesture end to accept on Almost Ready, with under 1 s as the first recorded milestone; validating only what a change touches is the plan, not an option. This is [Plan 75's](../75-fast-saving/plan.md) decision, recorded here with the others.

**D5 (Plan 18) — Decided, 18 November 2026: the alternate view is deferred.** (Source as D15.) A pack-op proof replaces it as the proof of extensibility. Recorded in [Plan 18](../18-timeline-editing/inputs.md#owner-decisions).

Decisions table (bold is the recommendation the plan proceeds on):

| ID | Decision | Status |
| --- | --- | --- |
| D9 | Release for the four plans | **Decided: Release 15** (the owner, 18 November 2026) |
| D10 | Corpus data | **Decided (owner, 30 Nov 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):** synthetic documents to the recorded shapes and counts, no owner content; no anonymised export for now |
| D11 | What `stale_head` does | **Decided:** raw patch is moved, rebased and saved (above) |
| D12 | Counts, no clock | **Main-session ruling**; the owner's standing rule |
| D13 | One rule home; one door | **Session ruling** (above) |
| D15 | What a refused change looks like | **Decided:** park it with everything queued behind it; two buttons, Keep mine and Discard |
| D16 | What a clash does | **Decided:** the same as a refusal; never re-applied automatically; cuts automatic re-apply and "delete beats edit" |
| D17 | What an agent's edit relies on | **Decided:** only what its commands read and wrote; the whole timeline is opt-in |
| D18 | Plan 18's order | **Decided:** agents and packs first, editor gestures after |
| D19 | Speed target | **Decided:** 300 ms, no conditional stage |
| D5 | The alternate view (Plan 18) | **Decided:** deferred; a pack-op proof replaces it |

Plan 18 keeps D1 to D8 (D4, the release for phase 1, now reads "the release after this plan's").

## Source identities

The following Release 15 register is historical, not a live base or current writer grant. See the [Release 17 early bases](#release-17-early-bases) and [mapping](evidence/r17-0-proof-mapping.md).

| Repository | Starting branch + SHA | Retained work / donor SHAs / unpublished changes | Verified predecessor output | Candidate branch | Intended destination |
|---|---|---|---|---|---|
| astrid-app | TBD: `release/15/main` | Merged on Release 14 (also `release/14/save-recovery-2`, Runtime #62 and #65): N2 to N4, N6 to N9, N12 (App #299 to #300), `release/14/save-recovery`, `rejected-discharge` (`88045a78c`, astrid-app #295), `save-rejections` (#720, `ba20e7da`, merged), `drop-placement`; the model-test seed | N1 to N12 and the seed on `release/14/main` | `release/15/plan-63` | `release/15/main` |
| astrid-agent | TBD: `release/15/main` | `release/14/legacy-probes`, `commit-loads`, `edit-refusals` (#842, `d5f90a4b`), #393 (merged `b126d7482`), the `_reference_basis` fix | the uniform baseline rule (#842) | `release/15/plan-63` | `release/15/main` |
| astrid-runtime | TBD: `release/15/main` | `release/14/commit-cost` (cut from `519b404`), N1 (#61), N5, N10, N11 (`release/14/transport`) | N1, N5, N10, N11 | `release/15/plan-63` | `release/15/main` |
| astrid-dev | `origin/main` | this pack | None | `plan/63-dependable-saving` | `main` by the scope PR |

Release 14 fix branches, as recorded on 18 November (identities to be recorded at CC-5a; none is a retained donor until merged; the rejected-discharge PR is #295 in the plan's earlier table and #294 in its earlier source list, same SHA `88045a78c`, and CC-1 settles which):

| Repository | Branch or PR | What it carries (intent, per Rev 2) |
| --- | --- | --- |
| astrid-runtime | `release/14/commit-cost` (cut from `519b404`) | CAS verify-once by file identity; trust survives memo clears; "inputs changed" as `head_busy`, the one refusal a client retries, with the moved component logged |
| astrid-agent | `release/14/legacy-probes` (cut from `b126d7482`) | one collect pass on base and candidate judged by `split_findings` (only if a differential against the old probe holds on every corpus head, else the probe stays and the difference goes to the owner); unsupported declarations signed by value; the `gap_after_s` probe test |
| astrid-agent | `release/14/commit-loads` (cut from `b126d7482`) | verified document memoised per commit; reserved identities per accepted revision |
| astrid-agent | #393, merged `b126d7482` | an incomplete catalog association judged only when a change introduces or touches it (the reader side) |
| astrid-app | `release/14/rejected-discharge` (cut from `a4f765fbb`) | `stale_head` takes the conflict and rebase path; both conflict buttons discharge a rejected change through the local save session, including after a reload, when the rejected entry's base is gone and when several owners have retained work |
| astrid-app | `release/14/drop-placement` (into plan-59) | the drop guard's OR-chain split into named reasons; it refuses only when the target is really gone |
| astrid-app | `release/14/save-rejections` (#720, `ba20e7da`, merged) | a permanently rejected save (413) is not retried forever; a banner and a discard for `too_large` |
| astrid-agent | `release/14/edit-refusals` (#842, `d5f90a4b`) | the uniform baseline rule, one helper called by every rule |

## References

- Plan 18: [plan](../18-timeline-editing/plan.md), [tasks](../18-timeline-editing/tasks.md), [inputs](../18-timeline-editing/inputs.md); Phase 0 lived there until 18 November 2026.
- Plans: [64 Fast saving](../75-fast-saving/plan.md), [65 Editing together](../76-editing-together/plan.md), [18 Extensible editing](../18-timeline-editing/plan.md). Issues: [#732](https://github.com/banodoco/astrid-dev/issues/732), [#847](https://github.com/banodoco/astrid-dev/issues/847), [#720](https://github.com/banodoco/astrid-dev/issues/720), [#745](https://github.com/banodoco/astrid-dev/issues/745), [#769](https://github.com/banodoco/astrid-dev/issues/769), [#838](https://github.com/banodoco/astrid-dev/issues/838), [#839](https://github.com/banodoco/astrid-dev/issues/839), [#842](https://github.com/banodoco/astrid-dev/issues/842), [#852](https://github.com/banodoco/astrid-dev/issues/852).
- Principle: [Plan 54](../54-warm-latency/plan.md) "Verify at a trust boundary once"; writer-side lesson: [Plan 59 handover](../59-into-the-minkhole-proof-point/handover.md).
- Release 14: [`releases/14.md`](../../releases/14.md); gap: [F-001](../../vision/gaps/F-001-platform-reliability.md).
- Reviews and profiles of 17 and 18 November (the save-failures evidence pack, the save-category design, the stability sequencing, the Release 14 commit profile, the Opus Phase 0 review): held by the Release 14 Lead; their findings are summarised above.

## Plan 77 evidence for CC-5

The reduced Round 5 move entered Saving at 0.421 s and showed an unconfirmed result at 30.960 s with Try again and Discard. The recorder saw no scoped POST before public verification. Immediate reads failed, and independent postflight recovered exact v30. Round 2 had a separate unconfirmed editor outcome followed by a single accepted late write. The CC-5 browser measure should observe durable local queue ownership, first dispatch, the authoritative receipt and the Saved transition separately, and distinguish the two outcomes. [Plan 77 Round 5 and loop closure](../77-saving-holds-on-a-heavy-timeline/rounds.md#round-5--22-november-2026-blocked-save-at-the-round-cap)

## Proposed Release 16 reconciliation — 25 November 2026

Draft pending independent review and owner scope agreement; preserve existing task progress and accepted decisions. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

Historical proposal: retain D12/D15/D16 keep/park/discard intent. D-SYN-2 below records the speed-gate decision. The owner's accepted D17 risk remains: narrow reads rely on actual reads/writes and the whole timeline is opt-in; its R16 timing is a pending decision, and ET-1 must not land without the ET-4b inverse safety valve. Explicitly separate forward emitted shape from historical read/inverse compatibility, same actor from same writer, and durable local capture from authoritative Saved receipt. Preserve all existing accepted constraints.

**D-SYN-2 — superseded:** the 2 s / 4 s speed gate moves to Plan 75 (decision 5 above).

## Release 17 issue evidence

- [Saving and OpenShell sense check and Lead disposition](../../releases/17/evidence/scoping/2026-12-02-sense-check-saving-openshell-astra.md).

- [#966](https://github.com/banodoco/astrid-dev/issues/966): DS-1 ports #363 and verifies that an edit after “Saved” does not remain an unpublished draft. Prior branch evidence is not live-editor verification (owner, 2 Dec 2026).

## Release 17 early bases

Resolved from each repository's current `release/16/main` through GitHub on 3 Dec 2026; these are source observations, not proof of an installed or coordinated candidate. Dev task base: `7a18b332c0a756711b95bb9f8326c49005952969`. The manager cuts/records each affected product branch when needed, not this author; do not make a branch in Runtime merely because its evidence is consumed. The branch joins R16 forward as it moves, then R17 main at R16 Final; repeat relevant focused proof and record exact new source/pin identities.

| Repository | Observed `release/16/main` head | Plan branch / responsibility |
| --- | --- | --- |
| astrid-app | [`5aeb9dfb878a3b65955192d4dadf6ffc737c4f34`](https://github.com/banodoco/astrid-app/commit/5aeb9dfb878a3b65955192d4dadf6ffc737c4f34) | `release/17/plan-63` — DS/US, retained lint and App sweep |
| astrid-agent | [`33671fda8d970441fdf575be5f3cc40e50ab42a7`](https://github.com/banodoco/astrid-agent/commit/33671fda8d970441fdf575be5f3cc40e50ab42a7) | `release/17/plan-63` for retained corpus/guidance/sweep only; Plan 121 owns moved outcome/writer/auth/inverse implementation |
| astrid-runtime | [`6312cb56f92127f799df59095edc6c462f205239`](https://github.com/banodoco/astrid-runtime/commit/6312cb56f92127f799df59095edc6c462f205239) | `release/17/plan-63` only if retained sweep/approved demonstrated repair needs a branch; consume Plan 121 producer/contract/inverse evidence with no competing writer |

[R17-0 proof mapping](evidence/r17-0-proof-mapping.md) names the donor and existing proof inputs, CE-FINAL's stale/current selectors and residual cases, and final R0 gate. No product case passed by source inspection. The manager ran the local planning check at `91330eb2e0c1366f1c9f397dc12e27949c1e3a20` (exit 0; `git diff --check` clean), recorded on [#2692](https://github.com/banodoco/astrid-dev/issues/2692#issuecomment-7368468083). See the mapping's verification boundary for the exact-head recheck requirement after this documentation follow-up; no product tests were run.
