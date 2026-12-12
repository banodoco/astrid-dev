# Agent #779 Darwin gate

**Hold the landing.** The [ordered candidate](https://github.com/banodoco/astrid-agent/actions/runs/48957260067/job/150578058598) at `36dd3357` ran the same 62 test IDs as the [release baseline](https://github.com/banodoco/astrid-agent/actions/runs/48888293115/job/150347862943) and [served baseline](https://github.com/banodoco/astrid-agent/actions/runs/47052288252/job/144066952335). The candidate passed 48. The [strict comparison](summary.md) with both baselines found [13 existing failures](preexisting.txt) and [one regression](regression.txt). All three logs were complete. [SHA-256 hashes](logs.sha256) use workflow run IDs as filenames.

The audio render test passed on both ordered baselines. On the candidate it failed after 1.374148 seconds of reconciliation. The reported line in `process_group.py:663` raises a saved uncertainty. It does not establish where the deadline elapsed. The isolated [Plan 70 comparison](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7647707123) found different unobserved intervals on release and candidate. It cannot establish inheritance for this run.

[Core owns the timing comparison](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7649385256). [H3 owns the remaining jobs](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7649361388). Retain the ordered gate, original limits and failure IDs.

```sh
python3 -I env/baseline-diff.py --strict --baseline release=48888293115.darwin --baseline served=47052288252.darwin --candidate 48957260067.darwin --out darwin
```
