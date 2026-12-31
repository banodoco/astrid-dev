# H3 passes

> **4 Dec 2026 (owner):** back in Release 17, starting fresh in its H3 lane, and runs now ([Lead DECISION](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7411208396)); this supersedes the 2 Dec 2026 shipping cut's deferral to Release 18. The single-pass contract and all existing refusal and proof requirements remain unchanged.

**Project:** H3 passes

**Goal:** One H3 request can run several sampling passes, with the frame and audio transforms between them, so de-rope, edit-then-extend, refine and repair are single, exact, explainable jobs.

**Status:** active

**Owner:** 01a257d2-96ea-7000-913a-a4cb5b862afd

**Estimate:** 15.5–23.5 days including the existing closing review (CPU only; units of at most 3 days; planning figures, not measurements; live check separately authorized)

**Waiting on:** No outstanding upstream gate. Lead rulings `R19-SM-PLAN107-R17-UPSTREAM-DEPS` and `R19-SM-PLAN107-CS13-DEPENDENCY` (25 Dec 2026) dropped the already-ancestral R17 `Plan 66 CC-13a`/`CC-14` and R17/R18 `Plan 116 CS-14` gates and the obsolete R18 `Plan 67 CS-13` gate: `Plan 66 CC-14` (`e139248d463a`) and `Plan 116` (`#797` `74bc53fecde2`) are ancestral on `release/19/plan-107`, `Plan 70 CC-7d` (`66e0aa827a`) is `done`, and `Plan 67 CS-13` is proof-only in cut Release 18. Only the verified `Plan 66 CC-13b` dependency remains. Frozen R17/R18 `Plan 66`/`67`/`116` custody is untouched and the `Plan 116 CS-14` header reconciliation note is retained.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-003 — Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary).

## Outcome and scope

[The route check](evidence/card-check.md) keeps the shared clock decision separate from implementation.

Plan 66 gives every H3 job a `passes[]` list and executes one pass. This plan executes several. Each pass has:
- an `init`: empty, or an earlier pass's output after declared media transforms;
- a `denoise.start`, from which H3 builds the noise schedule;
- its own socket fills;
- a consented budget ceiling;
- an optional bounded `repeat` for windows and extend.

**Included:**
- **Pass execution:** ordered passes in one job, each from its declared `init`, with per-pass provenance (seed, settings, inputs, transforms) in the receipt.
- **The `media` socket at run time.** Contributions transform IMAGE, AUDIO or LATENT at a pass's `init` or after decoding. Each declares whether it emits or inverts a time map, and whether it is exact (frame selection) or soft (for example vocoded audio).
- **Actions after a pass** (`after: <pass>`) that read that pass's output and emit data, such as a hold map.
- **A composed time map.** It supports many-to-one holds, grid padding and inverse transforms; every clock-typed parameter and every exactness check is evaluated through it. H3 verifies that an inverse returns the real delivered length, and restores kept content from the source on the world clock, never from a pass's output.
- **Budget and consent.** The dry run shows each pass's maximum frames and model calls. The artist consents to a ceiling, because a stretched pass can grow (one documented clip went from 124 to 345 frames).
- **Bounded `repeat`:** windows and extend as repeats of one pass with tail carry, replacing ad-hoc long-generation loops.
- **Proof pack: MAINodes de-rope.** Jerk Oracle runs as an action after the base pass; Time Smear is a media transform that emits the time map; Exact Recover inverts it exactly, and Audio Recover softly; the second pass declares `denoise.start`.
- **Recipes** for de-rope, edit-then-extend, refine, and Dials time curves carried correctly across passes.

### Pass boundaries and reusable output

Select admitted contributions separately for each pass. Resolve shared settings first and explicit pass overrides second. Inherit no provider implicitly. Validate references, clocks and conflicting writes per pass before execution. Preserve the existing single-pass result when no overrides are present.

Describe input and output width, height, frame count, frame rate, audio presence, sample rate and selected time range. Check a transform’s declared changes before execution and measure the result. Initially reject spatial changes that lack a supported canvas and preservation policy. Keep exact picture and sample claims tied to the source. Accept bounded workload declarations from providers and show the total before consent.

Publish the verified final media identity, selected range, measured properties and receipt through existing Astrid media operations. An independent workflow must be able to read it without graph internals. [Plan 144](../144-composable-processing/plan.md) also accepts existing takes and imports. Neither plan waits for the other. De-rope remains this plan’s proof. No new pass registry or arbitrary graph callbacks.

**Not in this plan:**
- a separate SIGMAS or NOISE socket (passes declare `denoise.start`);
- a VAE or decode socket;
- pack-owned composition or splicing;
- other model families (LTX or Wan de-rope);
- data-dependent pass counts beyond a bounded `repeat`;
- MAINodes True Clock and DyRoPE, which patch the model class globally and are refused by Plan 66's test kit;
- per-branch model patches.

## Existing work and decision

`shared/planner.py` already derives ordered `sampling_passes()` and per-pass views. Kent's continuation cycles and MAINodes de-rope show that real H3 workflows are multi-pass, but today they hide passes inside one node or a hand-wired graph, where H3 cannot plan, check or explain them. An adversarial review of the five-socket contract found that de-rope could not be expressed without first-class passes, a media socket and a hold-capable time map. The owner placed pass execution in Release 17, after the single-pass contract ships in Release 16. Evidence: [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

Start after Plan 66 CC-13 and CC-14, Plan 70's arrangements and Plan 67 CS-13 have landed on the Release 17 base. [Tasks](tasks.md) run the pass record first, then the media socket and clock decisions in parallel. HP-10 implements the HP-4 examples. Confirm CS-14 before work that consumes it. Budget, provenance and `repeat` follow, and the de-rope proof pack and recipes come last. Recording this plan does not authorize implementation.

## Interfaces and handoff

**Consumes:** Plan 66's job record (`passes[]`, `branches[]`), extension contract, test kit and composition; Plan 70's arrangements and time map; Plan 67's three packs and stacking receipts; ComfyUI-MAINodes at a reviewed pin (the de-rope nodes).

**Produces:**
- multi-pass execution in one job;
- the runtime `media` socket;
- a composed, hold-capable time map;
- per-pass budget, consent and provenance;
- bounded `repeat`;
- the de-rope proof pack and recipes.

## Completion

CPU tests prove each of these:
- Two distinct provider selections stay isolated. A fresh reader can use the verified output and its selected range without the generation graph. An unsupported canvas change fails before claim.
- A two-pass job (generate, then re-denoise from `denoise.start` 0.55) runs from one request, with per-pass seeds and inputs in the receipt.
- A de-rope job stretches, re-denoises and recovers with the pinned MAINodes nodes. The recovered video has the real delivered length, kept frames are byte-exact against the source, and recovered audio is labelled soft.
- Reject a declared inverse with the wrong length, a missing time map or a budget violation before claim. Check measured maps before the next sampler and reject a wrong recovered length before publication.
- A Dials time curve lands at the same real-time moment in both passes.
- Edit-then-extend, refused in Release 16, compiles as one two-pass request.

Quality of de-roped motion is judged in a separately authorized live check.
