# Sense check: Plan 125, element runtime adapters (Release 17 stage 1)

**Question.** Are the scope, approach and sequencing of Plan 125 sound? In particular, is Release 17 stage 1 the right shape, given how the Release 17 Lead placed it ([#2696 comment 7450117105](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7450117105), item 5: stage 1 only, marked stage 1; the PR follows #741; the gate is no new failing test ids in full CI; later stages go to Release 18)?

**Commits reviewed.**
- Plan: astrid-dev `claude/element-runtime-adapters-plan` at `535a445cdd52a6e6daceb11edf029eb0a9de823b`, against `origin/main` (`git diff origin/main...535a445cd`: `plans/125-element-runtime-adapters/{plan,inputs,tasks}.md`, `plans/index.md`, `plans/priority.md`, `releases/17.md`).
- Stage 1 implementation: astrid-agent PR [#745](https://github.com/banodoco/astrid-agent/pull/745). Head `release/17/plan-125` at `d008045f720acab92d956c6ff2a0ffa8c606c9d0`. Base `release/17/main` at `3280b4d652d3842ea8ba9bd2c7548d06dbfa2a46`.
- First real user: astrid-marketing `994305d`, `resources/video`. Seven elements declare `runtime.adapter: python`: chat-handoff, chat-popup, opening-performance, org-chart, player-zoom, shot-insert and shot-route.

**Not available.** The design note `renderer-adapters-design.md` and the contract note `adapter-contract.md` (inputs.md:58-59) are scratchpad files and are in no repository. I judged them from the plan's own summary, and the contract from the code at `d008045f7`.

**What I ran (read-only).**
- `tests/packs/rendering/test_python_element_adapter.py` at `d008045f7`: 32 passed.
- `tests/core/rendering/test_production_callers.py`: the inherited failure lists only two files that the PR does not change (`astrid/installer/backend.py:884` and `astrid/core/pack/entrypoint.py:5`). No new violation hides inside the inherited failing id.
- A scratch probe for finding 5. It is described there.

## Verdict: **HOLD**

The approach is sound, and stage 1 is the right shape. It adds one adapter dispatch inside the existing FFmpeg element pass, reuses the same window cache and compositor, and has a real first user.

Two findings block, and both are record fixes:
- the plan still claims all four stages for Release 17, against the Lead's placement;
- no agreed review covers the part that ships in Release 17.

The other findings are non-blocking. Most are corrections that the stage 1 card or #745 should take before stage 1 closes.

## Findings

### 1. The plan claims all four stages for Release 17; the Lead placed stage 1 only. Blocking

**What is wrong.** Several places still say all four stages are in Release 17:
- `plan.md:11`, the Estimate: "all in Release 17".
- `plan.md:21`, the outcome, which covers all stages.
- `inputs.md:7`, the Scope decision: "all four stages, is in Release 17 … the design note's suggested split of stages 2 to 4 into Release 18 is superseded".
- `inputs.md:25`, D1.
- `tasks.md:14`, the EA-4 Progress: "in Release 17 (D1)".

The Included line at `releases/17.md:48` is not marked stage 1. It describes the whole project, including "pack-contributed adapters such as Blender" and "automatically rendered proxies".

The `plans/index.md` row the PR adds has a different Estimate from `plan.md:11`: "stage 4 after the Release 17 cut, not yet estimated". `plan.md:15` also says the catalog need not be committed.

The Lead's item 5 says: "Plan 125, stage 1 only … marked stage 1 … Later stages go to R18."

**Impact.** By approving #3028, the owner would approve a Release 17 membership line that promises proxies, transparency and pack adapters, which the release will not ship. The release-carry view (`releases/17.md`, "Moved out") would not show stages 2 to 4 as moved. D1 records the owner's "all of this in release 17", and the record never shows the Lead narrowing it or the owner accepting that.

**Smallest fix.**
- Keep D1 as the owner's words. Add a D4: "Release placement narrowed: stage 1 (EA-1) in Release 17; stages 2–4 in Release 18 (release-17-lead, 6 Dec 2026, #2696 comment 7450117105); the owner confirms by approving #3028". Put `Owner decision needed` in #3028.
- Rewrite `plan.md:11` and `inputs.md:7` to match D4.
- Change `releases/17.md:48` to begin "Plan 125, **stage 1 (EA-1) only**; stages 2–4 in Release 18", and describe only the Python adapter for final renders.
- Start the Progress cells of EA-2, EA-3 and EA-4 with `moved to Release 18 (Lead, 6 Dec 2026, <comment url>)`, so the carry view lists them.
- Drop the `plans/index.md` hunk, or make it match `plan.md`.

### 2. No agreed review covers what Release 17 ships. Blocking

**What is wrong.**
- `inputs.md:17` and `tasks.md:15-16` leave RS1 and R "recommended, not yet agreed".
- RS1 is placed "after the stage 1 adapter contract", to protect stages 2 to 4. R runs on "all other tasks", which now means after stage 4 in Release 18.
- #745 is open into `release/17/main`. The Lead's landing gate is only by-id full CI.

**Impact.** Stage 1 adds a product contract: a new `element.yaml` runtime block, and running pack Python in an unsandboxed subprocess. The run contract's review section names exactly this kind of change as a review stop. As the plan stands, Release 17 would publish the contract with no independent review, and the plan cannot pass `plan ready` (`inputs.md:21`).

**Smallest fix.** Record the agreed budget, still two rounds in total, which suits cross-repository work:
- RS1, at most 1 round, on #745's integrated result in `release/17/main`, before the Release 17 candidate. It also serves as Release 17's review of the stage 1 slice.
- R, at most 1 round, after the Release 18 stages.

The Lead or the owner agrees the budget in #3028.

### 3. The source identities are stale. Non-blocking

**What is wrong.**
- `plan.md:73`, `inputs.md:9`, `inputs.md:51-52`, `tasks.md:5` and `tasks.md:11` name `release/17/element-runtime-adapters` as the stage 1 branch. They also say `release/17/main` "is not yet cut" and the base "is pinned when it is".
- In fact, stage 1 lands through `release/17/plan-125`, cut at `3280b4d65` after #741 merged (`releases/17.md:287`, commit `535a445cd`), as PR #745 at `d008045f7`.
- `tasks.md:11` still says "no manager claimed; Release 17 line pending".

**Impact.** A manager or reviewer pins the wrong branch, or no base at all.

**Smallest fix.** Replace these with: PR #745, head `d008045f7`, base `3280b4d65`, landing gate by-id full CI against the Lead's base run, and the inherited `test_production_callers` id.

### 4. Stage 1 has no fixed acceptance criteria or test inventory. Non-blocking

**What is wrong.**
- `plan.md:77` and `tasks.md:11` say "comparison criteria fixed in the stage 1 card at dispatch".
- `tasks.md:5` says the "test inventory is to be named at dispatch".
- Stage 1 was built without that card. #745 reports these measurements, but no threshold was fixed beforehand:
  - the whole 122 s film, not only the opening;
  - frame count equal to v40;
  - audio identical to v40;
  - Python scenes at 39–46 dB PSNR against v40's lossy encodes;
  - a cached re-render whose video stream is identical.

**Impact.** "Compared with v40" with no criterion accepts any result, so RS1 has nothing to judge against.

**Smallest fix.** Write the criteria into EA-1 now, from the measured evidence. For example:
- frame count and audio identical to v40;
- every Python scene at 35 dB PSNR or better against v40;
- a cached re-render with an identical video stream.

Name the inventory: `tests/packs/rendering/test_python_element_adapter.py`, `tests/packs/test_pack_imports_review.py`, `tests/packs/rendering/test_ffmpeg_elements.py`, `test_ffmpeg_layers.py` and `test_ffmpeg_support.py`.

### 5. Clips of different adapters that overlap on one track pass support, then fail the render without naming the clips. Non-blocking

**What is wrong.**
- `elements.py` (`element_windows`, diff hunk at line 82) groups windows per track and per adapter. A Remotion clip and a Python clip that overlap on one track therefore become two overlapping media clips.
- `support.py:565-580` still accepts overlapping element clips on a track, on the assumption that "one window renders them together".
- Probe: a scratch test reused the module's fixtures with a Remotion `chapter-card` at 1–3 s and a Python `py-square` at 2–3 s, both on `titles`. `support()` returned `supported=True` with no reasons. `_protocol_render` then raised `RendererUnsupportedError: FFmpeg does not support the timeline after its element pass`.
- `plan.md:63` lists this as an unknown, and stage 1 does not resolve it.

**Impact.** A creator is told the timeline is renderable. The render then fails with a message that names neither clip, which breaks the plan's own rule (`plan.md:77`) that failures name the clip and element.

**Smallest fix.** In #745, make `support()` refuse a Remotion clip and a Python clip that overlap on one track, naming both and suggesting another track. Add one test.

### 6. Through the host, a Python-only timeline still waits on Remotion validation, and routing can send Python elements to whole-timeline Remotion. Non-blocking

**What is wrong.**
- `astrid/core/execution/host_render_support.py:124-145`: `_remotion_selected` returns True for `rendering.ffmpeg` whenever `element_clips()` finds any element clip, Python ones included.
- `generic_host.py:9771` then calls `ensure_remotion_validation()`.
- Separately, `astrid/core/rendering/routing.py:47-60` sends the whole timeline to Remotion when any reason other than an element exists. Remotion cannot draw Python elements: #745's `_effect_registry.py` change leaves them out of the Remotion registry.
- `plan.md:77` claims "a timeline with only Python elements renders without Remotion". The proof (`test_python_only_timeline_renders_through_ffmpeg_without_remotion`) is at backend level only, with Remotion monkeypatched.

**Impact.** On a host whose deferred Remotion validation fails, a Python-only render fails for a Remotion reason. A mixed timeline that needs whole-timeline Remotion fails with an unregistered-element error, not a clear refusal.

**Smallest fix.** In #745, have `_has_element_clips` count only clips whose adapter is Remotion, through `elements.clip_adapter`. Have `choose_renderer` never pick whole-timeline Remotion when a Python element is present, and return FFmpeg with its reasons instead. Add one host-level test. If that does not fit, narrow `plan.md:77` to "the FFmpeg backend does not need Remotion".

### 7. The cache identity and the "digests are verified" constraint do not match what the first user depends on. Non-blocking

**What is wrong.**
- `python_adapter.py:82-122` keys a Python element by:
  - its own directory;
  - every `.py` file in the pack;
  - the runtime block;
  - the *declared* `sourceClosureSha256`, read as a string and never recomputed.
- `plan.md:59` and `tasks.md:20` say content digests are verified and that `sourceClosureSha256` covers the entry and its imports.
- The marketing elements depend on more than that:
  - Node planners `.mjs` (`rendering/python/chat_handoff.py:39`, `render_composition.py:9`, reached by opening-performance through `render_camera_performance.py:6,16`);
  - another element's assets directory (`render_composition.py:8`);
  - environment variables (`quadtree_drift.py:13-14,30-31`, used by org-chart and opening);
  - system fonts at fixed Linux paths (`fx.py:11`, `opening.py:24`).
- The `.mjs` files are covered only through the pack's own `tests/video/tools/source_closure.py`, and only when the author remembers to rerun it.
- The child inherits the worker's environment: `Popen` at `python_adapter.py:302` has no `env=`.
- `runtime_problem()` checks neither Node nor the pack's Python requirements.

**Impact.**
- If a `.mjs` file changes and the closure is not regenerated, Astrid serves stale cached windows.
- Output that depends on the environment is cached under one key.
- The same pack fails on macOS or Windows because of the fonts.
- These failures are silent in the first case and late in the others.

**Smallest fix.**
- State the v1 cache identity and its limits in the contract (`plan.md:71`, `inputs.md:53`).
- Have the host digest every non-asset code file of the pack (`.py`, `.mjs`, `.js`, `.json` specs), not only `.py`, or verify the declared closure itself.
- Pass the child a fixed environment.
- State in the contract that entries must not read the environment, system fonts or files outside their declared resources.
- File the font and Node portability fixes against the marketing pack.

### 8. Stage 1 changes more than the plan says. Non-blocking

**What is wrong.** #745 also changes the following, none of which `plan.md`, `tasks.md:11` or `tasks.md:18-26` mention:
- **Colour on every layered render.** `command.py` adds an explicit BT.709 limited-range conversion `_RGB_TO_TV_709` to every layered-spine render, not only element ones (diff around `command.py:321` and `command.py:383`). This changes the pixels of existing multi-track renders. It is a real fix: the old output was BT.601 under BT.709 tags.
- **Element windows over black.** Any element window now forces the layered path over black. That is part of EA-3's "base track over black" (`tasks.md:13`).
- **Pack import checker.** `astrid/pack_imports.py` changes how the checker classifies imports. Folders directly under `astrid/packs` are no longer treated as installed host packages, and `cv2` accepts any OpenCV distribution.
- **A second mode.** The schema accepts `mode: frame` as well as `sequence`. The plan's contract has `sequence` only (`plan.md:71`, `inputs.md:53`).
- **A timeout.** `ASTRID_PYTHON_ADAPTER_TIMEOUT`, default 600 s per window.
- **Catalog preview.** The catalog reports preview as `blocked`, not "proxy" as `tasks.md:11,25` say. The descriptor has no "proxy" value.

**Impact.**
- A colour change to all layered renders ships unseen under an element-adapter plan, and Plan 87's real-render regression gate is not told about it.
- The contract text and the code disagree.
- EA-3's remaining scope is overstated.

**Smallest fix.**
- Record each item in EA-1's Progress and in the contract summary: `mode: sequence | frame`, the timeout and preview `blocked`.
- Point Plan 87's manager at the colour change.
- Shrink EA-3 to what is left (see finding 9).

### 9. Stage 3 and stage 4 should be simplified before Release 18. Non-blocking

**What is wrong.**
- `plan.md:52` says stage 3 "can run in parallel with stage 1 after the alpha fix". Stage 3 *is* the alpha fix, so the sentence is circular, and `tasks.md:13` says it is independent.
- After #745, what remains of EA-3 is:
  - alpha for media clips on the base track;
  - the alpha fixtures;
  - Chrome and Safari playback of the proxy format.
  That is the proxy-format decision stage 2 needs.
- Stage 4 also carries "AI generation re-run only by explicit action" (`plan.md:83`, `tasks.md:14`). That belongs to Plan 32 and to astrid-agent's `ephemeral-derived-artifact-lifecycle-plan.md`, not to element adapters. Blender is named as stage 4's first adapter, but no user is named.

**Impact.** Three Release 18 stages where two would do, and scope that overlaps other owners.

**Smallest fix.**
- Fold EA-3's remainder into EA-2, as its first step: choose the proxy format with alpha playback proved in Chrome and Safari.
- Drop the generation re-run from EA-4 and leave it with Plan 32.
- Have Release 18 re-confirm EA-4 only once a named pack needs it.

### 10. The relationship with Plan 11 is now settled by evidence. Non-blocking

**What is wrong.** `inputs.md:30` and `plan.md:40` leave "this plan answers Plan 11 step 0" as a recommendation. Stage 1 now shows that an installed pack's code can draw element frames in the final render, though not as a whole-timeline renderer. Plan 11 is in Release 18 (`releases/17.md:196`), and so are stages 2 to 4 of this plan.

**Impact.** Two Release 18 plans may each try to answer how a pack contributes a renderer.

**Smallest fix.** Note in Plan 125 and Plan 11 that step 0 is answered for element-level renderers by #745. Have the Release 18 planning decide together whether three.js becomes an element adapter, the EA-4 route, or keeps Plan 11's own host.

### 11. What creators get in Release 17 is not stated. Non-blocking

**What is wrong.**
- In Release 17, Python elements render only in the final render. The catalog reports `preview: blocked` and `browserExport: blocked`, so the editor shows no live picture for them.
- The plan's preview-equals-export rule (Plans 69 and 87, RN-5b, and D2) assumes stage 2's proxies, which are now in Release 18.
- Pack `python_requirements` are checked against Astrid's own interpreter but never installed. The first user's Pillow, numpy and OpenCV are present only because Astrid already bundles them (`pyproject.toml:14,21`).

**Impact.**
- Creators and weaker agents will see placeholders and not know whether that is expected.
- A pack that needs another Python package fails at render time, with the import error naming the clip, and no recovery path is described.

**Smallest fix.** Add a "Release 17 behaviour" paragraph to the plan:
- Python elements are export-only until stage 2.
- What the editor shows for them.
- Entries may import only packages Astrid's interpreter already has.
- What a failure message looks like, and that `ASTRID_PYTHON_ADAPTER_TIMEOUT` raises the per-window limit.

Have the owner acknowledge the temporary exception to preview-equals-export in #3028.

### 12. The plan's main sources are not in any repository. Non-blocking

**What is wrong.** `inputs.md:9,53,58-59` cite `renderer-adapters-design.md` and `adapter-contract.md` as scratchpad files. `tasks.md:28` says the file paths were "not re-checked at a pinned revision".

**Impact.** Reviewers cannot check the rejected alternatives, such as whole-timeline renderers, or the contract.

**Smallest fix.**
- Land both notes under `plans/125-element-runtime-adapters/evidence/`, or cite the contract as the `python_adapter.py` docstring at `d008045f7`.
- Re-pin the paths at `d008045f7`.

### 13. One failure is reported against the wrong component. Non-blocking

**What is wrong.** At `python_adapter.py:339-349`, when ffmpeg exits early (`BrokenPipeError`), the loop breaks. It then reads one more byte from each child, finds it, and reports that the *element* "produced more frames than requested". The real ffmpeg failure is in `ffmpeg.stderr.txt`.

**Impact.** A misleading message sends recovery to the pack author instead of to the encoder.

**Smallest fix.** On `BrokenPipeError`, wait for the encoder and raise the ffmpeg failure with the tail of its log before checking the children.

## Coverage of the workstream questions

- **Necessity.** Stage 1 is needed. The owner asked for it directly. It has a real user: seven Python elements, and eight Python clips in the 122 s Minkhole film, rendered through Astrid. Pre-rendering those scenes to media would lose parameter editing and the shared cache. Stages 2 to 4 should be re-confirmed in Release 18 (findings 9 and 10).
- **Ownership.** Placing the dispatch in the element pass from fix #3004/#741 is right. The overlaps are:
  - Plan 11, step 0 (finding 10);
  - Plan 32 and the lifecycle design, for the generation re-run (finding 9);
  - Plan 87, for the colour change (finding 8).
- **Simplicity.** One dispatch, one cache and one compositor is the smallest sound approach. `mode: frame` is extra surface, but tested. Stage 3 should be folded into stage 2 (finding 9).
- **Experience and cost.** Failures name the clip and element with a stderr tail, which is good. What Release 17 shows, the dependency rules and the recovery steps are not stated (finding 11). The misleading encoder message is finding 13.
- **Correctness.** Findings 5, 6, 7 and 13. Consent: the Python entry runs unsandboxed with the worker's environment. This fits the plan's stated rule (installed packs, trusted code, Plan 78). The plan should still say whether Python elements may come from project-pack snapshots carried by a timeline. Today `stage_project_elements` requires a compiled component, which a Python element does not have.
- **Sequencing.** "#741, then #745, then by-id full CI" is real and already holds: #741 is merged, and #745 is cut after it. RS1 needs to sit before the Release 17 candidate (finding 2). Stages 2 to 4 in Release 18 after RS1 is sound.
- **Reviews.** Two rounds in total (RS1 at most 1, R at most 1) suits cross-repository work, and neither is attached merely because a card is hard. The only gap is that neither round is agreed or placed for the Release 17 slice (finding 2).

## Outcomes (requester)

Recorded by the plan's requester (session `session_011EzfVz1fxxQPePJoDyr17s`), 6 Dec 2026, after checking each finding's facts against the files and against astrid-agent `d008045f7`. The HOLD's fixes go to a fresh session for re-check, as the workstream requires.

| # | Blocking | Outcome |
|---|---|---|
| 1 | yes | **Adopted.** [inputs.md](../inputs.md) adds D4 (stage 1 only in Release 17, stages 2 to 4 in Release 18, by the Lead's placement) and marks D1's release part superseded. The [tasks](../tasks.md) rows for stages 2 to 4 say "moved to Release 18" after their ids, and their Progress cells carry the `Release 18 (Lead, 6 Dec 2026; continue fresh)` row marker, so the release pages list them as moved. The inputs' Release 17 membership shows the Included line as it now is. The `releases/17.md` Included line now describes stage 1 only. The estimate in [plan.md](../plan.md) follows. `plans/index.md` regenerates from plan.md on `main`. The owner confirms or widens D4 by approving astrid-dev#3028. |
| 2 | yes | **Adopted, and agreed by the Release 17 Lead** ([ruling, item 3](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7456614711)). RS1 (at most 1 round, on astrid-agent#745's integrated stage 1 contract, inside `release/17/main`, before the Release 17 candidate) and R (at most 1 round, after the Release 18 stages) are written into [tasks](../tasks.md) and the inputs' Review rounds field. Only the Lead or owner can agree a review budget; the request is [astrid-dev#2696, comment 7456249184](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7456249184). |
| 3 | no | **Adopted.** The plan, the tasks' test inventory and the source identities name `release/17/plan-125`, cut at `3280b4d6`, landing by astrid-agent#745. |
| 4 | no | **Adopted in part.** The tasks now name the focused tests (`tests/packs/rendering/test_python_element_adapter.py` and the FFmpeg element-pass tests). Numeric pass criteria (frame count, audio, PSNR, a cached re-render) go into EA-1's card when RS1 is agreed, from #745's measurements. |
| 5 | no | **Carried into RS1.** A starting candidate for RS1 (mixed Remotion and Python windows on one track: support check passes, render fails with an unnamed clip). |
| 6 | no | **Carried into RS1.** A starting candidate: the "renders without Remotion" claim is proven at the FFmpeg backend level only. |
| 7 | no | **Carried into RS1.** A starting candidate: the cache key does not cover the marketing elements' `.mjs` planners, environment variables, system fonts or another element's assets, and the declared `sourceClosureSha256` is trusted. |
| 8 | no | **Recorded.** #745's extra scope (the BT.709 colour fix, part of EA-3's base-over-black work, the pack import checker, `mode: frame`, the per-window timeout, preview reported `blocked`) is named in the RS1 row for its review, EA-3's Progress notes the base-over-black part, the host contract notes `mode: frame` and the timeout, and the BT.709 change is flagged to Plan 87 in [the same #2696 comment](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7456249184). |
| 9 | no | **Left to Release 18 planning.** Folding stage 3 into stage 2, moving the AI-generation re-run to Plan 32 and re-confirming stage 4 against a named pack are decided when stages 2 to 4 are planned for Release 18. |
| 10 | no | **Left to the Lead and owner.** Plan 11's step 0 and stages 2 to 4 are both in Release 18 and should be planned together; this stays a recommendation (D3). |
| 11 | no | **Adopted.** [plan.md](../plan.md) states what creators get in Release 17 (final render only, preview `blocked` until stage 2, no installed pack requirements, so elements import only what Astrid's Python has); the stage 1 card says `blocked`, not "proxy". The owner acknowledges the temporary preview gap by approving the Included line. |
| 12 | no | **Adopted.** Prior art and the source identities cite the stage 1 code at astrid-agent `d008045f7` and #745 as the authoritative source. The scratch design and contract notes stay listed, marked as not in any repository and superseded by the code. |
| 13 | no | **Carried into RS1.** A starting candidate: an early ffmpeg exit is reported as the element producing too many frames. |

## Re-check of the HOLD (fresh session)

A fresh session re-checked the fixes at `b2f436fe1` and returned HOLD on three record gaps: the stage 2 to 4 Progress cells lacked the Release 18 row marker, the #3028 description still described the old placement, and the review-budget request outcome 2 relied on was not yet posted. It also named four non-blocking gaps (the stage 1 card said "proxy", outcomes 8 and 12 overstated what was recorded, EA-1's Progress was stale, and the Python environment was understated). All seven are fixed in the commit that follows `b2f436fe1`: the Progress cells carry the marker and EA-1's names #745; the #3028 description names D4 and the preview gap; [the request](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7456249184) is posted and linked; outcomes 8, 11 and 12 above are corrected.

## Second re-check (fresh session)

A second fresh session re-checked the fixes at `c3fd81560` against `b2f436fe1` and returned **ACCEPT**: the Release 18 row markers, the #3028 description and the linked review-budget request close the first re-check's three blocking gaps, and `astrid_dev.py check` passes. Its non-blocking findings: the EA-1 task cell still said "proxy" (fixed in the next commit), the inputs' "Who" line still named the Lead as preparing the PR (fixed in the next commit), the #2696 request lists RS1's starting candidates without finding 8's scope (the RS1 row carries it), and row R has no Release 18 marker (it is added once the Lead agrees the budget, since R's placement depends on that agreement).

## Review budget agreed

The Release 17 Lead agreed the budget on 6 Dec 2026 ([ruling, item 3](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7456614711)): RS1 at most 1 round on #745's integrated stage 1 contract before the Release 17 candidate, starting from findings 5, 6, 7 and 13; R at most 1 round after the Release 18 stages. Row R now carries the Release 18 marker. The Lead also asked Plan 87 to account for #745's BT.709 fix in its render-parity proofs.
