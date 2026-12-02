# Workflow transitions

**Project:** Workflow transitions

**Goal:** Otto gains a third generic registry, **transitions** (a named command that validates through guards, then acts through idempotent effects, with `--dry-run` and a receipt), and astrid-dev declares its plan, task, review and move checkpoints on it, so managers, orchestrators and the Lead keep records and boards in the documented format without new process. The elegance bar: a small engine with four concepts (transition, guard, effect, receipt), no workflow language, and astrid-dev only declares.

**Status:** active

**Owner:** `r17-p117-manager`, a Codex manager (Terra, effort High) under the workspaces lane orchestrator — assigned by the owner, 1 December 2026

**Estimate:** About 4 engineering days (3–5), across two repositories: the Otto engine and generic effects, about 1.5; astrid-dev's declarations and tests, about 1; the Otto pin and wiring, about 0.5; docs and agent tests, about 1. Reviews are inside these figures; an Otto release is needed between the engine and the pin.

**Waiting on:** nothing for WF-1 and WF-2 (Otto). WF-3 to WF-6 wait for the review stop, a tagged Otto release carrying the engine, and Plan 114's landing on `main` after Release 16 is announced. The Otto work needs a tagged Otto release before WF-4 pins it, as [Plan 113](../113-cloneable-workspace-template/plan.md) does; [Plan 114](../114-dev-declares-its-structure-once/plan.md) is moving scripts onto `scripts/workspace.py`, so the new declarations read paths through it once it has landed.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [CA-005 — one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary): the process has one record per fact, and the tooling keeps the records in step.

## Outcome and scope

Today a manager hand-writes the same records at every checkpoint: Progress cells, the `closed:` line, the coordination board and its RESERVATION, READY-PROOF and MERGED comments, the review counter, the move marker. Each is a documented format ([start-session](../../agent/shared/workstreams/start-session.md), [close-task](../../agent/shared/workstreams/close-task.md), [review](../../agent/roles/manager/review.md), [move-to-release](../../agent/shared/workstreams/move-to-release.md)), and each drifts when a session is rushed or restarts. Owner, 1 Dec 2026: "light-level automation, just to make sure that everything's in the right place, structured the right way."

**The abstraction.** astrid-dev already builds on Otto, which has two generic registries: **checks** (validate) and **views** (generate). This adds a third, **transitions**: "validate, then act". A transition is a named command with:

- **arguments;**
- **guards:** preconditions that reuse registered checks or small predicates and refuse with a list of what is missing;
- **effects:** idempotent actions (write or update a record from a template, tick or update a table row, create a GitHub issue, post a standard comment);
- **`--dry-run`,** which prints every edit and post and performs none;
- **a receipt:** what was checked, changed and posted, safe to paste on a board.

Otto owns the engine and the generic effects. astrid-dev only declares, through `register_dev_transitions` in `scripts/otto_dev.py` beside `register_dev_checks` and `register_dev_views`:

| Transition | Guards (the documented rule each enforces) | Effects | Run by |
| --- | --- | --- | --- |
| `plan new <slug>` | slug free; next number ([plan workstream](../../agent/shared/workstreams/plan.md#steps), step 5, the three templates) | the folder from the templates; catalog refresh | the planner ([plan workstream](../../agent/shared/workstreams/plan.md)) |
| `plan ready <plan>` | exactly the plan workstream's [Readiness](../../agent/shared/workstreams/plan.md#readiness) list, made programmatic: no Pending marker left, real prior-art, an agreed Review rounds line, review rows with maxima and `rounds used: 0 of N`, a test inventory and focused proofs, a Run start or Accountable | Record the completed Readiness checklist and its date in `inputs.md`; leave Status `queued` | the planner, after the owner (or the Lead under delegation) has agreed the open decisions |
| `plan claim <plan>` (alias `manager launch`) | Status `queued` with a recorded, still-valid Readiness checklist; `review-limits` passes ([run contract](../../agent/shared/run-contract.md#review-and-promotion-boundaries)) | accountable session recorded; board issue created in the [start-session](../../agent/shared/workstreams/start-session.md) format if none; start message with the review budget in the receipt | the lane's orchestrator; outside a lane, the Lead ([orchestrator](../../agent/roles/orchestrator.md)) |
| `task claim <plan> <card>` | dependencies merged; no other holder | holder in the Progress cell; RESERVATION | the plan's manager, when it dispatches the card, naming the writer |
| `task close <plan> <card> --run <id> --merge <sha>` | a passing focused-proof run for the merged head, and the merge is on the plan branch ([close-task](../../agent/shared/workstreams/close-task.md)) | row ticked; `closed:` line; MERGED | whoever merges tasks into the plan branch: the plan's manager, unless the lane brief names someone else ([close-task](../../agent/shared/workstreams/close-task.md)) |
| `plan complete <plan>` | every row closed; the final review accepted or closed at its limit with its blocking rows done; the plan PR merged into the release branch ([land](../../agent/shared/workstreams/land.md)) | Status to done; completion evidence linked; board closed with a closing STATUS | the plan's accountable agent: the lane's orchestrator in a lane, else the plan's manager |
| `submit <format> <file>` | the document has every field its declared format requires (the format is the template or brief the workstream already prescribes) | filed where that format goes: posted on the board, and recorded in the plan where the format says so | the author of the document (a worker, manager, reviewer, orchestrator or the Lead) |
| `review start <plan> <row>` | below the row's maximum; covered cards merged; reviewer wrote none of the covered code ([review](../../agent/roles/manager/review.md)) | `rounds used` incremented | the plan's manager ([review](../../agent/roles/manager/review.md)) |
| `review verdict <plan> <row> <file>` (a `submit` of the verdict format) | a started round; the verdict document has ACCEPT or HOLD and each finding as a task card with its fields ([review brief](../../agent/roles/manager/review.md#the-reviewer-brief)) | verdict posted and recorded; findings become `R<k>.<n>` rows; row closed on ACCEPT or at the limit once blocking rows are done | the reviewer, or the plan's manager posting it verbatim for a reviewer that cannot post |
| `plan move <plan> --to <release>` | `release-carry` passes after the edit ([move-to-release](../../agent/shared/workstreams/move-to-release.md)) | marker and `continue` ref written; posts on the boards concerned | the release's Lead ([move-to-release](../../agent/shared/workstreams/move-to-release.md)) |

**One role answers for each transition** (the Run by column), the same role the workstream already names; the tool refuses a run whose session is not recorded in that role for the plan, so a worker cannot close its own card and a manager cannot move a plan between releases.

**Why claim and close, and no `ready` step.** `task claim` stops two writers taking the same card. `task close` is the one bookkeeping moment a card has: its proof and its merge are checked together and the row, `closed:` line and MERGED post are written at once. A worker's "ready" is not a transition: it is a board message (a `submit` of the READY-PROOF format, or plain text from a ChatGPT worker), and the manager's `task close` is where it is verified. Cards close one by one as each merges into the plan branch; `plan complete` closes the project once every row is closed and the plan has landed.

**Documents are formats, not transitions.** A review verdict, a STATUS, a BLOCKED or REQUEST, a READY-PROOF and a closing report are each a document with a format the workstreams already prescribe. `submit` is the one generic way to file any of them: it checks the required fields, then posts and records it. A new format is a template, not new code.

Design rules: every transition is idempotent and has `--dry-run`; it writes the text the workstreams already prescribe, from templates; it posts through `gh api` REST only; it never merges code or decides scope, because judgment stays with the roles; it is for shell-capable sessions (ChatGPT workers keep working from the documents). Not included: new process, states or board message types; a workflow language, conditions or loops; a service or GitHub App. After it lands the workstreams say "use the tool for these transitions" (WF-5) and agent tests cover them (WF-6).

## Existing work and decision

Extend Otto's pattern rather than add a tool: the registries, the adapter registration in `otto.toml` (`checks.register`, `views.register`) and the parsers already exist, and astrid-dev already has the guards as checks (`review-limits`, `release-carry`). The only new thing is the third registry and its effects. The evidence, alternatives and the owner's request are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

1. **Otto: the engine (WF-1) and the generic effects (WF-2).**
2. **RS1** reviews the engine, the load-bearing part every transition uses.
3. **An Otto release,** then **astrid-dev's declarations (WF-3) and the pin and wiring (WF-4)** (WF-3 can be written against the engine's branch and merged after the pin).
4. **Workstream edits (WF-5), agent tests (WF-6)**, then the final review **R**.

[Tasks](tasks.md). Recording this plan authorizes no implementation.

## Interfaces and handoff

**Consumes:** Otto's checks and views registries and its adapter registration; astrid-dev's checks `review-limits` and `release-carry`, `scripts/boards.py` (`api`, `parse_posts`) and the three project templates; the posting formats in the four workstreams.

**Produces:** in Otto, a transition registry, runner and generic effects, released as a tag; in astrid-dev, `register_dev_transitions` in `scripts/otto_dev.py`, the Otto pin that carries it, workstream pages that name each transition, and agent tests.

Limit: the tool reads and writes records; it cannot tell whether a proof is good or a review fair. It refuses on missing facts, never on judgment.

## Completion

- **Round trip on a scratch tree:** `plan new`, fill, `plan ready`, `plan claim`, then `task claim` and `task close` for a card, `submit` of a STATUS, and a full `review start` and `verdict` round, through the Otto engine, each leave records that pass `astrid_dev.py check` and match the documented text; a second run changes nothing; `--dry-run` writes nothing and posts nothing; the receipt lists what was checked, changed and posted.
- **Negative cases:** each refusal in the list above fires with a message naming the fix: a plan with Pending fields, review past the maximum, a card with an unmerged dependency, a merge not on the plan branch, a reviewer who wrote covered code, `review-limits` failing at claim.
- **Guards are the rules:** `plan ready` fails on each Readiness item with that item named; each other guard's message links the rule it enforces.
- **Posts:** every post goes through `gh api` REST, verified by a fake that rejects anything else; none is made in a dry run.
- **Docs and agent tests:** each workstream names its command, and the agent tests for them pass.

Limits: live GitHub posting is proved against a fake and one real scratch issue, not against every board in use.
