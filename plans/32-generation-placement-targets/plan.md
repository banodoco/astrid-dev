# One generation path

**Project:** One generation path

**Goal:** A creator can choose a compatible machine for the same approved generation request and get a verified result or a specific refusal without losing control of cost, cancellation or retries.

**Status:** queued

**Owner:** @AstridPseudon

**Estimate:** 7–11 engineering days for this slice, provisional until CT-6 reconciliation. Excludes the original T8 remainder.

**Waiting on:** Release 18 Lead reconciliation of [unmerged completion #276](https://github.com/banodoco/astrid-dev/pull/276), T8, Plan 132 CT-6 and the integration base. Explicit approval of the replacement ordering, compatibility exception, review budget and [lane start](../../releases/18/briefs/portable-generation.md) remains pending.

**Start:** [Astrid agent start](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision gaps:** [Portable generation](../../vision/gaps/F-008-portable-generation.md) (primary) · [Dependable creative execution](../../vision/gaps/F-003-creative-execution.md) (supporting).

**Contributes to closure:** F-008 step B. One placement decision, one submit and one verified retrieval through the SDK and host, with a second machine contribution whose pack name differs from its kind. The Release 18 slice supplies CPU evidence only.

## Outcome and scope

The proposed Release 18 slice delivers the SDK and host subset of the machine contract (F3). Keep the existing request, placement, machine driver, worker job and result manifest. A provider declares whether it uses a retained lease or one call. Selecting a paid destination must never silently select another, launch a second billable call on retry, or make unrelated approval records valid there.

Plan 32 owns SDK placement and policy, host binding, the shared worker envelope and the existing RunPod adapter changes needed to preserve its behavior. Local and attached remain built in. Keep engine execution behind a handoff for Plan 12. The second machine here is a CPU fixture. Real provider integration, engine implementations, hosted model APIs, family migration, installed-package proof and live hardware runs are outside this slice.

## Existing work and decision

The [source trace and pending decisions](inputs.md#planning-evidence) explain why a new provider cannot simply register the current six operations. The SDK substitutes RunPod policy and the host finds an adapter by folder name. The driver-only fake bypasses both. Extend the existing point and prove an ordinary request before downstream integrations start.

[Original accepted scope](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/plan.md) and [prior decisions](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/32-generation-placement-targets/inputs.md) remain the record for earlier work. Completion PR #276 closed unmerged. The proposed ordering changes only the dependency for this slice. It grants no completion credit for old tasks, the full modality matrix, H3 plugin migration, setup, reviews or live validation.

## Sequence and readiness

[Tasks](tasks.md) start with a Lead-confirmed disposition of the old gates and the exact joined base. Review the point and trust boundary before parallel SDK, host and worker changes. Join through F3 and review the integrated result. The drafting request grants no execution, branch cut, publication or spend.

## Interfaces and handoff

Consume the admitted pack registry, Runtime-owned task and attempt identity, frozen build approval, installed source pins and the reconciled [Plan 132](../132-faster-cloud-takes/tasks.md) settlement behavior. Anchor each in [inputs](inputs.md#source-identities). The orchestrator coordinates one writer per shared function until landing.

Hand the **landed** F3 Agent SHA, dependency pins, versioned protocol, passing fixture and sanitized request, receipt and negative cases to [Plan 12 E1](../12-multiple-inference-routes/tasks.md) and [Plan 133](../133-modal-execution/tasks.md) together. They can then work in parallel. Plan 12 takes engine and recipe discovery, host engine dispatch and Wan2GP. Plan 133 implements the Modal provider and runs the existing H3 workflow. Shared contract defects come back to this plan. Plan 17 follows Plan 12 for the thin author pack, Plan 47 covers installation and Plan 34 checks the combined versions.

## Completion

The same ordinary request reaches the selected fake provider and returns a verified output through the real host. A retained provider and a per-call provider work consecutively on the same host, with distinct identities and correct cleanup. Invalid choices fail before submission. The reviewed merged revision preserves local, attached and RunPod regressions and carries explicit remaining claims to qualification.

Record the exact plan PR, landing SHA, checks and review disposition before handing off. Only the Lead's reconciliation of all earlier obligations and the completion PR can close Plan 32. The slice alone cannot close F-008 or qualify any live provider.
