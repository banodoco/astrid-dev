# R17-0 — Release 16 source and readiness verification

Observed 3 Dec 2026 by `r17-p09-r17-0` for [Plan 09](../plan.md), [R17-0](../tasks.md#task-index), and [manager board #2687](https://github.com/banodoco/astrid-dev/issues/2687). Astrid Dev task base: [`d488b17b6eb04b29e74396fb90d72794807de44e`](https://github.com/banodoco/astrid-dev/commit/d488b17b6eb04b29e74396fb90d72794807de44e).

## Exact source identities

Read the starting-code table in [inputs.md at the task base](https://github.com/banodoco/astrid-dev/blob/d488b17b6eb04b29e74396fb90d72794807de44e/plans/09-install-and-update-confidence/inputs.md#starting-code). Independently resolved `release/16/main` in each product repository via GitHub's commit lookup with that branch ref (not a lookup of the recorded SHA). The returned full commit identities matched all three recorded identities byte for byte.

| Repository | Ref | Recorded SHA | Returned SHA | Result |
|---|---|---|---|---|
| banodoco/astrid-agent | `release/16/main` | `33671fda8d970441fdf575be5f3cc40e50ab42a7` | [`33671fda8d970441fdf575be5f3cc40e50ab42a7`](https://github.com/banodoco/astrid-agent/commit/33671fda8d970441fdf575be5f3cc40e50ab42a7) | Match |
| banodoco/astrid-runtime | `release/16/main` | `6312cb56f92127f799df59095edc6c462f205239` | [`6312cb56f92127f799df59095edc6c462f205239`](https://github.com/banodoco/astrid-runtime/commit/6312cb56f92127f799df59095edc6c462f205239) | Match |
| banodoco/astrid-app | `release/16/main` | `5aeb9dfb878a3b65955192d4dadf6ffc737c4f34` | [`5aeb9dfb878a3b65955192d4dadf6ffc737c4f34`](https://github.com/banodoco/astrid-app/commit/5aeb9dfb878a3b65955192d4dadf6ffc737c4f34) | Match |

This is a remote ref observation, not a local clean-checkout, product test, retained-donor custody, or candidate-freeze receipt. Re-fetch on first product-task start and merge forward if Release 16 moves, as already required in [inputs.md](../inputs.md#starting-code).

## Accepted readiness receipt

- Merged docs [PR #2712](https://github.com/banodoco/astrid-dev/pull/2712), head `c29ee4e2376fcf5f12d1f1f424825e2f75d5420e`, merge `03710396c2bf094af8c0686ec8094e6cb9b2f9a4`: [readiness record at merge](https://github.com/banodoco/astrid-dev/blob/03710396c2bf094af8c0686ec8094e6cb9b2f9a4/plans/09-install-and-update-confidence/inputs.md#planning-evidence), `sources sha256:7c8236a66a97e1b8bfae17c687a38c5dc2d545217b4c56647b27e91eec860086`. The manager reported the applied `plan ready 09` receipt and passed records check in [#2687 comment 7365109286](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7365109286); after syncing the PR head, readiness dry-run still passed with no changes ([comment 7365686940](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7365686940)). The orchestrator confirmed the merge and readiness/activation sequence in [comment 7366176552](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7366176552).
- Merged activation [PR #2714](https://github.com/banodoco/astrid-dev/pull/2714), merge `6d3a98b70ee230056ebd7e59e5a668aec1a2359e`, updated the R17-0 focused proof to read back the accepted receipt and source refs, and refreshed the readiness digest to `sources sha256:76d7ce1f5c19d569e1666ded502f74c14cd0e1a5a88ca0d93bf658937af128fa`. That successor digest is present at the pinned task base (linked above). Neither digest is a newly executed proof; the first is the merged preparation receipt, the second is the activation successor. The live readiness line is left unchanged.

## Local records proof — parent passed; final evidence head pending

The worker sandbox could not resolve GitHub (`git ls-remote` exited 128), so `r17-p09-manager` ran the required non-test check in a clean worktree at exact commit [`7fda440d157831964a692ac8ceca532eee4e3a50`](https://github.com/banodoco/astrid-dev/commit/7fda440d157831964a692ac8ceca532eee4e3a50), with Astrid Dev's pinned sibling Otto environment.

- Command: `PYTHONPATH=../otto python3 scripts/astrid_dev.py check`
- Result: exit 0 (passed), reported by the manager in [#2687 comment 7367841414](https://github.com/banodoco/astrid-dev/issues/2687#issuecomment-7367841414).
- No tests or hosted CI ran. This is the manager's local proof of that exact parent commit, not a new check executed by this worker or a result on the follow-up evidence commit.

The manager will rerun the same check on the final evidence head. R17-0 remains open; no `Proof:` trailer or READY-PROOF is issued yet.

## Boundaries

No task progress, scope, product files, or readiness digest changed. Qualifier retains journey files until the 3 Dec 08:00Z freeze; hosted execution follows the Release 16 announcement, final native Mac/Windows proof follows 38-02/03, and retained UR-15d/i waits for 38-06/07. Preserve the one-writer-per-function rule with Agent #697 and Release 16 priority. No machine bookings, live GPU, paid venue, product CI or product PR; $0 spend. R17-0 remains open pending its local proof.
