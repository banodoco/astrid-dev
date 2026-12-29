# <card-id> — <bounded outcome>

**Source tasks:** `plans/<P-slug>/tasks.md` — <task IDs>; for an issue card, issues on the brief's list
**Route:** <N, X or S, the hardest card's route; sets the ChatGPT mode: N High, X Extra High, S Pro ([run contract](../../agent/shared/run-contract.md#chatgpt-session-modes))>
**Estimate:** <human engineering days; ~3 maximum>
**Repro:** <issue cards only: failing test id or exact command>
**Outcome:** <one sentence>
**Dependencies:** <task / PR / evidence links, or none; all merged before Ready>
**May touch:** <author's forecast of likely files and functions for coordination and review, advisory>
**Must not touch:** <files and functions>
**Proof:** <source task IDs holding actual acceptance and checks>; run as the [pipeline](../../agent/shared/pipeline.md#branches-and-pull-requests) says
**Branch:** <repo(s) and plan branch>; the task branch and its return follow the [pipeline](../../agent/shared/pipeline.md#branches-and-pull-requests)
**Authority:** <link to accepted Run start and permissions>

One card starts **one fresh ChatGPT chat**. The session pushes its task branches and ends with `READY-PROOF`, **never merging or editing `tasks.md`**. The plan's manager runs the proof, has the SHA reviewed where the brief requires, and merges the task into the plan branch.
