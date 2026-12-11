# Tasks — Adopt the open timeline format in Astrid

[Plan](plan.md) · [Inputs](inputs.md)

Draft outline only; no dispatch. Before run authorization, pin exact sources, migration fixtures, repository paths, review stops and executable focused checks.

**Task ids:** AOT-1 onward. **Critical path:** AOT-1 → AOT-2 → AOT-3 → AOT-4 and AOT-5 → Plan 102 TE-4/TE-5 → AOT-6 → AOT-7. Plan 102 TE-1/TE-2 can prepare from the accepted Plan 129 engine and AOT mapping; see [shared handoff](../129-open-creative-documents/end-state.md#sequence-and-handoff). **Engineering estimate:** 30–50 days (central 40). **Test inventory:** current Runtime schema, composition and commit/history; Agent native edit/render/asset/pack tests; App editor/save/preview and migration tests; enumerate exact selectors at AOT-1.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AOT-1 Pin standalone artifacts and inventory Astrid timeline consumers | N | Plan 129 accepted output | read-only product and contract inventory: schema, vendored ops/composition, Agent SDK/core, App, Runtime and renderer paths | Exact source versions, all authority/serialization/render paths, supported capability matrix; capture command/time oracle for Plan 102 | [ ] |
| AOT-2 Design semantic mapping and migration strategy | S | AOT-1 | design old/new mapping, compatibility, host resource resolution, preservation, backup/rollback | Representative legacy documents; explicit mapping/loss/refusal oracles; one authoritative writer; staged export/import and renderer plan; handoff to TE-2 | [ ] |
| AOT-3 Independently review and agree migration scope | S | AOT-2 | read-only review and owner decision | Challenge parity, data safety, Plan 100/102 overlap, release and rollback; exact implementation paths and checks agreed | [ ] |
| AOT-4 Implement supported conversion and reversible migration candidate | S | AOT-3 | contingent Runtime/schema/resource and migration boundary, export/import first; no live cutover yet | Exact old/new semantic equality, recovery, unknown fields, pinned assets and no silent loss; versioned candidate for TE-4 | [ ] |
| AOT-5 Adopt standalone read/evaluation and renderer contracts in Astrid | S | AOT-3 | contingent Agent/App inspection and host resource adapters, existing Remotion/FFmpeg/pack render paths; editing authority owned by Plan 102 | Read/inspect/text export and render parity, status/variant parity, no independent write path; versioned adapter candidate for TE-4 | [ ] |
| AOT-6 Prove integrated real-project migration, recovery and rendering | S | AOT-4, AOT-5, Plan 102 TE-5 accepted candidate evidence | contingent integrated qualification and separately approved guarded migration | Actual reopen, text/visual/API edit parity, stale/invalid edits, backup/rollback and supported-profile evidence | [ ] |
| AOT-7 Retire proved obsolete representation paths and hand off release evidence | S | AOT-6 | contingent approved removal and integration, coordinate operation/provider retirement with TE-5/R | No duplicate canonical representations or authorities; exact retained compatibility, retirement ledger and release/qualification receipts | [ ] |

No product run, migration, spend or release is authorized. Split contingent cards into reserved paths and exact focused selectors at scope review.
