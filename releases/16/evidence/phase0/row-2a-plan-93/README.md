<!-- Provenance: Codex worker R16-Q-06 (Terra) for the Release 16 Qualifier, 29 Nov 2026. Diagnostic dry run at Agent d3b94f28, not the frozen candidate. The Qualifier checked that the one failing id is also in Release 15 by-id/ci-dc45-primary-ids.txt (line 1034). -->
# R16-Q-06 — row 2a, Plan 93

29 November 2026. Diagnostic dry run on Agent `d3b94f28a0d0b2d7c8b87f17900b778e365b8dd9` (PR [#706](https://github.com/banodoco/astrid-agent/pull/706) merge), not the frozen release candidate. Row 2a remains **open**: fixture results do not establish the installed-candidate journey. The qualification bar is a working bar until the owner agrees it. Plan 94 94-B/F/H also cover this row and must be evaluated on the eventual candidate; this card defines the Plan 93 part, not a substitute for those proofs.

## Definition against Plan 93 Completion

All rows below are **re-run** under the qualification bar. The commands are the plan's existing focused proofs, not new test code. Run from the frozen Agent checkout after `bash /path/to/astrid-dev/env/agent-setup.sh`; substitute its adjacent environment and use `PYTEST_ADDOPTS=-rA bash /path/to/astrid-dev/env/agent-pytest.sh -q` followed by the exact arguments in the linked `.command` file. Capture stdout/stderr, exit status, candidate SHA, dependency pins, test IDs and any deselections in `releases/16/evidence/qualification-<sha8>/`. These pytest commands write their evidence to captured logs, not an installed journey receipt. Paths in the command files were checked in this checkout; pytest collection verifies node selectors. The command files and [runner](run-focused.sh) preserve the exact invocations. P1–P11 are the final review's packet proofs; CD-N1/2 are the post-join proof. They overlap.

| Completion item | Existing proof to re-run | Installed-candidate observation still required |
| --- | --- | --- |
| Running Desktop found, identified as that install, attached | [P1](logs/P1.command), [P5](logs/P5.command), [P6](logs/P6.command), [P8](logs/P8.command), [CD-N1](logs/CD-N1.command), [CD-N2](logs/CD-N2.command) | On Linux use an existing **Git** ComfyUI: record discovery, identity and endpoint, the target checks before calling it ready, consent before persistent attachment, and that setup retains the checked URL. Desktop itself is a Release 17 real-machine witness. |
| Closed Desktop: ask person to open, recheck and continue | [P5](logs/P5.command), [P8](logs/P8.command), [CD-N2](logs/CD-N2.command), [P11](logs/P11.command) | Record the actual stopped state and next action, person opening it, recheck of the same endpoint and continuation. Native Desktop is Release 17; do not infer its behavior from Linux Git or fixtures. |
| Stale registration: diagnose, delete nothing, offer reinstall or separate copy | [P5](logs/P5.command), [P8](logs/P8.command), [P10](logs/P10.command), [CD-N2](logs/CD-N2.command) | Record state, preserved files and truthful action; any separate-copy offer requires its own consent and availability. Desktop registration on Windows is Release 17. |
| Wrong responder, denied, multiple/ambiguous installs, declined consent stop at the right rung | [P6](logs/P6.command), [P7](logs/P7.command), [P8](logs/P8.command), [CD-N1](logs/CD-N1.command), [CD-N2](logs/CD-N2.command) | Record actual identity/ambiguity, one action or choice and unchanged placement on refusal. Timeout or unknown transport is inconclusive, not proof of closed. Real Desktop variants are Release 17. |
| Nothing reads ready without the observations | [P2](logs/P2.command), [P3](logs/P3.command), [P4](logs/P4.command), [P7](logs/P7.command), [P8](logs/P8.command), [CD-N2](logs/CD-N2.command) | Capture `generate targets --json` before and after checks, including `ladder.through`, stopped rung, reason and next action. `through=compatible` is endpoint-prefix readiness; compute, workflow and delivery are separate, unchecked facts unless positively observed. |
| Skills say `generate targets` and follow its next action | [P9](logs/P9.command), [P10](logs/P10.command), [P11](logs/P11.command) | Follow installed setup guide section 4; capture defaults, targets and scan, action/consent, model plan and application if needed, and setup outcome. Carry the ready recheck's exact endpoint through model planning and first-image command. P11 has no P9/P10 historical exclusion. |

CD-0's state inventory and assumed Desktop facts are in Plan 93 tasks; packets 01–04 cover the ladder, RS1 reviewed it, 05–06 were replaced by R93-B, 07–08 by R93-C, and 09–10 by R93-D. [CD-N, CD-J and R](https://github.com/banodoco/astrid-dev/blob/main/plans/93-comfyui-desktop-and-existing-environments/tasks.md) record their integrated proofs. The [final review](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7248560540) identified endpoint handoff and inconclusive transport gaps, subsequently proved in [R1.1](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7251614915) and [R1.2](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7252136556). CD-J reported 156 + 189 passes and 15 lane deselections at this merge; that historical proof is distinct from this run.

### Installed-candidate re-run protocol

On an authorized Linux installed build of the frozen tuple, identify and record the exact candidate and installed versions and existing Git ComfyUI path, endpoint and baseline files/settings. Use the installed launcher and guide section 4: `generate defaults --json`, `generate targets --json`, `generate scan --json`; save redacted full outputs in the qualification evidence. Observe discovery, require positive checks before ready, show the one next action, obtain the specified consent, and follow the guide to set up the existing endpoint. Record the exact checked endpoint through any model plan/apply and first-image request, without claiming image delivery unless actually observed. Exercise a controlled setup failure and retry through the product's own recovery path; record the failure, retained state, next action and successful retry, plus unchanged pre-existing files. Use an isolated, disposable fixture and record the injection and cleanup; do not damage the person's install. The exact failure seam and recovery command depend on the landed Plan 94 path and must be selected from its proofs, not invented here. Record the stopped/ambiguous/denied cases and placement before/after when supported. This journey is the bar's **re-run** gap; preparing a new harness would require Lead direction, not be silently called a plan tool. A CPU fixture or successful endpoint response alone does not close it.

Owner controls her own machine, installation/media and GPU use. No use of her machine is authorized here. Desktop, Windows and macOS real-machine cells, including real Windows registration facts and the Desktop editor witness, are Release 17; Linux installed Git is the Release 16 tier-1 obligation. Do not rent a pod or spend for this card.

## Dry run

Setup used [agent-setup.sh](../astrid-dev/env/agent-setup.sh), with its environment under `/home/user/codex/q6/astrid-agent.env`; [setup log](logs/setup.log) records Python 3.13.18, Runtime `686ca695469bda48cd40a70824c4ccef2a137284`, VibeComfy `55c3948212d23cf037fae8a4c6faad77d33e7279` and lifecycle `9f88ef7640bc664f697112d966ecefa123d44340`. Runner uses the prescribed clean environment and `-rA`. Each log includes the full pytest output and exit status. Setup or collection errors are **NO-RESULT**, never passes. The test runs are diagnostic at the landed head; they are not base/head comparison or freeze qualification.

| Selection | Result | Exit |
| --- | --- | --- |
| [P1](logs/P1.log) | 20 passed in 0.48s | EXIT=0 |
| [P2](logs/P2.log) | 117 passed in 2.09s | EXIT=0 |
| [P3](logs/P3.log) | 139 passed in 1.94s | EXIT=0 |
| [P4](logs/P4.log) | 176 passed, 2 deselected in 3.43s | EXIT=0 |
| [P5](logs/P5.log) | 116 passed in 1.29s | EXIT=0 |
| [P6](logs/P6.log) | 40 passed in 13.52s | EXIT=0 |
| [P7](logs/P7.log) | 175 passed in 2.36s | EXIT=0 |
| [P8](logs/P8.log) | 271 passed, 2 deselected in 5.60s | EXIT=0 |
| [P9](logs/P9.log) | 32 passed, 1 deselected in 1.15s | EXIT=0 |
| [P10](logs/P10.log) | 37 passed, 1 deselected in 1.77s | EXIT=0 |
| [P11](logs/P11.log) | 1 failed, 80 passed, 1 warning in 154.49s (0:02:34) | EXIT=1 |
| [CD-N1](logs/CD-N1.log) | 156 passed in 14.80s | EXIT=0 |
| [CD-N2](logs/CD-N2.log) | 189 passed, 15 deselected in 7.99s | EXIT=0 |

These counts are overlapping test executions. P11's exact failure is `tests/test_onboarding_one_home.py::test_shipped_skills_run_astrid_through_the_launcher_not_python_m`: the assertion flags `astrid/packs/runpod/docs/SKILL.md:69`, which uses `python3 -m astrid` for settings checkout/checkin. It is **not** the known #2257 flake `test_engine_custody.py::test_release_accepts_successful_free_reply[freejson]`; no acceptance or root-cause comparison with the Release 15 baseline is claimed. P11 ran the test that P9/P10 explicitly excluded. The previous final-review P11 passed at its earlier head; this exact-head result is a failure regardless of that historical proof. No skips or errors were reported in completed selections.

P9 and P10 each deselected `tests/test_onboarding_one_home.py::test_shipped_skills_run_astrid_through_the_launcher_not_python_m`. P4 and P8 each deselected these two integration IDs (determined by scoped default versus all-marker collection):

- `tests/core/generation/test_workflow_input_a01.py::test_workflow_inputs_cross_real_runtime_and_preserve_exact_source[False]`
- `tests/core/generation/test_workflow_input_a01.py::test_workflow_inputs_cross_real_runtime_and_preserve_exact_source[True]`

CD-N2's 15 deselected IDs, also derived from scoped collection, are:

- `tests/core/generation/test_generate_target_journey.py::test_attached_fixture_repeats_owned_cleanup_and_rejects_unowned_controls[/api/free-payload4]`
- `tests/core/generation/test_generate_target_journey.py::test_attached_fixture_repeats_owned_cleanup_and_rejects_unowned_controls[/interrupt-payload3]`
- `tests/core/generation/test_generate_target_journey.py::test_attached_fixture_repeats_owned_cleanup_and_rejects_unowned_controls[/queue-payload0]`
- `tests/core/generation/test_generate_target_journey.py::test_attached_fixture_repeats_owned_cleanup_and_rejects_unowned_controls[/queue-payload1]`
- `tests/core/generation/test_generate_target_journey.py::test_attached_fixture_repeats_owned_cleanup_and_rejects_unowned_controls[/queue-payload2]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_cli_dry_run_preserves_unreachable_saved_human_target`
- `tests/core/generation/test_generate_target_journey.py::test_f02_sdk_bound_target_failure_is_read_only[env]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_sdk_bound_target_failure_is_read_only[global]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_sdk_bound_target_failure_is_read_only[repo]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_sdk_bound_target_failure_is_read_only[request]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_successful_dry_run_keeps_saved_identity_and_does_not_admit[env]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_successful_dry_run_keeps_saved_identity_and_does_not_admit[global]`
- `tests/core/generation/test_generate_target_journey.py::test_f02_successful_dry_run_keeps_saved_identity_and_does_not_admit[request]`
- `tests/core/generation/test_generate_target_journey.py::test_public_image_command_registers_view_bytes_and_canonical_receipt[catalog]`
- `tests/core/generation/test_generate_target_journey.py::test_public_image_command_registers_view_bytes_and_canonical_receipt[saved]`

Collection logs are retained in `logs/collect-p8-*.log` and `logs/collect-cdn2-*.log`. An accidental unrestricted collection was started while the CD-N2 argument file did not yet exist and interrupted before any test execution; [its log](logs/collect-all.log) is **NO-RESULT**. A second accidental collection was also interrupted ([log](logs/collect-default.log)); it is **NO-RESULT**. Neither supplies a suite result. All 13 command files' test paths exist at this commit; node selectors in the completed runs collected successfully.


## Not verified and questions for the Lead

- Installed Linux Git discovery, setup, failure/recovery and the eventual frozen tuple were not run. **Recommendation/default:** keep row 2a open until a recorded installed journey and Plan 94's 94-B/F/H candidate proofs are complete. The latter were not all landed at this checkout; check the frozen tree before selecting their commands.
- What is the safe controlled failure and exact retry for the landed Plan 94 setup path, and who supplies the Linux install? **Recommendation/default:** use the existing 94-B/F/H product flow on an isolated disposable Git install, retain before/after evidence, and do not substitute a simulated pytest failure; route missing capability to the Lead.
- How should Linux exercise a closed/stale/ambiguous state when native Desktop belongs to Release 17? **Recommendation/default:** qualify applicable Git states on the installed Linux candidate, retain the Desktop CPU fixture proof, and explicitly defer native Desktop cells to Release 17 without claiming those fixtures are real-machine evidence.
- P9/P10 explicitly deselect one historical launcher test and the repository's integration selection removes tests in relevant runs. **Recommendation/default:** retain and report those exclusions, retain the unexcluded P11 failure for the launcher test, and require the separately owned integration lane at freeze; no silent pass for missing IDs.
- The exact owner authorization and environment for install/media or GPU-dependent first image have not been obtained. **Recommendation/default:** use an authorized Linux CPU path for the row's possible checks, record unexecuted work, and ask the owner through the Lead for any reserved resource. Real GPU generation is separately row 2e.

RUN-STATUS: DONE
- Qualifier note: `tests/test_onboarding_one_home.py::test_shipped_skills_run_astrid_through_the_launcher_not_python_m` is in Release 15's failing-id file (`releases/15/evidence/qualification-cc1d48f0/by-id/ci-dc45-primary-ids.txt`, line 1034), so it is inherited, not a new failure.
