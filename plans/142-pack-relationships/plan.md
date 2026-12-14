# Pack relationships

**Project:** Pack relationships

**Goal:** Creators and agents can see which packs use or extend another pack, choose its add-ons and understand removal effects before committing a change.

**Status:** queued

**Owner:** Unassigned

**Estimate:** 2–4 engineering days assuming reuse of the approved pack transaction and App transport

**Waiting on:** Release 18 resumption and lane go, review budget and confirmed App transport for installation. Only the installed H3 check needs Plan 141's release pin.

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [catalog](../index.md).

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

Open Steerable Motion in the App or inspect it through the CLI. See **Extensions** such as NKD and **Used by** workflows such as Retake when present. Follow each relationship in either direction. A toolkit with its own entry can contribute to two hosts and still have one installed identity. Standalone entries keep their existing destinations. An extension without one needs only its host surface and the management view.

Preview required dependencies separately from recommended add-ons and available alternatives. Support host only, individual selection, removal and restoration. Preserve explicit opt-outs through upgrades. Distinguish available, incompatible, disabled and installed states. Show actual use only with execution evidence. Explain affected dependents before removal and refuse changes that would break a required dependency.

## Existing work and decision

Build one read model over admitted declarations and the approved selection preview. The [source checks](inputs.md#planning-evidence) show that point ownership already answers where a feature belongs. Only a declared public capability call establishes use. If existing metadata cannot express that call, add only a validated descriptive reference to the published entry. It grants no permissions and creates no hard install edge.

Reuse [Plan 47](../47-pack-stress-tests/plan.md) lifecycle fixtures and [Plan 116](../116-h3-optional-steering-extras/plan.md) provider examples. Keep one pack format. Recommend sibling manifests for separately removable adapters when only part of a toolkit requires a host. Defer recursive discovery, an external marketplace and optional activation of arbitrary parts of a single manifest.

## Sequence and readiness

[Tasks](tasks.md) start with a transport and source check. Prove the shared view with controlled packs, then exercise CLI and App against the same examples in parallel. Only the installed demonstration consumes [Plan 141](../141-steerable-motion-extraction/plan.md). If the existing App bridge or transaction cannot support reviewed selection, report the missing operation and re-estimate before expanding scope. Continue independent inventory work. The [lane](../../releases/18/briefs/steerable-motion.md) remains prepared.

## Interfaces and handoff

Pin Agent and App revisions, the installed inventory generation and the approved source revisions and digests. Both clients consume the same pack IDs, public entry or point IDs, owner IDs, relationship directions, selection reasons and removal impact. Recompute on install, disable, upgrade and removal. Revalidate the exact selection at consent. A stale preview must trigger a new review. [Retake](../143-retake-workflow/plan.md) consumes the public-use example. [Reference controls](../140-h3-reference-controls/plan.md) consumes the extension example and owns RAMP activation and qualification.

## Completion

On a clean installed H3 build, compare CLI output and the App for core only, NKD selected, an added third-party fixture, removal, upgrade and restoration. Show one toolkit under two hosts, a caller distinct from an extension and no phantom entry after rejection. Record tested pins, before and after inventories, App evidence and the exact transaction result in the [completion PR](../../docs/contribution-workflow.md#submit-a-completed-project). This proves management behavior only. Model delivery and live quality belong to the providers.
