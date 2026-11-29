# Inputs — Use media in place

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — replaced on 29 November 2026. The plan was first accepted, phase 1 only, on 21 November 2026 in the [Release 15 Lead session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG) (`session_011EzfW1gtAhRQwk8pgJMzhG`), on the owner's request "another plan for just like being able to use any [media] on the machine without importing it". On 29 November 2026, in the [planning session](https://claude.ai/code/session_011EzfVzvcsuZSvGY3eFsC92) (`session_011EzfVzvcsuZSvGY3eFsC92`), the owner asked "how do we basically make it so that we can use media from anywhere on the machine", decided D3 and D5, asked whether the options were overcomplicated and for the minimal version, and had the design critiqued. Given the critique's design (one media import for every caller, folders, a clone-only Runtime route with the Agent streaming otherwise, no Runtime copying, no links) the owner replied: "could you find the follow-up plan we have and replace it with this, please?" That is the scope in [plan.md](plan.md). The earlier phases 2 (true links) and 3 (editor) are withdrawn from this plan.

**Prior art:** Read on 29 November 2026 at astrid-runtime [`release/16/main` `d8a400cd`](https://github.com/banodoco/astrid-runtime/tree/d8a400cd88110efd1dfc9a6fccc80cd56afff3dc), astrid-agent [`release/16/main` `d3b94f28`](https://github.com/banodoco/astrid-agent/tree/d3b94f28a0d0b2d7c8b87f17900b778e365b8dd9) and astrid-app [`release/16/main` `c8ad1d7a`](https://github.com/banodoco/astrid-app/tree/c8ad1d7af2d84d6c8b914317260f45638690fec1), by eight read-only helpers (two rounds, one area each) and the critic; the claims below that the design rests on were re-read by the planner. The per-route inventory is in [research/upload-paths.md](research/upload-paths.md).

- **There is no single upload path.** Only `media-imports` validates media (ffprobe and a one-frame decode, `runtime_protocol/service.py:_validate_media_file`) and writes the catalog rows that placement needs (`:_settle_media_import_catalog`). `astrid media import` streams to the objects route instead (`astrid/sdk/remote.py:1834`), so its handle cannot be placed unless one catalog entry happens to match (Plan 79 LM-3). Timeline add by path reads whole files under a 64 MiB cap (`astrid/sdk/authoring_media.py:27`, `astrid/sdk/timeline/media_add.py:57`).
- **Folder import has a bug.** `import_directory` keys each file by its name alone (`astrid/sdk/remote.py:1920`), so `a/clip.mov` and `b/clip.mov` collide; it stops at the first failure and imports hidden and non-media files. The editor supports no folder drop (only `dataTransfer.files`).
- **Duplicate imports make placement ambiguous.** A new key for the same bytes creates another generation and variant (`service.py:6053-6056`), and a digest handle then needs "one exact catalog variant" (`media_add.py:80-82`). So imports must return their own ids.
- **Metadata is declared by the client.** Width, height and duration come from request headers (`server.py:1225-1227`); the Runtime's probe already reads them and discards them (`service.py:6136-6170`).
- **The clone helper is macOS only** and used only by workspace adoption (`runtime_protocol/fsclone.py:16-40`; `astrid_runtime/workspace_adopt.py:25`). It calls `ctypes.CDLL(None)` (`fsclone.py:18`), which is not available on Windows. Staging is on the store's volume (`store.py:1096`), so a clone into staging publishes by the existing hard link (`cas.py:168`).
- **The CLI and the browser door hold the same product scopes** (`server.py:869-875`, `door.py:56-57`). A "local-only scope" cannot tell them apart; the door's route allowlist (`door.py:215-228`) can, because it forwards only listed routes.
- **No upload path takes a file path today,** and the timeline contract refuses path and locator fields (`store.py:2656-2668`; `timeline_commit_store.py:1887-1897`). This plan keeps that: a path is used once, at import.
- **In-place media was retired before** (`external_local`): a saved path gave Astrid standing authority to read the user's folders. The removing commit is not in the visible history (it starts at a squashed import); the reason is stated in astrid-agent `docs/contracts/media-runtime-cutover.md` and `docs/contracts/cli-contract.md:104-108`.
- **Elsewhere:** VibeComfy refers to inputs by filename in ComfyUI's input folder, so it is unaffected. Pinokio runs the Runtime as the same user on the same machine, with no sandbox. Generation inputs never come from user paths (astrid-agent `astrid/core/execution/managed_inputs.py:9-29`).

**Approach:** Compared on 29 November 2026.

| Option | What the creator gets | Days | Verdict |
| --- | --- | --- | --- |
| Plan 79 only | Any size up to the limit, streamed and copied; `media import` still not placeable; folders broken | — | Needed anyway as the fallback |
| **One import, folders, clone-only route** | One behaviour everywhere; folders; no second copy on APFS and reflink Linux; streamed elsewhere; pasted paths in chat | 7–10 on top of Plan 79 | **Chosen** |
| The Runtime reads and copies the file itself | As above, plus about 20–40% less time than streaming over loopback | about 3 more | Rejected: the small saving carries most of the new risk (long reads of foreign files, privacy prompts, cancellation) |
| A source-path header on `media-imports` | As the chosen option | similar | Rejected: its safety would rest on a header allowlist, on a route the door forwards |
| The earlier phase 2: true links with a new contract | The file is read where it is on every use | more than 22 | Withdrawn |
| Links as a storage detail (digest kept, location stored) | As true links, without a selection-contract change | 20–30 | Rejected for now: the store's verify-once trust (`cas.py:200-220`) rests on files only the Runtime writes; an overwrite during a ranged read would serve wrong bytes under an immutable cache header (`door.py:83`); about 89 store call sites, commit closure, backup and restore would change |
| A file browser served by the Runtime | Pick any file in the editor without upload | — | Declined by the owner (D5) |

**Challenge:** Reviewed. An independent critic (a fresh high-judgment subagent with no stake in the draft, read-only, checking claims against the code) reviewed the proposed design on 29 November 2026. Its findings and what the planner did:

- **Accepted — the Runtime copying files saves little;** clone only, and let the Agent stream otherwise. IP-4 has no copy fallback.
- **Accepted — a local-only scope does not work;** keep the route off the door's allowlist, and test that. IP-4.
- **Accepted — send the file's identity.** In a container, WSL or remote development the same path can name a different file; the Agent sends `dev`, `ino`, `size` and `mtime_ns` and the Runtime refuses a mismatch. It also binds the request to the file the creator named. IP-4, IP-5.
- **Accepted — macOS privacy (TCC) is the main practical risk.** The Runtime, started by Pinokio, may be refused reading Desktop, Documents, Downloads, iCloud or external volumes; that refusal is typed and the Agent streams. IP-4, IP-5.
- **Accepted — make `media import` use `media-imports`, derive metadata in the Runtime, fix folders.** IP-1, IP-2.
- **Accepted — clone details:** a clone inherits mode and flags (normalised in IP-4); it bypasses `stage`, so it needs its own size check (IP-4); it is a snapshot, so no before-and-after check is needed, and a clone of a half-written file is caught only by the decode check; add Linux `FICLONE` and make Windows safe (IP-3); no sweeper exists for crashed uploads (IP-7).
- **Accepted — links as a storage detail are not small** (above); not in this plan.
- **Left to the owner — the 5 GiB ceiling** (D8). Ordinary camera files exceed it.
- **Noted — idempotency without a digest:** a replay of a clone import re-hashes the clone before it is recognised. Acceptable, since a clone costs no disk.
- **Noted — prompt injection in chat** could ask the agent to import private media, which the hosted page could then read. IP-1's skill imports only a path in the creator's own message; the decode check limits imports to real media.

The written plan and tasks were then critiqued again, as the planning workstream requires: Pending — Next: record that critique's findings here.

**Proof and limits:** The completion cases in [plan.md](plan.md#completion). Not proven here: Windows, network drives, cloud placeholder files (iCloud, OneDrive), and Linux cloning unless a Btrfs or XFS volume is available.

**Review rounds:** Recommended: one review stop after the clone route (RS1, at most 1 round), because IP-5 and Plan 101's shell build on its security boundary; and one round at the end (R), because the change crosses three repositories and a flow every creator uses. Pending — Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: when the owner starts a run, record its fields here as the [template](../../templates/project/inputs.md) lists them.

## Owner decisions

- **D1 — the release.** **Decided 21 November 2026:** in Release 15 only if Plan 79 lands with time to spare, otherwise the next release. [Release 18](../../releases/18.md) now lists this plan. Unchanged by the replacement.
- **D2 — the default when adding a file by path.** **Decided 29 November 2026: clone when possible, stream otherwise, automatically,** as part of the design the owner accepted ("replace it with this").
- **D3 — what Astrid may read.** **Decided 29 November 2026: what the creator drops or names.** A file or a whole folder dropped into the chat or onto the timeline is used; a path the creator's own CLI, agent or chat message names is used. The owner, in the planning session: "if someone like drops a folder in or drops a file in, for example, like into the chat or into the timeline, they should just read that generally, and they should be also be able to probably, like, you know, drop in a whole folder at a time." Under the accepted design, "read" means read once at import, with no upload, into Astrid's own clone or copy; no path is kept.
- **D4 — a linked file that changed.** Withdrawn: links are not in this plan.
- **D5 — the editor.** **Decided 29 November 2026: not a Runtime-served file browser.** The owner, on that option: "no, probably not". A browser never learns a dropped file's path, so in-place drops from the editor wait for the desktop shell of [Plan 101](../101-native-astrid-application/plan.md); until then a browser drop, a folder included, is uploaded (IP-6).
- **D6 — the clone first.** **Decided 21 November 2026:** the clone first. Kept: the clone is this plan's only no-copy path.
- **D7 — bring back a saved path's authority.** Not taken. This plan keeps no path after import. A later plan for true links would need it.
- **D8 — the 5 GiB limit.** The Runtime's object limit is at most 5 GiB (`cas.py:16`), and long camera files exceed it. (a) Keep it: larger files are refused with the limit named. (b) Raise the ceiling, as a separate change with its own proof of export, recovery and rented machines. Recommendation: (a) for this plan, and (b) as its own issue if creators hit it. Pending — before IP-4.
- **D9 — the Runtime pin for IP-5.** IP-5 moves the Agent's Runtime pin to the commit with IP-4. A pin change is the owner's to approve. Recommendation: approve it in advance, as its own commit once RS1 has cleared, as was done for Plan 79's LM-1. Pending — before IP-5.

## Source identities

Pending — no code work has started. **Base:** wait for Plan 79. It overlaps this plan in astrid-agent (`media_add.py`, `authoring_media.py`, `workspace_client.py`, the Runtime pin), in astrid-runtime (the generated client: its `release/16/plan-79` changes `generators/python_client_template.py` and `packages/python/astrid_runtime_client/generated.py`), and in astrid-app (the shared import function and the composer). The Agent and Runtime tasks consume LM-1 to LM-3, and IP-6 consumes LM-4, LM-8a and LM-8b, so stacking would only move their merge conflicts later; cut this plan's branches from the release branch once Plan 79 has landed there. At run start record, per repository: the plan branch `release/18/plan-80` (Release 18 lists astrid-runtime and astrid-agent; add astrid-app for IP-6), the commit it was cut at, Plan 79's landed commits, and the Runtime commit the Agent pins before and after IP-5.

## References

- [Plan 79](../79-local-media-any-size/plan.md): the streaming fallback and catalog placement.
- [Plan 101](../101-native-astrid-application/inputs.md#owner-decisions): the desktop shell that will pass dropped paths to IP-4's route.
- [research/upload-paths.md](research/upload-paths.md): every route by which media reaches the Runtime, on 29 November 2026.
- [#1235](https://github.com/banodoco/astrid-dev/issues/1235), [#1237](https://github.com/banodoco/astrid-dev/issues/1237), [#1222](https://github.com/banodoco/astrid-dev/issues/1222).
- Clone support: [Apple `clonefile`](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/man/man2/clonefile.2), [Linux `FICLONE`](https://man7.org/linux/man-pages/man2/FICLONE.2const.html), [Python `fcntl`](https://docs.python.org/3/library/fcntl.html).
