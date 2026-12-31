# Tasks — Provider-independent agent infrastructure

**R21-0.** After scope acceptance, the [native-rust-runtime](../../releases/21/briefs/native-rust-runtime.md) orchestrator rewrites these cards against the locked scope before dispatch. Pin product heads, exact file allowances, inputs, tests, routes and review limits. The [lane go](inputs.md#planning-evidence) remains pending.

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** AG-1 onward. **Critical path:** AG-1 → AG-2 → RS1 → AG-3 → AG-4 → AG-5 → R. **Test inventory:** Agent astrid/chat/acpProcessHost.test.ts, astrid-project-chat/runtime/shared-session/local-agent tests, Runtime test_profile_services.py and task/idempotency/custody tests, App agent chat/runtime session contracts. Re-inventory exact tuple.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AG-1 Trace session and task ownership | N | Plan 100 | Agent chat/ACP and Runtime read-only inventory | Map durable/ephemeral data, provider identity, context scopes, receipts and failure transitions. | [ ] |
| AG-2 Define portable checkpoint and adapter contract | X | AG-1 | Session/capability schemas, authorization and retention design | Explicit provider limits, revocation and resume semantics; negative fixture designs. | [ ] |
| RS1 Review stop — contract/ownership before implementation (at most 1 round) | S | AG-2 | read-only | Independent critique of source, authority, parity/negative evidence and overlap; resolve findings before downstream tasks. | [ ] rounds used: 0 of 1 |
| AG-3 Implement independent provider adapters and recovery | X | AG-2, RS1 | Agent adapters with isolated session fixtures | Two distinct adapters; admitted work survives agent loss or safely settles; no duplicate effects. | [ ] |
| AG-4 Integrate native session authority and UI | X | AG-3, Plan 103 | Session integration over 103, existing ACP and App client adapters | Reject unsupported presentation without claiming a window opened. Drop the provider after admission, restart Runtime and refuse stale grants. Resume under a fresh grant with one effect and one receipt visible in the App. | [ ] |
| AG-5 Qualify real handoff and failure cases | N | AG-4 | Installed provider journeys, controlled CPU fixture | Real project handoff and replacement proof, provider portability limits and no unintended spend. | [ ] |
| R Review rounds (at most 2 rounds, pending owner acceptance) | S | AG-5 | read-only | Review exact integrated candidate, claims, tests, limits and retained authority per [run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries); findings become bounded rows. | [ ] rounds used: 0 of 2 |

Do not start product work, choose a release branch, rent hardware or migrate live user data from this outline. Reuse existing owner plans and do not weaken tests. Scope overlaps and exact proof commands must be resolved at review before dispatch.
