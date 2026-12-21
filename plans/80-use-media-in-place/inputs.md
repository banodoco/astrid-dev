# Inputs — Use media in place

> **Release 17 scope locked:** Owner decisions below supersede conflicting historical proposals and task cards.

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — deliver reliable checked imports first, retaining the clone as a second phase cut first if time runs short (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Challenge:** Reviewed — [scope review](./evidence/2026-12-02-scope-review.md).

Historical observations and estimates below are superseded where they differ from the Release 17 scope review.

**Historical scope decision:** Accepted — replaced on 29 November 2026. The plan was first accepted, phase 1 only, on 21 November 2026 in the [Release 15 Lead session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG) (`session_011EzfW1gtAhRQwk8pgJMzhG`), on the owner's request "another plan for just like being able to use any [media] on the machine without importing it". On 29 November 2026, in the [planning session](https://claude.ai/code/session_011EzfVzvcsuZSvGY3eFsC92) (`session_011EzfVzvcsuZSvGY3eFsC92`), the owner asked "how do we basically make it so that we can use media from anywhere on the machine", decided D3 and D5, asked whether the options were overcomplicated and for the minimal version, and had the design critiqued. Given the critique's design (one media import for every caller, folders, a clone-only Runtime route with the Agent streaming otherwise, no Runtime copying, no links) the owner replied: "could you find the follow-up plan we have and replace it with this, please?" That is the scope in [plan.md](plan.md). The earlier phases 2 (true links) and 3 (editor) are withdrawn from this plan.

**Prior art:** Read on 29 November 2026 at astrid-runtime [`release/16/main` `d8a400cd`](https://github.com/banodoco/astrid-runtime/tree/d8a400cd88110efd1dfc9a6fccc80cd56afff3dc), astrid-agent [`release/16/main` `d3b94f28`](https://github.com/banodoco/astrid-agent/tree/d3b94f28a0d0b2d7c8b87f17900b778e365b8dd9) and astrid-app [`release/16/main` `c8ad1d7a`](https://github.com/banodoco/astrid-app/tree/c8ad1d7af2d84d6c8b914317260f45638690fec1), by eight read-only helpers (two rounds, one area each), then three more on the written cards and the critic; the claims below that the design rests on were re-read by the planner. The per-route inventory is in [research/upload-paths.md](research/upload-paths.md).

- **There is no single upload path.** Only `media-imports` validates media (ffprobe and a one-frame decode, `runtime_protocol/service.py:_validate_media_file`) and writes the catalog rows that placement needs (`:_settle_media_import_catalog`). `astrid media import` streams to the objects route instead (`astrid/sdk/remote.py:1834`), so its handle cannot be placed unless one catalog entry happens to match (Plan 79 LM-3). Timeline add by path reads whole files under a 64 MiB cap (`astrid/sdk/authoring_media.py:27`, `astrid/sdk/timeline/media_add.py:57`).
- **Folder import has a bug.** `import_directory` keys each file by its name alone (`astrid/sdk/remote.py:1920`), so `a/clip.mov` and `b/clip.mov` collide; it stops at the first failure and imports hidden and non-media files. The editor supports no folder drop (only `dataTransfer.files`).
- **Duplicate imports make placement ambiguous.** A new key for the same bytes creates another generation and variant (`service.py:6053-6056`), and a digest handle then needs "one exact catalog variant" (`media_add.py:80-82`). So imports must return their own ids.
- **Metadata is declared by the client.** Width, height and duration come from request headers (`server.py:1225-1227`); the Agent's own probe (`authoring_media.py:108-138`) supplies them, and the Runtime's probe reads them and discards them (`service.py:6136-6170`).
- **`import_file` has other callers.** Trim, crop and mask (`astrid/core/media_trim.py:166`, `media_crop.py:514`, `media_mask.py:238`) and generation (`astrid/sdk/generation.py:138`) read its `object_id`; `media-imports` refuses types with no local decoder, such as HEIC or SVG (`service.py:6149`). So the media import is a new function beside it.
- **No handle names a variant.** Placement takes a selection mapping, a registry key or a digest handle (`media_add.py:46-85`, `astrid/sdk/media_handles.py:10-16`), and `import_file`'s default key is random (`remote.py:1846`), so a second import of the same file makes a second catalog entry.
- **Abandoned staging is already swept** at Runtime start (`service.py:763-774`); a clone staged as `<uuid4 hex>.upload` in `staging/uploads` is covered.
- **The clone helper is macOS only** and used only by workspace adoption (`runtime_protocol/fsclone.py:16-40`; `astrid_runtime/workspace_adopt.py:25`). It calls `ctypes.CDLL(None)` (`fsclone.py:18`), which is not available on Windows, and it checks the source by name and then clones by name (`fsclone.py:24-31`), which leaves a window for a swap. Staging is on the store's volume (`store.py:1096`), so a clone into staging publishes by the existing hard link (`cas.py:168`).
- **The CLI and the browser door hold the same product scopes** (`server.py:869-875`, `door.py:56-57`). A "local-only scope" cannot tell them apart; the door's route allowlist (`door.py:215-228`) can, because it forwards only listed routes.
- **No upload path takes a file path today,** and the timeline contract refuses path and locator fields (`store.py:2656-2668`; `timeline_commit_store.py:1887-1897`). This plan keeps that: a path is used once, at import.
- **In-place media was retired before** (`external_local`): a saved path gave Astrid standing authority to read the user's folders. The removing commit is not in the visible history (it starts at a squashed import); the reason is stated in astrid-agent `docs/contracts/media-runtime-cutover.md` and `docs/contracts/cli-contract.md:104-108`.
- **Elsewhere:** VibeComfy refers to inputs by filename in ComfyUI's input folder, so it is unaffected. Pinokio runs the Runtime as the same user on the same machine, with no sandbox. Generation inputs never come from user paths (astrid-agent `astrid/core/execution/managed_inputs.py:9-29`).

**Approach:** Compared on 29 November 2026.

| Option | What the creator gets | Days | Verdict |
| --- | --- | --- | --- |
| Plan 79 only | Any size up to the limit, streamed and copied; `media import` still not placeable; folders broken | — | Needed anyway as the fallback |
| **One import, folders, clone-only route** | One placeable import; folders, also dropped in the editor; no second copy on a Mac with the footage on the store's volume; streamed elsewhere; pasted paths in chat | 7–9 on top of Plan 79 | **Chosen** |
| The Runtime reads and copies the file itself | As above, plus about 20–40% less time than streaming over loopback | about 3 more | Rejected: the small saving carries most of the new risk (long reads of foreign files, privacy prompts, cancellation) |
| A source-path header on `media-imports` | As the chosen option | similar | Rejected: its safety would rest on a header allowlist, on a route the door forwards |
| The earlier phase 2: true links with a new contract | The file is read where it is on every use | more than 22 | Withdrawn |
| Links as a storage detail (digest kept, location stored) | As true links, without a selection-contract change | 20–30 | Rejected for now: the store's verify-once trust (`cas.py:200-220`) rests on files only the Runtime writes; an overwrite during a ranged read would serve wrong bytes under an immutable cache header (`door.py:83`); about 89 store call sites, commit closure, backup and restore would change |
| The Runtime derives width, height and duration from its probe | One metadata source for every caller | about ½ | Rejected: every caller in this plan already probes and declares; Plan 101's shell can declare too |
| Linux cloning (`FICLONE`) now | No second copy on Btrfs and reflink XFS | about ½ | Deferred: a cloud worker can only mock it, and no completion case needs it |
| A file browser served by the Runtime | Pick any file in the editor without upload | — | Declined by the owner (D5) |

**Earlier critiques:** Reviewed — two independent critiques in the [planning session](https://claude.ai/code/session_011EzfVzvcsuZSvGY3eFsC92) on 29 November 2026, each by a fresh high-judgment subagent with no stake in the draft, read-only, checking claims against the code: the first of the proposed design, the second of the written plan and tasks. The first critique's findings and what the planner did:

- **Accepted — the Runtime copying files saves little;** clone only, and let the Agent stream otherwise. IP-2 has no copy fallback.
- **Accepted — a local-only scope does not work;** keep the route off the door's allowlist, and test that. IP-2.
- **Accepted — send the file's identity.** In a container, WSL or remote development the same path can name a different file; the Agent sends `dev`, `ino`, `size` and `mtime_ns` and the Runtime refuses a mismatch. It also binds the request to the file the creator named. IP-2, IP-3.
- **Accepted — macOS privacy (TCC) is the main practical risk.** The Runtime, started by Pinokio, may be refused reading Desktop, Documents, Downloads, iCloud or external volumes; that refusal is typed and the Agent streams. IP-2, IP-3.
- **Accepted — make `media import` use `media-imports` and fix folders** (IP-1). **Later rejected — derive metadata in the Runtime:** see the second critique.
- **Accepted — clone details:** a clone inherits mode and flags (normalised in IP-2); it bypasses `stage`, so it needs its own size check (IP-2); it is a snapshot, so no before-and-after check is needed, and a clone of a half-written file is caught only by the decode check; make Windows safe (IP-2). Its claim that no sweeper exists for crashed uploads was wrong: one does (`service.py:763-774`).
- **Accepted — links as a storage detail are not small** (above); not in this plan.
- **Left to the owner — the 5 GiB ceiling** (D8). Ordinary camera files exceed it.
- **Noted — idempotency without a digest:** a replay of a clone import re-hashes the clone before it is recognised. Acceptable, since a clone costs no disk.
- **Noted — prompt injection in chat** could ask the agent to import private media, which the hosted page could then read. IP-5's instructions import only a path in the creator's own message; the decode check limits imports to real media.

The written plan and tasks were then critiqued on 29 November 2026 by a second fresh high-judgment critic, read-only, briefed to build as little as possible and to check the cards against the code, alongside three read-only helpers resolving each task group's ambiguities from the code. What the planner did:

- **Accepted — the staging sweep already exists;** its task was removed, and the clone is staged where the sweep covers it.
- **Accepted — `import_file` must not change,** because trim, crop, mask and generation read its `object_id` and some types cannot be decoded; IP-1 adds `import_media_file` beside it.
- **Accepted — "the returned ids place directly" had no surface,** and re-importing made duplicates; IP-1 adds a `variant:<id>` handle, teaches `_selection` to take an import result, and derives the default key from the content.
- **Accepted — the Agent cannot skip hashing for timeline add,** whose cache and idempotency keys need the digest; IP-3 keeps it and sends it as `expected_digest`, promises no full read only for `media import`, and leaves detached apply on streaming.
- **Accepted — a swap between check and clone;** IP-2 checks and clones through one descriptor (`fclonefileat`), with a test that swaps the path after open.
- **Accepted — the contract card's "makes untrue" list,** the missing tests in the inventory (`test_streaming_media_io.py` and the client and contract tests), exact proof commands and the real App files (`useExternalDrop.ts`, `importFilesToGenerations.ts` on Plan 79's branch, `AgentChat.test.tsx`).
- **Accepted — merge the clone helper's Windows guard into the route card, defer Linux `FICLONE`,** and run the real clone once on a Mac before RS1.
- **Accepted — cut the Runtime metadata probe;** callers declare.
- **Accepted — idempotency across a fallback:** a refusal records nothing under the key, and the Agent streams only after a typed refusal; after a lost acknowledgement it reads the import's state.
- **Accepted — the chat wording is its own `T` card (IP-5),** in the skill file that actually documents `media import`; the trim and crop sentences first cited only mention it.
- **Accepted — the timeline half of folder drops is kept,** because D3 names the timeline, with a completion case; the timeline keeps its own placement path.
- **Accepted — clear extended attributes and ACLs on the clone,** and mark the live proof as owner or orchestrator hardware.
- **Estimate:** the critic put the cards as first written at 10 to 13 days and these cuts at 7 to 9; that is the plan's estimate.

**Proof and limits:** The completion cases in [plan.md](plan.md#completion). Not proven here: Windows, network drives and cloud placeholder files (iCloud, OneDrive). Linux cloning is deferred.

**Review rounds:** Agreed — `RS1` at most 1 round after the clone route and `R` at most 1 round at the end; total budget 2 rounds (owner's agreed budget, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9); Release 19 Lead directive, 20 Dec 2026). `RS1` protects the security boundary used by IP-3 and Plan 101; planning sense checks are separate.

**Run start:** Lane [generation-speed](../../releases/19/briefs/generation-speed.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); import the creator's footage in place with no unnecessary copies, clone is phase 2. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:e694e12ef43567b13cb5a6a46a87227b65bb34c622a191d9f5da0e373f908e1d
## Owner decisions

- **D1 — the release.** **Decided 21 November 2026:** in Release 15 only if Plan 79 lands with time to spare, otherwise the next release. Superseded: Release 17 includes this plan under D10.
- **D2 — the default when adding a file by path.** **Decided 29 November 2026: clone when possible, stream otherwise, automatically,** as part of the design the owner accepted ("replace it with this").
- **D3 — what Astrid may read.** **Decided 29 November 2026: what the creator drops or names.** A file or a whole folder dropped into the chat or onto the timeline is used; a path the creator's own CLI, agent or chat message names is used. The owner, in the planning session: "if someone like drops a folder in or drops a file in, for example, like into the chat or into the timeline, they should just read that generally, and they should be also be able to probably, like, you know, drop in a whole folder at a time." Under the accepted design, "read" means read once at import, with no upload, into Astrid's own clone or copy; no path is kept.
- **D4 — a linked file that changed.** Withdrawn: links are not in this plan.
- **D5 — the editor.** **Decided 29 November 2026: not a Runtime-served file browser.** The owner, on that option: "no, probably not". A browser never learns a dropped file's path, so in-place drops from the editor wait for the desktop shell of [Plan 101](../101-native-astrid-application/plan.md); until then a browser drop, a folder included, is uploaded (IP-4).
- **D6 — the clone first.** The clone is this plan's only no-copy path; D10 places it after the must work and cuts it first if time runs short.
- **D7 — bring back a saved path's authority.** Not taken. This plan keeps no path after import. A later plan for true links would need it.
- **D8 — the 5 GiB limit.** The Runtime's object limit is at most 5 GiB (`cas.py:16`), and long camera files exceed it. (a) Keep it: larger files are refused with the limit named. (b) Raise the ceiling, as a separate change with its own proof of export, recovery and rented machines. Decided 2 Dec: keep (a); Plan 79 already ships the refusal and folder import reports it per file and continues (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).
- **D9 — the Runtime pin for IP-3.** IP-3 moves the Agent's Runtime pin to the commit with IP-2. Decided 2 Dec: approved as its own commit after RS1 and after Plan 79 and Plan 38 pin alignment (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

- **D10 — phase 2.** Decided 2 Dec: keep the clone in Release 17 after must work, cut it first if time runs short. D3 and D5 are unchanged (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

## Source identities

Record exact source identities at run start. Plan 79’s code gates have landed; see the [scope review](evidence/2026-12-02-scope-review.md) for observed commits. Cut `release/17/plan-80` branches under the lane’s release rules, use an R16 base containing Agent `ee2d63f6` (#720, including #718), and record the Runtime pin before and after phase 2.

## References

- [Plan 79](../79-local-media-any-size/plan.md): the streaming fallback and catalog placement.
- [Plan 101](../101-native-astrid-application/inputs.md#owner-decisions): the desktop shell that will pass dropped paths to IP-2's route.
- [research/upload-paths.md](research/upload-paths.md): every route by which media reaches the Runtime, on 29 November 2026.
- [#1235](https://github.com/banodoco/astrid-dev/issues/1235), [#1237](https://github.com/banodoco/astrid-dev/issues/1237), [#1222](https://github.com/banodoco/astrid-dev/issues/1222).
- Clone support: [Apple `clonefile`](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/man/man2/clonefile.2), [Linux `FICLONE`](https://man7.org/linux/man-pages/man2/FICLONE.2const.html), [Python `fcntl`](https://docs.python.org/3/library/fcntl.html).

## Release 17 issue evidence

- [#1412](https://github.com/banodoco/astrid-dev/issues/1412): IP-1's media probe covers imported video missing resolution, including oversize and failed probes left after the bounded probe fix (owner, 2 Dec 2026).
