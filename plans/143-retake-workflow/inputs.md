# Inputs — Retake workflow

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 14 December 2026 the owner chose the four outcomes in one [Release 18 lane](../../releases/18.md#rulings), including a separately installed Retake using Steerable Motion as its first picture generator.

**Prior art:** The [donor manifest](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/pack.yaml#L53-L84) registers the parent, eight workstreams and supporting documents. [Setup tests](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/tests/test_setup_skill_pack.py#L42) expect `h3_av-retake` names. [Takes](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/docs/retake/takes/SKILL.md#L18-L55) distinguishes unchanged, voice-only and generated shots. Read the legacy [checklist kind](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/docs/retake/setup/SKILL.md#L18-L29).

At R18-0 compare the selected revisions against [#3573](https://github.com/banodoco/astrid-dev/issues/3573) and the [#3574 recast integration](https://github.com/banodoco/astrid-dev/issues/3574). Preserve integrated stills guidance, shot-plan steps and the documented take flow. Do not import an unmerged donor or take over RunPod and Runtime fixes. Use any shipped asset inventory but leave the requested have/make command with [#3031](https://github.com/banodoco/astrid-dev/issues/3031).

**Approach:** Retain the agent-guided workflow and [public generation route](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/docs/SKILL.md#L96-L102). Resolve the H3 capability at picture generation. Keep method advice in Retake, field mapping and continuation ranges in H3. Coordinate [Plan 126's method mapping](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/packs/h3_av/shared/use_tags.py) and [SDK call](https://github.com/banodoco/astrid-agent/blob/0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64/astrid/sdk/shot_plan.py#L439-L443) through Plan 141's external boundary. A missing workflow must leave a generic shot readable. A provider patch adds no value to this caller.

**Challenge:** Reviewed — See the [independent lane review](../../releases/18/evidence/scoping/steerable-motion.md) for duplication, migration risk and whether the existing public route suffices.

**Proof and limits:** Compare direct and workflow requests against the same shot and worker. Retain cancellation, validation, permissions, spend limits and receipts. Check refusal with an unavailable recipe. Preserve old IDs and opt-outs across interrupted installation. Time assumes the existing public entry and shot operations suffice. Escalate a missing shared capability before expanding scope. GPU time is separate.

**Review rounds:** Agreed by the owner on 14 Dec 2026 ([ruling](../../releases/18.md#rulings)). R at most 1 round on the installed ownership switch and saved-project recovery.

**Run start:** Lane [steerable-motion](../../releases/18/briefs/steerable-motion.md): the brief records the owner's go, authority and limits.

**Check-ins:** Hourly, 60 min, additions none, until lane closure once launched.

**Readiness:** 2026-12-16 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:8e3b09735660bb0bcb2cd8c68ecec5f4f9f9d60828f6db3e75f154dc5e6934b1
## Owner decisions

None

## Source identities

Agent donor `cc6087efb49bfa600beeaaff7907ee87570df1bf` and Plan 126 example `0c00e8ff032e8d27a4cc3ba5706c5203e1f31e64` are historical evidence. At R18-0 record the actual Agent release base, integrated shot and host revisions, and the Steerable-Motion source and poms_packs distribution refs. Use Agent `release/18/plan-143` into `release/18/main` and the [lane landing rules](../../releases/18/briefs/steerable-motion.md) for the two pack repositories. Preserve Plan 141's host changes and coordinate one writer for shared manifests. No branches are created by this plan.

**Pack pins.** The two pack repositories this plan reaches by pack PR, each at the revision a card branches `task/143/<card>` from: Steerable Motion `main` and poms_packs `main`, the distribution refs RT-1 and RT-3 stage from. Recorded by the Lead, 16 Dec 2026, R70/R77 ([#4341/7775469780](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7775469780)):

| Repository | Pin |
| --- | --- |
| Steerable-Motion | `1b18a647f70528076156d6b9867d4684bab0e148` |
| poms_packs | `81dcf0b499217532140b3392b723b28575e6f7af` |

## References

[Setup and delivery stages](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/docs/retake/SKILL.md) · [H3 technical take logic](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/packs/h3_av/shared/take.py)
