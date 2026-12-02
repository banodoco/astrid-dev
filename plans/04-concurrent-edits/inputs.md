# Inputs: refined concurrent editing

> **Release 17 decision:** Plan 04 folds into Plan 63; the historical proposal below is superseded where it conflicts.

[Plan](plan.md) · [Tasks](tasks.md)

**Run start:** Pending — deferred to provisional Release 18 (owner, 2 Dec 2026); no new dispatch. Next: scope that release, reconcile the exact prior proof and existing branches, record its lane and owner launch. Earlier scope/launch records are design history, not current Release 17 authority.

## Release 17 decision

Plan 04 folds into [Plan 63](../63-dependable-saving/plan.md): its independent verdict is a Plan 63 row beside DS-R, and Plan 04 closes on that verdict. Preserve the two-writer, no-overwrite and no-blocking acceptance ([#2057](https://github.com/banodoco/astrid-dev/issues/2057)) and cooperative limit. Map the old CE-FINAL checks to today's tests and run them on Plan 63's final build; add one case for Undo after another agent's edit (sibling publication). Keep simultaneous same-actor writers, restart with an unknown flight, and wrong-owner recovery only if already among the mapped checks (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

## Starting code and branch policy

The following are retained historical donor/checkpoint commits, not live bases or proof of current target state. Repository URLs, refs, dirty state, custody, and live starting SHAs were not recorded; identify each at execution.

| Repository | Historical retained input | Starting identity | Candidate / destination |
|---|---|---|---|
| Agent | `4f111c2153184a73a5ca333a16f4b9a69a3313f1` | Branch and current SHA TBD | Fresh isolated candidate; promote reviewed head to `pre-main` |
| App | `438159b030cd3b0b81653415f1018f9a1349f0c5` | Branch and current SHA TBD | Fresh isolated candidate; promote reviewed head to `pre-main` |
| Runtime | `33e9195a8ac57c4ba61f372ef6f25139c37eaa97` | Branch and current SHA TBD | Fresh isolated candidate; promote reviewed head to `pre-main` |

The integration consumes the exact Agent/App/Runtime tuple promoted by Plan 02 integration (consistent generation), then the retained CE work. The concrete base is that promoted tuple plus then-current destination refs; freeze actual current `pre-main` heads when integration starts. The audit did not freeze Plan 04's merge base or target heads. Do not reuse historical `lane/M-GPU/integrated`; use fresh isolated candidate branches and promote the exact independently reviewed heads. Follow the [shared run contract](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/shared/run-contract.md) and the product repositories' actual branch/release controls for moved targets and publication authority.

## References and evidence

| Source | What it establishes | Limits / missing information |
|---|---|---|
| Historical App repair findings | Audit reports App repair head `438159b030cd3b0b81653415f1018f9a1349f0c5` passed the original eight hosted cases plus migration/owner and scope checks, with zero blocking items. | Historical report, not a fresh run. It explicitly says Agent SDK evidence does not replace independent final Agent/App/Runtime tuple acceptance. Full logs and original card corpus are not bundled. |
| Historical CE acceptance notes | These record the former acceptance scope, including seven SDK nodes, eight hosted cases, and 351 prior SDK passes. | Historical evidence is context only; current proof is the mapped checks run on Plan 63's final build. |
| CE-0 and CE-LIMIT | Historical names from the earlier plan. | They add no recovery or equivalence prerequisite to the Release 17 verdict. |

Map old CE-FINAL checks to today's tests in [CE-FINAL](tasks.md#ce-final); run those checks on Plan 63's final build. Historical SHAs and observations are not current source identities or proof of candidate acceptance.

## Constraints

Execution requires the initiative's explicit start and the accepted run controls. Preserve the existing END review scope, stage, and remaining-round budget; the migration source does not specify their exact values. No full SDK/UI suite. Publication follows the existing project and [shared run contract](https://github.com/banodoco/astrid-dev/blob/257a80bab15f753f1164994ca024efd01a4205e0/agent/shared/run-contract.md); this plan adds no authorization or review stage.

## Proposed Release 16 reconciliation — 25 November 2026

Draft pending independent review and owner scope agreement; preserve existing task progress and accepted decisions. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

The Release 17 verdict replaces the draft's request to recover original records or obtain explicit equivalence; map the old CE-FINAL checks to today's tests and run them on Plan 63's final build.

**Review rounds:** R at most 1 round; total review budget 1 round. Lead default pending the owner; the existing CE-END and CE-REVIEW scopes remain the named concurrency verdict within Plan 63 R0.
