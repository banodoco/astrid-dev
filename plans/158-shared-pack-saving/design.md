# Design — One safe way for packs to save their data

[Plan](plan.md) · [Inputs](inputs.md) · [Tasks](tasks.md)

Source is cited at astrid-agent `a6d8607c1` and astrid-app `31220844b`, Plan 156's joined working branches. Names here are the proposal; none of it is built.

## 1. What exists

| Where | What it does | On a clash |
| --- | --- | --- |
| Recorder `ui/recorder/records.ts` (734 lines) | queue, one save at a time, lost-reply check, refresh, keep mine or use theirs | replays each edit on the newer script; asks when the same item moved |
| Recorder `ui/recorder/takes.ts` (`createTake`, `setArchived`) | safe create, and a small change with retries | re-reads and tries again |
| Starter `ui/editor/notes.ts` (270 lines) | one draft per note, one save at a time | asks about the whole note; does not recognise its own lost save |
| World Explorer `explorer/library.ts:32-56` | one-step change to a list, four tries | re-reads and applies the change again |

The document calls raise status 409 when the version moved. An update sends a new request key each time, so a retry after a lost reply is refused, and only reading back shows whether the first one landed. Nothing tells a panel that an agent saved; the panel has to read again.

## 2. The interface

One new module, `src/sdk/records.ts`, exported from `@astrid/editor-sdk`.

```ts
type Revision = string | number;          // compare for equality only
interface Stored<T> { id: string; revision: Revision; value: T }

interface RecordStore {                   // what a storage backend supplies
  get(id): Promise<Stored<unknown> | null>;
  create(id, value): Promise<Stored<unknown>>;
  update(id, value, expected: Revision): Promise<Stored<unknown>>;
}
documentRecords(ctx.creative.documents, kind): RecordStore;

openRecord<T, E = T>({ store, id, check, rules? }): OpenRecord<T, E>;
changeRecord<T>({ store, id, check, change, ifMissing? }): Promise<ChangeResult<T>>;
createRecord<T>({ store, id, value, check }): Promise<CreateResult<T>>;

interface RecordRules<T, E> {             // optional, supplied by the pack
  apply(value: T, edit: E): T;
  rebase(base: T, edits: readonly E[], theirs: T, keepMine: boolean):
    { value: T } | { problems: readonly string[] };
}

interface OpenRecord<T, E> {
  value(): T;
  unsaved(): boolean;
  edit(edit: E): T;
  save(): Promise<Saved<T> | Clash<T> | Refused>;
  refresh(): Promise<Refreshed<T>>;
  keepMine(shown: Clash<T>): Promise<Saved<T> | Clash<T> | Refused>;
  useTheirs(shown: Clash<T>): Promise<Reloaded<T> | Clash<T> | Refused>;
  subscribe(listener: () => void): () => void;
}
```

- **Without rules,** an edit is the whole new value, and any change underneath it is a clash.
- **Listing stays with the pack,** through the document calls it already has. A shared list would start a query language.
- **`check`** is the panel schema check, plus any extra rule the pack adds. A record that fails it is shown as refused, never rewritten.

## 3. What it guarantees

1. One save at a time per open record. A save asked for during another joins it.
2. An edit made during a save stays unsaved until its own save lands.
3. A save whose reply was lost is recognised by reading back and comparing content. A match counts as saved; anything else goes through the ordinary clash rule.
4. A late read never replaces a newer one, and never replaces unsaved edits.
5. A choice applies only to the clash the person was shown: that stored revision and that last local edit. If either moved, they are asked again.
6. Three tries, then a plain failure with the edits kept. "Saved" is returned only after the store confirmed it.
7. A deleted or unreadable record keeps the edits and says so.
8. `changeRecord` runs the change on what is stored now, writes nothing when nothing changed, and never runs on a record with an unknown format.

The module knows nothing about React, projects, cards or notes. The panel decides when to save, refreshes on focus, and reports unsaved work to the editor as it does now. It closes the record when the project changes.

## 4. Fitting SQLite tables later

- `Revision` is opaque, as in [Plan 57 section 3](../57-pack-database-extensions/design.md).
- **The whole record keeps one revision, even if its parts are rows.** Every change to a line or its order also checks the script's revision. Without that, editing a line while an agent moves its card could save both and tell no one.
- Moving a pack from documents to tables, and stopping older versions from writing the old copy, is Plan 57's job. The pack changes the one line that names its store.
- The contract tests take a store as input. They run on the document store and on a test-only store that keeps a parent row, card rows and line rows in SQLite. The test store never ships.

## 5. What each pack keeps

| Pack | Moves to the shared part | Stays |
| --- | --- | --- |
| Starter notes | the queue, save loop, refresh and choices in `notes.ts` | note format, list, the choice buttons |
| Recorder scripts | `writeEdits`, `openScriptStore`, read and create helpers | `applyEdit`, `layOver`, `goneProblems`, `reapplyProblems` as its rules; `typed.ts`; the clash screen |
| Recorder takes | `createTake`'s safe create, `setArchived`'s retry | the take format; Add to Astrid's own order of steps |
| World Explorer | the retry loop in `updateLibrary` | the list format and its merge |

A starter pack built on this needs an Astrid that has it. An older Astrid must refuse the pack with a clear message instead of opening a broken panel.
