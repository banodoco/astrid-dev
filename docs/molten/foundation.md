# Molten v0.1 — foundation and conventions

## Start with the work

The primary thing a product preserves is the user's work: its meaning, identity, relationships, decisions and history. The primary thing a tool provides is a useful way to act on that work. A tool should be replaceable without requiring its user to abandon the work. Derive architecture from those statements and concrete journeys, not from an existing screen layout, database schema or agent prompt.

## A vocabulary of material states

| State | Meaning | Typical examples |
| --- | --- | --- |
| Solid foundation | Durable, shared contracts and invariants on which independent tools rely | Domain documents, stable identifiers, authority, ownership, validated operations, persistence and recovery |
| Molten layer | Capabilities that people and agents can reshape, compose, replace or extend within the contracts | Views, editors, controls, workflows, tool packs, derived analysis, agent skills and specialized data models |
| Ephemeral experiment | A scoped hypothesis or temporary arrangement that may be discarded without losing authored work | Preview layout, speculative comparison, trial control, scratch analysis |
| Solidified invention | A once-experimental capability saved with an explicit identity and lifecycle | Versioned personal workflow, reusable extension, published tool or accepted default |

Solid does not mean immutable. It means change is deliberate, versioned and compatible, or has an explicit migration path. Solidified inventions are usually outside the foundation: persistence is not the same as making something a core invariant. Molten capabilities need not be stateless; they may own durable data through declared, portable contracts. Classify decisions and interfaces, not whole repositories or programming languages.

## Minimum conventions

1. **Small, dependable core.** Put something in the foundation only when independent tools require its common semantics or guarantees. Prefer shared contracts over shared private implementation; avoid both an unbounded plugin substrate and duplicating core semantics.
2. **Work independent of tools.** Use inspectable, documented, versioned representations and operations; preserve identity, intent, references and meaningful alternatives across tool replacement. Allow domain-specific formats rather than one universal model.
3. **Common authority.** Human interfaces and agents operate on the same authoritative resources and enforce the same validation, identity, permissions and concurrency rules. Neither is privileged to bypass the boundary simply because it is a default tool.
4. **Composable, explicit seams.** Expose typed inputs, outputs, bindings, capabilities, lifecycle and failure behavior; make the default tools use the supported extension path where practical. Do not confuse a private implementation hook with a supported contract.
5. **Reshape during use.** Changes should be possible at the layer that needs them, with bounded disruption and without a core rebuild for ordinary extensions. Preserve the running work, not necessarily every process or transient state. Define a safe reload or handover when truly live change is impractical.
6. **Chosen persistence.** A useful experiment can become a named, versioned, inspectable, reusable capability. Its owner decides whether it stays local, becomes a team resource or is shared more widely. Migration, removal and rollback must account for extension-owned data.
7. **Defaults and proportion.** Deliver useful, thoughtfully designed software without requiring customization; add flexibility where actual work needs it, not to maximize a theoretical abstraction.
8. **Control and proof.** Declare authority, isolate failures, preserve data, and provide recovery. Generation by an agent is a way to propose changes, not a reason to grant unrestricted execution. Separate source evidence, observed outcomes and hypotheses.

## Choosing the boundary

Start with at least two genuinely different tools or journeys that need to work together. For each candidate invariant, ask what must survive if a UI, extension, agent or runtime implementation is replaced. Ask what is shared across workflows, what is a specialized choice, who owns the state, and what the cost of moving the boundary would be. Compare at least a narrower and broader core; prefer the smallest boundary that satisfies demonstrated interoperability and reliability. If uncertain, preserve the current contract and seek evidence rather than treating an abstraction as settled.

Open extension contracts may be added before changing the core. Promote a specialized concept into the foundation only with evidence of a shared need, independent consumers, a compatibility and migration plan, and explicit owner acceptance. A good default may become a shared tool without promotion.

## The phase-change loop

1. **Use:** Start from a dependable environment and a real task.
2. **Melt:** Identify a limitation worth addressing; scope a modification at the correct layer and retain a way back.
3. **Shape:** Compose existing capabilities or create the smallest new one; make its contract, state and permissions explicit.
4. **Prove:** Exercise real work plus adverse cases against the relevant invariants; compare with the prior tool.
5. **Solidify or discard:** Save, version, restore and optionally publish the useful tool, or discard the experiment with work intact. Re-enter the loop as needed.

Changing a shared foundation is a separate reviewed migration, not an ordinary phase change. A temporary tool may become durable without becoming mandatory for everyone.

## Conformance evidence

A design proposal can be coherent before implementation exists. A product is not proven molten by a diagram, a plug-in count, a generated screen or an agent demonstration alone. For a claimed scope, show a meaningful existing workflow, an independently changed or replaced capability, continued use of the same authoritative work, and later restoration of the change. Show failure, denied authority, incompatible versions or conflicting edits as relevant, and recovery without silent loss. A shared invention additionally needs a credible reuse path on another supported installation or environment. Name versions, setup, observations and remaining gaps.

Do not require every product to expose all conceivable behavior as live-editable. Report what is deliberately solid and why; report missing extension outcomes as limitations, not as a reason to move the boundary without evidence.
