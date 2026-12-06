# Task Deployer

**Project:** Task Deployer

**Goal:** One deployer session keeps up to a set number of worker chats busy across every opted-in lane, while each lane's orchestrator does all the judgement, so per-plan manager sessions are no longer needed.

**Status:** queued

**Owner:** Hannah

**Estimate:** 1–2 days of tool and document work, then a one-day pilot on one lane.

**Waiting on:** The owner's placement of the run (the H3 lane pilot is recommended) after the sense-check.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision role:** Foundational enabler — it cuts the standing cost of running many plans at once (today one manager session per plan, each polling twice an hour) without changing how a card is written, worked, proved or merged.

## Outcome and scope

Today every active plan has its own manager session. It opens ChatGPT chats for Ready cards, relays messages, and closes cards. Most check-ins find nothing to do, and the number of managers is what hits the account's limits.

After this plan:

- **Orchestrators** (one per lane, four or five plans each) do all the judgement. They keep task rows dispatchable, accept or return READY-PROOFs, merge and close cards, answer BLOCKED, and run reviews.
- **One deployer** does only the mechanical part. Every 30 minutes it frees finished slots, relays the orchestrators' replies into the right chats, nudges silent chats, and opens new chats for Ready cards up to a cap.
- **Worker chats** are unchanged: one card, READY-PROOF or BLOCKED, then stop.

The queue is not a new list. It is the cards `task ready` already reports as READY in opted-in plans, in priority order. The orchestrator steers it with the row states that already exist (dependencies, holds, waits). A card's start message is generated from its row, so nothing has to be kept in sync.

Out of scope:
- reviews (RS and R rows stay with the orchestrator);
- landing plan PRs (the Lead);
- automatic chat creation without the browser;
- any change to the worker's own procedure.

## Existing work and decision

The pieces exist. `task ready` gives READY/HELD/WAITING; `task claim --holder` records who holds a card; workers post READY-PROOF and BLOCKED on boards; `task close` already accepts `--as orchestrator` where a lane brief grants merge authority; `boards.py inbox` and the health signals read posts by sender. The manager's [task start message](../../agent/roles/manager/chatgpt-chats.md#task-start-message) is already a template filled from the card row. This plan adds three small commands and one role page, and moves the managers' dispatch work to one session. See [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

DP-1 (`deploy status`), then DP-2 (`deploy next` with the cap) and DP-3 (`deploy release`), then DP-4 (the deployer role page and the orchestrator changes), then the DP-5 pilot. Critical path: DP-1 → DP-2 → DP-4 → DP-5 → R. See [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** `tasks.md` rows on `main` (task ids, Scope, Focused proof, Progress holders), lane briefs (plan branches, roles, priority), and the plan boards' posts.

**Produces:**
- `python3 scripts/astrid_dev.py deploy status|next|release`;
- a `[deploy]` section in `otto.toml` (`max_active`, `per_lane`, `lanes`);
- `agent/roles/deployer.md`.

The deployer keeps no state of its own. A fresh deployer session reads the same rows and boards and carries on, so no handoff is needed when one stops.

## Completion

In the pilot lane for one day:
- no per-plan manager runs;
- at most `max_active` worker chats are active at any time;
- every card that reaches READY is started within one tick of a free slot;
- every READY-PROOF and BLOCKED is picked up by the orchestrator within its next check-in;
- every card ends closed, returned to its chat, or released with a reason.

Negative cases: `deploy next` refuses beyond the cap; a released card returns to READY; a chat silent for two hours is nudged once and then flagged to its orchestrator.

Limits: chats still open in the browser through one Codex-app session; account concurrency must be at least `max_active`.
