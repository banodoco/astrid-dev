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

One new module, `src/sdk/records.ts`, exported from `@astrid/editor-sdk`. SV-1 settles the exact types against the fixtures; this is the shape it has to keep.

```ts
type Revision = string | number;          // compare for equality only, never for order
interface Stored<T> { id: string; revision: Revision; value: T; updatedAt: string }

interface RecordStore {                   // what a storage backend supplies
  get(id): Promise<Stored<unknown> | null>;
  create(id, value): Promise<Stored<unknown>>;
  update(id, value, expected: Revision): Promise<Stored<unknown>>;
}
documentRecords(ctx.creative.documents, kind): RecordStore;

openRecord<T, E = T>({ store, from: Stored<T>, check, rules? }): OpenRecord<T, E>;
changeRecord<T>({ store, id, from?, check, change, attempts? }): Promise<ChangeResult<T>>;
createRecord<T>({ store, id, value, check, earlier? }): Promise<CreateResult<T>>;

interface RecordRules<T, E> {             // optional, supplied by the pack
  apply(value: T, edit: E): T;
  rebase(input: { seen: T; edits: readonly E[]; stored: T; override: boolean }):
    { value: T } | { problems: readonly string[] };
}

interface OpenRecord<T, E> {
  stored(): Stored<T>;                    // last confirmed
  value(): T;                             // stored, plus unsaved edits
  state(): { unsaved: boolean; writing: boolean; problems: readonly string[] };
  edit(edit: E): T;
  save(): Promise<Outcome<T>>;
  drain(): Promise<Outcome<T>>;           // save until nothing is unsaved, or it stops
  refresh(): Promise<Outcome<T>>;
  keepMine(shown: Clash<T>): Promise<Outcome<T>>;
  useTheirs(shown: Clash<T>): Promise<Outcome<T>>;
  subscribe(listener: () => void): () => void;
  close(): void;
}
```

- **It opens from a record the pack has already read and checked.** Listing stays with the pack, through the document calls it has. A shared list would start a query language.
- **Without rules,** an edit is the whole new value, and any change underneath it is a clash.
- **Outcomes are named,** never guessed: `saved`, `already` (what is stored already says this), `unchanged`, `reloaded`, `clash` with both versions, `refused` with reasons, `gone`, and `uncertain` when no reply came and reading back did not settle it.
- **`changeRecord`** runs on what is stored now. With `from`, it starts at the version the caller saw and returns a clash if that has moved in a way the change does not accept. `attempts` is set by the caller; World Explorer needs four.
- **`createRecord`** returns the stored value when the id is taken, so a pack can compare or report it. `earlier` lets a retry replace exactly the content its own first try sent.

## 3. What it guarantees

1. **One at a time.** Saves and choices on one open record never overlap. A save asked for during another joins it.
2. **Edits during a save stay unsaved,** and are checked against what the person was looking at, not only against what was saved. *Example:* you save line A, an agent changes line B, and you type in B before your save returns. B is a clash, not an overwrite.
3. **Equal content is not proof of who saved it.** After a lost reply, matching content means "nothing left to save" for a typed edit. It is never used to say that a change such as "add one" ran. A one-step change is retried only after a definite "version moved" refusal, never after silence.
4. **Only a moved version is retried.** The same status can mean the caller has no right to write; that is refused at once.
5. **A late read never replaces a newer one or an unsaved edit.** Order comes from the order of requests, not from comparing revisions.
6. **A choice applies only to the clash that was shown:** that stored revision and that last local edit. It overrides once. If something moved again, the person is asked again.
7. **If merging gives a record that breaks its format,** that is a clash with both versions, not a failure.
8. **A deleted or unreadable record keeps the edits** and says so.
9. **A closed record is finished.** It is tied to the project, kind and id it was opened with. Closing it stops retries and ignores late replies, so switching project can never write into the wrong one.

The module knows nothing about React, cards or notes. The panel decides when to save, refreshes on focus, and reports unsaved work to the editor as it does now.

## 4. Fitting SQLite tables later

**The rule that has to survive.** If a record's parts become rows, one change must check the record's own revision and the revision of every row it touches, in one transaction, and reads must return both together. Every writer has to follow it, including an agent using SQL directly.

- [Plan 57](../57-pack-database-extensions/design.md) already requires a version on each row and allows a batch of row changes. It does not yet require the parent check, and direct SQL could skip it. This plan hands that to Plan 57 as a requirement.
- **What is a clash.** Moving a card while someone edits a line in it is not one: the first check fails, and the Recorder's rule then keeps both. Moving or changing the same line is one, and the person is asked.
- **The proof here is small.** The contract tests take a store as input. They run on the document store and on a test-only store that keeps a parent and its children separately and commits them together. It shows the interface does not depend on whole documents. It does not test SQLite or Plan 57.
- **Moving a pack is more than changing its store.** Its lists, and any place that saves a revision as a number, such as a take's `script_version`, change too. That move is Plan 57's job.

## 5. What each pack keeps

| Pack | Moves to the shared part | Stays |
| --- | --- | --- |
| Starter notes | the queue, save loop, refresh and choices in `notes.ts` | note format, list, the choice buttons |
| Recorder scripts | `writeEdits`, `openScriptStore`, read and create helpers | `applyEdit`, `layOver`, `goneProblems`, `reapplyProblems` as its rules; `typed.ts`; the clash screen |
| Recorder takes | `createTake`'s safe create, `setArchived`'s retry | the take format; Add to Astrid's own order of steps |
| World Explorer | the retry loop in `updateLibrary` | the list format and its merge |

A pack built on this needs an Astrid that has it. The pack records the SDK version it needs, and an older Astrid refuses it with the reason instead of opening a broken panel. Today that version is fixed at `1.0.0` (`config/vite/extensionImportMap.ts:43`), so SV-3 has to raise it.
