# Release 19 R18-published App forward-merge certification — `banodoco/astrid-app#588`

- **PR:** [banodoco/astrid-app#588](https://github.com/banodoco/astrid-app/pull/588) (`release/19/forward-merge-r18-published` → `release/19/main`)
- **Scope:** One-way `--no-ff` forward-merge of published Release 18 (`banodoco/astrid-app` `main@fcbaec4fff91e7783064570d19d80219508d1899`) into `release/19/main` (`#5141/8134083372`), preserving all six R19 pin/lock/manifest/CLI-surface conflict files byte-identical to `release/19/main@31de5447c8` (0 pin downgrades)
- **Candidate (`cfa0278b57`):** merge parents `31de5447c8` + `fcbaec4fff91e7783064570d19d80219508d1899`
- **Merged:** `9b8e50b79cd6cad7968817262a6e40ea24320401` (`--no-ff` onto `release/19/main` post-`#587` `9e44963771ae`, `2026-12-28T01:42:23Z`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`--no-ff` onto `release/19/main`; `release-19-lead@i-0b14f04d43a20cdaf`, `#5140/8135866870`).

## Gate verification (`cfa0278b57`)

- **Green (6/6):** `vitest` (`161405444172`), `direct-journey` (`161405444070`), `Dockerfile checks` (`161405443801`), `home-apple-webkit` (`161405444197`), `landing reference` (`161405444211`), `boundary` (`161405443822`).
- **Inherited R18 flakes (2/2 independently verified on raw GitHub Actions job logs; 0 regressions):**
  1. `vision-content` (`161405443785`, run `52195675037`): single failure `tests/e2e/public-astrid-vision-entry.spec.ts:971` (`Expected: > 5, Received: 5` on `vision-webkit-phone`). Reproduces identically on R18 `release/18/final-manifest@c64ead0ec0` run `52189898698` / job `161386898933` (27 Dec 23:43Z); spec byte-identical across the merge.
  2. `three-products` (`161405444307`, run `52195675026`): `M2 mixed editing` (`three-products.spec.ts:3209`, `expect(locator).toBeVisible() failed`) + `LM-4` (`inconsistent test.use()` flaky, passed retry #1). Identical fingerprint on R18 `codex/r18-three-products-proof@27b9b0e97b` run `52061847327` / job `160976475199` (passed on `121e343851` run `52063768851`); spec and expected-failures config unchanged across the merge.
