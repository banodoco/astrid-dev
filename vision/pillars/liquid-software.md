# Pillar 2 — Agent-Powered Liquid Software

## Statement

Tools should adapt to creative work as people and agents create together.

## Explanation

“We shape our tools, and thereafter our tools shape us” is a philosophy we should leave in the twentieth century. Astrid is a shared foundation for open, composable creative tools. Their composition and functionality should be adjustable in real time, while people and agents are working. Removing the friction of reshaping software is essential to expanding what we can create, individually and together.

## Aspirations

### A small, dependable foundation

The shared core should stay understandable and reliable while creative tools evolve around it.

Timelines, media, projects, identities, validated operations, and permissions are durable resources shared by human-facing interfaces and agents. Specialized behavior belongs in reusable components and packs; extend the core only for genuinely shared needs.

The foundation should be fast, independently operable and recoverable: it can inspect, preserve and repair creative work even when an interface, agent provider or managed creative environment fails. The same authoritative operations are available to people and agents through interchangeable interfaces, whether the workspace lives on their own machine or in the cloud. New creative tools and modalities build on explicit shared contracts; they do not need to depend on or fork the core's implementation. A dependable core enables, rather than constrains, live experimentation above it.

### Open, composable creative documents

Creative work should live in open, understandable and extensible formats that people, agents and independently developed tools can work with equally.

A creative document should preserve not only its current result, but the materials, relationships, alternatives and decisions from which it is made. Creators should be able to inspect it at different depths, edit it visually or textually, and build new tools around the same work without moving it into a competing state model. Each discipline should have formats suited to its own semantics; shared media and other resources should remain independently reusable across documents and disciplines. Common identity, references, revisions, provenance and alternatives should enable this without forcing every domain into a timeline-shaped schema.

**We should:**

- Make a complex document independently inspectable, editable and exchangeable using a documented format and operations, with progressively disclosed detail.
- Preserve creative alternatives and the context of reused resources across tools, while making the selected result and its dependencies explicit.

**We should never:**

- Require a creator to surrender editable structure or alternatives simply to use another compatible tool.
- Impose video-specific semantics on writing, images, 3D or other creative domains.

### Live tool composition

Creators and agents should be able to reshape their tools without interrupting creative work.

Every interface component should be dockable, floatable, nestable, or spatially arrangeable, while keeping its bindings to the right timeline, selection, playback, and task. Agents should be equally free to reorganize and extend their own tools to accomplish a creative goal, within the creator's permissions. Neither a human nor an agent should lose project state simply because a tool has been rearranged. People should be able to ask their agents to open a specific creative resource, show the right tool, arrange and connect views and restore the previous workspace through the same supported operations as a human, with explicit target and bindings and without having to rewrite the interface for ordinary changes.

### Real-time functionality

The capabilities of a tool should be adjustable while the creator is using it.

People and agents should be able to connect components, change behavior, introduce controls, and install trusted extensions as the creative problem changes. An agent should also be able to extend its own capabilities rather than remain trapped by a fixed initial toolset. Every extension should expose useful ways for others to build on it. People and agents should be able to change existing creative interfaces, write complete new tools and substitute compatible views while retaining their work, using the same supported extension contracts as Astrid's default creative tools. Ordinary extensions should not require rebuilding the shared core; a failed extension should not strand the creator or prevent recovery.

### Shared human–agent work

People and agents should act on the same authoritative creative resources.

A pack can provide agent actions and human-facing interfaces around the same timeline or project. Both should observe permissions, avoid overwriting one another's changes, and allow creators to understand and reverse consequential operations.

### Opinionated tools, not extra scaffolding

A good ready-made tool should remain useful without requiring its creator to customize it.

Creators can work with a considered default composition or adapt every layer as needed. Existing components should be reused before inventing another framework; 2D workspaces and spatial experiences should share primitives without making either mandatory.

### Packs are live, portable and extensible

A pack should be something you can change while you are using it and take anywhere Astrid runs.

A pack is a living part of the workspace, not a separate development project that interrupts making art. People and agents can find, adapt and combine its capabilities while they work. One extension contract connects the interface and Python backend, so a useful contribution can be shared, installed and extended without becoming tied to its author's setup. The contract is open to other implementation languages too. An independently built tool can use the same authoritative resources and be selected instead of a default interface without a core fork or project migration; permissions, versioning and recovery still apply.

A creative contribution should be able to introduce its own durable data model and evolve it as creative needs change. Its data should remain usable, portable and recoverable across tool updates, removal, reinstall and local or hosted work, without changing the shared foundation or accessing another contribution's private data. Astrid should handle the infrastructure of data ownership, permissions, migration and recovery so a contributor can concentrate on the tool's creative meaning.

**We should:**

- Render a pack's changes in the running app at once, including the web app.
- Let a creator or agent vibe-code a pack while working in it.
- Make one pack run unchanged on any install.
- Let a pack extend another pack from inside it.
- Give one defined way to build an extension that covers the front end and the Python back end together.

**We should never:**

- Require a rebuild or restart to see a pack change.
- Tie a pack to one machine or one install.
- Add a second way to write an extension for one side only.
- Build a feature that only works because it bypasses the pack contract.

## References

**Gaps:** [LS-001 — Portable components](../gaps/LS-001-portable-components.md) · [LS-002 — Agent workspace control](../gaps/LS-002-agent-workspace-control.md) · [LS-003 — Full-stack contributions](../gaps/LS-003-full-stack-contributions.md) · [LS-004 — Cross-modal creative foundations](../gaps/LS-004-cross-modal-foundations.md) · [LS-005 — Agent-managed tools](../gaps/LS-005-agent-managed-tools.md) · [LS-006 — Independent creative foundation](../gaps/LS-006-independent-creative-foundation.md).

**Open document gap:** [LS-007 — Open creative documents](../gaps/LS-007-open-creative-documents.md).

**Implementation exploration:** [Portable/resizable components](../../plans/24-liquid-workspace/plan.md) · [Composable connections](../../plans/45-component-connections/plan.md) · [Agent workspace operations](../../plans/46-agent-workspace-operations/plan.md) · [Component design input](../../plans/24-liquid-workspace/components.md) · [Pack lifecycle](../../plans/06-packs/plan.md). These are proposals, not proof of shipped capabilities.
