# Cloneable workspace template

**Project:** Cloneable workspace template

**Goal:** Anyone can start a new workspace from the astrid-dev template in one step and have it work as astrid-dev does: roles, skills, agent tests, boards, contribution automation, checks and CI, under their own name, with every structural fact declared once and renameable in config.

**Status:** queued

**Owner:** Unassigned

**Estimate:** About 15 engineering days (13–19): Phase 1, Dev reads its structure from one place and renames its folder, about 8; Phase 2, the template, its setup and its proof, about 6; reviews and publishing, about 1.

**Waiting on:** the owner's decisions D2–D4 and D6–D9 in [inputs](inputs.md#owner-decisions).

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). The six lines above are this project's row in the [catalog](../../plans/index.md): change them here, one line each; the catalog refreshes itself on `main` after merge, so you need not commit it. Its priority is its place in [priority.md](../../plans/priority.md); a plan not listed there comes after the listed ones.

**Vision gaps:** [CA-005 — one clear process](../../vision/gaps/CA-005-parallel-contribution.md) (primary): "each kind of fact has one source" and "a fresh agent extends it from the guide", tested on a second workspace rather than only on Dev.

## Outcome and scope

When this is done, a new team or agent creates a workspace from a published template repository (or `astrid_dev.py template export <dir>`), runs one setup command, and has a green workspace: `otto check`, the workspace check, skills build and check, the unit tests and `agent-test status` all pass, under the new name, with no Astrid content and no Astrid identity in its core.

The template carries a **common model**, not a blank page (proposed as [D2](inputs.md#owner-decisions), pending the owner's confirmation). Every workspace records three kinds of context:

- **Structural:** a direction (vision), the gaps between now and it, the projects that close them, and the groupings projects belong to (releases in Dev, campaigns in Marketing).
- **Temporal:** status, runs, boards and decisions with their reasons.
- **Behavioural:** roles, workstreams and skills, the run contract, and agent tests that prove agents follow them.

The shape is fixed; the names are local. A workspace renames a kind, a folder or a pipeline in `otto.toml`, adds a kind when it needs one, and switches one off, without changing code. The default name for the unit of work is `projects`, in Dev and in the template ([D1](inputs.md#owner-decisions)); `plan.md` stays the plan inside each project.

Included:

1. **One manifest and an exporter:** one file says which paths are core, Astrid pack or content; the exporter writes the template from the core and derives its `otto.toml` from Dev's.
2. **A pass line:** a clone test that exports, renames the workspace, mutates every declared path, kind, relation and pipeline name, and runs every check. CI runs it on every pull request.
3. **Dev reads its structure from one place:** one workspace module loads `otto.toml` once; scripts take paths, ID formats, kind, relation and pipeline names, the view marker and the repository identity from it. One check registry; checks pass on an empty workspace and fail with messages, not tracebacks.
4. **Dev's folder becomes `projects/`**, absorbing the queued [Plan 98](../98-project-identity-and-vocabulary/plan.md) if the owner agrees ([D8](inputs.md#owner-decisions)).
5. **A core and an Astrid pack:** Astrid-only guidance, checks (the four pillars, principle names, strategy headings, the frozen ledger digest), scripts and workflow jobs live in one pack the export leaves out; core keeps Otto's generic checks and the empty common model; core guidance never links into content; skill names in prose follow the namespace.
6. **Tests that run without Astrid:** core tests run on fixtures; tests that need Astrid content move with the pack.
7. **A portable operating kit:** agent tests, boards and mailboxes, contribution workflows, PR and issue templates, and a GitHub setup checklist (labels, protection, apps).
8. **One setup command:** install the pinned Otto, set the name and namespace, build skills, sync views and run every check.
9. **A front door:** a template README, a start-small guide (which layer to add when, and when not to) and a change guide (rename, add or retire a kind), plus Otto's README and playbook fixed.
10. **Proof by fresh agents** given only the exported template.
11. **Publishing** the template repository, on the owner's go ([D6](inputs.md#owner-decisions)).

Deferred and filed as issues: one home for PR-body strings, labels and route letters (Dev process vocabulary no template user needs to change yet); re-pinning the 76 Otto links; the rest of Otto's audit. Also deferred: moving operating-kit code into Otto as commands (do it when a second real workspace uses it, [D4](inputs.md#owner-decisions)); the Codex and ChatGPT hosting stack in the template ([D7](inputs.md#owner-decisions)); Astrid Marketing itself ([Plan 96](../96-astrid-marketing-organisation/plan.md), on hold, which should start from this template when it resumes).

## Existing work and decision

[Plan 95](../95-composable-agentic-workspaces/plan.md) moved the engine into Otto v0.1.0, and Otto honours its config: renaming a folder in `otto.toml` moves Otto's checks with it. Dev does not. Six audits and two hands-on clone experiments on 30 November ([findings](inputs.md#planning-evidence)) found that `plans` is the canary for a systemic pattern: of the scripts, only the skills wrapper loads Dev's config, and the adapter reads only its record kinds; paths, ID formats, kind, relation and pipeline names, labels, branch schemes, PR strings, routes and the repository identity are restated as literals, often in several divergent copies. Stripping Astrid content from a copy stops the skills build outright, because core guidance links into Astrid's projects and vision.

The smallest sound approach makes Dev itself the template's source: Dev becomes core + Astrid pack + Astrid content, and an exporter writes the template from the core. A hand-kept starter was rejected because it drifts from Dev within weeks; using Dev as a GitHub template with a strip script was rejected because the copy would carry Astrid's history and every hardcoded name. Alternatives, the critique and the owner's choices are in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

Phase 1 makes Dev declare-once and is useful on its own: Dev gets cheaper to change whether or not the template ships. The manifest, exporter and clone test land early, alongside the workspace module, so every later task shows up as fewer errors. The workspace module (TP-4) is the load-bearing contract; RS1 reviews it once the scripts have moved onto it. The folder rename (TP-8) lands at a quiet point after the scripts read their paths from config ([D5](inputs.md#owner-decisions)).

Phase 2 splits core from the Astrid pack, makes the tests and operating kit run without Astrid, adds the setup command and the guides, and proves them with fresh agents. Publishing waits for the final review and the owner's go. Task details and the critical path are in [tasks.md](tasks.md). Recording this plan authorizes no implementation.

## Interfaces and handoff

**Consumes:** Otto at the `v0.1.0` tag (commit `0f908d140aeee491bf5f5985725ec4fda03891b2`), then 0.1.1 from TP-3; astrid-dev `main`.

**Produces:**

- the workspace module (`scripts/workspace.py`) as the one reader of Dev's structure;
- the manifest (`template.toml`) as the one list of core, pack and content;
- the clone test as a CI job;
- `astrid_dev.py template export` and `template setup`;
- the template tree and, on the owner's go, a published template repository;
- the start-small and change guides.

Marketing and any later workspace build on the template, not on Dev's scripts.

**Limits:** the proof workspace is a scratch one, not a real second team; real use by Marketing is the later test.

## Completion

- **One step:** a repository created from the template, after its one setup command in a clean virtual environment, passes `otto check`, the workspace check, skills build and check, the unit tests and `agent-test status` under its own name.
- **No Astrid in core:** outside the Astrid pack, the exported tree contains no `astrid` and no `banodoco/astrid-dev`, and generated skills contain none.
- **Renameable:** the clone test changes every `[paths]` entry and every record-kind, relation and pipeline name declared in the exported `otto.toml` (moving files to match) and stays green; CI runs the stripped and all-renames rows on every PR. Negative case: a hardcoded path or name in code that a check or test exercises fails it. Code no check or test runs is not covered.
- **Dev still works:** Dev's folder is `projects/`; Dev's CI is green, including `vision-consumer-contract`; Dev's agent tests are no worse than the last clean-main run sheet.
- **Fresh agents:** given only the exported template, they stand up a workspace, rename a kind and add one; their confusions are recorded and fixed, and the failed cases pass on re-run.

Limits: this proves a fresh workspace stands up and behaves; it does not prove a real team's work at scale (CA-005's reassessment needs that).
