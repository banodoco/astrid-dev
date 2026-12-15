# Lane brief — Build the open timeline format

**Lane:** timeline-format
**Releases:** 18
**State:** running — standalone R18 build, bounded edits
**Go:** Owner, 12 Dec 2026. Complete the independent Plan 129 build through OCD-12. The contract, corpus, identity and clocks are verified. Use the owner-approved public repository `banodoco/teimlein` and free hosted CI for development. Hold new starts through the handover checkpoint. After the assignment is confirmed, the wait is cleared on main and preflight passes, admit only OCD-9b. No Astrid release landing, product changes, migration or publication. Paid use is limited to the [Claude Code handover ruling](#standing-rulings) for X cards.
**Orchestrator:** Claude Code Opus session `session_011EzfW1MVLxeEpteTpQCJqb`, signing `timeline-format-orchestrator`, and `timeline-format-deployer-manager` for dispatch. Planning moved at the [23:34 UTC HANDOVER](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662081279) on 12 Dec 2026 (Lead [decision](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7661943453)). Execution moved at the [dispatch HANDOVER](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662517383) at 00:05:42 UTC on 13 Dec, under the owner's go and the Lead's [execution decision](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662404484), acknowledged with a matching preview in [STATUS](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662575720). That covers dispatch and reservations on [#4075](https://github.com/banodoco/astrid-dev/issues/4075), proof acceptance, verified merges into Teimlein `release/18/plan-129` only, and Plan 129's X ledger (USD 1,000, separate from Release 18's). Check-ins every 15 minutes. The same Claude session takes read-only preparation under the [R19 handover](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-7664048304). The Codex reminder is off. No automatic rollback or restart.
**Reviewer:** a fresh independent read-only Claude Opus subagent or session per review, never an author of the work reviewed, reading exact ranges under the [review workstream](../../../agent/roles/manager/review.md); it replaces native Astra from the execution move (owner, 13 Dec 2026). RS1 and R limits are unchanged.
**Board:** [#4074, `board: lane timeline-format`](https://github.com/banodoco/astrid-dev/issues/4074) · [deployer #4075](https://github.com/banodoco/astrid-dev/issues/4075)

## Outcome

A creator can write, validate, inspect, edit and render a timeline in a clean environment without installing Astrid. A second developer can implement a reader and contribute a producer. Deliver a versioned specification, one portable implementation, text round trips, common operations, example clients, reference rendering, adapters and executable conformance evidence. The working name .tymelyne does not settle the grammar or the package name.

The whole build is here, including complex composition, alternatives and independent extension tests. The early six-second demo is a checkpoint. Only the reviewed OCD-12 package releases the product consumers.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [129 Open timeline format](../../../plans/129-open-creative-documents/plan.md) | 18 | Text, inspection and portable render verified. OCD-9b waits for the handover assignment. | `banodoco/astrid-dev: release/18/plan-129`; `banodoco/teimlein: release/18/plan-129` |
| [12 · Second engine](../../../plans/12-multiple-inference-routes/plan.md) | 18 | E1 after reviewed F3 lands, prior evidence is checked, CT-3 custody is resolved and the consumer replays the contract. W4 hands off the native entry | astrid-agent: `release/18/plan-12`; astrid-dev: `release/18/plan-12` |
| [17 · Author a tool](../../../plans/17-vibecomfy-extensibility/plan.md) | 18 | The owner lifted the pause for this slice. Start after F3, E1 and W4 land and replay. PG17-4 freezes the example | astrid-agent: `release/18/plan-17`; astrid-dev: `release/18/plan-17` |

Use the [independent delivery precedent](../../17/briefs/workspaces.md#plans-and-order). Keep planning and progress PRs on astrid-dev main. Use the upstream plan branch for implementation and [D13 and D14](../../../plans/129-open-creative-documents/inputs.md#owner-decisions) for the verified base and CI evidence. Keep its artifacts independently installable. Do not cut Astrid product branches here. The product patch need not wait for package publication.

## Queue

[Plan 129 execution units](../../../plans/129-open-creative-documents/tasks.md) own the work. The RS1 estimate is 52–75 engineering days, central 62, including investigation, comparison, demonstration and full handoff. Re-estimate after the design decision and demo. The five-day exercise may identify more design work.

## Bounded edits

Confirm the [dispatch assignment](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7661689013) with the Lead and record the sole deployer before clearing the wait. This preparation transfers no duties.

Build OCD-9b alone from the [verified plan tip](https://github.com/banodoco/teimlein/tree/5d4e344d8c2c9d7ab2a53cf40507798dbea41048) at `5d4e344d8c2c9d7ab2a53cf40507798dbea41048`. Verify the active role and routing records before admission. Preserve the current contract, examples, shared modules and test environment. Use §12 for atomic batch behavior. Its v0 catalogue omits a placement move, so test a guarded same-track move through the shared edit API and report it separately from wire compatibility. A move changes placement time without slipping the source or displacing a neighbour. Use §6.3 gap semantics. Preserve authored gap identity and optional data or refuse the edit. Never target a derived gap. Hold the demo until local and hosted verification on the merged plan tip.

## How it runs

**Option:** hosted with one [deployer](../../../agent/roles/dispatcher.md) for this lane. The [shared dispatch instructions](../../18/timeline-dispatch.md) govern the shared parent and each worker gate.

- **Start.** Follow [session setup](../../../agent/shared/workstreams/start-session.md). Before dispatch confirm the go on main, review budget, plan readiness, run limits, actual base and branch availability. Open the board and post the checks including evidence locations, independent repository decision status and which design tasks are permitted.
- **Dispatch.** Use the [deployer lane procedure](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md) and [routes](../../../agent/shared/run-contract.md#routing-and-bindings). Run only the admitted bounded edit card. Reconcile interfaces before parallel client and producer work. The owner authorized the full independent build. A local repository alone cannot satisfy hosted proof.
- **Proof.** The orchestrator verifies each focused case on the merged task tree. The orchestrator reruns the published examples on a fresh CPU environment with pinned dependencies, no Astrid checkout or credentials. Verify decoded frames and audio, command results, hostile or missing input diagnostics and independent interpretation. Record any hardware-dependent claim left open.
- **Reviews.** RS1 protects the grammar, extension boundary and implementation choice. R covers the combined standalone result before OCD-12. Record the agreed maxima in inputs before claiming work. Planning checks do not replace these reviews.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). After delegation the orchestrator merges task branches. The orchestrator accepts one immutable candidate. Land independent code by the agreed upstream PR route. The Lead handles any release branch and the owner controls publication. Send the exact accepted package to both consumers.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below once running.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 15 min, shared parent | Apply [D15](#editing-and-otio), report unresolved design choices and the first failing case | Lane closes or pauses |
| Programmatic dispatch | When authorized, every 10 min at :00 and ten-minute intervals thereafter | Recover holders first, then admit eligible work | Lane closes or pauses |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for 129, signs as above. One shared session handles both lanes using the separate lane identities. After activation it owns decisions, independent reviews and the final evidence package. It owns technical decisions. Under [upstream governance](https://github.com/banodoco/teimlein/blob/faace5a479586a94d2af2184a4432f8df1b77c16/GOVERNANCE.md) the orchestrator may merge tasks only after verifying the R18 changes and only into the Teimlein plan branch `release/18/plan-129`.
- **Deployer:** `timeline-format-deployer-manager`. Plans: 129. At most 3 open writers and 3 new starts per tick. Count all worker routes together against these limits. Dispatch eligible ordinary cards and relay replies. Refer exceptions, reviews and multi-repository proofs to the orchestrator. Use [deployer #4075](https://github.com/banodoco/astrid-dev/issues/4075). No plan managers.
- **Programmatic dispatch:** on
- **Ember:** on, at most 3 workers. Routing declaration only. Hold all starts until the lane is running, the owner has authorized work and the host passes preflight.
- **Reviewer:** the orchestrator obtains independent findings and records their disposition before releasing dependent work.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane scope, branch ordering and qualification.
- **Owner:** retains the decisions under Owner only. Owner approved at most one RS1 and two R rounds per plan on 12 Dec 2026. Only reviews within the current scope may start.

- **Manager board, Plan 129:** https://github.com/banodoco/astrid-dev/issues/4084

## Editing and OTIO

Apply [Plan 129 decision D15](../../../plans/129-open-creative-documents/inputs.md#owner-decisions) alongside D2 and OCD-6. Keep the v0 profile and one logical timeline. Creators and agents can edit one JSON revision through shared operations on stable IDs. Clients, producers and renderers need no OTIO-specific editing logic. The interchange layer derives native fields and gaps, checks consistency and reports loss. Nobody has to maintain a companion file.

- **Before dispatch or retry**, put the relevant behavior and a focused test in the card scope or proof before generating the worker packet. Forward native packets verbatim. Preserve the checks in progress PRs, reviews and handoffs.
- **Before acceptance**, trace the result back to that test. For example, trimming `C0/picture/u2` from 72 to 60 frames leaves the music and 144-frame duration intact. The 12 black frames follow from the trim alone.
- **At [OCD-9c](../../../plans/129-open-creative-documents/acceptance.md#café-twice)**, record three results separately on the plan and board before clearing dependent waits. Can a stock OTIO reader see the cut? Does the profile preserve a pinned first use when the default advances? Does import report a native-only timing change or stripped pin and preserve the original? Limit compatibility claims to demonstrated behavior.

If ordinary edits require duplicate updates, a second embedded timeline or OTIO logic in clients, record the smallest failing case and compare a native model with an OTIO adapter on that case. Propose any change of document authority separately with versioning and migration evidence. Continue independent work.

## Standing rulings

- **Plans 12 and 17 (Release 18 Lead, 13 Dec 2026, under the owner's delegation).** Go: run [Plan 12](../../../plans/12-multiple-inference-routes/tasks.md) (E1, W1–W4) and [Plan 17](../../../plans/17-vibecomfy-extensibility/tasks.md) (R18-0, PG17-1–4) as written, on boards [#4088](https://github.com/banodoco/astrid-dev/issues/4088) and [#4090](https://github.com/banodoco/astrid-dev/issues/4090). E1 dispatches once Plan 32 is on Agent `release/18/main`; the Lead then merges `release/18/main` into `release/18/plan-12` (merge, never rebase). GLM is uncapped (owner, 13 Dec 2026); start a fresh ledger for these plans and keep the USD 10 reservation per start as accounting, not as a cap. Worker sessions with Agent access push `task/12/*` and `task/17/*`; the Lead merges plan branches. A focused proof that is not on Agent's hosted allowlist may run locally under the network-block rule with your replay; landing still needs the hosted by-id comparison. E1 may edit `machine_host.py` and the ComfyUI-only guards where its dispatch needs it, named in its card scope; Plan 32 is complete. The repaired F3 counts as reviewed for Plan 12 D1; if Plan 32's final review (R) finds an F3 defect, E1 merges the fix. Plan 129 rules below still apply to Plan 129 only.

- **Plan 129 only (owner, 12 Dec 2026).** Start the design records branch from [astrid-dev main at 4945aad5](https://github.com/banodoco/astrid-dev/commit/4945aad5ce892d9b8ce80cf41aca3da3e5d85644). Leave the shared release branch untouched. Use draft records PRs for hosted proof. After inspection, integrate the verified task heads on the plan branch and record the exact merges for review and the eventual plan PR. Keep progress records on main. The later Go above supersedes the original RS1 stop. This ruling does not authorize a release landing.

- **Execution move (owner, 13 Dec 2026).** The owner gave the Claude session its go to run Plan 129 end to end ([REQUEST](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662385335)). From the dispatch HANDOVER, N runs on Muse Ember 1.1 Standard, Contributor off. X runs on GLM-5.4 on Modal through oh-my-pi with `scripts/glm_runner.py`: one attempt per start, USD 10 reserved, and Plan 129's own ledger with a USD 1,000 ceiling. S runs on a fresh Opus subagent. Reviews go to a fresh independent Opus reviewer instead of native Astra. Codex is not needed. Holders, review limits and R19 authority are unchanged. Where the next ruling or the 12 Dec owner bullet differ, this one wins.
- **Claude Code handover (owner, 12 Dec 2026).** After [verified transfer](../../../agent/shared/workstreams/hand-over-a-lane.md) of Plan 129 execution, keep N on Muse Ember 1.1 Standard with Contributor off, use GLM-5.4 via Modal for X and a fresh Claude Opus subagent per S card. This supersedes the earlier X/S author bindings at cutover. Keep existing holders, independent review bindings, review limits and R19 authority unchanged. See [dispatch checks](../timeline-dispatch.md#plan-129-on-claude-code).

  The owner approved a **separate USD 1,000 cumulative ceiling** for Plan 129 X cards on Modal, including retries and failed calls. This is the only exception to earlier no-spend rulings. It is independent of the three other lanes in [#4355](https://github.com/banodoco/astrid-dev/pull/4355). No reset on restart or handover. Ember and hosted proof must remain free.

- **Owner, 12 Dec 2026.** Supersedes the 11 December hold only within the Go above. The Codex parent supervises every 15 minutes. N stays on Ember Standard. X and S use native Astra at high and xhigh. Keep reviewers independent. No paid use or publication.

- **Placement only:** the complete independent build belongs here. Product integration belongs to [Release 19](../../19/briefs/timeline-integration.md) (owner, 11 Dec 2026).

## Context

- [Independent lane sense check](../evidence/timeline-format.md) and [cross-release check](../../19/evidence/timeline-handoff.md) cover the prepared design only.
- [Design principles](../../../plans/129-open-creative-documents/design-principles.md), [complex producer examples](../../../plans/129-open-creative-documents/standard-and-tooling.md) and [shared ownership](../../../plans/129-open-creative-documents/end-state.md) explain the contract. Keep producer execution external and explicit.
- [Acceptance cases and handoff](../../../plans/129-open-creative-documents/acceptance.md) define the comparison and the evidence Release 19 consumes. Use the [planning](../../../agent/shared/workstreams/plan.md) and [sense-check](../../../agent/shared/workstreams/sense-check.md) guides for unresolved design choices.

## Cut line and coordination

- **Never slips:** independent use, accurate timing, scoped changes, honest capability failures and the full agreed conformance package before handoff.
- **Slips first:** extra syntax shortcuts, language-specific optimizations and examples beyond the required cases. Defer the handoff if required cases fail. No automatic narrowing of Plan 129.
- **Other lanes:** sample the existing command and timing behavior from Plans 18, 75 and 76. Coordinate status and adapter examples with Plans 126, 125 and 128. Those teams keep their product surfaces. Return missing portable semantics here instead of adding private variants in Release 19.
- **CI:** reserve shared runners with the Lead. Run narrow cases locally. Stagger integrated checks with other lanes and record the exact revision under test. A busy runner is a wait, never evidence.

## Owner only

- Go and work limits, v0 scope, independent repository and licensing, ongoing stewardship, review budget, costs, publication and any reduction in acceptance criteria. No user media, product writes or migration in this lane.

## Launch

The owner launched the shared parent on 12 December. Confirm the current scope and existing holder before resuming. Carry [D15](#editing-and-otio) into the next dispatch and acceptance check. Send cross-lane and release questions to [the Release 18 Lead](https://github.com/banodoco/astrid-dev/issues/4341). Owner decisions remain reserved.

Use this for **read-only orientation** in a new or existing chat. For an authorized launch the owner personally sends the complete message from [Start a session](../../../agent/shared/workstreams/start-session.md#choose-the-first-message) after verifying the assignment, any transfer, release authority and lane go.

```text
You are the proposed orchestrator for timeline-format in Release 18. Open astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/timeline-format.md on main. Reply here only with the current assignment, governing constraints, recovery risks and next permitted action. Stay read-only.
```

## Status

[Owner approval](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7651951585) covers the full standalone scope. The owner retains ownership and publication control. The orchestrator manages development and verification until a permanent maintainer is appointed. Preserve the existing review budget and independent final review.

The [single RS1 round](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7646856482) closed. Both corrections and the representation comparison are in the [accepted evidence](https://github.com/banodoco/astrid-dev/tree/232950d85325708da30928fe3ff0ba5584982691/plans/129-open-creative-documents/evidence). Do not start another RS1. See [the approved terms](../../../plans/129-open-creative-documents/inputs.md#owner-decisions).

The contract, corpus, identity, clocks, editable JSON, inspection and portable render passed 348 local tests and the [combined checks](https://github.com/banodoco/teimlein/actions/runs/49038706724/job/150839663742). Independent decoding verified both 144-frame cuts and all 288,000 stereo sample pairs per cut. Confirm the public repository ID, exact plan base, free runner and permitted paths at preflight. Hold later cards until their evidence lands. Leave the shared release branch untouched.
