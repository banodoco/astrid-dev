# Step 0 Source Trace & Programme-Fit Audit — Plan 148

**Author:** `astrid-initiative-lead` (`i-0f2ef7ee60661fde4`, `gcp/google/gemini-4-neon`)
**Date:** 2026-12-22
**Baseline:** `banodoco/astrid-dev@eda2471b04b031643bfa3ce8602ad7701243a93a` · initial PR `#5563` candidate `47fbfde28f3c887d1bbaee8df75c836e792bd258`
**Product baselines audited:** `astrid-runtime@8ec76ce0` (plus `release/19/main` `889a4159` and Agent lock pin `759fa41e`), `astrid-app@c53bbbb7`, `astrid-agent@4b85af52`, `otto@00d4da0c` (local `878aa558` + `banodoco/otto#646`).

---

## 1. Six Load-Bearing Source Findings Reshaping Initial Draft (`47fbfde2`)

1. **Runtime backup is HMAC-authenticated plaintext, not encrypted, and cross-host adopt lacks an external key parameter:**
   - `astrid-runtime@8ec76ce` `runtime_protocol/backup.py:134-235, 671-786`: uses SQLite online backup API (`store.conn.backup`), strips `history_guards`, rejects WAL/SHM sidecars (`L387-405`), copies `cas/sha256/*`, writes `cas-manifest.json` + `manifest.json` (`format_version=2`), and authenticates with **HMAC-SHA256 only** (`key_path` defaults to `store.root/.operator-backup-key`). `realm.sqlite3` and `cas/sha256/*` are plaintext on disk.
   - `astrid_runtime/workspace_adopt.py:42`: calls `_verify_backup_pinned(root, ..., older_schema=True)` **without** passing an out-of-band `key`/`key_path`, so cross-host adoption fails unless the exact source `key_path` recorded in `manifest.json` exists on the adopting machine. `workspace_adopt.py` is whole-realm only, requires a 4 GiB disk floor (`L253-256`), refuses non-empty catalogs (`L222-225`), and refuses live sources (`OwnerBusyError`).
2. **Zero single-project export/import and zero cross-host write-authority fencing exist today:**
   - `contract/openapi/workspace-v1.yaml:43-59, 334-341` has whole-realm `/v1/backup`, `/v1/restore`, `/v1/export` (all denied on `door.py:165` and `pairedRoutePolicy.ts:18`) plus timeline-only `POST /v1/projects/{project_id}/timelines/import`.
   - `structured_export` (`backup.py:891-931`) has no `project_id` filter, no CAS payload, no importer, and omits timelines, `timeline_commit_history`, `parent_composition_revisions`, `user_app_state`, and `user_preferences`.
   - Shared CAS (`canonical_schema.py:67-75`) is realm-global by digest (`project_objects(project_id, digest, relation)`). Single-project extraction requires transitive closure across `project_objects`, `generation_variants`, `project_documents`, `shot_text_bindings`, `timeline_commit_history`, `parent_composition_revisions`, and `media_relations` without leaking `B`-only records.
   - Locking is strictly single-host (`owner.lock`, optimistic `expected_version`/`base_publication_id`, 30 s worker leases in `journey.py:72`). S3 conditional writes alone cannot stop a stale local Runtime from committing edits.
3. **Actor-bound settings silently disappear on a fresh host:**
   - `astrid_runtime/bootstrap.py:568-585` mints a random `token = secrets.token_hex(32)` and derives `actor_id = "astrid-" + sha256(token)[:24]` in `<support>/credentials/astrid.json` (outside the realm, never in backups).
   - `canonical_schema.py:166-176, 257-261` keys `user_preferences`, `user_app_state`, and `project_selections` by `actor_id`, and `workspace-v1.yaml:120-153` binds ownership strictly to bearer identity. Adopting a realm on a new host without copying credentials makes restored user settings invisible (`null`/version `0`).
4. **Private direct HTTP `Range` streaming ALREADY works on `door.py`; `pairedRoutePolicy.ts` is stale:**
   - `runtime_protocol/door.py` (`DEFAULT_DOOR_PORT=17340`) already supports `GET/HEAD /v1/objects/:` with `Range`/`If-Range`/`206`/`416`/`ETag`/`Content-Range`/`Cache-Control: private, max-age=31536000, immutable` (`tests/test_door_transport.py:357-394`), server-side bearer injection (`L579-603`), exact `Host == 127.0.0.1:<port>` + `Origin` enforcement (`L510-539`), and current `/commit` + `/verified-head` + `/acp` routes (`L194-235`).
   - `astrid-app@c53bbbb` `config/vite/pairedRoutePolicy.ts:55-88` is stale (missing `POST .../timelines`, `POST .../commit`, `GET .../commits`, `GET .../verified-head`, `GET .../media-selection*`; still lists retired `410` `composition-revisions`). `/v1/events` (`workspace-v1.yaml:776-779`) is cursor HTTP polling (`?from=latest`), not SSE. `connection.ts:55-73` sets `VITE_RUNTIME_ORIGIN` once at boot (no live switching), and `client.ts:95-101` fences on `(realmId, runtimeInstanceId)`.
5. **Otto EC2 driver lacks EBS volume lifecycle and SSM port forwarding today, and `banodoco/otto#646` has open Runtime-host bugs:**
   - `otto/deploy/aws/driver/README.md` exposes 12 Lambda lifecycle actions (`list`, `launch`, `start`, `stop`, `terminate`, `status`, `ready`, `extend`, `run`, `messages`, `outputs`, `result`) plus local `reconcile-branch`. Zero EBS create/attach/detach/AZ/retain support and zero SSM `StartSession` port forwarding exist in `deploy/aws/`. `--resume-job` restores chat transcript only, never project identity.
   - `banodoco/otto#646` (open) documents H4 (PPID-1 orphaned Astrid daemons `runtime_protocol start` + `generic_host run` surviving job exit), H6 (single-op-per-host exclusive lease `DedicationRefused`), and H8 (SSM IAM boundaries).
6. **Release-tuple pin drift across repos:**
   - `astrid-agent@4b85af5` and `astrid-agent@release/19/main` both pin `astrid-runtime@759fa41ed83e8004abd610966379a6e942902c29`; `astrid-runtime@release/19/main` is `889a4159bb84699a6be51a7e886291446d3bb938`; PR `#5563` inspected `astrid-runtime@main` (`8ec76ce0`). All file and test paths cited in PR `#5563` were verified to exist (`astrid/core/dev/journey.py` is a CLI merge gate; pytest plumbing lives in `tests/journeys/`).

---

## 2. Simpler Alternative Adopted in Revised PR `#5563`

| Dimension | Initial draft (`47fbfde2`) | Revised simpler alternative |
| --- | --- | --- |
| Remote open & media streaming | Compare paired Vite routes vs isolated startup; explore media bucket | Tunnel remote `door.py` (`127.0.0.1:<port>`) directly to isolated App session; drop stale `pairedRoutePolicy.ts` and live origin switching; prove existing HTTP `Range` `206` streaming first (no playback bucket unless measurements fail) |
| Host persistence & replacement | Require Otto EBS volume attach/detach (`PC-5`) before project move (`PC-6`) | Make AWS host **disposable compute** (cold-restore from encrypted private storage); zero Otto EBS prerequisite; compare retained disk only as a measured later optimization |
| Critical path | `PC-1 → PC-2∥PC-3 → RS1 → PC-4∥PC-5 → PC-6 → PC-7 → PC-8 → PC-9 → R` | `PC-1 → PC-2∥PC-3 → RS1 → PC-4∥PC-5∥PC-6 → PC-7 → PC-8 → R` — decouples local two-realm project transfer/fencing (`PC-6`) from AWS/Otto (`PC-5`) so core safety is proved at `$0` CPU |
| R19/R20/R21/R22 boundary | Proposed `PC-1`–`PC-3` in R19, leaving writable Python scope ambiguous | R19 strictly read-only (`PC-1`–`PC-3` + `RS1`, zero product write-path edits); `RS1` explicitly decides whether `PC-6`–`PC-8` stay post-R20 or route into Plan 103 (R21 Rust) / Plan 105 (R22) |

---

## 3. Programme-Fit Matrix (Plans `25/26/35/80/100/103/105/130/132/137/146/147` & R18–R22)

| Plan / Release | Status | Reuse / Interface Seam | Boundary / Non-Overlap |
| --- | --- | --- | --- |
| **25** (R18 `portable-generation`) | active | `remote_step.py`, `PodOps`, `open_render`, spend-consent & local/cloud roundtrip tests | Local DB only (`25/plan.md:45`); 148 consumes 25's job contracts, does not replace 25 |
| **35** (R18 `fixes`) | active (24/32) | `settingsStore.ts`, `/v1/app-state/user/{key}`, `project_documents`, state-scope taxonomy | Reuse scope split; never copy machine bootstrap or credentials across hosts |
| **80** (R19 `generation-speed`) | active (`$0` CPU GO) | Content-derived keys, placeable handles, in-place external media refs | 148 must explicitly handle external media outside CAS (manifest + digest or direct stream) |
| **100** (R19→R20 `timeline-integration`) | active (`NF-1..3+RS1` done) | `workspace.v1` OpenAPI, generated clients, opaque revisions, receipts, events | Use public contracts only; Move C keeps layouts App-local; respect R20 `NF-4` gate |
| **130** (R19→R20 `timeline-integration`) | active (`AOT-5` merged) | Read-only R19 boundary; R20 atomic write cutover | Zero timeline schema edits or Python `TimelineConfig` shims in R19 (`releases/19.md:94`) |
| **132** (R19 `generation-speed`) | active (GPU-held) | Manifest-first fetch, per-file sha256 verification, `not_fetched`, `reuse_inputs` | Reuse transfer verification semantics for project bundle send/return |
| **137** (R18 `timeline-fit`) | **DONE** (`#4651`) | Deterministic `.astrid` ZIP, preview-before-export, streamed digest verify, `ARC-6` | Primary archive building block; extend to full project closure rather than inventing a second format |
| **146** (R19 `generation-speed`) | active (`DP-3` GO) | `resolve_runtime_data_root()/deployments` pin registry, `build_commitment` self-check | Keep Otto-EC2 target/tunnel pins strictly machine-local, never inside portable archives |
| **147** (R19 friction sweep) | queued (`#5557`/`#5562`) | Non-gating `$0` CPU R19 sweep pattern | Bugfix sweep only (`docs/project-format.md:3`); not a home for Plan 148 |
| **103** (R21 `native-rust-runtime`) | queued (80–180d) | Target Rust workspace runtime; 4 pre-freeze interfaces (`releases/21.md:27,64`) | Receives 6 concrete interface cases from `PC-3`/`RS1` before freeze |
| **105** & **26** (R22 `cloud-activation`) | queued | Single-writer local/cloud deployment (`105`) + multi-tenant hosted Astrid (`26`) | Hard ruling (`releases/22.md:62`): hosted persistence built ONCE on Rust; never open R22 or pre-empt 26's 4 owner gates |

---

## 4. Six Concrete Pre-Freeze Interface Cases Fed Into Plan 103 (`NR-1`/`RS1`)

1. **Single-project transactional snapshot & selective restore:** export one project's full closure (documents, timeline revisions, generation variants, receipts, CAS + Plan 80 external media manifest) and idempotently re-import into the same project ID without disturbing sibling projects.
2. **Durable single-writer custody lease (`leased_remote`):** persist project-level checkout state (`lease_id`, target `realm_id`, `base_head`) in transactional storage so local Runtime refuses mutating commits (barring explicit break-glass reclaim) across restarts.
3. **Authenticated HTTP `Range` streaming on the object-store interface:** digest-verified byte-range reads + Plan 80 external-media resolution so direct browser playback works without mandatory duplicate bucket uploads.
4. **Scoped state separation & out-of-band backup authentication:** clean separation of portable `project` state, rebindable `user` preferences (decoupled from per-host bearer token `actor_id`), machine-local bootstrap/Plan 146 pins, non-transferred secrets, and external-key backup verification.
5. **Resumable handoff & idempotent event-replay:** content-addressed manifest push/pull + replayable commit/event cursors so interrupted transfer or replacement-host recovery never corrupts either side or duplicates edits/jobs.
6. **Host- and path-decoupled workspace/actor identity:** bind workspace, project, and auth grants to stable logical IDs rather than hostname, IP, or filesystem paths so disposable compute replacement is seamless.

---

## 5. R19 Lane Capacity Snapshot (2026-12-22 05:08Z)

- `molten-workspace` (`#5141`): **saturated** (Plan 24 `R` round 1 HOLD with 28 blocking findings; Plans 41/78 held).
- `timeline-integration` (`#4076`): **critical path gating R20** (`130 AOT-4`, `75 FS-1 → 102 TE-1`, `86`, `76`).
- `generation-speed` (`#5142`): **saturated** (6 active plans: `54`, `55`, `37`, `80`, `146`, `132`).
- **Recommendation (after Pass 1 & Pass 2 ACCEPT):** place only `PC-1`–`PC-3` + `RS1` (`$0` CPU, read-only, non-gating, stops cleanly at freeze) in a small dedicated `personal-cloud` R19 lane coordinated with `#5140`, or hold `queued` until one running lane drains.
