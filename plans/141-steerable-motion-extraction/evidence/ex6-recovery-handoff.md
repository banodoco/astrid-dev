# EX-6 recovery rehearsal and pin handoff — Steerable Motion

Plan 141 · card `EX-6` ([tasks](../tasks.md)) · [offline dry-run](ex6-recovery-dryrun.md) ·
[EX-5 installed baseline](installed-baseline.md) · [README handoff](legacy-readme.md) ·
[EX-2 review](legacy-recovery-rehearsal.md) · [lane brief](../../../releases/18/briefs/steerable-motion.md)

This file is the EX-6 handoff. It stores the migration checklist, the reviewed origin and
distribution digests, the admitted workflow hook revision, the rollback pair and the legacy
restore results, and it supplies the stock fixture — and the fixtures its tests pin to — to the
downstream plans. It is `$0` CPU and read-only: the rehearsal ran in disposable `/tmp` clones
against a local simulated-default-branch bare mirror; no source repository, GPU, live ComfyUI
runtime or published ref was touched. It supersedes neither EX-5's installed baseline nor EX-2's
read-only review; it re-reads both.

## Pinned inputs

| Input | Value | Observed by |
| --- | --- | --- |
| Steerable-Motion `release/18/main` (EX-5 host snapshot source) | `eb478967fc9dc7b07663528009fccac3b03641da` | `git ls-remote`; [installed-baseline.md](installed-baseline.md#revisions-and-at-commit-digests) |
| Steerable-Motion `release/19/main` (current pack-card base) | `6e772d0a70afca70b4ac31a6c3e67760042a012d` | `git ls-remote refs/heads/release/19/main` |
| Frozen legacy ComfyUI `main` | `1b18a647f70528076156d6b9867d4684bab0e148` | `git ls-remote refs/heads/main` |
| Legacy recovery draft `#98` head | `63baf4d7e22bab92e84e4a2fc95182d52f778219` | `git ls-remote refs/pull/98/head` |
| Agent EX-5 (installed baseline) | `3e4683a2aed77e88105535ef8d39922dd29b9046` | [installed-baseline.md](installed-baseline.md#where-the-pins-come-from) |
| Agent EX-3 (hook admission) | `9838dcdfbc1c61a7571b36e14a2705230169bcfe` | EX-3 row in [tasks.md](../tasks.md) |

`release/19/main` is ahead of the `acdfd980` row in [inputs.md](../inputs.md#source-identities);
the rehearsal uses the observed head. [INFERENCE] the branch advancing does not change the
recovery result, which resolves the frozen `1b18a647`, not the successor.

## Migration checklist

The [README rehearsal](legacy-readme.md#rehearsal-and-publication-checks) run from the opening
notice on a fresh clone and on a simulated-updated clone. Each step is a check with its observed
result; the full verbatim transcript is in [Legacy restore results](#legacy-restore-results).

- [x] **Opening notice resolves.** The successor README's notice links the in-page
  `#use-the-original-comfyui-version` heading; the legacy section below it carries the frozen
  `1b18a647` clone, `switch --detach`, `rev-parse HEAD`, requirements and demo links.
- [x] **Fresh clone is the Astrid pack.** `git clone <simulated main>` → `pack.yaml`
  `schema_version: 3`, `id: steerable_motion`; `SteerableMotion.py` absent.
- [x] **Recovery from the frozen source.** `git clone --no-checkout … && switch --detach
  1b18a647… && rev-parse HEAD` prints `1b18a647f70528076156d6b9867d4684bab0e148`; the node file
  is present.
- [x] **Simulated update removes the nodes.** After repointing the install at the simulated
  default branch (`main` → `release/19/main`), `HEAD = 6e772d0a…` and `SteerableMotion.py` is
  gone — the ComfyUI nodes are removed by the Astrid version.
- [x] **Backup taken before the update.** 78 files, manifest digest
  `fbbfef2d8447697a296be6ed8ea6cb7087718ebd7029362789f5e15f2bb16f6e`.
- [x] **Undo restores the backup.** Moving the staged recovery out and the backup back gives a
  byte-identical tree (`UNDO-INTEGRITY OK`).
- [x] **All seven registrations at the baseline.** `SteerableMotion.py:1055-1073` holds the
  seven-key `NODE_CLASS_MAPPINGS` and matching `NODE_DISPLAY_NAME_MAPPINGS` (below).
- [x] **Both example workflows resolve.** `demo/Vace_Travel.json` (164 nodes) and
  `demo/steerable-motion_smooth-n-steady.json` (77 nodes) parse and reference only registered
  keys (below).
- [ ] **README step 3 (`pip install -r requirements.txt`) not run** — needs an index; node
  loading is proven statically (AST map + JSON parse), not by importing under ComfyUI.
- [ ] **Live ComfyUI load and render not run** — out of the approved scope
  (`R19-SM-EX6-OFFLINE-DRYRUN`); EX-2a's full-checkout import scan and the owner-only cutover
  remain separate.

## Reviewed origin and distribution digests

**Origin** — the reviewed source, the upstream trees at `banodoco/Steerable-Motion@eb478967`, read with
`git ls-tree`. The source is nested: the host is the repository root and the children sit under
`subpacks/`. It has no `steerable_motion/`, `nkd/` or `dials/` directory, so it cannot be a group
install's `commit`; see [source and distribution](installed-baseline.md#source-and-distribution-are-different-objects).

| Origin subpath | Git tree id |
| --- | --- |
| repository root without `subpacks/`, `tests/` and `.gitignore` | `7e0ec79a147cf062f1d7b160725962a419d21ed1` |
| `subpacks/nkd` | `f8ea78702a1ef97feb098185ab070ae8e271158b` |
| `subpacks/dials` | `3f029d0d23af394c5cf00282ccb76767dec653e7` |

**Distribution (historical EX-5 receipt)** — the flat snapshots the Agent installs, re-measured here with
`astrid.core.pack.identity.pack_digest` (`pack-tree-v1`) at the EX-5 commit
`3e4683a2aed77e88105535ef8d39922dd29b9046` and compared to the baseline published there
([installed-baseline.md](installed-baseline.md#revisions-and-at-commit-digests)):

| Pack | Source | `pack-tree-v1` digest | Git tree id | Files | Matches baseline |
| --- | --- | --- | --- | --- | --- |
| `steerable_motion` | `tests/fixtures/steerable_motion/steerable_motion` | `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90` | `7e0ec79a147cf062f1d7b160725962a419d21ed1` | 86 | yes |
| `nkd` | `tests/packs/h3_av/fixtures/stock_bundle/nkd` | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88` | 9 | yes |
| `dials` | `tests/packs/h3_av/fixtures/stock_bundle/dials` | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | `da60c24d1a26aee50894c1fcf523c252ed60d89a` | 6 | yes |

EX-5 group tree id (the group pin over all three): `e22172328990c17255025510acce0c9be94180df`.
The host digest excludes child source by construction. `nkd` and `dials` are modified source: they
differ from the origin trees in the pack-local tests they omit and in the admission changes recorded
in `fixtures/stock_bundle/source.json` (`nkd.yaml` fields, and for `dials` the removed
`comfy_nodes/` loader and its `pack.yaml` resource). Those are the only differences, so the children
admit with no unrecorded edit. Every digest above equals the baseline published at EX-5; at that
receipt the host is the origin root projection exactly, and the children are the origin
trees with the recorded edits, not the origin trees themselves.

**Current EX-13 group.** The Agent's baseline now publishes group tree
`ee5b8b02e0aef42f06aa22ef899eac2d27d00c42` (`installed-baseline.json` sha256
`f6003cfa50024bc6e6deec310da16814449c07f5857d46f0f1c60a96f8a454dd`, plan-branch head `e2a369ced`).
Only the host differs from the EX-5 group: tree `791e37a72ae1346ec3533a9fd0d94a4860c65b6a`, digest
`3c09a0485b953f9a21208bcc3d2f9e29074d1b087f64b0a74912c5819a9714a1` (EX-13 provider-schema overlay
and the EX-15 accessor); `nkd` and `dials` are unchanged. The EX-5 group `e22172…` stays the
historical receipt and must not be read as, or substituted for, the EX-13 group.

**Recorded flat distribution.** The installable revision is `f21d8bc1bb88109a1c18d2d6762c09c528b84b93`
(R1.1-agent, Agent `1383a7d4221d768f500ef510f9fac5e9fac41359`): one root commit holding only
`steerable_motion/`, `nkd/` and `dials/`, tree `ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`, so it carries the
EX-13 digests above (`3c09a048…`, `6762afcf…`, `6b68d1a6…`) and not the EX-5 host digest. The EX-5 group
`e22172…` has no distribution commit and is the historical receipt only. Retrieve it with
`python -m tests.packs.h3_av.stock_bundle DEST`; it is immutable by id and not yet hosted under a
repository name ([installed-baseline.md](installed-baseline.md#revisions-and-at-commit-digests)).

## Hook revision

The admitted workflow hook contract is the pack-side
`extensions/vibecomfy.workflows/{hooks.py,h3.yaml}` at the EX-5 host snapshot, admitted by the
Agent EX-3 revision:

| Item | Value |
| --- | --- |
| Hook module | `extensions/vibecomfy.workflows/hooks.py` — git blob `27f99347c4d5ea5f309c89c561fe5699f043ab19`, sha256 `220d406af92a2be703dad53f68822f49f94ac6c8f5516166835deba4373ef33c` |
| Hook declaration | `extensions/vibecomfy.workflows/h3.yaml` — git blob `ee41b0af63fc2c65914e5d3e330afb90051158f2`, `api: 1` |
| Admitted API | `pack.yaml` `pack_api: "2.3"`; provider point `version: 1`, `min_supported: 1` |
| Agent-side admission | EX-3 `9838dcdfbc1c61a7571b36e14a2705230169bcfe` (transport admitted per contribution) |

Both hook blobs are identical in the EX-5 host snapshot and at
`Steerable-Motion@eb478967`; `release/19/main@6e772d0a` advances `hooks.py`
(`727bbf0d0b7f0ae920d382bfc049082d7fc50c9b`) but keeps `h3.yaml`. Downstream plans bind the
admitted hook contract, not the file text, so the EX-3 revision is the pin.

## Rollback pair

Rollback restores the exact prior installed set. The pair is (stock group install, rollback),
verified to exist at the EX-5 commit and proven by EX-5's hosted run
[51024075208](https://github.com/banodoco/astrid-agent/actions/runs/51024075208):

- `tests/packs/h3_av/test_provider_snapshot_integration.py::test_rollback_restores_the_baseline_pair_and_the_old_project_runs_its_stock_fixture`
  — after a newer release replaces the host and `nkd`, `rollback_group` restores every pack to its
  baseline bytes, every digest matches the published baseline, and the reopened project runs the
  same stock fixture.
- `tests/test_installer_default_packs.py::test_stock_group_candidate_delivers_the_published_baseline_and_rolls_back`
  — the group candidate delivers the published baseline and rolls back; on the adapter path
  `delivery.rollback(previous=old)` removes the whole stock group and restores the prior pin and
  the untouched user pack.

The published baseline the pair restores is
`tests/packs/h3_av/fixtures/installed-baseline.json` (sha256
`f22bc1728097982e2a34878718b5349272a0515e7504c968958ab0c0aa3f26d5`).

## Legacy restore results

Verbatim results from the rehearsal run in this workspace (script and transcript under
`/tmp/ex6verify/`), against the simulated-default-branch bare mirror
(`main` → `release/19/main@6e772d0a`, `legacy-1b18a647` retained):

```
PR98-HEAD 63baf4d7e22bab92e84e4a2fc95182d52f778219
PR98-PARENT 1b18a647f70528076156d6b9867d4684bab0e148
PR98-DELTA:  M README.md   A docs/legacy-recovery.md
sim main = 6e772d0a70afca70b4ac31a6c3e67760042a012d
sim legacy = 1b18a647f70528076156d6b9867d4684bab0e148
FRESH-NO-LEGACY-NODE-FILE (SteerableMotion.py absent)
LEGACY-HEAD 1b18a647f70528076156d6b9867d4684bab0e148
INSTALL-HEAD 1b18a647f70528076156d6b9867d4684bab0e148
backup files: 78
UPDATED-HEAD 6e772d0a70afca70b4ac31a6c3e67760042a012d
UPDATE: SteerableMotion.py GONE -> ComfyUI nodes removed
RECOVERY-HEAD 1b18a647f70528076156d6b9867d4684bab0e148
RECOVERY: SteerableMotion.py present
UNDO-INTEGRITY OK: restored tree == backup (manifest bytes identical)
RESTORED-HEAD 1b18a647f70528076156d6b9867d4684bab0e148
```

Backup manifest digest (78 files, `find … | LC_ALL=C sort | xargs sha256sum`):
`fbbfef2d8447697a296be6ed8ea6cb7087718ebd7029362789f5e15f2bb16f6e` — equal before and after the
undo, and equal to the [offline dry-run](ex6-recovery-dryrun.md#backup-sha256-receipts) receipt.

**Seven registrations at the baseline** (`SteerableMotion.py:1055-1073`):

| Registered key | Display name |
| --- | --- |
| `BatchCreativeInterpolation` | Batch Creative Interpolation 🎞️🅢🅜 |
| `IpaConfiguration` | IP-Adapter Configuration 🎞️🅢🅜 |
| `RemoveAndInterpolateFrames` | Remove and Interpolate Frames 🎞️🅢🅜 |
| `VideoFrameExtractorAndMaskGenerator` | Video Frame Extractor & Mask Generator 🎞️🅢🅜 |
| `VideoContinuationGenerator` | Video Continuation Generator 🎞️🅢🅜 |
| `WanInputFrameNumber` | WAN Input Frame Number 🎞️🅢🅜 |
| `WanVideoBlender` | WAN Video Blender 🎞️🅢🅜 |

**Both example workflows resolve** (JSON parse of `nodes[].type`):

| Workflow | Nodes | Steerable Motion node types |
| --- | --- | --- |
| `demo/Vace_Travel.json` | 164 | `VideoContinuationGenerator`, `WanInputFrameNumber`, `WanVideoBlender` |
| `demo/steerable-motion_smooth-n-steady.json` | 77 | `BatchCreativeInterpolation`, `IpaConfiguration`, `RemoveAndInterpolateFrames` |

All six sample node types appear in the seven-entry map; `VideoFrameExtractorAndMaskGenerator`
is registered but unused by the samples, as [legacy-readme.md](legacy-readme.md#rehearsal-and-publication-checks)
states. Missing third-party prerequisites are recorded separately: the samples reference many
non-Steerable-Motion nodes (AnimateDiff `ADE_*`, Advanced ControlNet `ACN_*`, `IPAdapter*`,
`FILM VFI`, WanVideo `WanVideo*`, `VHS_VideoCombine`, `ImpactMakeImageBatch`, …). The frozen tree
vendors only `imports/ComfyUI_Frame_Interpolation` and `imports/ComfyUI_IPAdapter_plus`; the rest
are the user's to install.

## Stock fixture handoff to downstream plans

EX-6 supplies the stock fixture and the fixtures its tests pin to. Downstream plans resolve the
pins from [installed-baseline.json](installed-baseline.md#revisions-and-at-commit-digests) through
`tests/packs/h3_av/stock_bundle.py`; this file records the paths and digests so the handoff is
readable without the Agent checkout.

**The stock fixture** (the flat host snapshot a consumer installs), as recorded at EX-5:

- `tests/fixtures/steerable_motion/steerable_motion` — 86 files, `pack-tree-v1`
  `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90`, tree
  `7e0ec79a147cf062f1d7b160725962a419d21ed1`. At the current EX-13 baseline the same path is tree
  `791e37a72ae1346ec3533a9fd0d94a4860c65b6a`, digest
  `3c09a0485b953f9a21208bcc3d2f9e29074d1b087f64b0a74912c5819a9714a1`.

**The fixtures its tests pin to** (the child snapshots and the published baseline):

- `tests/packs/h3_av/fixtures/stock_bundle/nkd` — 9 files, `pack-tree-v1`
  `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32`, tree
  `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88`.
- `tests/packs/h3_av/fixtures/stock_bundle/dials` — 6 files, `pack-tree-v1`
  `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c`, tree
  `da60c24d1a26aee50894c1fcf523c252ed60d89a`.
- `tests/packs/h3_av/fixtures/stock_bundle/source.json` — the recorded child admission changes.
- `tests/packs/h3_av/fixtures/installed-baseline.json` — the one published baseline
  (`astrid.installed-stock-baseline/v1`). At EX-5: sha256
  `f22bc1728097982e2a34878718b5349272a0515e7504c968958ab0c0aa3f26d5`, group tree
  `e22172328990c17255025510acce0c9be94180df`. EX-13 (plan-branch head `e2a369ced`): sha256
  `f6003cfa50024bc6e6deec310da16814449c07f5857d46f0f1c60a96f8a454dd`, group tree
  `ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`. Now (R1.1-agent, Agent `1383a7d4`): sha256
  `d964c327fde8dde630a7961cdebe26ce6a71250f6fbae13c9f7b0c1a30655ee6`, the same digests and group tree
  plus the `distribution` block recording commit `f21d8bc1bb88109a1c18d2d6762c09c528b84b93`.
- `tests/packs/h3_av/stock_bundle.py` — `resolve(consumer)`, `distribution_manifest(source, consumer)`
  (the install manifest), `materialize(DEST)` (rebuilds the distribution) and `pinned_manifest(source,
  consumer)` (scratch-commit scenarios only).

The four Release 18 consumers resolve their rows from these files:
`plan-140/SM-10a`, `plan-140/SM-17`, `plan-142/PK-4a`, `plan-143/RT-3a` — each the host, `nkd`
and `dials` as flat packs of the recorded distribution commit `f21d8bc1bb88109a1c18d2d6762c09c528b84b93`
(tree `ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`, the EX-13 group), with `repo` and `commit` taken from
`installed-baseline.json` `distribution` and never from a scratch `StockSource`. The reviewed source
`eb478967` is its provenance, not an installable commit. Plan 144 CP-8 reads the same pins through
[installed-baseline.md](installed-baseline.md#what-plan-144-cp-8-consumes) and stages Tessera as
a fifth default; `ramp`, `context_smashing` and `tessera` stay excluded here.

## Claims left

- No live, GPU or ComfyUI runtime result is claimed. Every statement is a static or
  installed-fixture statement at the pinned revisions.
- README step 3 (`pip install`) and the live node load are not run; the frozen commit, the seven
  registration keys, both example workflows and backup integrity are verified statically and by
  the local mirror rehearsal.
- RAMP and Context Smashing pins are Plan 140's; Tessera is Plan 144's; the poms_packs flat
  release and the default bundle snapshot are PK-10's. Publication, the `legacy/comfyui` branch,
  the release tag and the Manager retirement are owner-only (EX-2a).
- The recorded flat distribution `f21d8bc1bb88109a1c18d2d6762c09c528b84b93` is an immutable commit id,
  rebuilt by `python -m tests.packs.h3_av.stock_bundle DEST` at Agent `1383a7d4`; it is not hosted under
  a repository name. Hosting it must reproduce the same id.
- The installed journey, the lane join and the plan's independent review (`R`, 0 of 1 rounds)
  remain with the orchestrator.
