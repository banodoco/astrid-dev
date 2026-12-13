# Molten — an agent-native software design framework

**Version:** 0.1 (first design draft, 2026-12-13)

**Standalone project:** `banodoco/molten-framework` is the intended canonical repository. Until it has been created and populated, this directory in Astrid Dev is the source of the initial framework. The framework is intentionally self-contained and can be exported from this directory as a repository root.

Molten is to software design what a conventional application framework is to implementation: a shared set of conventions, primitives and reusable procedures that lets us build on prior reasoning instead of starting from scratch. Its language is ideas; its execution environment is the collaboration between people and agents. It can guide a new product or the evolution of an existing one, independently of implementation language, UI toolkit or model provider.

The aim is software that people can reshape in the course of using it, while preserving the valuable work and accumulated structures that make the software useful. Agents reduce the cost of making a new tool, not the need to design a sound foundation. Molten is not a mandate to generate an application for every request, nor a runtime, an SDK, a substitute for good default tools, or an authorization to change running systems.

## The framework

- [Foundation and conventions](foundation.md): the design vocabulary, minimum invariants, phase changes and architectural boundaries.
- [Design record](design-record.md): the common input/output artifact passed between skills, with decisions, assumptions, alternatives and proof.
- [Astrid reference design](examples/astrid.md): the first application of the framework, not a claim of completed product functionality.

## The first five skills

Each skill is a portable Markdown instruction with a trigger, inputs, procedure, outputs and stop conditions. Use one independently or compose them in sequence. These are draft agent skills, not installed Astrid Dev workstreams; invoking one grants no implementation or publication authority.

| Skill | Question | Output |
| --- | --- | --- |
| [molten-model](skills/molten-model/SKILL.md) | What work is worth preserving? | Domain model and representative journeys |
| [molten-boundary](skills/molten-boundary/SKILL.md) | What should be solid, molten or ephemeral? | Boundary decisions and rejected alternatives |
| [molten-design](skills/molten-design/SKILL.md) | How can it actually be reshaped? | Shared contracts, extension seams and proof plan |
| [molten-reshape](skills/molten-reshape/SKILL.md) | How does an invention become a lasting tool? | Bounded change, evidence and persistence decision |
| [molten-critique](skills/molten-critique/SKILL.md) | Is this genuinely molten, or just flexible-looking? | Independent findings and verdict |

## How to apply it

Give an agent the product goal, the repository or design sources it may inspect, the framework version, and this instruction: "Apply Molten v0.1 to this product. Begin with the work people need to preserve, derive the smallest stable foundation, identify legitimate variation, and produce the design record. Challenge your own assumptions and distinguish proposed behavior from observed evidence."

For an existing product, start at the first missing step; inspect the actual design before proposing a rewrite. For a new product, start with a small number of demanding user journeys. Pass the same design record between skills, not a new unconnected essay each time. Have a fresh reviewer critique material decisions. Implement only through the project's normal approval and delivery process.

## Evolution

Astrid is the first reference design and proving ground. Treat other domains as opportunities to challenge the assumptions, not as obligations to reuse video-specific primitives. Revise this framework through evidence from concrete design decisions, failed experiments and independent implementations; keep prior versions and migration reasoning accessible through version control. Develop the framework independently of Astrid in `banodoco/molten-framework` from v0.1 onward, so other products can adopt it without Astrid Dev. Preserve the initial version and refine it through evidence from Astrid and other applications. Do not claim conformance until the relevant outcomes are demonstrated.
