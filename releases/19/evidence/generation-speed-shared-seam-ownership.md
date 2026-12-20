# Generation-speed — pre-dispatch shared-seam ownership (read-only)

**Lane:** [generation-speed](../briefs/generation-speed.md) · **Release:** [19](../../19.md) · **Written:** 20 Dec 2026 by `generation-speed-orchestrator`
**Class:** read-only Dev records. **No product write, no machine, no spend, no card started, no `tasks.md` product row ticked.**

This records the two shared-seam reservations the lane brief names under *Cut line and coordination → Other lanes* and *Plans and order*, so the disjoint surfaces can be dispatched without a second writer once the owner's write go lands. It is a **proposal for agreement**, not a landed ruling: the two cross-lane reservations below still need the named holders' acknowledgment before any plan touches them (release 19 *Rulings → the Lead decides a question that crosses lanes*).

## Base read

Pins read 20 Dec 2026 17:39Z (`gh api .../branches/release/19/main`):

| Repository | `release/19/main` head |
| --- | --- |
| `banodoco/astrid-agent` | `895d76957cac23c8628673cfc33094444d6bb571` |
| `banodoco/astrid-runtime` | `889a4159bb84699a6be51a7e886291446d3bb938` |
| `banodoco/astrid-app` | `857acedc05305576a2d998579e697004e46068ee` |
| `banodoco/VibeComfy` | `d9cdf4dd753df61619ce420feb77793715e5018b` |

**Correction to a 15:58Z lane claim.** The `15:58Z` STATUS (comment `7889618700`) and the Plan 54 Branches record merged in **#5252** (`c33d453d`) state that `banodoco/VibeComfy: release/19/plan-54` *already exists*. It does not: `git ls-remote https://github.com/banodoco/VibeComfy.git 'refs/heads/release/19*'` returns **only** `refs/heads/release/19/main` (`d9cdf4dd`), and `git/refs/heads/release/19/plan-54` is **404**. The #5252 record is still correct **as a provisional record destination** (brief line: *"The astrid-dev rows are provisional records destinations only … branch availability"*), but the branch is **not cut** — Plan 54 must not be dispatched to VibeComfy until it exists.

## Seam 1 — `astrid/core/generation/placement.py` (Plan 37 ↔ Plan 146 `DP-2`)

**Reservation (release 19, hot-path reservations):** `generation/placement.py` — `37 → 146 DP-2`; **F-008 guard** binds: the seam stays **engine-neutral** — Plan 146's ComfyUI `CORE_COMFY_CLASSES` provenance stays in VibeComfy and the host-side `node_approvals.py` refusal path, and **never leaks an engine's class list into `placement.py`** ([F-008 one-path rule](../../../vision/gaps/F-008-portable-generation.md#closure-evidence)).

**Who writes what, per the plans' own cards (read from the plan task tables, not asserted against code):**

| Plan | Card | Files the card names | State |
| --- | --- | --- | --- |
| 37 | `G2` | new `astrid/core/generation/destination.py`; `astrid/sdk/invocation.py` (`_resolve_generation_variant`, `_validate_variant_controls` moved out) | [`tasks.md`](../../../plans/37-generate-time-destination/tasks.md) row `[ ]`; plan `paused` |
| 37 | `G3` | `astrid/core/generation/destination.py:preflight_timeline` | `[ ]`; needs `G2` |
| 37 | `G4` | `astrid/sdk/generation.py`; `astrid/sdk/invocation.py`; `astrid/packs/generation/pack.yaml`; `destination.py:land` | `[ ]`; needs `G2`,`G3`, Plan 32 `T6` |
| 37 | `G5` | `astrid/core/generation/cli.py`; `astrid/core/generation/delivery.py`; skill docs | `[ ]`; needs `G4` |
| 146 | `DP-2` | `astrid/packs/cloud_tools/cli.py`; **`astrid/core/generation/placement.py`**; `astrid/packs/cloud_tools/docs/SKILL.md`; `tests/packs/cloud_tools/test_deployment_pins.py` | `[ ]`; needs `DP-1` |
| 146 | `DP-3` | VibeComfy `vibecomfy/node_packs/_core_classes.py`, `_install.py`, `commands/schemas.py`; astrid-agent `astrid/core/generation/node_approvals.py` | `[ ]`; needs VibeComfy#241 + astrid-agent#830 |

**Proposed ownership rule.**
1. `placement.py` has **one writer at a time**. The brief sequences `37 → 146 DP-2`; the first plan whose gates open takes the file, and the second waits and rebases on the first's landed head. Plan 37's `G2`–`G5` are the only cards that may reshape the generation-call seam ahead of it; `DP-2` reads `placement.py`, adds pinned-price reporting, and does not change how a destination resolves.
2. `DP-2` is **bound by the F-008 guard**: no ComfyUI class list, class count or engine identity enters `placement.py`. `DP-2`'s pricing/pin metadata is deployment provenance, not placement policy; `CORE_COMFY_CLASSES` provenance (plan 146 `DP-3`) stays in VibeComfy and in host-side `astrid/core/generation/node_approvals.py`.
3. `DP-2` and `DP-3` already own **disjoint files** (`placement.py`/`cli.py` vs `node_packs/*`/`node_approvals.py`), so `DP-1 ∥ DP-3` (the brief's Wave-1 pairing) is safe as written; only `DP-2` shares `placement.py` with Plan 37.

**Still open before either card dispatches:** Plan 37 is `paused` with `Scope decision: Pending` and unagreed owner decisions `D1–D9`; `G4`'s `Depends` names **`Plan 32 T6`**, and Plan 32 was rewritten to `R18-0…R18-6/F3/F3.1/R` — reconcile that dependency before dispatch. Both are owner/Lead calls already queued, not this note's to settle.

## Seam 2 — VibeComfy provider/engine seam (Plan 54 ↔ timeline-integration, molten-workspace, Plans 32/34/133)

**Reservation (release 19, hot-path reservations + brief *Other lanes*):** Plan 54/55's resident path **changes VibeComfy** (a contract change and re-pin). One writer per shared function across the engine, provider and manifest seams; agree ownership with the `timeline-integration` and `molten-workspace` lanes and the holders of Plans 32, 34 and 133 **before** a Plan 54 write.

**VibeComfy surfaces Plan 54's cards name (from `plans/54-warm-latency/tasks.md`):**

| Card | VibeComfy surface named |
| --- | --- |
| `SP-3` | resident execution on the machine (no per-job Python/executor start) |
| `SP-9` | workflow-scoped `/object_info` check, keyed by engine identity + requirement digest |
| `SP-11` | submit-first on an attested warm engine — `runtime/execution.py:53-105` |
| `SP-13` | completion by push — `runtime/session.py`, `runtime/client.py` (socket) |
| `SP-24` | typed refusals from ComfyUI validation — `runtime/*` |
| `SP-31` | dynamic `/object_info` template validation |
| `SP-32` | progress/preview events — `runtime/session.py`, `runtime/watchdog.py:308-316` |
| `SP-33` | one digest through the task child (stage/hash once) |
| `SP-37` | no second copy of a managed output (`shutil.copy2` removal) |

**Proposed ownership rule.**
1. `release/19/main` in VibeComfy has **one writer per function**; Plan 54's cards above are a *customer* of the provider/engine seam, not its owner. Agree the seam with the three named lanes/holders first; record the agreement on this lane's board before dispatch.
2. **Branch prerequisite:** VibeComfy `release/19/plan-54` is **not cut** (see correction above). Cut it from the R19 certified base at dispatch; the brief record in #5252 is a destination, not a landing.
3. Plan 54 remains `active` but **write-held** pending the owner's acceptance of the #5153 2×2 ranking and a separate machine/spend go. Plan 55 stays `paused` behind Plan 54's early `SP-0a` shared execution/receipt contract (Move D).

## Agreement asks (cross-lane; route via the Lead)

| Seam | Ask | Addressed to |
| --- | --- | --- |
| `placement.py` | Confirm the `37 → 146 DP-2` single-writer order and the F-008 engine-neutral guard as binding on `DP-2`. | Release 19 Lead (cross-lane) + Plan 146/37 owners |
| VibeComfy engine/provider | Agree one writer per function on `runtime/execution.py`, `runtime/session.py`, `runtime/client.py`, `runtime/watchdog.py`, `node_packs/*` before any Plan 54 write. | `timeline-integration-orchestrator`, `molten-workspace-orchestrator`, holders of Plans 32/34/133 |

## Holds unchanged

Plan 37 `paused` (owner scope + `D1–D9`); Plan 55 `paused`; Plan 132 held under Release 18 frozen custody; Plan 146 `DP-1..3` gated on Plan 133 `M9` on `release/19/main`; Plans 54/80 write-held pending the owner's #5153 ranking acceptance and separate machine/spend go. No product write, machine or spend was made writing this note.
