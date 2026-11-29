# Use media in place

**Project:** Use media in place

**Goal:** A creator or agent uses a file or a whole folder from anywhere on the computer by naming or pasting its path, with no upload and, where the file system allows, no second copy on disk.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 7 to 10 engineering days, on top of Plan 79's LM-1 to LM-3. The desktop shell's dropped-path handoff is deferred and not estimated. True links are not part of this plan.

**Waiting on:** [Plan 79](../79-local-media-any-size/plan.md) LM-1 (with its Agent pin), LM-2 and LM-3 landing for the Agent and Runtime tasks, and LM-4, LM-8a and LM-8b for the App task; the owner's decisions D8 (the 5 GiB limit) and D9 (the Runtime pin), in [inputs.md](inputs.md#owner-decisions); then a manager.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-003 — Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary): a creator's footage is usable from where it already lives. [F-002 — User control and recovery aren't fully proven](../../vision/gaps/F-002-safe-user-control.md) (supporting): Astrid reads only what the creator names or drops.

## Outcome and scope

Today Astrid has about six routes by which media reaches the Runtime's store, and they disagree. `astrid media import` streams any size but cannot be placed on a timeline; adding by path to a timeline is capped at 64 MiB and read whole into memory; a folder import collides on files with the same name in different subfolders and stops at the first failure; the editor cannot take a folder at all. Every file is copied, even where the file system could clone it for free. The full inventory is in [research/upload-paths.md](research/upload-paths.md).

**Included:**

- **One media import.** `astrid media import` of an image, video or audio file goes through the Runtime's validated `media-imports` route, like the editor and the SDK, and returns ids the timeline can place directly. The Runtime records width, height and duration from its own probe when the caller does not declare them, so one file gets the same catalog metadata whichever way it arrives.
- **Folders.** Importing a folder walks it, keys each file by its path inside the folder, skips hidden and non-media files with a report, keeps going after a failure, and returns one result per file.
- **Clone first.** When the Agent and the Runtime are on the same machine, the Agent first asks the Runtime to clone the named file into its store: on APFS (macOS) and on Btrfs or reflink-enabled XFS (Linux), this is instant and uses no extra disk. The Runtime only clones; it never copies a user's file itself. Anywhere a clone is not possible (another volume, ext4, NTFS, a privacy refusal, a mismatch), the Agent streams the file as Plan 79 does. The result says which happened.
- **A path pasted into chat.** The chat agent imports a file or folder whose path the creator pastes into their own message, and can place what it imported.
- **Folder drops in the editor.** A folder dropped onto the chat composer or the timeline is walked and uploaded file by file through Plan 79's shared import. A browser never learns a dropped file's path, so this stays an upload until the desktop shell exists (D5).
- **Stale uploads are cleaned.** Staging files left by a crash are removed when the Runtime starts.

**Deferred:** in-place drops from the editor, once [Plan 101](../101-native-astrid-application/plan.md)'s desktop shell can pass a dropped file's path to the clone route. Not estimated here.

**Not included, deliberately:** true links that read the file where it is on every later use. Making them safe is 20 to 30 days of store, commit and backup work (see [inputs.md](inputs.md#planning-evidence)), and the owner's D7 is not taken. Also not included: a file browser served by the Runtime (D5), the Runtime copying or walking a user's folders itself, files above the Runtime's limit (D8), network-drive and cloud-placeholder behaviour beyond a clear refusal and the streaming fallback, and Windows ReFS cloning.

**Astrid never writes to, moves or deletes a source file.**

## Existing work and decision

The Runtime already validates, stores and catalogs media on one route, and already has a clone helper for macOS (`runtime_protocol/fsclone.py`), used today only by workspace adoption. Plan 79 makes the Agent stream on that route. This plan reuses both: one new Runtime route that clones and then hands the snapshot to the existing `import_media` pipeline unchanged, plus Agent and App changes that send every media import the same way. No timeline, selection or commit contract changes.

The first version of this plan proposed a clone phase and then true links with a new linked-media contract. An independent critique and four code inventories, on 29 November 2026, found that a Runtime that copies files itself saves little over the Agent streaming them, that the clone is the only real saving, and that true links are much larger than drafted. The owner chose this smaller design the same day. Sources, the options compared, the critique and the owner's words are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

1. **Plan 79's LM-1, LM-2 and LM-3** land first. They are the streaming fallback and the catalog placement this plan builds on.
2. **In parallel, once they have landed:** IP-1 (one media import and folders, Agent), IP-2 (probed metadata, Runtime), IP-3 (Linux and Windows clone support), IP-7 (stale staging).
3. **IP-4, the clone route** (Runtime), after IP-2 and IP-3, then **RS1**, a review stop on the route's security boundary.
4. **IP-5** (the Agent uses the clone route) after RS1 and the D9 pin; **IP-6** (folder drops in the editor) whenever Plan 79's App tasks have landed.
5. **IP-8, the live proof,** then **R**.

**Constraints:** the clone path needs a Mac with Astrid's store and the footage on one APFS volume for its live proof; Linux cloning is proved on a Btrfs or XFS volume if one is available, and otherwise stays a limit of the proof. Plan 63's import outcomes and replay, Plan 75's commit timing and Plan 77's parked-drop retry must not change.

**Unresolved:** D8 and D9, before IP-4 and IP-5 start. Recording this plan authorizes no implementation. Task details are in [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** the Runtime's `media-imports` route and `import_media` pipeline, its clone helper and staging area, and Plan 79's streamed media import and catalog placement, at the commits recorded in [inputs.md](inputs.md#source-identities) at run start.

**Produces:**

- A Runtime route that imports media by cloning a named local file, refused by the browser door, with typed refusals (`clone-unsupported`, `source-unreadable`, `source-changed`, `too-large`), recorded in the Runtime's `contract/openapi/workspace-v1.yaml` and its generated clients. Plan 101's shell can call it for a dropped path.
- `astrid media import` returning a placeable handle (generation and variant ids) and a per-file result for folders, with `cloned` or `streamed` on each.
- A media-import catalog entry whose width, height and duration come from the Runtime's probe when not declared.

**Compatibility:** older Agents keep working, since the existing routes are unchanged. `astrid media import`'s output gains fields; a script that read only the old fields still works. A clone is a snapshot: later edits to the original do not reach Astrid's copy.

## Completion

- **Clone:** on a Mac with the footage on the store's volume, a multi-gigabyte file is imported from the CLI in seconds, the store's allocated space grows by far less than the file's size, the result says `cloned`, and the clip is placed, saved, reopened and played.
- **Fallback:** on a volume that cannot clone, and across volumes, the same command succeeds by streaming and says `streamed`.
- **Folder:** a folder with two files of the same name in different subfolders, a hidden file and a text file imports both media files, reports the skipped ones, and both can be placed.
- **Chat:** a folder path pasted into the chat is imported and its clips placed.
- **Editor:** a folder dropped onto the chat composer becomes one gallery generation per media file, attached to the message.
- **Boundary and negative cases:** the hosted page cannot reach the clone route through the door; a path whose file differs from the identity the Agent sent is refused and nothing is imported; a symlink, a directory or a device named as the file is refused.
- **Untouched original:** after each case the source file's bytes, path and modified time are unchanged.

**Limits of the proof:** macOS for the clone and Linux for the fallback; Linux cloning only if a Btrfs or XFS volume is available; Windows, network drives and cloud-placeholder files are not proven. Landing in the release and publishing remain the owner's.
