# Calibrate workers on historical tasks

The [Optimiser](../agent/roles/optimiser.md) uses this procedure for an assigned experiment. Start with [calibration decisions](../agent/roles/optimiser/calibrate-model-routes.md). Preserve production assignments and keep generated branches, evidence and costs private.

| Sample | Fixed cases | Method |
| --- | --- | --- |
| [N](../scripts/worker_replay/corpus/N) | Ten ordinary Astrid Dev repairs | Python checks in a fresh source tree |
| [X](../scripts/worker_replay/corpus/X) | Ten extra-hard Astrid Dev repairs | Same controller and isolation, including Git and board simulations |
| [S](../scripts/worker_replay/cases.json) | Seven coding tasks, one design and two reviews | [Original S procedure](worker-replay.md) with its macOS grading environment and separate design and review rubric |

These are historical labels. N and X concentrate on workflow tooling. Several cases share a plan. The sample does not predict success on arbitrary projects. The [older pilot](worker-replay-pilot.md) used different tools. Keep those results separate.

## Prepare a cloud worker trial

Use a dedicated Linux machine with Git, tar, Python 3.11 or later, a clean virtual environment, pytest 9.0.2, OMP and Bun. Check the [model and isolation setup](worker-replay.md#select-models-and-isolate-omp). Use a non-root account with working unprivileged bubblewrap namespaces, or supply the local image IDs below. Keep the runner and evidence outside system directories. Use private full-history clones of Astrid Dev and Otto. Keep credentials with the supervisor. The source copy has no Git history or push destination.

Set `OTTO_HISTORY` to the Otto checkout and `RESULTS` to a new private directory outside either checkout. From the Astrid Dev root, run these offline commands first.

```sh
umask 077
python3 -B -m unittest discover -s scripts/worker_replay -t scripts
python3 -B -m scripts.worker_replay.campaign --route X --otto "$OTTO_HISTORY" --out "$RESULTS/x-controls"
python3 -B -m scripts.worker_replay.campaign --route N --otto "$OTTO_HISTORY" --out "$RESULTS/n-controls"
```

Append selected task IDs to use a subset. Add `--models deepseek` or `--models qwen` without `--live` to also probe the selected OMP configuration and its isolation without sending a prompt. A successful probe does not establish provider access. For instance, start with `117-R1.8` on X and `111-R1.1` on N. The controller reads the base and accepted commits from the local Astrid history and loads the matching Otto pin when used. Fetch any missing exact commits from their source repositories during preparation. A failed control blocks that case. Investigate infrastructure errors independently and rerun the same cases in a fresh directory. Preserve all earlier evidence.

For Docker isolation on Linux, set `REPLAY_OMP_IMAGE` to an installed image ID containing Bash, OMP, Bun and the normal Linux tools. Set `REPLAY_TEST_IMAGE` to a local Python image ID with Git and pytest. Use full `sha256` image IDs. Test containers run without network access and see only an expendable copy, a temporary home and the pinned dependency. Verify local Ollama is running on the worker host and the requested tag is installed before choosing Qwen. Never substitute a remote Qwen model. No credentials are needed for historical checks.

## Select the experiment

Only use `--live` for explicitly authorized models, cases and spend. Each command below selects a distinct ten-task feasibility trial. Run the independent batch even if one provider is unavailable. Use `--models deepseek,qwen` on the **same route and IDs** for a matched pair when authorized. Other supported choices are `astra` and `kimi`. Lock the seed, revision, OMP version, tools, grants and time budget before seeing results.

```sh
python3 -B -m scripts.worker_replay.campaign --route X --models deepseek --otto "$OTTO_HISTORY" --out "$RESULTS/x-flash" --live
python3 -B -m scripts.worker_replay.campaign --route N --models qwen --otto "$OTTO_HISTORY" --out "$RESULTS/n-qwen" --live
```

The controller repeats controls before each live case. Check the visible baseline, reproduce the held-out failure with tests from the accepted commit, then check the scoped historical repair on both suites. A worker gets the historical tree, reconstructed assignment and writable scope. OMP can read and edit code and tests. The supervisor runs focused tests on request (`CHECK` on its own line) and on submission. Name added tests `test_replay_*` so the selector includes them. Return bounded visible output for repairs. Each turn starts fresh on the same edited tree. Stop on green submission, a third occurrence of a failure, eight turns or 45 minutes including visible checks. Use no helpers, board writes, arbitrary shell, production secrets or pushes. This measures a supervised coding worker. It excludes dispatcher overhead, helper performance and production review latency.

## Judge and report

Read `results.json` privately. Keep the per-case controls, turn folders, observed provider and model, usage, prompt digest, changed paths, patches, elapsed time and test logs. An OMP selector alone cannot prove a particular upstream weight revision. Record the Ollama model digest separately. A stopped batch leaves all earlier results in place. Resume with unattempted IDs and a fresh output directory. Resolve uncertain attempts before retrying.

Use the [blind scoring protocol](worker-replay-fairness.md#judge-blind) with the actual N or X brief instead of the S-specific obligations. Check the anonymous packet for incidental identifiers before giving only that packet and the baseline to two fresh reviewers. Resolve differences with a third. Review the first and final submissions separately. Require working behaviour, preserved assertions, meaningful new coverage, correct scope, visible and hidden passes and no material regression. Flag timeouts, missing tests, broken controls and unavailable services separately. A green visible suite alone earns no acceptance. Keep a missing model observation unknown.

Complete the [run sheet](../agent-tests/runs/TEMPLATE.md) with per-case verdicts, repair counts, time, known costs, independent review, excluded evidence and an explicit next decision. Show unknown costs separately. Do not rank models on disjoint samples or let the test change the dispatcher.
