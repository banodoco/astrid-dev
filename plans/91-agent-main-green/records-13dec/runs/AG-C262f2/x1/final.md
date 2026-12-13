CONFIRM-WITH-CHANGES. The swap in `scripts/failure_mode_executor.py` is a correct and minimal fix, but it must not merge alone: it turns a previously green sibling test red, and the hosted proof depends on an unverified assumption.

Follow-up steps:
1. Land a test-only change to `tests/test_failure_mode_executor.py::test_mismatched_historical_object_fails_before_mutation`, in the same PR as (or merged together with) 23d16372. Add an Agent arm to its `fake_git_output`, leave its two assertions untouched. Required arms:
   - `("rev-parse", f"{agent_ref}^{{commit}}")` returns `failure.RELEASE0_REFS["agent"]`
   - `("cat-file", "-t", agent_ref)` returns `"commit"`
   - keep the existing Runtime arms, with `("rev-parse", f"{required}^{{commit}}")` still returning `"f" * 40`
   - keep `raise AssertionError(args)` as the fallthrough
2. Prove it with the whole file under the worker wrapper and `--basetemp` under the env `tmp`: 10 passed expected, 3 failed. The 3 failures must be only the two that already fail on the base for the missing local Runtime object (`test_executor_runs_real_boundaries_but_local_receipt_is_not_hosted`, `test_receipt_cannot_admit_synthetic_identity_or_changed_data`) plus nothing new.
3. Before merge, confirm on the hosted agent-green runner that `git cat-file -t 3204bb00135bec8ee2d2d3fb21eed5abfceca649` prints `commit`. See the risk in point 2.
4. If step 3 fails, revert the swap and take the environment route from the AG-C262 diagnosis: provision both release-0 objects in the lane's checkouts. Do not edit the Runtime tests to expect "Agent".

## 1. Is the old behaviour a real product defect?

Yes. `execute()` has no docstring and no doc states the order, so the only stated contract is the test file as it stood at the base, which the diff does not touch:

- `tests/test_failure_mode_executor.py:156`: `assert caught.value.prerequisite["component"] == "Agent"`, after `execute(..., agent_repo=repository)` at `:154`.
- `:174`: the same assertion, after `agent_repo=Path(__file__).parents[1]` at `:172`.
- `:248`: `assert receipt["historical_release0"]["component"] == "Agent"`, after `--agent-repo str(tmp_path / "missing-agent")` at `:241`.

All three pass an explicitly wrong Agent repository and expect it to be named. At the base, `execute()` checked the default Runtime repository first (`_source_inputs` at `scripts/failure_mode_executor.py:275-276` resolves Agent first). So when the Runtime object was absent, the error named Runtime and the explicit `--agent-repo` was never examined. The same inputs gave "Agent" in a full clone and "Runtime" in a shallow one.

The clone here is shallow, so I cannot show whether the tests and the Runtime-first order came from the same commit.

## 2. Does the diff fix exactly that, minimally?

It is a pure five-line move, with no other file touched. Complete list of behaviour changes:

- **Both objects missing:** the error now names Agent instead of Runtime. This is the fix.
- **Agent missing, Runtime present:** still Agent. No change.
- **Runtime missing, Agent present:** still Runtime. No change.
- **Both present:** same checks, same git calls, same result. No change.
- **`import runtime_protocol`:** it now runs after the Agent check instead of before. If the Agent object is missing, that import no longer happens first, so an import failure there can no longer mask the Agent error. This is immaterial.
- **Mutation boundary:** both objects are still resolved before `work_root.mkdir(...)`, so the "fails before mutation" property holds.

## 3. Does it loosen any guard?

No. Every check that ran before still runs, with the same strictness, before any work root is created.

## 4. Other tests that exercise the changed code

I ran the whole of `tests/test_failure_mode_executor.py` on the worker commit (wrapper, `--basetemp` under the env `tmp`, because the default basetemp trips the temp-confinement check): 9 passed, 3 failed.

| Test | Result | Why |
|---|---|---|
| `test_executor_fails_closed_without_exact_release0_runtime_repo` | passes, no change needed | the Agent object is present in this checkout, so Runtime is still reached and named |
| `test_runtime_repository_override_is_truthful_and_does_not_mutate` | passes, no change needed | same |
| `test_cli_writes_evidence_but_refuses_local_as_hosted` | passes | it does not assert the component |
| `test_executor_runs_real_boundaries_but_local_receipt_is_not_hosted` | fails | missing Runtime object locally; the worker reports it failed before the change too |
| `test_receipt_cannot_admit_synthetic_identity_or_changed_data` | fails | same cause, same report |
| `test_mismatched_historical_object_fails_before_mutation` | fails, new | see point 5 |

`tests/test_shared_driver_m4.py` replaces `execute` with a fake at `:155` and `:189`, so it does not exercise the changed code. `tests/packs/runpod/test_worker_staging.py` and `tests/test_pinokio_backend_executor.py` only define their own local `_git_repo` helpers.

**Risk:** the two Runtime tests now stay green only if the Agent object is present in the lane's checkout. Before the swap they passed in hosted CI regardless, because Runtime failed first. If the hosted checkout lacks that object, both will fail there with `'Agent' == 'Runtime'`. I could not verify this from here; step 3 covers it.

## 5. Is the mock stale, or is the fix wrong?

The mock is stale and the fix is right.

- **What the test intends:** its name and its `:224` assertion say a mismatched historical object (a commit that resolves to something other than the required SHA) must fail before any mutation.
- **Why it fails now:** with Agent resolved first, the mock's fallthrough `raise AssertionError(args)` fires at `:213` on the Agent `rev-parse`. The old order let the test pass only because Runtime happened to be examined first.
- **What I ran:** I replicated the test with the Agent arm from step 1 and the existing Runtime arms. It raised `HistoricalSourcePrerequisiteError` from the mismatch branch at `scripts/failure_mode_executor.py:194` with component "Runtime", the Runtime ref and the Runtime repository, and no work root was created. Both existing assertions hold unchanged.

The Agent arm must match exactly, not answer any `rev-parse`. Otherwise the Runtime `"f" * 40` arm would never be reached and the test would silently stop testing a mismatch.