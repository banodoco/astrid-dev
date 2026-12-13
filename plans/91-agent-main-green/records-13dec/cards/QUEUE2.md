# Agent-green follow-up queue 2 (Plan 91, Release 18)

Written 13 Dec 2026 by the agent-green card writer from the seven read-only diagnoses (AG-A7w, AG-B14d, AG-B1d1, AG-B1d2, AG-WC-reg, AG-B15d, AG-A6d). Base astrid-agent `f7efe996`. Each diagnosis was spot-checked against the checkout and history (`git fetch --depth=2500 origin release/18/main`). Nothing was pushed, posted, filed or dispatched.

**Totals.** 8 new fix cards cover 108 ids (all from the diagnose cards' sealed id lists). 4 issue drafts in `/root/ember/issues/` cover 55 ids. 37 ids are listed below, not carded (200 diagnosed ids in all). Each card validates with `card_prompt.validate_card`; its ids are also in `<CARD>.ids`.

**Naming.** `<diag card>f<n>`: AG-A7w → AG-A7wf1; AG-B14d → AG-B14f1/f2; AG-B1d1 → AG-B1f1; AG-B1d2 → AG-B1f2, AG-B1f3; AG-WC-reg → AG-WC-regf1; AG-B15d → AG-B15f1. AG-A6d: no card (both causes are product bugs in held files).

**Held and disjointness check.** No scope file is listed as held in `run-20261212T2250Z/held-files.generated.md` (`tests/core/rendering/test_registry*.py` appear only as FREE Wave C rows; `tests/fixtures/renderer_packs/hello_renderer/*`, held by 125/128, are excluded in the card notes). No new card shares a scope file with another fix card, except AG-A10's glob `tests/editing_conformance/*.py`, which nominally covers `test_commit_runtime_m1.py` (AG-A7wf1) and `test_pristine_initialize.py` (AG-B14f1); AG-A10's attempt a1 (head 68fa043f, PASS/PROGRESS) changed only `test_gate1_fresh_word_transcript_frontends.py` and `test_native_batch_ingress.py`. Both cards dispatch after AG-A10 lands. None touches AG-A7a's files or builders.

| # | Card | Kind | Ids | Size (days) | Ids/day | Scope | Route | Order / notes |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| 1 | AG-B14f2 | stale-test | 16 | 0.25 | 64 | `tests/packs/rendering/test_live_source_label_native.py` | N | Source 915bd2a59. Local proof past setup may need Node 20.19.4 / Remotion |
| 2 | AG-A7wf1 | stale-test | 27 | 0.5 | 54 | `tests/editing_conformance/test_commit_runtime_m1.py` | N | After AG-A10 lands (glob). Bind word:word-1 to the film's own transcript; dropping the anchor is forbidden. Next layer is the reader check: resolution → AG-A7a pattern (so after AG-A7a), clip `opaque` → AG-A8/D13, rational fps → D8 |
| 3 | AG-B1f2 | retired | 18 | 0.5 | 36 | `tests/packs/test_pack_discovery.py`, `tests/packs/test_pack_discovery_metadata.py` | N; X reads the deletion list (D10 moved-pack asserts) | v2 → v3 + pack_api; hivemind first; floor arithmetic, not observed count |
| 4 | AG-B1f3 | stale-test | 7 | 0.25 | 28 | `tests/core/generation/test_discovery_scope.py` | N | pack_api; select rows by id |
| 5 | AG-B1f1 | retired | 12 | 0.5 | 24 | `tests/packs/test_pack_discovery_single_scan.py`, `test_pack_discovery_v3.py`, `test_pack_quarantine.py` | N; X reads the list (v2 case → refusal check) | v2 → v3 + pack_api; hivemind first |
| 6 | AG-WC-regf1 | stale-test | 12 | 0.5 | 24 | `tests/core/rendering/test_registry.py`, `test_registry_matrix.py`, `tests/fixtures/renderer_packs/discovery/*` | N | v2 → v3 renderer fixture packs; rerun `tests/packs/test_b2_integrated_closure.py` |
| 7 | AG-B15f1 | product-bug | 11 | 0.5 | 22 | `astrid/packs/generation/pack.yaml` | N (product file, FREE) | Add action `secrets:`; generic_host.py held and says not to widen; check astrid-dev#1254 first; stop if a held lock pins the pack digest |
| 8 | AG-B14f1 | stale-test | 5 | 0.25 | 20 | `tests/editing_conformance/test_pristine_initialize.py` | N | After AG-A10 lands (glob). Source 5fe6ce353 |

AG-B1f1/f2/f3 and AG-WC-regf1 port v2 fixtures to v3 and leave the strictness ids red on purpose: their remaining ids are in the pack-discovery issue below.

## Issue drafts (not filed)

| Issue draft | harm-class | Ids | Product file → holder | Size |
| --- | --- | ---: | --- | --- |
| `/root/ember/issues/fork-abi1-legacy-commit-effect-bindings.md` | **yes** (legacy-mode commits persist fork records the restore path refuses) | 19 (AG-A6d) | `astrid/sdk/timeline/_commit_patch.py:642` → R17 core Plans 121/63 | 0.5 day |
| `/root/ember/issues/pack-discovery-strict-admission.md` | no | 31 (B1d1 15, B1d2 9, WC-reg 7) | `astrid/core/pack/loader.py`, `astrid/pack_validation.py` → R17 H3 Plans 116/67 (+ fix branch packs-validate-imports); `discovery.py` FREE | 1–1.5 days + design call |
| `/root/ember/issues/duplicate-inverse-drops-parent-fps.md` | no | 4 (AG-A6d) | `astrid/sdk/timeline/validation.py:226-348` → R17 core Plan 121 + R17 fix branches | 0.5–1 day (D12 policy, X) |
| `/root/ember/issues/capture-imports-rendering-via-appearance.md` | no | 1 (AG-B14d, ci) | `astrid/sdk/timeline/_appearance.py:10-12` FREE; not carded because capture may still call package normalization (design call) | 0.25 day+ |

## Not carded

| Ids | Count | Why | Unblocks when |
| --- | ---: | --- | --- |
| AG-A7w: `test_timing_retained_inputs.py` (all 8) | 8 | **D8 / AG-A9.** The fix is seed(current_form=True); that path then hits the rational-fps reader refusal (`native_word_anchor_fixture.py:279-304`), and the fixture is AG-A9's | D8 decided and AG-A9 lands |
| AG-B14d: `test_projection_is_detached_json_deterministic_without_io[False|True]` (ci) | 2 | **D8.** Needs `resolution` and `file` in the shared `document_fixture` output (`tests/sdk/test_timeline_commit_provider_document.py:27`, ~74 importers, carries the rational fps AG-A9 owns; AG-A7a forbids editing it). Then needs the Remotion package locally | D8 / AG-A9 |
| AG-B14d: `test_occurrence_fork_source_baseline.py::test_current_runtime_retained_fork_then_emitter` | 1 | Same track clash as AG-B14f1, but the fix is the seed loop at `test_native_sheet_current_runtime.py:407`, an AG-A10 id file | AG-A10 lands; then a 0.25-day card (source 5fe6ce353) |
| AG-B14d: `test_timeline_capture_projection.py` real-candidate / golden / saved-images ids | 9 | Kind unproven: `items[0]` at `:316` is empty because `native_occurrence_create.py:61` creates `items: []`, but that code (ba21beffd, 20 Oct) predates the test's last change (b8dbb40a3, 25 Oct), so the diagnosis's stale-test has no valid source. `native_occurrence_create.py` is held (R17 fix branch add-shot-snap-end) | Re-diagnose (find what used to populate items) |
| AG-B15d: the 14 substitute-pack ids (`generation`/`vibecomfy` refused as core duplicates, lanes:C9) | 14 | Kind unknown: no source postdating the test (6909989b, 9 Nov) says core packs cannot be shadowed; fixing either side needs a decision, and the host side is `generic_host.py` (held: Plans 38, 125, 128, 132, H3 67, R18 Plan 32) | X decision (AG-B15 route); see the pack-discovery issue's note on the core-conflict raise |
| AG-WC-reg: `test_same_pack_conflict_report_is_deterministic`, matrix `test_ineligible_duplicate_manifest...`, `test_multiple_conflicts_reported...` | 3 | Same-pack duplicate manifests cannot be expressed in v3; needs an X call: rebuild cross-layer, or retire under D5 citing edaa8e7c1/71d43e00 | X reviewer call, then a test-only card in AG-WC-regf1's files (after it) |
