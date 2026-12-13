# Tasks — Keep layered shots editable

[Plan](plan.md) · [Inputs](inputs.md) · [Card check](evidence/card-check.md)

**Task ids:** LAY-1 onward. **Critical path:** LAY-1 → LAY-2 → LAY-3 → R. These are outline rows. Split implementation by repository and freeze exact paths and commands before readiness.

**Test inventory:** [Definition bodies](https://github.com/banodoco/teimlein/blob/095072aa23570241e07e2b5f87631229329bd285/spec/contract.md#47-definition-body) currently use an implicit sequential track. Reuse [composition tests](https://github.com/banodoco/teimlein/blob/095072aa23570241e07e2b5f87631229329bd285/tests/test_composition.py) and [Plan 136](../136-shot-windows-and-sound/plan.md) timing vectors. Use generated media and reset copies. The future Qualifier owns installed, cross-repository and other-machine claims.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| LAY-1 Reproduce the loss | N | none | Dev evidence in this plan | Compare two individually visible layers with the returned structure and a flattened control. | [ ] waiting on approved scope and AOT-2 example |
| LAY-2 Map the overlap | X | LAY-1 | Dev mapping and vectors in this plan. Cross-layer invariants across shared revisions and exact clocks | Trace forward and inverse identities, track order and ranges. Stop for upstream review if existing semantics cannot express them. | [ ] waiting on LAY-1 and selected profile |
| LAY-3 Prove the supported translation | N | LAY-2 | Agent converter tests and mapping on the approved profile | Round-trip the generated example. Reject a flattened copy and a reordered layer. claims left: installed editing and rendered output. | [ ] waiting on LAY-2 and an independently supported profile |
| R Review the example (at most 1 round) | S | LAY-3 | Independent read-only review | Trace layer identities, pinned uses and losses to the controls. Record installed claims for qualification. | [ ] waiting on LAY-3. rounds used: 0 of 1 |
