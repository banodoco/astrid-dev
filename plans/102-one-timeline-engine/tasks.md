# Tasks — One native timeline engine

[Plan](plan.md) · [Inputs](inputs.md)

**Draft task outline:** no implementation or dispatch authorized. Before dispatch, replace broad candidate scopes with exact permitted files, pinned source/dependency identities, real focused commands, route decisions and accepted review bounds. Each proof below is a required observable result, not an executed test.

**Task ids:** TE-1 onward. **Critical path:** TE-1 → TE-2 → RS1 → TE-3 → TE-4 → TE-5 → R. **Engineering estimate:** 15–25 days (central 20), net of Plans 129 and 130. **Cross-plan gate:** TE-4 consumes AOT-4/AOT-5 candidate; TE-5 evidence feeds AOT-6; coordinate final operation retirement with AOT-7. **Test inventory:** Runtime test_timeline_commit_{contract,acceptance,auth*,crash,history_reuse,restore*,closure*,film_fixture,port,execution}.py and tests/test_timeline_commit_cost.py; Agent SDK timeline tests and App timeline contracts/real save-render fixtures. Re-inventory exact names/lanes.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| TE-1 Freeze product semantic oracle and edit corpus | N | Plan 100 timeline seam; Plan 129 accepted contract | Runtime/Agent/App contracts, real and synthetic fixtures; coordinate AOT-1 | Exact command, revision, rounding, restore, denial, crash and renderer readback vectors; reference runs. | [ ] |
| TE-2 Design shared-engine adapter and transaction boundary | X | TE-1, Plan 130 AOT-2/AOT-3 mapping decision | versioned Plan 129 engine API, product command/result mapping, authority and preview boundary | No second kernel; no storage or provider coupling in common library; review rounding, extension and migration semantics. | [ ] |
| RS1 Review stop — contract/ownership before implementation (proposed one round) | S | TE-2 | read-only | Independent critique of source, authority, parity/negative evidence and overlap; resolve findings before downstream tasks. | [ ] |
| TE-3 Implement product provider adapter in reviewed slices | X | TE-2, RS1, Plan 129 accepted engine | Astrid semantic commit provider and typed command/closure mapping, product-specific admission/inverse integration | Differential parity per operation, history/undo, nested timeline/opaque fields; planted rounding error fails; common calculations delegated to shared engine. | [ ] |
| TE-4 Wire authoritative Python provider and TS/Python clients | X | TE-3, Plan 130 AOT-4 and AOT-5 candidate | Agent SDK provider adapter, Runtime commit seam, App SDK and local edit preview | Both clients commit through same Runtime and shared engine, no direct persistence; preview reconciliation and concurrency negative proof. | [ ] |
| TE-5 Measure installed candidate edit/save and render parity | X | TE-4 | Heavy fixture, installed benchmarks and rendering readback on staged Plan 130 candidate | Compare accepted timing and correctness gates, repeated saves and crash/undo; exact library version and candidate receipts to AOT-6 and Plan 103; ledger of redundant operation paths. | [ ] |
| R Review rounds (proposed at most 3, owner confirmation pending) | S | all other tasks | read-only review; coordinate AOT-6/AOT-7 retirement approval | Review exact integrated candidate, claims, tests, limits and retained authority per [run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries); findings become bounded rows; retire product edit paths only on accepted parity and separate approved implementation cards. | [ ] |

Do not start product work, choose a release branch, rent hardware or migrate live user data from this outline. Reuse existing owner plans and do not weaken tests. Scope overlaps and exact proof commands must be resolved at review before dispatch.
