# Release 21 · Draft qualification bar

[Release](../21.md) · [Qualification procedure](../../agent/shared/workstreams/release-qualification.md#the-bar) · [Source comparison](evidence/scoping/preparation.md#source-comparison)

**Draft. No candidate has qualified.** The independent Qualifier owns the coverage map, evidence and verdict. At opening create the qualification plan from the template, link its `checks.md` and assign a job, fixture, repo, OS, evidence location and owner to each row. This page sets the proposed bar.

## Baseline and freeze

R18 is the published reference at inspection. At freeze read the served install manifest again and pin the **actual published predecessor** (expected R20) and frozen candidate by App, Agent, Runtime, dependency, installer and artifact hashes. Include the browser build, service configuration and provider policy where applicable. Log hashed fixtures, timing, workflow/run IDs, outcome by test ID and redacted receipts. Any changed input reopens affected rows and their dependents.

In Phase 0 rehearse the tooling and venue with disposable data. In Phase 1 run the full frozen matrix, timing-sensitive journeys twice on identical inputs and the installed update harness twice, one at a time. Leave time for one repair and a complete affected rerun. No interim result counts toward the frozen verdict.

## Tier 1

| Claim | Journey | Required witness |
| --- | --- | --- |
| Regression | Compare whole runs by test ID in every touched repository on Linux, Windows and macOS. | Zero new failures or missing coverage. Follow the [OS job list](../../agent/shared/workstreams/release-qualification.md#os-coverage-of-the-tier-1-bar) and extend it for new native or hosted paths. Skipped and cancelled runs leave the cell unqualified. |
| Interoperability | Make a real Agent edit and open it in the installed App. Reopen after interruption. | Same project, revision, media and visible edit. No lost work, leaked data, new default transfer or unapproved charge. |
| Installed update | Install the served product, save, update, save again, force worker health failure and verify automatic rollback. Reopen, edit on the old Runtime and re-update separately. | [Harness receipts](../../agent/shared/workstreams/release-qualification.md#install-and-update-harness) show restored identities, comparable projection, old edit, final projection, cleanup and lifecycle gate. Record platform limits. |
| N1 · 103 | Start the native service with no Python, Node, Agent or editor. Open, edit, save, reopen and export. Cancel and settle admitted work, kill a tool independently, then restart. | Compare head, media hashes, undo, events, lease and receipt with NF-5 and the kernel corpus. Refuse unauthorized scopes, stale writes and duplicate settlement. Show only one writer remains after retirement. |
| N2 · 103 | On realistic copies interrupt backup, switch and restore. Test active work, old schema and damaged bytes. | Reopen the last accepted head. Prove exact identities, exclusive custody, rollback eligibility and no second writer. Record crash boundary, performance and memory on each supported OS. |
| N3 · 103 → 105/26 | Hand off versioned tenant transaction, object, permission and replay examples to the R22 consumers. | Isolate two tenants. Reject cross-tenant access, stale epochs, changed digests and revoked replay. Resume a cursor without duplicate effects. Pin four accepted contracts before freeze. |
| N4 · 104 | Interrupt a real authorized provider after admission, lose the reply, restart the service and resume with a second authorized adapter. Continue another edit. | See one checkpoint, effect and receipt in App and ACP. Expiry, revoked grants and replay cannot recover private state or charge twice. Include CPU and an approved real path. |
| N5 · 18 | Discover, dry-run, commit and undo a project pack through CLI, Python and MCP. Generate a contact sheet from exact frames. | Run A4 against joined 103. Show no import on list, no dry-run writes, one commit, exact undo and frame hashes. Disjoint change at batch acceptance returns `moved`. A function commit re-evaluates. |

## Decision

A5 pack guidance and a fresh-agent trial are Tier 2. Editor gestures and alternate views are Tier 3. Tier 2 omissions need an owner-approved known issue. Tier 3 carries no claim. The Qualifier escalates a hosted stall at 15 minutes under the OS procedure. Offload only to an authorized equivalent venue with identical bytes and job. Missing access, budget or hardware leaves that claim open. A source walk, a mock, a CPU run or a different OS cannot fill it.

The Lead sends each failure to its owning plan, repeats proof on the repaired candidate and presents one verdict with failures, untested cells, harm check and rollback. Hold missing Tier 1 evidence. Any reduction of supported scope needs explicit owner disposition and revised release notes. The owner alone decides publication on exact hashes and recorded limits.
