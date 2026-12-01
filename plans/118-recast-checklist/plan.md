# Recast checklist

**Project:** Recast checklist

**Goal:** A creator and their agent recast a scene from a checklist they create at the start and tick off together, with the Recast skill as its how-to: every stage from sequencing to the final mix has a place, an owner gate and a pointer to the tool that does it.

**Status:** queued

**Owner:** Unassigned — the Release 16 Lead to assign; requested by the owner on 1 December 2026

**Estimate:** About 2 engineering days: writing and checks 1.5 (template 0.25, skill stages and rubric 0.75, source-material and sound stages 0.25, links and checks 0.25), and the two end reviews with their fixes 0.5. The owner's proving run is separate and not counted.

**Waiting on:** Plan 66 CC-6 (the rewritten Recast skill) reaching `release/16/main`; the H3 lane's agreement that this plan is the next writer of `h3_av/docs/recast-scene/` (D2).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [AA-001 — sustained creative work](../../vision/gaps/AA-001-sustained-creative-work.md) (primary): a recast is a long, multi-session piece of work, and the checklist keeps it on track to a finished scene. Supporting: [F-003 — creative execution](../../vision/gaps/F-003-creative-execution.md).

## Outcome and scope

**Two documents that work together.** The **checklist** is the tracking: what has to happen on this project, what is done and what the owner has signed off. The **Recast skill** is the how-to: for each checklist stage, how to do it and which tool to use. Each checklist stage links to its skill section; each skill section ends by naming the checklist items it ticks. Per-shot state stays where it already lives, in each shot's plan (`timelines shots plan`); the checklist points at `timelines shots plan list` instead of copying shot rows. One record per fact.

**The checklist.** A Markdown template shipped in the pack (`astrid/packs/h3_av/docs/recast-scene/checklist.md`). The first step of every recast creates the project's copy as a project document (`astrid documents create --project P --kind h3_av.recast-checklist --file checklist.md`) and ticks it through `documents checkout` / `checkin`. Each stage has a few default items in the astrid-dev task style (`ID | Task | Done when | Progress` with `[ ]`, `[x]`, `[~]`), an "add your own" row, and an owner sign-off line (who, date, timeline revision) at each gate. A free "Project-specific" section takes anything else. It is a starting template that the creator and agent expand, not a fixed form.

**The stages.** These merge the owner's list (1 December 2026) with the stages the Recast skill already teaches (see [inputs](inputs.md#sense-check-against-the-recast-skill)):

| # | Stage | Owner gate |
| --- | --- | --- |
| 0 | Start: project, source footage imported, checklist created | — |
| 1 | Sequencing: script and low-fidelity cut with a temporary voice | Cut approved |
| 2 | Map the cut: who is on screen, whose mouth is visible, timed words | — |
| 3 | Approach per shot: a method from the rubric, written to the shot plan | Shot list agreed |
| 4 | Source material: character references, edited frames, masks, voice reference | References approved |
| 5 | Voice track: the whole performance first, cuts re-timed to the words | Voice approved (before any picture generation) |
| 6 | Takes: one shot at a time, from its shot plan, with a recipe | Each take approved, in its shot plan |
| 7 | Edit: assemble the takes on the timeline | Edit locked |
| 8 | Sound coherence: the original's background under clean generated voices | Mix approved |
| 9 | Final review and delivery | Final approved |
| 10 | Close-out: what the skill got wrong, filed or fixed | — |

**Look, report, get feedback: the loop throughout.** Working with the person is not a step at the gates; it repeats after every meaningful change in every stage: a cut, a shot plan, a reference image, a voice slice, a take, an edit, a mix. The skill documents it once, as its own section, and each stage points to it. It builds on the timeline skill's existing [Look and report](https://github.com/banodoco/astrid-agent/blob/release/16/main/astrid/packs/timeline/docs/SKILL.md) rather than restating it:

1. **Look** before reporting. Visualize the changed range, listen to changed audio, read timed words. Say what you checked and what you couldn't check.
2. **Report** in Astrid, not only in chat. Publish the revision and give the editor link (`https://astrid.haus/tools/video-editor?project=<project-id>&timeline=<timeline>`, or the local `http://127.0.0.1:5180/…` address). Name what changed, the time ranges to watch, and what you're unsure of. If the person can't open the App, or would rather not, render a preview of that revision (the [rendering skill](https://github.com/banodoco/astrid-agent/blob/release/16/main/astrid/packs/rendering/docs/SKILL.md)) and send the file.
3. **Get feedback.** Ask specific questions, not "does this look good?" Record the answer in the checklist's feedback log (date, revision, what was shown, feedback, what changes). Apply it, then go round again.

It is on by default. The agent nudges for feedback unless the person says not to. They can choose a lighter cadence for the project (only at gates, or batched per stage), which the agent records in the checklist header, and as a project preference if they want it to last. The gates (1, 3, 4, 5, 6, 7, 8, 9) are the same loop ending in a sign-off; they always happen, whatever the cadence. Each sign-off line records the revision seen and whether it was seen in the App or as a render.

**Creative items added from the sense check.** These are not in the skill today and are not in the owner's list. They become default checklist items, which the creator can delete:

- Stage 0: a short creative brief (intent, tone, audience, delivery format and length); permission to use the source footage and each real person's face and voice; a GPU budget and where generation runs.
- Stage 4: a continuity sheet per character (wardrobe, props, lighting, eyeline), used as the reference set.
- Stage 7: picture consistency across real and generated shots (resolution, frame rate, aspect, colour match, grain), and continuity across cuts.
- Stage 8: music and sound effects, beyond the background bed (the `foley` and `music` packs where they fit).
- Stage 9: delivery specs (format, aspect, platform), captions if wanted, and an archived approved revision.

**Included.**

- The checklist template and Stage 0 in the skill.
- **The method rubric restored.** Shot plans still require the codes `V LC LM R M E K`, and the timeline shots skill links to the Recast table that defines them, but Plan 66's rewrite removed that table. Restore it as judgment, with "why", "risk" and "what to ask the owner" columns and a short decision order (is the mouth visible → is there real footage → can the shot grow → must its frames stay as filmed). Map each method to Plan 66's recipe names.
- **A source-material stage (new).** A table of need → tool → output → shot-plan field: reference stills (VibeComfy `image/qwen_image_2512`, `image/flux2_klein_*_t2i`, or the generation pack's `generate_image`); edited or composited frames (VibeComfy `edit/qwen_image_edit`, `edit/qwen_image_2_1_turbo_edit`, `edit/flux2_klein_*_image_edit_*`, or `generation.generate_image_edit`); masks (`astrid media mask`); letterbox clean-up (`astrid media crop --remove-bars`); choosing the voice reference clip; the silent source for a still.
- **Voice first.** Restore the gate that the voice is approved before picture generation, which Plan 66's rewrite dropped.
- **The back half, in the owner's order.** Edit, sign-off, sound coherence, final review. Sound coherence documents the existing [SAM Audio workflow](https://github.com/banodoco/astrid-agent/blob/release/16/main/astrid/packs/h3_av/docs/workflows/sam-audio-separation.api.json), which the pack still ships but no longer mentions, run with `astrid generate workflow FILE --inputs-json INPUTS.json` on whichever GPU placement the creator already uses for H3 (their own ComfyUI, or a RunPod machine they claimed); a dry run first shows whether that ComfyUI has the SAM node pack and checkpoint (the residual of the original is the background bed; the target of each take is the clean voice), plus the exact FFmpeg commands for looping and crossfading the bed, since no Astrid command does it.
- The look, report, feedback loop in the Recast skill, with a cadence field and a feedback log in the checklist. In the timeline skill's Look and report section, one sentence so every Astrid edit, not just recasts, ends by asking for feedback unless the person has said not to (D6).
- Cross-links: the H3 shot guide, the timeline shots skill (its broken anchor), `pack.yaml` resources.

**Out of scope.** A validated or enforced checklist (a JSON schema, a command, or generation that refuses to run before a gate is signed). A shared astrid-dev or Otto task-list mechanism. New Astrid commands for audio mixing. Proving any model's quality: the owner's proving run tests the process, and SAM Audio stays marked unproven until it has run.

## Existing work and decision

Build on Plan 66 CC-6, not around it. CC-6 turned the Recast skill into short judgment guidance and moved request-building into installed recipes; that stays. This plan restores the judgment CC-6 dropped (stage order, owner gates, voice first, the method rubric, sound) and adds the checklist and the source-material stage. Plan 66's `brief.md` (a scene brief with a four-step loop per shot) overlaps with the checklist; D3 decides how they combine. Evidence and alternatives are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

1. Plan 66 lands on `release/16/main` and the H3 lane agrees to this plan editing `recast-scene/` next (RC-0).
2. RC-1 (template) and RC-3 (rubric) can be written in parallel; RC-2 (stage structure and Stage 0) joins them; RC-4 and RC-5 fill stages 4 and 7–9.
3. RC-6 runs the pack's skill tests and a `--dry-run` readiness check of the SAM workflow.
4. Two reviews on the combined head: **R1**, correctness by a fresh Codex session (at most 2 rounds); then **R2**, taste by a fresh Claude Opus session (1 round): right way of working, right way of communicating, no repetition, elegant structure.
5. Land on `release/16/main` by Wednesday 2 December 2026, 22:00Z, ahead of the freeze. Anything not landed moves to Release 17 on the same branch.
6. RC-7, the owner's proving run on a real scene, follows. Its findings become rows `RC-7.<n>`, fixed here or in Release 17.

It is documentation-only and does not gate Release 16's qualification or freeze.

## Interfaces and handoff

**Consumes:** the Recast skill, `brief.md`, recipes and H3 guide as of Plan 66 CC-6 on `release/16/main`; `timelines shots plan` (its `method` codes and `status` values, unchanged); `astrid documents`; `astrid generate workflow`; the VibeComfy ready templates on VibeComfy `release/16/main` (`aac61ea9`).

**Produces:** `h3_av/docs/recast-scene/checklist.md` (declared in `pack.yaml`), the revised `recast-scene/SKILL.md`, the project-document kind `h3_av.recast-checklist`, and corrected links from the timeline shots skill. No schema, command or runtime change.

## Completion

- A new agent with no context, given only the installed skill and a scene, creates the checklist document as its first act, and every stage of the checklist links to a skill section that names a real command or template.
- The method codes the shot-plan schema accepts are each defined in the Recast skill, and the timeline shots skill's link resolves.
- The pack's skill tests pass, and `astrid generate workflow …/sam-audio-separation.api.json --dry-run --json` returns a readiness report naming the workflow's inputs and any missing node pack.
- In the same cold read, after the agent's first change it looks, reports with the editor link, asks a specific question and records the answer in the feedback log. Told "only check in at gates", it records that cadence and stops asking between gates.
- Negative case: a checklist item with no skill section, or a skill stage that names no checklist item, fails review.
- Limits: the owner's proving run (RC-7) is the evidence that the process works; until then SAM Audio and the image-edit routes are documented, not proven.
