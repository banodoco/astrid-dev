Counts are passed/failed/errors/skipped/xfailed/deselected, summed over pytest final summaries in that job. NO-RESULT means no pytest final summary; skipped jobs likewise have no pytest result. Counts are executions, not unique IDs.

| Job | R15: job ID, conclusion, counts | Candidate: job ID, conclusion, counts | Main: job ID, conclusion, counts |
|---|---|---|---|
| boundary | 138937420039, success, 1/0/0/0/0/0 | 141438481154, success, 1/0/0/0/0/0 | 141168452157, success, 1/0/0/0/0/0 |
| darwin-native **CONCLUSION CHANGED vs R15** | 138937419661, success, 20/0/0/0/1/10631 | 141438481108, failure, 20/1/0/0/0/10707 | 141168452154, failure, 20/1/0/0/0/10700 |
| landing reference | 138937421448, skipped, NO-RESULT | 141438482567, skipped, NO-RESULT | 141168453041, skipped, NO-RESULT |
| portability-lifecycle (macos-latest) | 138937419932, failure, 595/8/0/59/0/0 | 141438481207, failure, 595/8/0/59/0/0 | 141168452369, failure, 595/8/0/59/0/0 |
| portability-lifecycle (ubuntu-latest) | 138937419831, failure, 610/7/0/45/0/0 | 141438481201, failure, 610/7/0/45/0/0 | 141168452237, failure, 610/7/0/45/0/0 |
| sandbox-process-control | 138937420093, failure, 9343/125/371/26/13/0 | 141438480870, failure, 9420/124/371/26/13/0 | 141168452155, failure, 9414/123/371/26/13/0 |
| typescript-client | 138937419969, success, NO-RESULT | 141438481253, success, NO-RESULT | 141168452142, success, NO-RESULT |
| unit (macos-latest) | 138937420137, failure, 9334/110/367/130/13/0 | 141438481156, failure, 9409/111/367/130/13/0 | 141168452115, failure, 9404/109/367/130/13/0 |
| unit (ubuntu-latest) | 138937419915, failure, 9437/111/367/26/13/0 | 141438481087, failure, 9513/111/367/26/13/0 | 141168452176, failure, 9507/110/367/26/13/0 |
| windows-realm-publication | 138937419818, success, 172/0/0/13/0/10 | 141438481093, success, 172/0/0/13/0/10 | 141168451957, success, 172/0/0/13/0/10 |

Darwin-native changed from success to failure. Its failing ID is `tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted`. First error: `AssertionError: ... "independent executable identity disagrees with profile"`, with `assert 409 == 200`. The same ID fails with the same message on completed main. On R15 it was explicitly XFAIL, not an ordinary pass; the job succeeded with 20 passed and 1 xfailed.
