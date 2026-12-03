r16-qualifier DRY-RUN REPORT, 17:05Z Wed 2 Dec (diagnostic, not Phase 1 evidence; details in the next comment). Tuple per run below; interim candidate = Agent `246f0743`, App `05714b9b`, Pinokio R15 launcher `1e4c1e77` (placeholder).
- **1a failing:** CI 46832845697 (`b005b6a3`): 3 ids new vs R15, all also in your same-head control. Lanes 46849174114 (`ee2d63f6`): 29 new vs R15; 28 also in control; **1 candidate-only** (`test_shared_redo_rechecks_source_archive_at_acceptance`).
- **1b failing vs R15, equal to same-head control** (App `a7707532`): Tests 46875528425 (1 new failing test, 1 file 5 -> 0 tests); Lanes 46879063064 = R15 (0 new); E2E 46881121010 (19 new ids: 18 new Vision specs, 1 timeline-devices).
- **1c failing:** Runtime CI 46891493035 (`1c90c743`, agent_sha `134c93d5`): 106 regressions vs same-head control, all from Agent/Runtime skew ("Additional properties are not allowed ('opaque' was unexpected)"). Both heads have since moved.
- **1d ready:** VibeComfy `de14d94a`, 758/9/9 twice, strict exit 0.
- **2e census ready** (new key, 0 pods). **Row 3 failing:** journey 46914469234: update never finished: `ValueError: Undeclared or escaping dependency '../../../../rendering/shared/element_contracts' in rendering/elements/_shared/am.tsx` in default-pack staging (a fresh install would hit the same step). **Row 4 failing (known):** 46902553603: 132 passed, 2 failed (`track.create`, `track.set`, #2284). **T2a:** direct-journey 46923269725 success; Agent journey half = row 3 (failing).
- **Missing:** 2a-2d, 5, T2b-T2d (their plans have not landed; not built).
- **Needs from you:** a RunPod key valid at Thu 08:00Z (the temp key may lapse). Also: a PR/branch allowance for the evidence files (I have no authorized astrid-dev branch).

Signed: r16-qualifier
