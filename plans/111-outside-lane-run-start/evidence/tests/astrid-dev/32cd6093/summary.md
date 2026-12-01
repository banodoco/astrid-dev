# Scoped comparison — 32cd6093

The candidate is an interim project head; ORS-6 and final review are not included. Both sides used `PYTEST_ADDOPTS=-rA`. Candidate commands: `python3 -m pytest -q scripts/test_records.py scripts/test_checks.py scripts/test_agent_documents.py scripts/test_rule_homes.py scripts/test_run_prepare.py scripts/test_run_check_start.py` and `python3 -m pytest -q scripts/test_check_project_planning.py scripts/test_check_docs.py scripts/test_auto_merge.py scripts/test_issue_intake.py`. Baseline command and result are in the 98ee6e09 evidence. Raw logs are retained in the run directory.

| Side | Tests run |
|---|---|
| start | 160 |
| candidate | 283 |

| Bucket | Count |
|---|---|
| regression | 0 |
| no-baseline | 0 |
| preexisting | 0 |
| fixed | 0 |
| missing | 0 |
