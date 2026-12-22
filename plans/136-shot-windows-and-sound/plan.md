# Shot timing and sound

**Project:** Shot timing and sound

**Goal:** A creator can shorten one use of a shot without changing another use, spilling audio settings or shifting the score.

**Status:** done

**Owner:** timeline-fit-orchestrator

**Estimate:** 8–13 engineering days provisionally, including 2 days for the reference cases. Re-estimate if the stored representation must change.

**Waiting on:** Release 18 · [Timeline fit and finish](../../releases/18/briefs/timeline-fit.md). Confirm scope, review limits, branch pins, venue and scoped RESUME. Confirm single-use trim and sound semantics without ripple.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [tasks](tasks.md) and [planning evidence](inputs.md).

**Vision gaps:** [LS-007 — Open creative documents](../../vision/gaps/LS-007-open-creative-documents.md) (primary).

## Outcome and scope

Place the same three-second shot twice. Cut half a second from the end of the second use. Leave the first use, shared source, edit positions and music alone. A source change moves synchronized dialogue with the image. Independent tracks keep their own mute and level. An explicit common mix stays shared.

Cover one-level canonical shots, existing App and Agent entry points and supported output profiles. Exclude ripple, moving a neighbouring cut, new pack commands, migration and arbitrary nesting.

## Existing work and decision

Reuse guarded occurrence patches, the existing projection and Runtime history. Validation currently treats a shorter window like an invalid child edit. Distinguish those intentions. Keep rejection for new invalid content. Never copy or shorten the shared source to simulate success. [Inputs](inputs.md) distinguish this case from #2990.

## Sequence and readiness

First pin two independent counterexamples. Use SWN-2a to propose and RS1 to review the smallest representation that round-trips before changing acceptance. Then test the edit path and sound mapping in parallel on a fixed contract. If a durable field, new registry verb or reader fence is required, stop that part, name the affected repositories and return the design and estimate for approval. Retain the failing fixture for Plan 102.

## Interfaces and handoff

Give [Plan 130](../130-adopt-open-timeline-format/integration.md) the two source revisions, placement IDs, supported windows, channel mapping, decoded reference data and revision readback. [Plan 102](../102-one-timeline-engine/tasks.md) consumes the exact request, guards, receipt and inverse. Preserve authored selection rules and immutable resolved revisions. Report any missing portable concept to 129 separately. This project has no dependency on a Teimlein binary.

## Completion

Plan review covers the candidate and reproducible controls. The Qualifier verifies the following installed claims under [Release 18 qualification](../../releases/18/qualification.md#timeline-fit-and-finish) before lane closure.

On a disposable project, preview and save the second-use cut, reload, export, undo from the other client and reopen. Prove a single publication on retry, unchanged first use and source, a silent muted tone and a synchronized clap. Compare decoded sound and picture. Reject the wrong target, changed source revision and unsupported precision before writing. A refusal alone cannot complete the required cut.

## Delivery

Give [PG-5](../138-portable-producers-in-the-stage/journey.md) a runnable project builder, versioned expected frames and samples, request, inverse and retry evidence from SWN-7. Record the actual commands and hashes. Budget one local install and a replay after landing. Record CPU time and scratch space separately from engineering days.

**Completion evidence:** https://github.com/banodoco/astrid-agent/pull/838; https://github.com/banodoco/astrid-app/pull/465; https://github.com/banodoco/astrid-dev/pull/5686; https://github.com/banodoco/astrid-runtime/pull/175
