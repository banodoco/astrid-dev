# Release 18 (`0.1.2`) Option A Promotion Runbook

**Owner authorization:** [`#6098/8127783753`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) (27 Dec 2026 18:46Z, `@peteromallet`).
**Authorized publisher:** `@peteromallet` (EC2 Lead broker lacks product-repo `push`/`merge` permission).
**Decision log:** [decisions.md](decisions.md) · **Release notes:** [release-notes.md](release-notes.md).

## Gate 0 — All Pre-Publication Gates CLEARED (`20:13Z`)

1. **Condition 1 (CLEARED):** Formal disposition of `Agent #1126` (`9346c511fe`) & `App #584` (`121e343851`) recorded in [decisions.md](decisions.md) and `#6098`.
2. **Condition 2 (CLEARED):** `astrid-r18-qualifier` independently verified **`regression=0`** (product regressions) on all 6 `astrid-agent` `lanes.yml` ([`52146846097`](https://github.com/banodoco/astrid-agent/actions/runs/52146846097), `3e5ee204d1`) jobs (`shard 4/4` single `#4881` 120s timing flake ruled accepted under `R360.4` [`#5722/8129334668`](https://github.com/banodoco/astrid-dev/issues/5722#issuecomment-8129334668)) + `darwin native` att.2 ([`52048626630`](https://github.com/banodoco/astrid-agent/actions/runs/52048626630)/`161248303190`) and posted Verdict **`HOLD → ACCEPT`** ([`#6098/8129448585`](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8129448585), folded into `releases/18/checks.md` §4.38 at `#5728@529d6e55`).

## Step 1 — Approve and Merge Final `releases/18.md` (`#6318`) & `#5728` in `banodoco/astrid-dev`

`banodoco/astrid-dev#6318` atomically lands the owner-approved 13-plan split, publication prep pack (`decisions.md`, `release-notes.md`, `promotion-runbook.md`), and **`releases/18.md` `Draft → Final`** (refreshed Plan status, frozen `## Issues`, and validated Option A `## Publication` JSON payload; `release_record.py check 18` and `astrid_dev.py check` exit `0`, `release contributions 18` = `0 unresolved`):

1. `@peteromallet` marks `#5728` (`@529d6e55`, Qualifier's final `checks.md` §4.38 fold) ready & merges it to `banodoco/astrid-dev:main` (non-overlapping with `#6318`), and closes superseded Draft `#6179`.
2. `@peteromallet` submits an `APPROVED` review bound to `#6318`'s exact final HEAD and merges `#6318` to `banodoco/astrid-dev:main` → `<FINAL_DEV_SHA>`.
3. Verify the approval & zero-unresolved-contribution gate:

```sh
python3 scripts/release_gate.py approval \
  --repo banodoco/astrid-dev --pr 6318 --release 18 --owner peteromallet
```

## Step 2 — Render and Land Generated `public/install-manifest.json` on `astrid-app`

Run from a clean `banodoco/astrid-app` checkout at `787d6f0ca109762384a478ea66fac0c8ac219dfb`:

```sh
git checkout -b release/18/final-manifest 787d6f0ca109762384a478ea66fac0c8ac219dfb
python3 <astrid-dev>/scripts/release_record.py render 18 \
  --source <FINAL_DEV_SHA> \
  --out public/install-manifest.json
git add public/install-manifest.json
git commit -m "Release 18 (0.1.2): render Final install-manifest.json (Plan 31, source <FINAL_DEV_SHA>)"
git push -u origin release/18/final-manifest
```

Verify the rendered commit (`<APP_R18_MANIFEST_SHA>`) before opening the `main` promotion PR:

```sh
python3 <astrid-dev>/scripts/release_record.py verify 18 \
  --source <FINAL_DEV_SHA> \
  --app . --ref <APP_R18_MANIFEST_SHA>
node scripts/installer/release-guard.mjs \
  c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c <APP_R18_MANIFEST_SHA> --pins
```

## Step 3 — Promote Product Repositories to `main` in Dependency Order (`@peteromallet`)

Execute via `--merge` PRs (never squash or force-push; R17 precedent `#176`/`#242`/`#842`/`#467`; Option A waiver in `#6098/8127783753`). First ensure no target `main` moved since preflight (`Runtime 8ec76ce0b7`, `VibeComfy 8251cd13aa`, `Agent 4b85af5299`, `App c53bbbb786`).

### 3.1 `banodoco/astrid-runtime` (1st)
- **Head → Base:** `319f9492eb8ce8237cd335e706cad25509489fe3` (`release/18/promote-main`) → `main` (`8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896`)
- **PR title:** `Release 18: promote 319f9492eb to main`
- **PR body:** `Release 18 publication (source astrid-dev@<FINAL_DEV_SHA>, owner GO #6098/8127783753). Promotes qualified Option A head 319f9492eb8ce8237cd335e706cad25509489fe3 as a merge commit preserving post-R17 CI-workflow commits on main.`
- **Merge checks:** `pytest tests/test_focused_proof.py` + `python3 .github/focused-proof.py --self-test` (0 conflicts). Merge with `--merge`.

### 3.2 `banodoco/VibeComfy` (2nd — V1)
- **Head → Base:** `d9cdf4dd753df61619ce420feb77793715e5018b` (`release/18/promote-main`) → `main` (`8251cd13aaf166b87e9e3ab0c4916f360960a9b1`)
- **PR title:** `Release 18: promote installed pin d9cdf4dd75 to main (V1)`
- **PR body:** `Release 18 publication (source astrid-dev@<FINAL_DEV_SHA>, owner GO #6098/8127783753 V1). Promotes installed VibeComfy pin d9cdf4dd753df61619ce420feb77793715e5018b as a merge commit (tree-identical to installed pin; unpinned release/18/main@56b514392f stays deferred to Release 19).`
- **Merge checks:** 0 conflicts; tree identical to `d9cdf4dd75`. Merge with `--merge`.

### 3.3 `banodoco/astrid-agent` (3rd)
- **Head → Base:** `3e5ee204d16b82057cf71b2476a3193448f96b43` (`release/18/promote-main`) → `main` (`4b85af52990e4655ff3bbabf8df1b1ce4559f289`)
- **PR title:** `Release 18: promote 3e5ee204d1 to main`
- **PR body:** `Release 18 publication (source astrid-dev@<FINAL_DEV_SHA>, owner GO #6098/8127783753). Promotes qualified Option A head 3e5ee204d16b82057cf71b2476a3193448f96b43 as a merge commit preserving main's .github/workflows/cr9-joined-editor-proof.yml and 3e5ee204d1's .github/focused-proof.py superset (0 product diff vs 3e5ee204d1).`
- **Conflict resolution (1 CI file only):** keep `3e5ee204d1`'s `.github/focused-proof.py` superset and `main`'s `.github/workflows/cr9-joined-editor-proof.yml`.
- **Merge checks:** `pytest tests/test_focused_proof.py` + `python3 .github/focused-proof.py --self-test`. Merge with `--merge`.

### 3.4 `banodoco/astrid-app` (4th — Last)
- **Head → Base:** `<APP_R18_MANIFEST_SHA>` (`release/18/final-manifest`) → `main` (`c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c`)
- **PR title:** `Release 18: promote <APP_R18_MANIFEST_SHA> (0.1.2) to main`
- **PR body:** `Release 18 live publication (source astrid-dev@<FINAL_DEV_SHA>, owner GO #6098/8127783753). Promotes verified landed App head <APP_R18_MANIFEST_SHA> (built on 787d6f0ca109762384a478ea66fac0c8ac219dfb, release_record verify & release-guard exit 0) to main.`
- **Merge checks:** App `Tests` + `Lanes` green; 0 conflicts (preserves `main`'s `.github/workflows/focused-proof.yml` `+5` lines). Merge with `--merge` → `<APP_MAIN>` (triggers Railway `Reigh / production` auto-deploy).

## Step 4 — Verify Served Production and Post `R18 published` Receipt

```sh
# 1. Confirm Railway production deployment matches <APP_MAIN>
gh api repos/banodoco/astrid-app/deployments?environment=production&per_page=3 \
  --jq '.[0] | {id, sha, environment, created_at}'
gh api repos/banodoco/astrid-app/deployments/<DEPLOY_ID>/statuses \
  --jq '.[0] | {state, description, created_at}'

# 2. Confirm deployment-triggered served-manifest-canary.yml passed on <APP_MAIN>
gh run list --repo banodoco/astrid-app --workflow served-manifest-canary.yml --limit 3

# 3. Verify live astrid.haus bytes match Final render exactly
curl -sS https://astrid.haus/build.json; echo
python3 <astrid-dev>/scripts/release_record.py verify 18 \
  --source <FINAL_DEV_SHA> \
  --served-url https://astrid.haus/install-manifest.json
```

Then `release-18-lead`:
1. Posts `R18 published` mutable publication receipt on `#6098` (recording `<FINAL_DEV_SHA>`, publication UTC, owner GO `#6098/8127783753`, exact producer and `<APP_MAIN>` SHAs, served hashes, canary run ID, and R17 rollback reference).
2. Notifies `release-19-lead` on `#5140` to lift the CI hold and merge the promoted `main` heads forward into `release/19/main`.
3. Runs the post-publication [retrospective](../../agent/roles/leader/retrospective.md).
