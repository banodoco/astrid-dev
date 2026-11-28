# Starting baseline — 98ee6e09

The baseline is compared to itself here solely to enumerate starting results; this is not candidate qualification. Command: `PYTEST_ADDOPTS=-rA python3 -m pytest -q scripts/test_records.py scripts/test_checks.py scripts/test_check_project_planning.py scripts/test_agent_documents.py scripts/test_check_docs.py scripts/test_auto_merge.py`. Result: 160 passed, 408 subtests passed. `scripts/test_run_prepare.py` does not exist at the starting SHA. Raw output is retained in the run directory.

| Side | Tests run |
|---|---|
| start | 160 |
| candidate | 160 |

| Bucket | Count |
|---|---|
| regression | 0 |
| no-baseline | 0 |
| preexisting | 0 |
| fixed | 0 |
| missing | 0 |
