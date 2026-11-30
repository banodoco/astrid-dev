# Cloneable workspace template

**Project:** Cloneable workspace template

**Goal:** Anyone can start a new workspace in one step and, within an hour, hold their own direction and first project with an agent working from them, on the same roles, skills and checks as astrid-dev and kept current through Otto; and astrid-dev declares its own structure once.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 14 engineering days (12–17): Phase 1, Dev declares its structure once and renames its folder, about 7; Phase 2, a new workspace in an hour, about 6; reviews, about 1.

**Waiting on:** the owner's go for a run; for TP-11, the owner resuming [Plan 96](../96-astrid-marketing-organisation/plan.md) as the proof ([D9](inputs.md#owner-decisions)).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [CA-005 — one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary): "each kind of fact has one source" and "a fresh agent extends it from the guide", tested on a second workspace rather than only on Dev.

## Outcome and scope

A workspace is a repository that structures context, skills and behaviour around agents managing a pipeline: a living document that people and agents work from. This project makes that cheap to start and keeps it current.

**What a new workspace gets** ([D2](inputs.md#owner-decisions), [D3](inputs.md#owner-decisions)). A small starter, Markdown and `otto.toml` with no copied scripts, created by one command (`otto new <dir>`). Its README is the living document: the direction, a generated "now" view of active projects and open decisions, and the front door. It holds:

- a direction (`vision.md`), a `gaps/` folder and a `projects/` folder, each with its template;
- a front door (`agent/start.md`) that routes a request to a role or procedure, with Otto's roles and run contract linked, not copied;
- one check command (`otto check`) and the skills build.

Everything with behaviour lives in Otto, so every workspace receives fixes through its pin. Groupings (releases, campaigns), pipelines, extra roles, boards, agent-test cases and GitHub automation are added when the work needs them; the change guide shows how, with a release and a campaign as worked examples.

**How it starts.** The person opens an agent in the new workspace and runs Otto's stand-up skill, now an interview: what are you trying to achieve, what is in the way, what is worth doing first, what do you call your units of work. The agent writes the vision and first project, sets the names in `otto.toml`, runs the check, and starts the first task. The measure is first real work within an hour, not only green checks.

**Three kinds of context** organise the README and the guides, not the folders or the checks: structural (direction, gaps, projects, groupings), temporal (status, runs, decisions with their reasons) and behavioural (roles, workstreams and skills, the run contract, agent tests).

**What astrid-dev gets.** Its scripts read paths, ID formats, the view marker and the repository identity from `otto.toml` through one module; one check registry that is safe on an empty workspace; a guard that keeps it that way; its folder renamed from `plans/` to `projects/` ([D1](inputs.md#owner-decisions), absorbing [Plan 98](../98-project-identity-and-vocabulary/plan.md)); and the day-one kit taken from Otto instead of its own copies.

Included, in order:

1. Dev reads its structure from one module (Phase 1).
2. One check registry, safe on an empty workspace, and a guard against new hardcoding.
3. Dev's folder becomes `projects/`; `plan.md` stays the plan within a project.
4. The day-one kit moves into Otto: the agent-test runner, one task contract (one reader of task rows, and for new packs unique IDs, real dependencies and a box for progress), and the two blocking Otto fixes ([D4](inputs.md#owner-decisions)).
5. The starter and `otto new`, built forwards from Otto's blank and marketing fixtures.
6. The interview stand-up skill, a start-small guide (which layer to add when, and when not to) and a change guide (rename, add or retire a kind), and Otto's README fixed.
7. Otto CI creates a workspace from the starter and runs every check.
8. Proof: the owner and an agent stand up Astrid Marketing with it, and fresh agents run the starter's agent-test cases.
9. Dev takes the kit from Otto and drops its own copies.

Deferred and filed as issues: one home for PR-body strings, labels and route letters; re-pinning the 76 Otto links; renaming relation and pipeline names; boards, mailboxes and contribution automation in Otto (they stay Dev's, documented as opt-ins, until a second workspace asks); the rest of Otto's audit.

## Existing work and decision

[Plan 95](../95-composable-agentic-workspaces/plan.md) moved the engine into Otto v0.1.0, and Otto honours its config: renaming any folder in `otto.toml` moves Otto's checks with it. Dev does not. Nine audits and experiments on 30 November ([findings](inputs.md#planning-evidence)) showed `plans` is a canary for a systemic pattern. Dev's scripts restate paths, ID formats, names and the repository identity as literals in about 168 places, and break when four of six folders are renamed. Stripping Astrid content stops the skills build outright.

An earlier draft of this plan made Dev the template's source: a manifest and an exporter cutting the template out of Dev, with a CI clone test. Two reviews changed that ([challenge](inputs.md#planning-evidence)). That design would hand every new workspace a one-time copy of about 7,500 lines of scripts with no way to receive fixes: a codebase with docs, not a living document. The owner agreed on 30 November to keep behaviour in Otto and build a small Markdown starter forwards instead.

## Sequence and readiness

**Phase 1 is useful on its own:** Dev gets cheaper to change whether or not Phase 2 runs. The workspace module (TP-1) is the load-bearing contract; RS1 reviews it once the scripts have moved onto it. The rename (TP-5) lands at a quiet point once scripts read their paths from config ([D5](inputs.md#owner-decisions)).

**Phase 2 builds forwards in Otto:** the kit, then the starter, the interview skill and guides, then Otto CI. The proof is a real workspace (Marketing) on the owner's go. Dev's switch to Otto's kit comes last, once Otto's release carries it. Task details and the critical path are in [tasks.md](tasks.md). Recording this plan authorizes no implementation.

## Interfaces and handoff

**Consumes:** Otto at the `v0.1.0` tag (commit `0f908d140aeee491bf5f5985725ec4fda03891b2`); astrid-dev `main`.

**Produces:**

- Dev's workspace module (`scripts/workspace.py`) as the one reader of its structure;
- an Otto release, 0.2.0 on the owner's go, carrying the agent-test runner, the starter, `otto new`, the interview stand-up skill and the two guides;
- a CI job in Otto that proves the starter.

Marketing and any later workspace start from `otto new` and pin that release.

**Limits:** Marketing is one real second workspace; many teams at once is CA-005's later reassessment.

## Completion

- **One step:** in a clean virtual environment with Otto installed, `otto new <dir>` produces a workspace on which `otto check` and the skills build pass; Otto's CI proves it on every change.
- **First hour:** run in a new workspace, the stand-up interview produces the person's own vision and first project with checks green. Shown twice: once by the owner standing up Astrid Marketing, once by fresh agents in agent-test cases.
- **Kept current:** a fix to the agent-test runner, the task contract or a role in Otto reaches a workspace by a pin bump alone; Dev uses the same runner and the same task reader.
- **Dev declares once:** with every `[paths]` entry renamed and its folder moved, Dev's workspace check, `otto check`, skills build and unit tests pass. The guard runs in CI. Negative case: a new hardcoded path that a check or test exercises fails it; code no check or test runs is not covered.
- **Dev still works:** its folder is `projects/`; its CI is green, including `vision-consumer-contract`; its agent tests are no worse than the last clean-main run sheet; old links in frozen history resolve at pinned revisions.

Limits: Marketing is one real second workspace, not many teams at once; a fresh agent's stand-up tests understanding, not sustained work.
