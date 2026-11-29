# Integrated scoped comparison — 0693b50b

Both sides used `PYTEST_ADDOPTS=-rA`. Candidate command: `python3 -m pytest -q scripts/test_records.py scripts/test_checks.py scripts/test_check_project_planning.py scripts/test_agent_documents.py scripts/test_check_docs.py scripts/test_auto_merge.py scripts/test_issue_intake.py scripts/test_rule_homes.py scripts/test_run_prepare.py scripts/test_run_check_start.py`. Result: 284 passed, 489 subtests passed. Baseline command is recorded under 98ee6e09; raw logs are retained in the run directory. Agent-test verdicts and final CI/review are separate.

| Side | Tests run |
|---|---|
| start | 160 |
| candidate | 284 |

| Bucket | Count |
|---|---|
| regression | 0 |
| no-baseline | 0 |
| preexisting | 0 |
| fixed | 0 |
| missing | 0 |
