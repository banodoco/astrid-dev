# Inputs — Cloneable workspace template

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 30 November 2026 the owner asked, in this [planning session](https://claude.ai/code/session_011EzfW1Lc24EARJQsmbgNfo), for a project whose end state is that "we can clone the astrid-dev template in one step, and things function as it does, with everything captured inside of there". They see cloning Dev as the sign that everything else is right: "if we've done that, that probably means that we've done a lot of other stuff". They asked whether the `plans`/`projects` naming is "a canary in a coal mine" for wider hardcoding, which the audits below answer.

**Prior art:** All read on 30 November 2026 against astrid-dev `main` at `acd5dca7` and Otto `v0.1.0` (`0f908d14`), by six read-only `N` audits and three hands-on experiments in scratch copies; the claims below were spot-checked in the code.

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

**Approach:** Make Dev the template's source: Dev = core + Astrid pack + Astrid content, and an exporter writes the template from the core, with the clone test in CI so Dev cannot drift from it. Each fact gets one home, chosen by who changes it:

- `otto.toml` for what a workspace renames (paths, kinds, relations, pipelines, ID formats, names), with the repository identity read from git;
- the templates for document vocabulary, with checkers derived from them;
- one Dev module for process vocabulary only Dev's own scripts use (labels, branch schemes, route letters), which moves into config only when a second workspace needs to change it;
- Otto for framework conventions (pack file names, the relationship table).

Rejected:

- a hand-kept starter repository, which drifts from Dev;
- Dev as a GitHub template plus a strip script, which carries Astrid's history and every hardcoded name;
- an `otto new` scaffold in Otto first, which would build framework code before a second workspace shows what it needs;
- new `otto.toml` tables for labels, branches and CI names now, which add structure before anyone needs to change them.

**Challenge:** Done, 30 November 2026: a fresh high-judgment subagent, briefed to build as little as possible, checked 20 of the cited claims in the code (all held) and made 16 findings. Accepted and applied:

- **Plan 98** already scopes the rename; absorbing it is now D8.
- **Content-dependent tests**, 32 of 49 test files: new TP-7.
- **The frozen ledger's pinned digest** moves into the Astrid pack (TP-9a).
- **The exported `otto.toml`** is derived from Dev's, not hand-written (TP-1).
- **The one setup command** is now defined (TP-11).
- **The manifest, exporter and clone test** come first, built on `golden.py` and `export_public_vision.py`.
- **The vocabulary task is cut** to ID formats and the view marker, folded into TP-5a; the rest is filed as issues.
- **Otto 0.1.1 is cut** to the two fixes the clone test hits.
- **False dependencies removed**, and the critical path shortened.
- **TP-8 split** into TP-9a–c, with vision checks moved into the pack, not made configurable, and D2 worded as pending.
- **Completion matches what the clone test mutates.**
- **CI runs two rows**, not every mutation.
- **Proofs are now exact commands**, with routes in N/X/S/T.
- **The open-PR rebase script is cut.**
- **The proof workspace is seeded** from Otto's marketing fixture.

Rejected: dropping the fresh-agent re-run, which stays because the end state is a template people's agents can follow.

**Proof and limits:** The plan's [Completion](plan.md#completion). The clone test is the pass line: its error count per mutation is the measure every task moves. Limits: the proof workspace is a scratch one; a real second team (Marketing) is the later test; fresh-agent runs test understanding, not sustained work.

**Review rounds:** Recommended: one review stop (RS1, at most one round) after the workspace module and the scripts that first move onto it, because every later task builds on that contract; and a final review (R, at most two rounds) before publishing, because the template becomes other teams' starting point. Next: the owner confirms.

**Run start:** Pending — No run is authorized. Next: the owner starts a run and the fields are recorded here.

## Owner decisions

- **D1 The unit of work is called `projects`.** Decided 30 November 2026 in the planning session: "projects is probably like the right name across the board… plans just capture something that's within a project. And it's just the wrong level of thing", and then "maybe it makes sense that it's… still custom, for different people". Choice: `projects` is the default name in Dev and the template, renameable per workspace in config; `plan.md` stays the plan inside a project.
- **D2 The template carries a common model.** The owner's direction on 30 November: every workspace has "a vision that they're working towards", gaps, work that "gets towards that" and "larger things" it belongs to, which are not necessarily releases; skills and templates will differ. Recommendation: fixed shape, local names. The template ships direction → gaps → projects → groupings plus roles, status, decisions and agent tests, empty with placeholders; Otto stays a generic engine and ships the model as a default only once a second and third workspace prove it. Next: the owner confirms.
- **D3 Template form.** Options: (a) exported from Dev by a script and published as a template repository, with CI keeping them in step; (b) a hand-kept starter; (c) Dev as a template plus a strip script. Recommendation: (a).
- **D4 Where the operating kit lives.** Options: in Dev's core, exported to the template, promoted to Otto commands when a second real workspace uses it; or in Otto now. Recommendation: Dev's core first.
- **D5 When Dev's folder is renamed.** Recommendation: after TP-5, as one scripted PR at a quiet point, with a `plans/README.md` pointer for old links.
- **D6 The published template.** Repository name, visibility and who publishes. Recommendation: a public `banodoco/workspace-template`; publishing needs the owner's go at TP-13.
- **D7 Optional packs.** Recommendation: the Codex and ChatGPT hosting stack stays in the Astrid pack for the first template.
- **D8 Plan 98 and the pack file name.** [Plan 98](../98-project-identity-and-vocabulary/plan.md) (queued) scopes the same folder rename, assumes Dev's paths were already config after Plan 95 (they are not), and also renames `plan.md` to `project.md`; its own D2, whether to rename at all, is answered by D1 here. Options: (a) absorb Plan 98 into TP-8 and cancel it with a pointer here; (b) keep it and make TP-8 depend on it. Recommendation: (a). The file name inside a project is a separate choice: keep `plan.md`, the plan within a project, or rename it to `project.md` as Plan 98 proposed.
- **D9 The line between core and the Astrid pack.** TP-1's manifest classifies every path; the owner reviews it before TP-9a moves anything. Recommendation: start with two layers, core and the Astrid pack. Split a separate software-delivery layer (release branches, product PRs, the code iterate workstream) out of core only when Marketing shows which parts don't fit.

## Source identities

astrid-dev `main` at `acd5dca7` for the audits and `a579f3b0` for this draft (both 30 November 2026); Otto `v0.1.0` (`0f908d140aeee491bf5f5985725ec4fda03891b2`). Otto changes land in `banodoco/otto` as 0.1.1, then a pin bump in astrid-dev. No product repository changes.

## References

- [Plan 95](../95-composable-agentic-workspaces/plan.md), the Otto extraction this builds on.
- [Plan 96](../96-astrid-marketing-organisation/plan.md), on hold; its first consumer.
- [Plan 48](../48-one-record-model/plan.md) and [Plan 51](../51-astrid-dev-clean-up/plan.md), earlier steps on CA-005.
- [Contribution design principles](../../docs/contribution-design-principles.md).
- Otto: [stand-up playbook](https://github.com/banodoco/otto/blob/v0.1.0/guidance/stand-up.md), [contract](https://github.com/banodoco/otto/blob/v0.1.0/docs/contract.md).
