# Tasks — Agent-created tools that stay maintained

[Plan](plan.md) · [Inputs](inputs.md). Draft, not authorization to dispatch.

| Task | Outcome | Depends on | Focused proof |
| --- | --- | --- | --- |
| 41-1 | Identify missing agent-facing operations in current pack authoring, tests and updates. | None | Pinned source and real success/negative tests |
| 41-2 | Implement narrow create/adapt/test/preview and proposed activation using existing extension interfaces. | 41-1 | Pinned source and real success/negative tests |
| 41-3 | Track dependency versions and propose tested repairs when upstream changes. | 41-2 | Pinned source and real success/negative tests |
| 41-4 | Demonstrate initial tool creation, real creative use, a later breaking update, refusal and rollback. | 41-3 | Pinned source and real success/negative tests |
| 41-5 | Prove whole React tool authoring, live modification and alternative view of the same resource on the single trusted-local Plan 78 witness. | 41-4, Plan 100 resource contract | A real agent extends an existing tool, creates and mounts a complete tool and modifies it without a core rebuild; same resource IDs/revisions/undo when switching views; a bad build/mount retains the last working version; denied grants and incompatible versions refuse. **The R19 witness is the trusted-local Plan 78 pack-authoring witness only:** Plan 46 open/bind, hosted delivery (Plans 101/47) and Plan 15 execution-elevation are **deferred to Release 20** and gate no R19 acceptance. |
| 41-6 | Migrate every `DynamicComponentRegistry.ts` consumer onto the one content-addressed admission/loading path, then **delete `DynamicComponentRegistry.ts`**. | 41-2 | Move B exit: the batch admission, schema lookup and built-in precedence call sites (`DynamicEffectRegistry.ts:7`, `DynamicSequenceRegistry.ts:12`, `effects/index.tsx:102`) plus the **DB-stored user effect/sequence source** (`sequences/registry.ts:274`) all run on the one content-addressed loader over one manifest authority; `DynamicComponentRegistry.ts` is gone via the retirement ledger with no shim, and the thin HMR/disposal, subscription and Python-discovery projections still pass. |

Before dispatch specify exact owners, bounded source scope, input handoffs, integration route and focused acceptance on the chosen candidate.
