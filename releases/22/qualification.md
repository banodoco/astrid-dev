# Release 22 · Draft qualification bar

[Release](../22.md) · [Qualification procedure](../../agent/shared/workstreams/release-qualification.md#the-bar) · [Source comparison](evidence/scoping/preparation.md#source-comparison)

**Draft. No candidate has qualified.** The independent Qualifier owns the coverage map, evidence and verdict. At opening create the qualification plan from the template, link its `checks.md` and assign a job, fixture, repo, OS, evidence location and owner to each row. This page sets the proposed bar.

## Baseline and freeze

R18 is the published reference at inspection. At freeze read the served install manifest again and pin the **actual published predecessor** (expected R21) and frozen candidate by App, Agent, Runtime, dependency, installer and artifact hashes. Include the browser build, service configuration and provider policy where applicable. Log hashed fixtures, timing, workflow/run IDs, outcome by test ID and redacted receipts. Any changed input reopens affected rows and their dependents.

In Phase 0 rehearse the tooling and venue with disposable data. In Phase 1 run the full frozen matrix, timing-sensitive journeys twice on identical inputs and the installed update harness twice, one at a time. Leave time for one repair and a complete affected rerun. No interim result counts toward the frozen verdict.

## Tier 1

| Claim | Journey | Required witness |
| --- | --- | --- |
| Regression | Compare whole runs by test ID in every touched repository on Linux, Windows and macOS. | Zero new failures or missing coverage. Follow the [OS job list](../../agent/shared/workstreams/release-qualification.md#os-coverage-of-the-tier-1-bar) and extend it for new native or hosted paths. Skipped and cancelled runs leave the cell unqualified. |
| Interoperability | Make a real Agent edit and open it in the installed App. Reopen after interruption. | Same project, revision, media and visible edit. No lost work, leaked data, new default transfer or unapproved charge. |
| Installed update | Install the served product, save, update, save again, force worker health failure and verify automatic rollback. Reopen, edit on the old Runtime and re-update separately. | [Harness receipts](../../agent/shared/workstreams/release-qualification.md#install-and-update-harness) show restored identities, comparable projection, old edit, final projection, cleanup and lifecycle gate. Record platform limits. |
| H1 · 105 | Run one capability locally and on an isolated worker, then start a separate headless remote workspace. | Same signed source, manifest and task contract. The local project retains authority during delegation. Reject stale or revoked leases, unauthorized upload, unsupported hardware, mismatched output and duplicate settlement. Verify cleanup. |
| H2 · 26 | With loopback blocked and no local Runtime, sign in, create, import media, direct an agent, generate, edit and render. Close the browser. Reopen on another device. | Capture the actual UI, browser versions, durable head, media hashes, job ledger and receipts. Break connectivity during upload and after acceptance. Resume without losing work or paying twice. |
| H3 · 26 | Give two synthetic accounts similar project names. Try a foreign object range, project, job, backup and event cursor, then revoke access mid-session. | Deny before reading bytes, disclosing metadata, admitting work or replaying events. Capture authenticated range and boundary results. Verify isolation of storage, process and key custody. |
| H4 · 105 + 26 | Show destination, transferred inputs, cost bound and return before approval. Refuse, exceed quota, stop, expire, lose a reply and resume. | Denial sends nothing and spends nothing. Drop the provider reply after acceptance. Hold the reservation and block resubmission until a provider idempotency key or durable lookup resolves the outcome. Verify watchdog termination and one reconciled charge per job. Check actual provider disposal, usage and billing under a separate grant. |
| H5 · 26 | Restore an interrupted backup with two projects. Recover one without mutating its sibling. Export a full editable copy to a clean local install, disconnect, edit and reopen. | Verify project and media identity, no overwrite, independent local history and continued local-only use. Revoke and delete hosted data and check retention, backup expiry and recovery boundaries. A rendered movie alone fails. |

## Decision

Extra provider and rendering choices are Tier 2 only if included. Collaboration, automatic import of existing work and unsupported hardware are Tier 3. Tier 2 omissions need an owner-approved known issue. Tier 3 carries no claim. The Qualifier escalates a hosted stall at 15 minutes under the OS procedure. Offload only to an authorized equivalent venue with identical bytes and job. Missing access, budget or hardware leaves that claim open. A source walk, a mock, a CPU run or a different OS cannot fill it.

The Lead sends each failure to its owning plan, repeats proof on the repaired candidate and presents one verdict with failures, untested cells, harm check and rollback. Hold missing Tier 1 evidence. Any reduction of supported scope needs explicit owner disposition and revised release notes. The owner alone decides publication on exact hashes and recorded limits.
