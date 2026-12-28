# Tasks — Review one film on a phone

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** D-1 to D-4. **Critical path:** D-1 → D-2. D-3 requires an approved route and D-1. D-2 and D-3 → D-4 → R. Track local and connected evidence independently.

**Test inventory:** App [phone-gestures.spec.ts](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/phone-gestures.spec.ts), [shell-responsive-overflow.spec.ts](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/shell-responsive-overflow.spec.ts), [scrub evidence](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/timeline/preview-scrub-evidence.spec.ts) and [public read and write scopes](https://github.com/banodoco/astrid-runtime/blob/0ba56ac989dba31c8d731a980f5e59f0e87708be/contract/openapi/workspace-v1.yaml#L374-L424).

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| D-1 Specify the read-only profile | N | A working viewer or equivalent | Existing phone shell fixture and permitted media list | List the exact operations allowed. Test two films and one visible revision. Model the local-only case separately. | [ ] |
| D-2 Exercise the player on a phone | N | D-1 and authorized hardware | Phone viewer and device test record | Run case 6. Record cold and resumed picture, orientation, audio focus, memory, thermals and dropped frames. No simulator-only conclusion. | [ ] |
| D-3 Test permission loss across reconnect | X | D-1 and an approved connected route | Read-only session adapter and test fixtures. A stale response can race revocation. | Change revision while asleep, revoke while buffering and try a second resource. Observe no new authorized read or stale frame replacing the active revision. | [ ] |
| D-4 Make the platform decision | N | D-2 and D-3 | Device report and support matrix | Identify the limiting stage. Recommend browser, targeted native comparison or defer, with actual device and fidelity evidence. Explicitly mark any untested case. | [ ] |
| R Review the integrated result (at most 1 round) | S | All other tasks | Read only | Compare the actual outcome, failures and unsupported cases to the plan. Record findings with owners. | 0 of 1 |

**Readiness.** These are reviewable outlines. Before dispatch, confirm file ownership on the accepted source revision, exact runnable selectors for the proposed cases and any changed expectations. Keep existing controls intact. Use generated fixtures only. A fixture result covers only its declared profile. N means a bounded change, X identifies a specific ordering or invariant problem, and S marks a design or review decision.
