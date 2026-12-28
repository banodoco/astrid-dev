# Tasks — Share and fork a creative app

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** C-1 to C-4. **Critical path:** C-1 → RS1 → C-2 → C-3 → C-4 → R. Collect the license inventory alongside C-1.

**Test inventory:** App [examples-governance.test.ts](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/sdk/examples-governance.test.ts), [current preview controls](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/tools/video-editor/components/PreviewPanel/previewTwoPlayerFocusRouting.test.tsx), Agent [media handle tests](https://github.com/banodoco/astrid-agent/blob/4688eb0999fbb744a7692492faac47130e22b862/tests/sdk/test_media_handles.py), [pack update outcomes](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/41-agent-managed-tools/tasks.md) and [signal examples](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/149-composable-signals-and-modulation/tasks.md#L13-L17).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| C-1 Choose minimal app inputs | S | Public operation, reusable view and trusted dependency set | Example metadata, compatibility and ownership rules. The split between shared code and project data affects every fork. | Describe a clean install and exactly what may cross machines. Reject a manifest with a hard-coded local project, token or executable install step. | [ ] |
| RS1 Review the proposed boundary (at most 1 round) | S | C-1 | Read only, Example metadata, compatibility and ownership rules. The split between shared code and project data affects every fork. | Check the boundary between a shareable template and private workspace state against real existing consumers. Record changes before the dependent work. | [ ] |
| C-2 Build the transcript review example | N | RS1 | Independent example using App SDK and public Runtime client | From a clean directory, navigate from a word to a known time, submit one allowed edit and reopen the same saved result. Check the dependency graph. | [ ] |
| C-3 Have a different author fork it | N | C-2 and the supported shot reader | Example fork and author instructions only | Bind a different project and show its own media. Replace transcript navigation with a shot list. Seek a repeated use by ID. Refuse an ambiguous label. No core edits. | [ ] |
| C-4 Revoke access and recover a failed update | X | C-3 | Pack activation, generation disposal and app fixture. Old callbacks may outlive access. | Revoke during a request. Fail a tool update and verify last good version, no duplicate job and no new mutation. Record inability to terminate a hung tool as a distribution blocker. | [ ] |
| R Review the integrated result (at most 1 round) | S | All other tasks | Read only | Compare the actual outcome, failures and unsupported cases to the plan. Record findings with owners. | 0 of 1 |

**Readiness.** These are reviewable outlines. Before dispatch, confirm file ownership on the accepted source revision, exact runnable selectors for the proposed cases and any changed expectations. Keep existing controls intact. Use generated fixtures only. A fixture result covers only its declared profile. N means a bounded change, X identifies a specific ordering or invariant problem, and S marks a design or review decision.
