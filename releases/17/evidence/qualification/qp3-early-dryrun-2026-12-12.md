# QP-3 early dry-run — 12 Dec 2026

Records only. No candidate verdict, no freeze. Plain CPU, no GPU, no paid service, no owner machine, no hosted dispatch. Scope: what had landed on `release/17/main` at these heads (read 12 Dec ~20:55 UTC):

| Repo | `release/17/main` head |
|---|---|
| astrid-agent | `f7efe996fec5c32a7d6be3f73211ed6a4362282d` |
| astrid-runtime | `6887d5ffa3791ea2751a3b3cac453f561c82bd47` |
| astrid-app | `bf30631f044350cb0d787000d384cd15fe1775af` |
| vibecomfy | `e096789c45ad0446c513cc5a4f919ef647053373` |

Each ran from a fresh shallow clone with the repo's own `env/*-setup.sh`; no product file was changed (vibecomfy `git status` clean). N units (Muse Ember) ran the commands; the Qualifier re-derived the result lines and the failing-ID comparisons below from the raw logs.

## Witness results

| Witness (existing, by id) | Q rows | Command | Head | Result |
|---|---|---|---|---|
| VibeComfy fast suite, row 1d | Q1 | `PYTEST_ADDOPTS=-rA bash ../astrid-dev/env/vc-pytest.sh -q --tb=short <the 21 FAST_PYTEST files, tests/test_coverage_policy.py, six FAST_POLICY_TESTS selectors>` exactly as in `releases/16/evidence/reference-r15/vibecomfy-fast/README.md` | vibecomfy `e096789c` | 9 failed, 758 passed, 9 skipped in 354.96 s. The 9 failing ids are identical to the Release 15 reference ids (diff empty). Same totals as the R15 reference (758/9/9). |
| Runtime lease, fail-closed, delegation and conformance tests | Q7 | `PYTEST_ADDOPTS=-rA bash ../astrid-dev/env/runtime-pytest.sh -q --tb=short tests/test_runtime_lease_expiry_reads.py tests/test_fail_closed_g28.py tests/test_runtime_child_delegation.py tests/test_a5_runtime_conformance.py` | runtime `6887d5ff` | 313 passed, 0 failed. |
| Agent restart, settlement-liveness, fail-closed and bridge tests | Q7 | `PYTEST_ADDOPTS=-rA bash ../astrid-dev/env/agent-pytest.sh -q --tb=short tests/integrations/test_generic_host_runtime_restart.py tests/core/execution/test_bug14_settlement_liveness.py tests/core/execution/test_fail_closed_g28.py tests/core/execution/test_generic_host_child_bridge_d18.py tests/core/execution/test_delegated_publication_transport_g31.py` | agent `f7efe996` | 8 failed, 393 passed, 457 deselected in 147.91 s. All 8 failing ids are in `2026-12-11-agent-122/preexisting.txt` and `full-unit-inherited.txt` (the 90 inherited failures); none is new. ids: [list](qp3-q7-agent-failing-ids-2026-12-12.txt). |

Notes:

- The 457 deselected tests come from the repo's own pytest configuration; the reason was not examined.
- "Inherited" means the failure is also recorded on the served Release 16 run; it is not a pass. Four of the eight are the cancelled, lease and source rechecks between upload and admission, which is the Q7 leg (failed/cancelled/lease-lost task); they stay a red Q7 witness until fixed or dispositioned by the owner lane.
- Not run here: Q1 whole-run CI and Lanes, App Vitest/E2E, the heavy-timeline driver (needs a Chrome path and a render fixture), the journey and hosted workflows (hosted runner; each needs a Lead GO naming the exact workflow and ref). Reading existing runs needs nothing.

## Witnesses named in the checklist and Plan 115 (N unit, spot-checked)

The table is the N unit's inventory, built only from `checks.md`, Plan 115 `checks.md` and `tasks.md`. Spot-checked against Plan 115 `checks.md` lines 91, 92, 94 and 104. Entries marked NOT STATED name a witness without an exact command in those files.


Scope: witnesses are exact test-id, test-file path, workflow-file, script, make-target or command strings named in `checks.md`, `p115-checks.md` or `p115-tasks.md`; bare plan numbers, issue/PR numbers, run ids, SHAs and evidence paths are not counted. Commands are copied verbatim, placeholders included; `NOT STATED` means the file states no exact command for that witness (several dry-run cells say "unknown"). Repo and needs are taken from stated `-R` repo, workflow, hosted/local, GPU or paid text, else `UNKNOWN`. Q mapping follows the `checks.md` checklist joins, expanding Plan 115 rows named there (1a–d to Q1, row 4 to Q5, Tier 2 to Q12).

| Q row(s) | witness | exact command or workflow | repo | needs | source file:line |
| --- | --- | --- | --- | --- | --- |
| Q1 | `env/baseline-diff.py` | `python3 -I env/baseline-diff.py --baseline r15=<FULL_R15_LOGS> --candidate <FULL_T_LOGS> --strict --out <DIR>`; `python3 -I env/baseline-diff.py --baseline r15=<R15_LOG> --candidate <T_LOG> --strict --out <DIR>` | other | plain CPU | p115-checks.md:54 |
| Q1 | `ci.yml` | `gh workflow run ci.yml -R banodoco/astrid-agent --ref <AGENT_SHA>` | agent | hosted runner | p115-checks.md:91 |
| Q1 | `lanes.yml` | `gh workflow run lanes.yml -R banodoco/astrid-agent --ref <AGENT_SHA> -f launcher_ref=<PINOKIO_SHA>` | agent | hosted runner | p115-checks.md:91 |
| Q1 | `test.yml` | `gh workflow run test.yml -R banodoco/astrid-app --ref <APP_SHA>` | app | hosted runner | p115-checks.md:92 |
| Q1 | `lanes.yml` | `gh workflow run lanes.yml -R banodoco/astrid-app --ref <APP_SHA>` | app | hosted runner | p115-checks.md:92 |
| Q1 | `e2e.yml` | `gh workflow run e2e.yml -R banodoco/astrid-app --ref <APP_SHA>` | app | hosted runner | p115-checks.md:92 |
| Q1 | `scripts/qualification/app_test_ids.py` | `python3 scripts/qualification/app_test_ids.py extract <LOG> > <CAND.tsv>`; `python3 scripts/qualification/app_test_ids.py diff <BASE.tsv> <CAND.tsv> --strict` | app | plain CPU | p115-checks.md:92 |
| Q1 | Full Runtime CI | NOT STATED | runtime | hosted runner | p115-checks.md:93 |
| Q1 | `env/vc-pytest.sh` | `PYTEST_ADDOPTS=-rA <astrid-dev>/env/vc-pytest.sh <FAST_PYTEST paths> <FAST_POLICY_TESTS selectors> > <LOG> 2>&1` | vibecomfy | plain CPU | p115-checks.md:94 |
| Q2 | `CD-J` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:55 |
| Q2 | `94-B, 94-F, 94-H` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:55 |
| Q2, Q4 | Plan 67 `R` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:58 |
| Q2, Q4, Q6, Q10 | `94-I` | NOT STATED | UNKNOWN | UNKNOWN | checks.md:60 |
| Q2, Q4, Q10 | `94-J` | NOT STATED | UNKNOWN | UNKNOWN | checks.md:75 |
| Q3 | `38-RS` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:56 |
| Q3 | `scripts/journey_update_rollback.py` | NOT STATED | agent | UNKNOWN | p115-checks.md:60 |
| Q3, Q10, Q12 | `journey.yml` | `gh workflow run journey.yml -R banodoco/astrid-agent --ref '<FETCHABLE_WORKFLOW_REF>' -f update_rollback_only=true -f served_release='<SERVED_RELEASE>' -f served_app_sha='<SERVED_APP_SHA>' -f candidate='<CANDIDATE_JSON>' -f old_launcher_ref='<OLD_LAUNCHER_SHA>' -f stopped_path_agent_ref='<STOPPED_PATH_AGENT_SHA>'`; `gh workflow run journey.yml -R banodoco/astrid-agent --ref <AGENT_SHA> -f candidate='<CANDIDATE_JSON>' -f old_launcher_ref='<OLD_LAUNCHER_SHA>' -f stopped_path_agent_ref='<STOPPED_PATH_AGENT_SHA>'` | agent | hosted runner | p115-checks.md:100 |
| Q3 | `direct-linux-r15-update-now` (29-J1) | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:60 |
| Q4 | `CC-13a to CC-15` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:58 |
| Q4 | `engine_deps` lane | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:58 |
| Q4, Q5 | `LM-1 to LM-6, LM-R` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:57 |
| Q4, Q9 | `astrid generate` | NOT STATED | UNKNOWN | GPU; paid | p115-checks.md:59 |
| Q5 | `row4-agent-writes-open.yml` | `gh workflow run row4-agent-writes-open.yml -R banodoco/astrid-agent --ref '<FETCHABLE_WORKFLOW_REF>' -f app_ref='<APP_SHA>' -f agent_ref='<AGENT_SHA>'` | agent | hosted runner | p115-checks.md:101 |
| Q5 | `tests/editing_conformance/` | NOT STATED | agent | hosted runner | p115-tasks.md:12 |
| Q5 | `track.create` | `gh workflow run row4-agent-writes-open.yml -R banodoco/astrid-agent --ref '<FETCHABLE_WORKFLOW_REF>' -f app_ref='<APP_SHA>' -f agent_ref='<AGENT_SHA>'` | agent | hosted runner | p115-checks.md:76 |
| Q5 | `track.set` | `gh workflow run row4-agent-writes-open.yml -R banodoco/astrid-agent --ref '<FETCHABLE_WORKFLOW_REF>' -f app_ref='<APP_SHA>' -f agent_ref='<AGENT_SHA>'` | agent | hosted runner | p115-checks.md:76 |
| Q6 | `122 I2–I4/I8–I11` | NOT STATED | UNKNOWN | UNKNOWN | checks.md:38 |
| Q6, Q12 | `scripts/qualification/heavy_timeline.sh` | `SAVE_LOOP_CHROME=<ABS_CHROME> scripts/qualification/heavy_timeline.sh --app <APP_CHECKOUT> --ref <APP_SHA> --out <DIR> --runs 1` | app | plain CPU | p115-checks.md:104 |
| Q9 | `94-P` | NOT STATED | UNKNOWN | UNKNOWN | checks.md:41 |
| Q9 | `runpod-lifecycle` | NOT STATED | UNKNOWN | GPU; paid | p115-tasks.md:14 |
| Q10, Q12 | `direct-journey.yml` | `gh workflow run direct-journey.yml -R banodoco/astrid-app --ref <APP_SHA> -f agent_ref=<AGENT_SHA> -f runtime_ref=<RUNTIME_SHA>` | app | hosted runner | p115-checks.md:103 |
| Q12 | `windows-journey.yml` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:103 |
| Q1, Q11 | `R16-31-1, -3 to -6` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:62 |
| Q12 | `CS-12 and conditional CS-14` | NOT STATED | UNKNOWN | UNKNOWN | p115-checks.md:105 |

## Q rows with no existing witness named

- **Q7** — checks.md:39 names only plan numbers (`38`, `122`), the phrase "existing Pinokio proof" and issue numbers; no test id, test file path, workflow file, script, make target or command for the failed/cancelled/lease-lost recovery leg in any of the three files.
- **Q8** — checks.md:40 names only "15/123 deferred to Release 18" (Tier 3 / N/A); no test id, test file path, workflow file, script, make target or command in any of the three files.


## Gaps and cards

- **Q7:** `checks.md` names no witness, but the repos hold relevant existing tests; the three runs above are the first by-id record. Recommended: name them in `checks.md`. This is not a harness gap, so no card.
- **Q8:** deferred to Release 18; no witness is expected.
- **NOT STATED entries** (for example `94-I`, `94-J`, `38-RS`, `scripts/journey_update_rollback.py`, `windows-journey.yml`): command unknown from the checklist files. Whether each is missing or merely undocumented is not yet established; no gap card is raised until that is read from the plan and repo. None is claimed missing here.
- Cards raised: none.

## Addendum: documented witnesses resolved from the NOT STATED list (12 Dec)

An N unit searched Plans 94, 38, 122, 115 and 124 and the file lists of the four checkouts (spot-checked: every cited path below exists in the astrid-agent checkout at `f7efe996`). These plan-documented witnesses were then run once each on plain CPU with `env/agent-pytest.sh` in place of the plan's `PYTHONPATH` form (`94-H`'s `scripts/generate_setup_skill_mirror.py` was not run: it rewrites files).

| Witness | Selection | Result at agent `f7efe996` |
|---|---|---|
| 94-B | five files at `plans/94-…/tasks.md:106` | 2 failed, 136 passed, 1 warning (287.48 s) |
| 94-F | five files at `tasks.md:109` | 2 failed, 151 passed (46.10 s) |
| 94-H | five files at `tasks.md:111` | 76 passed, 1 warning (156.99 s) |
| 122 I9 | two selectors at `items.md:59` | 2 passed |
| 122 I3 | `tests/packs/rendering/test_remotion_attempt_temp.py::test_sweep_122_i3_long_data_root` | 1 skipped, exit 1: "needs a non-root user"; not exercised, not a pass |
| 94-P | `tests/integrations/test_runpod_dry_live_seam.py` | 7 deselected, exit 5: the repo's default `-m` expression deselects them; not exercised, not a pass |

The four failures (`test_download_compute_gate.py::test_r112_live_external_imports_refuse_before_link_or_fetch[False]` and `[True]`, `test_computes_rung.py::test_r112_live_prestartup_mismatch_cannot_borrow_isolated_success`, `test_computes_rung.py::test_r112_actual_selected_process_is_a_justified_positive_control`) are in none of the recorded inherited lists (`preexisting.txt`, `full-unit-inherited.txt`). They also fail in the plan's own form `PYTHONPATH=.:../astrid-runtime:../vibecomfy python -m pytest …` (4 failed in 2.96 s). Each failure message is `ModuleNotFoundError: No module named 'astrid'` raised by a `main.py` that the test's live fixture runs in a subprocess. The cause is therefore probably this worker environment, but that is **not established**. Hosted CI on `f7efe996` was cancelled (only `boundary` succeeded, `unit` failed) and gives no by-id result for these tests. Classification: unclassified, not a regression claim, not a pass. Needed: read these four ids from a complete hosted CI run on this head, or a run with an environment where the fixture can import `astrid`.

Not exercised on plain CPU and therefore still open: 122 I3 (needs a non-root user), 94-P (deselected by default; the no-spend negatives are not run), 94-I and 94-J (no command: evidence and a manual tester loop), 38-RS (Runtime #136 + #137 commands not run here).

Documentation gaps found (witnesses with no command in the checklist files): 94-I (matrix evidence only), 94-J (manual loop), Plan 67 R, CC-13a to CC-15, `engine_deps` lane, LM-1 to LM-6 and LM-R, CD-J, 29-J1, R16-31-x, CS-12 and CS-14 (their plans are not in the provided plans directory or say "not landed"). They are not shown missing; the owners' plans must be read. Gap cards raised: still none.
