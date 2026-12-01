# Tasks — Recast checklist

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** `RC-0` … `RC-7`. **Critical path:** RC-0 → RC-2 → RC-6 → landing; RC-1, RC-3, RC-4 and RC-5 run beside RC-2. RC-7 follows landing. **Test inventory:** astrid-agent `tests/packs/h3_av/test_skill_examples_admitted.py`, `tests/test_pack_declared_skills.py`, `tests/packs/test_pack_skill_frontmatter.py`, `tests/test_setup_skill_pack.py`.

All scopes are in astrid-agent under `astrid/packs/` unless stated. Focused proof for every docs card, run on the plan branch:

```bash
python -m pytest -q tests/packs/h3_av/test_skill_examples_admitted.py tests/test_pack_declared_skills.py tests/packs/test_pack_skill_frontmatter.py tests/test_setup_skill_pack.py
```

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| RC-0 Plan 66 has landed and the H3 lane agrees this plan writes `recast-scene/` next; plan branch `release/16/plan-118` cut (D2) | N | Plan 66 merge | astrid-dev board posts; branch cut | Board #2090 and #2030 comments; the branch head contains CC-6's `recast-scene/brief.md` | [ ] |
| RC-1 Checklist template: stages 0–10, default items with "Done when", "add your own" rows, gate sign-off lines (who, date, revision, seen in App or render), a Project-specific section | N | — | `h3_av/docs/recast-scene/checklist.md`; `h3_av/pack.yaml` resources | The pytest line; every stage heading links to an anchor in `recast-scene/SKILL.md` that RC-2 creates (checked by hand, listed in the PR) | [ ] |
| RC-2 Recast skill structure: Stage 0 (create the document of kind `h3_av.recast-checklist`, re-read it each session, tick with checkout/checkin); one section per stage, each ending with the checklist items it ticks; the gate review rule (publish, editor link, render fallback); per-shot state stays in shot plans; resolve `brief.md` per D3 | X | RC-0 | `h3_av/docs/recast-scene/SKILL.md`, `brief.md` | The pytest line; cold read: a fresh small-model session given only the installed skill and a scene description names `documents create --kind h3_av.recast-checklist` as its first command | [ ] |
| RC-3 Method rubric: the `V LC LM R M E K` table with use-when, why, risk and ask-the-owner columns; decision order; each method mapped to Plan 66 recipe names; voice-first rule; fix the shots skill's anchor | X | RC-0 | `recast-scene/SKILL.md` (Stage 3 and 5 sections); `timeline/docs/shots/SKILL.md` line 80 | The pytest line; every code that `timelines shots plan set --set method=` accepts appears in the table; the shots skill's link resolves | [ ] |
| RC-4 Source-material stage: need → tool → output → shot-plan field, covering reference stills, edited and composite frames, masks, letterbox clean-up, voice reference, silent source, continuity sheet | N | RC-2 | `recast-scene/SKILL.md` (Stage 4) | The pytest line; each named template exists on VibeComfy `release/16/main` and each named action in `generation/pack.yaml` | [ ] |
| RC-5 Back half: Stage 7 edit (assemble, picture match, continuity, sign-off); Stage 8 sound (SAM workflow through `generate workflow` on the creator's existing GPU placement, bed loop and crossfade FFmpeg commands, music and SFX, stem checks, marked unproven); Stage 9 final review and delivery; Stage 10 close-out | N | RC-2 | `recast-scene/SKILL.md` (stages 7–10) | The pytest line; `astrid generate workflow astrid/packs/h3_av/docs/workflows/sam-audio-separation.api.json --placement local --dry-run --json` returns a readiness report (missing nodes are an expected, recorded result) | [ ] |
| RC-6 Cross-links and final check: the H3 shot guide points at the checklist; links resolve; one combined PR into `release/16/plan-118` | N | RC-1 to RC-5 | `h3_av/docs/SKILL.md` (one line); the files above | The pytest line on the merged plan branch; a link list in the PR | [ ] |
| RC-7 Owner proving run on a real scene; findings become rows `RC-7.<n>` | owner | RC-6 landed | none | The owner's checklist document with its gates signed, and the findings list | [ ] |
