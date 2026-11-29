# Completed main run 643169e5 comparison

Observed 2026-11-29 UTC. Candidate run **46292327070** at `7fce4a407b94a0bf38f61cae29e1a8c7cf5bbce7` is compared whole-run to completed main run **46295979042** at `643169e5727d116e3ee83dbc64d4b46562ab34a5`. The existing `compare.py` parsing and R15 assertion are reused by `compare-main-643169e5.py`; existing comparison files are unchanged. Failures win across jobs, and fixed means failed on main and passed or XFAIL on the candidate, as in the original comparison.

| Run | Known IDs | Unique failing/error IDs |
|---|---:|---:|
| Candidate | 10034 | 508 |
| Main 643169e5 | 10027 | 507 |

**New: 1; fixed: 0; inherited: 507.** The complete list of IDs failing on main 643169e5 is [inherited-vs-main-643169e5.txt](inherited-vs-main-643169e5.txt): all 507 also fail on the candidate. [New](new-vs-main-643169e5.txt) and [fixed](fixed-vs-main-643169e5.txt) are separate files.

- `tests/test_artifact_manifest.py::test_committed_artifact_manifest_is_current` fails on the candidate and does **not** fail on main 643169e5.
- `tests/test_p2_commit_phase_capture.py::test_live_watchdog_uses_real_handler_and_private_faulthandler_output` fails on both candidate and main 643169e5.

Counts below are passed/failed/errors/skipped/xfailed/deselected, summed over pytest final summaries per job; they are execution counts, not unique IDs. NO-RESULT means no pytest final summary. The same inventory and quiet-log limitations described in README.md apply.

| Job | Candidate: job ID, conclusion, counts | Main 643169e5: job ID, conclusion, counts |
|---|---|---|
| boundary | 141438481154, success, 1/0/0/0/0/0 | 141449936569, success, 1/0/0/0/0/0 |
| darwin-native | 141438481108, failure, 20/1/0/0/0/10707 | 141449936316, failure, 20/1/0/0/0/10700 |
| landing reference | 141438482567, skipped, NO-RESULT | 141449937430, skipped, NO-RESULT |
| portability-lifecycle (macos-latest) | 141438481207, failure, 595/8/0/59/0/0 | 141449936806, failure, 595/8/0/59/0/0 |
| portability-lifecycle (ubuntu-latest) | 141438481201, failure, 610/7/0/45/0/0 | 141449936778, failure, 610/7/0/45/0/0 |
| sandbox-process-control | 141438480870, failure, 9420/124/371/26/13/0 | 141449936573, failure, 9414/123/371/26/13/0 |
| typescript-client | 141438481253, success, NO-RESULT | 141449936739, success, NO-RESULT |
| unit (macos-latest) | 141438481156, failure, 9409/111/367/130/13/0 | 141449936579, failure, 9403/110/367/130/13/0 |
| unit (ubuntu-latest) | 141438481087, failure, 9513/111/367/26/13/0 | 141449936655, failure, 9507/110/367/26/13/0 |
| windows-realm-publication | 141438481093, success, 172/0/0/13/0/10 | 141449936641, success, 172/0/0/13/0/10 |

## Main-only commits

The compare API (`candidate...main`) reports diverged, ahead 2 and behind 3. The two commits present on main and absent from the candidate are:

- `7502ba9a85bb9433b29e22a68a81319334333be6` — Add focused proof workflow.
- `643169e5727d116e3ee83dbc64d4b46562ab34a5` — Merge R16-Q-F: focused-proof workflow (banodoco/astrid-dev#2274).

Each commit's API file list contains `.github/focused-proof.py`, `.github/workflows/focused-proof.yml`, and `docs/focused-proof.md`. Neither commit touches `packages/python/astrid_runtime_client/generated.py` or `scripts/artifact_manifest.py`.

## Commands

Run from `/home/user/codex/q9` with `GH_TOKEN` set. These are GET-only API calls. Original candidate/R15 job metadata and logs are reused as described in README.md.

```sh
gh api 'repos/banodoco/astrid-runtime/actions/runs/46295979042/jobs?per_page=100' > /tmp/q9-jobs-46295979042.json
python3 -c "import json; d=json.load(open('/tmp/q9-jobs-46295979042.json')); [print(j['id']) for j in d['jobs'] if j['conclusion'] != 'skipped']" | xargs -P 8 -n 1 bash -c 'gh api "repos/banodoco/astrid-runtime/actions/jobs/$0/logs" > "out/logs/46295979042-$0.log" || echo "FAILED $0" >&2'
python3 out/compare-main-643169e5.py
gh api 'repos/banodoco/astrid-runtime/compare/7fce4a407b94a0bf38f61cae29e1a8c7cf5bbce7...643169e5727d116e3ee83dbc64d4b46562ab34a5' > /tmp/q9-compare-candidate-to-main.json
for sha in 7502ba9a85bb9433b29e22a68a81319334333be6 643169e5727d116e3ee83dbc64d4b46562ab34a5; do
  gh api "repos/banodoco/astrid-runtime/commits/$sha" > "/tmp/q9-commit-$sha.json"
done
```

No acceptance decision is made.
