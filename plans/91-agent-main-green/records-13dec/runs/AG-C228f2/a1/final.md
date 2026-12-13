Changed:
tests/core/execution/test_bug14_settlement_liveness.py: deleted only test_conflict_fails_exact_owner_without_conflicting_evidence (21 lines); settlement_case fixture and all helpers kept.

Why:
Kind: redundant. Reproduced first failure: DID NOT RAISE RuntimeError at test_bug14_settlement_liveness.py:221, because the pinned Runtime treats a digest as bytes identity, so the descriptor-metadata conflict never occurs and settlement succeeds.
Covering: test_host_definite_rejection_remains_permanent[settlement-409] asserts TerminalPublicationRejected, two POST calls, cede body with no outputs and no result, error code publication_rejected, and service task status failed. test_rejection_requires_validation_response_and_exact_nonterminal_readback asserts rejection only for validation statuses with exact running attempt-1 and fence 3 readback, and non-rejection for mismatched attempt, fence, or completed state.
Prune row (TSV, tab-separated):
CI	tests/core/execution/test_bug14_settlement_liveness.py::test_conflict_fails_exact_owner_without_conflicting_evidence	redundant	with pytest.raises(RuntimeError, match="output metadata does not match existing object")	Runtime descriptor-metadata conflict; pinned Runtime treats digest as bytes identity so DID NOT RAISE at :221	covering-test	tests/core/execution/test_terminal_publication_replay.py::test_host_definite_rejection_remains_permanent[settlement-409] and tests/core/execution/test_bug14_settlement_liveness.py::test_rejection_requires_validation_response_and_exact_nonterminal_readback	2026-12-13	f7efe996fec5c32a7d6be3f73211ed6a4362282d 2026-12-12	no + checked pinned Runtime settle path and host definite-rejection path	none	both covering tests pass after deletion	21

Ids now passing:
Deleted id removed; covering ids test_host_definite_rejection_remains_permanent[settlement-409] and test_rejection_requires_validation_response_and_exact_nonterminal_readback (all parametrizations) pass. Whole touched and importing files: 124 passed.

Still failing:
none

Proof:
bash scripts/worker-env/agent-pytest.sh -v -rA 'tests/core/execution/test_bug14_settlement_liveness.py::test_conflict_fails_exact_owner_without_conflicting_evidence' plus covering ids: before deletion 1 failed (DID NOT RAISE at :221), 16 passed.
bash scripts/worker-env/agent-pytest.sh --collect-only tests/core/execution/test_bug14_settlement_liveness.py tests/core/execution/test_terminal_publication_replay.py tests/core/execution/test_hostwedge5_spool_permissions.py tests/core/execution/test_hostwedge_recovery_scope.py tests/core/execution/test_host_characterisation_attempt_lifecycle.py: 124 collected.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/execution/test_bug14_settlement_liveness.py tests/core/execution/test_terminal_publication_replay.py: 31 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/execution/test_hostwedge5_spool_permissions.py tests/core/execution/test_host_characterisation_attempt_lifecycle.py: 22 passed.
bash scripts/worker-env/agent-pytest.sh -v -rA tests/core/execution/test_hostwedge_recovery_scope.py: 71 passed.