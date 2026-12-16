# Plan 91 lane tools (route N runner, cards, verifier)

Local only: nothing here pushes, posts or dispatches. Muse attempts start only before 16 Dec 2026, 07:14 UTC; from then on every attempt runs on DeepSeek V4.1 Flash through `scripts/glm_runner.py --route deepseek-flash` (the owner's route, [releases/18.md](../../../releases/18.md)).

## The loop, in ten lines

1. Write the card as JSON per [`card.schema.json`](card.schema.json) (`mode: fix`, or `diagnose` for read-only).
2. `bash new_worktree.sh AG-A10 --setup` gives `/home/user/wt/91-AG-A10` on `task/91/AG-A10` from `origin/release/18/plan-91`, with its `.env`.
3. Start the attempt in the background: `python3 -I muse_card.py --card AG-A10.json --worktree /home/user/wt/91-AG-A10 --attempt 1 --out ~/ember/runs/AG-A10/a1 --ceiling 100`. Muse Ember is the provider before 07:14 UTC on 16 Dec 2026 and DeepSeek V4.1 Flash is the provider from then on (`--provider` overrides; `--ceiling` is the USD limit of the `--ledger` spend ledger, `~/ember/state/deepseek-flash-ledger.json` by default).
4. It refuses a missing key or, on DeepSeek Flash, a missing `MODAL_PROXY_TOKEN`, `omp` or ceiling, and a ledger that holds an uncertain charge or would pass its ceiling. Muse runs with a clean HOME and the key on stdin and is killed as a process group at `--timeout-min` (60); DeepSeek Flash runs through the GLM runner with the same timeout. Both commit locally.
5. Read `<out>/result.json`: `status` DONE, NO_CHANGE, FAILED, TIMEOUT, DIRTY, BRANCH_CHANGED or PUSHED (report PUSHED to the Lead).
6. On DONE for a fix card, verify: `python3 -I verify_card.py --base <result.base> --head <result.commit> --ids ids.txt --kind <kind> --scope-file scope.txt --job ci|lanes --attempt 1 --out verdict.json`.
7. Act on the verdict code alone (RUNBOOK §3). PASS queues the card for the batch and the Opus hiding review.
8. Retry on N: `new_worktree.sh AG-A10 --keep-old` (sets the old branch aside as `attempts/91/AG-A10/<stamp>`), then `muse_card.py ... --attempt 2 --prior verdict.json`.
9. After two failed N attempts (or a HIDING verdict), move the card to X with both diffs and verdicts; never back to N.
10. Record every step on the board yourself; remove a worktree only after its commits are kept in the base clone.

## Files

| File | What |
| --- | --- |
| `muse_card.py` | One N attempt: Muse Ember before 16 Dec 2026 07:14 UTC, DeepSeek V4.1 Flash through `scripts/glm_runner.py` after it, each inside its own guards. `--provider echo` is the offline smoke test (no key, no model call). |
| `card_prompt.py` | Builds the worker prompt from a card. It copies the triage rules from `../tasks.md` and the D5 row from `../inputs.md` word for word. Run it alone to preview a prompt. |
| `card.schema.json` | Card format. `card_prompt.validate_card` enforces the same rules with the standard library only. |
| `new_worktree.sh` | Fresh worktree per card. It links `~/ember/base/astrid-agent` to `/home/user/astrid-agent` and does a depth-1 fetch of the plan branch under a lock. |
| `verify_card.py` | The research verifier, set up for the lane. It uses the base clone, gives each side its own `<checkout>.env` with shared `~/ember/cache/{uv,pip}`, runs `-v -rA`, and adds the Lanes marker with `--job lanes`. Codes and blind spots: `research/verifier/README.md` in agent-green. Lane additions: a `<parent> SUBFAILED(...)` id runs its parent and reads the SUBFAILED/SUBPASSED lines (a subtest row gone on head is a deletion that needs a citation); a base file that fails to collect is red for its ids; each id gets a class (FIXED, MOVED, SAME, BROKEN, DELETED) from its first failure line on each side, and when every id is FIXED or MOVED with no other finding the verdict is PASS with code `PROGRESS` (hint `accept; re-card moved ids`, moved ids in `moved.tsv`). Logs land in `logs/` beside `--out`; side checkouts, their envs and stale `/tmp/verify-card-*` dirs are removed. |
| `test_muse_card.py`, `test_verify_card.py` | `python3 -I test_muse_card.py`, `python3 -I test_verify_card.py`. They use a fake `muse` on PATH, plus one real echo smoke run. |

A card whose ids fail in both CI and Lanes is verified once per job, each run with its own ids file.
