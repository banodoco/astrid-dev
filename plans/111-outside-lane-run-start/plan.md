# Start a run outside a lane

**Project:** Start a run outside a lane

**Goal:** The owner says once which plan to start and who manages it, and one preparation step checks the run can start, asks only what is still open, records a complete `Run start`, creates the manager session and hands back the three-part launch line.

**Status:** active

**Owner:** The Plan 111 Codex manager, hosted in and answered for by session `session_011EzfVz36HWvaAAYCWA8ow8` (the planning session), started 28 November 2026

**Estimate:** 3.5–5 engineering days (contract and template 0.5, procedure and de-duplication 0.5, structure check 0.5, preflight command 1–1.5, `meta` issues for process friction 0.5–1, a lower bar for holding planning PRs 0.25, first use on Plan 110 0.5); re-size at review.

**Waiting on:** —

**Run route:** astrid-dev-only

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision role:** Foundational enabler — the release process itself. A single plan run outside a lane should be as hard to start wrongly as a lane run: one definition, one template, one check, and a preflight that finds blockers before a manager starts.

## Outcome and scope

**Draft scope — the owner asked on 28 November 2026 for a path to start a run outside a lane, after the Plan 110 handoff was hand-written and wrong ([#2118](https://github.com/banodoco/astrid-dev/issues/2118)). The owner also asked that friction in astrid-dev itself be filed as GitHub issues labelled `meta`, instead of process-ledger files. Critique and greenlight are pending. This plan authorizes no implementation.**

### End state

1. **The owner says it once,** in the session preparing the run: "Start Plan <PP>; a new session manages it" (with Codex workers by default).
2. **One preparation step** (the outside-lane branch of `start-session.md`, backed by `python3 scripts/astrid_dev.py run prepare <PP>`) checks, and changes nothing:
   - the plan is merged on `main`, and how many commits touched its task scopes since the SHAs in its Source identities;
   - open owner decisions, and whether the critique is recorded;
   - release placement, and that every branch the run needs exists in each repository (or the plan declares `Run route: astrid-dev-only`, or a repository's landing rule says it has no release branches);
   - every repository the plan changes is reachable from the session;
   - other active plans and lanes whose task scopes name the same paths.
3. **It asks the owner only what is open,** in one round, each item with a recommendation: release, manager route, open decisions, whether the critique runs before the run or as its first unit, advisor, check-in cadence.
4. **It writes a structured `Run start`** to the new template: Go (the owner's words, date, link), Covers, Plan SHA, Accountable session and route, Workers (Codex or Claude), Release and landing per repository, May do alone, Needs the owner, Advisor, Check-ins. It merges that by the normal planning PR.
5. **It creates the manager session** with the repositories, model, permission mode and skills `start-session.md` lists, and a placeholder prompt, and records the session id on `Run start`.
6. **Only once the `Run start` PR has merged on `main`,** it hands the owner the three-part launch line to paste (or, for a Codex manager hosted in the session, starts it with the one-line start message). Never before: an unmerged `Run start` makes the manager's start check refuse. The manager's existing start check then passes.

A check fails a plan whose `Run start` is not `Pending`, not a lane pointer, and is missing a field.

### Included

- The `Run start` field contract in `templates/project/inputs.md`, and the run contract's "Who answers for a run" pointing to it.
- The outside-lane procedure in `agent/shared/workstreams/start-session.md`.
- De-duplication: `agent/roles/orchestrator.md` "Path 1" step 3 and "The start message" become pointers; `agent/roles/manager/whole-project.md` reads its brief from `Run start`.
- A landing rule for repositories with no release branches (D2), recorded once in `agent/shared/pipeline.md`.
- The structure check and the `run prepare` preflight, with tests.
- Process friction in astrid-dev itself is filed as a GitHub issue labelled `meta`, from a `meta` issue form. `docs/ledger/` becomes a frozen archive, as `docs/process-ledger.md` already is, and its check refuses new entries. Every instruction that says to add a ledger entry points to the form instead.
- A lower bar for holding planning PRs: open owner decisions inside a queued plan no longer hold its PR, because a queued plan authorizes nothing. `Owner decision needed` (or `hold`, or draft) is used only when merging the PR would itself decide something only the owner can: accept a scope, grant run authority, place a plan in a release, or change priority.
- First use: Plan 110's run is prepared with it.

Deferred: creating release branches automatically; a scheduler; changing lane briefs (Plan 108's contract stands); rewriting historical `Run start` lines.

## Existing work and decision

Build on Plan 108's start-session workstream, lane-brief template and structure check, and keep them unchanged for lanes. A single plan outside a lane keeps its brief in `inputs.md` rather than becoming a lane of one: a lane brief is written by the Lead and run by an orchestrator, which is heavier than one manager for one plan. Alternatives and evidence are in [inputs](inputs.md#planning-evidence).

## Sequence and readiness

ORS-1 (contract and template) first; ORS-2 (procedure and de-duplication), ORS-3 (structure check) and ORS-4 (preflight) then run in parallel; ORS-6 (`meta` issues) and ORS-7 (the lower bar for holding planning PRs) are independent and can run at any time; ORS-5 (first use on Plan 110) last; one final review R. Plan 108's remaining task (H-3, Release 16's lane split) touches release documents, not these files. See [tasks](tasks.md).

## Interfaces and handoff

**Consumes:** `agent/shared/workstreams/start-session.md`, `templates/project/inputs.md`, `agent/shared/run-contract.md`, `agent/roles/orchestrator.md`, `agent/roles/manager/whole-project.md`, `agent/shared/pipeline.md`, `docs/project-format.md`, `scripts/records.py`, `scripts/checks.py`, `scripts/astrid_dev.py`, `scripts/check_docs.py` (ledger check), `docs/ledger/README.md`, `agent/shared/workstreams/improve.md`, `.github/ISSUE_TEMPLATE/`, as on astrid-dev main.

**Produces:** the `Run start` field contract; one outside-lane start procedure; a structure check; `astrid_dev.py run prepare <PP>`, which prints a readiness report and exits nonzero on a blocker; a documented landing rule for repositories without release branches.

## Completion

- `run prepare 110` on today's state reports, without changing anything: no release placement; no `release/<N>/main` in astrid-app beyond 16 and none in poms_packs; open owner decisions; critique pending; and the commits on Plan 110's scopes since its Source identities.
- After the owner's answers, the procedure produces a `Run start` for Plan 110 that passes the new check, and a three-part launch line; the manager session's start check passes on it.
- The structure check fails each fixture missing one required field, and passes `Pending` lines, lane pointers and a complete line.
- `grep` finds no second definition of the start message or of the `Run start` fields outside the template and `start-session.md`.
- A new file under `docs/ledger/` fails the check; the `meta` form files an issue with the `meta` label; `grep` finds no instruction outside the archive README telling an agent to add a ledger entry; the agent tests covering the changed documents pass on a new run sheet.
- `python3 scripts/astrid_dev.py check` and the new and existing script tests pass.
