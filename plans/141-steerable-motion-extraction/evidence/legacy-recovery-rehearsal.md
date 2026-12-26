# Legacy recovery rehearsal checklist — Steerable-Motion (EX-2)

Read-only, `$0`-CPU reconciliation for Plan 141 card `EX-2` ("Draft legacy recovery"). **Its read-only focused proof needs no write to `banodoco/Steerable-Motion`.** EX-2's outcome is the transition/recovery draft plus its reconciliation; the draft already exists as [#98](https://github.com/banodoco/Steerable-Motion/pull/98) at head `63baf4d7e22bab92e84e4a2fc95182d52f778219`. The open items are the pack PR #98 merge (EX-2 is held on the pack-repo write) and the runtime/recovery rehearsal (deferred to EX-6); publishing the transition, creating `legacy/comfyui`, the release tag, the default-branch README switch and the Manager retirement are owner-only ([plan](../plan.md#completion), [inputs](../inputs.md), lane brief) and carry forward to `EX-2a`.

Companion evidence: [README handoff](legacy-readme.md) · [legacy tree inventory](r18-0-source-inventory.md#steerable-motion-legacy-tree-ex-2-input) · [legacy import inventory](legacy-import-violations.md) (EX-2a).

## Verdict — the read-only focused proof needs no pack write

`gh api repos/banodoco/Steerable-Motion/pulls/98` → `"draft": true, "state": "open", "merged": false, "changed_files": 2, "additions": 322, "deletions": 5`; base `main` `1b18a647f70528076156d6b9867d4684bab0e148`, head `task/141/EX-2` `63baf4d7e22bab92e84e4a2fc95182d52f778219` (single commit, parent `1b18a647`). Files: `README.md` (modified) and `docs/legacy-recovery.md` (added). No code, manifest, branch, tag or `main` change, and every claim is marked *proposed*. The read-only reconciliation is therefore satisfied; the outstanding items are the pack PR #98 merge and the owner-only cutover under `EX-2a`.

The read-only rehearsal already passed on this head (`astrid-dev#4870/7882086760`); this file records it durably in astrid-dev evidence so the card no longer depends on a board comment.

## Frozen facts reconciled

Source: frozen commit `banodoco/Steerable-Motion@1b18a647f70528076156d6b9867d4684bab0e148` (`main`).

| Claim | Command / source | Observed |
| --- | --- | --- |
| Frozen commit | `git rev-parse HEAD` after `switch --detach` | `1b18a647f70528076156d6b9867d4684bab0e148` |
| Legacy tree | `git ls-tree -r HEAD -- __init__.py SteerableMotion.py demo LICENSE.txt NOTICE requirements.txt` | 20 entries: `__init__.py`, `SteerableMotion.py`, `LICENSE.txt`, `NOTICE`, `requirements.txt` + 15 under `demo/` (8 JSON workflows, 7 GIF) |
| Requirement pin | `git show HEAD:requirements.txt` (blob `4b43f7e68658e87f033212c358b00c4d36075458`) | one unpinned line `matplotlib` — no `==`/`>=`/`~=` |
| Registration map | `SteerableMotion.py:1055-1073` | `NODE_CLASS_MAPPINGS` (1055-1063) + `NODE_DISPLAY_NAME_MAPPINGS` (1065-1073), seven entries each |
| Re-export | `__init__.py` | `from .SteerableMotion import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS` |
| Five `main`-following links | README lines 32-36 | exactly five `raw.githubusercontent.com/banodoco/steerable-motion/main/demo/…` links (the five the guide replaces) |
| Wan sample link | README line 19 | relative (`demo/Vace_Travel.json`); the immutable form is an addition |
| Sample node types | parse the JSON | `Vace_Travel.json` → `VideoContinuationGenerator`, `WanInputFrameNumber`, `WanVideoBlender`; each AnimateDiff sample → `BatchCreativeInterpolation`, `IpaConfiguration`, `RemoveAndInterpolateFrames` |

Seven registered keys (display names carry a `🎞️🅢🅜` suffix not shown in the guide table — cosmetic only):

| Registered key | Display name |
| --- | --- |
| `BatchCreativeInterpolation` | Batch Creative Interpolation 🎞️🅢🅜 |
| `IpaConfiguration` | IP-Adapter Configuration 🎞️🅢🅜 |
| `RemoveAndInterpolateFrames` | Remove and Interpolate Frames 🎞️🅢🅜 |
| `VideoFrameExtractorAndMaskGenerator` | Video Frame Extractor & Mask Generator 🎞️🅢🅜 |
| `VideoContinuationGenerator` | Video Continuation Generator 🎞️🅢🅜 |
| `WanInputFrameNumber` | WAN Input Frame Number 🎞️🅢🅜 |
| `WanVideoBlender` | WAN Video Blender 🎞️🅢🅜 |

All six sample node types appear in the map; `VideoFrameExtractorAndMaskGenerator` is registered but unused by the samples — as the guide states.

## Read-only rehearsal procedure ($0 CPU)

Run against a throwaway clone; nothing here writes to the repository.

```sh
# 1. Frozen legacy checkout (read-only)
git clone --no-checkout https://github.com/banodoco/Steerable-Motion.git /tmp/sm-legacy
git -C /tmp/sm-legacy switch --detach 1b18a647f70528076156d6b9867d4684bab0e148
git -C /tmp/sm-legacy rev-parse HEAD        # → 1b18a647f70528076156d6b9867d4684bab0e148

# 2. EX-2 focused proof
git -C /tmp/sm-legacy ls-tree -r HEAD -- __init__.py SteerableMotion.py demo LICENSE.txt NOTICE requirements.txt
# → 20 entries

# 3. Pins, maps and links
git -C /tmp/sm-legacy show HEAD:requirements.txt            # → matplotlib
git -C /tmp/sm-legacy show HEAD:__init__.py
git -C /tmp/sm-legacy show HEAD:SteerableMotion.py | sed -n '1055,1073p'   # seven keys / display names
git -C /tmp/sm-legacy show HEAD:README.md | grep -n 'raw.githubusercontent.com/banodoco/steerable-motion/main/demo/'
# → README lines 32-36, five links
git -C /tmp/sm-legacy show HEAD:demo/Vace_Travel.json | grep -o 'VideoContinuationGenerator\|WanInputFrameNumber\|WanVideoBlender' | sort -u
```

Verify the draft via read-only API (no `gh` write; pack repo is public):

```sh
gh api repos/banodoco/Steerable-Motion/pulls/98 --jq '{draft,state,merged,changed_files,additions,deletions}'
gh api repos/banodoco/Steerable-Motion/pulls/98/files --jq '.[].filename'
```

Tick only when observed:

- [ ] `rev-parse HEAD` prints `1b18a647f70528076156d6b9867d4684bab0e148`.
- [ ] `ls-tree -r` lists 20 entries (5 top-level files + 15 `demo/` files).
- [ ] `requirements.txt` is the single unpinned line `matplotlib`.
- [ ] `SteerableMotion.py:1055-1073` holds the seven-key class map and matching display map.
- [ ] `__init__.py` re-exports both maps.
- [ ] README lines 32-36 are the five `main`-following AnimateDiff links.
- [ ] The six sample node types resolve against the seven-entry map; `VideoFrameExtractorAndMaskGenerator` is unused.
- [ ] PR #98 head `63baf4d7` touches only `README.md` and `docs/legacy-recovery.md`, is `draft: true`, unmerged, and keeps every claim "proposed".

## What remains (not EX-2)

- **EX-6** — runtime recovery rehearsal on fresh and simulated-updated clones ([legacy-readme rehearsal](legacy-readme.md#rehearsal-and-publication-checks) section).
- **EX-2a** — resolve legacy private-import violations at the owner-authorized cutover ([inventory](legacy-import-violations.md)).
- **Owner only** — publish `legacy/comfyui` + release tag, switch the default-branch README, retire the Manager entry.

## Provenance

- Frozen tree: `banodoco/Steerable-Motion@1b18a647f70528076156d6b9867d4684bab0e148` (`main`).
- Draft: `banodoco/Steerable-Motion#98` head `63baf4d7e22bab92e84e4a2fc95182d52f778219` (single commit, parent `1b18a647`).
- Read-only rehearsal receipt: `astrid-dev#4870/7882086760` (`motion-ex2-rehearsal-20261220T0650Z`, 2026-12-20).
