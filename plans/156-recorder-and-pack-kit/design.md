# Design — Recorder, and a simple way to make packs with their own data

[Plan](plan.md) · [Inputs](inputs.md) · [Tasks](tasks.md)

Source references are to the Release 19 checkouts of astrid-app, astrid-agent and astrid-runtime inspected on 30 December 2026. Re-check them when a task starts.

## 1. What blocks an outside author today

A probe built a small `field_notes` pack on an isolated copy with its own Runtime.

| Tried | Result |
| --- | --- |
| Declare a data format and validate the pack | Works |
| Create, list and edit data through the CLI, including two conflicting edits | Works; the losing edit is refused and kept |
| Generate the bundled catalog for a pack inside the source | Works; the panel was not seen rendering |
| Start from `packs new --role ui` | **Blocked.** The generated panel is a dummy function and the builder refuses it (agent `astrid/core/pack/cli_basic.py:326-327`) |
| Install a pack with a panel from outside the source | **Blocked.** `packs add` needs a build toolchain file that a source install does not have (`cli_manage.py:233-251`) |
| Load that pack once built | **Blocked** (source reading). Installed extensions must declare a publisher and license (app `src/sdk/manifest.ts:825-841`); the build does not say so |
| Save an agent's edit through MCP | **Blocked.** Check-in looks for a sidecar file left in another temporary folder |
| Save malformed data | Accepted silently |
| Style an installed panel | Tailwind classes are not generated and the loader does not load a stylesheet (source reading) |

The production allowlist covers only panels bundled with the App. Installed packs use the inventory route, with consent, integrity and compatibility checks.

## 2. The pack kit

### What an author does

1. **Declare** each data format in `pack.yaml` under `documents`, with one JSON Schema and a format version. Its kind is `<pack_id>.<format>`.
2. **Keep storage in one small module** inside the pack.
3. **Give every item in a list a fixed `id`,** and keep its order explicit.
4. **Refer to things** with `{kind, id}`: media, a clip, a shot or another record. Never a path or a copy.
5. **Write a short guide** so the agent knows the formats and commands.

### What Astrid supplies

- **Checked writes for agents.** `astrid documents update <id> --project P --expected-version N --file body.json`, on the CLI and MCP. The agent sends the whole document with the version it read. `create` and `update` find the declaring pack, check its schema and name the wrong field. A stale write is refused and the draft kept. Kinds that no pack declares behave as they do now.
- **A schema check for panels.** One pure validator from the host, using the same schema file and a documented subset of JSON Schema. An unsupported schema is refused, never skipped. Panels keep using `ctx.creative.documents`.
- **One starter.** `packs new --role ui` generates a working notes pack: a panel that lists and ticks items, one manifest with publisher and license, the storage module, inline styles using Astrid's colour variables, and the guide.
- **A supported source-install build.** The trusted launcher prepares the toolchain file from its own verified Node, esbuild and the running App's shared modules. It never falls back to whatever is on the PATH or in the pack. The checks for released installs do not change. One launch mode is supported first.
- **Matching checks.** `packs validate` and `packs add` apply the same installed-panel rules, without running pack code.
- **One worked example** in the existing pack guides: create, show, update, conflict, install, edit and reinstall. Statements that contradict it are corrected.
- **Clean separation.** The bundled catalog lists only packs in the source, so an installed pack cannot leak into it.

Limits the guide states: data belongs to one project; keep a document under 256 KiB and a format to hundreds of documents; refresh on open, on focus and before saving; there is no history. The raw document routes stay generic, so this catches mistakes, not misuse.

### How it lines up with Plan 57

| Now | Plan 57 direction |
| --- | --- |
| Full declared kind, `<pack_id>.<format>` | Named in `import_documents`, owned by one namespace |
| Document id and version | Kept on the imported parent row |
| Fixed child ids and explicit order | Child keys within their parent, with order stored |
| Typed references | Checked references to core, or foreign keys inside the pack; a missing target stays reportable |
| Whole-document writes with an expected version | Row operations and atomic batches; a different command format |
| One storage module in the pack | Its inside is replaced, and agent commands change after the move |
| Declared schema and a populated example | The author writes tables, constraints and an import, and proves ids and references survive |
| No live feed or undo | Plan 57 adds change cursors, not old versions or creative undo |

**When Plan 57 is worth it:** a pack measurably needs to search or count across many records, save several records together, subscribe to changes, or migrate its structure across real projects. The Recorder has a handful of scripts and tens of takes, so it does not need this yet.

## 3. Pack data and the timeline

A pack uses only what it needs. These are patterns, not a declaration or a required ladder.

- **None.** Records only.
- **Reference.** A record names a shot, clip or media item.
- **Shown.** Markers derived for display, never saved into the timeline.
- **Edit.** One explicit action through the editor's own command.

**Records own meaning, media owns bytes, the timeline owns placement.** Nothing is saved twice.

## 4. Recorder data

`recorder.script`, one per script:

```json
{
  "schema": "recorder.script/v1",
  "subject": {"kind": "project", "id": "project-1"},
  "title": "Studio tour",
  "cards": [{
    "id": "c4", "label": "4", "title": "The lighting desk",
    "lines": [{"id": "l4", "label": "4a", "text": "This is where every scene starts."},
              {"id": "l5", "label": "4b", "text": "One slider changes the whole room."}],
    "points": [{"id": "p1", "text": "One slider changes the room.", "emphasis": "One slider"}],
    "direction": "Pause after the second line.", "target_seconds": 8,
    "visual": {"note": "Close view of the desk",
               "media": {"kind": "media", "id": "sha256:<digest>"}, "from": 12.4, "to": 15.0}
  }],
  "pickups": [{
    "id": "pickup-1", "line_id": "l5", "title": "Slower read",
    "text_override": null, "points": null, "direction": null,
    "target_seconds": 4, "status": "open"
  }],
  "archived_at": null
}
```

`recorder.take`, one per take added to Astrid:

```json
{
  "schema": "recorder.take/v1",
  "subject": {"kind": "record", "id": "document:script-1"},
  "script_version": 7,
  "recorded_at": "2026-12-30T12:00:00Z",
  "capture": "camera",
  "completion": "complete",
  "media": {"kind": "media", "id": "sha256:<digest>"},
  "generation": {"kind": "generation", "id": "generation-1", "variant": "variant-1"},
  "duration_seconds": 4.2,
  "prompts": [{"id": "prompt-1", "card_id": "c4", "pickup_id": "pickup-1",
               "lines": [{"id": "l5", "label": "4b", "text": "One slider changes the whole room."}],
               "points": []}],
  "marks": [{"id": "m1", "prompt_id": "prompt-1", "start": 0, "end": 4.2}],
  "archived_at": null
}
```

- **Two kinds,** so saving a take cannot clash with an edit to the script.
- **Pickups** are `open`, `recorded` or `dismissed`, set by the creator or the agent and reversible. Recording an attempt never closes one.
- **A take keeps the exact words shown.** The script is saved and frozen before capture starts, so later edits cannot change what a take says was read.
- **Marks are seconds in the take's own media, per card visit.** The recorder knows when a card was shown, not when a line was spoken.
- **Conflicts.** Reapply a change only when the items it touches have not changed. Overlapping, moved or deleted items are shown for a decision.
- **Visuals** are a note, or a note plus a fixed range of one video. The card shows a stored or seeked still, plays muted on request while rehearsing, and stops before capture. If there is no still, the note shows.

Settings such as the chosen mic are per person. Takes in progress, and takes not yet added, live in a durable browser store scoped to the verified person, workspace and project.

## 5. Recording safely

- **One main recording per take:** camera video with sound, or a voice-only WAV. Camera takes request 256 kbps audio. The browser may not honour it, so record what it reports and compare it with a WAV of the same speech from the same mic. If the loss is meaningful, camera takes keep a WAV too.
- **The capture engine sits outside the view, inside the editor session.** Hiding the panel or going full screen does not stop it. Stop is always reachable, or the panel cannot be hidden while recording.
- **Switching project or timeline is blocked** while recording or saving. A forced close stops the camera and keeps the partial take locally. It never uploads.
- **Data is written to disk as it arrives,** with checkpoints. Low space, a lost device or an error stops once, keeps what was written and labels it partial.
- **One capture at a time,** and one recovery per take, across tabs.
- **Length is measured** from the recording, and the file repaired where supported. Without that, Astrid gives an imported browser recording five seconds or refuses it. If repair fails, the original can still be downloaded.
- **Add to Astrid** records its request and ids first, imports, creates the take, reads it back, then clears the local copy. Retrying reuses the same ids. Today the App makes a new import id on every call (`src/integrations/runtime/dataProvider.ts:1419`), so a retry after a crash would add the video twice.

## 6. From take to timeline

The media digest links a take, any transcript of it and the clips made from it.

| Step | Who | What happens |
| --- | --- | --- |
| Add to Astrid | Creator | The video enters the gallery and one take is saved |
| Add to timeline | Creator | The whole take is placed at the playhead in one undoable step |
| Split by card | Agent | One clip per mark, using source in and out points |
| Swap in a pickup | Agent | A proposal with exact source and destination ranges, approved before one guarded commit |

- Clips are made once and then belong to the timeline. Later script edits do not move them. Each keeps a small `app.recorder` reference to its take, and to its mark where there is one.
- **Add to timeline needs a small host change.** The editor's verified placement path is tied to file uploads today. Extract it, resolve the saved media against the current project, carry the reference, and use a free compatible track or make one in the same undo step. Refuse stale media or the wrong project. Do not extend `TimelinePatch`, which Plan 18 retires.
- **A pickup swap is a suggestion, not a certain match.** A pickup covers one line and marks cover a card, so the range comes from a transcript. Only one exact match of the words, inside the right card visit, counts. When unclear, nothing changes. Reuse an existing transcript; ask before making one, because it uses a GPU.
