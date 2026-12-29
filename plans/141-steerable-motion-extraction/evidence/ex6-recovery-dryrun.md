# EX-6 recovery dry-run — Steerable Motion (offline, $0, read-only)

Read-only local dry-run for Plan 141 card `EX-6` ([tasks](../tasks.md)), authorized by Lead ruling
`R19-SM-EX6-OFFLINE-DRYRUN` ([astrid-dev#4869/8098962157][ruling]): rehearse the README recovery path
from public `banodoco/Steerable-Motion#98` in disposable `/tmp` clones against a local
simulated-default-branch **bare mirror**. Nothing was committed, pushed, installed into Astrid, run on a
GPU, or written outside `/tmp`; no source repo was modified.

The completed EX-6 handoff — migration checklist, reviewed origin and distribution digests, hook
revision, rollback pair, legacy restore results and the stock-fixture handoff — is
[ex6-recovery-handoff.md](ex6-recovery-handoff.md).

**Kept out of claims (by the ruling):** the `#98` merge; a `legacy/comfyui` branch; any release tag; the
default-branch README cut-over; the ComfyUI Manager retirement (`EX-2a`/Owner); any live ComfyUI runtime
or render; EX-2a's full-checkout import scan. README step 3 (`pip install`) is the only network step and
was **not** run — see [Inferences](#inferences).

## Pinned inputs

| Input | Value | Observed by |
| --- | --- | --- |
| `refs/pull/98/head` | `63baf4d7e22bab92e84e4a2fc95182d52f778219` | `git ls-remote … refs/pull/98/head` |
| PR98 parent | `1b18a647f70528076156d6b9867d4684bab0e148` | `git -C pr98 rev-parse HEAD^` |
| PR98 delta | `README.md` (M); `docs/legacy-recovery.md` (A, 275 lines) | `git diff-tree --name-status -r HEAD` |
| Simulated `main` = `release/19/main` | `6e772d0a70afca70b4ac31a6c3e67760042a012d` | `git rev-parse refs/heads/release/19/main` |
| Retained legacy ref | `refs/heads/legacy-1b18a647` → `1b18a647…` | `git show-ref` |

Observed `release/19/main` is `6e772d0a…`, ahead of `acdfd980…` in [inputs.md](../inputs.md#source-identities)
(`acdfd980` is now `task/141/EX-15-r19`); the mirror uses the observed head. [INFERENCE] the branch
advancing does not change the recovery result.

## Commands (S0–S5)

```sh
SRC=https://github.com/banodoco/Steerable-Motion; PR98=63baf4d7e22bab92e84e4a2fc95182d52f778219
LEGACY=1b18a647f70528076156d6b9867d4684bab0e148; W=/tmp/ex6/work; mkdir -p $W; cd $W
git ls-remote $SRC refs/pull/98/head                                   # → 63baf4d7…
git clone $SRC pr98 && git -C pr98 checkout --detach $PR98             # transition draft
git init --bare sim.git && git -C sim.git remote add origin $SRC && git -C sim.git fetch origin '+refs/heads/*:refs/heads/*'
git -C sim.git update-ref refs/heads/main "$(git -C sim.git rev-parse refs/heads/release/19/main)"
git -C sim.git update-ref refs/heads/legacy-1b18a647 $LEGACY && git -C sim.git symbolic-ref HEAD refs/heads/main
git clone sim.git fresh && git -C fresh show HEAD:pack.yaml            # successor fresh install
git clone --no-checkout sim.git legacy && git -C legacy switch --detach $LEGACY
git clone $SRC comfy/custom_nodes/Steerable-Motion && git -C comfy/custom_nodes/Steerable-Motion switch --detach $LEGACY
mkdir -p comfy/backup && cp -a comfy/custom_nodes/Steerable-Motion comfy/backup/Steerable-Motion   # backup
git -C comfy/custom_nodes/Steerable-Motion remote set-url origin $W/sim.git
git -C comfy/custom_nodes/Steerable-Motion fetch origin && git -C comfy/custom_nodes/Steerable-Motion checkout --force --detach origin/main
mv comfy/custom_nodes/Steerable-Motion comfy/custom_nodes/.astrid-broken       # Manager update broke it
git clone --no-checkout $SRC comfy/custom_nodes/.stage && git -C comfy/custom_nodes/.stage switch --detach $LEGACY
mv comfy/custom_nodes/.stage comfy/custom_nodes/Steerable-Motion              # recovery; step 3 = pip (not run)
mv comfy/custom_nodes/Steerable-Motion comfy/custom_nodes/.recovered-ok
mv comfy/backup/Steerable-Motion comfy/custom_nodes/Steerable-Motion          # undo
```

Verbatim: `PR98-HEAD-MATCH 63baf4d7…`; mirror `main = 6e772d0a…`, `legacy-1b18a647 = 1b18a647…`.
Fresh clone is the Astrid pack — `pack.yaml` → `schema_version: 3`, `id: steerable_motion`,
`pack_api: "2.3"`; `SteerableMotion.py` **absent**. Update → `HEAD=6e772d0a…`, `pack.yaml present`,
`SteerableMotion.py GONE -> ComfyUI nodes removed`. Recovery → `HEAD=1b18a647…`, node file present.
Undo → `UNDO-INTEGRITY OK: restored tree == backup (manifest bytes identical)`. `legacy` `rev-parse
HEAD = 1b18a647…`; `requirements.txt` = one unpinned line `matplotlib`. No installer script ships in
the repo, so the closest runnable command is Astrid's canonical manifest validator on the staged dir:
`PYTHONPATH=<astrid-agent> python3 -c "from astrid.core.pack import canonical as c;
c.validate_canonical_pack('<staged>/steerable_motion')"` → `canonical OK: steerable_motion | schema_version 3`.

## Backup sha256 receipts

Manifest = `find . -type f -not -path './.git/*' | LC_ALL=C sort | xargs sha256sum`, 78 files, over the
backup taken before the simulated update:

```
fbbfef2d8447697a296be6ed8ea6cb7087718ebd7029362789f5e15f2bb16f6e  backup.sha256.before
fbbfef2d8447697a296be6ed8ea6cb7087718ebd7029362789f5e15f2bb16f6e  backup.sha256.after   (restored)
7267f013bc6f7bceee1817612f309477b7903a3cbdde58158ffdc6652cbf06bb  SteerableMotion.py
f626a32d2e5f0ba0a709ea7d70567c8e540851ad88154e01470cee51888e910c  __init__.py
2b15fcd19d49b750303f64b9b70540582f3a8c234f5db2be6e932c350fb4d8be  requirements.txt
64a1a5d83f2508c7d02e303c669a93db8697c9dfd155c3ac98c9a2a547d03a92  demo/Vace_Travel.json
2ade15098dbb9a91311bc3d926cd5d65f1f30f0aad97edc2a1aec42706c64442  demo/steerable-motion_smooth-n-steady.json
```

## Node map and demo resolution (S6–S7)

AST-parsed on the recovered legacy tree, both maps hold the **same seven keys** (`NODE_CLASS_MAPPINGS`
line 1055, `NODE_DISPLAY_NAME_MAPPINGS` line 1065): `BatchCreativeInterpolation, IpaConfiguration,
RemoveAndInterpolateFrames, VideoFrameExtractorAndMaskGenerator, VideoContinuationGenerator,
WanInputFrameNumber, WanVideoBlender`. Both demos resolve (JSON parse of `nodes[].type`):
`Vace_Travel.json` (164 nodes) → `VideoContinuationGenerator, WanInputFrameNumber, WanVideoBlender`;
`steerable-motion_smooth-n-steady.json` (77 nodes) → `BatchCreativeInterpolation, IpaConfiguration,
RemoveAndInterpolateFrames`. `missing: []`; `VideoFrameExtractorAndMaskGenerator` is registered but
unused, as [legacy-readme.md](legacy-readme.md#rehearsal-and-publication-checks) states.

## EX-5 digests / rollback bundle (E1–E4)

```sh
EX5=eb478967fc9dc7b07663528009fccac3b03641da; AA=3e4683a2aed77e88105535ef8d39922dd29b9046
git clone $SRC sm && git -C sm checkout --detach $EX5 && rm -rf sm/subpacks sm/tests sm/.gitignore
python3 packdigest.py sm                               # host = "root without subpacks/ and tests/"; 86 files
git clone --filter=blob:none --depth 1 https://github.com/banodoco/astrid-agent aa
git -C aa fetch --filter=blob:none origin $AA
git -C aa sparse-checkout set tests/fixtures/steerable_motion tests/packs/h3_av && git -C aa checkout $AA
python3 packdigest.py aa/tests/fixtures/steerable_motion/steerable_motion \
  aa/tests/packs/h3_av/fixtures/stock_bundle/nkd aa/tests/packs/h3_av/fixtures/stock_bundle/dials
```

| Pack | Reproduced `pack-tree-v1` | Matches [installed-baseline.md](installed-baseline.md#revisions-and-at-commit-digests) |
| --- | --- | --- |
| `steerable_motion` (86 files) | `c7ba194b980654123244442120446f54a580890198496e65941a8c19f694cf90` | yes |
| `nkd` (9 files) | `6762afcf0864eacce30c68268d5703d1e2d0626cc5cf0d75940bcc8122e57d32` | yes |
| `dials` (6 files) | `6b68d1a6d93638e36651d2d2532c2f47030cb866c8fcac2f00ad840d25f7910c` | yes |
| group tree | `e22172328990c17255025510acce0c9be94180df` | yes |

Upstream subpack tree ids at `eb478967` match: `subpacks/nkd` → `f8ea78702a1ef97feb098185ab070ae8e271158b`,
`subpacks/dials` → `3f029d0d23af394c5cf00282ccb76767dec653e7`. Rollback pair present:
`test_provider_snapshot_integration.py:301 test_rollback_restores_the_baseline_pair_and_the_old_project_runs_its_stock_fixture`,
`test_installer_default_packs.py:245 test_stock_group_candidate_delivers_the_published_baseline_and_rolls_back`.

## Inferences

- README step 3 `python -m pip install -r requirements.txt` was **not executed** (needs an index). Node
  loading is proven statically (AST map + JSON parse), not by importing under ComfyUI.
- Astrid's fuller CLI `python3 -m astrid.core.pack.cli validate <dir>` needs `runtime_protocol`, absent
  from the pinned interpreter; the canonical-module path above (no extra deps) is used instead. That
  stricter full-checkout import/layout scan is `EX-2a`'s.
- The mirror, the pack install and the rollback are all locally simulated; no live ComfyUI runtime,
  Manager catalog, GPU or published ref was touched.

Provenance: `banodoco/Steerable-Motion@1b18a647…` (`main`), `#98` `63baf4d7…`, EX-5 `eb478967…`,
astrid-agent `3e4683a2…`. Scripts and verbatim transcripts under `/tmp/ex6/`.

[ruling]: https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8098962157
