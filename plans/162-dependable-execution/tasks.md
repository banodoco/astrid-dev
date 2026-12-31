# Tasks — Dependable Execution Across Astrid

[Plan](plan.md) · [Inputs](inputs.md) · [Scope review](evidence/scope-review.md)

Seven work cards, `RS1` and `R`, for the non-render consumers of the shared execution and custody contract. Staged and `queued`, **Unassigned**, with no go, no priority, no release membership, no contribution request and no start. **`EX-1` is the activation gate**: a case is worked only after its supplied failure is confirmed on the pinned pair and the owner activates it (D1); validating a supplied failure is its own step and licenses no repair. **The scope is the submitted case, not the set:** EX-1 validates only what a report supplies, an item with no confirmed failure is a recorded disposition for the owner — never counted as a pass and never a finding — and only an activated case is implemented, with indicative effort per phase in [plan.md](plan.md#outcome-and-scope). **No card waits on another consumer, on Plan 161 completing or on any other card's module:** a case that needs only EX-4 closes on EX-4's own files. No card weakens a guarantee, and a cross-cutting issue is held for its own owner ruling (D4), never repaired inside a journey card.

**Task ids:** EX-1 to EX-7, RS1, R. **Critical path:** EX-1, RS1, then the activated cases under conditional shared-writer ordering (EX-2 to EX-6 do not run together unless the submitted cases allow it), EX-7, R. RS1 clears before any production edit. **Test inventory (existing files this plan affects, all in astrid-agent):** `tests/core/execution/test_deferred_remotion_startup.py`, `test_deferred_remotion_lease.py`, `test_remotion_frame_owner.py`, `test_remotion_host_session.py`, `test_warm_hold.py`, `test_warmrel4_http_worker_idle.py`, `test_generation_warm_session_sp3.py`, `test_execution_reconciler.py`, `tests/packs/timeline/test_cli_verify.py`, `tests/sdk/test_expired_task_wait.py`, `tests/test_mcp_server.py`, `tests/test_mcp_generation_parity.py`. No astrid-runtime production file is forecast: the runtime side is consumed through the pinned contract. Consult the actual holders — Plan 38 `fixes-orchestrator`, Plan 87 `dependable-orchestrator`, Plans 54 and 55 (`generation-speed-orchestrator`) — where a card meets what they own; nothing here assigns their work.

**Keep the table whole:** workflow tools read only the rows directly under the header, so give each row its own bare id (`EX-3`, not a link, and never an id used above), put no blank line, note, phase heading or status history inside the table (write those below it), and write no `|` in a cell, escaped or not (write `or`). The `task-table-integrity` check enforces this on changed task files.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| EX-1 Validate the incoming reproduction and record the pins: the supplied shared execution or custody failures, item by item as a report supplies them — helpers, warm browser and frame-owner lease, post-edit comparison, task visibility, opt-in generation and Wan are candidates, not a required set — confirmed on the pinned pair with generated fixtures in a disposable workspace, plus the read-only pin set and the overlap decision. Writes no pin file and holds no pin-writer role; the activation gate, so an item with no confirmed failure is a recorded disposition and never counted green. | N | none — the reproduction arrives as incoming evidence, and nothing here waits on Plan 161 | astrid-dev plans/162-dependable-execution/inputs.md Source identities, read-only pin record; the new fixture module named in EX-1 below; read-only everywhere else. Consult Plan 38 `fixes-orchestrator` and Plan 87 `dependable-orchestrator` before naming a base | The submitted items only, with the executed ids read back, EX-1 below | [ ] |
| EX-2 Helpers on the affected journeys: classify each reachable direct helper by its actual parent — deferred Remotion validation and leases, the frame owner, the source and worker Git helper, the script probes — and repair only a demonstrated gap on an activated journey through the operation that already exists. Worker grandchildren are never claimed as host children, browser startup stays lazy and the script sandbox is unchanged. | N | EX-1 (its confirmed case), then RS1's clearance before any production edit | astrid-agent astrid/core/execution/remotion_frame_owner.py, remotion_host_session.py, astrid/core/util/git.py; tests/core/execution/test_deferred_remotion_startup.py, test_deferred_remotion_lease.py, test_remotion_frame_owner.py. Consult Plan 87's owner: 161 RR-4 owns the render-path half of this inventory | EX-2 below, with each helper's observed parent recorded | [ ] |
| EX-3 Warm browser and lease disposal on an activated journey: idle expiry racing a new lease, a failed or uncertain release keeping ownership and evidence instead of reporting an end, a closed channel never read as cleanup proof, and reuse only after retirement is proved — with the drained-versus-retained comparison on an owner-named hosted macOS venue and the owner's ruling **mandatory before any retention or disposal change** (D3), and reuse proved by two uncached captures showing Node **and** browser reuse, the outer wait, the next admission, the active stop and expiry against a drained control, where a cache hit or a surviving Node alone fails. No silent loss of warm reuse. | X | EX-1 (its confirmed case) and RS1's clearance; D3 rules before any lifetime change | astrid-agent astrid/core/execution/warm_hold.py, remotion_host_session.py; tests/core/execution/test_warm_hold.py, test_remotion_host_session.py, test_warmrel4_http_worker_idle.py; the D3 measurement record. The permissive survivor pair stays unchanged pending the contract holder's ruling (D4) | EX-3 below, with the D3 comparison receipt and ruling required before any change | [ ] |
| EX-4 The post-edit comparison after a save: `edit --verify` and `check --at` beside a matching, clean, full-length managed fixture render, explicitly and automatically compared, including a reflow and an edit touching four cuts; a forced capture failure reports edit saved, comparison not captured; verification is retried without applying the edit twice; the no-sweep path is covered. | X | EX-1 (its confirmed case) and RS1's clearance. Closes on its own files: no other reproduction, plan or module, and its managed half may stay blocked | astrid-agent astrid/sdk/timeline/check.py, astrid/core/cli/domain_timelines.py, astrid/packs/timeline/cli_verify.py; tests/packs/timeline/test_cli_verify.py; the new retry module named in EX-4 below. Repair no F55 guard and no render-path file | EX-4 below, with the save, retry and no-sweep cases read back | [ ] |
| EX-5 Cross-surface reconciliation parity: one expired, unsettled attempt compared through the SDK, CLI `tasks follow`, the MCP tool, the chat prompt surface and the App — the same state on every surface, no invented terminal state, a narrow local `stuck` hint, a remote unknown outcome and a timeout kept distinct, editing and drafts still available, and the MCP guide matching the callable tool. | N | EX-1 (its confirmed case), then RS1's clearance | astrid-agent astrid/core/execution/reconciler.py, astrid/core/cli/task_progress.py, astrid/core/cli/domain_tasks.py, astrid/mcp_server.py, the chat prompt surface, and banodoco/astrid-app (surface named at dispatch, not pinned by this record); tests/sdk/test_expired_task_wait.py, tests/core/execution/test_execution_reconciler.py, tests/test_mcp_server.py | EX-5 below, with the state read back per surface | [ ] |
| EX-6 Opt-in generation and the Wan controls: opt-in retained generation and Wan startup failure and idle release on CPU fixtures, migrating only reachable matches through the shared operation and consuming the shared execution and receipt contract through its actual holder (Plans 54/55, Move D) — authoring none of it. No disabled route is activated and no default generation outage is inferred. | N | EX-1 (its confirmed case) and RS1's clearance; the contract holder's ruling before any migration | astrid-agent astrid/core/execution/warm_hold.py and the generation session surfaces; tests/core/execution/test_generation_warm_session_sp3.py, test_warm_hold.py, test_warmrel4_http_worker_idle.py, tests/test_mcp_generation_parity.py. Consult `generation-speed-orchestrator` (Plans 54/55) before any migration | EX-6 below, with the executing host's platform recorded | [ ] |
| EX-7 Accept the activated cases on the frozen pinned pair: rerun a selection built from the activated cards only, each including its own new module, read the executed ids back, and record each item as activated with its evidence or as an unactivated disposition. No new fixture set, no permanent check and no owner media removed. | N | the activated cards only; D2 for R | no production file; the frozen result and this plan's record | EX-7 below, then R | [ ] |
| RS1 Review stop after EX-1 (at most 1 round): the reproductions the submitted case supplies, confirmed on the pinned pair, with the read-only pin set, the overlap decision and the activation evidence — read before any production edit in the activated cards, because a late finding would redo them. The budget is not agreed yet (D2), so no round runs until the owner confirms. Findings become rows RS1.1 and later, directly below this row. | S | EX-1 and the owner's D2 confirmation | read-only | The [review workstream](../../agent/roles/manager/review.md) on that integrated result, with claims checked against the code rather than against a CPU stand-in | rounds used: 0 of 1 |
| R Review rounds (at most 1 round, agreed with the owner; not agreed yet at D2). Independent final review after EX-7 of the frozen result and the per-journey dispositions, before anything is published or closed. Findings become rows R1.1 and later, directly below this one. | S | EX-7 and D2 | read-only | Rounds per the [review workstream](../../agent/roles/manager/review.md), run by the plan's manager: an activated case with no evidence, or a green claim resting on a CPU stand-in or a cache hit, is a finding, not a pass; an unactivated item is a recorded disposition, not a finding | rounds used: 0 of 1 |

A card's route sets model and effort only; reviews are the `RS` and `R` rows. Scope is a forecast of files and shared contracts, not an exhaustive list. The worker explains unexpected supporting edits, and whoever accepts the work checks the actual diff against the outcome, the proof and the restrictions below. Environment precondition, in every astrid-agent checkout: `bash scripts/worker-env/agent-setup.sh` builds `<checkout>.env` and `agent-pytest.sh` exits 3 without it, and it runs under `env -i`, so no proof may depend on an opt-in variable. Both repositories prepend a lane `-m` in addopts and their guards fail only when nothing passed, so each card names its own selection and reads the executed ids back; where the lane default deselects a case it is named here.

## EX-1 — validate the incoming reproduction, and record what "pinned" means

**One new collected module** carries the fixtures: `tests/core/execution/test_nonrender_journeys.py` (new, astrid-agent), driving each journey through the real surfaces with generated input and no production edit. The confirmation per submitted item is the card's product; the read-only pin record is its other half.

```bash
bash scripts/worker-env/agent-setup.sh
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_nonrender_journeys.py
# then only the existing files the submitted items actually touch, for example:
bash scripts/worker-env/agent-pytest.sh -q tests/packs/timeline/test_cli_verify.py
```

Record, per submitted item: the journey, the revision it fails at, the surface it was driven through, and the first failing check — a failure confirming an incoming report, never a plausible cause and never a re-derivation of Plan 161's work. **An item with no failure at the pinned pair is written down as an unactivated disposition and goes back to the owner (D1); it is not a green result and it does not license a repair.** Validating a supplied failure and activating its repair are two steps: this card does the first, the owner does the second, and a case that needs only EX-4 is rehearsed here as closing on EX-4's own files alone — no other reproduction, plan or module required.

**Read-only, and no wait on Plan 161.** EX-1 writes no pin file: `astrid-agent/runtime.lock.json` and `astrid-runtime/tests/astrid-agent.pin` keep their own writers, this project holds no pin-writer role, re-pins nothing and competes with nobody. It records the pin set in [inputs.md](inputs.md#source-identities) after reading it, validates a reproduction that arrives as evidence, is read-only and disposable-workspace everywhere else, and does not fetch local-only probe branches. The incident pair's own revisions are diagnostics, never pins.

## EX-2 — helpers, classified by their real parent

Inventory first, repair second, and only for a helper a reproduced journey actually reaches: deferred Remotion validation and leases, the frame owner, the source and worker Git helper, and the script probes. A helper's parent decides whether it violates custody, so the classification is per helper and observed rather than assumed; worker grandchildren are never claimed as host children, browser startup stays lazy and the script sandbox is unchanged. A demonstrated gap is repaired through the operation that already exists — never a second mechanism beside it — and the render-path half of the same inventory stays with Plan 161's RR-4 and Plan 87's owner.

```bash
bash scripts/worker-env/agent-pytest.sh -q \
  tests/core/execution/test_deferred_remotion_startup.py \
  tests/core/execution/test_deferred_remotion_lease.py \
  tests/core/execution/test_remotion_frame_owner.py
```

## EX-3 — warm browser and lease disposal

The existing policy is idle release, not a new lifetime: a request's `lifecycle.idle_timeout_seconds` wins, then `ASTRID_WARM_IDLE_SECONDS`, then the holder's default. Prove the hard orderings before changing anything: expiry racing a new lease, expiry waiting on a holder lock, a failed release recorded while the slot stays occupied, an uncertain child not kept warm, and reuse only after retirement is proved. **Reuse is proved, not assumed:** two different uncached captures on the same project and toolchain show Node **and** the browser actually reused, with the outer task's wait observed, the next admission succeeding, the active stop running and idle expiry still firing — each beside a drained control. A cache hit, a `prepare` or a surviving Node alone fails the case. A closed channel is not cleanup proof, and the permissive assertions that say otherwise stay unchanged until the shared execution and receipt contract holder rules (ask the Lead to identify that holder, coordinating Plans 38 and 54/55, and record the ruling).

```bash
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/core/execution/test_warm_hold.py \
  tests/core/execution/test_remotion_host_session.py \
  tests/core/execution/test_warmrel4_http_worker_idle.py
```

The existing ids this card reads as fail-closed controls are `tests/core/execution/test_remotion_host_session.py::test_uncertain_child_is_not_kept_warm` and `::test_closed_child_channel_is_not_native_cleanup_proof`; the explicit empty `-m` is required where the lane default deselects, and the executed ids are read back. **The hosted comparison is mandatory before any retention or disposal change, not optional once the journey is activated:** the drained-versus-retained comparison runs on the owner-named hosted macOS venue as a receipt (D3, D5), the owner rules on it, and no Linux or CPU stand-in may stand in for it. Until that receipt and ruling exist the current lifetime stays exactly as it is — no disposal change, no retention change and no silent loss of warm reuse.

## EX-4 — the comparison after a save, and the retry

The save is the creator's work; the comparison is an extra that is allowed to fail on its own. Exercise **both comparison modes against one matching, clean, full-length managed fixture render — explicit and automatic, never a ranged preview**: a reflow and an edit touching four cuts, and force a capture failure after the save: the report is **edit saved, comparison not captured**, verification is retried, and the edit is proved not to be applied twice. The no-sweep path is checked too. Files: `astrid/sdk/timeline/check.py` (the one-shot verify), `astrid/core/cli/domain_timelines.py` (the flags), `astrid/packs/timeline/cli_verify.py`; existing test `tests/packs/timeline/test_cli_verify.py`; new collected module `tests/packs/timeline/test_cli_verify_retry.py` (new). No F55 guard and no render-path file is edited.

```bash
bash scripts/worker-env/agent-pytest.sh -q tests/packs/timeline/test_cli_verify.py tests/packs/timeline/test_cli_verify_retry.py
```

**Render-half limit, and what still closes.** The comparison needs a render that matches the edit. Where the pinned pair cannot complete a managed one, that half stays **blocked** — recorded against the render path's own owner, never accepted from a stand-in or a ranged preview — and it does **not** delay the card's independent half: the save, the **edit saved, comparison not captured** report, the retry and the single application are proved on the fixture render the card can produce.

## EX-5 — one state, five surfaces

Compare one expired, unsettled attempt through the SDK (`astrid/core/execution/reconciler.py`), the CLI (`astrid/core/cli/domain_tasks.py` `tasks follow`, `astrid/core/cli/task_progress.py`), the MCP tool (`astrid/mcp_server.py`), the chat prompt surface and the App. All five say the same thing, none invents a terminal state, and a narrow local `stuck` hint, a remote unknown outcome and a timeout stay distinct; editing and drafts remain available, with no blind retry, auto-clear or duplicate warning. The MCP guide is checked against the callable tool it describes. The App surface is named at dispatch from `banodoco/astrid-app` and is not pinned by this record.

```bash
bash scripts/worker-env/agent-pytest.sh -q \
  tests/sdk/test_expired_task_wait.py \
  tests/core/execution/test_execution_reconciler.py \
  tests/test_mcp_server.py
bash scripts/worker-env/app-test.sh <the App test file named at dispatch>   # astrid-app checkout
```

New collected module: `tests/test_task_state_parity.py` (new) for the cross-surface comparison; the three existing files above are extended, not replaced. Surfacing is the deliverable — a second state machine is not, which is the boundary `reconciler.py` states for itself.

## EX-6 — opt-in generation and the Wan controls

Use CPU fixtures for opt-in retained generation and for Wan startup failure and idle release, and migrate only the matches a reproduced journey reaches, through the shared operation. The shared execution and receipt contract belongs to Plans 54 and 55 (Move D): consume it through its actual holder and author none of it. No disabled route is activated, no default generation outage is inferred, and ordinary gated tasks, script execution, clip copy and cache paths, browser-only renders, Linux and Windows remain **controls**, never managed-macOS proof.

```bash
bash scripts/worker-env/agent-pytest.sh -q \
  tests/core/execution/test_generation_warm_session_sp3.py \
  tests/core/execution/test_warm_hold.py \
  tests/core/execution/test_warmrel4_http_worker_idle.py \
  tests/test_mcp_generation_parity.py
```

Record the executing host's platform with the result: a Linux CPU pass is topology evidence for the lifecycle, and it is not a claim about macOS, a rented GPU or the creator's own machine.

## EX-7 — accept the activated cases, then R

Rerun a selection **built from the activated cards only**, each including its own new module, on the frozen pinned pair — read the executed ids back, and record each item as **activated** with its evidence or as an **unactivated disposition**. An unactivated item is neither run nor treated as a finding, and no unactivated card's module is selected. Then the dispositions: no new fixture set, no permanent check removed, no owner media touched. Findings that change behaviour become rows below at the route their own risk needs.

```bash
# EX-4 alone — the case that closes with no other reproduction or module
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/packs/timeline/test_cli_verify.py tests/packs/timeline/test_cli_verify_retry.py
# EX-1 and EX-2, only if activated
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/core/execution/test_nonrender_journeys.py tests/core/execution/test_remotion_frame_owner.py \
  tests/core/execution/test_deferred_remotion_startup.py tests/core/execution/test_deferred_remotion_lease.py
# EX-3, only if activated
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/core/execution/test_warm_hold.py tests/core/execution/test_remotion_host_session.py
# EX-5, only if activated
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/sdk/test_expired_task_wait.py tests/test_task_state_parity.py \
  tests/core/execution/test_execution_reconciler.py tests/test_mcp_server.py
# EX-6, only if activated
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/core/execution/test_generation_warm_session_sp3.py tests/core/execution/test_warmrel4_http_worker_idle.py \
  tests/test_mcp_generation_parity.py
```

## Shared writers and scheduling order

A card that needs a shared file waits for that file's writer, or asks its owner first. These are scheduling orders, recorded in the `Depends on` cells too.

- astrid-agent `astrid/core/execution/warm_hold.py`: EX-3, then EX-6.
- astrid-agent `astrid/core/execution/remotion_host_session.py`: EX-3 alone; EX-2 reads it.
- astrid-agent `astrid/core/execution/remotion_frame_owner.py`: EX-2, then EX-3.
- astrid-agent `astrid/core/execution/reconciler.py`: EX-5 alone.
- astrid-agent `astrid/mcp_server.py` and the chat prompt surface: EX-5, then EX-6 for the generation parity reading only.
- astrid-agent `tests/core/execution/test_warm_hold.py`: EX-1 (reads), EX-3, EX-6; EX-3's edit lands first.
- astrid-agent `tests/core/execution/test_nonrender_journeys.py` (new): EX-1 authors it; EX-7 reruns it only if EX-1's case was activated.
- astrid-agent `tests/packs/timeline/test_cli_verify_retry.py` (new): EX-4 authors it; EX-4's own selection is what closes that case.
- Production files in EX-2 to EX-6: RS1 clears once, before the first of them is edited; shared files are serialized by this conditional ordering, not run in parallel by default.
- astrid-dev `plans/162-dependable-execution/inputs.md` Source identities: EX-1 alone, as a read-only record. No card here edits `astrid-agent/runtime.lock.json` or `astrid-runtime/tests/astrid-agent.pin`: those keep their own writers and this project claims no pin-writer role.

## Dependencies and what waits

- **True waits.** An activated card waits on EX-1's confirmation of its own supplied item and on RS1's clearance: without a confirmed failure on a pinned pair there is nothing to repair, and the pin must be real before a repair is attributed. RS1 waits on EX-1 and D2; EX-7 waits on the cards that were activated; R waits on EX-7 and D2. No card waits on Plan 161, on Plan 163 or on another card's module.
- **Eligible now, unpinned.** EX-1's validation of the submitted items, read-only and disposable-workspace work.
- **Held, not weakened.** A cross-cutting issue (a shared contract, a lifetime or an ownership change) is not a card here: it stops at the owner for its own ruling (D4), and the affected path is held meanwhile — no arbitrary supervision, no second mechanism and no quiet downgrade.
- **Nothing closes early.** A green existing suite, a clean code reading, or EX-1's failure alone closes nothing; the repair and its negative case are what a journey is accepted on.

## Owner decisions that gate cards

- **D1 activation:** per submitted item, on its own confirmed failure, with its own owner scope decision; validation is a separate step from activation, an unactivated item is a disposition and not a finding, and **no activation is implied by this file**.
- **D2 review budget:** RS1 at most one round after EX-1 and R at most one round after EX-7; not agreed, so neither round runs yet.
- **D3 warm browser and reuse:** the drained-versus-retained comparison on an owner-named hosted macOS venue and the owner's ruling are **mandatory before any retention or disposal change**, with two uncached captures proving Node and browser reuse; no silent loss of warm reuse, and no change from a CPU stand-in or a cache hit alone.
- **D4 cross-cutting issues:** held for their own owner ruling — likely [Plan 163](../163-process-ownership-architecture/plan.md) — rather than repaired inside a journey card.
- **D5 venue and data:** generated fixtures and public pinned revisions only; no owner media, private logs or machine-specific data, and any hosted comparison's spend is decided separately.

## Scope boundaries and closure

- **This file is the non-render consumers only.** The managed macOS render, its pin writer, stage oracles and review rounds stay with [Plan 161](../161-managed-render-recovery/plan.md); new process-ownership machinery is [Plan 163](../163-process-ownership-architecture/plan.md)'s and no card here presupposes it.
- **No `#6795` worklist item is closed, edited or replaced**, F54 stays open under the [routing](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8252425083) for Plan 38 and the `fixes` lane, and the F55 timing guard is consumed from its own owner and repaired by nobody here.
- **Presentation:** `queued`, `Unassigned`, no priority, no release membership, no contribution request, no start; `plans/priority.md` is untouched and no branch is named here as authorized.

## Restrictions on how this runs

- No live-installation edit, no deletion of owner media, artifacts or permanent checks, no cleanup of an installed tree, no rsync, no git mutation and no publication; the only deletion is scratch this project's own authors add in a disposable workspace.
- Every card names its own `-m` selection and reads the executed ids back; nothing runs a broad suite, and no proof depends on a variable `env -i` drops.
- No silent downgrade, no second mechanism beside the existing operation, no restart or replacement while ownership is uncertain, no fabricated success, and no exit read as retirement.
- Nothing here authorizes execution, a start, a lane, a priority, a release placement, a budget or a review round.

## Claims left to qualification

- **macOS, rented GPU or creator-machine behaviour:** any card here proves code on CPU fixtures in a Linux or local session only; the warm-reuse host behaviour needs the owner-named comparison (D3), and the App leg runs where the App runs.
- **The App surface**, named at dispatch, is proved on that repository's own runner, not inferred from the CLI or MCP parity result.
- **No set-wide claim is made.** Each activated case is accepted on its own evidence at EX-7 on the frozen pinned pair, an unactivated item is a recorded disposition, and no card here asserts that another consumer, module or plan is fixed.
