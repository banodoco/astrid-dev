# What the iteration review should decide

A useful response can be a short list of changes, an existing project to take each item, and the first example that should fail if the team chose the wrong architecture. Approval to implement, scheduling and budget are separate.

## First pass

1. **Can the current app remain the first customer?** Review the [mounted editor comparison](../STUDIO.md). Name a supported project, tool, extension or recovery path that could still fail even if the drag and export cases pass. Add that case to the existing owner’s evidence.
2. **What does the same edit mean?** The [App and Agent example](https://github.com/banodoco/astrid-app/blob/c70358694343f2b42bae5d4b58bc1f3a94719508/tests/e2e/local/three-products.spec.ts#L1704-L1726) can show equal positions and different authored fields. Decide which differences must survive, how old history remains readable, and what divergence blocks a switch.
3. **Which target should the team optimize first?** Choose cold open, first correct picture, scrub latency, smooth playback or durable save. Preserve correctness measures for the rest. Do not choose a renderer from invalid timing data.

**Portability decision.** Review the [proposed matrix](../PORTABILITY.md). Which dependencies could prevent the same core from linking on mobile or loading in a browser? Which test would catch divergence or a native preview gaining write authority? Identify the minimum build and execution checks that should accompany Plan 102.

## Decisions open to challenge

| Choice | Recommendation | What would change it |
|---|---|---|
| First application | Keep the current App and editor. Run them on the proposed engine using the existing recovery and output checks. | A real compatibility gap needs an earlier experiment. Keep that experiment bounded to its purpose. |
| How much to share across languages | Share content identity, typed operations and observable results. Use one portable timeline implementation. | A different domain needs semantics that do not survive that contract. Narrow the common layer before extending the core. |
| How far to take a Rust UI | Keep React controls. Use the best native media and input paths where measured. | A representative device misses a defined target after fixing obvious loading and media issues, and a native comparison passes fidelity and accessibility. |
| What the player supports | Start with committed cuts and a clear feature profile. Preserve existing local drafts in the studio. | A first external customer genuinely needs live speculative edits and can prove correct supersession and undo. |
| Where the overview belongs | Improve the gallery first and extract only repeated behavior. | Two independent clients need the same selection, cancellation or resource limits. |
| How to distribute apps | Share ordinary source and pinned dependencies with generated examples, local bindings and explicit rights. | Two real forks require a stable declarative description. A registry or marketplace needs separate demand and trust work. |
| Whether to prioritize the phone | Use a read-only trial as a check on portability and authorization. | Phone review is itself a product priority, or the browser cannot meet the device profile and a native experiment can. |
| What to defer | Universal document schema, new shell rewrite, blanket GPU migration, broad plug-in execution and new cloud storage. | A real customer has a demonstrated need that existing owners cannot satisfy. |

## What changed in this draft

The current studio now comes first. The external client is a test of the public interface. A separate player and the other product ideas can wait. No implementation or release work was opened.

## Dependencies from the first review

The baseline still needs an executed reference run. A must supply an independently packaged reader. B uses the shared measurement method. C can prove a fork with a shot list, leaving the beat-grid example conditional on 45 and 149. Formal review of scope remains open.

## Before any scope is accepted

- Confirm the compatibility window, rollback and shared-format responsibilities with the respective owners. Retain the single authorized writer and the current release holds.
- Ask an independent reviewer to try to delete proposals, combine duplicate work and invalidate the strongest claims using [the cited source](SOURCES.md). This document requests that review. It does not record formal sign-off.
- Choose one test fixture and one consumer for the first implementation. Pin source revisions and agree the owner, supported environments, exact commands, overlap checks and review budget before treating any task as ready.
- Allocate actual project numbers only through the normal [contribution workflow](https://github.com/banodoco/astrid-dev/blob/fbcc94b7e7f8fd8df452d401282cddfe81daba65/docs/contribution-workflow.md). The proposal letters deliberately avoid reserving catalog entries.

## Suggested reply

Start with the existing studio. Record the work to keep, the first missing test, its existing owner, and the condition that would make the switch unsafe. For A–D, the default is **defer**. If one must come earlier, identify the actual dependency and the smallest useful result.
