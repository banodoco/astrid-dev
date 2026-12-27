# Verify the installer environment for AG-C1av

The [Plan 91 shard](https://github.com/banodoco/astrid-agent/actions/runs/51864683325/job/160347534211) reached Runtime's Pinokio stop check in a case that had started outside Pinokio. A prior test launched the service wrapper inline. The wrapper selected Pinokio and left that choice in its parent process. The later stop check correctly required a selected source profile.

The [owner released the Agent check](https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-8115081938). Keep Runtime admission intact. [Agent #1124](https://github.com/banodoco/astrid-agent/pull/1124) scopes the test environment to the simulated child. Use that single producer. Keep [AG-B4](https://github.com/banodoco/astrid-agent/actions/runs/50725351381) on the receiving branch so the stopped-app test double accepts the existing `persist_choices` argument.

## Ordered local results

Each count includes eight service tests followed by the corrupt, stopped-app and replacement cases. Both runs started with the same clean settings.

| Agent | Runtime | Original | With #1124 | With #1124 and AG-B4 |
| --- | --- | --- | --- | --- |
| 14af82362c | b9cf378a | 8/11 | 11/11 | AG-B4 already present |
| 320ae643 | 603972c9 | 8/11 | 10/11 | 11/11 |

On 320ae643, the lone remaining failure after isolation was a test double that refused a keyword argument. The only other change in the last column was the existing transaction test blob `f1a38437dd2a7cc2d926209a61ebad1aa17cea5d`. The isolated service environment test blob is `d8999e001e1fd999a3e0c869fb12f31c8c064d70`.

## Receiving proof

Use a disposable home and the Agent test environment with its recorded Runtime available to the isolated Python child as well as the parent. The lock holder needs a private loopback socket. In Bash, point `DEV` at this Dev checkout and run these commands from the Agent root.

```bash
mapfile -t ids < "$DEV/plans/91-agent-main-green/evidence/ag-c1av.selectors"
test "${#ids[@]}" -eq 11 && python -B -m pytest -q "${ids[@]}"
python -B -m pytest -q tests/test_installer_startup_stop.py
```

Record the receiving Agent and Runtime revisions, both fixture blobs, both results and the retained refusal. A single green test in isolation cannot establish order independence. The `False-0` service integration case still needs its separate real service check on AG-C1ak. The full matrix, other D8 decisions and existing release gates stay open.
