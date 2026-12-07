# Inputs — Cloneable workspace template

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 30 November 2026 the owner asked, in this [planning session](https://claude.ai/code/session_011EzfW1Lc24EARJQsmbgNfo), for a project whose end state is that "we can clone the astrid-dev template in one step, and things function as it does, with everything captured inside of there". They see cloning Dev as the sign that everything else is right: "if we've done that, that probably means that we've done a lot of other stuff". They asked whether the `plans`/`projects` naming is "a canary in a coal mine" for wider hardcoding, which the audits below answer.

**Prior art:** All read on 30 November 2026 against astrid-dev `main` at `acd5dca7` ([otto.toml](../../otto.toml), [scripts](../../scripts/)) and Otto `v0.1.0` (commit 0f908d140aeee491bf5f5985725ec4fda03891b2, [contract](https://github.com/banodoco/otto/blob/v0.1.0/docs/contract.md)), by read-only `N` audits and hands-on experiments in scratch copies; the claims below were spot-checked in the code.

- **Clone and strip** (scratch copy of Dev, Astrid projects, releases, vision and run sheets removed):
  - The unmodified copy is green once skills are built.
  - Stripped, Dev's check reports 90 errors and `otto check` 446.
  - Skills build fails outright: 17 core guidance documents hold 40 links into Astrid content, and Otto's builder stops at the first (`otto/skills/builder.py:199`).
  - Renaming the workspace leaves about 95 `astrid-dev` mentions in guidance prose.
  - After `git mv plans projects` with the setting changed, Otto followed; Dev crashed at `scripts/checks.py:71`.
  - 188 of 880 unit tests fail, almost all on missing content.
- **astrid-dev's own hardcoding** (name and path mutations, config reading, literal copies, duplicate registries) moved with the work to [Plan 114's inputs](../114-dev-declares-its-structure-once/inputs.md#planning-evidence).
- **Tasks** (three `N` audits, 30 November):
  - A task is a row in its project's `tasks.md`, not a record kind. Otto's and Dev's templates carry the same header, byte for byte.
  - Otto checks only that the header matches (`otto/templates.py:706-713`) and reads only column 0 (`:444-462`).
  - Dev's `board_health.py:151-222` and `release_status.py:31,119-120` parse the same rows again, by column name or by position, with a second ID regex (`board_health.py:201`).
  - Nothing checks for duplicate IDs, `Depends on` naming a missing task, an unknown route, or a Progress cell that isn't a box.
  - In practice, 77 of 109 task lists use the template header. Progress cells are a box alone in about 34% of rows; about 44% narrate status after the box, some running to 10,500 characters (`plans/71-gap-definition-reconciliation/tasks.md:38`). A few task lists are run logs, for example Plan 32, with 70 progress headings.
  - The glossaries define a task the same way, but the words around it collide:
    - "packet" means both a task session and a three-day unit;
    - "round" means a review, a live measurement and a fix round;
    - "card", "row" and "task" name one thing.
  - Otto's task columns assume code: scope is "paths with their tests", and route is N/X/S/T. Otto's marketing fixture fills Route with `Unassigned`.
- **Issues** (two `N` audits, 30 November):
  - **Intake.** Six issue forms feed a label-only bot (`scripts/issue_intake.py:20,31-46`), and triage is manual (`agent/shared/workstreams/triage.md:32-38`).
    - Issues become records only as frozen rows in release briefs (`scripts/release_issues.py:56-115`, `scripts/otto_dev.py:263-271`), too late to serve as intake. The `issue` kind in `otto.toml:70-74` shares the release kind's files.
    - The type list exists four ways: six types in the templates and the bot, four in `agent/shared/glossary.md:103` and `release_issues.py:16`.
    - Otto's marketing fixture has an intake pipeline (issue or idea → project), but Otto's guidance defines no issue, idea, intake or triage.
  - **Boards.** A board is a GitHub issue whose comments are the mailbox (`agent/shared/run-contract.md:117`), with headers parsed by `scripts/board_health.py:65-85` and read by cursor (`agent/shared/run-contract/inbox.py`).
    - Message types are listed four ways: 13 in `board_health.py:22-23`, six in Otto's `guidance/workstreams/boards.md:52`, and others in `run-contract.md:121` and `releases/16/briefs/h3.md:46,62`. Nothing validates them.
    - Otto codifies only the mailbox mechanics.
    - Board state is copied again into plans' `run.md`.
- **Astrid content baked into checks:** `scripts/checks.py:396-398` requires exactly four pillars and `:423-431` four named Astrid principles; `check_docs.py:270` requires Dev's strategy headings and milestone markers; `docs.yml:224` checks out `banodoco/astrid-app` on every PR.
- **Guidance:** of 51 files under `agent/`, about 20% ships as is, about 50% after rewording, and about 30% is Astrid-only (ChatGPT and AI Studio packets, Codex hosting, GPU, release qualification, the product repo map).
- **Machinery Otto does not capture:** agent tests (no code or docs in Otto), boards and mailboxes (guidance only), contribution automation (5 workflows, 6 issue and 4 PR templates), PR-body checks, run prepare and check-start, the ledger format, golden tests, CI wiring and the setup script.
- **Otto itself:**
  - It honours its own config: every key in the contract is parsed, and kind and folder renames are followed.
  - `python3 -m otto` fails (no `__main__`).
  - The skills build and check stop at the first error.
  - Renaming `skill_namespace` leaves old generated packages that fail the build as foreign.
  - `otto/skills/documents.py:85` classifies top-level `workstreams/` only under a `guidance` root.
  - `otto/lifecycle.py`'s status set is used only by tests.
  - The README says the framework is empty.
  - The stand-up playbook gives no commands and omits relation kinds and the adapter step.
  - No page says how much structure to start with.

**Approach:** Keep behaviour in Otto and give new workspaces a small Markdown starter built forwards. astrid-dev's half is [Plan 114](../114-dev-declares-its-structure-once/plan.md). Each fact gets one home, chosen by who changes it:

- `otto.toml` for what a workspace renames: paths, kinds and ID formats, with the repository identity read from git;
- Otto's templates for document vocabulary, with checkers derived from them;
- Otto for anything with behaviour a second workspace needs on day one (the agent-test runner, `otto new`, the stand-up skill).

Rejected:

- exporting the template from Dev by manifest and subtraction, the earlier draft: every new workspace would own a one-time copy of about 7,500 lines of scripts with no update channel, and the manifest, exporter and pack line would need upkeep forever;
- Dev as a GitHub template plus a strip script, which carries Astrid's history and every hardcoded name;
- renameable relation and pipeline names enforced by a CI mutation matrix, since people rename folders and nouns, not relations;
- moving boards, mailboxes and contribution automation into Otto now, before a second workspace asks;
- new `otto.toml` tables for labels, branches and CI names.

**Challenge:** Reviewed — three independent reviews on 30 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1Lc24EARJQsmbgNfo), with the owner's direction between them.

- **A high-judgment critic** checked 20 of the cited claims in the code (all held) and made 16 findings. Those that survive the restructure are applied:
  - Plan 98 overlaps, so it is absorbed;
  - tests and the frozen ledger depend on real content;
  - the one setup step is now defined;
  - Otto 0.1.1 is cut to the two blocking fixes;
  - the vocabulary work is cut and the rest filed as issues;
  - false dependencies are gone;
  - the CI guard is reduced to one row;
  - Completion matches what is tested;
  - proofs are exact commands;
  - the open-PR rebase script is cut;
  - the proof is seeded from Otto's marketing fixture.
- **A Fable design review** found the common model right but the delivery inelegant: the export model hands every workspace a fork of Dev's code, a codebase with docs rather than a living document. It proposed:
  - a Markdown-and-`otto.toml` starter with behaviour in Otto;
  - an agent-led interview as the stand-up;
  - "first real work within an hour" as the measure;
  - Marketing for real as the proof;
  - cutting the manifest, exporter, pack and relation renaming.

Accepted, with two changes. Gaps stay in the starter (the owner holds that every workspace works towards a direction across gaps). The day-one kit, the agent-test runner, moves into Otto in this plan rather than waiting for Marketing to ask, because the end state is that a new workspace functions as Dev does. The owner agreed to the restructure on 30 November.

- **An Astra review with five Luna checks**, run on Codex on 30 November (`gpt-6.2-astra` at high effort, `gpt-6-luna`), was taken as one input among several, as the owner asked. Accepted:
  - **A working slice first.** The first working slice ends in TP-7, followed by a re-estimate.
  - **The first hour judged as a handoff**, with actual files and a fresh agent, not reports of intent.
  - **The compact one-block-per-kind config** brought into scope (TP-1).
  - **A starter that installs cleanly.** It is packaged in the wheel, records the Otto version, and documents the install and Python 3.11.
  - **Skills that reach the agent:** the front door says how.
  - **An Otto-owned "now" view**, since the starter has no adapter.
  - **Issues codified both as intake and as communication**, with a workspace choosing GitHub or Markdown and bots left local.
  - **Starter packs always checked** by the task contract.
  - **The whole runner moved**, with a byte-level baseline, off the critical path.
  - **The rename's public-export diff and both check entry points.**
  - **Corrected dependencies:**
    - the task contract precedes the starter;
    - `otto new` precedes the proofs;
    - `cli.py` changes merge in order.

  Softened: Astra argued against fixing type counts. The plan still declares one small default list of issue types and board message types, each extensible in config, because four conflicting lists are Dev's present failure. Luna's line-number and future-file notes are left to dispatch.

The owner agreed the restructure and asked for tasks to be refined and issues codified.

**Proof and limits:** The plan's [Completion](plan.md#completion). The measure is the first-hour handoff (TP-7): actual files written from a real issue, and a fresh agent finding the rationale, evidence and next action, with the elapsed time recorded; then the owner standing up Marketing (TP-9). Limits: one real second workspace, not many teams; a stand-up by a fresh agent tests understanding, not sustained work.

**Review rounds:** Recommended: a final review (R, at most two rounds), because Otto's starter becomes other teams' starting point; it also covers Plan 109's review. No review stop: the first-hour handoff (TP-7) is the mid-plan check, followed by a re-estimate. Agreed by the Release 16 Lead under the owner's delegation, 1 Dec 2026 (#2030 7308831362).

**Run start:** Lane [workspaces](../../releases/17/briefs/workspaces.md): the brief records the owner's go, authority and limits.

## Owner decisions

- **D1 Moved, with D5 and D8.** Decided 30 November 2026: the `projects` name, the rename window and absorbing Plan 98 moved to [Plan 114](../114-dev-declares-its-structure-once/inputs.md#owner-decisions) with the astrid-dev work on 30 November, when the owner split the project: "they should be two different projects. We can run them separately with different managers". Both are driven by one orchestrator.
- **D2 The starter carries a common model.** Decided 30 November 2026: every workspace has "a vision that they're working towards", gaps and work towards it, and "larger things" it belongs to; tasks are the units of work within projects; issues are "common across the board", as "ingestion and communication… between agents". Choice: the starter ships a direction, gaps, projects with plans and tasks, an issue template and triage, and a board format; groupings, pipelines and the rest are added on evidence. The three kinds of context (structural, temporal, behavioural) organise the README and guides, not folders or checks.
- **D3 The template's form.** Decided 30 November 2026: ("I'm happy to restructure it"): a Markdown-and-`otto.toml` starter in Otto, created by `otto new`, with behaviour in Otto; not an export of Dev.
- **D4 What moves into Otto.** Decided 30 November 2026: with D3, then widened when the owner asked for issues to be codified. The compact config, the task contract, the issue intake template and triage procedure, and the board message format, types and parser move into Otto. So does the agent-test runner, off the critical path. Bots, polling, labels, release freezing and contribution automation stay with each workspace.
- **D6 The Otto release.** Decided 30 November 2026: the owner accepted the recommendation ("And I agree with all your recommendations"). Otto 0.2.0, carrying TP-1 to TP-8, is tagged on the owner's go only after the first-hour handoff (TP-7) passes; a mirrored GitHub template repository only if people ask for the button. The tag itself stays Owner only in the lane brief.
- **D9 Marketing as the final acceptance.** Decided 30 November 2026: the owner accepted the recommendation ("And I agree with all your recommendations"). TP-9 resumes [Plan 96](../96-astrid-marketing-organisation/plan.md), on hold since 30 November, after the Otto release, as the owner and an agent walking through `otto new` and the interview together with a friction log, not a Lead-and-board run. Resuming Plan 96 stays Owner only in the lane brief.
- **D11 A policy seam in Otto's generic registry.** Decided 30 November 2026: the owner chose option A ("A please, make the rest of decisions yourself please"). [Plan 114](../114-dev-declares-its-structure-once/tasks.md)'s DD-3 found that Dev's checks carry per-check triggers, scopes, exclusions and frozen wording that Otto's generic registry cannot express, so one list for `astrid_dev.py check` and `otto check` needs a policy seam in Otto. TP-10 adds it, about 1 engineering day; Otto 0.2.0 carries TP-1 to TP-8 and TP-10.
- **D12 TP-9 deviations accepted.** Decided 1 December 2026: the owner accepted the four deviations recorded on TP-9 ("I'm happy for all those deviations"): Astrid Marketing was adopted from its existing repository, not made with `otto new`; it declares production and campaigns pipelines, not intake and strategy; no issue went through intake; and it carries workspace Python, with the gaps filed as Otto issues. Plan 113 is done.
- **D10 Plan 109.** Decided 30 November 2026: the owner judged Plan 109 done; its review row moves to this plan's R, and Round 8 is the agent-test baseline for [Plan 114](../114-dev-declares-its-structure-once/plan.md)'s runner switch.

## Source identities

astrid-dev `main` at `acd5dca7` for the audits and `73460b15` for the split (30 November 2026); Otto `v0.1.0` (`0f908d140aeee491bf5f5985725ec4fda03891b2`). Changes land in `banodoco/otto` as the next release; astrid-dev's pin bump belongs to Plan 114. No product repository changes.

## References

- [Plan 95](../95-composable-agentic-workspaces/plan.md), the Otto extraction this builds on.
- [Plan 114](../114-dev-declares-its-structure-once/plan.md), the astrid-dev half.
- [Plan 96](../96-astrid-marketing-organisation/plan.md), on hold; its first consumer.
- [Plan 48](../48-one-record-model/plan.md) and [Plan 51](../51-astrid-dev-clean-up/plan.md), earlier steps on CA-005.
- [Contribution design principles](../../docs/contribution-design-principles.md).
- Otto: [stand-up playbook](https://github.com/banodoco/otto/blob/v0.1.0/guidance/stand-up.md), [contract](https://github.com/banodoco/otto/blob/v0.1.0/docs/contract.md).
