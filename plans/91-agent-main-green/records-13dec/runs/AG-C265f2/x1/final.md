CONFIRM — no follow-up changes required; f6e7ee13 may merge. The review was read-only and nothing was committed.

## 1. Is the old behaviour a real product defect?

Yes, as an additive gap: both APIs are absent at the base and no contract says they were dropped. The only contract is the committed test file, which the diff does not touch:

- **`--check`:** `tests/test_skills_selected_composition.py:79-89` (`test_capability_index_check_is_non_mutating`). At base, `scripts/gen_capability_index.py` only defines `--target`, so the test dies with argparse exit 2.
- **`selected_pack_ids`:** `tests/test_skills_selected_composition.py:92-99` (`test_tool_catalog_selection_preserves_declared_bindings`). At base, `generate()` takes no arguments, so the call raises `TypeError`.

No document promises `--check` for this script. The module docstring (`scripts/gen_capability_index.py:9-12`), `docs/development/testing-plan.md:350` and `docs/reference/architecture.md:105` describe write mode only. The sibling script already has the same contract, which the new flag mirrors: `scripts/gen_tool_catalog.py:125,138-142` and `tests/test_artifact_manifest.py:36-46`.

Retiring the `--check` test instead (the diagnosis's open question) would also have been defensible. Implementing it is additive, so I did not hold the merge on that choice.

## 2. Does the diff fix exactly that, minimally?

Yes. Every behaviour change in `git diff f7efe996 f6e7ee13`:

1. **`scripts/gen_capability_index.py:213-234`**: a new `--check` flag. It renders the block, compares it with the target, prints `"<path> is stale; run scripts/gen_capability_index.py"` to stderr and returns 1 when stale, 0 when fresh. It never writes and never creates a missing file or directory.
2. **`scripts/gen_capability_index.py:114,121-123`**: `_executor_rows` builds `availability_declaration()` once per call instead of once per executor. The rows are identical; the worker reports this was needed for the test to finish inside its 120 s timeout.
3. **`scripts/gen_tool_catalog.py:101-106`**: `generate(selected_pack_ids=None)` filters packs by id. `None` reproduces today's output; an empty tuple gives no tools; an unknown id gives no tools.

Unchanged: write mode and its messages, and the always-0 return on the write path (`:251`), which the card said to leave.

## 3. Does it loosen any guard, refusal, timeout or validation?

No.

- `--check` only adds a failing exit code.
- `generate()` still calls `discover_packs()` in full before filtering, so every pack is still loaded and validated.
- The duplicate-id refusal, sorting and hashes are unchanged.
- A filtered `generate()` can only see the selected packs, but the unfiltered path that `main()` and the catalog check use is unchanged.

## 4. Other tests on the changed code

None fail because of this change; none need editing.

| Test file | What it uses | Result |
|---|---|---|
| `tests/test_skills_selected_composition.py` (the two card ids) | `--check`, `generate(selected_pack_ids=…)` | pass |
| `tests/test_artifact_manifest.py` (7 ids, including `test_tool_catalog_is_current` and `test_planted_tool_catalog_drift_names_regenerate_command`) | `main()` → `generate()` | pass |
| `tests/test_tool_catalog_v3.py` (5 ids) | `generate()` at `:61`, `main()` at `:110-121` | pass |
| `tests/core/generation/test_generation_index.py` (2 ids) | `render_block()` | pass |
| `tests/core/generation/test_availability.py` (4 ids, including `test_executor_documentation_uses_action_decision_and_retains_qualified`, which calls `_executor_rows`) | `_executor_rows` | pass |
| `tests/reshape/test_check_doc_references.py` (29 ids) | subprocess `--target` on the generator | pass |
| `tests/core/generation/test_moved_data_composition.py` (19 ids) | `render_block()` | 18 pass; `[True]` of `test_explicit_renderer_inventory_never_reads_ambient_or_unselected_bytes` fails |

- **The `[True]` failure** is at `:448`, on a read of `render_fixture/unselected.py` through the pack loader. Neither file is in the diff; I did not run it at base.
- **Not run:** `test_listing.py`, `test_catalog_auto_placement_proof.py`, `test_workflow_auto_placement_proof.py`, `tests/packs/runpod/test_entry_readiness.py`. They import only `_in_repo_packs_only`, which is unchanged.
- **Lint:** ruff reports one finding, `I001` at `scripts/gen_capability_index.py:29`. The same finding exists at base, and `ruff check scripts` passes for the whole directory.

## What I ran

- The two card ids plus the first five files above: 21 passed.
- `test_check_doc_references.py` and `test_moved_data_composition.py`: 47 passed, 1 failed (the `[True]` id above).
- A throwaway probe comparing base and head `_executor_rows()`: identical, 42 rows, declaration built 42 times at base and once at head.
- The same probe on `--check`: exit 0 on a fresh target, exit 0 on the committed default, exit 1 on a missing target with no file created.

This worktree has no worker env, so I ran everything on the `91-AG-C263f2.env` venv with scratch `HOME` and `TMPDIR`. `git status` is clean apart from the commit under review.