<!-- Provenance: Codex worker R16-Q-09 (Terra) for the Release 16 Qualifier, 29 Nov 2026. The Qualifier verified in the raw job logs: the artifact-manifest id (fails on the candidate, passes on both references), the watchdog id (also fails on main 643169e5, macOS job) and the custody id (fails on main d8a400cd; declared XFAIL on R15). Counts were not otherwise re-derived. Raw job logs are in the cited Actions runs. No acceptance call is made here. -->
# Runtime LM-1 whole-run comparison

Observed 2026-11-29 UTC. Candidate CI workflow_dispatch run **46292327070**, branch `release/16/plan-79`, SHA `7fce4a407b94a0bf38f61cae29e1a8c7cf5bbce7`. R15 CI run **45534428426**, SHA `686ca695469bda48cd40a70824c4ccef2a137284`. Completed main CI run **46205916937**, SHA `d8a400cd88110efd1dfc9a6fccc80cd56afff3dc`. Newer main run **46295979042**, SHA `643169e5727d116e3ee83dbc64d4b46562ab34a5`, was in progress when listed and is not the completed comparison reference. The compare API reports `diverged`, ahead 3, behind 2, merge base `d8a400cd88110efd1dfc9a6fccc80cd56afff3dc`: current main head is not an ancestor of the candidate.

All jobs are in [per-job.md](per-job.md), including IDs, conclusions, counts, and the changed Darwin job. Logs and API responses are retained here. Failing means FAILED or ERROR, with failures winning over passes across every job in the whole run. The parser includes failed subtest IDs, and counts an XFAIL as an expected pass; a candidate failure absent from a reference's failing union is NEW even if not observed in that reference. Fixed means an R15/main failure with a passing or expected-XFAIL candidate result. These are ID unions, not execution counts.

| Whole run | Known IDs | Unique failing/error IDs |
|---|---:|---:|
| Candidate | 10034 | 508 |
| R15 | 9958 | 507 |
| Main | 10027 | 506 |

R15's re-derived 507 failing IDs exactly equal `astrid-dev/releases/16/evidence/reference-r15/runtime-r15-failing-ids.txt` (both set differences zero).

| Reference | NEW | fixed | inherited | Known reference IDs absent from candidate |
|---|---:|---:|---:|---:|
| R15 | 3 | 2 | 505 | 0 |
| main | 2 | 0 | 506 | 0 |

See the six `*-vs-*.txt` files and `ids-missing-from-candidate.txt`. The latter is a lower bound, not proof of zero omissions; missing IDs and NO-RESULT jobs remain red pending explanation. IDs are unioned across jobs before comparing: no shard-to-shard comparisons.

## New ID evidence

- `tests/test_artifact_manifest.py::test_committed_artifact_manifest_is_current`: looks like a real candidate regression in the committed artifact manifest. Candidate Ubuntu, macOS and sandbox jobs fail; the macOS and Ubuntu errors say to run `python scripts/artifact_manifest.py` and identify `packages/python/astrid_runtime_client/generated.py: changed`. It passed in all three comparable jobs on both references.
- `tests/test_p2_commit_phase_capture.py::test_live_watchdog_uses_real_handler_and_private_faulthandler_output`: plausible intermittent or macOS timing/venue issue, not established. Candidate macOS reports `assert sampling["sample_total"] > 0`, actual 0; candidate Ubuntu and sandbox pass, and it passed on both references across all three jobs. A real platform-specific regression remains possible without repeats.
- `tests/test_installed_pack_custody_spawn.py::test_real_custody_spawn_launches_granted_installed_pack_and_refuses_ungranted`: NEW against R15 but inherited against main; candidate and main Darwin fail with HTTP 409, `independent executable identity disagrees with profile` (expected 200). R15 explicitly XFAILed this ID with an installed-pair source-closure mismatch, so its successful job is not evidence the test passed normally. This looks like a reproducible Darwin custody/identity failure already present on main, not a proven candidate-introduced regression; the cause and whether venue-dependent are unverified.

## Commands

Run in `/home/user/codex/q9` with `GH_TOKEN` set. API metadata saved in this directory; listing was performed before selecting the latest completed main reference. No API write calls were made.

```sh
gh api 'repos/banodoco/astrid-runtime/actions/workflows/ci.yml/runs?branch=release/16/main&per_page=10' > /tmp/q9-runs.json
gh api repos/banodoco/astrid-runtime/compare/643169e5...7fce4a407b94a0bf38f61cae29e1a8c7cf5bbce7 > /tmp/q9-compare.json
for id in 46292327070 45534428426 46295979042 46205916937; do
  gh api "repos/banodoco/astrid-runtime/actions/runs/$id/jobs?per_page=100" > "/tmp/q9-jobs-$id.json"
done
mkdir -p out/logs
python3 - <<'PY' > /tmp/q9-joblist
import json
for rid in (46292327070,45534428426,46205916937):
    for j in json.load(open(f'/tmp/q9-jobs-{rid}.json'))['jobs']:
        if j['conclusion'] != 'skipped': print(rid,j['id'])
PY
cat /tmp/q9-joblist | xargs -P 8 -n 2 bash -c 'gh api "repos/banodoco/astrid-runtime/actions/jobs/$1/logs" > "out/logs/$0-$1.log" || echo "FAILED $0 $1" >&2'
python3 out/compare.py
```

The script uses `astrid-dev/env/baseline-diff.py` to parse each complete log, unions outcomes across all jobs, asserts exact R15 set equality, and emits these files. The table adds per-step final pytest counts, with multiple pytest steps summed; they are not unique IDs. Skipped landing jobs have no log/result; `typescript-client` has no pytest summary and is NO-RESULT even though its job conclusion is success. Other quiet pytest jobs have final counts but do not enumerate passing IDs.

## Not verified

- Full collected inventories are not available in the logs. Quiet jobs do not enumerate individual passed IDs; skipped tests are summarized by source location, and deselected tests by count only. Thus known missing counts are lower bounds, not a proof that no tests were dropped or deselected. This is unresolved/red.
- No pytest result exists for the skipped landing jobs or TypeScript jobs; the latter runs a non-pytest suite. No claim of pytest success for these jobs is made. No missing job names were observed.
- No reruns, causality investigation, local execution, or independent venue diagnosis was performed. Error classifications above are evidence-based hypotheses. No acceptance decision is made.
