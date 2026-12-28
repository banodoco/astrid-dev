# C · Share and fork a creative app

**Project:** Share and fork a creative app

**Goal:** A developer or agent can change a focused review app and give it to another creator who uses it with their own work.

**Status:** Proposed for review, outside the project catalog.

**Owner:** Unassigned

**Estimate:** TBD after the first bounded comparison.

**Waiting on:** A public edit and task path, an independently loadable viewer, redistributable dependencies and an explicit trust model.

**Start:** [Program](../../README.md) · [Build sequence](../../ROADMAP.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Astrid contribution guide](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/docs/contribution-workflow.md)

**Vision gaps:** [LS-003, connected tools](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-003-full-stack-contributions.md), [LS-005, agent tools](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/LS-005-agent-managed-tools.md) and [CA-004, contribution discovery](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/vision/gaps/CA-004-sharing-and-discovery.md).

## Outcome and scope

Ship a small reference app with a viewer, a transcript or shot list and one supported action. Have a second author fork it into a shot-review tool. A later music example can bind a known beat grid to a visible cue. Treat grants, workspace choice and the project itself as new local inputs. Exclude a public marketplace, arbitrary code execution and a general visual programming system.

## Existing work and decision

Extend [the SDK examples](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/src/examples/transcript-panel-example.ts) and [pack capability discovery](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/142-pack-relationships/tasks.md#L26-L28). Work through [45](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/45-component-connections/plan.md) for typed connections and [46](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/46-agent-workspace-operations/plan.md) for agent workspace actions. Retain the [trusted tool lifecycle](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/plans/41-agent-managed-tools/plan.md#L31-L37). A fresh author must be able to build against released or test-packaged artifacts without the original editor checkout.

Start with a standalone example and a documented set of package versions. Add a reusable app description only if the second implementation demonstrates the need. See [planning evidence](inputs.md) for alternatives and the open decision.

## Sequence and readiness

Begin with a clean install from pinned public packages. Prove a one-click navigation action and one authorized edit. Fork the app with another view. Defer the music example until 45 supplies the typed binding and 149 supplies compatible timing cases. Test dependency failure, cancelled activation and safe recovery. Publish only after separate distribution and license review.

The [task outline](tasks.md) proposes at most 2 review rounds in total. The budget and scope are pending. It assigns no release slot.

## Interfaces and handoff

Consume versioned tool identities, compatibility declarations, public operations and authorized media. Ship a source template, dependency lock, sample synthetic project, license inventory and optional starting layout. Bind local resource slots at open time. Do not copy tokens, local paths, private media, project references or live session identifiers. A persistent output-changing binding belongs to the project.

## Completion

A new author builds the fork without changing core or importing from an App checkout. A fresh workspace shows its own media. Removing an optional tool leaves an honest degraded view. Denying a required action blocks just that action. A broken update rolls back and no late callback changes the film.

Use [the shared acceptance examples](../../review/ACCEPTANCE.md) and record the actual build, fixture, environment and remaining limits. Any broader release or platform claim needs separate qualification.
