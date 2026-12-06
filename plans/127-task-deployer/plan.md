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

- **Orchestrators** (one per lane, four or five plans each) do all the judgement. They keep task rows dispatchable, take READY-PROOF and BLOCKED from the plan boards, merge and close cards, reply to holders, start reviews and open plan PRs.
- **One deployer**, a new role with no judgement, does only the mechanical part on a tick every 10 minutes. It confirms starts, relays orchestrator replies into the right chats, nudges silent chats, and opens at most 2 new chats per tick, never above 6 open writers.
- **Worker chats** are unchanged: one card, READY-PROOF or BLOCKED, then stop.

**The queue** is not a new list. It is the cards `task ready` reports as plain READY among the deployer rows the lane brief names for each active plan, in lane order, then `plans/priority.md` order, then row order. The brief is where the owner's starts and holds already live. A card goes to the orchestrator instead when it says "check by hand", is CHECK, is a review row, or does not name exactly one repository, branch, base and proof. The orchestrator steers the queue with the row states that already exist. A card's start message is generated from its row, so nothing has to be kept in sync.

**The slots.** Every held, unclosed card uses a slot until its chat stops: active, blocked (a blocked chat may keep working), stale and unconfirmed starts all count. A READY-PROOF frees the slot, because the worker contract says the chat stops there; a release frees it too. A reply that restarts a stopped chat needs a slot again, so the same gate admits resumes (first) and new starts. Openings are the lower of the cap and the spare chats the account shows at that tick.

**What every post means.** All posts go on the plan board with the existing types.
- `RESERVATION`: claim (posted by `task claim`).
- `ACK` replying to the RESERVATION: chat opened, with its link and base SHA.
- `READY-PROOF` or `BLOCKED`: from the chat.
- `RESUME` to the holder, replying to that post: the orchestrator's answer or send-back.
- `ACK` replying to the RESUME: delivered.
- `MERGED`: closed.

Claims, releases and closes go on one pending progress branch per lane, so the next tick reads them before they merge. Any card's state can be read from that branch and these posts, so a restarted deployer carries on.

**Quiet ticks.** A tick with nothing to do runs `deploy status`, which prints `idle`, and stops. The deployer posts a STATUS only when something changed, and at least hourly.

**Who does what.** The deployer is a new role ([its page](../../agent/roles/deployer.md) comes with DP-4). The orchestrator stays one role, with a section for lanes with a deployer. Each check-in it does the following:
- takes proofs in, merging and closing them or sending them back;
- answers blocks;
- keeps each of its plans' queues full, by finding why a plan has no READY card and fixing its rows;
- handles routed cards, reviews and plan PRs.

It uses cheap helpers for mechanical reads. The manager role stays only for lanes without a deployer. The Lead watches orchestrators and the deployer through health signals and cards closed per lane.

Out of scope: reviews themselves (still the RS and R rows), landing plan PRs into a release (the Lead), automatic chat creation without the browser, and any change to the worker's procedure.

## Existing work and decision

The pieces exist. `task ready` gives READY/HELD/WAITING; `task claim --holder` records who holds a card; workers post READY-PROOF and BLOCKED on boards; `task close` already accepts `--as orchestrator` where a lane brief grants merge authority; `boards.py inbox` and the health signals read posts by sender. The manager's [task start message](../../agent/roles/manager/chatgpt-chats.md#task-start-message) is already a template filled from the card row. This plan adds three small commands and one role page, and moves the managers' dispatch work to one session. See [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

DP-1 (who may act, and `task release`), DP-2 (`deploy status`), DP-3 (`deploy next`), DP-4 (role pages, launch message and lane-brief lines), then the DP-5 pilot on the owner's go, then R. Critical path: DP-1 → DP-2 → DP-3 → DP-4 → DP-5 → R. See [tasks.md](tasks.md).

## Interfaces and handoff

**Consumes:** `tasks.md` rows on `main` (task ids, Scope, Focused proof, Progress holders), lane briefs (plan branches, roles, priority), and the plan boards' posts.

**Produces:**
- `python3 scripts/astrid_dev.py deploy status|next` and `task release`;
- a `[deploy]` section in `otto.toml`: `max_active` 6, `new_per_tick` 2;
- a lane-brief line naming the deployer, its plans, and the orchestrator's merge and review authority;
- `agent/roles/deployer.md` with its launch message.

The deployer keeps no state of its own. A fresh deployer session reads the same rows and boards and carries on, so no handoff is needed when one stops.

## Completion

In the pilot lane for one day:
- no per-plan manager runs;
- never more than `max_active` open writers, and never more than `new_per_tick` starts in one tick;
- a READY card starts within one tick of a free slot;
- every RESUME is delivered within one tick;
- every READY-PROOF and BLOCKED is answered by the orchestrator within its next check-in;
- every card ends closed, resumed or released with a reason.

Measures: cards closed, peak open writers, time from READY to started, stale and release counts, missed replies, holders left unresolved, and Codex runs used against the retired managers' runs.

Negative cases:
- `deploy next` refuses beyond the cap;
- a claim with no start ACK is found on the next tick and either confirmed or released;
- a second release of the same card refuses;
- a chat with no post and no branch push for 2 hours is nudged once, then flagged.

Limits: chats still open in the browser through one Codex-app session; the account's free chats, not the setting, bound the cap.
