# Path to 1.0

Make Astrid an open, dependable, fast and extensible creative environment where people and agents pursue ambitious work and build on one another's tools and knowledge. See our [vision](vision/README.md).

**Last reviewed:** 2026-12-20 for the Rust and cloud release sequencing.

## Focus now

[Release 18](releases/18.md) is the running 0.1-series patch, and [Release 19](releases/19.md) opened early on 20 Dec 2026 under the early-start exception to run beside it: three lanes — open-timeline integration, the bounded [Molten workspace](releases/19/briefs/molten-workspace.md) witness and the measured [generation-speed](releases/19/briefs/generation-speed.md) programme — prove the studio read-only and faster.

Beyond them, three unopened `Draft` releases stage the next milestones: [Release 20](releases/20.md) replaces the timeline engine with one Rust+WASM core and ships the native application, [Release 21](releases/21.md) completes the native headless workspace runtime inside 0.3, and [Release 22](releases/22.md) activates cloud on that runtime. What may start when is stated in [Release sequencing and gating rules](#release-sequencing-and-gating-rules); a draft authorizes no work.

The [independent creative foundation](vision/gaps/LS-006-independent-creative-foundation.md) stays the proposed route to the extensible-foundations milestone, and the native core is an implementation behind existing contracts rather than a big-bang rewrite — see [the proposed architecture](plans/100-language-independent-foundation/architecture.md). This is direction, not a release assignment, a deadline, or a reason to interrupt running releases.

## Release sequencing and gating rules

**Set 20 Dec 2026 from independent evidence** — four DeepSeek scout audits, a dual Codex GPT-6.3 Astra sense check (foundations and sequencing) and a Claude Opus 5.5 review, [recorded with their dispositions](releases/20/evidence/rust-and-cloud-release-sense-check.md). These rules say what may start when and what must be true first. They authorize no launch, branch, dispatch, migration, spend or publication.

**One active release per plan.** A plan's rows are worked by the release whose lane holds them, and a plan belongs to one lane brief at a time. A later release may list a plan's rows as a staged pickup — Release 20 carries Plan 100's `NF-4..R` and Plans 102/130's remaining rows while Release 19's lane still holds them — without moving those rows or creating a second writer. No tooling change enforces this; the rule and a lane-brief card allowlist stay a recorded future option.

**What goes when.**

- **Release 18 → 19.** Release 19 opened early beside Release 18 under the early-start exception: the two run on their own dedicated hosts and never share a workspace or a branch, and no Release 20 scope enters an 18 or 19 branch.
- **Release 19 (0.2, minor).** Proves the studio read-only: the frozen `NF-1..NF-3` contract draft, `102 TE-1`'s rejection fixtures and the `130 AOT-1..AOT-5` staging rehearsal, with zero write or migration.
- **Release 20 (0.3, minor).** Completes Plan 100 (`NF-4 → NF-5 ∥ NF-6 → R`), cuts the timeline over atomically (`130 AOT-6a..AOT-7` + `102 TE-2..TE-6c`, deletions through the retirement path, no compatibility shim) and ships the native application (`101`), whose `NA-2`/`NA-3` wait on Release 18 `fixes` publishing `public/install` and `install-manifest.json`. Plan 103's 80–180 engineering days do not sit behind it.
- **Release 21 (0.3, patch).** Completes the native runtime (`103`, `104`) and bounded Plan 18 Phase A against the qualified Release 20 engine; Phases B and C stay off the critical path, so the release stays a patch inside 0.3.
- **Release 22 (0.4, minor).** Activates cloud once on that runtime (`105`, `26`), on Plan 25's verified contracts, instead of building a hosted backend on Python and rewriting it later.

**The four moves (owner, 19 Dec 2026).** *Move A* — one Rust+WASM timeline authority, with explicit Release 20 deletion exit gates. *Move B* — one content-addressed tool admission and loading path, deleting `DynamicComponentRegistry.ts`. *Move C* — workspace layouts stay App-local, outside the revisioned document envelope; Plan 100's revisioned-layout language is reconciled with it. *Move D* — one shared execution and receipt contract across local and rented executors, not two resident-executor designs.

**Three cross-release handoff guardrails.** *R18 → R19*: parallel early start, no scope bleed into either release's branches. *R19 → R20*: the atomic `130 + 102` cutover happens after Release 19 publishes, using the frozen `TE-1` rejection fixtures as the cross-engine oracle. *R20 → R21 → R22*: each release hands the next a frozen interface, never an implementation to copy.

**Two blocking foundation requirements.** Tool execution must be independently terminable, with a watchdog, rather than relying on a session's lifetime — re-verified through Release 20's native delivery (`101`) and Release 22's hosted isolation (`26`). Before Plan 103 freezes, tenant-scoped transactional storage, object-store, auth and realtime event-replay interfaces are defined, so Release 22 rides directly on 103 instead of rewriting it.

**Drafts authorize nothing.** Releases 20–22 stay `Draft` with no Lead, no `Opened:` date and no lane leaving `prepared`/`Go: Pending` until the owner decides; no plan changes `**Status:**` to `active` from this page.

## Versions

**Assignment pass (26 November 2026).** Existing draft release briefs are the source of targets for allocated work, including the early 0.1/0.2 programme; the new explicit targets are for unallocated product work. Plan 43 targets the first image delivery at 0.5, with its further modality phases still toward 0.6. The small agent-tool witness is targeted at 0.3, not a commitment to the entire 0.8 ecosystem. Plans 45/46 target the connected workspace at 0.7; their earlier contract work can ship sooner. Shared-knowledge and discovery plans 22/23/42/49 are targeted toward reuse/sharing at 0.9. Cross-cutting maintenance, organizational work and projects without a clear product milestone remain unassigned, not cancelled. No fictional 0.6, 0.8 or 1.0 projects are created solely to fill a roadmap. Reassess targets when scope or dependencies change; no release assignment or execution authority follows.

Each milestone states the intended outcome and its proof. Release links and links to explicitly targeted unfinished projects not yet allocated to a draft release are generated; later release allocations against an explicit earlier target are flagged for review. Project scope stays in its own plan and release membership in [release briefs](releases/). A project's optional `Target milestone` is strategic intent, not a release allocation or a run authorization; projects already in a draft derive their effective target unless explicitly overridden. See the [filterable project queries](plans/index.md#filter-projects).

### Version 0.1

**Aim:** Dependable foundations — Astrid's existing creative capabilities work reliably on supported setups: install, generate, edit, save, render and update without losing work or improvising.

Target achievement at Release 17, once supported installed-product journeys, recovery and safe migration are qualified. The 2 Dec six-project cut defers broader installation coverage, OpenShell and new creative features to 18; the exact advertised support matrix and any unqualified-route limits require owner agreement. Release 16's 0.1.0 minor version number establishes the series; it does not by itself establish the milestone. Windows, macOS, Linux and Pinokio stay supported; RunPod is experimental with spending safeguards.

<!-- strategy-0.1:start -->
<!-- Generated by Astrid Dev view: strategy-0.1; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Releases:** [Release 12](releases/12.md) · [Release 13](releases/13.md) · [Release 14](releases/14.md) · [Release 15](releases/15.md) · [Release 16 — Make Astrid dependable](releases/16.md) (Released)
<!-- strategy-0.1:end -->

### Version 0.2

**Aim:** Proven and fast — Astrid holds up through sustained creative work. Generation and editing feel responsive, and people and agents collaborate safely.

Proven through substantial real projects, repeatable performance measurements and trustworthy green required checks.

<!-- strategy-0.2:start -->
<!-- Generated by Astrid Dev view: strategy-0.2; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Releases:** [Release 17](releases/17.md) · [Release 18](releases/18.md) · [Release 19 — A liquid workspace, faster takes and the open timeline](releases/19.md) (Draft)

**Targeted projects (not allocated):** [Plan 27](plans/27-video-render-options/plan.md) · [Plan 61](plans/61-run-a-release-branch-locally/plan.md) · [Plan 62](plans/62-one-manifest-one-stack/plan.md)
<!-- strategy-0.2:end -->

### Version 0.3

**Aim:** Extensible foundations — People and agents can add useful tools, components, commands and capabilities through coherent extension contracts without changing core.

Proven by independent frontend/backend extensions that can be installed, updated, used and safely removed. Aim for a bounded, full-stack [Molten demonstration](docs/proposals/molten-03-witness.md): one real video project whose creative document and authority survive meaningful tool, agent, generation and rendering changes. Use the [Molten barometer](https://github.com/banodoco/molten-framework/blob/f2a68bd51076975613e091d09888eaa07d3eef18/barometer.md) to challenge excessive rigidity and excessive fluidity; this proposed witness adds concrete guidance, not a release assignment or a replacement for the broader milestone proof.

<!-- strategy-0.3:start -->
<!-- Generated by Astrid Dev view: strategy-0.3; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Releases:** [Release 20 — The Rust timeline core and one native application](releases/20.md) (Draft)

**Targeted projects (not allocated):** [Plan 36](plans/36-one-credential-path/plan.md) · [Plan 16](plans/16-streamlined-agent-experience/plan.md) · [Plan 57](plans/57-pack-database-extensions/plan.md) · [Plan 66](plans/66-h3-composable-core/plan.md)

**Later release allocation — review target:** [Plan 18](plans/18-timeline-editing/plan.md) · [Plan 103](plans/103-native-workspace-runtime/plan.md) · [Plan 104](plans/104-provider-independent-agents/plan.md)
<!-- strategy-0.3:end -->

### Version 0.4

**Aim:** Cloud activation — Creators can work locally with cloud assistance, or entirely in a hosted workspace, without needing powerful hardware or managing infrastructure.

Proven by real remote and browser-first creative journeys with durable work, permissions, cost controls, recovery and export to local custody.

<!-- strategy-0.4:start -->
<!-- Generated by Astrid Dev view: strategy-0.4; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Releases:** [Release 21](releases/21.md) · [Release 22 — Cloud activation (0.4)](releases/22.md) (Draft)
<!-- strategy-0.4:end -->

### Version 0.5

**Aim:** Second modality: image — Image becomes the second mature creative modality alongside video, with a powerful, extensible editing foundation.

Proven through real image projects, agent collaboration, independent tools and reuse of the shared foundation.

<!-- strategy-0.5:start -->
<!-- Generated by Astrid Dev view: strategy-0.5; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Targeted projects (not allocated):** [Plan 43](plans/43-nonvideo-editors/plan.md)
<!-- strategy-0.5:end -->

### Version 0.6

**Aim:** Additional primitives — Writing, 3D, music and sound join video and image as useful native creative primitives with editable resources and shared contracts.

Proven by real tasks in each domain, including revision, save/reopen, recovery, output and extension. Not three complete professional applications.

<!-- strategy-0.6:start -->
<!-- Generated by Astrid Dev view: strategy-0.6; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->

<!-- strategy-0.6:end -->

### Version 0.7

**Aim:** Connected workspace — People and agents compose, connect and rearrange creative tools and resources across modalities around the work.

Proven by a substantial cross-modal project using inspectable, reversible connections and a saved, restored workspace.

<!-- strategy-0.7:start -->
<!-- Generated by Astrid Dev view: strategy-0.7; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Targeted projects (not allocated):** [Plan 45](plans/45-component-connections/plan.md) · [Plan 46](plans/46-agent-workspace-operations/plan.md)
<!-- strategy-0.7:end -->

### Version 0.8

**Aim:** Build your own foundations — People and agents can build fully featured tools and entirely new creative foundations, spanning interface, processing, data and operations as needed.

Proven when an independent contributor builds and maintains a substantial new foundation without a bespoke core fork.

<!-- strategy-0.8:start -->
<!-- Generated by Astrid Dev view: strategy-0.8; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->

<!-- strategy-0.8:end -->

### Version 0.9

**Aim:** Share creative workspaces — Creators can publish, discover, reuse and adapt whole creative environments, including tools, layouts, connections, workflows and skills.

Proven when an independent creator recreates and adapts another's workspace, with reproducible dependencies, trust and private-data controls.

<!-- strategy-0.9:start -->
<!-- Generated by Astrid Dev view: strategy-0.9; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->
**Targeted projects (not allocated):** [Plan 22](plans/22-hivemind-protocol/plan.md) · [Plan 23](plans/23-agent-learning-integration/plan.md) · [Plan 49](plans/49-contribution-discovery/plan.md) · [Plan 42](plans/42-hivemind-public-sources/plan.md)
<!-- strategy-0.9:end -->

### Version 1.0

**Aim:** Open creative ecosystem — All the foundations, connected workspaces, independent tools and shared environments work together dependably, quickly and extensibly, locally or in the cloud.

Proven through sustained ambitious cross-modal work, independently created and reused foundations and workspaces, with creative control and meaningful creator feedback.

<!-- strategy-1.0:start -->
<!-- Generated by Astrid Dev view: strategy-1.0; sources: releases/*.md, plans/*/plan.md, plans/priority.md. Do not edit. -->

<!-- strategy-1.0:end -->

## Not now

Future milestones are direction, not committed projects or release dates. Scope each from real use and evidence. Community contribution, shared learning, and creator control matter throughout.

## Decisions

<details>
<summary>Decision history and operating context</summary>

- **2026-12-02 (shipping cut):** Owner confirms Release 16 minor (0.1.0), Release 17 and 18 patch releases. Release 17 is the intended shipping patch and the release that targets achieving the 0.1 dependability milestone, with the six-project dependable core only; Otto/workspaces keeps its independent delivery. Defer the wider green, host and H3 work to the provisional Release 18 backlog, which will be split further later. Keep existing release gates and active evidence. Supersedes the provisional Release 18 minor declaration and assignment of 0.2 to it; no new publication or release 18 launch authority.

- **2026-11-26 (native foundation direction):** In conversation the owner agreed to pursue an independently recoverable Rust core, shared native timeline semantics, React interfaces, managed Python/Node environments and interchangeable agents. Capture the proposed gap and scopes in [idea #2038](https://github.com/banodoco/astrid-dev/issues/2038). Detailed scope, independent critique, priority, sequencing within releases and cutover remain open; current release briefs and publication authority are unchanged.

- **2026-11-25 (strategy layout):** Keep the roadmap chronological, with one short aim and proof paragraph per version and generated release links only. Detailed project contributions and issue lists stay in the canonical release briefs and plans. The existing release-kind semantics, generated membership, and publication authority are unchanged.
- **2026-11-25 (later milestones):** Owner refines the trajectory after the common foundation and cloud milestones: image is the second mature modality (0.5); writing, 3D, music and sound join together as creative primitives (0.6); connected creative workspaces (0.7); creator- and agent-built fully featured tools and foundations (0.8); sharing and reusing whole workspaces (0.9); and everything working together (1.0). The early 0.3 milestone proves extensible contracts, not the complete later tool-building or sharing experience. These are strategic aims, not release assignments. Release 16 scope and its research kit remain unchanged.
- **2026-11-25 (version roadmap):** Owner wants the 0.1 milestone at Release 16, not after the subsequent hardening and fluidity releases. Declare 16 minor, 17 patch, and provisionally 18 minor for 0.2 subject to proof. Keep Plan 31 in 16; reuse Plan 58's existing release-derived strategy. The former provisional Release 19 qualification draft is superseded: targeted dependability qualification belongs in 16, sustained proof and Plan 19 documentation are proposed for 18. The authored 0.1–1.0 aims and proof criteria state the current trajectory, not new project assignments; future vision-page interactivity is deferred and should reuse the same source.
- **2026-11-25:** Owner split the enlarged Release 16 scope into dependable creative work (16), continuous hardening including the green suites, recorded boundaries and execution-host modularisation (17), and fluid and powerful creative work including timeline responsiveness and generation destination (18). Each release is integrated before publication. Retain Windows, macOS, Linux and Pinokio; RunPod is experimental. A hard cut still preserves users' work and safe update/rollback. The former Release 17 stable milestone is provisionally moved to Release 19 to retain its v0.1 qualification and documentation intent. Release 16 is to be scoped through independent evidence-led investigation and dependability-issue scouting before implementation. Existing Plan 91 execution must be handed off safely to Release 17; its existing branch and evidence are preserved.
- **2026-11-16:** Hannah set Release 14's theme to stability and elegance, in place of "Local speed": what Astrid does, done one way and dependably. Local speed ([Plan 55](plans/55-local-speed/plan.md)) stays as its largest design. Joining it: the Into the Minkhole proof point ([Plan 59](plans/59-into-the-minkhole-proof-point/plan.md), her decision the same day), getting to green ([Plan 39](plans/39-green-mains/plan.md) phases 1 to 3, moved from Release 15, because the release branch could not be trusted while red), and the map of the execution host ([Plan 13](plans/13-execution-host-refactor/plan.md), its first two steps). [Plan 53](plans/53-vision-aspirations/plan.md) stays in. Issues join the plan that works in the same code. [Release 15](releases/15.md) keeps the tests that do not exist yet, rented-machine money safety, the rest of Plan 39 and the execution host's extraction; its title and highlight were reworded by the advisor to match and are hers to change. No release lead is named yet. Open: a path for website-only fixes to the App's `main`, and more CI capacity. This amends the 15 November entry below, which named Release 14 local speed and Release 15 stability.
- **2026-11-15:** This page is to be populated from the release briefs and plans (Hannah): each release brief lists its plans and its issues, and the page pulls each release's and each plan's sentence under a hand-written sentence and paragraph for each version. There is one strategy document for each major version, opening with the aim in one line and a few paragraphs. [Plan 58](plans/58-strategy-from-releases/plan.md) does this before [Plan 31](plans/31-releases-from-astrid-dev/plan.md) and corrects the documents that describe this page.
- **2026-11-15:** This page is a structured map (Hannah): a major version with one sentence, holding the minor versions that lead to it, each with one sentence and its plans, with gaps kept open all the way to 1.0, and CI enforcing the structure. The sentence for version 1.0 was proposed by the advisor and is hers to change.
- **2026-11-15:** Hannah set the destination: version 0.1 "should be focused on hardening, updates, stability and speed", and version 0.2 "should be open" for now; fixes and plans are added "on the fly based on actual usage and user reports". Version 0.1 is Releases 14 (local speed; "RunPod is unimportant" for it), 15 (stability), 16 (install and update everywhere) and 17 (hardening only, carrying the version). Generation complete, workflow set-up, finishing a video and rented-machine speed are candidates for 0.2, not sequenced. An earlier proposal the same day placed them before 0.1 as Releases 16 and 18; this replaces it.
- **2026-11-12:** [Plan 51](plans/51-astrid-dev-clean-up/plan.md) (the astrid-dev clean-up) is done. It was never assigned to a release, so [Release 12](releases/12.md) and [Release 13](releases/13.md) and their summaries on this page are unchanged. It left the release skill and the GPU-validation skill alone. Its assessment and route in [CA-005](vision/gaps/CA-005-parallel-contribution.md) are updated; that gap stays open.
- **2026-11-11:** Hannah split the combined release. Release 12 is fixes-only and includes the onboarding-tour commits on App `main`; generation (Plans 32, 40, 20 and 34) is [Release 13](releases/13.md), built on published Release 12. This reverses the 10 Nov fold-in below.
- **2026-11-10:** Hannah folded the generation work (Plans 32, 40, 20 P1.5 and staged work, and Plan 34's proof) into Release 12 instead of a Release 13. The draft `releases/13.md` is folded into [Release 12](releases/12.md); the next release brief starts fresh after publish.
- **2026-11-10:** Strategy is release-led: each release file starts as a living strategy brief, with a highlight, intent, approach and linked plans. The overview here is mainly a summary of those release files.
- **2026-11-10:** An unpinned draft can change on `main` without publishing; publication requires separate, explicit finalization and owner-approved, validated pins (Plan 31).
- **2026-11-08:** Installed-release publication remains separately authorized. Plan 31 follows Plan 29; generation work continues on its own track.

</details>

## Keeping this page current

Edit milestone aims here; edit release scope and Kind in the brief. The existing generator refreshes the release links. Version goals do not authorize implementation or publication; see [contribution workflow](docs/contribution-workflow.md#review-the-strategy). Future vision-page visualization should reuse these milestones.
