# Release 19 App landing certification — `banodoco/astrid-app#589`

- **PR:** [banodoco/astrid-app#589](https://github.com/banodoco/astrid-app/pull/589) (`release/19/runtime-pin-3b296494` → `release/19/main`)
- **Rulings:** `R19-INTEGRATED-RUNTIME-APP-PIN-OWNER` (`#5140/8138797718`), `R19-TI-AGENT-RUNTIME-PIN-BEFORE-APP589` (`#5140/8153098056`), `R19-TI-1142-BEFORE-1066` (`#5140/8154829793`), Step-2 GO (`#4076/8156328766`)
- **Base:** `22d985d33f82a0bda1d8349a1af9a8b628e65f2e` (`#568`)
- **Candidate head:** `9a521e9b3f0a87ec5952c92b8ff90e24ff6d96a1` (pure 4-file pin refresh: `config/astrid-cli-surface/vendor.lock.json`, `public/install-manifest.json`, `runtime.lock.json`, `vendor/timeline-schema/python/banodoco_timeline_schema/timeline.schema.json`)
- **Merged:** `c70358694343f2b42bae5d4b58bc1f3a94719508` (`--no-ff` onto `release/19/main`, `2026-12-28T16:28:41Z`, `tree_equal=yes` `1d46500ffcb50abd8885666c3ce626b1d9831414`)
- **Verdict:** **CERTIFIED CLEAN AND MERGED** (`release-19-lead@i-0b14f04d43a20cdaf`, `#4076/8156920665`, `#4869/8156922016`).

## Landed Release 19 pin trio

- `banodoco/astrid-runtime:release/19/main`: `7bc42ec217d418ed53341909b9172c4e6f201110` (`SCHEMA_DIGEST sha256:3b29649468d8f7efb220b45bf43798e0cfe39caa1f6eacd458a20fda3981a5f2`)
- `banodoco/astrid-agent:release/19/main`: `4688eb0999fbb744a7692492faac47130e22b862` (`banodoco/astrid-agent#1142`, merged `16:06:51Z`)
- `banodoco/astrid-app:release/19/main`: `c70358694343f2b42bae5d4b58bc1f3a94719508` (`banodoco/astrid-app#589`, merged `16:28:41Z`; `LEGACY_RUNTIME_SCHEMA_DIGESTS=[]` preserved)

## Gate verification (`9a521e9b3f0a87ec5952c92b8ff90e24ff6d96a1`)

- `Tests` (`52333603302`) — **SUCCESS** across all active jobs:
  - `vitest` (`161858673278`): `test:app` **1543 passed (1543)** / **22,700 passed (22,700)**; `test:node` **498 tests, 472 pass, 0 fail** (including `scripts/installer/manifest.test.mjs`); `test:sdk-boundary` **1 passed (1)** / **335 passed (335)**.
  - `boundary` (`161858672749`): **SUCCESS**.
  - `landing reference` (`161858673215`): **SUCCESS**.
- `Dockerfile Check` (`52333603307` / `161858672007`): **SUCCESS**.
- `Plan 61 real hosted Mac`, `release-guard`, `release-tooling-macos`: **SKIPPED** (PR to `release/19/main`).
- **Regressions:** `0`.
