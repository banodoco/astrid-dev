# Tasks — One local and cloud runtime

**R22-0.** After scope acceptance, the [cloud-activation](../../releases/22/briefs/cloud-activation.md) orchestrator rewrites these cards against the locked scope before dispatch. Pin product heads, exact file allowances, inputs, tests, routes and review limits. The [lane go](inputs.md#planning-evidence) remains pending.

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** LC-1 onward. **Critical path:** LC-1 → LC-2 → RS1 → LC-3 → LC-4 → LC-5 → R. **Test inventory:** Runtime remote-worker activation/deployment, local worker composition, lease/task/auth/backup/receipt tests and Plan 50 recorded provider corpus; Plan 32 placement fixtures and Plan 100 conformance. Re-inventory exact tuple.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| LC-1 Inventory local and remote role/placement contracts | N | Plan 100 | Runtime/Agent and cloud plans read-only | Trace NF-3 roles and NF-5 corpus through RunPod and the native launch interface. Separate local delegation from remote ownership, with no second task path. | [ ] |
| LC-2 Specify headless deployment and scoped worker parity | X | LC-1 | Native role/manifest, deployment and auth contracts | Explicit authority and transfer; deterministic negative cases, no multi-master or spend. | [ ] |
| RS1 Review stop — contract/ownership before implementation (at most 1 round) | S | LC-2 | read-only | Independent critique of source, authority, parity/negative evidence and overlap; resolve findings before downstream tasks. | [ ] rounds used: 0 of 1 |
| LC-3 Build reproducible local/remote native artifacts | X | LC-2, RS1, Plan 103 | Runtime packaging and deployment adapters, Agent and App locks and generated contracts, isolated CPU environment | Align Runtime → Agent → App per the [pin order](../../releases/22.md#branches). Prove the same signed source and version in both placements. Launch headlessly on 103, bind its four published interfaces and refuse wrong identity or mismatched manifests. | [ ] |
| LC-4 Exercise delegation, interruption and cleanup | X | LC-3 | Conformance and controlled remote/local test journeys | Run one capability locally and by scoped delegation with approved inputs and one verified receipt. Separately start remote authority on an isolated workspace. Reject stale leases, revoked credentials, unauthorized upload, duplicate settlement, unsupported hardware and unapproved spend. Verify cancellation and cleanup. | [ ] |
| LC-5 Handoff to existing cloud plans | N | LC-4 | Evidence, deployment guide and owner coordination | Give 26 the role manifest, verified custody and SP-0a receipts. Document limits of CPU proof and revoke credentials after use. | [ ] |
| R Review rounds (at most 2 rounds, pending owner acceptance) | S | LC-5 | read-only | Review exact integrated candidate, claims, tests, limits and retained authority per [run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries); findings become bounded rows. | [ ] rounds used: 0 of 2 |

Do not start product work, choose a release branch, rent hardware or migrate live user data from this outline. Reuse existing owner plans and do not weaken tests. Scope overlaps and exact proof commands must be resolved at review before dispatch.
