# One safe way for packs to save their data

**Project:** One safe way for packs to save their data

**Goal:** Any pack with an editor panel can save its own data without losing or silently overwriting an edit, using one shared Astrid part instead of writing its own, and the Recorder runs on it.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 8–12 engineering days

**Waiting on:** [Plan 156](../156-recorder-and-pack-kit/plan.md) to land the Recorder, its takes and the pack starter in a release branch. SV-6 also waits on [Plan 145](../145-threejs-worlds-pack/plan.md) TH-3, which moves World Explorer.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [LS-003 — Frontend and backend extension composition](../../vision/gaps/LS-003-full-stack-contributions.md) (primary), [LS-005 — Agent-created tools that stay maintained](../../vision/gaps/LS-005-agent-managed-tools.md) (supporting).

## Outcome and scope

**In plain words.** A person and their agent can edit the same pack data at once. Today each pack has to work out for itself how to avoid losing one side's edit. The Recorder, the pack starter and World Explorer each wrote their own version, and the first review of the Recorder found several ways to lose an edit. This project writes that part once, in Astrid's extension SDK, and moves all three onto it.

A pack author gets two things:

1. **An open record,** for a panel someone types in. It keeps edits made during a save, saves one at a time, works out what happened when a reply was lost, reads again when the person comes back, and reports a real clash with both versions so the person can choose.
2. **A one-step change,** for a button or a list. It reads the latest data, applies the change and saves it, trying again if someone else saved first. It never repeats a change when it cannot tell whether the first try worked.

A pack that supplies nothing extra gets the simple rule: if the stored record changed while you were editing, you are asked. A pack that can merge its own data, as the Recorder does for cards and lines, supplies that rule. The shared part never guesses how to merge.

**Any pack can use it as soon as it lands.** It works on the project documents Astrid keeps today, so it needs no new storage and changes no saved data. Scripts, takes, notes and worlds keep their ids, formats and contents.

**It is meant to outlast documents.** [Plan 57](../57-pack-database-extensions/plan.md) will let larger packs own SQLite tables. Nothing here assumes how a record is stored, and the same tests run against a small stand-in that keeps a record and its parts separately. That shows the interface fits rows. It does not test SQLite or show that Plan 57 works, and [design.md](design.md#4-fitting-sqlite-tables-later) names the one rule Plan 57 must add.

**Left out:** SQLite tables, search, filters, linked lists, live updates, saving a video and a record in one step, a general undo, unfinished-file storage in the browser, camera capture, and conflict wording or layout, which stay with each pack. Keyboard handling for panels is a separate small change.

## Existing work and decision

[design.md](design.md) has the interface and rules; [inputs.md](inputs.md#planning-evidence) has the evidence and alternatives.

- **Reused:** the Recorder's save logic, which already passed its review fixes, is the source. The pack starter's and World Explorer's are the check that the shared part is not Recorder-shaped.
- **[Plan 156](../156-recorder-and-pack-kit/plan.md)** left a shared data SDK out of its scope. This plan adds only the saving part of one, as a separate decision.
- **[Plan 139](../139-ideas-pack/plan.md) IP-2** still owns subjects, filters and archive rules for records on the Python side.
- **Plan 57** still owns tables, migrations, backup and the change feed.

## Sequence and readiness

Build the shared part and its tests, move the starter, then have a fresh agent try it. **Then stop and look.** If the starter is not clearly simpler to read and change, or the fresh agent has to learn a framework to use it, stop and drop the project. Moving lines from a pack into the SDK does not count as simpler by itself. The Recorder moves only after that check.

The work starts from a release branch that already holds Plan 156's Recorder with its two "Add" buttons; plan branches may not be stacked on one another. It must not delay those buttons. No release holds this plan yet, and starting it needs the owner's go. Details are in [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** the panel document calls (`list`, `get`, `create`, `update` with an expected version), the panel schema check and the unsaved-work service, all in Plan 156's App branch.

**Produces:** the open record and one-step change in `@astrid/editor-sdk`; the parent-revision rule handed to Plan 57; one set of tests that any store behind them must pass, which Plan 57 can reuse for its tables; and a starter and guide that use them.

## Completion

- **A new pack.** A fresh agent makes a small pack with two kinds of data from the guide, writes no saving code of its own, and loses nothing when its panel and an agent edit the same record.
- **The Recorder.** All its existing tests for lost, late and clashing edits still pass with the same expected results. About 300 fewer lines of its own is the target, reported with the lines added to the SDK. A script and take saved before the move open unchanged after it.
- **World Explorer.** Two viewers adding different worlds at once keep both.
- **Negative cases.** An edit made during a save, a lost reply, a stale choice, a deleted record and a refused save never lose words or report a save that did not happen.
- **Rows.** The same tests pass on the row-based stand-in, including a line edited while its card moves, which keeps both, and a line edited while the same line moves, which asks.

The proof covers local Astrid. Hosted use, and real SQLite tables, stay with their own plans.
