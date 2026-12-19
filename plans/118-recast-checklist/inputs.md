# Inputs — Recast checklist

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the owner accepted the scope on 1 December 2026 in the planning session (https://claude.ai/code/session_011EzfVz36HWvaAAYCWA8ow8), with a sense check by Astra before the run (D8). History: on 1 December 2026 the owner asked for a project checklist that every recast creates first and works through, as a template the creator can add to, working alongside the Recast skill ("one is the tracking, the other is the how-to"), placed in Release 16. The owner listed the stages: sequencing; the approach per clip, with a short rubric; which source material to make, and with which image model or edit template; structure and shot metadata; editing with the timeline tools; edit sign-off; sound coherence with SAM Audio; and the final pass with the person. The owner also asked that reviews happen in the Astrid App, with a link, or as a render when the App can't be used; and that look, report and feedback be a loop repeated throughout, nudged by default unless the person asks not to. The owner accepted the scope on 1 December 2026 ("accept all"), with D3 to D6 as recommended, subject to the sense check (D8).

**Prior art:** Read on 1 December 2026 at astrid-agent `release/16/main` `55636b0176a6e7493e6a04d569d6db083ad69e4f` and the other [source identities](./inputs.md#source-identities).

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

**Challenge:** Reviewed — sense check by Astra (Codex `plan_judgment` binding) with Luna helpers, read-only, on 1 December 2026 against plan SHA `536dd8b0` ([report](./evidence/sense-check-1.md)): **HOLD**, 18 findings, 15 blocking, none changing the outcome; all applied (owner D8). A fresh Astra re-check of `af90bf42` returned HOLD on 7 partly fixed items and 2 new ones, all applied; two further fresh re-checks followed; the third, on `8ffff419`, returned **ACCEPT**.

**Proof and limits:** See [Completion](plan.md#completion). Pack tests and a workflow dry run prove links and admission, not creative quality or model behaviour. The image-edit routes and voice-first by long recording stay unproven until the owner's run (RC-9); live SAM Audio proof stays with Plan 56's WS-L.

**Review rounds:** Decided by the owner on 1 December 2026: two levels of review at the end, after RC-7 (the joined head and its cold read) and before the handoff to the Lead. **R1**, a correctness review by a fresh Codex session on the `completion_reviewer` binding, at most 2 rounds: are the commands, templates, codes, links and stage cross-references real and consistent. **R2**, a taste review by a fresh Claude Opus session (route T), 1 round, on the head that closed R1: does it do things the right way, communicate the right way, avoid repetition, and read as elegantly structured. The round limits are this plan's recommendation; the owner can raise them. The owner's proving run (RC-9) follows landing.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits. owner-authorized. Go: the owner, 1 December 2026, in the planning session (https://claude.ai/code/session_011EzfVz36HWvaAAYCWA8ow8): "act as orchestrator for Plan 118, following the codex in claude code workstream, deploying a manager to execute end to end, checkin in every hour", and on the base, "you merge it in and then run please" (D2). Covers: RC-0 to RC-8, R1 and R2; RC-9 is the owner's. Plan SHA: astrid-dev `main` at the merge of the PR that records this line; the manager records the exact SHA in Source identities. Accountable: session `session_011EzfVz36HWvaAAYCWA8ow8` (sign-off `p118-host`), which hosts a Codex manager (`p118-manager-1`) and answers for the run; permission mode auto for the host, full access in the container for Codex; a Codex manager because the owner asked for one. Manager route X, on Terra: the plan branch is cut from another plan's unmerged branch and must be merged forward at each check-in, and RC-2 and RC-3 need judgment on Plan 66's recipes. Workers: the Codex manager's own sub-agents on each card's route; R1 by a fresh read-only Codex session on the high-judgment model; R2 by a fresh Claude Opus session that the host starts when the manager writes `READY: R2`. Model IDs in the run's git-ignored `run.yaml`. Release and landing: Release 16 ([releases/16.md](../../releases/16.md)). astrid-agent: plan branch `release/16/plan-118` cut by the manager from `release/16/plan-66` with `release/16/main` merged in (D2), task branches `p118/RC-n` from it. astrid-dev: `tasks.md` progress PRs only; the cold-read transcript goes to `run/cold-read.md`, and the host commits it as `evidence/cold-read.md`. RC-0's board posts (#2090, #2030) are the host's. May do alone: cut the plan branch; merge `release/16/plan-66` and `release/16/main` forward at each check-in and report conflicts in `recast-scene/`; dispatch and integrate the cards; merge task branches into the plan branch after the merged tree passes the card's focused proof; run R1 and dispose of its findings within its two rounds; run the pack's skill tests (no SAM run, D9); open and merge `tasks.md` progress PRs on a passing check. File friction as a `meta` issue. Needs the owner: scope or completion changes; any change to D1–D8; a paid call, GPU or pod; any push to `release/16/plan-66` or another plan's branch. Needs the Release 16 Lead: merging `release/16/plan-118` into `release/16/main` (D7); the host hands it over with R2's verdict. Advisor: none beyond the host; questions go to the host on the run board. Check-ins: the host's hourly check-in re-arms the keep-alive, posts STATUS on the board ([#2496](https://github.com/banodoco/astrid-dev/issues/2496), `board: release 16 plan 118`) and reports to the owner; the run ends at the Lead's landing receipt or the recorded Release 17 disposition (RC-8), or sooner if the owner stops it.

## Owner decisions

- **D1 Release.** Decided 1 December 2026: Release 16, with no lane, not gating qualification or the freeze; it lands by Wed 2 Dec 22:00Z or moves to Release 17 on the same branch. The owner asked for Release 16; the landing slot is the plan's recommendation, accepted with the scope.
- **D2 Base of `release/16/plan-118`.** Decided 1 December 2026: Plan 66 is not yet on `release/16/main`, and the owner said "you merge it in and then run please". `release/16/plan-118` is cut from `release/16/plan-66` with `release/16/main` merged in, so the run starts now; at each check-in the manager merges both forward and reports conflicts in `recast-scene/`. Plan 118 lands only after Plan 66 has landed. The H3 orchestrator is told on board #2090. (Plan 66 itself is still the H3 lane's to land: this plan does not merge it into `release/16/main`.)
- **D3 `brief.md` and the checklist.** Decided 1 December 2026: the owner accepted the recommendation: the checklist replaces `brief.md`, and its four per-shot steps move into the skill's Stage 6.
- **D4 Storage.** Decided 1 December 2026: the owner accepted the recommendation: a Markdown project document of kind `h3_av.recast-checklist`; a JSON document validated by the pack stays deferred.
- **D5 Default creative items.** Decided 1 December 2026: the owner accepted the recommendation: brief, rights and consent, budget, continuity, picture match, music and SFX, and delivery are included as deletable defaults.
- **D6 Feedback loop beyond recasts.** Decided 1 December 2026: the owner accepted the recommendation: the loop lives in the Recast skill, and one sentence in the timeline skill's Look and report asks for feedback after every Astrid edit unless the person has said not to.
- **D7 Landing.** Decided 1 December 2026: the owner said "the release lead will merge, you just give it to them". The host hands the reviewed `release/16/plan-118` head to the Release 16 Lead; neither the host nor the manager merges it into `release/16/main`.
- **D8 Sense check before the run.** Decided 1 December 2026: the owner asked for a sense check by Astra, with Luna helpers, before work starts ("lets get astra to sense check before we start"). It is recorded in Challenge; findings that keep the outcome go into the cards, and any that change it come back to the owner.
- **D9 Trimmed proof.** Decided 1 December 2026: asked whether the sense check's absorbed proof requirements were too heavy, the owner chose to trim them and said "trim but no sam test as part of it, well do that seperately". RC-7's cold read keeps five behaviours (find or create and resume without a duplicate; report with the editor link, revision and a specific question; record the answer once; honour "only at gates"; render when the App is declined); RC-6 runs no SAM dry run; the per-STATUS handoff forecast is dropped. The rules themselves stay in the skill.
- **D10 Record-once narrowed.** Decided 1 December 2026: after two bounded repair cycles in which a fresh first cold-read session still wrote the creator's initial brief (dialogue, length, picture constraints) in a scene-question row as well as in the feedback log, the owner chose to narrow the bar ("Narrow the bar"). The cold read now requires that the creator's answers to the agent's questions are recorded once, in the feedback log, with pointers elsewhere; the initial brief may also appear in the scene-question row. The remaining duplication is a polish item for Release 17. The manager goes to R1 then R2 without a further cold-read cycle; the transcript committed to `evidence/cold-read.md` records the failed attempts and this decision.

## Source identities

| Repository and ref | Commit |
| --- | --- |
| `banodoco/astrid-agent` `release/16/main` | `55636b0176a6e7493e6a04d569d6db083ad69e4f` |
| `banodoco/astrid-agent` `release/16/plan-66` | `07d8720a7ac6f8f72bad69c46db75a722250ac2f` |
| `banodoco/vibecomfy` `release/16/main` | `aac61ea904aee9418d8d10e1efbdd827eb9c5106` |
| `banodoco/astrid-dev` `main` (Plan SHA, the merge of #2497) | `fe064bc31c5b5617335d67c1d9828964cfd698fb` |
| `banodoco/astrid-agent` `release/16/plan-118` (plan base) | `bbb50015c67b90f462737f99e323c7864259f0f8` |

Plan 66 CC-6 was read at `bcd5083d7d9a707f16d478321b168c6c0bc092fe`. VibeComfy templates are referenced only. Integration: `release/16/plan-118` (D2) into `release/16/main` by the Release 16 Lead (D7); astrid-dev `tasks.md` progress on `main`.

## References

- [Release 16](../../releases/16.md), [H3 lane brief](../../releases/16/briefs/h3.md), [Plan 66 CC-6 detail](../66-h3-composable-core/tasks.md#cc-6-detail).
