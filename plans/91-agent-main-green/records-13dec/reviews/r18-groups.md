# r18 landing review: ag/91-r18-g1..g5 onto release/18/main 6a78960bc (static, read-only)

Method: `git diff origin/release/18/main HEAD` plus each commit. Each group commit's patch-id matches its accepted card commit (cherry-pick source, or for restacks `git diff <base> <accepted>`), so all 19 cards, including 3ddf9e449+558b50749 (tree = verified 1dd67f13), land byte-for-byte as accepted. release/18 drift check (full clone): merge-base f7efe996f..6a78960bc (14 commits) and the batch-1/AG-1 commits touch **none** of the 19 touched files, so no card's reasoning is undercut. Nothing touches ci/*, tests/lanes.py, pyproject/pytest config, conftest, ceilings, baselines, or scripts/claim_runpod_5090_backup.py and its test. All touched .py files compile. Blame dates were checked in r4/full. Every changed expectation's source commit postdates the old line.

**g1 (C275, C251f1, C231f1, C276): MERGE.**
- C275: the stand-in reference gains `session_ref`. Source 88d37a284 (27 Oct 23:21) postdates line :227 (2fbd3819e, 27 Oct 19:33). No assertion changes.
- C251f1: `record_count` now counts distinct admitted ids from POST /jobs, because pinned lifecycle evicts drained records (c47fa76 via 303f12f5b, 4 Nov). The old line is 53ad8d55b (29 Oct). The lost-stage-response case loses its response above `_request`, so it is still counted. A replayed POST would still add a new id, so "no replay" stays enforced. Not weakened.
- C231f1: the fake attached client gains `folder_paths={}`, the honest "no folders" answer, so ComfyModelMissing is still asserted. Source 822c2501b (14 Nov) postdates 7efe5bb65 (9 Nov).
- C276: an undeclared `skipif(!darwin)` becomes the declared `darwin_native` marker, and the second test gets the same marker. The code path is deliberately Darwin-only (custody_broker.py:1765). The lane is registered (tests/lanes.py:135) and selected by the ci.yml darwin-native job (:578). This is not a hiding change.
- Caveat: that job has `if: github.event_name != 'pull_request'`. Neither test has ever run in it, and PR hosted CI cannot show them. Check the first post-merge push run of "darwin native".

**g2 (C241f1, C241f2, C241m1f1, C241f3): MERGE.**
- C241f1:
  - The URL guard is now limited to the destinations the H3 builder activates, with exact set equality and `len == 5` kept. Source 4a89391f8 (16 Nov) postdates 60a1cba09 (29 Oct).
  - The wire fixture now reads a streamed body. Source 70a35ca63 (26 Oct) postdates 71d43e003 (14 Oct).
  - Bindings are filtered to workflow inputs (planner.py:73-87).
- C241f2: the upload count is now workflow-input bindings, with two added assertions (no permission_mask_0, staged mask uploaded once). Source f9276d16c (19 Nov) postdates b70a00db8 (30 Oct).
- C241m1f1: a product fix, with GLM CONFIRM. A connected blank LoadImageMask is now refused like LoadImage. This tightens behaviour and adds no test special-casing. `match=` now names the new refusal. The old wording is unreachable at VibeComfy pin 9d176376, and the same exception type and no-upload assertions are kept. The combined static_mask file equals C241f2 plus C241m1f1.
- C241f3: restores the 60a1cba09 HF revision pins that merge d4ab21d20 lost. They match models.lock.json (GLM CONFIRM).
- Known PROGRESS: test_h3_workflow_model_urls_match_lock stays red on native_h3_continuation_refs. The follow-up card is owed, and this is expected rather than a regression.

**g3 (C239f1, C239f2, C239f2f1+C239f2r1): MERGE.**
- The net diff deletes only the D5-retired id and its private fixtures and imports. tuple_sources is kept verbatim, and its 9 importers are unaffected. The file is complete (shutil is imported in the fixture).
- The commit message carries the corrected D5 citation from reviews/d5-C239f2r1.md (bridge removed by b6c17c8fc; paid flags removed by 889312e1f; Lead ruling #4341; three covering ids).
- C239f1 cross_client: the exact output dicts now include job.stdout and job.stderr (strict equality, ordinal None). Source 83eaa2402 (12 Nov) postdates 07e5da37d (20 Oct).
- C239f2 (`**_kwargs` on the prefs stub) and C239f1's conftest import are fully superseded by the deletion, which matches the ruling that these land together.
- Note: ci/agent-ceiling.tsv:652 still lists the deleted id. That edit belongs to the manager and is not in this branch.

**g4 (C238f2, C238f3, C229f1, C230f1): MERGE.**
- C238f2:
  - The lock row count goes from 36 to 38. Sources 2c58a6b21 and 4a89391f8 (16 Nov) postdate 8cebc4e2a (14 Nov).
  - Expected rows are still derived row-for-row from the lock, and URL rows add their own digest and size.
  - The fixture pack manifest moves from v1 to v3, because the loader quarantines v1. Source edaa8e7c1 (5 Nov) postdates cc8cc812e (Sep).
- C238f3: output counts go from 2 to 4, with exact filename sets and about 30 new field assertions on the log outputs. Source 83eaa2402 (12 Nov) postdates e4a7bd515 (Sep). This tightens the test.
- C229f1: Qwen rows keep their exact checks, and the Whisper row is pinned exactly against both the ready template and the shipped workflow.py. Source 4a89391f8 (16 Nov) postdates 8d96186db (31 Oct).
- C230f1: the expected code becomes missing_node_pack and the expected scope becomes user_env, and an exact argv assertion is added. Sources bf4cde7b4 (1 Nov 17:51) and 81bf6c83f (24 Nov) postdate 93fb00da2 (1 Nov 02:40).

**g5 (C270, B19df1, B19df1m1f1): MERGE, after the owed hosted flaky trials.**
- C270: callers pass the new `registry_cache` argument the way the sibling at test_runpod_slot_path_cpu.py:564-572 does. The setattr of `DEFAULT_CACHE_ROOT` to itself only arranges a restore after `_seed_h3_manager_cache` mutates the global. Source 94d663f59 (29 Nov) postdates c518417a1 and bff956d27 (16 Nov).
- B19df1: the stand-in checkout gains comfy_nodes, and the content digest gains that file's exact term. Source 6675e1499 (16 Nov) postdates 5b8bfbbaf (27 Oct).
- B19df1, citation gap: the fake engine `schema` tuple gains the 10 Qwen default-image classes. The cited 329fa267c (18 Nov) is an ancestor of ede72f971 (22 Nov), which last edited that tuple (it added 'Apply Whisper'). This is not hiding: it is fixture-engine completeness, the ids were already in the ceiling (:626, :647), and the real engine pin carries these nodes (43b44c1e2). But the card's citation does not strictly postdate the line.
- B19df1m1f1: the race fix waits on a stricter event (the refusal receipt with error.code endpoint_ownership). The `wait(10)` and its message are unchanged. The `except (OSError, ValueError)` only withholds the event, so a real failure still fails. This is not a raised timeout and not a swallowed failure.
- B19df1m1f1, condition: per verify-results, its "flaky" kind still owes 20 paired hosted trials.

## Required changes
1. g1-g4: none.
2. g5: no code change. Before landing:
   - (a) Complete the 20 paired hosted trials that verify-results requires for AG-B19df1m1f1.
   - (b) Add a note to the AG-B19df1 record: "schema tuple last edited by ede72f971 (22 Nov, Whisper only); the id was already red in the ceiling (:647) under 329fa267c's probe; Qwen nodes per 43b44c1e2".
3. Post-merge (not blocking): watch the first push run of the darwin-native job for the two C276 tests, and remove the C239f2r1 id from ci/agent-ceiling.tsv:652 (manager).
