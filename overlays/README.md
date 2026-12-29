# Astrid guidance overlays

Each entry in `[guidance.overlays]` in [the workspace declaration](../otto.toml) appends one fragment to an inherited document. Use qualified links in fragments. Check the combined text with `otto guidance show` from the workspace root.

## Hand over work

[Hand over work](otto:workstreams/hand-over) remains a reference under Coordination. The [Plan 95 split map](../plans/95-composable-agentic-workspaces/evidence/guidance-split-map.md) predates this workstream. This crosswalk follows the retired Astrid source at `0c1a3898` into the pinned procedure and the [local fragment](hand-over.md).

| Former lines | Effective home |
| --- | --- |
| 1–8, 14–24, 28–36 | Otto’s When to use, Inputs, Procedure and Completion cover the receiver, continuation evidence and sole custody. The four-step summary gives way to Otto’s explicit receiver acknowledgement. |
| 10–12, 16, 20, 25–27, 38–40, 56–59 | Fragment lines 1–7 cover the responsible role, master document, Progress marker, HANDOVER format, owner scope and lane or release transfer. |
| 42–44 | Fragment lines 9–11 retain session timing and launch. |
| 46–50 | Fragment lines 13–17 retain the project manager transfer and pause rules. |
| 52–54 | Fragment lines 19–21 retain the orchestrator’s decision and author restart inputs. |

Verify with `python3 -m unittest discover -s scripts -p test_otto_workspace.py`, then build and check skills. To roll back, revert the handover migration as one change, including the callers, cases and indexes. Keep the existing Otto pin and release assignments.
