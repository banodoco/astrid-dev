# Plan 80 `IP-6` — live proof on a real stack: Linux ext4 half

[Plan](../..) · [Tasks](../../tasks.md) · [Plan 80 completion cases](../../plan.md#completion)

**Date:** 29 Dec 2026 · **Host:** `i-0627caedc828adbd0` (`/dev/root` **ext4**, `df -T /`) ·
**Lane:** Release 19 `generation-speed` · **Authority:** owner D5 GO (`$0`, CPU-only, Linux ext4 fallback), standing ruling "AWS fleet direct execution".
**Card:** `IP-6` — "Live proof on a real stack, on owner or orchestrator hardware: a Mac for the clone, and Linux ext4 for the fallback."

This is the **Linux ext4 fallback half**. On Linux ext4 there is no filesystem clone call, so the in-place import path
is the Runtime's **streaming** import reached through the Agent's clone-first `import_media_file` policy, which the
clone route refuses with a typed `clone-unsupported` and the Agent then streams **once**. The Mac clone proof is the
other half and is out of scope here (see [case 8](#case-8)).

## Revisions used (exact)

| Repo | Ref | Commit | Content |
| --- | --- | --- | --- |
| `astrid-runtime` | `release/19/plan-80` | `cd577e90d7c0d0ae37469015839bcdb5fedd46b1` | IP-2 clone route + RS1.2–4 fixes (types the remaining refusals, records `transfer` durably) |
| `astrid-agent` | `release/19/plan-80` | `9dccfcd5184a5608a4f02bc785c8b8cfb8e7f73b` | IP-3 "the Agent clones first"; includes IP-1 (`4d570387e8`), IP-5 (`c512f3127f`), Runtime pin move (`b67de6264`) |
| `astrid-app` | `release/19/plan-80` | `5c7c14d30bad8fcd456144a262944c301a8f1242` | IP-4 folder drops (used only for the App-level drop tests, case 5) |

Contract digest agreed by both checkouts at these revisions: `sha256:e8aa4991de8f2102f9e66dc64f23fa4a22ba8107122c6cb5b8849a1cda8dd42e`.

Clean worktrees were created for this proof:

```
git -C /home/ec2-user/astrid/astrid-agent worktree add -f /home/ec2-user/astrid/ip6-agent 9dccfcd5184a5608a4f02bc785c8b8cfb8e7f73b --detach
git -C /home/ec2-user/astrid/rt80          worktree add -f /home/ec2-user/astrid/ip6-runtime cd577e90d7c0d0ae37469015839bcdb5fedd46b1 --detach
```

Raw evidence for every command below is under [`raw/`](raw/).

## Stack

The Runtime was started in-process on a fresh realm under an **ext4** scratch root, with the trusted `astrid`
authoring profile (so the timeline-commit provider is registered) and the browser **door** on a second loopback
listener. Python: the existing agent environment `/home/ec2-user/astrid/astrid-agent.env/venv` (CPython 3.13) with
`PYTHONPATH` pointed at **both** plan-branch checkouts, so the plan-branch `astrid`, its vendored
`astrid_runtime_client`, and the plan-branch `runtime_protocol` are what run.

```sh
cd /home/ec2-user/astrid/ip6-proof
RUNTIME_MAX_OBJECT_BYTES=200000 \
IP6_RUNTIME=/home/ec2-user/astrid/ip6-runtime \
IP6_AGENT=/home/ec2-user/astrid/ip6-agent \
IP6_SCRATCH=/home/ec2-user/astrid/ip6-proof/scratch \
PYTHONPATH=/home/ec2-user/astrid/ip6-runtime:/home/ec2-user/astrid/ip6-agent \
/home/ec2-user/astrid/astrid-agent.env/venv/bin/python stack_up.py
```

`stack_up.py` builds the realm, opens the Runtime listener and the door (`127.0.0.1:<ephemeral>`), provisions the
`owner` credential and a scoped **product** credential for the door, and writes `scratch/connection.json`.
`RUNTIME_MAX_OBJECT_BYTES=200000` lowers the Runtime per-object limit so one fixture can exceed it (see case 1).
The Agent CLI then talks to that Runtime through the documented explicit-connection variables the SDK reads in
`AstridClient.open_from_launcher` (`astrid/sdk/client.py`):

```sh
export ASTRID_TIMELINE_EVAL_ENDPOINT=http://127.0.0.1:37477
export ASTRID_TIMELINE_EVAL_CREDENTIAL=…/scratch/support/credentials/owner.token
export ASTRID_TIMELINE_EVAL_REALM_ID=47b1e40bd5b34ce6b6e64125c9da04ec
export ASTRID_TIMELINE_EVAL_ACTOR_ID=owner
/home/ec2-user/astrid/astrid-agent.env/venv/bin/python -m astrid …
```

Connection + revisions: [`raw/00-revisions.txt`](raw/00-revisions.txt). The whole pass is driven by the harness
copied into [`scripts/`](scripts/) — `stack_up.py` (the run above), `run_all.sh` (the ordered pass), `clone_probe.py`,
`catalog_counts.py`, `env.sh`; the fixtures by the `ffmpeg` lines below. All are reproduced verbatim on this host.

## Fixtures (generated, never the owner's footage)

```sh
mkdir -p media/a media/b media/big media/sub
ffmpeg -nostdin -loglevel error -y -f lavfi -i "testsrc2=size=320x240:rate=24"            -t 2  -c:v libx264 -pix_fmt yuv420p -an media/a/clip.mp4
ffmpeg -nostdin -loglevel error -y -f lavfi -i "testsrc2=size=320x240:rate=24,hue=h=140"   -t 2  -c:v libx264 -pix_fmt yuv420p -an media/b/clip.mp4
ffmpeg -nostdin -loglevel error -y -f lavfi -i "testsrc2=size=640x480:rate=30"            -t 12 -c:v libx264 -pix_fmt yuv420p -an media/big/clip.mp4
ffmpeg -nostdin -loglevel error -y -f lavfi -i "testsrc2=size=320x240:rate=24,hue=h=260"   -t 2  -c:v libx264 -pix_fmt yuv420p -an media/sub/clip.mp4
printf 'not media at all\n' > media/notes.txt          # non-media
head -c 4096 /dev/urandom  > media/corrupt.mp4         # corrupt media (moov atom not found)
cp media/a/clip.mp4 media/.hidden.mp4                  # hidden media
printf 'dsstore' > media/.DS_Store                     # hidden non-media
```

Sizes (bytes): `a/clip.mp4` 69763, `b/clip.mp4` 68587, `big/clip.mp4` 1407218 (**> the 200000 limit**),
`sub/clip.mp4` 70338, `corrupt.mp4` 4096, `notes.txt` 17, `.hidden.mp4` 69763, `.DS_Store` 7
([`raw/03-fixtures.txt`](raw/03-fixtures.txt)).

## Completion cases

| # | Case (plan.md §Completion) | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Folder with same-named clips in two subfolders, hidden + non-media + corrupt media + a file over a lowered limit, one pass | **PASS** (Linux ext4) | [`raw/06-import-folder.json`](raw/06-import-folder.json), [`raw/05-import-store.txt`](raw/05-import-store.txt), [`raw/07-store-objects.txt`](raw/07-store-objects.txt) |
| 2 | Returned id / `variant:<id>` places directly in one commit; save, reopen and play show the clips; reimport adds no catalog rows | **PASS** (place / save / reopen) · **PASS** (play = decode of the placed object) · **PASS** (reimport) | [`raw/16-place.json`](raw/16-place.json), [`raw/19-reopen-show.json`](raw/19-reopen-show.json), [`raw/20-play-decode.txt`](raw/20-play-decode.txt), [`raw/21-catalog-before-reimport.json`](raw/21-catalog-before-reimport.json), [`raw/23-catalog-after-reimport.json`](raw/23-catalog-after-reimport.json) |
| 3 | Placement causes no second upload or temporary copy; source digests and mtimes unchanged after import and placement | **PASS** | [`raw/04-fixtures-before.txt`](raw/04-fixtures-before.txt) ≡ [`raw/08-fixtures-after-import.txt`](raw/08-fixtures-after-import.txt) (byte-identical); [`raw/15-before-placement.txt`](raw/15-before-placement.txt) vs [`raw/18-after-placement.txt`](raw/18-after-placement.txt) (same store bytes, empty staging, same source listing — differ only in their three header labels) |
| 4 | A path in the creator's own chat message **or** a CLI path imports and places; a path only in a tool result / page / file does not | **PASS** (CLI path imports and places) · **NOT-RUN** (live chat-message / tool-result path — needs an LLM chat session) | CLI: cases 1–2. Instruction landed by IP-5: `astrid/packs/_core/docs/SKILL.md` 106–113, `docs/guides/cli-journeys.md` 150–155; [`raw/31-ip5-docs-tests.txt`](raw/31-ip5-docs-tests.txt) |
| 5 | A composer folder drop gives one gallery item per media file; hidden and non-media counted and skipped before any import | **PASS** (App drop tests at `astrid-app@5c7c14d30`) · **NOT-RUN** (live browser composer drop) | [`raw/30-app-drop-tests.txt`](raw/30-app-drop-tests.txt) — 4 files / 131 tests passed |
| 6 | `import_file` and single-file result fields keep their behavior; trim, crop, mask and generation callers unaffected | **PASS** (`import_file` + single-file fields) · **PASS** (caller test files: 116 passed, 1 pre-existing env-dependent red — see Findings) | [`raw/24-single-file.json`](raw/24-single-file.json), [`raw/25-single-nonmedia.json`](raw/25-single-nonmedia.json), [`raw/26-import-file.txt`](raw/26-import-file.txt), [`raw/33-caller-tests.txt`](raw/33-caller-tests.txt), [`raw/34-base-comparison.txt`](raw/34-base-comparison.txt) |
| 7 | Windows copy-path quotes are stripped; optional owner checks cover a Mac Finder folder incl. `.DS_Store` | **PASS** (quote stripping, on Linux) · **NOT-RUN** (Mac Finder folder — needs a Mac) | [`raw/27-windows-quotes.json`](raw/27-windows-quotes.json) |
| 8 | Phase-2 Mac clone proof and its boundary cases; network drives, cloud placeholders and long Windows paths stay unproven | **NOT-RUN** (Mac-only / explicitly unproven) | — |

Store/limits note: **store allocated size** below is the Runtime CAS tree's `du -s --block-size=1`; the store was
empty before case 1 (`8192` bytes is the empty store's own directory overhead). **`transfer` field** is the Agent's
result field (`streamed`/`cloned`); the Runtime's durable result field is asserted by RS1.4 and reported by
`GET /v1/projects/{project}/media-imports/{key}`.

---

### Case 1 — one folder, one pass

```sh
astrid media import media --project 718dab1ca9274c62bb4c82aa29d47bd2 --json
```

Store allocated size: **8192 → 245760** bytes (apparent 0 → 212784); elapsed **1.985 s**; rc 0.
Per-object allocation: `a/clip.mp4` apparent 69763 / allocated 73728; `b/clip.mp4` 68587 / 69632;
`sub/clip.mp4` 70338 / 73728; `corrupt.mp4` 4096 / 4096 ([`raw/07-store-objects.txt`](raw/07-store-objects.txt)).

The one `import.json` result has **one row per file** (`raw/06-import-folder.json`):

| path | outcome | reason / field |
| --- | --- | --- |
| `.DS_Store` | skipped | `hidden file` |
| `.hidden.mp4` | skipped | `hidden file` |
| `a/clip.mp4` | imported | `placeable: true`, `transfer: "streamed"`, `variant_id: initial-bf1617…`, `object_id: sha256:dc028d…` |
| `b/clip.mp4` | imported | `placeable: true`, `transfer: "streamed"`, `variant_id: initial-6fba51…`, `object_id: sha256:854abf…` |
| `big/clip.mp4` | **refused** | `payload_too_large` — `{limit_bytes: 200000, size_bytes: 1407218}` |
| `corrupt.mp4` | **not placeable** | `placeable: false`, `reason: "ffprobe failed with exit 1"` (kept as an object row) |
| `notes.txt` | skipped | `unsupported media type: text/plain` |
| `sub/clip.mp4` | imported | `placeable: true`, `transfer: "streamed"`, `variant_id: initial-bd7c9a…` |

Same-named `a/clip.mp4` and `b/clip.mp4` are distinct objects (different digests) and distinct variants; the walk
continued past the `big/clip.mp4` refusal and the `corrupt.mp4` failure (later rows still present).

Why `streamed`: on Linux/ext4 the clone route refuses **typed** — the Agent's `clone_first_media_import` then streams
once. Captured live from the same Runtime:

```json
{ "clone_route": "refused", "code": "clone-unsupported",
  "message": "this host has no filesystem clone call; stream the file instead", "details": {} }
```
([`raw/09-clone-refusal.json`](raw/09-clone-refusal.json), via `astrid/sdk/workspace_client.py:clone_project_media`.)

**Door refusal.** The clone route is deliberately off the browser door's allowlist (`inputs.md`, IP-2). Against the
same live Runtime the door refuses it while serving allow-listed routes:

```
$ curl -X POST http://127.0.0.1:45941/api/runtime/v1/projects/<p>/media-imports/clones -H 'Origin: https://astrid.haus' …
{"error": "route_not_allowed"}
HTTP 404
$ curl http://127.0.0.1:45941/api/runtime/v1/realm -H 'Origin: https://astrid.haus'
{"…","state":"active","version":1}
HTTP 200
```
([`raw/28-door-refusal.txt`](raw/28-door-refusal.txt).)

### Case 2 — place in one commit; save, reopen and play; reimport adds no rows

**Place** — both returned ids placed through their `variant:<id>` handles in **one** timeline commit:

```sh
astrid timelines edit 01MB1YXHGKR5XGS38WPT27JWGG --project 718dab1c… --operations ops.json --json
# ops.json: {"operations":[{"op":"add","source":"variant:initial-bf1617…","at":0,"hold":2,"track":"V1","id":"a"},
#                          {"op":"add","source":"variant:initial-6fba51…","at":2,"hold":2,"track":"V1","id":"b"}]}
```

One accepted publication (`accepted_publication_id txn-ec5e4b9c…`), two steps, elapsed **2.676 s**, rc 0
([`raw/16-place.json`](raw/16-place.json), [`raw/16-place.time.txt`](raw/16-place.time.txt)). The committed parent
composition holds `('a', V1, at 0.0, hold 2.0)` and `('b', V1, at 2.0, hold 2.0)`.

**Save / reopen.** `astrid timelines show <tl> --project … --json` reopens the committed timeline and reports both
placed clips with `source_object_id` equal to the imported objects
([`raw/19-reopen-show.json`](raw/19-reopen-show.json)).

**Play.** The placed objects are the imported CAS bytes; `ffprobe` reads each as `h264 320x240` and `ffmpeg`
decodes a frame (`decode_frames_rc=0`) ([`raw/20-play-decode.txt`](raw/20-play-decode.txt)). *(The App's browser
playback is a separate step; see case 5's NOT-RUN note.)*

**Reimport adds no catalog rows.** `objects / generations / variants = 4 / 3 / 3` before and after a second
`media import media` (elapsed 1.826 s), with the same four object ids; every row replayed to the same variant ids
([`raw/21-catalog-before-reimport.json`](raw/21-catalog-before-reimport.json) ≡
[`raw/23-catalog-after-reimport.json`](raw/23-catalog-after-reimport.json),
[`raw/22-reimport.json`](raw/22-reimport.json)).

### Case 3 — no second upload or temporary copy; sources untouched

- Source tree digest + mtime snapshot is **byte-identical** before import and after import:
  [`raw/04-fixtures-before.txt`](raw/04-fixtures-before.txt) ≡ [`raw/08-fixtures-after-import.txt`](raw/08-fixtures-after-import.txt).
  No fixture was written, moved or deleted.
- Placement reads **no local file**: store allocation is unchanged (245760 → 245760 bytes) and the object set is
  unchanged (`4/3/3` before and after placement) — the `variant:<id>` handle resolved from the catalog, so no second
  upload and no new CAS object ([`raw/15-before-placement.txt`](raw/15-before-placement.txt) vs
  [`raw/18-after-placement.txt`](raw/18-after-placement.txt); the two files differ only in their three header labels).
- The Runtime staging trees (`staging/uploads|settlements|publications`) are **empty** before and after placement —
  no leftover temporary copy to sweep.

### Case 4 — CLI path imports and places; the agent's own-message rule

- **CLI path — PASS.** `astrid media import` on a file and a folder imports and (case 2) places. The Agent CLI is
  the path the chat agent is told to use.
- **Live chat message / tool-result-only path — NOT-RUN.** Proving the negative ("a path that appears only in a tool
  result, a web page or a file does not import") needs a live chat-agent session with a language model, which this
  `$0` CPU lane does not run. What is proven here is the landed instruction (IP-5):
  `astrid/packs/_core/docs/SKILL.md` lines 106–113 and `docs/guides/cli-journeys.md` lines 150–155 both say to
  import only a path the creator names and never a path seen only in a tool result, a web page or a file the agent
  opened. IP-5's focused docs-alignment tests pass (except the pre-existing red in
  [Findings](#findings--observations)) — [`raw/31-ip5-docs-tests.txt`](raw/31-ip5-docs-tests.txt).

### Case 5 — composer folder drop (astrid-app)

- **App-level — PASS** at `astrid-app@5c7c14d30` (`release/19/plan-80`):

  ```sh
  npx vitest run --config config/testing/vitest.config.ts \
    src/features/gallery/lib/importFilesToGenerations.test.ts \
    src/tools/video-editor/lib/external-drop-utils.fileDrop.test.ts \
    src/tools/video-editor/hooks/useExternalDrop.test.tsx \
    src/tools/video-editor/components/AgentChat/AgentChat.test.tsx
  # Test Files 4 passed (4) · Tests 131 passed (131)
  ```
  ([`raw/30-app-drop-tests.txt`](raw/30-app-drop-tests.txt).) These are IP-4's own focused proof: hidden files and
  non-media are counted and skipped **before** any import, and each media file becomes one gallery item.
- **Live browser composer drop — NOT-RUN.** This host has no App dev server / Chromium session stood up; the drop
  path is exercised at unit level only. (This is where the App half of IP-6's "real stack" proof belongs.)

### Case 6 — `import_file` and single-file result fields

Single-file `media import` keeps every field (`raw/24-single-file.json`):

```json
{"object_id":"sha256:5ec868ec…","digest":"sha256:5ec868ec…","filename":"clip.mp4",
 "generation_id":"generation-task-abf0373f…","variant_id":"initial-b36205…","placeable":true,"transfer":"streamed"}
```

A file with no media type keeps today's objects import and says it is not placeable
(`raw/25-single-nonmedia.json`): `placeable:false`, `reason:"Unsupported local media type text/plain: media/notes.txt"`.

`RemoteMedia.import_file` (the path trim / crop / mask callers use) still returns its object result
(`object_id`, `digest`, `filename`, `media_type`, `relation`, `size`, `version`, `thumbnail`)
([`raw/26-import-file.txt`](raw/26-import-file.txt)). The caller test files the plan names for this case were run at
this revision: `tests/sdk/test_media_handles.py`, `tests/sdk/test_generation_source_retention.py`,
`tests/timeline/test_authoring_media.py`, `tests/timeline/test_media_add_audio.py`,
`tests/timeline/test_media_clone_first.py`, `tests/sdk/test_media_import_file.py` —
**116 passed, 1 failed, 5 deselected** ([`raw/33-caller-tests.txt`](raw/33-caller-tests.txt)). The one failure is
pre-existing and environment-dependent (see Findings).

### Case 7 — Windows copy-path quotes

```sh
astrid media import '"/home/ec2-user/astrid/ip6-proof/media/b/clip.mp4"' --project 718dab1c… --json
```

The surrounding `"…"` pair a Windows "Copy as path" paste wraps the path in is stripped
(`astrid/core/cli/domain_media.py:_strip_copy_path_quotes`) and the file imports normally
(`placeable:true`, `transfer:"streamed"`) — [`raw/27-windows-quotes.json`](raw/27-windows-quotes.json).
The Mac Finder folder (`.DS_Store`) check is optional/owner and needs a Mac: **NOT-RUN** here. (A Linux `.DS_Store`
in the folder *is* handled: it is a hidden file and is skipped — case 1.)

### Case 8 — Phase 2 / explicitly unproven

The real Mac clone proof, its boundary cases, network drives, cloud placeholder files (iCloud, OneDrive) and long
Windows paths are **NOT-RUN** on this Linux ext4 host — out of scope by the plan's own wording ("stay explicitly
unproven").

## Findings and observations

- **No product defect found** on the Linux ext4 import path: the folder walk, per-file results/refusals, typed
  clone refusal → single stream fallback, one-commit placement, replay on reimport, and untouched sources all
  behaved as `plan.md` promises.
- **Pre-existing red 1 — `test_docs_cli_alignment` (not from this plan).**
  `tests/v10/test_docs_cli_alignment.py::test_documented_commands_are_real_gateway_commands` fails with
  `KeyError: 'generate'` — the test looks the live `generate` family up in
  `astrid/core/cli/domain_product.py:FAMILY_PARSER_MODULES`, which has no `generate` entry (the family is real:
  `astrid generate --help` exits 0). IP-5's own commit message records this red on `origin/main` before the card.
  Reported here unchanged; not fixed (out of scope for a proof) —
  [`raw/31-ip5-docs-tests.txt`](raw/31-ip5-docs-tests.txt) (63 passed, 1 failed).
- **Pre-existing red 2 — `test_generation_source_retention` (not from this plan).**
  `tests/sdk/test_generation_source_retention.py::test_public_workflow_freezes_execution_before_importer_changes_original[True]`
  fails with `KeyError: 'sha256:e73a9b3a…'` in this environment. **Reproduced identically at the pre-Plan-80 base**
  `astrid-agent@895d76957` (`release/19/main`) with the same command — so it predates Plan 80 and is an environment
  effect of the local VibeComfy checkout, not a regression from IP-1/IP-3 —
  [`raw/33-caller-tests.txt`](raw/33-caller-tests.txt) vs [`raw/34-base-comparison.txt`](raw/34-base-comparison.txt).
  (`tests/sdk/test_generation_target.py` also needs a real local image model and is excluded from the run above.)
- **`raw/33` environment note:** the caller-test run needs the local VibeComfy checkout on `PYTHONPATH`
  (`/home/ec2-user/astrid/astrid-agent.env/vibecomfy`); without it 38 tests fail with `ModuleNotFoundError: No module
  named 'vibecomfy'`, which is why that path is named in the reproduce section.
- Environment note: the App drop tests print one expected stderr line (`[drop] Upload failed: Error: Offline.`) from
  an offline-upload branch the test itself asserts; the run still ends `131 passed`.

## Not run / blockers (summary)

| Item | Blocker |
| --- | --- |
| Live chat-agent import of a creator-named path / refusal of a tool-result-only path (case 4) | needs an LLM chat session; this lane is `$0` CPU-only |
| Live browser composer folder drop (case 5) | needs the App dev server + Chromium; only the App's own drop tests were run |
| Mac Finder folder incl. `.DS_Store`; Mac clone proof (cases 7–8) | needs a Mac (the other half of IP-6) |

## Reproduce

```sh
# 0. checkouts (both plan-branch commits)
git -C /home/ec2-user/astrid/astrid-agent worktree add -f /home/ec2-user/astrid/ip6-agent 9dccfcd5184a5608a4f02bc785c8b8cfb8e7f73b --detach
git -C /home/ec2-user/astrid/rt80          worktree add -f /home/ec2-user/astrid/ip6-runtime cd577e90d7c0d0ae37469015839bcdb5fedd46b1 --detach
# 1. stack (fresh realm; ext4 scratch)
cd /home/ec2-user/astrid/ip6-proof           # scripts/ copied there
RUNTIME_MAX_OBJECT_BYTES=200000 IP6_RUNTIME=/home/ec2-user/astrid/ip6-runtime \
IP6_AGENT=/home/ec2-user/astrid/ip6-agent IP6_SCRATCH=/home/ec2-user/astrid/ip6-proof/scratch \
PYTHONPATH=/home/ec2-user/astrid/ip6-runtime:/home/ec2-user/astrid/ip6-agent \
/home/ec2-user/astrid/astrid-agent.env/venv/bin/python stack_up.py &
# 2. the pass (fixtures + cases 1–3, 6–7 + clone and door refusals)
bash run_all.sh

# 3. supporting test runs (cases 4–6)
cd /home/ec2-user/astrid/app80 && npx vitest run --config config/testing/vitest.config.ts \
  src/features/gallery/lib/importFilesToGenerations.test.ts \
  src/tools/video-editor/lib/external-drop-utils.fileDrop.test.ts \
  src/tools/video-editor/hooks/useExternalDrop.test.tsx \
  src/tools/video-editor/components/AgentChat/AgentChat.test.tsx
cd /home/ec2-user/astrid/ip6-agent && PYTHONPATH=/home/ec2-user/astrid/ip6-agent:/home/ec2-user/astrid/astrid-agent.env/vibecomfy \
  /home/ec2-user/astrid/astrid-agent.env/venv/bin/python -m pytest -q \
  tests/v10/test_docs_cli_alignment.py tests/v10/test_domain_cli_media_references.py \
  tests/sdk/test_media_handles.py tests/sdk/test_generation_source_retention.py \
  tests/timeline/test_authoring_media.py tests/timeline/test_media_add_audio.py \
  tests/timeline/test_media_clone_first.py tests/sdk/test_media_import_file.py
```

`run_all.sh` regenerates nothing (fixtures are generated once, in the Fixtures block above). The `raw/` files in this
directory are the verbatim outputs of that run; `raw/34-base-comparison.txt` is the pre-Plan-80 base run of the one
red test.
