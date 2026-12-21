# R18-0 source inventory — locks, retained changes, writers, mask writers

15 December 2026 · [Plan 141](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Lane brief](../../../releases/18/briefs/steerable-motion.md) · [Guide-frame investigation](latent-masks.md#identify-the-writer)

This file is the R18-0 inventory only. It selects no donor and reserves no writer by itself.
The Lead owns donor selection and shared-writer release. The orchestrator (`steerable-motion-orchestrator`) owns acceptance of these pins.
Only the initial source inventory is authorized. No product writer follows from this file.

## Verdict in one paragraph

No single existing commit integrates Plans 66, 68, 70, 67, 116 and 126. Release 17 Agent `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505` integrates the 66, 68, 70 and 116 landings, including Agent #797. It does not contain the 67 plan-branch work or any 126 landing. Release 18 Agent `104514d22d08c4533f7c78c0736168b990ec87d8` predates the 66, 116 and FX-1 landings. The unmerged branch `release/18/forward-merge-r17-cut` at `91d324a5f3eb24914ec876a60c76c3030acddc2e` contains both Release 17 and Release 18 heads, but no Dev record accepts it, and it still lacks 67 and 126 content. Plan 107 has no HP code to port. EX-1 therefore waits for a Lead decision: freeze `6f8d0f18` plus a retained-change list, or accept `91d324a5` as the integrated successor plus the same list.

## Focused proof — checkout heads and status

Run in this workspace first, then in each sibling checkout. Every checkout below was clean (`git status --short` printed nothing).

| Checkout | `git rev-parse HEAD` | Status |
| --- | --- | --- |
| This workspace (`astrid-dev`, `task/141/R18-0`) | `6d114dd1d145f543aaeb5e676e3f4789a42ff024` | clean |
| `/workspace/astrid-dev` | `d58ac3ca4019020ba700b308473f9ada98b37dd2` | clean |
| `/workspace/astrid-agent` | `3bff5f5358fdf89ee5a331245042e56c48838b4e` | clean |
| `/workspace/astrid-app` | `ee1c866a92980468bdce2b1f82c88aa5ea1a1fb7` | clean |
| `/workspace/astrid-runtime` | `958814ba037c217d4b8435e45a26f330b316a4b5` | clean |
| `/workspace/VibeComfy` | `62e8b4aa84faa631ca89e031b0604a61cb1a0287` | clean |
| `/workspace/Steerable-Motion` | `1b18a647f70528076156d6b9867d4684bab0e148` | clean |
| `/workspace/astrid-marketing` | `6f79e4fb48bb46abce85da1ce64d4ecde7f4359b` | clean |

No local `poms_packs` checkout exists in this workspace. The bundle was read from the remote by `git ls-remote` and a temporary partial clone under `/tmp`.
The sibling checkouts sit on `main`-line heads (branch `work`). None sits on a donor pin. Their object stores do not contain the pinned donor commits, so donor files must be fetched by pin before any EX-1 parity run.

## Remote heads at inventory time

Heads were read with `git ls-remote` on 15 December 2026. Only release-relevant refs are listed.

| Repository | `main` | `release/17/main` | `release/18/main` | Plan heads that matter here |
| --- | --- | --- | --- | --- |
| astrid-agent | `3bff5f5358fd` | `6f8d0f18bb2a` | `104514d22d08` | 66 `74b79d53fd14`, 67 `03cf5ea11f8a`, 68 `ec8810184b17`, 70 `07ce245a1209`, 107 `942cef2a0dd3`, 116 `d4d4ab1d6940`, 126 `0c00e8ff032e`, recast `c2a0f365cb4a`, 47 `74fb98e70800` |
| astrid-app | `ee1c866a9298` | `7a259204c6b4` | `b4bd88b4d09b` | 126 `a19f08f03d81` (same on Release 17 and 18 refs) |
| astrid-runtime | `958814ba037c` | `759fa41ed83e` | `889a4159bb84` | 126 `56fd5cd09a17` (Release 17 ref) |
| VibeComfy | `62e8b4aa84fa` | `ebce92abb03a` | `e096789c45ad` | 68 `9d176376d809`, 116 `dcedfdeb3903` (same on Release 17 and 18 refs) |
| poms_packs (bundle) | `81dcf0b49921` | — (no release branch) | — | 116 `3737bdd5eb49`, 67 `d6bf19b4e14c`, NKD-on-K `601ae1a2ea19` |
| Steerable-Motion | `1b18a647f705` | — (no release branch) | — | none; single legacy branch only |
| astrid-dev | `b7eab6c41a40` (remote) | `6432a167cc0e` | `6432a167cc0e` | 141 `4fd274e08c11` (holder record only) |

Notes on the table:

- There is no `release/18/plan-141` in astrid-agent, astrid-app, astrid-runtime, poms_packs or Steerable-Motion. The brief states that all listed plan branches are uncut. That still holds.
- There is no `release/18/plan-140`, `plan-142` or `plan-143` in astrid-agent either. Cutting those branches is a Lead/orchestrator act, not part of R18-0.
- astrid-dev `release/18/plan-141` at `4fd274e` carries only the earlier holder reservation. This task branch is cut from `6d114dd1`, which does not carry that holder text.
- poms_packs remote `HEAD` points at `lane/M-GPU/packs-M3-10` (`80a469129e99`), not at `main`. Consumers must pin `main` or a plan head by SHA and must not follow `HEAD`.
- astrid-agent `release/18/forward-merge-r17-cut` is at `91d324a5f3eb`. Its parent merge `70fdaa0b8b76` merges `6f8d0f18` into the Release 18 line. No file in astrid-dev `main` names this branch. Treat it as an uncleared candidate, not as a pin.

## Pin match against the handoff

The handoff pins come from [inspection pins](../../../releases/18/evidence/scoping/steerable-motion.md#inspection-pins), [source reconciliation](../../../releases/18/evidence/scoping/steerable-motion-readiness.md#source-reconciliation) and [inputs](../inputs.md#source-identities).

| Pin in handoff | Now | Match |
| --- | --- | --- |
| Agent Release 17 `cc6087efb49b` | `release/17/main` is `6f8d0f18bb2a` | Superseded. `cc6087ef` is an ancestor, three commits back. The three commits are the 116 landing (#797, `74bc53fecde2`), the Plan 90 landing (#809) and FX-1 (#812, `6f8d0f18` itself). |
| Agent Release 18 `104514d22d08` | `release/18/main` unchanged | Match. Dated 13 December 2026. It merges Release 17 `d096460ab5f4` (#799), so it lacks the 14–15 December landings. |
| Agent donor in latent-masks `6f8d0f18bb2a` | `release/17/main` head | Match. This is the current Release 17 head and the only donor candidate that includes #797. |
| Legacy donor in inputs `cc6087efb49b` (h3_av manifest) | Ancestor of `6f8d0f18` | Superseded by `6f8d0f18` for any new freeze. Keep `cc6087ef` only as the recorded inspection pin. |
| 116 Agent `d4d4ab1d6940` | `release/17/plan-116` and `release/18/plan-116` head | Match as a branch head. Not an ancestor of `6f8d0f18`; its content landed there by squash (#797). |
| 67 Agent `03cf5ea11f8a` | `release/17/plan-67` and `release/18/plan-67` head | Match as a branch head. Not in `6f8d0f18`. |
| 126 Agent `0c00e8ff032e`, App `a19f08f03d81`, recast `c2a0f365cb4a` | Same SHAs on plan/recast refs | Match as branch heads. None is in its release `main`. |
| 107 Agent `942cef2a0dd3` | `release/17/plan-107` head | Match as a branch head. It is a December 8 merge of the 2084-frictions branch. It carries no HP commits (see Plan 107 below). |
| 47 fixtures `74fb98e70800` | `release/18/plan-47` head | Match. |
| poms_packs Release 17 `81dcf0b49921` | `main` head | Match. |
| poms_packs 116 `3737bdd5eb49`, 67 `d6bf19b4e14c` | Same SHAs on Release 17 plan refs | Match. `main` is an ancestor of both. Plan-116 is an ancestor of plan-67. |
| Steerable-Motion `1b18a647f705` | `main` head, only branch | Match. |
| App Release 17 `1fbfb40da610`, Release 18 `b4bd88b4d09b` | Release 18 match; Release 17 head is now `7a259204c6b4` | Release 17 pin superseded. Neither release head contains `ShotPlanCard`; only plan-126 `a19f08f0` does. |
| Runtime Release 17 `759fa41ed83e`, Release 18 `889a4159bb84` | Unchanged | Match. Plan-126 `56fd5cd09a17` is in neither. |
| VibeComfy donor pin at `6f8d0f18` (`astrid/packs/runpod/pins.json`) | ComfyUI `6bfaacc67c21`, VibeComfy `ebce92abb03a`, H3 motion-context `361624fb406b`, VideoHelperSuite `4ee72c065db2` | Match with Release 17 VibeComfy `main`. The AddGuide commit `9d176376d809` is an ancestor of `ebce92ab`. The 116 VibeComfy head `dcedfdeb3903` is not. |

Two pin hazards follow from this table.
First, `cc6087ef` must not be frozen as the donor without an explicit Lead note, because it lacks the 116 landing that the brief requires before EX-1 ("Reconcile the integrated H3 donor including Agent #797").
Second, `104514d2` must not be used as the donor graph source. Its `generation.py` is an older graph (mask code near lines 2154–2221 instead of 2126–2266 at `6f8d0f18`). Freeze parity from one pin only.

## Which donor changes actually landed

"Landed" below means landed on the Release 17 integrated tree (`release/17/main` at `6f8d0f18`), not merely merged on a plan branch. Squash landings do not preserve ancestry, so ancestry alone was not used. Each claim was checked against the landing commit subject, the plan task row, and the tree at `6f8d0f18`.

| Plan | Landed on `6f8d0f18`? | Evidence | Still retained elsewhere |
| --- | --- | --- | --- |
| 66 H3 one compiler | Yes | LAND-1 squash `cc6087ef` (#811) is in `6f8d0f18` ancestry. Its scope was the seven plan commits `74b79d53` back to `bbccc6517` (CC-16, CC-17, CC-18 and the AAC-tail fixes). FM-1 is blocked as obsolete because LAND-1 already landed. | Plan row `R` (combined into Plan 67 `R`) is carried to Release 18 at `release/18/plan-66` (`74b79d53`). No 66 product commit is missing from the donor tree. |
| 68 Guides and stills | Yes | Plan status is done. All six cards are ticked. Plan head `ec881018` is an ancestor of both `cc6087ef` and `6f8d0f18`. | Only claims left: CC-4.1 "Agent pin landing/merge plus live inference", and live inference/adherence on CC-11/CC-12. No code is retained on a side branch. |
| 70 Continuation, bridges, inserts | Yes | LAND-1 true merge `fe897e6b` (#796, second parent `29c423b8`) and FX-1 squash `6f8d0f18` (#812) are the donor head itself. All 35 cards are ticked. | Only claims left: live inference, and Plan 67 `R` migrations named in CC-7d.1. The single plan-branch commit `07ce245a` (FX-1) is not an ancestor by identity; its content is the donor head commit. |
| 116 Optional steering extras | Yes, in Agent | LAND squash `74bc53fecde2` (#797) sits between `cc6087ef` and `6f8d0f18`. FM-1 plan head `d4d4ab1d` adds only 78 inserted lines over the donor tree outside Plan 90 files (pin files and small test wording). `default_addons` support from CS-10 is present at the donor in `astrid/core/pack/{defaults,transaction}.py`, `astrid/installer/default_packs.py` and `astrid/packs/h3_av/pack.yaml`. | VibeComfy portions carry to Release 18: CS-12 at VibeComfy `dcedfdeb3903`, CS-16 at VibeComfy `206ed32da9c8`. Claims P1-C1, P1-C2, P1-C3 stay with their named owners (Plan 38 for P1-C1/C3, Plan 116 for P1-C2). CS-17 claims placement/hash/cleanup on an attached server to the Lead/Release 18. |
| 67 Community steering | No | No LAND row exists. No 67 landing commit is in `6f8d0f18` history. Plan head `03cf5ea1` is 134 commits ahead of the donor merge-base and is not an ancestor. | Retained: CS-T1 (hosted flake teardown fix), CS-13 (stacking proof, not run), CS-15 (waits for a Runtime `SCHEMA_VERSION` change), `R` (integrated review, not run). Cards ticked as merged on the plan branch: CS-0, CS-1, CS-J, CS-3, CS-J2, CS-4, CS-4b, CS-8, CS-10, CS-11, CS-9, CS-17. Some of their content already reached the donor through the 66/68/70/116 landings (notably CS-10 selection and CS-11/CS-4b test wording). The H3 donor owner must publish a diff-based retained list; ancestry cannot separate the overlap because the landings squashed. |
| 126 Timeline statuses | No | LAND-R, LAND-A and LAND-P are all open Release 18 rows. No 126 landing commit is in any release `main`. Agent `0c00e8ff` is 69 commits ahead of the donor merge-base. App `ShotPlanCard.tsx` exists only at `a19f08f0`, in neither App release head. Runtime `56fd5cd0` is in neither Runtime release head. | Retained in full as a three-repo landing (Agent + Runtime + App together): TS-1…TS-26 and RS1.1…RS1.14 are merged on plan branches only. Carried rows: RS1.15, R1.5, R18-TAGS, R18-TS19, R18-B3. Keep all three landings together per the brief. |
| 107 H3 passes | Nothing to land | All ten rows (HP-1…HP-9, R) are open with no merged commit. Plan head `942cef2a` has zero commits over `6f8d0f18`; it is an ordinary Release 17 branch point (merge of `release/17/2084-frictions`, December 8), already an ancestor of the donor. | See the explicit pin-or-exclude decision below. |

### Plan 107 — pin or exclude, and HP-8

Decision recorded for the Lead: **exclude Plan 107 from the donor and from EX-1. Pin nothing.**
Reason: there is no 107 change to pin. HP-1 through HP-9 have no merged commits, and the `942cef2a` branch head adds no files over the donor. Pinning `942cef2a` would pin an ordinary Release 17 branch point and would falsely imply pass execution exists.
Consequences:

- EX-1 and EX-12 keep single-pass behavior. Donor claims carried to Plan 107 (66 U3-O1 ordered-pass observation, U4-O1 retained ordered execution, U4-R17.1/R17.2/R17.3 dialogue, stem and separate-audio questions) stay refused or unimplemented exactly as at `6f8d0f18`.
- The Release 17 H3 lane retains 107. The Lead re-admits it later only by naming the new pin and the consumer that needs multi-pass execution.
- HP-8 retarget rule, if HP-8 is ever retained: the optional `mainodes_derope` pack must declare its provider contribution against `steerable_motion.provider`, not `h3_av.provider`. Its Dial Rack footprint must be re-measured from the MAINodes copy that provides `ownership.py`, as the HP-8 card already requires. EX-7 owns the provider retarget; HP-8 must not be re-pointed at the donor namespace.
- No 107 writer reservation is made in this inventory. A reservation would imply admitted work.

### Bundle (poms_packs) — what each head holds

| Head | Packs present | Use |
| --- | --- | --- |
| `main` `81dcf0b49921` (2026-12-03) | `h3_nkd_steering` only (plus unrelated packs) | Released Release 16 NKD. Older NKD metadata (pin lineage `601ae1a2`). |
| `release/17/plan-116` `3737bdd5eb49` | adds `dials/`, `h3_experiments/` | Source for EX-8 Dials pin candidate. |
| `release/17/plan-67` `d6bf19b4e14c` | plan-116 plus CS-8 recipe index; NKD pin `fb65468aaff9` is an ancestor | Latest retained bundle head. Source for EX-8 retained-pin decision. |

No bundle head is on `release/17/main` or `release/18/main` in poms_packs, because poms_packs has no release branch. Stage reviewed candidates in isolation and pin the resulting commits to poms_packs `main` by pack PR, per the brief. EX-5 re-pins the whole default group to one commit; the donor tree alone does not pin the group (the in-tree `astrid/resources/astrid_motion_release_source.json` at `6f8d0f18` names only `astrid_motion` upstream `8f392101717c`).

### Steerable-Motion legacy tree (EX-2 input)

At `1b18a647f705`, `git ls-tree -r HEAD -- __init__.py SteerableMotion.py demo LICENSE.txt NOTICE requirements.txt` in the legacy checkout returned all seven paths: `__init__.py`, `SteerableMotion.py`, `LICENSE.txt`, `NOTICE`, `requirements.txt`, and `demo/` with 15 files, eight of them JSON workflows (`SuperBeasts-POM-SmoothBatchCreative-V1.3.1.json`, `Vace_Travel.json`, `creative_interpolation_example.json`, `steerable-motion_chocky-realistiche.json`, `steerable-motion_liquidy-loop.json`, `steerable-motion_rad-attack.json`, `steerable-motion_slurshy-realistiche.json`, `steerable-motion_smooth-n-steady.json`). EX-2 must reconcile the five demo links that follow `main` in the documentation copy against this tree and record the registered demo node names. The legacy input is present. No legacy branch or tag exists yet; freezing `legacy/comfyui` and an immutable tag remain EX-2/EX-6 work under owner authority for cutover.

## Cutover order

Order from the lane brief, with this inventory's pins inserted. No step moves earlier because a later step is ready.

1. Lead freezes the donor (candidate `6f8d0f18`, or successor `91d324a5` after acceptance) and publishes the retained-change list for 67, 116-VibeComfy, 126 and the P1-C claims. R18-0 does not freeze it.
2. EX-1 stages the independent pack from the frozen donor in Steerable-Motion. EX-2 drafts legacy recovery in parallel. EX-9 isolates workflow discovery in Agent in parallel. Neither needs the other two, but both need this inventory's writer reservations.
3. EX-9 lands before EX-3 consumes admitted workflow identity. EX-1 lands its staged baseline before EX-3 hooks, EX-7 migration, EX-8 subpacks and EX-12 cleanup consume it.
4. EX-3 routes execution through the admitted pack. EX-10 then takes the SDK and preflight handoff from EX-3. EX-11 proves the second generator. EX-10 and EX-11 close the workflow path before EX-4.
5. EX-7 (host identity and provider targets) and EX-8 (`subpacks/nkd`, `subpacks/dials`) proceed after EX-1. EX-12 simplifies the stock recipe after the EX-1 freeze and hands the cleaned compiler to Plan 140 before shared edits land.
6. EX-4 joins EX-7, EX-8, EX-11 and EX-12, replays parity on the joined candidate, and only then switches the default atomically in Agent. Plan 141 lands before Plan 142 PK-8 replays on the merged-forward tree; PK-4 follows.
7. EX-5 pins the flat stock group (host, NKD, Dials in the stock scope of 141) to one commit and proves installed behavior and rollback. EX-6 rehearses legacy recovery from the successor README and hands pins to downstream plans.
8. Pack publication to poms_packs `main` happens by reviewed pack PR per pack. The Steerable-Motion default-branch cutover (legacy freeze, README switch, Manager retirement request) is owner-only and follows EX-6. It must not happen during preparation.

## Writer reservations — one writer per shared path

Reservations below assign a single owning task per path. "Sole writer" means no other task edits that path in the same window. A handoff transfers the reservation only when the receiving task records the producing commit. The Lead releases reservations that cross lanes.

| Shared path | Sole writer | Handoff or join rule |
| --- | --- | --- |
| Agent donor tree `astrid/packs/h3_av/**` (at donor pin) | H3 lane / donor owner until freeze | Read-only for 141 after freeze. EX-1 copies; it never edits the donor. EX-4 removes the donor from Agent packaging. |
| Agent generation registry `astrid/core/generation/{entries,workflows,defaults}.py`, cache invalidation in `comfyui_engine.py` | EX-9 | Freezes the result shape shared with 142 PK-1/PK-5. EX-3 consumes it and must not edit these files. Coordinate with Release 17 workflow routing. |
| Agent VibeComfy execution `astrid/packs/vibecomfy/local_job.py`, `actions/run/run.py`, workflow point and root `vibecomfy.workflows` hooks (pack side) | EX-3 | EX-10 edits `actions/run/run.py` only after EX-3 hands off. One writer at a time in that file. |
| Agent preflight `astrid/packs/vibecomfy/invocation_preflight.py`; Agent SDK `astrid/sdk/{generation,remote}.py`; engine facts consumption | EX-10 | EX-3 hands the Agent SDK files to EX-10. EX-10 precedes SM-7 on shot files; it does not edit `astrid/sdk/shot_plan.py`. |
| Agent shot plan and shot data `astrid/sdk/shot_plan.py`, timeline status readers | Plan 126 donor owner (LAND-A) | Until LAND-A lands, 141 tasks treat this path as read-only. EX-7 carries the legacy approved take without a clip through unchanged for RT-3. Reserve shot edits with timeline-fit. |
| Agent pack transactions `astrid/core/pack/transaction.py` and installer transaction writes | EX-7 first, reserved jointly with Plan 47 and 142 PK-8 | Land 141 stock migration first, then merge forward into 142 and replay PK-8 before PK-4. PK-8 and PK-10 get separate transaction edit windows. Reconcile Plan 47 IP1/IP3A before reuse. |
| Agent default group and release manifest (`pyproject.toml` retired resources, installer fixtures, default bundle pins) | EX-4 | EX-5 re-pins the group as a unit. RT-3 and SM-10 apply serially on the combined tree and regenerate snapshots. One writer at a time for the host manifest and default bundle. |
| Agent guide/lint/registry fixtures that name retired `h3_av` resources | EX-4 | EX-7 migrates saved references and skill locators; EX-4 removes retired resources from packaging, guides, lint baselines and fixtures. |
| Steerable-Motion root layout: `pack.yaml`, `extensions/`, `schemas/`, `generation/` (stage), `providers/`, `tests/`, `workflows/` resources | EX-1 (stage), then EX-12 (cleanup) | EX-12 takes the frozen EX-1 baseline. EX-12 leaves hooks to EX-3 and subpacks to EX-8. Serial, never concurrent, in `generation/`. |
| Steerable-Motion recipe cleanup `h3/`, `workflows/`, root resources, pack docs and tests | EX-12 | Hands the cleaned compiler to Plan 140 before shared 140 edits land. SM-2/SM-5 fixture work stays isolated until this join. |
| Steerable-Motion `subpacks/nkd/**`, `subpacks/dials/**` | EX-8 | Gets the retained source pins from poms_packs plan-67/plan-116 heads (Lead decision). PK-10 owns the general source reader; EX-8 stages host and children separately. |
| Steerable-Motion successor README opening, install steps, demo links and transition notices (documentation copy) | EX-2 | EX-12 owns pack-internal docs/tests cleanup. Split by file: EX-2 owns the README opening and legacy links; EX-12 owns `h3/` and `generation/` docs. |
| H3 recipes by tag `astrid/packs/h3_av/docs/recipes/**` and `astrid/core/generation/templates.py` fill-by-tag | Plan 126 R18-TAGS owner | EX-1 moves the recipe paths to the external pack. The R18-TAGS owner rebases the carried row onto the external paths once, with the EX-1 recipe move recorded here. Plan 126 keeps the broader Minkhole proof. SM-7 replays tag fill and missing-tag refusal on the changed recipe. |
| Provider point definition `h3_av.provider` → `steerable_motion.provider` and host manifest identity | EX-1 declares the new point; EX-7 migrates targets; EX-4 owns the stock manifest | Publish the point schema, version limits, effects and test kit with the host (EX-1). Never translate unrelated effects to a blend (EX-7). Preserve NKD and Experiments declines. |
| Generated bundle snapshots in poms_packs | EX-4 (stock), then RT-3 / SM-10 serially | Only generated copies of the host and children go into poms_packs. Retake remains independently authored there. Regenerate from one combined tree. |

## Late ports — assigned to the donor owner

Each item below is a change that exists outside the donor candidate tree. The donor owner (H3 lane, under the Lead) ports or explicitly declines each item before EX-1 freezes parity. 141 authors do not port donor code themselves.

| Late port | From | To | Owner |
| --- | --- | --- | --- |
| CS-T1 hosted-flake teardown fix (`tests/integrations/test_runpod_slot_path_cpu.py`) | Agent plan-67 `03cf5ea1` | Donor tree | Donor owner (Plan 67 manager) |
| CS-13 stacking matrix cells (Dials cells wait on CS-14/CS-17 outcome) | Plan 67 | Donor proof set | Donor owner; proof only, no code port assumed |
| CS-15 pre-apply migration proof | Plan 67 (event-triggered) | Donor proof set | Donor owner when Runtime `SCHEMA_VERSION` changes |
| P1-C1 provider definitions | Plan 38 manager claim on CS-0/CS-9 | Donor tree | Plan 38 manager via donor owner |
| P1-C2 RunPod group identity | Plan 116 manager claim | Donor tree | Plan 116 manager via donor owner |
| P1-C3 provider custody envelope (worker custody of exact group-installed provider) | Plan 38 manager claim | Donor tree | Plan 38 manager via donor owner |
| CS-16/CS-17 follow-ups on attached-server placement, hash-verified upload and cleanup | Agent plan-116 `d4d4ab1d` claims | Donor tree | Donor owner with Lead/Release 18 |
| VibeComfy CS-12 head `dcedfdeb3903` and CS-16 head `206ed32da9c8` deltas over donor pin `ebce92ab` | VibeComfy plan-116 refs | Donor VibeComfy pin or recorded exclusion | Donor owner (116 manager for VibeComfy portion) |
| Plan 126 Agent landing (LAND-A) at `0c00e8ff`, incl. the approved-take-without-clip converter gap | Agent plan-126 | Donor tree, together with Runtime/App | Plan 126 donor owner; keep all three landings together |
| Plan 126 Runtime (`56fd5cd0`) and App (`a19f08f0`, incl. `ShotPlanCard`) landings | Runtime/App plan-126 | Release lines | Plan 126 donor owner |
| R1.5 runtime lock re-pin to a supported pair; RS1.15 shared-schema spelling | Plan 126 carried rows | Donor pins | Plan 126 donor owner with Plan 38 EA-2f and Runtime schema writer |
| NKD/Dials/Experiments bundle pins (`fb65468a`, `3737bdd5`, `d6bf19b4`) | poms_packs plan-116/plan-67 | Bundle pin decision for EX-8 | Donor owner publishes retained-pin list; EX-8 stages from it |
| 107 HP-8 provider (only if the Lead retains HP-8 later) | Plan 107 (no code today) | `steerable_motion.provider` retarget | EX-7 retargets; donor owner supplies the pack |

## Mask writer per EX-1 control (donor `6f8d0f18`)

Donor graph source: `astrid/packs/h3_av/shared/generation.py` and `astrid/packs/h3_av/shared/compile.py` at `6f8d0f18bb2a37036cb58f3a9be9e2de2e6cf505`. Engine pins at that commit: ComfyUI `6bfaacc67c21`, VibeComfy `ebce92abb03a`, H3 motion-context `361624fb406b`, VideoHelperSuite `4ee72c065db2` (`astrid/packs/runpod/pins.json`, same in `astrid/packs/vibecomfy/pins.json`).
Provider admission predicate at the donor is still `h3_av.provider` (`shared/contributions.py` lines 516, 544, 550, 566). EX-1 changes it to `steerable_motion.provider`. That rename must not change any graph below.

| EX-1 control | Mask writer at the donor, if any | Path to the sampler |
| --- | --- | --- |
| Source-free (no guide, no edit, no claim) | **None.** No mask node is emitted. | `MiniMaxH3ReferenceToVideo` (or the `FirstFrame` branch `MiniMaxH3ImageToVideo`) encodes an empty AV latent. `sampling_latent` is that `LATENT`, unchanged. Sampled length comes from `smallest_h3_run_at_least`. |
| Mixed references (image/video/audio references, no edit, no claim) | **None.** References are conditioning inputs, not masks. | Same encoders with `ref_images.*`, `ref_videos.*`, `ref_audios.*`. No `source_mask`, no `MiniMaxH3SetAVNoiseMask`. |
| Timed guide alone (incl. guided-end, soft-keyframe) | **None.** A guide writes conditioning only. | `chain_guides` emits one `MiniMaxH3AddGuide` per guide (`positive`, `latent`, `frame_idx`, image+VAE or audio+audio_VAE). Guide order is preserved in the chain. Polarity is positive conditioning; there is no mask tensor to invert. |
| Exact still, chunk hold | **Native masked-edit writer, fed by a host-compiled still canvas.** No guide node for chunk holds. | `_bind_still_inputs` (`compile.py`) builds the full sampled canvas and a frame-level mask from `still_frame_mask` (whole `still_chunk` set to 0), encodes it as `still-video-mask.mkv` (`video_mask_0`), and installs it as a video grant. Compilation then routes through `H3V2VGranularFractionalDenoise`. Fixed audio spans add an `audio_time_mask` (see audio row). |
| Exact still, frame hold | **Native masked-edit writer plus guide conditioning.** The frame itself stays generative in the mask. | `still_frame_mask` leaves frame-hold frames at 1.0. `bind_still_guides` adds the still as an image guide through the same `MiniMaxH3AddGuide` chain. Exact delivered pixels come from composition by occurrence, not from the mask. The separate first-frame fast path is an encoder branch choice (`branch["encoder"] == "FirstFrame"` → `MiniMaxH3ImageToVideo`), not a mask writer. |
| Native masked edit (authored mask, no provider claim) | **`H3V2VGranularFractionalDenoise`** (node id `masked_edit`, motion-context pin `361624fb`). | Authored mask enters as `LoadImageMask` (image) or VHS video → `ImageToMask` (video, with a preserve tail batch). `source_mask` is that mask. Settings: `mode="spatial"`, `mask_temporal_reduce="max"`, `invert_mask=False`, `outside_strength=0`, `audio_strength=0`, `global_strength=0.9995`. So 1 means generate and 0 means preserve. |
| Native masked edit combined with provider restrictions | **`H3V2VGranularFractionalDenoise`, with provider claims multiplied into `source_mask` first.** The added writer is compiler-owned, not a provider writer. | `_socket_mask_values` multiplies overlapping claim strengths per frame. `_socket_mask` builds frame-sized `SolidMask` planes (`MaskToImage` → `RepeatImageBatch` → `ImageBatch` → `ImageToMask`, red channel). `MaskComposite` (`socket_mask_video_restrict`, multiply at 0,0) feeds `source_mask`. The native node keeps its inner temporal `max` reduce and spatial handling. |
| Provider video claim without native edit (incl. overlapping claims) | **`MiniMaxH3SetAVNoiseMask`** (node id `socket_mask_apply`, the paired AV writer). This node performs its own trilinear resize inside ComfyUI at pin `361624fb`. | `_socket_mask` emits one uniform plane per frame at canvas size for video (1×1 for audio). The writer takes `latent` plus `video_mask`/`audio_mask` and returns `latent` for `SamplerCustomAdvanced`. No MVEx node (`MVEx_MaskToLatentSpace` / `MaskToLatentSpace`) exists anywhere in the donor pack or its tests. No frame-level grouping by `still_chunk` happens before this writer at the donor; values stay per-frame. |
| Provider audio claim alone, or audio mask on a native edit | **`MiniMaxH3SetAVNoiseMask`** (node id `audio_time_mask_apply`) on the already-masked latent. | Scalar mask: red channel cropped to 1×1 (`CropMask`), optionally multiplied by audio claims (`socket_mask_audio_restrict`). It preserves the audio stream shape; the video latent connection is unchanged in the audio-only call. |
| Prefix continuation / bridge / insert (with or without guides inside the span) | **None added by the arrangement.** Provider mask claims with captured continuation context are refused by name. | `_BridgeContext` / prefix contexts remap guides into the sampled span (`guide_crop`, `chain_guides`). Refusal pair `provider mask_claims` + `captured continuation context` blocks the graph before artifacts. A masked edit placed outside that captured context still uses the native writer row above. |

Negative findings that EX-1 parity must preserve:

- No `MVEx_MaskToLatentSpace` node, class or pin exists at `6f8d0f18` in `astrid/packs/h3_av` or `tests/packs/h3_av`. The proposed MVEx correction in [latent-masks](latent-masks.md#baseline-and-proposed-fix) is not in the donor and must not enter EX-1.
- No shipped pack declares `mask_claims` at the inspected bundle head `d6bf19b4` under `h3_nkd_steering/`, `dials/` or `h3_experiments/` (recursive search, zero hits). The provider schema carries the field (`extensions/points/provider.schema.json` line 769 at the donor); only synthetic fixture providers use it in tests. A provider-only video control in EX-1 is therefore a synthetic-claims control, not a shipped-provider control.
- Both source-free encoders start from an empty AV latent. Freezing that latent cannot preserve a guide image. Any EX-1 fixture that claims preserved guide pixels on the provider-only path is wrong by construction.

## Fixtures and tests each control pins to (donor `6f8d0f18`)

EX-1 freezes parity in a new `tests/test_h3_pack_parity.py` in Steerable-Motion. Its goldens must come from these donor tests and fixtures, copied without behavior change. Paths are in astrid-agent at the donor pin unless stated otherwise.

| Control | Donor test | Fixture or pin it asserts |
| --- | --- | --- |
| Timed guide alone | `tests/packs/h3_av/test_skill_examples_admitted.py::test_timed_guide_recipes_fill_dry_run_and_compile` (`guided-end` at frame 23, `soft-keyframe` at frames 5 and 17) | 64×64 `first.png`/`second.png` created in-test. Asserts `MiniMaxH3AddGuide` `frame_idx` list, `LoadImage` loaders, shared `latent` in the soft-keyframe chain, and guide capability status `compiles`. |
| Exact still, chunk hold | `test_skill_examples_admitted.py::test_exact_chunk_still_recipes_compile` (`exact-first-last`, `exact-mid-shot-still`) | 1024×576 in-test images. Asserts no `MiniMaxH3AddGuide` node, delivered holds `[[0,1],[69,72]]` and `[[35,39]]`, and `timeline_image_frame` status `compiles`. |
| Exact still, frame hold / composition | `tests/packs/h3_av/test_compile_generalized.py`, `tests/packs/h3_av/test_native_v2_contract.py` | `fixtures/pre_sr1_sealed.json`, `fixtures/spec_min.json`. EX-1 must also pin the frame-hold guide route (`bind_still_guides`) from `generation.py`; no donor test name above covers frame holds by itself. |
| Native masked edit | `tests/packs/h3_av/test_native_masked_edit.py` (helper `_prepare` reused by socket tests) | `fixtures/edit_inputs/baseline_digests.json`, `baseline_compilation_pill.json`, `baseline_compilation_two_refs.json`, `baseline_compilation_watermark.json`, `fixtures/edit_binding.json`. |
| Native edit + provider restriction | `tests/packs/h3_av/test_socket_assembly.py::test_mask_claims_restrict_native_permission_before_its_writer` | Synthetic provider `_mask_provider()` (video claims at `[2,10]` strength 0.25 and `[6,14]` strength 0.5; audio `[4,7]` strength 0.75). Asserts `MaskComposite` multiply, `source_mask` wiring, `mask_temporal_reduce == "max"`, and no `MiniMaxH3SetAVNoiseMask` when no audio mask binding exists. |
| Provider claim without native edit | `test_socket_assembly.py::test_mask_claims_use_h3_paired_writer_and_multiply_overlaps` (parametrized `Omni`, `FirstFrame`) | Same synthetic provider. Asserts writer inputs `video_mask` 64×64 planes and `audio_mask` 1×1 planes, exact per-frame value lists (`[1]*2 + [0.25]*4 + [0.125]*4 + [0.5]*4 + [1]*25` for video), sampler latent source, and the `socket_assembly.mask_claims` receipt. |
| Provider claim + continuation (refusal) | `test_socket_assembly.py::test_continuation_mask_claim_has_named_refusal_before_artifacts` and `test_captured_continuation_mask_claim_has_named_refusal_before_artifacts` | Fixture helper `_continuation_fixture` (120-frame in-test source). Asserts the named refusal before graph artifacts. |
| Prefix / bridge / insert | `tests/packs/h3_av/test_native_v2_contract.py`, `tests/packs/h3_av/test_continuation_timing.py`, `tests/packs/h3_av/test_continuation_captured_parity.py` | `fixtures/prefix_context_comparison.json`, `fixtures/h3_bridge_extension_361624f.py.txt`, `fixtures/h3_bridge_timing_361624f.py.txt`, `fixtures/h3_bridge_utilities_361624f.py.txt`, `fixtures/source_fit_start_contract.py`. Engine pin in the fixture names: motion-context `361624fb`. |
| Source-free, mixed references, provider snapshot | `tests/packs/h3_av/test_provider_snapshot_integration.py`, `tests/packs/h3_av/test_compile_generalized.py` | Donor snapshot and capability fixtures under `tests/packs/h3_av/fixtures/`. Pack test routing at the donor is declared in `tests/packs/h3_av/focused-proof.json`. |
| Synthetic latent-mask arithmetic (proposed, not donor) | No donor test. The calculated 22-frame case in [latent-masks](latent-masks.md#synthetic-provider-fixture) (expected grouped vector `[1, 1, 1, 1, 1, 0, 1]`, frame-17 value `3/14` under trilinear resize) is a hand calculation for a future CPU test. | Do not freeze it as donor parity. It belongs only to the separate conditional correction after parity. |

EX-1 parity also compares dry-run and result identity and exact frame and audio boundaries, and runs the normal external pack validator with a complete import scan and no donor exception. The donor test `tests/packs/h3_av/test_no_astrid_imports.py` and the neutral core/SDK guard must stay green after the move.

## Missing inputs flagged against their consumers

"Missing" means missing from the donor candidate tree (`6f8d0f18`) or from every release head, at inventory time. Each row names the first 141 consumer it blocks. Independent tasks that do not need the row stay unblocked.

| Missing input | Blocks | Does not block |
| --- | --- | --- |
| Lead-frozen donor pin (choice between `6f8d0f18` tree and successor `91d324a5`) | EX-1 freeze, EX-3, EX-7, EX-8, EX-12, EX-4 | EX-2 (legacy tree present), EX-9 synthetic-contributor work |
| Diff-based retained list for Plan 67 plan-branch cards (CS-T1, CS-13, CS-15, R, P1-C1…C3 claims) | EX-1 parity completeness, EX-3 custody claims, SM-8 worker proof | EX-9 metadata isolation on a synthetic contributor |
| Plan 126 landed contract in Agent, Runtime and App (LAND-A/R/P), incl. `ShotPlanCard` and the approved-take converter behavior | EX-7 legacy-take carry, RT-3 upgrade test, SM-7/SM-9 tag fill and plan view | EX-1 stock graph parity (126 is not part of the stock graph) |
| R18-TAGS recipe-path rebase target (external recipe paths do not exist until EX-1 creates them) | R18-TAGS row, SM-7 replay | EX-2, EX-9 |
| VibeComfy 116 delta over donor pin `ebce92ab` (`dcedfdeb`, `206ed32d`) | EX-1 SDK bounds if the delta changes declared operations; EX-3 transport assumptions | EX-2, EX-9 |
| Bundle retained pins for Dials and Experiments (poms_packs plan heads only; absent from `main`) | EX-8 source staging, EX-5 stock group if Dials enters the stock scope | EX-1 root pack staging |
| Steerable-Motion pack branch, root `pack.yaml` and `focused-proof.yml` workflow (repo has legacy `main` only) | EX-1 pack PR venue, SM-2 supervised pack change | EX-2 docs draft in a scratch copy, EX-9 in Agent |
| Local donor objects in the sibling checkouts (pins absent; checkouts sit on `main` heads) | Any local parity run until the pin is fetched | Remote `ls-remote` inventory (done here) |
| Installed Release 17 candidate record (served manifest, group digests, rollback pair) | EX-5 upgrade fixture, EX-6 rehearsal baseline | EX-1 source staging from a frozen tree |
| Release 18 plan branches for 141 in Agent and packs (uncut) | EX-4 landing route, pack PRs | R18-0 inventory, EX-9 on its task branch |

## Board link at launch (guide-frame investigation)

The R18-0 card requires this link at launch: [guide-frame investigation](latent-masks.md#identify-the-writer) on the Steerable Motion lane board.
The exact target on Dev `main` is `https://github.com/banodoco/astrid-dev/blob/main/plans/141-steerable-motion-extraction/evidence/latent-masks.md#identify-the-writer`.
This inventory records the link target and the required board posts. It does not post them, because task authors do not post on GitHub in this dispatch.

Action for `steerable-motion-orchestrator` at launch, on the lane board [lane #4869](https://github.com/banodoco/astrid-dev/issues/4869) and the Plan 141 board [141 #4870](https://github.com/banodoco/astrid-dev/issues/4870):

1. Post the guide-frame investigation link above, to `steerable-motion-orchestrator`.
2. Post this inventory's donor-candidate verdict: `6f8d0f18` integrates 66, 68, 70 and 116 (including #797); 67 and 126 are retained outside it; 107 is excluded with nothing to pin; `91d324a5` is an uncleared successor candidate.
3. Record the Lead's donor freeze and the retained-change list against this file before dispatching EX-1.

## Claims left

- Donor freeze itself: Lead decision, not made here. Recommendation recorded above is a candidate, not a selection.
- Diff-based retained list for Plan 67: donor owner must publish it; squash landings prevent an ancestry-only split.
- Installed-candidate digests and the served Release 17 manifest: not read in this inventory; EX-5 and the Lead own that record.
- No live, GPU, installed-pack or ComfyUI result is claimed. Every mask statement above is a graph-compilation statement at the donor pin.
- Board posting: orchestrator action at launch, listed above with exact targets.


