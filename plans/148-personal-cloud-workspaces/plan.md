# Personal cloud workspaces

**Project:** Personal cloud workspaces

**Goal:** Measure and specify how a creator can back up an entire Astrid workspace, open one existing project directly in Astrid-app on a chosen replaceable AWS machine alongside an agent, and bring its changes home intact without disturbing other local projects — feeding exact evidence and pre-freeze interface cases into Release 21 ([Plan 103](../103-native-workspace-runtime/plan.md)) and Release 22 ([Plans 105](../105-one-local-cloud-runtime/plan.md) and [26](../26-fully-hosted-v2/plan.md)).

**Status:** queued

**Owner:** Unassigned

**Estimate:** 3–4 days for the bounded exploration (`PC-1`, `PC-2`, `PC-3a`, `PC-3b`, `RS1`), ending at `RS1` plus the landed Plan 103 handoff

**Waiting on:** Pass 2 (Codex `aws/us.openai.gpt-6.3-astra` review on the revised head after [Pass 1 Opus 5.6 HOLD dispositions](evidence/pass-1-dispositions.md)), scope acceptance, and owner decisions `D1`–`D3`. All cards use synthetic fixtures and `$0` CPU resources with zero product code edits.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [Fully hosted workspace](../../vision/gaps/F-006-fully-hosted-workspace.md) (primary) · [Local files and cloud assist](../../vision/gaps/F-005-local-files-cloud-assist.md) (supporting).

## Outcome and scope

Imagine two films on a laptop (`A` and `B`). Back up the entire workspace privately (integrity-checked and encrypted off-box). Send only film `A` to a disposable, Otto-managed AWS machine running the existing local Astrid Runtime. Open `A` directly in an isolated Astrid-app browser session over a private tunnel to the remote Runtime's loopback door without stopping the laptop's own Runtime, scrub and edit a shot, survive machine replacement by cold-restoring from verified storage, and bring `A` home while `B` keeps advancing locally untouched.

This plan is a **bounded exploration (`PC-1`–`PC-3b` + `RS1`)**, not a parallel Python cloud-delivery track. It makes **no product code changes**, writes only to disposable fixtures, is **not R19 qualification evidence**, and **ends at `RS1` plus a landed Plan 103 handoff**. All writable implementation stays with the reserved R21/R22 owners so hosted persistence and custody are built once on Rust (`releases/21.md:60`, `releases/22.md:57,61`):

- **Direct remote open & simulated streaming (`PC-2`):** Rehearse the existing `door.py` HTTP `Range` (`206`/`416`) media path and `/commit` over a shaped private tunnel on a non-default door port (`17341`, matching local forward `17341`, hosted App build via `ASTRID_APP_DIRECT_DOOR_PORT=17341` on a configured HTTPS origin) while the laptop Runtime stays live on `17340`. Label the streaming timing `"simulated"` and note that a replaceable machine still needs a durable off-host backup (direct streaming can avoid a second *playback* bucket, not the recovery copy).
- **Measured `.astrid` fork-and-return baseline (`PC-3a`):** Compare the lease-free **fork-and-return** option (send a copy of `A` to a clean remote realm that never holds `B`, return `A` beside the original via shipped Plan 137 `.astrid` export/import) against a single-writer custody lease (`local_writable` ↔ `leased_remote`), listing every asset, history, setting, and identity loss before justifying any lease machinery.
- **Recovery interleavings, actor rebinding & Plan 103 cases (`PC-3b`):** Trace all nine failure/concurrency interleavings (including pre-lease backup restore, acknowledged `/commit` before checkpoint, paid job admitted before checkpoint, and replacement while old host is only unreachable), verify whether minting a fresh bearer token bound to a restored `actor_id` (`bootstrap.py:594-602`) avoids new identity machinery, and deliver five testable pre-freeze interface cases into Plan 103.

## Existing work and decision

- [Plan 25](../25-cloud-assist-v1/plan.md) keeps DB and durable files strictly local while delegating per-job generation/render; remote execution consumes Plan 25's consent, spend, and result contracts.
- [Plan 137](../137-predictable-timeline-archives/plan.md) (done in R18) ships deterministic `.astrid` export (`astrid/sdk/timeline_export.py:406`), import (`astrid/sdk/timeline_import.py:233`), atomic Runtime import (`workspace-v1.yaml:327-333`), streamed digest verification, and interrupted-write safety. `PC-3a` measures exactly what `.astrid` carries and drops before any new transfer format is proposed.
- [Plan 35](../35-one-home-for-user-state/plan.md) defines portable vs local state scoping (`user`, `project`, `timeline`, `draft`, `boot`, `device`), and [Plan 146](../146-deployment-pin-registry-and-dogfood-gate/plan.md) keeps deployment pins strictly machine-local.
- [Plan 80](../80-use-media-in-place/plan.md) withdrew external links and keeps no source path after import (`plans/80-use-media-in-place/inputs.md:40-41,90`; `canonical_schema.py:70-73`): all media sits inside the managed CAS store, so fixtures test managed Plan 80 imports plus one missing-object refusal case.
- [Plan 100](../100-language-independent-foundation/plan.md) and [Plan 130](../130-adopt-open-timeline-format/plan.md) keep R19 read-only on timeline formats and reserve R20 for atomic write cutover; Plan 148 touches zero product code and adds no Python shim.

## Sequence and readiness

[Tasks](tasks.md) run `PC-1` (pin compatible R19 tuple, map state ownership, build synthetic two-film fixture) → `PC-2`, `PC-3a`, and `PC-3b` in parallel → `RS1` (independent review + landed Plan 103 inputs PR).

All three running Release 19 lanes (`molten-workspace`, `timeline-integration`, `generation-speed`) are currently saturated, and Plan 147 is a bugfix sweep only. A dedicated lane is not justified for four small exploration cards and one review (`agent/roles/leader/lane-orchestrators.md`); hold Plan 148 **`queued`** until an existing R19 lane has room, then admit `PC-1`–`PC-3b` + `RS1` as non-gating guest rows stopping cleanly at freeze.

## Interfaces and deferred work

- **Astrid vs Otto division:** **Astrid** owns workspace backup/encryption, project bundle transfer, actor-state rebinding, custody policy, Runtime door/HTTP auth, and App target selection. **Otto** owns EC2 machine lifecycle and private tunnel plumbing. Per `banodoco/otto#646`, H6 (single-op host lease) is a documented design boundary (not a bug to wait on), and H4 reaps child daemons after job exit — so any future remote workspace Runtime must run as its own host service outside Otto agent jobs.
- **Five pre-freeze interface cases landed into [Plan 103](../103-native-workspace-runtime/inputs.md) (`NR-1`) as part of `RS1`:**
  1. **Single-project transactional snapshot & selective restore** preserving sibling `B`'s rows and head untouched (managed CAS + missing-object refusal).
  2. **Storage hook for optional project custody epoch** (out-of-DB epoch check if D2 keeps a lease; custody policy itself belongs to Plan 105).
  3. **Authenticated HTTP `Range` (`206`/`416`) streaming parity** extending `tests/test_door_transport.py:371-400`.
  4. **Out-of-band backup key verification & Plan 35/146 state separation** (portable `project`, rebindable `user`, machine-local `device`/Plan 146 pins, non-transferred secrets).
  5. **Resumable handoff, event-replay & host-independent workspace/`actor_id` identity**, including durability of checkpoints before paid-job admission (`F5`).

### Deferred implementation & receiving owners (outside Plan 148)

| Deferred capability | Receiving owner / release | Notes |
| --- | --- | --- |
| Pass external `key`/`key_path` in `workspace_adopt.py:46` | Standalone `astrid-runtime` issue + `tests/test_workspace_adopt.py` | Independent of `RS1`; no reason to block behind custody design |
| Single-project snapshot/restore & storage/object/auth/replay interfaces | [Plan 103](../103-native-workspace-runtime/plan.md) (Release 21) | Receives Plan 148's five pre-freeze cases at `RS1` |
| Runtime placement, single-writer custody (if chosen over fork-and-return) & checkpoint/paid-job fence | [Plan 105](../105-one-local-cloud-runtime/plan.md) (Release 22) | Reserved custody seam (`releases/22.md:57`) |
| Hosted export, multi-tenant persistence, encryption key custody & live cloud trials | [Plan 26](../26-fully-hosted-v2/plan.md) (Release 22) | Reserved export seam (`releases/22.md:57`), gated on R22's four owner decisions |
| Remote Runtime host service outside Otto agent jobs & SSM port forwarding | Otto core (`banodoco/otto#646` H4 boundary + private tunnel) | Design within H6 single-op lease; no EBS attach prerequisite |

## Completion

1. Pin one compatible R19 four-repo release tuple, map all workspace state under Plans 35 and 146, and publish the deterministic two-film (`A` + `B`) synthetic fixture (`PC-1`).
2. Rehearse direct remote open and HTTP `Range` streaming on a non-default door port (`17341`, HTTPS origin, shaped `80 ms`/`25 Mbps` link, `10 Mbps` synthetic clip, pre-stated TTFF/seek thresholds) while keeping the laptop Runtime live on `17340`; publish `"simulated"` latency/seek/egress receipts and off-host recovery-backup bounds (`PC-2`).
3. Measure a real two-realm `.astrid` round trip of `A` (with `B` untouched) listing every asset, history, setting, and identity lost by lease-free fork-and-return (`PC-3a`).
4. Complete the nine-interleaving recovery table (including pre-lease backup restore, acked `/commit` before checkpoint, paid job before checkpoint, and unreachable-host split-brain), test separate `actor_id` token rebinding (`bootstrap.py:594-602`), and specify five concrete Plan 103 interface cases with inputs, expected results, and failing examples (`PC-3b`).
5. Pass independent `RS1` review and land the Plan 103 pre-freeze interface handoff PR into `plans/103-native-workspace-runtime/inputs.md` (`NR-1`), plus file the standalone `workspace_adopt.py:46` Runtime issue (`RS1`).
