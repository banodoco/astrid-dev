# Installed stock baseline — EX-5 pins for Plan 144 CP-8

22 December 2026 · [Plan 141](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md) · [Lane brief](../../../releases/18/briefs/steerable-motion.md) · [Plan 144 tasks](../../144-composable-processing/tasks.md)

This file is the EX-5 handoff to Plan 144 CP-8. It records the one verified, installed, same-commit
stock baseline that EX-5 published — the `steerable_motion` host with its `nkd` and `dials` defaults —
so Plan 144 CP-8 resolves its `Plan 141 EX-5` dependency to these pins and stages Tessera as a fifth
default without a new write to any R18 path. It is non-gating: it pins only the stock host, `nkd` and
`dials`, waits on neither Tessera nor Plan 144, and never delays EX-5, EX-6 or the R18 landing.

The pins below are read back, not derived. Every digest was measured from the committed EX-5 bundle and
compared to the published baseline by the read-back test named under [Focused proof](#focused-proof).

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

## Revisions and at-commit digests

The whole group installs from **one git commit** of `banodoco/Steerable-Motion` `release/18/main`,
`eb478967fc9dc7b07663528009fccac3b03641da`. The group tree id is the same-commit pin: one object names
all three trees and does not depend on a scratch commit's author, date or parent.

| Pack | Source subpath at `eb478967` | Git tree id | `pack-tree-v1` digest | Files |
| --- | --- | --- | --- | --- |
| `steerable_motion` (host) | repository root, without `subpacks/`, `tests/` and `.gitignore` | `7e0ec79a147cf062f1d7b160725962a419d21ed1` | `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90` | 86 |
| `nkd` | `subpacks/nkd` | `b7e1c143a65e9e20b87cf18dbdb2d0f8bc3e9b88` | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | 9 |
| `dials` | `subpacks/dials` | `da60c24d1a26aee50894c1fcf523c252ed60d89a` | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | 6 |

Group tree id (the same-commit pin over all three): `e22172328990c17255025510acce0c9be94180df`.

The child snapshots are the upstream `subpacks` at that commit minus their pack-local tests, with only
the two changes host admission requires (recorded in `fixtures/stock_bundle/source.json`): the `nkd`
provider extension drops an undeclared top-level `id` and adds the required `version`, `summary`,
`example` and `effects`; `dials` drops its `comfy_nodes/__init__.py` implementation resource. The
upstream child trees at the same commit are `nkd` `f8ea78702a1ef97feb098185ab070ae8e271158b` and
`dials` `3f029d0d23af394c5cf00282ccb76767dec653e7`; the host digest excludes child source by
construction.

Pinned node identities carried by the children (not part of the pack-tree digest):

| Child | Node repository | Commit |
| --- | --- | --- |
| `nkd` | `Nekodificador/ComfyUI-NKD-Basic-Tools` | `c157722a2b484d80dee6b6d3f166c90d9ec197b8` |
| `dials` | `matlowai/ComfyUI-Dials` | `a0a8a8f6ebe3f2b78904a6a106501f1bfdcb3a0c` |
| `dials` loader | `banodoco/poms_packs` `dials/comfy_nodes` (blob `c156d06cc53c0df3d3cc93c1483dc21baa007eab`) | `02b4e01a49f265da765d62a9c9d5459f64387893` |

## The default manifest

CP-8 installs the group through one release-manifest transaction that pins every named pack to the same
source commit and the published digest:

```json
{
  "agent": {"sha": "<candidate>"},
  "packs": {
    "steerable_motion": {"repo": "<one source>", "commit": "eb478967fc9dc7b07663528009fccac3b03641da",
                         "digest_rule": "pack-tree-v1", "digest": "c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90"},
    "nkd":              {"repo": "<one source>", "commit": "eb478967fc9dc7b07663528009fccac3b03641da",
                         "digest_rule": "pack-tree-v1", "digest": "6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32"},
    "dials":            {"repo": "<one source>", "commit": "eb478967fc9dc7b07663528009fccac3b03641da",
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
  manifest above.

## Focused proof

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
  EX-5 commit.
- The poms_packs flat release and the default bundle snapshot are PK-10's; EX-5 re-pins the group as a
  unit and this file records that unit.
