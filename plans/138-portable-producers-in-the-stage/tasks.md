# Tasks — Edit portable graphics in the Stage

[Plan](plan.md) · [Inputs](inputs.md) · [Readiness](evidence/card-check.md)

**Task ids:** PG-1 onward. **Critical path:** PG-1 → RS1 → PG-2 and PG-3 → PG-4 → R. Preparation does not depend on integration landing.

**Test inventory:** Skeleton only. Freeze exact renderer tests, authorized inputs and commands at PG-1. Confirm App `AstridElementParams.test.tsx` and the managed-render tests exist at the selected pins.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| PG-1 Map inspectable and runnable sources | N | none | Dev evidence in this plan using read-only source | Record three capability rows, installed render paths, stale rules and public operations. Identify unsupported claims. `python3 scripts/astrid_dev.py check`. | [ ] waiting on scope and authorization for the inventory |
| RS1 Review the supported subset (at most 1 round) | S | PG-1 | Read-only design review | Verify explicit invocation, approved target, cost boundary, offline behavior and absence of hidden work on open. | [ ] waiting on PG-1 and the proposed decision with its alternatives. rounds used: 0 of 1 |
| PG-2 Inspect and propose | N | RS1, AOT-5c, TE-4 | App existing element inspector and proposal bridge | `npm run test:app -- src/tools/video-editor/components/PropertiesPanel/AstridElementParams.test.tsx` plus public SDK readback. One edit changes one use. Missing producer still inspectable. | [ ] waiting on RS1, AOT-5c, TE-4 |
| PG-3 Map approved renders | X | RS1, AOT-5d | Agent renderer adapters and managed copies. Ordering of late preview and changed input | `python -m pytest -q tests/packs/rendering/test_managed_timeline_render.py` plus per-adapter checks defined at PG-1. A late render cannot hide staleness. | [ ] waiting on RS1, AOT-5d with an approved local execution path |
| PG-4 Carry the edit across machines | N | PG-2, PG-3, AOT-4b, TE-4a | Dev installed evidence in this plan | Run the three sources through the completion journey on disposable copies. Reopen offline and verify no automatic invocation, pixels, audio, stale indication and source recovery. | [ ] waiting on PG-2, PG-3, AOT-4b, TE-4a |
| R Review the cross-machine result (at most 1 round) | S | PG-4 | Read-only independent review | Remove the producer and change one input. Confirm honest capability and output status. | [ ] waiting on PG-4. rounds used: 0 of 1 |

AOT rows belong to [130](../130-adopt-open-timeline-format/tasks.md) and TE rows to [102](../102-one-timeline-engine/tasks.md). These are interface requirements, with versions to be recorded before dispatch. Draft cards. Pin test commands on the selected base before claims. Paths are relative to the named repository and include the named tests. Each plan owner integrates disjoint changes serially and repeats the combined checks on the resulting tree. No project here starts a lane or changes a live project.
