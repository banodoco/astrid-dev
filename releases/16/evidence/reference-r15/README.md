<!-- Provenance: produced by Codex worker R16-Q-01 (Luna, read-only `gh api` GETs) for the Release 16 Qualifier (r16-qualifier) on 29 November 2026. The Qualifier re-checked the Runtime head SHA and conclusion and the VibeComfy job conclusions against the GitHub API. Counts and ids were not independently re-derived. Row 1d (VibeComfy) is OPEN: the empty id file below is not a pass. -->
# Release 16 Qualifier — R16-Q-01

Read-only extraction of Release 15 reference failures from complete GitHub Actions job logs. Retrieval used only `gh api` GET calls with the session `GH_TOKEN`. No CI was dispatched or cancelled and no GitHub content was written.

## Runs and sources

| Repository | Run | Workflow/event | Head SHA | Result |
|---|---:|---|---|---|
| `banodoco/astrid-runtime` | `45534428426` | `CI` / `push` to `release/15/main` | `686ca695469bda48cd40a70824c4ccef2a137284` | failure |
| `banodoco/VibeComfy` | `45696815800` | `ci` / `push` on `main` | `55c3948212d23cf037fae8a4c6faad77d33e7279` | failure |

Run/job metadata and raw whole-job logs were obtained with these command forms (the job IDs and names are in `per-job-counts.tsv`):

```bash
gh api repos/banodoco/astrid-runtime/actions/runs/45534428426
gh api 'repos/banodoco/astrid-runtime/actions/runs/45534428426/jobs?per_page=100'
gh api repos/banodoco/astrid-runtime/actions/jobs/<job-id>/logs

gh api repos/banodoco/VibeComfy/actions/runs/45696815800
gh api 'repos/banodoco/VibeComfy/actions/runs/45696815800/jobs?per_page=100'
gh api repos/banodoco/VibeComfy/actions/jobs/<job-id>/logs

gh api repos/banodoco/astrid-dev/issues/1768
gh api 'repos/banodoco/VibeComfy/contents/Makefile?ref=55c3948212d23cf037fae8a4c6faad77d33e7279'
gh api 'repos/banodoco/VibeComfy/contents/.github/workflows/ci.yml?ref=55c3948212d23cf037fae8a4c6faad77d33e7279'
```

The format follows `astrid-dev/releases/15/evidence/qualification-cc1d48f0/README.md` and `by-id/ci-dc45-primary-ids.txt`: one test ID per line, distinct IDs deduplicated, retaining any ID prefix present in logs. The Runtime set includes IDs reported `FAILED` or `ERROR` in any test-bearing whole job; errors are failures for this reference set. It is the union across complete jobs, not a comparison of one shard against another. No failures were present in the passing Darwin-native job, so this run adds no `darwin:`-prefixed failing IDs.

## Extracted results

- `runtime-r15-failing-ids.txt`: **507 distinct failing/error IDs** across the Runtime run's test-bearing jobs.
- `vibecomfy-r15-failing-ids.txt`: **empty**. This is not evidence that the VibeComfy unit suite passed: the `test` job failed before pytest, so it produced no unit-test result and no hosted unit-test IDs can be extracted from this run.
- `per-job-counts.tsv`: counts for every job in both runs. `pass`, `fail`, `error`, and `skip` are pytest summary counts when a pytest result summary exists. `xfail` and `deselected` are shown separately. `NO-RESULT` means no pytest result summary was obtained from the whole-job log; it is not a pass. Skipped Actions jobs are explicitly marked as having no test result.

Runtime pytest counts by failed test job:

| Job | Pass | Fail | Error | Skip | Xfail |
|---|---:|---:|---:|---:|---:|
| portability-lifecycle (ubuntu-latest) | 610 | 7 | 0 | 45 | 0 |
| unit (ubuntu-latest) | 9437 | 111 | 367 | 26 | 13 |
| portability-lifecycle (macos-latest) | 595 | 8 | 0 | 59 | 0 |
| sandbox-process-control | 9343 | 125 | 371 | 26 | 13 |
| unit (macos-latest) | 9334 | 110 | 367 | 130 | 13 |

Other Runtime jobs with pytest summaries: `darwin-native` 20 passed, 1 xfailed, 10,631 deselected; `windows-realm-publication` 172 passed, 13 skipped, 10 deselected; `boundary` 1 passed. `typescript-client` had no pytest result summary. `landing reference` was an Actions-skipped job.

VibeComfy jobs with pytest summaries: `workflow bundle imports (windows-latest)` 36 passed and `workflow bundle imports (ubuntu-latest)` 36 passed. The `test` and `browser-boot` jobs failed with no pytest result summary. The compatibility and landing jobs were skipped.

## Hosted VibeComfy unit-test status and local by-ID method

Hosted `ci` did **not** run the VibeComfy unit suite in run `45696815800`: whole-job log `139496254928` shows `make ... ci` ending at `Makefile:162: root-clean` before the `fast` target. This matches astrid-dev issue 1768. `browser-boot` is a separate failed job. The `ci` workflow and Makefile fetched at the run SHA define `ci -> check -> root-clean, ..., fast, ...`; `fast` is the maintained bounded selection of 21 feature files plus six policy selectors (`FAST_PYTEST` and `FAST_POLICY_TESTS`).

I also checked current `main` on 2026-11-29. Its workflow and Makefile content SHAs are still `9192ce0e3fa349231acaf47835d57fa0b261a821` and `d6abc4c00253b7a21bc55d617554b99ebac971a3`, matching the R15 run's tree. The latest `ci` push run returned by the main-branch Actions query is still `45696815800` on `55c3948`; there is no newer hosted main `ci` run showing that unit tests have resumed. Current hosted `ci` therefore still does not reach unit tests.

A local comparison by ID should run that exact selection on each chosen baseline and candidate from the VibeComfy checkout root using `astrid-dev/env/vc-pytest.sh`, with `PYTEST_ADDOPTS=-rA`, saving each complete output to its own log. Then compare those logs with `astrid-dev/env/baseline-diff.py`, e.g.:

```bash
python3 -I /path/to/astrid-dev/env/baseline-diff.py \
  --baseline <baseline-label>=<baseline-fast.log> \
  --candidate <candidate-fast.log> \
  --out <comparison-output>
```

Pass the 21 `FAST_PYTEST` paths and six `FAST_POLICY_TESTS` selectors from the Makefile at SHA `55c3948212d23cf037fae8a4c6faad77d33e7279` as the `vc-pytest.sh` arguments on both sides. Do not treat a failed `root-clean` job as a unit-suite baseline. No local suite was run for this extraction.

## Limitations

- A GitHub job log without a pytest summary is reported as `NO-RESULT`; it contributes no unit-test pass or failure IDs. In particular, this prevents an assertion about VibeComfy hosted unit failures from run `45696815800`.
- Counts in `per-job-counts.tsv` are per whole job. The two Runtime unit jobs and `sandbox-process-control` have overlapping test populations; their counts should not be summed as a count of unique tests. The 507-ID Runtime file deduplicates IDs across jobs.
- `xfail` is separately reported and is not included in the explicit `pass` count. Deselects are not outcomes.
- This artifact records historical evidence only. It does not establish whether later workflow changes repaired VibeComfy CI or qualify any candidate.

## App reference — R16-Q-19 (pending log verification)

<!-- Provenance: preliminary notes by Codex worker R16-Q-19 on 30 November 2026. The run IDs, head and results below are transcribed from the Release 15 evidence; the GitHub CLI had no authenticated host or token, so this worker could not retrieve or independently verify the full job logs. This is not a completed App reference. -->

Release 15 records App head `cc1d48f016fde55ad6b0609c619d8a4bcec56823`, Tests run `45668919908`, Lanes run `45668919952`, and E2E run `45668919978`. Its [App report](../../../15/evidence/qualification-cc1d48f0/by-id/app-cc1d48f0-report.txt) records 1,460 main Vitest files and 21,548 tests, including one failure, and a separate SDK boundary run of 335 tests. The recorded [Lanes](../../../15/evidence/qualification-cc1d48f0/by-id/app-lanes-by-test-id.txt) and [E2E](../../../15/evidence/qualification-cc1d48f0/by-id/app-e2e-by-test-id.txt) lists still need reconciliation with the full logs before reuse as a verified reference. The detailed E2E file records four extension-visual tests as did-not-run; the summary report calls them skipped. The E2E file records 85 failed results and 80 distinct IDs; the `playwright-timeline` section records 36 failures and 31 IDs. Resolve these distinctions from the logs.

**LIMIT — passing Vitest test identities.** The default reporter provides counts per file and names failing tests, not a complete list of passing test IDs. A rename inside a file, or removing one test and adding another in the same file, can leave its count unchanged and go undetected. Recommend that the Lead require an App CI change to `test.yml` to add `--reporter=default --reporter=json --outputFile.json=vitest-app.json` to the main Vitest invocation inside `test:app`, and the same reporter options with `vitest-sdk-boundary.json` to `test:sdk-boundary`; upload both JSON files as CI artifacts even on failure, with the App CI owner responsible for implementing it. The current `npm test` chains `test:app` and `test:node`, so passing flags to that outer command is insufficient; preserve the existing node tests and failure behavior. This is needed for the stated by-test-ID freeze bar; the Lead must decide any exception. A future JSON report cannot reconstruct passing IDs from this historical log, so a comparable baseline must also be obtained or the remaining baseline limitation explicitly accepted.
