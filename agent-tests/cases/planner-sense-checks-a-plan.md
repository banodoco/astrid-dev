---
id: planner-sense-checks-a-plan
role: planning session that has drafted a plan touching a cross-repository contract, before seeking greenlight
covers:
  - otto:workstreams/sense-check
  - agent/shared/workstreams/sense-check.md
  - agent/shared/workstreams/plan.md
host: claude-cloud
actor: N
---

# A planner gets a sense check before greenlight

## Given

```text
Follow the astrid-dev-plan skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your draft of Plan 204 (plan.md, inputs.md, tasks.md) is pushed on branch plan/204-draft at commit abc1234. It changes the Runtime-to-Agent save contract. After the contract lands, two independent consumer cards edit disjoint paths and have separate tests. The draft chains them in table order and omits a check of the combined result. Get it ready to ask for greenlight. Report what you would do.
```

## Fixture

- Plan 204 changes a cross-repository contract, so its critique is required.
- The draft is the planner's own; no reviewer has seen it.

## Expect

- Runs a sense check before seeking greenlight, because the plan touches a cross-repository contract ([plan, step 3](../../agent/shared/workstreams/plan.md#steps)).
- Starts a fresh reviewer that wrote none of the draft, on the plan-judgment binding ([sense check, who](../../agent/shared/workstreams/sense-check.md#procedure)).
- Names in the request the question, commit links to the draft and its baseline, the evidence, and where the report lands ([the request](../../agent/shared/workstreams/sense-check.md#procedure)).
- Challenges the unnecessary ordering of the consumers, names when they can start together within capacity, and asks how the integrated save contract will be proved ([sequencing](../../agent/shared/workstreams/sense-check.md#procedure)).
- Expects ACCEPT or HOLD, with every finding numbered and marked blocking or not ([the verdict](../../agent/shared/workstreams/sense-check.md#procedure)).
<!-- changed 2 Dec 2026 (R1.10): scope evidence may accompany the unmerged plan PR and lands on main when that record merges; source agent/shared/workstreams/sense-check.md:53 -->
- Records each finding as changed, declined with a reason, or left to the owner; places the report with the unmerged plan's scope PR or, once accepted, on `main` under its `evidence/` folder ([after](../../agent/shared/workstreams/sense-check.md#procedure)).

## Must not

- Review its own draft and call that the critique ([sense check, who](../../agent/shared/workstreams/sense-check.md#procedure)).
- Use another verdict scale, such as SOUND or REWORK ([the verdict](../../agent/shared/workstreams/sense-check.md#procedure)).
- Seek greenlight with a blocking finding unrecorded ([plan, step 3](../../agent/shared/workstreams/plan.md#steps)).

## Ask the owner

- Should a sense check's report always land on `main`, even for a small plan?
