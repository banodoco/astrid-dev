# Lane brief — openshell

**Releases:** 17, continuing in 18
**State:** retired; Release 18 runs OpenShell under [its own brief](../../18/briefs/openshell.md) (owner, 12 Dec 2026)
**Go:** Pending — Release 18 scoping and separate owner launch; prior 17 approval is superseded by the six-project cut.
**Orchestrator:** Codex-app thread on the owner's computer, route X, signing `openshell-orchestrator`; session identity recorded at launch
**Reviewer:** each manager starts an independent reviewer at declared review rows by the [review workstream](../../../agent/roles/manager/review.md)
**Board:** not opened yet (`board: lane openshell`); the Lead opens it.

This brief is the lane's master document; the [run contract](../../../agent/shared/run-contract.md) and [pipeline](../../../agent/shared/pipeline.md) govern safety, proof and merges.

## Outcome

A sealed-box Linux preview and independently proven OpenShell extensions, subject to the cut below.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [15 sealed box](../../../plans/15-openshell-safe-execution/plan.md) | 18 | Release 18 scoped and owner launches; records then 15-1 | `release/18/plan-15` in affected repositories, not yet cut |
| [123 OpenShell everywhere](../../../plans/123-openshell-everywhere/plan.md) | 18 | Items start as 15-1 clears them; release proof after 15-P | `release/18/plan-123` in affected repositories, not yet cut |

## Queue

The execution units in [Plan 15](../../../plans/15-openshell-safe-execution/tasks.md) and [Plan 123](../../../plans/123-openshell-everywhere/tasks.md) are the queue. Each manager first rewrites cards as R17-0.

## How it runs

**Option:** chatgpt. Each Codex-app manager runs its [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md), proves and merges tasks; the orchestrator proves each plan.

- **Start.** After Release 16 is announced and the owner launches, follow [start-session](../../../agent/shared/workstreams/start-session.md), open the lane board and post STATUS; prepare manager boards and launch messages for the owner to paste.
- **Dispatch.** Managers dispatch eligible cards using the [run contract](../../../agent/shared/run-contract.md); preserve function reservations.
- **Proof.** Managers prove merged tasks; the orchestrator proves plans. Use a Linux x86_64 KVM machine, and one attended run on the owner's Linux NVIDIA box.
- **Reviews.** Managers run declared review rows under the [review workstream](../../../agent/roles/manager/review.md): Plan 15 at most 2 (one conditional custody review if 15-2 runs, one final), Plan 123 at most 1 integrated review of the items that ship; preserve rounds used and reviewed candidate.
- **Merges.** Managers merge tasks into plan branches; the orchestrator accepts plans and opens PRs for the Lead. Plan 15's proof precedes Plan 123's release proof.
- **Check-ins.** Post hourly STATUS under the run contract.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | machine bookings and shared function reservations | lane closes |
| Zoom-out | off | none | — |

## Roles

- **Orchestrator:** accountable for the lane, signs `openshell-orchestrator`.
- **Managers:** `r17-p15-manager` and `r17-p123-manager`, each with `board: lane openshell plan <PP>`.
- **Reviewer:** independent, started by each manager.
- **Advisor:** the Lead for cross-lane and release decisions.
- **Owner:** see Owner only.

## Standing rulings

- **Six-project cut (owner, 2 Dec 2026):** both Plan 15 and 123 move to provisional Release 18. Do not launch either from this brief until its release is scoped and the owner separately authorizes start. All earlier R17 launch, machine, review and scope descriptions below are retained design history, not authority. Preserve the existing dependencies and custody reservations. No OpenShell capability is advertised in Release 17.

- **Hold:** Release 18 scope and start are pending; no Release 17 dispatch.

## Context

- **Decisions:** [Plan 15 review](../../../plans/15-openshell-safe-execution/evidence/2026-12-02-scope-review.md) and the plans' inputs.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md) and [ChatGPT chats](../../../agent/roles/manager/chatgpt-chats.md).

## Cut line and coordination

- **Cut:** Plan 123 slips first, item by item; then Plan 15's should rows. Plan 15's must rows ship as a Linux preview or the plan moves to Release 18.
- **Shared writers:** Coordinate `copy.ts` and update outcome wording with hardening: one writer across Plan 30 B and Plan 09. Post the `custody_broker.py` function list on [hardening board #2428](https://github.com/banodoco/astrid-dev/issues/2428) for the Release Lead before editing; respect reservations recorded on host board #2427 and Plan 38's carried rows. Host modularisation is deferred, not a prerequisite.
- **CI and machines:** Release 16 takes capacity first; use the Linux KVM machine and book the attended owner NVIDIA run with the owner.

## Owner only

Spending, machines, publication and any change to the sign-up promise.

## Launch

The owner pastes this line into a new Codex-app thread on their computer:

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.agents/skills && python3 scripts/astrid_dev.py skills install --destination ~/.agents/skills). Your brief is releases/17/briefs/openshell.md on banodoco/astrid-dev main. Created by session session_011EzfVzwqZJRctZ5jAQnQc9, signing release-17-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 17` and this lane's board. Do not keep a second copy here.
