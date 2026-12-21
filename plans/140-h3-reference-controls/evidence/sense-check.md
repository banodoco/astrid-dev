# Scope review for Steerable Motion for Astrid

**ACCEPT** for the catalog, 14 December 2026. A separate read-only reviewer examined proposal e3144cd6d43ceaf050a68065a9962d9082d7e2c8 against baseline 335d1ec321e323e5567594bd05a774ca69a134ef and the source evidence in [inputs](../inputs.md). This review grants no execution authority. No blocking findings.

1. **Adopted, nonblocking.** Initial tasks lines 9, 19 and 22 made legacy compatibility a dependency of the default install. Move the rehearsal to the cutover checklist and remove SM-1 from SM-10. The owner accepts a breaking change.
2. **Adopted, nonblocking.** Lines 11–15 needed an adapter before SM-6 created it. The compiler checks both source and emitted class. SM-3 now owns a minimal identity fixture. SM-4 measures RAMP writes. SM-8 proves the real adapter.
3. **Adopted, nonblocking.** Lines 10, 16, 18 and 26 left the two clients to invent their handoff. SM-2 freezes discovery and edit examples. SM-10 verifies simultaneous distinct and common controls and their receipts.
4. **Adopted, nonblocking.** The critical path at line 5 missed the separate RAMP probe, client join and handoff. The revised sequence shows those dependencies. GPU authority gates the live run only.

Keep the shared binding, strict execution evidence and real default install. The [release manifest](https://github.com/banodoco/astrid-agent/blob/cc6087efb49bfa600beeaaff7907ee87570df1bf/astrid/core/pack/release_manifest.py#L211-L223) requires an atomic same-source revision.

## Whole H3 host follow-up

**ACCEPT** for the expanded catalog scope at 89d8917135d8f4a09453d30c0d522ee36add1a59 against 20d7cc9e193529c0ee2d8f8f2909dc25f0372a5b. The independent reviewer found no blocking issues. The additional tasks cover extraction, cross-repository calls and upgrade.

1. **Adopted, nonblocking.** Inputs line 39 and tasks lines 14 and 21 could accept an old cached module under a new pin. Require distinguishable A → B → A behavior after a worker restart or isolated import.
2. **Adopted, nonblocking.** Tasks lines 11 and 14 left ownership of the external hooks implicit. SM-13 owns loader, declarations and new hooks. SM-2 defines the discovery contract and SM-5 wires capabilities after RS1 to avoid simultaneous edits.
3. **Adopted, nonblocking.** Tasks lines 22 and 27 could put the installed default test in the pack repository. SM-10 locates it in Agent.
