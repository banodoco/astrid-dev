# Release 19 App landing certification — `banodoco/astrid-app#590` (`#6397`)

- **PR:** [banodoco/astrid-app#590](https://github.com/banodoco/astrid-app/pull/590) (`release/19/website-journey` → `release/19/main`)
- **Contribution issue:** [banodoco/astrid-dev#6397](https://github.com/banodoco/astrid-dev/issues/6397) (*Carry the homepage edit through mobile Vision*, repaired under Lead custody by `timeline-integration-orchestrator`)
- **Base:** `9b8e50b79cd6cad7968817262a6e40ea24320401` (`#588`)
- **Candidate head:** `ea5b50e59022e3746f3522735b74fb71537d17ff` (196 files; `0` pin, lock, manifest, workflow, or `package.json` changes)
- **Merged:** `baa0904f14152bbbe5da288d88191b1dd80e5f9e` (`--no-ff` onto `release/19/main`, `2026-12-28T11:12:07Z`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`release-19-lead@i-0b14f04d43a20cdaf`, `#4076/8148382718`, `#5140/8148383876`).

## Gate verification (`ea5b50e59022e3746f3522735b74fb71537d17ff`)

- **Green (6/6 + binding venue):**
  - `home-apple-webkit` (`52276972156` / `161667516318`): **5 passed (3.1m)**, 0 failed — binding venue per `R19-TI-APP590-HOME-APPLE-WEBKIT-VENUE`.
  - `vitest` (`161667517011`): **PASS**.
  - `direct-journey` (`161667517144`): **PASS** (47 passed).
  - `boundary` (`161667517192`): **PASS**.
  - `Dockerfile checks` (`161667516966`): **PASS**.
  - `landing reference` (`161667516626`): **PASS**.
- **Inherited reds (2/2 independently verified from raw GitHub Actions job logs against `#588` `release/19/main@9b8e50b79c`; `0` new failures):**
  1. `three-products` (`52276972246` / `161667517691`): `tests/e2e/local/three-products.spec.ts:3209:1` (`:3364` `getByRole('alertdialog', { name: 'This timeline changed somewhere else' })` `Expected: visible`) + `LM-4` flaky retry. Identical to base `#588` (`52195675026` / `161405444307`, ruled inherited in `R19-FIXES-APP568-CAUSE-A-TEST-ONLY-AND-CAUSE-B-INHERITED`).
  2. `vision-content` (`52276972156` / `161667516676`): vitest 63/63, roadmap 18/18, chromium-desktop 125/125, and webkit 65/66; single failure `[vision-webkit-phone] › tests/e2e/public-astrid-vision-entry.spec.ts:873:3` (`:982` `expect(frames.length).toBeGreaterThan(5)` received `4`; shared-element `:963` ID assertion passed with 0 new names). Identical inherited WebKit rAF density failure to base `#588` (`52195675037` / `161405443785`, `:870`/`:971`, received `5`, 63 passed).
