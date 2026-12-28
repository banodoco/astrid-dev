# Tasks — Browse mixed work quickly

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** B-1 to B-4. **Critical path:** B-1 → B-2 and B-3 in parallel → B-4 → R. Only B-2 changes selection. Only B-3 changes view lifetime.

**Test inventory:** App [generationAccess.test.ts](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/integrations/runtime/generationAccess.test.ts), [viewport test](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/data-lane-viewport.spec.ts), Runtime [test_source_frame_thumbnails.py](https://github.com/banodoco/astrid-runtime/blob/0ba56ac989dba31c8d731a980f5e59f0e87708be/tests/test_source_frame_thumbnails.py) and [Plan 86](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/86-the-timeline-feels-fast/tasks.md).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| B-1 Establish a repeatable gallery | N | Generated mixed set and 85 MS-2 method for timing | App gallery fixture and measurement records | Add a narrow gallery case to the existing measurement method. Record the visible subset, delivered bytes, active media elements, memory and time to the first useful view on a cold and warm open. | [ ] |
| B-2 Resolve the right lightweight picture | N | B-1 | App generationAccess and gallery projection tests | Switch primary variant, change the cut, return a wrong-source thumbnail and omit the authorized copy. Check source, composed and unavailable states. | [ ] |
| B-3 Bound playback while navigating | X | B-1 | Gallery item lifecycle and loader. Cancellation can race with reused cards. | Move quickly through the set, recycle a card while an earlier request is pending, then apply memory pressure. Check inactive cards remain idle. | [ ] |
| B-4 Reuse in a picker | N | B-2 and B-3 | Picker consumer and cross-view test | Use 85’s agreed records for 10 and 100 items with the same visible area. Verify selection, zero idle players and one then two active views. Report request volume and memory separately. | [ ] |
| R Review the integrated result (at most 1 round) | S | All other tasks | Read only | Compare the actual outcome, failures and unsupported cases to the plan. Record findings with owners. | 0 of 1 |

**Readiness.** These are reviewable outlines. Before dispatch, confirm file ownership on the accepted source revision, exact runnable selectors for the proposed cases and any changed expectations. Keep existing controls intact. Use generated fixtures only. A fixture result covers only its declared profile. N means a bounded change, X identifies a specific ordering or invariant problem, and S marks a design or review decision.
