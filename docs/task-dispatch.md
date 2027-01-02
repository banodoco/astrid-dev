# Dispatch one batch of task cards

Use `scripts/task_dispatch.py` from an astrid-dev checkout with [Otto installed](workflow-transitions.md). One process handles one pass and exits. Otto owns the cards, dependencies, reservations, reviews and closures. Local files describe the batch and record what happened. They never authorize a release.

## Inspect without starting

```sh
python3 scripts/task_dispatch.py --inspect --lane timeline-format
python3 scripts/task_dispatch.py --lane timeline-format
python3 scripts/task_dispatch.py --plan 102
python3 scripts/task_dispatch.py --status
```

On current main, `--inspect` shows local configuration, plans, go and next action. A **Paused** header on the release owning the brief overrides a running lane for both lane and plan admission. Inspect reports standby. Preview, preflight and execution return a hold. Check narrower restrictions, host and scheduler separately. Empty local state cannot prove inactivity.

**Preview starts zero workers and verifies no authority.** Running lanes read live boards. `ADMIT` shows possibilities. Read `preview.handoffs` for the shortlist. For [managed projects](#managed-projects), N uses DeepSeek and the supervising parent takes X and S. Otherwise follow the lane's approved routes. Compare `--status` and boards before retrying. Reconcile existing holders. For unclaimed work, name who will preflight or report the blocker and next check.

**One unreadable plan never halts the lane.** A plan whose board or context cannot be read (for example, no board issue yet) is named in the pass's lines, `attention` and stderr as `SKIPPED [<plan>] plan not read, the rest of lane … continues: <reason>`. Every other plan keeps dispatching. A lane with no readable plan still refuses and lists each reason.

Only running lanes with a named dispatcher and a standalone `- **Programmatic dispatch:** on` line in Roles get candidates. Otherwise, leave Otto suggestions to the existing dispatcher. A plan with no lane of its own, such as Plan 124, is dispatched by the one lane brief whose Dispatcher line lists it, as Otto grants that session the dispatcher role. `--plan`, preflight, execution, proof and acceptance then use that lane, brief and orchestrator. If two lane briefs list the plan, every step refuses as ambiguous. Read `attention` for reviews, waits and checks, `lines` for holds, replies and capacity. Plan filters preserve sibling reservations and resumes. Lane and pass limits span providers. Reviewers, resumes and multi-repository writers require separate handling.

## Prepare a supervised first pass

For [managed projects](#managed-projects), use the profile's model checks and `Authority spend` ceiling in steps 3 and 4.

1. Confirm the owner go, [session authority](../agent/shared/workstreams/start-session.md), active plans, named dispatcher, open boards and any explicit ACTIVATE after a restart. Confirm that the card, target, tests, budget and proof venue still match the approved scope. The operator verifies the activation reference. The program checks its presence and the recorded lane state.
2. Use a dedicated Linux or macOS worker host with Git identity, authenticated `gh`, push access and a clean astrid-dev checkout at current main. Refresh that checkout between passes. Make records, brief and other controller edits in a linked `git worktree` (`git worktree add ../<name> -b <branch> origin/main`), never in this checkout: a pass whose HEAD is on a branch or whose tree is dirty cannot read `current()`, so a pass with an acceptance pending holds new admissions for that tick (`new admissions wait for the next pass: run in a clean astrid-dev checkout at the current main SHA`, 30 Dec 2026). Keep a separate full clone per target under `~/ember/base/<repository>` or `--base-dir`. Use a single host and shared `--state-dir` for all overlapping lanes. The default is `~/.local/state/astrid-dispatch`. A local lock cannot serialize two machines.
3. Check each provider independently. N requires `Ember: on`, Muse Ember Standard with Contributor mode off, and an approved environment or explicitly confirmed `--muse-cli-login`. The programmatic dispatcher checks the full granted worker timeout at preparation and start, with a minimum 45-minute buffer before the [free window](../agent/shared/run-contract.md#muse-ember-route-for-n) ends. Once the window no longer fits, new N starts use the DeepSeek Flash route instead (below); that owner-ruled switch is the only automatic substitution. For X and S follow the brief’s [explicit route bindings](#bind-x-and-s-per-route) first. Only the shared Astra defaults require high and xhigh respectively. Confirm both in `codex debug models` for CLI workers or use the [native parent handoff](#use-native-codex-subagents). A model listing cannot establish quota or sign-in. Keep credentials out of the brief, receipts and logs.
4. Approve the lane's assignment once. The lane brief carries the assignment as `Authority` bullets: generation, release, board, dispatcher, principal (the `ec2:<instance id>` host that may run it), session, activation, repositories, route bindings, spend ceilings, actions and named multi-repository exceptions. `python3 scripts/task_dispatch.py --lane "$LANE" --authority` prints the assignment and its digest; add `--live` to verify it as a pass would. The authorized issuer (`peteromallet`) posts one RULING on the release's authority board, `authority: approve` with the lane, generation and that `envelope_sha256`, and the brief's `Authority approval` bullet links it. Changing any plan, cap, route, repository, ceiling or action changes the digest, so an approval that names only that digest covers no other assignment; editing other prose never does. To avoid re-approving every narrowing, the issuer may instead approve a [maximum](#approve-a-maximum-once). No file is saved on any host: every pass derives its grant from the approved brief on main. The grant needs no expiry, since each protected effect (queue to claim, ACK to spawn, worker to push, board writes) re-reads main, the board and this host's identity, and stops at once when the lane is paused, stopped, superseded or moved to another host. Unchanged rights stay valid for as long as the approval stands.

Cards are granted from `task ready`: every pass derives one grant per READY card on the lane's plans, confined to the assignment's repositories, as described in [Grant every READY card](#grant-every-ready-card). Forecast literal repository-relative files or directories in each card's Scope. Omitted or empty paths, or a bare top-level directory such as `astrid/`, reserve the whole repository for one writer and idle every other plan there, so a new start with one is refused (`the grant reserves the whole repository`). Declare any proof still owed after hosted tests in the card's `Claims left`. A card that already had a holder needs a [single-use approval](#retry-a-released-attempt).

Use repository-relative filenames from each card's Scope, including the tests the author may edit. Expand shorthand such as `shared/verify.py` to its full path. Copying a package directory and `tests/` into every grant serializes the whole batch. Keep shared files in both grants so their writers take turns. If the files are unknown, keep the broader reservation.

A plan can record those lists once in [file-reservations.json](../plans/107-h3-passes/file-reservations.json). The repository and directory list must exactly match the card's derived grant. For an unclaimed first start in one repository, each listed card reserves only the literal descendants it names. Update the lists when Scope or proof files change. Unlisted cards, empty grants, retries, retained tips and existing holders keep their reservations. Removing the table restores the derived defaults for future starts.

The worker and reviewer use the same forecast. A supporting change outside it remains advisory. Preflight and new receipts show the smaller list under `reservation_paths` and preserve the original `paths` for proof. Subsequent passes read a holder's saved forecast even if the table changes.

Preflight reports the effective `paths` for every prepared repository. For each skipped writer, `reservation_conflicts` names the first conflicting repository, holder, status and pair of paths. A null path means the entire repository. `PREPARED` identifies an earlier selection in this pass. Only a worker receipt or acknowledgement proves a start. Check the same details in the last execution record or its `REFUSED` line. Narrow only unstarted grants between passes under the admission lock. Preserve the grant bound to an existing attempt through proof and acceptance.

Set `STATE` to the approved shared state directory. Only after authorization, preflight the lane,

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --preflight
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --execute --limit 1 --detach
```

**Workers must outlive your turn: always pass `--detach` to execute passes and `glm_runner run`.** A pass runs its workers in its own process tree, and a harness that ends a tool call kills that tree: workers, controller and receipts together. `--detach` starts the pass in a session of its own and returns at once with exit 0 and one JSON line, `{"detached": true, "pid": <pass>, "log": <file under the state directory>}`. The pass then runs exactly as a foreground one: admission lock, claims, receipts and workers. The launcher's exit code carries no result: read the pass record (`--status`, `passes`) once the pass ends and its log for everything it printed. A detached pass adds itself to its pass record when it is admitted, and `--status` lists each such pass under `detached` with its scope and `state`. The record keeps the last complete result meanwhile, and a later pass on the same scope keeps the entries of the detached passes that still run. `alive` means it still runs. `gone` means it ended without writing a result: read its log. The next pass on that scope reconciles its receipts as [Recover a dead runner](#recover-a-dead-runner) says, and its entry goes with that pass's result. `unknown` names a pass on another host, or one this host cannot read: nothing of it is judged here. A detached pass is no tracked background task and does not keep a session awake: keep a heartbeat wake armed while one runs.

Preflight creates local state as needed, takes the admission lock and may fast-forward a clean dedicated main. It never claims, posts or runs a model. An empty queue still verifies the lane's authority. Verify the intended candidate and target. A READY card whose latest receipt in the state directory shows a spent delivery, any receipt but one that only claimed it (a holder since released or expired unstarted), is not new work: the derived grant never takes it, and `attention` names it `spent delivery awaiting review/reconcile: not new work`. Reconcile that receipt; only a single-use approval takes the card. Execution reserves through Otto, pushes a progress branch with the changed task records, opens its PR, verifies the holder and acknowledges the base before launch. The runner gives each author a new worktree and reports differences from the forecast across all outgoing commits. Worktrees isolate edits. They do not sandbox a process with host access. Use a dedicated host for unattended Muse execution.

A product card needs explicit focused test selectors on the row and a supported hosted workflow. A records card needs a draft PR against main and the documentation checks on that PR. The runner reports the exact tested head and preserves the outstanding claims. Joined builds, visual acceptance, installed behavior, live data and independent review need their own evidence. The parent must check the actual evidence before accepting anything.

## Approve a maximum once

An approval that names only `envelope_sha256` covers exactly the assignment that digest hashes, so narrowing a cap, a ceiling or the plans would need a new approval. The issuer may approve a **maximum** instead: the `authority: approve` RULING carries `maximum`, the assignment document printed by `--authority` (`assignment.document`) as one line of JSON, and `envelope_sha256` is that document's digest. The brief's own assignment then runs under the same RULING for as long as every right in it is mechanically within the maximum, and its own digest is only the execution fingerprint that a pass, its queued work and its receipts bind. Editing the brief within the maximum fences passes admitted on the old assignment (`changed`) and nothing else.

Within the maximum, with no new approval: a lower cap, ceiling or per-tick limit; fewer or reordered plans, repositories, actions and named cards; a route left `pending`; a narrower `N` provider set; and any binding the issuer listed for a route (write the route's value as a list of bindings in `maximum`). Outside it, and refused at admission and at every effect with the excess named: another release, board, lane, dispatcher, session, principal or generation; a repository, plan, action, card, route binding, model, effort or provider the maximum does not state; a ceiling or route the maximum left `pending` or did not state; another ledger; paid GPU or publication; a raised cap; ember or `safe_retry` it did not approve. A `$0` choice is no proof of any of these. Anything the check cannot compare is excess. A stop, a hold, a pause and a handover are enforced as before.

An approval given before maximums existed names only a digest and keeps covering exactly that assignment. To use a maximum, post a new approval whose `maximum` is the assignment as it stands, or wider.

## Stop, supersede or transfer a lane

A lane's authority lives on the board, never in a file. The approval RULING, the brief on main and this host's identity are the only inputs, and every pass and every protected effect reads them live.

- **Stop.** The issuer posts a RULING with `authority: stop`, `lane` and `epoch` (the generation it stops and every earlier one); add `plan` to stop one plan only. The next check refuses, so no further claim, ACK, spawn, push or board write happens for the lane. Each pass keeps what it saw in a local, monotonic ledger at `$STATE/authority/<lane>.stops.json`, so deleting the stop comment later lifts nothing. A stop is lifted only by a new approved generation. A stop comment deleted before any pass on this host saw it cannot be recovered locally, so verify it with `--authority --live`.
- **Supersede.** Raise `Authority generation` in the brief, land it on main and post an approval for the new digest. A pass admitted under the old generation, or a native offer taken under it, refuses at its next check with `superseded`.
- **Transfer.** Change `Authority principal` to the new host's `ec2:<instance id>` the same way. The old host's next check refuses, because the instance identity is read from the AWS-signed instance identity document (RSA-2048, verified offline with the bundled certificates and the host's `openssl`), never from argv, the hostname or a message.
- **Pause.** A **Paused** release header stops every lane of the release without any ruling.

A plan stop is carried to every effect on that plan's cards: admission refuses them, each job of a batch is judged on its own plan before its own claim, and a native take or relay refuses a stopped plan's offer. The lane's other plans go on. The assignment's `Authority actions` are enforced where the dispatcher acts: `reap` before reaping a pass, `claim` and `reserve` before a batch's reservations, `relay` before a native take, and `spawn`, `push`, `pr` and `proof` together before a worker runs (the guard cannot tell them apart, so omitting one stops workers). A new card runs only on what the assignment approved: X and S need an approved native binding exactly as resolved (a managed profile or routing file never widens it), N only the approved provider kinds, an explicit grant's `also` repositories the lane's own, and the first paid pass of a named `Authority spend` ledger records where that ledger lives (`ASTRID_SPEND_REGISTRY`, default `~/.local/state/astrid-spend`), so a second state directory cannot start a second ceiling. A single-use ruling is spent when a receipt records it, and the receipt keeps every ruling it consumed (a retry's, then an acceptance's); spent rulings leave before two live ones are judged competing. The plan stop and a withdrawn ruling are judged again where each reservation is written, for that card alone: a refused card is dropped and its siblings go on, while a lane-wide stop or a write whose outcome is unknown stops the batch.

A fresh pass reads what an attempt left freely but writes on it only as far as the live assignment permits: resuming a saved native result needs `push` and `proof`, a pending proof needs `proof` (and `pr` for a pack PR), and an acceptance needs `push` and `proof` for its forward merge and `push` and `pr` for the acceptance itself, on repositories the assignment still holds. A refusal writes nothing and leaves the receipt as it is. The forward merge of a green proof on a moved destination is the one push a resumed proof makes, so `push` is checked inside it and an unchanged base is polled without it; `--bind-proof` and the reviewed-delivery binding each publish a READY-PROOF, so each needs `proof`. Repository identity is the folded `owner/name` (the resolved target `banodoco/steerable-motion` is the signed `banodoco/Steerable-Motion`), while every list keeps the spelling it was signed with. A short `{"retry_after": holder}`, `{"holder": holder}` or `{"reconcile_recovery": ...}` ruling clears a spent delivery only for the very holder it names. An acceptance records the ruling it spends, and the grant it acts under, in the same write that moves the receipt (in the binding sidecar for a bound receipt, whose own bytes never change), so a forward merge still proving is finished by the next tick from that record and no ruling is admitted twice. That finishing is bound to its own recorded grant and spent ids: a different ruling for the same card is a new admission, never spent by it, substituted for it or consulted by its live checks, while stops, scope and actions are still enforced. An acceptance cut short (`INTEGRATING`) is never continued automatically: it waits for a readback. A child repository's refused forward push stops the whole holder's pass with its receipt untouched, rather than counting the unchanged child as green.

Stopping does not kill a worker or undo a write already in flight. Check queued turns and retained work before releasing a reservation.

Old cron lines that pass a path, `--execute /path/to/permit.json` or `--preflight /path`, keep working: the flag is a mode and the path is never opened, logged or used for rights. Remove the path and the old renew, custody and permit-file scripts when convenient. An offer or receipt minted under a permit file is kept in RECONCILE with an explicit message and never adopted; keep its worktree and receipt, then relaunch the card under a single-use approval.

A narrow, one-off grant for a single card (a retry, an acceptance) is a **single-use approval**: a RULING by the issuer with `authority: once`, the `lane`, the `generation`, the `card` (`<plan>/<card>`) and `grant` (a JSON object limited to the retry and acceptance fields below). It applies only to its generation and card, is read from the unedited comment, and is consumed when a receipt records its comment id. Two competing approvals for one card grant nothing.


## Use native Codex subagents

Use this route when a trusted Codex parent with permission to delegate is active on the worker host. The parent checks its available models, efforts and free subagent slots before reserving. Python cannot launch chat subagents or verify the model the parent actually used. Do not schedule this pass unattended.

Bind X and S as `native:MODEL@EFFORT` in the `Authority routes` bullet. Ordinary timer passes then skip X and S. The parent's `--native-astra` pass selects only X and S. Both share the same state directory, task reservations and capacity. Reserve a slot for a due independent review before taking more authors.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --native-astra "$MODEL" --preflight
python3 scripts/task_dispatch.py --lane "$LANE" --native-astra "$MODEL" --execute --limit 1 --detach
```

**Announce the consumer before reserving.** A native card is reserved only while a fresh, eligible consumer can take it inside the take window. Announce the supervising session once with `--supervise`, and refresh it on each wake:

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --supervise "$MODEL" --agent "$NAME" --next-wake "$MINUTES" --state-dir "$STATE"
```

A consumer is eligible when its process is still running, it serves this lane, it runs the assigned model (or `*` for a supervising parent that runs whatever the lane's bindings name), it is not already busy with another holder, and its next wake falls inside the window. With none eligible the pass refuses the card with the reason and the next responsible actor — `REFUSED <plan>/<card>: ... Fix: ...` — and claims nothing. A pass never starts a competing scheduler: it waits for a consumer to announce itself.

Started with `--detach`, the second process outlives your turn and waits through the handoff. Take each waiting handoff as soon as `--status` lists it: in this turn, or at the next wake after a turn ends. Use its `--state-dir` in a second terminal on that host. Act immediately on a RUNNING receipt with a prompt. The default 45 minutes covers the author and local tests. [Hosted product proof](#follow-hosted-product-proof) has its own clock.

```sh
python3 scripts/task_dispatch.py --status
python3 scripts/task_dispatch.py --take-native "$HOLDER" --agent "$NAME" --native-model "$MODEL"
python3 scripts/task_dispatch.py --reply-native "$HOLDER" --agent "$NAME" --native-attempt "$ATTEMPT" \
  --native-model "$MODEL" < "$FINAL_MESSAGE"
```

`--status` reports each native handoff under `native.handoffs` with what its own evidence proves, kept apart: the existing holder, the minutes waited, the actual take deadline, when it was taken, the claimed model, the observed model (`--native-model`), the first real output, the latest checkpoint and the terminal response. Its `state` is `waiting` (published, no take, inside the deadline), `taken` (a named author has it and has shown output), `replied` (the author delivered its final message), `failed` (a matching terminal result could not supply a successful reply), `timed-out` (the deadline passed with no take — re-notify the supervisor) or `unverified` (taken, with no reply and no output: check the retained workspace and any late reply before another writer). A reservation, an ACK and a wake each prove different things, and none proves the model that ran; a quiet parent, a futex or absent child processes never turns elapsed time into permission to reassign.

1. Choose a fresh short agent name. Take the prompt once. If already taken, check the existing agent with the original parent.
2. Between take and reply, use the parent’s native subagent tool with a fresh context, that name, the returned model and effort. Send the exact instructions and absolute worktree path. Confirm the base. The agent works within the authorized outcome and repository, respects explicit exclusions, runs the checks and leaves Git metadata alone.
3. Save `native_attempt` from the exact take as `ATTEMPT`. Use that value when relaying the agent's final message verbatim through stdin. Each repository handoff returns its own ID, even under the same holder. A handoff already in flight from an earlier dispatcher may have no ID and keeps its original reply command. Success requires one `COMMIT <file>` line per changed file, optionally one `WHY <reason>` line for supporting edits, then `Proof: <selectors>`. A failure report cannot authorize a commit. Submission only acknowledges delivery. Read the original process result and the board for proof. On a missing response or interrupted handoff preserve the worktree and reconcile before replacing the worker.

**A relay for a process-run author.** When the author is one the host can run itself (a `glm_runner.py` attempt, an `omp` worker), use `--relay-native` with `--detach` instead of a take turn and a reply turn. It takes the handoff, runs `--author` with `{prompt}`, `{worktree}`, `{holder}` and `{final}` filled from it, and checks the author's process exit before publishing its final message. A successful process can supply its `{final}` file or stdout. A nonzero exit or empty success records a terminal failure and keeps the worktree for reconciliation. The reply file is published only on success. One detached process then owns take, author and reply, so a turn that ends before the author returns cannot strand a finished result (`#6437` item 3; TOOL-FAULT `RM#22/8140468166`). Its `--status` entry stops reading as waiting as soon as the relay takes it. The author runs in the worktree, so a relative argument that names a file of the astrid-dev checkout — the `scripts/glm_runner.py` above — is resolved against that checkout; an absolute command and a relative path only the worktree holds are passed through unchanged.

```sh
python3 scripts/task_dispatch.py --relay-native "$HOLDER" --agent "$NAME" --native-model "$MODEL" --detach --author "python3 scripts/glm_runner.py run --worktree {worktree} --prompt-file {prompt} --output {final} --ledger $LEDGER --ceiling $CEILING --label $HOLDER"
```

The relay keeps the author's own output beside the prompt as it runs, so a later reader sees it working rather than inferring progress from elapsed time or from a process table.

For **reviews**, follow [the review workstream](../agent/roles/manager/review.md). Start an eligible round against exact ranges, then launch a fresh read-only Astra that authored none of the work. Relay its verdict through the authorized review transition once. Never send a reviewer through the author handoff. If capacity runs out, keep the review stop and let independent work proceed.

### Immediate pickup on a supervised host

A scheduled pickup can miss a prompt completely. With pickup at 16:38 and 16:53, a prompt published at 16:40:45 expires at 16:50:45. On a host that can run its own approved X/S author, have the native parent start the relay as soon as the prompt is ready. Keep the existing consumer announcement and the same assignment, models, state directory and limits.

For example, on Steerable Motion, use the existing host-owned Bash wrapper. Add these options to the native parent’s scheduled invocation. Check them with the same command using `--preflight` in place of `--execute --detach` first.

```sh
python3 scripts/task_dispatch.py --lane steerable-motion --native-parent \
  --native-relay-agent sm-native-relay \
  --native-relay-wrapper "$HOME/.local/state/astrid-dispatch/sm-relay-author.sh" \
  --limit 1 --execute --detach
```

The wrapper receives five arguments in order, the bound model, prompt file, worktree, holder and final message file. Use an absolute path to a trusted script outside worker control. The agent must be the announced consumer for this lane and model. This mode takes one card per pass. The parent starts the relay after releasing admission. A backup timer can race it safely because only one process can take the prompt. Leave the keeper and fallback active. Separate review and manual handoff routes continue to work as before.

Look for the take and the reply in `--status`. A launch alone proves neither. If the relay fails, check `pickup.log` beside the prompt and reconcile the existing attempt before another start. To revert to scheduled pickup, remove both options from future runs and keep the original pass alive to receive any pending reply.

### Recover a late native result

New process relays on the same state directory save the exit and bounded reply under a private per-attempt ID before checking whether the publishing pass survived. No extra timer or flag is needed. Verify `native.result_protocol=1` in `--status` and `native_result_protocol=1` in the scheduled pass record. In `native.handoffs[].outcome`, `saved` means a result exists, `delivered` means the waiting pass had an answer available, and `consumed` means a reader claimed it. Only a proof receipt establishes transfer. Match `native_offer.id` to `native_result_id` there. A later reader also records `resumed_native`.

When a publisher dies after a take, keep the worktree and reservation. The next authorized native parent can continue a successful single-repository X/S reply with explicit file and proof instructions after verifying both processes have exited, the original reservation, assignment, charge, unchanged files, base and remote branch. It uses the normal proof and review gates. A lost push response is checked against the exact recorded head. Never launch another writer to test recovery.

For missing or invalid replies, changed authority, uncertain spend, special proof, retries or multiple repositories, inspect the original attempt before taking action. Check `native_recovery` on the pass for the responsible orchestrator, observed outcome and other cards refused on its reservation. Follow the retained receipt and stale reservations in Pulse, name the affected cards and escalate unresolved custody to the Lead. Keep older handoffs under supervision. Never paste private author output into a board post.

## Managed projects

For new managed projects, record `- **Managed profile:** modal-v1` in the lane's Roles in place of the Ember switch. Keep the approved dispatcher, programmatic dispatch setting and shared limits. The profile does not activate a lane. A marked lane rejects an assignment without the profile. Existing assignments stay on their recorded routes.

Use the [supervised first pass](#prepare-a-supervised-first-pass) with the following changes. Record the profile on the brief's `Managed profile` line. Set `deepseek_ceiling` in `Authority spend` to the approved USD amount for N and optionally set `deepseek_reserve`. Retain the brief hash, activation, expiry and card grants. Omit `routes` to use these bindings. Explicit entries must match them exactly.

| Route | Requested model and effort | Transport |
| --- | --- | --- |
| N | `deepseek-ai/DeepSeek-V4.1-1216` on `modal-deepseek-nf`, `default` | `cli` via OMP and Modal |
| X | `aws/us.anthropic.claude-sonnet-5-5` on `aws`, `default` | `native` via the supervising parent |
| S | `gcp/google/gemini-4-neon` on `gcp`, `high` | `native` via the supervising parent |
| review | `aws/us.openai.gpt-6.3-astra` on `aws`, `high` | `native` via the supervising parent |

Preflight the ordinary pass for N and the `--native-parent` pass for X and S using the same assignment and state. N requires the [Modal setup and ledger](glm-runner.md) even during a free Ember window. Verify the deployment accepts the exact versioned ID. Missing or conflicting OMP model evidence blocks the result. A preflight, ACK or waiting handoff records a request. None proves a provider ran.

Announce the supervising parent as the lane's consumer (`--supervise "*"`) before the pass reserves any X, S or review card, and refresh it on each wake. The parent runs whatever model the lane's bindings name, so `*` is the honest announcement; a named model refuses any card bound to another.

For X, take the handoff and have the supervising parent run the author on the bound `aws/us.anthropic.claude-sonnet-5-5` at its recorded effort through OMP. For S, take the handoff and start a fresh native `gcp/google/gemini-4-neon` author. Verify the returned model and identity before relaying the final reply. Hold any mismatch.

X and S retain hard decisions, integration and proof. Delegate most separable work to the versioned N model through the supervising parent, using `glm_runner.py run --route deepseek-flash --model deepseek-ai/DeepSeek-V4.1-1216` with the approved ledger and one bounded assignment per helper. Keep disjoint scope under the existing holder and budget. Record parent and child IDs, observed models and proof privately. Stop on missing authority or capacity. Never substitute another model.

Every review requires a fresh independent read-only `aws/us.openai.gpt-6.3-astra` at `high` effort, including R and RS rows marked N for evidence. The report's `review` field never grants a launch. Use the [review procedure](../agent/roles/manager/review.md) and its separate authorization.

## DeepSeek Flash after the Ember free window

When the Muse Ember free window no longer fits a new `N` card's full granted runtime (the window ends 16 Dec 2026 07:59 UTC; with the minimum 45-minute budget the last Muse start is 07:14 UTC), the dispatcher prepares that card on DeepSeek V4.1 1216 instead of refusing it (owner, 16 Dec 2026). Only cards whose route already allows a Muse/Ember-class worker (`N` admitted as `EMBER`) switch; a card bound to another route is unchanged, and a running Muse attempt is never switched. The preset is `scripts/glm_runner.py --route deepseek-flash`: the [catalog](../env/codex/modal-models.json) DeepSeek endpoint and the shared key (`MODAL_PROXY_TOKEN`, by name only), with the ledger reserve, ceiling and uncertain-charge hold applied before launch. The assignment's `Authority spend` must set `deepseek_ceiling` (USD; optional `deepseek_reserve`, default USD 10); without a ceiling, without the catalog endpoint or `MODAL_PROXY_TOKEN`, or with a non-finite ceiling or reserve, preparation fails closed with a clear message and nothing is spent. The host needs `omp` on PATH. DeepSeek's price is provisional at the GLM rate until the provider's bill records the real one. See [the GLM runner](glm-runner.md).

## Bind X and S per route

Use this when a lane binds X or S to a model other than Astra. Examples are GLM through a private Codex provider, or a fresh Claude subagent run by the supervising parent. Bind each route in the `Authority routes` bullet as `native:MODEL@EFFORT` (or `glm` for X), with placeholders replaced. A bound route ignores `astra` and `astra_transport`. Unbound routes keep the shared Astra binding, and `astra_transport` may also be a map such as `{"X": "cli", "S": "native"}`.

```json
"routes": {
  "X": {"transport": "cli", "model": "<exact X model ID>", "effort": "<effort>",
        "codex_config": "<absolute path to a private config.toml>", "key_env": "<KEY VARIABLE NAME>"},
  "S": {"transport": "native", "model": "<exact S model ID>", "effort": "<effort>"}
}
```

- **cli.** Ordinary passes run `codex exec` with that model and effort and a private `CODEX_HOME` holding a copy of `codex_config`. Use the same config as the [Codex unit runner](../agent/shared/workstreams/codex-in-claude-cloud.md#running-release-17-x-units-under-keep-alive). The config must be `chmod 600` and select a provider with a `base_url` whose `env_key` equals `key_env`. It must hold no credential. The worker gets that one variable by name from the dispatcher's environment, and its shell commands see only an allowlist without it. The key never enters argv, the brief, receipts or posts. `codex debug models` cannot list a private provider's model, so it is not checked. Preflight checks the config and that the variable is set.
- **native.** Only the supervising parent's `--native-parent` pass takes these cards. Each becomes a RUNNING receipt with a prompt. `--status`, `--inspect` and preview list it under `waiting_native` until an agent takes it, with `waiting_since`, `age_minutes` and `overdue`, which turns true after five minutes. An unclaimed handoff has at most ten minutes, or less if its dispatch deadline comes first. The clock for the author’s work starts when the handoff is taken. Its ACK names `chat: parent-native:<holder>`, the model and the effort. Python cannot verify the model, so the parent starts a fresh author with exactly that binding and records its agent ID. Take, launch and reply exactly as for [native Codex subagents](#use-native-codex-subagents), giving the author the instructions and the absolute worktree path, or run the whole relay in one detached process with `--relay-native "$HOLDER" --agent "$NAME" --author "<command>" --detach`.

```sh
python3 scripts/task_dispatch.py --lane "$LANE" --native-parent --preflight
python3 scripts/task_dispatch.py --lane "$LANE" --native-parent --execute --limit 1 --detach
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
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --preflight
python3 scripts/task_dispatch.py --lane "$LANE" --state-dir "$STATE" --native-parent --preflight
```

1. **Start the passes.** Run the ordinary pass (N and cli X) and the `--native-parent` pass (native S) separately, each with `--execute` and no `--limit`, so each dispatches every eligible card (the supervised first pass above used `--limit 1`). Start each with `--detach`: the command returns at once and the pass runs on in a session of its own, so the end of a tool call cannot kill its workers. A detached pass is no tracked background task and does not keep the session awake: keep the heartbeat armed while a detached pass or runner works, and read `--status` at each wake for the pass's result and for waiting handoffs.
2. **Take each waiting handoff.** The orchestrator takes every `waiting_native` entry in `--status` at once with `--take-native "$HOLDER" --agent "$NAME"`. It keeps a background watch on `--status` for as long as a `--native-parent` pass runs, so that a new handoff is taken within minutes, not at the next wake. Run the author on the bound model with the returned instructions and worktree. Then relay its final message with `--reply-native "$HOLDER" --agent "$NAME" --native-attempt "$ATTEMPT" < "$FINAL_MESSAGE"`, using the `native_attempt` returned by that take. An entry with `overdue: true` needs immediate attention. At five minutes the Lead checks the parent and its last observation. At ten minutes an untaken handoff goes to `RECONCILE`. Check the original holder, retained workspace, actual worker state and any returned result before recovery. Never launch a replacement on a timeout alone.

## Parent check every 30 minutes

Use the brief’s approved cadence when it overrides this default. For a 15-minute parent see [Deploy native Astra subagents](../agent/roles/dispatcher/native-astra.md).

Once activated, a scheduler can repeat the command per lane at staggered intervals within the brief. Workers must outlive your turn: always pass `--detach` to execute passes and `glm_runner run`, so that each pass a scheduler starts survives the end of the tool call that started it. The supervised first pass starts one card (`--limit 1`); a timer or repeat pass omits `--limit` and dispatches every eligible card the lane's assignment admits (Release 18 lanes state no cap, owner, 16 Dec 2026). `--limit N` still bounds a pass to N starts when an operator wants a smaller batch. The shared Ember provider limit (150 requests a minute, [run contract](../agent/shared/run-contract.md#muse-ember-route-for-n)) still applies across lanes; this dispatcher does not pace starts against it, so a provider refusal surfaces as a failed start for the orchestrator to route, not as a queued retry. Stopping the timer prevents new wakes. To revoke outstanding authority, post a stop RULING and check queued turns and existing holders. No timer is installed by the script. A card the pass cannot prepare, for example one whose repository has no focused proof workflow, is listed under `skipped` with its exact reason, and the other cards still start. These are the pass's exit codes, in its pass record (`exit`) and its log: 0 means the pass completed or there was no work, skipped cards included, 1 a hold or failed result, and 2 an error. A `--detach` launcher exits 0 as soon as it has started the pass. Monitor the scheduler too. A dead host cannot report its own outage.

A lane never pauses or disables its scheduled check-in — the parent wake and the dispatcher automation under it. Only the owner or the Lead does. Whatever happens at a wake, the lane reports it and goes back to its scheduled check-in: a refused card is skipped and the rest dispatch, and an empty queue, a missed or unevidenced tick, a brief-hash change or a failed pass is recorded in the next report. On a pass-level failure — authority refused (stopped, superseded or wrong host), wrong session, release Paused, state or lock corruption, or an unsafe route — the lane starts nothing on that route, posts TOOL-FAULT or REQUEST to the Lead once, and rechecks at every wake until it clears (Lead, 16 Dec 2026).

A claim opens no PR: its RESERVATION post on the plan board is the claim, and `task ready --held`, admission and acceptance all read it. A progress PR is a record, never a gate, and only a delivery that must land a record on `main` opens one — an acceptance and its closure. When the worker host's `gh` refuses outright to list the lane's open progress PRs, or to create one by both of its routes — the REST call, then `gh pr create`, which a broker-auth host serves where it declines write `gh api` — a call its `gh` shim does not serve (exit 4), a GitHub App without pull-request write (HTTP 403, "Resource not accessible by integration") — the pass still pushes the progress branch and launches its workers. Its report (`progress`) and each card's receipt then carry `PR to open: <repository> <branch> -> <base>` in place of the PR URL, and its stderr names each refused `gh` call with the last lines of its stderr. A refused listing creates no PR, since one may already be open. The branch such a pass pushed is kept in the lane's state directory and reused by later passes that are refused again for as long as it is on `origin`, merges cleanly into `main` and still holds records of its own that have not landed — by squash commit on `main`, or as a pull request GitHub has closed for its head — so repeated refusals leave one branch and one PR to open. A pack-PR card whose draft PR GitHub refused to create stays proof pending with the same `pr_to_open` line in its receipt and in the pass's `proofs`; the line names the pushed head the draft must be at, so open the draft against the recorded base and the next pass polls its checks. A records card whose draft proof PR was refused publishes a BLOCKED carrying the same line: its task branch is pushed, so open the draft against `main` before its holder resumes. Any other failed `gh` call — an HTTP 5xx answer or a timeout, which may have created a PR — a refused claim or a failed push still stops the pass. A reason that records a failed `gh` or `git` call names its program, exit code, argv and the last lines of its stderr, with tokens and a URL's credentials removed.

Follow the [orchestrator’s programmatic check-in](../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). The scheduler must preserve stdout, exit codes and its own last-run time. A controller refresh that keeps moving can still defer to the next pass. Check the log for deferrals even when the last completed pass was green.

### Schedule a pass that never disables itself

Start each scheduled tick through `scripts/dispatch_once.py --lane "$LANE" --state-dir "$STATE" -- <task_dispatch arguments>`. It holds one launch lock per lane, so a tick that finds the previous one still running is skipped, not failed. It returns the dispatcher's own exit status and keeps the count of consecutive failures in `$STATE/aux/$LANE.tick-failures.json` (written whole or not at all, outside the receipts the dispatcher scans), cleared by the next pass that succeeds. Run it in the foreground, as it does by default: with `--detach` the dispatcher returns 0 as soon as the pass is started, so the launcher leaves the count alone and the finished pass record (`--status`) is the evidence. It never disables a timer: the safety checks stay in the dispatcher, which still refuses on a dirty or stale controller, a stopped or changed assignment and a stale generation. A host launcher that disables its own schedule after two failed passes costs the lane every tick until someone notices (`#4869`, 30 Dec 2026); replace it with this one. Only the owner or the Lead turns a schedule off.

A pass reads a board's comments incrementally (#4932): after one whole walk, each later guard reads only comments updated since the newest one seen and merges them by id, so a 1,253-comment board costs one short page instead of thirteen. The saved walk lives in the host's GitHub read cache. A missing or unreadable save, one older than ten minutes, a failed read, or a result that disagrees with the board's own comment count walks the board whole, and a board with no comment count is always walked whole. A reservation or RELEASE is custody, so an incremental result is trusted only when the board's current last page equals its merged tail, which also exposes a comment deleted after the count was read. A whole walk reads the last page first, so a delete on one page and an append that cancel in the count cannot hide a comment that moved between pages; it is read again once if the board moved, and refused as incomplete if it still disagrees with the count. A cache file that is not a saved walk is ignored. `ASTRID_GH_CACHE=0` turns it off.

### Admission under contention

Detached executions queue automatically. For a scheduled foreground execution, add `--queue-admission`. Use the same state directory across ordinary and native passes. Let the dispatcher take its own lock. An outer lock that skips a timer before Python runs leaves no queuing opportunity.

Each lane or plan gets one waiting turn per transport. Repeated wakes share the turn. The oldest live waiter tries the admission lock every quarter second. When it wins, the dispatcher checks the lane's live authority, holders and work again before claiming. A new wake during that scan can queue another turn. No worker command or permission is stored in the queue.

Use `--status` for all turns or `--inspect --lane "$LANE"` for this lane. In `admission_queue`, `waiting` names a process and `pending` needs a fresh authorized invocation. A dead process or an expired heartbeat cannot hold up other turns. Waiting ends after 15 minutes or half the pass ceiling, whichever comes first. The next valid invocation can reclaim the original place. Check the pass log for `admission_turn` and elapsed wait. Preflight, interactive foreground calls without the flag and explicit proof binding keep their immediate busy response.

## Follow hosted product proof

After a product push, check `--status`. Keep the original holder, grant and state directory. A PROOF_PENDING receipt identifies the exact commit. For automatic Agent, App and Runtime proof, `proof_state: listing` means the controller is waiting for GitHub to list the push run. Once it finds a unique match, it saves the run ID and checks only that run. Repeat the authorized `--execute` pass with that card still granted, even with no new candidates. Read `proofs` for updates. Ordinary passes can check a native proof without launching an author. Other disjoint work can proceed. A successful pass can leave proof pending.

Before launching a Runtime author, the runner checks the starting commit for the stock `focused-proof.yml` trigger on `task/**`. If that check fails, have the repository maintainer verify the workflow on the actual plan or retry branch. Preserve any prior receipt and use its recorded event. External proof binding still requires its own source and selector evidence.

Allow 210 minutes from the original proof handoff, including queue time. An unavailable status is inconclusive. Before acting on a stalled DISPATCHING or PUBLISHING receipt, check the original workflow and board for an existing run or post. Never retry a dispatch or send another author because a local wait ended. Reconcile uncertain, stale, cancelled or overdue runs with the orchestrator. Inspect a confirmed failure before assigning a repair.

READY-PROOF still requires verification and acceptance. Records PRs, standalone runners and [forward merges](#integrate-clean-changes) retain their own proof paths.

## Recover a timer or transfer hosts

Pause old timers first. Use the same `--state-dir` as the scheduler for every status, preview and preflight. Compare each CLAIMING, CLAIMED, stale RUNNING and RECONCILE record with its individual board reservation — a claim records that post itself, a delivery the progress branch and PR — the original process and `git worktree list` in the relevant base clone. A partial batch can leave receipts for cards that never acquired a reservation. Resolve missing or superseded posts and PRs before archiving the matching receipt. Release only confirmed stopped holders with `--expected-holder`. Establish one active host before resuming timers.

### Retry a released attempt

A card with an earlier holder is refused until a single-use approval names a retry. After the holder is stopped and released and its receipt reconciled, the issuer posts an `authority: once` RULING for the card whose `grant` is `{"retry_after": "<that holder>"}`. That short form rides on the card's own READY grant, so the assignment's repositories, paths and claims still bound it; a ruling that names a repository, paths or `also` is a whole grant and must carry `claims_left`. The attempt records the ruling's grant on its receipt, so a later tick continues it under exactly that grant even after the ruling is gone, while a different holder, scope or route no longer matches its proof. The next pass then admits one attempt with the next holder number, for example `-2` after `-1`. Native S and other route bindings work the same way. Admission refuses when:

- no holder of the card on the board is named;
- that holder, or any later holder of the card, still holds it: release it first;
- any receipt for the card in the state directory is still active, RECONCILE included. Archive it first;
- the base clone still has a local task branch. Recover its worktree first.

The receipt records the approval it used, so it cannot start a second attempt, and the proof receipt stays bound to it while that attempt's proof is pending. The new attempt starts on the preserved task branch tip and replaces only that tip. Without a pushed branch it starts on the destination. If the destination has moved past the preserved branch, also include `"integration": "clean"` in the approval or integrate the branch first. An approval naming an earlier released holder still admits its attempt, one holder number further on (#4870 141/EX-3).

To pin the preserved branch a retry continues, add `"start_tip": "<full sha>"` beside `retry_after`. It must be the task branch's current remote head or an ancestor of it, and the worker starts from the current head. Alone, `start_tip` still continues pushed merge plumbing as the first holder and must equal that head exactly.

### Retry after a clean release, without a ruling

An assignment whose approved maximum states `- **Authority safe_retry:** 1` delegates one automatic retry per card and generation, so a cleanly released predecessor needs no `retry_after` ruling. The retry is the same attempt that ruling grants (the next holder number, the preserved branch tip, the card's bounded READY grant, the receipt recording it) and is taken only when all of these hold:

- the card's **latest** holder is released on the plan board by a RELEASE that names it, from a role that may release, and nobody holds the card or has closed it;
- the journal shows that holder's receipt as a verified death (`DIED`) and every receipt of the card is terminal: no head awaiting proof, no kept unpushed work, no native result to reconcile, no recovery already used;
- no ledger attempt of that holder is open, uncertain or charged, and the retry's own route spends nothing (a DeepSeek or GLM ledger route is never retried automatically);
- the card's one safe retry of this generation is unspent.

The retry is spent when the claim is made, by one atomic create of `$STATE/authority/safe-retry/<lane>.g<generation>.<card>.json` under the card's attempt lock, so two claimants of it produce one attempt; a claim that wrote nothing gives it back. A crash between the marker and the receipt leaves it spent: reconcile that attempt, then grant a retry by ruling. A second retry of the card, a charged, unknown or unreconciled predecessor and a predecessor that is not the latest holder are refused and wait for the issuer's own ruling; a new generation starts with its own unspent retry. Recovery, acceptance, integration and overrides keep their own single-use approvals.

### Start an already-reserved holder

A card claimed by hand with `task claim`, whose holder never started, is listed `HELD … state: unstarted` and gets no `ADMIT` line. To start it under that same reservation, name the holder in its grant: `"holder": "timeline-fit-136-SWN-5b-e1"`. The pass lists it before the other candidates, claims nothing for it and opens no PR for it: it verifies the board's reservation and acknowledges the base before launch. It refuses when the named holder is not the card's last and still-open holder on the board, when the board shows that holder already started, or when a receipt of the card shows a started worker or an earlier holder still active. A receipt that only claimed the card (`CLAIMING`, `CLAIMED`) does not block it. Such a grant carries neither `retry_after` nor a pushed task branch. A [derived grant](#grant-every-ready-card) needs no `holder`: a card granted by `grant_ready` whose reservation the board still holds starts under it by the same guards when the lane's own dispatcher session claimed it or the holder name is one the dispatcher mints (`<lane>-<plan>-<card>-e1`). A reservation any other session claimed by hand is that session's own writer: the pass skips the card with `reserved by another session`. A card named in `cards` still names its holder to start one.

### Recover a dead runner

A worker's pass that dies (its process is killed, or its host reclaims it) writes no result: its receipt stays `RUNNING`, so its paths stay reserved against every later card and each later attempt on its holder is held. Every receipt names the process that wrote it, and each ledger attempt names the omp worker it launched. The next execution pass, before it reads any holder, records each `RUNNING` receipt whose death is verified as `DIED`, a terminal receipt that frees its paths and later attempts: its pass is gone, and a readable ledger shows every worker the pass launched gone too. For a DeepSeek attempt the holder's open ledger reservation is settled at its reserve, since an unknown charge is booked at the reserve (R61/R68; see the [GLM runner](glm-runner.md#ledger-and-reservations)). The pass prints one `RECOVERED <plan>/<card>` line to stderr and lists the same keys under `recovered`. `--status` marks a verified death with `"runner": "gone"`, and a preview names it in `attention` as `DEAD`. A runner that died after its proof handoff leaves pushed work: an execution pass resumes that proof instead of sending another author. A detached pass is verified the same way, by the process its receipts name.

A pass killed where it stood can leave its worker running: the omp worker of its DeepSeek attempt, or the GLM runner that took its native handoff. Such a receipt is an orphan, and nothing of it is recovered: its paths stay reserved, its charge stays open and its holder does not start again until that worker is stopped and its charge and receipt are reconciled by hand. The pass prints `ORPHAN <plan>/<card>` to stderr, `--status` marks its runner `orphan` and a preview names it in `attention`. An X handoff's GLM runner can be checked only when its taker named the ledger (see [Bind X and S per route](#bind-x-and-s-per-route)); `--take-native` keeps that path absolute. A handoff taken without one, every S handoff included, names an author that is no process the dispatcher can check: once its pass is gone it is `unverified`, never `DIED`, and waits for the same hand reconcile. So is every death no readable ledger verifies: a Muse or Codex CLI worker, which no ledger names; a reservation whose worker is not yet named; a named ledger that is missing or relative to a directory no later pass knows; a receipt or worker on another host, or one this host cannot read; a taken handoff whose ledger holds no open attempt under its holder, since nothing names the GLM runner that took it until it reserves and it may be about to run or between two of its runs. `--status` marks each `unverified`, the pass prints `UNVERIFIED <plan>/<card>`, and nothing of it is recovered automatically.

The `DIED` receipt names the next action. To recover under the same reservation, keep `"holder": "<that holder>"` in the grant and run the pass: the board shows the holder as started, and the grant admits one more start under that holder, never a new one. The dead worker's checkout no longer holds the task branch. One it left exactly at its base is removed; any other is kept where it is and the receipt's `worktree` names it, so inspect unpushed work there before removing it. The recovery reserves the ledger and acknowledges the base again. If the recovery dies as well, its receipt is `DIED` again and the same holder recovers no further: release it on the board and grant [`retry_after`](#retry-a-released-attempt).

An untaken native handoff can be recorded dead when the producer is verified gone and the original prompt has a matching, intact take journal with affirmative untaken evidence. Recovery closes the handoff under the take lock. Missing prompt files, an interrupted take or conflicting evidence leave the receipt and charge held. A `RUNNING` receipt from before receipts named their runner also requires reconciliation. Reconcile it, and every other `unverified` receipt, by hand as in [Recover a timer or transfer hosts](#recover-a-timer-or-transfer-hosts): check that nothing of it runs, settle any open ledger charge with the GLM runner's `reconcile`, then archive the receipt.

### Keep a retry from repeating

Failures are counted in `$STATE/aux/breakers.json`, one record written whole under its own lock that survives a restart, and it keeps only a fingerprint of each failure, never the provider's text. A real worker run that sees its own model provider answer `HTTP 400` or `invalid_request_error` reports the sanitized class `provider-400`, even when the same turn leaves an uncertain charge that holds the card, and that route is quarantined at admission: no card starts on that provider and model until the cause is fixed. A card whose attempts fail the same way twice in a row (the fingerprint ignores ids, paths and numbers) is stopped on its own. A 400 from GitHub (a `gh` or `git` call of the runner) never carries that class and never quarantines a model route. Both appear as a refused card in the pass report and in `--status` under `breakers`; the lane's other cards and routes keep dispatching, and the pass still exits 0. A delivered result clears a card's streak. After fixing the cause, lift one with `--clear-breaker PLAN/CARD` or `--clear-breaker PROVIDER/MODEL`. An unreadable record refuses every card until it is repaired.

### Recover an interrupted attempt without losing work

`reconcile_recovery` retires a predecessor only when it is verifiably empty. Beyond the checks above, it holds when the recorded worktree or any worktree the clone still keeps on the card's task branch holds a staged, unstaged or untracked path or a commit no remote has, when such a checkout cannot be read, or when it is clean but still registered (release it first). The hold names the path, the changed-path count and the local-only commit count, and touches nothing. A worker that is still running at any age keeps the receipt an orphan. A receipt bound to a spend ledger names the exact ledger attempt it reserved (`ledger_attempt`) and retires only when that record is settled with a charge: an older settlement under the same holder name, an empty, unrelated, unsettled or half-written ledger holds it. A recovery rejected by fresh evidence, even one an earlier pass left `ready`, keeps its card out of admission for the pass, with no claim and no launch. The start acknowledgement and the worker process itself (a CLI worker's exec and the OMP worker's spawn, after the start callback returned) are checked against the original attempt and board reservation generation, so a holder name released and reserved again gets neither.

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

The receipt keeps the first repository's row at the top and each other repository's under `also`. Nothing is published until every proof is green: one READY-PROOF then carries a bullet per repository, which the orchestrator accepts with `task accept <plan> <card> --ready-proof <comment> --also-ready-proof <the same comment>`. One failed proof publishes one BLOCKED for the card. Never add `accept_sha` or bind a separate proof for such a holder. Each worker reserves the spend ledger separately under the assignment's ceiling.

### Bind a separate exact-head proof

When a worker's push was refused after the branch was pushed, for example because its `Proof:` trailer listed test ids where the card names a whole file, its receipt stays RECONCILE with no run id. If the lane then dispatches `focused-proof.yml` by hand on that exact task branch, bind that run instead of retrying the worker:

```sh
python3 scripts/task_dispatch.py --bind-proof <plan>/<card> --run-id <run id> --holder <holder> --lane "$LANE"
```

The command takes the admission and holder locks like a pass, then checks everything before it writes anything: the receipt is RECONCILE with the given holder, head and base; the remote task branch still points at the receipt's head and the destination at its base; the run is `banodoco/astrid-agent`'s `.github/workflows/focused-proof.yml`, `workflow_dispatch`, attempt 1, successful, on that branch and head, and that the proof itself ran the card's exact selector: the run object normally omits its inputs, so the artifact's `source-binding.json` must name that head and those selectors, the job log's pytest command must, or, for the stock workflow's `focused-proof.py` step, the log must show that step's `PROOF_SELECTORS` once with an empty `PROOF_DESELECT`, followed by `Running` those same selectors; a record naming another head, a deselected test or sources that disagree refuse the bind. The proof job's JUnit artifact and pytest summary must also show every test passed with nothing skipped, deselected, xfailed or failed (warnings are allowed), including each test id on the pushed commit's trailer, and each id must be in the JUnit report, not only on a log line. A busy lock exits nonzero with `deferred`. The receipt is never rewritten: the result is a `<holder>.binding.json` sidecar next to it, holding the receipt's SHA-256, the run, head, base, holder, selector and time. The holder's READY-PROOF is then posted once, with the binding marked `PUBLISHING` before the post, exactly as a pass does. Rerun the same command after an interruption: it reads the original post back and never posts twice; a second bind once the proof is published is refused. A different run id is refused.

Acceptance is unchanged: after inspection, the issuer posts a single-use approval carrying `accept_sha` and a normal pass runs. The pass reads the binding when the receipt is RECONCILE and its binding is published, revalidates the same run, and records INTEGRATING, ACCEPTED or RECONCILE in the binding. `--status` shows each binding beside its receipt.

### Accept a RECONCILE delivery on its reviewed joined head

A RECONCILE receipt can record no head at all: its worker stopped before the push, its holder was released and its receipt reconciled. When the task branch was then joined onto the destination and that exact head has both a successful hosted proof and an independent review accepting it, accept it with no other worker, no new workflow run and no rewritten receipt. After inspecting the head, its diff and the evidence, the issuer posts a single-use approval whose grant repeats the receipt's own `repo`, `paths` and `claims_left` and adds three fields:

```json
"12/E1": {
  "repo": "banodoco/astrid-agent",
  "paths": ["<the receipt's paths>"],
  "claims_left": "none",
  "integration": "clean",
  "accept_sha": "<full 40-character SHA of the task branch's joined head>",
  "proof_run": 49820952563,
  "review": "https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7788334912"
}
```

- **accept_sha** is the head `task/<plan>/<card>` holds on the remote. The pass reads where that head joins the destination and records that commit as its base.
- **proof_run** is a completed, successful run, attempt 1, of exactly that head on that branch in the card's repository: a `workflow_dispatch`, or a push when it ran the card's own `focused-proof.yml`. The run is read, never dispatched, and like `--bind-proof` its own record must prove the card's exact selectors: the run object normally omits `inputs`, so the artifact's `source-binding.json`, the job log's `focused-proof.py` step or its pytest commands must record them for that head. A run of other selectors, or one recording none, is refused. As for `--bind-proof`, the proof must also have passed exactly the card's selectors and the head's `Proof:` trailer: a skipped, deselected or unreported test refuses it.
- **review** is the URL of the comment recording the independent review: a board message of type `REVIEW` on the card's own board or on the Lead board (#4341) that names the card and the full head, and whose verdict is `ACCEPT` on the body's first non-empty line after the header, or on an explicit `Verdict: ACCEPT` line (bold or not) that starts a line and is followed by nothing but punctuation. A later line that merely opens with `ACCEPT` is no verdict, and neither is a condition such as `Verdict: ACCEPT once the trailer is fixed.` The card's own holder is not an independent reviewer.

Every field is checked before anything is written. The pass then writes a binding beside the preserved receipt (`<holder>.binding.json`, `kind: reviewed-delivery`) naming the head, its base, the run and the review, posts one READY-PROOF as the holder and goes through ordinary acceptance: the same checks as any READY-PROOF, `claims_left` `none` included, recording INTEGRATING, ACCEPTED or RECONCILE in the binding. The receipt's bytes are never rewritten. A reviewed delivery is accepted on its reviewed head as it is: a destination that moved since the join is refused as `destination moved: join and prove first`, never forward-merged into a push or dispatch. A binding already beside the receipt that does not describe this head, run, review and receipt state, or that is malformed, is refused the same way `--bind-proof` refuses it, never overwritten, so a second READY-PROOF is never posted; a later pass accepts a published binding only while the grant still names its head, run and review. Ordinary acceptance needs the plan board to hold an open reservation for the receipt's holder and to await that READY-PROOF; without them it is refused with that reason.

An explicit acceptance grant is never skipped silently. One that cannot act on its receipt prints `REFUSED <plan>/<card>: <the unmet condition>` to stderr and records it under `skipped`: `accept_sha` alone on a RECONCILE receipt with no published proof, `proof_run` or `review` on a READY-PROOF receipt, or any acceptance grant on a receipt that is still running. Drop the grant or fix the named condition. A preflight reads everything and reports `proposed acceptance of reviewed head <sha>`, or `proposed confirmation of the READY-PROOF posted for reviewed head <sha>` over a binding whose post is not yet confirmed, without writing.

## Build from the current destination

Use a dedicated clean main checkout. Before each pass run `git pull --ff-only origin main` and ensure the dispatcher's Python has the Otto pin in that checkout. If main moves before a claim, the dispatcher can fast-forward and rerun once per command. `ASTRID_DISPATCH_REFRESHES` counts those refreshes. The rerun checks the assignment digest again. A pass that refreshed reports its final `controller.head` and `controller.refreshed` in JSON and in its pass record, including on failure. The scheduler uses this final head for its next snapshot.

When main moves again, the pass normally defers with exit 0 and preserves the previous complete record. On the third such deferral for the same lane or plan and transport, the dispatcher may use its clean last-good main and reports `stale_controller`. This requires a proven fast-forward with no changes beyond other plans' `plan.md` and `tasks.md` records outside the entire lane and the selected workers’ dependencies, with no release-wide account cap. Changes to the lane, release, code or pin require an updated checkout. Dirty, detached, diverged or overridden checkouts remain ineligible. A completed admission resets the count. An early freshness check, busy lock, preflight or different transport cannot erase it. A pass that already resumed proof or acceptance holds new starts if main moves.

Reserved starts use the same transport filter as fresh work before consuming per-tick capacity. A live or unverifiable claiming process keeps its reservation. An all-reserved batch validates its holders against a fresh shared board read after preparation. The admission lock covers queueing, preparation and claims, then releases before workers and native relays run. Each accepted worker pass keeps separate locks for its card and holder receipt. Before starting under a reservation, the dispatcher checks its canonical board run and exact reservation generation against the recorded local custody. A reservation without verifiable ownership stays held. A controller that cannot verify ownership recorded by another host also holds. Keep a single authorized host and shared state directory for overlapping passes. A busy report includes `lock_holder_pid` only when the kernel identifies the exclusive lock holder. Keep a separate clean checkout per concurrent timer and use the same state directory and base clones.

Records use the current astrid-dev main. Product work uses the recorded plan branch. A plan that records no plan branch, but whose Release and landing names its release's main branch, lands directly. Plan 124's record is "product release branches `release/17/main`". Its card starts `task/<plan>/<card>` from the current `release/<N>/main` tip in the repository the card and assignment name, and proves on that task branch. The dispatcher merges nothing and never runs `task accept` for it. The orchestrator opens the card's own PR into `release/<N>/main`. Once it passes, the orchestrator or the Release Lead closes it once with `task close --pr`, and nothing else is needed to unblock a dependent. A repository the plan's branch record reaches only "by pack PR" has no plan branch: its card starts `task/<plan>/<card>` from the plan's recorded pinned revision in an isolated checkout of that pack repository, and lands as a draft PR only — the dispatcher never merges it, pushes its default branch, or runs `task accept` for it. A pack repository the plan does not record that way, or records without a single pinned revision, is still refused. An astrid-dev records card is still refused. A card naming two product repositories runs as one holder over both when its grant names the second under [`also`](#a-card-spanning-two-repositories). The programmatic dispatcher checks the remote SHA before reserving, at launch, before push and against the tested head before reporting proof. For a reviewed pin add `"base_sha": "<40 hex characters>"` to that card’s grant. A changed pin requires a decision. Without a clean integration grant, a moving target during an attempt leaves a reconciliation receipt. Recover the branch, integrate against the current destination and retest. Never force-push over a sibling. Dependent work waits for accepted landing evidence. A card selected in the same batch cannot supply that evidence.

A pack repository has no `focused-proof.yml`. Record its proof venue once, and its cards prove on the repository's own PR checks instead: `"proof_venue": "pack-pr"` in the card's grant, or a Roles line in the lane brief that deploys the card, naming each repository in backticks:

```markdown
- **Pack-PR proof venue:** `Steerable-Motion` and `poms_packs`, each proving on its own PR checks.
```

`python3 scripts/astrid_dev.py check` fails (`pack-pr-dispatch`) when no **Pack-PR proof venue:** line under `## Roles` of the brief deploying a plan names in backticks each repository the plan routes by pack PR, when such a line writes a repository name outside backticks (a plain name such as `App` records no venue), or when a card the `task ready` reader offers names a pack repository its plan records no single pinned revision for. A line under another heading is not read.

After the worker pushes, the dispatcher opens one draft PR from `task/<plan>/<card>` to the branch its pin sits on — the repository's `release/<N>/main` for the card's release when that branch holds the pin, the repository's default branch otherwise ([branches and pull requests](../agent/shared/pipeline.md#branches-and-pull-requests)) — or finds the open draft PR at that exact head, and polls that head's check runs. Every check completed and passed (success, neutral or skipped) publishes READY-PROOF naming the PR. A failed, cancelled, timed-out or action-required check publishes one BLOCKED. A head with no check yet stays pending. The dispatcher never merges the PR. A card in a repository with neither `focused-proof.yml` nor a recorded venue is still refused as `missing focused proof workflow or repository access`, and so is a venue on a card that does not land by pack PR.

For dependencies across projects, verify the upstream landing is present on the consuming branch. The programmatic dispatcher checks known same-repository landing ancestry. A checked box alone cannot prove this. For cross-repository interfaces, record the accepted pins and verify the joined result separately.

## Integrate clean changes

Automate steps with one verifiable outcome. Escalate when choosing a version, changing scope or judging evidence. The orchestrator delegates this per card within its existing authority. No extra daemon, agent or merge queue is needed.

1. To let a card follow its destination, grant `"integration": "clean"` before launch. Confirm `clean_refresh` in preflight. This authorizes one refresh and another hosted run if a sibling lands during editing or proof. A `base_sha` pin disables refresh. The destination must descend from the starting base. The merge must preserve the exact changes, modes and blob IDs relative to the new destination. A competing writer cannot be overwritten. Both sides are compared from the merge base: a path only the destination changed stays as the destination has it, and one both changed identically is already there; a path both changed differently refuses the integration.
2. On READY-PROOF, perform [the outcome, diff and evidence checks](../agent/shared/workstreams/close-task.md#steps). For an authorized single-product card with no outstanding claims or review gate, add `"accept_sha": "<full READY-PROOF head_sha>"` to that card's [single-use approval](#stop-supersede-or-transfer-a-lane) after inspection. This approves that exact change and a clean forward merge with identical changes. Keep this field out of new worker grants.

3. Use the same `--plan` or `--lane` with `--preflight`, then `--execute`. Each pass processes up to one approved proof per plan before selecting new authors, even with zero free author slots. It waits for the reservation on main. The accepted tip must hold the destination branch's head (GitHub compare `ahead` or `identical`); a tip that is a sibling of it, some commits ahead and others behind, is refused before `task accept` and the receipt goes to RECONCILE naming the counts. If the destination moved after inspection, the tool pushes a clean merge to the task branch. On `banodoco/astrid-agent` and `banodoco/astrid-app`, the stock `focused-proof.yml` runs automatically on each `task/**` push. The worker and merge commits must each carry a single matching `Proof:` trailer. In PROVING, later passes look for one push run on that exact branch and SHA, then check its recorded ID. Other product routes keep the dispatch receipt. Never dispatch a replacement for a delayed listing. Green proof on the exact candidate goes through Otto’s `task accept`, including `--forward-merge` and `--forward-run` when needed. ACCEPTED includes the landing and closure PR; dependents unblock on its MERGED post, with no wait for that PR. Explicit waits stay in force.
4. Read `integrations`, `holds`, `skipped` and `--status` at each check-in. Each entry of `skipped` is one refused card with its `reason` and, when a record causes the refusal, `fix`, the exact record to change; the pass also prints one `REFUSED <plan>/<card>` line per refused card to stderr, ready to post on the lane board. An explicit acceptance grant that cannot act on its receipt is refused there too, by its one unmet condition. A stale INTEGRATING receipt can mean a push, dispatch or acceptance already happened. Reconcile with the remote and board before restarting. RECONCILE or BLOCKED gives the next owner and action. Check the original and forward SHAs and runs, reservation and closure branch. Resolve conflicting edits, red proof, a second move, or a stalled run with the orchestrator. Never mint a ruling from a green run.

Records refresh only on task branches. Keep their PRs in draft for inspection and follow [Land](../agent/shared/workstreams/land.md). Never set `accept_sha` for records, multi-repository work, a reviewed tree that must stay fixed or a decision reserved to another role. This mechanism cannot merge release branches or publish a release.

## Give one repair the next slot

Dispatch order follows the plan board; a repair is admitted in that order like any card. Waiting replies keep precedence. Inspect `attention` if the repair cannot be admitted. To create a new repair use the [orchestrator procedure](../agent/roles/orchestrator/orchestrate-dispatcher-lane.md#programmatic-check-in). The assignment never creates scope or closes a dependency.

The runner removes clean worktrees and local task refs after pushing. Recover dirty or unpushed work before removing its worktree. Keep shared clones and caches. Archive reconciled receipts outside the state directory when the board and task record agree. When a failure repeats across projects, link both examples in a single workflow issue and add a regression test.

## Review unexpected files at acceptance

The manager drafting a card or the reviewer drafting a finding forecasts likely files in Scope. Derived `paths` and the hints coordinate writers and guide inspection. They are advisory. A missing or incomplete forecast alone never blocks a worker, push, proof or landing. Repository and branch authority, explicit exclusions, protected resources, proof-only cards, custody, budget, proof and acceptance still apply.

The worker explains supporting changes in the commit. For a controller commit it can add one `WHY <reason>` line (up to 400 characters) after the `COMMIT <file>` lines and before `Proof:`. The controller records the actual changed files and the unexpected subset under `scope_review.changed` and `scope_review.unexpected` in the receipt, including both sides of renames and edits reverted in the pushed history. READY-PROOF carries a short sample when there are surprises. The existing acceptor checks the full diff and rationale against the outcome and proof. Return unrelated work or explicit violations for repair. A mismatch alone calls for no retry, extra review or expanded grant.

## Grant every READY card

Every pass derives its grants from the lane's assignment; no orchestrator writes one by hand. Every pass reports zero candidates only when `python3 scripts/astrid_dev.py task ready <plan>` lists no READY card on the lane's plans. The default `claims_left` of a derived grant states that hosted focused proof covers the card's own selectors only.

A card whose Scope names no file or subdirectory is refused until its Scope names files or subdirectories: a bare top-level directory reserves the whole repository, and only a single-use approval carrying `"whole_repo": true` allows that. A card's own Scope paths and a plan's `file-reservations.json` refinement are what they name.

Each pass, preflight and execution alike, grants every card the `task ready` reader admits (an `ADMIT` line) on the pass's plans: the lane brief's Dispatcher plans, or the one `--plan`. A derived grant names each repository the card's outcome and Scope name, in order: by its name or by a standard alias labelling paths (`Agent astrid/x.py`, `App `src/y.ts``; an alias in prose, such as `Dev evidence`, names none), counting a pack repository the plan records by pack PR (a link into its documents names none), or else, when they name none, the plan's one recorded repository. A card naming two repositories becomes a two-repository grant, the first as `repo` and each other under [`also`](#a-card-spanning-two-repositories), with that grant's guards. Each repository takes the paths the Scope cell names in it, read as `task landing-scope` reads a card's forecast (a link's target, a glob or a brace list names none), or else, when the row names none, an empty list; and the default `claims_left`. It is then prepared exactly as a hand-written grant used to be: the card's class picks its route (N uses Muse while the free window fits, then DeepSeek Flash under the assignment's `deepseek_ceiling`; X and S use the assignment's bindings), and every guard still applies per card. A card a guard refuses is skipped and the pass continues.

Keep read-only work with the orchestrator. A Scope that starts with the label `Proof only` or `Proof-only` (alone or followed by punctuation) excludes the card from author starts, including explicit grants and reservations. It needs no author grant. For receipt closure, explicitly record `Nothing is pushed` or `pushes nothing` in the outcome or Scope. A blank path alone leaves the normal repository defaults in force.

A card with a live single-use approval takes that grant in place of the derived one. Use one for `retry_after`, `base_sha`, `integration` or `accept_sha`. A card whose latest receipt shows a spent delivery, a worker of that attempt having started, is never granted: it awaits review or reconciliation, and the pass names it in `attention` as not new work. A card whose row names no repository (its plan records several), one naming a pack-PR repository its plan records without a single pin, or one the two-repository guards refuse (the records or pack-PR route beside another repository, a repository without its own labelled proof selectors), is skipped with that reason and the record to fix (for example, the plan's `inputs.md` pin) until it has an explicit grant. Cards with disjoint hints may run together. An empty list reserves the whole repository for coordination. The receipt of a derived card is bound to the assignment digest it ran under.

Preflight and execution print the derived grants under `auto_granted`, keyed by card:

```json
"auto_granted": {"141/EX-9": {"repo": "banodoco/astrid-agent", "paths": ["astrid/", "tests/"],
                              "claims_left": "independent inspection of the change and its hosted proof"}}
```

## Offline verification

```sh
PYTHONPATH=scripts python3 -m unittest test_task_dispatch test_task_dispatch_e2e test_dispatch_load test_dispatch_workers test_ember_runner test_dispatch_refresh test_dispatch_accept test_dispatch_proof test_dispatch_bind test_dispatch_admission test_lane_authority
```

The tests use disposable Git repositories, a simulated board and stub provider commands. A real provider run still requires a supervised canary after activation.
