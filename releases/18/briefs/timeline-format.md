# Lane brief — Build the open timeline format

**Lane:** timeline-format
**Releases:** 18, continuing in 19
**State:** done — Plans 129 ([#5922](https://github.com/banodoco/astrid-dev/pull/5922)), 12 ([#5925](https://github.com/banodoco/astrid-dev/pull/5925)), and 17 ([#5899](https://github.com/banodoco/astrid-dev/pull/5899)) are all `Status: done` on `main` (Release 18 Lead, 24 Dec 2026).
**Go:** Owner, 12 Dec 2026, independent Plan 129 through OCD-12 with public `banodoco/teimlein` and free hosted CI. The Lead moved the scoped Agent work for 12 and 17 here on 13 December under owner delegation. Follow the [separate rulings](#standing-rulings) on writes, merges and X spending. Recover from the [pause inventory](#recovery) only after authorized resume. No migration or publication.
**Orchestrator:** EC2 host `i-04f6b91b97ad62f87`, signing `timeline-format-orchestrator` for 129, 12 and 17 (supervising from this host since 20 Dec 2026; retired former [Terra on Codex Cloud](codex://threads/6b20d270-ac6c-83eb-9cf9-a4dd82042045) thread `6b20d270-ac6c-83eb-9cf9-a4dd82042045`). The [owner assigned the new holder](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7724888757) on 15 Dec 2026. The [Lead verified the destination](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7724906420). The controller of record is EC2 host `i-04f6b91b97ad62f87`, running the lane's dispatcher `timeline-format-deployer-manager` (single-writer custody taken here under Lead R292.1, 22 Dec 2026, after `fixes-orchestrator` confirmed 0 processes/timers on the former controller `i-08f6c995931bfd254` at [#4423/7944689028](https://github.com/banodoco/astrid-dev/issues/4423#issuecomment-7944689028); Lead R209(1), 20 Dec 2026: the orchestrator writes its own permit and registers one application-managed supervisor; no separate deployer verification is owed, and the earlier Claude Code Opus `session_011EzfW1MVLxeEpteTpQCJqb` custody check is closed). Planning moved at the [23:34 UTC HANDOVER](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662081279) on 12 Dec 2026 (Lead [decision](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7661943453)). Execution moved at the [dispatch HANDOVER](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662517383) at 00:05:42 UTC on 13 Dec, under the owner's go and the Lead's [execution decision](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662404484), acknowledged with a matching preview in [STATUS](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662575720). That covers dispatch and reservations on [#4075](https://github.com/banodoco/astrid-dev/issues/4075), proof acceptance, verified merges into Teimlein `release/18/plan-129` only, and Plan 129's X ledger (USD 1,000, separate from Release 18's). Release 18 parent check-ins are hourly from restart. That Claude session retains read-only preparation under the [R19 handover](https://github.com/banodoco/astrid-dev/issues/4076#issuecomment-7664048304). The Codex reminder is off. No automatic rollback or restart.
**Reviewer:** a fresh independent read-only Claude Opus subagent or session per review, never an author of the work reviewed, reading exact ranges under the [review workstream](../../../agent/roles/manager/review.md); it replaces native Astra from the execution move (owner, 13 Dec 2026). RS1 and R limits are unchanged.
**Board:** [#4074, `board: lane timeline-format`](https://github.com/banodoco/astrid-dev/issues/4074) · [deployer #4075](https://github.com/banodoco/astrid-dev/issues/4075)

## Lane North Star

- **North star:** Anyone can write, validate, inspect, edit and render a timeline in a clean environment without installing Astrid, from one versioned specification.
- **Proof it moved:** Text round trips, common operations, example clients, reference rendering, adapters and executable conformance evidence, released only through the reviewed OCD-12 package.
- **Not this lane:** The working name .tymelyne settling the grammar or the package name, and the early six-second demo standing in for the reviewed package.

## Outcome

A creator can write, validate, inspect, edit and render a timeline in a clean environment without installing Astrid. A second developer can implement a reader and contribute a producer. Deliver a versioned specification, one portable implementation, text round trips, common operations, example clients, reference rendering, adapters and executable conformance evidence. The working name .tymelyne does not settle the grammar or the package name.

The whole build is here, including complex composition, alternatives and independent extension tests. The early six-second demo is a checkpoint. Only the reviewed OCD-12 package releases the product consumers.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [129 Open timeline format](../../../plans/129-open-creative-documents/plan.md) | 18 | OCD-12 accepted. Reconcile the final receipt only. | `banodoco/astrid-dev: release/18/plan-129`; `banodoco/teimlein: release/18/plan-129` |
| [12 · Second engine](../../../plans/12-multiple-inference-routes/plan.md) | 18 | E1 after reviewed F3 lands, prior evidence is checked, CT-3 custody is resolved and the consumer replays the contract. W4 hands off the native entry | astrid-agent: `release/18/plan-12`; astrid-dev: `release/18/plan-12` |
| [17 · Author a tool](../../../plans/17-vibecomfy-extensibility/plan.md) | 19 | Carried to Release 19 under Option A + B2 (owner, 23 Dec 2026; cut 23 Dec 2026 from `release/18/plan-17` at `f293b88acc`); continue under `release-19-lead` (`#5140`) with no Stage-2 PR against `release/18/main`. | astrid-agent: `release/19/plan-17`; astrid-dev: `release/18/plan-17` |

For 129 only, use the [independent delivery precedent](../../17/briefs/workspaces.md#plans-and-order). Keep planning and progress PRs on astrid-dev main. Use the upstream plan branch for implementation and [D13 and D14](../../../plans/129-open-creative-documents/inputs.md#owner-decisions) for the verified base and CI evidence. Keep its artifacts independently installable. Do not cut Astrid product branches here. The product patch need not wait for package publication.

## Queue

[129 · independent timeline](../../../plans/129-open-creative-documents/tasks.md) · [12 · second engine](../../../plans/12-multiple-inference-routes/tasks.md) · [17 · tool authoring](../../../plans/17-vibecomfy-extensibility/tasks.md)

## Recovery

Follow the [release ruling](../../18.md#rulings) and [resume procedure](../../../agent/shared/workstreams/resume-a-release.md). Confirm the owner's scope, Lead RESUME on #6098 and #4074, verified handover and owner launch before restoring this lane. Preserve Release 17 priority, freezes and carve-outs.

1. Reconcile the [pause inventory](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7678115533) with #4075, each plan board and [dispatcher state](../../../docs/task-dispatch.md#recover-a-timer-or-transfer-hosts). With the Lead and portable-generation check both hosts, schedules, holders, permits and outstanding receipts for 12 and 17. Hold both until any old writer has stopped, retained work is accounted for and only timeline-format covers them. Refresh the scoped permit against the current brief.
2. **E1 recovery is complete — verified 24 Dec 2026; the parked `7488101504` is superseded, so do not chase it.** [Plan 32 landing](https://github.com/banodoco/astrid-agent/pull/801) is MERGED to `release/18/main` `20a90665a9`. E1 is MERGED as `b5bded76a067` (PR #843, delivery head `82d4e8a5`, proof run 49820952563 success on the exact head, independent Opus ACCEPT `#4341/7788334912`), and `release/18/main` is merged forward into the plan branch. Every [Plan 12](../../../plans/12-multiple-inference-routes/tasks.md) row is `[x]`, including `R` ACCEPT 1 of 1. Its four E1 review claims remain unowned follow-up, recorded on [#4074](https://github.com/banodoco/astrid-dev/issues/4074).
3. After reviewed W4 lands and replays, hand it to portable-generation for IP2. Only then is 17/R18-0 eligible under [D1](../../../plans/17-vibecomfy-extensibility/inputs.md#owner-decisions). Return PG17-4 for IP4 and managed selection. Preserve the wider Plan 17 pause.
4. Reconcile [129’s final report](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7678783583) with [OCD-12 acceptance](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7667473469). No repeat of OCD-9b, new review or publication. Keep the Release 19 watch read-only.

## Bounded edits

[OCD-9b](https://github.com/banodoco/astrid-dev/issues/4084#issuecomment-7662869044) is complete. Retain the §12 atomic batch and §6.3 gap behavior as evidence. The guarded same-track move is callable through the shared edit API only. Preserve authored gap identity, placement and source semantics and distinguish that evidence from wire compatibility.

## How it runs

**Option:** hosted with one [programmatic dispatcher](../../../docs/task-dispatch.md) for this lane. The [dispatch instructions](../timeline-dispatch.md) govern each worker gate and the separate Release 19 watch.

- **Host board env (Lead, R207, 20 Dec 2026).** Every host exports `OTTO_BOARD_SEND_STORE="$HOME/.local/state/astrid-dispatch/board-send.sqlite3"` and `OTTO_BOARD_POSTER="astrid-worker-c954b8f9"` before any board command.
- **Start.** Verify preflight, one controller, board receipts, exact repository and base, free provider window and remaining review limits. Restore authorized check-ins and post STATUS. Paid work requires confirmed authority and limits in the Lead’s RESUME and a resumed lane STATUS.
- **Dispatch.** At activation follow [Launch the queue](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Follow the [hourly reporting rules](../evidence/role-handoffs.md#dispatch-and-reporting), the [programmatic check-in](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in) and [route bindings](../timeline-dispatch.md#model-binding-and-capacity). Preserve the distinct X ledgers and hold unsupported routes. Do not start a parallel queue or substitute another model, except the authorised DeepSeek switch for new `N` starts after the Ember free window (see Standing rulings).
- **Proof.** For 12 and 17 follow the [Lead’s Agent ruling](#standing-rulings), including the hosted comparison. For 129 retain the verified independent CPU examples, decoded frames and audio, diagnostics, conformance evidence and hardware limits.
- **Merges.** Follow the [pipeline](../../../agent/shared/pipeline.md#branches-and-pull-requests). The upstream task merge grant is confined to the Teimlein plan branch. Preserve the accepted package for both consumers. The Lead handles release landings and the owner controls publication.
- **Reviews.** Keep independent reviews outside author permits. Plans 12 and 17 each allow one final R within the approved slice. Plan 129 used its one RS1 and both R rounds.
- **Check-ins.** Follow [check-ins](../../../agent/shared/workstreams/check-in.md) and the schedule below once running.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Parent check-in | 60 min | Reconcile E1, handoffs, waits and proofs. Apply [D15](#editing-and-otio) to Plan 129 only | Lane closes or pauses |
| Programmatic dispatch | When authorized, every 10 min at :00 and ten-minute intervals thereafter | Recover holders first, then admit eligible work | Lane closes or pauses |

## Roles

- **Orchestrator:** accountable for 129, 12 and 17. Follow [upstream governance](https://github.com/banodoco/teimlein/blob/faace5a479586a94d2af2184a4432f8df1b77c16/GOVERNANCE.md) for Teimlein only. Preserve the Lead's Agent merge authority. May merge the task branches into the plan branch on a green merged-tree focused proof and record closes with `--as orchestrator` for this lane's plans (129, 12, 17 — Plan 17's branch is now `release/19/plan-17` under Release 19); the Release Lead still handles plan landings into `release/18/main` (Lead R319.3, 23 Dec 2026; supersedes the stale 178-commits-behind #5734).
- **Dispatcher:** `timeline-format-deployer-manager`. Plans: 129, 12, 17. No cap on open writers and no cap on new starts per tick (owner, 16 Dec 2026). Refer exceptions, reviews and multi-repository proofs to the orchestrator. Use [dispatcher #4075](https://github.com/banodoco/astrid-dev/issues/4075). No plan managers.
- **Programmatic dispatch:** on
- **Ember:** on. Routing declaration only. Hold all starts until the lane is running, the owner has authorized work and the host passes preflight.
- **Reviewer:** the orchestrator obtains independent findings and records their disposition before releasing dependent work.
- **Advisor:** use the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run). The Lead handles cross-lane scope, branch ordering and qualification.
- **Owner:** retains the decisions under Owner only. Keep the plan-specific review limits and consumed counts above.

- **Plan board, Plan 129:** https://github.com/banodoco/astrid-dev/issues/4084
- **Plan board, Plan 12:** https://github.com/banodoco/astrid-dev/issues/4088
- **Plan board, Plan 17:** https://github.com/banodoco/astrid-dev/issues/4090

## Editing and OTIO

Apply [Plan 129 decision D15](../../../plans/129-open-creative-documents/inputs.md#owner-decisions) alongside D2 and OCD-6. Keep the v0 profile and one logical timeline. Creators and agents can edit one JSON revision through shared operations on stable IDs. Clients, producers and renderers need no OTIO-specific editing logic. The interchange layer derives native fields and gaps, checks consistency and reports loss. Nobody has to maintain a companion file.

- **Before dispatch or retry**, put the relevant behavior and a focused test in the card scope or proof before generating the worker packet. Forward native packets verbatim. Preserve the checks in progress PRs, reviews and handoffs.
- **Before acceptance**, trace the result back to that test. For example, trimming `C0/picture/u2` from 72 to 60 frames leaves the music and 144-frame duration intact. The 12 black frames follow from the trim alone.
- **At [OCD-9c](../../../plans/129-open-creative-documents/acceptance.md#café-twice)**, record three results separately on the plan and board before clearing dependent waits. Can a stock OTIO reader see the cut? Does the profile preserve a pinned first use when the default advances? Does import report a native-only timing change or stripped pin and preserve the original? Limit compatibility claims to demonstrated behavior.

If ordinary edits require duplicate updates, a second embedded timeline or OTIO logic in clients, record the smallest failing case and compare a native model with an OTIO adapter on that case. Propose any change of document authority separately with versioning and migration evidence. Continue independent work.

## Standing rulings

- **Lane closed — end condition met (`R347.1`):** `State: done` is terminal and the `timeline-format` lane is closed (Plans 129, 12 and 17 are `Status: done` with 0 unchecked rows; R19 `timeline-integration` runs independently on `#4076`; Plan 12 E1 follow-up claims handed to `release-19-lead` at [`#5140/8054014091`](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8054014091)); the relay operator (`owner-proxy` / `@peteromallet` / Chairman) is authorized to disable `astrid-r18-timeline-format-1h` and `astrid-r18-timeline-format-board-wake-canary` and stop `i-04f6b91b97ad62f87`, and until cutover any surviving wake posts only a 1-line idle heartbeat on `#4074` with zero workers, timers, writes, PRs or re-escalations (Release 18 Lead, 25 Dec 2026, [`#4341/8054281192`](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-8054281192)).

- **Plans 12 and 17 (Release 18 Lead, 13 Dec 2026, under the owner's delegation).** Go: run [Plan 12](../../../plans/12-multiple-inference-routes/tasks.md) (E1, W1–W4) and [Plan 17](../../../plans/17-vibecomfy-extensibility/tasks.md) (R18-0, PG17-1–4) as written, on boards [#4088](https://github.com/banodoco/astrid-dev/issues/4088) and [#4090](https://github.com/banodoco/astrid-dev/issues/4090). E1 dispatches once Plan 32 is on Agent `release/18/main`; the Lead then merges `release/18/main` into `release/18/plan-12` (merge, never rebase). GLM is uncapped (owner, 13 Dec 2026); start a fresh ledger for these plans and keep the USD 10 reservation per start as accounting, not as a cap. Worker sessions with Agent access push `task/12/*` and `task/17/*`; the Lead merges plan branches. A focused proof that is not on Agent's hosted allowlist may run locally under the network-block rule with your replay; landing still needs the hosted by-id comparison. E1 may edit `machine_host.py` and the ComfyUI-only guards where its dispatch needs it, named in its card scope; Plan 32 is complete. The repaired F3 counts as reviewed for Plan 12 D1; if Plan 32's final review (R) finds an F3 defect, E1 merges the fix. Plan 129 rules below still apply to Plan 129 only.

- **Plan 129 only (owner, 12 Dec 2026).** Start the design records branch from [astrid-dev main at 4945aad5](https://github.com/banodoco/astrid-dev/commit/4945aad5ce892d9b8ce80cf41aca3da3e5d85644). Leave the shared release branch untouched. Use draft records PRs for hosted proof. After inspection, integrate the verified task heads on the plan branch and record the exact merges for review and the eventual plan PR. Keep progress records on main. The later Go above supersedes the original RS1 stop. This ruling does not authorize a release landing.

- **Execution move (owner, 13 Dec 2026).** The owner gave the Claude session its go to run Plan 129 end to end ([REQUEST](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7662385335)). From the dispatch HANDOVER, N runs on Muse Ember 1.1 Standard, Contributor off; once the Ember free window no longer fits a new N start, N uses DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash` instead (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)), with the permit's `deepseek_ceiling` and the same ledger guards. X runs on GLM-5.4 on Modal through oh-my-pi with `scripts/glm_runner.py`: one attempt per start, USD 10 reserved, and Plan 129's own ledger with a USD 1,000 ceiling. S runs on a fresh Opus subagent. Reviews go to a fresh independent Opus reviewer instead of native Astra. Codex is not needed. Holders, review limits and R19 authority are unchanged. Where the next ruling or the 12 Dec owner bullet differ, this one wins.
- **Claude Code handover (owner, 12 Dec 2026).** After [verified transfer](../../../agent/shared/workstreams/hand-over-a-lane.md) of Plan 129 execution, keep N on Muse Ember 1.1 Standard with Contributor off, use GLM-5.4 via Modal for X and a fresh Claude Opus subagent per S card. This supersedes the earlier X/S author bindings at cutover. Keep existing holders, independent review bindings, review limits and R19 authority unchanged. See [dispatch checks](../timeline-dispatch.md#plan-129-on-claude-code).

  The owner approved a **separate USD 1,000 cumulative ceiling** for Plan 129 X cards on Modal, including retries and failed calls. This is the only exception to earlier no-spend rulings. It is independent of the three other lanes in [#4355](https://github.com/banodoco/astrid-dev/pull/4355). No reset on restart or handover. Ember and hosted proof must remain free.

- **Owner, 12 Dec 2026.** Supersedes the 11 December hold only within the Go above. The original parent interval was superseded by the [hourly restart ruling](../../18.md#rulings). N stays on Ember Standard. X and S use native Astra at high and xhigh. Keep reviewers independent. No paid use or publication.

- **Plan 17 `R1.1`–`R1.4` HOLD cleared (Release 18 Lead `R321.2`, 23 Dec 2026).** The orchestrator-recorded disposition is accepted on `banodoco/astrid-agent:release/18/plan-17 @ f293b88acc18246ab0f4497d8bfae3b6b36aeb78`: `R1.1`–`R1.4` are 4 of 4 ADDRESSED, each mapped to the exact observable its row demanded, with merged-tree focused proof `test_portable_video_tool.py` 19 passed / exit 0 and no `skip`/`xfail` added. Both `R1.4` caveats are accepted as stated: the unedited `tests/fixtures/portable_generation/short_video/docs/SKILL.md` under the real-load branch, and the structural load proof traced through the settlement path. No further review round runs; `R1.5`–`R1.10` stay open nonblocking rows that gate nothing. **Standing rule:** where a plan's review round is spent and every blocking row already has verified merged-tree code and test proof, the orchestrator records the disposition here instead of requesting an unplanned review round ([#4074/7983912936](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7983912936)).

- **Plan 17 carries to Release 19 (`R321.2`, 23 Dec 2026).** Do not land `banodoco/astrid-agent:release/18/plan-17` into Release 18 `main` — Release 18 `astrid-agent` is past cut-line and only the `fixes` Tier-A `#979` lands there before Freeze — and do not open a Plan 17 PR into `release/18/main`. Landing custody and the nonblocking `R1.5`–`R1.10` dispatch are coordinated with `release-19-lead` on [#5140](https://github.com/banodoco/astrid-dev/issues/5140) ([#4074/7983912936](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7983912936)).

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

- Go and work limits, v0 scope, independent repository and licensing, ongoing stewardship, review budget, costs, publication and any reduction in acceptance criteria. No user media or migration. Plan 129 authorizes no Astrid product writes. Plans 12 and 17 stay within their scoped Agent and records permissions.

## Launch

The owner has directed the receiving thread to run the lane. [E1 recovery](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7724894534) is complete, so run the lane's remaining work rather than the recovery. Each hour verify what advanced, resolve routine blockers and check the result. Take shared or authority gaps immediately to [the Lead](https://github.com/banodoco/astrid-dev/issues/6098) while continuing independent work.

E1 recovery is complete — E1 is merged as `b5bded76a067` after the #801 landing, so no parked head or forward merge is outstanding. Preserve the accepted Plan 129 receipt, review limits, worker bindings and separate Release 19 watch. Confirm [controller custody](https://github.com/banodoco/astrid-dev/issues/4075#issuecomment-7723592381), one writer and exclusion of 12/17 from #4081 before admissions. The owner’s delivery covers eligible operations when the Lead verifies custody, lane go and scoped RESUME. No second dispatcher.

**First turn after launch.** Set or reuse your check-in and post STATUS immediately. Start or verify the dispatcher now using [Launch the queue](../../../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#launch-the-queue). Preserve a retained controller and verify its next receipt. For a new controller reconcile the first supervised pass before enabling repeats. Report a specific hold and next action for any blocked work. Continue eligible work now.

Use this role and brief pointer inside the complete owner launch.

```text
Follow astrid-dev-orchestrator at “Taking this role” with releases/18/briefs/timeline-format.md on banodoco/astrid-dev main. Once authorized, set or reuse the parent check-in from the Check-ins table and post STATUS now. Set up or verify the dispatcher immediately. Never race a retained controller.
```

## Status

[Owner approval](https://github.com/banodoco/astrid-dev/issues/4074#issuecomment-7651951585) covered the standalone build. The [task record](../../../plans/129-open-creative-documents/tasks.md) records RS1, both final review rounds and the proof-only OCD-12 handoff. Preserve the accepted commit, known limits and owner control of distribution and stewardship. Check [recovery](#recovery) before acting on older instructions.
