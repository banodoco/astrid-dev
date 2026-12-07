# Sense check outcomes — Plan 128

The full record of how each finding was handled, moved here from `inputs.md` on 7 Dec 2026 so the plan stays short. Card numbers are those of the plan at the time of each round; the final elegance review renumbered the cards (see [inputs](../inputs.md)).

**Challenge:** Done — accepted on the seventh fresh re-check, 7 Dec 2026. The first [sense check](2026-12-07-sense-check.md) by Codex on 7 Dec 2026: **HOLD**, 25 findings, run on the earlier, larger draft. Each finding was checked against the source and weighed; outcomes:
1. Default routing already exists. *Adopted:* routing keeps `choose_renderer`; owned clip types count as supported (CR-3).
2. Fallback needs positive support. *Adopted:* a timeline no backend fully supports is refused, naming the clip, renderer and recovery (CR-3). The world-only exception was later superseded by D2 (CR-9).
3. Entry points differ. *Adopted:* CR-3 names the CLI, host, export task and app gate, each keeping its own selector rules.
4. Audio mix is optional. *Adopted, then superseded by the owner's D3:* the mix is in this plan (CR-8).
5. A relation cannot point at a clip. *Adopted:* CR-2 proves storage and lookup before RS1, with relations used only if they fit.
6. Window and clip disagree. *Adopted:* copies come from single-clip renders only (CR-4).
7. Key underspecified. *Adopted:* the agent computes one render identity from the resolved snapshot; CR-2 records how the app learns it.
8. No atomicity or recovery. *Simplified:* exports no longer write copies; the clip render keeps the last good copy on failure and returns an existing copy on a match (CR-4). Retention of old copies moves with EA-2.
9. The world is the wrong fixture. *Adopted:* the world stays live; the Python element is the rendered clip.
10. App prior art narrower. *Adopted:* prior art corrected; CR-5 works at the per-clip dispatch and leaves disabled and unknown clips alone.
11. Pack trust at launch. *Adopted, simplified:* eligible origins only, and the pack's source digest in the cache key (CR-1). Untrusted packs stay with Plans 15 and 47.
12. Interface wide and vague. *Adopted:* registration is owner, claims and entry; duplicate and native claims are errors; returned windows are validated; formats are written as measured (CR-1). Stems and mode fields dropped.
13. Eviction races. *Declined here, owned elsewhere:* this plan adds no eviction; the cache's move with eviction is in Plan 125 EA-2, which receives the finding.
14. Spike parity overstated. *Adopted:* wording corrected; CR-3's parity bar is set before dispatch; CR-7 records cold and cached cost.
15. Manual recovery incomplete. *Adopted:* the render command and the editor's button are one action; states include failed; CR-7 proves reopen.
16–19. Automatic preview task unit, trigger, consent and quality. *Handed over:* these concern Plan 125 EA-2 and EA-3; recorded in the [handoff note](2026-12-07-handoff-to-plan-125.md).
20. Ownership must move once. *Adopted:* D1 moves only EA-4; Plan 125's stage 1 merge and its RS1 are stated separately. Plan 11 keeping packaging was later superseded by D5 (Plan 11 cancelled).
21. Split right if independent. *Adopted:* no separate preview plan; the follow-on is Plan 125 EA-2 and EA-3.
22. Critical path gaps. *Adopted:* CR-2 sits before RS1; the graph was recomputed.
23. Completion proof narrow. *Adopted:* CR-7 uses Plan 87's real harness; its command is pinned before dispatch.
24. Evidence wording. *Adopted:* the planner date, #2294, #3278 and the H3 claim are corrected.
25. Draft state. *Adopted:* review caps marked proposed; exact proofs pinned before dispatch.

A fresh Codex session [re-checked](2026-12-07-sense-check-recheck.md) the revision at `775d08dd7`: **HOLD**. It resolved findings 1, 4, 5, 7, 9, 10, 13, 15–18, 21, 22 and 24, left 14 and 25 as non-blocking remainders, held 2, 3, 6, 8, 11, 12, 19, 20 and 23, and added N1–N5. Outcomes, in the current cards:
- 2. *Adopted:* CR-3 spells out the choice with no backend named (FFmpeg, then `rendering.threejs` for its subset, then Remotion, then refusal) and keeps explicit selectors.
- 3. *Adopted:* the host and the export task both ask the chosen renderers what they need (CR-3).
- 6. *Adopted:* CR-2's contract states what a copy contains and how the editor places it, proved with a trim and a scaled clip.
- 8. *Adopted:* CR-2 proves a real managed clip render through the Runtime's fenced task completion, a late result being ignored, and a retry after missing bytes.
- 11. *Adopted:* CR-1 names the allowed origins and checks the code actually run at launch with the existing custody checks, including an element behind the `python` adapter.
- 12. *Adopted:* cross-owner overlap on one track is refused; cross-track overlays stay supported (CR-1).
- 19. *Adopted:* the manual path claims alpha in Chrome and Firefox; Safari shows a checkerboard until Plan 125 EA-3 (CR-5).
- 20. *Left to the owner:* D1. Once decided, the transfer is recorded on Plan 125 too.
- 23. *Adopted:* CR-7 adds app export admission, the button re-render and an explicit-selector regression, with pinned commits.
- N1. *Adopted:* `--clip` also renders native media and text through FFmpeg, refuses clips that need their neighbours, and prints a command to inspect the frames (CR-4).
- N2. *Adopted:* the app learns which clip types have a window renderer (CR-2, CR-5), and the example pack proves a new clip type shows with no app change (CR-6).
- N3. *Adopted:* CR-2 uses the real managed request; CR-4 names the pack manifest's input and output declarations.
- N4. *Adopted:* CR-2 now follows CR-1.
- N5. *Adopted:* the cache, format and CLI references are corrected.

The audio mix (CR-8) was added back after the re-check, by the owner's D3.

A second fresh [re-check](2026-12-07-sense-check-recheck-2.md) at `874e9c74a`: **HOLD**. It resolved 1, 3, 5–18, 21–24 (20 and 25 non-blocking remainders) and held 2, 4 and 19 through N1–N5. The owner then asked to remove the remaining warts and anything that would make a Blender renderer hard to add. Outcomes:
- N1 (world-only routing). *Resolved by D2:* worlds are always assembled; `rendering.threejs` is an alias; CR-9 moves the review overlay and alpha output into the assembler, which the whole-film three.js route had and FFmpeg refused (`ffmpeg/run.py:137`).
- N2 (mix parity). *Adopted:* CR-8 specifies offsets, trims, silence, picture-set duration, the editor's gain rules (including gain above 1) and fade curves, no normalisation or limiter, and a per-clip gain, sync and duration comparison over the same picture.
- N3 (native standalone text). *Declined, simplified:* `--clip` renders only renderer-owned clips; native clips are refused with a pointer to `timelines show --clip` and `timelines render --range`. The copy comes with a contact sheet, so the agent inspects the artifact itself.
- N4 (browser proof). *Adopted:* CR-5 plays a real transparent copy in Chromium, Firefox and WebKit; Safari plays an H.264 copy over a checkerboard, written by CR-4.
- N5 (example bypasses the real path). *Adopted:* the contribution is in the production v3 schema and validator (CR-1), and CR-6 proves the example through discovery, timeline save, export and the editor button, as a closing condition.
- N6 (citations). *Adopted:* CR-2 cites successful settlement, CR-4 the MP4 check at 436, and the plan describes the three.js limitation as missing assembly, not a missing window helper.
- 20 (EA-4 transfer). *Adopted:* the plan describes the transfer as conditional on D1.

Further simplifications for renderer authors, from the planner: the entry streams raw RGBA frames or writes any video file FFmpeg reads, and the core makes the intermediate (CR-1); an optional `check` says whether the renderer can run here, before any work (CR-1, CR-3).

A third fresh [re-check](2026-12-07-sense-check-recheck-3.md) at `4d19bd617`: **HOLD**, with every original finding resolved except 7 (identity), plus N1–N5. It found that a trusted local Blender pack can now supply a Python entry, an optional check and a video file, with Astrid owning the rest. Outcomes:
- N1 (alpha output boundary). *Adopted:* CR-9 carries alpha through support, compositing, profile, naming and publication; the CLI and host accept alpha `.mov`, and the export task and app refuse it clearly; proved through the production service and alias.
- N2 (review output). *Adopted:* CR-9 pins review size, labels at cuts and caption timing, and its proof is the cutover gate: world-only films keep `rendering.threejs` until it passes (CR-3). The title frame grid moved to CR-9.
- N3 and 7 (external tool versions). *Adopted:* `check` may return a version token, part of the render identity for export windows and clip copies (CR-1, CR-2).
- N4 (process cleanup). *Adopted:* the core stops the renderer's whole process tree on timeout or cancel, proved with a child-process stand-in on Linux and macOS (CR-1).
- N5 (wording). *Adopted:* the three.js baseline and the review and alpha citations are separated; superseded outcomes are labelled.

A fourth fresh [re-check](2026-12-07-sense-check-recheck-4.md) at `6207b6080`: **HOLD** on one finding; every original finding resolved. Outcomes:
- N1 (cutover can drop canvas behaviour). *Adopted:* CR-9's assembler uses the theme background, renders empty and text-only timelines, and its gate includes the existing empty-render and theme-background cases and a world film with a gap over a non-black theme, or an owner-approved compatibility change.
- N2 (statements overstate). *Adopted:* statements 1, 2, 4, 5, 7, 8 and 10 and the alpha follow-on are narrowed to the cards.
- N3 (timeout path). *Adopted:* the child-process proof covers timeout and cancel.
- N4 (references). *Adopted:* the export-task citation, Plan 11 history and title-grid owner are corrected; the Lead reconciles Release 18's Plan 11 listing at placement.

A fifth fresh [re-check](2026-12-07-sense-check-recheck-5.md) at `dd49453e2`: **HOLD** on one finding; the canvas cases and process cleanup are fixed. Outcomes:
- N1 (audio speed on the alias). *Adopted, simplified:* rather than an exception, CR-8 plays audio at speeds other than 1 through `atempo`, matching Remotion, and CR-9's alias gate includes a world film with sped-up audio.
- N2 (statements). *Adopted:* statements 1, 4, 5, 7, 8 and 10 carry the qualifiers.
- N3 (title grid). *Adopted:* D2 points at CR-9.

A sixth fresh [re-check](2026-12-07-sense-check-recheck-6.md) at `2f039645a`: **HOLD** on one finding; all ten statements true except a clause in statement 4. Outcomes:
- N1 (cutover needs the audio speed support). *Adopted:* CR-9 depends on CR-8; its cutover proof runs after CR-8 is integrated.
- N2 (statement 4). *Adopted:* its approval clause names the compatibility cases and the title grid.

A seventh fresh [re-check](2026-12-07-sense-check-recheck-7.md) at `4cde63864`: **ACCEPT**. Its one non-blocking note (statement 4 should keep the review and alpha pass criteria apart from the cases the owner may approve) is *adopted*.


