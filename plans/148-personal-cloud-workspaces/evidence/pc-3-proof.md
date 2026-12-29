# Plan 148a — PC-3 Proof Receipt

- **Date:** 2026-12-29
- **Card:** `PC-3` (route `X`) — Thin `backup`, `cloud open`, `cloud pull` verbs (`<=300` LOC), `HostService` boundary, and S3 durability/terminate gate
- **Accountable manager:** `astrid-148a-manager` (board [#6398](https://github.com/banodoco/astrid-dev/issues/6398), hosted on idle Release 20 Lead EC2 capacity `i-018c5d1b1bf64e3c0` while `i-02872fef4cbfadba9` stays stopped per Owner [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197))
- **Authority:** Owner rulings [#5476/8107943419](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) and [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197); Chairman ruling [RM#22/8165268216](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8165268216) and `otto-lead` ruling [otto#174/8165505819](https://github.com/banodoco/otto/issues/174#issuecomment-8165505819) confirming `banodoco/otto#646` (non-job AWS host-service / loopback tunnel / termination hook) is explicitly deferred for Release 20 and directing Astrid-side local `HostService` binding for `PC-3`.
- **Branch isolation invariant:** **Zero merges into any release branch** (`release/18/*`, `release/19/*`, `release/20/*`), zero AWS/S3 calls, zero machine launch, zero real films, zero spend.

## Exact pushed product commits (`project/148a-cloud-workspace`)

| Repository | Branch | Base on isolated branch | Pushed SHA | Files changed |
| --- | --- | --- | --- | --- |
| `banodoco/astrid-agent` | `project/148a-cloud-workspace` | `afc4bfe068031dae1952dda79e4236b500410ac0` (`PC-3a`) | `c656decb354f56f211e8f1d93d922533578c362e` (`4fa91609` + `a26b1366` + `c656decb`) | `astrid/sdk/cloud_workspace.py` (**299 LOC `<=300`**, `ruff` clean), `tests/sdk/test_cloud_workspace.py` |
| `banodoco/astrid-runtime` | `project/148a-cloud-workspace` | `4d84f0fcd9e23c4a4142578cdc1492201bb405ed` (`PC-3a`) | `ba7441dc6ac0458e00b2e3a6d806473b812d7c20` (`PC-2` + `PC-3a`) | Hardened browser door (`17340–17349` whitelist, `403`/`415` Origin/Host/CSRF guards) + `workspace_adopt.py:46` external `key`/`key_path` passthrough |

## Contract invariants verified

1. **Thin-verb size & zero Python CAS store:** `wc -l astrid/sdk/cloud_workspace.py` = **299** (`<=300` max); `ruff check astrid/sdk/cloud_workspace.py tests/sdk/test_cloud_workspace.py` → `All checks passed!`; zero Python `cas/sha256/` store, zero cross-host lease/heartbeat/fencing/sync daemon.
2. **Astrid consumer `HostService` boundary & loopback door gate:** `HostService` Protocol (`open_tunnel`, `terminate`) + `validate_door_url(url, port)` enforces enumerated loopback ports `17340–17349` (`http://127.0.0.1:<port>`), rejecting out-of-range/bool/non-loopback URLs with `invalid_door_url`; `cloud_open(..., host_service=..., door_port=17341)` validates the tunnel URL before any export or upload (`store.objects == {}` on refusal).
3. **Zero-CAS-object empty-directory `pack_directory()` fix (carried from [PC-3a proof](pc-3a-proof.md)):** `pack_directory()` preserves empty directories (`cas/sha256/`), verified end-to-end against real `astrid-runtime@ba7441dc6ac0` `RealmStore` → `create_backup` → `pack_directory` → `restore_workspace_backup` → `adopt_workspace(key_path=retained_key)` plus wrong-key and missing-key refusals.
4. **S3 durability, `V2-4` stale-head race & Plan 25 paid-job settlement boundary (`terminate_fork`):**
   - `pending_paid_jobs` non-empty → refused with `unsettled_paid_job` before `host_service.terminate` is called (Plan 25 stop-and-reconcile boundary).
   - Stale checkpoint (`R1` uploaded while `live_head` is `R2`) → refused with `stale_checkpoint_head` before `host_service.terminate` is called (`host.terminations == []`).
   - Fenced (`fence`) + flushed (`flush`) `R2` checkpoint with `snapshot_head == live_head` → `terminate_fork` authorizes and invokes `host_service.terminate`.
5. **Live dual-Runtime (`17340` + `17341`) `A0 -> A1 -> A2` fork, `B` isolation, and `SIGKILL` cold restore:**
   - Simultaneous live Runtimes on `17340` (laptop holding Film `A0` + Film `B`) and `17341` (clean remote), both with hardened door `door_origin=https://astrid.test` (`200` on valid `Origin`, `403` on `https://evil.test`).
   - `cloud_open` forks `A0 -> A1` onto `17341` (`host.tunnels == [17341]`, `door_url == "http://127.0.0.1:17341"`), while `B`-only CAS digests never reach remote `17341`.
   - Local Film `B` advances independently on `17340` while remote `A1` advances `R1` → `R2` (ingesting `R2_ONLY`) on `17341`.
   - `cloud_pull` imports `R2` into fresh local sibling `A2` on `17340` (refusing `overwrite=True` and `target_project_id=a0` with `fork_overwrite_refused`), leaving `A0` at its original head and `B` at its locally-advanced head untouched, with `R2_ONLY` bytes verified in laptop CAS.
   - Real `remote.kill()` (`SIGKILL`, unannounced mid-edit/host loss) followed by cold `cloud_pull` into a fresh third Runtime restores the full media closure and exact SHA-256 bytes (`PLATE`, `VOICE`, `R2_ONLY`) in the cold realm's CAS (bounded loss window: uncommitted edits after the last verified S3 checkpoint; no per-keystroke uploads).

## Focused proof receipts (host `i-018c5d1b1bf64e3c0`)

1. **Agent thin verbs + live dual-Runtime integration suite (`astrid-agent@c656decb354f` + `astrid-runtime@ba7441dc6ac0`):**
   ```sh
   ASTRID_RUNTIME_CHECKOUT=/tmp/work-148a/astrid-runtime \
     /tmp/work-148a/astrid-agent.env/venv/bin/pytest -q -m "" tests/sdk/test_cloud_workspace.py
   ```
   - Result: **13 passed in 51.78s** (0 failed, 0 skipped, 0 deselected): 11 unit tests (including `test_validate_door_url_accepts_only_the_enumerated_loopback_ports`, `test_cloud_open_validates_the_host_service_door_before_it_exports_or_uploads`, `test_terminate_fork_settles_paid_jobs_and_requires_the_live_head_before_stopping_the_host`) + 2 real-Runtime `@pytest.mark.integration` tests (`test_pack_directory_keeps_empty_directories_so_a_zero_object_realm_backup_restores`, `test_live_dual_runtime_cloud_open_fork_terminate_and_sigkill_cold_restore`).
   - `ruff check astrid/sdk/cloud_workspace.py tests/sdk/test_cloud_workspace.py` → `All checks passed!`.
   - `wc -l astrid/sdk/cloud_workspace.py` → **299** (`<=300`).
2. **Runtime external-key adopt suite (`astrid-runtime@ba7441dc6ac0`):**
   - `tests/test_workspace_adopt.py` → **36 passed** (0 failed; carried alongside `PC-3a` 69/69 and `PC-2` 85/85 door suite).
3. **Plan 137 `.astrid` export/import regression:**
   - Carried from [PC-3a proof](pc-3a-proof.md) (`test_timeline_export.py` 40/0, `test_timeline_import.py` 22/0; `timeline_export.py` and `timeline_import.py` unchanged since `afc4bfe06803`).

## Claims left (for `PC-4`, `owner_only`)

- **Real AWS host-service / tunnel / termination provider (`banodoco/otto#646`):** explicitly deferred for Release 20 per Chairman [RM#22/8165268216](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8165268216) and `otto-lead` [otto#174/8165505819](https://github.com/banodoco/otto/issues/174#issuecomment-8165505819); `PC-3` binds Astrid's local `HostService` consumer side.
- **Real S3/SSE-KMS/IAM bucket, disposable AWS box, real films, spend, and Exit Tests (a)/(b) under fixed `V3-3` numeric benchmark protocol:** remain strictly `owner_only` in `PC-4`.
