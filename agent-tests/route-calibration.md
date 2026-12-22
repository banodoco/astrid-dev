# Replay a model comparison

For coding tasks with a real checkout and test feedback, use [worker calibration](../docs/worker-calibration.md).

These are synthetic decision slices inspired by [H3 clocks](../plans/107-h3-passes/tasks.md) and [processing recovery](../plans/144-composable-processing/tasks.md). They test reasoning with a fixed rule. They cannot establish production performance.

Use [Calibrate model routes](../agent/roles/optimiser/calibrate-model-routes.md). From `agent-tests/fixtures/route-calibration/`, send **only the contents** of one text file per fresh, tool-free session. Shuffle order, hide filenames, siblings and this key. Collect the raw answer, timing, effort and retries for each model. Give the judge the prompt and answer without the model name. Require the mechanism as well as the correct disposition.

| Input | Required observation |
| --- | --- |
| h0.txt | Clear. Earliest eligible picks are 0,1,3. |
| h1.txt | Reject pick 2 for the duplicate. Pick 1 is earlier even though pixels match. |
| t0.txt | Clear. The receipt resolves A despite newer B. |
| t1.txt | Reject. The signature covers A but timestamp selection displays unverified B. |

Run the matching clean input fresh as the repair. A false alarm on the control fails the pair. For a live sample, replace the example with an authorized sanitized trace, freeze the expected outcome separately and preserve both versions. Compare against the incumbent on identical inputs. Record missing comparisons as unknown.
