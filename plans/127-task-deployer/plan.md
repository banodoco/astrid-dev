# Task Deployer

> **27 Dec 2026 (Owner-approved pre-Final split, [#6098/8127783753](https://github.com/banodoco/astrid-dev/issues/6098#issuecomment-8127783753)):** Paused preserving unverified live-proof `claims left` on `DP-7` (live `N+X` + `codex`→Modal GLM `wire_api`/effort smoke on `scripts/unit_helper.py`) and `DP-8` (retired-host `dependable-orchestrator` `codex-hold.sh` keep-alive smoke); all 24/24 Dev code rows (`DP-7` `#5482@e3de9d03`, `DP-8` `#5481@2e198153`) landed `[x]`. **Custodian:** `fixes-orchestrator` (`#4423`) / Chairman (`peteromallet/2nd-Renaissance-Man#1`) for shared machinery verification. **Restart condition:** named session runs the live `DP-7` Modal/GLM smoke and Chairman/owner records disposition/retirement of the retired Claude Cloud `DP-8` smoke before closing `done`.

**Project:** Task Deployer

**Goal:** The commands know about deployers and orchestrators, so a lane runs on one deployer and its orchestrator with mechanical checks done by tools, not by reading boards by hand.

**Status:** paused

**Owner:** fixes-orchestrator

**Estimate:** 4–5 task-days (3 X, 3 N), about 2 calendar days with parallel chats, plus one review round.

**Waiting on:** Nothing: the owner's go is recorded; the Lead claims and dispatches.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision role:** Foundational enabler — it cuts the standing cost of running many plans at once (one manager session per plan) without changing how a card is written, worked, proved or merged.

## Outcome and scope

The deployer model already runs on the H3 lane, using documents only: [the deployer role](../../agent/roles/dispatcher.md), [its tick](../../agent/roles/dispatcher/chatgpt.md) and [switching a lane](../../agent/shared/workstreams/switch-to-dispatcher.md). It works, but it rests on three hand-made props:

- **The deployer is recorded as each plan's "manager"** in the H3 brief, and passes manager checks only because its session name ends in `manager`.
- **Its checks are done by eye.** Which cards are free, who holds what, whether a READY-PROOF passes the mechanical check: all of it is read off boards by hand.
- **Recovery is by memory.** No command releases a dead chat's card, and health counts stopped managers as silent.

This plan replaces those props with general capabilities that any lane, manager-run or deployer-run, can use. It adds no deployer-only script.

- **Roles in the guards.** A lane brief's Deployer line authorizes that session to claim, release and accept; the orchestrator activates plans and starts reviews without a manager.
- **One accept command.** It runs the mechanical acceptance from the deployer tick, fast-forwards the plan branch and closes, in one safe-to-rerun step.
- **Holders and capacity in `task ready`.** It shows who holds each card and in what state, and admits resumes before new starts under one cap.
- **`task release`.** It hands a held card back with a reason.
- **Holder states in health.** It flags overdue proofs and blocks, and skips sessions the brief records as stopped.
- **Recovery records.** A chat's link, head and last delivered reply are on its plan board in a form the tools read, so a new deployer carries on.
- **Pages that use them,** including who publishes progress PRs and a fixed dead-chat rule.

Cross-plan dependencies already resolve in `task ready`; the remaining "check by hand" cards come from prose Depends cells, which the orchestrators rewrite as card ids (DP-6).

Out of scope: reviews themselves, landing plan PRs into a release (the Lead), opening chats without a browser, and any change to the worker's procedure.

## Existing work and decision

`task ready` gives READY/HELD/WAITING/CHECK; `task claim --holder` records the holder; `task close --merge --run` accepts a run on the merge or a descendant, which is what makes accept-by-fast-forward work today ([close a task](../../agent/shared/workstreams/close-task.md)). `boards.py inbox` and `board_health.py` read posts by sender. See [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

DP-1 (roles) first. Then DP-2 and DP-4, with DP-5 independent; then DP-3; then DP-6; then R. The minimum before a second lane switches is DP-1, DP-2, DP-3, DP-4 and DP-6. Critical path: DP-1 → DP-3 → DP-6 → R. See [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** `tasks.md` rows, lane briefs (the Deployer line, plans, authority, stopped sessions), plan board posts.

**Produces:** `task accept`, `task release`, `task ready --held/--free/--lane`, answer signals in `boards.py health`, the brief's Deployer line with its limits, and updated deployer and orchestrator pages that use them in place of hand checks.

## Completion

On the H3 lane for one day after DP-1 to DP-4 merge:
- no plan records the deployer as its manager;
- every acceptance is one `task accept`;
- the deployer's tick uses no hand read of a board to decide a start, a resume or an acceptance;
- health shows no stopped session as quiet and flags every proof or block older than 60 minutes.

Negative cases: `task accept` refuses a behind branch, a red or missing run, a wrong holder and a review stop, and a rerun after success changes nothing; a second `task release` refuses; a session not named in the brief cannot claim; `task ready` never admits beyond the cap.
