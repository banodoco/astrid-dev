Changed:
tests/test_canonical_aliases.py: added self.assertNotIn("editorial.transcribe", registry.as_mapping()) with D10 comment; method back to 5 assertions.
tests/test_creator_entry_declarations.py: added assert build_agent_index(pack_id="fal") is None with D10 comment after the loop.
Why:
Kind retired (D10): moved packs and executors are in poms_packs and absent from astrid/packs; attempt-1 LEGIT hunks kept unchanged, only the two ruled absence pins added.
TSV test_last_change corrected to unavailable (shallow clone; is-shallow=true, 2 commits) on all 25 rows below.
Ids now passing:
4 surviving ids: test_changed_pack_declarations_pass_pack_validation, test_only_declared_generation_actions_carry_generation_publication, test_pack_intent_projection_keeps_creator_selection_clear, CanonicalAliasTest::test_executor_api_uses_canonical_implementation; other 21 ids retired (not found at head).
Still failing:
test_pack_manifest_v3_compliant[rendering|training|vibecomfy|runpod]: AssertionError v3 manifest must not declare extensions (test_portfolio_parity.py:121; AG-B9, out of card).
test_orchestrator_api_uses_canonical_implementation and TimelineProductParserAliasTest x2: current-behaviour set and verb-tuple mismatches, left red per card notes (not moved packs).
Proof:
agent-pytest.sh -v -rA 4 surviving ids: 4 passed; 5 touched files: 29 passed, 7 failed (reds above); --collect-only: 36 collected; test_capability_alias_resolver.py: 32 passed.
TSV cols: job_family|test_id|verdict|subject|missing_thing|citation_kind|citation|citation_date|test_last_change|user_reachable|refusal_test|covering_passes|deleted_lines
portfolio|test_action_declarations_v3_compliant[iteration]|retire|action declarations v3|pack iteration|D10-json|config/astrid-beta-capabilities.json:497 iteration.assemble|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_action_declarations_v3_compliant[moirae]|retire|action declarations v3|pack moirae|D10-json|config/astrid-beta-capabilities.json:741 moirae.moirae|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_action_declarations_v3_compliant[youtube]|retire|action declarations v3|pack youtube|D10-json|config/astrid-beta-capabilities.json:1358 youtube.youtube_audio|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_pack_manifest_v3_compliant[iteration]|retire|Pack manifest schema_version 3|pack iteration|D10-json|config/astrid-beta-capabilities.json:497|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_pack_manifest_v3_compliant[moirae]|retire|Pack manifest schema_version 3|pack moirae|D10-json|config/astrid-beta-capabilities.json:741|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_pack_manifest_v3_compliant[youtube]|retire|Pack manifest schema_version 3|pack youtube|D10-json|config/astrid-beta-capabilities.json:1358|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_representative_executor_dispatches_external[iteration]|retire|representative executor external|iteration.assemble|D10-json|config/astrid-beta-capabilities.json:497|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_representative_executor_dispatches_external[moirae]|retire|representative executor external|moirae.moirae|D10-json|config/astrid-beta-capabilities.json:741|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_representative_executor_dispatches_external[youtube]|retire|representative executor external|youtube.youtube_audio|D10-json|config/astrid-beta-capabilities.json:1358|2026-12-12|unavailable (shallow clone)|no|-|-|3
portfolio|test_resolver_discovers_pack[iteration]|retire|resolver discovers pack|pack iteration|D10-json|config/astrid-beta-capabilities.json:497|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_resolver_discovers_pack[moirae]|retire|resolver discovers pack|pack moirae|D10-json|config/astrid-beta-capabilities.json:741|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_resolver_discovers_pack[youtube]|retire|resolver discovers pack|pack youtube|D10-json|config/astrid-beta-capabilities.json:1358|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_validator_accepts_pack[iteration]|retire|validator accepts pack|pack iteration|D10-json|config/astrid-beta-capabilities.json:497|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_validator_accepts_pack[moirae]|retire|validator accepts pack|pack moirae|D10-json|config/astrid-beta-capabilities.json:741|2026-12-12|unavailable (shallow clone)|no|-|-|1
portfolio|test_validator_accepts_pack[youtube]|retire|validator accepts pack|pack youtube|D10-json|config/astrid-beta-capabilities.json:1358|2026-12-12|unavailable (shallow clone)|no|-|-|1
zero-shim|test_iteration_does_not_write_run_sidecars[experiment_import]|retire|no run.json sidecars|iteration experiment_import run.py|D10-json|config/astrid-beta-capabilities.json:510|2026-12-12|unavailable (shallow clone)|no|-|-|13
zero-shim|test_iteration_does_not_write_run_sidecars[experiment_prepare]|retire|no run.json sidecars|iteration experiment_prepare run.py|D10-json|config/astrid-beta-capabilities.json:523|2026-12-12|unavailable (shallow clone)|no|-|-|13
creator-entry|test_changed_pack_declarations_pass_pack_validation|retire|validate fal pack|pack fal|D10-json|config/astrid-beta-capabilities.json:290 fal.fal_foley|2026-12-12|unavailable (shallow clone)|no|test_pack_intent_projection_keeps_creator_selection_clear fal-None assert|-|1
creator-entry|test_only_declared_generation_actions_carry_generation_publication|retire|fal generation_publication|pack fal|D10-json|config/astrid-beta-capabilities.json:290|2026-12-12|unavailable (shallow clone)|no|-|-|1
creator-entry|test_pack_intent_projection_keeps_creator_selection_clear|retire|fal purpose and do_not_use_for|pack fal manifest|D10-json|config/astrid-beta-capabilities.json:290,305 fal.h3_video|2026-12-12|unavailable (shallow clone)|no|same test fal-None assert|-|7
live-discovery|test_hype_inputs_are_typed_and_preserved_in_command|redundant|video_editing.hype typed inputs|video_editing.hype|D10-json|config/astrid-beta-capabilities.json:1285|2026-12-12|unavailable (shallow clone)|no|-|test_lookup_errors_offer_bounded_id_and_kind_recovery PASSED|23
live-discovery|test_networked_transcribe_sdk_dispatch_does_not_trip_orchestrator_guard|retire|editorial.transcribe dispatch|editorial.transcribe|D10-json|config/astrid-beta-capabilities.json:249|2026-12-12|unavailable (shallow clone)|no|-|-|13
live-discovery|test_networked_understanding_describes_credentials_and_outputs|retire|understanding network safety|understanding.audio_understand|D10-json|config/astrid-beta-capabilities.json:1102|2026-12-12|unavailable (shallow clone)|no|-|-|32
live-discovery|test_understand_dry_run_validates_mode_and_selected_modality|retire|understanding.understand dry run|understanding.understand|D10-json|config/astrid-beta-capabilities.json:1132|2026-12-12|unavailable (shallow clone)|no|-|-|32
canonical|CanonicalAliasTest::test_executor_api_uses_canonical_implementation|retire|editorial.transcribe in registry|editorial.transcribe|D10-json|config/astrid-beta-capabilities.json:249|2026-12-12|unavailable (shallow clone)|no|same test assertNotIn pin|-|1