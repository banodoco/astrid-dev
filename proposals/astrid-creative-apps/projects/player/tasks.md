# Tasks — Play a cut outside the editor

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** A-1 to A-4. **Critical path:** A-1 → RS1 → A-2 → A-3 → A-4 → R. Fixture preparation can overlap the inventory.

**Test inventory:** App [surface ownership](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/previewPlayerSurfaceOwnership.test.tsx), [two-player focus](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/previewTwoPlayerFocusRouting.test.tsx), [scrub evidence](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/preview-scrub-evidence.spec.ts) and [final seek](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/TimelineEditor/TimeRuler.finalSeek.test.tsx). Use the existing [Café twice example](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/129-open-creative-documents/acceptance.md#L17-L35).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| A-1 Trace one saved cut and define input and output | S | Existing App and a generated fixture | App PreviewPanel, SDK reader and public client. The design determines which editor state consumers must carry. | List every input of one cut, classify optional effects, deny the resolver and confirm no alternate media is disclosed. | [ ] |
| RS1 Review the proposed boundary (at most 1 round) | S | A-1 | Read only, App PreviewPanel, SDK reader and public client. The design determines which editor state consumers must carry. | Check the viewer input and lifetime rules used by both hosts against real existing consumers. Record changes before the dependent work. | [ ] |
| A-2 Package the reader and current player | N | RS1 and authorized snapshot access | App preview adapter, a test distribution of its minimal reader and the independent consumer fixture | Build the minimal reader and viewer, then consume their exact versions outside the source tree with no App source aliases. Open, seek, play, pause and dispose. Record actual modules and initial requests. | [ ] |
| A-3 Reattach the studio and handle late results | X | A-2 | PreviewPanelHost and player adapter. Old surface and seek callbacks can race. | Reparent twice during playback, switch focus, finish the previous seek last and reject it. Check volume and position survive. | [ ] |
| A-4 Verify actual presentation and fallbacks | N | A-3 | App scrub fixtures and viewer integration tests | Compare source numbers 95, 24, 83 and black. Retain the soundtrack. Require a clear unsupported result for an unrenderable effect and outdated copy. | [ ] |
| R Review the integrated result (at most 1 round) | S | All other tasks | Read only | Compare the actual outcome, failures and unsupported cases to the plan. Record findings with owners. | 0 of 1 |

**Readiness.** These are reviewable outlines. Before dispatch, confirm file ownership on the accepted source revision, exact runnable selectors for the proposed cases and any changed expectations. Keep existing controls intact. Use generated fixtures only. A fixture result covers only its declared profile. N means a bounded change, X identifies a specific ordering or invariant problem, and S marks a design or review decision.
