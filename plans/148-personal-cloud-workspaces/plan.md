# Personal cloud workspaces

**Project:** Personal cloud workspaces

**Goal:** A creator can open one existing Astrid project on a chosen AWS machine, keep editing it with an agent in Astrid-app and bring it home intact while the rest of the workspace stays safe.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** Independent planning reviews, scope acceptance and placement with the Release 19 Lead. The proposed first exercise uses synthetic data and existing CPU resources only.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [Fully hosted workspace](../../vision/gaps/F-006-fully-hosted-workspace.md) (primary) · [Local files and cloud assist](../../vision/gaps/F-005-local-files-cloud-assist.md) (supporting).

## Outcome and scope

Imagine two films on a laptop. Back up the entire workspace privately. Send only film A to an Otto-managed machine. Open A in Astrid-app, scrub a shot and adjust its timing. Close the tab while the agent finishes a take. Reconnect, inspect that take, survive replacement of the machine, then bring the edit home. Film B may have changed locally during the trip. Its edits must survive.

Three distinct operations matter.

- **Back up and restore** the whole workspace into a clean destination. A project worker has no reason to read the full backup.
- **Open remotely** and work against one live Runtime. Show which machine owns the writable project, what has been saved and when the last recoverable copy was verified. The editor and agent use the same commit checks.
- **Send and bring back** one project. Transfer missing media by digest. Verify the destination before handing over writes. A divergent edit needs an explicit choice with both versions retained.

The proposed early deliverable is a repeatable, private rehearsal of that journey and a measured decision about what can ship early. Separate the first remote-open proof from later full project transfer. Preserve the latter as an explicit deliverable if it must move to a later release. Exclude automatic upload, background merging of disconnected edits, customer accounts, multi-tenant operation and a new hosted backend.

## Existing work and decision

[Plan 25](../25-cloud-assist-v1/plan.md) delegates jobs while files stay local. This project tests moving the editable project itself. [Plan 137](../137-predictable-timeline-archives/plan.md) supports sharing a saved cut. That cannot establish project history, unused takes or preferences survived. [Plan 35](../35-one-home-for-user-state/plan.md) owns portable settings. Reuse its classifications.

Use existing Runtime APIs, the browser media path and Otto machine controls. Investigate private direct streaming before requiring a second upload of all assets. Compare a retained working disk with recovery from a verified backup. [Evidence, alternatives and decisions](inputs.md#planning-evidence) distinguish design proposals from commitments.

## Sequence and readiness

[Tasks](tasks.md) start with a two-project fixture, a map of state ownership and a remote-open test against an isolated existing Runtime. Use a disposable single-project fixture for that test. Demonstrate independent full recovery and selective transfer before claiming a round trip. A restored database or healthy process alone proves neither.

Ask the [Release 19 Lead](https://github.com/banodoco/astrid-dev/issues/5140) to place the smallest accepted work that can stop at freeze without blocking release. Compare an existing lane with a dedicated personal-cloud lane. If only a rehearsal fits, name the receiving plan, milestone and owner for each deferred behavior. Preserve [release sequencing](../../strategy.md#release-sequencing-and-gating-rules). No changes to the timeline writer or early launch of [Release 22](../../releases/22.md).

## Interfaces and handoff

- **Astrid** owns project selection, revisions, integrity and the handover of write authority. **Otto** owns machine discovery, start, stop and any reusable volume lifecycle. Pin each revision and record the actual workspace, project and saved head before enabling edits. Resuming a conversation cannot establish project identity.
- Give [Plan 103](../103-native-workspace-runtime/plan.md) compatibility cases for storage, user identity, authorization and reconnect before its interfaces freeze. Give [Plan 105](../105-one-local-cloud-runtime/plan.md) the deployment manifest, single-writer rules and failure tests. Give [Plan 26](../26-fully-hosted-v2/plan.md) the media measurements, recovery evidence and export cases. Track what can be reused, what must be rerun on Rust and what to discard.
- Consume accepted Plan 25 execution and result contracts for generation and rendering. Leave unsupported paths visible. A private trial cannot qualify hosted accounts, production security or live GPU execution.

## Completion

1. Reopen a verified whole backup in isolation and compare both projects, their histories, media digests and supported settings. Reject a corrupt or wrongly authenticated backup without altering the source.
2. On the chosen remote host, prove that only A is accessible. In Astrid-app play and seek real media, save a timeline edit, close the browser, accept an agent result and reopen at the expected revision. Record time to first frame, seek latency, bytes moved, save acknowledgement and recovery time.
3. Stop and resume, then recover onto a replacement host. Refuse stale writers, wrong workspaces and incomplete imports. Reconnect after a lost save acknowledgement without duplicating the edit or a paid job.
4. Return A to the laptop with stable identities, history, shots, unused takes, settings and editability. Check B against its independently advanced local head. Repeat a transfer with one changed clip and account for every uploaded object. Exercise divergence and interrupted transfer. Preserve the prior good copy.
5. Publish the exact versions, costs, limits and failure receipts. Distinguish simulated, privately demonstrated and deferred behavior. The full project stays open while a required journey remains unproved.
