# Timeline fit and finish · Release 18 rehearsal

**Verdict: ACCEPT for planning**, 13 December 2026. A fresh Astra reviewer returned HOLD on [the initial lane](https://github.com/banodoco/astrid-dev/commit/a16989c3ee93bd140d580568142c8e9a85c3298b) against [Dev main](https://github.com/banodoco/astrid-dev/commit/52b686c1853d91510716be2876e6365d023dda2f). A different fresh Astra reviewer checked [the corrections](https://github.com/banodoco/astrid-dev/commit/b91de78818b1ac19a031e7f1a5d4520fb44d8197) and accepted all six. This supersedes the [earlier placement](../../../plans/136-shot-windows-and-sound/evidence/sense-check.md). No task, installed claim or launch was approved by this exercise.

## Findings and disposition

1. **Blocking, resolved.** The original direct-dispatch text would have selected plan managers with none assigned. [Roles](../briefs/timeline-fit.md#roles) now declare one programmatic deployer for all three projects, one supervised first start and a shared cap. The Lead verifies the creator identity and completes the launch message. Read-only inspection resolves all three plans and standby. A further check with the actual [capacity parser](../../../scripts/otto_dev.py) caught the missing word “new” before “starts”. The corrected text parses as three open writers, three new starts per tick and three Ember workers within the same cap.
2. **Blocking, resolved.** A worker receives [one repository](../../../agent/shared/workstreams/start-session.md#procedure). SWN-7 and ARC-6 now test Agent alone. PG-2a tests the App provider fixture. PG-4 and PG-5 verify synthetic comparisons and supplied receipts in Dev. ARC-1 can run offline. The Qualifier owns [TF-1 through TF-4](../qualification.md#timeline-fit-and-finish).
3. **Blocking, resolved in scope.** [Agent requires the pinned descriptor](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline_import_prepare.py#L93-L105). [Exported media](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/sdk/timeline_export.py#L302-L316) must [match publication dependencies](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/lib/timeline-transfer.ts#L340-L352). PG-1 and ARC-2 test copy membership and remapping. Distinguish an unavailable runtime from a missing pin. Hold the claim if no legal binding exists.
4. **Blocking, resolved.** [128 CR-3/3d/5](../../../plans/128-pack-renderers-assembled/tasks.md) and [125 EA-2f–h](../../../plans/125-element-runtime-adapters/tasks.md) own managed copies and preview scheduling. PG-3 tests their result in a separate file. TF-4 counts task admissions even with the producer installed, catching automatic work triggered indirectly on import.
5. **Blocking, resolved.** The [App stream checks length](https://github.com/banodoco/astrid-app/blob/bf30631f044350cb0d787000d384cd15fe1775af/src/tools/video-editor/lib/timeline-transfer.ts#L246-L270). ARC-5a checks a same-size substitution before delivery. ARC-3b covers the [CLI caller](https://github.com/banodoco/astrid-agent/blob/f7efe996fec5c32a7d6be3f73211ed6a4362282d/astrid/packs/timeline/cli.py#L155-L162). Both follow 137 D1.
6. **Nonblocking, adopted.** Add [126 RS1.3](../../../plans/126-timeline-statuses/tasks.md) guide and draft cases to both projections. Reconsider SWN-3 for N after RS1. Keep the 2/1/1 review limits.

## Sizing inside Sense Check

| Project | N | X | S review | Provisional engineering days |
| --- | ---: | ---: | ---: | ---: |
| [136](../../../plans/136-shot-windows-and-sound/evidence/card-check.md) | 6 | 2 | 2 | 8–13 |
| [137](../../../plans/137-predictable-timeline-archives/evidence/card-check.md) | 9 | 1 | 1 | 5–9 |
| [138](../../../plans/138-portable-producers-in-the-stage/evidence/card-check.md) | 6 | 0 | 1 | 7–12 |
| Total | 21 | 3 | 4 | 20–34 |

Count each row once. Of 24 build cards, 87.5% are N and 12.5% X. All four S rows are independent reviews. The three X cases are the reversible mapping, enforcement across validation and history, and snapshot races. They need specific judgment. Keep the CLI and stream checks separate because their writers, failures and proofs differ. PG-3 became N when the provider retained ownership. An extra sizing review would repeat the card check. Readiness still requires current pins, decision limits, permits and venues. These are effort estimates, not measured durations or spending authority.

## Reconstruct the run

- With owner activation, release eligibility and a verified host, start SWN-1 alone or ARC-1 if held. After verified proof fill available slots from ARC-1, PG-1, SWN-2 and ARC-2 without repeating a completed card.
- Remove either landing. PG-5 waits. The local comparison script and the other independent plan continue. Move a dependency pin. Rebuild that consumer and replay its comparisons before accepting the join.
- Withhold the installed machine. Defer PG-1 if its inventory is missing, and hold the installed qualification rows. Both other plans can prepare their synthetic examples.
- Let each plan pass with the author cache intact. Remove access to that workspace on the recipient. TF-4 must detect a missing or stale approved copy. Withhold lane completion and the relevant R19 promise until verified.
