# D · Review one film on a phone

**Project:** Review one film on a phone

**Goal:** A reviewer can open one permitted film, seek to a precise cut and recover after backgrounding a phone.

**Status:** Proposed for review, outside the project catalog.

**Owner:** Unassigned

**Estimate:** TBD after the first bounded comparison.

**Waiting on:** A permitted device, the standalone player or equivalent, and an approved remote workspace and media route for any connected test.

**Start:** [Program](../../README.md) · [Build sequence](../../ROADMAP.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Astrid contribution guide](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/docs/contribution-workflow.md)

**Vision gaps:** [F-001, platform reliability](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/F-001-platform-reliability.md), [F-002, control and recovery](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/F-002-safe-user-control.md) and [LS-006, portable clients](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-006-independent-creative-foundation.md).

## Outcome and scope

Use a generated local movie to prove touch playback, orientation, focus and memory behavior. Separately test a read-only authenticated session for one resource. Start with a phone browser. Compare a native playback surface only after identifying a specific regression or missing ability. Defer native editing, background generation, app-store distribution and offline synchronization.

## Existing work and decision

The [App has phone gesture tests](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/phone-gestures.spec.ts). Its [hosted welcome flow](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/app/onboarding/WelcomeFlow.tsx) sends phone users to a computer for installation. The [development relay](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/config/vite/pairedRelay.ts) is not proof of a production access path. A separate [personal workspace copy](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/148-personal-cloud-workspaces/tasks.md) cannot stand in for access to a live shared film.

Treat this as a conditional experiment. If the existing hosted client passes, fold the device evidence into its qualification work. See [planning evidence](inputs.md) for alternatives and the open decision.

## Sequence and readiness

Check the player on the current browser with a local synthetic asset first. Verify which steps actually require a server. Keep connected work pending until its route and access rules exist. Require device evidence before opening a native client project.

The [task outline](tasks.md) proposes at most 1 review rounds in total. The budget and scope are pending. It assigns no release slot.

## Interfaces and handoff

Consume one authorized film reference, an expiring read-only session, a revision and scoped media. Keep the interface touch-first. Show which revision is active. On disconnect mark it stale. On resume recheck identity, access and latest revision before reusing the surface. The phone never receives a workspace owner credential.

## Completion

On a real phone observe the four cut boundaries, then background and resume. Verify a refreshed grant can recover and a revoked one cannot fetch further bytes. Deny a different film, edits and job admission. Record cached-byte limitations. A local-only result must be labelled local-only.

Use [the shared acceptance examples](../../review/ACCEPTANCE.md) and record the actual build, fixture, environment and remaining limits. Any broader release or platform claim needs separate qualification.
