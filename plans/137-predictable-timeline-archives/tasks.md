# Tasks — Choose exactly what a timeline archive carries

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** ARC-1 onward. **Critical path:** ARC-1 and ARC-2 → RS1 → ARC-3 → ARC-4 → ARC-6 → R. ARC-5 runs beside ARC-3 and ARC-4.

**Test inventory:** Extend Agent SDK archive tests and App transfer tests below. Run commands at each repository root.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| ARC-1 Capture archive membership | N | none | Agent `tests/sdk/test_timeline_export.py` | `python -m pytest -q tests/sdk/test_timeline_export.py` records draft, production and unrelated controls. Test zero references, one explicit reference, missing reference and a second result page. | [ ] |
| ARC-2 Distinguish authored data from references | N | none | Dev `plans/137-predictable-timeline-archives/evidence/fields.md` and synthetic cases | `python3 scripts/astrid_dev.py check` plus read back the field pairs below with expected preservation, refusal or cleanup. Include legitimate effects and machine paths. | [ ] |
| RS1 Review transfer policy (at most 1 round) | S | ARC-1, ARC-2 | Read-only review of scope, installed transfer interfaces, compatibility and first consumer | Trace a changed transcript under an unchanged timeline head. Pin content and the selection before streaming. Hold changes that need new unresolved storage or permissions. | [ ] |
| ARC-3 Bind archive selection | X | RS1 | Agent `astrid/sdk/timeline_export.py:export_plan,export_timeline` and ARC-1 tests. Preview and write race | Repeat ARC-1. Advance head and independently change a sidecar after preview. Export the exact selected bytes or request reselection without replacing the destination. | [ ] |
| ARC-4 Respect extension fields | N | ARC-3 | Agent `astrid/sdk/timeline_export.py:_strip_machine_paths,inventory_elements` and ARC-1 tests | Repeat ARC-1 with ARC-2 cases. No phantom packs, silent losses or copied workstation paths. Unsupported ambiguity names the field and preserves the original. | [ ] |
| ARC-5 Show the share selection | N | RS1 | App `src/tools/video-editor/lib/timeline-transfer.ts` and the existing export confirmation view identified at RS1 | `npm run test:app -- src/tools/video-editor/lib/timeline-transfer.test.ts src/tools/video-editor/lib/timeline-transfer-zip.test.ts` checks selection, counted exclusions, cancellation and stale plan against the approved contract. | [ ] |
| ARC-6 Reopen the reviewed package | N | ARC-4, ARC-5 | Agent `tests/sdk/test_timeline_import.py`, Dev `plans/137-predictable-timeline-archives/evidence/transfer.md` | `python -m pytest -q tests/sdk/test_timeline_import.py tests/sdk/test_timeline_export.py` then execute the installed transfer below. Preserve older archives and disclose unsupported cases. | [ ] |
| R Review the archive result (at most 1 round) | S | ARC-6 | Read-only independent review | Compare actual ZIP entries and bodies to approved selection. Plant an omitted field and an extra transcript. Both must fail the comparison. | rounds used: 0 of 1 |

## Installed transfer

Place JSON pointers `/shots/1` and `/assets/2` under extension fields `source` and `media`, with `destination` as a control. Add `transition` and `clipType` under an opaque namespace and one real effect in an authored slot. Include real local paths only in declared source slots using synthetic files. Confirm the inspector describes the exact export, then unpack and compare all files and semantic fields. Verify both the reference-only selection and explicit extras. Cancel during media streaming and retry. Open the successfully written file elsewhere, edit, save and reopen. Check that the source project, prior destination on failure and unrelated transcripts stayed intact.

Draft cards. Pin test commands on the selected base before claims. Paths are relative to the named repository and include the named tests. Each plan owner integrates disjoint changes serially and repeats the combined checks on the resulting tree. No project here starts a lane or changes a live project.
