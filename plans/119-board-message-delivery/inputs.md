# Inputs — Board messages reach the right session

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 1 December 2026 the owner requested a project follow-up to the active command project and asked that the existing code be pushed to Astrid-dev. The owner previously chose automatic interruption for Codex without a new urgent field. [Scope request record](./evidence/scope-request.md). This is approval to record and push the scope and prototype, not to begin the implementation run.

**Prior art:** [#2511](https://github.com/banodoco/astrid-dev/issues/2511) records the portability and wake gap found during Plan 118. [Plan 117](../117-workflow-cli/plan.md) owns guard/effect/receipt and structured submission; [Plan 114](../114-dev-declares-its-structure-once/plan.md) owns the workspace path seam. [Otto's parser](https://github.com/banodoco/otto/blob/3518cfada9c412b762cca59939adad81da3b2213/otto/boards.py) already reads and writes the envelope, including session fields. Astrid's [inbox](../../agent/shared/run-contract/inbox.py), [Cloud reader](../../agent/shared/environments/codex-in-claude-cloud/board-read.sh), and [board workstream](../../agent/shared/environments/codex-cloud-sessions.md#establish-the-mailbox) show the live reader and lifecycle split. [Strategy](../../strategy.md) keeps cross-cutting organization work unallocated unless assigned. [Prototype proof](evidence/prototype/README.md) records the live tests and limitations.

**Approach:** A small follow-on preserves Plan 117's bounded transitions and lets its CLI be the publishing side. Extending Plan 117 to own polling or supervision would widen its approved scope. Leaving the prototype as a local workaround would preserve duplicate readers and risk ambiguous routing on a shared board. A GitHub App or scheduler adds an always-running dependency without providing a session resume interface. Reuse the parser and REST access in an explicit Otto command, with the adapter selected by the host. Wait rather than stack on active Plans 114 or 117 for the overlapping Astrid paths and pin.

**Challenge:** Reviewed — [Independent sense check](./evidence/sense-check.md). The initial HOLD was resolved and a fresh reviewer returned ACCEPT on the revised scope.

**Proof and limits:** Use reproducible fixtures for refusal, multi-recipient routing, deduplication and recovery, then one authorized private scratch-board round trip. Read the actual runtime turn IDs, not just queue output. The archived prototype is runnable evidence, not the production command. Existing CLI and desktop tests were on one Mac; the Claude reader was proved with fixtures and still needs a live proxy run.

**Review rounds:** Proposed one early stop (RS1, routing and state before host adapters depend on it) and one integrated final round. The run authority records the accepted budget before either review starts.

**Run start:** Pending — No implementation run or release placement is authorized. Next: name the accountable session and pin the approved bases when assigning a run.

## Owner decisions

- **Urgency and Codex interruption:** Use no urgent field. Enable interruption by default for supported Codex sessions, with a queue-only opt-out (owner, 1 Dec 2026, [scope request](evidence/scope-request.md)).

## Source identities

- Astrid-dev scope baseline: [`38c70c289e87e63ade648b8320ec64a984da135f`](https://github.com/banodoco/astrid-dev/tree/38c70c289e87e63ade648b8320ec64a984da135f). The current `otto.toml` pins [Otto v0.1.0 at `0f908d140aeee491bf5f5985725ec4fda03891b2`](https://github.com/banodoco/otto/tree/0f908d140aeee491bf5f5985725ec4fda03891b2). The Otto research snapshot is [`3518cfada9c412b762cca59939adad81da3b2213`](https://github.com/banodoco/otto/tree/3518cfada9c412b762cca59939adad81da3b2213). The [WF-1 engine merge](https://github.com/banodoco/otto/commit/464d8eab75c0ff6fbe03e74d8291f32e4799c88b) and [WF-2 effect candidate](https://github.com/banodoco/otto/commit/0154e363ec7d4056f52ad0d6d00714efd02f33fe) are prior art, not a released dependency pin.
- Publish this pack and prototype as scope and evidence on Astrid-dev `main`. At execution, use the Otto production base carrying Plan 117's released interfaces, then pin the new released Otto in the assigned Astrid plan branch. Decide the exact branch and release at Run start. [Plan 114's branch at `dde456e84f28b3150588f325989c9994594c651b`](https://github.com/banodoco/astrid-dev/tree/dde456e84f28b3150588f325989c9994594c651b) overlaps on `scripts/boards.py`, `scripts/astrid_dev.py`, `scripts/otto_dev.py`, `scripts/workspace.py` and `otto.toml`. Plan 117 overlaps on the Otto CLI and REST code, the Astrid pin, command wiring and launch workstream. Wait for those paths to land before the Astrid integration. Plan 118 supplied the incident and is not an implementation dependency.

## References

[Prototype and evidence](evidence/prototype/README.md) · [Owner request](evidence/scope-request.md) · [Independent check](evidence/sense-check.md) · [Otto board guidance](https://github.com/banodoco/otto/blob/3518cfada9c412b762cca59939adad81da3b2213/guidance/workstreams/boards.md) · [Astrid start-session workstream](../../agent/shared/workstreams/start-session.md) · [Handover](../../agent/shared/workstreams/hand-over.md).
