# Release 17 cut comparison — interim, 3 December 2026

The [cut receipt](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7382356234) identifies Agent `6d621e407b2753069035ccb264871198fa24d32d`, Runtime `d4274c6be12eda6662d64c164490edc742fdda34`, App `3d3fbe07163083e1b5237842da9e3e387bc8cfe2`. These are cut push runs, not an observed served Release 16 reference. Publication is held ([publisher review](https://github.com/banodoco/astrid-dev/issues/2030#issuecomment-7383547653)); fixes may change the tuple. Nothing here is an installed product pass, a waiver, or the release verdict.

## Runtime

Cut [47132440520](https://github.com/banodoco/astrid-runtime/actions/runs/47132440520) and R16 qualification [47052197643](https://github.com/banodoco/astrid-runtime/actions/runs/47052197643) use the same Runtime `d4274c6b`. Full available job logs were retrieved, GitHub prefixes stripped, and `env/baseline-diff.py --baseline r16=<reference-log> --candidate <cut-log> --strict --out <directory>` used per job. Counts below describe the comparator's parsed IDs, not every execution; skipped tests and passing subtests are excluded.

| Job | Parsed IDs each | New regression / no baseline / preexisting / fixed / missing |
| --- | ---: | --- |
| unit Ubuntu | 10,194 | 0 / 0 / 477 / 0 / 0 |
| unit macOS | 10,016 | 0 / 0 / 476 / 1 / 0 |
| portability Ubuntu | 622 | 0 / 0 / 7 / 0 / 0 |
| portability macOS | 608 | 0 / 0 / 8 / 0 / 0 |
| sandbox process control | 10,066 | 0 / 0 / 488 / 0 / 0 |
| Darwin native | 1 | 0 / 0 / 1 / 0 / 0 |

Darwin native reports one failure and 20 passes but names only the failure to this parser, so the 20 passing IDs and missing-ID equivalence are not established. The [combined preexisting IDs](runtime-parsed-failures.txt) coalesce duplicate names across jobs and OSes; they do not prove each platform. The [macOS fixed ID](runtime-macos-fixed.txt) disappears in the aggregate because it fails in another job. The other cut jobs (boundary, TypeScript client, Windows realm publication) report success; landing reference is skipped, not proof. Cut run is red. Do not call this whole-run equality.

## App

Cut [Tests 47132894216](https://github.com/banodoco/astrid-app/actions/runs/47132894216), [Lanes 47132894163](https://github.com/banodoco/astrid-app/actions/runs/47132894163), [E2E 47132893920](https://github.com/banodoco/astrid-app/actions/runs/47132893920) were compared with the R16 Qualifier's [Tests 47111534316](https://github.com/banodoco/astrid-app/actions/runs/47111534316), [Lanes 47112057421](https://github.com/banodoco/astrid-app/actions/runs/47112057421), [E2E 47112127778](https://github.com/banodoco/astrid-app/actions/runs/47112127778) and same-head R16 push controls [Tests 47121194460](https://github.com/banodoco/astrid-app/actions/runs/47121194460), [Lanes 47121194604](https://github.com/banodoco/astrid-app/actions/runs/47121194604), [E2E 47121194878](https://github.com/banodoco/astrid-app/actions/runs/47121194878). R16 qualification used `d977a46e`, tree-equal to landed `3d3fbe07` per [its addendum](https://github.com/banodoco/astrid-dev/issues/2235#issuecomment-7380776100).

Explicit failure-summary sets match for these runs: Tests: `workflowPins` hard-coded SHA and `amSprite.phase` fractional source phase; Lanes: `runtimePackRefresh.integration.test.ts` refused updates and `three-products.spec.ts:3972` quick adopted timeline. E2E [failure summaries by job and run](app-e2e-failure-summaries.json) match with counts 31 timeline, 9 accessibility, 1 visual, 48 default, 6 cross-browser, 3 chrome-export. The visual entry is a suite-level error, not one executed test. These are failure-summary comparisons; passing or missing test IDs are not established. All three cut workflows are red.

The retained `vitest-json-reports` artifacts from cut and R16 qualification contain 21,629 assertion records each (21,627 passed, two failed). Comparing `(relative file, fullName, status)` as multisets with [compare-vitest.py](compare-vitest.py) gives [one reference-only and one cut-only passing record](vitest-comparison.txt): the same `trackLabelCapture` parameterized case embeds a run-time Date in its name. Each report also has 17 duplicate file/name occurrences, so those identities are not unique. The two failure records match. This gives stronger App Vitest coverage, but does not establish literal full-ID equality or establish Node tests, Lanes or E2E passing IDs. Reproduce after downloading each run's `vitest-json-reports` artifact: `python3 compare-vitest.py <r16>/vitest-app.json <cut>/vitest-app.json`.

## Agent and served reference

Cut [CI 47132604657](https://github.com/banodoco/astrid-agent/actions/runs/47132604657) and [Lanes 47132605010](https://github.com/banodoco/astrid-agent/actions/runs/47132605010) remained in progress at the initial comparison. Do not compare one shard as a whole run. Capture the full by-ID comparison when complete. Separately observe the published R16 manifest, full pins and independent deployed App build identity after publication, then update the reference; this cut is not that observation.
