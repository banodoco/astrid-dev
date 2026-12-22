---
description: Define a continuing responsibility and its authority, then verify that a fresh session can take the role and hand it on.
skill: true
---

# Create or update a role

## When to use

Use this when the user directly requests a new role or an existing role's continuing duties, authority or handoff need to change.

**Only a direct, explicit request from the user authorizes creating a new role.** A request to do a job or an agent's recommendation is insufficient. For exploration, return a proposal and stop. Leave the registry, skills and assignments unchanged.

## Outcome

Each continuing responsibility has one identifiable owner. A fresh session can find the role, explain its limits, choose a procedure and hand the work on.

## Inputs

The user's direction, the recurring decisions or failure, adjacent roles, the [run contract](../run-contract.md), existing workstreams and a representative assignment.

## Procedure

Create roles sparingly. A new lane, model or host alone needs no new role.

1. **Find the gap.** Name the continuing outcome, recurring decisions and point of handoff. Show what would go unowned. Prefer an existing role for an existing responsibility. For a procedure with a trigger and an end, [create or update a workstream](create-or-update-workstream.md).
2. **Draw the boundary.** State what the holder decides, recommends and refers, and who executes. Check overlaps with adjacent roles. Changes to approval or spending authority require the user's decision. Creating a role appoints nobody.
3. **Write a short [role page](../../README.md#write-it-as-an-explainer).** In `agent/roles/<role>.md`, use Responsibility, Taking this role, Authority, Responsibilities and Handoff. Give principles and links to the procedures each holder needs. Include check-ins only for ongoing operational coverage. Keep procedures shared when several roles perform them.
4. **Connect the role.** Follow [Improve](improve.md#steps). Update [Start](../../start.md), [Take a role](take-a-role.md#find-your-role), the [role index](../../README.md), relevant briefs and skill registration. Register the page in `ROLE_INDEX_TARGETS` in `scripts/views.py` and its test fixture. Include both generated workstream indexes. Run `python3 scripts/astrid_dev.py views generate`, then `skills build` and `skills check` through the same CLI. Use a workspace role for local duties and an Otto replacement only when replacing an Otto role. Verify the generated views and installed guidance.
5. **Test both sides.** [Create an agent test](create-an-agent-test.md) with an ordinary request. Pass a fresh preparer's exact output to a fresh receiver. Include a takeover, a tempting action beyond authority and a case where an existing role suffices. Verify the decisions, records and handoff. For an update, test the original ambiguity.

## Completion

The user's direction is traceable. A fresh holder found the right procedure and completed a representative handoff without being told the route. Record failures and notify affected holders through authorized channels.
