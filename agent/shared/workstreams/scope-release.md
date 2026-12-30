---
parent: otto:workstreams/release-lane-delivery
description: Prepare a new release. The incoming Lead reconciles carried work, proposes scope and lanes and obtains the owner’s decision before any start.
skill: true
---

# Prepare a new release

## When to use

For every release, before any of its plans start. It starts when the owner names the Lead, usually while the previous release is still running. The **incoming Lead** owns it and sets the release up. Anyone may pre-scope earlier, by researching a question, drafting a proposal or running a [sense check](sense-check.md). The incoming Lead picks that work up rather than redoing it.

## Outcome

`releases/<N>.md` has an Intent saying what users get, a proposed Included plans list with one sentence per plan, an order with its critical path, and a draft [qualification bar](release-qualification.md#the-bar). The owner accepts the scope by approving the Included plans pull request, or sends it back. Every carried entry, open release issue and open pull request has a disposition; each included plan's records match the locked scope, and each lane's brief is prepared and held for the owner's go.

## Inputs

- The served release, and the newest unpublished one.
- The page's **Moved in** table.
- Open issues labelled `release:<N>`, and friction logs from real runs.
- Open pull requests in astrid-dev and in every repository the release touches.
- The [plans catalog](../../../plans/index.md) and the [gaps](../../../vision/README.md).
- Any pre-scoping already on `main`.

## Procedure

**First appointment or successor?** Check the release number and the owner’s appointment. If there is no page, confirm the next number, copy the [release template](../../../templates/release/release.md) to `releases/<N>.md` as Draft and leave **Opened** at “not yet”. Record the appointed session and sign-off in **Release lead** and the **Lead** row in Lanes. Find or establish the Lead board under the [release procedure](release.md#how-a-release-runs). No previous holder means no handover. If another session holds the role, [take over as Lead](../../roles/leader/take-over-as-lead.md) first. If you already hold it, continue from the existing page and cursor. Scoping grants no lane launch.

1. **Orient.** Read [the Lead role](../../roles/leader.md), this release's page, the previous release's page, its Lead board, lane briefs and open PRs. Inventory an inherited machine or container before cleaning: remove only what is provably safe (merged, pushed, or yours) and list the rest for the owner. Until the previous release is Final, follow [the early work decision](#decide-what-can-start-early). Settle questions that touch both releases with the other Lead by message ([where the ruling lives](move-to-release.md#hand-over-at-release-close)).
2. **Start from what users have.** Name the served release and the newest unpublished one. Write in a few sentences what this release should give users that they don't have now. That is the page's Intent.
3. **Collect what is already asked for.** Run the [pick-up steps](move-to-release.md#pick-up-work-in-the-next-release) on the Moved in table, after `python3 scripts/astrid_dev.py sync` if the table is stale. Run [Triage](triage.md) on the release's open issues and frictions. Put small known fixes in a `Release <N> friction sweep` plan from the [sweep template](../../../templates/project/sweep/), proposed in Included plans with a [plan manager](../../roles/manager/sweep.md); if nothing needs sweeping, say so. The sweep does not gate qualification and stops at the freeze; deeper causes become cause notes for the owner. Sort open pull requests as in [take stock of open pull requests](release.md#take-stock-of-open-pull-requests). A finding that doesn't belong in this release goes through [Follow-up](follow-up.md).
4. **Ask the owner once, early.** Before drafting the proposal, ask the owner-only decisions in one message, each with your recommendation: include or move each Moved in entry, plans to add or move out, release size and how each lane runs. Record conversational acceptance with the owner's words, date and session link in the plan's `inputs.md` or the release page's Rulings.
5. **Check each plan against today's code.** Reconcile each carried or candidate plan's base, what has landed since its records were written, each card's state and its first unit. Where promise, size or premises are in doubt, have a fresh read-only reviewer answer: the user-facing promise in one sentence; what is done, with commits; what remains, marked must, should or later; first cards and file collisions; dependencies and order; closing proof; size and each owner decision with a recommendation. Aim for the smallest release that gives the Intent. Prefer extending an existing plan to adding one ([Plan](plan.md) for anything new).
6. **Research what the records can't answer.** Give bounded questions to helpers on the [run contract's routes](../run-contract.md#routing-and-bindings). A question that needs an independent, strong read goes to a [research chat](../../roles/manager/chatgpt-chats.md#research-and-review-chats). Every report lands on `main` under `releases/<N>/evidence/scoping/` ([Land](land.md)).
7. **Order by hard gates.** Name the real dependencies, shared writers and critical path. Each unit starts when its named prerequisites (a landing, freeze or release opening) are met and shared capacity (owner attention, a machine or CI) allows. No waves or manager caps for tidiness; don't serialise to make room for a refactor. Group plans sharing files, machines or dependencies, not themes ([lanes](../../roles/leader/lane-orchestrators.md#grouping-and-route-criteria)).
8. **Sense check at the release's tier, then decide.** Treat a release as [Tier 3](sense-check.md#three-complexity-tiers) unless it is small and reversible, and run the [tiered multi-lens sense check](sense-check.md#tiered-multi-lens-sense-check) on the proposed page and each plan whose scope changed: vision and strategy alignment, codebase reality, cross-plan seams and sequencing, anti-caution and anti-ceremony, end-user-in-the-chair UX, end-state elegance and deletion audit, and the [fresh-eyes convergence gate](sense-check.md#convergence-gate-tier-3). Every lens reads the live checkout ([Rule 0](sense-check.md#rule-0-live-tool-enabled-grounding)). Weigh each finding as its [After](sense-check.md#procedure) says; fix what you adopt, record each declined finding in one line ([taste filter](sense-check.md#anti-bloat-taste-filter)) and tell the owner what you declined and why.
9. **Lock the scope as records.** For each reviewed plan, put the review in `evidence/`, the owner's choices in `inputs.md`, and a first line in `tasks.md` telling the plan manager or the dispatcher lane's orchestrator to rewrite the cards to the locked scope as unit R<N>-0. Open one pull request that sets the Intent and the `## Included plans` list, with `Owner decision needed: accept Release <N> scope` in its description. Keep it in Draft until the [convergence gate](sense-check.md#convergence-gate-tier-3) passes, then mark it ready for the owner. Write the draft bar in `releases/<N>/qualification.md`.
10. **Prepare the lanes, then hold.** Propose groupings, record the split and write briefs by [lanes steps 1 to 3](../../roles/leader/lane-orchestrators.md#1-propose-two-or-three-groupings). Compare the [lane rehearsals](sense-check.md#rehearse-a-lane) against the release's critical path and cut line. Each lane rehearsal answers the four rehearsal questions; rerun it as a [delta rehearsal](#rehearse-a-change-to-the-lane) whenever the lane changes after. Each brief stays `prepared` until the owner's go on it. **The release opens before any lane runs:** once the owner has named the Lead and accepted the scope, the Lead records the owner's opening as `**Opened:** <D Mon YYYY>, owner (<link>)` on the release page; opening before the previous release is Final is the [early-start exception](#decide-what-can-start-early). The `lane-briefs` check refuses a running or paused lane in a Draft release without both lines. The owner then sends each launch ([lanes step 4](../../roles/leader/lane-orchestrators.md#4-the-owner-sends-each-launch)).

Preparing reads and records: it starts no plan, cuts no release or plan branch, changes no product code and publishes nothing. Accepting scope is the owner's decision.

## Completion

The [convergence gate](sense-check.md#convergence-gate-tier-3) passed before the Included plans pull request left Draft. The owner has approved it, or sent it back with reasons. Every carried entry, open `release:<N>` issue and open pull request has a disposition. **A carried lane that was live is carried running, not carried to standby.** When a cut or a scope move hands a working lane to this release, its plan, branch and session keep going: rewrite the lane brief to this release's brief, record the inherited `**Go:**` and confirm `**State:** running`, and do not let the lane end `prepared` or stop for a fresh launch — re-scoping a running lane is not a termination. A lane that genuinely stops is `paused` or `cancelled` with a reason, never silently parked at `prepared` with no owner. Every research report is on `main`. Every included plan's records match the locked scope; a fresh lane brief is prepared or the owner chose no lanes. Every release also names a standing contributions home — the REQUESTs on its Lead board ([`release contributions <N>`](release.md#track-release-contributions)), or, when it runs a sweep, that sweep's items board — and assigns it to an active lane (`fixes`, or the sweep's own lane) before any lane starts, so [every contribution has an owner from its first push](release.md#track-release-contributions).

## Decide what can start early

1. **Separate carried and fresh work.** For moved rows follow [pick up](move-to-release.md#pick-up-work-in-the-next-release), including recorded holds. Keep fresh implementation on HOLD during preparation. Scope acceptance alone grants no start.
2. **Compare bases.** The incoming Lead records the active release head and proposed base per repository. Check shared functions, pins and merge order. A disposable merge can expose conflicts. Verify behavior separately. Prefer the shared integration head and justify any project-specific base by what its consumer needs.
3. **Record an exception only on explicit owner direction.** Both Leads [record the ruling](move-to-release.md#hand-over-at-release-close) with the exact rows, pinned sources, isolated branches, writer order, capacity limits, stop conditions and destination. Protect the current release's CI and machines. Keep normal readiness, owner launch and spend gates. Land nothing from the new scope into the current release.
4. **Reconcile at opening.** Once the new release branch is cut, the designated integrator merges it into each authorised early branch. Confirm ancestry and pins, then rerun the affected proofs before dependent work proceeds.

## Rehearse a change to the lane

A lane rehearsal describes the lane as it was. Rehearse the delta again, before the change takes effect, when:

- **a plan is added** to the lane or the release;
- **a plan is carried** in from another release or out to one (a carried running lane is still rehearsed);
- **the integration base changes**: a new release head, a re-cut plan branch, a changed pin or lock, or another repository's base;
- **shared ownership changes materially**: a different writer for a hot-path file or package, a removal or rename of ground a sibling writes into, or a successor owner named or withdrawn.

The delta rehearsal is the changed part, not a new one. Compare the incoming plan's real delta (`git diff --name-status -M <release-head>...<plan-head>`, or its forecast Scope before it has a branch) with every sibling's by `python3 scripts/release_branches.py intersections <N> --clone <repository>=<path>` and `freshness <N>`, then re-answer the [four questions](sense-check.md#rehearse-a-lane) the change touches. Name the surviving owner of each shared path and the successor owner of each removal. Pack readiness, placement and the claim do not answer these. Link the result from the lane brief and record any change to its order. It reports intersections; it holds only an unresolved incompatible write or a removal with no successor owner, and serialises nothing else.
