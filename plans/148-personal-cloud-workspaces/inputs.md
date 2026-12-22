# Inputs — Personal cloud workspaces

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — On 22 December 2026 Peter requested exploration, a project record, independent reviews and conditional Release 19 placement if sound. He wants whole-workspace backup, selective two-way transfer and direct browser editing on a chosen machine. Next: the [initiative lead](https://github.com/banodoco/astrid-dev/issues/5476) should reconcile findings with the Release 19 Lead and record the precise accepted scope and any material owner decisions.

**Prior art:** The [workspace API](https://github.com/banodoco/astrid-runtime/blob/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896/contract/openapi/workspace-v1.yaml) exposes project records and timeline import. We found no complete project round trip. [Backup](https://github.com/banodoco/astrid-runtime/blob/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896/runtime_protocol/backup.py) consolidates SQLite and checks every managed object. [Adoption](https://github.com/banodoco/astrid-runtime/blob/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896/astrid_runtime/workspace_adopt.py) verifies a realm in a fresh destination. [Issue 817](https://github.com/banodoco/astrid-dev/issues/817) and the [432-clip rehearsal](../77-saving-holds-on-a-heavy-timeline/evidence/2026-11-23-432clip-run5/MANAGER-RESULT.md) show why setup and editor readback both matter. The [Agent journey](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/docs/development/journeys.md) supplies a starting fixture.

**Approach:** Rehearse one personal workspace with existing clients and one writable authority. Compare keeping the same private host, attaching a retained encrypted volume to another compatible host and rebuilding from a private backup. Measure boot, transfer, storage, egress and recovery before selecting defaults. A pack can help stage fixtures, but only Runtime can safely publish a consistent project and its dependencies. Extend existing protocols where evidence requires it. Preserve an option to defer writes until native support.

**Challenge:** Pending — Deep independent [sense check](../../agent/shared/workstreams/sense-check.md) required for cross-repository ownership, creator data and release sequencing. Next: run the planning passes below against pinned revisions, test a simpler alternative and record every disposition before placement.

**Proof and limits:** Use generated projects with shared and unique media, a nested edit, versions, an unselected take, a user preference, a device preference and an unavailable pack. Verify via the real editor and Runtime. Current observations are source review only. No private migration, live AWS trial or performance claim.

**Review rounds:** Planning only, maximum three independent passes under the owner's request. First Opus 5.6, then Codex on the revised candidate. Use a third fresh reviewer best suited to any remaining risk or HOLD. Store reports under `evidence/` with candidate and base SHAs, reviewer identity, ACCEPT or HOLD, numbered findings, blocking status, source, impact, minimum fix and dispositions. Recheck fixes within the cap. Escalate unresolved blockers. Proposed later implementation coverage is RS1 (at most 1) before transfer writes and R (at most 1) on the integrated journey, subject to acceptance before dispatch.

**Run start:** Pending — Planning and review requested. Next: after review, record actual release placement, allowed rows and lane authority. No implementation, new resources, creator uploads or spend authorized by this draft.

## Owner decisions

- **D1 — Release fit.** Prefer a non-gating Release 19 rehearsal where ownership and freeze allow. Evaluate the generation-speed lane for media overlap, the molten-workspace lane for editor overlap, or one dedicated lane if coordination warrants it. If unsafe, name the exact blocker and earliest receiving release. As of 22 Dec 2026, leave placement open pending reviews. No automatic start.
- **D2 — Data and authority.** Recommend an explicit send/return operation with a single editable location and a verified recovery point. Compare with remote-only access and continuous sync. As of 22 Dec 2026, use generated data for planning. Before a live trial resolve host trust, access, key custody, residency, retention, deletion, budget and recovery owner under [Release 22](../../releases/22.md#waiting-on-the-owner).
- **D3 — Unsupported state.** Recommend refusing an incomplete transfer with a precise report and remediation. A deliberately reduced timeline copy must be separately chosen. As of 22 Dec 2026, never silently drop history, change project identity or expose unrelated content.

## Source identities

Inspection baselines on main, 22 Dec 2026. These are independent observations. Before dispatch record the compatible release tuple, donors, changed paths and receiving branches. In particular, [Agent's Runtime pin](https://github.com/banodoco/astrid-agent/blob/4b85af52990e4655ff3bbabf8df1b1ce4559f289/runtime.lock.json) differs from the Runtime main inspected here.

- [astrid-dev](https://github.com/banodoco/astrid-dev/commit/eda2471b04b031643bfa3ce8602ad7701243a93a) `eda2471b04b031643bfa3ce8602ad7701243a93a`
- [astrid-runtime](https://github.com/banodoco/astrid-runtime/commit/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896) `8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896`
- [astrid-app](https://github.com/banodoco/astrid-app/commit/c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c) `c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c`
- [astrid-agent](https://github.com/banodoco/astrid-agent/commit/4b85af52990e4655ff3bbabf8df1b1ce4559f289) `4b85af52990e4655ff3bbabf8df1b1ce4559f289`
- [otto](https://github.com/banodoco/otto/commit/00d4da0c91999884ce32751bfb6c4fc99556a871) `00d4da0c91999884ce32751bfb6c4fc99556a871`

## References

- [Settings store](https://github.com/banodoco/astrid-app/blob/c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c/src/shared/settings/settingsStore.ts) and [identity creation](https://github.com/banodoco/astrid-runtime/blob/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896/astrid_runtime/bootstrap.py). A new actor may not see restored preferences. Classify project, person, browser, machine and secret state. Include external files, extension data, pack versions and grants. Resolve backup authentication separately from the archive and never transfer login material with content.
- [Browser connection](https://github.com/banodoco/astrid-app/blob/c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c/src/integrations/runtime/connection.ts), [gateway](https://github.com/banodoco/astrid-runtime/blob/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896/runtime_protocol/door.py), [range tests](https://github.com/banodoco/astrid-runtime/blob/8ec76ce0b7812fcdd06ea9c0bd37040f74d5a896/tests/test_door_transport.py) and [paired policy](https://github.com/banodoco/astrid-app/blob/c53bbbb7869a61ab17748fb1ad1aa4678dd47c5c/config/vite/pairedRoutePolicy.ts). Origin is selected at boot. Verify commit, events, seeking and uploads before selecting a relay. Compare a new isolated session with live switching. Test wrong-origin and stale-session denial. Keep Runtime private.
- [Otto EC2 driver](https://github.com/banodoco/otto/blob/00d4da0c91999884ce32751bfb6c4fc99556a871/deploy/aws/driver/README.md) resumes hosts and conversations. Confirm storage identity and termination behavior independently. [Otto #646](https://github.com/banodoco/otto/issues/646) documents why a final job upload alone is insufficient.
- Evaluate [private forwarding](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html), [volume placement](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-creating-volume.html) and [conditional object writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html) as provider options. Keep cloud storage choices behind the planned interfaces. A storage condition alone cannot block a stale writer in another Runtime.
