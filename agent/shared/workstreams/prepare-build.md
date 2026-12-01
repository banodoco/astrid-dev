# Prepare a specific Astrid build (any branch or commit)

Release-independent. Generalises the [Release 15 interim guide](../../../releases/15/tester-run/prepare-build.md), plus what worked on Linux (1 Dec 2026, install-8 moved to `release/16/main`). Related: astrid-agent `docs/setup/local-source-install.md` (local `repo` pins); see also [Tester builds](release.md#tester-builds). Plan 31 RL-1e is meant to replace this with a real command.

## 1. Resolve and freeze

```bash
AP=$(gh api 'repos/banodoco/astrid-app/commits/<branch, / as %2F>' -q .sha)
AG=$(gh api 'repos/banodoco/astrid-agent/commits/<branch>' -q .sha)
```

Write the full SHAs down. Use only full SHAs after this point.

## 2. Fetch the installer files at the App SHA

`public/install-manifest.json`, `public/install` (Linux) or `public/install.ps1` (Windows), and `scripts/installer/pin.mjs`:

```bash
gh api "repos/banodoco/astrid-app/contents/<path>?ref=$AP" -q .content | base64 -d > <file>
```

Read them before running. Keep `install-manifest.json` as `base-install-manifest.json`.

## 3. Derive and check the manifest

Use Node 20 (the install's own node works).

```bash
node pin.mjs --in base-install-manifest.json --out install-manifest.json $AG
node pin.mjs --in install-manifest.json --check
```

This takes the Agent's Runtime, schema, VibeComfy and lifecycle pins from the Agent's `runtime.lock.json` and `astrid/packs/runpod/pins.json`. It does not change the release integer, tool pins or pack pins, so check those too. If the App's own manifest already pins the Agent head you want, use its exact bytes instead.

## 4. Make sources reachable (only if downloads fail)

Where the proxy blocks `github.com/.../archive/*.tar.gz` (403), fetch each source by git and point the manifest at the local path:

```bash
git init src-<name> && git -C src-<name> fetch --depth 1 <repo-url> <full-sha> && git -C src-<name> checkout FETCH_HEAD
```

Then add `"repo": "/abs/path/src-<name>"` to `agent`, `runtime`, `vibecomfy` and `tools.omp.source`. Always use full SHAs. Save this as `local-manifest.json`.

Known problem: the base manifest's pack pin (`packs.astrid_motion`) can fail the newer Agent's import check ("Undeclared or escaping dependency"). Either pin a pack commit that matches the new Agent, or drop `packs` and say so.

## 5. Install

Take the data folder's backup first (`cp -c -R <data> <data>.bak` or a plain copy). Show the plan and get consent.

```bash
sh ./install --yes --update --root <program-root> --data-root <data-root> \
  --manifest ./local-manifest.json --autostart off --command off --skills off --skill-copies off
```

Fresh install: omit `--update`. Use `--manifest` either way. Never change the release integer to force an update.

"Already up to date (Release N)" can be misleading when only the SHAs changed: read `<program-root>/program/current` and the version's `manifest.json` to see what is really active.

## 6. Verify

```bash
astrid doctor --json
astrid timelines list --project <project> --json
```

Record the receipt: branch heads and time, manifest and hashes, active version id, doctor result.

## 7. Cleanup and space

A new version needs about 3 GB on top of the old one. The old version folder stays as the rollback; delete it only once the new one is checked. Do not delete a source folder an install still points at (install-8 used `install-5/sources/omp-pinned`).
