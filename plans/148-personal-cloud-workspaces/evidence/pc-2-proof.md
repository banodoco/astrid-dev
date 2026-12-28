# Plan 148a — PC-2 Proof Receipt

- **Date:** 2026-12-28
- **Card:** `PC-2` (route `X`) — Harden `?door=17341` build/port gates, Runtime door security, App identity fence, and Linux Playwright harness
- **Accountable manager:** `astrid-148a-manager` (board [#6398](https://github.com/banodoco/astrid-dev/issues/6398), hosted on idle Release 20 Lead EC2 capacity `i-018c5d1b1bf64e3c0` while `i-02872fef4cbfadba9` stays stopped per Owner [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197))
- **Authority:** Owner rulings [#5476/8107943419](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) and [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197); Pass-3 `V3-2` readiness bound in merged [#6482](https://github.com/banodoco/astrid-dev/pull/6482) (`daf9fd94d7d3e5997be6b48efde0cfe0bbf8667c`, [PC-2 V3-2 venue](pc-2-v3-2-venue.md)).
- **Branch isolation invariant:** **Zero merges into any release branch** (`release/18/*`, `release/19/*`, `release/20/*`), zero machine launch, zero real films, zero spend.

## Exact pushed product commits (`project/148a-cloud-workspace`)

| Repository | Branch | Pre-`PC-2` base on isolated branch | Pushed SHA | Files changed |
| --- | --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `project/148a-cloud-workspace` | `4d84f0fcd9e23c4a4142578cdc1492201bb405ed` (`PC-3a`) | `ba7441dc6ac0458e00b2e3a6d806473b812d7c20` | `astrid_runtime/bootstrap.py`, `runtime_protocol/door.py`, `tests/test_door_transport.py` (`+238/-1`) |
| `banodoco/astrid-app` | `project/148a-cloud-workspace` | `22d985d33f82a0bda1d8349a1af9a8b628e65f2e` (`#568` `S35-LAND-R19`) | `0475764c528057590c8a919e0d1724aeeec8dddc` (`9ea648687` + `f7b05d0e9` + `0475764c5`) | `scripts/build-hosted.mjs`, `scripts/hosted-build-origin.mjs`, `scripts/hosted-build-origin.d.mts`, `src/integrations/runtime/client.ts`, `src/integrations/runtime/connection.ts`, `src/integrations/runtime/client.runtimeOrigin.test.ts`, `src/integrations/runtime/connection.test.ts`, `src/integrations/runtime/hostedBuildOrigin.test.ts`, `playwright.direct.config.ts`, `tests/e2e/local/pc2-door-security.spec.ts` |

## Security assertions verified (`V2-3` & `V3-2`)

1. **Flagged hosted build & loopback port whitelist (`17340–17349`):** `ASTRID_APP_DIRECT_DOOR_PORT=17341 npm run build:hosted` compiles explicit `?door=` support (`scripts/build-hosted.mjs`, `scripts/hosted-build-origin.mjs`, `src/integrations/runtime/connection.ts`); unflagged builds and disallowed ports outside `17340–17349` are refused before issuing any request (`pc2-door-security.spec.ts` tests 1–6).
2. **Strict `Origin`/`Host` validation & CSRF protection:** `runtime_protocol/door.py` and `astrid_runtime/bootstrap.py` enforce `17340–17349` door port bounds, reject wrong `Origin` (`https://evil.test`), rebinding `Host`, and missing `Origin` with `403`, reject cross-site writes leaving the realm untouched, and refuse cross-site simple `Content-Type` writes with `415` before dispatch (tests 7–9; `test_door_transport.py`).
3. **Wrong-first-target negative case (`V2-3`):** `client.ts` `expectedTarget` guard asserts expected realm / Runtime-instance / actor / project before allowing any mutation; a wrong-first-target write never touches the selected Runtime (test 10; `client.runtimeOrigin.test.ts`).
4. **Authenticated session binding & App identity fence (`P2-2`):** A credential naming another actor is refused with `503 runtime_identity_mismatch` (`door.py:674-685`, test 11); a replaced Runtime instance is caught by the App identity fence (`RuntimeConnectionPill.tsx` `Astrid restarted` alert with `Reload`, never silently rebinding under the old document, then cleanly recovering via guarded reload, test 15).
5. **Fresh actor provisioning (`P2-9`):** Clean profiles mint distinct `0600` actor credentials via `POST /v1/credentials` in each Runtime's own support root (`17340` vs `17341`) without copying bearer tokens, and each Runtime authenticates its own actor via `/v1/handshake` (test 12).
6. **Authenticated HTTP `Range` seeking:** Byte range requests return `206` with exact bytes and `Content-Range`, and unsatisfiable ranges return `416` with `bytes */<len>` (test 13).
7. **Tunnel auto-reconnect on original AND replaced Runtime while laptop `17340` stays live:** Transient tunnel drops recover via client reconnect without page reload on both the original Runtime instance (test 14) and the replaced Runtime instance (test 16), while the simultaneous laptop Runtime on `17340` remains live and untouched throughout.

## Focused proof receipts (host `i-018c5d1b1bf64e3c0`)

1. **Runtime door security suite (`astrid-runtime@ba7441dc6ac0`):**
   - `uv run --extra test pytest -q tests/test_door_transport.py` → **30 passed** (0 failed, exit `0`).
   - Full 4-file door test set (`test_door_transport.py` + sibling door tests) → **85 passed** (0 failed, exit `0`).
2. **App hosted build (`astrid-app@0475764c5280`, unchanged `src/`/`scripts/` since `9ea648687`):**
   - `NODE_OPTIONS="--max-old-space-size=2048" ASTRID_APP_DIRECT_DOOR_PORT=17341 npm run build:hosted` → **exit `0`** (`✓ built in 2m 9s`, `No remote font or script host in dist.`).
3. **App unit tests (`astrid-app@0475764c5280`):**
   - `npx vitest run --config config/testing/vitest.config.ts src/integrations/runtime/client.runtimeOrigin.test.ts` → **14 passed (14)**, exit `0` (broader door/connection unit set at `9ea648687`: **57 passed (57)**, exit `0`).
   - `npx eslint tests/e2e/local/pc2-door-security.spec.ts` → **exit `0`**.
4. **Live dual-Runtime (`17340` + `17341`) Linux Playwright security suite in isolated network namespace (`astrid-app@0475764c5280` + `astrid-runtime@ba7441dc6ac0` + `astrid-agent@afc4bfe06803`):**
   ```sh
   unshare -Urn sh -c 'ip link set lo up && \
     PLAYWRIGHT_CHROMIUM_EXECUTABLE=/home/ec2-user/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome \
     ASTRID_APP_DIRECT_DOOR_PORT=17341 \
     ASTRID_RUNTIME_CHECKOUT=/tmp/work-148a/astrid-runtime \
     ASTRID_CHECKOUT=/tmp/work-148a/astrid-agent \
     ASTRID_PYTHON=/tmp/work-148a/astrid-agent.env/venv/bin/python \
     ASTRID_REQUIRE_LANES=direct-journey \
     npx playwright test -c playwright.direct.config.ts tests/e2e/local/pc2-door-security.spec.ts \
       --reporter=list,./config/testing/playwrightSkipGuard.ts'
   ```
   - Result: **16 passed, 0 failed, 0 skipped, exit `0`** (`43.5s`), verified across **two consecutive runs** (trusted origin `https://astrid.test:<port>`, untrusted peer `https://evil.test:<port>`, ephemeral `openssl` cert + Chromium SPKI trust, simultaneous Runtimes on `17340` and `17341`).

## Claims left (for `PC-3` and `PC-4`)

- **Integrated `cloud open` over hardened `?door=17341` + Otto host-service boundary (`banodoco/otto#646` / `banodoco/otto#1081`) + `pack_directory()` empty-CAS fix:** remains in `PC-3`.
- **Real S3/KMS/IAM, disposable AWS host, real films, and Exit Tests (a)/(b) under `V3-3`:** remain strictly `owner_only` in `PC-4`.
