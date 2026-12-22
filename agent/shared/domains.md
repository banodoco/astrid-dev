---
description: Map of Astrid code repositories and responsible development domains.
---

# Astrid domain map

**The one index for locating Astrid work.** Start with the user's intended outcome, not the repository name. These links identify likely owners and existing references; verify current code, pins and source SHA before changes. Add an entry only when it helps a newcomer navigate an otherwise unclear boundary. Domain-specific instructions remain with the domain owner.

| Question / domain | Canonical owner and first places to inspect |
| --- | --- |
| Vision, missing outcomes, contribution priority | [Astrid Dev vision](../../vision/README.md), [gaps](../../vision/README.md), [project catalog](../../plans/index.md). Status and ownership are *only* in each plan's `plan.md`; the catalog shows them |
| Project planning, task proof, run/review policy | [Project format](../../docs/project-format.md), [planning skill](workstreams/plan.md), [shared run contract](run-contract.md). PR evidence rules: [Astrid development skill](../start.md) |
| Authoritative projects, timelines, media, jobs, permissions | [astrid-runtime](https://github.com/banodoco/astrid-runtime), its API contracts and project/task authority |
| Agent CLI, models, creative packs, installer, MCP | [astrid-agent](https://github.com/banodoco/astrid-agent); its current [execution map](https://github.com/banodoco/astrid-agent/blob/main/docs/reference/where-things-run.md) and [setup guide](https://github.com/banodoco/astrid-agent/blob/main/docs/setup/SKILL.md) |
| Editor, user interface, timeline, export, editor extensions | [astrid-app](https://github.com/banodoco/astrid-app), especially [video editor docs](https://github.com/banodoco/astrid-app/tree/main/docs/video-editor) and [editor SDK](https://github.com/banodoco/astrid-app/tree/main/src/sdk) |
| Installation and launcher distribution | [astrid-pinokio](https://github.com/banodoco/astrid-pinokio); Agent installer, App's installed-version manifest and current product runbooks |
| Isolation, sandbox, user-consent boundary | [sandbox outcome F-007](../../vision/gaps/F-007-first-class-sandbox.md), [Plan 15](../../plans/15-openshell-safe-execution/plan.md), Agent's OpenShell setup. Do not infer sandbox security from the presence of scripts |
| Generation, model/provider execution | [creative execution gap F-003](../../vision/gaps/F-003-creative-execution.md), [inference routes Plan 12](../../plans/12-multiple-inference-routes/plan.md), Agent/Runtime product contracts |
| Rendering and finished-video options | [rendering-options Plan 27](../../plans/27-video-render-options/plan.md), App render/export paths. Remote execution belongs separately to [cloud V1 Plan 25](../../plans/25-cloud-assist-v1/plan.md) |
| Cloud execution versus fully hosted projects | [cloud V1 Plan 25](../../plans/25-cloud-assist-v1/plan.md) retains local project custody; [hosted V2 Plan 26](../../plans/26-fully-hosted-v2/plan.md) moves durable project state into hosted infrastructure |
| Shared knowledge and agent learning | [Hivemind protocol Plan 22](../../plans/22-hivemind-protocol/plan.md), [agent learning Plan 23](../../plans/23-agent-learning-integration/plan.md), [Hivemind](https://github.com/banodoco/hivemind) |
| Bugs, small fixes and user incidents | [Astrid Dev issues](https://github.com/banodoco/astrid-dev/issues) are the tracking unit, not projects. Use [Bug fixing](workstreams/bugfix.md) for recovery and [Iterate](workstreams/iterate.md) for focused repair |
| Integration, releases, public deployments | [Release skill](workstreams/release.md) and product-owned [release references](workstreams/release/sources.md) |
| VibeComfy: ComfyUI workflow authoring, node graphs and API-JSON conversion | [VibeComfy](https://github.com/banodoco/VibeComfy): the Python authoring surface agents edit, validated then compiled to ComfyUI queue JSON. The Agent pins the VibeComfy that ships; the VibeComfy repo owns its own templates, nodes and validation |
| Steerable-Motion: motion control, motion transfer and reference conditioning | [Steerable-Motion](https://github.com/banodoco/Steerable-Motion), delivered as a pack PR and pinned by the Agent; the [R18 Steerable-Motion scope](../../releases/18/evidence/scoping/steerable-motion.md) records the extraction, identity and rollback boundaries |
| Modal: serverless GPU execution and private model endpoints | [Modal](https://modal.com) hosts the private catalog endpoints (`MODAL_PROXY_TOKEN`) that `N` starts route through and the cloud worker runs. A Modal model choice is not a provider contract; routing and ledger rules are the [run contract](run-contract.md#routing-and-bindings)'s |

## Cross-repository order

The usual dependency direction is **Runtime → Agent → App → Pinokio**, although Runtime tests may also pin Agent. The exact current lock files and installed tuple must be verified in the repositories. A green check in one repository does **not** qualify the combined installed system.

A domain map is **navigation, not permission or a copied runbook**. The active repository's own instructions, current source, named task and [run contract](run-contract.md) determine what an agent may actually change or ship.
