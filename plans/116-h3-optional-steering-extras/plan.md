# H3 optional steering extras

> **15 Dec 2026 (Lead under owner delegation)** — [Release 17 cut](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7734189563). Carried rows continue in [Release 18](../../releases/18.md#included-plans). VibeComfy continues at release/18/plan-116 dcedfdeb39038f924d10884564142de1cc62344c. Keep the VibeComfy receipts and three follow-ups. Agent shipped in #797.

**Project:** H3 optional steering extras

**Goal:** An agent steers H3 shots with timed prompts and binding reports, ControlNet and LoRA phase, and can install H3 Experiments as an optional second provider (and Dials as a third), on the admission and activation seam that default NKD also uses.

**Status:** active

**Owner:** `steerable-motion-orchestrator` (Release 18 [steerable-motion lane](../../releases/18/briefs/steerable-motion.md); Lead reassignment 20 Dec 2026)

**Target milestone:** 0.2

**Estimate:** 7–11 days CPU (the six units moved from Plan 67, 30 Nov 2026), plus `116-P1`, which was already built and is waiting for its review.

**Waiting on:** Plan 66's merged extension contract (RS1, on `release/16/plan-66`); Plan 67's `CS-0` (staged admission) for `CS-12` and `CS-14`; default NKD goes first. Cut-off: Wed 2 Dec 2026, 18:00Z.

**Start:** [Astrid contributor skill](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main`.

**Vision gaps:** [F-003 — Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary).

## Outcome and scope

This plan is the optional part of [Plan 67](../67-h3-community-steering/plan.md), split out on 30 Nov 2026 because a plan has one manager (owner). Plan 67 keeps default NKD and the integrated close; this plan carries the extras behind it, with the owner's Wed 2 Dec 18:00Z cut-off.

**Included:**
- **Shared provider admission and activation (`116-P1`, the CS-0 slice).** Staged admission with a direct point-owner dependency, then the pack-neutral host activation check and worker custody of an exact group-installed provider. Part 1 (staged admission) is built (`task/67/67-P1`); parts 2 and 3 and external provider activation are the rest.
- **Timed prompts and binding reports (`CS-2`, `CS-6`).**
- **ControlNet** as `role: control` (`CS-5`).
- **`phase` on LoRAs, only if proven (`CS-7`);** otherwise an honest refusal.
- **H3 Experiments** as an optional second provider (`CS-12`) and **Dials** as an optional third (`CS-14`, first to move to Release 17 by the release cut line).

**Not included:** default NKD and the integrated close (Plan 67); guides, stills and continuation (Plans 68 and 70, Release 17).

## Existing work and decision

The cards are moved unchanged from [Plan 67's tasks](../67-h3-community-steering/tasks.md); their sources, alternatives and owner choices are in [Plan 67's inputs](../67-h3-community-steering/inputs.md), which this plan reads as its own. The owner's choice for this split is the decision of 30 Nov 2026 in the Lead's session ("a plan has one manager; if it is split, split it into two plans"), recorded on the [H3 board](https://github.com/banodoco/astrid-dev/issues/2030) (Lead's 7287886008).

## Sequence and readiness

Default NKD (Plan 67: `CS-0`, `CS-1`, `CS-10`, `CS-11`) goes first. This plan's units start on `release/16/plan-116`, cut from `release/16/plan-67` at `8dd45ba6` (Plan 66's merged RS1 custody repair, `8ed2842a`, included). `CS-2`, `CS-5` and `CS-7` are independent of default NKD and of each other when their reserved functions do not overlap; `CS-12` and `CS-14` need Plan 67's `CS-0`; `116-P1` has hosted proof and a fix round already merged on its branch. Any card not merged by Wed 2 Dec 18:00Z moves to Release 17. Units: [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** Plan 66's reviewed extension contract on `release/16/plan-66` (`8ed2842a`); Plan 67's `CS-0` admission seam. **Produces:** the listed cards, each proved by its own focused tests, merged into `release/16/plan-116`, then into `release/16/main` by the Lead. Reserved functions are posted on the H3 board before any edit, as for every H3 unit.

## Completion

Each card that merges has its card's named proof, run on the merged tree. The plan is complete when every card is merged or has moved to Release 17 at the cut-off, and the Release 16 plan PR carries the merged ones with a single full CI. The limits: CPU only; no live GPU proof is claimed here.
