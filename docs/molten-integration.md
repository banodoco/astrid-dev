# Astrid and Molten

Astrid is the first reference design and proving ground for Molten, an agent-native framework for reasoning about software that can be reshaped during use. The framework is not a new Astrid runtime, a replacement for project delivery procedures, or an instruction to rewrite the core.

## Repository boundary

The canonical general framework is [banodoco/molten-framework](https://github.com/banodoco/molten-framework). The first published-in-repository version is v0.1 at [f8b9e7e905b8](https://github.com/banodoco/molten-framework/commit/f8b9e7e905b8e36cb61019c8acf94575ba1ac203). It owns the general vocabulary, conventions, skills, conformance criteria and reusable assessment workflow; Astrid owns its product-specific vision, architectural decisions, evidence, gap records and implementation priorities. There is one source of truth for the general instructions, not a second copy in Astrid Dev.

- [Framework README](https://github.com/banodoco/molten-framework/blob/f8b9e7e905b8e36cb61019c8acf94575ba1ac203/README.md): give this to an agent as the starting point.
- [Complete agent assessment workflow](https://github.com/banodoco/molten-framework/blob/f8b9e7e905b8e36cb61019c8acf94575ba1ac203/START.md): the route from source inspection to a reasoned boundary map, architecture recommendation and critique.
- [Five agent skills](https://github.com/banodoco/molten-framework/tree/f8b9e7e905b8e36cb61019c8acf94575ba1ac203/skills): reusable modeling, boundary, design, reshape and critique procedures.
- [Astrid reference design](https://github.com/banodoco/molten-framework/blob/f8b9e7e905b8e36cb61019c8acf94575ba1ac203/examples/astrid.md): an illustration of the principles, not proof of implementation.

The [Molten barometer and assessment revision](https://github.com/banodoco/molten-framework/commit/f2a68bd51076975613e091d09888eaa07d3eef18) adds the two-axis F/M measure, visual diagram and gates to the original v0.1. Use [the proposed 0.3 witness](proposals/molten-03-witness.md) to coordinate existing frontend and backend projects, not to authorize them.

The framework repository has restricted visibility at this revision; a reader or agent needs access. A future public distribution and licensing decision is separate from this integration.

## Apply Molten to Astrid

Use the framework when a product-level design decision changes what belongs in Astrid's core, creative documents, agent and runtime contracts, default tools, extension boundaries or pack lifecycle. Begin with the framework's START.md and relevant real source evidence, and pass the same design record between skills. For existing architecture, trace real creative workflows, assess the current boundary, propose a minimal transition, and independently challenge material changes. Use Astrid's ordinary authorization, review and delivery process for implementation. No framework instruction grants authority to modify, merge or publish.

The [Molten Software pillar](../vision/pillars/liquid-software.md) states the ambition and its six goals. Existing [vision gaps](../vision/README.md) remain the canonical assessment; use evidence from real work to update them rather than treating a framework publication as gap closure.

## Astrid's initial boundary hypothesis

The durable shared foundation should include creative document semantics (including timelines where appropriate), identities, authoritative operations, permissions, persistence and recovery, and agent/client/runtime contracts where independent consumers need common guarantees. Specialized editors, controls, layouts, agent skills, workflows and packs should be composable and replaceable around this core. An extension may own durable data without becoming part of the shared foundation. Temporary experiments can become named reusable tools at the creator's choice.

For example, a filmmaker should be able to introduce a painterly dreaminess control and a comparison view without creating a competing timeline model, retain the successful tool across sessions, and remove it without losing their film. Demonstrating that requires a real timeline, independently adapted tool, preserved authored work, denied out-of-scope access, recovery from extension failure, and restoration across restart. Sharing requires independent reuse on another supported installation.

The framework should evolve through concrete discoveries, failures and alternative designs from Astrid and other products. Propose generalizable lessons upstream to Molten; retain Astrid-specific decisions and evidence here. No claim is made that the hypothetical architecture has already been implemented or that Astrid conforms to all Molten conventions.
