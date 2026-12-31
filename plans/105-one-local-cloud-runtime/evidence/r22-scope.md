# Plan 105 · Release 22 scope review

31 Dec 2026 · [Inspection pins, rehearsal and review status](../../../releases/22/evidence/scoping/preparation.md) · [Queue](../tasks.md)

**Must.** Preserve one workspace writer, approved transfers, verifiable output and bounded costs in local and remote roles. Reuse Plan 32 placement decisions and Plan 25 execution. Give Plan 26 one role manifest, no second scheduler.

**Initial finding and correction.** Release preparation wrongly serialized both plans. Map placement at LC-1 alongside C26-01. Freeze roles and refusal cases at LC-2 and RS1. C26-03 may consume that accepted contract. LC-3 uses 103 and its public launch path. Hand off actual artifacts at LC-5 and land 105 before C26-04. Require one RS1 and at most two final rounds.

**Inspection.** Agent `astrid/packs/runpod/prepared_task.py:440,585,678` uses Python deployment details. Reconcile NF-4/5 and the 103 replacement before packaging. Reuse Runtime `tests/test_remote_worker_deployment.py:106,300`, `test_remote_worker_activation.py:738,893,1075,1237` and `test_local_worker_composition.py:136,157`. Recheck SP-0a receipts and independently terminating tools.

**Next.** Re-estimate 15–35 engineering days at LC-1. Select the controlled placement with the owner. CPU parity cannot authorize or prove a paid provider, GPU or managed workspace. Additional destinations can wait.
