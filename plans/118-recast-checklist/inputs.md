# Inputs — Recast checklist

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the owner accepted the scope on 1 December 2026, with a sense check by Astra before the run (D8). History: on 1 December 2026 the owner asked for a project checklist that every recast creates first and works through, as a template the creator can add to, working alongside the Recast skill ("one is the tracking, the other is the how-to"), placed in Release 16. The owner listed the stages: sequencing; the approach per clip, with a short rubric; which source material to make, and with which image model or edit template; structure and shot metadata; editing with the timeline tools; edit sign-off; sound coherence with SAM Audio; and the final pass with the person. The owner also asked that reviews happen in the Astrid App, with a link, or as a render when the App can't be used; and that look, report and feedback be a loop repeated throughout, nudged by default unless the person asks not to. The owner accepted the scope on 1 December 2026 ("accept all"), with D3 to D6 as recommended, subject to the sense check (D8).

**Prior art:** Read on 1 December 2026 (identities below).

- **Recast skill on `release/16/main`** (astrid-agent `55636b01`): a long staged guide. Stage 1 is the script and low-fidelity cut, with an owner gate. Stage 2 maps the cut. Stage 3 is the method table `V LC LM R M E K` with "use when" and rules of thumb. Stage 4 is the voice track, gated before any picture. Stage 5 is the picture passes, with per-take approval in the shot plan. Stage 5b is SAM Audio separation, never run on a GPU. Stage 6 is assemble and review. A worked example closes it.
- **Recast skill on `release/16/plan-66`** (astrid-agent `bcd5083d`, CC-6 closed by `fd1db374`; commits `e5c428da`, `6cbde865`, `b3146db3`): rewritten to about 40 lines of judgment. It adds `recast-scene/brief.md`, a scene brief with a four-step loop per shot, and points request-building at installed recipes (`h3:continuation`, `h3:character-swap`, `h3:fixed-audio-redub`, `h3:shot-fixed-audio-redub` and others).
- **Shot plans** (`timeline/docs/shots/SKILL.md#shot-plans`, unchanged on both branches): `metadata.plan` per shot, with `method` limited to `V LC LM R M E K`, `status` (`planned`, `in_progress`, `take_ready`, `approved`), inputs and takes. `plan list` reports `unplanned`, `invalid` and `not_approved`. Line 80 links to `recast-scene/SKILL.md#stage-3---shot-list-pick-a-method-for-each-shot`.
- **Project documents** (`docs/guides/preferences-and-documents.md`, `docs/packs/data-storage.md`): Runtime-owned, versioned and typed by kind, with conflict-safe `checkout`/`checkin`. Packs may own a stable kind. No project-level checklist, milestone or sign-off concept exists anywhere in astrid-agent; `astrid tasks` is the generation job queue.
- **astrid-dev task lists** (`templates/project/tasks.md`): a table with progress `[ ]`, `[x]`, `[~]`. The checklist borrows that look and none of its tooling.
- **Tools for the stages:** VibeComfy `release/16/main` (`aac61ea9`) ships `edit/qwen_image_edit`, `edit/qwen_image_2_1_turbo_edit`, `edit/flux2_klein_{4b,9b}_image_edit_{base,distilled}`, `image/qwen_image_2512`, `image/qwen_image_2_1_turbo`, `image/flux2_klein_*_t2i` and `audio/qwen3_tts_voice_clone`. The generation pack declares `generate_image` and `generate_image_edit`. `astrid generate workflow FILE --placement … --inputs-json …` runs any ComfyUI graph, with a `--dry-run --json` readiness report (generation skill, "Run a ComfyUI workflow file"). The timeline skill builds the editor link (`https://astrid.haus/tools/video-editor?project=…&timeline=…`) and renders only on request.

### Sense check against the Recast skill

| Owner's stage | `release/16/main` skill | After Plan 66 CC-6 | This plan |
| --- | --- | --- | --- |
| Sequencing | Stages 1–2 | One sentence in the brief | Stages 1–2, gate restored |
| Approach per clip, with a rubric | Stage 3 table | Recipe list only; codes undefined | Stage 3, rubric restored and extended, mapped to recipes |
| Source material (image model, Qwen edit) | Mentioned in passing (lens composite) | Absent | Stage 4, new |
| Structure and shot metadata | Shot plans through stages 2–6 | Kept | Kept; checklist points at `plan list` |
| — (not in the owner's list) | Stage 4, voice first, gated | Absent | Stage 5, gate restored |
| — (not in the owner's list) | Stage 5 takes | Brief steps 2–4 | Stage 6 |
| Edit with the timeline tools | Stage 6, three lines | One sentence | Stage 7 |
| Edit sign-off | Absent (per-take only) | Absent | Stage 7 gate |
| Sound coherence (SAM Audio) | Stage 5b, unproven, before the edit | Absent; workflow file orphaned | Stage 8, after edit lock |
| Final pass | "Render only when asked" | One sentence | Stage 9 gate |
| Project checklist | Absent | `brief.md` (per scene and per shot, no tracking) | Stage 0 and template |

Two stages the skill has and the owner's list doesn't, the voice track and the takes, stay in. Plan 66's rewrite also leaves two concrete defects that this plan fixes: method codes the schema still requires but no skill defines, and the shots skill's dead anchor.

**Approach:** Markdown template plus a project document, linked to and from the skill. Alternatives considered:

- A JSON checklist validated by the pack, or gates enforced at generation. Rejected for now: real code, tests and a contract during a freeze week, for a process not yet proven.
- Per-shot rows in the checklist. Rejected: they would duplicate shot plans.
- An astrid-dev or Otto task mechanism (Plan 117's transitions). Rejected: that serves the development process, not a creator's project.
- Only restoring the old long skill. Rejected: it undoes Plan 66's recipe direction and still has no tracking.

**Challenge:** No separate planning critique: the two end reviews (R1, R2) and the owner's proving run (RC-7) cover it. The risk is overlap with the H3 lane's files (D2).

**Proof and limits:** See [Completion](plan.md#completion). Pack tests and a workflow dry run prove links and admission, not creative quality or model behaviour. SAM Audio, the image-edit routes and voice-first by long recording stay unproven until RC-7.

**Review rounds:** Decided by the owner on 1 December 2026: two levels of review at the end, after RC-6 and before landing. **R1**, a correctness review by a fresh Codex session (route S), at most 2 rounds: are the commands, templates, codes, links and stage cross-references real and consistent. **R2**, a taste review by a fresh Claude Opus session (route T), 1 round, on the head that closed R1: does it do things the right way, communicate the right way, avoid repetition, and read as elegantly structured. The round limits are this plan's recommendation; the owner can raise them. The owner's proving run (RC-7) follows landing.

**Run start:** Pending — no run is authorized. Next: the owner gives the go and the Lead names the accountable session.

## Owner decisions

- **D1 Release.** Decided 1 December 2026: Release 16, with no lane, not gating qualification or the freeze; it lands by Wed 2 Dec 22:00Z or moves to Release 17 on the same branch. The owner asked for Release 16; the landing slot is the plan's recommendation, accepted with the scope.
- **D2 Base of `release/16/plan-118`.** Decided 1 December 2026: Plan 66 is not yet on `release/16/main`, and the owner said "you merge it in and then run please". `release/16/plan-118` is cut from `release/16/plan-66` with `release/16/main` merged in, so the run starts now; at each check-in the manager merges both forward and reports conflicts in `recast-scene/`. Plan 118 lands only after Plan 66 has landed. The H3 orchestrator is told on board #2090. (Plan 66 itself is still the H3 lane's to land: this plan does not merge it into `release/16/main`.)
- **D3 `brief.md` and the checklist.** Decided 1 December 2026: the owner accepted the recommendation: the checklist replaces `brief.md`, and its four per-shot steps move into the skill's Stage 6.
- **D4 Storage.** Decided 1 December 2026: the owner accepted the recommendation: a Markdown project document of kind `h3_av.recast-checklist`; a JSON document validated by the pack stays deferred.
- **D5 Default creative items.** Decided 1 December 2026: the owner accepted the recommendation: brief, rights and consent, budget, continuity, picture match, music and SFX, and delivery are included as deletable defaults.
- **D6 Feedback loop beyond recasts.** Decided 1 December 2026: the owner accepted the recommendation: the loop lives in the Recast skill, and one sentence in the timeline skill's Look and report asks for feedback after every Astrid edit unless the person has said not to.
- **D7 Landing.** Decided 1 December 2026: the owner said "the release lead will merge, you just give it to them". The host hands the reviewed `release/16/plan-118` head to the Release 16 Lead; neither the host nor the manager merges it into `release/16/main`.
- **D8 Sense check before the run.** Decided 1 December 2026: the owner asked for a sense check by Astra, with Luna helpers, before work starts ("lets get astra to sense check before we start"). It is recorded in Challenge; findings that keep the outcome go into the cards, and any that change it come back to the owner.

## Source identities

| Repository and ref | Commit |
| --- | --- |
| `banodoco/astrid-agent` `release/16/main` | `55636b0176a6e7493e6a04d569d6db083ad69e4f` |
| `banodoco/astrid-agent` `release/16/plan-66` | `07d8720a7ac6f8f72bad69c46db75a722250ac2f` |
| `banodoco/vibecomfy` `release/16/main` | `aac61ea904aee9418d8d10e1efbdd827eb9c5106` |

Plan 66 CC-6 was read at `bcd5083d7d9a707f16d478321b168c6c0bc092fe`. VibeComfy templates are referenced only. Integration: `release/16/plan-118` (D2) into `release/16/main` by the Release 16 Lead (D7); astrid-dev `tasks.md` progress on `main`.

## References

- [Release 16](../../releases/16.md), [H3 lane brief](../../releases/16/briefs/h3.md), [Plan 66 CC-6 detail](../66-h3-composable-core/tasks.md#cc-6-detail).
