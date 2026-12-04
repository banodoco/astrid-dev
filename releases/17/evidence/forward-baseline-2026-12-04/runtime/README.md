# Runtime forward push versus original R17 cut

The R17 `release/17/main` fast-forward landed Runtime `33be02069eb3f9c3089ae66528630b7d243a81a1`. Its [push CI 47331934327](https://github.com/banodoco/astrid-runtime/actions/runs/47331934327) completed **failure**. Compare the original R17 cut `d4274c6be12eda6662d64c164490edc742fdda34`, [push CI 47132440520](https://github.com/banodoco/astrid-runtime/actions/runs/47132440520), also failure. The commits have the same tree `ee246b0737e914c8110dae63e4d9fcabdc8d9e97` but are distinct commit and run identities. Neither is the served R16 reference.

All ten job conclusions match: six failures below, three successes (`boundary`, `windows-realm-publication`, `typescript-client`), and `landing reference` skipped. The successes were compared by job status only. The six failing jobs were compared separately with `python3 env/baseline-diff.py --strict --baseline cut=<cut-job-log> --candidate <forward-job-log> --out <directory>`. Retained comparator buckets are linked below. The original and forward job IDs are in the table; their full logs are available through the linked GitHub runs.

| Job | Cut job | Forward job | Parsed IDs cut / forward | Preexisting failures | Comparator |
| --- | --- | --- | --- | --- | --- |
| Darwin native | 144345503188 | 145037494339 | 1 / 1 | 1 | [darwin](darwin/summary.md) |
| Portability macOS | 144345503583 | 145037494422 | 608 / 608 | 8 | [port-mac](port-mac/summary.md) |
| Portability Ubuntu | 144345503330 | 145037494612 | 622 / 622 | 7 | [port-linux](port-linux/summary.md) |
| Unit macOS | 144345502839 | 145037494317 | 10,016 / 10,016 | 476 | [unit-mac](unit-mac/summary.md) |
| Unit Ubuntu | 144345503243 | 145037494786 | 10,194 / 10,194 | 477 | [unit-linux](unit-linux/summary.md) |
| Sandbox process control | 144345503556 | 145037494197 | 10,066 / 10,066 | 488 | [sandbox](sandbox/summary.md) |

Every per-job comparison reports zero regression, no-baseline, fixed and missing IDs among parsed outcomes. The Darwin log exposes only `tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted` as a failed ID; its 20 passing IDs are unnamed, so passing/missing-ID equivalence is not established. Comparisons exclude skips and passing subtests. Do not add failure counts across jobs as unique failures or infer whole-run equivalence, installed qualification, or publication from this result.
