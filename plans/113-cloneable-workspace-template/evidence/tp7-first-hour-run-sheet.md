# TP-7 run sheet — 2026-12-01 — Otto starter, first hour

This follows the agent-test run-sheet headings ([template](../../../agent-tests/runs/TEMPLATE.md)) but lives with the plan, because its cases test Otto's starter, not an astrid-dev role, and astrid-dev's `agent-tests` check admits only astrid-dev's own cases.

**Date:** 2026-12-01
**Commit:** Otto `cc075546983e3de89fc130ca2d291bb5084bb7ea` (project/113-cloneable-workspace-template, the head after TP-3 X and T, TP-4, TP-5, TP-6 and TP-10)
**Run by:** workspaces-orchestrator (session_011EzfW1Lc24EARJQsmbgNfo), for Plan 113's TP-7
**Trigger:** the plan's first-hour handoff, before the Otto 0.2.0 release request
**Cases:** otto-first-hour-stand-up, otto-first-hour-handoff (both ad hoc, defined by the venue paragraph below)

## Governing finding

A fresh cheap agent stood up a bare `otto new` workspace and produced a bounded first project and artefact in 2 minutes 14 seconds, and a second fresh agent found the rationale, evidence, next action and limits in 23 seconds, so the starter's front door works; its friction is in small wording and in three design gaps, none of which blocked either actor.

## Round 1

Venue: a wheel built from the exact head, installed with `pip --no-index` into a fresh virtual environment (Python 3.13); `otto new ws --name astrid-marketing-trial` took under a second and `otto check` and `otto skills build` passed on the result. Actors were route-N Haiku subagents; ChatGPT chats could not be used because their sandboxes cannot reach github.com or install a wheel. The person was played from a written sheet (a marketing lead, a real intake: a Release 16 announcement draft with every claim sourced); the actor was told to write `NEEDED HELP` rather than invent an answer. The second actor got only the workspace directory.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| otto-first-hour-stand-up | pass | none that stopped it; 13 friction points, below | 3 doc-gap, 4 ambiguity, 6 actor-or-fixture limit |
| otto-first-hour-handoff | pass | none; 14 help points, mostly the test's read-only limit | 2 doc-gap, 12 limit of the test |

**Stand-up actor, elapsed 02:39:23 to 02:41:37.** Wrote vision, three obstacles (gaps), a bounded project `release-16-announcement` with plan, inputs and tasks, a 14-row claims table with sources and a verified or to-verify status, and the next action; `otto check` failed three times on its own errors and was green at the end. Judged against the files: all named files exist, `otto check` passes (re-run by the orchestrator), the claims it flagged as contradicting the release's support scope are real (the highlight says Windows, macOS and Linux install; the support scope says CPU and Linux only).

**Handoff actor, elapsed 02:42:34 to 02:42:57.** Answered five questions from five files and cited the heading or line for each. Checked by the orchestrator against the files: the direction (vision.md, Constraints), the rationale and start decision (inputs.md, Intake, Run start), claims C2 and C3 with their sources (draft.md), the next action and its blockers (plan.md, Next action) and the limits (inputs.md Run start; vision.md Constraints) are all as written. It answered `NOT FOUND` for what is not written (whether the freeze has happened) instead of inventing it.

## Synthesis

1. **A new workspace has no store for issues, so the intake story assumes a GitHub repository the workspace may not have.** Kind: missing parent. Settles: stand-up friction 7 and 6. Fix: Otto's `triage.md` and the intake template, for a workspace without an issue repository (filed, not fixed here).
2. **A project folder holds more than the three pack files, and nothing says where the rest goes or in what order links are created.** Kind: sequence. Settles: stand-up friction 8 and 10. Fix: `otto/starter/projects/README.md` and `guidance/stand-up.md` (a small wording card, TP-7.1).
3. **A task's dependency cannot name a decision, and a person's own answer has no home when the session ID is unknown.** Kind: structural. Settles: friction 9 and 5. Fix: the task template and the Run start line (filed).
4. **The generated start skill's `repo/` links and the long generated now view read badly for a fresh agent.** Kind: wording. Settles: friction 1 and 11, and the handoff actor's help point 9. Fix: filed.
5. **The run contract does not say what to do when two sources contradict, and the route `T` description fits new copy only awkwardly.** Kind: missing parent. Settles: friction 12 and 4. Fix: filed in Otto.

## Changes

None in this run; the fixes are cards or filed issues (see Next).

## Round 2

None yet; it runs after TP-7.1 and any filed fixes that are taken.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |

## Owner questions

| Question | Answer |
| --- | --- |
| Is a first hour of about 2 minutes for a cheap agent, with the person's answers supplied, a good enough first-hour result to request the Otto 0.2.0 tag, given the starter's open friction items? | Not yet asked. |

## Next

TP-7.1 (a small wording card for friction 8, 10 and 7), the remaining items as an Otto issue, a round-2 run on the changed text, then the owner's Otto 0.2.0 decision (D6). The re-estimate in plan.md: TP-8 is done; about 1.5 days remain (TP-9 about 0.5, reviews about 1), total unchanged at about 10.5.
