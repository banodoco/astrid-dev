# Dev declares its structure once

**Project:** Dev declares its structure once

**Goal:** astrid-dev reads every structural fact (paths, ID formats, the view marker, the repository identity) from `otto.toml` through one module, renames `plans/` to `projects/`, keeps one list each of issue types and board message types, and uses Otto's task reader and agent-test runner, with a guard that fails when a literal creeps back.

**Status:** active

**Owner:** The workspaces lane orchestrator (see its [brief](../../releases/17/briefs/workspaces.md)), with Codex manager `r17-p114-manager` on ChatGPT (owner's go, 30 November 2026)

**Estimate:** About 9 engineering days (7–11): the workspace module and the scripts moving onto it, about 4; one check registry and the guard, about 1.5; the rename, about 2; adopting Otto's issue vocabulary, task reader and runner, about 1.5. Reviews are inside these figures.

**Waiting on:** — (running in the [workspaces lane](../../releases/17/briefs/workspaces.md) from 30 November). DD-6 and DD-7 wait for [Plan 113](../113-cloneable-workspace-template/plan.md)'s TP-4 and TP-5 in an Otto release; DD-8 for its TP-8.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [CA-005 — one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary): "each kind of fact has one source", for astrid-dev's own scripts.

## Outcome and scope

Otto honours `otto.toml`; astrid-dev's own scripts mostly do not. They restate paths, ID formats, names and the repository identity in about 168 places, and four of six folder renames break them ([evidence](inputs.md#planning-evidence)). When this project is done:

- **One reader.** `scripts/workspace.py` is the only reader of Dev's config. Every other script asks it for paths, ID patterns, the view marker and the repository identity, which comes from git and is overridable for forks.
- **One check list.** `astrid_dev.py check` and `otto check` run the same list, safe on an empty workspace, with messages instead of tracebacks.
- **A guard and a rule.** A test renames every `[paths]` entry, moves the folders and runs everything; it fails when a literal path comes back. The extending guide and design principles say why.
- **`projects/`.** The folder is renamed ([D1](inputs.md#owner-decisions)), absorbing [Plan 98](../98-project-identity-and-vocabulary/plan.md). `plan.md` stays the plan inside each project. Identities, labels and frozen history are kept; old links resolve at a pinned revision.
- **One list each.** Issue types match the issue templates. Board message types come from Otto's table plus Dev's extensions in one place, replacing today's four lists of each.
- **Otto's reader and runner.** Task rows are read through Otto's task reader, and agent tests run through Otto's runner, with Dev's own copies retired.

Not included: renaming relation and pipeline names in Dev's adapter; one home for PR-body strings, labels and route letters; re-pinning the 76 Otto links. These are filed as issues.

## Existing work and decision

This is the astrid-dev half of what began as one project with [Plan 113](../113-cloneable-workspace-template/plan.md). The owner split it on 30 November so each half runs separately with its own manager. Plan 113 builds the Otto starter. This project needs nothing from it until DD-6, and is useful on its own: Dev gets cheaper to change whether or not a second workspace exists. The prior art, the alternatives and the reviews are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

1. **The workspace module (DD-1)** is the load-bearing contract.
2. **The scripts move onto it** in three parallel slices (DD-2a–c).
3. **One check registry (DD-3), then the guard (DD-4).**
4. **RS1** reviews the integrated result.
5. **The rename (DD-5)** lands at a quiet point, with no lane run in flight, announced on the boards ([D2](inputs.md#owner-decisions)).
6. **Dev adopts Otto's pieces** as Plan 113 releases them: the issue and board vocabulary (DD-6), the task reader (DD-7) and the runner (DD-8).

[Tasks](tasks.md). Recording this plan authorizes no implementation.

## Interfaces and handoff

**Consumes:**

- Otto at `v0.1.0` (`0f908d140aeee491bf5f5985725ec4fda03891b2`);
- for DD-6 to DD-8, the Otto release from Plan 113 carrying the board format and parser, the task reader and the agent-test runner;
- [Round 8](../../agent-tests/runs/2026-11-30-z-otto-frozen-head-round8.md) as the agent-test baseline.

**Produces:**

- `scripts/workspace.py` as the one reader of Dev's structure;
- the renamed-paths guard in CI;
- `projects/`;
- one issue-type list and one board-type extension.

## Completion

- **Renamed paths pass:** with every `[paths]` entry renamed and its folder moved, Dev's two check entry points and the skills build pass on the renamed copy, and `otto check` too once Otto's registry policy (TP-10) is pinned; a scan finds no script that spells a declared path as a literal. The guard runs in CI.
- **Negative case:** a literal `"plans"` put back into any script makes the scan fail, including code no check or test runs.
- **Old links still resolve:** Dev's folder is `projects/`. The public vision export differs only in path values, `vision-consumer-contract` passes, and frozen history is unedited.
- **One list each:** every issue template's type is in the one type list. Every board message type Dev uses is declared once.
- **No regression:** agent-test `status` and `coverage` through Otto's runner match the Round 8 baseline.

Limits: hardcoding in code no check or test runs is not caught by the guard.
