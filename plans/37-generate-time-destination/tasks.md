# Tasks — Say where a generation goes, in the generate request

[Plan](plan.md) · [Inputs](inputs.md)

**Active (owner unpause, 21 Dec 2026).** The owner unpaused this plan and authorized `$0` CPU-only product writes in `release/19/plan-37` ([#5140 comment 7912712676](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7912712676)); dispatch of G1–G3 may start now. Decisions D1–D9 and the advisor critique remain open ([inputs.md](inputs.md#planning-evidence)). The cards below assume each recommendation; a different decision changes only the named card.

**Checks.** All checks run in the Agent repository on CPU:
- `PYT <selectors>` means `bash scripts/worker-env/agent-pytest.sh -q <selectors>` ([env README](../../env/README.md)).
- Integration-marked files need `PYT -m integration <selectors>`.
- The in-process Runtime comes from the Agent's pinned Runtime, through `agent-setup.sh`.
- The Runtime fixture is `media_realm` (`tests/editing_conformance/test_commit_runtime_parent_media.py:102`), which gives real managed outputs, generations, variants and a timeline.
- A fake executor settles the task. No GPU or RunPod is used.

**Base.**
- G1–G3 start from Plan 32's Agent integration head.
- G4 onwards start from the head with Plan 32 R18-2 landed.
- Record both SHAs in [inputs.md](inputs.md#source-identities) before each starts.

**Test inventory:** astrid-agent `tests/core/generation/test_entry_cli_contract.py` (the `generate` input-assembly contract), `tests/core/generation/test_delivery.py` and `tests/sdk/test_generation_variant_publication.py` (lineage/promotion publication), the in-process Runtime fixture `tests/editing_conformance/test_commit_runtime_parent_media.py` (`media_realm`), and the timeline pack's `media add` tests for the pre-admission checks.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| G1 Characterize today: lineage, promotion and media add, as strict `xfail` or passing cases ([details](#g1-characterize-today)) | N | — | New `tests/sdk/test_generation_destination_today.py` | `PYT -m integration tests/sdk/test_generation_destination_today.py`, with each case's result recorded in the commit body | [x] merged f4da7fb45f249a2c9ea29dfb25e33b424dca0052 (banodoco/astrid-agent#936, FF 8d85d6426 -> f4da7fb45 into release/19/plan-37); hosted `proof` [50981923093](https://github.com/banodoco/astrid-agent/actions/runs/50981923093) + `execution-size` [50981932618](https://github.com/banodoco/astrid-agent/actions/runs/50981932618) GREEN; test-only (+299/-0), no re-pin; claims left: merged-tree proof on `release/19/plan-37` |
| G2 The `Destination` value: schema, parser and lineage resolution ([details](#g2-the-destination-value-and-lineage)) | N | — | New `astrid/core/generation/destination.py` (`Destination`, `SCHEMA`, `parse`, `resolve_variant`); `astrid/sdk/invocation.py:_resolve_generation_variant`, `_validate_variant_controls` (moved into it); new `tests/core/generation/test_destination.py` | Schema and refusal cases (below) | [x] merged d05be7e8d0a0071d9ddea3694ec3807a77751cea (banodoco/astrid-agent#922 on release/19/plan-37) |
| G3 Timeline checks before admission, read-only ([details](#g3-timeline-checks-before-admission)) | N | — | `astrid/core/generation/destination.py:preflight_timeline` (new function); new `tests/core/generation/test_destination_timeline.py` | Each refusal on the in-process Runtime, with no task row created | [x] merged 8d85d6426cd796ca840e4be0ab53e5e22eb1c9fc (banodoco/astrid-agent#930 on release/19/plan-37) |
| G4 Apply the destination on the one `generate`, with partial failure ([details](#g4-apply-the-destination-on-the-one-generate)) | X | G2, G3, Plan 32 R18-2 | `astrid/sdk/generation.py` (the single `generate` and aliases: `destination=`; `_resolve_invoke_destination` → `_resolve_invoke_project`); `astrid/sdk/invocation.py` (the publication effect from a `Destination`; the top-level `variant_of`/`primary` deleted); `astrid/packs/generation/pack.yaml` (`generation_publication` declarations); `astrid/core/generation/destination.py:land` (new); new `tests/sdk/test_generate_destination.py` | The journey and the partial-failure cases on the in-process Runtime (below) | [x] merged b0ace307b762d67034d8c4b806d8c326ca7751ee (FF 1907847236 -> 77d3e41b -> b0ace307b into release/19/plan-37; `task/37/G4` = `release/19/plan-37` = `b0ace307b`). Card proof on the committed tree (pinned Runtime `759fa41e`): `tests/sdk/test_generate_destination.py -m integration` **15 passed / 0 failed**, `tests/sdk/test_generation_variant_publication.py` **26 passed / 0 failed**; hosted `Focused proof` [51884150120](https://github.com/banodoco/astrid-agent/actions/runs/51884150120) GREEN on the 6 new nodes. Test-double/test-driver plus one pack-metadata restore only; no assertion changed and no product file touched. **Orchestrator ruling (26 Dec 2026):** G4 had deleted the `generation_publication.variant_of`/`primary` advertisement from `astrid/packs/generation/pack.yaml`; nothing under `astrid/` reads those two keys (the only readers read `modality`/`output_port`/`version`) and plan line 65 requires `test_generation_variant_publication.py` green, so `b0ace307b` restores the three blocks (revert of that one hunk) and keeps every other G4 change. Flag for `RS1`. |
| G5 CLI flags, `generate land`, exit codes and the skill section's commands ([details](#g5-cli-generate-land-and-the-skill-commands)) | N | G4 | `astrid/core/generation/cli.py` (`_parser`, `_controls`, a new `land` subcommand); `astrid/core/generation/delivery.py:deliver_generation` (prints the destination block); `astrid/packs/generation/docs/SKILL.md` ("Append a generation variant", lines 179-215, becomes "Say where the result goes"); `astrid/packs/generation/docs/generate-image.md:142`; `astrid/core/resources/skills/references/SKILL.md:67-68`; one pointer line in `astrid/packs/timeline/docs/SKILL.md`; new `tests/core/generation/test_cli_destination.py` | CLI journey, `land` idempotence and exit codes; every command in the skill section runs as a test node | [x] merged 689c6abda0674d351e8fd1bccceff0b3e2a1fc2d (rebased onto plan-37 b0ace307b; `task/37/G5` = `release/19/plan-37` = `689c6abda`). Card proof on the committed tree (pinned Runtime `759fa41e`): `tests/core/generation/test_cli_destination.py -m integration` **4 passed / 0 failed** (91.4 s), each of the four nodes passing individually; also `test_destination.py` 7, `test_output_delivery.py`+`test_delivery_open_url.py`+`test_preflight.py` 40, G4's `test_generate_destination.py` 15 green. Two adjacent product fixes the outcome needed: `GenerationResult.destination` serialized in `to_dict()/from_dict()` (`astrid/core/generation/backends/base.py`) and `_variant_is_primary()` for the bare `--variant-of GEN` form (`astrid/core/generation/destination.py`). |
| G6 Wording: refusal and partial-failure messages, CLI help and the skill section's voice ([details](#g6-wording-refusals-partial-failure-help-and-skill)) | T | G5 | The message strings in `astrid/core/generation/destination.py`, the help strings in `astrid/core/generation/cli.py`, and the skill section written in G5. Wording only, no behaviour | The exact before and after of every message and help string, checked against the rules on its card; G2–G5's tests unchanged and green (they assert codes, not prose) | [x] merged ba1bed0dbe731e5a2b58e4f94c21b1d36770aa5c (banodoco/astrid-agent task/37/G6, fast-forward `689c6abda`→`ba1bed0db`); wording only, no behaviour change and no identifier renamed — 33 message sites in `astrid/core/generation/destination.py` (+57/−30) now quote the caller's own values and give one concrete next step; proof on the G6 tree: `bash scripts/worker-env/agent-pytest.sh -q -m integration tests/core/generation/test_destination.py tests/core/generation/test_destination_timeline.py tests/sdk/test_generate_destination.py tests/core/generation/test_cli_destination.py` → **27 passed, 7 deselected in 393.6s**; tests assert codes, not prose, so they are unchanged (`R` is now the plan's only open card; `#5142/8086833502`) |
| R Review rounds (at most 2 rounds; 3 if D7 adds a Runtime task) | S | all other tasks | read-only | Rounds per the [run contract](../../agent/shared/run-contract.md): findings become rows `R<round>.<n>` added directly below this one, each with route, scope, dependencies and proof; publishing or closing waits for them | rounds used: 2 of 2; reviewer: generation-speed-r37-reviewer2; repository: banodoco/astrid-agent; reviewed: 895d76957cac23c8628673cfc33094444d6bb571...91de833669b03326fe1d1a0af67d3c2eb9e2bf59; verdict: HOLD https://github.com/banodoco/astrid-dev/issues/5535#issuecomment-8094560723; findings: R2.1,R2.2 |
| R2.1 `GenerationFacade().audio(model=..., mode="tts", ..., project=..., destination={...})` must either apply the destination (append the variant and place it on the timeline) or refuse by name; today it resolves the destination and then discards it with no error and exit 0. `astrid/sdk/generation.py` resolves the whole destination pre-admission (`_prepare_destination`, `sdk/generation.py:3098-3113`) and, when `resolved_mode == kind.speech_mode`, hands the call to `_speech_invoke` (`sdk/generation.py:3176-3181`), which neither takes nor applies a destination and never forwards `variant_context` to `_invoke` (`sdk/generation.py:1608-1645`). Before G4 the equivalent intent was refused (`_speech_inputs_from_audio_request`, `sdk/generation.py:1012-1026`, raises "unsupported input(s)"), so this is a new silent no-op, not pre-existing behaviour. (blocking) | X | none. | `astrid/sdk/generation.py` — `_speech_invoke` (1608-1645), the speech branch of the resolved-mode dispatch (3176-3181), and `_speech_inputs_from_audio_request` (1012-1026). Forward `variant_context` into `_invoke` on the speech route, or refuse a `destination` on `mode="tts"` by name; keep one behaviour, no shim. | on CPU, a test that `GenerationFacade().audio(model="m", mode="tts", prompt="hello", project="demo", destination={"variant_of": "GEN"})` either appends/places the variant (asserting the destination block) or raises a named refusal; plus the existing `tests/core/generation/test_destination.py` and `tests/sdk/test_generate_audio_tts_routing.py` green. | [ ] |
| R2.2 `_apply_destination` attaches the `destination` block to the raw `InvocationResult` as a plain attribute (`astrid/sdk/generation.py:1285-1299`) but `InvocationResult.to_dict()` (`astrid/sdk/results.py:278-297`) does not serialise it, so `--no-wait --json` and any `to_dict()` consumer never see the block the SDK object carries. Impact is low — a timeline part with `wait=False` is already refused at `astrid/sdk/generation.py:1273-1281` — so this is an inconsistency, not lost work. (nonblocking) | N | none. | `astrid/sdk/results.py:278-297` (`InvocationResult.to_dict`) and `astrid/sdk/generation.py:1285-1299` (`_apply_destination`). | on CPU, a test that the `destination` block is present in `InvocationResult.to_dict()` after a `wait=False` variant-only call (or that the call is refused uniformly); existing results tests green. | [ ] |
| R1.1 G4 renamed the helper (`astrid/sdk/generation.py:1112`, old name at base `895d7695`) but left callers pointing at the old name. Production: in the managed-delivery fallback, `astrid/core/generation/delivery.py:148-149` does `from astrid.sdk.generation import _resolve_invoke_destination`; that name no longer exists, so whenever the branch `if managed and project is None:` in `_deliver` is taken, the import raises `ImportError`, which `deliver_generation` catches and re-raises as `generation_error(ValueError('Generation completed, but local output delivery failed: cannot import name …'), code='output_delivery_failed')` — i.e. a completed managed generation is reported as a failed local delivery. Tests: seven modules still reference the old name (`git grep -c _resolve_invoke_destination` → tests/sdk/test_generation_first_project.py 15, tests/core/generation/test_catalog_auto_placement_proof.py 2, tests/packs/h3_av/test_file_map_media_handles.py 2, tests/packs/h3_av/test_handle_build_compose.py 4, tests/packs/h3_av/test_handle_admission.py 1, tests/sdk/test_generate_audio_tts_routing.py 1, tests/sdk/test_projectless_admission.py 2). Verified base-green → head-red on the reviewed SHA `ba1bed0dbe731e5a2b58e4f94c21b1d36770aa5c`: `tests/sdk/test_generation_first_project.py` is 15 passed at base and fails at collection with `ImportError: cannot import name '_resolve_invoke_destination'`; `tests/sdk/test_projectless_admission.py::test_generation_destination_uses_connected_runtime` passes at base and fails with the same ImportError; `tests/sdk/test_generate_audio_tts_routing.py::test_typed_audio_facade_routes_tts_without_music_registry` passes at base and fails with `AttributeError: … has no attribute '_resolve_invoke_destination'`; `tests/core/generation/test_catalog_auto_placement_proof.py::test_provider_audio_without_mode_resolves_same_default_path_for_none_and_auto` fails at head for the same monkeypatch AttributeError (base clean over the tests that completed). The same mechanism (`monkeypatch.setattr(<module>, "_resolve_invoke_destination", …)`) applies to the `tests/packs/h3_av/test_handle_admission.py` (site 78), `test_handle_build_compose.py` (sites 115/343/424/529) and `test_file_map_media_handles.py` (sites 86/185) call sites; those files are already red at base for an unrelated `KeyError: 'dry_run'` in `generation.py:2050`, so the patch alters their failure rather than introducing it. (blocking) | N | none. | `astrid/core/generation/delivery.py:148-149` (replace both `_resolve_invoke_destination` with `_resolve_invoke_project`, keeping the existing 8-space indent) and the seven test modules above (imports and monkeypatch targets, or a compatibility alias if the plan prefers one). | on CPU, `bash scripts/worker-env/agent-pytest.sh -q tests/sdk/test_generation_first_project.py tests/sdk/test_projectless_admission.py tests/sdk/test_generate_audio_tts_routing.py tests/core/generation/test_catalog_auto_placement_proof.py tests/packs/h3_av/test_file_map_media_handles.py tests/packs/h3_av/test_handle_admission.py tests/packs/h3_av/test_handle_build_compose.py` green at base, plus the plan's G2/G4 files (`tests/core/generation/test_destination.py`, `tests/sdk/test_generation_variant_publication.py`) still green. | [x] merged dfc9b655908a955f203caf09b52cdea6b1cb20b5 (banodoco/astrid-agent `task/37/R1.1`, PR #1084, fast-forward `ba1bed0dbe731e5a2b58e4f94c21b1d36770aa5c`→`dfc9b6559`); pure rename `_resolve_invoke_destination`→`_resolve_invoke_project` in `astrid/core/generation/delivery.py:148-149` + the 7 stale test modules, no alias (`git grep -n _resolve_invoke_destination astrid/ tests/` → 0 hits). Local proof `bash scripts/worker-env/agent-pytest.sh -q` → 1 failed / 36 passed; the single failure `tests/sdk/test_projectless_admission.py::test_openai_generation_requires_explicit_publication_intent` is base-red (identical `AssertionError` with the change stashed), so no new failing id. Hosted `Focused proof` [51948082786](https://github.com/banodoco/astrid-agent/actions/runs/51948082786) on tree-identical `91de833669b03326fe1d1a0af67d3c2eb9e2bf59`. |
| MA-1 `media add` fails loud when probing fails: when the probe of a media file fails, the timeline pack's `media add` warns or refuses at add time instead of silently saving the media with no resolution, which later fails to render ('property resolution is missing or invalid'). Recorded by r17-qualifier as a Q6 limit (https://github.com/banodoco/astrid-dev/issues/2757). Owner plan is a guess: Plan 37 names the timeline pack's existing media add; correct the plan if another owns it. | X | none | astrid-agent the timeline pack `media add` command path and its tests. | A test: probing a file that cannot be probed makes media add warn or refuse; a probeable file is unchanged. | [x] merged 19078472363621ab07f047e17c656f8316a623f1 (Release 18 (Lead, 13 Dec 2026); astrid-agent#980 ff-merged onto `release/19/plan-37` (`f4da7fb45..190784723`); local focused proof on the exact SHA `93 passed, 0 failed` (5 `integration` selectors run by CI `lanes-integration`); hosted `execution-size` GREEN; hosted `proof` run `51311027304` **CANCELLED** after ~4.6 h (runner-pool infra, not a test failure) — re-run still owed; $0 CPU-only |

**Critical path:** Plan 32 R18-2 → G4 → G5 → G6 → R. G1, G2 and G3 run now, in parallel with each other and with Plan 32. G2 and G3 add different functions to the same new file, so they merge G2 first. G2 moves two functions out of `sdk/invocation.py`, and Plan 32 R18-2 changes a different symbol there (the modality resolution near `:4853`), so they can run in parallel; merge Plan 32 R18-2 first.

**Estimate:** about 5–6 days. G1 0.5, G2 0.75, G3 0.75, G4 1.5, G5 0.75, G6 0.5, and the review rounds about 0.5–1. A Runtime task under D7 would add about 1–1.5 days.

**Conditional (only if G1 shows a lost output under D7):** D7r, Runtime (X): a `preserve` append re-reads the generation version at settlement, and the last `promote` wins. Scope: `runtime_protocol/store.py:_validate_generation_variant_append_effect` and `_apply_settlement_effect` (the append branch), and their tests. It is planned with the owner's go and the advisor's review, because it changes a cross-repository settlement contract.

## G1 Characterize today

**Outcome:** a recorded baseline, so each later task flips a known case. **Authority:** CPU only; no product change.

The cases, each a test node:
1. **Catalog route:** `generate.image(model=<catalog entry>, variant_of={generation_id, variant_id}, primary="promote")` on the in-process Runtime with a fake executor. The new variant has `source_variant_id` and is the only primary. Expected to pass.
2. **Workflow/target route** (`target="auto"` with a fake attached ComfyUI, as in Plan 33's CPU tests): the same `variant_of`. Record whether it is refused, ignored or applied. The source suggests it is not carried (`astrid/sdk/generation.py:1325-1356`).
3. **Stale version:** admit a `variant_of` task, append another variant to the same generation before settlement, then settle. Record the settlement error and whether the output object and its managed association survive (D7).
4. **Media add:** `TimelineSession.add_media(source={asset, generation_id, variant_id}, on=2.0, duration=5.0, track="V1")` with a fresh generation's variant lands one clip. Expected to pass.
5. **Missing track:** the same call with `track="V9"` creates the track (`media_add.py:121-125`). Recorded, because D3 changes this for destinations only.

**Proof:** `PYT -m integration tests/sdk/test_generation_destination_today.py`. Cases 2 and 3 are strict `xfail` with the observed reason if they fail; the commit body lists every case's result.

## G2 The destination value and lineage

**Outcome:** one typed `Destination` (frozen dataclass plus a JSON Schema `SCHEMA`, version `1`), used by the SDK, the CLI and `land`. **Authority:** CPU only.

1. **Shape:** `{variant_of: str or {generation_id, variant_id}, primary: "preserve" or "promote", timeline: {timeline, track, at: number or "end", for?: number}}`. Every field is optional; unknown keys are refused.
2. **`parse(value)`** validates against `SCHEMA` and returns `Destination`. `primary: "promote"` without `variant_of` is refused.
3. **`resolve_variant(client, project, destination)`:** move `_resolve_generation_variant` and `_validate_variant_controls` here from `sdk/invocation.py:2449-2562`, unchanged except for D9: a bare generation id resolves to its primary variant.
4. **Stable refusal codes:** `unknown_generation`, `unknown_variant`, `other_project`, `promote_needs_variant_of`, `invalid_destination`. G2 writes plain working messages; G6 sets their final wording.

**Proof:** `PYT tests/core/generation/test_destination.py tests/sdk/test_generation_variant_publication.py`. The new nodes:
- `test_schema_rejects_unknown_keys_and_promote_without_variant_of`;
- `test_bare_generation_id_resolves_its_primary_variant`;
- `test_unknown_generation_and_variant_refuse_with_codes`.

`test_generation_variant_publication.py` stays green: its callers still use the old controls until G4 deletes them.

## G3 Timeline checks before admission

**Outcome:** `preflight_timeline(client, project, destination, *, modality, output_count)` reads the timeline once and refuses before any task exists. **Authority:** CPU only.

It reads the current bundle through `TimelineSession.open(...)._bundle(...)` and the `State` view, as `media_add.add_media` does, and writes nothing. It refuses with these codes:
- `unknown_timeline`;
- `unknown_track`, naming the existing tracks (D3);
- `track_kind_mismatch` (audio onto a visual track, or the reverse; reuses the kind rule at `media_add.py:110-116`);
- `inactive_track`;
- `time_out_of_range`: `at` not finite, below 0 or beyond the timeline's current end, naming the end (D4);
- `single_output_required`, when `output_count != 1`.

It returns the resolved `at`, with `"end"` becoming the end of that track, and the default length: 5 s for an image, the output's duration otherwise (D4).

**Proof:** `PYT -m integration tests/core/generation/test_destination_timeline.py`, one node per refusal plus `test_end_resolves_to_track_end` and `test_preflight_writes_nothing` (the timeline head and the outbox are unchanged).

## G4 Apply the destination on the one generate

**Outcome:** `generate(..., destination=...)` and its image, video and audio aliases apply all three parts from one call. **Authority:** CPU only. **Delegate to N helpers:** the caller census for the deleted controls, the mechanical edits and running the checks.

1. **Before admission:** `parse`, `resolve_variant` and `preflight_timeline`. Any refusal returns before a run or task row exists. `wait=False` with a `timeline` part is refused, pointing to `generate land` (D5).
2. **Lineage and promotion:** the publication effect is built from the `Destination`: `generation.variant.append` with `primary_policy`, or `generation.publish_v1`. This happens on the single route Plan 32 R18-2 leaves, so default slots get it too (G1 case 2 flips). Delete the top-level `variant_of`/`primary` controls (`sdk/invocation.py:4508-4526`) and their `generation_publication` declarations in `pack.yaml`. `git grep -n -e "variant_of=" -e "primary=" -- astrid` shows only the destination code.
3. **After settlement:** `land(client, task_id, destination)` reads `generation_variant` or `generation_publish_v1` from the task result (Runtime `store.py:6209-6218`). It then calls `TimelineSession.add_media(source={asset: variant_id, generation_id, variant_id}, on=at, duration=length, track=track, idempotency_key="generate-destination:" + task_id)`. That call is told not to create tracks: one keyword on `media_add._placement_commands`, default unchanged for other callers.
4. **The result block:** `destination: {variant: {generation_id, variant_id, primary}, timeline: {status, clip_id, revision_id, reason, retry}}`.
5. **Partial failure:** the generation is never rolled back. If the commit is refused or conflicts after the session's normal rebase, or its outcome is unknown, then `timeline.status` is `failed`, with the timeline error code as `reason` and the exact `astrid generate land TASK_ID --timeline … --track … --at …` as `retry`. An unknown outcome keeps the outbox flight, so `land` resends the same flight.

**Proof:** `PYT -m integration tests/sdk/test_generate_destination.py tests/sdk/test_generation_variant_publication.py`. The new nodes:
- `test_one_call_makes_a_promoted_variant_and_places_it`: the variant has `source_variant_id` and is the only primary, and the head has one clip at T on X referencing it;
- `test_new_generation_placed_without_lineage`;
- `test_refusals_create_no_task`: one parameter per G2 and G3 code;
- `test_track_deleted_during_run_keeps_generation_and_reports_failed`;
- `test_land_after_failure_places_once_and_twice_is_a_no_op`;
- `test_no_wait_with_timeline_is_refused`.

## G5 CLI, generate land and the skill commands

**Outcome:** the CLI matches the SDK, and the skill shows the one-call form. **Authority:** CPU only.

1. **Flags** on `generate image`, `generate video`, `generate audio` and `generate workflow`:
   - `--variant-of GEN[:VARIANT]`;
   - `--promote`;
   - `--timeline TL --track ID --at SECONDS` (or `--at end`) `[--for SECONDS]`;
   - `--destination-json FILE`, exclusive with the flags.
   All of them go through `Destination.parse`.
2. **`astrid generate land TASK_ID --timeline … --track … --at …`** runs only the timeline step, idempotent by task id.
3. **Exit codes:** 0 when everything requested was applied; a distinct code (proposed 4, D6) when the generation is saved but the timeline step failed, printing the saved ids and the retry.
4. **The skill:** rewrite the generation skill's "Append a generation variant" section as "Say where the result goes", with one SDK and one CLI example of each part and the partial-failure retry. Update the two references lines and add one pointer in the timeline skill. Land it after Plan 32 S1.

**Proof:** `PYT -m integration tests/core/generation/test_cli_destination.py`. The new nodes:
- `test_cli_flags_and_json_parse_to_the_same_destination`;
- `test_cli_partial_failure_exit_code_and_retry_line`;
- `test_land_is_idempotent`;
- `test_skill_section_commands_run`, which runs each command in the section on the fake executor.

## G6 Wording: refusals, partial failure, help and skill

**Surface:** every refusal message from G2–G4 (the codes listed there), the partial-failure message and its retry line, the help strings of G5's flags and `land`, and the "Say where the result goes" skill section. **Intent:** a creator or agent reading any one message knows what was wrong and what to type next. Nothing changes behaviour.

**Rules:**
- plain words, and the user's own values quoted back;
- never claim something happened that did not ("saved" only once settlement succeeded);
- always one concrete next step: the valid tracks, the timeline's end, or the exact `land` command;
- one meaning per term: destination, variant, primary, timeline;
- no internal names (effect types, outbox, CAS).

**Proof:**
- a table of every message's exact before and after, checked against the rules, in the PR;
- the owner sees the partial-failure message and the skill section before merge;
- `PYT -m integration tests/core/generation/test_destination.py tests/core/generation/test_destination_timeline.py tests/sdk/test_generate_destination.py tests/core/generation/test_cli_destination.py` is unchanged and green.
