# Agent-green dispatch queue (Plan 91, Release 18)

Written 13 Dec 2026 by the agent-green card writer. Base: astrid-agent `f7efe996`. Ids come only from the sealed Phase 0 ceiling (`release-18-f7efe996/agent-ceiling.tsv`); every card validates with `card_prompt.validate_card`. Nothing was pushed, posted or dispatched.

**Totals.** 32 new cards (19 fix, 13 diagnose) covering 627 (job, id) rows: 352 in fix cards, 275 in diagnose cards. With AG-A10 (already dispatched, 80 ids, not rewritten) that is 707 of the ceiling's 1,930. Each card's ids are also in `<CARD>.ids`.

**Disjointness.** No two fix cards share a scope file (checked by the generator). No fix card's scope is a held file in `run-20261212T2250Z/held-files.generated.md`. AG-A10's scope is the glob `tests/editing_conformance/*.py`, but its ids sit in 9 files that no new fix card touches; only the read-only diagnose card AG-A7w reads one of them (`test_owned_move_publish_runtime.py`). Shared fixture builders (`tests/sdk/test_timeline_commit_provider_document.py`, `native_word_anchor_fixture.py`, `tests/sdk/test_timeline_commit_provider.py`) are read-only for every card.

**Order.** Largest ids per engineering day first. AG-A7b and AG-A7c import AG-A7a's fixture builders, so they start from a base with AG-A7a's change or re-measure first. Diagnose cards edit nothing; their ids stay on their causes until a fix card follows. Every card starts on N (Lead ruling 3) unless the row says why.

| # | Card | Mode | Kind | Ids | Files | Size (days) | First route | Cause / notes |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | AG-P2a | fix | retired | 48 | 4 | 0.25 | N | L05; X reviewer reads the deletion list |
| 2 | AG-A7w | diagnose | unknown | 35 | 8 | 0.25 | N | L01 word-anchor subgroup |
| 3 | AG-B14d | diagnose | unknown | 34 | 7 | 0.25 | N | L09 |
| 4 | AG-B1d2 | diagnose | unknown | 34 | 3 | 0.25 | N | CA15/CA16/CA33 |
| 5 | AG-P1a | fix | retired | 33 | 2 | 0.25 | N | CA06; X reviewer reads the deletion list |
| 6 | AG-B1d1 | diagnose | unknown | 27 | 3 | 0.25 | N | CA15/CA16 (v3 strictness) |
| 7 | AG-A7a | fix | stale-test | 51 | 2 | 0.5 | N | L01 |
| 8 | AG-B15d | diagnose | unknown | 25 | 2 | 0.25 | N | L10 |
| 9 | AG-A6d | diagnose | unknown | 23 | 4 | 0.25 | N | CA09 |
| 10 | AG-WC-reg | diagnose | unknown | 22 | 2 | 0.25 | N | CA15 (core/rendering) |
| 11 | AG-B12 | fix | stale-test | 21 | 1 | 0.25 | N | L07 |
| 12 | AG-B16d | diagnose | unknown | 20 | 1 | 0.25 | N | L11; needs Node 20.19.4 in the worker env |
| 13 | AG-A7b | fix | stale-test | 37 | 5 | 0.5 | N | L01; after AG-A7a |
| 14 | AG-WC-CA34 | diagnose | unknown | 16 | 5 | 0.25 | N | CA34 |
| 15 | AG-A7c | fix | stale-test | 26 | 5 | 0.5 | N | L01; after AG-A7a |
| 16 | AG-A7i | diagnose | unknown | 13 | 3 | 0.25 | N | L01 inverse-stage subgroup |
| 17 | AG-P1b | fix | retired | 25 | 5 | 0.5 | N | CA06; X reviewer reads the deletion list |
| 18 | AG-A3a | fix | stale-test | 11 | 1 | 0.25 | N | CA07 (D11) |
| 19 | AG-P1f | fix | stale-test | 22 | 1 | 0.5 | N | CA05 |
| 20 | AG-A3b | fix | stale-test | 10 | 1 | 0.25 | N | CA10 (non-installer part) |
| 21 | AG-B4a | fix | stale-test | 9 | 4 | 0.25 | N | CA19 |
| 22 | AG-WC-CA21 | diagnose | unknown | 17 | 14 | 0.5 | N | CA21 |
| 23 | AG-A2c | fix | env | 8 | 2 | 0.25 | N | CA12 |
| 24 | AG-A7e | fix | stale-test | 16 | 3 | 0.5 | N | L01; needs Node 20.19.4 in the worker env |
| 25 | AG-WC-CA22 | diagnose | unknown | 8 | 4 | 0.25 | N | CA22 |
| 26 | AG-P1c | fix | retired | 7 | 1 | 0.25 | N | CA11; X reviewer reads the deletion list |
| 27 | AG-P2b | fix | retired | 6 | 1 | 0.25 | N | L06; X reviewer reads the deletion list |
| 28 | AG-WC-CA26 | fix | env | 5 | 3 | 0.25 | N | CA26 |
| 29 | AG-P1e | fix | retired | 4 | 2 | 0.25 | N | CA23 (retire part); X reviewer reads the deletion list |
| 30 | AG-WC-L20 | fix | stale-test | 7 | 3 | 0.5 | N | L20 |
| 31 | AG-P1d | fix | retired | 6 | 6 | 0.5 | X: each test needs a retarget-vs-retire judgment (research prune row 17) | CA06 stage1 samples |
| 32 | AG-B17d | diagnose | unknown | 1 | 1 | 0.125 | N | L12 |

Generator: `/tmp/claude-0/s/347072209355/scratchpad/agentgreen-cards/gen_cards.py` (re-run after RS1 or a held-file refresh; it refuses a card that shares a fix scope file or rewrites AG-A10).

## Causes not carded now

| Cause / card | Ids | Why not now | Unblocks when |
| --- | ---: | --- | --- |
| AG-A1 (CA01) Runtime installed from archive | 227 | `.github/workflows/ci.yml` held (Plan 63 fast-checks, Plan 38 E1). The 45 D40 custody ids (C5) still fail after the fix on `_write_owner_grants` (Runtime pin 35a1cda7): Plan 38 under D3, needs S | ci.yml function split agreed on #2686, or R17 freeze |
| AG-A2 rest: CA03 Node/esbuild inputs (62), CA04 Remotion env (33), L19 `ASTRID_RUNTIME_REPO` (lanes, 4), CA27 d09 workstation paths (3) | 103 | `ci.yml` / `lanes.yml` held; `tests/core/pack/test_transaction.py` held (H3 116/67, fix branch); `tests/upgrade/*` held (Plan 09). CA27's test fix needs the unit job to provide the Remotion project (same ci.yml env block as CA04) | ci.yml agreement, R17 freeze |
| AG-A8 (L02) clip-level `opaque` / namespaced keys, plus 9 AG-A7 ids that belong to it (`test_commit_runtime_opaque_items.py` 6, `test_timeline_commit_provider_runtime.py` 1, `test_timeline_producer_guard_runtime.py` 2) | 96 + 9 | D13 (route S); fix crosses `reader_projection.py`, `sync.py` (Plan 121/63, fix branch) and `astrid/packs/timeline/cli.py` (H3, dependable) | S verdict + RS1; R17 freeze |
| AG-A9 (L03) rational `output.fps` | 126 | D8 (route S: production-writer search, maybe a Runtime release); `timeline-config.schema.json` held by H3 126/67 | Opus D8 search, owner go if a Runtime release is needed |
| AG-A5 (CA02) installer fixtures classified R0 | 74 | Plan 09 holds every installer test; X sort (keep busy-owner refusal, retire R0-era only under D5) | R17 freeze |
| AG-B5, AG-B4 installer part, AG-B13 Pinokio, AG-P1 `test_installer_acl.py` (8, keeps not prunes), AG-A3 installer files (10) | 32 + 2 + 39 + 8 + 10 | Plan 09 installer hold. AG-B13 also needs a D5 call on the `a53ef0c2` old-Agent base and hosted Pinokio (X) | R17 freeze |
| AG-B2 (CA17) held-pod budget | 44 | Held **stale only**: `tests/scripts/test_pod_jobs.py`, `test_pod_session.py` on dead-looking Plan 67 task branches | H3 confirms task/67 branches abandoned, then write as N (0.5–1 day) |
| AG-B18 RunPod worker staging | 10 | Held stale only (`lanes.yml`, `test_worker_staging.py`, Plan 38 triage branches); X, hosted VibeComfy | Core confirms; then X |
| AG-B7 (CA13, CA31) open-commit wording, outbox shape | 15 | `astrid/sdk/timeline/sync.py` and `tests/sdk/test_timeline_open_commit_v2.py` held by Plans 121/63 | R17 freeze |
| AG-B10 (CA18) inverse/undo stage image | 13 | `_commit_patch.py` held by Plan 121/63; X | R17 freeze |
| AG-B11 (CA28/L16) child admission digest | 12 | `generic_host.py` held (Plan 38, 125/128/132, fix branch) and Plan 32 reservation; X + 20 hosted trials | R17 freeze and #4080 function list |
| AG-B19 (L14) managed alignment `nodes_restore` | 22 | `managed_preparation.py` held by dependable 132/90; X, hosted ComfyUI | R17 freeze or dependable agreement |
| AG-B20 (L15) opt-in inputs | 16 | `tests/packs/test_renderer_parity.py` held (Plan 125); `lanes.yml` opt-in env | R17 freeze |
| AG-B21 (CA30) GR03 double / image trim | 7 | `tests/sdk/test_timeline_commit_provider.py` held (121/63) | R17 freeze |
| AG-B9 (CA32) rendering `pack.yaml` extensions, h3 imports | 4 | `astrid/packs/rendering/pack.yaml` held (125/128, fix branch); h3_av held (H3) | R17 freeze |
| AG-B22 moving groups (D14) | 2 | `test_engine_custody.py` (Plan 94, H3 66), `test_render_export_task_adapter.py` (125/128); flaky needs hosted `repeat` (AG-1) | R17 freeze + AG-1 |
| AG-A6 fix (CA09) | (diagnosed by AG-A6d) | Fix needs `tests/sdk/test_timeline_commit_provider.py` (held 121/63) | R17 freeze |
| AG-B1 fix (CA15/CA16) | (diagnosed by AG-B1d1/d2) | Product strictness fix needs `astrid/pack_validation.py` (H3 116); test-only hivemind/v2 ids can become N cards from AG-B1d2's report | Diagnose result; R17 freeze for product side |
| CA08 historical git objects (`test_prepared_video_birth.py`, AG-A3) | 7 | Needs an S decision: retired old-state rebuild (D5) vs fetch more history | S verdict |
| AG-A3 subprocess ids (`test_core_import_authority.py` 2, `test_thread_authority_cutover.py` 2), `test_packs_validate.py` 1, `test_skills_sync_registry.py` 3 (held, fix branch) | 8 | Not the chunk cause (no chunk read in those files); needs a diagnosis; `test_thread_authority_cutover.py` is AG-P1d's file this batch | After AG-P1d; next diagnose batch |
| L18 pinned historical Runtime (`test_gate1_fresh_word_transcript_frontends.py` 3, `test_generic_host_runtime_restart.py` 2) | 5 | X (D5 per test: retarget to the lock pin or retire); gate1 shares the fake-client lambda with AG-A10 (`:141`); runtime_restart held stale (Plan 38) | After AG-A10 merges; X |
| `tests/sdk/test_timeline_checkout.py` (lanes:C6 `support_root`, 17 + ci 2) | 19 | Held by an R17 fix branch | R17 freeze or branch lands |
| CA24 doc consistency | 6 | Fix is in `astrid/packs/*/docs/SKILL.md`, held by Plan 63 and fix branches | R17 freeze |
| L25 mixed commit semantics (Wave C) | 18 | Shares L01/L02 fixtures: re-measure after AG-A7a–c and AG-A8 (RS1 split) | After A7 batch merges |
| Darwin native (CA25) | 13 | macOS-only, hosted proof; X (C93 is D14) | Hosted darwin batch |
| AG-P1 false leads (`test_timeline_route_integration.py` 2, `test_remotion_runtime.py` 1, `test_scene_source_carry.py` 1, `test_claim_runpod_5090_backup.py` 1, `test_pod_h3_install.py` 1, `test_skills_selected_composition.py` 1) | 7 | Keeps, not prunes (argparse/unrelated FileNotFoundError); hand back to their Wave C files | Next Wave C batch |
| Remaining Wave C, free files | ~150 | Not yet carded: 1–3 ids per file, mostly blank cause (TA-generation, TA-sdk, TA-scripts, TA-packs-*). Card next in area batches of ≤10 ids | Next card-writing pass |
| Remaining Wave C, held files | 105 (90 live, 15 stale) | Held per the generated table | R17 freeze |
