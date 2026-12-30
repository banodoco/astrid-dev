# Installed stock baseline — EX-5 pins for Plan 144 CP-8

22 December 2026 · [Plan 141](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Lane brief](../../../releases/18/briefs/steerable-motion.md) · [Plan 144 tasks](../../144-composable-processing/tasks.md)

This file is the EX-5 handoff to Plan 144 CP-8. It records the one verified, installed, same-revision
stock baseline that EX-5 published — the `steerable_motion` host with its `nkd` and `dials` defaults —
so Plan 144 CP-8 resolves its `Plan 141 EX-5` dependency to these pins and stages Tessera as a fifth
default without a new write to any R18 path. It is non-gating: it pins only the stock host, `nkd` and
`dials`, waits on neither Tessera nor Plan 144, and never delays EX-5, EX-6 or the R18 landing.

The pins below are read back, not derived. Every digest was measured from the committed EX-5 bundle and
compared to the published baseline by the read-back test named under [Focused proof](#focused-proof).

**Read this first (R1.1-dev, 30 December 2026).** The pins identify the admitted *flat distribution*,
not the reviewed source commit `eb478967`; the source has no flat pack directories and cannot be
installed by the group installer. [Source and distribution](#source-and-distribution-are-different-objects)
separates the two. The EX-5 receipt is kept as recorded; the current EX-13 group is
`ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`, distinct from the EX-5 group
`e22172328990c17255025510acce0c9be94180df`. The installable flat distribution is the recorded commit
`f21d8bc1bb88109a1c18d2d6762c09c528b84b93`, whose tree is the EX-13 group (R1.1-agent, Agent
`1383a7d4`); it is reproducible by id but not yet hosted under a repository name.

## Where the pins come from

EX-5 merged in `banodoco/astrid-agent` at `3e4683a2aed77e88105535ef8d39922dd29b9046`
(hosted proof run [51024075208](https://github.com/banodoco/astrid-agent/actions/runs/51024075208)).
Its published baseline and the code that stages and checks it are:

- `tests/packs/h3_av/fixtures/installed-baseline.json` — schema `astrid.installed-stock-baseline/v1`,
  digest rule `pack-tree-v1`. The single published baseline; four consumers resolve their pins from it.
- `tests/packs/h3_av/stock_bundle.py` — stages the three flat packs and re-measures the group.
- `tests/packs/h3_av/test_provider_snapshot_integration.py` — installs the bundle through the real
  release-manifest and group transactions, then checks the install against the published baseline.
- `tests/fixtures/steerable_motion/steerable_motion` — the EX-4 flat host snapshot (the host source).
- `tests/packs/h3_av/fixtures/stock_bundle/{nkd,dials}` — the two child snapshots.

## Source and distribution are different objects

The stock group has two identities, and a pin names exactly one of them.

| | Reviewed source | Admitted flat distribution |
| --- | --- | --- |
| What it is | `banodoco/Steerable-Motion` `release/18/main` at `eb478967fc9dc7b07663528009fccac3b03641da` | Three flat pack directories — `steerable_motion/`, `nkd/`, `dials/` — each a pack root, none embedding another |
| Layout | Host at the repository root; `nkd` and `dials` nested under `subpacks/` (with `ramp` and `context_smashing`); a root `tests/` | `steerable_motion/`, `nkd/`, `dials/` side by side at the distribution root |
| Identity | A git commit | A group git tree id over the three directories, with a `pack-tree-v1` digest per pack |
| Installable by the group installer | No. The installer lists `<commit>:<pack id>`, and `git ls-tree -rz --full-tree eb478967:steerable_motion`, `eb478967:nkd` and `eb478967:dials` each exit 128 (`PackInstallError` at `ls-tree`, the failure the review reported); only `eb478967:subpacks/nkd` resolves | Yes, from a repository and commit whose root holds the three directories |

`eb478967` is the **provenance** of the distribution, not an install pin. Naming it as `commit` in a
manifest cannot install the group; this file's earlier statement that the group installs from that
commit is withdrawn. The test fixture hid the gap: `StockSource` builds a temporary repository, copies
the three flat directories into it beside a `user_owned` pack and commits them, so the install used that
scratch commit and never `eb478967`.

How the distribution derives from the source, verified at `eb478967` (R1.1-dev, 30 December 2026):

- **Host.** The upstream root tree minus `subpacks/`, `tests/` and `.gitignore` is git tree
  `7e0ec79a147cf062f1d7b160725962a419d21ed1`, byte-for-byte the EX-5 host snapshot
  `tests/fixtures/steerable_motion/steerable_motion`. No file of the EX-5 host was edited.
- **`nkd`.** `subpacks/nkd` (tree `f8ea78702a1ef97feb098185ab070ae8e271158b`) differs from the flat
  `nkd` (tree `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88`) in exactly two ways: the pack-local tests
  `conftest.py` and `test_media_curve.py` are absent, and `extensions/steerable_motion.provider/nkd.yaml`
  drops the undeclared top-level `id: nkd.event_curve` and adds the required `version: 0.1.0`,
  `summary`, `example` and `effects: none`.
- **`dials`.** `subpacks/dials` (tree `3f029d0d23af394c5cf00282ccb76767dec653e7`) differs from the flat
  `dials` (tree `da60c24d1a26aee50894c1fcf523c252ed60d89a`) in exactly three ways: the pack-local tests
  `conftest.py`, `test_dial_loader.py` and `test_source_package.py` are absent; the `comfy_nodes/`
  directory (its single file `__init__.py`, blob `c156d06cc53c0df3d3cc93c1483dc21baa007eab`) is removed;
  and `pack.yaml` drops the `comfy_nodes/__init__.py` implementation resource. That loader imports
  `torch`, which pack admission refuses, so it stays sourced from the pinned `poms_packs` blob in the
  table below.

Those are the whole set of differences — `diff -rq` between each upstream child and the flat child
reports nothing else — so the children admit with the recorded edits only, none unrecorded. They are
also listed in the Agent's `fixtures/stock_bundle/source.json`. The children are **modified source**:
their tree ids differ from the upstream ones by design, and a manifest may not substitute one for the
other.

## Revisions and at-commit digests

Two groups are recorded. They share `nkd` and `dials` and differ in the host only. Neither is the
`eb478967` tree, and neither is a commit: a group tree id names three directories, and a distribution
commit is a commit whose root contains them.

**Historical EX-5 receipt (preserved, not superseded).** The baseline `banodoco/astrid-agent` published
at EX-5 `3e4683a2aed77e88105535ef8d39922dd29b9046`, `installed-baseline.json` sha256
`f22bc1728097982e2a34878718b5349272a0515e7504c968958ab0c0aa3f26d5`. The host is the upstream
`eb478967` root projection exactly. Hosted proof run
[51024075208](https://github.com/banodoco/astrid-agent/actions/runs/51024075208) read it back.

| Pack | Source subpath at `eb478967` | Git tree id | `pack-tree-v1` digest | Files |
| --- | --- | --- | --- | --- |
| `steerable_motion` (host) | repository root, without `subpacks/`, `tests/` and `.gitignore` | `7e0ec79a147cf062f1d7b160725962a419d21ed1` | `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90` | 86 |
| `nkd` | `subpacks/nkd`, with the recorded admission edits | `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88` | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | 9 |
| `dials` | `subpacks/dials`, with the recorded admission edits | `da60c24d1a26aee50894c1fcf523c252ed60d89a` | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | 6 |

EX-5 group tree id: `e22172328990c17255025510acce0c9be94180df`.

**Current EX-13 group.** EX-13 projected the canonical provider schema into the host, so the host is no
longer the `eb478967` projection and the group tree changed. The Agent's `installed-baseline.json` now
carries it (sha256 `f6003cfa50024bc6e6deec310da16814449c07f5857d46f0f1c60a96f8a454dd`; first
published at `320d31ec4`, base and overlays recorded separately at `1b030557e`, read at plan-branch
head `e2a369ced`). At `1383a7d4` (R1.1-agent) the same packs, trees and digests are unchanged and the file
(sha256 `d964c327fde8dde630a7961cdebe26ce6a71250f6fbae13c9f7b0c1a30655ee6`) adds the `distribution` block. The packs:

| Pack | Source | Git tree id | `pack-tree-v1` digest | Files |
| --- | --- | --- | --- | --- |
| `steerable_motion` (host) | `eb478967` host base plus the declared overlays (below) | `791e37a72ae1346ec3533a9fd0d94a4860c65b6a` | `3c09a0485b953f9a21208bcc3d2f9e29074d1b087f64b0a74912c5819a9714a1` | 86 |
| `nkd` | unchanged from EX-5 | `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88` | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | 9 |
| `dials` | unchanged from EX-5 | `da60c24d1a26aee50894c1fcf523c252ed60d89a` | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | 6 |

EX-13 group tree id: `ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`.

The two group ids are the three directories above assembled as one tree (checked with `git mktree`
against the three tree ids in each table). They are different objects and a manifest or fixture
must not use one for the other: `e22172328990c17255025510acce0c9be94180df` is the EX-5 receipt,
`ee5b8b02e0aef42f06aa22ef899eac2d27d00c42` is what the Agent's baseline publishes now.

The EX-13 host overlays on the `eb478967` base are, as the Agent records them: the canonical
`extensions/points/provider.schema.json` from `Steerable-Motion` `0a9f98e5d621be274ddefa69f405a929ee8fd4a9`
(EX-13), and the EX-15 `pending_output_check` accessor in `generation/prepare.py`, `generation/request.py`
and `generation/stages.py` (an Agent-side edit, not projected from upstream). The canonical revision
also carries `providers/contributions.py` and `docs/provider-example.md` changes and adds
`providers/reference_contract.py` and `docs/examples/reference-strength.json`; the host does not carry
those, and the base blobs it does carry are `eb478967`'s. That overlay is R1.7's record; this file only
keeps the two group ids apart.

**Where each distribution is retrievable.** The recorded flat distribution is the commit
`f21d8bc1bb88109a1c18d2d6762c09c528b84b93`: one root commit whose root holds `steerable_motion/`, `nkd/`
and `dials/` and nothing else, so its tree is the EX-13 group tree `ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`.
It is recorded in `installed-baseline.json` as `distribution` (schema `astrid.stock-distribution/v1`) at
`banodoco/astrid-agent` `1383a7d4221d768f500ef510f9fac5e9fac41359` (R1.1-agent, on `release/19/plan-141`),
and is a pure function of the committed bundle plus the recorded author, date and message. A consumer
retrieves it with

```
python -m tests.packs.h3_av.stock_bundle DEST   # writes DEST as a bare repository, prints the commit
```

which exits non-zero unless the printed commit equals the recorded one. The commit is immutable by id
but **not yet hosted under a repository name**; hosting it is a separate cutover step that must reproduce
this id. The EX-5 group `e22172…` is retrievable only as trees at Agent commit `3e4683a2a` (host
`tests/fixtures/steerable_motion/steerable_motion`, children `tests/packs/h3_av/fixtures/stock_bundle/{nkd,dials}`)
and has no distribution commit; the EX-13 trees are at `320d31ec4` and after.

Pinned node identities carried by the children (not part of the pack-tree digest):

| Child | Node repository | Commit |
| --- | --- | --- |
| `nkd` | `Nekodificador/ComfyUI-NKD-Basic-Tools` | `c157722a2b484d80dee6b6d3f166c90d9ec197b8` |
| `dials` | `matlowai/ComfyUI-Dials` | `a0a8a8f6ebe3f2b78904a6a106501f1bfdcb3a0c` |
| `dials` loader | `banodoco/poms_packs` `dials/comfy_nodes` (blob `c156d06cc53c0df3d3cc93c1483dc21baa007eab`) | `02b4e01a49f265da765d62a9c9d5459f64387893` |

## The default manifest

CP-8 installs the group through one release-manifest transaction that pins every named pack to the same
flat-distribution commit and the published digest. The `repo` and `commit` are those of the flat
distribution revision — not `eb478967`, which has no `steerable_motion/`, `nkd/` or `dials/` directory.
The recorded revision is `f21d8bc1bb88109a1c18d2d6762c09c528b84b93` (tree
`ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`, the EX-13 group) and the digests are the EX-13 group's
rows above. The EX-5 receipt's host digest `c7ba194b…` has no distribution commit and is not a manifest pin:

```json
{
  "agent": {"sha": "<candidate>"},
  "packs": {
    "steerable_motion": {"repo": "<repository holding f21d8bc1…>", "commit": "f21d8bc1bb88109a1c18d2d6762c09c528b84b93",
                         "digest_rule": "pack-tree-v1", "digest": "3c09a0485b953f9a21208bcc3d2f9e29074d1b087f64b0a74912c5819a9714a1"},
    "nkd":              {"repo": "<repository holding f21d8bc1…>", "commit": "f21d8bc1bb88109a1c18d2d6762c09c528b84b93",
                         "digest_rule": "pack-tree-v1", "digest": "6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32"},
    "dials":            {"repo": "<repository holding f21d8bc1…>", "commit": "f21d8bc1bb88109a1c18d2d6762c09c528b84b93",
                         "digest_rule": "pack-tree-v1", "digest": "6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c"}
  }
}
```

The host declares the four steering providers as removable defaults on the four-provider candidate:

```yaml
default_addons:
  - nkd
  - ramp
  - dials
  - context_smashing
```

EX-5 pins only `steerable_motion`, `nkd` and `dials`. `ramp`, `context_smashing` and `tessera` are
excluded from this baseline and are unpinned here: RAMP and Context Smashing come from Plan 140, Tessera
from Plan 144. A manifest that pins any one pack of the group to a different commit is refused whole as
`invalid_release_manifest`, leaving the collection untouched.

## The opt-out fixture

A declined default stays declined under its new identity and survives a repeated delivery. The recorded
fixture is the removal set, not a re-selection:

- A collection left by a prior release carries the retired default child `h3_nkd_steering` and one user
  pack. Declining the retired child, then upgrading, installs `steerable_motion` and `dials`, leaves
  `nkd` declined, and records `read_group(root).removals == ("nkd",)`.
- Declining `dials` too records `removals == ("dials", "nkd")`. A repeated delivery of the same manifest
  changes no pack bytes (`packs_bytes` unchanged) and keeps `removals == ("dials", "nkd")`.
- Selection agrees: `select_default_addons(..., removed={"nkd"})` returns `pack_ids == ("dials",)` with
  `(steerable_motion, nkd, "removed")` in `skipped`.

Read back by `test_a_declined_nkd_stays_declined_under_its_new_id_and_a_declined_dials_stays_declined`
and `test_q4_default_nkd_is_selected_by_the_installed_host_and_an_opt_out_wins`.

## The rollback pair

Rollback restores the exact prior installed set. The pair is (stock group install, rollback):

- Installing the baseline pins host, `nkd` and `dials` at the published digests. After a newer release
  replaces the host and `nkd`, `rollback_group` restores every pack to its baseline bytes, every pack
  digest matches the published baseline, and `verify_release_default` reports `origin == "default"`.
- The reopened project fixture is byte-identical and its saved requests run the same stock fixture
  (one sampling pass each) before and after the newer release and after rollback.
- On the adapter path, `delivery.rollback(previous=old)` removes the whole stock group and restores the
  prior `astrid_motion` pin and the untouched user pack.

Read back by `test_rollback_restores_the_baseline_pair_and_the_old_project_runs_its_stock_fixture` and
`test_stock_group_candidate_delivers_the_published_baseline_and_rolls_back`.

## What Plan 144 CP-8 consumes

- Resolve `Plan 141 EX-5` to this file. Stage the host plus five siblings (the three pinned here plus
  Plan 140's RAMP and Context Smashing and Plan 144's Tessera) in scratch, docs, discovery and rollback.
- Add `tessera` to `default_addons` on the qualified candidate; keep the four-provider candidate until
  the fifth pack qualifies. The stock baseline above is the host, `nkd` and `dials` rows of that stage.
- No new writes to R18 paths: this file records pins only. CP-8 stages in its own scratch and coordinates
  the manifest writer before edits.
- Resolve the rows through `tests/packs/h3_av/stock_bundle.py`: `resolve(consumer)` returns the published
  pins for the four consumer keys (`plan-140/SM-10a`, `plan-140/SM-17`, `plan-142/PK-4a`,
  `plan-143/RT-3a`), and `pinned_manifest(source, consumer)` turns them into the one-commit default
  manifest above for the scenarios that need a scratch repository beside the group. For an install,
  `distribution_manifest(source, consumer)` takes `repo` and `commit` from the recorded distribution;
  a manifest that mixes revisions is refused by the install. CP-8 resolves the same way and never uses
  `StockSource.commit`.

## Focused proof

**R1.1-agent (current).** Agent task `R1.1-agent` merged at `banodoco/astrid-agent`
`1383a7d4221d768f500ef510f9fac5e9fac41359` (hosted run
[52773189614](https://github.com/banodoco/astrid-agent/actions/runs/52773189614), green on
`tests/test_installer_default_packs.py` and `tests/core/pack/test_release_manifest.py`). It adds, and the
run proves:

- `test_every_consumer_installs_the_recorded_flat_distribution_without_a_scratch_commit` — parametrized over
  the four consumer keys: the distribution is built from the bundle and must equal the recorded commit and
  tree, hold only `steerable_motion/`, `nkd/` and `dials/` and no `subpacks/`, and differ from `eb478967`;
  the manifest pins that one commit and repository on every row; the install leaves every pack at its
  published digest, with `PIN.commit` equal to the recorded commit and origin `default`.
- `test_a_mixed_or_unretrievable_distribution_revision_is_refused_untouched` — one pack pinned to a later
  revision of the same repository is refused whole as `invalid_release_manifest`; a wrong digest as
  `pin_mismatch`; the reviewed source commit `eb478967` as `unreachable_revision`; none leaves a pack
  installed, and the unchanged manifest then installs.
- `test_the_stock_children_differ_from_the_reviewed_source_only_by_recorded_edits` — each child differs
  from its `eb478967` upstream child exactly by the paths `source.json` names under `changes` and
  `omitted` (blob ids in `upstream_blobs`, recomputed to the recorded upstream trees); a path that differs,
  is missing or is added unnamed fails.
- `test_stock_group_candidate_delivers_the_recorded_distribution_and_rolls_back` — the adapter path: the
  group applies at the recorded commit and published digests, repeats unchanged, and rolls back.

Read back in this workspace (R1.1-dev, 30 December 2026) without the Agent test environment: at that
Agent revision `python -m tests.packs.h3_av.stock_bundle DEST` printed
`f21d8bc1bb88109a1c18d2d6762c09c528b84b93`, equal to `installed-baseline.json` `distribution.commit`;
`git rev-list --count` is 1, the commit's tree is `ee5b8b02e0aef42f06aa22ef899eac2d27d00c42`, and
`git ls-tree` of that commit lists only `steerable_motion/`, `nkd/` and `dials/` at trees
`791e37a72ae1346ec3533a9fd0d94a4860c65b6a`, `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88` and
`da60c24d1a26aee50894c1fcf523c252ed60d89a`. `git ls-tree` of `f21d8bc…:steerable_motion`, `…:nkd` and
`…:dials` each succeeds, where `eb478967:steerable_motion` exits 128.

**Historical EX-5 receipt (preserved as run).** It proves the install from a scratch `StockSource`
commit against the published baseline; it does not prove an install from the documented `eb478967` pin,
which is not installable (see [Source and distribution](#source-and-distribution-are-different-objects)).
The R1.1-dev edits to this file are records only: they were checked against the upstream clone and the
Agent object database (`git rev-parse` of the cited trees, `git mktree` for both group ids, and
`diff -rq` of each upstream child against its flat child), and this card's records PR proves on its
documentation-tests shards.

Read back against the EX-5 installed tree in this workspace (the `banodoco/astrid-agent` checkout at
`3e4683a2aed77e88105535ef8d39922dd29b9046`), all green:

- `python -m pytest -q tests/packs/h3_av/test_provider_snapshot_integration.py` — 20 passed. Measures the
  committed bundle and compares every pack digest, tree id and the group tree id to the published
  baseline; installs, upgrades, opts out and rolls back. The read-back itself is
  `test_the_published_baseline_is_the_committed_bundle_at_one_tree`.
- `python -m pytest -q tests/test_installer_default_packs.py::test_stock_group_candidate_delivers_the_published_baseline_and_rolls_back`
  — passed.
- `python -m pytest -q tests/core/pack/test_release_manifest.py::test_stock_group_is_repinned_to_one_commit_as_a_whole`
  — passed.

EX-5 hosted proof: run [51024075208](https://github.com/banodoco/astrid-agent/actions/runs/51024075208).

## Claims left

- RAMP and Context Smashing pins are Plan 140's; Tessera is Plan 144's. This file pins the stock host,
  `nkd` and `dials` only and never waits on Tessera or Plan 144.
- No live, GPU or ComfyUI result is claimed. Every statement is an installed-fixture statement at the
  EX-5 commit, or at Agent `1383a7d4` for the recorded distribution.
- The poms_packs flat release and the default bundle snapshot are PK-10's; EX-5 re-pins the group as a
  unit and this file records that unit.
- The recorded flat distribution `f21d8bc1…` is not hosted under a repository name. It is an immutable,
  reproducible commit id: any Agent revision carrying `installed-baseline.json` rebuilds it with
  `python -m tests.packs.h3_av.stock_bundle DEST`. Hosting the same commit under a name is a separate
  cutover step that must reproduce this id, and a published `repo` replaces the local bare path in the
  manifest `repo` field. No consumer installs from `eb478967`, and the EX-5 group `e22172…` has no
  distribution commit; it is the historical receipt only.
