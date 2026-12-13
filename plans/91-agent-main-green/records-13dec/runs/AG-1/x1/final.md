The blocking defect is fixed in the working tree: a step that now prints summary rows where the f7efe996 baseline had none passes only when its result-line counts equal the baseline row exactly. Nothing is committed.

**Kind.** The cause is a stale comparison rule in `scripts/ci/agent_ceiling_compare.py` (attempt 2's own counts check), not an env, test or product defect. The reproduction before the fix: the unchanged f7efe996 logs with summary rows appended to the installed-wheel step and Windows invocation 3 exited 1 with `0 pytest run(s) without summary rows, baseline has 1` for both jobs.

**What changed in the check.** Each candidate run is now matched with the baseline counts row of its own index:

| Baseline run | Candidate run | Result |
| --- | --- | --- |
| no rows | no rows | counts must not be worse (unchanged rule) |
| rows | no rows | bad job, whatever the counts: `lost the summary rows the baseline run printed` |
| no rows | rows | all seven counts must equal the baseline row, and the report names the run `COUNTS-BOUND` |
| rows | no candidate run at all | bad job: `baseline pytest run N has no run in the candidate` |

- **Lost-id cover for the two steps:** their ids are not in `ci/agent-baseline-passed.tsv` (never seen in a log), so the counts row is their binding check, as the docstring and the `agent-baseline-counts.tsv` header now say. After the first real run with `-rA`, the pass list should be rewritten from it so those ids are checked by name.
- **One added check:** a baseline invocation with no candidate run now fails. The old rule caught this only for runs without rows. This is tightening, and does not affect the unchanged run or dispatch.
- **Not done (non-blocking deselected counts):** I did not add it. A test lost to deselection while another is added has the same counts (passed equal, deselected +1) as a legitimate new test in another shard, so the check would fail every PR that adds a test.

Changed:
- `scripts/ci/agent_ceiling_compare.py`: index-matched invocation check with the exact-counts rule for gained rows, the `COUNTS-BOUND` report line, the missing-candidate-run check, and the docstring.
- `tests/ci/test_agent_ceiling_compare.py`: three tests added — gained rows pass with unchanged counts and fail on a changed skip, passed or deselected count; a step that had rows and loses them fails; a baseline run with no candidate run fails.
- `ci/agent-baseline-counts.tsv`: header comment only, one sentence on the exact-counts rule; no data row touched.

Ids now passing: all 51 in `tests/ci/test_agent_ceiling_compare.py` (48 existing plus the 3 new).

Still failing: none in the card's file. Four ids in other `tests/ci` files fail and I did not touch them; they do not import the comparator, and I did not confirm them on the untouched head:
- `tests/ci/test_focused_runtime_binding.py::HostedBindingTests::test_actual_checkout_and_import_identities`
- `tests/ci/test_focused_runtime_binding.py::HostedBindingTests::test_wrong_import_origin_refuses_before_tests`
- `tests/ci/test_trusted_finalizer.py::FinalizerTests::test_failed_producer_writes_failed_status`
- `tests/ci/test_trusted_finalizer.py::FinalizerTests::test_missing_arguments_writes_failed_status`

Proof (all run after the last edit except the two real-archive runs, which ran after the last script edit and before the test-only edits):
- `bash scripts/worker-env/agent-pytest.sh -v -rA tests/ci/test_agent_ceiling_compare.py`: 51 passed, 0 failed.
- `bash scripts/worker-env/agent-pytest.sh -v -rA tests/ci`: 183 passed, 4 failed (the four above; the logged error is `coordinator handoff rejected: FileNotFoundError: .../missing.json`).
- `ruff check scripts/ci/agent_ceiling_compare.py tests/ci/test_agent_ceiling_compare.py`: All checks passed!
- `python3 -I scripts/ci/agent_ceiling_compare.py /root/ember/logs/f7efe996/ci /root/ember/logs/f7efe996/lanes --ceiling ci/agent-ceiling.tsv --baseline ci/agent-baseline-passed.tsv --moving ci/agent-moving-groups.tsv`: exit 0, `RESULT: PASS`.
- The same command on a `/tmp` copy of both log dirs with summary rows appended to the installed-wheel step (3 `PASSED`) and the Windows `-rP` step (21 `PASSED`): exit 0, `RESULT: PASS`, two `COUNTS-BOUND` lines (installed wheel run 1, windows-native-and-installer run 4). This is the reviewer's case (a) on the real archives.

The nine injections were each run on a scratch copy under `/tmp` with the same command and its log dirs swapped for the copy. Each exited 1; the scratch copies are deleted, and `/root/ember/logs` was not edited.

| Injection | Exit | First FAIL line |
| --- | --- | --- |
| 1 new failure (opt-in: one `PASSED` to `FAILED`, result line to 13 failed, 18 passed) | 1 | `FAIL opt-in \| tests/core/generation/test_closure_install_cpu.py::test_linux_x86_64_h3_environment_closure_before_model_stages \| AssertionError: injected` |
| 2 lost id (opt-in: that `PASSED` row deleted, 18 passed) | 1 | `FAIL opt-in \| …::test_linux_x86_64_h3_environment_closure_before_model_stages` |
| 3 bad job (opt-in log cut before its result line) | 1 | `FAIL opt-in: a short test summary from line 4158 has no final result line (truncated)` |
| 4 ceiling growth (`--base-ceiling ci/agent-ceiling.tsv`, `--ceiling` a copy with one row added) | 1 | `FAIL opt-in \| tests/injected.py::test_new` |
| 5 new xfail (opt-in: `PASSED` to `XFAIL`, result line to 18 passed, 1 xfailed) | 1 | `FAIL opt-in \| …test_linux_x86_64_h3_environment_closure_before_model_stages \| passed on the baseline, now XFAIL` |
| (a) Windows `-rP` step `21 passed` to `1 failed, 20 passed` | 1 | `FAIL windows-native-and-installer: a run ending at line 1045: result line says 1 failed, 0 errors; summary rows are 0 FAILED, 0 ERROR` |
| (b) installed wheel `3 passed` to `2 passed, 1 skipped` | 1 | `FAIL installed wheel: run 1 without summary rows: skipped 1 > baseline 0, passed 2 < baseline 3` |
| (c) unit shard 1: readiness id `test_engine_endpoint_transport.py::test_readiness_mutation_and_deadline_refuse_before_send` fails with `model unavailable` | 1 | `FAIL unit \| …::test_readiness_mutation_and_deadline_refuse_before_send \| AssertionError: model unavailable` |
| (d) unit shard 7 cut right after test_focused_proof's inner `1 passed, 3 deselected` line | 1 | `FAIL unit shard 7 _ 8 (ubuntu-latest): a pytest session from line 1944 has no final result line (truncated)` |