# Personal cloud workspaces

**Project:** Personal cloud workspaces

**Goal:** Give creators a usable, hardened fork-and-return personal cloud workspace (`backup`, `cloud open`, `cloud pull`) on a replaceable Otto AWS machine with encrypted S3 durability and direct loopback streaming (`148a`), plus conditional disposable 540p preview proxies (`148b`) only if real-film playback fails its latency/stall thresholds — while freezing portable interoperability fixtures for Release 21 ([Plan 103](../103-native-workspace-runtime/plan.md)) and Release 22 ([Plans 105](../105-one-local-cloud-runtime/plan.md) and [26](../26-fully-hosted-v2/plan.md)).

**Status:** queued

**Owner:** Unassigned

**Estimate:** 5–7 days for `148a` (`PC-1`–`PC-4`, `RS1`, `PC-6`) on isolated `project/148a-cloud-workspace` branches; +2–3 days only if `148b` (`PC-5`) triggers on benchmark failure

**Waiting on:** Pass 2 Astra verification of this revised `148a`/`148b` pack (applying Owner Rulings `#5476/7952707427` and `#5476/7953749108` plus Pass 2 `P2-1`–`P2-11` codebase-reality fixes) and accountable session/Plan SHA binding in `inputs.md`.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [Fully hosted workspace](../../vision/gaps/F-006-fully-hosted-workspace.md) (primary) · [Local files and cloud assist](../../vision/gaps/F-005-local-files-cloud-assist.md) (supporting).

## Outcome and scope

Imagine two films on a laptop (`A` and `B`). Back up the entire workspace to private encrypted S3 (`backup`). Fork only film `A` to a replaceable Otto-managed AWS machine running the existing Astrid Runtime and open `A` directly in Astrid-app over a private loopback tunnel (`127.0.0.1:17341`) without stopping the laptop's own Runtime (`cloud open`), scrub and edit alongside an agent, checkpoint the fork durably to encrypted S3 before stopping (refusing terminate until SHA-256 verifies), survive AWS box loss via cold restore from S3, and pull `A` home as a fresh sibling project beside the original while `B` advances locally untouched (`cloud pull`).

Per Owner Rulings [`#5476/7952707427`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7952707427) and [`#5476/7953749108`](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7953749108), Plan 148 is split into two non-overlapping tracks:

### `148a` — Parallel isolated track (greenlit now)

- **Branch & release isolation:** Executes simultaneously on isolated `project/148a-cloud-workspace` branches across touched repos. **Zero merges into `release/18/main` or `release/19/main` while R18 ships.** Batch `astrid-dev` record PRs to avoid `docs.yml` shard churn.
- **Thin usable verbs (`<=300` lines max, zero Python CAS store):** Implement `backup`, `cloud open`, and `cloud pull` as thin orchestration verbs over shipped Plan 137 `.astrid` export/import + `runtime_protocol/backup.py` + `door.py:17341` over AWS SSM port-forward (and Tailscale/SSH benchmark arm) + Otto AWS host. Wrap snapshots in a **thin versioned envelope** (`workspace_id`, `snapshot_digest`, `parent_revision`, `format_version`). **No premature Python `cas/sha256/` store** (explicitly superseding `#5476/7952707427`'s Python CAS store: CAS storage internals stay with R21/R22 Rust; `148a` freezes portable interoperability fixtures instead).
- **Fork, never share:** `cloud pull` always imports a verified snapshot into a **fresh pre-created local project identity (`A₂`) beside original `A₀`** preserving lineage (`workspace_id`, `parent_revision`, `snapshot_digest`). It never overwrites or merges `A₀`, never touches sibling project `B`, and rejects divergence only on overwrite/fast-forward. Zero cross-host lease, heartbeat, fencing, or sync daemon (broader `PC-4..PC-8` shared-write custody remains dropped from v1 and reserved for R22 Plan 105).
- **S3 durability & terminate gate:** S3 is the durability line. Checkpoint the remote fork to encrypted S3 at job end and before stop; **block/refuse terminate until the S3 bundle SHA-256 verifies**. Also fix `workspace_adopt.py:46` so restore accepts an external `key`/`key_path`. Paid-job billing is explicitly distinguished from edit checkpoints: unknown provider settlement stops and reconciles per Otto driver README (`L169-172`) and Plan 25 consent/spend receipts rather than claiming exactly-once billing.
- **Mandatory security acceptance gates (required before any real film touches AWS/S3):**
  1. Private S3 bucket + scoped IAM + **SSE-KMS** at minimum (client-side encryption if cloud operators sit outside the trust boundary; keys never colocated with snapshots).
  2. Restrict `?door=17341` strictly to **explicitly enabled hosted builds** (`ASTRID_APP_DIRECT_DOOR_PORT` via `scripts/build-hosted.mjs`, not `hosted-build-origin.mjs`) and **enumerated loopback ports `17340–17349`**.
  3. Strict `Origin`/`Host` enforcement (`door.py` `403`), authenticated session binding (`503 runtime_identity_mismatch` on credential/actor mismatch + App identity fence in `src/integrations/runtime/client.ts` on replaced Runtime instances), CSRF protection, fresh actor provisioning (`POST /v1/credentials` bound to restored `actor_id` without copying bearer tokens), and tunnel auto-reconnect.
- **Mandatory exit tests (`PC-4`):**
  - **(a) Kill-box cold restore:** Kill the AWS box → cold-restore Film `A` from encrypted S3 onto a fresh host with identical timeline head and original media SHA-256 hashes (plus missing-key / corrupted-bundle refusal).
  - **(b) Real-film playback benchmark:** Cold gallery open, 60 s playback across cuts, and 20 random seeks while an agent edits Film `A` — comparing **AWS SSM** vs **Tailscale/SSH** forwarded to `127.0.0.1:17341` vs **hand-made 540p preview proxies** against pre-stated pass thresholds: **seeks `< 500 ms`**, **zero playback stalls**, and **responsive chat**.

### `148b` — Conditional minimal disposable preview proxies (inactive unless benchmark fails)

- **Activation gate:** Activate **ONLY IF** `148a` Exit Test (b) fails its pre-stated thresholds (`seeks >= 500 ms`, any playback stall, or unresponsive chat). If `148a` passes all thresholds, `148b` remains unactivated and preview proxy implementation is deferred to R21 Rust.
- **Conditional scope (when triggered):** Minimal disposable 540p `ffmpeg` preview proxies for remote playback, **original-only final renders**, portable derived-media recipe fixtures for R21 Rust, and a repeat of Exit Test (b) proving the thresholds pass.

## Existing work and decision

- [Plan 137](../137-predictable-timeline-archives/plan.md) (shipped in R18) provides deterministic `.astrid` export (`astrid/sdk/timeline_export.py:406` on Agent `4b85af52`; `:578` on R19 `895d7695`), import (`timeline_import.py:233`, targeting an existing project), and atomic Runtime import (`workspace-v1.yaml:327-333`). `148a` wraps this archive in a thin versioned envelope rather than inventing a Python CAS store.
- [Plan 25](../25-cloud-assist-v1/plan.md) governs remote-job consent, spend, and execution receipts; unknown paid-job settlement stops and reconciles rather than silently retrying on cold restore (`P2-5`).
- [Plan 35](../35-one-home-for-user-state/plan.md) and [Plan 146](../146-deployment-pin-registry-and-dogfood-gate/plan.md) separate portable `project` state, rebindable `user` preferences (`canonical_schema.py:174-185,290-294`), and strictly machine-local `device` settings / deployment pins / bearer credentials.
- [Plan 80](../80-use-media-in-place/plan.md) withdrew external links and keeps all media in managed CAS (`plans/80-use-media-in-place/inputs.md:40-41,90`; `import_media_file` producer sits on `release/19/plan-80` at Agent `4d570387e` per `P2-3`).
- [Plan 100](../100-language-independent-foundation/plan.md) and [Plan 130](../130-adopt-open-timeline-format/plan.md) govern the R19→R20 timeline write cutover; `148a` runs on isolated `project/148a-cloud-workspace` branches with zero merges into `release/18/main` or `release/19/main` while R18 ships.

## Sequence and readiness

[Tasks](tasks.md) run on isolated `project/148a-cloud-workspace` branches: `PC-1` (pin compatible tuple, state map, positive/negative fixtures, frozen versioned envelope schema) → `PC-2` (hardened `?door=17341` + `door.py` + App identity fence + Linux Playwright harness) → `PC-3` (`<=300` LOC thin `backup` / `cloud open` / `cloud pull` verbs, `workspace_adopt.py:46` key passthrough, S3 durability & SHA-256 terminate gate) → `PC-4` (mandatory security gate audit + Exit Test (a) kill-box cold restore + Exit Test (b) real-film playback benchmark) → `PC-5` (conditional `148b` disposable 540p proxies, skipped as no-op if `PC-4` passes thresholds) → `RS1` (independent read-only review, at most 1 round) → `PC-6` (manager handoff: Plan 103 pre-freeze interface PR, interoperability fixtures, owner summary).

## Interfaces and deferred work

- **Astrid vs Otto division:** **Astrid** owns workspace backup/encryption, versioned `.astrid` fork envelopes, actor-state rebinding, Runtime door/HTTP auth + CSRF, and App target/identity fencing. **Otto** owns EC2 machine lifecycle and private tunnel plumbing. Per [`banodoco/otto#646`](https://github.com/banodoco/otto/issues/646), H6 (single-op host lease) is a documented boundary and H4 (daemon reap after job exit) is a host-service design constraint — so the remote workspace Runtime runs as its own host service outside Otto agent jobs.
- **Portable interoperability artifacts handed into [Plan 103](../103-native-workspace-runtime/inputs.md) (`NR-1`) in `PC-6`:**
  1. Frozen versioned-envelope schema (`workspace_id`, `snapshot_digest`, `parent_revision`, `format_version`) and positive/negative interoperability fixtures (plus derived-media recipe fixtures if `148b` activates).
  2. Five pre-freeze conformance cases: (1) selective single-project snapshot/restore preserving sibling `B` untouched with missing-object refusal; (2) conditional custody epoch hook (for Plan 105 if a future lease is adopted); (3) authenticated HTTP `Range` (`206`/`416`) streaming parity extending `tests/test_door_transport.py:371-400`; (4) external backup key verification & Plan 35/146 state separation; (5) replay, recovery, and paid-job settlement witness / explicit stop-and-reconcile boundary.

### Deferred implementation & receiving owners (outside Plan 148)

| Deferred capability | Receiving owner / release | Notes |
| --- | --- | --- |
| Rust CAS storage internals, single-project transactional snapshot/restore & storage/object/auth/replay interfaces | [Plan 103](../103-native-workspace-runtime/plan.md) (Release 21) | Receives `148a`'s frozen versioned-envelope fixtures and five pre-freeze conformance cases in `PC-6`; `148a` adds zero Python CAS store |
| Preview proxy engine (when `148a` benchmark passes thresholds) | Release 21 Rust | `148b` activates only on `PC-4` benchmark failure; otherwise deferred cleanly to R21 Rust |
| Single-writer custody lease, cross-host fencing/heartbeat & sync daemon (`PC-4..PC-8` shared-write scope) | [Plan 105](../105-one-local-cloud-runtime/plan.md) (Release 22) | Explicitly dropped from v1 fork-and-return (`#5476/7952707427`); reserved custody seam (`releases/22.md:57`) |
| Hosted multi-tenant export, managed key custody & hosted persistence | [Plan 26](../26-fully-hosted-v2/plan.md) (Release 22) | Reserved export seam (`releases/22.md:57`), gated on R22's owner decisions |
| Remote Runtime host service outside Otto agent jobs & SSM/Tailscale tunnel lifecycle | Otto core (`banodoco/otto#646` H4/H6 boundary) | Consumed as host-service boundary; no EBS attach prerequisite |

## Completion

1. Pin a compatible four-repo baseline on isolated `project/148a-cloud-workspace` branches (zero merges into `release/18/main` or `release/19/main` while R18 ships), freeze the thin versioned envelope schema (`workspace_id`, `snapshot_digest`, `parent_revision`, `format_version`) with zero Python CAS store, and publish positive (`A₀` + `B`) and isolated negative refusal fixtures (`PC-1`).
2. Harden `door.py` and the hosted App `?door=` path (`scripts/build-hosted.mjs`, enumerated loopback ports `17340–17349`, strict `Origin`/`Host` `403`, `503 runtime_identity_mismatch`, App identity fence, CSRF protection, fresh actor provisioning, tunnel auto-reconnect) and prove it on Linux with Playwright while the laptop Runtime stays live on `17340` (`PC-2`).
3. Ship `<=300` lines max of thin `backup`, `cloud open`, and `cloud pull` verbs over shipped Plan 137 `.astrid` + `runtime_protocol/backup.py` (plus `workspace_adopt.py:46` external-key passthrough), enforcing fork-only return into fresh sibling `A₂` (never overwriting `A₀` or touching `B`) and blocking AWS terminate until encrypted S3 checkpoint SHA-256 verifies (`PC-3`).
4. Pass all mandatory security acceptance gates before real films, pass **Exit Test (a)** (kill AWS box → cold-restore Film `A` from encrypted S3 with identical timeline head and original media hashes), and complete **Exit Test (b)** (real-film playback benchmark across SSM vs Tailscale/SSH forwarded to `127.0.0.1:17341` vs hand-made 540p proxies against `seeks < 500 ms`, zero playback stalls, responsive chat) with an explicit `148b` trigger verdict (`PC-4`).
5. Execute conditional `148b` (`PC-5`: disposable 540p `ffmpeg` preview proxies, original-only final renders, portable derived-media recipe fixtures, repeat Exit Test (b)) **only if** `PC-4` fails thresholds; otherwise record `PC-5` skipped and defer proxies to R21 Rust.
6. Pass independent read-only `RS1` review (at most 1 round) and complete manager handoff (`PC-6`) landing the Plan 103 pre-freeze interface inputs + frozen interoperability fixtures PR (batched to avoid `docs.yml` shard churn) and owner benchmark summary.
