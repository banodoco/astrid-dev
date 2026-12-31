# Plan 26 · Release 22 scope review

31 Dec 2026 · [Inspection pins, rehearsal and review status](../../../releases/22/evidence/scoping/preparation.md) · [Queue](../tasks.md)

**Must.** On a clean browser create, generate, edit, render and reopen the same project on a second device. Give the creator a full editable copy, backup recovery and verified deletion. Extra provider choices can wait.

**Initial finding and correction.** An unreadable outline hid every card from the release report. Replace it with C26-01 through C26-06, RS1 and R. Trace Plan 25 on R19. Separate hosted authority design from placement implementation, require joined 105 for managed execution, and test lost replies, revoked access, billing and offline exit. Select the [pilot envelope](../../../releases/22/handoff.md#pilot-recommendation) with the owner.

**Inspection.** App `scripts/hosted-build-origin.mjs:1–8`, `src/app/onboarding/WelcomeConnection.tsx:11–17` and `src/shared/components/GlobalHeader/CreateProjectModal.tsx:74–84` lead to `src/shared/hooks/projects/useProjectCRUD.ts:140–156` and a local client. Compare `WelcomeConnection.sameOrigin.test.tsx:56,79` and `src/integrations/runtime/client.ts:1100–1131`. The timeline export menu (`TimelineExportMenu.tsx:45–48,68–72`) and Agent `astrid/sdk/timeline_import.py:151–172` do not restore an editable workspace to a clean machine. Include Runtime `tests/test_workspace_adopt.py:256,281,306` for no-overwrite evidence.

**Next.** At C26-02 size media transfer, account recovery and execution separately against an approved design. Use two synthetic accounts and a disabled local service. Browser proof, custody and provider cost are all unproved until tested on the frozen deployment.
