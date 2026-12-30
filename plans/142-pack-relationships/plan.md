# Pack relationships

**Project:** Pack relationships

**Goal:** Creators can manage related packs, and authors can discover public operations and build an extension using only installed documentation and tools.

**Status:** active

**Owner:** steerable-motion-orchestrator

**Estimate:** 12–20 engineering days including 2–3 for bundled sources and 3–5 for the Runtime connection to Settings

**Waiting on:** The last open row, `142/R1.13` — its PK-11 VibeComfy pin onto `release/19/plan-142` (currently behind `banodoco/VibeComfy:release/19/main`) — per Lead RULING `R19-SM-PLAN142-CLOSE-R-NOW-AND-R113-PK11-PIN` ([#4869/8231760583](https://github.com/banodoco/astrid-dev/issues/4869#issuecomment-8231760583)). The `R` review row closed on its rows (steerable-motion-orchestrator, 30 Dec 2026); the product landing pair (`banodoco/astrid-agent#1151`, `banodoco/astrid-app#593`) is on `release/19/main` (30 Dec 2026). Not "Release 18 resumption and lane go".

**Start:** [Astrid agent start document](../../agent/start.md) and [domain map](../../agent/shared/domains.md). See the [catalog](../index.md).

**Vision gaps:** [F-004 — Pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (primary).

## Outcome and scope

Open Steerable Motion in the App or inspect it through the CLI. See **Extensions** such as NKD and **Works with** for declared callers such as Retake. Reserve **Used by** for actual use with a receipt. Follow each relationship in either direction. A toolkit with its own entry can contribute to two hosts and still have one installed identity. Standalone entries keep their existing destinations. An extension without one needs only its host surface and the management view.

Preview required dependencies separately from recommended add-ons and available alternatives. Support host only, individual selection, removal and restoration. Preserve explicit opt-outs through upgrades. Distinguish available, incompatible, disabled and installed states. Show actual use only with execution evidence. Explain affected dependents before removal and refuse changes that would break a required dependency.

### One pack, two ways to work together

| Question | Authority | Example |
| --- | --- | --- |
| What must be present for installation? | Existing `dependencies.packs`, checked for missing packs and cycles | RAMP requires Steerable Motion. A specialist workflow can require RAMP directly. |
| What should be offered together? | Existing `default_addons` plus approved inventory and explicit user selection | Steerable Motion recommends NKD, RAMP, Dials and Context Smashing. This creates no reverse requirement. |
| What can I call? | Host's public entry and capability description | Retake can invoke the public generation entry. A picture operation requires that entry. Other Retake operations can run without it. |
| What can I contribute? | Host's versioned point contract and contribution in the author's own pack | RAMP contributes `ramp.strength` under `extensions/steerable_motion.provider/`. No files are installed in the host. |

Expose a single read-only view over those records. A standalone tool can also contribute to multiple hosts. Derive extension ownership from the point. Keep dependency, recommendation, declared use and actual execution separate. The host owns the meaning and execution of each point. Astrid owns discovery, consent, version checks and diagnostics.

**Optional use.** Scope a query to the public host entry, an operation and a compatible contract version. A fresh request for `reference.strength` may use a compatible provider selected through the host. Return applicability to this shot, available choices, limitations and a reason and remedy for refusal. Zero choices leave stock generation usable without the effect. Ask when several providers qualify. Revalidate on submit. A saved choice pins the implementation and revision. Never silently change, drop or substitute an active effect. Require restore, explicit compatible re-selection with a new preview, or reset.

**Author experience.** An installed point description exposes owner, purpose, API versions, inputs, outputs, allowed effects, limits, conflicts, an example, a starter template and a focused validation command. Show how to ask for a capability separately from implementing it. Reuse existing descriptors and host help. Keep static inspection side-effect free. Read declared metadata and installed resources without loading provider code or importing documentation or test hooks. Only an explicit preflight may ask the trusted host about the actual request. It may read the shot context and admitted metadata without running contributions, creating jobs or spending. Use the existing host-specific dry run to prove the resulting binding. No new plugin type, global provider resolver, free-form graph API or second manifest catalog.

## Existing work and decision

Build one read model over admitted declarations and the approved selection preview. The [source checks](inputs.md#planning-evidence) show that point ownership already answers where a feature belongs. Only a declared public capability call establishes use. Use [the existing workflow point](../141-steerable-motion-extraction/evidence/vibecomfy.md) for generator entry metadata and keep the selected owner through completion. If existing metadata cannot express that call, add only a validated descriptive reference to the published entry. It grants no permissions and creates no hard install edge.

Reuse [Plan 47](../47-pack-stress-tests/plan.md) lifecycle fixtures and [Plan 116](../116-h3-optional-steering-extras/plan.md) provider examples. Keep one pack format. Support independent sources and co-authored packs with the same installed layout. Defer recursive discovery, an external marketplace and optional activation of arbitrary parts of a single manifest.

### Bundled source

PK-10 adds one explicit source layout. A reviewed bundle can contain a root pack and one level of `subpacks/<id>/pack.yaml`. Validate and project each into an independent installable tree. The [bundle contract](../../releases/18/evidence/scoping/steerable-motion-subpacks.md#source-and-installation) covers source paths, selection and digest checks. Keep release inventory authoritative. Membership conveys no loading, dependency or consent. Derive placement from contributions. A sibling pack from another repository uses the same contract.

### Non-video example

A color pack exposes its own swatch command and adds a palette to caption and chart tools. Each provider declares its host directly. Within the pack, use distinct contribution keys `caption_palette` and `chart_palette`. A filename key participates in the identity across points. Diagnose a reused key with both paths and a suggested name before activation. Do not silently hide one contribution.

With both hosts mandatory, removal must explain the affected pack and refuse the broken dependency. For optional integration, keep the swatch command in the base pack and distribute two small adapters independently. Remove the chart adapter and host, then verify the swatch command and caption palette still work. Have the author call a separate optional color service by public entry. Withhold it, verify an actionable result and keep both palette contributions usable. This needs no per-file activation rules.

## Sequence and readiness

[Tasks](tasks.md) start with a transport and source check. Prove the shared view with controlled packs, then exercise CLI and App against the same examples in parallel. Only the installed demonstration consumes [Plan 141](../141-steerable-motion-extraction/plan.md). PK-8 owns the selection transaction. PK-10 supplies the staged inputs and joins the installed proof. The [inspected Runtime](../../releases/18/evidence/scoping/steerable-motion-readiness.md#settings) exposes editor assets only on its inventory route. PK-9 adds a versioned management capability to the authenticated connection and a typed App client. PK-3 mounts Settings using that client. Keep one Agent transaction and one source of selection state. Preserve editor inventory and update behavior. An older installation can show an upgrade remedy without offering an unsupported action. The [lane](../../releases/18/briefs/steerable-motion.md) remains prepared.

## Interfaces and handoff

Pin Agent, Runtime and App revisions, the installed inventory generation and the approved source revisions and digests. Both clients consume the same pack IDs, public entry or point IDs, owner IDs, relationship directions, selection reasons and removal impact. Recompute on install, disable, upgrade and removal. Revalidate the exact selection at consent. A stale preview must trigger a new review. [Retake](../143-retake-workflow/plan.md) consumes the public-use example. [Reference controls](../140-h3-reference-controls/plan.md) consumes the extension example and owns RAMP activation and qualification.

## Completion

On a clean installed H3 build, compare CLI output and the App for a co-authored bundle, core only, NKD selected, an added third-party fixture, removal, upgrade and restoration. Show one toolkit under two hosts, a caller distinct from an extension and no phantom entry after rejection. Record tested pins, before and after inventories, App evidence and the exact transaction result in the [completion PR](../../docs/contribution-workflow.md#submit-a-completed-project). Give a fresh agent only the installed product, public author materials and an empty workspace. Require it to discover a point, author a new contribution with a different name and value, catch a deliberate version error, install, exercise and remove it without host source edits or private imports. Capture the prompt, commands, patch, before/after inventories and observed host result. Use a non-video fixture here. [Release qualification](../../releases/18/qualification.md#steerable-motion) repeats the exercise on the real host. Live quality remains with the provider.
