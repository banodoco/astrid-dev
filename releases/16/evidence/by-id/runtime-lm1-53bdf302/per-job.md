Counts are passed/failed/errors/skipped/xfailed/deselected, summed over pytest final summaries; execution counts, not unique IDs. NO-RESULT means no pytest final summary. Failing IDs are included for jobs with changed conclusions.

| Job | R15 | Candidate | Main | Conclusion differences |
|---|---|---|---|---|
| boundary | 138937420039, success, 1/0/0/0/0/0 | 141478727040, success, 1/0/0/0/0/0 | 141449936569, success, 1/0/0/0/0/0 | — |
| darwin-native | 138937419661, success, 20/0/0/0/1/10631 | 141478726976, failure, 20/1/0/0/0/10707 | 141449936316, failure, 20/1/0/0/0/10700 | r15 |
| ↳ r15 failing IDs | none observed | | | |
| ↳ candidate failing IDs | tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted | | | |
| ↳ main failing IDs | tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted | | | |
| landing reference | 138937421448, skipped, NO-RESULT | 141478728240, skipped, NO-RESULT | 141449937430, skipped, NO-RESULT | — |
| portability-lifecycle (macos-latest) | 138937419932, failure, 595/8/0/59/0/0 | 141478726984, failure, 595/8/0/59/0/0 | 141449936806, failure, 595/8/0/59/0/0 | — |
| portability-lifecycle (ubuntu-latest) | 138937419831, failure, 610/7/0/45/0/0 | 141478727221, failure, 610/7/0/45/0/0 | 141449936778, failure, 610/7/0/45/0/0 | — |
| sandbox-process-control | 138937420093, failure, 9343/125/371/26/13/0 | 141478726645, failure, 9421/123/371/26/13/0 | 141449936573, failure, 9414/123/371/26/13/0 | — |
| typescript-client | 138937419969, success, NO-RESULT | 141478727086, success, NO-RESULT | 141449936739, success, NO-RESULT | — |
| unit (macos-latest) | 138937420137, failure, 9334/110/367/130/13/0 | 141478727055, failure, 9411/109/367/130/13/0 | 141449936579, failure, 9403/110/367/130/13/0 | — |
| unit (ubuntu-latest) | 138937419915, failure, 9437/111/367/26/13/0 | 141478726850, failure, 9514/110/367/26/13/0 | 141449936655, failure, 9507/110/367/26/13/0 | — |
| windows-realm-publication | 138937419818, success, 172/0/0/13/0/10 | 141478726910, success, 172/0/0/13/0/10 | 141449936641, success, 172/0/0/13/0/10 | — |
