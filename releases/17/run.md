# Release 17 — run board

The live state of the Release 17 run. It's rewritten at every check-in. The brief ([`releases/17.md`](../17.md)) holds intent and approach.

## Now (13:30 UTC, Mon 30 Nov)

Release 17 is a draft with no release manager yet. One lane runs ahead of the rest: `workspaces` (Plans 113 and 114), which ships as soon as it is ready, by the owner's direction of 30 November.

### Boards

Every Lead, orchestrator, manager and the Qualifier has its own board, an astrid-dev issue titled `board: release 17 lead`, `board: lane <lane>`, `board: lane <lane> plan <P>`, `board: release 17 plan <P>` or `board: release 17 qualification` ([rules](../../agent/shared/run-contract.md#coordination-boards-and-check-ins), item 1).

### Lanes

| Lane | Session | Brief | State |
|---|---|---|---|
| workspaces (Plans 113, 114; board [`board: lane workspaces`](https://github.com/banodoco/astrid-dev/issues/2357)) | not yet recorded; the orchestrator records it in its brief at its first progress PR | [briefs/workspaces.md](briefs/workspaces.md) | running, from the owner's go of 30 November |

The split was chosen by the owner on 30 November 2026: one lane, one orchestrator, a Codex manager on ChatGPT for each plan. Groupings not chosen: both plans as one project (split so each runs with its own manager), and running them outside a release (Plan 113 changes Otto, which the outside-release route does not cover). Each lane's launch is in its brief ([lane template](../../templates/release/lane.md#launch)).

### Waiting on the owner

- Nothing for this lane until its Owner only points: the Otto release, resuming Plan 96, the rename window and merging Plan 114's project branch.

## Standing rulings

- 30 Nov 2026 (owner): the `workspaces` lane ships as soon as ready, ahead of the rest of Release 17. Its work lands by PR to `main` in banodoco/otto and banodoco/astrid-dev, not through `release/17/main`; this release's record pins what it shipped. The release record's Branches table can name only `release/17/plan-<PP>` rows and has no row type for Otto, so it lists `release/17/plan-113` and `release/17/plan-114` as placeholders the lane does not cut; this gap is filed as [banodoco/astrid-dev#2354](https://github.com/banodoco/astrid-dev/issues/2354) and is in scope for Plan 114.
