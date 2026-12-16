# Tasks: sealed box, Linux preview

[Plan](plan.md) · [Inputs](inputs.md)

Release 18 scope locked 12 Dec 2026: the [openshell lane brief](../../releases/18/briefs/openshell.md) holds the order, gates and limits. As its first unit, R18-0, the lane orchestrator rewrites these cards to the locked Release 18 scope and this brief. That replaces the old R17-0 framing, the Release 16 gate, the R17 managers and the ChatGPT chats. Use the [scope review](evidence/2026-12-02-scope-review.md) and pin source identities, exact test selectors and authority before dispatch. **Critical path:** R18-0 → 15-0 → 15-1 → 15-2 if needed → 15-3/15-4/15-5 → 15-P. 15-4 may run offline beside 15-0. **Test inventory:** the orchestrator identifies existing script, custody, onboarding, catalog and update tests on the pinned candidate in R18-0.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| R18-0 Rewrite cards to the locked Release 18 scope | X | lane launch | plan records | Read back cards against the review, the lane brief and pinned candidate; record exact commands | [ ] |
| 15-0 Records | N | R18-0 | plan records; F-007 state | Read back the scope and gap state against the review | [ ] |
| 15-1 Spike, 2–3 days | X | 15-0; Release 16 announced | Agent `scripts/openshell/install-openshell.sh` | Bump pin; run up, check, hosted editor, clip, agent, pack/generation, render, stop/resume and update; test pidfd_open; record outcomes | [ ] |
| 15-2 Custody without pidfd, only if spike shows needed | S | 15-1; Plan 38 Linux provider and Agent adoption | Runtime `astrid_runtime/custody_broker.py:NativeProcessCustody.publish`, `runtime_protocol/{process_binding,linux_process_binding,platform}.py`; Agent `astrid/core/execution/custody_broker.py` | Post function list on [host board #2427](https://github.com/banodoco/astrid-dev/issues/2427) first; prove pack task and custody failure cases without pidfd | [ ] |
| 15-3 Sign-up choice | X | 15-1; 15-2 if needed | App `src/app/onboarding/WelcomeLocalSetup.tsx`, `src/shared/components/RuntimeConnection/copy.ts`; Agent OpenShell setup and rebuild guard | Linux choice shows the agreed promise and connects; offer host ComfyUI only at box creation and disclose its read-only output share; refuse a later switch requiring guest-disk-deleting rebuild unless projects are backed up first; coordinate one writer with Plan 30 B | [ ] |
| 15-4 Providers catalog | X | 15-1; 15-2 if needed | Agent `scripts/openshell/catalog.json`, `compose_policy.py` | Prove shipped providers including fal, RunPod and Wavespeed are selectable and other services denied | [ ] |
| 15-5 Updates in the box | X | 15-1; 15-2 if needed | Agent `scripts/openshell/astrid-openshell.sh`; update outcome wording | Update from outside without systemd, retain projects and show truthful outcome; coordinate Plan 30 B and Plan 09; leave installer core untouched | [ ] |
| 15-S Backup/export before destroy or rebuild (should) | X | 15-1 | OpenShell scripts and documentation | Export a project, rebuild or destroy, restore and verify its contents | [ ] |
| 15-P Frozen candidate proof | S | 15-3, 15-4, 15-5 | proof script and evidence | Record the served baseline; stage the frozen candidate manifest through existing `install DIR --update` and verify installed SHAs; exercise the candidate App sign-up path. Run all [review §6 cases](evidence/2026-12-02-scope-review.md#6-the-proof) with the candidate App in place of the live hosted editor, including the attended owner run and refusal of a later host-ComfyUI switch requiring rebuild with an existing unbacked-up project. Scope isolation to guest processes; the [browser route](evidence/2026-12-02-attack-routes.md) is recorded, not scheduled | [ ] |
| R Review rounds (at most 2: one conditional custody review if 15-2 runs, one final) | S | 15-2 if run; 15-P for final | read-only | Review custody if needed and the final integrated candidate; findings become R rows | [ ] rounds used: 0 of 2 |

## Historical outline — superseded

# Tasks: sandboxed execution with OpenShell

[Plan](plan.md) · [Inputs](inputs.md) · [Status and owner](../../README.md)

## Draft outline

No executable task IDs or assignments are established. After inspecting current source, scope bounded tasks, dependencies, routes, and explicit focused selectors; do not treat these intended outcomes as ready work.

- Reconcile PR #109 and merged dependencies; reuse and streamline setup, start/stop, account connection, and permission controls.
- Specify supported platforms, the in-sandbox app/backend processes, outside client surfaces and access, restricted defaults, and the actual isolation boundary. Preserve a stronger mode without host-folder or host-ComfyUI exceptions; disclose those exceptions when selected.
- Allow external inference only when selected and its service/network access is granted; explain that inference and sent data are outside local sandbox compute. Keep spend and external-service effects visible.
- Prove permitted agent/pack operations, cancellation, and restart. Check that forbidden host files, credentials, network destinations, and unapproved services remain inaccessible.
- Coordinate first use, account setup, and inference behavior with [onboarding](../20-zero-to-first-image/plan.md), [agent setup](../16-streamlined-agent-experience/plan.md), and [inference routing](../12-multiple-inference-routes/plan.md).

Historical full-suite results are evidence to assess, not a request to rerun broad suites. Shared execution and publication limits are in the [run contract](../../agent/shared/run-contract.md).
