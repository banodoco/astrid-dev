# Use media in place

**Project:** Use media in place

**Goal:** A creator or agent uses a file or a whole folder from anywhere on the computer by naming or pasting its path, with no upload and, on a Mac with the footage on Astrid's disk, no second copy.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 7 to 9 engineering days, on top of Plan 79's LM-1 to LM-3. The desktop shell's dropped-path handoff and Linux cloning are deferred and not estimated. True links are not part of this plan.

**Waiting on:** [Plan 79](../79-local-media-any-size/plan.md) LM-1 (with its Agent pin), LM-2 and LM-3 landing for the Agent and Runtime tasks, and LM-4, LM-8a and LM-8b for the App task; the owner's decisions D8 (the 5 GiB limit) and D9 (the Runtime pin), in [inputs.md](inputs.md#owner-decisions); then a manager.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [F-003 — Creative execution isn't yet dependable end to end](../../vision/gaps/F-003-creative-execution.md) (primary): a creator's footage is usable from where it already lives. [F-002 — User control and recovery aren't fully proven](../../vision/gaps/F-002-safe-user-control.md) (supporting): Astrid reads only what the creator names or drops.

## Outcome and scope

Today about six routes carry media to the Runtime's store, and they disagree. `astrid media import` streams any size, but its result cannot be placed on a timeline; adding by path to a timeline is capped at 64 MiB and read whole into memory; a folder import collides on files with the same name in different subfolders and stops at the first failure; the editor cannot take a folder at all; every file is copied, even where the file system could clone it for free. The inventory is in [research/upload-paths.md](research/upload-paths.md).

**Included:**

- **One placeable media import.** `astrid media import` of a file the Runtime can decode goes through the Runtime's validated `media-imports` route, like the editor and the SDK, and returns ids the timeline can place directly. Importing the same file again gives the same clip, not a second one. Other files are imported as today and say they are not placeable. Trim, crop, mask and generation keep their own import unchanged.
- **Folders.** Importing a folder walks it, keys each file by its path inside the folder, skips hidden and non-media files with a reason, keeps going after a failure, and returns one result per file.
- **Clone first.** When the Agent and the Runtime are on the same machine, `media import` and timeline add first ask the Runtime to clone the named file into its store. On macOS (APFS), with the file on the store's volume, this is instant and uses no extra disk. The Runtime only clones, from a descriptor it has checked; it never copies a creator's file itself. Anywhere a clone is not possible (another volume, Linux, Windows, a privacy refusal, a changed file), the Agent streams the file, as Plan 79 does. The result says which happened.
- **A path pasted into chat.** The chat agent imports a file or folder whose path is in the creator's own message, and places what it imported.
- **Folder drops in the editor.** A folder dropped onto the chat composer becomes one gallery generation per media file, attached to the message; a folder dropped onto the timeline places its media files as a drop of those files does today. A browser never learns a dropped file's path, so this stays an upload until the desktop shell exists (D5).

**Deferred:** in-place drops from the editor, once [Plan 101](../101-native-astrid-application/plan.md)'s desktop shell can pass a dropped file's path to the clone route; Linux cloning on Btrfs and reflink XFS, which a cloud worker cannot prove. Neither is estimated here.

**Not included, deliberately:** true links that read the file where it is on every later use. Making them safe is 20 to 30 days of store, commit and backup work ([inputs.md](inputs.md#planning-evidence)), and the owner's D7 is not taken. Also not included: a file browser served by the Runtime (D5), the Runtime copying or walking a creator's folders itself, cloning in detached authoring apply, files above the Runtime's limit (D8), Windows ReFS cloning, and network drives and cloud placeholder files beyond a clear refusal and the streaming fallback.

**Astrid never writes to, moves or deletes a source file.**

## Existing work and decision

The Runtime already validates, stores and catalogs media on one route, removes abandoned staging files at start, and has a macOS clone helper (`runtime_protocol/fsclone.py`), used today only by workspace adoption. Plan 79 makes the Agent stream on that route and places a stored object by its catalog entry. This plan reuses all of it: one new Runtime route that clones and then hands the snapshot to the existing `import_media` pipeline unchanged, and Agent and App changes that send media imports the same way. No timeline, selection or commit contract changes.

The first version of this plan proposed a clone phase and then true links with a new linked-media contract. Eight code inventories and two independent critiques, on 29 November 2026, found that a Runtime that copies files itself saves little over the Agent streaming them, that the clone is the only real saving, and that true links are much larger than drafted. The owner chose this smaller design the same day. Sources, options, critiques and the owner's words are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

1. **Plan 79's LM-1, LM-2 and LM-3** land first: the streaming fallback, the streamed client and catalog placement.
2. **IP-1** (one placeable media import and folders, Agent) and **IP-2** (the clone route, Runtime) in parallel. Before RS1, IP-2's real clone test runs once on a Mac.
3. **RS1,** a review stop on the clone route's security boundary.
4. **IP-3** (the Agent clones first) after RS1, IP-1 and the D9 pin. **IP-5** (the chat agent's instructions) after IP-1. **IP-4** (folder drops in the editor) whenever Plan 79's App tasks have landed.
5. **IP-6, the live proof,** on a Mac and on Linux, then **R**.

**Constraints:** the clone's live proof needs a Mac with Astrid's store and the footage on one APFS volume; the cloud worker proves the route with the clone mocked. Plan 63's import outcomes and replay, Plan 75's commit timing and Plan 77's parked-drop retry must not change.

**Unresolved:** D8 before IP-2, and D9 before IP-3. Recording this plan authorizes no implementation. Task details are in [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** the Runtime's `media-imports` route and `import_media` pipeline, its staging area and start-up sweep, its clone helper, and Plan 79's streamed media import and catalog placement, at the commits recorded in [inputs.md](inputs.md#source-identities) at run start.

**Produces:**

- A Runtime route, `POST /v1/projects/{project}/media-imports/clones`, that imports media by cloning a named local file after checking the identity the caller observed, with typed refusals (`clone-unsupported`, `source-unreadable`, `source-changed`, `too-large`) that leave nothing behind. It is recorded in the Runtime's `contract/openapi/workspace-v1.yaml` and its generated clients, and the browser door does not forward it. Plan 101's shell can call it for a dropped path.
- `astrid media import` returning a placeable result (`object_id`, `digest`, `filename`, `generation_id`, `variant_id`, and `cloned` or `streamed`), one result per file for a folder, and a `variant:<id>` handle the timeline accepts.

**Compatibility:** older Agents keep working, since the existing routes are unchanged. A single file's `media import` result keeps its fields and gains the new ones; a folder's result changes to one entry per file, with its path. A clone is a snapshot: later edits to the original do not reach Astrid's copy.

## Completion

- **Clone:** on a Mac with the footage on the store's volume, a multi-gigabyte file is imported from the CLI in seconds, the store's allocated space grows by far less than the file's size, the result says `cloned`, and the clip is placed, saved, reopened and played.
- **Fallback:** on Linux ext4, and on a Mac across volumes, the same command succeeds by streaming and says `streamed`.
- **Same file twice:** importing the same file again returns the same clip, and it places without an ambiguity refusal.
- **Folder:** a folder with two files of the same name in different subfolders, a hidden file and a text file imports both media files, reports the skipped ones, and both place.
- **Chat:** a folder path pasted into the creator's chat message is imported and its clips placed.
- **Editor:** a folder dropped onto the chat composer becomes one gallery generation per media file, attached to the message; a folder dropped onto the timeline places its media files.
- **Boundary and negative cases:** the hosted page cannot reach the clone route through the door; a file that differs from the identity the Agent sent, or that is swapped after the Runtime opened it, is refused and nothing is imported; a symlink, a directory or a device named as the file is refused.
- **Untouched original:** after each case the source file's bytes, path and modified time are unchanged.

**Limits of the proof:** macOS for the clone and Linux for the fallback; Windows, network drives and cloud placeholder files are not proven. Landing in the release and publishing remain the owner's.
