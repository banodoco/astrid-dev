---
description: How work moves from a vision gap to a published release, who does what at each level, and how branches and pull requests are used.
---

# The pipeline

How work moves from a vision gap to a published release, who holds it at each step, and how it is committed. This is the one overview; each step links the page with the detail, and the [run contract](run-contract.md) holds the rules on safety, proof and permission that bind every step.

**In one paragraph.** Work goes down one start message at a time and comes back one commit at a time. The owner decides scope, the lane split, every go and publication. The Lead runs the release and is the only session that merges into `release/<N>/main`. A lane orchestrator, or outside a lane a plan's manager, is the plan's accountable agent: it answers for the plan and accepts it when it is finished. The plan's manager merges each task into the plan branch. Workers and chats do one task each, push it, and never merge. Whoever runs a level closes it, and each level's `done` needs the level below. astrid-dev holds every record; the product repositories (astrid-agent, astrid-app, astrid-runtime and the others a release lists) hold only code, on the branches below.

## The steps

1. **Gap to plan.** A gap says what must improve; a plan says what is built. A scope PR adds the plan's `plan.md`, `inputs.md` and `tasks.md`, and the owner's greenlight sets its Scope decision to `Accepted` ([plan](workstreams/plan.md)). *What goes wrong:* a plan without an exact proof per task, so its worker invents one.
2. **Plan to release.** The incoming Lead scopes the release ([scope release](workstreams/scope-release.md)) and lists the plans in `releases/<N>.md`; the owner chooses what ships by approving that list. The Lead then cuts `release/<N>/main` and each plan's branch ([release](workstreams/release.md)). *What goes wrong:* a branch cut before the repository's allow rules let workers push.
3. **Release to lanes.** The Lead proposes two or three ways to group the plans; the owner chooses. The Lead writes each lane's brief, the owner records the go in it and sends the launch ([lanes](../roles/leader/lane-orchestrators.md)). *What goes wrong:* a brief that assumes something its repositories don't do; run its [agent tests](workstreams/improve.md#agent-tests) and check its proof against the repository's CI before the go.
4. **Lane to tasks.** The accountable agent keeps the queue moving: it starts each ready task with one start message ([start-session](workstreams/start-session.md#procedure) step 7) and checks in hourly. *What goes wrong:* a silent session; the [liveness clock](run-contract.md#coordination-boards-and-check-ins) nudges at 2 hours and acts at 3.
5. **Task to plan branch.** The worker pushes its task branch and posts READY-PROOF; the plan's manager merges it, proves the merged tree and ticks it ([branches and pull requests](#branches-and-pull-requests)). *What goes wrong:* a stale base when tasks run in parallel, which is why the proof runs on the merged tree; a needed file outside Scope, which is a BLOCKED naming the lines.
6. **Plan to release branch.** When the plan's tasks are merged and its reviews accepted, the manager reports the plan ready. The accountable agent runs the plan's full proof, then sends what fails back to the manager as tasks, fixes a small thing itself, or makes the plan ready and opens one PR per repository into its designated landing branch: `release/<N>/main` where the repository has release branches, or `main` for a repository without them. The Lead merges the release-branch PR; for a repository without release branches, pack work lands by PR to `main` and the release pins the commit it ships. The accountable agent then opens the plan's completion PR. *What goes wrong:* two plans landing at once; the Lead merges release-branch PRs one at a time and announces each, and the others merge forward.
7. **Release to users.** A Qualifier, one session per release, checks the candidate against the release's bar, written with its scope ([qualification](workstreams/release-qualification.md)); the Lead freezes and, with the owner's go, publishes ([release](workstreams/release.md)). *What goes wrong:* checks written against code still moving, or a freeze too close to the cut for one fix.

## Who does what

| Level | Record | States | Opened by | Run by | Merges | Closed by |
| --- | --- | --- | --- | --- | --- | --- |
| **Release** | `releases/<N>.md`: `**State:**` and `## Branches` | `Draft`, `Final` | the Lead, from the template; the owner chooses what it ships | the Lead | each ready plan PR into `release/<N>/main`, one at a time | the Lead, after the owner's go to publish |
| **Lane** | `releases/<N>/briefs/<lane>.md`: `**State:**`, `**Go:**` | `prepared`, `running`, `paused`, `done` | the Lead writes the brief; the owner records the go and sends the launch | its orchestrator | (its plans' merges) | its orchestrator, once every plan is `done`: State `done`, manager stopped, check-in cancelled, a closing note to the Lead |
| **Plan** | `plans/<PP>-<slug>/plan.md`: `**Status:**`, `**Owner:**` | `queued`, `active`, `blocked`, `paused`, `done`, `cancelled` | a scope PR the owner greenlights | its accountable agent | task branches into its plan branch | its accountable agent's completion PR, after the Lead merges the plan |
| **Task** | a row of `tasks.md`: its Progress cell | `[ ]`; `[x]` with its merge; or a disposition such as `blocked: <reason>` | its accountable agent, by a start message | one worker: a session, a subagent or a ChatGPT chat | nothing | the accountable agent ticks it in its next progress PR; a worker never edits `tasks.md` |

## Who proves what

**Each level runs the narrowest proof that shows its own work works, and hands up what it could not show.** Breadth belongs to one place, the release's Qualifier, so no plan runs the whole world and nothing is dropped between levels.

| Level | Shows | Narrowest proof | Where | Hands up |
| --- | --- | --- | --- | --- |
| A task's worker | its card's outcome | the card's Focused proof: tests that fail without the change, plus the existing tests in the files it touched | hosted Linux CI (the repository's focused-proof workflow, on the task branch's push), or its own checkout | `READY-PROOF` with the run id, and `claims left:` for anything the card claims that those tests cannot show |
| The plan's manager, merging a task | the task still works inside the plan | the same focused tests on the merged tree | the focused-proof workflow on the merged scratch ref | `MERGED` with the run id; it copies `claims left:` into the row's Progress cell |
| The plan, at its review stops and plan PR | the plan's Completion | its review rows ([review](../roles/manager/review.md)), and one full CI run on the plan PR's head | `ci.yml`, once | the plan PR lists every row's `claims left:` |
| The release's Qualifier | the release works as a whole | the by-id comparison with the served release at each landing; full suites, journeys, install, update and rollback, cross-plan and real-machine rows on the candidate | hosted CI and the machines its bar names | its verdict: every claim left is a passed row, a failed row, or a named limit ([qualification](workstreams/release-qualification.md#the-coverage-map-is-the-backlog)) |

- **Narrow means sufficient, not small.** A unit that rewrites a shared core may need its whole pack, as a brief can rule; a unit that renames a helper needs the tests that call it.
- **A claim left is not a failure.** It is the next level's to prove. It is lost only if nobody writes it down, so every `READY-PROOF` says `claims left: none` or lists them.
- **No level re-runs a lower level's proof as its own,** except the merged-tree run, which proves the join.

## Branches and pull requests

Repositories without release branches land pack work by pull request to their `main`; the release records and pins the exact shipped commit. Do not invent a `release/<N>/main` for those repositories. An outside-lane plan's `Run start` names this repository landing rule instead of a release branch; in a lane, `Run start` remains the pointer to the lane brief.

1. **Pull requests go only into designated landing branches:** `release/<N>/main` in a product repository with release branches, `main` in astrid-dev, and `main` in a repository without release branches. Nothing else gets one.
2. **One task, one branch, one author.** The worker commits on `task/<PP>/<id>`, cut from the plan branch at the SHA its start message pins, pushes it, and posts `READY-PROOF <repo> <branch> <sha> <tests run with the run id, or "not run"> claims left: <none, or the list>` on its creator's board ([who proves what](#who-proves-what)). A subagent works in a worktree its creator names, returns the SHA, and its creator pushes.
3. **Only the plan's manager writes a plan branch** (the accountable agent too, for the small fixes it makes at acceptance), or in a lane whoever its brief names. In a scratch worktree it merges the task's SHA into the plan branch's current head with `git merge --no-ff -m "Merge P<PP>-<id>: <title>"`, runs the task's focused proof on that merged tree, pushes, posts `MERGED <id> <merge sha>` ending with the `closed:` line, and deletes the task branch, by the [close a task](workstreams/close-task.md) workstream. If the proof fails it discards the worktree, pushes nothing, and sends the failure back to the author. `git log --first-parent <plan branch>` is then the plan's task list.
4. **Reviews are by SHA.** The plan's manager starts a fresh reviewer on a head SHA; its verdict goes on its creator's board, and each finding becomes a `tasks.md` row or a recorded decline ([review workstream](../roles/manager/review.md)).
5. **One plan PR per plan per repository.** When a plan's tasks are merged and its review stop accepted, use the repository's designated landing rule: where it has release branches, the accountable agent merges `release/<N>/main` forward, runs the repository's full CI on that head (`workflow_dispatch` of `ci.yml`, once), opens the PR into `release/<N>/main` and posts it on the Lead's board; where it has no release branches, pack work lands by PR to `main`, and the release pins the exact commit it ships. Do not infer a different merge owner or invent a release branch. A plan that changes several repositories posts its PRs in merge order.
6. **astrid-dev records:** one scope PR and one completion PR per plan, and at most one progress PR per lane (or per plan outside a lane) at each hourly check-in, only when state changed. They auto-merge on a passing check; the completion PR needs independent review.
7. **Undo a task with `git revert -m 1 <merge sha>`** on the plan branch; history is only added to.
