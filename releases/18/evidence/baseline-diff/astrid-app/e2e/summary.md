# astrid-app / e2e — Release 18 qualification

**This family is NOT pytest.** `banodoco/astrid-app` E2E jobs run **Playwright**, and their GitHub Actions
job logs carry `::error file=<spec>,title=[<project>] › <spec>:<l>:<c> › <name>` annotations, not pytest
`-rA` `PASSED/FAILED <nodeid>` lines. `env/baseline-diff.py` therefore **cannot** bucket this family — run
against it, the tool exits **2** ("no final result line …", bad input). No pytest output is fabricated here.

| Field | Value |
|---|---|
| Repo | `banodoco/astrid-app` |
| R18 commit | `c319703525bb47373c358bc7a9cc2cf9e80bd677` |
| R18 run / workflow | `51239789376` (E2E) |
| R17 baseline commit | `7ca231ebc348ee0a6ffa24c05fffb2e2876bd4d7` |
| R17 baseline run | `49877345153` (E2E, 2026-12-16T18:53:07Z) |
| Measurement (UTC) | 2026-12-23T06:05Z |
| Method | exact Playwright test titles (`[project] › spec › name`), `:line:col` normalised away, distinct per job |

## Jobs (R18 job id ↔ R17 job id)

| Job | R18 job id | R17 job id | R18 distinct | R17 distinct | inherited | new | fixed |
|---|---|---:|---:|---:|---:|---:|---:|
| playwright-default | 158273160322 | 153703382510 | 32 | 32 | 32 | 0 | 0 |
| playwright-timeline | 158273159597 | 153703382791 | 31 | 31 | 31 | 0 | 0 |
| playwright-timeline-chrome-export | 158273159980 | 153703382603 | 3 | 3 | 3 | 0 | 0 |
| extension-visual | 158273160000 | 153703382849 | 1 | 1 | 1 | 0 | 0 |
| extension-accessibility | 158273160205 | 153703382699 | 9 | 9 | 9 | 0 | 0 |
| extension-cross-browser | 158273160427 | 153703382960 | 6 | 6 | 6 | 0 | 0 |
| **TOTAL** | | | **82** | **82** | **82** | **0** | **0** |

`playwright-default` (job `158273160322`) **completed at 2026-12-23T05:50Z** during this tick; before it
finished the run held 5/6 jobs. With it now green-parseable, **all 82 distinct R18 E2E failures are inherited
from R17 — 0 new regressions, 0 fixed**. (An un-normalised count would report 4 new / 4 fixed for
`playwright-default`; those are the *same* tests whose `spec:line:col` shifted between cuts —
`public-astrid-vision-content.spec.ts:412:1`↔`:393:1`, `public-astrid-vision-sigils-nav.spec.ts:359:1`↔`:354:1` —
so normalisation is required.)

## Files

- `e2e_playwright_diff_c3197035.json` — normalised R18-vs-R17 diff (per job: distinct/inherited/new/fixed).
- `<job>.r17-failed.txt` / `<job>.r18-failed.txt` — exact Playwright failure titles per job.

No `regression.txt` / `no-baseline.txt` / `preexisting.txt` / `fixed.txt` / `missing.txt` / `summary.md` are
written for this family: they would be fabricated pytest buckets. See `../../README.md`.
