# Astrid and Molten

Astrid is the first reference design and proving ground for Molten, an agent-native framework for reasoning about software that can be reshaped during use. The framework is not a new Astrid runtime, a replacement for project delivery procedures, or an instruction to rewrite the core.

## Repository boundary

The owner has chosen the standalone repository name `banodoco/molten-framework`. Repository creation and initial publication are outstanding. In the meantime the initial version is available in [docs/molten](molten/README.md), which is structured so that its contents can become the root of the independent repository without depending on Astrid Dev for its skill instructions or templates.

- Molten owns the general design vocabulary, conventions, design record, skills, conformance criteria and general reference examples.
- Astrid Dev owns the [vision pillar](../vision/pillars/liquid-software.md), product-specific architectural decisions, evidence, gap records and implementation priorities.
- Astrid agents can apply Molten's skills while planning or reviewing architecture. Their outputs are advisory design records; they do not grant task, change, integration or release authority.
- Discoveries made through real Astrid work can be proposed upstream to Molten; retain concrete evidence, failure cases and constraints rather than importing Astrid-specific assumptions into general rules.

## Initial publication

When the standalone repository exists, export the complete contents of `docs/molten/` from the accepted vision revision as the initial repository root. Preserve the version, five skill directories and relative links. Verify the standalone links, record its initial commit and check the public or private visibility and licensing decision with the owner. Do not copy Astrid-specific private artifacts or credentials.

After publication, replace the staging directory in Astrid Dev with a link to the canonical framework and retain Astrid-specific application notes and evidence here. Update the vision reference to the canonical repository. Maintain one source of truth rather than two independently edited copies. No framework capability is certified merely by publishing the documents.

## First application

Apply the framework to Astrid's existing durable document contracts, agent and runtime interfaces, composable tools and packs. Begin with the [Astrid reference design](molten/examples/astrid.md) and actual creative work. Use the independent critique skill before consequential boundary changes. Existing vision gaps remain the authoritative assessment of what is not yet demonstrated.
