# Inputs — Pack extension points: switch on the protocol and prove it

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — on 12 Dec 2026 the owner opened all seven offline builds including Release 18 product branches in Codex session `01a266c5-867b-7000-b3de-8089d51846ab` ([lane board #4080](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-7640950805)). Only the Agent short-video authoring slice reopens. The owner allows engineering on reviewed F3 and prior evidence before full T8, with a bounded API 1 adapter. Retain all final checks. No GPU, paid use, deployment or publication.

**Prior art:** At the [Agent baseline](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234), [workflow contributions](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/docs/packs/workflows-point.md) already declare typed inputs and hooks. [The schema](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/vibecomfy/extensions/points/workflows.schema.json#L1-L22) requires a bundle and admits no engine key. [Entry description](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/core/generation/entries.py#L610-L634) assigns ComfyUI to workflows. [Slot defaults](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/core/generation/defaults.py#L113-L143) already support pack-qualified pins. The [Wan compiler](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/wan2gp/src/compiler.py#L128-L173) accepts prompt, seed and video length, but the [engine contribution](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/wan2gp/extensions/generation.engine/wan2gp_engine.py) is a stub on this baseline. A working public binding must come from W4.

**Approach:** Resolve the pack and entry through the existing selector and slot settings. Bind each implementation to its own qualified entry, accepted inputs, model and engine. Reuse the W4 selector and v3 contribution validation. A missing grouping field can be added compatibly in Agent. Never pass a fictitious ComfyUI bundle to Wan. Preserve old contributions byte for byte. Keep the provider independent of this choice.

**Challenge:** Reviewed — [Independent Astra planning review](https://github.com/banodoco/astrid-dev/blob/3b4340b83890817ddd1398fa64a5e13b2e2f9a2f/plans/17-vibecomfy-extensibility/evidence/sense-check.md) accepted the corrected plan. Two hard-coded examples can pass without an author ever being able to add a tool. Separate the author from the implementation, freeze the guide first, then repeat with a renamed external copy after freezing core. Reject undocumented imports, hidden registration or a provider branch in the pack. The full standalone migration would change several repositories before answering this question.

**Proof and limits:** [Tasks](tasks.md) require named CPU selectors, normal public discovery and output settlement with fake compute. Keep a transcript with resolved IDs, source hashes and call counts. No installations into user state, credentials, paid calls, GPU claims or general compatibility claims.

**Review rounds:** The owner accepted the proposed R (at most 1 round) on 12 Dec 2026. A fresh independent Astra Extra High reviewer checks the integrated slice. Planning critiques consume none. Check the independent-author evidence, exact routing and refusal boundaries before the fixture goes to downstream plans. The earlier three-round proposal belongs to the held multi-repository design.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Check-ins:** Hourly, 60 min; additions: none; until the lane releases this plan after its slice is accepted or stopped. No check-ins before launch.

**Readiness:** 2026-12-12 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:9ad20cb68a00731e3b4a0c184fa4e3da3c1ebcb209a34ec63a0bed34c993e766
## Owner decisions

- D1 — The owner lifted the 9 November pause only for R18-0, PG17-1 through PG17-4 and R. The lane retains W4 as a prerequisite even for R18-0. The November work remains paused. The [earlier decisions and alternatives](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/17-vibecomfy-extensibility/inputs.md#open-owner-decisions) stay attached to the wider work.

## Source identities

- Planning source is astrid-dev `origin/main` at `373d248fbb6457a37170905d624946ec2943c866` and astrid-agent `release/17/main` at `fc7f52217183ef595262af63df6bab43e8863234`. Both are references only. No donor patch is assumed.
- Agent is the sole product repository. Before edits record the fetched `release/18/main` and `release/18/plan-17` SHAs, retained changes, F3, E1 and W4 merge identities, public API names, pinned workflow source and model identifiers here. Land through `release/18/plan-17` into `release/18/main`. Agent `release/18/main` and `release/18/plan-17` were cut and verified on 12 Dec at `fc7f52217183ef595262af63df6bab43e8863234`. Recheck both before admission. Keep records work on Dev main via PR.

## References

[Release 18](../../releases/18.md) · [Lane brief](../../releases/18/briefs/portable-generation.md) · [Prior plan, source analysis, task details and owner questions](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/17-vibecomfy-extensibility)

[Independent planning review](evidence/sense-check.md)
