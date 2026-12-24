# R18 E2E failure diff — astrid-app

Run A (candidate) : `51501576608` sha `0e1c9370721f1e6af183d425b7bd72c14b44e0b8`
Run B (R17-served): `51239789376` sha `c319703525bb47373c358bc7a9cc2cf9e80bd677`

## Per-job counts

| job | run A occ | run A uniq(strip) | run A uniq(incl) | run A summary | run B occ | run B uniq(strip) | run B uniq(incl) | run B summary |
|---|---|---|---|---|---|---|---|---|
| playwright-default | 32 | 17 | 32 | {'failed': 32, 'passed': 604} | 32 | 17 | 32 | {'failed': 32, 'passed': 604} |
| playwright-timeline | 36 | 31 | 31 | {'failed': 36, 'passed': 3} | 36 | 31 | 31 | {'failed': 36, 'passed': 3} |
| playwright-timeline-chrome-export | 3 | 3 | 3 | {'failed': 3} | 3 | 3 | 3 | {'failed': 3} |
| extension-visual | 1 | 1 | 1 | {'failed': 1} | 1 | 1 | 1 | {'failed': 1} |
| extension-accessibility | 9 | 3 | 9 | {'failed': 9, 'passed': 6} | 9 | 3 | 9 | {'failed': 9, 'passed': 6} |
| extension-cross-browser | 6 | 2 | 6 | {'failed': 6, 'passed': 3} | 6 | 2 | 6 | {'failed': 6, 'passed': 3} |

## Totals

| scheme | run A ids | run B ids | NEW | FIXED | INHERITED |
|---|---|---|---|---|---|
| project-stripped (**requested**) | 57 | 57 | 0 | 0 | 57 |
| project-inclusive (matches §2.2) | 82 | 82 | 0 | 0 | 82 |

## §2.2 reconciliation

Recorded basis: run `51239789376` = **82 inherited, 0 new** (per-job: default 32, timeline 31, chrome-export 3, visual 1, a11y 9, cross-browser 6).
- Project-inclusive scheme reproduces the basis exactly: run B = **82** unique IDs (9+6+1+32+3+31 = 82), NEW=0, FIXED=0, INHERITED=82.
- The requested project-stripped scheme yields run B = **57** unique IDs, because removing `[project]` collapses the three chromium projects (default job 32→17) and repeated titles (timeline 36→31) into single IDs.
- Diff conclusion is robust under both schemes: **NEW=0, FIXED=0**, INHERITED=57 (stripped) / 82 (inclusive).

## NEW IDs (run A, not in run B)

- (none)

