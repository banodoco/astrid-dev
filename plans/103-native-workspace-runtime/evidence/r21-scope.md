# Plan 103 · Release 21 scope review

31 Dec 2026 · [Inspection pins, rehearsal and review status](../../../releases/21/evidence/scoping/preparation.md) · [Queue](../tasks.md)

**Must.** Make one native writer preserve history, backup and recovery. Hand off tenant transactions, private objects, grants and replay before freeze. Keep tool termination independent of a provider. The incoming Lead owns scope and rollback decisions with the owner. The orchestrator owns the packet and proofs.

**Initial finding and correction.** The outline put the design stop behind implementation and left the Python authority in place. Move the four interfaces and caller inventory into NR-1. Have the R22 consumers challenge them at RS1 before NR-2. Add NR-8 only after independent parity and explicit retirement approval. Preserve client tools and a reversible installer. Do not operate two writers.

**Inspection.** Runtime `pyproject.toml:15–18`, `runtime_protocol/daemon.py:345`, `backup.py:708` and `upgrade.py:37` still point at an existing service. Check the acceptance fence at `runtime_protocol/store.py:954–979`, `astrid_runtime/workspace_adopt.py:26` and `workspace_copy.py:18`. Keep `tests/test_workspace_copy.py:78,190,252` and `test_workspace_adopt.py:92,101,489` as negative references. Reuse 54 SP-0a and Agent `tests/sdk/test_execution_receipt_contract.py`. Existing fixtures prove no native retirement.

**Next.** NR-1 inventories the published NF-5 vectors, kernel and controller. Re-estimate the 80–180 engineering-day range there. Before cut require the platform matrix, crash and migration on copies, receipts and refusal of a second writer. Defer live data migration to its own ruling.
