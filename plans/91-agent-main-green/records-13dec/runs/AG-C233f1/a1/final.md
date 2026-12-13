Changed: tests/core/test_pack_coherence_elements.py — added "pack_api": "2.0" to the tmp-path fixture pack manifest; no assertion changed.
Why: stale-test. Reproduction showed `assert 0 == 1` at line 68 with `quarantined optional pack 'rendering': Pack does not declare pack_api compatibility`, so the external tmp-path pack was quarantined and `load_pack_elements` returned (). Source: astrid-agent 6cb3c6504 (5 Nov 2026, 'Connect retained pack CLI validation and build consumers': external packs must declare pack_api) on top of edaa8e7c1 (5 Nov 2026); the test function last changed 71d43e003 (14 Oct 2026).
Ids now passing: tests/core/test_pack_coherence_elements.py::test_v3_element_resources_wire_helper_identity_into_both_projections
Still failing: none
Proof: before fix, `bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/test_pack_coherence_elements.py::test_v3_element_resources_wire_helper_identity_into_both_projections` — 1 failed (assert 0 == 1).
Proof: after fix, same command — 1 passed.
Proof: `bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/test_pack_coherence_elements.py tests/test_capability_ledger.py` — 15 passed, 0 failed.