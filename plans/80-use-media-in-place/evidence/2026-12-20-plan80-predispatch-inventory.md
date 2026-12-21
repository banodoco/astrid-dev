# Plan 80 — pre-dispatch dependency and test-inventory audit

[Plan](../plan.md) · [Tasks](../tasks.md) · [Inputs](../inputs.md)

**Date:** 20 Dec 2026 · **By:** `generation-speed-orchestrator` (`i-0627caedc828adbd0`, Release 19 `generation-speed` lane)
**Authority:** the lane brief's **Go** authorizes the Day-1 safe launch set, "the `146`/`37`/`80` pre-dispatch dependencies" — `$0`, read-only, Dev records only. Requested by the Lead ruling `lead-audit-genspeed-20261220T1547Z` on [#5142](https://github.com/banodoco/astrid-dev/issues/5142).
**Pinned base:** `release/19/main` — `astrid-runtime@889a4159`, `astrid-agent@895d7695`, `astrid-app@857acedc`.

**Nothing here starts a card.** Every Plan 80 card is a product write in `astrid-agent` / `astrid-runtime` / `astrid-app` and stays held behind the owner's separate write/machine/spend go. No product file, no branch, no run, no spend.

## 1. Plan 79 dependencies — all landed on the pinned tuple

Method: `gh api /repos/banodoco/<repo>/compare/<lm-merge-sha>...<pinned-head>`; `status=ahead` with `behind_by=0` proves the merge commit is an ancestor of the pinned head.

| Card | Merge commit | Relation to pinned head | Verdict |
| --- | --- | --- | --- |
| LM-1 (the streamed Runtime client) | `astrid-runtime@59a4bb28` ([astrid-runtime#141](https://github.com/banodoco/astrid-runtime/pull/141)) | `ahead_by=176`, `behind_by=0` | landed |
| LM-2 (fixture repair) | `astrid-agent@5b740077` | `ahead_by=1184`, `behind_by=0` | landed |
| LM-3 (handle placeable) | `astrid-agent@93d24928` | `ahead_by=1463`, `behind_by=0` | landed |
| LM-4 (App import) | `astrid-app@20d8de26` | `ahead_by=163`, `behind_by=0` | landed |
| LM-8a | `astrid-app@91b16fc4` | `ahead_by=212`, `behind_by=0` | landed |
| LM-8b (composer upload) | `astrid-app@e84afc57` | `ahead_by=158`, `behind_by=0` | landed |

So IP-1 `Plan 79 LM-1/2/3`, IP-2 `LM-1`, IP-4 `LM-4/8a/8b` are satisfied on the pinned base, and `task ready 80-use-media-in-place` now reports them READY (the Depends cells record the same evidence — see [#5248](https://github.com/banodoco/astrid-dev/pull/5248)).

## 2. Test inventory re-listed at the pinned base (R17-0, "Re-list them against the code at dispatch")

Method: `/repos/banodoco/<repo>/git/trees/<pinned-sha>?recursive=1` (`truncated=false`), then membership; three entries re-confirmed through the contents API with real sizes. **All 21 files exist at the pinned SHAs** — no path in the inventory is stale.

| Repository | File | Present |
| --- | --- | --- |
| astrid-runtime | `tests/test_imported_media_catalog.py` | yes |
| astrid-runtime | `tests/test_streaming_media_io.py` (size 29,579) | yes |
| astrid-runtime | `tests/test_door_routes.py` | yes |
| astrid-runtime | `tests/test_workspace_adopt.py` | yes |
| astrid-runtime | `tests/test_generated_client.py` | yes |
| astrid-runtime | `tests/test_client_parity.py` | yes |
| astrid-runtime | `tests/test_contract_fixtures.py` | yes |
| astrid-runtime | `tests/test_schema_validation.py` | yes |
| astrid-runtime | `tests/test_artifact_manifest.py` | yes |
| astrid-runtime | `packages/typescript/test/client.test.mjs` | yes |
| astrid-agent | `tests/v10/test_domain_cli_media_references.py` | yes |
| astrid-agent | `tests/v10/test_docs_cli_alignment.py` | yes |
| astrid-agent | `tests/sdk/test_media_handles.py` | yes |
| astrid-agent | `tests/sdk/test_generation_source_retention.py` | yes |
| astrid-agent | `tests/sdk/test_generation_target.py` | yes |
| astrid-agent | `tests/timeline/test_authoring_media.py` (size 91,241) | yes |
| astrid-agent | `tests/timeline/test_media_add_audio.py` | yes |
| astrid-app | `src/tools/video-editor/components/AgentChat/AgentChat.test.tsx` | yes |
| astrid-app | `src/tools/video-editor/hooks/useExternalDrop.test.tsx` | yes |
| astrid-app | `src/tools/video-editor/lib/external-drop-utils.fileDrop.test.ts` | yes |
| astrid-app | `src/features/gallery/lib/importFilesToGenerations.test.ts` (size 11,392) | yes |

**Files the cards create are correctly absent** (spot-checked, `contents` 404 at the pinned SHAs): `astrid-agent tests/v10/test_media_import_folder.py` (IP-1), `astrid-app src/shared/lib/media/collectDroppedMedia.ts` (IP-4), `astrid-runtime tests/test_media_clone_import.py` (IP-2). The plan is genuinely pre-dispatch.

## 3. Depends-cell decisions — recorded, not open

- **D8** (the 5 GiB object ceiling): decided **option a** (keep the limit; larger files refused with the limit named) — `inputs.md`, owner, 2 Dec 2026.
- **D9** (the Runtime pin for IP-3): approved as its own commit after RS1 and after Plan 79/Plan 38 pin alignment — `inputs.md`, owner, 2 Dec 2026.

Both are now recorded in the Depends cells with the tool's `checked by hand` form ([#5248](https://github.com/banodoco/astrid-dev/pull/5248)), which is why `task ready 80` went from `3 to check` to `0 to check`.

## 4. Residual / not covered here

- **No card started.** Plan 80's six cards remain product writes and wait on the owner's write/machine/spend go.
- **R17-0 scope reconciliation** is recorded in `tasks.md`'s header ("this plan's manager rewrites the cards to it as its first unit"); no card was re-scoped in this audit, and the cards were not rewritten.
- **Cross-plan seam not exercised:** IP-2/IP-3 move the Runtime pin (D9), and IP-1/IP-3 build on Plan 79's client. This audit confirms the *records and files*, not a build; the pin commit and its focused proof belong to IP-3 under the owner's go.
- **A "present" result is not a "passing" result.** This audit shows every named test file exists and every dependency is an ancestor of the pinned base; it runs none of them (a product run needs the owner's go and the plan's own focused selectors).

Signed: `generation-speed-orchestrator`
