# Inputs — Release 16 friction sweep

[Plan](plan.md) · [Tasks](tasks.md) · [Items](items.md)

## Planning evidence

**Scope decision:** Accepted — the owner asked, on 29 November 2026 in [the session that wrote this pack](https://claude.ai/code/session_011EzfVz1fxxQPePJoDyr17s), for the following:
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

**Challenge:** Reviewed — [an independent high-judgment critique](./evidence/critique-2026-11-29.md) of the first draft (29 November 2026) found five problems:
- a contradiction in how fixes land;
- no freeze rule;
- rules copied into every pack instead of having one home;
- disposition rules with no precedence;
- an unbounded regression set.

All five were accepted and fixed: the rules moved into the sweep workstream, triage takes the first disposition that applies, and the regression re-run is limited to checks the wave touched. Two points were left to the owner, as D2 and D3: the landing route and the owner. Plan 95 records that only Plans 77 and 94 opt into a template in Dev, so its OT-20 merge should expect this `sweep` opt-in as well. This is noted here rather than edited into an active plan.

**Proof and limits:**
- The board's check rule makes every fix provable.
- The template is a declaration until Plan 95 integrates Otto's validation into `main`. Today `scripts/astrid_dev.py check` passes with it present.
- An agent-test case covers triage. The cases for the changed start and planning documents are re-run with this change.

**Review rounds:** None. The fixes are bounded, and each one is proved by its own check. The workstreams that run them had their critique before greenlight (see Challenge).

**Run start:**

- **Go:** the owner, 29 November 2026, in Claude session `session_011EzfVz1fxxQPePJoDyr17s`: "we should merge all the stuff we have done onto [the plan branch] … add everything we've already done into this plan as already done tasks … go through that process … where they basically validate the fixes", with the plan included in Release 16.
- **Covers:** cutting `release/16/plan-112`; recording the already-done fixes as board items, each with symptom, cause and fixed-check; wave 1, which validates them red then green, including FFmpeg as the default renderer (I17) and the restart deadlock (I18).
- **Plan SHA:** the astrid-dev commit that records this line.
- **Accountable:** `session_011EzfVz1fxxQPePJoDyr17s` (`p112-manager`), the manager and, for this outside-lane run, its orchestrator, on route S in auto permission mode; it did the work and holds its evidence.
- **Workers:** Codex, escalating Luna → Terra → Sol → Astra per the [sweep workstream](../../agent/roles/manager/sweep.md#escalate-dont-repeat), with Claude subagents where Codex cannot run. The owner allowed Codex full access (`-s danger-full-access`) for this run on 29 November 2026.
- **Release and landing:** astrid-agent, astrid-runtime and astrid-app land on `release/16/plan-112`, cut from `release/16/main`, with task branches `task/112/<id>`; the plan branch lands once in `release/16/main` by the plan PR (D2); astrid-dev lands by pull request to `main`.
- **May do alone:** cut and push the plan and task branches; merge a task after its proof passes on the merged tree; record waves and attempts on the board.
- **Needs the owner:** opening the plan PRs into `release/16/main`, which the Release 16 Lead merges; filing the cause notes; waves after wave 1.
- **Advisor:** none.
- **Check-ins:** board [banodoco/astrid-dev#2314](https://github.com/banodoco/astrid-dev/issues/2314) (`board: release 16 plan 112`), with an hourly STATUS; the hourly scheduled task `trig_011G5q83P31u7DVySg2FZXEq` runs in this session at :07. It ends when wave 1 closes or the owner says stop, and the manager cancels it then.
- **Remaining small fixes (run start 2):** the owner's go, 30 November 2026, in `session_011EzfVz1fxxQPePJoDyr17s` ("Take over astrid-dev Plan 112 from handoff.md"), after deciding to do every remaining small fix in Release 16. Accountable is the same session, as the sweep's manager, on route S, with Codex workers in four rolling slots (Luna first). Check-ins: every 30 minutes, a `send_later` reminder in this session that follows the sweep workstream's check-in steps, plus a STATUS on [#2314](https://github.com/banodoco/astrid-dev/issues/2314) after each one. Nothing lands on `release/16/main`.
- **Takeover (30 November 2026):** `session_011EzfVzRdcJhyrioRwQg6yH` took over from the first session, on the owner's go to run [the handoff](handoff.md). It is now **Accountable** for the sweep's remaining items (F5 onward), as manager on route S. Workers: Codex `codex exec` in four rolling slots, starting at Luna (`gpt-6-luna`), then Terra (`gpt-6.1-terra`), then Sol (`gpt-6.2-sol`), one band at a time and only after a worker fails. The manager reads each worker's `sweep-check` verdict and diff at the check-in and does not re-run its tests. Product work lands on `release/16/plan-112` only. Nothing is opened or merged to astrid-dev `main` until the whole plan is done; the plan stays `queued` until the owner names someone (D3). Check-ins: hourly (the platform's minimum) and whenever a worker finishes, in this session, with a STATUS on [#2314](https://github.com/banodoco/astrid-dev/issues/2314) after each.

## Owner decisions

D1. **Release placement.** Decided on 29 November 2026: Release 16. The owner said "This should go into release 16". The [brief](../../releases/16.md) lists this plan. It does not gate qualification. At the freeze (Thursday 3 December 2026, 09:00 Europe/Berlin), dispatch stops and open items move to Release 17, the hardening release.

D2. **Landing route.** Decided on 29 November 2026, as option (a). The owner said: "We should have a branch for this kind of specific project … and then once this whole project is done, that's when we should merge back to release 16 main." Waves land in batches on `release/16/plan-112`, which is where they are verified together. The plan branch lands once in `release/16/main`, by release steps 5–6. Option (b), per-item fix branches, is not used.

D3. **Owner.** Who is accountable for running this sweep: the Release 16 Lead, or a named manager. Pending.

D4. **Filing.** The cause notes, and the issues for frictions that have none, are prepared in SW-0a and SW-0b and filed at run start, not before. Recommendation: file them at run start.

D5. **Causes first.** Before any wave touches a cause's symptoms, the owner discusses its note, with the advisor's options. Recommendation: settle these two first, because both shape several items:
- the cause where the render host inherits the Runtime's environment and needs restarts;
- the cause where the preview does not match the render.

D6. **Clearing a stuck local task (I18).** Decided on 29 November 2026: an owner-confirmed clear, `tasks clear --confirm-stopped <id>`. The Runtime cannot prove on its own that a dead host's children stopped. The owner asked that the hint be offered only at the right moment; the design is in the [I18 record](attempts/I18.md#owner-decision-29-november-2026).

The slot limit and the wave order are the manager's calls under the [sweep workstream](../../agent/roles/manager/sweep.md), so they are not decisions for the owner.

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
