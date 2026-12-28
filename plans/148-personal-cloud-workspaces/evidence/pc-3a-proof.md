# Plan 148a — PC-3a Proof Receipt

- **Date:** 2026-12-28
- **Card:** `PC-3a` (route `X`) — isolated synthetic thin verbs (`backup`, `cloud open`, `cloud pull`) + `workspace_adopt.py:46` external-key passthrough
- **Accountable manager:** `astrid-148a-manager` (board [#6398](https://github.com/banodoco/astrid-dev/issues/6398), hosted on idle Release 20 Lead EC2 capacity `i-018c5d1b1bf64e3c0` while `i-02872fef4cbfadba9` stays stopped per Owner [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197))
- **Authority:** Owner rulings [#5476/8107943419](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8107943419) and [#5476/8110790197](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8110790197); Pass-3 `V3-1` & pre-`PC-3a` `V3-4` cleared in merged [#6402](https://github.com/banodoco/astrid-dev/pull/6402) (`68b0623d8e0b924f3f632f68495c0aac715c8681`, `run check-start 148` exit `0`).
- **Branch isolation invariant:** **Zero merges into any release branch** (`release/18/*`, `release/19/*`, `release/20/*`), zero `door.py`/`client.ts` edits, zero machine launch, zero real films, zero spend.

## Exact pushed product commits (`project/148a-cloud-workspace`)

| Repository | Branch | Base (`release/19/main`) | Pushed SHA | Files changed |
| --- | --- | --- | --- | --- |
| `banodoco/astrid-runtime` | `project/148a-cloud-workspace` | `7bc42ec217d418ed53341909b9172c4e6f201110` | `4d84f0fcd9e23c4a4142578cdc1492201bb405ed` | `astrid_runtime/workspace_adopt.py`, `astrid_runtime/cli.py`, `tests/test_workspace_adopt.py` (`+187/-7`) |
| `banodoco/astrid-agent` | `project/148a-cloud-workspace` | `9d44f3f966510bc28e8a208890cc88f17e39d05b` | `afc4bfe068031dae1952dda79e4236b500410ac0` | `astrid/sdk/cloud_workspace.py` (**298 LOC `<=300`**), `tests/sdk/test_cloud_workspace.py` (`+855/-0`) |

## Contract invariants verified (independent read-only audit + direct runs)

- **Thin-verb size & no Python CAS store:** `wc -l astrid/sdk/cloud_workspace.py` = **298** (`<=300` max); zero `cas/sha256` store, zero cross-host lease/heartbeat/fencing/sync daemon (`checkpoint_fork` takes local `fence_writes`/`flush` callbacks only).
- **Zero `door.py` / `client.ts` conflict:** Neither `runtime_protocol/door.py` nor `src/integrations/runtime/client.ts` was touched.
- **All 5 `PC-1` negative refusals & fork/durability invariants covered:** `tests/sdk/test_cloud_workspace.py` proves `A0 -> A1 -> A2` sibling fork preserving `A0` & lineage (`fork_id`, `parent_revision`, `source_project_id`), `B` untouched (`B`-only digests excluded from `A0` closure), fake-S3 `missing_object` refusal, `V2-2` client-side AES-256-GCM encryption + refusal when absent (`missing_required_client_encryption`), `V2-4` stale-checkpoint terminate refusal (`stale_checkpoint_head`), and `V3-5` whole-workspace `A+B` backup/restore into a separate recovery root with fresh actor provisioning and `device`/`machine`/`secrets` excluded.
- **External backup key propagation (`workspace_adopt.py:46`):** `_pinned_backup_source` and `adopt_workspace` propagate external `key`/`key_path` (plus `cli.py` `--key-path`), succeeding with the retained non-colocated external key and refusing wrong or missing key.

## Focused proof receipts

1. **Runtime (`astrid-runtime@4d84f0fcd9e2`):**
   - `uv run --extra test pytest -q tests/test_workspace_adopt.py tests/test_workspace_copy.py` → **69 passed** (0 failed).
2. **Agent thin verbs (`astrid-agent@afc4bfe06803`):**
   - `bash scripts/worker-env/agent-pytest.sh -q tests/sdk/test_cloud_workspace.py` → **8 passed in 34.86s** (0 failed).
3. **Agent Plan 137 `.astrid` export/import regression (`astrid-agent@afc4bfe06803`):**
   - `bash scripts/worker-env/agent-pytest.sh -q tests/sdk/test_timeline_export.py` → **40 passed, 1 deselected (`[integration]`) in 172.53s** (0 failed).
   - `bash scripts/worker-env/agent-pytest.sh -q tests/sdk/test_timeline_import.py` → **22 passed, 1 deselected (`[integration]`) in 108.80s** (0 failed).
4. **Cross-repo patched-Runtime `adopt_workspace` join (`astrid-agent@afc4bfe06803` + `astrid-runtime@4d84f0fcd9e2`):**
   - Real `RealmStore` (`film-a` + `film-b` + CAS object `fe43c88134fa497f`) backed up via `create_backup(..., key_path=...)` with original key unlinked (non-colocated retained key), packed & client-side AEAD encrypted via `cloud_workspace.backup()`, and restored via `cloud_workspace.restore_workspace_backup()` → patched `adopt_workspace(..., key_path=retained_key_path)`:
     - Valid retained external HMAC key: restored `[('film-a', 'Film A'), ('film-b', 'Film B')]` and CAS media bytes identically (`actor-fresh`, `excluded_state_classes=['device', 'machine', 'secrets']`).
     - Wrong external HMAC key: refused (`WorkspaceAdoptError: backup authentication key does not match manifest realm`).
     - Missing external HMAC key: refused (`WorkspaceAdoptError: backup authentication key is unavailable`).
     - Wrong client-side AEAD key: refused before adoption (`CloudWorkspaceError: invalid_encryption_key`).

## Claims left (for `PC-2`, `PC-3`, `PC-4`)

- **Integrated `cloud open` over hardened `?door=17341` + Otto host-service boundary (`banodoco/otto#646`):** deferred to `PC-2` (held on `banodoco/astrid-app#568` + `V3-2`) and `PC-3`.
- **Zero-CAS-object empty-directory edge case in `pack_directory()`:** during cross-repo testing, a freshly initialized realm with 0 CAS objects produced an empty `cas/sha256/` directory that `pack_directory()` omitted (`path.is_file()` filter), causing `_verify_cas_manifest` to fail on a 0-object realm (realms with `>=1` CAS object pass). Address in `PC-3` by preserving empty directories in `pack_directory()`.
- **Real S3/KMS/IAM, disposable AWS host, real films, and Exit Tests (a)/(b):** remain strictly `owner_only` in `PC-4` (+ `V3-3` fixed benchmark protocol).
- **Linux Playwright venue (`V3-2` pre-check on `i-018c5d1b1bf64e3c0`):** confirmed `node v22.24.0`, `npm`/`npx`, `/home/ec2-user/.local/bin/chromium`, `openssl`, and `unshare -r -n` (`OK`) are available locally for `PC-2` once `astrid-app#568` lands.
