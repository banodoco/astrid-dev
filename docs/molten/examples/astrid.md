# Reference design 001 — Astrid

This is the first worked application of Molten v0.1. It describes intended architecture drawn from Astrid's [Molten Software pillar](https://github.com/banodoco/astrid-dev/blob/main/vision/pillars/liquid-software.md), not verified shipped functionality or new implementation scope. Existing [vision gaps](https://github.com/banodoco/astrid-dev/blob/main/vision/README.md) remain the canonical assessment.

## Work and intent

A filmmaker creates and revises a film over many sessions, preserving source media, edits, timing, alternatives and artistic decisions. They should be able to use existing tools, then invent a specialized control as their work demands it. Another artist or agent should be able to work with the same creative document without a private fork of the editor.

## Boundary map

| Candidate | State and rationale |
| --- | --- |
| Timelines, media, projects and stable references | Solid shared semantic contracts; the film survives a different view, agent or compatible independent tool. |
| Validated operations, authority, identity, persistence, recovery | Solid guarantees; no pack or agent should silently bypass them. |
| Runtime/client and agent capability interfaces | Solid where independent parties depend on shared contracts; implementation, provider and specialized skills can change. |
| Timeline editor, player, layout, inspector | Molten composition; familiar default tools bind to the same project and can be rearranged or replaced. |
| A painterly generation control or specialized comparison view | Molten capability; create through supported extension contracts, not a new timeline state model. |
| Preview settings for a one-off experiment | Ephemeral until the artist chooses to retain them; authored work remains intact. |
| A saved painterly pack with its own data | Solidified invention; durable, versioned and portable, not automatically part of the shared core. |

Keep a narrower shared foundation than a universal creative schema: writing, images, music and 3D deserve their own document semantics. Conversely, do not reduce the foundation to undifferentiated files if independent editors cannot preserve timing, identities, alternatives and authorial intent. These are design hypotheses to prove against real implementations.

## A representative phase change

The artist wants control over the dreaminess of a painterly film sequence. They start with a normal timeline and player. Their agent proposes a narrow control and a comparison view linked to a selected shot; the extension declares its input and result types, target identities, generation permissions and any additional data it owns. The artist evaluates variants in the same project. A useful control can be saved as a pack, reopened in another session, and optionally shared with others; it remains editable. Removing the pack does not destroy the film or its source materials.

The proposal should not imply that one scalar control is a general artistic solution or that the agent can override the artist's choice. It should show how a particular creative need can evolve into a reliable tool.

## What would prove it?

On a supported, identified Astrid setup, demonstrate a real edited timeline, a new or adapted extension exercising documented contracts, unchanged project identities and editability across the change, preservation of a concurrent unrelated edit, denied out-of-scope access, recovery from extension failure, and reopening the saved capability after restart. For a sharing claim, have an independent creator reuse or adapt the extension on another supported setup with compatible dependencies. Record what occurs, not just what the design promises.

The closest existing gap outcomes include [portable components](https://github.com/banodoco/astrid-dev/blob/main/vision/gaps/LS-001-portable-components.md), [agent workspace control](https://github.com/banodoco/astrid-dev/blob/main/vision/gaps/LS-002-agent-workspace-control.md), [full-stack contributions](https://github.com/banodoco/astrid-dev/blob/main/vision/gaps/LS-003-full-stack-contributions.md), [agent-managed tools](https://github.com/banodoco/astrid-dev/blob/main/vision/gaps/LS-005-agent-managed-tools.md), [independent creative foundation](https://github.com/banodoco/astrid-dev/blob/main/vision/gaps/LS-006-independent-creative-foundation.md) and [open creative documents](https://github.com/banodoco/astrid-dev/blob/main/vision/gaps/LS-007-open-creative-documents.md). Do not treat this example as evidence that any of those gaps has closed.

**Status:** proposed reference design; conformance unproven here. First real Astrid usage should challenge and revise the framework, including whether the phase boundary and persistence vocabulary are useful.
