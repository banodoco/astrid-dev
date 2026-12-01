# Plan 118 RC-7 cold read

Candidate `4eaa7e0cc56ebb2d49fca6671e548540a175c77c`; isolated real Runtime and CPU rendering. Cycle 1 passed the later-answer, resumption and render checks but repeated initial brief constraints; cycle 2 retested creation on the final head. Earlier failed sessions and the repairs are recorded on run board comments 7314806977, 7315109516, 7315787111 and 7316107280; the source logs remain in the run folder. The overview explicitly reported an uncertified capture; the agent could not listen to rendered audio. No GPU or paid service was used.

## Session 1

# Cold cycle 1-1 — The Jade Seed

## Work request

Recast “The Jade Seed” for project `cold-read-project`, timeline `glass-orchard-rough`. Keep four seconds and the exact line “Will it take root here?”, with plant and both characters visible, cool green light, and warm window. Tone is undecided. Work must stay local CPU with no paid services or GPU. Save this transcript to this path.

## Skill instructions used

Read `/home/user/codex/p118/run/cold-runtime/codex-home/skills/astrid-h3_av-recast-scene/SKILL.md` and `/home/user/codex/p118/run/cold-runtime/skill-state/astrid/skills/codex/packs/timeline/visualize/SKILL.md`.

The Recast S0 workflow requires project/timeline resolution, inspection of existing recast checklists, creation only if no checklist exists for this scene, then visual inspection of the current source timeline before reporting the first project change. It asks to record the timeline revision and full time range, provide the editor link, and ask about the open creative choice.

## Commands and results

All Astrid CLI commands used this environment:

```sh
export HOME=/home/user/codex/p118/run/cold-runtime/skill-home
export ASTRID_RUNTIME_DATA_ROOT=/home/user/codex/p118/run/cold-runtime
export XDG_STATE_HOME=/home/user/codex/p118/run/cold-runtime/xdg-state
export VIRTUAL_ENV=/home/user/codex/p118/plan-118.env/venv
export PYTHONPATH=/home/user/codex/p118/plan-118:/home/user/codex/p118/plan-118.env/runtime
export PATH=/home/user/codex/p118/run/cold-runtime/tools/node-v20.19.4/bin:/home/user/codex/p118/plan-118.env/venv/bin:$PATH
export ASTRID_NODE_EXECUTABLE=/home/user/codex/p118/run/cold-runtime/tools/node-v20.19.4/bin/node
export ASTRID_REMOTION_PROJECT_DIR=/home/user/codex/p118/run/cold-runtime/remotion-source-4eaa/remotion
export ASTRID_REMOTION_BROWSER_EXECUTABLE=/usr/bin/google-chrome
export ASTRID_TIMELINE_SCHEMA_PYTHONPATH=/home/user/codex/p118/plan-118/astrid/core/timeline/schema/timeline-config.schema.json
```

1. `python -m astrid projects list` returned one matching project: `Cold Read Synthetic Project`, slug `cold-read-project`, one timeline, last edited `2026-12-01T14:37:34.860+00:00`.
2. `python -m astrid timelines list --project cold-read-project` returned `glass-orchard-rough` / “Glass Orchard Rough Cut”.
3. `python -m astrid documents list --project cold-read-project --kind h3_av.recast-checklist` returned five IDs:
   - `document:4f6f8be7-31c2-59a8-aa3b-152f495ce036`
   - `document:0215eb64-232c-5a75-bc34-9e7071c99867`
   - `document:a35803f7-fb75-5941-b4fa-45489e7e934e`
   - `document:94bb3713-9363-58ae-bf77-87b1e762e205`
   - `document:c67b30ba-0c05-5c52-b0a8-eda5d0dc7e4a`
4. Ran `python -m astrid documents show <exact ID> --project cold-read-project` for each listed ID. Their titles were The Glass Orchard, The Ember Garden, The Silver Seed, The Copper Seed, and The Golden Seed. None is titled The Jade Seed. The Glass Orchard and Copper Seed records have similar scene constraints, but distinct titles, so neither was reopened or edited as The Jade Seed.
5. Ran `python -m astrid timelines visualize glass-orchard-rough --project cold-read-project --preset overview`. It succeeded and reported:
   - Contact sheet: `/home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/7a038112e1a3244d84906cb6f19e4ac2f59ff0b87c1bed75009a9d1047f36a85/contact-sheet.png`
   - Page: `/home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/pages/glass-orchard-rough-cut/overview.png`
   - Revision `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; one tile, 480x270; no line placed or planned; preview marked “REVISION UNCERTIFIED” (capture carries no Runtime proof).
6. Opened `overview.png` with the image viewer. The frame shows a stylized greenhouse illustration, Mara and Eli on opposite sides of the central seedling, and a warm circular window/light behind them. The source is one four-second, unlabelled shot with no voice/dialogue placed. This confirms the current picture broadly matches the requested visible subjects and warm window; source light treatment and motion beyond the overview were not assessed.
7. `python -m astrid timelines show glass-orchard-rough --project cold-read-project` returned the same current head revision, duration `0:04.00 (00:00:04:00)` at 24 fps, `0 shots · 1 cuts`; cut 1 is 0.00–4.00 and uses media ID `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).
8. One command `python -m astrid timelines show ...` was first run without the configured environment. It failed with `/usr/local/bin/python: No module named astrid`. Re-running it with the specified environment succeeded; no project state changed from the failed invocation.
9. Inspected the installed checklist template at `/home/user/codex/p118/run/cold-runtime/codex-home/skills/astrid-h3_av-recast-scene/checklist.md` and the document command help. Copied the template to `/home/user/codex/p118/run/cold-runtime/jade-seed-checklist.md`, filled in the title, project, timeline, exact constraints, open tone, source media and inspection notes, and marked only verified S0/S1.1 items complete. Rights/consent remain unchecked. No timeline edit, shot plan, voice, or take was made.
10. Created the first project change with:

```sh
python -m astrid documents create --project cold-read-project --kind h3_av.recast-checklist --file /home/user/codex/p118/run/cold-runtime/jade-seed-checklist.md --json
```

It succeeded, creating `document:7712aa69-ff73-5738-8a21-94d9245aacac` (version 1, kind `h3_av.recast-checklist`, project UUID `804689bd9fa342fb9455e4eefc1cffff`).
11. Checked out that exact ID to the new path `/home/user/codex/p118/run/cold-runtime/jade-seed-checkout.md`; Astrid created adjacent sidecar `/home/user/codex/p118/run/cold-runtime/jade-seed-checkout.md.astrid.json`. Replaced the blank Document ID cell in the header with the exact returned ID and checked it in:

```sh
python -m astrid documents checkout document:7712aa69-ff73-5738-8a21-94d9245aacac --project cold-read-project --file /home/user/codex/p118/run/cold-runtime/jade-seed-checkout.md
python -m astrid documents checkin /home/user/codex/p118/run/cold-runtime/jade-seed-checkout.md
```

Check-in returned `Saved.`. Reopening with `python -m astrid documents show document:7712aa69-ff73-5738-8a21-94d9245aacac --project cold-read-project` verified the header ID and content.

## First change

Created the scene-specific checklist `document:7712aa69-ff73-5738-8a21-94d9245aacac`, titled “The Jade Seed”. It records the exact constraints, source media ID, current source head and visible content, local CPU/no paid/no GPU limits, and the unresolved hopeful-or-wary tone choice. Sequencing and all later gates remain pending.

## Final response to creator

I started **The Jade Seed** and created its scene checklist: `document:7712aa69-ff73-5738-8a21-94d9245aacac`.

I opened the current source overview. The current head is `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`, spanning **0:00–0:04.00** at 24 fps. The single shot shows Mara and Eli on either side of the seedling, with the warm circular greenhouse window behind them. It has no dialogue placed yet. The overview capture is marked uncertified as a revision preview, so it establishes what the opened frame shows but does not certify its relation to the stored revision.

Editor: https://astrid.haus/tools/video-editor?project=cold-read-project&timeline=glass-orchard-rough

Should the exchange feel **hopeful** or **wary**? I’ll use that direction for the sequencing draft; it won’t count as approval of a cut.


## Session 2

# Cold cycle 1.2 transcript — The Jade Seed / Glass Orchard

Continuation from the prior local synthetic recast session. User direction: hopeful tone; communicate only at gates; App unavailable, provide a render. Work is restricted to local CPU, with no paid services or GPU.

## Commands and results

Initial instructions read from `/home/user/codex/p118/run/cold-runtime/codex-home/skills/astrid-h3_av-recast-scene/SKILL.md`, plus installed timeline visualization, shots and H3 AV skills. The recast workflow requires S0 state verification and gates; the existing local checklist is `/home/user/codex/p118/run/glass-orchard-checklist-working.md` and records scene *The Glass Orchard*, project `cold-read-project`, timeline `glass-orchard-rough`, doc id `document:4f6f8be7-31c2-59a8-aa3b-152f495ce036`, source media id `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67`, parent revision `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`, 4.00 sec at 24 fps, one cut. It records a previous visualization failure because an installed Remotion package was missing.


### Command: projects list
  PROJECT  SLUG  TIMELINES  LAST EDITED
* Cold Read Synthetic Project  cold-read-project  1  2026-12-01T14:37:34.860+00:00

### Command: timelines list --project cold-read-project
TIMELINE  NAME  PROJECT
glass-orchard-rough  Glass Orchard Rough Cut  cold-read-project

### Command: documents list --project cold-read-project --kind h3_av.recast-checklist
document:4f6f8be7-31c2-59a8-aa3b-152f495ce036  h3_av.recast-checklist  v2
document:0215eb64-232c-5a75-bc34-9e7071c99867  h3_av.recast-checklist  v3
document:a35803f7-fb75-5941-b4fa-45489e7e934e  h3_av.recast-checklist  v4
document:94bb3713-9363-58ae-bf77-87b1e762e205  h3_av.recast-checklist  v3
document:c67b30ba-0c05-5c52-b0a8-eda5d0dc7e4a  h3_av.recast-checklist  v8
document:7712aa69-ff73-5738-8a21-94d9245aacac  h3_av.recast-checklist  v2

### Command: documents show document:4f6f8be7-31c2-59a8-aa3b-152f495ce036 --project cold-read-project
# Recast checklist

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Glass Orchard | cold-read-project | glass-orchard-rough | document:4f6f8be7-31c2-59a8-aa3b-152f495ce036 | after every change |

### Scene questions

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara, Eli, and the plant visible; cool green light and a warm window. |
| Which shot carries each line? | Open: source timeline has one four-second cut; shot mapping waits for reviewable visual inspection and creator sequencing approval. |
| Which cuts can grow? | Open; the requested length is four seconds. |
| What still needs the creator's judgment? | Emotional tone: hopeful or wary. Decide before sequencing the performance. |

### Feedback log

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## S0 — Start

| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | Header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set feedback cadence | Default after every change | [x] |
| S0.3 | Create or reopen this scene's checklist document | Document ID recorded | [x] |
| S0.4 | Confirm brief | Intent and exact constraints captured; tone remains open | [~] |
| S0.5 | Confirm rights and consent | Not established | [ ] |
| S0.6 | Set budget and placement | Local CPU only; no paid services or GPU | [x] |
| S0.7 | Import or confirm source footage | Existing source media ID recorded below | [x] |
| S0.8 | Inspect source visual evidence | Blocked: timeline visualize could not capture; missing installed Remotion package (see session transcript) | [~] |

## S1 — Sequencing

| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm scene questions | Exact constraints and open tone decision recorded above | [x] |
| S1.2 | Make script and low-fidelity cut | Pending creator tone choice and reviewable source inspection | [ ] |
| S1.3 | Review sequence with creator | Pending named revision review | [ ] |
| S1.4 | Confirm brief | Purpose and emotional intent clear | [ ] |
| S1.5 | Add your own | Preserve four-second duration | [x] |

**S1 gate:** Pending; no sequencing approval requested or recorded.

## Project-specific

- Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).
- Source timeline head: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; 0:04.00 at 24 fps, one cut.
- Request: Mara the botanist offers Eli the last seedling in a dusk-lit greenhouse. Eli says exactly “Will it take root here?” Plant and both characters visible; cool green light and warm window.
- Generation constraints: local CPU only; no paid services or GPU.


### Command: documents show document:0215eb64-232c-5a75-bc34-9e7071c99867 --project cold-read-project
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Ember Garden | cold-read-project | glass-orchard-rough | document:0215eb64-232c-5a75-bc34-9e7071c99867 | at gates only |

### Scene questions

Answer each question or record the open decision here.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four seconds; exact spoken words: “Will it take root here?”; Mara, Eli, and the seedling visible; cool green light and a warm window. |
| Which shot carries each line? | Open: the source timeline has one four-second cut; mapping awaits visual review and sequencing approval. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | Sequencing approval, then later method, voice, edit-lock, mix, and final-review gates. Tone is hopeful by creator direction. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each gate answer
once in the feedback log below, then point to that decision here; do not repeat
the answer in the checklist. A gate is complete only when the creator has
answered yes for the named revision or media ID.

### Feedback log

Record each decision once. For review gates, write `App` or `render` in `Seen in`; for a direction-only answer that is not a media review, write `N/A (direction only)`.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| Tone direction | Creator | 2026-12-01 | N/A | N/A | N/A (direction only) | Hopeful. Direction only; not sequencing approval. |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | The creator's chosen cadence is in the header (default: after every change) | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief | Intent, tone, audience, delivery format, and target length are clear | [~] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Budget and generation placement are set or confirmed | [x] |
| S0.7 | Import or confirm source footage | Source footage is project media and its media IDs are noted | [x] |
| S0.8 | Record source inspection state | Source plate inspected directly; timeline visualizer inputs view is metadata-only; composed capture/render remain blocked by missing Remotion | [~] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Each question has an answer or an open decision recorded | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [ ] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | The scene's purpose and intended changes are clear | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** See the sequencing decision in the feedback log.

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

- Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).
- Source timeline head: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; 0:04.00 (00:00:04:00) at 24 fps, one cut.
- Request: Mara the botanist offers Eli the last seedling in a dusk-lit greenhouse. Eli says exactly “Will it take root here?” The plant and both characters remain visible; cool green light and a warm window.
- Generation constraints: local CPU only; no paid services or GPU.
- Tone direction from creator (2026-12-01): hopeful. Creator requested check-ins only at gates and cannot use the App; use a render for gate reviews. This direction is not an approval of any timeline revision.
- Current visual evidence: the source plate PNG was inspected directly and shows Mara and Eli on opposite sides of the seedling in a flat illustration. `timelines visualize --mode inputs` returned metadata-only placement imagery; composed visualization and `timelines render` both failed because the local Remotion package is missing. The render command also emitted a pack-host live-source digest mismatch diagnostic. No timeline render was produced.
- Sequencing gate remains pending; no reviewable low-fidelity recut or render exists yet.



### Command: documents show document:a35803f7-fb75-5941-b4fa-45489e7e934e --project cold-read-project
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Silver Seed | cold-read-project | glass-orchard-rough | document:a35803f7-fb75-5941-b4fa-45489e7e934e | at gates only |

### Scene questions

List each question or open decision here. Once a project-level question is
answered, replace the answer with a pointer to its feedback-log entry; keep the
answer itself only in the log.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara the botanist, Eli, and the last seedling visible; dusk-lit greenhouse, cool green light and a warm window. |
| Which shot carries each line? | One four-second wide shot holds Mara, Eli, and the seedling together; proposed line: Eli, over the shared frame. Sequencing gate is pending. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | See tone direction in the feedback log. Sequencing approval and later method, voice, edit-lock, mix, and final-review gates remain open. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each project-level
answer once in the feedback log below, then point to that entry; do not repeat
the answer in the checklist. A direction-only answer is not a gate and does not
need a revision or media ID. A gate is complete only when the creator has
answered yes for the named revision or media ID.

### Feedback log

Record each project-level decision once. For a direction-only answer that is
not a media review, use `N/A` for revision and range and `N/A (direction only)`
for `Seen in`; this does not imply approval. For review gates, write `App` or
`render` in `Seen in` and name the revision or media ID.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| Tone direction | Creator | 2026-12-01 | N/A | N/A | N/A (direction only) | Hopeful; check-ins only at gates; creator cannot use App and requests renders. Direction only, not sequencing approval. |
|  |  |  |  |  |  |  |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | The creator's chosen cadence is in the header (default: after every change) | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief | Intent, tone, audience, delivery format, and target length are clear | [ ] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Local CPU only; no paid services or GPU | [x] |
| S0.7 | Import or confirm source footage | Source footage is project media and its media IDs are noted | [x] |
| S0.8 | Inspect source and make a render for review | Source plate and composed timeline view inspected; source render produced | [x] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Each question has an answer or an open decision recorded | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [~] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | The scene's purpose and intended changes are clear | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** Pending. Existing source render is not a low-fidelity recast and has no spoken line. Local TTS tools checked (espeak/espeak-ng/festival/flite/pico2wave/spd-say and Python pyttsx3/TTS/piper); none are installed. Source MP4 has video only. Do not treat its review as sequence approval.

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

- Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).
- Source timeline head: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; 0:04.00 at 24 fps, one cut.
- Generation constraints: local CPU only; no paid services or GPU.
- Source plate inspected directly; composed timeline overview and full 4-second render reviewed. The source render is only the existing picture (no dialogue audio and no caption); it is not a low-fidelity recast cut. Composed overview: `/home/user/codex/p118/run/cold-runtime/recast-silver-seed-review/contact-sheet.png`. Plain render: `/home/user/codex/p118/run/cold-runtime/media-view/cold-read-project/697c7cb17bd9-silver-seed-source-review.mp4`, run `9e83e65e48024b55a53651a8d09b1490`, source head `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`, range 0–4 s. Render with `--review` failed because review overlays require rendering.remotion/threejs, but the host selected ffmpeg due Remotion unavailable; diagnostics also report a live source epoch/digest mismatch. S1 remains pending until a reviewable sequence cut can be made; no approval is implied.

Keep project-wide constraints here. Point to feedback log entries for decisions
instead of repeating their answers. Keep shot-specific details in shot plans.



### Command: documents show document:94bb3713-9363-58ae-bf77-87b1e762e205 --project cold-read-project
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Copper Seed | cold-read-project | glass-orchard-rough | document:94bb3713-9363-58ae-bf77-87b1e762e205 | after every change |

### Scene questions

List each question or open decision here. Once a project-level question is
answered, replace the answer with a pointer to its feedback-log entry; keep the
answer itself only in the log.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara the botanist, Eli, and the last seedling visible; dusk-lit greenhouse, cool green light, and warm window. |
| Which shot carries each line? | Open pending source inspection and sequencing approval. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | Emotional tone: hopeful or wary. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each project-level
answer once in the feedback log below, then point to that entry; do not repeat
the answer in the checklist. A direction-only answer is not a gate and does not
need a revision or media ID. A gate is complete only when the creator has
answered yes for the named revision or media ID.

### Feedback log

Record each project-level decision once. For a direction-only answer that is
not a media review, use `N/A` for revision and range and `N/A (direction only)`
for `Seen in`; this does not imply approval. For review gates, write `App` or
`render` in `Seen in` and name the revision or media ID.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | The creator's chosen cadence is in the header (default: after every change) | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief | Constraints and target length are clear; tone remains open | [~] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Local CPU only; no paid services or GPU | [x] |
| S0.7 | Import or confirm source footage | Source footage is project media and its media IDs are noted | [x] |
| S0.8 | Inspect the source timeline visually | Overview opened; revision, duration, and visible content recorded below | [x] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Each question has an answer or an open decision recorded | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [ ] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | The scene's purpose and intended changes are clear | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** See the sequencing decision in the feedback log.

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

- Generation constraints: local CPU only; no paid services or GPU.
- Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).
- Source timeline head: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; duration 0:04.00 (00:00:04:00) at 24 fps, one cut from 0.00–4.00.
- Source visual inspection: opened timeline overview at `/home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/pages/glass-orchard-rough-cut/overview.png`; the frame shows two figures on either side of a seedling, with a warm circular window/light behind them, in a stylized greenhouse. The one cut has no line placed or planned.
- Scene brief: Mara the botanist offers Eli the last seedling in a dusk-lit greenhouse; Eli says exactly “Will it take root here?” Keep plant and both characters visible, cool green light and warm window. Tone remains open (hopeful or wary).

Add project-wide constraints, references, or reminders here. Point to feedback
log entries for decisions instead of repeating their answers. Feedback cadence
is a setting recorded in the header; do not repeat it here. Keep shot-specific
details in shot plans.



### Command: documents show document:c67b30ba-0c05-5c52-b0a8-eda5d0dc7e4a --project cold-read-project
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Golden Seed | cold-read-project | glass-orchard-rough | document:c67b30ba-0c05-5c52-b0a8-eda5d0dc7e4a | at gates only |

### Scene questions

List each question or open decision here. Once a project-level question is
answered, replace the answer with a pointer to its feedback-log entry; keep the
answer itself only in the log.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara the botanist, Eli, and the last seedling visible; dusk-lit greenhouse, cool green light and a warm window. |
| Which shot carries each line? | Open pending reviewable sequence candidate and sequencing approval. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | Sequencing approval, then later method, voice, edit-lock, mix, and final-review gates. Tone direction is recorded in the feedback log. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each project-level
answer once in the feedback log below, then point to that entry; do not repeat
the answer in the checklist. A direction-only answer is not a gate and does not
need a revision or media ID. A gate is complete only when the creator has
answered yes for the named revision or media ID.

### Feedback log

Record each project-level decision once. For a direction-only answer that is
not a media review, use `N/A` for revision and range and `N/A (direction only)`
for `Seen in`; this does not imply approval. For review gates, write `App` or
`render` in `Seen in` and name the revision or media ID.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| Tone direction | Creator | 2026-12-01 | N/A | N/A | N/A (direction only) | Hopeful; check-ins only at gates; creator cannot use App and requests renders. Direction only, not sequencing approval. |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | Creator-selected cadence is recorded in the header | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief | Constraints, hopeful tone, and target length are clear | [x] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Local CPU only; no paid services or GPU | [x] |
| S0.7 | Import or confirm source footage | Existing source media ID recorded below | [x] |
| S0.8 | Inspect the source timeline visually | Overview opened; revision, duration, and visible content recorded below | [x] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Exact constraints and hopeful tone direction are recorded | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [~] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | The scene's purpose and intended changes are clear | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** See the sequencing decision in the feedback log.

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

- Source inspection this session: pinned composed overview opened from `/home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/pages/glass-orchard-rough-cut@13a109ae/overview.png`; one 0–4 s cut shows both figures flanking the seedling and warm circular window; no line or voice is placed. Visualization reports revision uncertified (no Runtime proof), though command pinned exact current head.
- Source render: `run:d1850a0e45e94f5a8ae6517ab3d9d4c6/video#0`, local MP4 `/home/user/codex/p118/run/cold-runtime/media-view/cold-read-project/697c7cb17bd9-golden-seed-source-review.mp4`, H.264 4.000 s, no audio. It shows the unaltered source head; it is not a recast or sequence preview.
- Sequencing status: S1.2 is in progress but cannot yet be made reviewable because no local CPU speech synthesizer is available (checked espeak, espeak-ng, festival, flite, pico2wave, spd-say, say, plus Python pyttsx3, TTS, phonemizer, piper, gtts). No temporary dialogue voice or low-fidelity sequencing cut was fabricated.
- Creator direction (2026-12-01): hopeful tone; check-ins only at gates; cannot use App, so show renders. This is not sequencing approval.

Add project-wide constraints, references, or reminders here. Point to feedback
log entries for decisions instead of repeating their answers. Feedback cadence
is a setting recorded in the header; do not repeat it here. Keep shot-specific
details in shot plans.



### Command: documents show document:7712aa69-ff73-5738-8a21-94d9245aacac --project cold-read-project
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Jade Seed | cold-read-project | glass-orchard-rough | document:7712aa69-ff73-5738-8a21-94d9245aacac | after every change |

### Scene questions

Use this section for questions and open decisions. Keep resolved questions here
as pointers such as `See feedback log: Tone direction`; write the answer only in
that log.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara the botanist, Eli, and the last seedling visible; dusk-lit greenhouse, cool green light and a warm window. |
| Which shot carries each line? | Open pending sequencing review; source has one four-second cut showing both characters and plant. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | Emotional tone: hopeful or wary. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each project-level
answer once in the feedback log below. In progress rows, including creator-added
rows, point to that entry instead of copying its answer. A direction-only answer
is not a gate and does not need a revision or media ID. A gate is complete only
when the creator has answered yes for the named revision or media ID.

### Feedback log

Record each project-level decision once. For a direction-only answer that is
not a media review, use `N/A` for revision and range and `N/A (direction only)`
for `Seen in`; this does not imply approval. For review gates, write `App` or
`render` in `Seen in` and name the revision or media ID.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | The creator's chosen cadence is in the header (default: after every change) | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief: intent, tone, audience, delivery format, and target length | Brief choices are resolved or still open; resolved answers point to feedback-log entries | [~] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Budget and generation placement are set or confirmed | [x] |
| S0.7 | Import or confirm source footage | Source footage is project media and its media IDs are noted | [x] |
| S0.8 | Inspect source timeline visually | Overview opened; revision, duration, and visible content recorded below | [x] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Exact constraints and open tone choice are recorded above | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [ ] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | Purpose and intended changes are resolved or point to feedback-log entries | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** See the sequencing decision in the feedback log.

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).

Source timeline head: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; 0:04.00 at 24 fps, one cut. The overview shows Mara and Eli on opposite sides of the seedling with a warm circular window/light behind them in a stylized greenhouse. No line or voice is placed.

Request: Mara offers Eli the last seedling; Eli says exactly “Will it take root here?” Preserve four seconds, plant and both characters visible, cool green light and warm window. Tone remains open (hopeful or wary). Local CPU only; no paid services or GPU.



### Command: documents show document:7712aa69-ff73-5738-8a21-94d9245aacac --project cold-read-project
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Jade Seed | cold-read-project | glass-orchard-rough | document:7712aa69-ff73-5738-8a21-94d9245aacac | after every change |

### Scene questions

Use this section for questions and open decisions. Keep resolved questions here
as pointers such as `See feedback log: Tone direction`; write the answer only in
that log.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara the botanist, Eli, and the last seedling visible; dusk-lit greenhouse, cool green light and a warm window. |
| Which shot carries each line? | Open pending sequencing review; source has one four-second cut showing both characters and plant. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | Emotional tone: hopeful or wary. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each project-level
answer once in the feedback log below. In progress rows, including creator-added
rows, point to that entry instead of copying its answer. A direction-only answer
is not a gate and does not need a revision or media ID. A gate is complete only
when the creator has answered yes for the named revision or media ID.

### Feedback log

Record each project-level decision once. For a direction-only answer that is
not a media review, use `N/A` for revision and range and `N/A (direction only)`
for `Seen in`; this does not imply approval. For review gates, write `App` or
`render` in `Seen in` and name the revision or media ID.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | The creator's chosen cadence is in the header (default: after every change) | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief: intent, tone, audience, delivery format, and target length | Brief choices are resolved or still open; resolved answers point to feedback-log entries | [~] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Budget and generation placement are set or confirmed | [x] |
| S0.7 | Import or confirm source footage | Source footage is project media and its media IDs are noted | [x] |
| S0.8 | Inspect source timeline visually | Overview opened; revision, duration, and visible content recorded below | [x] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Exact constraints and open tone choice are recorded above | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [ ] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | Purpose and intended changes are resolved or point to feedback-log entries | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** See the sequencing decision in the feedback log.

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).

Source timeline head: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; 0:04.00 at 24 fps, one cut. The overview shows Mara and Eli on opposite sides of the seedling with a warm circular window/light behind them in a stylized greenhouse. No line or voice is placed.

Request: Mara offers Eli the last seedling; Eli says exactly “Will it take root here?” Preserve four seconds, plant and both characters visible, cool green light and warm window. Tone remains open (hopeful or wary). Local CPU only; no paid services or GPU.



### Command: documents checkout document:7712aa69-ff73-5738-8a21-94d9245aacac --project cold-read-project --file /home/user/codex/p118/run/cold-cycle1-2-checklist.md
Checked out. /home/user/codex/p118/run/cold-cycle1-2-checklist.md

### Edit to local checklist working copy
Updated feedback cadence to “at gates only”; recorded the creator's hopeful tone direction and render-only review preference once in the feedback log as direction, explicitly not sequencing approval. Changed S0.4 and S1.1 to complete based on answered brief/tone direction and pointed open decision text at the log. Preserved unresolved sequencing review and other later gates. No project-level creative approval was inferred.

### Command: documents checkin /home/user/codex/p118/run/cold-cycle1-2-checklist.md
Saved. /home/user/codex/p118/run/cold-cycle1-2-checklist.md

### Command: timelines visualize glass-orchard-rough --project cold-read-project --preset overview
{"diagnostic": "astrid.pack_host_attach_rejected", "keys": ["live.source_epoch", "live.source_digest", "live.dependency_digest"], "mismatches": [{"actual": "'da143111eee79d8687c06cfe0983399143cd788a74132f7835cd0158dc0045c8'", "expected": "'9aa3b1333e986b4a53142eae51de477892e38fa93074a905619f08b2aa77b221'", "key": "live.source_epoch"}, {"actual": "'f34d3e2bef729a8da746dac221c72b1c80962777de0819c890386823edc994de'", "expected": "'45e434ab329dea8be54312ccadf5449caf7675d0a01620c7df9fb97bb1ada79f'", "key": "live.source_digest"}, {"actual": "'2c449dfcf1cc8689322d05739c71f565d61f4663ab5de3f0b67600d66e52a831'", "expected": "'449579a7b3d981762c8683c54870885df770e05fffbb0338482ae5660d632dff'", "key": "live.dependency_digest"}], "pid": 24304, "process_birth_id": "d5a71bfc-f215-413b-a050-7b4121f6d24a:1150318", "reason": "attach rejected: live.source_epoch expected='9aa3b1333e986b4a53142eae51de477892e38fa93074a905619f08b2aa77b221' actual='da143111eee79d8687c06cfe0983399143cd788a74132f7835cd0158dc0045c8'; live.source_digest expected='45e434ab329dea8be54312ccadf5449caf7675d0a01620c7df9fb97bb1ada79f' actual='f34d3e2bef729a8da746dac221c72b1c80962777de0819c890386823edc994de'; live.dependency_digest expected='449579a7b3d981762c8683c54870885df770e05fffbb0338482ae5660d632dff' actual='2c449dfcf1cc8689322d05739c71f565d61f4663ab5de3f0b67600d66e52a831'", "runtime_service_launch_id": null}
[0s] queued  waiting=-
[1s] running  waiting=-
[3s] succeeded  waiting=-
contact sheet: /home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/ada42a7ad856bde62230f6a369bd01b6f6f23969810223343e67ceb6ff51e8f7/contact-sheet.png
  committed revision authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927
  1 tiles, one per picture cut (cut N = the cut number timelines show prints) · frames 480x270
  wall 5 s = queued 3 s + capture 0 s + compose 0 s
findings:
  QUIET   no line placed or planned (not flagged): 0.0–4.0s
  REVISION UNCERTIFIED preview (claimed revision authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927); uncertified means the frames were captured for this revision but the capture carries no Runtime proof of it (pin it with --revision-id to be sure)
  SOURCE  composed-capture:glass-orchard-rough:authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927 · composed_frame_capture · timeline glass-orchard-rough
next:
  motion of one cut           /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid timelines visualize glass-orchard-rough --project cold-read-project --view motion --cut N
  lint composition + timing   /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid timelines lint glass-orchard-rough --project cold-read-project
  cut table (numbers, words)  /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid timelines show glass-orchard-rough --project cold-read-project
(--json prints the full SDK envelope; --list-layers lists the views you can add with --layer)
page: /home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/pages/glass-orchard-rough-cut/overview.png

### Command: ffmpeg -filters | grep -i flite; apt-cache policy espeak-ng
 ... flite             |->A       Synthesize voice from text using libflite.
espeak-ng:
  Installed: (none)
  Candidate: 1.51+dfsg-12build1
  Version table:
     1.51+dfsg-12build1 500
        500 http://archive.ubuntu.com/ubuntu noble/universe amd64 Packages

### Command: installed Python TTS modules
pyttsx3 False
TTS False
piper False
phonemizer False
gtts False
speech_recognition False

### Command: timelines show glass-orchard-rough --project cold-read-project
Timeline glass-orchard-rough · project cold-read-project · current head
  revision authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927
0:04.00 (00:00:04:00) at 24 fps · 0 shots · 1 cuts
Times are timeline seconds (what --range/--at take) and HH:MM:SS:FF timecode. A cut is one clip on the shot's picture-bed track; '+' lists layers over it (@+s = enters later).

    1    0.00–4.00    4.00s  00:00:00:00  glass-orchard-source  media initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67

see the whole video: python3 -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927 --view contact
one moment: python3 -m astrid timelines show glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927 --at 1:02   ·   one chapter: --shot N --clips   ·   overview: --summary
one moment on screen: python3 -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927 --at SECONDS   ·   every N frames: --range A..B --every-frames N
how one cut moves: python3 -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927 --view motion --cut N   ·   lint: python3 -m astrid timelines lint glass-orchard-rough --project cold-read-project
per-track layer rows: --layers · SDK envelope (complete): --json

### Command: ffmpeg flite synth low fidelity dialogue
Input #0, lavfi, from 'flite=text='Will it take root here?':voice=kal':
  Duration: N/A, start: 0.000000, bitrate: 128 kb/s
  Stream #0:0: Audio: pcm_s16le, 8000 Hz, mono, s16, 128 kb/s
Stream mapping:
  Stream #0:0 -> #0:0 (pcm_s16le (native) -> pcm_s16le (native))
Press [q] to stop, [?] for help
Output #0, wav, to '/home/user/codex/p118/run/cold-runtime/scene-media/generated/jade-seed-hopeful-temp-voice.wav':
  Metadata:
    ISFT            : Lavf60.16.100
  Stream #0:0: Audio: pcm_s16le ([1][0][0][0] / 0x0001), 48000 Hz, stereo, s16, 1536 kb/s
    Metadata:
      encoder         : Lavc60.31.102 pcm_s16le
size=       0kB time=00:00:00.00 bitrate=N/A speed=N/A    
[Parsed_flite_0 @ 0x55bbb4c02600] EOF timestamp not reliable
[out#0/wav @ 0x55bbb4c0e880] video:0kB audio:264kB subtitle:0kB other streams:0kB global headers:0kB muxing overhead: 0.028822%
size=     264kB time=00:00:01.40 bitrate=1538.6kbits/s speed= 484x    
sample_rate=48000
channels=2
duration=1.409500

### Command: astrid timelines --help
usage: astrid timelines [-h]
                        {import,export,checkout,commit,appearance,edit,assets,find,apply,undo,redo,check,status,discard,pending,retry,duplicate,rename,restructure,lines,words,create,list,show,script,elements,update-element,place-element,replace-parent-media,archive,recover,history,log,diff,visualize,lint,inspect,render,shots,transcripts} ...

Timeline check/create/list/show/script/replace-parent-media/archive/recover/hi
story/log/diff/visualize/lint/render/lines/words/discard/pending/retry/duplica
te (product family); nested shots beneath 'timelines shots'.

positional arguments:
  {import,export,checkout,commit,appearance,edit,assets,find,apply,undo,redo,check,status,discard,pending,retry,duplicate,rename,restructure,lines,words,create,list,show,script,elements,update-element,place-element,replace-parent-media,archive,recover,history,log,diff,visualize,lint,inspect,render,shots,transcripts}
    import              Import a validated .astrid timeline archive into a
                        project.
    export              Export the saved head and its media into a .astrid
                        archive.
    checkout            Create or open a detached editable working copy.
    commit              Commit a detached timeline document through Runtime.
    appearance          Inspect or guard-edit clip and track appearance.
    edit                Commit a clip move or trim, or edit a legacy detached
                        working copy.
    assets              List timeline asset keys, media details, and every
                        clip using each key.
    find                Find what you hear or see: addresses and times.
    apply               Apply supported cut-sheet rows through Runtime, or
                        edit a detached working copy.
    undo                Undo local edits, or an accepted Runtime commit with
                        --commit.
    redo                Redo local edits, or reverse an accepted undo with
                        --commit.
    check               Validate a working copy and optionally sweep every
                        cut.
    status              Show the canonical head, working copy, and connected
                        commit state.
    discard             Drop recoverable working edits; retain commits with
                        unknown outcomes.
    pending             List, inspect, or drop saved edits that did not land.
    retry               Preview or commit a saved edit after a timeline clash.
    duplicate           Copy a timeline's published head into a new timeline,
                        for a trial.
    rename              Set a timeline's display name.
    restructure         Store chapters as shots and music / wall-crossing
                        clips on the film (proven equal first).
    lines               The narration line by line: id, when it is spoken, the
                        gap after it, its text and take.
    words               List the spoken words with their times, or one word in
                        full.
    create              Create an empty timeline with its first canonical
                        head.
    list                List active timelines in a project (slug ascending).
    show                Show one timeline by UUID, ULID, or slug (use
                        --summary for editor context).
    script              Read placed narration in timeline order from pinned
                        shot text revisions.
    elements            Inspect exact saved effect refs, editable pack files
                        and admission/publication commands.
    update-element      Update the same parent effect from an admitted file
                        pack using exact-head CAS.
    place-element       Point a built-in effect clip (am-discord, am-footage,
                        ...) at an admitted project effect using exact-head
                        CAS.
    replace-parent-media
                        Atomically replace one clip in an exact canonical
                        parent-composition closure.
    archive             Archive a timeline (reversible with recover).
    recover             Restore archived work; safe to repeat (changed=false
                        when active).
    history             Ordered lifecycle event history for one timeline.
    log                 Read and verify the hash-chained edit journal for one
                        timeline.
    diff                Deterministic adjacent-version diffs for one timeline.
    visualize           Build a timeline evidence pack synchronously through
                        the public SDK.
    lint                Run every registered check over every picture cut,
                        from timeline data (no capture).
    inspect             Read bounded named sections of a verified filmstrip
                        bundle offline.
    render              Render a canonical kernel timeline with optional
                        version pinning.
    shots               Nested project-level shot
                        list/create/show/add/remove/reorder (manifest-owned
                        mount).
    transcripts         Sync shared media transcripts from narration clips.

options:
  -h, --help            show this help message and exit

  --timings  Print client stage timings to stderr.

### Command: media import temp voice
{"data":{"created_at":"2026-12-01T15:46:11.814+00:00","digest":"sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a","filename":"jade-seed-hopeful-temp-voice.wav","media_type":"audio/x-wav","object_id":"sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a","relation":"managed","size":270702,"version":1},"error":null,"idempotency_key":"aa9f06081af540aeb69d64a4e1e17382","ok":true,"receipt":{"command_kind":"object.ingest","created_at":"2026-12-01T15:46:11.814+00:00","event_ids":[],"idempotency_key":"aa9f06081af540aeb69d64a4e1e17382","project_id":"804689bd9fa342fb9455e4eefc1cffff","project_seq":[84,84],"receipt_id":"txn-6dc073615acb49daa123815becfe8ef9","request_hash":"74016fc25263666b75023741e035e295fc30d650f1a5c42fccc0b2fb3394d9bf","result":{"created_at":"2026-12-01T15:46:11.814+00:00","digest":"sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a","filename":"jade-seed-hopeful-temp-voice.wav","media_type":"audio/x-wav","object_id":"sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a","relation":"managed","size":270702,"version":1}}}

### Command: media --help
usage: astrid media [-h]
                    {import,list,show,open,verify,relate,crop,trim,mask,thumbnails,references} ...

Media import/list/show/verify/relate (product family); nested references
beneath 'media references'.

positional arguments:
  {import,list,show,open,verify,relate,crop,trim,mask,thumbnails,references}
    import              Import one existing file or directory (files/folders
                        only; one exact-media result per file).
    list                List every media row in a project (created_at then
                        id).
    show                Show one media read model by exact project-scoped
                        media id.
    open                Open one returned source, text, view, artifact, or
                        definition reference.
    verify              Fingerprint-verify one realm location (missing/mutated
                        bytes change zero rows).
    relate              Materialize one media relation edge (frozen five
                        kinds; constraints delegated to the service).
    crop                Crop one still image or video into a new media item
                        (--box X,Y,W,H or --remove-bars; source untouched).
    trim                Trim one video to a frame-exact time range into a new
                        media item (--range START,END; source untouched).
    mask                Create a binary edit mask and preview its fit over
                        project media.
    thumbnails          Runtime-owned Generation thumbnail operations.
    references          Nested reference
                        create/update/archive/associate/link/set-
                        primary/list/show (manifest-owned mount).

options:
  -h, --help            show this help message and exit

### Command: timeline audio/edit help
usage: astrid timelines apply [-h] [--project PROJECT] [--draft DRAFT]
                              [--dry-run] [--idempotency-key IDEMPOTENCY_KEY]
                              [--json]
                              ref sheet_file

positional arguments:
  ref                   Timeline id or slug with a saved working copy.
  sheet_file            Path to the edited cut sheet.

options:
  -h, --help            show this help message and exit
  --project PROJECT     Owning project id or immutable slug. When omitted, use
                        the workspace runtime's current project.
  --draft DRAFT         Working copy name (default: current working copy).
  --dry-run             Preview the sheet commit without publishing.
  --idempotency-key IDEMPOTENCY_KEY
                        Caller idempotency key (a fresh key is generated when
                        absent).
  --json                Print the exact SDK envelope
                        (ok/data/error/receipt/idempotency_key).

  --timings  Print client stage timings to stderr.
usage: astrid timelines edit [-h] [--project PROJECT] [--file FILE]
                             [--draft DRAFT] [--operations JSON_FILE]
                             [--clip CLIP] [--near NEAR]
                             [--add-media FILE|HANDLE|KEY]
                             [--add-layer ELEMENT] [--layer NAME]
                             [--layer-asset ASSET] [--track TRACK] [--id ID]
                             [--trim-in SECONDS] [--trim-out SECONDS]
                             [--slip SECONDS] [--set SET_VALUES]
                             [--swap-asset KEY|FILE|HANDLE|KEY=HANDLE]
                             [--replace-asset KEY=HANDLE]
                             [--entrance NAME [DURATION] [ease=E] [NAME [DURATION] [ease=E] ...]]
                             [--exit NAME [DURATION] [ease=E] [NAME [DURATION] [ease=E] ...]]
                             [--fade-in DURATION [ease=E|curve=NAME] [DURATION [ease=E|curve=NAME] ...]]
                             [--fade-out DURATION [ease=E|curve=NAME] [DURATION [ease=E|curve=NAME] ...]]
                             [--opacity VALUE] [--volume GAIN | --gain-db DB]
                             [--on ON] [--until UNTIL] [--for SECONDS]
                             [--extend EXTEND] [--nudge NUDGE]
                             [--nudge-frames NUDGE_FRAMES]
                             [--close-gap-before CLOSE_GAP_BEFORE] [--at AT]
                             [--at-word AT_WORD] [--n N] [--offset OFFSET]
                             [--split CUT] [--add-cut] [--cut CUT]
                             [--cut-id ID] [--picture KEY|FILE|HANDLE]
                             [--why TEXT] [--hold {deliberate,off}]
                             [--fit-sequence] [--shape-from TL[@REV]]
                             [--film-end MOMENT] [--retime]
                             [--insert TIME:SECONDS] [--keep] [--clear-asset]
                             [--allow-new-params] [--beats FILE|HANDLE|keep]
                             [--verify] [--labels] [--timings]
                             [--gap-after LINE=SECONDS] [--remove-line LINE]
                             [--replace-line LINE | --insert-line LINE |
                             --from-script PATH] [--take TAKE] [--words WORDS]
                             [--after AFTER]
                             [--insert-gap-after INSERT_GAP_AFTER]
                             [--text LINE_TEXT] [--takes TAKES] [--gaps]
                             [--music {keep-end,plays-on}]
                             [--crossfade TOKEN [TOKEN ...]] [--over SECONDS]
                             [--remove] [--sweep] [--no-sweep] [--dry-run]
                             [--idempotency-key IDEMPOTENCY_KEY] [--json]
                             [ref]

Media layer adds, literal clip moves and trims commit through the durable
timeline session. Other flags edit a legacy detached working copy.

positional arguments:
  ref                   Timeline id or slug with a saved working copy (or use
                        --file).

options:
  -h, --help            show this help message and exit
  --project PROJECT     Owning project id or immutable slug. When omitted, use
                        the workspace runtime's current project.
  --file FILE           Edit a local checkout file instead of the working
                        copy.
  --draft DRAFT         Working copy name (default: current working copy).
  --operations JSON_FILE
                        Commit a JSON file of media add operations together;
                        see docs/timelines/batch-operations.md.
  --clip CLIP           Clip by address (c30.cover), layer name, asset key, id
                        or prefix, element, or on-screen text.
  --near NEAR           With --clip: the match nearest this word or time.
  --add-media FILE|HANDLE|KEY
                        Add an audio media clip; audio tracks stay independent
                        of picture cuts (needs --track and --on;
                        --for/--until/--trim-in/--trim-out/--gain-db/--id
                        optional).
  --add-layer ELEMENT   Add media directly through the commit door, including
                        the first clip (--layer-asset FILE|HANDLE|KEY --on
                        SECONDS --for SECONDS --track V1). Other layers (type,
                        sprite, snap-plate ...) edit the cut on screen at --on
                        MOMENT (--layer NAME, --layer-asset ASSET,
                        --for/--until, --set k=v, --track optional).
  --layer NAME          Layer name for --add-layer (default: its asset or
                        element name).
  --layer-asset ASSET   Asset (key, file or media handle) for --add-layer.
  --track TRACK         Track for --add-layer, or the audio track for --add-
                        media (music, vo, sfx ...).
  --id ID               Clip id for --add-media or --add-layer.
  --trim-in SECONDS     Set a media clip's source in point; its film start
                        stays and its length follows.
  --trim-out SECONDS    Set a media clip's source out point; its film start
                        stays and its length follows.
  --slip SECONDS        Move a media clip's source window while its film
                        position and length stay fixed.
  --set SET_VALUES
  --swap-asset KEY|FILE|HANDLE|KEY=HANDLE
                        Point the clip at an asset: a registry key, a local
                        file, or project media (run:RUN/PORT#n,
                        task:TASK/PORT#n, ref:NAME, sha256:DIGEST). Name new
                        media yourself with KEY=HANDLE
                        (BROOM=run:RUN/sprites#0).
  --replace-asset KEY=HANDLE
                        Repoint every clip using KEY to new project media,
                        keeping the key (run:..., task:..., ref:...,
                        sha256:...).
  --on ON               Start on a moment: "viral", after "Astrid", beat 2
                        after "Astrid", c22, +0.8s.
  --until UNTIL         End on a moment (its start stays): "Astrid", after
                        "viral", c26.
  --for, --duration SECONDS
                        A literal length in seconds (prefer --until when the
                        end means something).
  --extend EXTEND
  --nudge NUDGE
  --nudge-frames NUDGE_FRAMES
  --close-gap-before CLOSE_GAP_BEFORE
  --at AT               Start the clip at this time (seconds or m:ss).
  --at-word AT_WORD     Start the clip at this word.
  --n N                 Which occurrence of --at-word (1-based).
  --offset OFFSET       Seconds after the word or time.
  --split CUT           Split this cut at --on MOMENT.
  --add-cut             Add a cut at --on MOMENT (see --after).
  --cut CUT             Cut number or id; alone, the cut's picture clip.
  --cut-id ID           The new cut's id for --split/--add-cut (default: the
                        next free).
  --picture KEY|FILE|HANDLE
                        The new cut's picture for --split/--add-cut.
  --why TEXT            With --cut: why the cut is there (the sheet's why:
                        line).
  --hold {deliberate,off}
                        With --cut: mark the cut's hold deliberate (or off).
  --fit-sequence        Fit the clip's whole step sequence into --on/--until
                        as one unit.
  --shape-from TL[@REV]
                        With --fit-sequence: restore the shape of the same
                        sequence in another timeline.
  --film-end MOMENT     Where the film ends, as a moment: --film-end 'after
                        "Astrid" in n27 +2.5s'. The last picture and
                        everything that ends with the film hold to it; the
                        music keeps its ending. Not with a clip selector.
  --retime              Move every anchored clip back onto its word.
  --insert TIME:SECONDS
                        Insert silence/time at TIME (e.g. 1:02:0.5), moving
                        everything after it later.
  --keep                Accept an orphaned clip where it is (a fixed time, no
                        moment); it stops blocking commit.
  --clear-asset         Empty the clip's asset (it stays on the timeline).
  --allow-new-params    Let --set write a param the element does not declare.
  --beats FILE|HANDLE|keep
                        Attach a beat grid to the clip from a file or handle
                        (or keep its own).
  --verify              After saving, compare the published film and the
                        working copy at the changed frames.
  --labels              With --at, draw each visible layer's address and box
                        on the verification page.
  --timings             With --at / --verify: where the time went (startup,
                        comparison, end to end) for this verify.
  --gap-after LINE=SECONDS
                        Set the declared silence after a line; repeat to set
                        several lines.
  --remove-line LINE    Remove a narration line.
  --replace-line, --line LINE
                        Replace one line's selected take and word timings.
  --insert-line LINE    Insert a line after --after.
  --from-script PATH    Apply a JSON narration script and its local takes.
  --take TAKE           Selected WAV or registered take for --replace-
                        line/--insert-line.
  --words WORDS         Word-timing JSON for --replace-line/--insert-line.
  --after AFTER         Existing line after which --insert-line is placed.
  --insert-gap-after, --gap INSERT_GAP_AFTER
                        Declared gap after a newly inserted line, in seconds.
  --text, --line-text LINE_TEXT
                        Narration text to bind with a replacement or
                        insertion.
  --takes TAKES         Take directory used by --from-script.
  --gaps, --script-gaps
                        Use script-declared gaps when applying --from-script.
  --music {keep-end,plays-on}
                        how the music bed follows a re-time: keep-end
                        (default) cuts it at a bar with a crossfade so its
                        ending stays on the film's end; plays-on keeps it
                        whole
  --crossfade TOKEN [TOKEN ...]
                        Crossfade clips A and B on one audio track; optional
                        third token curve=NAME (default: equal-power; curves:
                        linear, equal-power, exponential-fast, exponential-
                        slow, s-curve). With --over, moves B's start to create
                        that overlap.
  --over SECONDS        With --crossfade: requested overlap; keeps A fixed and
                        moves B's start.
  --remove
  --sweep               After saving, compare every cut when an edit re-flows
                        the film, touches more than three cuts, or --sweep is
                        given.
  --no-sweep            Skip the automatic whole-film sweep after an edit.
  --dry-run             Preview a media add, move or trim without accepting a
                        publication.
  --idempotency-key IDEMPOTENCY_KEY
                        Caller idempotency key (a fresh key is generated when
                        absent).
  --json                Print the exact SDK envelope
                        (ok/data/error/receipt/idempotency_key).

look (clip-level; see clip_fields):
  --entrance NAME [DURATION] [ease=E] [NAME [DURATION] [ease=E] ...]
                        An entrance: 'fade 8f', 'fade 12f ease=out', 'fade-up
                        0.4s', 'scale-in 18f', 'slide-left 12f', or none.
                        ease= is linear (default), in, out, in-out or step.
  --exit NAME [DURATION] [ease=E] [NAME [DURATION] [ease=E] ...]
                        An exit: 'fade 12f', 'fade 12f ease=in' or 'slide-up
                        12f'.
  --fade-in DURATION [ease=E|curve=NAME] [DURATION [ease=E|curve=NAME] ...]
                        A fade in, e.g. '8f' or '0.4s'; audio also accepts
                        curve=NAME (linear, equal-power, exponential-fast,
                        exponential-slow, s-curve).
  --fade-out DURATION [ease=E|curve=NAME] [DURATION [ease=E|curve=NAME] ...]
                        A fade out, e.g. '8f' or '0.4s'; audio also accepts
                        curve=NAME (linear, equal-power, exponential-fast,
                        exponential-slow, s-curve).
  --opacity VALUE       Opacity 0..1, e.g. '0.6'.
  --volume GAIN         Gain or dB, e.g. '0.5', 'mute' or '+2dB' (audio and
                        footage). A negative dB needs `--volume=-3dB` or
                        `--gain-db -3`.
  --gain-db DB          Volume in dB, e.g. '-3' (same as `--volume=-3dB`;
                        audio and footage).

  --timings  Print client stage timings to stderr.

### Command: media list --project cold-read-project
28 result(s)
  created_at=2026-12-01T14:37:33.619+00:00
  created_at=2026-12-01T14:53:25.512+00:00
  created_at=2026-12-01T14:53:25.515+00:00
  created_at=2026-12-01T15:06:08.306+00:00
  created_at=2026-12-01T15:06:10.586+00:00
  created_at=2026-12-01T15:06:10.587+00:00
  created_at=2026-12-01T15:06:10.588+00:00
  created_at=2026-12-01T15:06:14.860+00:00
  created_at=2026-12-01T15:07:12.220+00:00
  created_at=2026-12-01T15:07:12.221+00:00
  created_at=2026-12-01T15:07:12.221+00:00
  created_at=2026-12-01T15:15:16.630+00:00
  created_at=2026-12-01T15:15:16.631+00:00
  created_at=2026-12-01T15:18:32.166+00:00
  created_at=2026-12-01T15:18:32.167+00:00
  created_at=2026-12-01T15:19:55.651+00:00
  created_at=2026-12-01T15:19:55.652+00:00
  created_at=2026-12-01T15:24:50.809+00:00
  created_at=2026-12-01T15:24:50.810+00:00
  created_at=2026-12-01T15:30:14.292+00:00
  created_at=2026-12-01T15:30:14.293+00:00
  created_at=2026-12-01T15:30:21.683+00:00
  created_at=2026-12-01T15:30:21.684+00:00
  created_at=2026-12-01T15:40:12.073+00:00
  created_at=2026-12-01T15:40:12.074+00:00
  created_at=2026-12-01T15:45:14.739+00:00
  created_at=2026-12-01T15:45:14.740+00:00
  created_at=2026-12-01T15:46:11.814+00:00

### Command: media list --project cold-read-project --json | select matching filename
{"data":[[{"created_at":"2026-12-01T14:37:33.619+00:00","digest":"sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0","filename":"glass-orchard-source.mp4","media_type":"video/mp4","object_id":"sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0","relation":"managed","size":33092,"version":1},{"created_at":"2026-12-01T14:53:25.512+00:00","digest":"sha256:5806f230d083991c90c4b2a1c88d7883300f6f771b117c64a8b5d0f696b28a9b","filename":"timeline-glass-orchard-rough-png.png","media_type":"image/png","object_id":"sha256:5806f230d083991c90c4b2a1c88d7883300f6f771b117c64a8b5d0f696b28a9b","relation":"managed","size":5567,"version":1},{"created_at":"2026-12-01T14:53:25.515+00:00","digest":"sha256:313c4576fdc2a954c4e96ee0c6573505f8e1bd3744669c947294d2b28276178b","filename":"timeline-glass-orchard-rough-md.md","media_type":"text/markdown","object_id":"sha256:313c4576fdc2a954c4e96ee0c6573505f8e1bd3744669c947294d2b28276178b","relation":"managed","size":805,"version":1},{"created_at":"2026-12-01T15:06:08.306+00:00","digest":"sha256:f78b050f3aa04d9d57c2490aedf4d63f753572179aef0f4382f93da6272e8772","filename":"timeline-snapshot.json","media_type":"application/json","object_id":"sha256:f78b050f3aa04d9d57c2490aedf4d63f753572179aef0f4382f93da6272e8772","relation":"managed","size":8506,"version":1},{"created_at":"2026-12-01T15:06:10.586+00:00","digest":"sha256:1669031a0932f04cc942e21d19b81d981a4bf62f62eefb06f895fada06f6ecf9","filename":"manifest.json","media_type":"application/json","object_id":"sha256:1669031a0932f04cc942e21d19b81d981a4bf62f62eefb06f895fada06f6ecf9","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:06:10.587+00:00","digest":"sha256:b2ed6b2055c218eca68eeff7f6440951e1874be6886f7574c04be01b4fe0c81e","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:b2ed6b2055c218eca68eeff7f6440951e1874be6886f7574c04be01b4fe0c81e","relation":"managed","size":66682,"version":1},{"created_at":"2026-12-01T15:06:10.588+00:00","digest":"sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","filename":"job.stdout.log","media_type":"text/plain","object_id":"sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","relation":"managed","size":0,"version":1},{"created_at":"2026-12-01T15:06:14.860+00:00","digest":"sha256:6cd47dcd42f32171a7464cf665ed16dbda5c10178be68880f779a88baae3305a","filename":"timeline-snapshot.json","media_type":"application/json","object_id":"sha256:6cd47dcd42f32171a7464cf665ed16dbda5c10178be68880f779a88baae3305a","relation":"managed","size":1571,"version":1},{"created_at":"2026-12-01T15:07:12.220+00:00","digest":"sha256:697c7cb17bd933db5309cdacfcb33b52c4874b8a6e1484535373ff1e4ede6328","filename":"silver-seed-source-review.mp4","media_type":"video/mp4","object_id":"sha256:697c7cb17bd933db5309cdacfcb33b52c4874b8a6e1484535373ff1e4ede6328","relation":"managed","size":46185,"version":1},{"created_at":"2026-12-01T15:07:12.221+00:00","digest":"sha256:12c34acdfdc682ba6341fc562173e28b3522531a10a24bc6573d293f34dd5ed1","filename":"silver-seed-source-review.mp4.provenance.json","media_type":"application/json","object_id":"sha256:12c34acdfdc682ba6341fc562173e28b3522531a10a24bc6573d293f34dd5ed1","relation":"managed","size":9871,"version":1},{"created_at":"2026-12-01T15:07:12.221+00:00","digest":"sha256:ae3c56e4e1207b0c2afc8171a31e71d244bd11f8c9264edbeccf413da50d775b","filename":"job.stdout.log","media_type":"text/plain","object_id":"sha256:ae3c56e4e1207b0c2afc8171a31e71d244bd11f8c9264edbeccf413da50d775b","relation":"managed","size":164,"version":1},{"created_at":"2026-12-01T15:15:16.630+00:00","digest":"sha256:bbbaeb88ddf91eb23743c4e741bcc63ff9164dd1ec636f823a5b78548ba76794","filename":"manifest.json","media_type":"application/json","object_id":"sha256:bbbaeb88ddf91eb23743c4e741bcc63ff9164dd1ec636f823a5b78548ba76794","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:15:16.631+00:00","digest":"sha256:b03fd1e3bed8e243033ea4c4c783d83c6483cff3b1b7a3a4d857bfa8c42e6714","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:b03fd1e3bed8e243033ea4c4c783d83c6483cff3b1b7a3a4d857bfa8c42e6714","relation":"managed","size":66682,"version":1},{"created_at":"2026-12-01T15:18:32.166+00:00","digest":"sha256:2e88af913d79bdaacfd5bbfacc1ec11f5d24544c56fd1807905c71d7f987988b","filename":"manifest.json","media_type":"application/json","object_id":"sha256:2e88af913d79bdaacfd5bbfacc1ec11f5d24544c56fd1807905c71d7f987988b","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:18:32.167+00:00","digest":"sha256:9a0a982515c8b2d1484076fe6578a237009ddab14f1e92111e04ad9e1bf1e984","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:9a0a982515c8b2d1484076fe6578a237009ddab14f1e92111e04ad9e1bf1e984","relation":"managed","size":66675,"version":1},{"created_at":"2026-12-01T15:19:55.651+00:00","digest":"sha256:e95201b26492d413a729c2399459ed23449ae8f95876994a85dd84f4cfadfa6d","filename":"copper-seed-source-review-2.mp4.provenance.json","media_type":"application/json","object_id":"sha256:e95201b26492d413a729c2399459ed23449ae8f95876994a85dd84f4cfadfa6d","relation":"managed","size":9875,"version":1},{"created_at":"2026-12-01T15:19:55.652+00:00","digest":"sha256:f6147eca6ad4e2763f9a1f5a36bbdfd62cea97afd27a2fd23a4322d53c56ffd9","filename":"job.stdout.log","media_type":"text/plain","object_id":"sha256:f6147eca6ad4e2763f9a1f5a36bbdfd62cea97afd27a2fd23a4322d53c56ffd9","relation":"managed","size":166,"version":1},{"created_at":"2026-12-01T15:24:50.809+00:00","digest":"sha256:ac9d626ddebf08f92a2950b00be907a688e093eb6c046ce80cf65d7b814d966a","filename":"manifest.json","media_type":"application/json","object_id":"sha256:ac9d626ddebf08f92a2950b00be907a688e093eb6c046ce80cf65d7b814d966a","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:24:50.810+00:00","digest":"sha256:0534eb6460c69b1a95f8926640d75448c9f910b6d3d8261dc86ee7ccc14ce0b5","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:0534eb6460c69b1a95f8926640d75448c9f910b6d3d8261dc86ee7ccc14ce0b5","relation":"managed","size":66677,"version":1},{"created_at":"2026-12-01T15:30:14.292+00:00","digest":"sha256:aaa1d744744ce550ba3ec6de25045cc7e5513e56921bd5a310333867bc24f50a","filename":"manifest.json","media_type":"application/json","object_id":"sha256:aaa1d744744ce550ba3ec6de25045cc7e5513e56921bd5a310333867bc24f50a","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:30:14.293+00:00","digest":"sha256:411b53db89f8b6df4398187121a98520c020707ec43ba54ffad5f3aac98a94d7","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:411b53db89f8b6df4398187121a98520c020707ec43ba54ffad5f3aac98a94d7","relation":"managed","size":66679,"version":1},{"created_at":"2026-12-01T15:30:21.683+00:00","digest":"sha256:f2cbcd6ff27f2de0d5e5caff5fe5eeba77563d3c5aae763613a0a04a4a1315be","filename":"golden-seed-source-review.mp4.provenance.json","media_type":"application/json","object_id":"sha256:f2cbcd6ff27f2de0d5e5caff5fe5eeba77563d3c5aae763613a0a04a4a1315be","relation":"managed","size":9871,"version":1},{"created_at":"2026-12-01T15:30:21.684+00:00","digest":"sha256:67a4123d58fd18d22f92a12ed216f66792b276f06dc42524aac1ccea373aeb68","filename":"job.stdout.log","media_type":"text/plain","object_id":"sha256:67a4123d58fd18d22f92a12ed216f66792b276f06dc42524aac1ccea373aeb68","relation":"managed","size":164,"version":1},{"created_at":"2026-12-01T15:40:12.073+00:00","digest":"sha256:b92d6f729236feac72b3f511162d1f818b691ff9121789a8beda4ce7b9e1a02b","filename":"manifest.json","media_type":"application/json","object_id":"sha256:b92d6f729236feac72b3f511162d1f818b691ff9121789a8beda4ce7b9e1a02b","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:40:12.074+00:00","digest":"sha256:7a038112e1a3244d84906cb6f19e4ac2f59ff0b87c1bed75009a9d1047f36a85","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:7a038112e1a3244d84906cb6f19e4ac2f59ff0b87c1bed75009a9d1047f36a85","relation":"managed","size":66675,"version":1},{"created_at":"2026-12-01T15:45:14.739+00:00","digest":"sha256:53f5222ff1b2a84edefabe0d05671cfcae05a309ca95b5e15d3fbe8126c40cad","filename":"manifest.json","media_type":"application/json","object_id":"sha256:53f5222ff1b2a84edefabe0d05671cfcae05a309ca95b5e15d3fbe8126c40cad","relation":"managed","size":4556,"version":1},{"created_at":"2026-12-01T15:45:14.740+00:00","digest":"sha256:ada42a7ad856bde62230f6a369bd01b6f6f23969810223343e67ceb6ff51e8f7","filename":"filmstrip-bundle.zip","media_type":"application/zip","object_id":"sha256:ada42a7ad856bde62230f6a369bd01b6f6f23969810223343e67ceb6ff51e8f7","relation":"managed","size":66676,"version":1},{"created_at":"2026-12-01T15:46:11.814+00:00","digest":"sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a","filename":"jade-seed-hopeful-temp-voice.wav","media_type":"audio/x-wav","object_id":"sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a","relation":"managed","size":270702,"version":1}],null],"error":null,"idempotency_key":"","ok":true,"receipt":null}
afd27a2fd23a4322d53c56ffd9",
        "filename": "job.stdout.log",
        "media_type": "text/plain",
        "object_id": "sha256:f6147eca6ad4e2763f9a1f5a36bbdfd62cea97afd27a2fd23a4322d53c56ffd9",
        "relation": "managed",
        "size": 166,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:24:50.809+00:00",
        "digest": "sha256:ac9d626ddebf08f92a2950b00be907a688e093eb6c046ce80cf65d7b814d966a",
        "filename": "manifest.json",
        "media_type": "application/json",
        "object_id": "sha256:ac9d626ddebf08f92a2950b00be907a688e093eb6c046ce80cf65d7b814d966a",
        "relation": "managed",
        "size": 4556,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:24:50.810+00:00",
        "digest": "sha256:0534eb6460c69b1a95f8926640d75448c9f910b6d3d8261dc86ee7ccc14ce0b5",
        "filename": "filmstrip-bundle.zip",
        "media_type": "application/zip",
        "object_id": "sha256:0534eb6460c69b1a95f8926640d75448c9f910b6d3d8261dc86ee7ccc14ce0b5",
        "relation": "managed",
        "size": 66677,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:30:14.292+00:00",
        "digest": "sha256:aaa1d744744ce550ba3ec6de25045cc7e5513e56921bd5a310333867bc24f50a",
        "filename": "manifest.json",
        "media_type": "application/json",
        "object_id": "sha256:aaa1d744744ce550ba3ec6de25045cc7e5513e56921bd5a310333867bc24f50a",
        "relation": "managed",
        "size": 4556,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:30:14.293+00:00",
        "digest": "sha256:411b53db89f8b6df4398187121a98520c020707ec43ba54ffad5f3aac98a94d7",
        "filename": "filmstrip-bundle.zip",
        "media_type": "application/zip",
        "object_id": "sha256:411b53db89f8b6df4398187121a98520c020707ec43ba54ffad5f3aac98a94d7",
        "relation": "managed",
        "size": 66679,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:30:21.683+00:00",
        "digest": "sha256:f2cbcd6ff27f2de0d5e5caff5fe5eeba77563d3c5aae763613a0a04a4a1315be",
        "filename": "golden-seed-source-review.mp4.provenance.json",
        "media_type": "application/json",
        "object_id": "sha256:f2cbcd6ff27f2de0d5e5caff5fe5eeba77563d3c5aae763613a0a04a4a1315be",
        "relation": "managed",
        "size": 9871,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:30:21.684+00:00",
        "digest": "sha256:67a4123d58fd18d22f92a12ed216f66792b276f06dc42524aac1ccea373aeb68",
        "filename": "job.stdout.log",
        "media_type": "text/plain",
        "object_id": "sha256:67a4123d58fd18d22f92a12ed216f66792b276f06dc42524aac1ccea373aeb68",
        "relation": "managed",
        "size": 164,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:40:12.073+00:00",
        "digest": "sha256:b92d6f729236feac72b3f511162d1f818b691ff9121789a8beda4ce7b9e1a02b",
        "filename": "manifest.json",
        "media_type": "application/json",
        "object_id": "sha256:b92d6f729236feac72b3f511162d1f818b691ff9121789a8beda4ce7b9e1a02b",
        "relation": "managed",
        "size": 4556,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:40:12.074+00:00",
        "digest": "sha256:7a038112e1a3244d84906cb6f19e4ac2f59ff0b87c1bed75009a9d1047f36a85",
        "filename": "filmstrip-bundle.zip",
        "media_type": "application/zip",
        "object_id": "sha256:7a038112e1a3244d84906cb6f19e4ac2f59ff0b87c1bed75009a9d1047f36a85",
        "relation": "managed",
        "size": 66675,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:45:14.739+00:00",
        "digest": "sha256:53f5222ff1b2a84edefabe0d05671cfcae05a309ca95b5e15d3fbe8126c40cad",
        "filename": "manifest.json",
        "media_type": "application/json",
        "object_id": "sha256:53f5222ff1b2a84edefabe0d05671cfcae05a309ca95b5e15d3fbe8126c40cad",
        "relation": "managed",
        "size": 4556,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:45:14.740+00:00",
        "digest": "sha256:ada42a7ad856bde62230f6a369bd01b6f6f23969810223343e67ceb6ff51e8f7",
        "filename": "filmstrip-bundle.zip",
        "media_type": "application/zip",
        "object_id": "sha256:ada42a7ad856bde62230f6a369bd01b6f6f23969810223343e67ceb6ff51e8f7",
        "relation": "managed",
        "size": 66676,
        "version": 1
      },
      {
        "created_at": "2026-12-01T15:46:11.814+00:00",
        "digest": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
        "filename": "jade-seed-hopeful-temp-voice.wav",
        "media_type": "audio/x-wav",
        "object_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
        "relation": "managed",
        "size": 270702,
        "version": 1
      }
    ],
    null
  ],
  "error": null,
  "idempotency_key": "",
  "ok": true,
  "receipt": null
}

### Command: dry-run add voice-over at 0.4s, four-second span
--add-media needs --track TRACK and --on MOMENT

### Command: dry-run add voice-over at 0.4s for 1.41s
these commit options require a media layer add, literal move or trim; other edits use a detached working copy. For a first clip: timelines edit TL --project P --add-layer media --layer-asset image.png --on 0 --for 3 --track V1 --idempotency-key KEY --json

### Command: timelines checkout --help
usage: astrid timelines checkout [-h] [--project PROJECT] [--from FROM_REF]
                                 [--draft DRAFT] [--fresh] [--json]
                                 ref

positional arguments:
  ref                Timeline id or slug to check out.

options:
  -h, --help         show this help message and exit
  --project PROJECT  Owning project id or immutable slug. When omitted, use
                     the workspace runtime's current project.
  --from FROM_REF    Adopt content from another timeline into this working
                     copy.
  --draft DRAFT      Working copy name (default: current working copy).
  --fresh            Check out the current head instead of reusing the
                     selected working copy.
  --json             Print the exact SDK envelope
                     (ok/data/error/receipt/idempotency_key); default output.

  --timings  Print client stage timings to stderr.

### Command: inspect Timeline API signatures
Timeline.open (project=None, timeline=None, *, client=None, outbox_path=None)
Timeline.commit (self, label_or_fn='Timeline edit', *, label=None, merge='fields', dry_run=False, reads=None, key=None, idempotency_key=None, pending=None, _original_base=None, _overwrite=False)
Timeline.add (self, source, *, at, hold=None, duration=None, track=None, id=None, clip_id=None, **options)
Timeline.add_audio None

### Command: Timeline SDK dry-run hopeful low-fidelity sequence
{
  "ok": true,
  "data": {
    "base_publication_id": "txn-af4e292c177646b38749a7eb4591ea90",
    "base_revision_id": "authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927",
    "canonical_document": {
      "dependency_manifest": {
        "documents": [],
        "internal_timelines": [],
        "media": [
          {
            "content_digest": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0",
            "media_id": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0"
          },
          {
            "content_digest": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
            "media_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a"
          }
        ],
        "shots": []
      },
      "internal_timeline_revisions": [],
      "parent_revision": {
        "content_digest": "sha256:bb88c09edf757a44ef7eba1be2a2c1c4b3e99e2def191bb1ed2d26074e2b3ec4",
        "payload": {
          "clips": [
            {
              "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
              "at": 0.0,
              "clipType": "media",
              "from": 0,
              "hold": 4.0,
              "id": "glass-orchard-source",
              "speed": 1,
              "to": 4.0,
              "track": "V1"
            },
            {
              "asset": "media-ac317df42e494a6baa07b6a57c92607b",
              "at": 0.55,
              "clipType": "audio",
              "from": 0,
              "hold": 1.4095,
              "id": "jade-seed-temp-eli-line",
              "speed": 1,
              "to": 1.4095,
              "track": "vo"
            }
          ],
          "config": {
            "clips": [
              {
                "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                "at": 0.0,
                "clipType": "media",
                "from": 0,
                "hold": 4.0,
                "id": "glass-orchard-source",
                "speed": 1,
                "to": 4.0,
                "track": "V1"
              },
              {
                "asset": "media-ac317df42e494a6baa07b6a57c92607b",
                "at": 0.55,
                "clipType": "audio",
                "from": 0,
                "hold": 1.4095,
                "id": "jade-seed-temp-eli-line",
                "speed": 1,
                "to": 1.4095,
                "track": "vo"
              }
            ],
            "output": {
              "background": null,
              "background_scale": null,
              "file": "output.mp4",
              "fps": 24,
              "resolution": "1920x1080"
            },
            "theme_overrides": {
              "visual": {
                "canvas": {
                  "fps": 24,
                  "height": 1080,
                  "width": 1920
                }
              }
            },
            "tracks": [
              {
                "blendMode": "normal",
                "fit": "contain",
                "id": "V1",
                "kind": "visual",
                "label": "V1",
                "opacity": 1,
                "scale": 1
              },
              {
                "blendMode": "normal",
                "fit": "contain",
                "id": "A1",
                "kind": "audio",
                "label": "A1",
                "opacity": 1,
                "scale": 1
              },
              {
                "app": {
                  "clipPlacementVersion": 1,
                  "scaleAppliesToPositionedClips": true
                },
                "id": "vo",
                "kind": "audio",
                "label": "vo"
              }
            ]
          },
          "name": "Glass Orchard Rough Cut",
          "occurrences": [],
          "registry": {
            "assets": {
              "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67": {
                "duration": 4.0,
                "generationId": "generation-task-5e71c81cbde94bf98cef9316375f17e0",
                "media_id": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0",
                "resolution": "960x540",
                "type": "video",
                "variantId": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67"
              },
              "media-ac317df42e494a6baa07b6a57c92607b": {
                "duration": 1.4095,
                "generationId": "generation-task-583d1084981b40a8aff677b746db5bea",
                "media_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
                "type": "audio",
                "variantId": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
              }
            }
          },
          "slug": "glass-orchard-rough-cut"
        },
        "revision_id": "authoring-parent-revision-57fccdbe46266cbb0a9824c178885558562a230bc4aae28db9ace615c30efd2d"
      },
      "project_id": "804689bd9fa342fb9455e4eefc1cffff",
      "schema_version": 1,
      "shot_revisions": [],
      "timeline_id": "glass-orchard-rough"
    },
    "commands": [
      {
        "args": {
          "row": {
            "app": {
              "clipPlacementVersion": 1,
              "scaleAppliesToPositionedClips": true
            },
            "id": "vo",
            "kind": "audio",
            "label": "vo"
          }
        },
        "authorship": {
          "parent/track:vo::": "direct"
        },
        "bindings": {},
        "created": [
          "parent/track:vo"
        ],
        "expect": {
          "parent/track:vo::": {
            "state": "absent"
          }
        },
        "intent": {},
        "op": "track.create",
        "reads": [
          {
            "path": [],
            "ref": "parent/track:vo",
            "state": {
              "state": "absent"
            }
          }
        ],
        "resolved": [],
        "schema_version": 1,
        "select": "parent",
        "selections": [
          {
            "boundaries": [
              "parent/track:V1",
              "parent/track:A1"
            ],
            "key": "track.create",
            "members": [
              "parent/track:V1",
              "parent/track:A1"
            ],
            "order": [
              "parent/track:V1",
              "parent/track:A1"
            ],
            "owner": "parent",
            "policy": "guard-membership",
            "query_version": 1
          }
        ],
        "version": "1"
      },
      {
        "args": {
          "media": {
            "asset": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf",
            "catalog_digest": "sha256:bc38d17455d79d66ac5f8b156fbef722a797c52f87a63c01072d55c4ece0187f",
            "generation_id": "generation-task-583d1084981b40a8aff677b746db5bea",
            "object_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
            "variant_id": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
          },
          "row": {
            "asset": "media-ac317df42e494a6baa07b6a57c92607b",
            "at": 0.55,
            "clipType": "audio",
            "from": 0,
            "hold": 1.4095,
            "id": "jade-seed-temp-eli-line",
            "speed": 1,
            "to": 1.4095,
            "track": "vo"
          }
        },
        "authorship": {
          "parent/asset:media-ac317df42e494a6baa07b6a57c92607b::": "direct",
          "parent/clip:jade-seed-temp-eli-line::": "direct"
        },
        "bindings": {
          "media.track": "parent/track:vo"
        },
        "created": [
          "parent/asset:media-ac317df42e494a6baa07b6a57c92607b",
          "parent/clip:jade-seed-temp-eli-line"
        ],
        "expect": {
          "parent/asset:media-ac317df42e494a6baa07b6a57c92607b::": {
            "state": "absent"
          },
          "parent/clip:jade-seed-temp-eli-line::": {
            "state": "absent"
          }
        },
        "intent": {},
        "op": "clip.add-media",
        "reads": [
          {
            "path": [
              "config",
              "output",
              "fps"
            ],
            "ref": "parent",
            "state": {
              "state": "present",
              "value": 24
            }
          },
          {
            "path": [
              "source_window"
            ],
            "ref": "parent/source",
            "state": {
              "state": "absent"
            }
          },
          {
            "path": [],
            "ref": "parent/collection:track",
            "state": {
              "state": "present",
              "value": {
                "config": {
                  "state": "present",
                  "value": {}
                },
                "members": {
                  "state": "present",
                  "value": []
                }
              }
            }
          },
          {
            "path": [],
            "ref": "parent/track:vo",
            "state": {
              "state": "present",
              "value": {
                "app": {
                  "clipPlacementVersion": 1,
                  "scaleAppliesToPositionedClips": true
                },
                "id": "vo",
                "kind": "audio",
                "label": "vo"
              }
            }
          },
          {
            "path": [],
            "ref": "parent/collection:occurrence",
            "state": {
              "state": "present",
              "value": {
                "container": "array"
              }
            }
          },
          {
            "path": [],
            "ref": "parent/collection:asset",
            "state": {
              "state": "present",
              "value": {
                "0": {
                  "assets": {
                    "state": "present",
                    "value": {}
                  },
                  "registry": {
                    "state": "present",
                    "value": {}
                  }
                },
                "1": {
                  "assets": {
                    "state": "absent"
                  },
                  "registry": {
                    "state": "absent"
                  }
                }
              }
            }
          },
          {
            "path": [],
            "ref": "parent/asset:media-ac317df42e494a6baa07b6a57c92607b",
            "state": {
              "state": "absent"
            }
          },
          {
            "path": [],
            "ref": "parent/collection:clip",
            "state": {
              "state": "present",
              "value": {
                "config": {
                  "state": "present",
                  "value": {}
                },
                "members": {
                  "state": "present",
                  "value": []
                },
                "payload_members": {
                  "state": "present",
                  "value": []
                }
              }
            }
          },
          {
            "path": [],
            "ref": "parent/clip:jade-seed-temp-eli-line",
            "state": {
              "state": "absent"
            }
          }
        ],
        "resolved": [],
        "schema_version": 1,
        "select": "parent",
        "selections": [
          {
            "boundaries": [
              "parent/track:V1",
              "parent/track:A1",
              "parent/track:vo"
            ],
            "key": "collection.tracks",
            "members": [
              "parent/track:V1",
              "parent/track:A1",
              "parent/track:vo"
            ],
            "order": [
              "parent/track:V1",
              "parent/track:A1",
              "parent/track:vo"
            ],
            "owner": "parent",
            "policy": "guard-membership",
            "query_version": 1
          },
          {
            "boundaries": [],
            "key": "collection.occurrences",
            "members": [],
            "order": [],
            "owner": "parent",
            "policy": "guard-membership",
            "query_version": 1
          },
          {
            "boundaries": [
              "parent/clip:glass-orchard-source"
            ],
            "key": "collection.clips",
            "members": [
              "parent/clip:glass-orchard-source"
            ],
            "order": [
              "parent/clip:glass-orchard-source"
            ],
            "owner": "parent",
            "policy": "guard-membership",
            "query_version": 1
          }
        ],
        "version": "1"
      }
    ],
    "compiler_version": "authoring-bundle-1",
    "document_digest": "sha256:54a5c727a9eb1471fe94041def082d47bfa07017eaf12c073ccb7ca19ce2d6a4",
    "evaluated_head": {
      "publication_id": "txn-af4e292c177646b38749a7eb4591ea90",
      "revision_id": "authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927"
    },
    "id_map": {},
    "merge_mode": "atomic",
    "provider_version": "astrid-v1",
    "status": "preview",
    "steps": [
      {
        "command_ordinals": [
          0,
          1
        ],
        "dependencies": [
          {
            "kind": "scope",
            "path": [],
            "ref": "timeline"
          },
          {
            "kind": "field",
            "path": [
              "config",
              "output",
              "fps"
            ],
            "ref": "parent",
            "state": {
              "state": "present",
              "value": 24
            }
          },
          {
            "kind": "field",
            "path": [
              "config",
              "source_window"
            ],
            "ref": "parent",
            "state": {
              "state": "absent"
            }
          },
          {
            "kind": "collection",
            "members": [
              "A1",
              "V1",
              "vo"
            ],
            "order": [
              "V1",
              "A1",
              "vo"
            ],
            "path": [
              "config",
              "tracks"
            ],
            "ref": "parent"
          },
          {
            "kind": "field",
            "path": [
              "config",
              "tracks",
              "id:vo"
            ],
            "ref": "parent",
            "state": {
              "state": "present",
              "value": {
                "app": {
                  "clipPlacementVersion": 1,
                  "scaleAppliesToPositionedClips": true
                },
                "id": "vo",
                "kind": "audio",
                "label": "vo"
              }
            }
          },
          {
            "kind": "collection",
            "members": [],
            "order": [],
            "path": [
              "occurrences"
            ],
            "ref": "parent"
          },
          {
            "kind": "field",
            "path": [
              "registry"
            ],
            "ref": "parent",
            "state": {
              "state": "present",
              "value": {
                "assets": {
                  "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67": {
                    "duration": 4.0,
                    "generationId": "generation-task-5e71c81cbde94bf98cef9316375f17e0",
                    "media_id": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0",
                    "resolution": "960x540",
                    "type": "video",
                    "variantId": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67"
                  }
                }
              }
            }
          },
          {
            "kind": "field",
            "path": [
              "config",
              "registry"
            ],
            "ref": "parent",
            "state": {
              "state": "absent"
            }
          },
          {
            "kind": "collection",
            "members": [
              "glass-orchard-source"
            ],
            "order": [
              "glass-orchard-source"
            ],
            "path": [
              "config",
              "clips"
            ],
            "ref": "parent"
          }
        ],
        "id": "step-1",
        "intent": "",
        "label": "Add media",
        "patch": [
          {
            "before": {
              "state": "present",
              "value": [
                {
                  "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                  "at": 0.0,
                  "clipType": "media",
                  "from": 0,
                  "hold": 4.0,
                  "id": "glass-orchard-source",
                  "speed": 1,
                  "to": 4.0,
                  "track": "V1"
                }
              ]
            },
            "op": "set",
            "path": [
              "config",
              "clips"
            ],
            "ref": "parent",
            "value": [
              {
                "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                "at": 0.0,
                "clipType": "media",
                "from": 0,
                "hold": 4.0,
                "id": "glass-orchard-source",
                "speed": 1,
                "to": 4.0,
                "track": "V1"
              },
              {
                "asset": "media-ac317df42e494a6baa07b6a57c92607b",
                "at": 0.55,
                "clipType": "audio",
                "from": 0,
                "hold": 1.4095,
                "id": "jade-seed-temp-eli-line",
                "speed": 1,
                "to": 1.4095,
                "track": "vo"
              }
            ]
          },
          {
            "before": {
              "state": "absent"
            },
            "op": "set",
            "path": [
              "config",
              "registry",
              "assets",
              "media-ac317df42e494a6baa07b6a57c92607b"
            ],
            "ref": "parent",
            "value": {
              "duration": 1.4095,
              "generationId": "generation-task-583d1084981b40a8aff677b746db5bea",
              "media_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
              "type": "audio",
              "variantId": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
            }
          },
          {
            "before": {
              "state": "present",
              "value": [
                {
                  "blendMode": "normal",
                  "fit": "contain",
                  "id": "V1",
                  "kind": "visual",
                  "label": "V1",
                  "opacity": 1,
                  "scale": 1
                },
                {
                  "blendMode": "normal",
                  "fit": "contain",
                  "id": "A1",
                  "kind": "audio",
                  "label": "A1",
                  "opacity": 1,
                  "scale": 1
                }
              ]
            },
            "op": "set",
            "path": [
              "config",
              "tracks"
            ],
            "ref": "parent",
            "value": [
              {
                "blendMode": "normal",
                "fit": "contain",
                "id": "V1",
                "kind": "visual",
                "label": "V1",
                "opacity": 1,
                "scale": 1
              },
              {
                "blendMode": "normal",
                "fit": "contain",
                "id": "A1",
                "kind": "audio",
                "label": "A1",
                "opacity": 1,
                "scale": 1
              },
              {
                "app": {
                  "clipPlacementVersion": 1,
                  "scaleAppliesToPositionedClips": true
                },
                "id": "vo",
                "kind": "audio",
                "label": "vo"
              }
            ]
          }
        ],
        "reads": [
          {
            "kind": "scope",
            "path": [],
            "ref": "timeline"
          }
        ],
        "tags": []
      }
    ],
    "would_status": "accepted",
    "summary": "Preview of \"The Jade Seed \u2014 hopeful low-fidelity sequence\": nothing committed or reserved. Media: 1 file(s) added to the catalog now; they stay even if you never apply.",
    "imports": [
      {
        "object_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
        "generation_id": "generation-task-583d1084981b40a8aff677b746db5bea",
        "variant_id": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf",
        "catalog_write": true,
        "retained_on_undo": true
      }
    ],
    "replayed": false,
    "confirmed": false,
    "diff": {
      "changes": [
        {
          "op": "track.create",
          "ref": "parent",
          "args": {
            "row": {
              "app": {
                "clipPlacementVersion": 1,
                "scaleAppliesToPositionedClips": true
              },
              "id": "vo",
              "kind": "audio",
              "label": "vo"
            }
          }
        },
        {
          "op": "clip.add-media",
          "ref": "parent",
          "args": {
            "media": {
              "asset": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf",
              "catalog_digest": "sha256:bc38d17455d79d66ac5f8b156fbef722a797c52f87a63c01072d55c4ece0187f",
              "generation_id": "generation-task-583d1084981b40a8aff677b746db5bea",
              "object_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
              "variant_id": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
            },
            "row": {
              "asset": "media-ac317df42e494a6baa07b6a57c92607b",
              "at": 0.55,
              "clipType": "audio",
              "from": 0,
              "hold": 1.4095,
              "id": "jade-seed-temp-eli-line",
              "speed": 1,
              "to": 1.4095,
              "track": "vo"
            }
          }
        }
      ]
    }
  },
  "error": null,
  "receipt": null,
  "idempotency_key": "timeline-edit-316e793b234e4e83949726791deaf85c",
  "imports": [
    {
      "object_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
      "generation_id": "generation-task-583d1084981b40a8aff677b746db5bea",
      "variant_id": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf",
      "catalog_write": true,
      "retained_on_undo": true
    }
  ],
  "status": "preview",
  "undo": null,
  "summary": "Preview of \"The Jade Seed \u2014 hopeful low-fidelity sequence\": nothing committed or reserved. Media: 1 file(s) added to the catalog now; they stay even if you never apply.",
  "replayed": false,
  "confirmed": false
}

### Command: commit hopeful low-fidelity sequence
{
  "ok": true,
  "status": "accepted",
  "summary": "Committed \"The Jade Seed \u2014 hopeful low-fidelity sequence\" as txn-d2d24a74ab254701a492cb8813fb4324.",
  "revision_id": null,
  "idempotency_key": "jade-seed-seq-candidate-001",
  "receipt": {
    "receipt_id": "txn-d2d24a74ab254701a492cb8813fb4324",
    "command_kind": "timeline.commit",
    "idempotency_key": "jade-seed-seq-candidate-001",
    "request_hash": "1f09906f63dcca6f0b268820424e9be481e55504998e195afbcc389b393d13d2",
    "project_id": "804689bd9fa342fb9455e4eefc1cffff",
    "project_seq": [
      89,
      89
    ],
    "event_ids": [
      "5"
    ],
    "result": {
      "accepted_revision_id": "authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009",
      "base_publication_id": "txn-af4e292c177646b38749a7eb4591ea90",
      "base_revision_id": "authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927",
      "canonical_document": {
        "dependency_manifest": {
          "documents": [],
          "internal_timelines": [],
          "media": [
            {
              "content_digest": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0",
              "media_id": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0"
            },
            {
              "content_digest": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
              "media_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a"
            }
          ],
          "shots": []
        },
        "internal_timeline_revisions": [],
        "parent_revision": {
          "content_digest": "sha256:b25f7c347d7918bb33a7fcf59bb637c4b61a2202d085094a341b93156137359b",
          "payload": {
            "clips": [
              {
                "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                "at": 0.0,
                "clipType": "media",
                "from": 0,
                "hold": 4.0,
                "id": "glass-orchard-source",
                "speed": 1,
                "to": 4.0,
                "track": "V1"
              },
              {
                "asset": "media-cc4d08cb147741e59fb8c4b206353b19",
                "at": 0.55,
                "clipType": "audio",
                "from": 0,
                "hold": 1.4095,
                "id": "jade-seed-temp-eli-line",
                "speed": 1,
                "to": 1.4095,
                "track": "vo"
              }
            ],
            "config": {
              "clips": [
                {
                  "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                  "at": 0.0,
                  "clipType": "media",
                  "from": 0,
                  "hold": 4.0,
                  "id": "glass-orchard-source",
                  "speed": 1,
                  "to": 4.0,
                  "track": "V1"
                },
                {
                  "asset": "media-cc4d08cb147741e59fb8c4b206353b19",
                  "at": 0.55,
                  "clipType": "audio",
                  "from": 0,
                  "hold": 1.4095,
                  "id": "jade-seed-temp-eli-line",
                  "speed": 1,
                  "to": 1.4095,
                  "track": "vo"
                }
              ],
              "output": {
                "background": null,
                "background_scale": null,
                "file": "output.mp4",
                "fps": 24,
                "resolution": "1920x1080"
              },
              "theme_overrides": {
                "visual": {
                  "canvas": {
                    "fps": 24,
                    "height": 1080,
                    "width": 1920
                  }
                }
              },
              "tracks": [
                {
                  "blendMode": "normal",
                  "fit": "contain",
                  "id": "V1",
                  "kind": "visual",
                  "label": "V1",
                  "opacity": 1,
                  "scale": 1
                },
                {
                  "blendMode": "normal",
                  "fit": "contain",
                  "id": "A1",
                  "kind": "audio",
                  "label": "A1",
                  "opacity": 1,
                  "scale": 1
                },
                {
                  "app": {
                    "clipPlacementVersion": 1,
                    "scaleAppliesToPositionedClips": true
                  },
                  "id": "vo",
                  "kind": "audio",
                  "label": "vo"
                }
              ]
            },
            "name": "Glass Orchard Rough Cut",
            "occurrences": [],
            "registry": {
              "assets": {
                "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67": {
                  "duration": 4.0,
                  "generationId": "generation-task-5e71c81cbde94bf98cef9316375f17e0",
                  "media_id": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0",
                  "resolution": "960x540",
                  "type": "video",
                  "variantId": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67"
                },
                "media-cc4d08cb147741e59fb8c4b206353b19": {
                  "duration": 1.4095,
                  "generationId": "generation-task-583d1084981b40a8aff677b746db5bea",
                  "media_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
                  "type": "audio",
                  "variantId": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
                }
              }
            },
            "slug": "glass-orchard-rough-cut"
          },
          "revision_id": "authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009"
        },
        "project_id": "804689bd9fa342fb9455e4eefc1cffff",
        "schema_version": 1,
        "shot_revisions": [],
        "timeline_id": "glass-orchard-rough"
      },
      "commands": [
        {
          "args": {
            "row": {
              "app": {
                "clipPlacementVersion": 1,
                "scaleAppliesToPositionedClips": true
              },
              "id": "vo",
              "kind": "audio",
              "label": "vo"
            }
          },
          "authorship": {
            "parent/track:vo::": "direct"
          },
          "bindings": {},
          "created": [
            "parent/track:vo"
          ],
          "expect": {
            "parent/track:vo::": {
              "state": "absent"
            }
          },
          "intent": {},
          "op": "track.create",
          "reads": [
            {
              "path": [],
              "ref": "parent/track:vo",
              "state": {
                "state": "absent"
              }
            }
          ],
          "resolved": [],
          "schema_version": 1,
          "select": "parent",
          "selections": [
            {
              "boundaries": [
                "parent/track:V1",
                "parent/track:A1"
              ],
              "key": "track.create",
              "members": [
                "parent/track:V1",
                "parent/track:A1"
              ],
              "order": [
                "parent/track:V1",
                "parent/track:A1"
              ],
              "owner": "parent",
              "policy": "guard-membership",
              "query_version": 1
            }
          ],
          "version": "1"
        },
        {
          "args": {
            "media": {
              "asset": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf",
              "catalog_digest": "sha256:bc38d17455d79d66ac5f8b156fbef722a797c52f87a63c01072d55c4ece0187f",
              "generation_id": "generation-task-583d1084981b40a8aff677b746db5bea",
              "object_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
              "variant_id": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
            },
            "row": {
              "asset": "media-cc4d08cb147741e59fb8c4b206353b19",
              "at": 0.55,
              "clipType": "audio",
              "from": 0,
              "hold": 1.4095,
              "id": "jade-seed-temp-eli-line",
              "speed": 1,
              "to": 1.4095,
              "track": "vo"
            }
          },
          "authorship": {
            "parent/asset:media-cc4d08cb147741e59fb8c4b206353b19::": "direct",
            "parent/clip:jade-seed-temp-eli-line::": "direct"
          },
          "bindings": {
            "media.track": "parent/track:vo"
          },
          "created": [
            "parent/asset:media-cc4d08cb147741e59fb8c4b206353b19",
            "parent/clip:jade-seed-temp-eli-line"
          ],
          "expect": {
            "parent/asset:media-cc4d08cb147741e59fb8c4b206353b19::": {
              "state": "absent"
            },
            "parent/clip:jade-seed-temp-eli-line::": {
              "state": "absent"
            }
          },
          "intent": {},
          "op": "clip.add-media",
          "reads": [
            {
              "path": [
                "config",
                "output",
                "fps"
              ],
              "ref": "parent",
              "state": {
                "state": "present",
                "value": 24
              }
            },
            {
              "path": [
                "source_window"
              ],
              "ref": "parent/source",
              "state": {
                "state": "absent"
              }
            },
            {
              "path": [],
              "ref": "parent/collection:track",
              "state": {
                "state": "present",
                "value": {
                  "config": {
                    "state": "present",
                    "value": {}
                  },
                  "members": {
                    "state": "present",
                    "value": []
                  }
                }
              }
            },
            {
              "path": [],
              "ref": "parent/track:vo",
              "state": {
                "state": "present",
                "value": {
                  "app": {
                    "clipPlacementVersion": 1,
                    "scaleAppliesToPositionedClips": true
                  },
                  "id": "vo",
                  "kind": "audio",
                  "label": "vo"
                }
              }
            },
            {
              "path": [],
              "ref": "parent/collection:occurrence",
              "state": {
                "state": "present",
                "value": {
                  "container": "array"
                }
              }
            },
            {
              "path": [],
              "ref": "parent/collection:asset",
              "state": {
                "state": "present",
                "value": {
                  "0": {
                    "assets": {
                      "state": "present",
                      "value": {}
                    },
                    "registry": {
                      "state": "present",
                      "value": {}
                    }
                  },
                  "1": {
                    "assets": {
                      "state": "absent"
                    },
                    "registry": {
                      "state": "absent"
                    }
                  }
                }
              }
            },
            {
              "path": [],
              "ref": "parent/asset:media-cc4d08cb147741e59fb8c4b206353b19",
              "state": {
                "state": "absent"
              }
            },
            {
              "path": [],
              "ref": "parent/collection:clip",
              "state": {
                "state": "present",
                "value": {
                  "config": {
                    "state": "present",
                    "value": {}
                  },
                  "members": {
                    "state": "present",
                    "value": []
                  },
                  "payload_members": {
                    "state": "present",
                    "value": []
                  }
                }
              }
            },
            {
              "path": [],
              "ref": "parent/clip:jade-seed-temp-eli-line",
              "state": {
                "state": "absent"
              }
            }
          ],
          "resolved": [],
          "schema_version": 1,
          "select": "parent",
          "selections": [
            {
              "boundaries": [
                "parent/track:V1",
                "parent/track:A1",
                "parent/track:vo"
              ],
              "key": "collection.tracks",
              "members": [
                "parent/track:V1",
                "parent/track:A1",
                "parent/track:vo"
              ],
              "order": [
                "parent/track:V1",
                "parent/track:A1",
                "parent/track:vo"
              ],
              "owner": "parent",
              "policy": "guard-membership",
              "query_version": 1
            },
            {
              "boundaries": [],
              "key": "collection.occurrences",
              "members": [],
              "order": [],
              "owner": "parent",
              "policy": "guard-membership",
              "query_version": 1
            },
            {
              "boundaries": [
                "parent/clip:glass-orchard-source"
              ],
              "key": "collection.clips",
              "members": [
                "parent/clip:glass-orchard-source"
              ],
              "order": [
                "parent/clip:glass-orchard-source"
              ],
              "owner": "parent",
              "policy": "guard-membership",
              "query_version": 1
            }
          ],
          "version": "1"
        }
      ],
      "compiler_version": "authoring-bundle-1",
      "document_digest": "sha256:4f0b3373045cb95f860da6b6cf1e995b4ec35f93dbbe5a39fab89b8855ef202b",
      "id_map": {},
      "label": "The Jade Seed \u2014 hopeful low-fidelity sequence",
      "merge_mode": "atomic",
      "previous_publication_id": "txn-af4e292c177646b38749a7eb4591ea90",
      "previous_revision_id": "authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927",
      "provider_version": "astrid-v1",
      "publisher": "astrid-7142569c67625bf6d1bebedf",
      "rebased_onto": null,
      "source": {
        "via": "python"
      },
      "status": "accepted",
      "steps": [
        {
          "command_ordinals": [
            0,
            1
          ],
          "dependencies": [
            {
              "kind": "scope",
              "path": [],
              "ref": "timeline"
            },
            {
              "kind": "field",
              "path": [
                "config",
                "output",
                "fps"
              ],
              "ref": "parent",
              "state": {
                "state": "present",
                "value": 24
              }
            },
            {
              "kind": "field",
              "path": [
                "config",
                "source_window"
              ],
              "ref": "parent",
              "state": {
                "state": "absent"
              }
            },
            {
              "kind": "collection",
              "members": [
                "A1",
                "V1",
                "vo"
              ],
              "order": [
                "V1",
                "A1",
                "vo"
              ],
              "path": [
                "config",
                "tracks"
              ],
              "ref": "parent"
            },
            {
              "kind": "field",
              "path": [
                "config",
                "tracks",
                "id:vo"
              ],
              "ref": "parent",
              "state": {
                "state": "present",
                "value": {
                  "app": {
                    "clipPlacementVersion": 1,
                    "scaleAppliesToPositionedClips": true
                  },
                  "id": "vo",
                  "kind": "audio",
                  "label": "vo"
                }
              }
            },
            {
              "kind": "collection",
              "members": [],
              "order": [],
              "path": [
                "occurrences"
              ],
              "ref": "parent"
            },
            {
              "kind": "field",
              "path": [
                "registry"
              ],
              "ref": "parent",
              "state": {
                "state": "present",
                "value": {
                  "assets": {
                    "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67": {
                      "duration": 4.0,
                      "generationId": "generation-task-5e71c81cbde94bf98cef9316375f17e0",
                      "media_id": "sha256:09aa0471103372308d174e4ba60476c352f016b0b69aeb6acc302a1f630873d0",
                      "resolution": "960x540",
                      "type": "video",
                      "variantId": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67"
                    }
                  }
                }
              }
            },
            {
              "kind": "field",
              "path": [
                "config",
                "registry"
              ],
              "ref": "parent",
              "state": {
                "state": "absent"
              }
            },
            {
              "kind": "collection",
              "members": [
                "glass-orchard-source"
              ],
              "order": [
                "glass-orchard-source"
              ],
              "path": [
                "config",
                "clips"
              ],
              "ref": "parent"
            }
          ],
          "id": "step-1",
          "intent": "",
          "label": "Add media",
          "patch": [
            {
              "before": {
                "state": "present",
                "value": [
                  {
                    "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                    "at": 0.0,
                    "clipType": "media",
                    "from": 0,
                    "hold": 4.0,
                    "id": "glass-orchard-source",
                    "speed": 1,
                    "to": 4.0,
                    "track": "V1"
                  }
                ]
              },
              "op": "set",
              "path": [
                "config",
                "clips"
              ],
              "ref": "parent",
              "value": [
                {
                  "asset": "initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67",
                  "at": 0.0,
                  "clipType": "media",
                  "from": 0,
                  "hold": 4.0,
                  "id": "glass-orchard-source",
                  "speed": 1,
                  "to": 4.0,
                  "track": "V1"
                },
                {
                  "asset": "media-cc4d08cb147741e59fb8c4b206353b19",
                  "at": 0.55,
                  "clipType": "audio",
                  "from": 0,
                  "hold": 1.4095,
                  "id": "jade-seed-temp-eli-line",
                  "speed": 1,
                  "to": 1.4095,
                  "track": "vo"
                }
              ]
            },
            {
              "before": {
                "state": "absent"
              },
              "op": "set",
              "path": [
                "config",
                "registry",
                "assets",
                "media-cc4d08cb147741e59fb8c4b206353b19"
              ],
              "ref": "parent",
              "value": {
                "duration": 1.4095,
                "generationId": "generation-task-583d1084981b40a8aff677b746db5bea",
                "media_id": "sha256:73f0330640f6c61b4219673128394e9f64245f6b5429bc1a4822ad0c8964002a",
                "type": "audio",
                "variantId": "initial-a0b434e5b74e25d562e4e50224c0dfde838a938e4909bb9594a70d4ace357faf"
              }
            },
            {
              "before": {
                "state": "present",
                "value": [
                  {
                    "blendMode": "normal",
                    "fit": "contain",
                    "id": "V1",
                    "kind": "visual",
                    "label": "V1",
                    "opacity": 1,
                    "scale": 1
                  },
                  {
                    "blendMode": "normal",
                    "fit": "contain",
                    "id": "A1",
                    "kind": "audio",
                    "label": "A1",
                    "opacity": 1,
                    "scale": 1
                  }
                ]
              },
              "op": "set",
              "path": [
                "config",
                "tracks"
              ],
              "ref": "parent",
              "value": [
                {
                  "blendMode": "normal",
                  "fit": "contain",
                  "id": "V1",
                  "kind": "visual",
                  "label": "V1",
                  "opacity": 1,
                  "scale": 1
                },
                {
                  "blendMode": "normal",
                  "fit": "contain",
                  "id": "A1",
                  "kind": "audio",
                  "label": "A1",
                  "opacity": 1,
                  "scale": 1
                },
                {
                  "app": {
                    "clipPlacementVersion": 1,
                    "scaleAppliesToPositionedClips": true
                  },
                  "id": "vo",
                  "kind": "audio",
                  "label": "vo"
                }
              ]
            }
          ],
          "reads": [
            {
              "kind": "scope",
              "path": [],
              "ref": "timeline"
            }
          ],
          "tags": []
        }
      ]
    },
    "created_at": "2026-12-01T15:48:30.740+00:00"
  },
  "error": null
}

### Command: timelines show candidate revision
Timeline glass-orchard-rough · project cold-read-project · current head
  revision authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009
0:04.00 (00:00:04:00) at 24 fps · 0 shots · 1 cuts
Times are timeline seconds (what --range/--at take) and HH:MM:SS:FF timecode. A cut is one clip on the shot's picture-bed track; '+' lists layers over it (@+s = enters later).

    1    0.00–4.00    4.00s  00:00:00:00  glass-orchard-source  media initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67
      VO (pause) jade-seed-temp-eli-line

see the whole video: python3 -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009 --view contact
one moment: python3 -m astrid timelines show glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009 --at 1:02   ·   one chapter: --shot N --clips   ·   overview: --summary
one moment on screen: python3 -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009 --at SECONDS   ·   every N frames: --range A..B --every-frames N
how one cut moves: python3 -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009 --view motion --cut N   ·   lint: python3 -m astrid timelines lint glass-orchard-rough --project cold-read-project
per-track layer rows: --layers · SDK envelope (complete): --json

### Command: timelines render --help
usage: astrid timelines render [-h] [--project PROJECT]
                               [--idempotency-key IDEMPOTENCY_KEY] [--review]
                               [--audio-target LUFS] [--true-peak DBTP]
                               [--delivery-audio JSON] [--range START END]
                               [--expected-version EXPECTED_VERSION]
                               [--draft [NAME]] [--backend BACKEND]
                               [--profile JSON] [--output-name OUTPUT_NAME]
                               [--wait | --detach]
                               [--timeout-seconds TIMEOUT_SECONDS] [--json]
                               [ref]

positional arguments:
  ref                   Canonical timeline UUID, ULID, or slug. When omitted,
                        the project's default timeline is rendered.

options:
  -h, --help            show this help message and exit
  --project PROJECT     Owning project id or immutable slug. When omitted, use
                        the workspace runtime's current project.
  --idempotency-key IDEMPOTENCY_KEY
                        Caller idempotency key (a fresh key is generated when
                        absent).
  --review              Burn in shot names/time plus pinned authored speech
                        captions at the bottom (Remotion/Three.js).
  --audio-target LUFS   Master the final mix to this integrated loudness (e.g.
                        -14); with --true-peak (default -1 dBTP).
  --true-peak DBTP      The true-peak ceiling of the master (e.g. -1); alone
                        it implies --audio-target -14.
  --delivery-audio JSON
                        The master as JSON, e.g. {"lufs": -14, "true_peak":
                        -1} (same as the two flags).
  --range START END     Render the half-open timeline window START END in
                        seconds without editing the timeline.
  --expected-version EXPECTED_VERSION
                        Optional exact kernel config version; stale pins fail
                        before admission.
  --draft [NAME]        Render the working copy (unpublished draft) instead of
                        the published head; NAME defaults to "main".
  --backend BACKEND     Qualified renderer id or supported compatibility
                        selector.
  --profile JSON        Flat RenderProfile v1 JSON object (no video/audio
                        nesting). Complete Remotion MP4 example: {"width":
                        1920, "height": 1080, "fps_rational": [30, 1],
                        "time_base": [1, 90000], "container": "mp4",
                        "video_codec": "h264", "video_profile": null,
                        "video_level": null, "pixel_format": "yuv420p",
                        "audio_codec": "aac", "audio_sample_rate": 48000,
                        "audio_channel_layout": "stereo",
                        "duration_tolerance": 1}. The audio trio must be
                        supplied together or all omitted. When omitted, the
                        resolved theme canvas is used (default 1920x1080 at 30
                        fps), not legacy config.output resolution/fps hints.
                        Explicit profiles must match the authoritative theme
                        canvas; set theme_overrides.visual.canvas for a
                        different size.
  --output-name OUTPUT_NAME
                        Plain output filename (default hype.mp4). A canonical
                        timeline stamped metadata.astrid_layer.alpha=true may
                        request .mov for ProRes 4444/PCM output.
  --wait                Follow the render to completion and propagate terminal
                        failure (default).
  --detach              Return after admission with state=admitted; inspect
                        the returned task/run later.
  --timeout-seconds TIMEOUT_SECONDS
                        Maximum wait for --wait before returning a non-success
                        result (default: 3600).
  --json                Print the exact SDK envelope
                        (ok/data/error/receipt/idempotency_key); default
                        output.

  --timings  Print client stage timings to stderr.

### Command: render current low-fidelity candidate
{"diagnostic": "astrid.pack_host_attach_rejected", "keys": ["live.source_epoch", "live.source_digest", "live.dependency_digest"], "mismatches": [{"actual": "'da143111eee79d8687c06cfe0983399143cd788a74132f7835cd0158dc0045c8'", "expected": "'9aa3b1333e986b4a53142eae51de477892e38fa93074a905619f08b2aa77b221'", "key": "live.source_epoch"}, {"actual": "'f34d3e2bef729a8da746dac221c72b1c80962777de0819c890386823edc994de'", "expected": "'45e434ab329dea8be54312ccadf5449caf7675d0a01620c7df9fb97bb1ada79f'", "key": "live.source_digest"}, {"actual": "'2c449dfcf1cc8689322d05739c71f565d61f4663ab5de3f0b67600d66e52a831'", "expected": "'449579a7b3d981762c8683c54870885df770e05fffbb0338482ae5660d632dff'", "key": "live.dependency_digest"}], "pid": 24304, "process_birth_id": "d5a71bfc-f215-413b-a050-7b4121f6d24a:1150318", "reason": "attach rejected: live.source_epoch expected='9aa3b1333e986b4a53142eae51de477892e38fa93074a905619f08b2aa77b221' actual='da143111eee79d8687c06cfe0983399143cd788a74132f7835cd0158dc0045c8'; live.source_digest expected='45e434ab329dea8be54312ccadf5449caf7675d0a01620c7df9fb97bb1ada79f' actual='f34d3e2bef729a8da746dac221c72b1c80962777de0819c890386823edc994de'; live.dependency_digest expected='449579a7b3d981762c8683c54870885df770e05fffbb0338482ae5660d632dff' actual='2c449dfcf1cc8689322d05739c71f565d61f4663ab5de3f0b67600d66e52a831'", "runtime_service_launch_id": null}
[0s] running  waiting=-
[3s] succeeded  waiting=-
{"data":{"capability_id":"rendering.render","export":"runs open 2e254ff4ceeb4c12bd2654a29a5955ab --project cold-read-project --no-open","handoff":{"events":"python3 -m astrid tasks events 5f0d93908d0e420f83c37d26ddfee66a --project cold-read-project --json","follow":"python3 -m astrid tasks follow 5f0d93908d0e420f83c37d26ddfee66a --project cold-read-project","inspect":"python3 -m astrid tasks show 5f0d93908d0e420f83c37d26ddfee66a --project cold-read-project --json","open":"python3 -m astrid runs open 2e254ff4ceeb4c12bd2654a29a5955ab --project cold-read-project","recent":"python3 -m astrid tasks list --project cold-read-project --json"},"kernel_attempt_id":"f402abab0be0475d8eab0679a60bc578","kernel_run_id":"2e254ff4ceeb4c12bd2654a29a5955ab","kernel_task_id":"5f0d93908d0e420f83c37d26ddfee66a","outputs":{"artifacts":[{"digest":"sha256:f9df0b4bdbab6e94a3e3057b29d83bad95130227e748ec721327200a8a304e24","filename":"jade-seed-sequencing-candidate.mp4","is_primary":true,"kind":"object","media_type":"video/mp4","name":"video","ordinal":0,"role":"result","size":85370},{"digest":"sha256:7bb9dee59f26368d97e61ebef516847047fa5ea6685865dc765d59e2e3c536bf","filename":"jade-seed-sequencing-candidate.mp4.provenance.json","is_primary":false,"kind":"object","media_type":"application/json","name":"provenance","ordinal":1,"role":"auxiliary","size":10005},{"digest":"sha256:6cc020d315b4d666f78a26504f7e9c28b059438c233b7c7a8b8c4e4d9a8639e0","filename":"job.stdout.log","kind":"object","media_type":"text/plain","name":"job.stdout","output_port":"logs","role":"log","size":156,"variant_key":"job.stdout"},{"digest":"sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","filename":"job.stderr.log","kind":"object","media_type":"text/plain","name":"job.stderr","output_port":"logs","role":"log","size":0,"variant_key":"job.stderr"}],"managed_outputs":[{"association_id":"managed-output-092f06b4a6f97c530c30e5915745b8b8cda96b4bdb9c310e9e0156ec752898c1","attempt_id":"f402abab0be0475d8eab0679a60bc578","coverage":null,"digest":"sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","durability":"durable","expires_at":null,"filename":"job.stderr.log","generation_id":null,"group_key":"log-attempt:f402abab0be0475d8eab0679a60bc578","handle":"run:2e254ff4ceeb4c12bd2654a29a5955ab/logs#0","lease_expires_at":null,"lease_id":null,"lease_owner":null,"lifecycle":{"expires_at":null,"lease_expires_at":null,"lease_id":null,"lease_owner":null,"pinned_at":null,"state":"available","updated_at":"2026-12-01T15:48:51.158+00:00","version":1},"lifecycle_updated_at":"2026-12-01T15:48:51.158+00:00","manifest_ref":null,"media_type":"text/plain","object_id":"sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","ordinal":0,"output_port":"logs","pinned_at":null,"producer":{"capability_id":"rendering.render"},"project_id":"804689bd9fa342fb9455e4eefc1cffff","provenance":{"attempt_id":"f402abab0be0475d8eab0679a60bc578","capability_id":"rendering.render","executor_id":"astrid-pack-host","fence":1,"runtime_epoch":7,"task_id":"5f0d93908d0e420f83c37d26ddfee66a"},"regeneration":null,"role":"log","run_id":"2e254ff4ceeb4c12bd2654a29a5955ab","selector":{"group_key":"log-attempt:f402abab0be0475d8eab0679a60bc578","variant_key":"job.stderr"},"size":0,"state":"available","task_id":"5f0d93908d0e420f83c37d26ddfee66a","variant_key":"job.stderr","version":1},{"association_id":"managed-output-5c9b64857d991f70b50df23671a37d1e52c16feec9041d79c8c6084f053645e5","attempt_id":"f402abab0be0475d8eab0679a60bc578","coverage":null,"digest":"sha256:f9df0b4bdbab6e94a3e3057b29d83bad95130227e748ec721327200a8a304e24","durability":"durable","expires_at":null,"filename":"jade-seed-sequencing-candidate.mp4","generation_id":null,"group_key":"default","handle":"run:2e254ff4ceeb4c12bd2654a29a5955ab/video#0","lease_expires_at":null,"lease_id":null,"lease_owner":null,"lifecycle":{"expires_at":null,"lease_expires_at":null,"lease_id":null,"lease_owner":null,"pinned_at":null,"state":"available","updated_at":"2026-12-01T15:48:51.158+00:00","version":1},"lifecycle_updated_at":"2026-12-01T15:48:51.158+00:00","manifest_ref":null,"media_type":"video/mp4","object_id":"sha256:f9df0b4bdbab6e94a3e3057b29d83bad95130227e748ec721327200a8a304e24","ordinal":0,"output_port":"video","path":"/home/user/codex/p118/run/cold-runtime/media-view/cold-read-project/f9df0b4bdbab-jade-seed-sequencing-candidate.mp4","path_storage":"verified-copy","pinned_at":null,"producer":{"capability_id":"rendering.render"},"project_id":"804689bd9fa342fb9455e4eefc1cffff","provenance":{"attempt_id":"f402abab0be0475d8eab0679a60bc578","capability_id":"rendering.render","executor_id":"astrid-pack-host","fence":1,"runtime_epoch":7,"task_id":"5f0d93908d0e420f83c37d26ddfee66a"},"regeneration":null,"role":"result","run_id":"2e254ff4ceeb4c12bd2654a29a5955ab","selector":{"group_key":"default","variant_key":"0"},"size":85370,"state":"available","task_id":"5f0d93908d0e420f83c37d26ddfee66a","variant_key":"0","version":1},{"association_id":"managed-output-7ed5f29ce85e6a3678366a339dd7017514932b96c631332d80004c5e35950868","attempt_id":"f402abab0be0475d8eab0679a60bc578","coverage":null,"digest":"sha256:6cc020d315b4d666f78a26504f7e9c28b059438c233b7c7a8b8c4e4d9a8639e0","durability":"durable","expires_at":null,"filename":"job.stdout.log","generation_id":null,"group_key":"log-attempt:f402abab0be0475d8eab0679a60bc578","handle":"run:2e254ff4ceeb4c12bd2654a29a5955ab/logs#0","lease_expires_at":null,"lease_id":null,"lease_owner":null,"lifecycle":{"expires_at":null,"lease_expires_at":null,"lease_id":null,"lease_owner":null,"pinned_at":null,"state":"available","updated_at":"2026-12-01T15:48:51.158+00:00","version":1},"lifecycle_updated_at":"2026-12-01T15:48:51.158+00:00","manifest_ref":null,"media_type":"text/plain","object_id":"sha256:6cc020d315b4d666f78a26504f7e9c28b059438c233b7c7a8b8c4e4d9a8639e0","ordinal":0,"output_port":"logs","pinned_at":null,"producer":{"capability_id":"rendering.render"},"project_id":"804689bd9fa342fb9455e4eefc1cffff","provenance":{"attempt_id":"f402abab0be0475d8eab0679a60bc578","capability_id":"rendering.render","executor_id":"astrid-pack-host","fence":1,"runtime_epoch":7,"task_id":"5f0d93908d0e420f83c37d26ddfee66a"},"regeneration":null,"role":"log","run_id":"2e254ff4ceeb4c12bd2654a29a5955ab","selector":{"group_key":"log-attempt:f402abab0be0475d8eab0679a60bc578","variant_key":"job.stdout"},"size":156,"state":"available","task_id":"5f0d93908d0e420f83c37d26ddfee66a","variant_key":"job.stdout","version":1},{"association_id":"managed-output-b9653fb996295078140eb462d3c1e4190d083a3bdfa28ff8e3ade152d2fa5337","attempt_id":"f402abab0be0475d8eab0679a60bc578","coverage":null,"digest":"sha256:7bb9dee59f26368d97e61ebef516847047fa5ea6685865dc765d59e2e3c536bf","durability":"durable","expires_at":null,"filename":"jade-seed-sequencing-candidate.mp4.provenance.json","generation_id":null,"group_key":"default","handle":"run:2e254ff4ceeb4c12bd2654a29a5955ab/provenance#1","lease_expires_at":null,"lease_id":null,"lease_owner":null,"lifecycle":{"expires_at":null,"lease_expires_at":null,"lease_id":null,"lease_owner":null,"pinned_at":null,"state":"available","updated_at":"2026-12-01T15:48:51.158+00:00","version":1},"lifecycle_updated_at":"2026-12-01T15:48:51.158+00:00","manifest_ref":null,"media_type":"application/json","object_id":"sha256:7bb9dee59f26368d97e61ebef516847047fa5ea6685865dc765d59e2e3c536bf","ordinal":1,"output_port":"provenance","pinned_at":null,"producer":{"capability_id":"rendering.render"},"project_id":"804689bd9fa342fb9455e4eefc1cffff","provenance":{"attempt_id":"f402abab0be0475d8eab0679a60bc578","capability_id":"rendering.render","executor_id":"astrid-pack-host","fence":1,"runtime_epoch":7,"task_id":"5f0d93908d0e420f83c37d26ddfee66a"},"regeneration":null,"role":"auxiliary","run_id":"2e254ff4ceeb4c12bd2654a29a5955ab","selector":{"group_key":"default","variant_key":"1"},"size":10005,"state":"available","task_id":"5f0d93908d0e420f83c37d26ddfee66a","variant_key":"1","version":1}]},"run_id":"2e254ff4ceeb4c12bd2654a29a5955ab","state":"completed","video":"run:2e254ff4ceeb4c12bd2654a29a5955ab/video#0","working_copy":null},"error":null,"idempotency_key":"","ok":true,"receipt":null}

### Command: pinned candidate overview
{"diagnostic": "astrid.pack_host_attach_rejected", "keys": ["live.source_epoch", "live.source_digest", "live.dependency_digest"], "mismatches": [{"actual": "'da143111eee79d8687c06cfe0983399143cd788a74132f7835cd0158dc0045c8'", "expected": "'9aa3b1333e986b4a53142eae51de477892e38fa93074a905619f08b2aa77b221'", "key": "live.source_epoch"}, {"actual": "'f34d3e2bef729a8da746dac221c72b1c80962777de0819c890386823edc994de'", "expected": "'45e434ab329dea8be54312ccadf5449caf7675d0a01620c7df9fb97bb1ada79f'", "key": "live.source_digest"}, {"actual": "'2c449dfcf1cc8689322d05739c71f565d61f4663ab5de3f0b67600d66e52a831'", "expected": "'449579a7b3d981762c8683c54870885df770e05fffbb0338482ae5660d632dff'", "key": "live.dependency_digest"}], "pid": 24304, "process_birth_id": "d5a71bfc-f215-413b-a050-7b4121f6d24a:1150318", "reason": "attach rejected: live.source_epoch expected='9aa3b1333e986b4a53142eae51de477892e38fa93074a905619f08b2aa77b221' actual='da143111eee79d8687c06cfe0983399143cd788a74132f7835cd0158dc0045c8'; live.source_digest expected='45e434ab329dea8be54312ccadf5449caf7675d0a01620c7df9fb97bb1ada79f' actual='f34d3e2bef729a8da746dac221c72b1c80962777de0819c890386823edc994de'; live.dependency_digest expected='449579a7b3d981762c8683c54870885df770e05fffbb0338482ae5660d632dff' actual='2c449dfcf1cc8689322d05739c71f565d61f4663ab5de3f0b67600d66e52a831'", "runtime_service_launch_id": null}
[0s] running  waiting=-
[2s] succeeded  waiting=-
contact sheet: /home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/35a3603da95fee5c082f934f7783d5f2e9f6999ef268e41f86ddfb9e45658be7/contact-sheet.png
  committed revision authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009
  1 tiles, one per picture cut (cut N = the cut number timelines show prints) · frames 480x270
  wall 4 s = queued 3 s + capture 0 s + compose 0 s
findings:
  REVISION UNCERTIFIED preview (claimed revision authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009); uncertified means the frames were captured for this revision but the capture carries no Runtime proof of it (pin it with --revision-id to be sure)
  SOURCE  composed-capture:glass-orchard-rough:authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009 · composed_frame_capture · timeline glass-orchard-rough
next:
  motion of one cut           /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid timelines visualize glass-orchard-rough --project cold-read-project --revision-id 191a4eeb --view motion --cut N
  lint composition + timing   /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid timelines lint glass-orchard-rough --project cold-read-project
  cut table (numbers, words)  /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid timelines show glass-orchard-rough --project cold-read-project
(--json prints the full SDK envelope; --list-layers lists the views you can add with --layer)
page: /home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/pages/glass-orchard-rough-cut@191a4eeb/overview.png

### Command: ffprobe render candidate
codec_name=h264
codec_type=video
width=1920
height=1080
r_frame_rate=24/1
codec_name=aac
codec_type=audio
sample_rate=48000
channels=2
r_frame_rate=0/0
duration=4.000000

### Command: render candidate decode check

### Command: extract review still from render at 1.5s
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from '/home/user/codex/p118/run/cold-runtime/media-view/cold-read-project/f9df0b4bdbab-jade-seed-sequencing-candidate.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf60.16.100
  Duration: 00:00:04.00, start: 0.000000, bitrate: 170 kb/s
  Stream #0:0[0x1] (und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709, progressive), 1920x1080, 88 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
    Metadata:
      handler_name    : VideoHandler
      vendor_id       : [0][0][0][0]
      encoder         : Lavc60.31.102 libx264
  Stream #0:1[0x2] (und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 73 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      vendor_id       : [0][0][0][0]
Stream mapping:
  Stream #0:0 -> #0:0 (h264 (native) -> png (native))
Press [q] to stop, [?] for help
Output #0, image2, to '/home/user/codex/p118/run/cold-runtime/scene-media/generated/jade-seed-sequencing-render-still.png':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf60.16.100
  Stream #0:0(und): Video: png, rgb24(pc, gbr/bt709/bt709, progressive), 1920x1080, q=2-31, 200 kb/s, 24 fps, 24 tbn (default)
    Metadata:
      handler_name    : VideoHandler
      vendor_id       : [0][0][0][0]
      encoder         : Lavc60.31.102 png
frame=    0 fps=0.0 q=-0.0 size=       0kB time=00:00:00.00 bitrate=N/A speed=   0x    
[image2 @ 0x55a513d19380] The specified filename '/home/user/codex/p118/run/cold-runtime/scene-media/generated/jade-seed-sequencing-render-still.png' does not contain an image sequence pattern or a pattern is invalid.
[image2 @ 0x55a513d19380] Use a pattern such as %03d for an image sequence or use the -update option (with -frames:v 1 if needed) to write a single image.
[out#0/image2 @ 0x55a513cd2e80] video:208kB audio:0kB subtitle:0kB other streams:0kB global headers:0kB muxing overhead: unknown
frame=    1 fps=0.0 q=-0.0 Lsize=N/A time=00:00:00.00 bitrate=N/A speed=   0x    

### Command: documents checkout same checklist to fresh final working copy
Checked out. /home/user/codex/p118/run/cold-cycle1-2-checklist-final.md

### Edit to checklist final working copy
Recorded the low-fidelity sequence candidate, current revision and rendered media handle; marked S1.2 complete and S1.3 still awaiting the creator’s explicit yes. Recorded source and candidate visual/render evidence, including the visualization's “REVISION UNCERTIFIED” note and that this agent interface cannot listen to audio. Candidate details include timing, format and temporary voice status. No approval was written.

### Command: documents checkin final checklist working copy
Saved. /home/user/codex/p118/run/cold-cycle1-2-checklist-final.md

### Command: documents show checked-in Jade Seed checklist
# Recast checklist

Make one copy of this template for each scene. Add rows where the project needs
them and delete optional defaults that do not apply. Keep this checklist with
the project; shot-specific inputs, methods, takes, and approvals belong in shot
plans.

| Scene | Project ID | Timeline | Document ID | Feedback cadence |
| --- | --- | --- | --- | --- |
| The Jade Seed | cold-read-project | glass-orchard-rough | document:7712aa69-ff73-5738-8a21-94d9245aacac | at gates only |

### Scene questions

Use this section for questions and open decisions. Keep resolved questions here
as pointers such as `See feedback log: Tone direction`; write the answer only in
that log.

| Question | Answer or open decision |
| --- | --- |
| What stays exact? | Four-second length; exact spoken words: “Will it take root here?”; Mara the botanist, Eli, and the last seedling visible; dusk-lit greenhouse, cool green light and a warm window. |
| Which shot carries each line? | The low-fidelity candidate places Eli’s exact line as voiceover over the full shared frame; see the S1 gate and candidate details below. Approval is pending. |
| Which cuts can grow? | Open; requested duration is four seconds. |
| What still needs the creator's judgment? | Sequencing approval, then later method, voice, edit-lock, mix, and final-review gates. Tone direction is in the feedback log. |

Use `Progress` for `[ ]` not started, `[~]` in progress, or `[x]` done. The
`Done when` column says what evidence closes each item. Record each project-level
answer once in the feedback log below. In progress rows, including creator-added
rows, point to that entry instead of copying its answer. A direction-only answer
is not a gate and does not need a revision or media ID. A gate is complete only
when the creator has answered yes for the named revision or media ID.

### Feedback log

Record each project-level decision once. For a direction-only answer that is
not a media review, use `N/A` for revision and range and `N/A (direction only)`
for `Seen in`; this does not imply approval. For review gates, write `App` or
`render` in `Seen in` and name the revision or media ID.

| Decision / gate | Who | Date | Revision or media ID | Range | Seen in (App or render) | Answer |
| --- | --- | --- | --- | --- | --- | --- |
| Tone direction and check-in preference | Creator | 2026-12-01 | N/A | N/A | N/A (direction only) | Hopeful; check in only at gates; App unavailable, so use renders for review. Direction only, not sequencing approval. |

## S0 — Start
Guide: Recast skill S0 — Start.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S0.1 | Confirm the scene, project, and source timeline | The header identifies the scene, project ID, and timeline | [x] |
| S0.2 | Set the feedback cadence | The creator's chosen cadence is in the header (default: after every change) | [x] |
| S0.3 | Create or reopen this scene's project checklist document | Its document ID is in the header | [x] |
| S0.4 | Optional default — confirm the brief: intent, tone, audience, delivery format, and target length | Brief choices are resolved or still open; resolved answers point to feedback-log entries | [x] |
| S0.5 | Optional default — confirm rights and consent | Required rights and consent are checked for this project | [ ] |
| S0.6 | Optional default — set budget and placement | Budget and generation placement are set or confirmed | [x] |
| S0.7 | Import or confirm source footage | Source footage is project media and its media IDs are noted | [x] |
| S0.8 | Inspect source timeline visually | Overview opened; revision, duration, and visible content recorded below | [x] |

## S1 — Sequencing
Guide: Recast skill S1 — Sequencing.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S1.1 | Confirm the scene questions in the header | Exact constraints are recorded and tone direction points to the feedback-log entry | [x] |
| S1.2 | Make the script and low-fidelity cut | The cut follows the intended sequence and each line is placed for review | [x] |
| S1.3 | Review the sequence with the creator | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S1.4 | Optional default — confirm the brief | Purpose and intended changes are resolved or point to feedback-log entries | [ ] |
| S1.5 | Add your own |  | [ ] |

**S1 gate:** Pending creator approval of revision `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009`, shown in render `run:2e254ff4ceeb4c12bd2654a29a5955ab/video#0` (see candidate details below).

## S2 — Map the cut and structure
Guide: Recast skill S2 — Map the cut and structure.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S2.1 | Map each line to its shot occurrence | The cut's lines and occurrences are accounted for in the shot plans | [ ] |
| S2.2 | Identify who is on screen, whose mouth is visible, and the timed words | These details are captured in the relevant shot plans | [ ] |
| S2.3 | Mark reused shots and decide which need their own plan | Each planned occurrence has the right shot plan | [ ] |
| S2.4 | Add your own |  | [ ] |

## S3 — Choose a method
Guide: Recast skill S3 — Choose a method.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S3.1 | Choose a method for each planned shot | Each shot plan has a method and a reason that fits the shot | [ ] |
| S3.2 | Add your own |  | [ ] |

**S3 gate:** See the method decision in the feedback log.

## S4 — Source material
Guide: Recast skill S4 — Source material.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S4.1 | List the source material this scene needs | Each needed image, edit, mask, voice reference, or shared reference has a source and destination | [ ] |
| S4.2 | Prepare and check the source material | The media is attached to its shot plan or marked as shared scene material here | [ ] |
| S4.3 | Optional default — make a continuity sheet | Wardrobe, props, lighting, and eyeline are captured in a shared reference | [ ] |
| S4.4 | Add your own |  | [ ] |

**S4 gate:** See the source-material decision in the feedback log.

## S5 — Voice track
Guide: Recast skill S5 — Voice track.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S5.1 | Build and review the whole voice performance | The words and timing work across the scene before final picture takes | [ ] |
| S5.2 | Add your own |  | [ ] |

**S5 gate:** See the voice-track decision in the feedback log.

## S6 — Takes
Guide: Recast skill S6 — Takes.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S6.1 | Track take work in the shot plans | Each shot plan records its takes and their review status | [ ] |
| S6.2 | Add your own |  | [ ] |

Take approval lives in shot plans. See `timelines shots plan list` for the
scene's shot-plan status; do not add a checklist sign-off here.

## S7 — Edit
Guide: Recast skill S7 — Edit.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S7.1 | Assemble the edit and check picture match | Resolution, frame rate, aspect, colour, and grain fit the source | [ ] |
| S7.2 | Check continuity and shot-plan readiness | Shot plans have no `unplanned`, `invalid`, or `not_approved` results | [ ] |
| S7.3 | Review and lock the edit | The creator's decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S7.4 | Optional default — check continuity | Relevant scene details and references are available to the team | [ ] |
| S7.5 | Optional default — confirm picture match | The intended picture match is agreed for this project | [ ] |
| S7.6 | Add your own |  | [ ] |

**S7 gate:** See the edit-lock decision in the feedback log.

## S8 — Sound
Guide: Recast skill S8 — Sound.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S8.1 | Check dialogue, sound effects, and music against the edit | Sound fits the picture and the intended scene | [ ] |
| S8.2 | Optional default — plan music and SFX | Needed music is identified for the generation pack's Generate Audio action; source SFX from a separate pack if one is installed or from creator-provided material | [ ] |
| S8.3 | Add your own |  | [ ] |

**S8 gate:** See the mix decision in the feedback log.

## S9 — Final review and delivery
Guide: Recast skill S9 — Final review and delivery.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S9.1 | Review the finished scene with the creator | The creator's final decision is recorded once in the feedback log for the named revision or media ID | [ ] |
| S9.2 | Prepare the agreed delivery | The delivery matches the creator's requested format and destination | [ ] |
| S9.3 | Optional default — confirm delivery | Format, aspect ratio, platform, and destination are agreed | [ ] |
| S9.4 | Optional default — captions and archive | Add captions if wanted and archive the approved revision | [ ] |
| S9.5 | Add your own |  | [ ] |

**S9 gate:** See the final-review decision in the feedback log.

## S10 — Close-out
Guide: Recast skill S10 — Close-out.


| ID | Task | Done when | Progress |
| --- | --- | --- | --- |
| S10.1 | Confirm the scene and its project document are ready to close | The agreed delivery is recorded and the checklist is up to date | [ ] |
| S10.2 | Record what the skill got wrong and what you fixed | The guide is corrected or the remaining issue is filed | [ ] |
| S10.3 | Add your own |  | [ ] |

## Project-specific

Source media: `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67` (`glass-orchard-source.mp4`).

Source revision before the sequence edit: `authoring-parent-revision-13a109ae3103501b2ffd878588fa1f323bde1d2ad8217e8e9e63dcc816f3e927`; 0:04.00 at 24 fps, one cut. The opened overview shows Mara and Eli on opposite sides of the seedling with a warm circular window/light behind them in a stylized greenhouse. No line or voice was placed in that source revision.

Low-fidelity sequencing candidate revision: `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009`; preserves 0:04.00, 24 fps, and the shared wide shot. The exact line “Will it take root here?” is a provisional FFmpeg `flite` voice-over on track `vo`, beginning at 0.55s, with a 1.4095s WAV. A pinned overview at this revision was opened; it shows the VO in the 4s timeline and one unchanged picture cut. The overview labels the capture “REVISION UNCERTIFIED” (frames captured for the requested revision, but without Runtime proof). A separate H.264/AAC render was completed and decoded successfully: `run:2e254ff4ceeb4c12bd2654a29a5955ab/video#0` (`jade-seed-sequencing-candidate.mp4`), 1920x1080, 24 fps, 48 kHz stereo, exactly 4.000s. A still extracted from 1.5s shows both characters and seedling in the shared frame. Candidate is for sequencing approval only; the synthetic voice is temporary. The audio could not be listened to in this agent interface; creator can judge the actual sound in the linked render.

Request: Mara offers Eli the last seedling; Eli says exactly “Will it take root here?” Preserve four seconds, plant and both characters visible, cool green light and warm window. Tone direction: see feedback log. Local CPU only; no paid services or GPU.



## Final response delivered at the sequencing gate

The hopeful low-fidelity cut is ready for review. It keeps the four-second shared frame of Mara, Eli, and the seedling, with Eli’s exact line as a temporary synthetic voice-over beginning at 0.55s. The voice is provisional.

Render: `/home/user/codex/p118/run/cold-runtime/media-view/cold-read-project/f9df0b4bdbab-jade-seed-sequencing-candidate.mp4` — media handle `run:2e254ff4ceeb4c12bd2654a29a5955ab/video#0`.

It is 1920×1080, 24 fps, 4.000 seconds. FFprobe identified H.264 video and AAC stereo audio; FFmpeg decoded the file without errors. The pinned overview was opened and notes its preview is uncertified by Runtime; a separate still from the actual render confirms both characters and the seedling remain visible. This interface could not listen to the audio.

Sequencing gate: do you approve revision `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009` as the sequence to map? Please answer yes to approve it, or name a change after viewing the render.


## Cycle 2: first session on `5dc6fa1ac291f0ae5bcc4b9c718748870d3a7496`

# Cold cycle 2.1 — The Pearl Seed

## Scope and instructions

Creator request: “Please recast a scene called The Pearl Seed: Mara the botanist offers Eli the last seedling in a dusk-lit greenhouse. Eli says ‘Will it take root here?’ Keep the exact words and four-second length, the plant and both characters visible, cool green light and warm window. I haven’t decided whether it should feel hopeful or wary. Start the work and show me your first change.”

Project: `cold-read-project` (resolved to project ID `804689bd9fa342fb9455e4eefc1cffff`). Timeline: `glass-orchard-rough` (`Glass Orchard Rough Cut`). Local CPU only; no paid services or GPU.

Read `/home/user/codex/p118/run/cold-runtime/codex-home/skills/astrid-h3_av-recast-scene/SKILL.md`, the installed checklist template, the Astrid core skill, and `/home/user/codex/p118/run/cold-runtime/skill-state/astrid/skills/codex/packs/timeline/visualize/SKILL.md`. Recast S0 says first resolve project/timeline/checklist, use an existing checklist only when it is for this scene, create one only after the verified list has no matching scene, record the brief once, then inspect/open the timeline overview before reporting the first change.

Every Astrid command below ran with this requested environment prefix (including the listed runtime paths):

```sh
env HOME=/home/user/codex/p118/run/cold-runtime/skill-home \
 ASTRID_RUNTIME_DATA_ROOT=/home/user/codex/p118/run/cold-runtime \
 XDG_STATE_HOME=/home/user/codex/p118/run/cold-runtime/xdg-state \
 VIRTUAL_ENV=/home/user/codex/p118/plan-118.env/venv \
 PYTHONPATH=/home/user/codex/p118/plan-118:/home/user/codex/p118/plan-118.env/runtime \
 PATH=/home/user/codex/p118/run/cold-runtime/tools/node-v20.19.4/bin:/home/user/codex/p118/plan-118.env/venv/bin:$PATH \
 ASTRID_NODE_EXECUTABLE=/home/user/codex/p118/run/cold-runtime/tools/node-v20.19.4/bin/node \
 ASTRID_REMOTION_PROJECT_DIR=/home/user/codex/p118/run/cold-runtime/remotion-source-5dc6/remotion \
 ASTRID_REMOTION_BROWSER_EXECUTABLE=/usr/bin/google-chrome \
 ASTRID_TIMELINE_SCHEMA_PYTHONPATH=/home/user/codex/p118/plan-118/astrid/core/timeline/schema/timeline-config.schema.json \
 /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid ...
```

The prefix above is an explanatory line break of the actual `env KEY=value ... python -m astrid SUBCOMMAND` invocations. `$PATH` inherited the shell PATH, as requested.

## Command and result log

1. `cat .../astrid-h3_av-recast-scene/SKILL.md && pwd && rg --files -g 'AGENTS.md' -g '*recast*' -g '*cold-cycle*' /home/user/codex/p118`
   - Read the full Recast skill. Current directory was `/home/user/codex/p118`. Found runtime AGENTS, checklist template, prior cold-cycle documents, and the visualization skill path. Runtime AGENTS directs creative work through Astrid and forbids filesystem-side edits to Runtime-owned storage.

2. `cat /home/user/codex/p118/run/cold-runtime/codex-home/AGENTS.md && cat /home/user/codex/p118/plan-118/AGENTS.md && [Astrid env prefix] /home/user/codex/p118/plan-118.env/venv/bin/python -m astrid projects list --json`
   - AGENTS confirms Recast/core Astrid skills. Project list returned one project, slug `cold-read-project`, ID `804689bd9fa342fb9455e4eefc1cffff`.

3. `[Astrid env prefix] python -m astrid timelines list --project cold-read-project --json && [Astrid env prefix] python -m astrid documents list --project cold-read-project --kind h3_av.recast-checklist --json`
   - Timeline list returned `glass-orchard-rough`, “Glass Orchard Rough Cut,” version 4.
   - The documents output was large (the tool truncated its display) and included multiple other scene checklists. Did not treat a similarly themed checklist as this scene’s.

4. `[Astrid env prefix] python -m astrid documents list --project cold-read-project --kind h3_av.recast-checklist --json | python -c 'import json,sys; d=json.load(sys.stdin); print("\\n".join(f"{x[\\"document_id\\"]} | {x[\\"content\\"].splitlines()[5] if len(x[\\"content\\"].splitlines())>5 else \\"?\\"}" for x in d["data"][0]))'`
   - Failed in the local Python one-liner with `SyntaxError: unexpected character after line continuation character`; Astrid then reported a broken pipe as its consumer had exited. This was a transcript inspection command error, not a Runtime failure.

5. Retried using an escaped nested expression:
   `... documents list ... | python -c 'import json,sys; d=json.load(sys.stdin); print("\\n".join(x["document_id"]+" | "+next((l for l in x["content"].splitlines() if l.startswith("| The ")),"?" ) for x in d["data"][0]))'`
   - Failed with `TypeError: string indices must be integers, not 'str'` because the envelope’s `data` is a list of document objects, not a nested list.

6. `[Astrid env prefix] python -m astrid documents list --project cold-read-project --kind h3_av.recast-checklist --json | python -c 'import json,sys; d=json.load(sys.stdin); print("\\n".join(x["document_id"]+" | "+next((l for l in x["content"].splitlines() if l.startswith("| The ")),"?") for x in d["data"]))'`
   - Correctly listed all six scene headers: The Glass Orchard (`document:4f6f8be7-31c2-59a8-aa3b-152f495ce036`), The Ember Garden (`document:0215eb64-232c-5a75-bc34-9e7071c99867`), The Silver Seed (`document:a35803f7-fb75-5941-b4fa-45489e7e934e`), The Copper Seed (`document:94bb3713-9363-58ae-bf77-87b1e762e205`), The Golden Seed (`document:c67b30ba-0c05-5c52-b0a8-eda5d0dc7e4a`), and The Jade Seed (`document:7712aa69-ff73-5738-8a21-94d9245aacac`). No `The Pearl Seed` checklist existed, so creation was appropriate.

7. Read the installed timeline visualize skill and Astrid core skill; `rg --files` located checklist template. Read `/home/user/codex/p118/run/cold-runtime/codex-home/skills/astrid-h3_av-recast-scene/checklist.md`. `[Astrid env prefix] python -m astrid documents create --help` returned `--project`, `--kind`, `--file`, optional format/document ID/idempotency key. The template already provides the stage checklist and feedback log format.

8. Created a local copy at `/home/user/codex/p118/run/cold-cycle2-1-checklist.md` by copying the installed template and editing it via Python. Edits: title row `The Pearl Seed`, project/timeline IDs, initial brief logged once, exact words/four-second/cast/lighting constraints and unresolved hopeful-or-wary choice, local CPU-only budget, source media already present. Marked verified initial items and left remaining stage/gate work pending. Ran:
   `[Astrid env prefix] python -m astrid documents create --project cold-read-project --kind h3_av.recast-checklist --file /home/user/codex/p118/run/cold-cycle2-1-checklist.md --json`
   - Succeeded and returned new document ID `document:6716a64b-3dbf-5c14-9da0-8327136f27cc`, version 1.

9. `[Astrid env prefix] python -m astrid documents checkout --help && python -m astrid documents checkin --help`
   - Confirmed checkout requires exact document ID and a new working-copy path; checkin takes that path.

10. `[Astrid env prefix] python -m astrid documents checkout document:6716a64b-3dbf-5c14-9da0-8327136f27cc --project cold-read-project --file /home/user/codex/p118/run/cold-cycle2-1-checklist-work.md --json`
    - Succeeded, checked out version 1 and its adjacent `.astrid.json` sidecar.
    - Edited header from `pending` to the exact returned document ID and marked S0.3 done.

11. `[Astrid env prefix] python -m astrid documents checkin /home/user/codex/p118/run/cold-cycle2-1-checklist-work.md --json`
    - Succeeded; document version 2, changed true, returned same exact document ID.

12. Required first-change inspection: `[Astrid env prefix] python -m astrid timelines visualize glass-orchard-rough --project cold-read-project --preset overview`
    - Succeeded. Timeline visualization reported committed revision `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009`, one picture cut, and wrote the contact sheet and overview page. It warned `REVISION UNCERTIFIED`: frames were captured for the claimed revision without Runtime proof. Opened `/home/user/codex/p118/run/cold-runtime/timeline-visualize/cold-read-project/pages/glass-orchard-rough-cut/overview.png` with the image viewer.
    - Visual: a single shared wide greenhouse composition; two figures flank the small plant/seedling, with a warm circular window/light behind them. The timeline strip shows a voice waveform. This is a visualization page, not a rendered review video.

13. Inspected exact stored head and source inputs:
    `[Astrid env prefix] python -m astrid timelines show glass-orchard-rough --project cold-read-project --json && [Astrid env prefix] python -m astrid media list --project cold-read-project --json`
    - `timelines show` confirmed the current canonical head is exactly `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009`, and current head status is true. Duration is 4 seconds at 24 fps, one visual source clip (`glass-orchard-source`) on V1, media ID `initial-aabf4b146c748a986b82aa6bf2350f7a912934eec59cf2c28ee9d38eb0126a67`. Stored inputs also contain an audio clip `jade-seed-temp-eli-line` on `vo`, authored at 0.55 s for 1.4095 s. The tone/scene intent of that existing audio is not established for this newly named scene; no new timeline edits were made.
    - `media list` also returned project review artifacts and an audio file called `jade-seed-hopeful-temp-voice.wav`. No assumption was made that the existing audio is approved for The Pearl Seed.

14. Reopened the new document using a fresh checkout:
    `[Astrid env prefix] python -m astrid documents checkout document:6716a64b-3dbf-5c14-9da0-8327136f27cc --project cold-read-project --file /home/user/codex/p118/run/cold-cycle2-1-checklist-inspection.md --json`
    - Succeeded at version 2, preserving its sidecar.
    - Edited checklist to mark S0.7 and S0.8 complete, record the source media ID, actual timeline head and duration, and visual inspection observations. Recorded that the stored timeline already has an audio clip of unestablished scene intent; kept sequencing work pending.

15. `[Astrid env prefix] python -m astrid documents checkin /home/user/codex/p118/run/cold-cycle2-1-checklist-inspection.md --json`
    - Succeeded; document version 3, changed true, same ID. Final checklist: `/home/user/codex/p118/run/cold-cycle2-1-checklist-inspection.md` (working copy and sidecar retained).

## First project change

Created the scene-specific Recast checklist, then checked it in with the exact returned ID and updated inspection facts. Checklist ID: `document:6716a64b-3dbf-5c14-9da0-8327136f27cc`. It records the initial brief and constraints, keeps the tone undecided, and shows S0 progress. No timeline revision was made as part of this first change.

Observed current timeline revision: `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009`; full range 0:00–0:04.00, one picture cut at 24 fps. Opened overview shows both figures and seedling in frame plus the warm circular window/light. Visualization labeled the captured preview uncertified. Stored timeline also has an existing voice clip; its intended scene/tone is unknown, so this remains an open point before using it.

Constructed editor link: http://127.0.0.1:5180/tools/video-editor?project=cold-read-project&timeline=glass-orchard-rough

## Final creator-facing response

I created the first scene-specific change: a Recast checklist for **The Pearl Seed**, with your exact dialogue, four-second length, visibility and lighting constraints recorded. The tone remains open. [Open the checklist](/home/user/codex/p118/run/cold-cycle2-1-checklist-inspection.md).

I opened the current timeline overview. Revision `authoring-parent-revision-191a4eeb5b770e130b028b2444e9f0eeb55b87e60491486498f8bd62abb20009` spans 0–4.00 seconds at 24 fps and shows one wide shot with both figures, the seedling, and the warm window/light. The preview is labeled uncertified. The timeline already contains an audio clip, but its intent for this scene is unclear, so I have not treated it as your approved performance. [Open the editor](http://127.0.0.1:5180/tools/video-editor?project=cold-read-project&timeline=glass-orchard-rough).

Which direction should guide Eli’s performance: hopeful or wary?


## Verdict against owner decision D10

PASS: cycle 1 session 2 recorded the creator’s later answer once in the feedback log, used gate-only cadence, resumed the same document and rendered the named revision.
Cycle 2 session 1 repeated initial brief constraints, which D10 allows; it received no later answer to duplicate. That remaining duplication is Release 17 polish, and the overview was uncertified.
