---
description: Route documentation changes to the canonical product, vision, project or agent guidance source.
---

# Documentation routing

## Write or improve documentation

**Writing uses the same reviewed issue/PR pipeline as code; no new project or evidence form for small edits.** Find the owner of the information before making a second document:

| Writing work | Canonical source and route |
| --- | --- |
| Vision, artistic pillars, creator principles, public copy | [Vision](../../../../vision/README.md). Edit the source files in `vision/` using [the element template](../../../../vision/templates/subject.md) and [the aspiration template](../../../../vision/templates/aspiration.md); adding or rewording an aspiration or its lists needs an owner-approved PR. After merge, CI refreshes their derived overview on `main` and publishes the public JSON feed. Don't copy editorial content into Astrid App |
| Gap statements or gap evidence | Follow [the gap-writing procedure](../../../../docs/contribution-workflow.md#define-or-reassess-a-vision-gap). Material changes need a boundary review; evidence-only updates use normal PRs |
| New project scope, plan decisions or task briefs | [Project catalog and pack](../../../../docs/project-format.md); new scope uses reviewed project proposals, existing project changes inherit the owner and accepted scope |
| Agent instructions, workflows or contributor docs | [Agent start document](../../../start.md), role and workstream documents under `agent/`, [run contract](../../run-contract.md), or this guide—each owns its own concern. For adding agent documents, checks, generated views, or project fields, see [Extending Astrid-dev](../../../../docs/extending.md). Documentation CI checks these paths |
| Product API, UI, installer or extension technical docs | The owning [product repository](../../domains.md). Submit the documentation PR there and link it to the relevant issue/project |
| Typo, small wording or README improvement | Normal, focused PR. No project, new skill, evidence-pack file or planning ceremony |

Describe the intended correction and relevant source; give a real reviewer a way to verify technical claims. For consequential vision/architecture changes, review the *meaning*, not just Markdown validity. Don't invent a documentation-only state machine or keep copies of old drafts for posterity.

For landing, use [Land](../land.md). For validator and agent-test proof, follow [Improve](../improve.md).
