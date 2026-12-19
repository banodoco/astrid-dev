# Tasks — Agent main green

[Plan](plan.md) · [Inputs](inputs.md)

Release 18, current state. The [agent-green lane brief](../../releases/18/briefs/agent-green.md) holds the phases, routes and limits; this file holds the cards. Ids and counts come from Phase 0's sealed measurement on `f7efe996` ([evidence](evidence/release-18-f7efe996/README.md)): 1,930 (job family, id) pairs in [agent-ceiling.tsv](evidence/release-18-f7efe996/agent-ceiling.tsv), and each Wave A, B and prune card's ids in [cards/](evidence/release-18-f7efe996/cards/). The live queue and every step on the ladder are on the lane board, [#4418](https://github.com/banodoco/astrid-dev/issues/4418).

**Task ids:** `R18-0` for the Release 18 records and Phase 0, `AG-<n>` for the gate and the end, `AG-P1` and `AG-P2` (the prune pass), `AG-A<n>` (Wave A, the large causes), `AG-B<n>` (Wave B, the middle) and `AG-C<n>` (Wave C, one per file in [wave-c-cards.md](evidence/release-18-f7efe996/wave-c-cards.md)). A split card adds a letter to its parent (`AG-A7a`). A read-only diagnosis card ends in `d` or names its cause (`AG-B1d1`, `AG-A7w`, `AG-WC-CA21`); `AG-WC-*` cards take ids from Wave C files. Plan 39 row ids are kept in brackets.

**Base and landing:** astrid-agent `release/18/main` = `release/18/plan-91` = `f7efe996` (Release 17's Agent head; the plan branch was cut on 13 Dec). Each card works on `task/91/<card>` from `release/18/plan-91` and merges into it. The plan branch lands in `release/18/main` once the Release 18 Lead posts a landing DECISION for that range on [#4341](https://github.com/banodoco/astrid-dev/issues/4341), never into `release/17/*`. When `release/18/main` or `release/17/main` moves, the orchestrator merges it forward and re-measures the files that changed. `release/16/plan-91` (`514499de`) and draft astrid-agent#618 are kept, not built on. No card stacks on another plan's branch: the [held-file list](#free-and-held) settles overlaps.

**Roles:** the orchestrator (`agent-green-orchestrator`) holds the manager role. It dispatches, merges, edits the ceiling, splits and re-routes cards, and requests reviews. Every duty these records or the linked pages give "the manager" is the orchestrator's. Each batch gets a fresh, independent, read-only Opus review for hiding.

**The ladder** (Lead ruling 3): every card starts on `N` (Muse Ember 1.1). It moves to `X` (GLM-5.4 through `scripts/glm_runner.py`) after two failed `N` attempts, or on a written reason on the card. It moves to `S` (a fresh Opus subagent) after one failed `X` attempt, then to the Lead and the owner. Each step is posted on board #4418 with its reason. No Muse attempt starts after 16 Dec 2026 07:14 UTC; from then `X` is the first rung. A `HIDING:*` attempt is discarded, never escalated.

**Write early, merge late** (Lead ruling 1): cards are written and proved locally now. Nothing merges into `release/18/plan-91` until AG-1's gate passes for that range; each card then re-runs its proof on the joined tree.

**RS1 is split** (Lead ruling 2): Wave C rows that touch neither the clip-data decision (D13, AG-A8) nor the frame-rate contract (D8, AG-A9) get their verdict first. Rows that touch them may be written now, but merge only after their own RS1 verdict. The split adds no review round.

**Critical path:** R18-0 → the `ci.yml` split agreed with Release 17 core on [#2686](https://github.com/banodoco/astrid-dev/issues/2686) → AG-1 → the first batch merges → RS1 (the gate, then AG-A8 and AG-A9) → Wave C → Release 17's freeze → the held cards → AG-2, AG-10 → R.

**Workers:** 4 at once, up to 6 when the board shows memory and disk headroom (Lead ruling 6). One card per worker and one writer per file. A held card waits for its exit; it is never split to dodge the hold.

**Test inventory:** at `f7efe996`, CI has 1,086 (job, id) rows in 259 files and Lanes 844 in 132 files. The prune pass owns 118, Wave A 993, Wave B 387, and Wave C 432 in 225 files. The green workflows' tests must stay green. A card's proof runs only its own files.

## Gate decisions in force

- **13 Dec 2026, AG-1 merged** into astrid-agent `release/18/plan-91` at `92c6e5335`, with hosted proof CI 49066581873 and Lanes 49066584122. That gate PASS needed one re-run each of two runner flakes, since diagnosed and filed as #4532 and #4533.
- **13 Dec 2026, time-boxed moving group `darwin-render-custody`.** Ruled by release-18-lead DECISION (b) ([#4341 7670892715](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7670892715)) and approved by the owner. Merged with AG-1c at astrid-agent `release/18/plan-91` `e8f3eba37`.
  - **Scope:** exactly two darwin native ids, `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` and `tests/packs/test_text_card_render.py::TextCardRenderTest::test_text_card_render_smoke`, and only with the message `render service failed: candidate reconciliation budget ran out`. Any other message fails the gate, and the hyperframes id is not included.
  - **Cause:** #4532, custody lock contention, owned by Release 17 core as a Plan 38 card.
  - **Expiry:** the first of three events. The Plan 38 card landing or the Release 17 freeze each mean removing the rows; 2026-12-16T23:59Z is automatic through the expiry column. AG-1c makes an expired member a new failure even when its id is on the ceiling.
  - **Reporting:** each gate result lists each match, and the hourly STATUS counts them.

## How work is proved

CI on a pull request into a `release/*/main` branch runs only fast checks, unit shard 1 and boundary. Pushes to the plan branch start nothing, and Lanes has no pull-request trigger. Proof therefore runs in three places:

1. **Locally, with the lane tools** ([tools/README.md](tools/README.md)). `tools/new_worktree.sh` gives the card a worktree on `task/91/<card>`. `tools/muse_card.py` runs one `N` attempt and commits locally; it pushes nothing. `tools/verify_card.py` runs the card's ids on base and head with `-v -rA` (never `-q`, which drops failed subtests), adds the Lanes marker `-m "integration and not opt_in and not app_checkout"` with `--job lanes`, and returns one code. The orchestrator acts on the code alone (below).
2. **A hosted card run,** once AG-1 adds the `workflow_dispatch` inputs `tests` and `repeat`. It covers anything that needs CI's inputs (Node, esbuild, Remotion, ComfyUI, Pinokio, historical git objects, macOS) and every flaky trial. Until then such cards are written and parked.
3. **The batch run.** After up to five accepted cards, with the CI slot free and no Release 17 landing or qualification run queued, the orchestrator dispatches full CI and Lanes on `release/18/plan-91` and compares them with the ceiling by (job family, id). A new or missing id fails the batch; NO-RESULT is never a pass. Green: merge, review, ratchet. New red: revert the batch's cards one at a time, newest first.

| Verifier code | Next step |
| --- | --- |
| `PASS` | Queue for the batch and the Opus hiding review |
| `STILL_RED`, `NEW_FAILURE` | Next attempt on the same rung, then up a rung |
| `HIDING:<kind>`, `OUT_OF_SCOPE`, `CEILING_TOUCHED`, `DELETION_UNCITED` | Discard the attempt; next rung from a clean branch |
| `NOT_RED_ON_BASE` | Take the ids off the card; they leave the ceiling only after a hosted pass |
| `ENV_NEEDS_HOSTED` | Park for the next hosted batch |
| `FLAKY_NOT_20_OF_20` | `X`, with 20 hosted repeats |
| `ERROR` | Rerun once, then ask the Lead |

**The ceiling is a ratchet only the orchestrator edits.** Cards never touch it. Phase 0 sealed it. An id leaves it only after passing in a hosted batch run, or, for a D5 deletion, after the batch shows it absent and its covering test passing.

## Triage rules

Every Wave A, B and C card follows these, in order. They turn "fix the long tail" into steps a worker can't get wrong.

0. **Prune before fixing.** If any of the card's IDs is in [prune-candidates.md](evidence/release-15-b324d7c1/prune-candidates.md), use the prune pass's verdict for it: a retired or redundant ID is deleted by AG-P1 or AG-P2, not fixed. Only a kept ID is the card's to fix. A card that meets a test of retired behaviour the prune pass missed retires it under the same rule, with its citation.
1. **Reproduce first.** Run the card's IDs on the plan branch head. An ID that passes is reported, and it leaves the card only when it passes in a hosted run (proof 2 or 3). An ID that fails differently gets its new first-failure boundary recorded before anything changes.
2. **Name the kind, with evidence.** Exactly one per cause:
   - **env:** CI or the test setup doesn't provide an input the test asks for;
   - **stale-test:** the behaviour changed on purpose and the test wasn't updated;
   - **retired:** the test exercises something deliberately removed;
   - **redundant:** another passing test already covers the same behaviour;
   - **product-bug:** the product is wrong;
   - **flaky:** the outcome depends on timing or load;
   - **unknown:** none of the above, yet.
3. **Fix by kind:**

   | Kind | Allowed fix | Required proof |
   | --- | --- | --- |
   | env | Provide the real input in CI or the test setup: the pinned tool, the real checkout, the real object. Never a stub path, a default inside the test, or a skip when it's missing. | Hosted run: the IDs pass; with the input removed, the test still refuses with its own message. |
   | stale-test | Update the expectation. The card quotes a source that **states the new behaviour and postdates the test's last change**: a PR, a plan task, a release-brief line, or the contract file and its rule. A squash-merge commit alone doesn't count (`fb730f78`, `998ca937` and `6564b580` each touch about 4,000 files). With no such source, the kind is unknown. | The IDs pass; the card quotes the source. |
   | retired | Under [D5](inputs.md#owner-decisions): delete the test, citing the retiring change (a commit, PR, plan task, brief line, or a record such as `config/astrid-beta-capabilities.json`) or D5's support line. Only current behaviour, and updating from the previous published release, is supported: older formats, older install boundaries, historical commits and moved packs are retired. Where a user could still reach the old path today (an API route, a command, a file the App opens), a test must assert that it refuses, as with `410 retired_route`. | The deleted IDs are listed with their citation; any refusal test passes; an `X` reviewer has read the list. |
   | redundant | Under D5: delete the test, naming the passing test ID that covers the same behaviour, and say what both assert. | The deleted IDs are listed with their covering IDs; the covering tests pass; an `X` reviewer has read the list. |
   | product-bug | Fix the product if it takes a day or less, with the failing test as proof. Otherwise, under [D6](inputs.md#owner-decisions), an `X` check confirms the test shows a real defect. The card then files an issue, the owner accepts the ceiling entry when it is filed, and the IDs stay visibly red. | The IDs pass, or the issue link and the owner's acceptance are on the ceiling entry. |
   | flaky | 20 paired trials before and after, through the hosted `repeat` input. Never widen a deadline, add a retry or raise a timeout in product code to pass; a change to a product deadline is [D14](inputs.md#owner-decisions). | 20/20 after; the base's rate is recorded. |
   | unknown | Two hours of diagnosis at most. Then treat it as a suspected product bug, and re-route an `N` card to `X`. | The diagnosis notes, then the rule for the kind it becomes. |

4. **No other change.** A card changes only its scope. Nothing is added to a skip list, a deselect list or a baseline that only grows. Cards don't edit the ceiling.
5. **Prove by ID.** The card's IDs flip from red to green. `env/baseline-diff.py` on base and head shows no new failure in the card's files or in any file that imports the changed code ([Release 14 ruling 13](../../releases/14/run.md)).
6. **Stop at twice the size.** A card that has taken twice its size stops and reports. The manager splits or re-routes it: `N` to `X` for coupled reasoning, and `X` to `S`, or to the owner, for a contract decision.

## Task index

Sizes are engineering days. Clusters (`ci:C<n>`, `lanes:C<n>`) and card ownership are Phase 0's at `f7efe996` ([assignment.json](evidence/release-18-f7efe996/assignment.json)); a parent row's ids are its `cards/<card>.tsv` there. A split card's ids are a subset of its parent's or of named Wave C files, listed in its card file when dispatched. Line numbers are at `f7efe996`; re-check them at dispatch. Whether a card is free or held is in [Free and held](#free-and-held).

### Phase 0: records and measurement

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| R18-0 Release 18 records and Phase 0: cut `release/18/plan-91`, re-measure every CI and Lanes job on `f7efe996`, seal the ceiling, refresh the causes and waves, mark each card free or held, and rewrite these records to Release 18. 0.5 | S | the owner's launch go | astrid-dev `plans/91-agent-main-green/` | Every test job read to its result line, ids equal to each line; `run prepare 91` parses the records | [x] 13 Dec: branch cut at `f7efe996`; Phase 0 sealed 1,930 ids ([evidence](evidence/release-18-f7efe996/README.md), PR #4421); records rewritten |
| AG-0 The first cut and re-measure, at `514499de`, with the cancellation trace. 1 | N | — | astrid-dev `plans/91-agent-main-green/evidence/` | ID totals equal each job's result line | [x] 24 Nov ([evidence](evidence/release-15-514499de/README.md)); superseded by R18-0 |

### Phase 1: the gate, the prune pass and Wave A

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AG-1 The gate, by reuse. Add `workflow_dispatch` inputs `tests` and `repeat` to `ci.yml` and `lanes.yml`, and `-rA` to the `installed wheel` step (`lanes.yml:515`) and the last Windows step. Compare a full run with the ceiling by (job family, id) using `env/baseline-diff.py` (AG-1d), with missing ids blocking and moving groups gated on their group and message. The orchestrator commits Phase 0's ceiling as `ci/agent-ceiling.tsv`. #618's comparator and ceiling are retired. 3 | X | R18-0; the `ci.yml` split on #2686 | astrid-agent `.github/workflows/ci.yml`, `.github/workflows/lanes.yml` (the `on:` blocks, test selection and `-rA` only), `ci/agent-ceiling.tsv` (the orchestrator's commit) | Injected failures: an unchanged tree passes; a commit that turns one passing test red fails; one that loses an id fails; a cancelled shard fails; a `tests` dispatch runs only the named files | [x] merged 13 Dec at `92c6e5335` (gate PASS; see Gate decisions) |
| AG-1d The comparator closes Phase 0's four gaps: a final line inside a captured block is a nested run; each run's ids are checked against its result line; it is called once per job family; and it reads the ceiling as a side, so reintroduced red blocks. The `missing` bucket blocks. 1 | N | R18-0 | astrid-dev `env/baseline-diff.py` | Phase 0's logs give 1,930 ids and exit 0; a phantom inner-run id, a silent zero-id step and a reintroduced ceiling id each fail | [ ] holder: agent-green-AG-1d-e1 |
| AG-2 Create astrid-dev `ci/required-checks.json` with the Agent's entries (D4), in the schema Plan 39 will share: on pull requests `fast checks`, `unit` and `boundary`; for the release, the batch comparison. 0.5 | N | AG-1 | astrid-dev `ci/required-checks.json` | Every name matches a check GitHub shows, including `release wheel / Python 3.11` and `release wheel / Python 3.12` | [ ] holder: agent-green-AG-2-e1 |
| AG-P1 The prune pass, CI: sort every `ci:` row of [prune-candidates.md](evidence/release-18-f7efe996/prune-candidates.md) (399 candidates in both workflows) into retire, redundant or keep under D5. About two-thirds are false leads; a row picked by test name alone is usually wrong. `pod_bootstrap` is ported, not deleted (AG-P1f), and the Windows installer-lock tests are current behaviour and kept. Split into AG-P1a to AG-P1f; the installer part waits for Plan 09. 68 ids in 21 files. 3 | X | R18-0 | astrid-agent the `ci:` candidate files (test deletions only; no product code) | For each deletion, the citation or the covering test's id and a passing run of it; any refusal test passes. The card's 68 ids are in 21 files, and a hosted run of them is the proof: `tests/scripts/test_pod_bootstrap.py`, `tests/test_installer_acl.py`, `tests/packs/timeline/test_cli_status_publish.py`, `tests/packs/test_portfolio_parity.py`, `tests/test_canonical_aliases.py`, `tests/test_live_capability_discovery_fix.py`, `tests/packs/builtin/test_training_run_support.py`, `tests/packs/rendering/test_timeline_route_integration.py`, `tests/stage1/test_zero_shim_lane_c.py`, `tests/core/rendering/test_remotion_runtime.py`, `tests/packs/rendering/test_scene_source_carry.py`, `tests/scripts/test_claim_runpod_5090_backup.py`, `tests/scripts/test_pod_h3_install.py`, `tests/stage1/test_asset_cache_retired_luna.py`, `tests/stage1/test_final_render_authority_luna.py`, `tests/stage1/test_kernel_admission_runtime.py`, `tests/stage1/test_thread_authority_cutover.py`, `tests/stage1/test_zero_shim_execution_pack_deletion.py`, `tests/stage1/test_zero_shim_timeline_cutover_luna.py`, `tests/test_creator_entry_declarations.py`, `tests/test_skills_selected_composition.py` | [ ] split |
| AG-P1a Drop the moved rows from the `CORE_PACKS` and parser-choice tables under D10, so the shipped rows run (CA06; 33 ids from AG-C1 and AG-C2). 0.25 | N | R18-0 | astrid-agent `tests/packs/test_pack_run_cli_choices.py`, `tests/packs/test_pack_migration_m4_shells.py` | Deletion list with its D10 citation, read by an `X` reviewer; `tests/packs/test_pack_run_cli_choices.py` and `tests/packs/test_pack_migration_m4_shells.py` pass | [ ] written 13 Dec: 32 rows retired, 1 residual split off; merges after AG-1 |
| AG-P1b Retire the tests of executors moved to poms_packs, or drop their rows, under D10 (CA06; 25 ids). 0.5 | N | R18-0 | astrid-agent `tests/packs/test_portfolio_parity.py`, `tests/test_live_capability_discovery_fix.py`, `tests/test_creator_entry_declarations.py`, `tests/stage1/test_zero_shim_lane_c.py`, `tests/test_canonical_aliases.py` | As AG-P1a | [ ] holder: agent-green-AG-P1b-e1 |
| AG-P1c Retire the `astrid timelines publish` tests, citing the commit that removed the verb, or report that none exists (CA11; 7 ids). 0.25 | N | R18-0 | astrid-agent `tests/packs/timeline/test_cli_status_publish.py` | As AG-P1a | [ ] holder: agent-green-AG-P1c-e1 |
| AG-P1d Retarget the six stage1 guard tests that read a moved directory only as a sample to an in-tree one, or retire them with a citation (CA06; 6 ids). 0.5 | X: each test needs a retarget or retire judgement | R18-0 | astrid-agent `tests/stage1/test_asset_cache_retired_luna.py`, `tests/stage1/test_final_render_authority_luna.py`, `tests/stage1/test_kernel_admission_runtime.py`, `tests/stage1/test_thread_authority_cutover.py`, `tests/stage1/test_zero_shim_execution_pack_deletion.py`, `tests/stage1/test_zero_shim_timeline_cutover_luna.py` | As AG-P1a | [ ] |
| AG-P1e Retire the tests of removed SDK helpers (`retime`, `retime_with_ripple`, `promote_approved_authoring_candidate`), citing the removing commit, or retarget them (CA23; 4 ids). 0.25 | N | R18-0 | astrid-agent `tests/test_timeline_editing_helpers.py`, `tests/timeline/test_authoring_bundle.py` | As AG-P1a, over `tests/test_timeline_editing_helpers.py` and `tests/timeline/test_authoring_bundle.py` | [ ] |
| AG-P1f Port the `pod_bootstrap` tests to the shipped payload in `astrid/packs/runpod/pod_bootstrap.py` (CA05; 22 ids). 0.5 | N | R18-0 | astrid-agent `tests/scripts/test_pod_bootstrap.py` | The ids in `tests/scripts/test_pod_bootstrap.py` pass against the shipped payload | [ ] |
| AG-P2 The prune pass, Lanes: the same for every `lanes:` row. 50 ids in 4 files. Split into AG-P2a and AG-P2b. 2.5 | X | R18-0 | astrid-agent the `lanes:` candidate files (test deletions only; no product code) | As AG-P1, over the card's 4 files: `tests/editing_conformance/test_authenticated_legacy_restore.py`, `tests/editing_conformance/test_current_pair_reader.py`, `tests/test_onboarding_parity.py`, `tests/editing_conformance/test_m1_legacy_archive_read.py` | [ ] split |
| AG-P2a Delete the authentic legacy-archive tests under D12 and D5 (L05; 48 ids). 0.25 | N | R18-0 | astrid-agent `tests/editing_conformance/test_authenticated_legacy_restore.py`, `tests/editing_conformance/test_current_pair_reader.py`, `tests/editing_conformance/test_m1_legacy_archive_read.py`, `tests/sdk/test_timeline_checkout_history_runtime.py` | One cited row per deleted id, read by an `X` reviewer; the other tests in `tests/editing_conformance/test_authenticated_legacy_restore.py`, `tests/editing_conformance/test_current_pair_reader.py`, `tests/editing_conformance/test_m1_legacy_archive_read.py` and `tests/sdk/test_timeline_checkout_history_runtime.py` collect and pass | [ ] written 13 Dec; merges after AG-1 |
| AG-P2b Retire the onboarding-parity tests of `editorial.arrange` under D10 and retarget the schema test to an in-tree executor (L06; 6 ids). 0.25 | N | R18-0 | astrid-agent `tests/test_onboarding_parity.py` | As AG-P1a, over `tests/test_onboarding_parity.py` | [ ] |
| AG-A1 The unit shards and fast checks install the Runtime editable from its checkout, as `darwin native` does, in place of `scripts/ci_install_runtime.py`, so the `runtime_protocol` location tests reach their assertions (CA01; 227 ids in 25 files) [SF6d]. The 45 D40 custody ids still fail after it, because the pinned Runtime dropped a helper they patch: they go to Plan 38 under D3. 1 | N | R18-0; the `ci.yml` split on #2686; checked by hand (release-18-lead, 16 Dec 2026: AG-1 merged 13 Dec 2026 at astrid-agent 92c6e5335, the card that split held) | astrid-agent `.github/workflows/ci.yml` (the unit and fast-checks Runtime install steps), `scripts/worker-env/agent-setup.sh` | Hosted run of the card's files on base and head; `release wheel` stays installed from the archive. Its 182 ids outside Plan 38's 45 D40 custody ids are in `tests/sdk/test_timeline_editing_acceptance_runtime.py`, `tests/sdk/test_timeline_helper_capture.py`, `tests/sdk/test_timeline_clash_back_runtime.py`, `tests/sdk/test_timeline_helper_normalization.py`, `tests/sdk/test_timeline_restructure.py`, `tests/editing_conformance/test_timeline_clash_back_acceptance_runtime.py`, `tests/sdk/test_timeline_normal_publish.py`, `tests/sdk/test_timeline_restructure_guarded_runtime.py`, `tests/sdk/test_timeline_commit_wording_runtime.py`, `tests/sdk/test_timeline_revision_read_boundary.py`, `tests/sdk/test_timeline_session_pair.py`, `tests/editing_conformance/test_reviewed_list_runtime_v3.py`, `tests/sdk/test_timeline_retry.py`, `tests/sdk/test_shot_plan.py`, `tests/sdk/test_timeline_f2_refusal.py`, `tests/sdk/test_timeline_recheck_rerun_runtime.py`, `tests/sdk/test_checkout_publish_media_admission.py`, `tests/sdk/test_timeline_publish_connection.py`, `tests/sdk/test_timeline_structural_track_order_runtime.py`, `tests/packs/timeline/test_verbs_working_copy.py`, `tests/sdk/test_timeline_multipart_retry_race_runtime.py`, `tests/sdk/test_timeline_shots_sdk_runtime.py`, `tests/sdk/test_timeline_store_raw_reader.py` | [ ] waits on #2686 |
| AG-A1d The shared worker environment installs the Runtime the same way, so workers reproduce CI. 0.25 | N | R18-0 | astrid-dev `env/agent-setup.sh` | A fresh worker environment imports `runtime_protocol` from the checkout | [ ] holder: agent-green-AG-A1d-e1 |
| AG-A2 CI provides every input its tests ask for: the Node, esbuild and Remotion variables, `ASTRID_REMOTION_PROJECT_DIR` and `ASTRID_NODE_EXECUTABLE`, `ASTRID_RUNTIME_REPO`, and the Runtime objects in both fetch lists (CA03, CA04, CA12, L19, CA27; 121 ids in 13 files) [AT1.50, AT1.113]. One card, because it edits the same job environments. AG-A2c is split off. 2 | N | AG-A1 (same steps) | astrid-agent `.github/workflows/ci.yml`, `.github/workflows/lanes.yml` (job `env:` blocks and fetch steps) | Hosted run of the card's files; with each input removed, its tests still refuse | [ ] waits on #2686 |
| AG-A2c The engine-release tests read the lifecycle checkout name CI already sets, `ASTRID_TEST_LIFECYCLE_CHECKOUT` (CA12; 8 ids). 0.25 | N | R18-0 | astrid-agent `tests/_checkouts.py`, `tests/core/generation/test_engine_release.py` | `tests/core/generation/test_engine_release.py` passes; with the input unset, its tests still refuse | [ ] |
| AG-A3 Fixtures and resources: the timeline-composition chunk (D11), the product resources in staged trees, the managed scene bundle and the first-party sources moved to poms_packs (D10) (CA07, CA08, CA10; 59 ids in 13 files) [AT1.21, AT1.111]. AG-A3a and AG-A3b are split off; CA08's historical git objects need an `S` call (retire under D5, or fetch more history). 1.5 | N | R18-0; D10, D11; checked by hand (release-18-lead, 16 Dec 2026: inputs.md Owner decisions D10 and D11, decided 24 Nov 2026) | astrid-agent the fixtures and `conftest.py` staging helpers of the card's files | The card's 59 ids are in 13 files: `tests/packs/rendering/test_remotion_layer_tail_compat.py`, `tests/stage1/test_pack_host_interpreter_identity.py`, `tests/packs/test_portfolio_parity.py`, `tests/editing_conformance/test_prepared_video_birth.py`, `tests/test_installer_platforms.py`, `tests/integrations/test_d09_managed_scene_only.py`, `tests/test_installer_schema.py`, `tests/test_skills_sync_registry.py`, `tests/stage1/test_core_import_authority.py`, `tests/stage1/test_thread_authority_cutover.py`, `tests/packs/test_packs_validate.py`, `tests/scripts/test_pod_bootstrap.py`, `tests/test_installer_bootstrap_schema.py` | [ ] split |
| AG-A3a The Remotion layer-tail tests read the chunk from the pinned 0.0.19 build by content, not a hard-coded name (CA07, D11; 11 ids). 0.25 | N | R18-0 | astrid-agent `tests/packs/rendering/test_remotion_layer_tail_compat.py` | `tests/packs/rendering/test_remotion_layer_tail_compat.py` passes | [ ] |
| AG-A3b The interpreter-identity tests stage `astrid/resources/astrid-beta-capabilities.json` and `runtime.lock.json` where the product now looks (CA10; 10 ids). 0.25 | N | R18-0 | astrid-agent `tests/stage1/test_pack_host_interpreter_identity.py` | The ids pass | [ ] |
| AG-A5 The installer tests that the prune pass keeps (update from the previous release, failure recovery, retry, the busy-owner refusal) follow the copy-only upgrade boundary (CA02; 74 ids in 7 files) [AT1.10]. 1 | X: sorting retired from current behaviour | AG-P1 | astrid-agent `tests/test_installer_busy_fence.py`, `tests/test_local_install.py`, `tests/test_skills_developer.py`, `tests/test_installer_shim.py`, `tests/test_installer_lifecycle.py`, `tests/test_installer_backup.py` | Those files; each changed test names the boundary's source; each kept behaviour is still exercised | [ ] held |
| AG-A6 The ABI-1 binding fixture follows the fork native binding schema (CA09; 22 ids) [AT1.34]. 0.5 | N | AG-A6d | astrid-agent `tests/sdk/test_timeline_commit_provider.py` (the `runtime_abi` fixture) | `tests/editing_conformance/test_fork_abi1_binding_set.py`, `tests/editing_conformance/test_recipe_occurrence_fork.py`, `tests/sdk/test_timeline_commit_provider.py` | [ ] held |
| AG-A6d Diagnose the ABI-1 fork binding failures: an outdated fixture (with source), a wrong `restore_native_fork`, or ABI-1 retired (D5) (23 ids). 0.25 | N | R18-0 | read-only | A written diagnosis with file:line evidence | [ ] running |
| AG-A7 Fixtures write the `output.resolution` the commit-time reader check requires (L01; 188 ids in 30 files). Fixture builders only; clip-level fields are AG-A8's. Split by file into AG-A7a, b, c and e; the word-anchor and inverse-stage subgroups are diagnosed first (AG-A7w, AG-A7i). 2 | N | R18-0 | astrid-agent the fixture builders under `tests/editing_conformance/` and `tests/sdk/` that build `output` | The card's files whose refusal names `resolution` | [ ] split |
| AG-A7a The occurrence-media fixtures carry a complete `output` (51 ids). 0.5 | N | R18-0 | astrid-agent `tests/editing_conformance/test_commit_runtime_occurrence_media.py`, `tests/editing_conformance/test_recipe_occurrence_media.py` | The ids pass, no product change | [ ] running |
| AG-A7b The parent-media swap, video unplace, clip scalar, media-manifest inverse and ordinary-sheet fixtures write a complete `output` (37 ids). 0.5 | N | AG-A7a (its fixture builders) | astrid-agent `tests/editing_conformance/test_commit_runtime_parent_media_swap.py`, `tests/editing_conformance/test_commit_runtime_video_unplace.py`, `tests/editing_conformance/test_commit_runtime_clip_scalar_fields.py`, `tests/editing_conformance/test_commit_runtime_media_manifest_inverse.py`, `tests/editing_conformance/test_native_sheet_ordinary_runtime.py` | As AG-A7a | [ ] |
| AG-A7c The M2 recipe fixtures and the authoring-media test write a complete `output` (26 ids). 0.5 | N | AG-A7a (its fixture builders) | astrid-agent `tests/editing_conformance/test_recipe_m2_shot_pool.py`, `tests/editing_conformance/test_recipe_m2_auto_placement.py`, `tests/editing_conformance/test_recipe_m2_shared_auto_placement.py`, `tests/editing_conformance/test_recipe_m2_placement_create_unplace.py`, `tests/timeline/test_authoring_media.py` | As AG-A7a | [ ] |
| AG-A7e The selected-schema, numeric-revision and element-inverse runtime tests write a complete `output` (16 ids; needs Node 20.19.4 in the worker environment). 0.5 | N | R18-0 | astrid-agent `tests/sdk/test_timeline_numeric_revision_runtime.py`, `tests/sdk/test_timeline_selected_schema_runtime.py`, `tests/sdk/test_element_inverse_source_retention.py` | As AG-A7a | [ ] |
| AG-A7w Diagnose why 35 AG-A7 ids fail locally at the word-anchor compiler but at the reader check on hosted CI. 0.25 | N | R18-0 | read-only | A written diagnosis naming the first failure and the fix | [x] 13 Dec: 27 ids trace to one unused word anchor in the m1 fixture; 8 also need D8 |
| AG-A7i Diagnose 13 AG-A7 ids whose local first failure is an inverse-stage Runtime refusal. 0.25 | N | R18-0 | read-only | As AG-A7w | [ ] |
| AG-A8 Clip-level namespaced data and the reader check (D13: keep the data, so the check is too strict unless a recorded decision retires it). Fix `reader_projection.py` and the add-media writer, and add one test that the writer's output passes the check (L02; 96 ids in 15 files). Plan 121 owns the overlapping `sync.py` failure handling; supply failing selectors and verify the joined result. 3 | S | R18-0; D13; checked by hand (release-18-lead, 16 Dec 2026: inputs.md Owner decisions D13, decided 24 Nov 2026) | astrid-agent `astrid/core/timeline/reader_projection.py`, `astrid/sdk/timeline/sync.py`, `astrid/packs/timeline/cli.py` (the add-media writer), `tests/editing_conformance/test_occurrence_hold_current_runtime.py` | `tests/editing_conformance/test_commit_runtime_opaque_items.py`, a new writer test beside `tests/sdk/test_timeline_reader_roundtrip.py`, and the card's files | [ ] held |
| AG-A9 Rational frame rates (L03; 126 ids in 10 files). First find whether any production writer emits a rational `fps` (`astrid/core/timeline/authoring_bundle.py` accepts one), then follow D8: if none does, the fixtures write a number; if one does, stop and post `OWNER: D8`. 2, plus Runtime work if D8 picks the schema | S | R18-0; D8; checked by hand (release-18-lead, 16 Dec 2026: inputs.md Owner decisions D8, decided 24 Nov 2026) | astrid-agent `tests/editing_conformance/native_word_anchor_fixture.py`, `tests/editing_conformance/test_word_binding_recipe.py`; the schema only through a Runtime PR and pin bump under D8 | `tests/editing_conformance/test_native_word_anchor.py`, `tests/editing_conformance/test_word_binding_recipe.py`; `boundary` stays green | [ ] the D8 search may start; the fix is held |
| AG-A10 The fake client accepts the `timeout=` the SDK passes (L04; 80 ids in 9 files). 0.25 | N | R18-0 | astrid-agent `tests/editing_conformance/test_native_batch_ingress.py` and the fakes in the card's files | The card's files | [ ] written 13 Dec: 9 of 80 pass, 71 now fail on later causes; merges after AG-1 |
| RS1 Review stop, split (Lead ruling 2): first the gate (AG-1, by injected failures); then the clip-data decision (AG-A8) and the frame-rate contract (AG-A9). Then the orchestrator re-measures, regenerates Wave C and re-estimates. At most 1 round in all. | S | AG-1, AG-A8, AG-A9 | read-only | Same protocol as R; findings become rows `RS1.<n>`; rows touching D8 or D13 merge after their own verdict | [ ]; rounds used: 0 of 1 |

### Phase 2: the middle (Wave B)

Each row is one cause found by triage; rule 2 confirms the kind. AG-B3, AG-B6 and AG-B8 were folded into AG-P1, so those numbers are unused.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AG-B1 Discovery: v2 fixtures, the `hivemind` entry placed first in discovery results, and invalid trees no longer refused (duplicate ids, misplaced ids, symlinks, duplicate yaml), a suspected regression (CA15, CA16, CA33; 62 ids in 7 files) [AT1.1]. Don't loosen the duplicate check for AG-B15. 2.5 | X | AG-B1d1, AG-B1d2 | astrid-agent `astrid/core/pack/discovery.py`, `astrid/pack_validation.py`, `tests/packs/test_pack_discovery.py`, `tests/packs/test_pack_discovery_metadata.py`, `tests/packs/test_pack_discovery_single_scan.py`, `tests/packs/test_pack_discovery_v3.py`, `tests/packs/test_pack_quarantine.py`, `tests/core/generation/test_discovery_scope.py` | Those files | [ ] held |
| AG-B1d1 Diagnose, per id, whether discovery lost strictness or the tests use retired v2 layouts (27 ids). 0.25 | N | R18-0 | read-only | A per-id verdict with file:line | [ ] running |
| AG-B1d2 Diagnose the discovery metadata and scope tests: `hivemind`-first expectation, v2 fixture, studio backend key, or lost strictness (34 ids). 0.25 | N | R18-0 | read-only | As AG-B1d1 | [ ] running |
| AG-B2 The pod-job budget counts staged records, not the loopback's cumulative count (CA17; 44 ids in 3 files) [AT1.5]. 1 | N | R18-0 | astrid-agent the helpers of `tests/scripts/test_pod_jobs.py`, `tests/scripts/test_pod_held_budget.py`, `tests/scripts/test_pod_session.py` | Those files; the budget still measures every staged record | [ ] held, stale only |
| AG-B4 Test doubles follow the current signatures (CA19 and the installer double; 9 ids) [AT1.2]. AG-B4a is split off; the installer part waits for Plan 09. 0.5 | N | R18-0 | astrid-agent `tests/test_installer_transaction_authority.py` (its double) | That file | [ ] split |
| AG-B4a The timeline CLI dispatch tests assert handler identity through the current `_provided()` wrappers (CA19; 9 ids). 0.25 | N | R18-0 | astrid-agent `tests/packs/timeline/test_verbs_working_copy.py`, `tests/packs/timeline/test_cli_edit_flags.py`, `tests/packs/timeline/test_cli_find.py`, `tests/packs/timeline/test_cli_v3_sweep_log.py` | The ids pass | [ ] |
| AG-B5 The installer's checks and messages: door-readiness order, preflight, installed schema, ACL checks, interrupted-update recovery and message wording (32 ids in 8 files). 2 | X | AG-A5 (same files) | astrid-agent `tests/test_installer_app_update.py`, `tests/test_installer_installed_schema.py`, `tests/test_installer_acl.py`, `tests/test_installer_update_recovery.py`, `tests/test_installer_transaction_authority.py`, `tests/core/execution/test_private_network_command.py` | Those files | [ ] held |
| AG-B7 Opening a commit is refused with "No reply could be verified", and the captured outbox track shape (CA13, CA31; 15 ids in 3 files). Plan 121 owns the overlapping `sync.py` failure handling; supply failing selectors and verify the joined result. 1 | X | AG-A1 | astrid-agent `astrid/sdk/timeline/sync.py`, `tests/sdk/test_timeline_open_commit.py`, `tests/sdk/test_timeline_open_commit_v2.py`, `tests/sdk/test_timeline_native_checkout.py` | Those files | [ ] held |
| AG-B9 The rendering manifest still declares `extensions`, and `h3_av` imports `astrid.core.media_framing` and `astrid.workflows` (CA32; 4 ids). Product bugs, small. 0.5 | N | AG-A3 | astrid-agent `astrid/packs/rendering/pack.yaml`, the imports under `astrid/packs/h3_av/` | `tests/packs/test_portfolio_parity.py` | [ ] held |
| AG-B10 Inverse and undo: the inverse stage image differs from the authenticated effects; unknown clips, a missing `shot-N` and root-mirror removal after an occurrence undo; the M2 unplace golden (CA18; 13 ids in 6 files). Plan 121 owns the overlapping `_commit_patch.py` repair; supply failing selectors and verify the joined result. 3 | X | R18-0 | astrid-agent `astrid/sdk/timeline/inverse.py`, `astrid/sdk/timeline/_commit_patch.py` | The card's files | [ ] held |
| AG-B11 A delegated child admission carries no source digest, and the child-bridge writers race (CA28, L16; 12 ids). A change to `generic_host.py` posts its function list on #4080 first. 2 | X | R18-0 | astrid-agent `astrid/core/execution/generic_host.py`, `astrid/core/execution/_child_bridge.py`, `tests/core/execution/test_generic_host_child_bridge_d18.py` | That file; the race by 20 hosted trials | [ ] held |
| AG-B12 The OpenAI child-admission fixture declares `pack_api`, so discovery stops quarantining it (L07; 21 ids). 0.25 | N | R18-0 | astrid-agent `tests/core/execution/test_openai_child_admission.py` | That file | [ ] written 13 Dec; merges after AG-1 |
| AG-B13 Pinokio: the supervisor never reports ready, the test times out before the product's 180 s deadline, and a timed-out start leaves an owner running; and the adapter's moving listener-owner group (39 ids in 5 files). Pin `launcher_ref`, keep the supervisor log on failure, make the test's timeout exceed the product's deadline, and tear down a failed start. 2.5 | X | AG-A2 (`lanes.yml`) | astrid-agent `.github/workflows/lanes.yml` (Pinokio checkout), `tests/test_installer_pinokio_activation.py`, `tests/test_installer_pinokio_integration.py`, `tests/test_installer_pinokio_lifecycle.py`, `tests/test_installer_pinokio_stopped_update.py`, `tests/test_pinokio_switch_integration.py`, `tests/test_pinokio_platform_adapter.py` | Hosted runs of those files; 20 trials for the moving group | [ ] held |
| AG-B14 Retained-closure fixtures advance the head and carry real items, and pristine initialize creates only the tracks it lacks (L09; 34 ids in 6 files). AG-B14d found five causes, one a product bug. 1 | X | AG-B14d; AG-A9 (same fixture) | astrid-agent `tests/sdk/test_capture_source_runtime.py`, `tests/editing_conformance/native_word_anchor_fixture.py`, `tests/editing_conformance/test_pristine_initialize.py` | `tests/packs/rendering/test_live_source_label_native.py`, `tests/sdk/test_timeline_capture_projection.py`, `tests/editing_conformance/test_next_command_cohort_runtime.py` | [ ] |
| AG-B14d Diagnose the retained-closure and capture-source fixtures (34 ids). 0.25 | N | R18-0 | read-only | A written diagnosis | [x] 13 Dec: five causes, one a product bug (`_appearance.py` imports rendering at module level) |
| AG-B15 The generation composition test builds its host from real roots, not a substitute `generation` entry, and declares `FAL_KEY` where it supplies one, unless [#1254](https://github.com/banodoco/astrid-dev/issues/1254) shows the product is wrong (L10; 25 ids in 2 files). 1 | N | AG-B15d; AG-B1 | astrid-agent `tests/integrations/test_generation_runtime_composition.py` | That file | [ ] |
| AG-B15d Diagnose each of the composition failures as a stale fixture (with source) or a product bug (25 ids). 0.25 | N | R18-0 | read-only | A written diagnosis | [ ] running |
| AG-B16 "Project pack compiled element descriptor is invalid", raised in the Runtime (L11; 19 ids). Fix the wrong side; a Runtime fix goes as a Runtime PR. 1 | X | AG-B16d | astrid-agent `tests/core/test_timeline_element_publication_runtime.py` and the element code the diagnosis names | That file | [ ] |
| AG-B16d Diagnose which side is wrong (20 ids; needs Node 20.19.4 in the worker environment). 0.25 | N | R18-0 | read-only | A written diagnosis | [ ] |
| AG-B17 Process-control mode resets between tests (L12). 9 of its 10 ids pass at `f7efe996`; 1 remains, failing at a new assertion. 0.5 | N | AG-B17d | astrid-agent `tests/conftest.py` (one new fixture) | `tests/core/generation/test_generate_target_journey.py` after an installer test, in one process | [ ] |
| AG-B17d Diagnose the remaining id (`test_generate_target_journey.py:234`). 0.125 | N | R18-0 | read-only | A written diagnosis | [ ] |
| AG-B18 RunPod worker staging fails before the worker runs; the staged VibeComfy tree may lack `coverage_manifest` (10 ids). 1 | X | AG-A2 (`lanes.yml`) | astrid-agent `tests/packs/runpod/test_worker_staging.py`, `.github/workflows/lanes.yml` (the VibeComfy checkout) | Hosted run of that file | [ ] held, stale only |
| AG-B19 Managed alignment fails at `nodes_restore` before the worker runs (L14; 22 ids in 4 files). 1.5 | X | R18-0 | astrid-agent `astrid/core/generation/managed_preparation.py`, `tests/integrations/test_managed_host_preparation.py` | The card's files | [ ] held |
| AG-B20 Opt-in and renderer inputs: the C06 frame-index artifact, an installed `audio` element, and the managed asset server for audio parity (L15; 16 ids). 1 | N | AG-A2 (`lanes.yml`) | astrid-agent `.github/workflows/lanes.yml` (opt-in job), `tests/integrations/test_c06_public_timeline_visualizer.py`, `tests/packs/test_renderer_parity.py`, `tests/editing_conformance/test_commit_runtime_numeric_params.py` | Hosted run of those files | [ ] held |
| AG-B21 The GR03 preparation test's endpoint double, and a fixture that trims an image, which is now refused (CA30; 7 ids). 0.5 | N | AG-A6 | astrid-agent `tests/sdk/test_generation_verified_preparation_gr03.py`, `tests/sdk/test_p1_case_corpus.py`, `tests/sdk/test_timeline_commit_provider.py` | Those files | [ ] held |
| AG-B22 Tests that move between runs of unchanged code: the readiness group under load (AT12, AT12.1), the delayed acceptance handshake (AT27), the registry timestamp fence and the macOS render deadlines (2 ids red at `f7efe996`; the rest move). Fix the tests' own fakes; a product deadline is D14. 2.5 | X | AG-1 (`repeat`) | astrid-agent `tests/core/generation/test_readiness_missing_models.py`, `tests/core/generation/test_engine_custody.py`, `tests/packs/rendering/test_render_export_task_adapter.py` | 20 hosted trials per group, 20/20 after | [ ] held |

### Phase 3: the long tail (Wave C)

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AG-G1-DARWIN-D1 Diagnose the g1-only text-card render timeout: trace whether g1 changes reach its render path and compare the observed base and g1 log phases, preserving the 120-second bound. 0.25 | N | R18-0 | read-only astrid-agent g1 `bdc89700c7e88ea92fbde3e377282a248749f460`, joined base `70fdaa0b8b76c73dc66ae3d025e844a09281271f`, `tests/packs/test_text_card_render.py`, `astrid/core/rendering/` | File-and-line path or no established path; log phase evidence for `tests/packs/test_text_card_render.py::TextCardRenderTest::test_text_card_render_smoke`; at most one same-class Darwin base/head comparison if CI priority permits, no retry or timeout change | [ ] diagnostic pending |
| AG-C231f2 Verify the preserved hook-name boundary fix on `ag/91-AG-C231f2` at `a353a08978815ad91506f91581620509550d81b2` with a fresh holder; preserve the previous attempt and its head. 0.25 | N | R18-0 | astrid-agent `astrid/core/generation/entries.py`, `astrid/core/generation/workflows.py` | `tests/core/generation/test_run_local.py::test_core_names_neither_build_nor_after_outputs` against joined base `70fdaa0b8b76c73dc66ae3d025e844a09281271f` and head; `tests/core/generation/test_run_local.py` and `tests/core/generation/test_workflow_controller_hooks.py` and importer sweep with non-loopback network block; X confirmation after verification | [ ] verification pending |
| AG-C1 to AG-C225: one card per test file in [wave-c-cards.md](evidence/release-18-f7efe996/wave-c-cards.md) (432 ids in 225 files). The orchestrator gives a worker several rows from one area, up to about ten ids. Rows touching D8 or D13 merge after their own RS1 verdict; the others may merge after AG-1. 15–25 in all | N; X after the ladder | R18-0 | astrid-agent the card's test file, and the product code its diagnosis names | The file's ids | [ ] |
| AG-WC-CA26 The CI-journey tests stop inheriting the runner's `RUNNER_OS` while simulating another OS (CA26; 5 ids). 0.25 | N | R18-0 | astrid-agent `tests/test_ci_journey.py`, `tests/test_journey_diagnostic_checkpoint.py`, `tests/test_journey_windows_acl_capture.py` | The ids pass | [ ] |
| AG-WC-L20 The media-only render and timeline export and import tests build their timelines through the commit route, not the retired composition-revisions write (L20; 7 ids). 0.5 | N | R18-0 | astrid-agent `tests/integrations/test_media_only_render_without_remotion.py`, `tests/sdk/test_timeline_export.py`, `tests/sdk/test_timeline_import.py` | The ids pass | [ ] |
| AG-WC-reg Diagnose the rendering-registry tests (`unknown renderer id`): retired v2 layout or a lost lookup (22 ids). 0.25 | N | R18-0 | read-only | A written diagnosis | [ ] running |
| AG-WC-CA21 A per-guard verdict for the repository guards and ratchets: the drift each reports, its commit, and whether the fix is in code or a cited decision (17 ids in 14 files). 0.5 | N | R18-0 | read-only | A written verdict per guard | [ ] |
| AG-WC-CA22 A verdict on custom element kinds: retired (D5, cited) or a lost behaviour, and the third-party integration KeyErrors (8 ids). 0.25 | N | R18-0 | read-only | A written verdict | [ ] |
| AG-WC-CA34 A verdict on `training.checkpoint_review_sampler`: wrongly declared unavailable, or retired (D5) (16 ids). 0.25 | N | R18-0 | read-only | A written verdict | [ ] |

### Phase 4: green, and kept green

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| AG-10 Three green full runs of every Agent workflow on one frozen head of `release/18/plan-91` (merged up with its base), dispatched by the orchestrator on three different nights. Then one green run on `release/18/main` after the plan branch lands. The ceiling is empty, or holds only D3 and D6 entries the owner accepted (D15). | N | all A, B and C cards | read-only | Four run links, each green, recorded here | [ ] |
| R Review rounds (at most 2, agreed with the owner), by the high-judgment review role | S | all other tasks | read-only | Rounds per the [run contract](../../agent/shared/run-contract.md): findings become rows `R<round>.<n>` added directly below this one, each with route, scope, dependencies and proof; publishing or closing waits for them | [ ]; rounds used: 0 of 2 |

## Free and held

Release 17's open Plans 38, 121, 63, 09, 94 and 122, the H3 and dependable lanes' Agent work, and other Release 18 lanes' reservations hold files until Release 17's freeze or a function-level agreement on the holder's board. The orchestrator refreshes the list before each batch and moves cards between Phases 1 and 2 as it changes. Read-only diagnosis cards are always free.

| Card | Free or held | Holder | Exit |
| --- | --- | --- | --- |
| AG-1 | held | `ci.yml`: Plan 63 (fast-checks step), Plan 38 (E1) | the `ci.yml` split agreed on #2686, else Release 17's freeze |
| AG-1d, AG-2, AG-A1d | free | — | — |
| AG-P1 | split; installer part held | installer tests: Plan 09 | Release 17's freeze |
| AG-P1a to AG-P1f, AG-P2, AG-P2a, AG-P2b | free | — | — |
| AG-A1 | held | `ci.yml`: Plans 63, 38; proof files: Plans 121, 63, H3 | as AG-1; the D40 custody ids stay on the ceiling under D3 |
| AG-A2 | held | `ci.yml`, `lanes.yml`; `tests/core/pack/test_transaction.py`: H3; `tests/upgrade/*`: Plan 09 | as AG-1, then Release 17's freeze |
| AG-A2c, AG-A3a, AG-A3b | free | — | — |
| AG-A3 | split; installer files held | Plan 09 | Release 17's freeze |
| AG-A5 | held | the installer tests: Plan 09 | Release 17's freeze |
| AG-A6 | held | `tests/sdk/test_timeline_commit_provider.py`: Plans 121, 63 | Release 17's freeze |
| AG-A7, AG-A7a, AG-A7b, AG-A7c, AG-A7e | free | — | — |
| AG-A8 | held | `sync.py`: Plans 121, 63, fix branches; `astrid/packs/timeline/cli.py`: H3, dependable | Release 17's freeze, and the D13 verdict |
| AG-A9 | fix held; the D8 search free | `timeline-config.schema.json`: H3 | Release 17's freeze, and D8 |
| AG-A10, AG-B12, AG-B14, AG-B16, AG-B17 | free | — | — |
| AG-B1 | held | `astrid/pack_validation.py`: H3 (Plan 116) | Release 17's freeze, or agreement with H3 on #3900 |
| AG-B2 | held, stale only | `tests/scripts/test_pod_jobs.py`, `test_pod_session.py`: old Plan 67 task branches | H3 confirms them abandoned |
| AG-B4 | split; installer double held | Plan 09 | Release 17's freeze |
| AG-B4a | free | — | — |
| AG-B5, AG-B13 | held | installer tests: Plan 09 | Release 17's freeze |
| AG-B7 | held | `sync.py`, `test_timeline_open_commit_v2.py`: Plans 121, 63 | Release 17's freeze |
| AG-B9 | held | rendering manifest: dependable (125, 128), fix branches; `h3_av`: H3 | Release 17's freeze, or dependable agreement on #2795 |
| AG-B10 | held | `_commit_patch.py`: Plans 121, 63 | Release 17's freeze |
| AG-B11 | held | `generic_host.py`: Plan 38, dependable, fix branches, and Plan 32's reservation | Release 17's freeze, and the function list on #4080 |
| AG-B15 | test-only fix free; a `generic_host.py` change held | as AG-B11 | as AG-B11 |
| AG-B18 | held, stale only | `lanes.yml`, `test_worker_staging.py`: old Plan 38 triage branches | core confirms them abandoned |
| AG-B19 | held | `managed_preparation.py`: dependable (132, 90) | Release 17's freeze, or dependable agreement |
| AG-B20 | held | `tests/packs/test_renderer_parity.py`: Plan 125 | Release 17's freeze, or dependable agreement |
| AG-B21 | held | `tests/sdk/test_timeline_commit_provider.py`: Plans 121, 63 | Release 17's freeze |
| AG-B22 | held | `test_engine_custody.py`: H3, Plan 94; `test_render_export_task_adapter.py`: dependable | Release 17's freeze, and AG-1's `repeat` |
| Wave C | about 120 files free, 105 held (90 live, 15 stale only) | per file, in the held-file refresh | per file |
| AG-WC-CA26, AG-WC-L20 | free | — | — |

## Dispatch order

**Resume before new cards.** Hold unmatched writers. The [inventory](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-7678348920) reports 137 pushed branches. On 15 Dec Git and GitHub both returned 93 `ag/91-*` refs, including 82 `AG-` card refs and 11 aggregate or trial refs. Of 144 distinct [archived run directories](https://github.com/banodoco/astrid-dev/tree/fef53e9b/plans/91-agent-main-green/records-13dec/runs), 81 matched card refs by name. A run need not create a branch. Reconcile aliases, rejected attempts, aggregate commits and original heads before reuse.

**Run evidence.** The [correction](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-7678754392) applies to both workflows for g1–g4, g5 Lanes and C231e1. GitHub recorded failures for [g5 CI](https://github.com/banodoco/astrid-agent/actions/runs/49145209988) and the [base CI](https://github.com/banodoco/astrid-agent/actions/runs/49125484964) and [base Lanes](https://github.com/banodoco/astrid-agent/actions/runs/49125484950) runs. Compare failing IDs before attributing a regression. Refresh on the merged base when CI is available. Re-verify AG-C231f2 at `af31fc9`, then obtain X confirmation before landing after the Release 17 cut.

[Batch 1 ruling](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7673529254) holds the strict attempt until CS-T1 and 38-L13 or proven equivalents are present on both plan and release heads. Check the 15 Dec 18:00Z escalation and 16 Dec 23:59Z expiry against actual time. Route overdue evidence to #4341 on resumption. Independent groups can continue under their own gates.

The orchestrator fills a free worker slot with the first card that is free, ready on its rung and whose dependencies are met:

1. **The gate first.** Agree the `ci.yml` split on #2686, so AG-1, AG-A1 and AG-A2 can start. AG-1d alongside.
2. **Free `N` cards, most ids per engineering day first:** the prune drafts (AG-P2a, AG-P1a to AG-P1f, AG-P2b), Wave A's free splits (AG-A7a, then AG-A7b and AG-A7c from a base with AG-A7a's fixture change, AG-A7e, AG-A10, AG-A2c, AG-A3a, AG-A3b), AG-B12, AG-B4a, and the diagnosis cards.
3. **Wave C's free files,** in area batches of up to ten ids.
4. **`S` work alongside:** AG-A9's D8 search, and AG-A8 once free.
5. **Held cards** after Release 17's freeze (Phase 2), in the same order.

**Workflow edits merge in this order:** AG-1, AG-A1, AG-A2, AG-B13, AG-B18, AG-B20. Each edits a different step or `env:` block of `ci.yml` or `lanes.yml`, so they can be written at the same time.

**Landing:** a card merges into `release/18/plan-91` only after AG-1 passes for that range, its verifier code is PASS, and its batch comparison is clean. The orchestrator merges up to five per batch, runs the hiding review, ratchets the ceiling and reverts any card whose batch shows new red. The plan branch lands in `release/18/main` after RS1 and at each phase's end, on the Lead's landing DECISION.

## Run decisions

One line each, by `agent-green-orchestrator`, from 13 Dec 2026.

- **Launch:** 13 Dec, 02:08 UTC, on the owner's go ([inputs](inputs.md#owner-decisions), D19 and D20); go recorded by PR #4417.
- **Phase 0:** sealed 1,930 ids at `f7efe996`, PR #4421. Since `514499de`, 51 ids stopped failing and 36 started; the ceiling leaves out the 51, so a returning mover is new red.
- **Lead rulings:** DECISION [#4341 7663508881](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7663508881), rulings 1–7, recorded in [inputs](inputs.md#lead-rulings).
- **Ceiling and comparison key by job family** (`unit`, `darwin native`, `integration`, `opt-in`), not by shard: tests move between shard numbers across runs.
- **Prune pass corrections:** about two-thirds of the candidates are false leads; `pod_bootstrap` is ported (AG-P1f); the Windows installer-lock tests are kept.
- **AG-A7 and AG-A8 re-split** from fresh logs: AG-A8 keeps its 96 ids; the word-anchor and inverse-stage subgroups are diagnosed by AG-A7w and AG-A7i.
- **D40 custody ids:** 45 of AG-A1's ids still fail after its fix, because the pinned Runtime dropped a helper they patch. They go to Plan 38 under D3, through `S`.
- **No stacking:** the held-file list replaces stacking on other plans' branches.
- **Verifier defects** found on 13 Dec (SUBFAILED ids, failures moved to a later cause, a collection error on base, kept logs) are being fixed; the anti-hiding scan is unchanged.

## Issue evidence (owner, 2 Dec 2026)

- [#1307](https://github.com/banodoco/astrid-dev/issues/1307): use the matching Runtime pin to clear Agent timeline setup errors, then classify the three reported failures separately. AG-A1.
- [#637](https://github.com/banodoco/astrid-dev/issues/637): AG-A1/A2 verify all affected Agent timeline tests with the matching Runtime pin; coordinate the Runtime pin as needed.
- [#785](https://github.com/banodoco/astrid-dev/issues/785): verify the landed Agent H3 fixture fix on the release base and default branch before closure. The H3 Wave C rows, after Release 17's freeze.
- [#621](https://github.com/banodoco/astrid-dev/issues/621): AG-B13 repairs the Agent Pinokio readiness test; repeat on an IPv6-capable host.
- [#2456](https://github.com/banodoco/astrid-dev/issues/2456): classify and repair Agent Darwin launch-validation test failures, including reported flaky candidates; retain the separate ETA warm-up guard follow-up and Linux observation. The `darwin native` rows (CA25, 13 ids), on `X` with hosted proof.

## Taken from Plan 39

These Plan 39 rows and packets are this plan's from 23 November 2026 (D2). Their evidence stays where it is.

| Plan 39 row or packet | Here |
| --- | --- |
| SF3a, GL, GL.1, GL.2, K0, K1a, K2/K3 (Agent side) | AG-1, by reuse of `env/baseline-diff.py` rather than a port |
| SF6d (the Agent custody fixture) | AG-A1 |
| AT1.50, AT1.113 | AG-A2 |
| AT1.21, AT1.111 | AG-A3 |
| AT1.10, R14-P39-18 | AG-A5 |
| AT1.34 | AG-A6 |
| AT1.1 | AG-B1 |
| AT1.5 | AG-B2 |
| AT1.233 | AG-P1 |
| AT1.2 | AG-B4 |
| AT1.3 | AG-P1 |
| AT11, AT12, AT12.1, AT27, LS-7, R14-P39-10 | AG-B22 (AT11 landed in Release 14) |
| AT1.14, AT1.15, AT1.38, AT1.96, R15-1, R15-2 | Wave C, by file |
| AT4, AT9 (done in Release 14) | kept green by AG-10 |

## Estimate

**About 55–72 engineering days.** Hosted CI and Release 17's freeze set the pace, not workers: a full run takes up to about 2.5 hours, and about half the ids sit in held files.

| Phase | Work | Engineering days |
| --- | --- | ---: |
| 1 | AG-1, AG-1d, AG-2, the prune pass, Wave A, RS1 | 23–27 |
| 2 | Wave B | 17–22 |
| 3 | Wave C | 12–20 |
| 4 | AG-10, R | 3–5 |

The prune pass now saves about 6–8 days, not 15–20, because most candidates are false leads. The Muse window (to 16 Dec 2026 07:14 UTC) is used for every free `N` card, with a second attempt to spare.
