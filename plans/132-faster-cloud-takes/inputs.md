# Inputs — Faster cloud takes

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

- **Round 0 (8 Dec 2026):** [evidence/2026-12-08-h3-remote-round0](../54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md) in Plan 54. Its tables give the phase timings and the ranked changes; its line numbers were read in astrid-agent install `f948327b3f89`, so re-check them at dispatch.
- **Owner decision D2 (14 Nov 2026):** the warm attestation is approved and not built. See [Plan 54 inputs](../54-warm-latency/inputs.md#owner-decisions), and "Why two Release 13 speed cards failed review" in the same file: the failed card tried to inventory everything the engine could import. CT-5 uses a stamp that voids on named events instead.
- **The reset:** Plan 32 T5f. Deferring the reset until after the task settles needs none of the five requirements in Plan 54's inputs; skipping it does, and this project does not skip it.

**Scope decision:** Accepted — the owner, 8 Dec 2026, asked for only round 0's changes to the cloud path, not the whole of Plan 54, which the owner judged over-engineered for this need; placed in Release 17's dependable lane ([recorded on the dependable board](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7530067234)).

**Prior art:** Round 0's [evidence](../54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md), [Plan 54's tasks](../54-warm-latency/tasks.md) rows SP-4, SP-6, SP-7, SP-22 and SP-35 to SP-40 (see "Moved from Plan 54" below), and [Plan 32](../32-generation-placement-targets/tasks.md) T5f for the reset.

**Approach:** Take only round 0's ranked changes to the cloud path, each one a small change in the current pipeline, and measure them together in one round. Doing more was considered and declined: the owner judged the whole of Plan 54 over-engineered for this need (8 Dec 2026), so the resident design stays in Plan 54.

**Challenge:** Not needed — each card is one bounded change with its own focused proof, and card R reviews the set before the measured round. The risky parts R covers are the stamp's void events (CT-5) and deferring the reset (CT-6).

**Proof and limits:** See [plan.md completion](plan.md#completion). The 130–150 s target is round 0's estimate from its phase timings, not a measurement; card M measures it and needs the owner's spend go. Line numbers come from install `f948327b3f89` and are re-checked at dispatch.

**Review rounds:** 1 round in total. R (at most 1) runs after the code cards and before the measured round. It protects the custody chain, the stamp's void events (CT-5) and the deferred reset (CT-6).

**Run start:** Lane [generation-speed](../../releases/19/briefs/generation-speed.md): the brief records the owner's go, authority and limits. The owner asked for this project on 8 Dec 2026 from round 0's ranked changes and gave the go to include it; the Lead placed it non-gating in Release 17's dependable lane, and Release 19 carries it in this [generation-speed](../../releases/19/briefs/generation-speed.md) lane. No paid GPU without the owner's go (card M).

## Moved from Plan 54

Plan 54 rows SP-35, SP-36, SP-37, SP-38, SP-39 and SP-40 are carried here as CT-1, CT-2, CT-3, CT-7, CT-10 and CT-9, with the agent-side parts of SP-4 (CT-4, one upload archive), SP-6 (CT-6, settle first), SP-7 (CT-9, one liveness call) and SP-22 (CT-5, the stamp). Plan 54 keeps its rows for the resident design; each one notes this plan.

**Readiness:** 2026-12-08 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:a5ec880c239599cbd949757f601426352a68d67e1f71306eb9e87d1d8319036c
## Owner decisions

Inherits the dependable lane brief. This plan adds one: the measured round (card M) runs only with the owner's go on GPU spend.

## Source identities

astrid-agent `release/17/plan-132`, cut at `942cef2a0dd31aed680926fde219e3a4284698a9` from `release/17/main`; every card lands there. Round 0's line numbers were read in install `f948327b3f89`. No other repository changes.

## References

- [Round 0 evidence](../54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md)
- [Plan 54 inputs, owner decisions](../54-warm-latency/inputs.md#owner-decisions)
