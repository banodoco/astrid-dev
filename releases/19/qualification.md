# Release 19 qualification

Release 19 qualification is owned by `release-19-lead` ([#5140](https://github.com/banodoco/astrid-dev/issues/5140)). Its release-specific claims and cut line live in [releases/19.md#qualification](../19.md#qualification).

## Release 18 lessons carried into R19 (Chairman, [#5476#issuecomment-8010932427](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8010932427))

Three R18 lessons bind the R19 qualifier; the rule lives at its home and is linked, not restated:

1. **Send independent checks in one batch per wake.** The qualifier runs its independent checks as one parallel batch per wake, not serialised one-at-a-time ([qualification session brief](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#qualification-session-brief), `banodoco/otto#855`).
2. **Compare every CI job when it finishes.** Each finished run is compared against its base with `scripts/ci_compare.py`, naming every job; a partial base is never compared silently ([Get to green](../../agent/shared/workstreams/green.md)).
3. **Prove the first scheduled wake by job id before calling the role running.** The role is `running` only once its durable start receipt has been read back within 10 minutes ([Detached proof jobs](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#detached-proof-jobs-running-means-observed), `banodoco/otto#872`).

## Governing briefs (linked, not restated)

- **Workspace qualification bar, coverage map, phases and install/update harness:** [Release qualification](../../agent/shared/workstreams/release-qualification.md).
- **Qualifier session brief (parallel `N`-worker batch per wake, observed model provenance, exact-SHA deltas):** [Qualification session brief](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#qualification-session-brief) (`banodoco/otto#855`).
- **Detached proof jobs (start receipt read back within 10 minutes before `running`):** [Detached proof jobs: running means observed](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/release-lane-delivery.md#detached-proof-jobs-running-means-observed) (`banodoco/otto#872`).
- **Launch preflight and detached-work verification (fail loudly on wrong model, missing `gh`, or unreachable proof hosts):** [Launch preflight assertions](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/start-session.md#launch-preflight-assertions-fail-loudly-never-degrade-silently) and [Detached work is running only once its receipt is read](https://github.com/banodoco/otto/blob/d98fca0d3113cf438ed1b309d3ed11894989f385/guidance/workstreams/start-session.md#detached-work-is-running-only-once-its-receipt-is-read).

## Release 19 qualifier launch gates

Before `release-19-lead` activates the Release 19 Qualifier (per [#5476#issuecomment-8000127555](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-8000127555)):

1. **Named proof hosts and submitter authority:** The Release 19 qualifier launch request explicitly names its proof hosts and which actor(s) are authorized to submit jobs to them.
2. **One-shard end-to-end canary before fan-out:** The launch proves one shard end to end — including reading its durable start receipt back within 10 minutes — before fanning out the remaining shards.

---

<!-- Carried qualification bars from Release 18 (Option A + B2 carry) -->

## Steerable Motion

The [lane orchestrator](../18/briefs/steerable-motion.md) supplies the Lead with the exact installed Agent, Runtime, App, engine, worker, host, Retake and provider revisions, default bundle digest, consent and rollback pair. Run on a clean candidate and an upgrade from bundled H3. A source checkout, fixture alone or skipped job cannot qualify a live claim.

1. Install from the reviewed Steerable-Motion bundle and the generated flat release. Require one generator `steerable_motion` with its provider point and four independently removable defaults, `nkd`, `ramp`, `dials` and `context_smashing`. Only Omni Reference Blend survives from Experiments. Confirm individual opt-outs for every subset. Test an unapproved companion origin, a third-party ID collision, host-only use, cancelled consent and interrupted staging. Prove removal and repair preserve declines. Apply the [upgrade matrix](../18/evidence/scoping/steerable-motion-subpacks.md#upgrades). No active `h3_av` pack, import or point may resolve. Apply the [LanPaint removal checks](../../plans/141-steerable-motion-extraction/evidence/cleanup.md#remove-lanpaint-completely) to both installations. Verify native first-frame, masked and full-frame edits with no retired assets or worker requirements. A retired-only request must stop before dispatch. Observe A → B → A on the worker. Confirm old ComfyUI recovery in isolation from the [README notice](../../plans/141-steerable-motion-extraction/evidence/legacy-readme.md), including the frozen revision and both demo links.
2. Open Settings in the installed App. Compare the Runtime-backed preview and resulting Agent inventory with CLI output. Cancel one selection, retry one confirmed selection and verify zero and one writes respectively. Verify older Runtime versions offer no unsupported changes. Discover Retake as a caller. Find extensions by host, add a third-party control without a menu edit, reject an undeclared host and prove a single toolkit can appear under two declared hosts. Reject stale consent and explain required removal impact.
3. Replay the [approved voice take without a clip](../18/evidence/scoping/steerable-motion-readiness.md#retake) from the frozen baseline. Preserve its history and require explicit resolution of ambiguous links. Reopen an existing Retake checklist. Use the same asset twice, change only its second occurrence and adjust an attached sound independently. Reorder, save, reopen in the other client and compare resolved slots, cost, dry run and execution receipt. On both local and remote preparation, inspect the managed archive for that repeated file. Require one payload, two distinct bindings and the correct lineage and controls after reordering. A direct H3 request must match Retake. Verify no private dependency on RAMP.
4. Follow the [four-provider proof](../18/evidence/scoping/steerable-motion-subpacks.md#release-proof). On explicitly approved hardware compare the same trained job at stock, neutral and reduced strength. Capture influence, actual path, coverage and cost. A missing target, unproved fallback or conflicting writer must refuse the affected request. Retry on the same worker. A missing or skipped live check leaves the default unqualified.
5. Remove RAMP. Preserve the active edit and offer restore or reset. Reset, run stock, explicitly approve a take, remove Retake and reopen the same timeline and media. Verify no duplicate jobs, lost approvals or silent substitutions. Keep and voice-only paths require no picture weights.

### Workflow authoring and execution

In an isolated install of the same candidate, replay [EX-11](../../plans/141-steerable-motion-extraction/evidence/workflow-authoring.md#ownership-and-acceptance) from the help exposed by PK-6. Run the same unrelated recipe in the SDK alone, as a fixed template and with the minimal dynamic hook while Steerable Motion is absent. Require matching selected connections, dependencies and outputs for each equivalent input. Fail if the author needs private imports, a second graph, custom archive code, a list subclass or edits to Astrid or VibeComfy.

Check [the shared helpers](../../plans/141-steerable-motion-extraction/evidence/shared-capabilities.md) on that recipe. Verify the replacement file digest and attempt identity through copy-back. Interleave jobs with different engine and provider pins, fail one and confirm a subsequent job sees only its own settings. Keep the command transcript, exact pins and observed results. Reuse matching EX-4 and EX-11 results for unchanged revisions.

With both generators installed, check [isolation](../../plans/141-steerable-motion-extraction/evidence/vibecomfy.md#proof-before-switching). Check static discovery with an unrelated failing hook, collision with a saved h3 entry, owner change between build and finish and unchanged host digests. Verify a missing or incompatible SDK separately from a missing pack. Preserve H3 timing and prepared-source checks on both routes.

If a pin changes, repeat affected checks on the final candidate. Record failures against the owning plan and refer any scope change to the owner before cut.

### Independent author and caller proof

Replay the [color example](../../plans/142-pack-relationships/plan.md#non-video-example) with the actual installed registry. Require standalone output, both host outputs and a public caller, then reject duplicate contribution keys with a repair action. Stage-only validation is insufficient.

On the frozen candidate give a fresh agent the installed help and an empty project. Ask it to add an image-only control with an original name and a verifiable effect on the resolved request. Withhold internal sources and the reference solution. The agent must find the point and limits, build, validate, correct an invalid version, install, demonstrate the change through public inspection and remove the extension. Compare host and client digests before and after. Fail on any private import, hand-edited host menu, host-specific core patch, undocumented instruction or inert control. Keep the fixture and transcript.

**Interchangeability check.** Leave two compatible providers installed together. Hold the shot, input placement, value and seed fixed. Select A then B separately via direct edits and via Retake. Require the same mapping for each pair of direct and Retake results. Compare different compiled bindings, selected-only node pins, expected cost and attempt-bound receipts against independently observed, distinct deterministic worker outputs. For each provider vary the value and require the expected response. Introduce a faulty implementation that acknowledges the edit but ignores the value. The proof must fail even with a correct-looking preview and receipt. CPU fixtures establish routing. Only SM-11 qualifies actual RAMP influence.

With Retake installed, run a stock edit without RAMP. Add two compatible strength providers, choose one explicitly, save, then remove or change that provider between preview and submit. Refuse silent substitution and preserve the request. Re-select a compatible provider with fresh consent on a new revision. Repeat against the selected worker when making a live claim. A schema-only check cannot establish application. The orchestrator attaches these results to the same candidate as the five checks above.
