# Sense check — Release 19 three-lane scope

**Verdict:** HOLD, 19 Dec 2026, from GPT-6.3 Astra (`aws/us.openai.gpt-6.3-astra`, thinking: high). The three-lane architecture is accepted; the proposed release boundary is rejected. Four findings are blocking, and this draft was refined to incorporate all four before any launch. A second, independent audit by Gemini 4 Neon (`gcp/google/gemini-4-neon`, thinking: high) adds quality multipliers and two backlog blind spots as non-blocking input.

The reviewer read the three-lane proposal against the plan set under the [sense-check procedure](../../../agent/shared/workstreams/sense-check.md). The planner checked each finding against the sources and recorded the dispositions below. This review grants no readiness, run, migration or publication authority: Release 19 stays `Draft`, and all three lanes stay `prepared`.

## 1. GPT-6.3 Astra adversarial sense-check (verbatim, 2026-12-19)

**Verdict: HOLD.** Accept the three-lane architecture; reject the proposed release boundary. R19 currently bundles a product milestone, an architectural migration, and a performance programme.

1. **[BLOCKING] False independence: the editing contract is the shared critical path.** Plan 130 defines what persists; 100 defines what crosses boundaries; 102 defines what executes; 18/139 expand what can be edited. Meanwhile, 24 embeds a live TimelineEditor and 41 introduces agent-managed tools that may invoke those capabilities. Different files do not mean independent contracts. Allow 130 staging immediately, but freeze document identity, mutation semantics, undo/redo ownership and capability discovery before downstream integration. Otherwise Molten becomes a second migration customer mid-release.
2. **[BLOCKING] Plan 75 cut is sound; Plan 106 trim is conditional.** Skip the disposable structural rewrite. Preserve 75's executable performance baselines, representative corpus and regression thresholds **before** 102 starts. For 106, require an explicit FI-6/7/8 disposition mapping each discarded obligation to landed evidence or a named successor acceptance gate. Duplication of implementation does not imply duplication of verification.
3. **[BLOCKING] Generation speed is not four additive wins.** 132/54/55/92 potentially optimize overlapping initialization, residency and execution costs. Establish one latency breakdown, separate cold/warm and local/cloud measurements, and sequence interventions against measured bottlenecks. Plan 92 changes process topology; it is not merely another speed patch.
4. **[BLOCKING] Sharpest cut: move Plan 102 implementation to R20.** Keep its reviewed TE-1 boundary and inherited performance gates in R19. Plans 106→100→102 alone total **30–57 working days** serially, before integration or stabilization. Ship 130 against the existing engine, constrain 18/139 to compatible operations, and make Molten plus measured generation improvements the release witness.
5. **[NON-BLOCKING]** Keep 62, 92 and deferred R18 plans outside mandatory acceptance unless independently demonstrated release blockers.

**R19 should prove the studio is liquid and faster. R20 should replace the engine beneath that proven experience.**

## 2. Independent Gemini 4 Neon quality audit (verbatim, 2026-12-19)

- **Top 2 material quality multipliers to consider for R19:**
  1. **Plan 86 (`Timeline feels fast`, ~6d)** — shipping Plan 130's format and Plan 24's workspace without scrub/play/drag benchmarks risks making R19 *feel* slower despite faster saves.
  2. **Plan 76 (`Editing together`, ~12d)** — turns Lane 2's agent tools and Lane 3's fast takes into real human+agent collaboration instead of overwrites and turn-taking.
- **Small high-ROI candidates:** Plan 80 (media in place, 4–5d) + Plan 79 residual (64 MiB cap), Plan 37 (generate-time destination, 5–6d), Plan 82 stage 2 (3–4d, closes ~5.8s local CLI stall split out of Plan 55).
- **2 Backlog Blind Spots (no existing plan covers them):**
  1. **Audio UX & A/V preview craft** (waveforms, volume/fade envelopes, level meters, audio-synced scrubbing).
  2. **Molten failure containment & recovery UX** (UI error boundaries, safe-mode rollback, one-click recovery when an agent-built component crashes an active session).

## 3. How this draft incorporates the four blocking findings

| # | Finding | Draft response |
| --- | --- | --- |
| 1 | Freeze document identity, mutation semantics, undo/redo ownership and capability discovery before downstream integration; do not let Molten become a second migration customer. | The [molten-workspace brief](../briefs/molten-workspace.md) is gated on the frozen document-identity, mutation, undo and capability-discovery contract produced by the timeline-integration lane ([Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) staging plus the reviewed [Plan 102 TE-1](../../../plans/102-one-timeline-engine/plan.md) boundary). Plans 24 and 41 stay `prepared` and start only after that gate; the witness is the [Molten proposal](../../../docs/proposals/molten-03-witness.md). |
| 2 | Skip the disposable structural rewrite; keep 75's executable performance baselines, corpus and thresholds before 102 starts. Roll 106 back behind an explicit FI-6/7/8 disposition. | The [Rulings](../../19.md#rulings) cut Plan 75's structural rewrite and retain its executable performance baselines, representative corpus and regression thresholds; [Plan 106](../../../plans/106-creative-foundation-investigation/plan.md) is trimmed and carries the FI-6/7/8 disposition condition (each discarded obligation mapped to landed evidence or a named successor acceptance gate) before any consumer starts. |
| 3 | Establish one latency breakdown; separate cold/warm and local/cloud; sequence against measured bottlenecks; 92 changes process topology and is not a speed patch. | The [generation-speed brief](../briefs/generation-speed.md) opens with one unified cold/warm × local/cloud latency breakdown and sequences Plans 132, 54 and 55 against the measured bottleneck. Plans 92 and 62 are recorded as optional/R20, outside mandatory acceptance. |
| 4 | Move Plan 102 implementation to R20; keep its reviewed TE-1 boundary and inherited performance gates in R19. | The release page stages Plan 102's implementation to Release 20 and keeps only its reviewed TE-1 boundary and inherited performance gates in R19; Plan 130 ships against the existing engine, and Molten plus measured generation improvements are the R19 witness. |

## 4. Verdict boundary

A HOLD is a review outcome, not a launch refusal for the release page. This evidence supports a `Draft` release page and three `prepared` lane briefs only; it does not authorize a sweep, an orchestrator, a worker start, migration, spend or publication. Route each such decision to the owner.
