# Inputs — Dev declares its structure once

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — On 30 November 2026 the owner asked, in the [planning session](https://claude.ai/code/session_011EzfW1Lc24EARJQsmbgNfo), for astrid-dev to stop hardcoding its structure ("is that kind of like a canary in a coal mine… is it overly hard coded currently?") and for its folder to be `projects` ("plans is just the wrong name"). On the same day they split the work from [Plan 113](../113-cloneable-workspace-template/plan.md): "they should be two different projects. We can run them separately with different managers".

**Prior art:** All read on 30 November 2026 against astrid-dev `main` at `acd5dca7` ([otto.toml](../../otto.toml), [scripts](../../scripts/)) and Otto `v0.1.0` (commit 0f908d140aeee491bf5f5985725ec4fda03891b2), by read-only `N` audits and hands-on mutation experiments in scratch copies; the claims were spot-checked in the code. The shared findings on tasks, issues and Otto are in [Plan 113's inputs](../113-cloneable-workspace-template/inputs.md#planning-evidence); the ones this project acts on:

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

**Approach:** One Dev module (`scripts/workspace.py`) is the only reader of `otto.toml`. Every script takes paths, ID patterns, the view marker and the repository identity from it, and a renamed-paths guard keeps it that way. The `plans/` rename follows [Plan 98](../98-project-identity-and-vocabulary/plan.md)'s design once paths are configuration. Dev adopts Otto's issue and board vocabulary, task reader and runner as Plan 113 releases them, rather than building its own.

Rejected:

- renaming relation and pipeline names through config now, since nobody renames relations;
- a CI matrix testing each mutation separately: one guard renaming every path is enough;
- new `otto.toml` tables for labels, branches and CI names before a second workspace needs to change them;
- doing the rename before scripts read their paths from config, which was Plan 98's assumption and is false today.

**Challenge:** Reviewed — the reviews recorded in [Plan 113's inputs](../113-cloneable-workspace-template/inputs.md#planning-evidence) covered this work before the split: an independent critic, a Fable design review, and an Astra review with five Luna checks. Their findings for this half are applied:

- the workspace module is the load-bearing contract, with a review stop after it;
- the guard is reduced to one row;
- the rename gets a public-export diff, both check entry points, pinned-revision history and a rollback rehearsal;
- the runner switch gets a byte-level comparison against Round 8;
- the vocabulary work is cut to ID formats and the view marker, with the rest filed as issues.

**Proof and limits:** The plan's [Completion](plan.md#completion). The measure is the renamed-paths guard (DD-4) going green and staying green, and the agent-test baseline matching Round 8 after DD-8. Limits: code no check or test runs is not covered by the guard.

**Review rounds:** Recommended: one review stop (RS1, at most one round) after the workspace module and the scripts moving onto it, because the guard, the rename and the adoption tasks build on that contract; and a final review (R, at most one round). Agreed by the Release 16 Lead under the owner's delegation, 1 Dec 2026 (#2030 7308831362).

**Run start:** Lane [workspaces](../../releases/17/briefs/workspaces.md): the brief records the owner's go, authority and limits.

## Owner decisions

- **D-cancel.** On 2 December 2026, in direct conversation with the workspaces orchestrator, the owner said "let's just cancel Plan 114". Everything already landed on `main` stays. DD-5, DD-8 and R are not run, the 4 December rename window is cancelled, and manager `r17-p114-manager` was told to stop (#2360). The remaining ground moves to banodoco/otto's astrid-dev adoption project. D2 below is superseded.
- **D1 The unit of work is called `projects`.** Decided 30 November 2026: in the planning session, "projects is probably like the right name across the board… plans just capture something that's within a project", and "maybe it makes sense that it's… still custom, for different people". Choice: Dev's folder becomes `projects/`, renameable in config; the file inside each project stays `plan.md` (the owner left this to the planner: "I'll let you be the judge").
- **D2 When the folder is renamed.** Decided 30 November 2026: the owner accepted the recommendation ("And I agree with all your recommendations"). Right after the guard (DD-4) and RS1, as one change at a moment with no lane run in flight, announced on the open lane boards a day ahead, with a `plans/README.md` pointer and frozen history left unedited. The exact window is confirmed with the owner, as the lane brief's Owner only lists. On 1 December 2026 the owner delegated it ("I'm happy for you to land everything else"); the orchestrator set Friday 4 December from 10:00Z, or the first hour after Release 16 is announced Final if later, announced on the lane boards on 3 December.
- **D3 Plan 98.** Decided 30 November 2026: ("I'm happy to… absorb 98 into this"): Plan 98 is cancelled and absorbed into DD-5.
- **D5 One check list needs an Otto seam.** Decided 30 November 2026: the owner chose option A ("A please, make the rest of decisions yourself please"). DD-3 is delivered in two parts. Part 1, merged first: Dev's link, source and heading checks run on Otto's code and an empty folder gives a message. Part 2, after [Plan 113](../113-cloneable-workspace-template/tasks.md)'s TP-10 is in an Otto release and Dev pins it: Dev's registry is assembled from Otto's with Dev's own triggers, scopes and exclusions declared as policy, and the two entry points list the same check IDs. No Dev assertion or golden output is rebaselined.
- **D6 DD-4's guard, narrowed to what can be proved.** Decided 30 November 2026 by the orchestrator under the owner's delegation ("make the rest of decisions yourself"), after an independent Opus review; the owner may overrule. DD-4's author found that (1) Otto v0.1.0's link check does not exempt frozen history, so `otto check` cannot pass on a renamed copy before TP-10, and (2) the unit suite cannot pass on a renamed copy, because `test_views`, `test_agent_documents` and `test_golden` assert today's names. The guard becomes a renamed-copy run of Dev's check, `sync` and the skills build, plus an AST scan of `scripts/` for any literal `[paths]` value, which also covers code no check or test runs. `otto check` joins when TP-10 is pinned. DD-5 gains the same dependency, because five frozen files link into `plans/`, and lists the three tests it must rename.
- **D7 DD-3 part 2 is delivered narrowed.** Decided 1 December 2026 by the orchestrator under the owner's delegation ("make the rest of decisions yourself"), after an independent Opus review; the owner may overrule. D5 asked for one assembled check list and forbade any rebaselined Dev assertion; the two cannot both hold. Merging the lists changes two literal ID-list assertions in `test_otto_delivery_pipelines.py`, and Otto 0.2.0's check policy has no dependency or diagnostic-ownership seam, so a documentation rule cannot skip after a bad catalog and generated-views cannot drop errors another check owns. Part 2 is therefore Dev's triggers, scopes, exclusions and wording declared once as Otto policy in `otto.toml` (task `DD-3-p2` at 0cd87029), so `otto check` and `astrid_dev.py check` both pass with one set of rules and the renamed-copy guard covers it. The single ID list, the Otto seam (a TP-11), another Otto release and an exception for the two assertions are the follow-up [#2508](https://github.com/banodoco/astrid-dev/issues/2508). Plan 114's Completion lines do not depend on it.
- **D8 The policy's literal paths are part of the rename.** Decided 1 December 2026 by the orchestrator under the owner's delegation, after a manager reproduction: Otto 0.2.0's check policy cannot name a `[paths]` key (`required_files` takes literal Markdown paths and the anchor pattern is a static regex), so Dev's policy in `otto.toml` repeats five paths and the anchor domain, and a `[paths]`-only change leaves `otto check` red on a renamed copy. Until Otto can reference a path key (follow-up [#2508](https://github.com/banodoco/astrid-dev/issues/2508), for the next Otto release), the policy lines are rewritten together with `[paths]`: by the renamed-copy guard in its scratch copy, which asserts they are the only edit beyond `[paths]`, and by DD-5 in the real rename.
- **D4 The agent-test baseline.** Decided 30 November 2026: with Plan 109's closure, [Round 8](../../agent-tests/runs/2026-11-30-z-otto-frozen-head-round8.md) is the baseline DD-8 must match.

## Source identities

astrid-dev `main` at `acd5dca7` for the audits and `73460b15` for this split (30 November 2026); Otto `v0.1.0` (`0f908d140aeee491bf5f5985725ec4fda03891b2`), then the Otto release from Plan 113 for DD-6 to DD-8. astrid-dev only; no product repository changes.

## References

- [Plan 113](../113-cloneable-workspace-template/plan.md), the Otto half.
- [Plan 98](../98-project-identity-and-vocabulary/plan.md), cancelled and absorbed here.
- [Plan 95](../95-composable-agentic-workspaces/plan.md), which moved Dev onto Otto.
- [Contribution design principles](../../docs/contribution-design-principles.md) and the [extending guide](../../docs/extending.md).
