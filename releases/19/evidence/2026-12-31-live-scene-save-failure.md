# Live-scene save failure and slowness — investigation record

31 Dec 2026 · [timeline-integration](../briefs/timeline-integration.md) · Plans [63](../../../plans/63-dependable-saving/tasks.md), [75](../../../plans/75-fast-saving/plan.md), [86](../../../plans/86-the-timeline-feels-fast/inputs.md), [35](../../../plans/35-one-home-for-user-state/tasks.md), [102](../../../plans/102-one-timeline-engine/tasks.md), [129](../../../plans/129-open-creative-documents/end-state.md), [130](../../../plans/130-adopt-open-timeline-format/tasks.md), [145](../../../plans/145-threejs-worlds-pack/tasks.md)

**What this is.** The evidence behind the owner's 31 December 2026 ruling: a live scene that could not be saved, the storage growth found beside it, and the extension-state storm found in the same session. It is a **shape-and-count record, not a data record**: no project name, no media, no timeline body and no private document content is copied here, in any fixture, or in this repository. Reviewed in combination by an independent GPT-6.3 Astra pass and an Opus 5.6 pass; the combined end state is the second half of this record.

## The reproduction

One project (`a261e17e…`), one timeline (`91505df5…`, a `live-scene-import` document), **8 clips**, with a **943 KB inline `app.liveScene.html`** carried on the clip element. Everything below was observed on that copy.

- **A delete could not be saved at all.** Deleting one parent clip emits a `doc.patch` effect of kind `list.remove` whose `before` is the **whole 949 KB clip row**. The request carries that same body twice — once under `commands[0].args.changes` and once under `steps[0].patch` — for about **1.90 MB** on the wire.
- The Runtime's `TIMELINE_BODY_BYTES` ceiling is **1 MiB**, so the request is refused before it is read: a **193-byte 413** returned in **1–4 ms**, followed by an early close of the connection.
- The early close reaches the dev server as an **`EPIPE` in the Vite proxy**; the browser sees a **500** it cannot classify, so the outbox treats the flight as unknown and **retries forever**. The editor reports the edit as declined (`LocalSaveDeclined`) while the person keeps pressing save. Nothing about this is a slow save; it is a save that can never be sent.

## Storage amplification

The same realm database (`realm.sqlite3`) was **134.3 MB**, of which **99.1% is append-only history** that no read path needs:

- **93.4 MB** `timeline_commit_history`
- **26.2 MB** `command_idempotency`
- **13.6 MB** `parent_composition_revisions`

Three writers dominate that growth; all three are proportional to something other than the edit:

- **`compile_mirrors`** (`astrid-agent/astrid/sdk/timeline/_recording.py:237-247`) writes the compiled mirror into `records_json`, so a **765 B clip add wrote 3.81 MB** of records.
- **Execution proofs** (`astrid-runtime/runtime_protocol/_commit_preview.py:25-89`) account for **68.6 MB**. Local commits `51e88af1b` and `b15544c84` elide the **28.5 MB** row, but the **40 MB** row is still written on atomic batches, because those batches read `timeline` even though the Runtime's own predicate (`runtime_protocol/timeline_commit_auth.py:2967`) does not require it.
- **Read cost follows the same shape.** A one-row `GET /composition-revisions?limit=1` reads **13.3 MB every 30 s**, because the ordering, the projection and the `limit+1` are all resolved above SQL.

Observed commit timing on that copy: **`store_write` 4.7 s**, **`store_lock_wait_ms` 38.9 s**, and a **worst commit of 77.8 s**. The plan's standing claim that "shrinking what SQLite stores (all of it is under 0.1 s, measured)" is disproved by these numbers and is struck in [Plan 75](../../../plans/75-fast-saving/plan.md).

## Extension-state storm

A second, independent cost sits in the same session:

- **`ext.state.events` reached 16,365 of a 16,384 B limit**, so every subsequent write answered **422 permanently** and the diagnostic grew without bound.
- Window focus/change handlers **reset the inventory fingerprint and bumped `refreshKey` on every event**, so refreshes never settle.
- Manifest comparison is by reference at **`extensionLifecycle.ts:589`**, so an unchanged manifest still reads as changed to the lifecycle.

## Combined end state (Astra + Opus 5.6, 31 Dec 2026)

Five principles, agreed by both reviewers:

1. **A clip holds what was authored, or a hash of it.** Never a copy of the authored bytes inside the edit that moves it.
2. **Two storage primitives: a content-addressed store and versioned records.** Telemetry is a **bounded log**, never a growing document.
3. **The Runtime executes the engine; it does not re-prove what the engine produced.** Authorization, scope, base and closure stay; the replay-proof machinery does not.
4. **A commit is `{base, intent, key}`.** It carries **addresses, not old values**, and the reply is a **compact receipt**, not the document.
5. **Anything addable is movable, deletable and undoable.** No class of content may be add-only.

## R20 open question for the owner

Whether **old history may be verified by a digest chain instead of re-execution** — accepting a stored revision whose digests link correctly, and **failing closed** on any mismatch. This is the one item this investigation leaves to the owner; it changes what `TE-6d`'s deletion is allowed to remove and is recorded in [Plan 102](../../../plans/102-one-timeline-engine/tasks.md). The immediate incident fix does not wait on it.

## Limits

This is one project, one timeline and eight clips on a development stack. It establishes the **mechanism** (a body over the ceiling, a proxy that turns the refusal into an unknown, a store whose writes are proportional to the document, and an unbounded diagnostic) and the **numbers on this copy**. It is not a qualification run, and it claims no fix: each fix is a row in the plans linked above, each with its own proof.
