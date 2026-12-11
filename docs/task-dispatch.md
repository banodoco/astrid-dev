# Dispatch one batch of task cards

Use `scripts/task_dispatch.py` from an astrid-dev checkout with [Otto installed](workflow-transitions.md). One process handles one pass and exits. Otto owns the cards, dependencies, reservations, reviews and closures. Local files describe the permitted batch and record what happened. They never authorize a release.

## Inspect without starting

```sh
python3 scripts/task_dispatch.py --lane timeline-format
python3 scripts/task_dispatch.py --plan 102
python3 scripts/task_dispatch.py --status
```

A prepared, paused or finished lane returns no candidates. For a running lane read `attention` for review stops, waiting work and checks. Read `lines` for holds, replies and capacity. A plan must belong to a lane with a named deployer. Filtering by plan preserves sibling reservations and waiting resumes. The dispatcher also applies the lane and per-pass limits across both providers. It does not launch a reviewer, a resumed holder or a multi-repository writer.

## Prepare a supervised first pass

1. Confirm the owner go, [session authority](../agent/shared/workstreams/start-session.md), active plans, named deployer, open boards and any explicit ACTIVATE after a restart. Confirm that the card, target, tests, budget and proof venue still match the approved scope. The operator verifies the activation reference. The program checks its presence and the recorded lane state.
2. Use a dedicated Linux or macOS worker host with Git identity, authenticated `gh`, push access and a clean astrid-dev checkout at current main. Refresh that checkout between passes. Keep a separate full clone per target under `~/ember/base/<repository>` or `--base-dir`. Use a single host and shared `--state-dir` for all overlapping lanes. The default is `~/.local/state/astrid-dispatch`. A local lock cannot serialize two machines.
3. Check each provider independently. N requires `Ember: on`, Muse Ember Standard with Contributor mode off, and an approved environment or explicitly confirmed `--muse-cli-login`. The dispatcher stops admitting work 45 minutes before the [free window](../agent/shared/run-contract.md#muse-ember-route-for-n) ends. X and S require the approved Astra model at high and xhigh respectively in `codex debug models`. There is no automatic substitution. CLI availability does not establish quota. Keep credentials out of permits and logs.
4. Save an expiring local permit outside the checkout. Copy the brief hash from preview. The following example is deliberately inactive. Specify literal repository-relative files or directories for each approved card. Declare any proof still owed after hosted tests in `claims_left`. Use `none` only if that test covers the entire claim.

```json
{
  "session": "timeline-format-deployer-manager",
  "brief_sha256": "<current preview hash>",
  "activation": "<confirmed activation reference>",
  "expires": "2000-01-01T00:00:00Z",
  "astra": "gpt-6.3-astra",
  "cards": {
    "129/OCD-1": {
      "repo": "banodoco/astrid-dev",
      "paths": ["plans/129-open-creative-documents/evidence/ocd-1.md"],
      "claims_left": "independent inspection of the pinned baseline"
    }
  }
}
```

Only after authorization, preflight the permit, confirm the resolved target and run one pass.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --preflight "$PERMIT"
python3 scripts/task_dispatch.py --lane "$LANE" --execute "$PERMIT" --limit 1
```

Preflight performs reads and takes the local lock. It never claims, posts or runs a model. Execution reserves through Otto, pushes a progress branch with the changed task records, opens its PR, verifies the holder and acknowledges the base before launch. The runner gives each author a new worktree and checks every outgoing commit against the permitted paths. Worktrees isolate edits. They do not sandbox a process with host access. Use a dedicated host for unattended Muse execution.

A product card needs explicit focused test selectors on the row and a supported hosted workflow. A records card needs a draft PR against main and the documentation checks on that PR. The runner reports the exact tested head and preserves the outstanding claims. Joined builds, visual acceptance, installed behavior, live data and independent review need their own evidence. The parent must check the actual evidence before accepting anything.

## Parent check every 30 minutes

Once activated, a scheduler can repeat the command per lane at staggered intervals within the brief. Start with one card. Raise `--limit` only for disjoint work, up to four per invocation and the lower lane limits. Stop the timer to stop new admissions. No timer is installed by the script. Exit 0 means the pass completed or there was no work, 1 indicates a hold or failed result, and 2 an error. Monitor the scheduler too. A dead host cannot report its own outage.

Read `--status`, preview each lane again and run `python3 scripts/astrid_dev.py task pulse --lane "$LANE" --hours 1`. Compare the last finished pass, holder and base, progress PR, receipts, board replies and remote tips. The board remains authoritative. Never launch a replacement just because a record is old.

| Observation | Parent action |
| --- | --- |
| Missing pass, stale RUNNING, CLAIMING, CLAIMED or RECONCILE | Inspect processes, worktrees, progress branch, reservation and posts. Recover a lost post or finish the progress PR. Confirm the old writer stopped before any release. |
| BLOCKED or test failure | Separate infrastructure, inherited failure and regression. Compare the exact run to its base. Answer the holder on the board, preserve unpushed edits and repeat the failing check. Prior holders and retries require explicit reconciliation. |
| READY-PROOF | Check the run, exact tip and remaining claims. Use the authorized [accept or close transition](workflow-transitions.md), then prove the merged result. A records check alone cannot establish product behavior. |
| REVIEW due or open | Start a fresh independent reviewer with `review start` over the exact ranges within the recorded budget. Record the original verdict using `review verdict`. Leave the plan stopped while the verdict is outstanding. |
| HOLD, sense-check finding or ad hoc defect | A verdict creates numbered finding cards. For a separate in-scope defect record a bounded row with the source, dependencies, route, target, focused proof and blocking status. Land the approved record, add that card to the next permit and rerun the original failing gate after the fix. Keep unrelated work out of the card. Route scope changes to the owner. |
| Fixes landed | Verify all blocking findings. At the round limit replay the original verdict as required by Otto. Otherwise review the updated range within budget. Check joined and installation evidence before final closure. |

Use the [sense-check procedure](../agent/shared/workstreams/sense-check.md) for proposal and card readiness. These checks are separate from budgeted delivery reviews. A new review round, release, timer, spend or publication always follows the lane's own authority.

The runner removes clean worktrees and local task refs after pushing. Recover dirty or unpushed work before removing its worktree. Keep shared clones and caches. Archive reconciled receipts outside the state directory when the board and task record agree. When a failure repeats across projects, link both examples in a single workflow issue and add a regression test.

## Offline verification

```sh
PYTHONPATH=scripts python3 -m unittest test_task_dispatch test_task_dispatch_e2e test_dispatch_workers test_ember_runner
```

The tests use disposable Git repositories, a simulated board and stub provider commands. A real provider run still requires a supervised canary after activation.
