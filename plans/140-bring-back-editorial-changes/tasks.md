# Tasks — Bring editorial changes back into Astrid

[Plan](plan.md) · [Inputs](inputs.md) · [Card check](evidence/card-check.md)

**Task ids:** RET-1 onward. **Critical path:** RET-1 → RET-2 → RET-3 → R. These are outline rows. Split implementation by repository and freeze exact paths and commands before readiness.

**Test inventory:** [Interchange tests](https://github.com/banodoco/teimlein/blob/095072aa23570241e07e2b5f87631229329bd285/tests/test_interchange.py), [OCD-9c](../129-open-creative-documents/evidence/ocd-9c.md) and [OCD-11a](../129-open-creative-documents/tasks.md) separate stock readability from edit safety. Use generated media and reset copies. The future Qualifier owns installed, cross-repository and other-machine claims.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| RET-1 Capture one return | N | none | Dev sanitized input and output examples in this plan | Record editor version, original export hash, surviving identifiers and a refused metadata conflict. | [ ] waiting on scope, named tool, approved venue and baseline export |
| RET-2 Propose the exact change | X | RET-1 | Agent interchange adapter. Source identity and concurrent edits across three revisions | Emit one guarded proposal from a uniquely matched supported change. Refuse ambiguous, stale and rippling changes. No commit here. | [ ] waiting on RET-1 and accepted operation contract |
| RET-3 Review the proposed trim | N | RET-2 | App existing proposal UI and tests | Display the target, effects and losses from the fixture. Cancel emits nothing. Accept sends the exact proposal once. claims left: installed provider retry, reopen and undo. | [ ] waiting on RET-2 and installed review interface |
| R Review the round trip (at most 1 round) | S | RET-3 | Independent read-only review | Compare returned meaning with the approved edit and refusal controls. Record unproved editor versions. | [ ] waiting on RET-3. rounds used: 0 of 1 |
