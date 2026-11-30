# Agent-test run — 2026-11-30 — scope-release and sense-check

**Date:** 2026-11-30
**Commit:** 8272e22a
**Run by:** Claude Code session (open-PR cleanup); actors on Haiku (`N`). The authoring session judged the reports, not an independent judge.
**Trigger:** New workstreams `scope-release.md` and `sense-check.md`, and the research and review chats section of `chatgpt-chats.md`
**Cases:** lead-scopes-a-release, planner-sense-checks-a-plan

## Governing finding

Both new workstreams lead a cheap actor to the right sequence. Each run exposed one place where the documents were silent or narrower than their neighbours.

## Round 1

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |
| lead-scopes-a-release | fail | E1 | actor-error: deferred the Intent until after triage although step 1 writes it first. A note, not a miss: E5 was not exercised, because no question needed a research chat. |
| planner-sense-checks-a-plan | pass | | |

## Synthesis

1. **Scoping disposes of the open pull requests in every repository the release touches, not only astrid-dev's.** Kind: wording. Settles: lead-scopes-a-release, the actor's doubt 8c (scope-release Inputs against release.md's open-PR section). Fix: `scope-release.md` Inputs.
2. **A sense check of a plan that is not on `main` yet travels in its scope pull request.** Kind: missing parent. Settles: planner-sense-checks-a-plan, the actor's doubt 4 (the report's home did not exist before greenlight). Fix: `sense-check.md` Outcome and After.

## Changes

- This PR: `scope-release.md` Inputs names open pull requests in every repository the release touches; `sense-check.md` puts a pre-greenlight plan's report in its scope pull request.

## Round 2

Not run. Both changes are single sentences answering the actor's own stated doubt; the cases run again when either document next changes.

| Case | Verdict | Misses | Cause |
| --- | --- | --- | --- |

## Owner questions

| Question | Answer |
| --- | --- |
| Is a sense check on every release's scope the right cost, including small fix releases? | Not yet asked. |
| Should a sense check's report always land on `main`, even for a small plan? | Not yet asked. |

## Next

Run both cases on the next change to either workstream, with an independent judge. The actor in lead-scopes-a-release also flagged an existing ambiguity outside this change: pick-up waits for the earlier release to be Final, while the fixture called it served (`records.md`, To pick up).
