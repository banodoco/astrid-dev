# Inputs — Dispatcher and supervisor hygiene

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** The initiative lead holds the workspace front door for cross-release plumbing, so it takes this intake. Recording the plan authorizes no execution: a receiving release and a named implementation holder are still required, and the Owner decides only scope, spend and publication, none of which is involved here. The three items are one maintenance outcome, so they are one plan.

**Prior art:** No open astrid-dev plan owns the dispatch supervisor or its hygiene. The dispatcher itself is tracked in `scripts/task_dispatch.py` with its cases beside it (`scripts/test_task_dispatch.py`, `scripts/test_dispatch_*.py`); the merge gate is `env/merge-when-green.sh`. Recent dispatcher work — `#6601` (bounded board walks, batched branch reads) and `#6604` (managed Pulse for Steerable Motion) — landed but neither fences concurrent passes, guards the pin self-heal, nor prunes disk. The dispatch environment is installed by `env/dev/`, which places the pinned Otto environment (`env/install.sh`) but does not itself carry the host supervisor.

**Approach:** Fix the three defects at their existing homes rather than adding a new layer: the pin guard in the supervisor's self-heal step, the fence and receipt recovery in the dispatcher's take/handoff path, and the prune as a dispatcher hygiene step. DH-1 first records whether the supervisor is astrid-dev-owned or fleet-owned, so DH-2 edits the right repository and, if fleet-owned, routes that half to the Chairman rather than editing a script astrid-dev does not own.

**Challenge:** Not yet reviewed. A sense check is worthwhile before DH-2 starts, because "refuse to move the pin backwards" and "read the checkout the pass will run from" are two different rules and the plan should carry the one the dispatcher can actually enforce.

**Proof and limits:** Each fix carries a focused case beside the dispatcher's existing tests, red on the revision before the fix and green on the candidate. The pin-guard case drives the self-heal with a checkout whose `otto.toml` pin is behind the installed pin and asserts the installed pin is unchanged. The fence case starts a second pass against a held lane's state lock and asserts a refusal; the receipt case drives a non-zero exit and asserts the receipt is cleared or reconciled. A single host cannot prove the fence across a fleet's clock skew, and a test cannot prove the manual 17.7 GiB clean-up never recurs; both limits are recorded in the review evidence.

**Review rounds:** One review round (R) over the integrated result after DH-2, DH-3 and DH-4, plus one review stop (RS1) on the same result. No review is needed before DH-1, which is read-only.

**Run start:** Pending — no run, release placement or infrastructure change authorized.

**Check-ins:** Pending assignment.

## Owner decisions

- None. All three items are workspace plumbing inside the initiative lead's intake authority ([Programme triage](https://github.com/banodoco/otto/blob/05ebd45eb2e822d5b8368d4fb05974a5aa821e56/guidance/workstreams/programme-triage.md)); no scope, spend or publication call is involved and no release freeze is touched. If DH-1 finds the supervisor is fleet-owned, the attendant machinery call goes to the Chairman, not the Owner.

## Source identities

Planning baseline is [astrid-dev 7ab24193](https://github.com/banodoco/astrid-dev/commit/7ab24193e600a06e14460b01dc32693849e4e706) on `main`. The dispatcher is `scripts/task_dispatch.py` at that revision; its cases are the `scripts/test_task_dispatch*.py` and `scripts/test_dispatch_*.py` modules. The host supervisor's path and revision are unknown from the repository and are DH-1's first deliverable; the three fault posts name their hosts (`i-0f5ba4fcf5c3b74ef`, `i-0329d7a543e566939`) and log paths (`~/.local/state/astrid-dispatch/supervisor.log`). No product branch or release selected.

## References

[Strategy](../../strategy.md) · [Run contract](../../agent/shared/run-contract.md) · [Check-in](../../agent/shared/workstreams/check-in.md) · Fault posts on the Chairman's board: [pin self-heal](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8188487748), [concurrent passes and stale receipt](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8189588306), [disk hygiene](https://github.com/peteromallet/2nd-Renaissance-Man/issues/22#issuecomment-8190157448)
