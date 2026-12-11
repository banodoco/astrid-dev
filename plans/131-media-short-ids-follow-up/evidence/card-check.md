# Card check — Media short ids, follow-up

Per the [card check](../../../agent/shared/workstreams/sense-check.md#card-check), after the sense check ([report](sense-check.md)) and the row edits it led to. Facts were checked against Runtime `def73d7c`, Agent `cbf0d3244` and App `bf30631f0` on `release/17/main`, and the first slice at `109cd01a8`. No card is dispatchable until the plan is `plan ready`; the notes below are what stops a card starting.

MS-1 | RUNNABLE once the first slice's contract is merged (the branch holds the contract commit only; the resolver code is not there yet). Row edited: route `/objects/resolve`, 422/404/409, contract artifacts, `short_id` over all distinct digests, 1.5 to 2 days
MS-2 | RUNNABLE after the first slice. D8 ruled: derived from `managed_output_associations`, no schema change
MS-3 | FIX applied: opt-in `class` filter, default unchanged, filters in the cursor scope, no unknown-parameter rejection. RUNNABLE after MS-1 and MS-2
MS-4 | WAITING on RS1. Row edited: needs a Runtime read for `short_id`, owns the App resolve client, `downloadMedia.ts:62` and its id type to check first
MS-5 | WAITING on RS1 (D5 to D8 ruled 8 Dec 2026). Reshaped for hard delete: catalog row, D5 refusal and `force`, batch, tombstone, schema 34; 3 to 4 days. Code facts re-read at Runtime `def73d7c`: 19 ownership sites, five tables with foreign keys to `objects`, no delete-driven byte removal
MS-6 | WAITING on MS-5 and RS2. Row edited: `--force`, dry-run, history confirm; gallery delete takes a generation id (`useMediaGalleryActions.ts:99-160`), so it maps to an object first
MS-7 | WAITING on MS-4, MS-6, MS-10, MS-13. Row edited: proof only, reuse `reference_realm.py` and `tests/http_helpers.py`
MS-8 | WAITING on MS-7. FIX applied: `cli-journeys.md` is in astrid-agent
MS-9 | DROPPED 8 Dec 2026: the `edits.py` guard and placement ids are covered by the first slice; MS-7 proves them
MS-10 | WAITING on RS1. Narrowed 8 Dec 2026 to `media list` (short id, search, default class filter, `--run-files`) and `show` through the route
RS1 | RUNNABLE after MS-1 to MS-3
R | WAITING on all other cards
MS-11 | WAITING on MS-5. New. Audit of 19 `relation='managed'` sites named; placeholder contract; the three tests that delete an owner row must stay green. Facts read at `def73d7c`; a runner re-checks line numbers at dispatch
MS-12 | WAITING on MS-5 and MS-11. New, irreversible. Candidate rule, mark-then-unlink, ingest race (`service.py:5833`), Doctor and backup changes named; proof includes shared-bytes survival and the concurrent import in both orders. Backup lock behaviour to re-check at dispatch
MS-13 | WAITING on MS-11, MS-4 and MS-10. New. Placeholder display in App and CLI over a shared vector
RS2 | WAITING on MS-5, MS-11 and MS-12. New: one round before any client can delete
