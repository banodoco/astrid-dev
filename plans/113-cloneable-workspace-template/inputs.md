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
- **Name mutations:**
  - Renaming the workspace and namespace keeps checks green, but 35 lines in 13 generated skills still say `astrid-dev`.
  - Renaming record kind `project` or `release`, or relation `addresses`, fails at adapter load, because `scripts/otto_dev.py` and `scripts/relationships.py` name them literally.
  - Renaming pipeline `delivery` passes every check but breaks `project_delivery.py`'s query (`otto_dev.py:287-288`), which no check traverses.
- **Path mutations** (one setting per copy; folder moved and live links rewritten):
  - Otto loads every changed `[paths]` setting cleanly; Dev's code breaks on four of six.
  - `releases` → 54 Dev check errors, from `checks.py:88` and `records.py:213`.
  - `vision` → `sync` crashes at `export_public_vision.py:85`, and 89 plans fail the `vision/gaps` regex in `project_contract.py:7`.
  - `agent` → `otto list` aborts in the adapter; 249 unit failures and errors, from `views.py:153-155,216,249`.
  - `templates` → a traceback at `checks.py:502`.
  - `pipelines` passes every check while `otto_dev.py:289` fails; only the unit suite sees it.
  - `skills_output` passes, but `.gitignore` is a second hardcoded home.
  - Frozen history (`docs/ledger`, `docs/handoffs`) holds links that cannot be rewritten, so any folder move needs pinned-revision links there, as Plan 98 planned.
- **Config reading:** of the non-test scripts, only `agent_documents.py` loads the workspace config, and `relationships.py` reads only `record_kinds`. No script reads `[paths]`, `[ids]` or `[views].marker_prefix`.
- **Literal copies:**
  - About 243 path literals across 37 scripts, about 99 of them `plans`.
  - The project ID regex in four copies; release and goal ID regexes diverge from `[ids]` (`auto_merge.py:11` and `check_docs.py:283` reject `0`; `check_gap_boundaries.py:182` loosens the goal pattern).
  - The view marker in four places beside its config key.
  - `banodoco/astrid-dev` in about 8 code sites and about 141 uses; `astrid_dev.py:67-70` refuses any copy whose origin differs.
  - Branch schemes (`release/<N>/main`) as regex copies in three modules.
  - Labels with no list at all: `release_issues.py:16` knows 4 of the 6 issue types, and `auto_merge.py:23` obeys an undocumented `hold`.
  - PR-body strings repeated in the checkers rather than taken from the templates.
  - Route letters N/X/S/T: `agent_tests.py:20` omits T, while `check_completion.py` accepts it.
  - 76 links into Otto's docs pinned to two older commits, none to the pinned `0f908d14` (the guidance text is identical, so this is a second pin to keep in step, not wrong content).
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
- **Duplication:** two check registries (the legacy `checks.REGISTRY` used by `astrid_dev.py check`, and `register_dev_checks` renaming the same checks); Dev's link checks duplicate Otto's.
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

**Approach:** Keep behaviour in Otto and give new workspaces a small Markdown starter built forwards; make Dev declare its own structure once. Each fact gets one home, chosen by who changes it:

- `otto.toml` for what a workspace renames: paths, kinds and ID formats, with the repository identity read from git;
- Otto's templates for document vocabulary, with checkers derived from them;
- one Dev module (`scripts/workspace.py`) as the only reader of Dev's config;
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
  - **A working slice first.** Milestone A ends in TP-A7, followed by a re-estimate.
  - **The first hour judged as a handoff**, with actual files and a fresh agent, not reports of intent.
  - **The compact one-block-per-kind config** brought into scope (TP-A1).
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

**Proof and limits:** The plan's [Completion](plan.md#completion). Milestone A's measure is the first-hour handoff (TP-A7): actual files written from a real issue, and a fresh agent finding the rationale, evidence and next action, with the elapsed time recorded. Milestone B's measure is the renamed-paths guard (TP-B4) going green and staying green. Milestone C's is Dev's agent-test status matching Round 8 through Otto's runner, and the owner standing up Marketing. Limits: one real second workspace, not many teams; a stand-up by a fresh agent tests understanding, not sustained work.

**Review rounds:** Recommended: one review stop (RS1, at most one round) after the workspace module and the scripts that first move onto it, because the guard, the rename and Dev's adoption of Otto's issue vocabulary and task reader build on that contract; and a final review (R, at most two rounds), because Otto's starter becomes other teams' starting point. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: the owner starts a run and the fields are recorded here.

## Owner decisions

- **D1 The unit of work is called `projects`.** Decided 30 November 2026 in the planning session: "projects is probably like the right name across the board… plans just capture something that's within a project", and "maybe it makes sense that it's… still custom, for different people". Choice: `projects` is the default folder in Dev and the starter, renameable per workspace; the file inside each project stays `plan.md`, so Otto's pack file names are unchanged (the owner left this to the planner: "I'll let you be the judge").
- **D2 The starter carries a common model.** Decided 30 November: every workspace has "a vision that they're working towards", gaps and work towards it, and "larger things" it belongs to; tasks are the units of work within projects; issues are "common across the board", as "ingestion and communication… between agents". Choice: the starter ships a direction, gaps, projects with plans and tasks, an issue template and triage, and a board format; groupings, pipelines and the rest are added on evidence. The three kinds of context (structural, temporal, behavioural) organise the README and guides, not folders or checks.
- **D3 The template's form.** Decided 30 November ("I'm happy to restructure it"): a Markdown-and-`otto.toml` starter in Otto, created by `otto new`, with behaviour in Otto; not an export of Dev.
- **D4 What moves into Otto.** Decided with D3, then widened on 30 November when the owner asked for issues to be codified. The compact config, the task contract, the issue intake template and triage procedure, and the board message format, types and parser move into Otto. So does the agent-test runner, off the critical path. Bots, polling, labels, release freezing and contribution automation stay with each workspace.
- **D5 When Dev's folder is renamed.** Recommendation: after TP-B4, as one scripted PR at a quiet point, with a `plans/README.md` pointer and pinned-revision links in frozen history. Next: the plan's manager agrees the window with the owner.
- **D6 The Otto release.** Recommendation: Otto 0.2.0, carrying Milestone A and TP-C1, tagged on the owner's go after TP-A7; a mirrored GitHub template repository only if people ask for the button.
- **D8 Plan 98.** Decided 30 November ("I'm happy to… absorb 98 into this"): Plan 98 is cancelled and absorbed into TP-B5.
- **D9 Marketing as the final acceptance.** TP-C3 resumes [Plan 96](../96-astrid-marketing-organisation/plan.md), on hold since 30 November at the owner's request, as the real stand-up the owner runs with an agent. Next: the owner's go after TP-A7 and the Otto release.

- **D10 Plan 109.** Decided 30 November: the owner judged Plan 109 done; its review row and Round 8's case defects move here, and Round 8 is Dev's agent-test baseline for TP-C2.

(D7, the hosting stack, no longer applies: nothing is exported from Dev.)

## Source identities

astrid-dev `main` at `acd5dca7` for the audits and `a579f3b0` for this draft (both 30 November 2026); Otto `v0.1.0` (`0f908d140aeee491bf5f5985725ec4fda03891b2`). Otto changes land in `banodoco/otto` as 0.1.1, then a pin bump in astrid-dev. No product repository changes.

## References

- [Plan 95](../95-composable-agentic-workspaces/plan.md), the Otto extraction this builds on.
- [Plan 96](../96-astrid-marketing-organisation/plan.md), on hold; its first consumer.
- [Plan 48](../48-one-record-model/plan.md) and [Plan 51](../51-astrid-dev-clean-up/plan.md), earlier steps on CA-005.
- [Contribution design principles](../../docs/contribution-design-principles.md).
- Otto: [stand-up playbook](https://github.com/banodoco/otto/blob/v0.1.0/guidance/stand-up.md), [contract](https://github.com/banodoco/otto/blob/v0.1.0/docs/contract.md).
