# 25 — Cloud-assisted Astrid V1 (local files)

**Project:** Cloud-assisted Astrid V1 (local files)

**Goal:** Keep the project database and files local while approved cloud agents, generation APIs and a remote video renderer perform work, returning editable results with consent, cost controls and recovery.

**Status:** done

**Owner:** portable-generation-orchestrator

**Target milestone:** 0.4

**Estimate:** None left.

**Waiting on:** —

**Start here:** read [Astrid development skill](../../agent/start.md), follow the [shared run contract](../../agent/shared/run-contract.md), and review [tasks](tasks.md) and [inputs](inputs.md). Priority, owner, estimate and status live **only** in [plans/index.md](../index.md).

**Vision gaps:** [F-005 — Local projects cannot yet use coherent cloud execution](../../vision/gaps/F-005-local-files-cloud-assist.md) (primary); [F-003 — dependable creative execution](../../vision/gaps/F-003-creative-execution.md) and [F-002 — safe user control](../../vision/gaps/F-002-safe-user-control.md) (supporting). Do not claim those cross-cutting gaps closed on V1 alone.

**Contributes to closure:** F-005. Demonstrate generation and render in a local project with explicit cloud work and verifiable return. Agent hosting remains unproven.

## Outcome and scope

Choose per operation. Keep the project, timeline and durable media local. Generate a clip locally and finish its timeline on rented compute, or generate remotely and finish locally. Choose a hosted model directly when the service offers a compatible action. Show the selected operation, implementation, destination, files leaving the device, cost bound and return location before consent. Default to existing behavior. Never silently change backend, model or destination.

| Choice | What runs | First witness |
| --- | --- | --- |
| Local | Installed engine or renderer on the creator’s machine | Existing H3 and managed timeline |
| Rented GPU | Approved Astrid worker using a retained machine | RunPod generation and one managed-media render |
| Serverless worker | Approved Astrid job on a per-call worker | [Modal](../133-modal-execution/plan.md) generation |
| Managed model API | One advertised operation with a provider-defined model | fal.ai image and WaveSpeed music |

This is a compatibility matrix, not a promise that every combination works. Managed APIs accept their own declared inputs. No arbitrary pack code, engine selection, GPU lease or render target is inferred. Renting a GPU host proves where a render ran. Hardware acceleration needs separate device and encoder proof. Preserve local rendering with no transfer.

## Existing work and decision

Reuse the existing v3 backend descriptors and model catalogue, generation actions, renderer pack, render task adapter and local Runtime publication. [Source inspection](inputs.md) distinguishes an available child process from an integrated remote product. Share approved resource identity, fences, limits and result checks where the seams actually match. Keep provider requests, native jobs and render payloads typed. Avoid a new queue, a generic provider switch or a separate pack format.

## Sequence and readiness

[Release 18](../../releases/18/briefs/portable-generation.md) authorizes the bounded offline C25-01/02 audit, C25-03 custody, C25-05 generation and rendering and related C25-06 proof. The reviewed F3 contract and prior evidence can unblock engineering before full T8. C25-03 still requires landed F3 and focused replay. All final checks remain due. See [tasks](tasks.md). The [original V1 scope](https://github.com/banodoco/astrid-dev/tree/373d248fbb6457a37170905d624946ec2943c866/plans/25-cloud-assist-v1) including C25-04 cloud agents and full C25-06 qualification stays at 0.4. No hosted database, new account system, App redesign, remote agent family, arbitrary timeline, new renderer or scheduler. [Plan 26](../26-fully-hosted-v2/plan.md) retains hosted persistence.

## Interfaces and handoff

Plan 25 owns public preview, adapters, approved transport and the hybrid transcript. Reuse 32’s durable attempt semantics, 12’s explicit selection and 17’s public entry boundary. The host retains the existing Runtime task, its attempt and settlement. No plan here edits Runtime. If the admitted request cannot bind destination, authorization and input identity under existing authority, stop and send the Lead a minimal contract change for separate scope. Protect the landed renderer interface with Plan 128’s owner. Give the Qualifier pinned inputs, allowed transfers, managed request IDs, worker image, exact commands, returned digests and cleanup limits.

## Completion

Offline acceptance requires both mixed directions on one ordinary editable timeline, an unchanged local control and two distinct managed service fixtures with no implicit fallback. Separately, the Qualifier replays the [installed evidence rows](../34-real-gpu-proof/evidence/qualification.md) under approved bounds. The user can reopen verified results in the same project after restart. An interrupted or uncertain charge never becomes an automatic retry. A missing live case blocks its claim. The wider V1 goal remains open.

**Completion evidence:** sanctioned records close under the Release 19 Lead's landing instruction ([#4080/8061698812](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8061698812)); the `plan complete` transition still refuses on the `scripts/otto_dev.py` defect re-routed to `astrid-initiative-lead` ([#5476](https://github.com/banodoco/astrid-dev/issues/5476)), matching the Plan 32 closeout shape under `RULING R346.2` ([#4080/8033039910](https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-8033039910)); the Release 19 slice landed as [banodoco/astrid-agent#1065](https://github.com/banodoco/astrid-agent/pull/1065) merged `--no-ff` into `release/19/main` at `6fc4b509cec184b2b1ed3ab6ccba88d78280aac4`.
