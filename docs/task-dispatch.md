# Dispatch one batch of task cards

Use `scripts/task_dispatch.py` from an astrid-dev checkout with [Otto installed](workflow-transitions.md). One process handles one pass and exits. Otto owns the cards, dependencies, reservations, reviews and closures. Local files describe the permitted batch and record what happened. They never authorize a release.

## Inspect without starting

```sh
python3 scripts/task_dispatch.py --inspect --lane timeline-format
python3 scripts/task_dispatch.py --lane timeline-format
python3 scripts/task_dispatch.py --plan 102
python3 scripts/task_dispatch.py --status
```

Start with `--inspect` on current main. It shows the configured mode, dispatcher's plans, go and suggested next action without contacting a board. Check the named host and scheduler separately. An empty local state directory cannot establish that a lane is idle. A lane preview reads live boards for running deployers.

A prepared, paused or finished lane returns no candidates. For a running lane read `attention` for review stops, waiting work and checks. Read `lines` for holds, replies and capacity. A plan must belong to a lane with a named deployer and the standalone line `- **Programmatic dispatch:** on` in Roles. Without it, raw Otto suggestions in `lines` are information for the existing deployer only. Filtering by plan preserves sibling reservations and waiting resumes. The dispatcher also applies the lane and per-pass limits across both providers. It does not launch a reviewer, a resumed holder or a multi-repository writer.

## Prepare a supervised first pass

1. Confirm the owner go, [session authority](../agent/shared/workstreams/start-session.md), active plans, named deployer, open boards and any explicit ACTIVATE after a restart. Confirm that the card, target, tests, budget and proof venue still match the approved scope. The operator verifies the activation reference. The program checks its presence and the recorded lane state.
2. Use a dedicated Linux or macOS worker host with Git identity, authenticated `gh`, push access and a clean astrid-dev checkout at current main. Refresh that checkout between passes. Keep a separate full clone per target under `~/ember/base/<repository>` or `--base-dir`. Use a single host and shared `--state-dir` for all overlapping lanes. The default is `~/.local/state/astrid-dispatch`. A local lock cannot serialize two machines.
3. Check each provider independently. N requires `Ember: on`, Muse Ember Standard with Contributor mode off, and an approved environment or explicitly confirmed `--muse-cli-login`. The dispatcher stops admitting work 45 minutes before the [free window](../agent/shared/run-contract.md#muse-ember-route-for-n) ends. X and S require the approved Astra model at high and xhigh respectively. Confirm both in `codex debug models` for CLI workers or use the [native parent handoff](#use-native-codex-subagents). There is no automatic substitution. A model listing cannot establish quota or sign-in. Keep credentials out of permits and logs.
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

## Use native Codex subagents

Use this route when a trusted Codex parent with permission to delegate is active on the worker host. The parent checks its available models, efforts and free subagent slots before reserving. Python cannot launch chat subagents or verify the model the parent actually used. Do not schedule this pass unattended.

Set `"astra_transport": "native"` beside `"astra"` in the permit. Ordinary timer passes with that permit skip X and S. The parent's `--native-astra` pass selects only X and S. Both share the same state directory, task reservations and capacity. Reserve a slot for a due independent review before taking more authors.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --native-astra "$MODEL" --preflight "$PERMIT"
python3 scripts/task_dispatch.py --lane "$LANE" --native-astra "$MODEL" --execute "$PERMIT" --limit 1
```

Keep the second process alive. From a second terminal on that host use the same `--state-dir` on every command. Act immediately on a new RUNNING receipt for this pass with a prompt path. The default 45 minutes includes work and proof.

```sh
python3 scripts/task_dispatch.py --status
python3 scripts/task_dispatch.py --take-native "$HOLDER" --agent "$NAME"
python3 scripts/task_dispatch.py --reply-native "$HOLDER" --agent "$NAME" < "$FINAL_MESSAGE"
```

1. Choose a fresh short agent name. Take the prompt once. If already taken, check the existing agent with the original parent.
2. Between take and reply, use the parent’s native subagent tool with a fresh context, that name, the returned model and effort. Send the exact instructions and absolute worktree path. Confirm the base. The agent edits only permitted files, runs the checks and leaves Git metadata alone.
3. After the agent stops, relay its final message verbatim through stdin. Success requires one `COMMIT <file>` line per changed file followed by `Proof: <selectors>`. A failure report cannot authorize a commit. Submission only acknowledges delivery. Read the original process result and the board for proof. On a missing response or interrupted handoff preserve the worktree and reconcile before replacing the worker.

For **reviews**, follow [the review workstream](../agent/roles/manager/review.md). Start an eligible round against exact ranges, then launch a fresh read-only Astra that authored none of the work. Relay its verdict through the authorized review transition once. Never send a reviewer through the author handoff. If capacity runs out, keep the review stop and let independent work proceed.

## Parent check every 30 minutes

Use the brief’s approved cadence when it overrides this default. For a 15-minute parent see [Deploy native Astra subagents](../agent/roles/deployer/native-astra.md).

Once activated, a scheduler can repeat the command per lane at staggered intervals within the brief. Start with one card. Raise `--limit` only for disjoint work, up to four per invocation and the lower lane limits. Stop the timer to stop new admissions. No timer is installed by the script. Exit 0 means the pass completed or there was no work, 1 indicates a hold or failed result, and 2 an error. Monitor the scheduler too. A dead host cannot report its own outage.

Follow the [orchestrator’s programmatic check-in](../agent/roles/orchestrator/orchestrate-deployer-lane.md#programmatic-check-in). The scheduler must preserve stdout, exit codes and its own last-run time. A busy admission lock defers to the next pass without overwriting the last completed receipt.

## Recover a timer or transfer hosts

Pause old timers first. Use the same `--state-dir` as the scheduler for every status, preview and preflight. Compare each CLAIMING, CLAIMED, stale RUNNING and RECONCILE record with its individual board reservation, the progress branch and PR, the original process and `git worktree list` in the relevant base clone. A partial batch can leave receipts for cards that never acquired a reservation. Resolve missing or superseded posts and PRs before archiving the matching receipt. Release only confirmed stopped holders with `--expected-holder`. Supervise retries on the preserved task branch with a distinct holder. Establish one active host before resuming timers.

## Build from the current destination

Use a dedicated main checkout. Before each pass fast-forward it with `git pull --ff-only origin main` from clean main, then invoke the script from that updated checkout. A stale or dirty controller is refused. Avoid changing the checkout underneath a running process. Use a separate clean controller per concurrent timer and the same state directory and base clones.

Records use the current astrid-dev main. Product work uses the recorded plan branch. The dispatcher checks the remote SHA before reserving, at launch, before push and against the tested head before reporting proof. For a reviewed pin add `"base_sha": "<40 hex characters>"` to that card’s grant. A changed pin requires a decision. A moving target during an attempt leaves a reconciliation receipt. Recover the branch, integrate against the current destination and retest. Never force-push over a sibling. Dependent work waits for accepted landing evidence. A card selected in the same batch cannot supply that evidence.

For dependencies across projects, verify the upstream landing is present on the consuming branch. The dispatcher checks known same-repository landing ancestry. A checked box alone cannot prove this. For cross-repository interfaces, record the accepted pins and verify the joined result separately.

## Give one repair the next slot

Add `"first": "129/OCD-1"` at the permit’s top level to promote an already listed card. The normal order stays intact for other cards. Waiting replies keep precedence. Inspect `attention` if the repair cannot be admitted. To create a new repair use the [orchestrator procedure](../agent/roles/orchestrator/orchestrate-deployer-lane.md#programmatic-check-in). The permit never creates scope or closes a dependency.

The runner removes clean worktrees and local task refs after pushing. Recover dirty or unpushed work before removing its worktree. Keep shared clones and caches. Archive reconciled receipts outside the state directory when the board and task record agree. When a failure repeats across projects, link both examples in a single workflow issue and add a regression test.

## Offline verification

```sh
PYTHONPATH=scripts python3 -m unittest test_task_dispatch test_task_dispatch_e2e test_dispatch_load test_dispatch_workers test_ember_runner
```

The tests use disposable Git repositories, a simulated board and stub provider commands. A real provider run still requires a supervised canary after activation.
