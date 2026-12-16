# Lane brief — OpenShell sealed box

**Releases:** 18
**State:** retired; the owner cancelled OpenShell for Release 18 before its go, and Plans 15 and 123 left the release unallocated ([Release 18 rulings](../../18.md#rulings), owner, 12 Dec 2026). Nothing was dispatched or spent. The [speccing findings](../../../plans/15-openshell-safe-execution/evidence/2026-12-12-speccing-findings.md) keep the session's review and the open question for a later release.
**Go:** none; the lane was cancelled before a go.
**Orchestrator:** route S, hosted: a Claude Code cloud session on Claude Opus in the owner's worker cloud environment, created by the Release 18 Lead, signing `openshell-orchestrator`; session `session_011EzfW3vsqmxfG1XJwZnRcY` (created 12 Dec 2026, specifying the lane with the owner).
**Reviewer:** a fresh independent read-only Claude Opus subagent or session per review, never an author of the work reviewed, requested and recorded by the orchestrator under the [review workstream](../../../agent/roles/manager/review.md).
**Board:** `board: lane openshell`, the orchestrator's board, opened at launch. Plan boards are linked in Roles once opened.

This brief is the orchestrator's master document ([orchestrator](../../../agent/roles/orchestrator.md)): current state only, at most 2,500 words, Standing rulings at most 900; procedure stays in the skills. This is the one home for how the openshell lane runs. Its plans, order, rulings and limits live here; the [release page](../../18.md) and each plan's `tasks.md` link to it and never copy it. It replaces the deferred [Release 17 OpenShell brief](../../17/briefs/openshell.md), whose substance it carries.

## Outcome

On Linux x86_64 with KVM, a creator can choose a sealed box at sign-up (preview). Astrid, its agents and projects run in an OpenShell microVM whose guest processes cannot see the creator's files, keys or local network. Editing in the hosted editor, media import, agents, cloud generation, opt-in host ComfyUI, render, stop and resume and updates still work, and no project is lost. Plan 123's extensions each ship separately only once proven on a granted machine; the rest move on. The promise text is the [scope review's](../../../plans/15-openshell-safe-execution/evidence/2026-12-02-scope-review.md#1-the-promise-sign-up-wording), unchanged unless the owner changes it.

## Plans and order

| Plan | Release | Starts when | Branches |
| --- | --- | --- | --- |
| [15 Sealed box, Linux preview](../../../plans/15-openshell-safe-execution/plan.md) | 18 | R18-0 card rewrite, then 15-0 records and 15-4 catalog offline at once. 15-1 spike after 15-0, on a GitHub Actions Linux runner with KVM. 15-2 only if 15-1 needs it, serialized with Plan 38 row 38-15. 15-3 and 15-5 after 15-1 and 15-2. 15-P waits for Release 17's publication and a Release 18 candidate | Agent, Runtime, App and astrid-dev `release/18/plan-15`, not yet cut. Cut from each repository's `release/18/main`: Agent `f7efe996`, Runtime `6887d5ff`, App `bf30631f`, astrid-dev `6432a167` (12 Dec) |
| [123 OpenShell everywhere, cut down](../../../plans/123-openshell-everywhere/plan.md) | 18 | R18-0 card rewrite with Plan 15's. Each item's own spike starts after 15-1 clears it and its prerequisite and machine exist. Each item's proof runs after 15-P on the joined candidate | Agent, Runtime, App and astrid-dev `release/18/plan-123`, not yet cut, from the same bases |

**Independent first starts.** R18-0 for both plans, 15-0 records and 15-4's catalog and policy tests run offline on CPU in the session container. Base on each `release/18/main`: Agent `f7efe996`, Runtime `6887d5ff`, App `bf30631f` (cut 12 Dec). 15-3's App copy and unit tests and a desk check of 15-5's wording against Plan 09 are also CPU work. Anything that boots a box needs KVM.

**Critical handoffs.** 15-1 decides 15-2 and sizes Plan 123. It records the pin bump past 0.1.5, the full journey, whether `pidfd_open` works in the guest, and an information-only Docker GPU probe. Its artifact is the spike evidence under `plans/15-openshell-safe-execution/evidence/`. Its first consumers are 15-2 (go or skip) and each Plan 123 item's spike. 15-P exercises whatever generation path has landed in Release 18. If portable generation lands Plan 32 after 15-P, the orchestrator reruns the affected 15-P cases on the joined candidate.

**Plan 123 cut order** if the release is at risk: OS-7 folder shares (needs Plan 80, which has no lane), then OS-2 in-box engines (needs Plan 94 pieces and a GPU), then Windows OS-5 and OS-6, then macOS OS-3 and OS-4, then GPU OS-1. OS-9 and OS-8 go last. Both are Linux-only, harden the preview and can be proven on KVM or CPU.

**Rehearsal and early work.** No [lane rehearsal](../../../agent/shared/workstreams/sense-check.md#rehearse-a-lane) verdict yet; the Lead links one here before asking for the go. The early start is recorded under Standing rulings ([early work](../../../agent/shared/workstreams/scope-release.md#decide-what-can-start-early)).

## Queue

[Plan 15 tasks](../../../plans/15-openshell-safe-execution/tasks.md) · [Plan 123 tasks](../../../plans/123-openshell-everywhere/tasks.md). Each plan's first line asks for the R18-0 rewrite to this brief.

## How it runs

**Option:** hosted, on Claude. The orchestrator manages both plans itself and runs one worker per card on the routes below. There are no managers and no deployer.

- **Routes.** Opus plans, splits, dispatches, verifies and decides; it does not write the code. Muse Ember 1.1 does the heavy lifting: work is split into `N` cards wherever possible, and a card goes to `X` or `S` only when it cannot be made `N`, with the reason on the card. `N`: Muse Ember Standard (`muse-ember-1.1`, Standard mode, Contributor mode off), run headless by the dispatcher or `scripts/ember_runner.py` ([run contract](../../../agent/shared/run-contract.md#muse-ember-route-for-n), [Ember workers](../../../agent/roles/dispatcher/ember.md)). Its free window ends 16 Dec 2026 07:59 UTC; no new start after 07:14 UTC, rechecked before each start. After it, no paid Ember; new `N` starts use DeepSeek V4.1 Flash via Modal through `scripts/glm_runner.py --route deepseek-flash` (owner, 16 Dec 2026; [release ruling](../../18.md#rulings)), with the permit's `deepseek_ceiling`, the ledger reserve and the uncertain-charge hold — the only authorised automatic switch. `X`: GLM-5.4 on Modal, driven by Codex CLI 0.154.0 with a Modal model provider; its key is the environment secret `MODAL_PROXY_TOKEN`, by name only, and its endpoint is in the orchestrator's private launch message. Modal settings apply only to the GLM subprocess, never to Claude. `S`: a fresh native Claude Opus subagent from the orchestrator's Agent tool, one per card, verified as Opus from the host's tool result, continued only by SendMessage to its exact ID. Reviews: a fresh independent read-only Opus subagent or session, never an author of the work reviewed. GLM spend: at most $1,000 in total across agent-green, openshell and fixes, estimated per turn at Modal's published per-token price and reconciled against provider usage; stop GLM work and report to the Lead on an unknown charge or when the ceiling is at risk. Claude uses the owner's Claude capacity; Muse is free only inside its window.
- **Start.** After the owner's go and launch, follow [start-session](../../../agent/shared/workstreams/start-session.md#procedure). Verify astrid-dev main carries this brief with State `running` and the go, and check the current heads. Check whether Runtime and App `release/18/main` exist and whether Release 17 has frozen or published. Confirm the holders of 38-15 and of the `copy.ts` writer order. Open the lane board and post STATUS naming the first eligible cards: R18-0 for 15 and 123, then 15-0 and 15-4.
- **Dispatch.** The orchestrator alone dispatches, on each card's [route](../../../agent/shared/run-contract.md#routing-and-bindings). Run at most 3 open writers, and only one box-booting job on hosted runners at a time. Before 15-2, post its function list on the lane board, the [Lead board #4341](https://github.com/banodoco/astrid-dev/issues/4341) and [core's board #2686](https://github.com/banodoco/astrid-dev/issues/2686). A card whose route or machine is unavailable waits and is reported, never substituted, except the authorised DeepSeek switch for new `N` starts in Routes.
- **Proof.** Workers run focused CPU checks. The orchestrator verifies each merged result. It runs 15-1, OS-9 and full plan proof on GitHub Actions hosted Linux runners with `/dev/kvm`, from a push-triggered workflow on the plan or task branch. It first confirms the runner exposes KVM and has room for the 4.5 GB box. macOS and Windows hosted runners serve as witnesses only where they can run the box. Where they cannot, the item waits for an owner machine decision. 15-P runs the [review §6 cases](../../../plans/15-openshell-safe-execution/evidence/2026-12-02-scope-review.md#6-the-proof) with the candidate App. The attended NVIDIA run and the one spend-capped cloud generation stay open until the owner grants them.
- **Reviews.** Plan 15: at most 2 rounds, one conditional custody review if 15-2 runs and one final. Plan 123: at most 1 integrated review of the items that ship. Security and platform boundaries need an independent reviewer. The orchestrator requests each review on an exact range, records the rounds used and turns findings into R rows or recorded declines.
- **Check-ins.** Follow [check-in](../../../agent/shared/workstreams/check-in.md) using the table below.
- **Merges.** The orchestrator owns [task acceptance](../../../agent/shared/pipeline.md#branches-and-pull-requests) and merges tasks into `release/18/plan-15` and `release/18/plan-123`. It opens each plan PR into `release/18/main` and handles exceptions. The Lead lands Plan 15 first and Plan 123 after it, each with a by-id CI comparison.

## Check-ins

| Depth | Every | Additions | Until |
| --- | --- | --- | --- |
| Hourly | 60 min | KVM runner status, Release 17 freeze or publication, 38-15 holder, `copy.ts` writer order | lane done |
| Zoom-out | off | none | — |

Defaults and steps: [check-in](../../../agent/shared/workstreams/check-in.md).

## Roles

- **Orchestrator:** accountable for Plans 15 and 123 ([who answers for a run](../../../agent/shared/run-contract.md#who-answers-for-a-run)). Without asking, it may use GitHub Actions hosted runners within the owner's grant, split a card that spans repositories, and order its own cards. It splits 15-3's App and Agent halves, and gives each Plan 123 item its own spike card first.
- **Plan boards:** Plan 15 and Plan 123, `board: lane openshell plan <PP>`, linked here once opened.
- **Workers:** one per card on its route (Routes): Ember for `N`, GLM-5.4 for `X`, an Opus subagent for `S`.
- **Reviewer:** one fresh independent read-only Opus reviewer per [review](../../../agent/roles/manager/review.md), never an author of the work reviewed.
- **Advisor:** the chain in the [run contract](../../../agent/shared/run-contract.md#who-answers-for-a-run); the Lead for cross-lane and release decisions.
- **Owner:** see Owner only.

## Standing rulings

Inherits every rung above ([brief ladder](../../../agent/shared/workstreams/release.md#keep-the-releases-records)); write only what this lane adds or narrows.

- **Lanes:** option A. The openshell lane runs Plan 15 and a cut-down Plan 123 beside portable-generation, timeline-format and fixes (owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Early start:** Release 18 opens while Release 17 is unpublished, as an early-start exception. The lane lands nothing in a repository until that repository's `release/18/main` is cut, and lands only into `release/18/main`. Release 17's CI and machines come first: pause this lane's hosted runs while a Release 17 landing or qualification run is queued. When Release 17 publishes, merge `release/17/main` forward and rerun the affected focused proofs (owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV); Lead, 12 Dec 2026).
- **Proof venue:** GitHub Actions hosted runners, in the owner's words "github actions". Linux runners with KVM serve 15-1, and macOS and Windows hosted runners serve as witnesses where they suffice. The owner's NVIDIA box, an attended run and a spend-capped cloud key are later owner decisions, not granted (owner, 12 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **Claude-hosted routes:** the orchestrator is a Claude Code Opus cloud session in the owner's worker cloud environment, created by the Lead; the owner specs the lane with it before the go. Opus uses Muse Ember 1.1 for the heavy lifting; workers and reviews follow Routes, replacing Codex-in-Claude-cloud hosting. The owner's words: "Opus for both"; "Opus always uses Muse for the heavy lifting — Ember 1.1" (owner, 12 Dec 2026, [session](https://claude.ai/code/session_011EzfVzMCDZDp8DvVAuAzaV)).
- **pidfd:** if 15-1 finds pidfd blocked in the guest and 15-2 is large, no pack task runs in the box. The lane then brings a narrowed promise, or holding the preview, to the Lead and the owner before building 15-2 (Lead, 12 Dec 2026).
- **Attack routes:** the [recorded routes](../../../plans/15-openshell-safe-execution/evidence/2026-12-02-attack-routes.md) stay recorded, not scheduled. Isolation is scoped to guest processes (owner, 2 Dec 2026).

## Context

- **Decisions and their reasons:** [Release 18 OpenShell scoping](../evidence/scoping/2026-12-12-openshell-and-running-lanes.md) gives the state, prerequisites, collisions and cut order. The [Plan 15 scope review](../../../plans/15-openshell-safe-execution/evidence/2026-12-02-scope-review.md) gives the promise, the proof and the size: must work about 10–14 engineer-days, plus 3–5 for 15-2. Owner decisions are in [Plan 15 inputs](../../../plans/15-openshell-safe-execution/inputs.md#owner-decisions) and [Plan 123 inputs](../../../plans/123-openshell-everywhere/inputs.md#owner-decisions). Plan 38 D7 assigns Linux custody without pidfd to Plan 15.
- **Existing base:** Agent `release/18/main` already carries `scripts/openshell/*`, `docs/setup/openshell-sandbox.md`, the policy tests and the installer `--sandbox` flag, unchanged since Release 15. The OpenShell pin is 0.1.5. `NativeProcessCustody.publish` still refuses without pidfd.
- **Skills:** [lane procedure](../../../agent/roles/orchestrator/lane-orchestrator.md), the [run contract's routing](../../../agent/shared/run-contract.md#routing-and-bindings), [Deploy Muse Ember workers](../../../agent/roles/dispatcher/ember.md) and the [review workstream](../../../agent/roles/manager/review.md). Plan 15 updates `docs/setup/openshell-sandbox.md`.

## Cut line and coordination

- **Never slips:** the sealed box's isolation promise and no lost work. No box ships that can see host files, keys or network beyond its disclosed grants, or that loses a project on stop, update, rebuild or destroy. The whole OpenShell preview can be cut at the Release 18 freeze rather than hold the release (Lead, 12 Dec 2026).
- **Slips first:** Plan 123, item by item in the cut order above, then 15-S backup, then the whole preview. No Plan 15 must row ships alone as a partial promise.
- **Plan 38 row 38-15:** 15-2 edits Agent `astrid/core/execution/custody_broker.py`, as does 38-15. 38-15 is Release 17 core's, held by that lane and unstarted. It also edits `packs/runpod/worker_process.py` and `sdk/host_bootstrap.py`, which portable generation's Plan 32 owns. 15-2 serializes with 38-15: one writer per function. Before 15-2, the orchestrator agrees the order with `core-orchestrator` on core's board #2686 and records it on the lane board. The Lead rules any dispute.
- **Plan 30 and `copy.ts`:** 15-3 and 15-5 edit App `src/shared/components/RuntimeConnection/copy.ts` and the update outcome wording. So do Plan 30's UR rows in the fixes lane. OpenShell's `copy.ts` edits land first. Plan 30's rows that touch `copy.ts` start after that landing, or rebase on it. The two orchestrators coordinate on each other's boards. 15-5 also desk-checks its wording against Release 17 Plan 09 and leaves installer core untouched.
- **Portable generation:** Plan 32's machine-host files are portable-generation's: `astrid/core/execution/{generic_host,machine_host,machine_attempts,machine_run,target_provider}.py`, `astrid/sdk/{generation,invocation}.py` and `machine_protocol.py`. This lane edits none of them. 15-4 lists or refuses every provider Release 18 ships, including Modal (Plan 133) and managed endpoints (Plan 25). OS-2 meets Plan 12's Wan2GP engine.
- **Other lanes:** Plan 20's `WelcomeLocalSetup.tsx` has no lane. 15-3 is its single writer in Release 18 unless the Lead rules otherwise. Plan 80 gates OS-7.
- **CI:** Release 17's runs first, then the other Release 18 lanes. The Lead staggers release-branch runs; this lane runs one box job at a time.

## Owner only

- Plan scope, including any change to the sealed-box promise or Plan 123's cut-down.
- Money, including any paid runner, cloud generation or provider key spend.
- Machines beyond GitHub Actions hosted runners, including the owner's NVIDIA box, an attended run, an Apple Silicon Mac and a Windows machine.
- Credentials, including the agent sign-in and the spend-capped provider key for 15-P.
- Publication, and the go on this brief.

## Launch

The owner sends this one line to a new orchestrator session ([start a session](../../../agent/shared/workstreams/start-session.md#procedure) is its one home):

```text
Follow the astrid-dev-orchestrator skill (install the skills from a banodoco/astrid-dev checkout: mkdir -p ~/.claude/skills && python3 scripts/astrid_dev.py skills install --destination ~/.claude/skills). Your brief is releases/18/briefs/openshell.md on banodoco/astrid-dev main. Created by session session_011EzfVzMCDZDp8DvVAuAzaV, signing release-18-lead.
```

## Status

Read `python3 scripts/astrid_dev.py release status 18` and this lane's board. Do not keep a second copy here.
