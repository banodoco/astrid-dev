# Deployment Pin Registry, Core Class Provenance & Cold-Start Dogfood Gate

**Project:** Deployment Pin Registry, Core Class Provenance & Cold-Start Dogfood Gate
**Goal:** Creators and agents deploy, pin, and target multiple approved Modal ComfyUI overlays without editing Python source, never launder partner API or custom nodes into `CORE_COMFY_CLASSES`, and reach the priced human approval boundary solely by following machine-emitted `fixes[].then_argv`.
**Status:** done
**Owner:** generation-speed-orchestrator
**Estimate:** 4
**Waiting on:** Release 19 launch and Plan 133 `M7a` + `M9`, [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830), and [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241) landed on the Release 19 base.

**Start:** [Astrid agent start document](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Inputs](inputs.md) · [Tasks](tasks.md) · [Dogfooding evidence #5082](https://github.com/banodoco/astrid-dev/issues/5082)

**Vision gaps:** [F-008 — Portable generation](../../vision/gaps/F-008-portable-generation.md) (primary).

## Outcome and scope

During real-world Mozart Experiment 1 dogfooding ([#5082](https://github.com/banodoco/astrid-dev/issues/5082)) and two fresh DeepSeek cold-start passes, five structural workflow frictions surfaced. Following an independent [Claude Opus 5.5 R1 sense-check](evidence/sense-check-opus-r1.md), the three seams already owned by active Release 18 plans were proposed as additive rows in their existing plans to prevent parallel writers and merge conflicts:

- Build-time `/object_info` seal + schema-driven Volume inventory parity + `cpu_import_failed` refusal → [Plan 133 `M9`](../133-modal-execution/tasks.md) ([#5091](https://github.com/banodoco/astrid-dev/pull/5091))
- Runtime canonical disjoint `--data-root`/`--realm-root` legacy guard + `workspace create`/`init-dev` containment → [Plan 135 `I31`](../135-release-18-friction-sweep/items.md) ([#5092](https://github.com/banodoco/astrid-dev/pull/5092))
- Read-only `vibecomfy nodes resolve` candidate helper → [Plan 142 `PK-11`](../142-pack-relationships/tasks.md) ([#5093](https://github.com/banodoco/astrid-dev/pull/5093))

This plan owns the **four unowned pieces** that remain:

1. **Multi-overlay Deployment Pin Registry with worker-side seal self-check (`DP-1`)**: replace the hardcoded `DEPLOYMENT` dict in `astrid/packs/cloud_tools/extensions/generation.machine/machine.py` with a runtime-data-root JSON registry under `resolve_runtime_data_root() / "deployments"`, keyed by full `build_identity = (base_engine_revision, recipe, overlay_code_digest, gpu)` — and enforce a **worker-side self-check** before any GPU work so a concurrent `cloud_tools deploy` redeploying the same Modal app name cannot silently execute a paid workflow on an unapproved image (closing Opus R1 `F5`).
2. **Operator Pin CLI & budget-safe approval-surface pricing (`DP-2`)**: add `astrid cloud_tools pin` and enhance `cloud_tools status` without auto-pinning on `deploy`; display the pinned `price_card` side-by-side with `deployment_pricing()` reference (flagging any divergence) and evaluate budget caps on `max(pinned, reference)` so an agent with write access to the runtime data root cannot understate price to slip beneath a budget cap (closing Opus R1 `F9` + R2 #7).
3. **Consent-safe generated `CORE_COMFY_CLASSES` in VibeComfy (`DP-3`)**: replace the stale ~90-name hand-maintained literal in `vibecomfy/node_packs/_install.py` (previously touched by now-`done` [Plan 68](../68-h3-guides-and-stills/plan.md)) with a generated module strictly filtered to `python_module == "nodes"` or `python_module.startswith("comfy_extras.")` from `comfy_core@cpu-runtime.json` (668 exact core classes: 65 `nodes` + 603 `comfy_extras.*`), separating all 291 `comfy_api_nodes.*` classes into `SPEND_BEARING_API_CLASSES`, failing on any entry outside `{"nodes"} ∪ comfy_extras.* ∪ comfy_api_nodes.*` or missing from the class-level upstream manifest, and explicitly refusing spend-bearing API classes in host-side `node_approvals.py` admission before Modal dispatch unless separately authorized (closing Opus R1 `F6`/`F7`, R2 #1/#9, R4 #1, R5 #4).
4. **Cold-start dogfooding contract test (`DP-4`)**: keep Plan 90 as the sole `generate requirements` producer (no duplicate `generate plan` verb per Opus R1 `F11`) and enforce a deterministic offline contract test walking machine-emitted `fixes[].then_argv` end-to-end — including `cpu_import_failed` recovery and spend-bearing API class refusal — through to the priced human approval stop.

### Non-goals

- Do not add a fifth `astrid generate` orchestrator verb (`generate plan` was deleted per Opus `F11`; Plan 90 owns `generate requirements --apply DIGEST`).
- Do not add any agent-callable spend-approval command; `PaidCallApproval` remains human/operator-only.
- Do not mutate pack digests (`pack_digest`) when pinning deployments or overlays.
- Do not run live paid Modal GPU calls in this plan's tasks; live qualification remains under Release 19 Qualification.
- Do not re-edit seams owned by Plan 133 `M9`, Plan 135 `I31`, or Plan 142 `PK-11`.

## Existing work and decision

Builds on [Plan 133](../133-modal-execution/plan.md) (`M7a` and `M9`), [Plan 90](../90-workflow-setup-exact-plan/plan.md), [Plan 25](../25-cloud-assist-v1/plan.md), and now-done [Plan 68](../68-h3-guides-and-stills/plan.md). Full prior-art review, rejected alternatives, upstream snapshot provenance, and the 5-round independent Claude Opus 5.5 sense-check (`R5 ACCEPT`) are recorded in [inputs.md](inputs.md#planning-evidence).

## Sequence and readiness

Shortest path: `(DP-1 → DP-2)` and `DP-3` in parallel → `RS1` → `DP-4` → `R` (see [tasks.md](tasks.md)). Requires Plan 133 `M7a` + `M9`, [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830), and [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241) on the Release 19 base, plus `placement.py` coordination with [Plan 37](../37-generate-time-destination/plan.md). Recording this plan does not authorize implementation.

### Design & Invariants

### 1. Runtime-Data-Root Deployment Pin Registry & Worker-Side Self-Check (`DP-1`, `DP-2`)

- **Location:** `resolve_runtime_data_root() / "deployments" / "<profile_name>.json"`, outside every repository root and outside pack digests. Because the runtime data root is writable by the agent process, the registry is treated as **untrusted for pricing**: it is never described as "owner-only" storage.
- **Profile name selection:** workflows select an opaque allowlisted profile name (e.g. `--profile mozart-exp1`, matching `^[a-z0-9][a-z0-9_-]{0,63}$`), never a raw filesystem path or raw `image_id`.
- **Registry key & value:** `build_identity = (base_engine_revision, recipe, overlay_code_digest, gpu)` mapped to `{image_id, baked_manifest_sha256, object_info_sha256, price_card, approved_at, source}`.
- **Commitment consumption (`F4` / R2 #6 / R3 #2 / R4 #2):** `DP-1` **consumes** Plan 133 `M9`'s `object_info_sha256` binding inside `paid_request_sha256` and **adds** `baked_manifest_sha256` (from the registry entry), `build_identity` (including `gpu`), and host-side pinned `image_id` to `build_commitment`.
- **TOCTOU redeploy-race defense (`F5` / R2 #2 / R3 #2 / R4 #2):** Modal executes functions by app/function name, not immutable `image_id`. Because `/astrid-baked/baked-engine.json` cannot circularly embed its own Modal `image_id`, `modal_worker.py` verifies at job entry — **before any GPU workflow execution or model load** — that (1) its own `/astrid-baked/baked-engine.json` SHA-256 matches `baked_manifest_sha256`, (2) its sealed `object_info_sha256` and manifest `build_identity` image fields (`base_engine_revision`, `recipe`, `overlay_code_digest`) match `build_commitment`, and (3) the worker's runtime-detected GPU device attests `build_identity.gpu`, refusing fail-closed on any mismatch. **Honest cost boundary:** refusal at worker entry guarantees **zero silent execution** of an unapproved image or wrong GPU, while container startup time remains billable by Modal.
- **Budget-safe approval-surface pricing (`F9` / R2 #7 / R3 #5):** `cloud_tools deploy` never auto-pins. `PaidCallApproval` renders the pinned `price_card` **side-by-side with `deployment_pricing()` reference** (explicitly flagging any divergence and naming `source`), evaluates budget caps on **`max(pinned, reference)`**, and **fails closed** if `deployment_pricing()` has no reference entry for the requested profile/GPU.

### 2. Consent-Safe `CORE_COMFY_CLASSES` Provenance (`DP-3`)

- **Strict module allowlist & upstream tree verification (`F6` / R2 #1 / R3 #1):** Verified against `vibecomfy/porting/cache/object_info/comfy_core@cpu-runtime.json` (SHA-256 `db79f6bda81927f696aed8a941b81a4b243a52111d9605e5267099a112091ada`, 959 total classes, pinned ComfyUI commit `6bfaacc67c2103481e5f0c84d75257cd0581d86a`):
  - `python_module == "nodes"`: **65 classes** → admitted to `CORE_COMFY_CLASSES`.
  - `python_module.startswith("comfy_extras.")`: **603 classes** → admitted to `CORE_COMFY_CLASSES` (upstream origin verified at `Comfy-Org/ComfyUI@6bfaacc67c2103481e5f0c84d75257cd0581d86a`, e.g. `comfy_extras/nodes_minimax_h3.py` blob `1baa33cb36d4502f3e35afcc7db02e5abae4bee1`, `comfy_extras/nodes_model_patch.py`, `comfy_extras/nodes_custom_sampler.py`).
  - `python_module.startswith("comfy_api_nodes.")`: **291 classes** → excluded from `CORE_COMFY_CLASSES` and emitted separately into `SPEND_BEARING_API_CLASSES`.
  - **Concrete class-level zero-custom-node & upstream-origin assertions (R4 #1 / R5 #2):** `DP-3` commits a deterministic offline class-level manifest `vibecomfy/porting/cache/object_info/comfy_core_upstream_classes.json` captured directly from an unpatched `Comfy-Org/ComfyUI@6bfaacc67c2103481e5f0c84d75257cd0581d86a` checkout (recording `{comfyui_commit, recorded_snapshot_sha256, classes: {class_name: {python_module, source_path, blob_sha}}}` plus its exact reproducible capture script, verified by `RS1`). The offline generator asserts: (a) `comfy_core@cpu-runtime.json` matches the recorded `recorded_snapshot_sha256` integrity pin (advisory integrity check; anti-laundering authority rests on (c)), (b) zero entries exist with `python_module` outside `{"nodes"} ∪ comfy_extras.* ∪ comfy_api_nodes.*`, and (c) **every admitted `(class_name, python_module)` pair** exists at class granularity in `comfy_core_upstream_classes.json` as a registered node ID in that upstream module at `6bfaacc67c2103481e5f0c84d75257cd0581d86a` (closing both module-level and snapshot-level laundering).
- **Host-side consumer enforcement (R2 #9 / R3 #7):** `astrid-agent`'s host-side preflight / workflow admission (`astrid/core/generation/node_approvals.py`) consumes `SPEND_BEARING_API_CLASSES` and refuses spend-bearing partner API nodes **before** Modal dispatch (zero container startup spend, zero file overlap with `DP-1`'s `modal_worker.py`), unless separately authorized.
- **Advisory boundary (`F7`):** Generated provenance declares the pinned ComfyUI commit (`6bfaacc67c2103481e5f0c84d75257cd0581d86a`) and explicitly marks VibeComfy's static set advisory-only while Plan 133 `M9`'s sealed `/object_info` remains the runtime authority.

### 3. Cold-Start `then_argv` Contract (`DP-4`)

- Walks an isolated offline fixture from raw multi-pack workflow JSON through existing CLI commands (`generate import` → `generate requirements` → `cloud_tools status` / `pin` → `generate workflow --dry-run`) strictly by parsing and invoking machine-emitted `fixes[].then_argv` until the human approval stop (`PaidCallApproval`), with zero ad-hoc Python scripts.
- Explicitly exercises both Plan 133 `M9`'s `cpu_import_failed` structured refusal (`F14`) and `DP-3`'s host-side spend-bearing API node refusal (R2 #9 / R3 #7).

## Interfaces and handoff

- **Consumes:**
  - [Plan 133 `M7a` and `M9`](../133-modal-execution/tasks.md): baked worker manifest `/astrid-baked/baked-engine.json` carrying `object_info_sha256` bound into `paid_request_sha256` and `cpu_import_failed` structured refusals.
  - [Plan 90](../90-workflow-setup-exact-plan/plan.md): `astrid generate requirements` exact-plan / `--apply DIGEST` surface (preserved unchanged, not duplicated).
  - Merged [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241) and [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830): first-class CLI workflow import, inspect, and `cloud_tools` command group.
- **File coordination note (Release 19):** `DP-2` touches `astrid/core/generation/placement.py`; coordinate file reservation / sequencing with [Plan 37](../37-generate-time-destination/plan.md) before Release 19 dispatch if Plan 37 also edits `placement.py`.
- **Produces:**
  - Runtime-data-root Deployment Pin Registry (`baked_manifest_sha256`, `object_info_sha256`, `image_id`, `price_card`), budget-safe pricing comparison, and worker-side manifest/seal/GPU commitment enforcement in `astrid-agent`.
  - Consent-safe generated `CORE_COMFY_CLASSES` (668 classes) + `SPEND_BEARING_API_CLASSES` (291 classes) in `VibeComfy`, paired with host-side `node_approvals.py` pre-dispatch refusal in `astrid-agent`.
  - Cold-start `then_argv` contract test gating future workflow CLI regressions.

## Completion

Completion is split into **offline proof** (required to complete this plan) and **release-qualification claims** (owned separately by Release 19 Qualification):

### Offline proof (required for Plan 146 completion)

1. **Redeploy-race refusal (`DP-1`):** An offline interleaving test where build `A` is approved and revalidated, then the deployment target swaps to build `B` (different manifest SHA or `object_info_sha256`) before execution, proves the worker refuses before any GPU workflow/model work with zero silent execution.
2. **Multi-overlay switching & budget-safe pricing (`DP-1`, `DP-2`):** Switching between two distinct pinned overlays (`h3` and `mozart-exp1`) succeeds via `--profile <name>` with zero Python source edits, zero `pack_digest` drift, side-by-side `pinned` vs `deployment_pricing()` reference display, divergence flagging, and budget caps evaluated on `max(pinned, reference)`.
3. **Consent-safe `CORE_COMFY_CLASSES` & pre-dispatch API refusal (`DP-3`):** Generator tests prove only the 668 upstream-verified `nodes`/`comfy_extras.*` classes enter `CORE_COMFY_CLASSES`, all 291 `comfy_api_nodes.*` classes route to `SPEND_BEARING_API_CLASSES`, any custom/unknown `python_module` or unregistered class injected into a real core module fails loudly, and host-side `node_approvals.py` admission refuses spend-bearing API classes before Modal dispatch with zero transport calls.
4. **Cold-start `then_argv` traversal (`DP-4`):** An offline contract test reaches the `PaidCallApproval` stop strictly via machine-emitted `fixes[].then_argv` and verifies both structured `cpu_import_failed` recovery refusal and spend-bearing API refusal without ad-hoc Python scripts.
5. **Security & final reviews (`RS1`, `R`):** Independent `RS1` covers `DP-1`, `DP-2`, and `DP-3` (every spend and consent boundary), and final `R` passes with zero unresolved blocking findings.

### Release-qualification claims (not proved by offline tasks; verified during Release 19 qualification)

- Live Modal GPU execution across two deployed profiles on real L40S hardware with real `sync_models` Volume inventory.
- End-to-end fresh-agent dogfood pass on a real multi-pack workflow (e.g. Mozart Experiment 1) verifying wall-clock preflight latency (`<1 s` cached/sealed) and live human approval handoff.

**Completion evidence:** https://github.com/banodoco/VibeComfy/pull/259; https://github.com/banodoco/astrid-agent/pull/1138
