# Inputs — Pack extension points: switch on the protocol and prove it

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — The owner requested a populated Release 18 portable-generation lane on 11 December 2026 in Codex. This prepares one Agent-only tool authoring exercise. The 9 November pause remains in effect. Next: owner records the selected slice and any exceptions before dispatch.

**Prior art:** At the [Agent baseline](https://github.com/banodoco/astrid-agent/tree/fc7f52217183ef595262af63df6bab43e8863234), [workflow contributions](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/docs/packs/workflows-point.md) already declare typed inputs and hooks. [The schema](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/vibecomfy/extensions/points/workflows.schema.json#L1-L22) requires a bundle and admits no engine key. [Entry description](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/core/generation/entries.py#L610-L634) assigns ComfyUI to workflows. [Slot defaults](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/core/generation/defaults.py#L113-L143) already support pack-qualified pins. The [Wan compiler](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/wan2gp/src/compiler.py#L128-L173) accepts prompt, seed and video length, but the [engine contribution](https://github.com/banodoco/astrid-agent/blob/fc7f52217183ef595262af63df6bab43e8863234/astrid/packs/wan2gp/extensions/generation.engine/wan2gp_engine.py) is a stub on this baseline. A working public binding must come from W4.

**Approach:** Resolve the pack and entry through the existing selector and slot settings. Bind each implementation to its own qualified entry, accepted inputs, model and engine. Reuse the W4 selector and v3 contribution validation. A missing grouping field can be added compatibly in Agent. Never pass a fictitious ComfyUI bundle to Wan. Preserve old contributions byte for byte. Keep the provider independent of this choice.

**Challenge:** Two hard-coded examples can pass without an author ever being able to add a tool. Separate the author from the implementation, freeze the guide first, then repeat with a renamed external copy after freezing core. Reject undocumented imports, hidden registration or a provider branch in the pack. The full standalone migration would change several repositories before answering this question.

**Proof and limits:** [Tasks](tasks.md) require named CPU selectors, normal public discovery and output settlement with fake compute. Keep a transcript with resolved IDs, source hashes and call counts. No installations into user state, credentials, paid calls, GPU claims or general compatibility claims.

**Review rounds:** Pending — proposed R (at most 1 round). Next: confirm the allowance with the owner. Check the independent-author evidence, exact routing and refusal boundaries before the fixture goes to downstream plans. The earlier three-round proposal belongs to the held multi-repository design.

**Run start:** Lane [portable-generation](../../releases/18/briefs/portable-generation.md): the brief records the owner's go, authority and limits.

**Check-ins:** Hourly, 60 min; additions: none; until the lane releases this plan after its slice is accepted or stopped. No check-ins before launch.

## Owner decisions

- D1 — Lift the November pause for the listed Release 18 rows only, or leave Plan 17 held. Recommend the narrow lift after W4 is available. Default from 11 December 2026 and until explicit direction is held. The [earlier decisions and alternatives](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/17-vibecomfy-extensibility/inputs.md#open-owner-decisions) stay attached to the wider work.

## Source identities

- Planning source is astrid-dev `origin/main` at `373d248fbb6457a37170905d624946ec2943c866` and astrid-agent `release/17/main` at `fc7f52217183ef595262af63df6bab43e8863234`. Both are references only. No donor patch is assumed.
- Agent is the sole product repository. Before edits record the fetched `release/18/main` and `release/18/plan-17` SHAs, retained changes, F3, E1 and W4 merge identities, public API names, pinned workflow source and model identifiers here. Land through `release/18/plan-17` into `release/18/main`. No branch is presumed cut.

## References

[Release 18](../../releases/18.md) · [Lane brief](../../releases/18/briefs/portable-generation.md) · [Prior plan, source analysis, task details and owner questions](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/17-vibecomfy-extensibility)

[Independent planning review](evidence/sense-check.md)
