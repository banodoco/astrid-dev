# Plan 104 · Release 21 scope review

31 Dec 2026 · [Inspection pins, rehearsal and review status](../../../releases/21/evidence/scoping/preparation.md) · [Queue](../tasks.md)

**Must.** After a provider dies, recover admitted work with a second authorized adapter. Preserve exactly one effect and one receipt, a user-visible checkpoint and a usable independent edit. Extra provider breadth can wait. The owner selects supported providers, cost and retention limits.

**Initial finding and correction.** Existing takeover proof keeps a live host. Add an App branch to AG-4 and test the UI after the host dies. AG-1 traces durable and ephemeral state, AG-2 and RS1 set a minimal checkpoint, AG-3 can prove distinct adapters in isolation. Keep private reasoning and credentials out of the checkpoint. AG-4 consumes landed 103, then AG-5 and R test the combined installation. R22 does not consume an adapter from 104.

**Inspection.** Agent `astrid/chat/astrid-shared-acp-sessions.ts:117–119,259–266` drops process state. Compare `astrid-acp-takeover.test.ts:26` with Runtime `runtime_protocol/service.py:9800–9838` and `tests/test_execution_identity_settlement.py`. In App use `useAgentSession.test.tsx:347,370,612` as a starting point for restart, expiry and revoke. Reconcile what App shows against persisted receipts.

**Next.** At AG-1 re-estimate the 15–35 engineering days. Confirm at least one approved real provider. If that path is unavailable, isolated adapters remain diagnostic and the restart promise stays open.
