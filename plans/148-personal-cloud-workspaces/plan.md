# Personal cloud workspaces

**Project:** Personal cloud workspaces

**Goal:** A creator can back up an entire Astrid workspace, open one existing project directly in Astrid-app on a chosen replaceable AWS machine alongside an agent, and bring its changes home intact without disturbing other local projects.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 3–4 days for the R19 read-only rehearsal slice (`PC-1`–`PC-3` + `RS1`); later writable cards (`PC-4`–`PC-8` + `R`) sized after `RS1` and R20/R21 placement

**Waiting on:** Pass 1 (Opus 5.6 Deep sense check, currently blocked on fleet `models.yml` registration of `aws/us.anthropic.claude-opus-5-6`), Pass 2 (Codex review), scope acceptance, and conditional Release 19 placement with `#5140`. The R19 rehearsal slice uses synthetic fixtures and `$0` CPU resources only.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [Fully hosted workspace](../../vision/gaps/F-006-fully-hosted-workspace.md) (primary) · [Local files and cloud assist](../../vision/gaps/F-005-local-files-cloud-assist.md) (supporting).

## Outcome and scope

Imagine two films on a laptop (`A` and `B`). Back up the entire workspace privately (integrity-checked and encrypted off-box). Send only film `A` to a disposable, Otto-managed AWS machine running the existing local Astrid Runtime. Open `A` directly in an isolated Astrid-app browser session over a private tunnel to the remote Runtime's loopback door, scrub a shot, adjust its timing, close the tab while an agent finishes a take, reconnect, survive machine replacement by cold-restoring from verified storage, and bring `A` home. Film `B` may have changed locally during the trip; its edits must survive untouched.

Three distinct operations matter, kept strictly separate:

- **Whole-workspace backup and restore** into a clean destination. Current `runtime_protocol/backup.py` provides HMAC-SHA256 integrity on plaintext SQLite + CAS, not encryption, and `workspace_adopt.py` lacks an out-of-band key argument; a project worker must never need access to the full backup.
- **Direct remote open** against one live Runtime via its browser door (`127.0.0.1:<port>`), which already serves HTTP `Range` (`206`/`416`) media streaming and current `/commit` routes (unlike the stale Vite `pairedRoutePolicy.ts`). Use an isolated browser session pointed at a private tunnel to that door rather than live origin switching or a separate media-playback bucket unless measurements prove direct Range streaming inadequate.
- **Single-project send and selective return** with an explicit single-writer custody lease (`local_writable` ↔ `leased_remote`). Transfer missing media by digest (including Plan 80 external/in-place media), keep sibling project `B` inaccessible on the remote host, handle Plan 35 actor-bound settings without copying bearer credentials, and require an explicit creator choice on divergence while preserving both versions.

**Simpler-alternative boundary:** Treat the AWS machine as **disposable compute** from day one (cold-restore from verified encrypted storage rather than blocking on Otto EBS data-volume attachment, which Otto does not implement today). Separate the **R19 read-only rehearsal (`PC-1`–`PC-3` + `RS1`)** — zero product timeline write-path changes, zero hosted Python DB, `$0` CPU, non-gating, stops cleanly at freeze — from later writable transfer/cloud execution (`PC-4`–`PC-8` + `R`). Exclude automatic upload, background multi-master merge, customer accounts, multi-tenant persistence, and any new hosted Python backend (hosted persistence is built once on Rust in Release 22 Plans 105 + 26).

## Existing work and decision

- [Plan 25](../25-cloud-assist-v1/plan.md) keeps DB and durable files strictly local while delegating per-job generation/render; Plan 148 tests relocating one editable project's write authority and consumes Plan 25's execution/spend contracts.
- [Plan 137](../137-predictable-timeline-archives/plan.md) (done in R18) already delivers deterministic `.astrid` archives with streamed digest verification, preview-before-export, opaque extension preservation, and interrupted-write safety (`ARC-6`), while [Plan 132](../132-faster-cloud-takes/plan.md) supplies manifest-first digest-verified transfer. Plan 148 reuses their archive/manifest patterns instead of inventing a new format, extending coverage to full project closure (history, unused takes, generation variants, documents, media relations, external Plan 80 refs) where `.astrid` timeline cuts alone do not reach.
- [Plan 35](../35-one-home-for-user-state/plan.md) owns portable vs local state scoping (`user`, `project`, `timeline`, `draft`, `boot`, `device`), and [Plan 146](../146-deployment-pin-registry-and-dogfood-gate/plan.md) establishes machine-local deployment pins. Plan 148 keeps host/tunnel metadata strictly machine-local and addresses `bootstrap.py`'s random token-derived `actor_id` so restored user preferences are not silently orphaned.
- [Plan 100](../100-language-independent-foundation/plan.md) and [Plan 130](../130-adopt-open-timeline-format/plan.md) keep R19 read-only on timeline formats and reserve R20 for atomic write cutover (`100/102/130`). Plan 148 uses public `workspace.v1` / door APIs only and never adds a Python timeline shim.

## Sequence and readiness

[Tasks](tasks.md) start with a three-card, `$0` CPU, read-only R19 rehearsal (`PC-1` state/pin map and two-film fixture → `PC-2` door/Range direct streaming rehearsal and `PC-3` custody-fencing, actor-rebinding, cold-restore vs disk, and Plan 103 interface spec in parallel → `RS1` independent review stop). Post-`RS1`, core local-to-local backup/adopt (`PC-4`) and two-realm single-project selective transfer/fencing (`PC-6`) are decoupled from AWS/Otto host binding (`PC-5`) so protocol safety is proved on CPU before any live cloud trial.

All three running Release 19 lanes (`molten-workspace`, `timeline-integration`, `generation-speed`) are currently saturated and Plan 147 is a bugfix friction sweep only. After Pass 1 and Pass 2 planning reviews settle, coordinate with the [Release 19 Lead](https://github.com/banodoco/astrid-dev/issues/5140) to place only the non-gating R19 rehearsal (`PC-1`–`PC-3` + `RS1`) in a small dedicated `personal-cloud` lane (or hold `queued` until lane capacity opens), stopping cleanly at freeze. If `RS1` confirms that `PC-6`–`PC-8` require timeline/project write-path changes that conflict with R20 writer ownership (`100/102/130`), route those writable behaviors to [Plan 103](../103-native-workspace-runtime/plan.md) (R21) and [Plan 105](../105-one-local-cloud-runtime/plan.md) / [Plan 26](../26-fully-hosted-v2/plan.md) (R22) rather than building disposable Python persistence. Preserve [release sequencing](../../strategy.md#release-sequencing-and-gating-rules) and never open [Release 22](../../releases/22.md) through this plan.

## Interfaces and handoff

- **Astrid vs Otto division:** **Astrid** owns whole-workspace backup/encryption wrapper, single-project bundle export/import, actor-state rebinding, single-writer custody fencing (`local_writable` ↔ `leased_remote`), Runtime door/HTTP auth, and App target selection. **Otto** owns EC2 machine discovery, start, stop, termination, private port-forwarding/tunnel lifecycle, and fixing `banodoco/otto#646` (H4 PPID-1 orphan daemons, H6 single-op host lease contention). Resuming an Otto job conversation (`--resume-job`) never establishes project identity.
- **Feed [Plan 103](../103-native-workspace-runtime/plan.md) before its freeze (`NR-1`/`RS1`):** deliver six concrete compatibility cases from `PC-3`/`RS1` — (1) single-project transactional snapshot/selective restore without disturbing sibling projects, (2) durable project-level single-writer custody lease (`leased_remote`) blocking stale writers across restarts, (3) authenticated HTTP `Range` private streaming + Plan 80 external media resolution on the object-store interface, (4) Plan 35/146 separation of project, user, machine, and secret state with out-of-band backup key verification, (5) resumable digest-verified handoff/event-replay across interrupted transfers, and (6) host/path-decoupled workspace and actor identity for replaceable compute.
- **Feed [Plan 105](../105-one-local-cloud-runtime/plan.md) and [Plan 26](../26-fully-hosted-v2/plan.md):** hand over the single-writer custody state machine, deployment pin manifest, direct-streaming vs bucket-upload latency/cost measurements, and cold-restore vs retained-volume recovery receipts, explicitly tagging what survives on Rust, what must be re-proved on Rust, and what is discarded.
- Consume accepted Plan 25 execution and result contracts for remote generation/rendering. Leave unsupported paths visible. A private rehearsal cannot qualify hosted accounts, multi-tenant security, or live GPU execution.

## Completion

1. Reopen a verified whole-workspace backup in a clean destination using an out-of-band key and compare both films (`A` and `B`), their histories, media digests, and supported Plan 35 settings; prove a corrupt or wrongly authenticated backup is rejected without altering the source, and verify encryption-at-rest wrapper before any off-box storage.
2. Through a private tunnel to a remote Runtime's browser door (`127.0.0.1:<port>`), prove only `A` is accessible; in an isolated Astrid-app session play and HTTP-`Range`-seek real media, save a `/commit` timeline edit, close the browser, accept an agent result, and reopen at the expected revision; record time to first frame, seek latency, bytes moved, polling-event lag, save acknowledgement, and whether direct streaming avoids a separate playback bucket.
3. Prove stop/resume and cold recovery onto a replacement host without requiring EBS volume attachment; verify refusal of stale local writers while `leased_remote`, wrong workspace/realm identity, and incomplete imports; reconnect after a lost save acknowledgement without duplicating an edit or paid job.
4. Return `A` selectively to the laptop with stable identities, history, shots, unused takes, Plan 35 settings, and editability while proving `B` retains its independently advanced local head; repeat with a one-clip delta accounting for every uploaded object, and exercise divergence and interrupted transfer while keeping the prior good copy intact.
5. Publish exact release-tuple pins, latency/cost receipts, lost-work windows, Plan 103 pre-freeze interface cases, and receiving owners for deferred Rust/cloud work; keep the project open while any required journey remains unproved.
