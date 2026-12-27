# NA-1 — Read-only installation, update and OS ownership inventory (UNMERGED PRE-STAGE DRAFT)

[Task index](../tasks.md) · [Plan](../plan.md) · [Inputs](../inputs.md) · [Plan 100 architecture](../../100-language-independent-foundation/architecture.md) · [Plan 100 NF-3](../../100-language-independent-foundation/evidence/nf-3.md) · [Release 20](../../../releases/20.md) · [Lane brief](../../../releases/20/briefs/rust-timeline-cutover.md)

> **UNMERGED PRE-STAGE DRAFT — RELEASE READINESS UNCHANGED.**
> Authored at `$0` existing seat capacity by `release-20-lead` (`i-018c5d1b1bf64e3c0`) strictly under the owner's narrow written pre-stage exception ([`#5819/8107945316`](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8107945316) and [`#5819/8115889513`](https://github.com/banodoco/astrid-dev/issues/5819#issuecomment-8115889513), 27 Dec 2026).
> - **Authorized here:** read-only source inventory of installation, update and OS ownership paths across App, Agent, Runtime, Pinokio and prior plans.
> - **Explicitly NOT authorized:** zero product code, zero fixture edits, zero release-branch writes, zero merge, zero added capacity, zero change to Gate 0, `releases/20.md` Draft status, or `plans/101-native-astrid-application/tasks.md` (`NA-1` stays `[ ]` until Release 20 opens and normal acceptance runs).

**Row:** `101 NA-1` (route `N`). **Inventory owner:** `release-20-lead` (`i-018c5d1b1bf64e3c0`) for this pre-stage read-only inventory; hands off to `rust-timeline-cutover-orchestrator` once Release 20 opens after Gate 0 and owner launch.

---

## 0. Verified source tuple (read-only GitHub API inspection, 2026-12-27)

All paths, sizes and blob SHAs below were inspected read-only via `gh api` against live `banodoco/*` refs on 2026-12-27. No product checkout was modified and no product test was executed.

| Repository | Ref inspected | Commit SHA | Notable finding |
| --- | --- | --- | --- |
| `banodoco/astrid-app` | `release/18/main` | `0e1c9370721f1e6af183d425b7bd72c14b44e0b8` | `public/install-manifest.json` (`3eae7cf053`, 6,315 B) pins `release=18`, `version="0.1.2"`, `agent=db6f9b35`, `runtime=ee56b544` (`schema_digest=sha256:d21fd2df…`). |
| `banodoco/astrid-app` | `release/19/main` | `b7fa213cb64d38eb43a1f31ccff4374ebee96806` | `public/install-manifest.json` (`55be799389`, 6,296 B) still pins `release=17`, `version="0.1.1"`, `agent=cf76129e`, `runtime=e0213fc2` (`schema_digest=sha256:86801699…`). `public/install` (`ea31b6ddce`) and `public/install.ps1` (`60f63e0a55`) match R18 byte-for-byte. |
| `banodoco/astrid-agent` | `release/18/main` | `db6f9b3532d120a35468609df3f115cf074de4bb` | Full `astrid/installer/` directory (34 modules + `_tls_truststore/` + `omp/`). |
| `banodoco/astrid-agent` | `release/19/main` | `320ae643afb172ee8527bf2c3005d544dedea810` | `astrid/installer/` is **byte-identical** to `release/18/main` (0 blob diffs). |
| `banodoco/astrid-runtime` | `release/18/main` | `ee56b544d1cee829fd08758c72971372826c29fa` | Runtime bootstrap, custody broker, workspace lifecycle and portability layer. |
| `banodoco/astrid-runtime` | `release/19/main` | `ed90b107f197e0e9757413ea7167524d1b852e4e` | `astrid_runtime/{bootstrap,cli,custody_broker,operator_upgrade,runtime_boundary,update,workspace,workspace_adopt,workspace_copy}.py` + `docs/profile-services.md` (`8c67b4029c`) + `docs/runtime-portability-testing.md` (`7312b9ed7f`). |
| `banodoco/astrid-pinokio` | `main` | `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb` | `pinokio.js` (`b661bff8eb`, v8.0.0) + 16 scripts under `pinokio/` + `pinokio/platforms/`. |
| `banodoco/astrid-dev` | `main` | `cd122efe` | Records base for this unmerged draft. |

**Live drift caught in `public/install-manifest.json`:** `release/18/main` already advances `public/install-manifest.json` to Release 18 (`0.1.2`, Runtime `schema_digest=sha256:d21fd2df…`), whereas `release/19/main` still carries the Release 17 manifest (`0.1.1`, `sha256:86801699…`). This confirms the existing Release 20 lane-brief hold: `NA-2`/`NA-3` cannot touch `public/install`, `public/install-manifest.json` or `scripts/dev-local-workspace.mjs` until Release 18 `fixes` publishes and Release 19 reconciles the served manifest.

---

## 1. Exact installation, update and launch call flows

### 1.1 Fresh install (POSIX and Windows)

1. **Bootstrap entry (`astrid-app`):**
   - POSIX (`Darwin` / `Linux`): `public/install` (`ea31b6ddce`, 6,302 B; `public/install.sh` `d8b02a7270` is a 162 B shim). Pins `UV_VERSION=0.11.32` and `PYTHON_VERSION=3.11.13`. Sets `umask 077`, chooses `$HOME/.local/share/astrid/bootstrap` (macOS) or `${XDG_DATA_HOME:-$HOME/.local/share}/astrid/bootstrap` (Linux), logs to `~/Library/Logs/Astrid Runtime/install.log` (macOS) or `${XDG_STATE_HOME:-$HOME/.local/state}/astrid-runtime/logs/install.log` (Linux), traps `INT` so the foreground installer finishes rollback on first Ctrl+C.
   - Windows (PowerShell 5.1+): `public/install.ps1` (`60f63e0a55`, 18,682 B). Same `0.11.32` / `3.11.13` pins, installs under `%LOCALAPPDATA%\Astrid Installer\bootstrap`, logs under `%LOCALAPPDATA%\Astrid Runtime\logs\install.log`, creates private directories via `AstridInstallerDirectoryV1` enforcing a protected owner/SYSTEM DACL (`O:${Sid}D:P(A;OICI;FA;;;${Sid})(A;OICI;FA;;;SY)`) and rejecting reparse points.
2. **Manifest fetch & pin check:** Fetches `https://astrid.haus/install-manifest.json` (or `--manifest <path>`), verifies `pins["tools"]["uv"]["version"] == "0.11.32"` and `pins["tools"]["python"]["version"] == "3.11.13"`, validates 40-hex SHAs for `agent`/`runtime`, installs `uv` into `$bootstrap/uv` and Python `3.11.13` into `$bootstrap/python`, and hands off immediately to `astrid.installer` (header comment: *"This only resolves manifest pins and hands off; the package owns every step."*).
3. **Install transaction (`astrid-agent` `astrid/installer/`):**
   - `cli.py` (`78d71a88c1`) → `core.py` (`cd85f5700e`, install transactions; delegates workspace identity, migration and backups to Runtime) + `backend.py` (`bb78c353dc`) + `installation.py` (`05a5c3bd39`, single active-root resolver).
   - `service.py` (`21e7a764dd`, 1,518 L): registers OS login service (launchd on macOS, systemd user unit on Linux, Windows Task Scheduler via `windows_task_admission.py` + `windows_task_identity.py`).
   - `launcher.py` (`ef8d68a77e`): installs stable terminal shims and manages owned user `PATH` entries.
   - `default_packs.py` (`44f84fed53`), `boundary_registration.py` (`867604527a`), `adoption_receipt.py` (`e39a3b8f64`), `boot_restore.py` (`924c25a0f3`), `outcome.py` (`00e6e78d67`).

### 1.2 Hosted/backend self-update ("Update now")

1. **Update job orchestration (`astrid-agent`):** `astrid/installer/update_job.py` (`e667cd2996`, 2,588 L) + `update_job_platform.py` (`3f496d3e87`) prepare, accept, execute and report one selected F1 update job. `fetch_update_inputs` is explicitly documented as the single future verified-fetch integration hook; local byte digests bind selection to consumption.
2. **Stopped-update lock custody:** `astrid/installer/custody.py` (`00e0752c39`) acquires the kernel lock once and shares custody across foreground activation (specifically designed so Windows byte-lock non-transferability across Node does not break custody). `r0_stop.py` (`b662a1e168`) and `boundary_handoff.py` (`160cf16f06`) coordinate clean stop and boundary handoff.
3. **Runtime upgrade & workspace migration (`astrid-runtime`):** `astrid_runtime/update.py` (`1721fbe245`), `operator_upgrade.py` (`8462525aaa`), `workspace_adopt.py` (`80d6b1e1f1`), `workspace_copy.py` (`e4ada2d0db`), `relocation.py` (`b43695b2a6`) and `task_clear.py` (`7b183d119f`) own workspace identity, backup/migration, busy-task refusal and safe rollback.
4. **Service reactivation:** `service.py` restarts the OS-managed Runtime service and verifies readiness; failure rolls back to the prior selected version.

### 1.3 Fully-local App launch and update

1. **Local App launcher (`astrid-app`):** `scripts/dev-local-workspace.mjs` (`5289febde8`, 53,064 B) + `scripts/dev-local-workspace-options.mjs` (`b5ef8540e6`) + `scripts/local-update-backend.mjs` + `scripts/astrid-local-connector.ts` (`141b11875d`). Owns the local App source checkout and Vite/editor process.
2. **Coordinated update seam (`astrid-agent`):** `astrid/installer/local_update.py` (`ed35a32b59`, 818 L) exposes a JSON-lines `HookClient` protocol: the local launcher owns the App checkout and editor process, while `local_update.py` owns the installed Runtime transaction and asks the launcher to execute bounded App steps. `scripts/installer/local-update-canary.mjs` (`b9459b19f9`) tests this seam.

### 1.4 External-manager ownership (Pinokio)

1. **Pinokio entry (`banodoco/astrid-pinokio`):** `pinokio.js` (`b661bff8eb`, v8.0.0) renders the menu based on `pinokio/lib.js` (`a2393096c8`) install mode (`backend` vs `local`), door health (`probeDoor`), and supervisor ownership (`hasOwnedSupervisor`).
2. **Install & start:** `pinokio/install.js` (`5a1d7660f4`) ensures the door port is free, creates the program dir, invokes `app.bootstrapScript('install', undefined, false, true)` and saves mode `backend` (`install-local.js` / `add-local.js` handle `local`). `pinokio/start.js` (`5116ecd1e0`) runs `app.sessionStep('serve', mode)` as a Pinokio-owned daemon (`pinokio/session.mjs`, `lifecycle.mjs`).
3. **Update (preserves Pinokio ownership):** `pinokio/update.js` (`7f48e38b76`) first recovers any pending transaction (`hasPendingUpdate` → `recoverPendingUpdate` before changing launcher/editor inputs); for `local` mode calls `updateLocal` then restarts `start.js`; for `backend` mode runs `preflightStop` (C2 staging before C1 stop fence), pulls launcher, and invokes bootstrap. On the Agent side, `astrid/installer/app_update.py` (`6aa3189c3e`, 632 L) implements the Pinokio adapter over the shared installer transaction, enforcing Pinokio's root lock (`pinokio/installer-lock.py`), refusing older served releases with Pinokio-specific action guidance, and preserving Pinokio's external startup ownership (never registering a competing OS autostart unit).

### 1.5 Runtime bootstrap, custody and profile services

1. **Runtime process & custody (`astrid-runtime`):** `astrid_runtime/bootstrap.py` (`fa20347a94`, 160,751 B), `custody_broker.py` (`d0d186e054`, 153,454 B), `runtime_boundary.py` (`747b5d7c5d`, 87,539 B), `identity.py` (`4891705870`), `selected_source.py` (`f7e7ba08d6`).
2. **Profile services (`docs/profile-services.md`, `8c67b4029c`):** The active source profile optionally points `service_declaration` to one agent-owned JSON file (`version: 1`, matching `contract/schemas/services.json`). Runtime executes argv arrays directly (no shell), substituting only whole tokens `{python}`, `{source_checkout}`, `{support_root}`, `{realm_root}`, `{realm_id}`, `{runtime_endpoint}` from the linked `runtime_environment`. Missing or invalid declarations fail closed at startup; Runtime **never** scans for installations or imports Agent code directly.
3. **Managed lifecycle callback:** `astrid/installer/runtime_lifecycle.py` (`bbdfadead0`, 151 L) is invoked by neutral Runtime only with already-validated `source_checkout` and `data_root`; returning `None` means neither root names a managed installation.

---

## 2. One owner per resource matrix

Plan 101's core invariant is **one canonical owner per resource**: delegate initially where safe, transfer ownership once after parity, and delete duplicate paths rather than keeping two managers.

| Resource / concern | Current owner (verified at pin) | Plan 101 disposition (`NA-2..NA-5`) | Prohibited duplication |
| --- | --- | --- | --- |
| Release manifest & served pins | `astrid-app/public/install-manifest.json` + `scripts/installer/{pin,release-guard,served-manifest}.mjs` (Plan 31) | **Consume & extend** once R18 `fixes` publishes; one manifest identifies App, Runtime, Agent and tools | No second version/manifest file |
| Python/Node-free bootstrapper | `astrid-app/public/install` & `public/install.ps1` (shell/PS + `uv 0.11.32` + `python 3.11.13`) | **Replace after parity (`NA-2`, `NA-5`)** with signed/verified Rust bootstrap/controller using `uv`/managed packages | No new package manager; no bundled CUDA stack |
| Active installation root resolver | `astrid-agent/astrid/installer/installation.py` (single resolver for `program_root`, `data_root`, service label) | **Delegate then transfer once (`NA-4`)** to single native controller | No second root/selection file |
| Install & update transactions / rollback | `astrid-agent/astrid/installer/{core,backend,update_job,update_job_platform,boot_restore}.py` | **Delegate then transfer once (`NA-4`)**; preserve F1 verified-fetch hook and journal recovery | No parallel transaction journal |
| Stopped-update kernel lock custody | `astrid-agent/astrid/installer/custody.py` + `r0_stop.py` + `boundary_handoff.py` | **Preserve semantics in native controller (`NA-4`)** (especially Windows byte-lock & busy-task refusal) | No lock bypass or duplicate-owner launch |
| OS login service / autostart (macOS launchd, Linux systemd user, Windows Task Scheduler) | `astrid-agent/astrid/installer/{service,windows_task_admission,windows_task_identity}.py` | **Transfer once (`NA-4`)**; respect active-task refusal and external-manager exclusion | Never register OS service on a Pinokio-owned install |
| User terminal shims & `PATH` | `astrid-agent/astrid/installer/launcher.py` | **Transfer once (`NA-4`)** to native CLI/shim entry point | No unowned `PATH` mutation |
| Workspace identity, DB, migration, backups & adoption | `astrid-runtime/astrid_runtime/{workspace,workspace_adopt,workspace_copy,update,operator_upgrade,relocation,task_clear}.py` | **Retain in Runtime** (never accessed directly by bootstrap/controller or desktop shell) | Zero direct DB access from controller/installer |
| Process custody & native OS handles | `astrid-runtime/runtime_protocol/{dirfd,linux_process_binding,darwin_process_binding,windows_handoff,windows_worker_bootstrap,windows_security,custody_admit.c}` + `astrid_runtime/custody_broker.py` (Plan 38, `NF-3` §3.2) | **Retain & consume via Plan 100 contract**; preserve pidfd/audit-token/Win32-handle/reparse-point/DACL invariants | No path/PID reacquisition; no ad-hoc shell process kill |
| Managed profile services (e.g. chat/agent daemons) | `astrid-runtime/docs/profile-services.md` (`service_declaration` v1) + `astrid/installer/runtime_lifecycle.py` | **Retain declarative seam**; native controller writes `runtime_environment` + `service_declaration` without Runtime scanning Agent | Runtime never scans installs or imports Agent |
| Static React frontend serving & local/dev launcher | `astrid-app/scripts/dev-local-workspace.mjs` + `local-update-backend.mjs` + `astrid/installer/local_update.py` | **Serve compiled static React natively (`NA-3`)** with no production Node server; preserve opt-in Vite/HMR & Plan 41/47 pack builds | No second React codebase; no production Node server for static UI |
| External-manager installs (Pinokio) | `banodoco/astrid-pinokio` (`pinokio.js`, `pinokio/*`) + `astrid-agent/astrid/installer/app_update.py` | **Preserve exclusive Pinokio ownership** via attach/delegate; explicit refusal of unconsented takeover | Never overwrite Pinokio startup, locks or update flow |
| ComfyUI discovery & managed GPU environment setup | Plans 93 & 94 (existing ComfyUI Desktop discovery + consented resumable setup) | **Consume as qualified**; native bootstrap must not invent a separate environment setup path | No hidden GPU downloads or parallel ComfyUI installer |

---

## 3. Reconciliation of prior plans and Plan 100 boundaries

| Prior plan | Status on `main` | What it already owns / proved | How Plan 101 reuses it (no parallel work) |
| --- | --- | --- | --- |
| [Plan 09](../../09-install-and-update-confidence/plan.md) | active (`core-orchestrator`) | Linux/Windows/Apple Silicon install, update, rollback & uninstall journeys | Reuse its installed three-OS journey matrix and rollback checks in `NA-5`. |
| [Plan 29](../../29-update-and-release/plan.md) | **done** (closed 28 Nov 2026) | Single update path ("Update now" or Pinokio Update), shared activation lock, Pinokio migration journal & busy-fence proofs | Retain its Pinokio ownership tests (`test_installer_app_update.py`, `test_installer_activation_lock.py`, `test_installer_busy_fence.py`) as non-regression gates. |
| [Plan 30](../../30-update-everywhere/plan.md) | active (`fixes-orchestrator`) | Update truthfulness across remaining setups (both installed halves, old-systemd probe, local update) | Consume its settled update-direction and local-update truthfulness semantics; do not fork `local_update.py`. |
| [Plan 31](../../31-releases-from-astrid-dev/plan.md) | active (`dependable-orchestrator`) | Immutable release records, semantic-version display, generated manifest/bootstrap cutover | Consume the one served `install-manifest.json` contract (`public/install-manifest.json`). |
| [Plan 38](../../38-one-process-identity/plan.md) | active (`fixes-orchestrator`) | Single process identity, peer custody, signalling & source closure in `runtime_protocol` with one-implementation guards | Never duplicate process identity/custody in the Rust controller; consume Runtime's single custody contract. |
| [Plan 62](../../62-one-manifest-one-stack/plan.md) | queued | One manifest per isolated local stack, retained-profile guard | Keep manifest schema compatible with isolated dev/local stack switching. |
| [Plan 93](../../93-comfyui-desktop-and-existing-environments/plan.md) | active (`dependable-orchestrator`) | Existing ComfyUI / ComfyUI Desktop discovery and honest readiness reporting | Reuse ComfyUI discovery; no takeover of user-managed ComfyUI installs. |
| [Plan 94](../../94-dependable-environment-setup-and-recovery/plan.md) | active (`core-orchestrator`) | Consented, resumable managed ComfyUI/environment setup and recovery | Delegate managed environment provisioning to Plan 94's qualified flow. |
| [Plan 100 (`NF-3` RS1.10)](../../100-language-independent-foundation/evidence/nf-3.md) | active (`timeline-integration-orchestrator`, R19 `NF-1..3` / R20 `NF-4..R`) | Explicitly audits installer imports of `runtime_protocol.platform` (`astrid/installer/{cli,core,launcher,service}.py` using `process_identity`, `private_directory`, `durable_replace`, `lock_file`) and `L-30` single-installer retention | `NA-4` ownership transfer depends on Plan 100's lifecycle boundary (`NF-4`/`NF-5`) and must preserve the declared platform contract without introducing private imports. |
| [Plan 80 (input in `101/inputs.md`)](../inputs.md#owner-decisions) | recorded input | Desktop shell must pass real dropped file/folder paths + file identity to Runtime's clone import route (IP-4) and stream on refusal | Include dropped-path capability in `NA-3` desktop shell comparison (owner decision D2). |

---

## 4. Test inventory (verified paths at inspected refs)

- **App (`banodoco/astrid-app`):** `scripts/installer/bootstrap.test.mjs`, `bootstrap-powershell.test.mjs`, `manifest.test.mjs`, `release.test.mjs`, `local-update-canary.test.mjs`; `scripts/dev-local-workspace.test.mjs`.
- **Agent (`banodoco/astrid-agent`):** `tests/test_installer_activation_lock.py`, `test_installer_app_update.py`, `test_installer_autostart.py`, `test_installer_busy_fence.py`, `test_installer_cli_recovery.py`, `test_installer_current.py` (evidenced in Plan 29 CI ledgers; full selector list to be re-inventoried on the Release 20 cut tuple).
- **Runtime (`banodoco/astrid-runtime`):** `test_portable_lifecycle.py`, `test_runtime_upgrade.py`, `test_workspace_adopt.py`, `test_linux_service_launch.py`, `test_darwin_service_l9.py` (per `plans/101-native-astrid-application/tasks.md` and `NF-3` RS1.6).
- **Pinokio (`banodoco/astrid-pinokio`):** `tests/` directory (present at `1e4c1e77`, not executed here).

---

## 5. Remaining dependencies and unavailable inputs

1. **Gate 0 — Release 19 publication (hard gate, unchanged):** No Release 20 branch, implementation or task acceptance starts before Release 19 publishes (`100 NF-1..3`, `130 AOT-1..5`, `102 TE-1`).
2. **Release 18 `fixes` publication of installation files (blocks `NA-2`/`NA-3`):** `public/install`, `public/install-manifest.json` (currently diverged: R18 `0.1.2` vs R19 `0.1.1`), and `scripts/dev-local-workspace.mjs` remain owned by Release 18 `fixes` until published and reconciled into the R20 base.
3. **Plan 100 lifecycle boundary (`NF-4`/`NF-5`, blocks `RS1`/`NA-4`):** Decoupling private `runtime_protocol` imports and finalizing the lifecycle/custody contract (`NF-3` RS1.10).
4. **Unavailable hardware/OS inputs on this Linux EC2 host (`i-018c5d1b1bf64e3c0`):** Real macOS (launchd + kernel audit-token custody) and Windows 11 (PowerShell 5.1 DACL/reparse bootstrap, Task Scheduler admission/identity, Win32 handle/Job Object custody, ComfyUI Desktop) hosts were **not** contacted and remain unverified live; `NF-3` RS1.6 likewise marks macOS/Windows custody cells unverified on Linux.
5. **Open owner decisions (`plans/101-native-astrid-application/inputs.md`):** D1 (OS/architecture matrix, channels, signing/notarization), D2 (desktop shell choice after `NA-3` media/webview + Plan 80 dropped-path spike), D3 (installation custody/adoption boundary and rollback eligibility), plus independent scope review and Release 20 launch go.
