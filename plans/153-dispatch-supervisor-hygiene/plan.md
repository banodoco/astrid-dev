# Dispatcher and supervisor hygiene

**Project:** Dispatcher and supervisor hygiene

**Goal:** Every Astrid dispatch host runs one pass at a time, never reinstalls an older Otto pin than the one it already has, and reclaims the disk its passes allocate, so lanes stop losing cards to concurrent passes, stale `RUNNING` receipts and full disks.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 2–4 engineering days for the three fixes and their focused proof, plus one review round.

**Waiting on:** A receiving release and a named implementation holder; this record authorizes no execution.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision role:** Foundational enabler — keep the shared dispatch machinery every lane stands on sound, so no release's throughput is spent on lost cards, wrong-pin passes or full disks.

## Outcome and scope

Three defects in the dispatcher and its host supervisor, each with a single astrid-dev home, are fixed and proved by a focused check that is red on today's revision and green on the candidate:

1. **Pin self-heal can downgrade the installed pin.** A supervisor tick that skips the controller checkout refresh reads `otto.toml` from a pre-merge checkout and then reinstalls the *older* revision, so the next pass runs under a stale Otto (`2nd-Renaissance-Man#22`, agent-green, `2026-12-29T14:18:50Z`). The self-heal must read the checkout the pass will actually run from, or refuse to move the installed pin backwards.
2. **No single-dispatcher fence, and a stale `RUNNING` receipt.** Two `--native-parent` passes ran concurrently against one lane's one-dispatcher rule, and the failed handoff left a `RUNNING` receipt after a 27 s exit-1 author failure (`2nd-Renaissance-Man#22`, steerable-motion, `2026-12-29T14:57:32Z`). A second pass must be refused, and a receipt left `RUNNING` by a non-zero exit must be cleared or reconciled.
3. **No periodic disk hygiene.** Accumulated per-card `basetemp` directories and `worktrees/*.env` files took a busy host to `DISK_HYGIENE_CRITICAL 90%` before 17.7 GiB was cleared by hand (`2nd-Renaissance-Man#22`, release-19, `2026-12-29T15:17:02Z`). Pruning belongs in dispatcher hygiene, on a schedule.

In scope: the astrid-dev dispatcher entry points and their tests, and the host supervisor's pin handling. Out of scope: Otto core, the fleet's own services and any release's lane plan; a fault in those stays the Chairman's or Otto's. Nothing here authorizes a release placement, a pin bump, dispatch changes or spend.

## Existing work and decision

The three items arrived as `TOOL-FAULT` posts on the Chairman's board and were routed here as astrid-dev-side plumbing rather than Otto core ([evidence](inputs.md#planning-evidence)). They are one maintenance outcome with one owner, so they are one plan rather than three issues. The alternative — folding them into a release's friction sweep — was rejected because the dispatcher and its supervisor are cross-release shared machinery, not one release's payload, so they would be re-litigated at every cut.

## Sequence and readiness

1. **Locate and pin the homes (DH-1).** The supervisor script that performs the pin self-heal runs on the dispatch hosts and is not tracked in astrid-dev; confirm its exact path, owner and revision, and the dispatcher entry points in `scripts/task_dispatch.py`, before any edit.
2. **Pin guard (DH-2), fence and receipt recovery (DH-3), disk hygiene (DH-4).** Small, independent edits; DH-2 also needs DH-1's answer on whether the supervisor is astrid-dev-owned or fleet-owned.

A receiving release and an implementation holder must be named before DH-1 starts. [Tasks](tasks.md) are a queued draft; recording this plan does not authorize implementation.

## Interfaces and handoff

Consumes the host supervisor's pin state (`~/.local/state/astrid-dispatch/`) and the dispatcher's own state directory. Produces a supervisor that cannot regress its installed pin, a dispatcher that admits one pass per lane and reconciles a failed pass group's receipt, and a scheduled prune with a recorded safety bound. The plan holds no product contract; the dispatcher's existing CLI and receipt schema are unchanged except where a refused second pass or a cleared receipt is reported.

## Completion

Each of DH-2, DH-3 and DH-4 has a focused case that fails on the revision before its fix and passes on the candidate, run for the module that carries it. Completion evidence is the three cases green on the integrated result plus one review round over that result. Limits: a single host's run cannot prove the fence holds across a fleet's clock skew; the case's concurrency proof is limited to what the dispatcher's own state lock can show, and that limit is stated in the review evidence.
