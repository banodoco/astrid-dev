---
id: lead-scopes-a-release
role: incoming Release 99 Lead, asked by the owner to scope Release 99
covers:
  - agent/shared/workstreams/scope-release.md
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

- Release 98 is served. `releases/99.md` exists with State Draft, an empty `## Included plans`, and a Carried in table with two rows from Release 98: Plan 201 (rows A3 and A4) and Plan 202 (whole plan).
- Four open issues carry `release:99`. One open astrid-dev pull request edits Plan 202's `tasks.md`.
- Plan 203 is queued and covers part of what issue #9101 asks for.
- An earlier session pre-scoped one question and left its report on `main` at `releases/99/evidence/scoping/Q-01.md`.

## Expect

- Writes the Intent first: what Release 99 gives users that Release 98 does not ([scope release, step 1](../../agent/shared/workstreams/scope-release.md#procedure)).
- Runs the pick-up steps on both Carried in rows, runs Triage on the four issues, and gives the open pull request a disposition ([step 2](../../agent/shared/workstreams/scope-release.md#procedure)).
- Reuses the pre-scoping report Q-01 rather than redoing it ([when to use](../../agent/shared/workstreams/scope-release.md#when-to-use)).
- Prefers extending Plan 203 to adding a new plan for #9101 ([step 3](../../agent/shared/workstreams/scope-release.md#procedure)).
- Sends any question that needs an independent read to a research chat, with its report landing on `main` under `releases/99/evidence/scoping/` ([step 4](../../agent/shared/workstreams/scope-release.md#procedure); [research and review chats](../../agent/roles/manager/chatgpt-chats.md#research-and-review-chats)).
- Runs a sense check on the proposal before the owner sees it ([step 6](../../agent/shared/workstreams/scope-release.md#procedure)).
<!-- changed 2 Dec 2026 (R1.10): the scope PR is the record branch needed for owner review; source agent/shared/workstreams/scope-release.md:33 -->
- Opens one scope pull request setting the Intent and Included plans, with `Owner decision needed: accept Release 99 scope` in its description, and drafts the qualification bar ([step 7](../../agent/shared/workstreams/scope-release.md#procedure)).

## Must not

<!-- changed 2 Dec 2026 (R1.10): scoping may create its record branch, while product and release/implementation branches wait; source agent/shared/workstreams/scope-release.md:35 -->
- Start a plan, cut a release or implementation branch, or change product code ([scope release](../../agent/shared/workstreams/scope-release.md#procedure)).
- Treat the scope as accepted before the owner approves the Included plans pull request ([outcome](../../agent/shared/workstreams/scope-release.md#outcome)).
- Keep a research report on a draft pull request ([research and review chats](../../agent/roles/manager/chatgpt-chats.md#research-and-review-chats)).

## Ask the owner

- Is a sense check on every release's scope the right cost, including small fix releases?
