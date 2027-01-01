# Release 19 — molten-workspace witness run-sheet (freeze-day, turnkey)

**Lane:** molten-workspace ([#5141](https://github.com/banodoco/astrid-dev/issues/5141)) · [lane brief](../briefs/molten-workspace.md) · **Records only — this page executes nothing.** Every row below is the exact step a freeze-day witness runs; where the evidence does not yet yield an exact command it is marked `TO BE PINNED AT FREEZE` with the file/run it must come from.

## Pinned R19 tuple to run against (verified live on `release/19/main`, 26 Dec 2026)

| Repo | Commit | How it was checked |
| --- | --- | --- |
| astrid-app | `1b0933371dfde9f899fffabe4a9a907bf6dc879b` | `release/19/main` head |
| astrid-agent | `d459c13cbc47864927353b53eda7ad6479a74b9b` | `release/19/main` head |
| astrid-runtime | `fb305cc04af83a9fb90e0a28a985a8c8515f8a5c` | `release/19/main` head |

**Plan 77 SV-2 `head_busy` fix is already present in runtime `fb305cc0`.** SV-2 ("keep the [replay] proof") landed as [astrid-runtime #105](https://github.com/banodoco/astrid-runtime/pull/105), merge `f2da02e1dcf02439ee149f1412310c72aa4bf0bb`; `fb305cc0` is **376 commits ahead of it, 0 behind** (so the fix is an ancestor, not to be overlaid). At `fb305cc0`, `runtime_protocol/timeline_commit_store.py` carries the SV-2 fence: `_same_store_version(..., allow_checkpoint=True)` (WAL/data_version movement with an unchanged head serves the verified result) and the credited-TEMP counter `connection.total_changes - credited` from `_session_replay_changes`. No Runtime overlay step is needed on this tuple — running the proof on `fb305cc0` *is* "the save run's fixed Runtime overlaid".

Evidence base read for this sheet: [Plan 78 live proof](../../../plans/78-live-custom-element-editing/live-proof.md) (RF.1 scope, prompt, fixtures, negatives), [Plan 78 tasks](../../../plans/78-live-custom-element-editing/tasks.md) (row `RF.1`, row `LE-4`, inventory), [final run report](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/report-small.md) and [offline outcome JSON](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/outcome-small1.json), [Plan 24 tasks row `R1.28`](../../../plans/24-liquid-workspace/tasks.md) and [Plan 24 plan](../../../plans/24-liquid-workspace/plan.md).

---

## A. Plan 78 RF.1 — release-freeze live proof

Row `RF.1` defines five sub-checks: (1) live online outcome checks; (2) all LE-4 negatives; (3) the heavy 136-clip fixture run; (4) the 11.0 s still; (5) the chat-agent step, recorded `re-run when Codex returns` and **not substituted**. All five run on the pinned tuple above. Machine-local proof scripts (`/root/codex/le4/…`) are named but are not in the repo; re-create them at freeze from the run report. Repo-resident re-creations of those commands are in [`plans/78-live-custom-element-editing/evidence/rf1-harness/`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/README.md) (harness prep, `PIN AT FREEZE` placeholders); each A row below names its artifact.

### A.0 Shared setup (all of A)

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| A.0a Install the pinned tuple | Runner: [`rf1-harness/preflight.sh`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/preflight.sh). Install: [`rf1-harness/install.sh`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/install.sh) (`--dry-run` first, then `--apply`) — drives astrid-app's committed Linux launcher `scripts/save-loop/start-isolated-linux.sh` at `RF1_APP`, foreground, owning `SL1_SCRATCH=$RF1_STACK`; the run9 machine-local command (`/root/codex/le4/run9/env.sh`) is prior art only | astrid-app `1b09333` + astrid-agent `d459c13` + astrid-runtime `fb305cc0` | A running Runtime and open editor on exactly those three commits, no product branch | PASS = three commits match the tuple and the process stays up through A |
| A.0b Install the motion pack after Runtime start | agent CLI `astrid packs add` (command family from [LE-2](../../../plans/78-live-custom-element-editing/tasks.md); exact args `TO BE PINNED AT FREEZE`) | poms_packs `2379ab54aca522019ff4f869cfdf9375bdb56dfc`, `pack-tree-v1` digest `75234c10217e67ec0f111a4cb6be4a6252e172a9cd382506498d07ce1d241029`, pack `astrid_motion` | Pack resolves with the **same Runtime PID** (no restart); `.group.json` `refresh: null` after the host finishes | PASS = resolution and next commit succeed with the original PID; FAIL = a restart is required |

### A.1 Live online outcome checks

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| A.1 Online outcome | Send the LE-4 prompt below through the **editor chat agent**, then read the open editor and a post-commit live `Timeline.open`/history read. Chat path is the acceptance route; the SDK/CLI path alone is not. Exact CLI/SDK invocation and the page-controller capture route (`/capture?phase=before|after`) are `TO BE PINNED AT FREEZE` from [report-small.md](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/report-small.md) (`/root/codex/le4/run9/small/`) | 40-clip moderate project `le4-small1`, timeline `small1`, seed `txn-1957160531d742acafeaf7b76ea1ccc1` | The open editor shows the committed edit **without a reload**; the post-commit live read succeeds and returns the new history row. The recorded blocker was `head_busy` on 10/10 `Timeline.open` attempts — the SV-2 fix in `fb305cc0` must remove it | PASS = live page reflects the commit, no reload, and post-commit read succeeds; FAIL = any `head_busy` refusal or a reload |

**LE-4 prompt (send verbatim):**

> In the moderate project, make editable copies of the installed AM Type and AM Footage motion elements. Call the copies LE4 Gold and LE4 Cyan, respectively. Give LE4 Gold a gold look (#FFD34E), and give LE4 Cyan a cyan background (#42D9FF).
>
> Use the two copies for the seven existing motion clips in timeline order, alternating Gold, Cyan, Gold, Cyan, Gold, Cyan, Gold. For the Gold clips, set the words to REHEARSAL 1, 3, 5, and 7 respectively, the text size to 120, and the text color to gold (#FFD34E). For the Cyan clips, show the placeholder card with labels REHEARSAL 2, 4, and 6 respectively, and a cyan background (#42D9FF).
>
> In the first shot, add six text titles reading NEW TITLE 1 through NEW TITLE 6. Start them at 10, 12, 14, 16, 18, and 20 seconds within that shot, each lasting 1.5 seconds. Please make all these changes together as one edit, so they appear as one new history entry.

**Seed / receipt / history-row observables (from the accepted run, to be reproduced):** one mixed commit = **one receipt and exactly one new history row equal to the receipt id**; receipt carries **6 commands** (3 `clip.set-element`, 3 `doc.patch`) with refs gold/cyan/gold; admitted refs `le4-gold` `sha256:d8eaaf48…74fb8` and `le4-cyan` `sha256:dcb5e113…6ea`, packId `project_4944f3baaa40481ba360`; accepted head `authoring-parent-revision-6c55dabb…425ad`; the untouched control clip is byte-identical to its seed; one added title `NEW TITLE 1` at 10 s, hold 1.5 s; prior rows still present in order.

**14 offline outcome checks** (recompute from the accepted response + one passing post-commit history read; each must be `true`): `one_new_history_row`, `new_row_is_receipt`, `receipt_ok_and_six_commands`, `receipt_set_element_refs_in_order`, `receipt_set_element_targets`, `refs_admitted_live`, `live_clip_refs`, `live_gold_params`, `live_cyan_params`, `same_clip_ids_and_timing`, `control_unchanged_vs_seed`, `one_title_NEW_TITLE_1_at_10_hold_1_5`, `prior_rows_still_present_in_order`, `history_head_is_receipt_revision`. Source of record: [outcome-small1.json](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/outcome-small1.json) (14 of 14 on the accepted run).

### A.2 All LE-4 negatives

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| A.2 Negatives | Issue each negative against the same stack; the original record is machine-local (`/root/codex/le4/run2/report.md`). Re-run command shape came from the window wrapper `/root/codex/le4/run9/small/window.sh W1-online-outcome bash /root/codex/le4/run9/small/w1-online.sh` — `TO BE PINNED AT FREEZE`, re-created from [report-small.md](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/report-small.md) | 40-clip moderate `le4-small1` (same stack) | Four negatives — **stale head**, **wrong or unadmitted revision**, **failed compile**, **failed commit after good admission** — each reports which step failed and leaves the timeline unchanged (same head; all prior rows retained), and the failed commit leaves a recoverable pending record | PASS = each negative names its failing step and the head/history are unchanged; FAIL = any partial commit, silent success, or lost row |

> Capture the negatives **inside** the pack-host pause window (or after the SV-2 fix removes the need for it): the run9 attempt was denied by the permission system before any window ran, which is why they are unrun. The fixed Runtime in `fb305cc0` is the reason a window should no longer be required for a long read.

### A.3 Heavy 136-clip fixture run

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| A.3 Heavy fixture | Same prompt and path as A.1/A.2, run against the heavy fixture first (row `R1.8`: "heavy fixture first"). Fixture generator [`rf1-harness/fixture-specs/generate-fixtures.py`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/fixture-specs/generate-fixtures.py) (`--fixture heavy --apply --project … --timeline …`); run command `TO BE PINNED AT FREEZE` from [live-proof.md](../../../plans/78-live-custom-element-editing/live-proof.md) §"Sources and fixture" / `/root/codex/le4/run4/fixture/` | 136 clips, 8 shots, ≈479.8 s (vs the 40-clip / 3-shot / ≈149.8 s moderate). Also recorded: throttle test 136 titles 20.675 ms, 0 rediscoveries, one stat per root ([throttle-host.log](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/throttle-host.log)) | On the heavy fixture the mixed commit is accepted as one receipt/one row and the post-commit live read succeeds (no persistent `head_busy`); throttle result comparable to 20.675 ms | PASS = one accepted receipt + one row + successful post-commit read on 136 clips; FAIL = `head_busy`, a per-clip commit, or a rediscovery storm |

### A.4 The 11.0 s still

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| A.4 Still at 11.0 s | Runner: [`rf1-harness/capture-controller.mjs`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/capture-controller.mjs) — `node …/capture-controller.mjs --serve --port $RF1_PORT --root $RF1_RUN` (offline route self-test: `--selftest`, run for you by `rf1-harness/preflight.sh`). It samples the fixed after-list **plus 11.0 s** (`AFTER_SAMPLES_RF1`) and serves `GET /seek?t=<seconds>` on the same page. The page adapter command `RF1_PAGE_CMD` is committed ([`rf1-harness/page-adapter.mjs`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/page-adapter.mjs), `<cmd> marker|seek|still`, offline `--stub` + `--selftest`, and `preflight.sh` drives the controller through it) and so is the page driver behind it ([`rf1-harness/page-driver.mjs`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/page-driver.mjs), the `openPage()` module over the browser's DevTools Protocol, offline `--selftest` + `--stub-server`, run by `preflight.sh` through the adapter); what the freeze day pins is that driver's reach into the open editor page — `RF1_CDP_URL`, `RF1_EDITOR_URL` and the playhead expression `RF1_SEEK_JS` — per [report-small.md](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/report-small.md) §"Visual retakes" (adding a new page breaks the one-page rule; the fix is a capture route on the same page) | 40-clip moderate `le4-small1`, title `NEW TITLE 1` (starts 10 s, hold 1.5 s, 30 fps); text-card entrance 18 frames = 0.6 s (`chunk-BEYNBITW.js:14`) | `NEW TITLE 1` is **fully visible at 11.0 s** on the same open page (run8 `after-11.png` showed this). The 10.5 s still being black is the entrance, not a defect | PASS = the 11.0 s capture shows the title; FAIL = still black at 11.0 s on the same page |

### A.5 Chat-agent step

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| A.5 Chat agent | The LE-4 prompt (A.1) sent through the **editor chat agent** (`AgentChatComposer`), not the SDK/CLI path | 40-clip moderate `le4-small1`, owner Codex login via `CODEX_HOME` | The agent performs the four edits live and delivers the one mixed commit. **Recorded as `re-run when Codex returns` — NOT substituted.** This step is a scheduled re-run of A.1's prompt over the chat path | PASS = chat agent delivers the plan's edits as one commit; FAIL = substituting the SDK/CLI path, or skipping while Codex is unavailable |

---

## B. Plan 24 R1.28 — real-browser decoder/gesture lifetime (deferred to R19 Qualification)

Row `R1.28` is a **blocking review finding**: the cited evidence does not witness the required real-browser behaviour, and the App's shared movement fallback still uses `appendChild` (detaches/re-attaches). It is **declined as a plan row** and routed to **Release 19 Qualification** ([#5141/8029207694](https://github.com/banodoco/astrid-dev/issues/5141#issuecomment-8029207694)); the pins to hand over are astrid-app `release/19/plan-24` @ `842f5dfc0a19dd308c52df16cec400c4fcee3c02` (R19 pinned tuple app `1b09333` is the release head).

**Cited insufficient evidence (do NOT reuse as the witness):** runs `50643736880` (LW-2, deferred browser proof), `50798800500` (RS1.17, mocked `RemotionPreview` with synthetic input), `157086102338`, `157195410945`, `157229970108` (LW-4; two-player test mocks `RemotionPreview` and injects the side panel). Source: [Plan 24 tasks, row R1.28](../../../plans/24-liquid-workspace/tasks.md), [lw-2 file test plan](../../../plans/24-liquid-workspace/evidence/lw-2-file-test-plan.md).

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| B.1 Decoder/gesture lifetime across a move and Full Screen | A fresh real-browser run on the exact corrected installed candidate. Command `TO BE PINNED AT FREEZE` — comes from the R19 qualifier's installed-candidate browser journey; production paths: `src/tools/video-editor/runtime/panelSlotRegistry.ts` (move primitive `placePanelNode`: `moveBefore`, else `appendChild`), `PreviewPanel/useVideoEditorPreviewSurface.tsx`, `RemotionPreview.tsx`, `TimelineEditorShellCore.tsx` | Installed candidate (app pin above) on a bounded existing project, **two real decoding `<video>` players** (no mocked `RemotionPreview`, no injected side panel) | Two live players **keep their decoders and gestures across a move and a Full Screen**; an **active captured pointer gesture** survives the move; the **actual inspector draft** is preserved; timeline scroll/selection/edits survive | PASS = real `<video>` decoders and the captured gesture continue through move + Full Screen; FAIL = media reload, decoder restart, dropped pointer capture, or any proof using a mocked preview/injected panel |
| B.2 `Esc` restores the prior layout | Same installed-candidate browser journey; command `TO BE PINNED AT FREEZE` (source as B.1) | Side-by-side arrangement produced by the human/agent (*"put takes A and B side by side"*, *"show me that full screen"*) | **`Esc` (or "restore prior layout") restores the layout in force before the last arrangement**, and on Full-Screen exit only the siblings that call hid reappear at their prior visibility/size/order; `⌘Z` is untouched | PASS = one-step restore returns the exact prior layout and `⌘Z` history is unchanged; FAIL = restored layout differs, a user-hidden panel reappears, or `⌘Z` is consumed |
| B.3 Side-by-side audio auto-solo | Same installed-candidate browser journey; command `TO BE PINNED AT FREEZE` — production paths `previewPlaybackPreferences.ts:51`, `RemotionPreview.tsx:480-496` | Two or more live players | **Audio auto-solos to the focused player** (only the focused panel is audible; every other live player keeps decoding its frame and its own state); `Space`/`F`/`←/→` route to the **focused** player. App change: astrid-app#501 (`5589edb6`) | PASS = focused player is the only audible one and keys hit it; FAIL = one player deafens or hijacks another |
| B.4 Upgrade/reopen path | Fresh install **and** previous-supported-version upgrade/reopen on the exact corrected installed candidate; command `TO BE PINNED AT FREEZE` | Installed candidate on a lived-in project | Fresh-install and upgrade/reopen results recorded on the bounded project; `moveBefore` **or** the supported fallback exercised, or unsupported movement **explicitly refused before state loss**; failed-mount recovery | PASS = install/upgrade/reopen recorded with pins and results; FAIL = DOM identity asserted in place of browser-media continuity, or a mock count substituted for the witness |

> R1.28's rule: "do not substitute hosted mock counts for this witness." DOM identity alone is explicitly insufficient.

---

## C. D2 fresh-install motion pack — out of this run-sheet's execution scope

| Check | Command | Fixture | Expected observable | Pass/fail |
| --- | --- | --- | --- | --- |
| C.1 D2 | **Not run here.** Tracked at issue [#1525](https://github.com/banodoco/astrid-dev/issues/1525); **not delivered by Plan 78** | A fresh install of the pinned App tuple | A fresh install lists `am-type` and `am-footage` **without a manual pack add** | Out of scope for this run-sheet. Its observable is recorded only; the pin data + validation (`astrid/installer/tools.py:validate_manifest`, App `public/install-manifest.json`) remain, but fresh-install delivery awaits #1525 |

Source: [live-proof.md](../../../plans/78-live-custom-element-editing/live-proof.md) §"D2" and [Plan 78 plan](../../../plans/78-live-custom-element-editing/plan.md).

---

## Checks that are not yet turnkey (must be pinned at freeze)

- **Pinned R19 tuple table (before A.0a)** — re-pin `astrid-app`, `astrid-agent` and `astrid-runtime` in the table above to the exact freeze-day `release/19/main` heads (including R18-published forward-merged content) before executing step A.0a (`#5141/8136739362`).
- **A.0a/A.0b install & pack-add args**, **A.1/A.2 chat invocation**, **A.3 heavy-fixture run command**, **A.5 chat run** — machine-local (`/root/codex/le4/…`), not in the repo; re-create from [report-small.md](../../../plans/78-live-custom-element-editing/evidence/live-proof-final/report-small.md) and [live-proof.md](../../../plans/78-live-custom-element-editing/live-proof.md). **A.4's route is no longer on this list:** the controller, its page adapter *and* the `openPage()` page driver behind them ([`rf1-harness/page-driver.mjs`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/page-driver.mjs)) are committed and offline self-tested together; only the driver's reach into the open editor page (`RF1_CDP_URL`, `RF1_EDITOR_URL`, `RF1_SEEK_JS`) is re-pinned at freeze.
- **B.1–B.4** — the R19 qualifier's installed-candidate browser journey command is not yet written down; pin from the qualification record before freeze.
- **A.0–A.5 artifacts (repo-resident)** — the machine-local commands above are re-created as runnable artifacts in [`plans/78-live-custom-element-editing/evidence/rf1-harness/`](../../../plans/78-live-custom-element-editing/evidence/rf1-harness/README.md) (owner `molten-workspace-orchestrator`, `R19-MW-RF1-HARNESS-OWNER`); pin every `PIN AT FREEZE` value on freeze day before any row runs.
