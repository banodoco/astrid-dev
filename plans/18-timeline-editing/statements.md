# Extensible timeline editing — Phase A

[Plan](plan.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Deferred design statements](https://github.com/banodoco/astrid-dev/blob/b0ff7534e9c47cb4a0f51588792b57bbefedae4a/plans/18-timeline-editing/statements.md)

1. An agent can see what a pack does before allowing the pack to run.
2. A creator can preview the edit without changing the saved timeline.
3. The same command works from a terminal, Python or MCP.
4. One undo removes the edit, even when it moved several clips.
5. A changed project stops a stale batch from landing. The caller gets a code and can reload.
6. A contact sheet can request several precise frames from one revision in one call.
