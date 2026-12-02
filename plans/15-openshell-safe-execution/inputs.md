# Inputs and provenance: OpenShell safe execution

[Plan](plan.md) · [Tasks](tasks.md)

## Release 17 scope locked

**Scope decision:** Accepted — two projects in Release 17: Linux preview first in Plan 15, the App outside the box, media copied in through the browser, keys held outside with spend-cap advice; ship what is done and move the rest (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Challenge:** Reviewed — [scope review](evidence/2026-12-02-scope-review.md). See also the [saving and OpenShell sense check and Lead disposition](../../releases/17/evidence/scoping/2026-12-02-sense-check-saving-openshell-astra.md).

**Run start:** Lane [openshell](../../releases/17/briefs/openshell.md): the brief records the owner's go, authority and limits. Historical observations below are superseded where they differ from the review; PR #109 has landed, not merely closed. Record actual candidate identities and release/17/plan-15 destinations at run start.

## Historical work and evidence

- [Agent PR #109](https://github.com/banodoco/astrid-agent/pull/109) was open at inspection on 2026-11-05, head `20530b07d7f225f85b2be5bb51c83325db810aed`. It includes `scripts/openshell/`, MCP integration, installer changes, and process-control propagation. Reconcile its changes against the actual current base before reuse; this historical head is not a live source identity.
- [PR #109 sandbox setup document](https://github.com/matlowai/astrid-agent/blob/20530b07d7f225f85b2be5bb51c83325db810aed/docs/setup/openshell-sandbox.md) records a Linux path, policy checks, account login, and service permissions. Its platform claims are historical, not current qualification. It also identifies host-folder sharing and host ComfyUI access as potential isolation weaknesses; inspect and disclose such exceptions.
- Merged dependencies: [Runtime #8](https://github.com/banodoco/astrid-runtime/pull/8), [Runtime #9](https://github.com/banodoco/astrid-runtime/pull/9), and [VibeComfy #160](https://github.com/banodoco/VibeComfy/pull/160). Verify candidate integration instead of assuming fork pins contain them.

## Decisions

- 2026-11-16: the owner said the OpenShell work is wanted. [Agent PR #109](https://github.com/banodoco/astrid-agent/pull/109) (head `20530b07d7f225f85b2be5bb51c83325db810aed`) was closed and stays this plan's recorded starting point. Its general fixes that are not specific to the sandbox are tracked as their own issue, [#746](https://github.com/banodoco/astrid-dev/issues/746), so they do not wait for this plan.

- 2026-12-02: attack routes from the box recorded, not scheduled (owner: "please just record this, but you don't have to actually act on it, just record it", [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)). The main route is pack rendering-element code that the editor runs inside the astrid.haus page; others are the host-ComfyUI opt-in, the outside updater, writable folder shares and keys usable on allowed hosts. See [attack routes](evidence/2026-12-02-attack-routes.md). Taking any of it up is a scope change for the owner.

## At implementation start

Current repositories, base branches and SHAs, retained changes, verified predecessor inputs, fresh candidate branches, and intended `pre-main` destinations: **TBD**. Record actual identities before work; historical evidence does not establish them. Define task dependencies and selectors from inspected source. Follow the existing branch, execution, and publication limits in the [shared run contract](../../agent/shared/run-contract.md).

## Related project context

[Zero-to-first-image](../20-zero-to-first-image/plan.md) covers onboarding; [Streamlined agent experience](../16-streamlined-agent-experience/plan.md) covers account setup; [Multiple inference routes](../12-multiple-inference-routes/plan.md) covers inference. These links provide coordination context, not scheduling gates.
