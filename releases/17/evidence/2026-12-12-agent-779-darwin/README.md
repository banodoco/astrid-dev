# Agent #779 Darwin gate

**Initial hold, superseded for integration by the [Lead decision](../2026-12-12-agent-779/README.md#lead-landing-decision).** The [ordered candidate](https://github.com/banodoco/astrid-agent/actions/runs/48957260067/job/150578058598) at `36dd3357` ran the same 62 test IDs as the [release baseline](https://github.com/banodoco/astrid-agent/actions/runs/48888293115/job/150347862943) and [served baseline](https://github.com/banodoco/astrid-agent/actions/runs/47052288252/job/144066952335). The candidate passed 48. The [strict comparison](summary.md) with both baselines found [13 existing failures](preexisting.txt) and [one regression](regression.txt). All three logs were complete. [SHA-256 hashes](logs.sha256) use workflow run IDs as filenames.

The audio render test passed on both ordered baselines. On the candidate it failed after 1.374148 seconds of reconciliation. The reported line in `process_group.py:663` raises a saved uncertainty. It does not establish where the deadline elapsed. The isolated [Plan 70 comparison](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7647707123) found different unobserved intervals on release and candidate. It cannot establish inheritance for this run.

[Core owns the timing comparison](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7649385256). [H3 owns the remaining jobs](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7649361388). Retain the ordered gate, original limits and failure IDs.

```sh
python3 -I env/baseline-diff.py --strict --baseline release=48888293115.darwin --baseline served=47052288252.darwin --candidate 48957260067.darwin --out darwin
```

## Matched Darwin observation on 12 December

The [one ordered comparison](https://github.com/banodoco/astrid-agent/actions/runs/48962381475/job/150594326207) reproduced the audio failure on both the release tree `5dc3c137` and the proposed change `36dd3357`. The [diagnostic ref](https://github.com/banodoco/astrid-agent/commit/c7bdc7d10c324e9e325563d16edc59173ca3959d) changed only the workflow. The two environment files matched byte for byte, as did the result files. Each side ran the same 62 IDs in the same order. Each returned 48 passes and the same 14 failures, exactly the union of [preexisting.txt](preexisting.txt) and [regression.txt](regression.txt). Both test processes exited 1. The workflow succeeded because it validated the observation.

Audio was case 53. On the thread that first reported expiry in `process_group.py`, the interval from line 676 to 677 covers `_process_snapshot()`. The first exception was at line 2894 from the nested check at 3422, before a loop round. Lines 3426, 3446 and 670 retained the failure.

| Tree | Snapshot elapsed, ms | Snapshot thread CPU, ms | Return to nested check, ms |
| --- | ---: | ---: | ---: |
| Release | 1204.119 | 1196.119 | 0.992 |
| Candidate | 1208.148 | 1196.990 | 0.528 |

To verify, extract [artifact 16612837615](https://github.com/banodoco/astrid-agent/actions/runs/48962381475/artifacts/16612837615) and check [ordered.sha256](ordered.sha256) against its JSON files. Filter each trace to the thread of its sole 2894 event. Use the preceding 676, 677 and 3422 events on that thread and subtract the wall and thread CPU timestamps in nanoseconds. Compare the ordered IDs, outcome maps and exit codes in the two results files.

The observation isolates the interval in this instrumented run. It cannot establish how much the observer cost or explain the original uninstrumented run. Both official baselines passed the audio case. The candidate obligation stays open. [Core owns that comparison](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7650256902). At the time of this diagnostic a separate [Ubuntu frame comparison](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7650233274) also remained open.
