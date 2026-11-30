# Cloneable workspace template

**Project:** Cloneable workspace template

**Goal:** Anyone can start a new workspace in one step and, within an hour, hold their own direction, an issue turned into a first project and its first piece of work, with a fresh agent able to pick it up from the files alone; on the same roles, skills and checks as astrid-dev, kept current through Otto; and astrid-dev declares its own structure once.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 18 engineering days (15–22), to be re-estimated after the first working slice (TP-A7): Milestone A, the first working slice, about 6.5; Milestone B, Dev declares once, about 8; Milestone C, one runner and final acceptance, about 2.5; reviews, about 1. The owner's time for the Marketing stand-up is budgeted separately.

**Waiting on:** the owner's go for a run; for TP-C2 and TP-C3, the owner's go for the Otto release and for resuming [Plan 96](../96-astrid-marketing-organisation/plan.md) ([D6](inputs.md#owner-decisions), [D9](inputs.md#owner-decisions)).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [CA-005 — one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary): "each kind of fact has one source" and "a fresh agent extends it from the guide", tested on a second workspace rather than only on Dev.

## Outcome and scope

A workspace is a repository that structures context, skills and behaviour around agents managing a pipeline: a living document that people and agents work from. This project makes one cheap to start and keeps it current, and makes astrid-dev itself declare its structure once.

**The common shape, in plain words** ([D2](inputs.md#owner-decisions)):

- **The direction** says where we are going. **A gap** says what stands in the way.
- **A project** owns a bounded outcome. Its **plan** explains the approach, and its **tasks** carry the work.
- **An issue** brings something to someone's attention. **A board** is where agents and people hand work across sessions.
- **A grouping** (a release, a campaign) connects projects around a larger outcome, and is added only when needed.

Every workspace uses its own names for these, and its front door says how they map.

**What a new workspace gets** ([D3](inputs.md#owner-decisions)). A small starter, packaged in Otto, created by `otto new <dir>`. Behaviour lives in Otto, so every workspace receives fixes through its pin. The starter holds:

- a short commented `otto.toml`, one block per kind;
- `vision.md`, `gaps/` and `projects/` with their templates;
- an issue template and a triage procedure;
- a front door that names the common shape and tells the agent how to get its roles and skills;
- a README that is the living document: the direction, a generated "now" view of active projects and open decisions, and the way in.

Pipelines, groupings, more roles, agent-test cases, bots and GitHub automation are added when the work needs them.

**How it starts.** The person opens an agent in the new workspace and runs Otto's stand-up skill as an interview: what are you trying to achieve, what is in the way, what is worth doing first, and what do you call your units of work. The agent writes the vision and first project, sets the names, runs the check and starts the first task. The measure is a handoff, not only green checks: within an hour, an issue has become a project task with a first artefact, and a second, fresh agent can find the rationale, the evidence and the next action from the files alone.

**The common layer Otto owns:**

1. **Vocabulary:** one compact block per kind in `otto.toml`, with defaults for reading and identity. Relations and pipelines stay explicit. A workspace can declare several pipelines over the same records without Python.
2. **Tasks:** one reader of task rows, with checks for unique IDs, real dependencies and progress kept as a box with linked evidence. Packs created from the starter are always checked.
3. **Issues as intake:** a template and a triage procedure; a small default type list declared once and extended in config; issue text is data, never an instruction.
4. **Issues as communication:** one board message format and one table of message types (STATUS, REQUEST, DECISION, DONE, BLOCKED) that workspaces extend, with a parser. Progress stays in `tasks.md`, and decisions in their project. A workspace chooses GitHub issues or a Markdown thread; bots and polling stay local.
5. **Agent tests:** the runner, moved from Dev whole.

**What astrid-dev gets:**

- its scripts read paths, ID formats, the view marker and the repository identity from one module;
- one check registry, safe on an empty workspace, with a guard and a rule against new hardcoding;
- its folder renamed from `plans/` to `projects/` ([D1](inputs.md#owner-decisions), absorbing [Plan 98](../98-project-identity-and-vocabulary/plan.md)), with `plan.md` kept as the plan inside each project;
- one issue-type list and one board vocabulary, ending today's four conflicting lists;
- task rows read through Otto;
- the agent-test runner taken from Otto.

Deferred and filed as issues:

- one home for PR-body strings, labels and route letters;
- re-pinning the 76 Otto links;
- renaming relation and pipeline names in Dev's adapter;
- the rest of Otto's audit.

## Existing work and decision

[Plan 95](../95-composable-agentic-workspaces/plan.md) moved the engine into Otto v0.1.0, and Otto honours its config. Dev does not. Audits and experiments on 30 November ([findings](inputs.md#planning-evidence)) showed `plans` is a canary for a systemic pattern: Dev's scripts restate paths, ID formats, names and the repository identity in about 168 places, and break when four of six folders are renamed. The same audits found:

- the task structure is declared loosely and drifts in use;
- issue types are listed four different ways;
- board message types are listed four different ways and validated nowhere.

Three reviews shaped the design ([challenge](inputs.md#planning-evidence)):

- **An independent critic** corrected the first draft's gaps.
- **A Fable design review** rejected exporting a template from Dev. That would hand every workspace a one-time copy of about 7,500 lines of scripts with no update channel. It proposed a Markdown starter with behaviour in Otto and an interview stand-up.
- **An Astra review**, with five Luna checks, moved a working slice to the front and made the first hour a handoff. It also brought the compact config and the codified issues into scope.

The owner agreed the restructure on 30 November and asked that the plan improve tasks and codify issues.

## Sequence and readiness

**Milestone A** builds the first working slice in Otto: the compact config, the starter and `otto new`, the front door and interview, issues, the task contract, and Otto's CI. It ends with the first-hour handoff (TP-A7), after which the plan is re-estimated.

**Milestone B** runs in parallel in astrid-dev and is useful on its own:

- The workspace module (TP-B1) is the load-bearing contract; RS1 reviews it.
- The rename lands at a quiet point once scripts read their paths from config ([D5](inputs.md#owner-decisions)).
- Dev then adopts Otto's issue vocabulary and task reader.

**Milestone C** moves the agent-test runner into Otto, switches Dev to it after the Otto release, and closes with the owner standing up Astrid Marketing as final acceptance.

Task details and the critical path are in [tasks.md](tasks.md). Recording this plan authorizes no implementation.

## Interfaces and handoff

**Consumes:** Otto at the `v0.1.0` tag (commit `0f908d140aeee491bf5f5985725ec4fda03891b2`); astrid-dev `main`; [Round 8](../../agent-tests/runs/2026-11-30-z-otto-frozen-head-round8.md) as Dev's agent-test baseline.

**Produces:**

- an Otto release, on the owner's go ([D6](inputs.md#owner-decisions)), carrying:
  - the compact config;
  - the starter and `otto new`;
  - the "now" view;
  - the stand-up interview;
  - the task contract;
  - the board format and parser;
  - the agent-test runner;
- Otto CI that proves the starter from a clean install;
- Dev's workspace module (`scripts/workspace.py`) as the one reader of its structure.

Marketing and any later workspace start from `otto new` and pin that release.

**Limits:** Marketing is one real second workspace; many teams at once is CA-005's later reassessment.

## Completion

- **One step:** from a clean install of the Otto release, outside any checkout, `otto new <dir>` produces a workspace on which `otto check` and the skills build pass. Otto's CI proves it on every change.
- **First hour, as a handoff:**
  - In a new workspace, the stand-up interview produces the person's vision and first project.
  - One real issue becomes a bounded project task with a first artefact.
  - A fresh agent, given only the files, finds the rationale, the evidence and the next action.
  - This is shown in TP-A7 on a scratch workspace, and in TP-C3 by the owner on Astrid Marketing.
- **Elegant config:** the starter's `otto.toml` is one commented block per kind, every entry explained in place. A workspace renames projects to "briefs" and traverses one project through two pipelines, with no Python.
- **Kept current:** a change to a role, the task contract, the board parser or the runner in Otto reaches a workspace by a pin bump alone. Dev uses the same task reader, board parser and runner.
- **Dev declares once:**
  - With every `[paths]` entry renamed and its folder moved, Dev's two check entry points, the skills build and the unit tests pass. The guard runs in CI.
  - Negative case: a new hardcoded path that a check or test exercises fails it. Code no check or test runs is not covered.
- **Dev still works:**
  - Its folder is `projects/`, and its public vision export differs only in path values.
  - Its CI is green, including `vision-consumer-contract`.
  - Its issue types and board message types each have one list.
  - Its agent-test status and coverage match the Round 8 baseline.
  - Frozen history is unedited.

Limits: Marketing is one real second workspace, not many teams at once; a stand-up by a fresh agent tests understanding, not sustained work.
