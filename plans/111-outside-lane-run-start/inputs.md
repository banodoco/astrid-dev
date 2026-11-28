# Inputs — Start a run outside a lane

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Pending — On 28 November 2026, in the Plan 110 planning session ([session](https://claude.ai/code/session_011EzfVz36HWvaAAYCWA8ow8)), the owner reviewed a hand-written manager handoff, said "I think we should have a path for starting outside of the lane, which this would be", asked that such friction be filed as GitHub issues labelled `meta` ([#2118](https://github.com/banodoco/astrid-dev/issues/2118)) rather than process-ledger entries, asked for a lower bar for holding planning PRs, and accepted the recommendations on D1–D3. The owner started the run the same evening. Next: the run's first step is the independent critique; once it is recorded under Challenge, the manager marks this Accepted, citing this session and the critique.

**Prior art:** Read on astrid-dev main at `4b4a15e2`.
- `agent/shared/workstreams/start-session.md` (Plan 108, L-9 to L-14): one start workstream for every role; the launch line has exactly three parts; "Manager, outside a lane" reads its brief from the plan's `inputs.md` `Run start` and `tasks.md`; the start check refuses a plan whose `Run start` does not name the session with the owner's go.
- `agent/roles/orchestrator.md` "Path 1: start a project" step 3 still lists the plan path, release, branches, versions, limits, tests, advisor and route, and says "Send all of this in the start message, not a long brief". Its "The start message" section defers to `start-session.md` for the launch line. The two documents disagree on what a manager is given.
- `templates/project/inputs.md`: `Run start` is one prose line whose fields are described in a sentence. `orchestrator.md` adds the manager route and check-in cadence; `whole-project.md` adds the Codex-manager opt-in.
- `templates/release/lane.md` and the lane-brief check (Plan 108, L-3 and L-7) give lane runs fixed fields (Go, How it runs, Roles, Owner only, Launch) and a structure check. Outside-lane runs have no equivalent.
- `docs/project-format.md`: a plan changing only astrid-dev may declare `Run route: astrid-dev-only`; a plan touching a product repository still needs release placement.
- Branches on 28 November 2026: astrid-app has `release/14/main` to `release/16/main`; poms_packs has no `release/*/main` and lands pack work on `main` (for example `5134312`, `81c60a3`). Releases 17 and 18 are Draft.
- The process ledger: started on 7 November 2026 as one table (`docs/process-ledger.md`, frozen on 8 November), then one file per entry under `docs/ledger/` with a format check (`scripts/check_docs.py`, check `ledger`); 116 entries on 28 November. `agent/shared/workstreams/improve.md` names it the home for friction in astrid-dev, while issues are for the product. Instructions to add an entry: `improve.md` (home table, steps 1 and 6, Audit), `agent/roles/orchestrator.md` ("Improve astrid-dev as you go"), `agent/guides/codex-in-claude-cloud/manager-brief.md` (before a Codex manager ends), `agent/shared/workstreams/green.md`, `agent/README.md`. No `meta` label existed; GitHub created one, without a description, when [#2118](https://github.com/banodoco/astrid-dev/issues/2118) was filed. Agent tests covering those documents: `improve-changes-workstream`, `runs-agent-tests-before-launch`, `h3-orchestrator-start`.
- The Plan 110 session: three revisions of the plan's source identities in one evening because the owner pushed to the same paths; owner decisions captured by hand across many turns; a hand-written start message that left `Run start` as `Pending` and named branches that do not exist.

**Approach:** Keep Plan 108's design and fill its one gap. A single plan outside a lane keeps its brief in `inputs.md`, gains a field contract and a check, and gets one procedure with a read-only preflight. Alternatives: run every plan as a lane of one (one template, but it needs the Lead and an orchestrator for a single plan); leave `Run start` as prose and rely on the start check (it catches only a missing go, not a missing release, branch or limit); a hand-written brief template (repeats the plan, as the ledger entry shows).

**Challenge:** Pending — this changes astrid-dev's own checks and workflows, so the [planning workstream](../../agent/shared/workstreams/plan.md) requires an independent critique. Next: it runs as the run's first step, before ORS-1: a high-judgment reviewer checks the field list against `start-session.md`, the preflight's scope, and whether ORS-4 should be smaller; the manager records the findings and dispositions here and brings the host any finding that changes the outcome.

**Proof and limits:** The preflight reports and changes nothing. The proof is `run prepare 110` on real state, fixture tests for the check, and Plan 110's run actually prepared with the new path. Creating sessions still follows `start-session.md`; this plan adds no authority.

**Review rounds:** One final round R, accepted with D1–D3 on 28 November 2026.

**Run start:** owner-authorized. Go: the owner, 28 November 2026, in the planning session (https://claude.ai/code/session_011EzfVz36HWvaAAYCWA8ow8): "Yeah, please merge it in … I'm happy to agree with your recommendations on D1 to D3. And yeah, I think for this we should just create a codex sub agent here as the manager, and then for you to check it on that every hour." Covers: the critique, ORS-1 to ORS-7 and R; ORS-5 also needs the owner's answers to Plan 110's open decisions. Plan SHA: astrid-dev `main` at the merge of the PR that records this line; the manager records the exact SHA in Source identities. Accountable: session `session_011EzfVz36HWvaAAYCWA8ow8`, which hosts a Codex manager (chosen because the owner asked for one) and answers for the run. Manager route X: it changes astrid-dev's own checks and the start path every run uses, and must judge de-duplication across role documents. Workers: the Codex manager's own sub-agents on each card's route, with review on the high-judgment Codex model; model IDs in the run's git-ignored `run.yaml`. Release and landing: `Run route: astrid-dev-only`; cut `project/111-outside-lane-run-start` from the Plan SHA, task branches `p111/<task>` from it; the final project PR into `main` goes to the host. May do alone: the critique and its dispositions; dispatch and integrate the cards; merge task branches into the project branch after the merged tree passes the card's focused proof; open and merge `tasks.md` progress PRs on a passing check; run the covering agent tests and commit their run sheet; set the `meta` label's description. File friction as a `meta` issue, not a process-ledger entry (this overrides the ledger step in `manager-brief.md`). Needs the owner: merging the project branch into `main`; any change outside astrid-dev; any change to lane briefs or Plan 108's contract; editing existing `docs/ledger/` entries beyond `Resolved by:`; scope or completion changes; the answers ORS-5 needs for Plan 110. Advisor: none beyond the host; questions go to the host through the run mailbox. Check-ins: the host's hourly check-in re-arms the keep-alive, posts STATUS on the board and reports to the owner (the owner removed the separate 20-minute hosting check-in on 29 November 2026); the run ends at the project PR.

## Owner decisions

- D1 — Where a single plan's run brief lives. **Decided 28 November 2026: as recommended.** Recommend: the plan's `inputs.md` `Run start`, with fixed fields and a check. Alternative: a lane of one, with a lane brief.
- D2 — Landing rule for repositories with no release branches (today poms_packs). **Decided 28 November 2026: as recommended.** Recommend: pack work lands by PR into the repository's `main`, and a release pins the pack commit it ships; the preflight reads this rule instead of demanding `release/<N>/main`. Alternative: create `release/<N>/main` in poms_packs for each release.
- D3 — Release, accountable session and priority for this plan. **Decided 28 November 2026: as recommended, run now by a Codex manager hosted in the planning session.** Recommend: astrid-dev-only, ordinary queue, ahead of Plan 110's run so its first use is Plan 110.

## Source identities

| Repository / ref | Exact commit | Role |
| --- | --- | --- |
| astrid-dev main | `4b4a15e20cd5a2913215712ef091da24383c54a8` | Start-session workstream, templates, role documents and checks at proposal |

## References

- The friction this plan answers: [#2118](https://github.com/banodoco/astrid-dev/issues/2118).
- [Plan 108: Lane briefs](../108-lane-briefs/plan.md), [start-session workstream](../../agent/shared/workstreams/start-session.md), [lane template](../../templates/release/lane.md), [project format](../../docs/project-format.md), [ledger: hand-written lane dispatch](../../docs/ledger/2026-11-28-hand-written-lane-dispatch.md).
- First user: [Plan 110](../110-app-demo-primitive/plan.md).
