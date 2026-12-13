Changed: tests/helpers/pod_jobs_runtime.py — LoopbackPod now keeps a set of distinct admitted job ids: LocalTransport._request records response.json()["id"] on each successful POST /jobs, and record_count returns len(set) (0 before any admission) instead of len(agent.jobs). No test file changed.

Why: stale-test. The pinned lifecycle agent evicts drained records on the next admission, so len(agent.jobs) is no longer cumulative: pod_agent.py:675 evict_drained_jobs "Drop replay records from prior jobs after a new ID is admitted", called at :874 before admitting a new POST /jobs id. Source stating the new behaviour: runpod-lifecycle c47fa76 (3 Nov 2026, "K27 count active pod jobs and reap drained output") introduced evict_drained_jobs; astrid-agent 303f12f5b (4 Nov 2026, "Align the Agent lifecycle test source with K27") first pinned it; current pin 9f88ef7 still contains it. The helper (53ad8d55b, 29 Oct) and assertions (69959b221, 31 Oct) predate it. Local base failure: assert (21-17) == (1-1) at test_pod_held_budget.py:276 — charge delta correct, only record_count leg wrong.

Ids now passing:
tests/scripts/test_pod_held_budget.py::test_late_staging_failure_measures_four_record_shortfall
tests/scripts/test_pod_held_budget.py::test_staged_candidate_plus_installer_h3_measured_budget
tests/scripts/test_pod_held_budget.py::test_staging_failure_and_exact_reconciliation_measured_allowance[lost-stage-response]
tests/scripts/test_pod_held_budget.py::test_staging_failure_and_exact_reconciliation_measured_allowance[terminal-stage-failure]

Still failing: none of the card ids. Consumer files keep 4 pre-existing failures, unchanged base to head: test_pod_jobs.py::test_cold_claim_keeps_recipe_storage_reserve, test_held_installed_followup_uses_warm_scratch[exact-20gb], [installed-pod-headroom], [insufficient-20gb].

Proof:
bash scripts/worker-env/agent-pytest.sh -v -rA <4 ids> — base: 4 failed; head: 4 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/scripts/test_pod_held_budget.py — base: 4 failed, 0 passed; head: 4 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/scripts/test_pod_jobs.py tests/sdk/test_p4_ten_note_provider.py — base: 99 passed, 36 failed; head: 131 passed, 4 failed. Sorted PASSED/FAILED diff: 32 ids flipped FAILED to PASSED, 0 flipped PASSED to FAILED; test_p4 ids unchanged.