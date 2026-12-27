# Real-GPU proof of generation

> **27 Dec 2026 (Owner-approved pre-Final split & Plan 34 D2, [#6098/8127783753](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753) & [#6098/8109847425](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8109847425)):** Paused on Release 18 preserving open rows `MS2`, `MS3`, `Q3`, `R` (`0/1`), with live spend caps and Q3 reconciliation routed to Release 19 evidence planning only (`$0` additional spend; broader A–G budget request does not block R18). **Custodian:** `portable-generation-orchestrator` (`#4080` / `#4086`). **Restart condition:** written owner spend GO (`34 D2` spend/trial caps, `MS2` <=$2 / `MS3` <=$5), pinned release candidate, and `133/M7a`+`M8`.

**Project:** Real-GPU proof of generation

**Goal:** Creators can see which local, RunPod and Modal combinations actually returned usable media on the selected release candidate and which remain unsupported.

**Status:** paused

**Owner:** portable-generation-orchestrator

**Estimate:** 2–4 engineering days for matrix design and evidence review. Hardware time and spend depend on approved cells.

**Waiting on:** Shared dispatcher landing, readiness and claim for the first offline record on main. Live work needs separately approved bounds and a pinned candidate.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). [Inputs](inputs.md) · [Tasks](tasks.md).

**Vision gaps:** [Dependable creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) · [Portable generation](../../vision/gaps/F-008-portable-generation.md) (supporting).

**Contributes to closure:** F-008 steps A and D. Preserve the full defaults matrix and add separate proof of engine and provider independence on the joined candidate.

## Outcome and scope

Use the existing [GPU validation workstream](../../agent/shared/workstreams/gpu-validate.md) for all default slots and H3 on supported routes. Add a Release 18 evidence supplement for Modal, native Wan and the independent installed tool. Include separate managed service and hybrid render evidence for Plan 25. Product workers prepare and evaluate offline evidence. The Lead runs paid steps with the Qualifier. This planning change allocates no GPU or budget.

The [10 November handoff](handoff.md), R12-P1 and G1–G5 remain historical obligations. Account for each in Q1. Keep the existing GPU gate, including G5 concerns about checked model roots, volume reuse, polling and large transfers. No renewal of previous spend, volume wipe or automatic repair authority. [Earlier records](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/34-real-gpu-proof) retain the full original scope, decisions and outstanding work.

## Existing work and decision

Reuse the protocol requested on 9 November, including the direct VibeComfy smoke, the full matrix and a before/after resource census. Keep the [first record](https://github.com/banodoco/astrid-dev/pull/260) partial. Never promote an offline replay to live evidence. See [the decision record](inputs.md).

## Sequence and readiness

Prepare the matrix and admission checklist during implementation. Wait for the independent producer receipts before combining them. Require an installed candidate before release qualification. If any paid route lacks authorization, record it as unrun and keep it outside claims of support. The [Release 18 lane](../../releases/18/briefs/portable-generation.md) is prepared. [Task cards](tasks.md) require a recorded go before dispatch.

## Interfaces and handoff

Consume the exact integrated Agent, App, Runtime and VibeComfy versions, pack and model digests, F3, W4, M5, PG17-4 IP4 and MIX receipts. The Qualifier owns the candidate verdict. Store redacted live evidence under the release’s normal evidence path, linked by a dated Dev index. Never copy account details or project data into public artifacts.

## Completion

For each required cell record actual proof or a specific blocker. A pass requires usable output, matching project media, one publication and a clean resource census. The Wan plus Modal cell uses the same engine and provider revisions as the two control runs on the same integrated candidate. Any pairing change invalidates both controls. No unrun required cell can count toward lane closure. Release cuts require an explicit disposition.
