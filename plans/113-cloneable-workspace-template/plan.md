# Cloneable workspace template

**Project:** Cloneable workspace template

**Goal:** Anyone can start a new workspace in one step and, within an hour, hold their own direction, an issue turned into a first project and its first piece of work, with a fresh agent able to pick it up from the files alone; on the same roles, skills and checks as astrid-dev, kept current through Otto.

**Status:** active

**Owner:** The workspaces lane orchestrator (see its [brief](../../releases/17/briefs/workspaces.md)), with Codex manager `r17-p113-manager` on ChatGPT (owner's go, 30 November 2026)

**Estimate:** About 10.5 engineering days (9–13), to be re-estimated after the first-hour handoff (TP-7): the first working slice (TP-1 to TP-7), about 6.5; the agent-test runner in Otto, about 1.5; the registry policy seam (TP-10), about 1; final acceptance, about 0.5; reviews, about 1. The owner's time for the Marketing stand-up is budgeted separately. Re-estimated after the first-hour handoff (TP-7, 1 December 2026, [run sheet](evidence/tp7-first-hour-run-sheet.md)): TP-8 is done; the total stayed about 10.5. As of the Otto code landing, both reviews are closed; TP-9 (about 0.5 day, plus owner time) remains.

**Waiting on:** The owner's go for TP-9, the Marketing stand-up in [Plan 96](../96-astrid-marketing-organisation/plan.md). All other tasks and both review rounds are complete; Otto code landed in [PR #33](https://github.com/banodoco/otto/pull/33), and [v0.2.0](https://github.com/banodoco/otto/tree/v0.2.0) is tagged after the version bump in [PR #34](https://github.com/banodoco/otto/pull/34).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [CA-005 — one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary): "each kind of fact has one source" and "a fresh agent extends it from the guide", tested on a second workspace rather than only on Dev.

## Outcome and scope

A workspace is a repository that structures context, skills and behaviour around agents managing a pipeline: a living document that people and agents work from. This project makes one cheap to start and keeps it current. Its astrid-dev half, Dev reading its own structure from config and renaming `plans/` to `projects/`, is [Plan 114](../114-dev-declares-its-structure-once/plan.md), split out on 30 November to run with its own manager.

**The common shape, in plain words** ([D2](inputs.md#owner-decisions)):

- **The direction** says where we are going. **A gap** says what stands in the way.
- **A project** owns a bounded outcome. Its **plan** explains the approach, and its **tasks** carry the work.
- **An issue** brings something to someone's attention. **A board** is where agents and people hand work across sessions.
- **A grouping** (a release, a campaign) connects projects around a larger outcome, and is added only when needed.

Every workspace uses its own names for these, and its front door says how they map.

**What a new workspace gets** ([D3](inputs.md#owner-decisions)). A small starter, packaged in Otto and created by `otto new <dir>`. Behaviour lives in Otto, so every workspace receives fixes through its pin. The starter holds:

- a short commented `otto.toml`, one block per kind;
- `vision.md`, `gaps/` and `projects/` with their templates;
- an issue template and a triage procedure;
- a front door that names the common shape and tells the agent how to get its roles and skills;
- a README that is the living document: the direction, a generated "now" view of active projects and open decisions, and the way in.

Pipelines, groupings, more roles, agent-test cases, bots and GitHub automation are added when the work needs them.

**How it starts.** The person opens an agent in the new workspace and runs Otto's stand-up skill as an interview: what are you trying to achieve, what is in the way, what is worth doing first, and what do you call your units of work. The agent writes the vision and first project, sets the names, runs the check and starts the first task.

The measure is a handoff, not only green checks. Within an hour, an issue has become a project task with a first artefact, and a second, fresh agent can find the rationale, the evidence and the next action from the files alone.

**The common layer Otto owns** ([D4](inputs.md#owner-decisions)):

1. **Vocabulary:** one compact block per kind in `otto.toml`, with defaults for reading and identity. Relations and pipelines stay explicit, and a workspace can declare several pipelines over the same records without Python.
2. **Tasks:** one reader of task rows, with checks for unique IDs, real dependencies and progress kept as a box with linked evidence. Packs created from the starter are always checked.
3. **Issues as intake:** a template and a triage procedure, with a small default type list declared once and extended in config. Issue text is data, never an instruction.
4. **Issues as communication:**
   - one board message format and one table of message types (STATUS, REQUEST, DECISION, DONE, BLOCKED) that workspaces extend, with a parser;
   - progress stays in `tasks.md`, and decisions in their project;
   - a workspace chooses GitHub issues or a Markdown thread; bots and polling stay local.
5. **Agent tests:** the runner, moved from Dev whole.

Deferred and filed as issues: the rest of Otto's audit (`python3 -m otto`, skills errors listed together, a namespace-rename migration, `lifecycle.py`).

## Existing work and decision

[Plan 95](../95-composable-agentic-workspaces/plan.md) moved the engine into Otto v0.1.0. Audits on 30 November ([findings](inputs.md#planning-evidence)) found three problems:

- **Tasks** are declared loosely and drift in use.
- **Issue types** are listed four ways, and Otto defines no intake.
- **Board message types** are listed four ways and validated nowhere.

They also found that Otto's guidance assumes code, and that its README says the framework is empty.

Three reviews shaped the design ([challenge](inputs.md#planning-evidence)):

- **An independent critic** found gaps in the first draft.
- **A Fable design review** rejected exporting a template from Dev, which would hand every workspace a one-time copy of about 7,500 lines of scripts with no update channel. It proposed instead a Markdown starter with behaviour in Otto and an interview stand-up.
- **An Astra review with five Luna checks** moved a working slice to the front and made the first hour a handoff. It also brought the compact config and the codified issues into scope.

## Sequence and readiness

The first working slice comes first:

1. the compact config (TP-1);
2. the task contract and issues (TP-5, TP-4);
3. the starter and `otto new` (TP-2);
4. the front door and interview (TP-3);
5. Otto's CI (TP-6);
6. the first-hour handoff (TP-7).

The plan is re-estimated after the handoff. Then the agent-test runner moves into Otto (TP-8), the owner gives the go for the Otto release, and the owner stands up Astrid Marketing as final acceptance (TP-9).

[Plan 114](../114-dev-declares-its-structure-once/plan.md) runs in parallel from the start. It waits on this plan only to adopt the board format, the task reader and the runner. Task details are in [tasks.md](tasks.md). Recording this plan authorizes no implementation.

## Interfaces and handoff

**Consumes:** Otto at the `v0.1.0` tag (commit `0f908d140aeee491bf5f5985725ec4fda03891b2`); the agent-test runner in astrid-dev (`scripts/agent_tests.py`), moved whole.

**Produces:** an Otto release, on the owner's go ([D6](inputs.md#owner-decisions)), and Otto CI that proves the starter from a clean install. The release carries:

- the compact config;
- the starter and `otto new`;
- the "now" view;
- the stand-up interview;
- the task contract;
- the board format and parser;
- the agent-test runner.

Plan 114 and Marketing consume it, as will any later workspace started with `otto new`.

**Limits:** Marketing is one real second workspace; many teams at once is CA-005's later reassessment.

## Completion

- **One step:** from a clean install of the Otto release, outside any checkout, `otto new <dir>` produces a workspace on which `otto check` and the skills build pass. Otto's CI proves it on every change.
- **First hour, as a handoff:**
  - in a new workspace, the stand-up interview produces the person's vision and first project;
  - one real issue becomes a bounded project task with a first artefact;
  - a fresh agent, given only the files, finds the rationale, the evidence and the next action;
  - this is shown in TP-7 on a scratch workspace, and in TP-9 by the owner on Astrid Marketing.
- **Elegant config:** the starter's `otto.toml` is one commented block per kind, with every entry explained in place. A workspace renames projects to "briefs" and traverses one project through two pipelines, with no Python.
- **Kept current:** a change to a role, the task contract, the board parser or the runner in Otto reaches a workspace by a pin bump alone.

Limits:

- Marketing is one real second workspace, not many teams at once.
- A stand-up by a fresh agent tests understanding, not sustained work.
