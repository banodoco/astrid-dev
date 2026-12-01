<!-- Provenance: produced by Codex worker R16-Q-73 for the Release 16 Qualifier (r16-qualifier) on 1 December 2026 at 05:56-06:10Z, read-only on every repository and service (a refresh of the 30 November sheet from the then-current release/16/main heads: Agent cf0708b1, App a8f17558, Runtime 1c90c743, VibeComfy aac61ea9). Heads move: re-fetch at 08:00Z on Wed 2 Dec. Not evidence of any run. -->
# Release 16 dry run — Wed 2 Dec, 08:00Z

Refreshed 1 Dec 2026 at 05:58Z from fetched source; originally prepared 30 Nov; diagnostic only, never Phase 1 evidence. Report each row by 18:00Z as `ready`, `failing (why)`, or `missing (what; plan waited on)`, with run ID and actual tuple. This is a preparation, not a claim that any command has run. Re-fetch and re-resolve all heads at 08:00Z; if any changes, recalculate affected inputs. Check active CI before each dispatch; dispatch one at a time. The commands below are for the authorized Qualifier on Wednesday, not actions taken by this preparation worker.

## Harness checklist

- [ ] Record the actual installed identities: App pins can install a different Runtime than the branch head. Do not call an unaligned tuple T.
- [ ] Rebuild fixture media from the repository recipe before installation; host ffmpeg is removed by the hosted driver for provenance. Never rely on a fixture held only in a prior container.
- [ ] Forward prior harness fixes; use full fetchable SHAs, independently observed served App identity, and hashes of exact manifest and all three bootstrap bytes.
- [ ] The direct update leg does not exercise Pinokio launch or the separate stopped path; provenance inputs do not prove those paths. Interim and hosted offline results do not prove a frozen installed tuple.
- [ ] The worker-scoped failure must trigger the product health check and real rollback; inspect linked worker, request, transaction, traceback, refusal witness, phase order, restored identities and projections, not a simulated rollback or wrapper status. `update` and `failure` describe the same forced operation.
- [ ] Check cleanup and final lifecycle gate even on failure. Missing or skipped stages and receipt validation errors fail closed. `post_update_identity: not-run` is a known legacy field; inspect receipt validation instead. Older served releases are not covered; 90-second health window and fixture limits remain claims left.
- [ ] Compare full jobs and all shards by distinct IDs; missing IDs are red until explained. Empty VibeComfy hosted IDs are not a pass. App R15 passing Vitest IDs do not exist in its logs.

## Identity and prerequisites

Previously observed 30 Nov heads: Agent `3160bc6e6c40bd752c4244ff80acd1a88dd95995`; App `c4d13c9842bdb0aacb20651d24c8bd356e769dd7`; Runtime `7e0a7eb26e5b40b661f7c0bd3738652f8e593060`; VibeComfy `55c3948212d23cf037fae8a4c6faad77d33e7279`. **Changed 1 Dec:** all four heads. Re-fetched `release/16/main` at 05:58Z 1 Dec 2026: Agent `cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04`; App `a8f175583d94d42c6d637189743816b11dd126a2`; Runtime `1c90c7436363725af57eb9434d6e681e4b6fd3e7`; VibeComfy `aac61ea904aee9418d8d10e1efbdd827eb9c5106`. These are branch heads, **not an aligned install**: App manifest is still release 15 and pins Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` and Runtime `686ca695469bda48cd40a70824c4ccef2a137284`; Agent `runtime.lock.json` pins Runtime `59a4bb28c645a7df7aea710c90494ed313c728b4`, distinct from the App lock and manifest Runtime `686ca695469bda48cd40a70824c4ccef2a137284` and the Runtime head. The App manifest and Agent engine pin select VibeComfy `55c3948212d23cf037fae8a4c6faad77d33e7279`. No R16 candidate Pinokio pin was found: Pinokio main and the R15 launcher are `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`, but there is no `release/16/main` branch or recorded R16 selection. The Lead schedule comment was read via public GET; its PR-open deadlines are not proof of landing: Plan 93 PACK-DELIVERY Tue 12:00Z; Plan 66 Tue 18:00Z; Plan 38 Agent half Wed 06:00Z; Plan 79 Wed 12:00Z; Plan 67 NKD Wed 18:00Z; Plan 93 Desktop Wed 18:00Z; Plan 31 rehearsal on frozen tuple.

Reference: release 15 Agent `dc45d97c6bc2734cbfb9b2a25b43cb40ed5757e5` (CI 45658943056, Lanes 45658943220); App `cc1d48f016fde55ad6b0609c619d8a4bcec56823` (Tests 45668919908, Lanes 45668919952, E2E 45668919978); Runtime `686ca695469bda48cd40a70824c4ccef2a137284` (CI 45534428426); VibeComfy `55c3948212d23cf037fae8a4c6faad77d33e7279`. References live in astrid-dev `releases/15/evidence/qualification-cc1d48f0/by-id/` and `releases/16/evidence/reference-r15/`.

On Wednesday resolve each ref with `git fetch origin release/16/main` and `git rev-parse origin/release/16/main` in each checkout, save the timestamp, SHAs, actual pins, manifest and artifact hashes. `--ref` dispatch must name a fetchable branch or tag accepted by Actions; confirm the run's `head_sha` equals the recorded SHA before using it. GitHub requires a dispatchable workflow to exist on the default branch. Do not assume a branch-only workflow is dispatchable. Results go under `releases/16/evidence/qualification-<agent-sha8>/<row>/` via the Qualifier's authorized evidence process, including complete logs, run IDs, tuple, receipts and limits. Scratch paths below are examples on the Qualifier's machine, not existing outputs.

**Candidate preparation — missing: Plan 31 integration, aligned pins, candidate Pinokio and a fetchable generated App commit.** A local exception rehearsal was performed 1 Dec; see `render-log.md`. Its successful checks use the old App tuple and do not establish alignment. The steps below remain the intended preparation after the prerequisites land. On current astrid-dev main `scripts/release_record.py` does not exist; R16-31-1/-5 exist on the plan branch only, and App release head still has release 15 pins. Do not invent an integrated manifest or hash. Once those land and pins align, Plan 31 R16-31-6 says: in a scratch astrid-dev worktree make `releases/16.md` Final with the current App manifest tuple, version `0.1.0`, versions 1–15 `0.0.1`–`0.0.15`, 16 `0.1.0`, and the R15 required floor and reason; commit locally. Then:

```sh
python3 scripts/release_record.py check 16
python3 scripts/release_record.py render 16 --source "$(git rev-parse HEAD)" --out /tmp/r16-install-manifest.json
# In a scratch App checkout at its recorded release head:
cp /tmp/r16-install-manifest.json public/install-manifest.json
git commit -qam rehearsal
node scripts/installer/pin.mjs --check
node scripts/installer/release-guard.mjs "$(git rev-parse origin/main)" HEAD --pins
sha256sum public/install-manifest.json public/install public/install.sh public/install.ps1
# In an Agent checkout at T:
python3 -c 'import json,sys; from astrid.installer.tools import validate_manifest; validate_manifest(json.load(open(sys.argv[1])))' /tmp/r16-install-manifest.json
# Back in the scratch astrid-dev checkout:
python3 scripts/release_record.py verify 16 --source <scratch-dev-commit> --app <scratch-app-path> --ref HEAD
```

Record the exact scratch App commit, source record commit, all hashes and the base App head separately. Build `candidate` JSON with full `agent`, `app`, `runtime`, `pinokio`, `manifest_sha256`, and `artifacts` object whose keys are `public/install`, `public/install.sh`, `public/install.ps1`. The rendered manifest `app.sha` is the pre-copy App source; candidate JSON `app` is the distinct fetchable generated-copy commit. The driver hashes the four committed Git blobs at that commit, so a scratch manifest hash paired with today’s App head fails. The `app` identity must be fetchable by the hosted driver and match the manifest/artifact bytes; a local-only rehearsal commit is not fetchable. **unknown: a permitted fetchable interim App artifact route that both preserves read-only constraints and satisfies the hosted driver; resolve with the Lead before dispatch.** Do not push. Plan 31's rehearsal alone does not create a hosted candidate.

Last successful Actions runs from unauthenticated public GET, elapsed `updated_at - created_at` (different commits/events; not guaranteed full coverage): Agent CI 46178903562 14m51s; Agent Lanes 44586338143 32m26s; App Tests 45534214829 21m14s, Lanes 40375302024 31m13s, E2E 39997156735 61m18s; Runtime CI 46048477152 45s (workflow_dispatch, verify job coverage before using as an estimate); App Direct Journey 46536106266 12m37s (PR); Agent journey 46336328374 12m47s. Job timeouts are caps, not estimates; recheck actual run coverage. Classify absent input, artifact, plan, incomplete job or inaccessible workflow as `missing`, not success; a test or gate with contrary evidence is `failing` with the actual cause; `ready` requires complete applicable evidence and no unexplained new failures. Classify inherited failures explicitly against R15 and retain limits.

## 1a — Agent whole runs

**Landing / preparation status (1 Dec): missing: fresh whole runs and launcher pin.** No row has been run by this preparation.

Tuple: Agent T, launcher T; reference Agent R15. Landing: comparison tool/reference ready; candidate run pending. At observed SHA the actual `ci.yml` dispatch has no inputs; `lanes.yml` takes optional `launcher_ref`.

```sh
gh workflow run ci.yml -R banodoco/astrid-agent --ref release/16/main
gh workflow run lanes.yml -R banodoco/astrid-agent --ref release/16/main -f launcher_ref="$PINOKIO_SHA"
python3 -I /home/user/astrid-dev/env/baseline-diff.py --baseline r15="$R15_COMPLETE_LOGS" --candidate "$T_COMPLETE_LOGS" --strict --out "$OUT/1a"
```

`PINOKIO_SHA`, whole-job log paths: unknown: obtain from recorded pin and downloaded complete CI/Lanes logs. Comparator accepts comma-separated log paths for each whole run. Check distinct IDs and `new`, `gone`, error output in comparator directory; inspect jobs without test results separately. Installed Lanes artifact `installed-wheel-receipt-<run_id>-<attempt>` contains `RECEIPT.json`, `SHA256SUMS`, `inner-exits.txt`, `selector.junit.xml`.

## 1b — App whole runs

**Landing / preparation status (1 Dec): missing: fresh whole runs and complete comparisons.** No row has been run by this preparation.

Tuple App T, reference App R15. App #417 had landed by `c4d13c9`; the head is now `a8f1755`. `test.yml` has optional `p61_real_run` (default false); `lanes.yml`, `e2e.yml` have no dispatch inputs.

```sh
gh workflow run test.yml -R banodoco/astrid-app --ref release/16/main
gh workflow run lanes.yml -R banodoco/astrid-app --ref release/16/main
gh workflow run e2e.yml -R banodoco/astrid-app --ref release/16/main
python3 /home/user/astrid-dev/scripts/qualification/app_test_ids.py extract "$T_VITEST_LOG" > "$OUT/1b/candidate.tsv"
python3 /home/user/astrid-dev/scripts/qualification/app_test_ids.py diff /home/user/astrid-dev/releases/16/evidence/reference-r15/app-release-15-cc1d48f0-vitest-counts.tsv "$OUT/1b/candidate.tsv" --strict
```

Inspect `vitest-json-reports`, `quick-journey`, Playwright result artifacts and all full jobs including E2E and Lanes. **unknown: candidate JSON comparison command and full E2E/Lanes comparator; read #417 artifact/extractor.** R15 supplies per-file counts and failing names, not passing IDs; a green per-file diff cannot establish the literal all-ID bar. R15 four extension-visual tests did not run; SDK boundary did not run separately.

## 1c — Runtime whole run

**Landing / preparation status (1 Dec): missing: fresh whole run and comparison.** No row has been run by this preparation.

Tuple Runtime T; reference Runtime R15. Runtime reference landed #2254. `ci.yml` accepts optional `agent_sha`; explicitly bind T Agent:

```sh
gh workflow run ci.yml -R banodoco/astrid-runtime --ref release/16/main -f agent_sha=cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04
python3 -I /home/user/astrid-dev/env/baseline-diff.py --baseline r15="$R15_COMPLETE_LOGS" --candidate "$T_COMPLETE_LOGS" --strict --out "$OUT/1c"
```

Substitute re-resolved Agent SHA. The `agent_sha` override does not bind every job: `windows-realm-publication` hardcodes `ff40f2c684fc7ce22e42a5cacda5c63a0c8800a9`, and another job hardcodes `4866090edcce7df31d1f0e03cf2354b878e94105`; inspect each checkout. Inspect full job logs and `test-results-unit-all-*`, `test-results-sandbox-process-control-all-*`, `test-results-portability-lifecycle-all-*`, including checkout identities. Reference has 507 distinct failing/error IDs; no-result jobs are not passing.

## 1d — VibeComfy local fast suite

**Landing / preparation status (1 Dec): missing: fresh candidate and baseline comparison.** No row has been run by this preparation.

Tuple: R15 VibeComfy `55c3948212d23cf037fae8a4c6faad77d33e7279`; branch candidate `aac61ea904aee9418d8d10e1efbdd827eb9c5106`. Changed since 30 Nov; compare both. Hosted `ci.yml` has no dispatch; its historical unit job failed before pytest. Use separate clean checkouts and the same baseline Makefile selection on both. Two complete local baselines took 5m49s and 5m59s, excluding setup.

```sh
# In each checkout, save the complete output to a different log. Selection from R15 Makefile:
PYTEST_ADDOPTS=-rA /home/user/astrid-dev/env/vc-pytest.sh -q --tb=short \
 tests/test_workflow_bundle_imports.py tests/test_cli_loader.py tests/test_import_command.py tests/test_node_command.py tests/test_node_source.py tests/test_scratchpad_loader.py tests/test_virtual_wire_round_trip.py tests/test_strict_ready.py tests/test_strict_ready_gate.py tests/test_porting_workbench.py tests/test_porting_inventory.py tests/test_cli_misc.py tests/test_cli_sources_workflows_nodes.py tests/test_porting_convert.py tests/test_plugin_discovery.py tests/test_agent_acceptance.py tests/test_comfy_nodes_agent_backend_spine.py tests/test_porting_edit_apply.py tests/test_porting_edit_ops.py tests/test_porting_edit_corpus.py tests/test_porting_ui_materialize.py tests/test_coverage_policy.py tests/test_v26_canonical_parity.py::test_canonical_parity_reports_hash_mismatch tests/test_v26_canonical_parity.py::test_canonical_parity_reports_missing_and_extra_templates tests/test_v26_canonical_parity.py::test_canonical_parity_rejects_new_unbuildable_template tests/test_v26_canonical_parity.py::test_canonical_parity_update_rewrites_baseline tests/test_v26_canonical_parity.py::test_canonical_parity_update_refuses_unbuildable_template tests/test_v26_canonical_parity.py::test_canonical_parity_excludes_manual_templates --cov=vibecomfy --cov-report=term-missing --cov-report=xml > "$LOG" 2>&1
python3 -I /home/user/astrid-dev/env/baseline-diff.py --baseline r15="$R15_LOG" --candidate "$T_LOG" --strict --out "$OUT/1d"
```

Prior local reference: 758 passed, 9 failed, 9 skipped. Run `bash /home/user/astrid-dev/env/vc-setup.sh` in each checkout before the suite. Inspect complete logs and comparator `summary.md` and regression, no-baseline, preexisting, fixed and missing files; exit 0/1/2 means pass/gate/input error. An incomplete run is missing.

## 2a–2d — installed promise rows

**Landing / preparation status (1 Dec): missing: aligned installed tuple and row-specific proof.** No row has been run by this preparation.

All require the aligned installed T and receipts; durations unknown: read landed proofs. Do not build missing plans.

- **2a:** Agent history shows Plan 93 `d3b94f28`, Plan 94 `b9e7ea4b`; verify their full cross-repository completion and installed Git journey. **unknown: exact installed Linux Git journey and 94-B/F/H commands and output paths; read landed Plans 93/94 proofs.** Previous selections 12/13, one inherited failure; installed legs unrun. Missing installed proof, not a pass.
- **2b:** **missing: Plan 38 Agent half and final pin** (Lead slot Wed 06:00Z). Runtime Plan 38 `293d3cc`, follow-up `7e0a7eb`, Agent slice `8e5193ed` (full landing not established); **unknown: full Plan 38 landing and exact provider and installed Stop/Quit commands, process and receipt paths; read 38-RS proof.** A running or orphan process fails.
- **2c:** **missing: cross-repository Plan 79 completion**: Runtime LM-1 `59a4bb2` and the Agent half (merged by current Agent head) landed; App and LM-6/LM-R proof remain to be established on frozen T. Unknown: commands and receipts in landed LM-1–LM-6 and LM-R proof. Confirm streaming, unchanged original and recovery.
- **2d:** **missing: Plans 66 and 67**; a Plan 66 worker-permission commit is not the plan landing. Unknown: CC-13a–15, `engine_deps`, fresh default NKD commands and receipts. Confirm creative behavior, contract and actual installed NKD.

## 2e — read-only census only

**Landing / preparation status (1 Dec): missing: landed helper and authorized setup.** No row has been run by this preparation.

Tuple T for the eventual generation claim; census is account state only. **missing: QP-4 landed runbook/helper on main and approved credential/route setup**; do not start a pod, generation, or spend. Table's proposed `python3 <RUNPOD_CHECK_PY> census --go` cannot be resolved from current main; obtain the landed path and read its flags first. Record all pod IDs and states privately per runbook; foreign pod means stop. Duration unknown: read QP-4. No census result proves GPU generation.

## 3 — installed update and rollback

**Landing / preparation status (1 Dec): missing: aligned, fetchable candidate and fresh served identity.** No row has been run by this preparation.

Harness landed Agent `4d9d06e9`; T requires aligned manifest and fetchable artifacts above. Served release `15`; independently observed production deployment 8135456519 and successful canary 46188579274 identify served App `8c594aa2452dcd2b6cb07e1feaf1ab58eac57fde` (distinct from the R15 CI reference `cc1d48f...`); recheck served identity Wednesday. Release 15 records launcher `1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb`. The stopped-path input is the candidate Agent SHA under the workflow contract; record its provenance. **unknown: fetchable candidate/artifact route**. Default launcher in workflow is not proof of provenance. Do not dispatch until resolved.

```sh
gh workflow run journey.yml -R banodoco/astrid-agent --ref release/16/main \
 -f update_rollback_only=true -f served_release=15 \
 -f served_app_sha=8c594aa2452dcd2b6cb07e1feaf1ab58eac57fde \
 -f candidate="$CANDIDATE_JSON" -f old_launcher_ref=1e4c1e77f0d2b1ed322d0112d5f40103c998c5eb -f stopped_path_agent_ref=cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04
```

Re-resolve stopped-path Agent at dispatch. Last successful comparable hosted run 46336328374 took 12m47s; job cap 150 min. Read `update-rollback-receipts/update-attempt/report.json`, `complete-receipt.json`, `receipt-validation.json` (errors `[]`), stages, `failure/journal-phases/`, `fault/reject.log` and final lifecycle gate. Check `switched`, `rollback_selected`, `rolled_back`, comparable projections, old edit and distinct re-update. Missing stage/cleanup/receipt fails closed. 13 stages passed previously on another interim tuple; not current proof.

## 4 — Agent writes open in App

**Landing / preparation status (1 Dec): missing: dispatch registration and fresh proof.** No row has been run by this preparation.

Agent #710 had landed by `3160bc6e`; Agent and App heads have since advanced. Workflow `row4-agent-writes-open.yml` exists on release branch but not fetched Agent default `origin/main`: GitHub dispatch registration is therefore **missing: default-branch workflow availability**, verify before attempting. Its required input is `app_ref`, optional `agent_ref`:

```sh
gh workflow run row4-agent-writes-open.yml -R banodoco/astrid-agent --ref release/16/main -f app_ref=a8f175583d94d42c6d637189743816b11dd126a2 -f agent_ref=cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04
```

Update both SHAs on Wednesday. Inspect `row4-agent-writes-open-<run_id>-<attempt>` (`coverage.json`, `by-id.json`, `junit.xml`, `pytest.log`); job cap 30 min, duration unknown. Two track cases were red on #2284 and R15; compare by ID. The harness reads Runtime from Agent `runtime.lock.json` (currently `59a4bb28c645a7df7aea710c90494ed313c728b4`), not Runtime branch T, and is offline; Runtime-backed routes and full literal every-write claim remain missing.

## 5 — versions and required floor

**Landing / preparation status (1 Dec): missing: integrated Plan 31, aligned tuple and installed observations.** No row has been run by this preparation.

**missing: Plan 31** on release tuple and astrid-dev main; use candidate rehearsal above only after its prerequisites land. Tuple installed T. Verify rendered release `16`, `version` `0.1.0`, required release `15`, versions map, actual App display of old and updated versions, and checks/receipts from R16-31-6. A manifest alone does not prove the display. Duration unknown: read rehearsal. Missing installed observations means missing.

## T2a — direct journeys

**Landing / preparation status (1 Dec): missing: aligned, fetchable tuple and fresh runs.** No row has been run by this preparation.

App `direct-journey.yml` dispatch accepts optional `agent_ref`, `runtime_ref`; Agent `journey.yml` accepts candidate and launcher inputs. Tuple T; same candidate alignment and fetchable route blockers as row 3.

```sh
gh workflow run direct-journey.yml -R banodoco/astrid-app --ref release/16/main -f agent_ref=cf0708b161dd8e7bf2e4a65c7c1490a9404e5b04 -f runtime_ref=1c90c7436363725af57eb9434d6e681e4b6fd3e7
gh workflow run journey.yml -R banodoco/astrid-agent --ref release/16/main -f candidate="$CANDIDATE_JSON" -f old_launcher_ref="$OLD_LAUNCHER_SHA" -f stopped_path_agent_ref="$STOPPED_PATH_AGENT_SHA"
```

Agent `windows-journey.yml` accepts optional `app_ref` and otherwise defaults to `release/14/main`; explicitly bind the App and note that its Runtime comes from the Agent lock, not Runtime branch T. Re-resolve SHAs; inspect `direct-journey`, `autostart-off-card`, `three-products`, traces, and Agent `journey-receipt-<job_id>` plus aggregate gate; read `windows-journey.yml` results. Duration unknown: read last successful runs. A prior App run was another interim tuple.

## T2b — heavy save and render

**Landing / preparation status (1 Dec): missing: installed tuple, render driver and measurements.** No row has been run by this preparation.

Tuple installed T; quiet Linux, 35 GiB free. Baseline saves 30.3/32.0 s and standard 616-clip render 233.0 s (R15 measured App `7676df48...`, not the by-ID App head). Duration unknown: read original measurement records.

```sh
SAVE_LOOP_CHROME="$ABS_CHROME" /home/user/astrid-dev/scripts/qualification/heavy_timeline.sh --app "$APP_CHECKOUT" --ref "$APP_SHA" --out "$OUT/T2b" --runs 1
```

Unknown: absolute Chrome path, exact render driver and fixture invocation; read `releases/15/evidence/qualification-cc1d48f0/{saves,renders}/` and landed driver. `render_verify.py` checks an existing output; it does not produce one. Record marks, 616 clips, digest after reload, decode, dimensions, duration, audio, colours and timings; absent render is missing.

## T2c — H3 Experiments and optional Dials

**Landing / preparation status (1 Dec): missing: Plan 66 and applicable proof.** No row has been run by this preparation.

Tuple installed T. **missing: Plan 66**; CS-14 only if it lands. Unknown: CS-12/14 exact commands, output and duration; read landed Plan 66 proof. Do not interpret missing optional Dials as a run.

## T2d — speed

**Landing / preparation status (1 Dec): missing: authorized venue and measurements.** No row has been run by this preparation.

Tuple T and venue. Heavy-save timing comes from T2b. **missing: authorized GPU timing venue**; no additional GPU spend is authorized for dry run. Unknown: exact generation timing driver, warm-up procedure and prior measurement duration; read `scripts/qualification/generate_runpod.md` and measurement receipts. Report measured timing and target ~3 s only when actually measured; no speed gate is blocking.
