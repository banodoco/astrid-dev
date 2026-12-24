# Inputs — Retake workflow

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 14 December 2026 the owner chose the four outcomes in one [Release 18 lane](../../releases/18.md#rulings), including a separately installed Retake using Steerable Motion as its first picture generator.

**Prior art:** The [donor manifest](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L53-L84) registers the parent, eight workstreams and supporting documents. [Setup tests](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/tests/test_setup_skill_pack.py#L42) expect `h3_av-retake` names. [Takes](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/docs/retake/takes/SKILL.md#L18-L55) distinguishes unchanged, voice-only and generated shots. Read the legacy [checklist kind](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/docs/retake/setup/SKILL.md#L18-L29).

At R18-0 compare the selected revisions against [#3573](https://github.com/banodoco/astrid-dev/issues/3573) and the [#3574 recast integration](https://github.com/banodoco/astrid-dev/issues/3574). Preserve integrated stills guidance, shot-plan steps and the documented take flow. Do not import an unmerged donor or take over RunPod and Runtime fixes. Use any shipped asset inventory but leave the requested have/make command with [#3031](https://github.com/banodoco/astrid-dev/issues/3031).

**Approach:** Retain the agent-guided workflow and [public generation route](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/docs/SKILL.md#L96-L102). Resolve the H3 capability at picture generation. Keep method advice in Retake, field mapping and continuation ranges in H3. Coordinate [Plan 126's method mapping](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/shared/use_tags.py) and [SDK call](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L439-L443) through Plan 141's external boundary. A missing workflow must leave a generic shot readable. A provider patch adds no value to this caller.

**Challenge:** Reviewed — See the [independent lane review](../../releases/18/evidence/scoping/steerable-motion.md) for duplication, migration risk and whether the existing public route suffices.

**Proof and limits:** Compare direct and workflow requests against the same shot and worker. Retain cancellation, validation, permissions, spend limits and receipts. Check refusal with an unavailable recipe. Preserve old IDs and opt-outs across interrupted installation. Time assumes the existing public entry and shot operations suffice. Escalate a missing shared capability before expanding scope. GPU time is separate.

**Review rounds:** Agreed by the owner on 14 Dec 2026 ([ruling](../../releases/18.md#rulings)). R at most 1 round on the installed ownership switch and saved-project recovery.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits.

**Check-ins:** Hourly, 60 min, additions none, until lane closure once launched.

**Readiness:** 2026-12-16 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:8e3b09735660bb0bcb2cd8c68ecec5f4f9f9d60828f6db3e75f154dc5e6934b1
## Owner decisions

None

## Source identities

Agent donor `cc6087efb49bfa600beeaaff7907ee87570df1bf` and Plan 126 example `0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64` are historical evidence. At R18-0 record the actual Agent release base, integrated shot and host revisions, and the Steerable-Motion source and poms_packs distribution refs. Use Agent `release/18/plan-143` into `release/18/main` and the [lane landing rules](../../releases/18/briefs/steerable-motion.md) for the two pack repositories. Preserve Plan 141's host changes and coordinate one writer for shared manifests. No branches are created by this plan.

**Pack pins.** The two pack repositories this plan reaches by pack PR, each at the revision a card branches `task/143/<card>` from: Steerable Motion `release/19/main` and poms_packs `main`, the distribution refs RT-1 and RT-3 stage from. Recorded by the Lead, 16 Dec 2026, R70/R77 ([#4341/7775469780](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7775469780)). poms_packs re-pinned by `steerable-motion-orchestrator`, 24 Dec 2026: RT-1 landed the `retake` pack on poms_packs `main` at `b12566bdd952d5e40e775714dcce0272d22c4102` (poms_packs#8), so RT-3b1 branches from that head, not the superseded 16 Dec pin `81dcf0b4`. Steerable-Motion re-pinned by `steerable-motion-orchestrator`, 24 Dec 2026 (`R19-SM-SM-PACK-PIN`): under the owner's Option A + B2 (23 Dec 2026) Steerable-Motion pack cards target `release/19/main` (no common ancestor with frozen legacy `main` `1b18a647`), so RT-3b2 branches from `release/19/main` at `b5df02d836d970b3ad6089f5110662b24db3adea`, superseding the stale 16 Dec legacy-`main` pin.

| Repository | Pin |
| --- | --- |
| Steerable-Motion | `b5df02d836d970b3ad6089f5110662b24db3adea` |
| poms_packs | `b12566bdd952d5e40e775714dcce0272d22c4102` |

## R18-0 reconciliation — 16 December 2026

[Tasks](tasks.md) · [Plan](plan.md) · [Lane brief](../../releases/18/briefs/steerable-motion.md) · [Plan 141 inventory](../141-steerable-motion-extraction/evidence/r18-0-source-inventory.md) · [Readiness](../../releases/18/evidence/scoping/steerable-motion-readiness.md#retake)

This section locks what each Plan 143 card starts from and changes no card scope or hold. Where a producing pin does not exist yet, the join is recorded as unavailable below and no card substitutes a look-alike pin. It is a records edit only: R18-0 stays unticked for acceptance.

### Actual refs

**Agent release base.** `release/18/main` is `20a90665a9f9c14fa14efca9e54fde4ef38cec4a` (16 December 2026, read by `git ls-remote`), the forward-merged Release 17 cut. `release/18/plan-143` is uncut in astrid-agent; this plan targets `release/18/plan-143` into `release/18/main` and cuts no branch itself.

**Integrated Retake donor.** The Lead froze the H3 donor at Agent `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` (Release 17 `main`, 15 December 2026, [#4341/7751929512](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7751929512)), integrated as `release/18/main` `20a90665a`. The 13 retake documents at `6f8d0f18` are byte-identical to `release/18/main` (`git diff 6f8d0f18 origin/release/18/main -- astrid/packs/h3_av/docs/retake` is empty).

**Integrated shot revision.** `astrid/sdk/shot_plan.py` is blob `2b6ef5abdc24ff005bec13cccbd389e7e80e4018` at both `6f8d0f18` and `release/18/main`: `version` 1 with the object `inputs` shape.

**Host revisions.** Steerable-Motion `release/19/main` `b5df02d836d970b3ad6089f5110662b24db3adea` (legacy frozen `main` `1b18a647` remains the RT-3b1 comparison tree only); the EX-1 draft `task/141/EX-1` `f658c3944feb8bb94dc35371cb8b6a6900ea0d31`; poms_packs `main` `b12566bdd952d5e40e775714dcce0272d22c4102`, which contains RT-1's landed `retake` pack and `tests/test_retake_resources.py`.

**Plan 126 shot schema.** Agent plan-126 `0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64`, `astrid/sdk/shot_plan.py` blob `6f312b87bcba9266fb66a54ef6c0b88fe879fc56`.

### Focused check — donor tree, staged files and old skill names

In the Agent donor checkout at the donor pin, `git ls-tree -r HEAD -- astrid/packs/h3_av/docs/retake astrid/packs/h3_av/pack.yaml astrid/sdk/shot_plan.py` (run at `6f8d0f18`) lists:

```text
100644 blob d0ffb355498952344e80481ef923d8d6b5765721	astrid/packs/h3_av/docs/retake/SKILL.md
100644 blob b54ea8a867a3abdf9cad1e8ecd1b6483e4b4cb0c	astrid/packs/h3_av/docs/retake/checklist.md
100644 blob 4ff3275c5e8572d1c7ce6c684457303d9e70e925	astrid/packs/h3_av/docs/retake/finish/SKILL.md
100644 blob bd49d65ec48fda769b6b0069eae738588033ff2e	astrid/packs/h3_av/docs/retake/materials/SKILL.md
100644 blob db74135264dd27a696d4f20ba3382bdba2344307	astrid/packs/h3_av/docs/retake/previs/SKILL.md
100644 blob f04a5456e9a996ea837309fdce2b2851c9e25820	astrid/packs/h3_av/docs/retake/previs/playbook.md
100644 blob 1d92849e6e21ef9d0e826cd5a56f6d464d93a628	astrid/packs/h3_av/docs/retake/previs/staging.md
100644 blob 8c95a21a0bdbeacd2a27b468561bff1e7ea468d8	astrid/packs/h3_av/docs/retake/setup/SKILL.md
100644 blob 21fb27ab0facc3d6f501c08f0c80423e0cd2afcb	astrid/packs/h3_av/docs/retake/shots/SKILL.md
100644 blob 67d501ed49264748c2d40778534ab0b94f1e37ed	astrid/packs/h3_av/docs/retake/shots/shot-types.md
100644 blob b1ea76006ea5b7ae80c5b242d02f9ae26ca8a0ed	astrid/packs/h3_av/docs/retake/story/SKILL.md
100644 blob 46c98e2b5b294ea84a03aa9040226e026a9b5e01	astrid/packs/h3_av/docs/retake/takes/SKILL.md
100644 blob bd4999a130197c94a3f5507621f6f8238a0335ce	astrid/packs/h3_av/docs/retake/voice/SKILL.md
100644 blob 3932c0376ed9ce5d5dbc3b22bcd21ba4f9c3cb59	astrid/packs/h3_av/pack.yaml
100644 blob 2b6ef5abdc24ff005bec13cccbd389e7e80e4018	astrid/sdk/shot_plan.py
```

The checkout's own HEAD (`main` `3bff5f535`) lists only `astrid/packs/h3_av/pack.yaml` (blob `295bcfa2`) and `astrid/sdk/shot_plan.py` (blob `284caaf9`): the retake documents live only on the pinned donor tree, so RT-1 stages from `6f8d0f18`, never from the checkout HEAD.

**Selected staged files (RT-1).** The parent `retake/SKILL.md`; the eight workstreams `retake/{setup,story,previs,shots,materials,voice,takes,finish}/SKILL.md`; the checklist `retake/checklist.md`; the method table in `retake/shots/SKILL.md` (`V LC LM R M E K`); the playbook `retake/previs/playbook.md`; the staging notes `retake/previs/staging.md`; and `retake/shots/shot-types.md` — 13 files, matching the donor listing.

**Old skill names.** `pack.yaml` registers nine skills (`docs/retake/SKILL.md` plus the eight workstreams) and `tests/test_setup_skill_pack.py` pins their IDs: `h3_av-retake`, `h3_av-retake-setup`, `h3_av-retake-story`, `h3_av-retake-previs`, `h3_av-retake-shots`, `h3_av-retake-materials`, `h3_av-retake-voice`, `h3_av-retake-takes`, `h3_av-retake-finish`. RT-1 documents each old destination and RT-3a migrates the locators.

### Retained changes

- The integrated donor's `retake/` is Plan 118's `recast-scene/` renamed and split by `11c84f2c4` (2 December 2026) into the parent and eight workstreams; the checklist template and the method codes `V LC LM R M E K` are retained.
- The document kind `h3_av.recast-checklist` is retained (Plan 118 D4); `retake/SKILL.md` and `retake/setup/SKILL.md` name it as the accepted kind and read the existing document before creating one.
- The exact lookup-before-create flow (`astrid documents list --project P --kind h3_av.recast-checklist`, reopen the exact ID, create once only if the verified list has none) is retained.

### Plan 126 shot schema

Two shot shapes exist. The donor and the RT-2/RT-4 fixtures use the first; Plan 126 lands the second.

| Surface | Integrated donor `6f8d0f18` / `release/18/main` | Plan 126 `0c00e8ff` |
| --- | --- | --- |
| `astrid/sdk/shot_plan.py` | `version` 1; `inputs` is an object `{references, voice: {media, range}, masks}`; no `steps`; takes carry `generation`, `media`, `note`, `range`, `covers` | `version` 1; `inputs` is a list, each entry exactly one of `media`, `clip`, `from` or `make`, plus a required one-line `note` and optional `use`, `for`, `at`, `range`, `step`; ordered `steps`; takes also carry `clip` (required to approve) and `step`; `convert_plan` rewrites the old object once and the old shape is refused naming `convert` |
| `use` tags | None | `astrid/core/timeline/use_vocabulary.py` builtins (`start`, `end`, `keyframe`, `character`, `look`, `motion`, `source`, `mask`, `voice`, `layout`) plus `x-` project/pack entries; `astrid/packs/h3_av/shared/use_tags.py` maps each to H3 request fields and advises on method inputs; an unknown tag is refused at `plan set` |
| Commands | `--add-take`, `--set status=approved` | `--add-take`, `--approve-take CLIP` (requires `status=approved`), `--assets` checklist |
| Retake docs | the donor `takes/SKILL.md` records a take inline and sets `status=approved` | Plan 126 rewrites eight retake docs (`checklist`, `finish`, `materials`, `previs`, `shots`, `shots/shot-types`, `takes`, `voice`) to the list shape, `--assets` and draft/output takes lanes |

RT-2 keeps Plan 126 data unchanged and exercises `--add-take` and `--approve-take` on two clips on the 126 fixture; RT-4 requires one output and one draft. The donor records a take with `--add-take … --set status=approved`; Plan 126 records a `draft` clip and promotes the chosen clip to `output`.

### Plan 141 host handoff

- EX-1 stages the independent pack at Steerable-Motion `task/141/EX-1` `f658c394`: root `pack.yaml` (`steerable_motion`, `pack_api` 2.x), `extensions/points/provider.schema.json` declaring `steerable_motion.provider` v1, `providers/`, `generation/`, `schemas/request.{v1,v2}.json`, and the 21 recipes moved to `docs/recipes/`. RT-3b2 binds the picture call to this admitted public operation.
- EX-9 has landed (`release/18/plan-141` `87547c30`) and freezes the admitted workflow resolution shape (owner, contribution, entry, root, revision) that Plan 142 PK-1/PK-5 consume.
- EX-5 (installed stock pin and rollback pair) waits on EX-4's atomic switch; RT-3a consumes its installed host pin. The donor still exposes `h3_av.provider` (`shared/contributions.py`); EX-1/EX-7 rename it to `steerable_motion.provider` without changing the graph.

### Plan 142 use metadata

- PK-1 exposes one relationship view and freezes the shared caller fixture; PK-5 returns the public entry description, host, contract version, applicability, compatible choices and remedies, and rechecks the selected owner, contribution, entry and revision at submit. RT-3a and RT-3b1 consume the PK-5 preflight contract and prove the PK-1 fixture through it, including decline, an ambiguous provider and a stale selection.
- The `use` metadata RT-3b2 declares is Plan 126's vocabulary (above), carried across Plan 141's external boundary: a shot input tagged `use: voice`/`mask`/`look`/`source` selects the recipe hole by tag, and a missing or ambiguous tag stops naming the shot and tag.

### 67 CS-17, recast and Plan 118 against the integrated Retake donor

| Producer | Revision | In the integrated donor? | Evidence |
| --- | --- | --- | --- |
| Plan 67 CS-17 "re-say a line in a close-up" | `9034c9de1b8ef559cf9257a045714600d02402af` (three docs equal `875a5d877`), merged on `release/17/plan-67` | **No.** `9034c9de` is not an ancestor of `6f8d0f18` or `release/18/main`; `git diff 9034c9de origin/release/18/main -- astrid/packs/h3_av/docs/retake` removes 29 lines from `takes/SKILL.md` and edits `SKILL.md`, `shots/shot-types.md` and `voice/SKILL.md` | Join only (below) |
| #3574 recast integration | `c2a0f365cb4a28d90e4b4436516ad7d3352c6bec` (`release/17/recast-session-fixes`) | **No.** Its phase-folder layout (`retake/{align,prepare,generate,edit,run}/`) is superseded by the donor's eight workstreams; its golden-path, stills and re-say content is absent. It also carries RunPod, Runtime and media-handle fixes outside this plan | Join only (below) |
| Plan 118 recast checklist | `6d621e407` (`recast-scene/` at Release 16 `main`) | **Yes**, renamed to `retake/` by `11c84f2c4` and split into the eight workstreams | Retained (above) |

The integrated donor's `takes/SKILL.md` distinguishes unchanged (`K`), voice-only (`V`) and generated shots and documents the take flow, but it does **not** carry CS-17's "re-say a line in a close-up" section or #3574's golden path. RT-1 carries the accepted close-up guidance into the staged pack; RT-3a, RT-3b1 and RT-3b2 preserve it and the Plan 118 identity. No unmerged donor is imported and no RunPod or Runtime fix is taken over.

### Unavailable joins — recorded individually

| Missing join | Blocks | Does not block |
| --- | --- | --- |
| Plan 67 CS-17 close-up guidance (absent from the donor; `9034c9de`/`875a5d877` only) | RT-1's accepted close-up guidance, RT-4's close-up case | RT-1 parent and workstream staging; RT-2 caller |
| #3574 recast golden path and stills (absent; `c2a0f365cb4a` only) | RT-1 stills guidance, RT-2 golden-path case | RT-1 checklist and method staging; RT-3a identity migration |
| Plan 126 landing (LAND-A/LAND-R/LAND-P open; `0c00e8ff`/`a19f08f0`/`56fd5cd0` on plan branches only) | RT-2 `--approve-take` on the 126 fixture, RT-4 output/draft, RT-3b2 `use`-tag migration | RT-1 poms_packs staging; RT-2 donor-shape caller |
| Plan 141 EX-1 merged pin (draft `f658c394` only; no pack PR) | RT-3b2 host binding and the RT-3b1/RT-3b2 pack PRs | RT-1 and RT-2 donor staging |
| Plan 141 EX-5 installed stock pin (needs EX-4) | RT-3a installed host proof | RT-3a and RT-3b1 fixture work |
| Plan 142 PK-1 fixture and PK-5 preflight contract (142 R18-0 landed at `235736f2`; PK-1 stages it in draft Agent [PR #819](https://github.com/banodoco/astrid-agent/pull/819)) | RT-3b1 preflight proof | RT-1 and RT-2 |
| `release/18/plan-143` in astrid-agent, and the poms_packs `retake` pack landed on `main` `b12566bdd952d5e40e775714dcce0272d22c4102` | RT-3a, RT-3b1 and RT-3b2 landing routes, RT-1 pack venue | This reconciliation and every fixture start |
| An approved worker for a real stock job | RT-4 live receipt | RT-2 recorded-worker caller, RT-4 fixture checks |

### Fixtures each focused test pins to

| Card | Focused proof pins to |
| --- | --- |
| R18-0 | Agent donor `git ls-tree -r 6f8d0f18 -- astrid/packs/h3_av/docs/retake astrid/packs/h3_av/pack.yaml astrid/sdk/shot_plan.py` (above); Dev `scripts/test_check_project_planning.py` and `scripts/test_document_structure.py` |
| RT-1 | New poms_packs `tests/test_retake_resources.py`; the 13 donor files above; `h3_nkd_steering/pack.yaml` as the pack-shape reference |
| RT-2 | New Agent `tests/integrations/test_retake_consumer.py`; a fixture with an existing checklist, an approved take and two inputs; Plan 126 `tests/sdk/test_shot_plan.py` and `tests/sdk/test_take_coverage.py` |
| RT-3a | Agent `tests/test_setup_skill_pack.py` (the nine `h3_av-retake*` names), `tests/test_installer_default_packs.py`, new `tests/integrations/test_retake_upgrade.py`; the approved-take-without-clip fixture in [Readiness](../../releases/18/evidence/scoping/steerable-motion-readiness.md#retake) |
| RT-3b1 | poms_packs `tests/test_retake_resources.py` on the generated snapshot, compared against the reviewed Steerable-Motion tree at `1b18a647` and the RT-3a installed inventory |
| RT-4 | New Agent `tests/integrations/test_retake_scene.py`, `tests/sdk/test_shot_plan.py`, `tests/sdk/test_take_coverage.py`; the Plan 126 fixture |
| R | The RT-1 to RT-4 artifacts and the installed recovery evidence |

Verified at R18-0: every donor test named in [Tasks](tasks.md) exists at `6f8d0f18` and at Plan 126 `0c00e8ff`; the donor `tests/packs/h3_av/test_size_contract.py` reads `docs/retake/shots/shot-types.md` and `docs/retake/voice/SKILL.md`, so RT-1 moved those prose assertions with the files (landed poms_packs#8 `b12566bdd952d5e40e775714dcce0272d22c4102`).

## References

[Setup and delivery stages](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/docs/retake/SKILL.md) · [H3 technical take logic](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/take.py)
