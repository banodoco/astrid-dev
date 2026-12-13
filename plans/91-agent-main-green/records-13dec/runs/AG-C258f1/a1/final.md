Changed: [test_core_import_authority.py](/home/user/wt/91-AG-C258f1/tests/stage1/test_core_import_authority.py) dry-run now invokes `generation.generate_audio` with manifest inputs `mode`, `model`, `execution` and `prompt` instead of `understanding.understand`; the retired `test_sdk_orchestrator_dry_run_is_manifest_only` function is deleted.

Changed: [test_generic_host_process_bootstrap_luna.py](/home/user/wt/91-AG-C258f1/tests/stage1/test_generic_host_process_bootstrap_luna.py) `--pack-root` now points at `astrid/packs/generation` instead of `astrid/packs/editorial`; all readiness assertions are unchanged.

Why: Cause confirmed as the orchestrator's reading. Kind stale-test for the dry-run and bootstrap ids. Kind retired for the orchestrator id. Source: astrid-agent `97feee116` (1 Nov 2026) and `ee39c2eb5` (9 Nov 2026, 'Matrix: packs that moved to poms_packs are optional and name their pack') record understanding and editorial as external in `astrid/resources/astrid-beta-capabilities.json`. The tests last changed substantively at `ad9f131cf` (31 Aug 2026) and `cebd5f3b8` (8 Sep 2026). Retired source: `3079370d5` (9 Nov 2026, Plan 32 T6b-3) removed `h3_av.transform`.

Why: Prune row (tab-separated): stage1 | tests/stage1/test_core_import_authority.py::test_sdk_orchestrator_dry_run_is_manifest_only | retire | "Orchestrator previews use the same runtime-free admission boundary. ``h3_av.transform`` is the only capability still registered as an orchestrator; ``video_editing.hype`` is now an executor action." assert ==["True","[]","[]","False"] | h3_av.transform builtin local orchestrator | commit | 3079370d5 | 2026-11-09 | f7efe996f 2026-12-12 (substantive ad9f131cf 2026-08-31) | no - checked `astrid.invoke('h3_av.transform', kind='orchestrator', dry_run=True)` refuses with CapabilityNotFoundError and `astrid/packs/h3_av/pack.yaml` has no actions | tests/core/test_orchestrator_manifest_schema.py::test_no_builtin_local_orchestrator_remains_and_every_pack_manifest_validates_against_json_schema | yes | 36

Ids now passing: `test_sdk_dry_run_is_manifest_only_and_does_not_load_runtime_authority` and `test_generic_host_process_preflights_and_reports_readiness`. The orchestrator id is deleted and no longer collects.

Still failing: none.

Proof: Before any change, `bash scripts/worker-env/agent-pytest.sh -v -rA` on the 3 ci ids gave 3 failed (CalledProcessError at the dry-run ids and `assert 0 > 0` at bootstrap line 54).

Proof: After the change, the same script on the 2 retargeted ids gave 2 passed.

Proof: `--collect-only` on both touched files plus `tests/core/test_orchestrator_manifest_schema.py` gave 26 collected cleanly. The whole files plus the covering file gave 26 passed.