# Inputs — Faster cloud takes

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

- **Round 0 (8 Dec 2026):** [evidence/2026-12-08-h3-remote-round0](../54-warm-latency/evidence/2026-12-08-h3-remote-round0/README.md) in Plan 54. Its tables give the phase timings and the ranked changes; its line numbers were read in astrid-agent install `f948327b3f89`, so re-check them at dispatch.
- **Owner decision D2 (14 Nov 2026):** the warm attestation is approved and not built. See [Plan 54 inputs](../54-warm-latency/inputs.md#owner-decisions), and "Why two Release 13 speed cards failed review" in the same file: the failed card tried to inventory everything the engine could import. CT-3 uses a stamp that voids on named events instead.
- **The reset:** Plan 32 T5f. Deferring the reset until after the task settles needs none of the five requirements in Plan 54's inputs; skipping it does, and this project does not skip it.

**Run start:** Lane [dependable](../../releases/16/briefs/dependable.md): the brief records the owner's go, authority and limits. The owner asked for this project on 8 Dec 2026 from round 0's ranked changes and gave the go to include it; the Lead placed it in Release 17's dependable lane, non-gating. No paid GPU without the owner's go (card M).

## Moved from Plan 54

Plan 54 rows SP-35, SP-36, SP-37, SP-38, SP-39 and SP-40 are carried here as CT-1, CT-2, CT-3, CT-7, CT-10 and CT-9, with the agent-side parts of SP-4 (CT-4, one upload archive), SP-6 (CT-6, settle first), SP-7 (CT-9, one liveness call) and SP-22 (CT-5, the stamp). Plan 54 keeps its rows for the resident design; each one notes this plan.
