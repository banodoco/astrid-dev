# Card check — Media short ids, follow-up

Per the [card check](../../../agent/shared/workstreams/sense-check.md#card-check), after the sense check ([report](sense-check.md)) and the row edits it led to. Facts were checked against Runtime `def73d7c`, Agent `cbf0d3244` and App `bf30631f0` on `release/17/main`, and the first slice at `109cd01a8`. No card is dispatchable until the plan is `plan ready`; the notes below are what stops a card starting.

MS-1 | RUNNABLE once the first slice's contract is merged (the branch holds the contract commit only; the resolver code is not there yet). Row edited: route `/objects/resolve`, 422/404/409, contract artifacts, `short_id` over all distinct digests, 1.5 to 2 days
MS-2 | RULING stored column or derived classification (D8); recommended default derived from `managed_output_associations`, no schema change. Row edited to the derived default
MS-3 | FIX applied: opt-in `class` filter, default unchanged, filters in the cursor scope, no unknown-parameter rejection. RUNNABLE after MS-1 and MS-2
MS-4 | WAITING on RS1. Row edited: needs a Runtime read for `short_id`, owns the App resolve client, `downloadMedia.ts:62` and its id type to check first
MS-5 | WAITING on D5, D6, D7 and RS1; estimate raised to 4 to 5 days; consider splitting archive/reference check/dry-run from hard delete
MS-6 | WAITING on MS-5. Row edited: gallery delete takes a generation id (`useMediaGalleryActions.ts:99-160`), so it maps to an object first
MS-7 | WAITING on MS-4, MS-6, MS-9, MS-10. Row edited: proof only, reuse `reference_realm.py` and `tests/http_helpers.py`
MS-8 | WAITING on MS-7. FIX applied: `cli-journeys.md` is in astrid-agent
MS-9 | WAITING on RS1 and #3471 landing. Row narrowed to the `edits.py` guard and remaining wrappers
MS-10 | WAITING on RS1. New row: Agent CLI and SDK list, search, default class filter, `show` through the route
RS1 | RUNNABLE after MS-1 to MS-3
R | WAITING on all other cards
