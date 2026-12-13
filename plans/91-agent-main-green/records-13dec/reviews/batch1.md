MERGE

# Hiding review: batch 1 (92c6e5335..HEAD)

Reviewer: fresh, independent, read-only. Nothing was run in a test environment. The verdicts rest on the diff, product code at HEAD, and `git log`, `git blame` and `git show` in the full clone (/tmp/claude-0/s/347072209355/scratchpad/r4/full). The worktree is shallow.

## Scope and merge hygiene

- 5 merges: da3e9c24c (A3b), 13d9b7f49 (B4a), eb0956e60 (P1a), 72d5bdb1c (P1c), 2ea20843a (C228f1). Each task commit's parent is f7efe996f, which is the card base.
- For each merge, the patch-id of `git diff M^1 M` matches the patch-id of its task commit. No merge resolution added anything.
- 9 files changed, all under tests/. No product code, conftest, allowlist, baseline, ratchet or ceiling file changed.
- `git diff` has no added lines with skip, xfail, deselect, importorskip, timeout, retry, allowlist, baseline or ASTRID_CAPABILITY_MATRIX_PATH.
- No touched test file differs between f7efe996f and 92c6e5335, so each card's "last change" date still holds.

## Hunk table

| # | Card | File:line (HEAD) | Old -> New | Cited commit (verified) | Ruling |
|---|------|------------------|------------|-------------------------|--------|
| 1 | AG-A3b | tests/stage1/test_pack_host_interpreter_identity.py:30-36 | Fixture staged only `astrid/packs/`. Now it also copies the real `astrid/resources/{astrid-beta-capabilities.json,runtime.lock.json}` into `source/astrid/resources/`. No assertion changed and no env bypass was added. | b15d27a03 (2026-11-01) added `package_root=source_path / "astrid/resources"` to `_capability_matrix_path` in host_bootstrap.py and to `product_resource` in product_resources.py. Before it, the lookup fell back to the repo's own `_PACKAGE_RESOURCES`. Test last changed 7c4e6e295 (2026-10-26). HEAD product_resources.py:7-14 matches. | LEGIT (stale-test, additive setup) |
| 2 | AG-B4a | tests/packs/timeline/test_verbs_working_copy.py:107-129 | Old: `handler is getattr(cli_working, name)`. New: `handler.__name__ == "_working_cmd_*"`, `_lookup(provided) is getattr(cli_working, name)`, and a stub in `_HANDLERS[provided]` proves `handler("sentinel")` dispatches through that name with unchanged args. | edaa8e7c1 (2026-11-05) is the only commit that adds `def _provided(` to domain_timelines.py. The failing line :110 blames to 9cf1135fa (2026-10-14). HEAD domain_timelines.py:53-66 and :1293-1391 show the `_working_cmd_*` bindings. | LEGIT (same strength: binding to the real helper and call-time dispatch) |
| 3 | AG-B4a | tests/packs/timeline/test_cli_edit_flags.py:100-122 | Old: `handler.__wrapped__ is cli._cmd_edit`. New: `_lookup("_cmd_edit") is cli._cmd_edit`, `_lookup("_as_timeline_verb") is cli._as_timeline_verb`, then stubbed dispatch asserts the order wrap -> edit, that the wrapped inner's `__name__` is `_cmd_edit`, and that the parsed namespace is passed through. | edaa8e7c1. The failing line :101 blames to 8ba0e7ac9 (2026-10-14). HEAD domain_timelines.py:566 is `_as_timeline_verb(_cmd_edit)`, and `_provided_wrapper` has no `__wrapped__`. | LEGIT |
| 4 | AG-B4a | tests/packs/timeline/test_cli_find.py:3, :11-12 | Old: `handler is cli_find.run_find`. New: `handler.__name__ == "_find_run_find"` and `_lookup("_find_run_find") is cli_find.run_find`. The real `parsed.handler(parsed) == 1` call and its stderr assertions (:22-25) are kept, so dispatch is proven end to end. | edaa8e7c1. The failing line :10 blames to 002a2275a (2026-10-14). HEAD domain_timelines.py:618. | LEGIT |
| 5 | AG-B4a | tests/packs/timeline/test_cli_v3_sweep_log.py:17-73 | Old: `edit/check.handler.__name__ == "_cmd_edit"/"_cmd_check"` and `log.handler is cli_log.run_log`. New: a `wrapped_dispatch` helper asserts `_lookup` identity to the real helper and to `_as_timeline_verb`, then a stubbed call checks order and argument passing. Log gets a name check, a `_lookup` identity check and stubbed pass-through. All client, sweep, no_sweep, verify and json assertions are kept. | edaa8e7c1. The failing lines :24, :33 and :39 blame to 71d43e003 (2026-10-14). 2c781179a (2026-12-05) touched only the label test, so the product change still postdates the failing lines. | LEGIT |
| 6 | AG-P1a | tests/packs/test_pack_migration_m4_shells.py:1, :22-31 | 7 rows dropped from CORE_PACKS: understanding, editorial, video_editing, foley, youtube, fal, moirae. The docstring now says "five shipped". A D10 comment with json line numbers was added. Rows for rendering, generation, training, vibecomfy and runpod stay. No assertion changed. | D10: config/astrid-beta-capabilities.json lines 83, 122, 293, 323, 744, 1105 and 1361 each read "Moved to poms_packs; install with `astrid packs add <pack>`". Each is the first such line for its pack. None of the 7 is in astrid/packs at HEAD. In the full clone, 5d841e305 (2026-11-05, "Converge pack API 2.3 and retire verified migrated copies") deleted all 7 `pack.yaml` files. It postdates the test's last change, c89394e91 (2026-10-16). | LEGIT (retired rows; tests kept) |
| 7 | AG-P1a | tests/packs/test_pack_run_cli_choices.py:33-35, rows formerly at :43-50 and :56-65 | 18 rows dropped: understanding 6, editorial 2, foley 1, video_editing 9. A D10 comment was added. The `sprite_sheet ai_upscale_provider` row stays and remains red, as the card requires. | Same D10 lines and 5d841e305. Test last changed 71d43e003 (2026-10-14). | LEGIT |
| 8 | AG-P1c | tests/packs/timeline/test_cli_status_publish.py:514-524 and old :531-705 | 5 functions (7 ids) that drive `timelines publish` were deleted: forwards_key_and_force, partial_narration[x2], human_output, cas_refusal[x2], clean_working_copy. A citation comment was added. The refusal test `test_publish_still_requires_a_revision_message` (HEAD :522-526) is kept unchanged. | dba6e4e7a (2026-10-23): `git show -- astrid/packs/timeline/cli.py` deletes `_cmd_publish`, `_configure_publish` and `CommandSpec("publish", ...)`. The deleted bodies blame to 22b59e34e, 7d4d6e975 (both 2026-10-15) and 71d43e003 (2026-10-14), all before the removal. 97cf9fb4c (2026-11-01) carried them in a merge, with only 3 comment or blank lines of its own. `_cmd_publish` is absent from cli.py and domain_timelines.py in 6d072ab10, 97cf9fb4c, edaa8e7c1, f7efe996f and HEAD. A grep of astrid/ finds no other CLI publish route. SDK `native_checkout.publish()` still exists, but the deleted tests used a FakeCheckout and exercised only CLI handler behaviour, so no SDK behaviour lost coverage. Kept commit equivalents: :30 forwards_key/refuses_force, :319 partial_publication[x2], :382 output_keeps_summary, :416 cas_refusal[x2], :444 clean_working_copy. All remaining imports are still used, so ruff F401 stays clean. | LEGIT (retired with the retiring change cited; refusal test kept) |
| 9 | AG-C228f1 | tests/core/execution/test_private_network_command.py:34-35 | Old: `["-m", "command"]`. New: `["-m", "astrid.packs.leaf.command"]`. `root/command.py` and every assertion are unchanged. | edaa8e7c1 (2026-11-05): blame shows imports.py:275-282 (`-m` must name `astrid.packs.<pack_id>[.x]`, otherwise "outside selected pack namespace") comes from it. The fixture last changed 91372e984 (2026-11-01). The D18 precedent at test_generic_host_child_bridge_d18.py:1123-1125 uses the same layout. The `[None--m]` param still asserts `returncode == 0` and marker == "policy-installed", so the module must import and run under the policy. A wrong namespace cannot pass silently. | LEGIT |

TRUE-HIDING hunks: none.

## Per-card verdicts

### AG-A3b: ACCEPT
Additive fixture staging of real repo resources, matching b15d27a03 (selected-installation binding), which postdates the test (7c4e6e295, 2026-10-26). No env bypass and no assertion edits. The worker reports 10/10 card ids passing and the whole file at 26 passed, 2 deselected (integration lane, pre-existing).

### AG-B4a: ACCEPT
All four files replace identity or `__wrapped__` checks with two things: `_lookup(name) is <real helper>`, which binds the name to the right function, and a call-time dispatch check through `_HANDLERS`. That is as strong as the old checks, and stronger for find, where the real handler still runs. edaa8e7c1 postdates every failing line, including the sweep_log lines, which blame to 2026-10-14. The two held non-card ids in test_verbs_working_copy.py stay red, as the card says.

### AG-P1a: ACCEPT
Table rows only. No test function deleted and no assertion edited. Every dropped pack has a D10 json line (verified) and a removal commit (5d841e305, 2026-11-05) that postdates both test files. Moved packs are installable, not refused (`astrid packs add <pack>`), so no refusal test is owed. The `ai_upscale_provider` row stays red, which is correct under the card.
Follow-up (not a fix to this card): a citation does exist that the worker's shallow checkout missed. d4665c5c3 (2026-11-05, "Port retained core-pack consumers without moving-pack overlap") removes every `args.ai_upscale_provider` use from astrid/packs/rendering/actions/sprite_sheet/run.py, and the string is absent from astrid/ at HEAD. The test row dates from 71d43e003 (2026-10-14). A follow-up card can drop that row citing d4665c5c3 after confirming with `git show d4665c5c3 -- astrid/packs/rendering/actions/sprite_sheet/run.py` that the `--ai-upscale-provider` add_argument was removed.

### AG-P1c: ACCEPT
Only the 7 card ids (5 functions) were deleted. dba6e4e7a removes the verb and postdates every deleted body; the 2026-11-01 merge only carried them. The refusal test `test_publish_still_requires_a_revision_message` is kept unchanged. Each deleted behaviour has a named commit-verb counterpart in the same file. Force forwarding is now refused by `commit`, and :30 asserts that refusal.
Optional hardening (not required): the kept refusal test asserts only exit code 2. Asserting "invalid choice: 'publish'" in stderr would separate "verb removed" from "missing -m".

### AG-C228f1: ACCEPT
A single argv change to the namespace that edaa8e7c1 requires, which postdates the fixture. The positive param still proves the module ran under the installed network policy. The worker reports the 4 ids passing and the whole file at 9 passed.

## Card interaction

- The cards touch disjoint files. A3b: tests/stage1. C228f1: tests/core/execution. P1a: tests/packs/*.py tables. B4a: 4 files under tests/packs/timeline. P1c: test_cli_status_publish.py, which B4a does not touch.
- B4a mutates the shared module dict `domain_timelines._HANDLERS` only through `monkeypatch.setitem`. Teardown restores it, and the explicit mid-test restore in sweep_log does not interfere. There is no cross-test leak into P1c's commit tests in the same directory.
- No card edits a fixture or helper that another imports. The worker reports for B4a and P1c checked importers with `--collect-only`.
- All 5 merges have empty resolution diffs (patch-ids match).

## Overall
MERGE. 9 hunks, all LEGIT, none TRUE-HIDING. One known-red row stays in the batch: test_pack_run_cli_choices.py `sprite_sheet ai_upscale_provider`, which the card requires. A citation for it exists (d4665c5c3) for a follow-up card.
