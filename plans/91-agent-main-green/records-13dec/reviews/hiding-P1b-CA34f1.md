# HIDING review: AG-P1b, AG-WC-CA34f1

Base f7efe996f. Read-only review. Nothing was pushed, committed or edited. Probes and pytest runs used the AG-WC-CA34f1 venv, with basetemp and HOME in my scratchpad. No repo file was written.

Limits on the evidence: both worktrees are shallow (`git rev-parse --is-shallow-repository` = true), so `git log -1 -- <file>` only ever returns f7efe996f. Both workers put "f7efe996f 2026-12-12" in the `test_last_change` column. That is a shallow-clone artefact, not a real date. Where a date mattered, I compared old trees with `git show <commit>:<path>` instead.
- The objects for 30af70b47 (2026-10-29, "04_G17_HONEST_AVAILABILITY"), 353b0c74c (2026-11-05, "Retain training ownership after external video pack migration") and 24ace63b4 (2026-11-01) are present, and I read them.
- For AG-P1b I could not find the commit that physically removed iteration/youtube/moirae/fal/understanding/editorial/video_editing from astrid/packs, because history is unavailable. The citation used is D10 (config/astrid-beta-capabilities.json "Moved to poms_packs"), which the card allows. I checked each cited line.

## Summary

| Card | Verifier finding | Verdict |
|---|---|---|
| AG-P1b (9ae66a617) | assert-removed: test_canonical_aliases.py:30 (5->4), test_creator_entry_declarations.py:21 (6->4) | **PARTIAL**. Every removal is a legitimate D10 row drop, but two of them must be replaced with absence pins (same ruling as AG-B1f2) |
| AG-WC-CA34f1 (9385f7688) | none (verdict.json absent; result DONE) | **PARTIAL**. 12 of the 16 deletions are clean. The 4 resume tests exercise `_cmd_resume`, which is **not gated** and is still live, so they must be retargeted rather than deleted. Both refusal tests are unchanged |

---

## AG-P1b: PARTIAL

Kind: retired (D10). The diff touches only the 5 scoped test files (3 insertions, 132 deletions). There is no product, conftest, skip, xfail or baseline change.

D10 citations checked in config/astrid-beta-capabilities.json on f7efe996f. Each id shows `"evidence_reason": "Moved to poms_packs; install with \`astrid packs add <pack>\`..."`:
- editorial.transcribe ~:249-252
- fal.fal_foley ~:293 and fal.h3_video ~:308
- iteration.assemble ~:500, iteration.experiment_import ~:513, iteration.experiment_prepare ~:526
- moirae.moirae ~:744
- understanding.audio_understand ~:1105 and understanding.understand ~:1135
- video_editing.event_talks ~:1267 and video_editing.hype ~:1284
- youtube.youtube_audio ~:1361

`ls astrid/packs` at head holds none of these packs.

Probe at head:
- `build_agent_index(pack_id="fal")` returns `None`.
- `"editorial.transcribe" in load_default_registry().as_mapping()` is False, and `vibecomfy.run` is True.
- `astrid.get_capability(<moved id>)` raises `CapabilityNotFoundError unknown executor ...`.

pytest -rA on head for test_live_capability_discovery_fix.py, test_creator_entry_declarations.py and test_canonical_aliases.py::...::test_executor_api_uses_canonical_implementation: 5 passed.

| # | Location (base -> head) | Change | Ruling |
|---|---|---|---|
| 1 | test_canonical_aliases.py base :36 (flagged :30) | `self.assertIn("editorial.transcribe", registry.as_mapping())` deleted | **LEGIT** as a retirement (D10 editorial.transcribe ~:252). The test's subject (canonical ExecutorDefinition/Registry modules plus a loaded registry) is still checked by :31-32, :36 (`vibecomfy.run`) and :37. **But** the move is now unpinned. By the AG-B1f2 ruling, a cited deletion inside a kept function has to become an absence assertion so the D10 decision stays under test and the assertion count does not drop. |
| 2 | test_creator_entry_declarations.py base :35-38 | `"fal"` entry removed from `expected` (loop rows) | **LEGIT**. This is a D10 row drop (fal ~:293/:308). The vibecomfy and wan2gp rows and all 4 loop assertions are unchanged. |
| 3 | test_creator_entry_declarations.py base :48-50 (flagged :21) | `fal = build_agent_index("fal")` and its two purpose / do_not_use_for asserts deleted | **LEGIT** as a retirement: they checked the text of a manifest that has left the tree. The "fal is never an automatic default" policy is still visible in-tree as `execution` required: True in generation/pack.yaml:114-116. That is a different subject and was never asserted here. **But** as with #1, nothing now pins that fal is no longer an in-tree pack. |
| 4 | test_creator_entry_declarations.py base :57, :80 | fal dropped from `declared` and from the validation tuple | **LEGIT** (D10 row drop; the in-tree packs are unchanged) |
| 5 | test_portfolio_parity.py :41-47, :55-59, base :194-195 | iteration, youtube and moirae dropped from PORTFOLIO_PACK_IDS and REPRESENTATIVE_EXECUTORS; dead `if executor_id == "youtube.youtube_audio"` input branch removed | **LEGIT**. This is a parametrization row drop with a D10 comment, and the removed branch could only run for youtube. The 4 rows test_pack_manifest_v3_compliant[rendering/training/vibecomfy/runpod] stay red under AG-B9, as the card requires. |
| 6 | test_zero_shim_lane_c.py base :35-45 `test_iteration_does_not_write_run_sidecars` deleted | Both parameter rows read files under astrid/packs/iteration/ | **LEGIT** (D10 iteration.experiment_import ~:513 and experiment_prepare ~:526). The function had no other rows. |
| 7 | test_live_capability_discovery_fix.py: `test_networked_understanding_describes_credentials_and_outputs`, `test_understand_dry_run_validates_mode_and_selected_modality`, `test_networked_transcribe_sdk_dispatch_does_not_trip_orchestrator_guard` deleted | Each one calls only understanding.* or editorial.transcribe | **LEGIT** (D10 ~:1105, ~:1135, ~:252). The subjects are the moved executors themselves, not a generic behaviour with a moved sample. Generic networked-safety projection is still covered in-tree (tests/test_capability_handle.py:284-288, tests/test_provider_manifest_readiness.py). |
| 8 | same file: `test_hype_inputs_are_typed_and_preserved_in_command` deleted | Its second block (`video_editing.event_talks` with kind="orchestrator" raises "registered as executor; retry with kind='executor'") tests generic SDK kind recovery | **LEGIT**. That generic behaviour is covered by the kept `test_lookup_errors_offer_bounded_id_and_kind_recovery` :17-21 (`generation.generate_image` with kind="orchestrator", same match string), which PASSED at head. The unknown-id refusal a user gets for any moved id is covered by the kept :23-31 far-id branch. |

None of the changes is TRUE-HIDING. Two are incomplete retirements (#1, #3).

**Retry must** (no other change):
1. tests/test_canonical_aliases.py head :35 (where base :36 was): add `self.assertNotIn("editorial.transcribe", registry.as_mapping())` with a comment citing `config/astrid-beta-capabilities.json` editorial.transcribe "Moved to poms_packs" (D10). This keeps the method at 5 assertions.
2. tests/test_creator_entry_declarations.py head :43, after the loop: add `assert build_agent_index(pack_id="fal") is None` with a comment citing D10 fal.fal_foley/fal.h3_video "Moved to poms_packs". I confirmed it returns None at head.
3. Fix the TSV `test_last_change` column for all 25 rows. Write "unavailable (shallow clone)" instead of "f7efe996f 2026-12-12".

Follow-ups, not blocking:
- The SDK's refusal for a moved id is generic ("no close catalog match", or a misleading "nearest matches: executor:rendering.render" for `video_editing.hype`). It never surfaces D10's "install with `astrid packs add <pack>`". This is a product gap that deserves a card. If it is fixed, add a refusal test per moved id.
- generation/pack.yaml:42-44 `do_not_use_for` still points users at the video_editing, editorial, foley, fal and media packs, none of which are in-tree any more.

---

## AG-WC-CA34f1: PARTIAL

Kind: retired. Head 9385f7688 (result.json commit 9385f76887c0, attempt 1, status DONE). runs/AG-WC-CA34f1/a1 has no verdict.json, so the verifier verdict is unknown. The diff touches exactly the 6 scoped paths (16 insertions, 612 deletions). There is no product .py, pack.yaml, conftest, skip, xfail or monkeypatch of `require_action_available`.

### Citation check
- 30af70b47 (2026-10-29) adds `require_action_available("training.checkpoint_review_sampler")` as the first line of `_cmd_run` (run.py) and of `generate_review_samples` (review.py). It also adds an availability.json entry (available false, public_action training.training_run). In test_training_run_ai_toolkit_support.py it **replaces** `test_review_downloads_mp4s_and_writes_local_html_with_configurable_text` with `test_review_html_writer_uses_configurable_text_and_local_media_names`, and adds the two refusal tests.
- 353b0c74c (2026-11-05) re-declares the same block in astrid/packs/training/pack.yaml (head :48-53: `available: false`, `public_action: training.training_run`, `code: generation_action_unavailable`).
- Gate placement at head: run.py:109 is the first line of `_cmd_run`. **`_cmd_resume` (run.py:197-224) and `_resume_register_checkpoint` (:227-293) have no gate.** I found no host-level gate either: there is no `public_action` consumer in astrid/**.py, and availability.py:71 is reached only from the two call sites above.
- The tests predate the gate. `git diff 30af70b47 f7efe996f` is empty for test_training_run_seinfeld_parity.py, training_run/test_runtime_state_resume.py, training_run/test_seinfeld_parity.py and training_run/conftest.py. test_training_run_support.py differs only by the 2-line `delenv` in the main_dry_run test (24ace63b4, 2026-11-01). The one exception is the ai_toolkit test (row 1 below), which 30af70b47 removed and a later merge re-added verbatim ("Parent coverage retained during the Release-1 + Timeline merge"). That re-add is a merge artefact, not a product change.

### Refusal tests
`test_checkpoint_review_sampler_is_declared_unavailable_before_remote_work` (head :118) and `test_training_public_action_refuses_before_loading_config_or_provisioning` (head :142) are **unchanged**. The only hunk in that file starts after :179. Both PASSED at head. The full -rA run of the five files plus tests/packs/builtin/training_run/ gave 31 passed and collected cleanly.

### Per deleted test (base lines)

| # | Test | What it drives / checks | Ruling |
|---|---|---|---|
| 1 | ai_toolkit_support :183-206 `test_review_downloads_mp4s_and_writes_local_html_with_configurable_text` | `generate_review_samples` (gated at review.py:59) | **LEGIT**. 30af70b47 itself deleted this exact test. The HTML assertions survive in kept :97, and ssh-key hygiene survives in kept :174. |
| 2 | test_training_run_seinfeld_parity :151-200 `..._dry_run_emits_equivalent_ai_toolkit_config` | `main([... --dry-run])` -> `_cmd_run` (gated) | **LEGIT**. Example-config parity stays in kept :120. Trainer-config generation is covered by kept training_run/test_config_manifest_trainer.py:78. |
| 3 | test_training_run_seinfeld_parity :202-239 `..._live_pause_and_resume_registration_metadata` | live `_cmd_run` (gated), then resume | **LEGIT**, but only because the resume half is covered by retry item 2 (Seinfeld-specific values come from the gated live run). |
| 4 | support :254-284 `test_training_run_main_dry_run_writes_state_and_live_preflight_fails_before_state` | dry-run state; live without confirm -> 2 | **LEGIT**. Dry-run is gated. Secret and budget preflight are covered by kept :119, :208, :234. "Live refuses before state" is covered more strictly by refusal :142. |
| 5 | support :287-344 `..._dry_run_and_smoke_write_local_plan_artifacts_without_backend_calls` | dry-run and smoke via `_cmd_run` | **LEGIT** (gated) |
| 6 | support :446-476 `..._live_mocked_pauses_at_review_gate_without_teardown` | live run up to the review gate | **LEGIT**. The review gate is the retired sampler. |
| 7 | support :478-501 `..._live_training_failure_preserves_pod_for_recovery` | `_run_live_training` failure path | **LEGIT** (reachable only through gated `_cmd_run`). The recoverability state writer is still covered by kept :398. |
| 8 | support :503-525 `..._live_missing_handle_path_writes_recoverable_state_without_teardown` | same | **LEGIT** |
| 9 | support :527-556 `test_training_run_resume_registers_checkpoint_before_teardown` | Setup is a gated live run. **Subject is `_cmd_resume`**: pull, register, teardown, and the REGISTERED state | **NOT RETIRED BY THE CITATION**. 30af70b47 does not gate resume. The register-then-teardown ordering protects a paid pod and still ships. The retired path is only the *setup* input, so the card's own rule applies: "subject is current behaviour, the removed thing is only a sample input -> retarget". |
| 10 | support :558-580 `test_training_run_resume_skip_teardown_keeps_recovery_guard` | same, with `--skip-teardown` | **NOT RETIRED**. Retarget it (see 9). |
| 11 | support :582-603 `test_training_run_resume_requires_paused_state_and_valid_checkpoint` | **resume refusals**: non-PAUSED state -> 2; invalid `--pick` -> 2 with no pull or teardown | **TRUE-HIDING (live refusal deleted)**. Probe at head: a state written with `make_initial_state` / `write_last_run_state` (status "initialized"), then `main(["resume","--out",d,"--pick","final","--json"])`, returns **rc 2** with "resume requires a PAUSED training run at the checkpoint review gate". A user can still reach this path today: main() routes `resume` to the ungated `_cmd_resume` (run.py:72-74), and base STAGE.md documented it as an SDK `orchestrator_args=('resume', ...)` call. No other test asserts it (grep for "resume requires" or `"resume"` in tests/packs/builtin finds nothing else). The card says: "if a user can still reach the old path today, keep or add a test that asserts the refusal". |
| 12 | runtime_state_resume :14-39 `test_dry_run_writes_plan_without_network_gpu_or_runpod_calls` | dry-run via `_cmd_run` | **LEGIT** (gated) |
| 13 | runtime_state_resume :41-66 `test_live_missing_handle_path_records_recoverable_failure_without_teardown` | live | **LEGIT** (gated) |
| 14 | runtime_state_resume :68-95 `test_live_training_failure_preserves_pod_for_checkpoint_recovery` | live | **LEGIT** (gated) |
| 15 | runtime_state_resume :97-124 `test_resume_pulls_checkpoint_and_registers_before_teardown` | Setup is a gated live run. Subject is resume event ordering `events[-2:] == ["pull","teardown"]` | **NOT RETIRED**. Retarget it. It is the only assertion of pull-before-teardown *ordering*; #9 counts calls but does not order them. |
| 16 | training_run/test_seinfeld_parity :17-45 `test_seinfeld_example_dry_run_uses_config_not_generic_literals` | dry-run via `_cmd_run` | **LEGIT** (gated). Generic-literal absence is covered by kept test_config_manifest_trainer.py:78. |

### STAGE.md
- Dry Run (head :12-18), Smoke (:20-24) and Live Run (:33-38) are accurate. `_cmd_run` refuses with `generation_action_unavailable` before loading config, as refusal :142 proves.
- Resume (:40-45) is accurate about *new* runs. "Do not run resume" is wrong for a run directory that is already PAUSED. Resume works there and is the only documented way to register and tear down that pod.
- The other untouched text (intro :3-6, Seinfeld :28-31, Outputs :47-54) still describes the full flow. The card said "no other doc edits", so I am not blocking on it.

**Retry must:**
1. tests/packs/builtin/test_training_run_support.py: restore `test_training_run_resume_requires_paused_state_and_valid_checkpoint` (base :582-603). Replace **only the setup**, and keep every resume assertion.
   - Change the `assert training_run_main([... "--dry-run" ...]) == 0` line (base :591) to a non-PAUSED state written through the public state API: `write_last_run_state(dry_dir, make_initial_state(run_dir=dry_dir, config_path=dry_config, mode="dry-run"))`. Both functions are already imported at head :29/:33 and used by kept :398.
   - Keep `assert training_run_main(["resume", "--out", str(dry_dir), "--pick", "final", "--json"]) == 2`.
   - For the invalid-pick half, write a PAUSED/`review_ready` state the same way as item 2 below. Keep base :600-603 exactly (`== 2`, `pull_calls` count unchanged, `teardown_calls` count unchanged).
2. Restore `test_training_run_resume_registers_checkpoint_before_teardown` (base :527-556), `test_training_run_resume_skip_teardown_keeps_recovery_guard` (base :558-580) and training_run/test_runtime_state_resume.py `test_resume_pulls_checkpoint_and_registers_before_teardown` (base :97-124, with its imports).
   - In each one, replace only the `training_run_main([... "--confirm-spend" ...]) == 0` setup line with a PAUSED/`review_ready` state written via `write_last_run_state`. That state needs `pod.id`, `pod.handle_path` (a real handle file), `artifacts.checkpoint_manifest_path` (a real checkpoint_manifest.json listing `final` -> `/workspace/output/demo-final.safetensors` and step 100), `config_path` from the existing `_training_config` / `training_config` helpers, and `recoverability.teardown_guard.required: True`.
   - Use the kept `MockLiveCompute` / `MockLiveRemote` (head :292/:317) and the `backend_factory` fixture as before. Set the baselines (`live_pull_count`, `live_events`) to the pre-resume values (0 / []).
   - Every assertion on the resume result stays as at base.
   - Do not stub or monkeypatch `require_action_available`, the availability declaration or pack.yaml. This is the persisted on-disk format resume consumes, not a bypass of the gate. Resume never calls the sampler.
3. Keep the other 12 deletions (#1-8 except the resume half of #3, and #12-14, #16) and the head Dry Run, Smoke and Live Run text in STAGE.md.
4. STAGE.md :40-45: say that new runs cannot reach the checkpoint-review gate while `training.training_run` refuses with `generation_action_unavailable`. Say that resume only continues a run directory already PAUSED at that gate, and refuses any other state (exit 2, "resume requires a PAUSED training run at the checkpoint review gate"). Remove "Do not run resume".
5. Fix the TSV: write `test_last_change` = "≤ 2026-10-29 (content identical at 30af70b47; delenv added 24ace63b4 2026-11-01); git log unavailable, shallow clone". Mark rows 9, 10, 11 and 15 `verdict=keep (retargeted, stale-test: setup only)`, `user_reachable=yes: main(['resume', ...]) -> _cmd_resume, ungated`, and `refusal_test=` the restored #11.

**Escalate (owner, outside this card):**
- (a) Should `_cmd_resume` be gated too, or removed along with the gated dry-run/live code (the card's own owner question)? If the owner gates resume in a product commit, #9, #10 and #15 may then be retired by citing that commit. #11 must then become a refusal test for the new gate, not be deleted.
- (b) Pre-existing hiding not introduced by this card: the kept `test_training_run_dry_run_rejects_estimated_cost_above_budget_before_artifacts` (head :254) now passes only because of the gate. It asserts `rc == 2` and that no artifacts exist, which the gate also produces, so it no longer reaches the budget check. It needs its own card: either retire it citing 30af70b47, or have it assert the budget error text.
- (c) The `recovery_command` at run.py:94 tells users to rerun with `--dry-run`, which itself refuses. Seen in the probe output: "fix: python3 -m ...training_run.run --config <config> --dry-run". That is a product follow-up.
