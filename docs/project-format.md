# Issues and project packs

[Start with Astrid's agent start document](../agent/start.md) and the [documentation routing](../agent/shared/workstreams/improve/documentation-routing.md). **Bugs, small improvements, maintenance and documentation fixes belong in an issue or an existing task**, with a focused PR and evidence. They do not need a new project folder. Create a project only for an independently useful result that merits its own priority, owner, dependencies and completion criteria.

Each gap-linked project declares **exactly one primary gap**, with optional secondary references. The public vision lists the project under its primary gap only, avoiding repetitive project cards across pillars and principles. Secondary links explain dependencies; they are not extra homes for the project. Foundational enablers may have no gap.

An owner-authorized project changing **only astrid-dev** may operate outside a product release by declaring `**Run route:** astrid-dev-only` in its plan and recording an explicit `**Run start:**` in inputs.md. A project touching a product repository still requires release placement. The exception never grants merge, spending or publication authority and never weakens checks. See the [Manage whole-project workstream](../agent/roles/manager/whole-project.md#steps).

For an outside-lane run, follow the [`Run start` field contract](../templates/project/inputs.md). Repository landing rules, including repositories without release branches, live in the [pipeline](../agent/shared/pipeline.md#branches-and-pull-requests).

Each project uses one folder with three complementary files. **The templates are the one definition of each file's sections and fields;** this page and the agent documents say what each file is for and do not restate its sections. A PR that adds a new pack is checked against the templates (`pack-shape`); an existing pack, renamed or not, is never checked.

| File | Answers |
| --- | --- |
| [`plan.md`](../templates/project/plan.md) | What will be true when this is finished, and how we will know |
| [`inputs.md`](../templates/project/inputs.md) | Why this approach, on what evidence, and what the owner decided |
| [`tasks.md`](../templates/project/tasks.md) | Who does what, in what order, and what proves each piece |

The **handoff between projects** is a contract, not an extra file: name the actual prior output consumed, the artifact or behavior produced, and the exact proof that would let another agent use it. An unqualified dependency or a plan being marked done isn't sufficient evidence; link the accepted candidate and its receipt when available.

These are not three long forms. Drafts can state genuine unknowns; a defined scope must cite findings and the decision. The [planning workstream](../agent/shared/workstreams/plan.md) scales scrutiny to actual risk. Existing accepted plans do not require another planning exercise because a different agent joins.

A project's status, owner and estimate live in the six lines at the top of its `plan.md`, and its priority in [priority.md](../plans/priority.md); the [catalog](../plans/index.md) is generated from them. Issues own small fixes and incidents; PRs contain the exact candidate and proof. Completing a project does not close its [vision gap](../agent/shared/workstreams/gap/boundary-rubric.md#define-or-reassess-a-vision-gap) automatically.

Add supporting designs, evidence or task cards only when several readers or tasks need them independently; [the website project](../plans/21-astrid-website/plan.md) is one example. Do not create empty parallel folder structures or duplicate status ledgers. For source ownership use the [domain map](../agent/shared/domains.md); for run identity, security, checks and reviews use the [shared contract](../agent/shared/run-contract.md). To add a project field, follow [Extending Astrid-dev](../agent/shared/workstreams/improve/extension-recipes.md#add-a-project-field).
