# Pack extension points: switch on the protocol and prove it

**Project:** Pack extension points: switch on the protocol and prove it

**Goal:** A pack author can offer one short-video tool with explicit ComfyUI and Wan2GP implementations, and a creator can see which one will run and why before spending anything.

**Status:** done

**Owner:** timeline-format-orchestrator

**Target milestone:** 0.3

**Estimate:** 4–6 engineering days for the Release 18 slice after Plan 12 W4, excluding installation and live inference.

**Waiting on:** Supervised Plan 34 R18-0 acceptance and cleanup, the verified Agent release and plan branches, and landed F3, E1 and W4 replayed on the consumer branch. The [pause lift](inputs.md#owner-decisions) covers only this Release 18 slice.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md).

**Vision gaps:** [Composable capabilities](../../vision/gaps/LS-003-full-stack-contributions.md) (primary) and [Portable generation](../../vision/gaps/F-008-portable-generation.md).

**Contributes to closure:** LS-003 and F-008 step E gain evidence that a different author can extend generation through documented pack interfaces. This slice leaves the full family and standalone plugin claims open.

## Outcome and scope

An author outside the engine teams writes a v3 pack in a separate directory. Its public tool, `short_video`, accepts a prompt, seed and frame count for text-to-video. The creator can inspect two explicitly authored implementations, select a compatible one, pin the tool for its slot, and dry-run the same request they would submit. The result names the tool, implementation, engine, model, placement and selection reason. Unavailable combinations explain the offending field and a remedy before any remote or paid action.

The ComfyUI implementation supplies its own workflow through the existing workflow point. The Wan implementation binds the public inputs to Plan 12's native `wan2gp.generate_video` entry. No conversion of arbitrary graphs, provider-specific tool code, hidden model substitution or new default for H3. The shared inputs allow comparison across engines. Pixels, timing and output quality can differ. Name different model revisions explicitly. If no pair genuinely accepts the declared prompt and timing inputs, preserve both refusals and return the missing support to Plan 12 before claiming success.

## Existing work and decision

The Agent already discovers pack contributions and resolves slot defaults. Its workflow metadata assumes ComfyUI. [Planning evidence](inputs.md#planning-evidence) identifies where this assumption matters. Reuse the public entry binding delivered by Plan 12. If it lacks only the ability to group two implementations, add one optional data mapping on that binding. Keep engine execution, recipe selection and remote job ownership in their existing projects.

The [November design](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/17-vibecomfy-extensibility/plan.md) remains held. Standalone VibeComfy families and routing, wheel distribution, H3 extraction, image and sound families, install changes, media helpers and the follow-ups in the [original task outline](https://github.com/banodoco/astrid-dev/blob/373d248fbb6457a37170905d624946ec2943c866/plans/17-vibecomfy-extensibility/tasks.md) stay outside Release 18. No other repository changes here.

## Sequence and readiness

[Tasks](tasks.md) start with a source and compatibility check after [Plan 32 F3](../32-generation-placement-targets/tasks.md) and [Plan 12 E1 through W4](../12-multiple-inference-routes/tasks.md) land. Document the author surface first. Have a separate author use only that guide and public APIs. Record every undocumented dependency as a defect against the supplying card. The author cannot patch the host to make the example pass. Only offline CPU work is authorised. Verify producer ancestry, digests and focused success and refusal cases on the consumer branch before clearing each wait. Repeat after any pin change.

## Interfaces and handoff

Consume the landed Agent revisions for job submission, model and engine lookup, entry selection, pin resolution and refusal before spend. Record the precise public names and model constraints at R18-0. Pass the same pack tree, example request, two explicit bindings, negative cases and CLI/SDK transcript to [Plan 47](../47-pack-stress-tests/plan.md) for clean installation, [Plan 25](../25-cloud-assist-v1/plan.md) for managed selection and [Plan 34](../34-real-gpu-proof/plan.md) for live runs. [Plan 133](../133-modal-execution/plan.md) contributes a provider independently. No Modal-specific behavior enters this pack.

## Completion

On the integrated Agent tree a fresh external directory supplies both implementations through documented files alone. Listing, describing, pinning, dry-running and a CPU run with fake compute agree on identity and preserve the selected inputs through managed output registration. Removing a dependency, conflicting with a pin or requesting an unsupported pair fails before spend with no silent fallback. Existing H3 entries and defaults still resolve. Record proof on the exact tested commits and link the Agent PR here when available. This completes only the Release 18 slice. Installed operation, GPU behavior and the remaining November work stay open until separately evidenced.

**Completion evidence:** https://github.com/banodoco/astrid-agent/pull/1021; https://github.com/banodoco/astrid-dev/compare/6ba97ef57833410d5b2a1934ae1a198996465b8f...a7073dbedbc69ec2ffa63e34fab0617be2854755
