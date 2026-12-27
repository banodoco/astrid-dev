# EX-2 legacy recovery review

The [owner accepted the static scope](https://github.com/banodoco/astrid-dev/issues/4870#issuecomment-8111201128) on 27 December 2026 under [R258.2 §4](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-7923952215). The existing [Steerable-Motion draft #98](https://github.com/banodoco/Steerable-Motion/pull/98) at `63baf4d7e22bab92e84e4a2fc95182d52f778219` is one commit above frozen `main` at `1b18a647f70528076156d6b9867d4684bab0e148`. It changes only README.md and docs/legacy-recovery.md. It remains open and unpublished. The orchestrator owns the proof-only close on [the original inspection](https://github.com/banodoco/astrid-dev/issues/4870#issuecomment-7882086760).

The follow-up check retrieved all six immutable workflow links in the draft through GitHub. All six responses matched the complete UTF-8 contents of the frozen Git blobs, totaling 581,881 bytes. The sample node names below matched the source maps. EX-6 still has to load the nodes in ComfyUI and resolve both example workflows under the [approved recovery scope](https://github.com/banodoco/astrid-dev/issues/4870#issuecomment-8111201128).

See the [README handoff](legacy-readme.md), [legacy tree inventory](r18-0-source-inventory.md#steerable-motion-legacy-tree-ex-2-input) and [import inventory](legacy-import-violations.md).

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

Verified on 27 December 2026 against the two revisions above.

- [x] `rev-parse HEAD` prints `1b18a647f70528076156d6b9867d4684bab0e148`.
- [x] `ls-tree -r` lists 20 entries (5 top-level files + 15 `demo/` files).
- [x] `requirements.txt` is the single unpinned line `matplotlib`.
- [x] `SteerableMotion.py:1055-1073` holds the seven-key class map and matching display map.
- [x] `__init__.py` re-exports both maps.
- [x] README lines 32-36 are the five `main`-following AnimateDiff links.
- [x] The six sample node types resolve against the seven-entry map; `VideoFrameExtractorAndMaskGenerator` is unused.
- [x] PR #98 head `63baf4d7` touches only `README.md` and `docs/legacy-recovery.md`, is `draft: true`, unmerged, and keeps every claim "proposed".

## Remaining work

- **EX-6** — runtime recovery rehearsal on fresh and simulated-updated clones ([legacy-readme rehearsal](legacy-readme.md#rehearsal-and-publication-checks) section).
- **EX-2a** — resolve legacy private-import violations at the owner-authorized cutover ([inventory](legacy-import-violations.md)).
- **Owner only** — decide whether to merge the draft, publish `legacy/comfyui` + release tag, switch the default-branch README, retire the Manager entry.

## Provenance

- Frozen tree: `banodoco/Steerable-Motion@1b18a647f70528076156d6b9867d4684bab0e148` (`main`).
- Draft: `banodoco/Steerable-Motion#98` head `63baf4d7e22bab92e84e4a2fc95182d52f778219` (single commit, parent `1b18a647`).
- Read-only rehearsal receipt: `astrid-dev#4870/7882086760` (`motion-ex2-rehearsal-20261220T0650Z`, 2026-12-20).
