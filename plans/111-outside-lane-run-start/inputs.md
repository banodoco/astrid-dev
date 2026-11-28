# Inputs — Start a run outside a lane

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — On 28 November 2026, in the Plan 110 planning session, the owner reviewed a hand-written manager handoff, asked where it should be documented, said "I think we should have a path for starting outside of the lane, which this would be", and asked for that path to be written up together with what had been missed ([ledger](../../docs/ledger/2026-11-28-hand-written-outside-lane-start.md)). Next: critique, then D1–D3 and a recorded greenlight.

**Prior art:** Read on astrid-dev main at `4b4a15e2`.
- `agent/shared/workstreams/start-session.md` (Plan 108, L-9 to L-14): one start workstream for every role; the launch line has exactly three parts; "Manager, outside a lane" reads its brief from the plan's `inputs.md` `Run start` and `tasks.md`; the start check refuses a plan whose `Run start` does not name the session with the owner's go.
- `agent/roles/orchestrator.md` "Path 1: start a project" step 3 still lists the plan path, release, branches, versions, limits, tests, advisor and route, and says "Send all of this in the start message, not a long brief". Its "The start message" section defers to `start-session.md` for the launch line. The two documents disagree on what a manager is given.
- `templates/project/inputs.md`: `Run start` is one prose line whose fields are described in a sentence. `orchestrator.md` adds the manager route and check-in cadence; `whole-project.md` adds the Codex-manager opt-in.
- `templates/release/lane.md` and the lane-brief check (Plan 108, L-3 and L-7) give lane runs fixed fields (Go, How it runs, Roles, Owner only, Launch) and a structure check. Outside-lane runs have no equivalent.
- `docs/project-format.md`: a plan changing only astrid-dev may declare `Run route: astrid-dev-only`; a plan touching a product repository still needs release placement.
- Branches on 28 November 2026: astrid-app has `release/14/main` to `release/16/main`; poms_packs has no `release/*/main` and lands pack work on `main` (for example `5134312`, `81c60a3`). Releases 17 and 18 are Draft.
- The Plan 110 session: three revisions of the plan's source identities in one evening because the owner pushed to the same paths; owner decisions captured by hand across many turns; a hand-written start message that left `Run start` as `Pending` and named branches that do not exist.

**Approach:** Keep Plan 108's design and fill its one gap. A single plan outside a lane keeps its brief in `inputs.md`, gains a field contract and a check, and gets one procedure with a read-only preflight. Alternatives: run every plan as a lane of one (one template, but it needs the Lead and an orchestrator for a single plan); leave `Run start` as prose and rely on the start check (it catches only a missing go, not a missing release, branch or limit); a hand-written brief template (repeats the plan, as the ledger entry shows).

**Challenge:** Pending — this changes astrid-dev's own checks and workflows, so the [planning workstream](../../agent/shared/workstreams/plan.md) requires an independent critique. Next: a fresh advisor checks the field list against `start-session.md`, the preflight's scope, and whether ORS-4 should be smaller.

**Proof and limits:** The preflight reports and changes nothing. The proof is `run prepare 110` on real state, fixture tests for the check, and Plan 110's run actually prepared with the new path. Creating sessions still follows `start-session.md`; this plan adds no authority.

**Review rounds:** Pending — recommend one final round R, because the plan changes astrid-dev checks and the start path every run uses. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: after greenlight, record the date, tasks, accountable session, what it may do without asking, what needs the owner, and the advisor.

## Owner decisions

- D1 — Where a single plan's run brief lives. Recommend: the plan's `inputs.md` `Run start`, with fixed fields and a check. Alternative: a lane of one, with a lane brief.
- D2 — Landing rule for repositories with no release branches (today poms_packs). Recommend: pack work lands by PR into the repository's `main`, and a release pins the pack commit it ships; the preflight reads this rule instead of demanding `release/<N>/main`. Alternative: create `release/<N>/main` in poms_packs for each release.
- D3 — Release, accountable session and priority for this plan. Recommend: astrid-dev-only, ordinary queue, ahead of Plan 110's run so its first use is Plan 110.

## Source identities

| Repository / ref | Exact commit | Role |
| --- | --- | --- |
| astrid-dev main | `4b4a15e20cd5a2913215712ef091da24383c54a8` | Start-session workstream, templates, role documents and checks at proposal |

## References

- [Plan 108: Lane briefs](../108-lane-briefs/plan.md), [start-session workstream](../../agent/shared/workstreams/start-session.md), [lane template](../../templates/release/lane.md), [project format](../../docs/project-format.md), [ledger: hand-written lane dispatch](../../docs/ledger/2026-11-28-hand-written-lane-dispatch.md).
- First user: [Plan 110](../110-app-demo-primitive/plan.md).
