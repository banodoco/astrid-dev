# HIDING review: AG-S3f1, AG-C246f3

Base f7efe996f. This was a read-only review: nothing was pushed, committed or edited. I re-ran the head of each worktree with its existing `.env` and built no new environment.
- AG-S3f1 head 8857915ae: `agent-pytest.sh -v -rA` on both files gave **9 passed in 63.74 s**.
- AG-C246f3 head b9b92f7a0: route file plus grammar file gave **42 passed in 2.14 s**.

Dates and authorship come from the full-history clone (scratchpad/r4/full). Line numbers are head lines unless marked "base".

## Summary

| Card | Verifier finding | Verdict |
|---|---|---|
| AG-S3f1 (8857915a) | HIDING:stub 4->14 (readiness), 7->10 (placement) | **PARTIAL**. The placement hunk is fine. The readiness snapshot is real product data and nothing is faked, but it is taken outside the per-test sandbox and it leaks a class patch. Fix both, then run the hosted proof. |
| AG-C246f3 (b9b92f7a) | assert-removed 10->9 at :189; "timeout" at :289/:296 | **ACCEPT**. Both findings are false positives. Only the prune-row citation and date need correcting (bookkeeping). |

---

## AG-S3f1: PARTIAL

The question is whether a snapshot freezes the thing under test. **It does not.** In both files, every frozen value is pack or catalog *discovery*. Each value is produced once by the real product functions. The behaviour each test asserts still runs live per test or per row:
- **Readiness file:** `listing.generation_rows` -> `_targets` (scan of the fake server) -> `_local_readiness` -> `resolve_comfy_models`; `defaults.resolve` / `_readiness`; `settings.read_snapshot`; `asset_gaps.plan_attached_model_download`.
- **Placement file:** `cli.main` -> `GenerationFacade` -> `dispatch_ids` / `find_entry` / describe / placement. The `_generate_on_target_impl` intercept is unchanged from base.

Evidence that no readiness verdict is cached: `test_a_partly_installed...` (`missing_roles == ["diffusion","text_encoder"]`) and `test_defaults_is_ready_once...` (`ready is True`) run in the same module against the same snapshot and get different verdicts. Both pass.

These checks hold for both files:
- Every original assertion is kept.
- No test, row or parameter was added or removed. Head still collects 9 tests, and the placement table still has the same 63 rows.
- No timeout changed. Placement keeps the base `@pytest.mark.timeout(600)` at :54. Readiness has no marker, so the default 120 s applies, as before.
- No product file changed.
- The placement selection is unchanged. `rows` is filtered from the snapshot `catalog_rows` exactly as in base. The new capturing wrappers (:19-33) only pass through the real return values.
- No test touches the pack tree after the snapshot. Readiness tests change only `server.installed`, the in-memory settings store and `Path.home`. The placement loop only runs `--dry-run` CLI calls and writes `.tmp-tests/workflow-table.json`.
- No test needs fresh discovery state, so having no invalidation between tests is correct.

### Per hunk

| # | Hunk (head) | Change | Ruling |
|---|---|---|---|
| P1 | test_workflow_auto_placement_proof.py:17-37 | The module snapshot also captures the real `ready_entries()` / `action_entries()` results while `catalog_rows()` runs inside `_in_repo_packs_only()`, and pre-warms one real `_EntryDiscovery(load_registry=lambda: registry)` | **LEGIT**. The card prescribes this ("extend the module snapshot ... to ready_entries/_EntryDiscovery, reused across all 63 rows"). The data comes from the product path, once, with the same scope as the existing base snapshot (base :14-17). |
| P2 | :47-49 `entries.ready_entries` / `action_entries` / `_EntryDiscovery` return the snapshot | Each row reuses one warmed real discovery object instead of a cold one (`cli.py:1005`, `sdk/generation.py:1914`) | **LEGIT**. `_EntryDiscovery` is the product's own per-request cache (entries.py:912-1023), and it stays real. Only its lifetime is stretched from one request to one module. Its keys are `entry_id` / `(id, mode, registry)`, and the inputs never change. Placement, mode and entry routing are still decided live per row and asserted at :108-114 and :119-125. The lambda drops `load_registry`. That is harmless: `scoped` is false for every row (no `project_root` or `extra_pack_roots`), so product would have passed `lambda: registry`, the same snapshot registry. One side effect: patching `ready_entries` makes `ready_candidates()` take its seam branch (entries.py:979-980). Only `dispatch_ids` / `known_entries` read that branch, for id/kind/modes, and every row passes `--model`, so the automatic-candidate branch never runs. |
| R1 | test_readiness_missing_models.py:82-117 `catalog_snapshot` (module scope) | Real `load_default`, `catalog_rows`, `user/ready/action_entries`, `pack_candidates`, `known_entries`, each computed once | **LEGIT in what it freezes**, and the card allows it ("a module-scoped fixture freezing load_default/catalog_rows/ready_entries; keep the fake server and _local_readiness live"). `pack_candidates` and `known_entries` go beyond the card's list but are the same kind of thing: an ExtensionRegistry pack scan. `defaults.resolve` still picks the slot live from them. **Defect A (hermeticity):** module fixtures are set up before the function-scoped autouse `_sandboxed_home_and_projects` (tests/conftest.py:298-345) and before `server`'s `Path.home` patch (:72). The snapshot therefore reads the *ambient* `HOME`, `ASTRID_HOME`, `XDG_STATE_HOME`/`XDG_DATA_HOME` managed pack sources and `~/.vibecomfy/entries` (vibecomfy/entries.py:46, expanded from `HOME`). Base discovery ran inside the sandbox. In the agent env this makes no difference today, because `$E/home` is empty. On a developer machine or a dirty runner, foreign packs or entries would enter `candidates`, `known` and `catalog_rows`. Unlike the placement file, there is no `_in_repo_packs_only()` here. **Defect B (session pollution):** the hand-rolled save and restore (:101, :104, :115) puts back `ModelRegistry.load_default` as a *bound method*, not a classmethod. I reproduced this in the worktree venv: afterwards `type(ModelRegistry.__dict__['load_default']).__name__ == 'method'`. That state lasts for the rest of the session. It works the same today, because no subclass exists, but it is a leaked mutation. |
| R2 | :120-129 `frozen_catalog` (autouse) | Seven `monkeypatch.setattr` calls return copies of the snapshot | **LEGIT**. The patches are undone per test, and lists are copied (`list(...)`). This hunk, together with R1's three manual `setattr` calls, explains the jump from 4 to 14 stubs. None of them replaces readiness, server or settings behaviour. |

The stub counts break down as follows. Readiness goes from 4 (the `server` fixture, unchanged) to 14: 7 come from `frozen_catalog` and 3 are manual setattrs in the snapshot. Placement goes from 7 to 10, adding `ready_entries`, `action_entries` and `_EntryDiscovery`. None of them stubs product behaviour.

**Retry must** (readiness file only; keep the placement file as is):
1. test_readiness_missing_models.py:82-117: take the snapshot under the same isolation the tests ran under in base. Change the fixture to `def catalog_snapshot(tmp_path_factory):` and do all the work inside `with pytest.MonkeyPatch.context() as m, _in_repo_packs_only():` (import from `scripts.gen_capability_index`, as the sibling file does at :11/:16). Inside that block:
   - set `HOME`, `ASTRID_HOME`, `XDG_STATE_HOME`, `XDG_DATA_HOME`, `ASTRID_WORKSPACE_CONFIG_DIR` and `paths.PROJECTS_ROOT_ENV` to fresh dirs under `tmp_path_factory.mktemp("catalog")`;
   - `m.delenv` the three `source_setup.SOURCE_*_ENV` variables (mirror tests/conftest.py:309-345);
   - `m.setattr(Path, "home", lambda: <that dir>)`.
2. In the same fixture, replace the manual `setattr` / `finally` restore of `entries.*` and `ModelRegistry.load_default` (:93-115) with `m.setattr(...)` on that context, so the classmethod descriptor is restored exactly. Keep the capture-then-freeze order.
3. Change nothing else: no assertion, no marker, and no change to `server` or `frozen_catalog`.
4. Proof:
   - `--durations=0` on both files, before and after, with identical pass sets.
   - Diff `.tmp-tests/workflow-table.json` between a base run and a head run of the placement test. It must be byte-identical, which proves the shared discovery changed no row result.
   - The card's 20 paired hosted repeat trials. final.md says these were not run, and the flaky rule requires them. If workers cannot dispatch them, the coordinator must run them before merge.

---

## AG-C246f3: ACCEPT

File: tests/packs/rendering/test_timeline_route_integration.py. Kind: stale-test plus one retire.

The sources postdate the failing lines. In the full clone, the file was last changed by 590edc8cd (2026-10-19), and the affected functions date from 4177f5c56 (2026-10-14). The product changes and their dates:
- f289318eb (2026-10-27) added `raise ValueError("timeline visualization needs a client that can pin the published revision")`. Confirmed in `git show`; now at cli_visualize.py:114.
- bf900dc8d (2026-12-05 20:08, "Route visualize windows to the scan page...") removed `--context`, `--mode` and `--view` from the visualize parser (domain_timelines.py diff lines 40/49/58).
- 8432d07e8 (2026-12-05 20:11, "Reject unresolved visualize selectors") added the `--occurrence` / `--shot` / `--clip` / `--asset` refusal, now at cli_visualize.py:777-780.
- 2edfc629d (2026-12-06) removed the leftover help text and added `test_retired_paired_filmstrip_flags_are_not_public_cli_routes[--view|--mode|...]`.

All of these are deliberate product changes.

| # | Hunk (head) | Change | Ruling |
|---|---|---|---|
| 1 | :75-82 `_Client.open_bundle`, returning `base_parent.revision_id = revision_id or "head-1"`; wired at :29 | Gives the fake SDK client the capability product now requires | **LEGIT**. f289318eb requires this capability. It matches the fake's existing `head-1` and the `_PresentationClient.open_bundle` pattern already in the file (:129-142), which still overrides it. No kept test asserted the "needs a client that can pin" refusal; grep finds none in tests/. |
| 2 | :214-219 occurrence leg (flagged :189, 10->9 asserts) | `== 0` plus occurrence forwarded plus 2 navigation checks -> `== 2`, `"--occurrence is not supported yet; use --range START..END" in err`, and `client.visualize_inputs is None` | **LEGIT**. 8432d07e8 says this refusal is deliberate, and the card prescribes it. The new checks are strict: an exact exit code, the exact product message, and proof the SDK was never called. The show leg (:193-212) is kept whole, including `"--occurrence occ-b" in show_to_visualize`. The count drops by one only because the forwarded-route claims no longer exist. **Follow-up (product, not this card):** show still emits `visualize --occurrence` (astrid/packs/timeline/cli.py:1425), and parser help still advertises it (domain_timelines.py:1193). So this test now pins a navigation hint that visualize refuses. The function name "preserve one normalized occurrence target" no longer describes the test. Muse reported the conflict as the card asked. |
| 3 | :254-259 navigation `--at 4 --context 1` / `"--range 3..5"` -> `--at 4` / `"--range 119/30..121/30"` | Drops the retired flag and expects the no-context radius | **LEGIT**. `--context` was removed from the parser by bf900dc8d. The new value is computed from product code (cli.py:2316-2325, radius `1/fps`, fps 30 from the fake bundle: 4 ± 1/30). The `--frame` leg (:244-251) is unchanged. The explicit-context branch at cli.py:2320 can no longer be reached from the CLI. That is a dead-code note, not a lost assertion. |
| 4 | :287-289 / :296-307 forwards (flagged "timeout" :289/:296) | `--view overview` ... `--preset motion` -> `--preset overview`; expected `preset` `motion` -> `overview`; `+ "revision_id": "head-1"` | **LEGIT. The timeout flag is a false positive**: `--frame-budget 60` and `--window 2.5` are render options, and their values are unchanged. Only the second `--preset motion` was removed from that line. Since bf900dc8d, `_resolve_view` (cli_visualize.py:254-270) derives the view from the preset, so "contact view + motion preset" can no longer be expressed. `--preset overview` -> `view: contact` (:258). The comparison is still an exact dict equality, and it gains a key. Forwarding of the motion preset stays covered elsewhere: grammar `resolved("--at","7.2","--preset","motion") == ("motion","motion")` and tests/packs/timeline/test_cli_v3_sweep_log.py:255. |
| 5 | import :17 `ErrorObject` dropped; base :94-107 `_InputAwareClient` and base :319-360 `test_visualize_inputs_defaults_to_native_filmstrip_but_explicit_contact_rejects` deleted | Retire | **LEGIT** (citation needs an amendment, see below). The id is the one the card says to delete. The helper had no other user: head collects 20 tests cleanly, and no other test file imports this module. The covering refusal `test_retired_paired_filmstrip_flags_are_not_public_cli_routes[--mode]` passes (42 passed). The card's general "never delete a test named ...rejects" rule gives way to its explicit instruction. Also, the deleted "rejects" refusal ("render-free input mode supports only view=filmstrip") was produced by the test's own fake `_InputAwareClient`, never by product, so no product refusal loses coverage. Legs 1-3 (`--mode inputs`, `--hide output` -> filmstrip, `--mode inputs --view contact`) are retired routes. Leg 4 (plain visualize -> `mode == "auto"`, `view == "contact"`) is stale on mode: product now hard-codes `mode = "composed"` (cli_visualize.py:899). Its view claim is still covered by grammar `resolved() == ("contact", None)`. |

**Citation check (.cite and the prune row):**
- The `.cite` row says 2edfc629d "retires --view/--mode visualize flags". The flags were actually removed from the parser by **bf900dc8d (2026-12-05)**. 2edfc629d is the later commit that removed the help text and added the covering refusal test. Both postdate the test (590edc8cd, 2026-10-19), so the retirement stands.
- The prune row's `test_last_change` reads "f7efe996f 2026-12-12". That is an artifact of the shallow worktree. The correct value is **590edc8cd 2026-10-19**.

**Before merge, change only bookkeeping (no code change):**
1. In /root/ember/cards/AG-C246f3.cite and the final.md prune row, set `citation` to `bf900dc8d (2026-12-05, parser removes --mode/--view/--context) + 2edfc629d (2026-12-06, refusal test)`. Set `test_last_change` to `590edc8cd 2026-10-19`.
2. Open a follow-up product card for the show -> visualize `--occurrence` hint (cli.py:1425, domain_timelines.py:1193). It should cite 8432d07e8. When the hint is fixed, the occurrence test's show-leg `"--occurrence occ-b" in show_to_visualize` (:212) must be retargeted with it.
3. Optional, not blocking: keep a retargeted copy of deleted leg 4 in a kept test, asserting that plain `visualize` forwards `view == "contact"`. That would pin the default through `_cmd_visualize` rather than only through `_resolve_view`.
