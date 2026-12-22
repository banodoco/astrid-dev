---
description: Sort a set of open bugs and frictions into fixes a sweep can verify, deeper causes that need discussion, work other plans own, owner decisions and closures; then write or extend a sweep plan.
skill: true
---

# Triage a set of issues

## When to use

When many reported problems need sorting at once: a release's issue list, a friction log from a real run, or a backlog area. For a single incident, use [Bug fixing](bugfix.md) instead.

## Outcome

Every issue in the set has one disposition and evidence for it. The fixes sit on a sweep plan's board, each with a check that fails today. The deeper causes have cause notes.

## Inputs

The issue set and its source, the product checkouts at the target release branch, the active plans that might own an issue, and the owner's authority for filing, labelling and closing.

## Procedure

Collect the release's issues, scout each one cheaply, group the results by cause, give each one disposition, rank them by harm, then write the board.

## Completion

A sweep pack, or new rows on an existing one, that a manager can run without re-reading the issues. Cause notes are filed. Owner questions are listed in `inputs.md`.

Enter through [astrid-dev](../../start.md) and its [domain map](../domains.md). Terms follow the [glossary](../glossary.md). Use [Otto's intake triage](https://github.com/banodoco/otto/blob/3518cfada9c412b762cca59939adad81da3b2213/otto/starter/agent/triage.md) for the shared type, authority, disposition and project-link rules. The steps below apply them to Dev's release sweeps; Dev's existing release routing and permission rules still apply.


## Cross-release front door (`#5476`)

Every incoming cross-release item — Friction Scout finding, cross-release contributor PR/issue, bug report or vision-gap intake — lands on the Initiative Lead board **`#5476`** (`board: initiative lead — Astrid Programme & Cross-Release Intake`) first and resolves to **exactly one** terminal home. Route each item by [Otto's programme-triage first-match rubric](otto:workstreams/programme-triage#the-first-match-rubric) — read down its seven steps and take the **first that matches**, because the order runs cheapest and most reversible first and only its last owner step asks the owner. Dev names only the terminal home each matched outcome lands in; it adds **no second rubric**:

| # | Outcome | Terminal home |
| --- | --- | --- |
| 1 | **Fix now** — bounded, verifiable, this session/next green | PR merged to the owning repo `main` (shared `astrid-dev` plumbing/records PRs here; product fixes route via Outcome 2 or 3), issue closed with merge SHA |
| 2 | **Assign to R18** — belongs to the running release | Standing intake row on `#4341` (`release:18`) |
| 3 | **Assign to R19** — belongs to the next release | Standing intake row on `#5140` (`release:19`) |
| 4 | **Defer** — real but not now | R20/backlog (`backlog` label), read at triage |
| 5 | **Decline** — not real / out of scope | Closed with an explicit reason |
| 6 | **Escalate to Peter** — scope, spend, machine, publication, or a scope decision | Single consolidated recommendation to `@peteromallet`, flagged separately |

**Front-door rules:**
- Never spray an item across lane boards and never write an item directly into `plans/*/inputs.md`.
- An item is only routed once it carries a **row link**, **closure proof (merge SHA)**, or **dated next check** — never assert a release placement that the target Release Lead has not accepted.
- Use `python3 scripts/boards.py` as the canonical board discovery surface (`find_boards` discovers `#5476` alongside live release and lane boards) before assigning or rerouting sweep items.
- Run `python3 scripts/boards.py health initiative --only untriaged` on a 24 h cadence to surface open issues older than 24 h lacking `backlog`, `planned` or `claimed` (with pending `idea`s counted separately; a failed read reports `unknown` and exits non-zero rather than passing silently).

**Calibrate the front door.** A rubric is a claim about where items belong, worth only what its placements prove. Recalibrate on [Otto's fixed loop](otto:workstreams/programme-triage#calibrating-the-rubric) rather than defending the wording:
- Score up to **twenty new resolved placements** a week, retaining incomplete samples until twenty are scored, and reconcile each placement once.
- Score the **misfires, not the total**: a placement that ended somewhere the matched step would not have sent it — routed to the owner when the release step would have taken it, filed on a lane that could not merge it, carried when it should have been closed.
- **Amend at the threshold.** Two or more misfires in twenty is a rubric fault, not twenty item-specific mistakes: change the offending step in Otto's programme triage and re-run the loop on the next twenty. One misfire is noise; a repeated one is a missing rule.
- **Record the amendment, not the argument.** The loop's product is a shorter, sharper rubric with its evidence, never a longer thread about individual items.

## Steps

1. **Collect the release's issues.** For a release, the set is:
   - every open issue labelled `release:<NN>`;
   - every open issue labelled `plan:<P>` for a plan in the brief's Included plans;
   - every open `bug`, `observation` and `usertest` issue filed since the previous release's cut;
   - the friction logs from that release's real runs.

   Search before adding: one issue per problem. Record the query and the count in the board's Intake.
2. **Scout.** Give chunks of about 25 issues to read-only `N` helpers, all with one brief. For each issue, a helper records:
   - whether it is still real at the target branch, with file:line evidence or the merged fix;
   - a probable fix area;
   - one fixed-check, as the [sweep board](../../roles/manager/sweep.md#the-board) defines it;
   - a route;
   - the proof kind and proposed `Kept` value (`yes` or `no`);
   - whether it can be fixed and verified alone.

   Their rows are evidence to check, not a verdict.
3. **Group by cause before choosing,** with [Synthesize, don't react](improve.md#synthesize-dont-react). A group is a **cause** when:
   - its issues share a root that no single local fix removes;
   - its area was fixed before and broke again;
   - a fix would add another special case;
   - it would need a contract, schema or boundary to change.
4. **Give each issue one disposition.** Take the first that applies:

   | Disposition | When | Where it goes |
   | --- | --- | --- |
   | **Close** | It is already fixed, or not a bug | Verify it on the target branch, then close it with that evidence. It stays off the board |
   | **Owned** | An active plan's task covers it | Link the task on the issue |
   | **Decide** | It needs the owner's choice first | `inputs.md` owner questions |
   | **Cause** | It matches step 3, or would need `S` | A cause note, then the board's Causes table |
   | **Fix** | Otherwise | A row on the board |
5. **Write a cause note** as one `idea` issue. It records:
   - the symptom issues;
   - the parent idea, in one sentence;
   - its kind;
   - what fixing symptom by symptom would cost;
   - two or three options, including doing nothing.

   A cause is settled by discussion, not by a wave. A [sense check](sense-check.md) critiques the options and the owner chooses. The choice routes it on to [Plan](plan.md), to [Gap](gap.md), or back to the board as ordinary items.
6. **Prioritise.** Order the Fix rows, the verify-and-close rows and the causes by harm first, using the Lead's [what blocks](../../roles/leader.md) list: lost or corrupted work, a broken install, update or rollback, wrong output on a real path, a project that won't open or save, or a broken promise of the release. Then order by how many people meet the problem on a first run, then by the cheapest check. The wave order follows this ranking. A cause that blocks several top-ranked fixes is raised with the owner first.
7. **Write the board.** Fill the board's `Kept` column with `yes` or `no` and the proof kind before a worker starts. A new sweep is a project. Follow [Plan](plan.md), copying the common pack from the [project templates](../../../templates/project/) and the board from the [sweep template](../../../templates/project/sweep/). Rows added to a running sweep are a progress change by its manager.
8. **Report the pyramid** to the owner: counts by disposition, the causes with their options, and the decisions needed. Do not hand over the raw list.

Filing, labelling and closing follow the [contribution workflow](../../../docs/contribution-workflow.md#issues). Triage authorizes no fixes and no runs ([run contract](../run-contract.md#scope-source-identity-and-state)).
