# Wide comparison before the plan PRs (30 November 2026)

Method: each repository's plan branch against its `release/16/main` (0 commits ahead of every plan branch at the time), per test id with `env/baseline-diff.py`, in one environment, both sides run the same way. CI runs the full suite on each plan PR and is the gate; this is the sweep's own proof, scoped as stated. Heads: astrid-agent `b0c63798d`, astrid-runtime `6edc705d`, astrid-app `c760cd3f4`, VibeComfy `0d8faf28`.

| Repository | What ran | Result |
| --- | --- | --- |
| astrid-runtime | the full suite: 10,164 tests on the plan, 10,140 on the base, about 34 minutes per side | **0 regressions**, 0 no-baseline, 0 missing, 596 pre-existing, 1 fixed. The first run, before RX1 and RX2, found 7 regressions (5 timeline memo tests, `test_skip_policy`, `test_update_jobs`); both are fixed and the run above is the re-run |
| astrid-agent | 99 files changed by the plan or sharing a name with a changed module, in relevance order | **0 regressions**; 2,058 passed on the plan, 69 failures on both sides, 6 fixed |
| astrid-agent | 23 further related files | 0 regressions, 54 pre-existing |
| astrid-agent | 24 `generic_host` files (F17's rename): 1,057 tests | 0 regressions, 15 pre-existing |
| astrid-agent | 15 generation files plus the registry and Foley files (F6): 300 tests | 0 regressions, 105 pre-existing, 1 fixed |
| astrid-app | 560 Vitest files (about 11,066 test names), the `dev:local` script test, typecheck | **0 regressions**; `dev:local` 65/65 on the plan (62/62 on the base); typecheck clean on both; 2 failures also fail on the base |
| VibeComfy | the whole suite, 4,326 tests on the base and 4,312 on the plan | 0 regressions, 119 pre-existing, 1 fixed; 14 missing, all ids of the removed `foley_v2a` template; the 4 index-reading files re-run after the index was corrected: 99 tests, 0 regressions |

Two earlier per-test comparisons on already-merged agent fixes found F8 (the App's golden-capture test) and F9 (`test_discover_loads_registries_in_dependency_order_and_flattens_results`) regressing; F8 was corrected and F9 reverted.

Not covered: the agent's full suite (about 1,900 files; CI shards it eight ways); tests that start a Runtime (`real_runtime`, install and readiness tests); the first wide agent run was cut by a disk limit and its truncated logs were discarded; the environment has no IPv6, no GPU and no Runtime of its own.
