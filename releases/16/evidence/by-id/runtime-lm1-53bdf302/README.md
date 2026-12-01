<!-- Provenance: Codex worker R16-Q-11 (Terra) for the Release 16 Qualifier, 29 Nov 2026. The Qualifier verified in the raw candidate job logs that test_artifact_manifest.py::test_committed_artifact_manifest_is_current passes in all three jobs that run it and that the custody id fails as on main. Counts were not otherwise re-derived. Raw job logs stay in the cited Actions runs (46305163874, 46295979042, 45534428426). No acceptance call here; Runtime #141 was merged by the Lead on this comparison. -->
# Runtime LM-1 re-comparison

Observed 2026-11-29 UTC. Candidate CI workflow_dispatch run **46305163874**, `release/16/plan-79`, SHA `53bdf3022e35dd917e809f4db3a5ae3e5988c825`, completed failure. References: Release 15 run **45534428426**, SHA `686ca695469bda48cd40a70824c4ccef2a137284`; and main run **46295979042**, SHA `643169e5727d116e3ee83dbc64d4b46562ab34a5`, completed failure. A fresh branch GET confirms main's head is `643169e5727d116e3ee83dbc64d4b46562ab34a5`; a fresh ci.yml run listing confirms 46295979042 is the newest completed run on `release/16/main`. Compare API reports candidate ahead 5, behind 0. API responses are retained here; full job logs are in `../logs/`.

The comparison parses complete job logs using the unchanged loading and parser logic from `../compare.py` and `astrid-dev/env/baseline-diff.py`, as in `../compare-main-643169e5.py`. Outcomes are unioned across the entire run, with failures winning. XFAIL is treated as passed; fixed means reference failure with candidate pass or XFAIL. Failed subtest IDs are included. R15's re-derived failing set exactly equals the 507 IDs in `astrid-dev/releases/16/evidence/reference-r15/runtime-r15-failing-ids.txt` (both set differences zero).

| Run | Known IDs | Unique failing/error IDs |
|---|---:|---:|
| Candidate | 10034 | 506 |
| R15 | 9958 | 507 |
| Main | 10027 | 507 |

| Reference | New | Fixed | Inherited | Known IDs absent from candidate |
|---|---:|---:|---:|---:|
| R15 | 1 | 2 | 505 | 0 |
| Main | 0 | 1 | 506 | 0 |

The six `new`, `fixed`, and `inherited` files contain complete sorted ID lists. [Per-job table](per-job.md) gives job IDs, conclusions, counts, and failing IDs for any job whose conclusion differs. [Missing IDs](ids-missing-from-candidate.txt) is a **lower bound only**: zero known missing does not prove zero omissions.

The sole new ID versus R15, `tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted`, is **inherited from main**. Candidate and main both fail in darwin-native with HTTP 409, `independent executable identity disagrees with profile`, where 200 was expected. R15 marked the test XFAIL for an installed-pair source-closure mismatch; the parser treats that as passed. The underlying cause and venue dependence are not established. There are no new IDs versus main.

The previously new manifest ID `tests/test_artifact_manifest.py::test_committed_artifact_manifest_is_current` is explicitly reported PASS in each candidate job that reports running it: unit Ubuntu (141478726850), unit macOS (141478727055), and sandbox-process-control (141478726645). The watchdog ID `tests/test_p2_commit_phase_capture.py::test_live_watchdog_uses_real_handler_and_private_faulthandler_output` passes in all three candidate jobs, whereas main fails in unit macOS and passes in Ubuntu and sandbox. It is fixed by the comparison's observed-outcome definition; the earlier main and candidate macOS failure and this pass are consistent with intermittency, but do not establish its cause. Custody behaves like main: darwin-native fails with the same 409 identity message.

## Commands

From `/home/user/codex/q9`, with `GH_TOKEN` set. Only GET API calls were made. R15 and main full logs and job metadata were retained from the preceding comparisons documented in `../README.md` and `../README-addendum.md`.

```sh
gh api repos/banodoco/astrid-runtime/branches/release%2F16%2Fmain > /tmp/q9-r3-branch.json
gh api 'repos/banodoco/astrid-runtime/actions/workflows/ci.yml/runs?branch=release/16/main&per_page=100' > /tmp/q9-r3-runs.json
gh api 'repos/banodoco/astrid-runtime/compare/643169e5727d116e3ee83dbc64d4b46562ab34a5...53bdf3022e35dd917e809f4db3a5ae3e5988c825' > /tmp/q9-r3-compare.json
gh api repos/banodoco/astrid-runtime/actions/runs/46305163874 > /tmp/q9-r3-candidate.json
gh api 'repos/banodoco/astrid-runtime/actions/runs/46305163874/jobs?per_page=100' > /tmp/q9-jobs-46305163874.json
python3 -c "import json; d=json.load(open('/tmp/q9-jobs-46305163874.json')); [print(j['id']) for j in d['jobs'] if j['conclusion'] != 'skipped']" | xargs -P 8 -n 1 bash -c 'gh api "repos/banodoco/astrid-runtime/actions/jobs/$0/logs" > "out/logs/46305163874-$0.log" || echo "FAILED $0" >&2'
python3 out/lm1-53bdf302/compare.py
```

## Not verified

- Full collected inventories are unavailable: quiet logs do not enumerate all passing IDs, skips are summarized by location, and deselections by count. Missing-ID counts are lower bounds and cannot establish that no tests were dropped or deselected.
- Skipped landing jobs have no results. TypeScript jobs have no pytest summary; their job success does not imply a pytest result. No job names are missing among these runs.
- No reruns, local execution, causality analysis, or independent venue diagnosis were performed. No acceptance decision is made.
