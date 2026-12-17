# Dispatch one batch of task cards

Use `scripts/task_dispatch.py` from an astrid-dev checkout with [Otto installed](workflow-transitions.md). One process handles one pass and exits. Otto owns the cards, dependencies, reservations, reviews and closures. Local files describe the permitted batch and record what happened. They never authorize a release.

## Inspect without starting

```sh
python3 scripts/task_dispatch.py --inspect --lane timeline-format
python3 scripts/task_dispatch.py --lane timeline-format
python3 scripts/task_dispatch.py --plan 102
python3 scripts/task_dispatch.py --status
```

On current main, `--inspect` shows local configuration, plans, go and next action. A **Paused** header on the release owning the brief overrides a running lane for both lane and plan admission. Inspect reports standby. Preview, preflight and execution return a hold. Check narrower restrictions, host and scheduler separately. Empty local state cannot prove inactivity.

**Preview starts zero workers and checks no permit.** Running lanes read live boards. `ADMIT` shows possibilities. Read `preview.handoffs` for the shortlist. For [managed projects](#managed-projects), N uses DeepSeek and the supervising parent takes X and S. Otherwise follow the lane's approved routes. Compare `--status` and boards before retrying. Reconcile existing holders. For unclaimed work, name who will preflight or report the blocker and next check.

Only running lanes with a named dispatcher and a standalone `- **Programmatic dispatch:** on` line in Roles get candidates. Otherwise, leave Otto suggestions to the existing dispatcher. A plan with no lane of its own, such as Plan 124, is dispatched by the one lane brief whose Dispatcher line lists it, as Otto grants that session the dispatcher role. `--plan`, preflight, execution, proof and acceptance then use that lane, brief and orchestrator. If two lane briefs list the plan, every step refuses as ambiguous. Read `attention` for reviews, waits and checks, `lines` for holds, replies and capacity. Plan filters preserve sibling reservations and resumes. Lane and pass limits span providers. Reviewers, resumes and multi-repository writers require separate handling.

## Stage CPU work without publishing

This experimental path is limited to Steerable Motion. Use it only with an active lane, explicit local CPU authority, a clean controller and the single supervising host. It still reads GitHub, fetches the source and uses the approved paid DeepSeek route. A normal execute pass can open PRs and resume pending hosted proofs. Keep that scheduler stopped during a shared CI hold. The local path neither detects the hold nor changes other schedulers.

By default the controller must exactly match current astrid-dev main. During a hold an operator can authorize a reviewed local controller by adding `"local_controller": {"base_sha": "<current astrid-dev main SHA>", "head_sha": "<reviewed local controller SHA>"}` to the local permit. Use full commit IDs. The clean checkout must be at that head and descend from that exact main commit. The controller checks that differences are confined to its dispatcher files, tests and instructions. If main moves, reconcile and review the new pin. Local passes never update the checkout. The ordinary dispatcher still requires main.

Use the same state directory, base clones, permits and spend ledger as ordinary dispatch. Install pytest and the product's CPU dependencies in the controller interpreter. The worker and tests execute code on the host. A clean checkout and a limited test environment provide isolation of files, not a process or network sandbox. Use a dedicated CPU host with appropriate access limits. Admit only reviewed offline test commands.

Add `"local_stage": true` to an expiring permit and pass `--local-stage` to both preflight and execution. Either one alone refuses. Supply explicit grants under `cards`. This illustrative fragment needs real values before use.

```json
{
  "local_stage": true,
  "cards": {
    "140/EXAMPLE": {
      "holder": "existing-unstarted-holder",
      "repo": "banodoco/steerable-motion",
      "base_sha": "<full canonical base SHA>",
      "paths": ["subpacks/example/tests/"],
      "local_cwd": "subpacks/example",
      "local_tests": ["tests/test_example.py"],
      "claims_left": "hosted proof, review and installed behavior"
    }
  }
}
```

```sh
python3 scripts/task_dispatch.py --lane steerable-motion --local-stage --preflight "$permit" --state-dir "$state" --base-dir "$base"
```

Inspect `prepared`, `writer_slots`, `fresh_slots`, `holds` and `skipped`. For an authorized first pass use the same arguments with `--execute` in place of `--preflight`, adding `--limit 1 --detach`. Check the detached log and `--status` with that state directory.

- By default a grant names an existing unstarted board reservation. This path makes no board changes. The dispatcher never posts an ACK, pushes a branch, creates a PR, runs hosted proof, accepts a card or retries a delivery in local mode.
- For an authorized **fresh board reservation**, omit `holder`, set `"reserve_on_board": true` on that card only, and add `--reserve-on-board` to both local commands. Verify the proposed holder and base in preflight. Execution invokes Otto's registered task claim in a temporary clone. The one remote write is the board reservation. The task record edit stays in the clone and is discarded. The dispatcher reads the reservation back before starting. If delivery of that post is uncertain, reconcile its original marker and receipt before any retry. The board remains authoritative even though main has no holder entry. The orchestrator must reconcile the board and records before promotion or release.
- Use only a single-repository product card routed N to DeepSeek Flash. X, S, records, native handoffs, multi-repository cards, grant defaults, retry grants and landings remain outside this path. Use the approved spend ceiling. The normal per-card `uncertain_override` requires the exact current set of attempt IDs and explicit owner authority. The controller checks again under the ledger lock. Unknown charges remain reserved. An override cannot repeat the same holder or release an orphaned worker.
- If a historical attempt has no machine-readable runner identity, an operator may include `"stopped_evidence": {"path": "<absolute file under state/stopped-evidence>", "sha256": "<file SHA-256>"}` inside that card's `uncertain_override`. Create the evidence only after holding the scheduler, admission and ledger locks, checking the same host and PID namespace, verifying no live omp client or daemon, checking the original recorded PIDs and an owner-authored release for each exact holder, and preserving the source logs or board comments. Record the ledger attempt IDs, labels and start times, historical evidence, release URLs, PIDs, host, boot ID and observation time. The dispatcher rechecks the digest, host, boot, ledger identity, historical source, owner-authored release and the original PIDs both at preflight and under the ledger lock. A live or unverified process still refuses. This is a liveness record, not an exit record or bill; it does not settle or change the old charge. Recreate it after a host or PID-namespace change.
- `python scripts/stopped_evidence.py --spec <reviewed-spec.json>` performs those checks under the shared locks and creates a new, non-overwriting certificate; use the printed path and SHA in the explicit grant. The specification names the exact uncertain ledger attempts, original holder and PIDs, owner release URLs, and pinned historical source logs or comments. The tool refuses live or uninspectable processes and does not change the ledger or any receipt. Review the specification and its sources; the tool does not authorize the grant.
- `local_tests` must match the literal pytest selectors extracted from the card. `local_cwd` defaults to the repository root. The controller replays each selector against the committed tree in a clean temporary clone without an origin. Missing, empty, skipped, failing or dirty results hold the attempt. The private receipt includes the base, worker start and head, Git tree, reservation, ledger attempt, runner, test versions, case names and report digests. It preserves outstanding claims.
- For an optional provisional input, add `"stage_input": {"holder": "<producer>", "head_sha": "<full tested SHA>", "receipt_sha256": "<sha256 of the producer receipt bytes>"}` to the consumer grant. A linear stack may consume a disjoint, locally tested producer in the same repository and plan on the same canonical base. Each link must retain its exact receipt, local task ref, tree and ancestry. A changed pin requires a fresh decision. This alone leaves all admission criteria unchanged.
- To use one open producer for local work, add `"provisional_dependency": "<producer card ID>"` alongside that exact `stage_input`. This applies to an existing reservation or an explicitly authorized fresh reservation. Both cards must be ordinary N cards. The producer must have passed its own local tests directly from the canonical base and still hold its original unstarted board reservation. The consumer must list it in a simple comma-separated list of same-plan dependencies. Only that one edge is satisfied for local admission. Every other dependency and review stays in force. A recorded wait, including one naming that producer, still holds. The canonical ready reader and task claim CLI continue to require closure. No accepted or merged evidence is generated. Cross-plan stacks, multiple provisional edges, imports of manual results and publication of staged commits are unsupported.
- The host admits at most four writers and four starts per Steerable Motion pass, subject to tighter lane and command limits. Existing unstarted holders can use their reserved slots. Active receipt and board holders count once. The admission lock covers reservation of every path and local start. A `LOCAL_TESTED` result frees compute capacity and retains its paths. A `RECONCILE` receipt also frees compute, without releasing its paths or accepting its work, only when its matching settled ledger attempt has a successful non-timeout exit, its original runner and worker are both verifiably gone on this host, and its retained worktree is still at the recorded commit. Missing or uncertain evidence keeps the slot occupied. `LOCAL_RESERVING`, `LOCAL_RESERVED`, `LOCAL_RUNNING`, `LOCAL_VALIDATING` or `LOCAL_HELD` after interruption require manual reconciliation of the original board reservation, process identity, retained work and spend ledger. Keep receipts intact. A staged result cannot become READY-PROOF automatically.
- Verify the full stack before handoff. The local receipts are private evidence. Changes to a producer do not automatically invalidate previously written consumer receipts. Hosts with different state directories cannot coordinate through these locks.

### Refill local CPU slots on completion

Use a single supervising host. Stop the ordinary timer under its operator's authority before switching modes. Keep the same state directory. Both this supervisor and the existing Steerable Motion loop take `scheduler.lock`. Every admission also takes `admission.lock`. These locks cannot stop a scheduler on another host, an ordinary one-off execute command or a process that ignores the locks. Keep PR-producing automation stopped throughout a shared CI hold. The local supervisor never switches to normal dispatch.

For **one finite set** of explicit grants, add `"supervise_local": true` to the local permit. Use `--supervise-local` for preflight and execution. This example assumes existing reservations. Fresh reservations still require the additional board grant and switch described above.

```sh
python3 scripts/task_dispatch.py --lane steerable-motion --local-stage --supervise-local --state-dir "$state" --base-dir "$base" --preflight "$permit"
# After checking the grants and preflight, start one authorized supervisor.
python3 scripts/task_dispatch.py --lane steerable-motion --local-stage --supervise-local --state-dir "$state" --base-dir "$base" --execute "$permit" --detach
python3 scripts/task_dispatch.py --status --state-dir "$state"
```

- The supervisor uses up to four slots and starts **at most four workers total** per invocation, including replacements. A smaller `--limit` lowers that budget. Keep `--limit 1` for a first-start trial. With one existing writer, the supervisor can launch three workers and refill one slot as soon as one finishes. Four initial starts exhaust the budget. Before each refill the controller refreshes the lane, board, locks, grants, provisional inputs, budget and available slots.
- A failed or skipped pytest case in a clean checkout can free compute once the worker delivered a commit, the original custody checks passed again and the ledger confirms a settled charge. Its `LOCAL_HELD` receipt retains paths, appears under `isolated_failures` and cannot serve as input. The invocation still reports a nonzero result. Disjoint grants may proceed. A missing or stale provisional receipt blocks its consumer. Any other worker failure or pass hold stops refill once observed. Workers already admitted finish under their original guards.
- The supervisor exits after its start budget is spent and workers finish, or when no eligible grants or active workers remain. It does not poll for work that might arrive later. Any change to the permit bytes stops the next refill. To add a dependent grant, wait for the producer receipt, review its pins and run a new preflight and invocation. A supervisor cannot predict or grant its own producer SHA.
- For an explicitly granted fixed set, `python scripts/local_dispatch_watch.py --lane steerable-motion --permit <permit> --state-dir <state> --base-dir <base>` can recheck at intervals. It takes `supervisor/watch.lock`, always preflights, and makes no execute call when preflight has no prepared job. It never grants new scope. Permit changes or non-isolated failures stop it; restart requires reviewing the checkpoint. Run it in the foreground under an actually verified service manager for persistence: it installs no service and does not guarantee survival of host or container shutdown.
- Check `local_supervisor` in `--status` for process identity, liveness, permit digest, start count, last checkpoint and pending holders. The detached PID confirms only the launch. Inspect the log for actual admission. Checkpoints change on events. A long-running worker can have an old checkpoint.
- After an interrupted, held or failed run, reconcile the original board, receipts, retained worktrees, worker processes and ledger. Archive `supervisor/local.json` outside the state directory only after confirming the prior supervisor has stopped and reconciliation is recorded. Keep the original receipts and ledger. A new run refuses an unfinished checkpoint. It never infers a refund or retries a worker from a process exit.
- `--detach` creates a separate OS session and survives an ordinary parent exit. It provides no guarantee against a host restart, a container teardown or process-group cleanup by a hosting service. No persistent host service is installed. On a managed host the service manager should own the foreground command without `--detach`, the same state directory and working checkout. Alert on nonzero exit or stale process identity. Require reconciliation before any restart.

### Reuse evidence through release qualification

Run a focused check where changed behavior or a new interaction first exists. Preserve the exact source SHA and Git tree, dependency and fixture pins, selectors and executed cases, build configuration, environment and artifact identities with the result. A local receipt records a subset of this information. Supply the missing identities before claiming equivalence.

| Change since a passing check | Evidence decision |
| --- | --- |
| Same commit, dependencies, environment and artifacts | Reuse the result for that covered behavior. |
| Merge, squash or rebase with identical tree | Compare all other inputs, including embedded commit IDs and build metadata. Reuse only source-dependent checks whose inputs are equivalent. Exact-head approval and hosted requirements remain bound to their SHA. |
| Different tree or updated pin | Trace the affected paths, interfaces, loaders, generated files, fixtures and consumers. Repeat the affected checks on the combined tree. Retain unaffected evidence with the comparison. |
| Conflicts, untested interaction or unknown provenance | Exercise the new combination. Broaden the check if the impact cannot be bounded. |

The Lead integrates approved plan changes into each product release branch. The Qualifier freezes the actual release heads, tree and artifact digests, pinned dependencies and served baseline. Qualify the installed products together against the release bar, including cross-product journeys, update, rollback and platform coverage. Preserve applicable complete CI runs for the required served-release comparison. Hosting matters for required workflow attestations, platform-specific environments and deployment observations. A private CPU result alone cannot certify these.

A changed release head, dependency, target or served baseline suspends promotion. Record a revised candidate, reassess impact, repeat affected checks and obtain any required exact-head approval. The generated App manifest lands through the release branch after initial qualification. Verify the actual landed SHA, manifest, pins, applicable checks and publication authority.

A fast-forward to the exact approved qualified SHA adds no new behavior. The proposed policy schedules zero duplicate test executions solely for that promotion. Verify target ancestry, exact source and authority before moving any ref. Verify the deployed SHA, served manifest and deployment canary afterward. The [release procedure](../agent/shared/workstreams/release.md#promote-or-publish), [plan landing checks](../agent/shared/pipeline.md#branches-and-pull-requests), repository workflows and protections still govern. Local staging changes none of them. Pack repositories without release branches retain their designated PR and pin process.

## Prepare a supervised first pass

For [managed projects](#managed-projects), use the profile's model checks and permit fields in steps 3 and 4.

1. Confirm the owner go, [session authority](../agent/shared/workstreams/start-session.md), active plans, named dispatcher, open boards and any explicit ACTIVATE after a restart. Confirm that the card, target, tests, budget and proof venue still match the approved scope. The operator verifies the activation reference. The program checks its presence and the recorded lane state.
2. Use a dedicated Linux or macOS worker host with Git identity, authenticated `gh`, push access and a clean astrid-dev checkout at current main. Refresh that checkout between passes. Keep a separate full clone per target under `~/ember/base/<repository>` or `--base-dir`. Use a single host and shared `--state-dir` for all overlapping lanes. The default is `~/.local/state/astrid-dispatch`. A local lock cannot serialize two machines.
3. Check each provider independently. N requires `Ember: on`, Muse Ember Standard with Contributor mode off, and an approved environment or explicitly confirmed `--muse-cli-login`. The programmatic dispatcher checks the full granted worker timeout at preparation and start, with a minimum 45-minute buffer before the [free window](../agent/shared/run-contract.md#muse-ember-route-for-n) ends. Once the window no longer fits, new N starts use the DeepSeek Flash route instead (below); that owner-ruled switch is the only automatic substitution. For X and S follow the brief’s [explicit route bindings](#bind-x-and-s-per-route) first. Only the shared Astra defaults require high and xhigh respectively. Confirm both in `codex debug models` for CLI workers or use the [native parent handoff](#use-native-codex-subagents). A model listing cannot establish quota or sign-in. Keep credentials out of permits and logs.
4. Save an expiring local permit outside the checkout. Copy the brief hash from preview. The following example is deliberately inactive. Specify literal repository-relative files or directories for each approved card. Declare any proof still owed after hosted tests in `claims_left`. Use `none` only if that test covers the entire claim. A card that already had a holder also needs [`retry_after`](#retry-a-released-attempt).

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

A lane that would otherwise hand-write one grant per READY card can let the permit [grant every READY card](#grant-every-ready-card) itself.

Set `STATE` to the approved shared state directory. Only after authorization, preflight the permit, confirm the resolved target and run one pass.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --preflight "$PERMIT"
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --execute "$PERMIT" --limit 1 --detach
```

**Workers must outlive your turn: always pass `--detach` to execute passes and `glm_runner run`.** A pass runs its workers in its own process tree, and a harness that ends a tool call kills that tree: workers, controller and receipts together. `--detach` starts the pass in a session of its own and returns at once with exit 0 and one JSON line, `{"detached": true, "pid": <pass>, "log": <file under the state directory>}`. The pass then runs exactly as a foreground one: admission lock, claims, receipts and workers. The launcher's exit code carries no result: read the pass record (`--status`, `passes`) once the pass ends and its log for everything it printed. A detached pass adds itself to its pass record when it is admitted, and `--status` lists each such pass under `detached` with its scope and `state`. The record keeps the last complete result meanwhile, and a later pass on the same scope keeps the entries of the detached passes that still run. `alive` means it still runs. `gone` means it ended without writing a result: read its log. The next pass on that scope reconciles its receipts as [Recover a dead runner](#recover-a-dead-runner) says, and its entry goes with that pass's result. `unknown` names a pass on another host, or one this host cannot read: nothing of it is judged here. A detached pass is no tracked background task and does not keep a session awake: keep a heartbeat wake armed while one runs.

Preflight creates local state as needed, takes the admission lock and may fast-forward a clean dedicated main. It never claims, posts or runs a model. An empty queue can return before the permit checks. Verify the intended candidate and target. A permit whose `cards` map is empty while `task ready` lists READY cards on the lane's plans prints `EMPTY PERMIT: N READY cards not granted (R70)` with their names and `advisory, not a fault: execute proceeds`, to stderr and in `attention`. The warning holds nothing. The pass still succeeds: write a grant for every READY card. A permit that sets `grant_ready` is not warned. A READY card whose latest receipt in the state directory shows a spent delivery, any receipt but one that only claimed it (a holder since released or expired unstarted), is not new work: the warning leaves it out, `grant_ready` never grants it, and `attention` names it `spent delivery awaiting review/reconcile: not new work`. Reconcile that receipt; only an explicit grant takes the card. Execution reserves through Otto, pushes a progress branch with the changed task records, opens its PR, verifies the holder and acknowledges the base before launch. The runner gives each author a new worktree and checks every outgoing commit against the permitted paths. Worktrees isolate edits. They do not sandbox a process with host access. Use a dedicated host for unattended Muse execution.

A product card needs explicit focused test selectors on the row and a supported hosted workflow. A records card needs a draft PR against main and the documentation checks on that PR. The runner reports the exact tested head and preserves the outstanding claims. Joined builds, visual acceptance, installed behavior, live data and independent review need their own evidence. The parent must check the actual evidence before accepting anything.

## Use native Codex subagents

Use this route when a trusted Codex parent with permission to delegate is active on the worker host. The parent checks its available models, efforts and free subagent slots before reserving. Python cannot launch chat subagents or verify the model the parent actually used. Do not schedule this pass unattended.

Set `"astra_transport": "native"` beside `"astra"` in the permit. Ordinary timer passes with that permit skip X and S. The parent's `--native-astra` pass selects only X and S. Both share the same state directory, task reservations and capacity. Reserve a slot for a due independent review before taking more authors.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --native-astra "$MODEL" --preflight "$PERMIT"
python3 scripts/task_dispatch.py --lane "$LANE" --native-astra "$MODEL" --execute "$PERMIT" --limit 1 --detach
```

Started with `--detach`, the second process outlives your turn and waits through the handoff. Take each waiting handoff as soon as `--status` lists it: in this turn, or at the next wake after a turn ends. Use its `--state-dir` in a second terminal on that host. Act immediately on a RUNNING receipt with a prompt. The default 45 minutes covers the author and local tests. [Hosted product proof](#follow-hosted-product-proof) has its own clock.

```sh
python3 scripts/task_dispatch.py --status
python3 scripts/task_dispatch.py --take-native "$HOLDER" --agent "$NAME"
python3 scripts/task_dispatch.py --reply-native "$HOLDER" --agent "$NAME" < "$FINAL_MESSAGE"
```

1. Choose a fresh short agent name. Take the prompt once. If already taken, check the existing agent with the original parent.
2. Between take and reply, use the parent’s native subagent tool with a fresh context, that name, the returned model and effort. Send the exact instructions and absolute worktree path. Confirm the base. The agent edits only permitted files, runs the checks and leaves Git metadata alone.
3. After the agent stops, relay its final message verbatim through stdin. Success requires one `COMMIT <file>` line per changed file followed by `Proof: <selectors>`. A failure report cannot authorize a commit. Submission only acknowledges delivery. Read the original process result and the board for proof. On a missing response or interrupted handoff preserve the worktree and reconcile before replacing the worker.

For **reviews**, follow [the review workstream](../agent/roles/manager/review.md). Start an eligible round against exact ranges, then launch a fresh read-only Astra that authored none of the work. Relay its verdict through the authorized review transition once. Never send a reviewer through the author handoff. If capacity runs out, keep the review stop and let independent work proceed.

## Managed projects

For new managed projects, record `- **Managed profile:** modal-v1` in the lane's Roles in place of the Ember switch. Keep the approved dispatcher, programmatic dispatch setting and shared limits. The profile does not activate a lane. A marked lane rejects a permit without the profile. Existing assignments and permits stay on their recorded routes.

Use the [supervised first pass](#prepare-a-supervised-first-pass) with the following changes. Replace `astra` and `astra_transport` in the local permit with `"managed_profile": "modal-v1"`. Set `deepseek_ceiling` to the approved USD amount for N and optionally set `deepseek_reserve`. Retain the brief hash, activation, expiry and card grants. Omit `routes` to use these bindings. Explicit entries must match them exactly.

| Route | Requested model and effort | Transport |
| --- | --- | --- |
| N | `deepseek-ai/DeepSeek-V4.1-Flash-1214`, `default` | `cli` via OMP and Modal |
| X | GLM-5.4 via Modal, exact catalog model ID, `default` | `native` via the supervising parent |
| S | `gpt-6.3-astra`, `high` | `native` via the supervising parent |

Preflight the ordinary pass for N and the `--native-parent` pass for X and S using the same permit and state. N requires the [Modal setup and ledger](glm-runner.md) even during a free Ember window. Verify the deployment accepts the exact versioned ID. Missing or conflicting OMP model evidence blocks the result. A preflight, ACK or waiting handoff records a request. None proves a provider ran.

For X, verify the local deployment serves GLM-5.4. Take the handoff with `--native-ledger` naming the authorized ledger, and pass the supplied worktree, prompt and holder to the [GLM runner](glm-runner.md) with `--detach`, that ledger and the ceiling: the runner then outlives your turn, and a later pass can tell it from a dead one. For S, take the handoff and start a fresh native Astra high author. Verify the returned model and identity before relaying the final reply. Hold any mismatch or uncertain charge.

X and S retain hard decisions, integration and proof. Delegate most separable work to the versioned N model through the supervising parent, using `glm_runner.py run --route deepseek-flash --model deepseek-ai/DeepSeek-V4.1-Flash-1214` with the approved ledger and one bounded assignment per helper. Keep disjoint scope under the existing holder and budget. Record parent and child IDs, observed models and proof privately. Stop on missing authority or capacity. Never substitute another model.

Every review requires a fresh independent read-only `gpt-6.3-astra` at `high` effort, including R and RS rows marked N for evidence. The report's `review` field never grants a launch. Use the [review procedure](../agent/roles/manager/review.md) and its separate authorization.

## DeepSeek Flash after the Ember free window

When the Muse Ember free window no longer fits a new `N` card's full granted runtime (the window ends 16 Dec 2026 07:59 UTC; with the minimum 45-minute budget the last Muse start is 07:14 UTC), the dispatcher prepares that card on DeepSeek V4.1 Flash instead of refusing it (owner, 16 Dec 2026). Only cards whose route already allows a Muse/Ember-class worker (`N` admitted as `EMBER`) switch; a card bound to GLM or another route is unchanged, and a running Muse attempt is never switched. The preset is `scripts/glm_runner.py --route deepseek-flash`: the [catalog](../env/codex/modal-models.json) DeepSeek endpoint and the shared key (`MODAL_PROXY_TOKEN`, by name only), with the ledger reserve, ceiling and uncertain-charge hold applied before launch. The permit must set `deepseek_ceiling` (USD; optional `deepseek_reserve`, default USD 10); without a ceiling, without the catalog endpoint or `MODAL_PROXY_TOKEN`, or with a non-finite ceiling or reserve, preparation fails closed with a clear message and nothing is spent. The host needs `omp` on PATH. DeepSeek's price is provisional at the GLM rate until the provider's bill records the real one. See [the GLM runner](glm-runner.md).

## Bind X and S per route

Use this when a lane binds X or S to a model other than Astra. Examples are GLM through a private Codex provider, or a fresh Claude subagent run by the supervising parent. Add `routes` beside `cards` in the permit, with placeholders replaced. A bound route ignores `astra` and `astra_transport`. Unbound routes keep the shared Astra binding, and `astra_transport` may also be a map such as `{"X": "cli", "S": "native"}`.

```json
"routes": {
  "X": {"transport": "cli", "model": "<exact X model ID>", "effort": "<effort>",
        "codex_config": "<absolute path to a private config.toml>", "key_env": "<KEY VARIABLE NAME>"},
  "S": {"transport": "native", "model": "<exact S model ID>", "effort": "<effort>"}
}
```

- **cli.** Ordinary passes run `codex exec` with that model and effort and a private `CODEX_HOME` holding a copy of `codex_config`. Use the same config as the [Codex unit runner](../agent/shared/workstreams/codex-in-claude-cloud.md#running-release-17-x-units-under-keep-alive). The config must be `chmod 600` and select a provider with a `base_url` whose `env_key` equals `key_env`. It must hold no credential. The worker gets that one variable by name from the dispatcher's environment, and its shell commands see only an allowlist without it. The key never enters argv, the permit, receipts or posts. `codex debug models` cannot list a private provider's model, so it is not checked. Preflight checks the config and that the variable is set.
- **native.** Only the supervising parent's `--native-parent` pass takes these cards. Each becomes a RUNNING receipt with a prompt. `--status`, `--inspect` and preview list it under `waiting_native` until an agent takes it, with `waiting_since`, `age_minutes` and `overdue`, which is true after 15 minutes. Its ACK names `chat: parent-native:<holder>`, the model and the effort. Python cannot verify the model, so the parent starts a fresh author with exactly that binding and records its agent ID. Take, launch and reply exactly as for [native Codex subagents](#use-native-codex-subagents), giving the author the instructions and the absolute worktree path.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --native-parent --preflight "$PERMIT"
python3 scripts/task_dispatch.py --lane "$LANE" --native-parent --execute "$PERMIT" --limit 1 --detach
```

### From a Claude Code cloud session

The [cloud session](../agent/shared/workstreams/run-in-claude-code-cloud.md) is both the host and the parent. It keeps:
- a dedicated clean astrid-dev clone at main;
- base clones under `~/ember/base`;
- one state directory, such as `~/ember/state`;
- the provider keys in its environment.

The container is temporary. A reclaim kills a running pass and its handoff, and empties local state. After any restart, reconcile from boards, task branches and progress PRs.

Run the following at each wake, and whenever a pass you started exits:

```sh
git -C "$CONTROLLER" pull -q --ff-only origin main
cd "$CONTROLLER"
python3 scripts/task_dispatch.py --status --state-dir "$STATE"
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE"
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --preflight "$PERMIT"
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --native-parent --preflight "$PERMIT"
```

1. **Start the passes.** Run the ordinary pass (N and cli X) and the `--native-parent` pass (native S) separately, each with `--execute "$PERMIT"` and no `--limit`, so each dispatches every eligible card (the supervised first pass above used `--limit 1`). Start each with `--detach`: the command returns at once and the pass runs on in a session of its own, so the end of a tool call cannot kill its workers. A detached pass is no tracked background task and does not keep the session awake: keep the heartbeat armed while a detached pass or runner works, and read `--status` at each wake for the pass's result and for waiting handoffs.
2. **Take each waiting handoff.** The orchestrator takes every `waiting_native` entry in `--status` at once with `--take-native "$HOLDER" --agent "$NAME"`. It keeps a background watch on `--status` for as long as a `--native-parent` pass runs, so that a new handoff is taken within minutes, not at the next wake. Run the author on the bound model with the returned instructions and worktree. Then relay its final message with `--reply-native "$HOLDER" --agent "$NAME" < "$FINAL_MESSAGE"`. An entry with `overdue: true` has waited over 15 minutes. The Lead may then ask the orchestrator why.

## Parent check every 30 minutes

Use the brief’s approved cadence when it overrides this default. For a 15-minute parent see [Deploy native Astra subagents](../agent/roles/dispatcher/native-astra.md).

Once activated, a scheduler can repeat the command per lane at staggered intervals within the brief. Workers must outlive your turn: always pass `--detach` to execute passes and `glm_runner run`, so that each pass a scheduler starts survives the end of the tool call that started it. The supervised first pass starts one card (`--limit 1`); a timer or repeat pass omits `--limit` and dispatches every eligible card the permit and lane brief admit (Release 18 lanes state no cap, owner, 16 Dec 2026). `--limit N` still bounds a pass to N starts when an operator wants a smaller batch. The shared Ember provider limit (150 requests a minute, [run contract](../agent/shared/run-contract.md#muse-ember-route-for-n)) still applies across lanes; this dispatcher does not pace starts against it, so a provider refusal surfaces as a failed start for the orchestrator to route, not as a queued retry. Stop the timer to stop new admissions. No timer is installed by the script. A card the pass cannot prepare, for example one whose repository has no focused proof workflow, is listed under `skipped` with its exact reason, and the other cards still start. These are the pass's exit codes, in its pass record (`exit`) and its log: 0 means the pass completed or there was no work, skipped cards included, 1 a hold or failed result, and 2 an error. A `--detach` launcher exits 0 as soon as it has started the pass. Monitor the scheduler too. A dead host cannot report its own outage.

A lane never pauses or disables its scheduled check-in — the parent wake and the dispatcher automation under it. Only the owner or the Lead does. Whatever happens at a wake, the lane reports it and goes back to its scheduled check-in: a refused card is skipped and the rest dispatch, and an empty queue, a missed or unevidenced tick, a brief-hash change or a failed pass is recorded in the next report. On a pass-level failure — permit invalid or expired, wrong session, release Paused, state or lock corruption, or an unsafe route — the lane starts nothing on that route, posts TOOL-FAULT or REQUEST to the Lead once, and rechecks at every wake until it clears (Lead, 16 Dec 2026).

Follow the [orchestrator’s programmatic check-in](../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). The scheduler must preserve stdout, exit codes and its own last-run time. A busy admission lock, or a main that kept moving through every controller refresh, defers to the next pass without overwriting the last completed receipt.

## Follow hosted product proof

After a product push, check `--status`. Keep the original holder, grant and state directory. A PROOF_PENDING receipt identifies the exact commit. For automatic Agent proof, `proof_state: listing` means the controller is waiting for GitHub to list the push run. Once it finds a unique match, it saves the run ID and checks only that run. Repeat the authorized `--execute` pass with that card in the permit, even with no new candidates. Read `proofs` for updates. Ordinary passes can check a native proof without launching an author. Other disjoint work can proceed. A successful pass can leave proof pending.

Allow 210 minutes from the original proof handoff, including queue time. An unavailable status is inconclusive. Before acting on a stalled DISPATCHING or PUBLISHING receipt, check the original workflow and board for an existing run or post. Never retry a dispatch or send another author because a local wait ended. Reconcile uncertain, stale, cancelled or overdue runs with the orchestrator. Inspect a confirmed failure before assigning a repair.

READY-PROOF still requires verification and acceptance. Records PRs, standalone runners and [forward merges](#integrate-clean-changes) retain their own proof paths.

## Recover a timer or transfer hosts

Pause old timers first. Use the same `--state-dir` as the scheduler for every status, preview and preflight. Compare each CLAIMING, CLAIMED, stale RUNNING and RECONCILE record with its individual board reservation, the progress branch and PR, the original process and `git worktree list` in the relevant base clone. A partial batch can leave receipts for cards that never acquired a reservation. Resolve missing or superseded posts and PRs before archiving the matching receipt. Release only confirmed stopped holders with `--expected-holder`. Establish one active host before resuming timers.

### Retry a released attempt

A card with an earlier holder is refused until the permit names a retry. After the holder is stopped and released and its receipt reconciled, add `"retry_after": "<that holder>"` to the card's grant. The next pass then admits one attempt with the next holder number, for example `-2` after `-1`. Native S and other route bindings work the same way. Admission refuses when:

- the named holder is not the last on the board, or its reservation is still open;
- any receipt for the card in the state directory is still active, RECONCILE included. Archive it first;
- the base clone still has a local task branch. Recover its worktree first.

Keep the grant, `retry_after` included, unchanged while that attempt's proof is pending, because the proof receipt is bound to it. The new attempt starts on the preserved task branch tip and replaces only that tip. Without a pushed branch it starts on the destination. If the destination has moved past the preserved branch, also grant `"integration": "clean"` or integrate the branch first. A grant naming a holder that is no longer last admits nothing, so each grant allows one attempt.

To pin the preserved branch a retry continues, add `"start_tip": "<full sha>"` beside `retry_after`. It must be the task branch's current remote head or an ancestor of it, and the worker starts from the current head. Alone, `start_tip` still continues pushed merge plumbing as the first holder and must equal that head exactly.

### Start an already-reserved holder

A card claimed by hand with `task claim`, whose holder never started, is listed `HELD … state: unstarted` and gets no `ADMIT` line. To start it under that same reservation, name the holder in its grant: `"holder": "timeline-fit-136-SWN-5b-e1"`. The pass lists it before the other candidates, claims nothing for it and opens no progress PR for it alone: it verifies the board's reservation and acknowledges the base before launch. It refuses when the named holder is not the card's last and still-open holder on the board, when the board shows that holder already started, or when a receipt of the card shows a started worker or an earlier holder still active. A receipt that only claimed the card (`CLAIMING`, `CLAIMED`) does not block it. Such a grant carries neither `retry_after` nor a pushed task branch. A [derived grant](#grant-every-ready-card) needs no `holder`: a card granted by `grant_ready` whose reservation the board still holds starts under it by the same guards when the permit's own session claimed it or the holder name is one the dispatcher mints (`<lane>-<plan>-<card>-e1`). A reservation any other session claimed by hand is that session's own writer: the pass skips the card with `reserved by another session`. A card named in `cards` still names its holder to start one.

### Recover a dead runner

A worker's pass that dies (its process is killed, or its host reclaims it) writes no result: its receipt stays `RUNNING`, so its paths stay reserved against every later card and each later attempt on its holder is held. Every receipt names the process that wrote it, and each ledger attempt names the omp worker it launched. The next preflight or execution pass, before it reads any holder, records each `RUNNING` receipt whose death is verified as `DIED`, a terminal receipt that frees its paths and later attempts: its pass is gone, and a readable ledger shows every worker the pass launched gone too. For a DeepSeek attempt the holder's open ledger reservation is settled at its reserve, since an unknown charge is booked at the reserve (R61/R68; see the [GLM runner](glm-runner.md#ledger-and-reservations)). The pass prints one `RECOVERED <plan>/<card>` line to stderr and lists the same keys under `recovered`. `--status` marks a verified death with `"runner": "gone"`, and a preview names it in `attention` as `DEAD`. A runner that died after its proof handoff leaves pushed work: an execution pass resumes that proof instead of sending another author. A detached pass is verified the same way, by the process its receipts name.

A pass killed where it stood can leave its worker running: the omp worker of its DeepSeek attempt, or the GLM runner that took its native handoff. Such a receipt is an orphan, and nothing of it is recovered: its paths stay reserved, its charge stays open and its holder does not start again until that worker is stopped and its charge and receipt are reconciled by hand. The pass prints `ORPHAN <plan>/<card>` to stderr, `--status` marks its runner `orphan` and a preview names it in `attention`. An X handoff's GLM runner can be checked only when its taker named the ledger (see [Bind X and S per route](#bind-x-and-s-per-route)); `--take-native` keeps that path absolute. A handoff taken without one, every S handoff included, names an author that is no process the dispatcher can check: once its pass is gone it is `unverified`, never `DIED`, and waits for the same hand reconcile. So is every death no readable ledger verifies: a Muse or Codex CLI worker, which no ledger names; a reservation whose worker is not yet named; a named ledger that is missing or relative to a directory no later pass knows; a receipt or worker on another host, or one this host cannot read; a taken handoff whose ledger holds no open attempt under its holder, since nothing names the GLM runner that took it until it reserves and it may be about to run or between two of its runs. `--status` marks each `unverified`, the pass prints `UNVERIFIED <plan>/<card>`, and nothing of it is recovered automatically.

The `DIED` receipt names the next action. To recover under the same reservation, keep `"holder": "<that holder>"` in the grant and run the pass: the board shows the holder as started, and the grant admits one more start under that holder, never a new one. The dead worker's checkout no longer holds the task branch. One it left exactly at its base is removed; any other is kept where it is and the receipt's `worktree` names it, so inspect unpushed work there before removing it. The recovery reserves the ledger and acknowledges the base again. If the recovery dies as well, its receipt is `DIED` again and the same holder recovers no further: release it on the board and grant [`retry_after`](#retry-a-released-attempt).

A `RUNNING` receipt from before receipts named their runner cannot be judged and is left alone. Reconcile it, and every other `unverified` receipt, by hand as in [Recover a timer or transfer hosts](#recover-a-timer-or-transfer-hosts): check that nothing of it runs, settle any open ledger charge with the GLM runner's `reconcile`, then archive the receipt.

### A card spanning two repositories

A card whose Scope and Proof name two product repositories, such as Agent and App, runs as one holder: one claim, reservation and receipt, with one worker, worktree and task branch per repository, run one after another. The grant keeps `repo` and `paths` for the first repository and names each other one under `also`:

```json
"136/SWN-5b": {
  "repo": "banodoco/astrid-agent",
  "paths": ["astrid/core/timeline/shot_composition_projection.py"],
  "also": {"astrid-app": {"paths": ["src/tools/video-editor/data/shotCompositionProjection.ts"]}},
  "claims_left": "<what hosted tests leave unproved>",
  "retry_after": "<released holder>"
}
```

Every granted repository needs a recorded plan branch and its own selectors under its own label in the Proof cell (`Agent \`python -m pytest …\``, `App \`npm run test:app …\``). A selector under no label, or a repository the proof names that the grant omits, is refused. The records, pack-PR and direct-landing routes do not join. `retry_after`, `integration`, `timeout_minutes` and `claims_left` belong to the card; `start_tip` and `base_sha` may be set per repository.

The receipt keeps the first repository's row at the top and each other repository's under `also`. Nothing is published until every proof is green: one READY-PROOF then carries a bullet per repository, which the orchestrator accepts with `task accept <plan> <card> --ready-proof <comment> --also-ready-proof <the same comment>`. One failed proof publishes one BLOCKED for the card. Never add `accept_sha` or bind a separate proof for such a holder. Each worker reserves the spend ledger separately under the permit's ceiling.

### Bind a separate exact-head proof

When a worker's push was refused after the branch was pushed, for example because its `Proof:` trailer listed test ids where the card names a whole file, its receipt stays RECONCILE with no run id. If the lane then dispatches `focused-proof.yml` by hand on that exact task branch, bind that run instead of retrying the worker:

```sh
python3 scripts/task_dispatch.py --bind-proof <plan>/<card> --run-id <run id> --holder <holder> \
  --permit <the permit holding the card's original grant>
```

The command takes the admission and holder locks like a pass, then checks everything before it writes anything: the receipt is RECONCILE with the given holder, head and base; the remote task branch still points at the receipt's head and the destination at its base; the run is `banodoco/astrid-agent`'s `.github/workflows/focused-proof.yml`, `workflow_dispatch`, attempt 1, successful, on that branch and head, and that the proof itself ran the card's exact selector: the run object normally omits its inputs, so the artifact's `source-binding.json` must name that head and those selectors, the job log's pytest command must, or, for the stock workflow's `focused-proof.py` step, the log must show that step's `PROOF_SELECTORS` once with an empty `PROOF_DESELECT`, followed by `Running` those same selectors; a record naming another head, a deselected test or sources that disagree refuse the bind. The proof job's JUnit artifact and pytest summary must also show every test passed with nothing skipped, deselected, xfailed or failed (warnings are allowed), including each test id on the pushed commit's trailer, and each id must be in the JUnit report, not only on a log line. A busy lock exits nonzero with `deferred`. The receipt is never rewritten: the result is a `<holder>.binding.json` sidecar next to it, holding the receipt's SHA-256, the run, head, base, holder, selector and time. The holder's READY-PROOF is then posted once, with the binding marked `PUBLISHING` before the post, exactly as a pass does. Rerun the same command after an interruption: it reads the original post back and never posts twice; a second bind once the proof is published is refused. A different run id is refused.

Acceptance is unchanged: after inspection, add `"accept_sha"` to the same grant and run a normal pass. The pass reads the binding when the receipt is RECONCILE and its binding is published, revalidates the same run, and records INTEGRATING, ACCEPTED or RECONCILE in the binding. `--status` shows each binding beside its receipt.

## Build from the current destination

Use a dedicated main checkout. Before each pass fast-forward it with `git pull --ff-only origin main` from clean main, then invoke the script from that updated checkout. If main moves again before the pass claims, posts or launches anything, the dispatcher fast-forwards the clean `main` checkout and reruns the same command on the new code. It does this at most three times per command, counted in `ASTRID_DISPATCH_REFRESHES`; a value that is not a number, or is below 0, counts as none, with a warning. A pass that fast-forwarded the checkout itself ends with `controller` in its JSON, and in its pass record when it writes one, whether the pass completed or failed: `head` is the checkout it finished on and `refreshed` the number of its own fast-forwards. A scheduler that compares the checkout's HEAD before and after a pass takes that `head` as its next snapshot and continues: the change is the pass's own, made to origin main, never a mismatch to pause for. If main kept moving through all three refreshes, the pass claims nothing, exits 0 with `deferred: main kept moving across 3 controller refreshes, retry next pass` and keeps the last complete pass record; the next pass on a pulled checkout proceeds. A dirty, detached or diverged checkout is still refused, as is one named by `ASTRID_DEV_REPOSITORY`. The rerun carries the permit's SHA-256 and refuses a changed permit. The new code checks the brief hash again, so a brief changed on main refuses until the permit is renewed. Once a pass has resumed a proof or acceptance, a moved main instead defers new admissions to the next pass as a hold. Avoid changing the checkout underneath a running process. Use a separate clean controller per concurrent timer and the same state directory and base clones.

Records use the current astrid-dev main. Product work uses the recorded plan branch. A plan that records no plan branch, but whose Release and landing names its release's main branch, lands directly. Plan 124's record is "product release branches `release/17/main`". Its card starts `task/<plan>/<card>` from the current `release/<N>/main` tip in the repository the card and permit name, and proves on that task branch. The dispatcher merges nothing and never runs `task accept` for it. The orchestrator opens the card's own PR into `release/<N>/main` and closes it with `task close --pr`. A repository the plan's branch record reaches only "by pack PR" has no plan branch: its card starts `task/<plan>/<card>` from the plan's recorded pinned revision in an isolated checkout of that pack repository, and lands as a draft PR only — the dispatcher never merges it, pushes its default branch, or runs `task accept` for it. A pack repository the plan does not record that way, or records without a single pinned revision, is still refused. An astrid-dev records card is still refused. A card naming two product repositories runs as one holder over both when its grant names the second under [`also`](#a-card-spanning-two-repositories). The programmatic dispatcher checks the remote SHA before reserving, at launch, before push and against the tested head before reporting proof. For a reviewed pin add `"base_sha": "<40 hex characters>"` to that card’s grant. A changed pin requires a decision. Without a clean integration grant, a moving target during an attempt leaves a reconciliation receipt. Recover the branch, integrate against the current destination and retest. Never force-push over a sibling. Dependent work waits for accepted landing evidence. A card selected in the same batch cannot supply that evidence.

A pack repository has no `focused-proof.yml`. Record its proof venue once, and its cards prove on the repository's own PR checks instead: `"proof_venue": "pack-pr"` in the card's grant, or a Roles line in the lane brief that deploys the card, naming each repository in backticks:

```markdown
- **Pack-PR proof venue:** `Steerable-Motion` and `poms_packs`, each proving on its own PR checks.
```

`python3 scripts/astrid_dev.py check` fails (`pack-pr-dispatch`) when no **Pack-PR proof venue:** line under `## Roles` of the brief deploying a plan names in backticks each repository the plan routes by pack PR, when such a line writes a repository name outside backticks (a plain name such as `App` records no venue), or when a card the `task ready` reader offers names a pack repository its plan records no single pinned revision for. A line under another heading is not read.

After the worker pushes, the dispatcher opens one draft PR from `task/<plan>/<card>` to the repository's default branch, or finds the open draft PR at that exact head, and polls that head's check runs. Every check completed and passed (success, neutral or skipped) publishes READY-PROOF naming the PR. A failed, cancelled, timed-out or action-required check publishes one BLOCKED. A head with no check yet stays pending. The dispatcher never merges the PR. A card in a repository with neither `focused-proof.yml` nor a recorded venue is still refused as `missing focused proof workflow or repository access`, and so is a venue on a card that does not land by pack PR.

For dependencies across projects, verify the upstream landing is present on the consuming branch. The programmatic dispatcher checks known same-repository landing ancestry. A checked box alone cannot prove this. For cross-repository interfaces, record the accepted pins and verify the joined result separately.

## Integrate clean changes

Automate steps with one verifiable outcome. Escalate when choosing a version, changing scope or judging evidence. The orchestrator delegates this per card within its existing authority. No extra daemon, agent or merge queue is needed. Old permits keep their previous behavior.

1. To let a card follow its destination, grant `"integration": "clean"` before launch. Confirm `clean_refresh` in preflight. This authorizes one refresh and another hosted run if a sibling lands during editing or proof. A `base_sha` pin disables refresh. The destination must descend from the starting base. The merge must preserve the exact changes, modes and blob IDs relative to the new destination. A competing writer cannot be overwritten. Both sides are compared from the merge base: a path only the destination changed stays as the destination has it, and one both changed identically is already there; a path both changed differently refuses the integration.
2. On READY-PROOF, perform [the outcome, diff and evidence checks](../agent/shared/workstreams/close-task.md#steps). For an authorized single-product card with no outstanding claims or review gate, add `"accept_sha": "<full READY-PROOF head_sha>"` to that same grant after inspection. This approves that exact change and a clean forward merge with identical changes. Keep this field out of new worker grants. For example, the following is a completed card’s grant inside `cards`, with placeholders to replace.

   ```json
   {
     "repo": "banodoco/astrid-agent",
     "paths": ["src/example.py", "tests/test_example.py"],
     "claims_left": "none",
     "integration": "clean",
     "accept_sha": "<inspected 40-character proof SHA>"
   }
   ```

3. Use the same `--plan` or `--lane` with `--preflight`, then `--execute`. Each pass processes up to one approved proof per plan before selecting new authors, even with zero free author slots. It waits for the reservation on main. If the destination moved after inspection, the tool pushes a clean merge to the task branch. On `banodoco/astrid-agent`, the stock `focused-proof.yml` runs automatically on each `task/**` push. The worker and merge commits must each carry a single matching `Proof:` trailer. In PROVING, later passes look for one push run on that exact branch and SHA, then check its recorded ID. Other product routes keep the dispatch receipt. Never dispatch a replacement for a delayed listing. Green proof on the exact candidate goes through Otto’s `task accept`, including `--forward-merge` and `--forward-run` when needed. ACCEPTED includes the landing and closure PR. Confirm the progress PR lands, then retire the grant. Readiness is recomputed from Otto after integration. Explicit waits stay in force.
4. Read `integrations`, `holds`, `skipped` and `--status` at each check-in. Each entry of `skipped` is one refused card with its `reason` and, when a record causes the refusal, `fix`, the exact record to change; the pass also prints one `REFUSED <plan>/<card>` line per refused card to stderr, ready to post on the lane board. A stale INTEGRATING receipt can mean a push, dispatch or acceptance already happened. Reconcile with the remote and board before restarting. RECONCILE or BLOCKED gives the next owner and action. Check the original and forward SHAs and runs, reservation and closure branch. Resolve conflicting edits, red proof, a second move, or a stalled run with the orchestrator. Never mint a ruling from a green run.

Records refresh only on task branches. Keep their PRs in draft for inspection and follow [Land](../agent/shared/workstreams/land.md). Never set `accept_sha` for records, multi-repository work, a reviewed tree that must stay fixed or a decision reserved to another role. This mechanism cannot merge release branches or publish a release.

## Give one repair the next slot

Add `"first": "129/OCD-1"` at the permit’s top level to promote an already listed card. The normal order stays intact for other cards. Waiting replies keep precedence. Inspect `attention` if the repair cannot be admitted. To create a new repair use the [orchestrator procedure](../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). The permit never creates scope or closes a dependency.

The runner removes clean worktrees and local task refs after pushing. Recover dirty or unpushed work before removing its worktree. Keep shared clones and caches. Archive reconciled receipts outside the state directory when the board and task record agree. When a failure repeats across projects, link both examples in a single workflow issue and add a regression test.

## Grant every READY card

A lane whose orchestrator leaves `cards` empty stalls: every pass reports zero candidates while `python3 scripts/astrid_dev.py task ready <plan>` lists READY cards. A permit may grant every READY card itself. Add `"grant_ready": true` and the defaults each derived grant takes:

```json
"grant_ready": true,
"grant_defaults": {
  "claims_left": "independent inspection of the change and its hosted proof",
  "paths": {"astrid-agent": ["astrid/", "tests/"], "astrid-dev": ["plans/141-steerable-motion-extraction/"]}
}
```

Each pass, preflight and execution alike, grants every card the `task ready` reader admits (an `ADMIT` line) on the pass's plans: the lane brief's Dispatcher plans, or the one `--plan`. A derived grant names each repository the card's outcome and Scope name, in order: by its name or by a standard alias labelling paths (`Agent astrid/x.py`, `App `src/y.ts``; an alias in prose, such as `Dev evidence`, names none), counting a pack repository the plan records by pack PR (a link into its documents names none), or else, when they name none, the plan's one recorded repository. A card naming two repositories becomes a two-repository grant, the first as `repo` and each other under [`also`](#a-card-spanning-two-repositories), with that grant's guards. Each repository takes the paths the Scope cell names in it, read as `task landing-scope` reads a card's allowed paths (a link's target, a glob or a brace list names none), or else, when the row names none, the `paths` recorded for that repository by its short name; and the default `claims_left`. It is then prepared exactly as a hand-written grant: the card's class picks its route (N uses Muse while the free window fits, then DeepSeek Flash under the permit's `deepseek_ceiling` and `deepseek_reserve`; X and S use the permit's bindings), and every guard still applies per card. A card a guard refuses is skipped and the pass continues.

A card named in `cards` keeps its explicit grant unchanged. Use one for `retry_after`, `base_sha`, `integration` or `accept_sha`. A card whose latest receipt shows a spent delivery, a worker of that attempt having started, is never granted: it awaits review or reconciliation, and the pass names it in `attention` as not new work. A card whose row names no repository (its plan records several), one naming a pack-PR repository its plan records without a single pin, one the two-repository guards refuse (the records or pack-PR route beside another repository, a repository without its own labelled proof selectors), or one whose row names no path in a repository with no recorded `paths`, is skipped with that reason and the record to fix (the plan's `inputs.md` pin, or the permit's `grant_defaults.paths`) until it has an explicit grant. Cards whose Scope names disjoint paths run together; those that name none share their repository's default paths, so one such card reserves them at a time (grant explicit disjoint paths to run several of those together). Keep `grant_defaults` unchanged while a derived card's proof is pending: its receipt is bound to the derived grant like any other.

Preflight and execution print the derived grants under `auto_granted`, keyed by card:

```json
"auto_granted": {"141/EX-9": {"repo": "banodoco/astrid-agent", "paths": ["astrid/", "tests/"],
                              "claims_left": "independent inspection of the change and its hosted proof"}}
```

A malformed `grant_ready` or `grant_defaults` fails the pass before anything starts.

## Offline verification

```sh
PYTHONPATH=scripts python3 -m unittest test_task_dispatch test_task_dispatch_e2e test_dispatch_load test_dispatch_workers test_ember_runner test_dispatch_refresh test_dispatch_accept test_dispatch_proof test_dispatch_bind
```

The tests use disposable Git repositories, a simulated board and stub provider commands. A real provider run still requires a supervised canary after activation.
