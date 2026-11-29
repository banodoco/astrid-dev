# Inputs — Release 16 friction sweep

[Plan](plan.md) · [Tasks](tasks.md) · [Items](items.md)

## Planning evidence

**Scope decision:** The owner asked, on 29 November 2026 in the session that wrote this pack, for the following:
- a wave-based way to fix bugs and frictions, with a test for each, managed a few at a time;
- a triage step that tells fixes from symptoms of deeper problems;
- the result to go into Release 16, prepared but not started ("you're not to execute this just yet").

**Prior art:**
- [Bug fixing](../../agent/shared/workstreams/bugfix.md) handles a single incident.
- [Iterate](../../agent/shared/workstreams/iterate.md) handles a single change.
- The live loop ([live-loop](../../agent/roles/manager/live-loop.md), Plan 77) discovers its tasks by measurement.
- [Synthesize, don't react](../../agent/shared/workstreams/improve.md#synthesize-dont-react) groups findings by cause, but only for documents.
- [Plan 97](../97-extensible-project-templates/plan.md) designed project templates. It was absorbed into Plan 95, whose OT-11 and OT-12 shipped Otto's `template.toml` seam with `standard`, `loop` and a fixture-only third template.
- Nothing ran many known fixes with per-item checks. Nothing routed clusters of symptoms to a deeper investigation.

**Approach:**
- Reuse the template seam rather than build a mechanism. A `sweep` template adds one board document (`items.md`, whose headings are in `templates/sweep/template.toml`).
- Add one manager child workstream that runs it, and one shared triage workstream that builds it.
- Triage reuses the cause-grouping method from Improve, rather than restating it.
- The planning workstream and the start page link to triage. Nothing else is formally connected.

Rejected alternatives:
- a plan per bug, which is too heavy;
- a plain issue list, which has no check, no waves and no cause routing;
- extending the loop template, whose tasks are discovered rather than known, with a different stop rule.

**Challenge:** Pending — an independent simplification critique is required, because this changes astrid-dev's workstreams. Next: brief the advisor with the diff, not this summary, before seeking greenlight.

**Proof and limits:**
- The board's check rule makes every fix provable.
- The template is a declaration until Plan 95 integrates Otto's validation into `main`. Today `scripts/astrid_dev.py check` passes with it present.
- No agent-test case covers triage or sweep yet. Next: add one case each before the first run.

**Review rounds:** None for the fixes, which are bounded, and each is proved by its own check. One review of the triage and sweep workstreams is recommended before their first real use, as the challenge above.

**Run start:** Pending — No run is authorized. Next: when the owner starts a run outside a lane, record the fields in the [template](../../templates/project/inputs.md) once in this line.

## Owner decisions

D1. **Slot limit.** Recommendation: four items in flight.

D2. **Release placement.** Decided on 29 November 2026: Release 16. The owner said "This should go into release 16". The [brief](../../releases/16.md) lists this plan.

D3. **Already-fixed frictions.** About a dozen frictions were fixed during the run, on local branches (named on the board). Wave 1 re-proves them and lands them through `release/16/plan-112`. Recommendation: land them first, since they need only verification.

D4. **Filing.** The cause notes, and the issues for frictions that have none, are prepared in setup tasks, not filed yet. Recommendation: file them at run start.

D5. **Causes.** The owner discusses each cause note with the advisor's options before any wave touches its symptoms. Recommendation: settle first the Runtime-environment and restart cause, then the preview-versus-render cause. Both shape several items.

## Source identities

The board was triaged against `release/16/main`:
- astrid-agent `4e805b23`;
- astrid-runtime `643169e`;
- astrid-app `50c65a1`;
- VibeComfy and astrid-pinokio at their local heads on 29 November 2026.

The fix branches named on the board are local to the authoring session until pushed. Each wave records its own base.

## References

- [Triage workstream](../../agent/shared/workstreams/triage.md)
- [Sweep workstream](../../agent/roles/manager/sweep.md)
- [Sweep template](../../templates/sweep/items.md)
- Issues filed from the run: #2293 to #2297
