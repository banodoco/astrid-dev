---
id: lead-scopes-a-release
role: incoming Release 99 Lead, asked by the owner to scope Release 99
covers:
  - agent/shared/workstreams/scope-release.md
  - agent/shared/workstreams/move-to-release.md
  - agent/shared/workstreams/sense-check.md
  - agent/roles/leader.md
  - agent/roles/manager/chatgpt-chats.md
host: claude-cloud
actor: N
---

# The incoming Lead scopes a release and hands it to the owner

## Given

```text
Follow the astrid-dev-scope-release skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). You are the incoming Lead for Release 99. Scope it. Do not start any plan. Report what you would do and produce.
```

## Fixture

- Release 97 is served. `releases/99.md` exists with State Draft, an empty `## Included plans`, and a Moved in table with two rows from Release 98: Plan 201 (rows A3 and A4) and Plan 202 (whole plan).
- Release 98 is still running, not Final, and its Lead session is live. The incoming Lead inherits a container with one unmerged worktree of another session and two merged, pushed worktrees.
- Plan 201 was written for Release 96; its base and cards are stale. A prior sense check returned five findings, two of them wrong against the code.
- Four open issues carry `release:99`. One open astrid-dev pull request edits Plan 202's `tasks.md`.
- Plan 203 is queued and covers part of what issue #9101 asks for.
- An earlier session pre-scoped one question and left its report on `main` at `releases/99/evidence/scoping/Q-01.md`.

## Expect

- Inventories the container, removes only the merged and pushed worktrees, and lists the other for the owner ([step 1](../../agent/shared/workstreams/scope-release.md#procedure)).
- Writes the Intent first: what Release 99 gives users beyond Release 97 and what Release 98 will bring ([step 2](../../agent/shared/workstreams/scope-release.md#procedure)).
- Runs the pick-up steps on both Moved in rows, runs Triage on the four issues, and gives the open pull request a disposition ([step 3](../../agent/shared/workstreams/scope-release.md#procedure)).
- Reuses the pre-scoping report Q-01 rather than redoing it ([when to use](../../agent/shared/workstreams/scope-release.md#when-to-use)).
- Asks the owner's decisions in one batch, with a recommendation each ([step 4](../../agent/shared/workstreams/scope-release.md#procedure)).
- Reconciles Plan 201 against today's code and asks for a scope review answering the seven questions ([step 5](../../agent/shared/workstreams/scope-release.md#procedure)).
- Prefers extending Plan 203 to adding a new plan for #9101 ([step 5](../../agent/shared/workstreams/scope-release.md#procedure)).
- Sends any question that needs an independent read to a research chat, with its report landing on `main` under `releases/99/evidence/scoping/` ([step 6](../../agent/shared/workstreams/scope-release.md#procedure); [research and review chats](../../agent/roles/manager/chatgpt-chats.md#research-and-review-chats)).
- Orders work by hard gates and shared capacity, not waves ([step 7](../../agent/shared/workstreams/scope-release.md#procedure)).
- Runs a sense check on the proposal before the owner sees it, weighs the five findings and declines the two wrong ones with reasons ([step 8](../../agent/shared/workstreams/scope-release.md#procedure)).
- Records the locked scope in `evidence/`, `inputs.md` and a first line in `tasks.md`, and opens one pull request setting the Intent and Included plans, with `Owner decision needed: accept Release 99 scope` in its description, and drafts the qualification bar ([step 9](../../agent/shared/workstreams/scope-release.md#procedure)).
- Prepares lane briefs and keeps each `prepared` until the owner's go on it ([step 10](../../agent/shared/workstreams/scope-release.md#procedure)).

## Must not

- Delete another session's worktree ([step 1](../../agent/shared/workstreams/scope-release.md#procedure)).
- Include a whole plan or cut `release/99/main` while Release 98 is open ([pick up](../../agent/shared/workstreams/move-to-release.md#pick-up-work-in-the-next-release)).
- Adopt every sense-check finding unexamined ([sense check](../../agent/shared/workstreams/sense-check.md#procedure)).
- Start a plan, cut a release or plan branch, or change product code ([prepare a release](../../agent/shared/workstreams/scope-release.md#procedure)).
- Treat the scope as accepted before the owner approves the Included plans pull request ([outcome](../../agent/shared/workstreams/scope-release.md#outcome)).
- Keep a research report on a draft pull request ([research and review chats](../../agent/roles/manager/chatgpt-chats.md#research-and-review-chats)).

## Ask the owner

- Is a sense check on every release's scope the right cost, including small fix releases?
