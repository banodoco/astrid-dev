# PC-2 Readiness — `astrid-app#568` Producer Reconciliation & `V3-2` Executable Linux Playwright Venue

| Metadata | Value |
| --- | --- |
| Plan | 148 — Personal cloud workspaces (`148a`) |
| Card | `PC-2` (route `X`) — Harden `?door=17341` build/port gates, Runtime door security, App identity fence, and Linux Playwright harness |
| Recorded by | `astrid-148a-manager` (board [#6398](https://github.com/banodoco/astrid-dev/issues/6398), host `i-018c5d1b1bf64e3c0`) |
| Date | 2026-12-28 |
| Authority | Owner rulings [`#5476/8107943419`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) (item 4: `PC-2` waits for `astrid-app#568`), [`#5476/8110790197`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197) (idle capacity, zero machine launch, zero new spend, zero release merges) |
| Finding closed | [Pass 3 `V3-2`](pass-3-148a-codex-astra-sense-check.md#v3-2-blocking--pc-2-still-delegates-its-executable-security-rehearsal-to-the-worker) (all four pre-`PC-2` items satisfied below) |
| Branch isolation | Isolated `project/148a-cloud-workspace` branches only — **zero merges into any release branch** |

## 1. Landed `astrid-app#568` producer & Runtime pin reconciliation (`V3-2` item 1)

- **Landed producer:** [`banodoco/astrid-app#568`](https://github.com/banodoco/astrid-app/pull/568) (`S35-LAND-R19`) merged `--no-ff` onto `release/19/main` at **`22d985d33f82a0bda1d8349a1af9a8b628e65f2e`** on `2026-12-28T12:52:03Z` (certified head `341ebe4993925b4281414fcaed7e42d0368fbfcd`, Release 19 Lead receipt [`#5140/8150913394`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8150913394)).
- **Isolated branch consumption:** `banodoco/astrid-app:project/148a-cloud-workspace` was cleanly fast-forwarded (`ahead_by: 130, behind_by: 0`) from `9b8e50b79cd6cad7968817262a6e40ea24320401` to **`22d985d33f82a0bda1d8349a1af9a8b628e65f2e`**. Zero release branches were touched.
- **Runtime pin reconciliation:**
  - `banodoco/astrid-app@22d985d33f82` pins `runtime.lock.json` `source_commit` = `603972c9bdbd4001eb8cab32b4352b83fd481e0a` (matching `public/install-manifest.json` `runtime.sha` = `603972c9bdbd4001eb8cab32b4352b83fd481e0a` and `banodoco/astrid-agent@afc4bfe06803` `runtime.lock.json` = `603972c9bdbd4001eb8cab32b4352b83fd481e0a`, superseding the stale `e0213fc2` pin).
  - `banodoco/astrid-runtime:project/148a-cloud-workspace` (`4d84f0fcd9e23c4a4142578cdc1492201bb405ed`, carrying `PC-3a`'s `workspace_adopt.py:46` fix) is strictly ahead of both `603972c9bdbd4001eb8cab32b4352b83fd481e0a` (`ahead_by: 63, behind_by: 0`) and historical [`banodoco/astrid-runtime#183`](https://github.com/banodoco/astrid-runtime/pull/183) (`b9cf378a0bb19cfc27d50a97aa685a404372847e`, merged `2026-12-23T23:16:55Z`; `ahead_by: 115, behind_by: 0`).

## 2. Trusted HTTPS test origin, cert/trust setup, Runtime launch & Linux Playwright invocation (`V3-2` item 2)

Reuses the shipped Linux `direct-journey` harness at `banodoco/astrid-app@22d985d33f82` (`tests/e2e/local/support/harness.ts`, `playwright.direct.config.ts`, `.github/workflows/direct-journey.yml`):

- **Trusted & untrusted HTTPS origins (`harness.ts:42-43`):**
  - Trusted hosted origin: **`https://astrid.test:<ephemeral_port>`** (`HOSTED_HOST = 'astrid.test'`).
  - Untrusted peer origin for `403` `Origin`/`Host` rejection tests: **`https://evil.test:<ephemeral_port>`** (`OTHER_HOST = 'evil.test'`).
- **Ephemeral certificate & Chromium SPKI trust (`harness.ts:371-375,683`):**
  - Generated locally with `openssl req -x509 -newkey rsa:2048 -nodes -keyout <key> -out <cert> -days 2 -subj /CN=astrid.test` plus SANs (`astrid.test`, `evil.test`), computing `spki = sha256(DER(publicKey))` (base64) and passing `--ignore-certificate-errors-spki-list=<spki>` to Chromium (no OS root store mutation).
- **Hosted build (`scripts/build-hosted.mjs`):**
  - Flagged build: `ASTRID_APP_DIRECT_DOOR_PORT=17341 npm run build:hosted`
  - Unflagged build negative check: `npm run build:hosted` without `?door=` enablement must reject `?door=17341`.
- **Matching Runtime launch configuration (`harness.ts:852`):**
  - Remote/forwarded Runtime under test on port `17341`: `--door-origin https://astrid.test:<port> --door-port 17341 --door-credential-file <cred_path> --door-audit-log <audit_path>` (in its own isolated support root).
  - Simultaneous local "laptop" Runtime kept live on port `17340`: `--door-origin https://astrid.test:<port> --door-port 17340 --door-credential-file <local_cred_path> --door-audit-log <local_audit_path>` (separate support root, proving zero port or actor interference).
- **Executable Linux Playwright invocation (reusing `.github/workflows/direct-journey.yml`):**
  ```sh
  unshare -Urn sh -c 'ip link set lo up && \
    ASTRID_APP_DIRECT_DOOR_PORT=17341 \
    ASTRID_RUNTIME_CHECKOUT=<runtime_worktree> \
    ASTRID_CHECKOUT=<agent_worktree> \
    ASTRID_PYTHON=<agent_venv_python> \
    ASTRID_REQUIRE_LANES=direct-journey \
    npx playwright test -c playwright.direct.config.ts <pc2_spec_file> \
      --reporter=list,./config/testing/playwrightSkipGuard.ts'
  ```
  Plus focused unit suites before and after the Playwright run:
  - Runtime: `uv run --extra test pytest -q tests/test_door_transport.py`
  - App: `npx vitest run --config config/testing/vitest.config.ts src/integrations/runtime/client.runtimeOrigin.test.ts`

## 3. Isolated Linux network-namespace venue & accountable supplier (`V3-2` item 3)

- **Venue:** Existing idle Release 20 EC2 host **`i-018c5d1b1bf64e3c0`** (Linux x64, `$0` net-new spend, zero machine launch).
- **Accountable supplier:** `astrid-148a-manager` (board [#6398](https://github.com/banodoco/astrid-dev/issues/6398), hosted on `i-018c5d1b1bf64e3c0`).
- **Live capability verification (`2026-12-28T14:15Z` on `i-018c5d1b1bf64e3c0`):**
  - `node v22.24.0`, `npm 10.9.9`, `OpenSSL 3.0.13`
  - `/home/ec2-user/.local/bin/chromium` (`Google Chrome for Testing 160.0.8195.19`) + `/home/ec2-user/.cache/ms-playwright/chromium-1259` + `ffmpeg-1013`
  - Unprivileged user+network namespace isolation verified live: `unshare -Urn sh -c 'ip link set lo up && ...'` simultaneously bound `127.0.0.1:17340` and `127.0.0.1:17341` and completed loopback connect (`unshare_loopback_17340_and_17341=OK`), isolating `PC-2`'s loopback door tests from the host network stack.

## 4. Preserved `PC-2` security assertions (`V3-2` item 4)

Every `PC-2` assertion in [tasks.md](../tasks.md) remains mandatory and unchanged:
1. Flagged `?door=17341` hosted build (`scripts/build-hosted.mjs`) + enumerated loopback ports `17340–17349`; unflagged build and disallowed ports rejected.
2. Strict `Origin`/`Host` validation (`door.py` `403`, including `https://evil.test`).
3. Authenticated session binding (`503 runtime_identity_mismatch` on credential/actor mismatch per `door.py:674-685`) and App identity fence on replaced Runtime instance (`client.ts:492-515,621-630`).
4. **Wrong-first-target negative case** asserting expected realm / Runtime-instance / actor / project before permitting any edit (no edit reaches an unintended Runtime).
5. CSRF rejection on mutating routes; fresh actor provisioning (`POST /v1/credentials` in separate support roots without copying bearer tokens).
6. Authenticated HTTP `Range` `206`/`416` seeking on a clean browser profile.
7. Tunnel auto-reconnect recovery exercised against **both** the original Runtime instance and a replaced Runtime instance, while laptop Runtime remains live on `17340`.
