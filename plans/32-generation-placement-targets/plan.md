# One generation path

**Project:** One generation path

**Goal:** A creator can choose a compatible machine for the same approved generation request and get a verified result or a specific refusal without losing control of cost, cancellation or retries.

**Status:** done

**Owner:** portable-generation-orchestrator

**Estimate:** None left.

**Waiting on:** —

**Start:** [Astrid agent start](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision gaps:** [Portable generation](../../vision/gaps/F-008-portable-generation.md) (primary) · [Dependable creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

**Contributes to closure:** F-008 step B. One placement decision, one submit and one verified retrieval through the SDK and host, with a second machine contribution whose pack name differs from its kind. The Release 18 slice supplies CPU evidence only.

## Outcome and scope

The Release 18 slice delivers the SDK and host subset of the machine contract (F3). Keep the existing request, placement, machine driver, worker job and result manifest. A provider declares whether it uses a retained lease or one call. Selecting a paid destination must never silently select another, launch a second billable call on retry, or make unrelated approval records valid there.

Plan 32 owns SDK placement and policy, host binding, the shared worker envelope and the existing RunPod adapter changes needed to preserve its behavior. Local and attached remain built in. Keep engine execution behind a handoff for Plan 12. The second machine here is a CPU fixture. Real provider integration, engine implementations, hosted model APIs, family migration, installed-package proof and live hardware runs are outside this slice.

## Existing work and decision

The [source trace and decisions](inputs.md#planning-evidence) explain why a new provider cannot simply register the current six operations. The SDK substitutes RunPod policy and the host finds an adapter by folder name. The driver-only fake bypasses both. Extend the existing point and prove an ordinary request before downstream integrations start.

[Original accepted scope](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/plan.md) and [prior decisions](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/inputs.md) remain the record for earlier work. Completion PR #276 closed unmerged. The approved ordering changes only the dependency for this slice. It grants no completion credit for old tasks, the full modality matrix, H3 plugin migration, setup, reviews or live validation.

## Sequence and readiness

[Tasks](tasks.md) start with a Dev records PR reconciling the old gates against the exact Agent base. Review the point and trust boundary before parallel SDK, host and worker changes. Join through F3 and review the integrated result. The [lane](../../releases/18/briefs/portable-generation.md) requires claim, permit and preflight before dispatch. The go covers offline engineering only.

## Interfaces and handoff

Consume the admitted pack registry, Runtime-owned task and attempt identity, frozen build approval, installed source pins and the reconciled [Plan 132](../132-faster-cloud-takes/tasks.md) settlement behavior. Anchor each in [inputs](inputs.md#source-identities). The orchestrator coordinates one writer per shared function until landing.

Hand the **reviewed and landed** F3 Agent SHA, dependency pins, versioned protocol, passing fixture and sanitized request, receipt and negative cases to [Plan 12 E1](../12-multiple-inference-routes/tasks.md), [Plan 133 M3](../133-modal-execution/tasks.md) and [Plan 25 C25-03](../25-cloud-assist-v1/tasks.md). Each consumer must include the landing and replay the proof before starting. Shared contract defects come back here. Plan 17 follows Plan 12 for the thin author pack. Plan 47 verifies the F3 and W4 examples after both land. Plan 34 checks the combined versions.

## Completion

The same ordinary request reaches the selected fake provider and returns a verified output through the real host. A retained provider and a per-call provider work consecutively on the same host, with distinct identities and correct cleanup. Invalid choices fail before submission. The reviewed merged revision preserves local, attached and RunPod regressions and carries explicit remaining claims to qualification.

Record the exact plan PR, landing SHA, checks and review disposition before handing off. Only the Lead's reconciliation of all earlier obligations and the completion PR can close Plan 32. The slice alone cannot close F-008 or qualify any live provider.

**Completion evidence:** closed by the sanctioned R18 planning close `RULING R346.2` (https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8033039910); all 38 execution rows landed; product integration `banodoco/astrid-agent#956` merged into `release/18/main` at 2026-12-22T12:59:28Z (merge commit f0e3fa1d3bb0f3903e8a6bcd0e316646f12f795a); frozen `R343.1` CUT `release/18/main@db6f9b3532d120a35468609df3f115cf074de4bb`; the `plan complete` tooling defect that blocked this record was re-routed to `astrid-initiative-lead` on https://github.com/banodoco/astrid-dev/issues/5476 (`scripts/otto_dev.py`).
