# R19 source and `placement.py` reconciliation (20 December 2026)

[Plan](../../plan.md) · [Inputs](../../inputs.md) · [Tasks](../../tasks.md)

**Source:** the Release 19 [generation-speed lane brief](../../../../releases/19/briefs/generation-speed.md) and the Release 19 Lead ruling of 20 Dec 2026 09:44Z ([`banodoco/astrid-dev#5142`](https://github.com/banodoco/astrid-dev/issues/5142) comment [7884423647](https://github.com/banodoco/astrid-dev/issues/5142#issuecomment-7884423647), item 2). That ruling calls this "one records-only evidence note", delegated to the lane orchestrator as optional read-only preparation.

**Scope.** Re-anchor two stale citations in this plan against the Release 19 base, and record the exact `astrid/core/generation/placement.py` seam with Plan 146 `DP-2`. **Nothing here changes `Status`, `Scope decision` or `D1–D9`, and nothing here is implemented.**

**Revisions read (read-only):** `banodoco/astrid-agent` `release/19/main` = `895d76957cac23c8628673cfc33094444d6bb571` (20 Dec 2026 00:55Z); `banodoco/astrid-dev` main = `24f6770a`.

## 1. Stale source identities (`cand/29-r12`)

The plan was drafted on 9 Nov 2026 against `cand/29-r12`. That ref is not the Release 19 base, and every line number it cites has since moved.

| Cited in | Citation | Value cited | At R19 base `895d7695` |
| --- | --- | --- | --- |
| [inputs.md](../../inputs.md) Prior art | Agent base | `astrid-agent origin/cand/29-r12 = ff40f2c6…` | not the base; R19 base is `release/19/main = 895d7695…` |
| [inputs.md](../../inputs.md) Source identities | Agent main | `astrid-agent origin/main = a105de3a…` | superseded |
| [plan.md](../../plan.md) | resolution | `astrid/sdk/invocation.py:2449-2540` (`_resolve_generation_variant`) | def at `:2398` |
| [plan.md](../../plan.md) | validation | `astrid/sdk/invocation.py:2543-2562` (`_validate_variant_controls`) | def at `:2492` |
| [inputs.md](../../inputs.md) Prior art | pop of the controls | `astrid/sdk/invocation.py:4508-4526` | pop at `:4787-4794` |
| [inputs.md](../../inputs.md) Prior art | publication effect | `astrid/sdk/invocation.py:2392-2425` | `generation.variant.append` built at `:2364-2373` |
| [plan.md](../../plan.md) | internal project resolver | `astrid/sdk/generation.py:513` (`_resolve_invoke_destination`) | def at `:1112`; called at `:207, :576, :958, :1523, :2017, :2267, :3117` |
| [inputs.md](../../inputs.md) Prior art | workflow/target route | `astrid/sdk/generation.py:1325-1356` builds its own `generation_intent` | that range is now catalog local-image producer selection; the intent path is at `:1898-2026`, `_declared_output_intent` at `:2766` |

**Still true.** Lineage and promotion are still validated and resolved in `astrid/sdk/invocation.py` (`variant_of` + `primary`, the `generation.variant.append` effect, the `primary='promote' requires variant_of` refusal), and the Runtime still settles them with the output landing. The plan's design reads correctly; only its ref and line-number citations need re-anchoring before G1 records a base.

## 2. Removed `Plan 32 T6`

Plan 37's G4 base and dependency both name "Plan 32 T6" ([plan.md](../../plan.md) `:13, :83`; [tasks.md](../../tasks.md) `:16, :30`).

`banodoco/astrid-dev` Plan 32 (`One generation path`) is `Status: active`, owner `portable-generation-orchestrator`, and its current `tasks.md` has **no `T6` card**. Its ids are `R18-0`, `R18-1`, `RS1`, `R18-2`…`R18-6`, `F3`, `R`, `F1475-B`, `F1475-C`, `F1472` (the Release 18 slice). `T6` survives only in Plan 32's git history (`44ee688e` "Plan 32 T6b-5 …", `655ffe69` "Plan 32 S2 …"), i.e. the pre-Release-18 task series.

**Consequence (records-only).** "Plan 32 T6" no longer resolves to a card, so G4's `Depends on` and its base line are unassignable as written. Re-expressing them against Plan 32's current cards is a plan-owner/Lead call at dispatch; no edit is made here beyond this note.

## 3. The `astrid/core/generation/placement.py` seam with Plan 146 `DP-2`

Release 19 reserves the seam once — `generation/placement.py` (`37 → 146 DP-2`), with the **F-008 guard**: the seam stays engine-neutral ([releases/19.md](../../../../releases/19.md), "Hot-path reservations — one writer per seam").

**What is at `placement.py` on the R19 base** (`895d7695`, 28,292 bytes; module docstring "The one placement value a generation carries: where it runs, and how long that stays warm"):

| Symbol | Line | Role |
| --- | ---: | --- |
| `PlacementPolicy` | 43 | validated policy value |
| `Placement` | 88 | the resolved placement value |
| `resolve_placement` | 141 | request → `Placement` |
| `request_from_selector` / `comfy_selector` / `attached_comfy_url` | 174 / 205 / 189 | selector and attached-machine helpers |
| `registered_machine_kinds` | 260 | machine-kind registry |
| `PlacementAdmission` | 276 | admission result |
| `PaidCallApproval` | 319 | the paid-call approval surface |
| `paid_request_sha256` | 403 | approval digest |
| `admit_placement` / `validate_placement` | 486 / 537 | admission and validation |

**Who writes it.**
- **Plan 37**'s recorded file scope ([tasks.md](../../tasks.md) G2–G6) is `astrid/core/generation/destination.py` (new), `astrid/sdk/invocation.py`, `astrid/sdk/generation.py`, `astrid/packs/generation/pack.yaml`, `astrid/core/generation/cli.py`, `astrid/core/generation/delivery.py`. **It does not name `placement.py`**, so on the recorded plan this plan is not a writer of that file and the reservation is defensive.
- **Plan 146 `DP-2`** is the writer: it edits `placement.py`'s approval surface (`PaidCallApproval`, pinned `price_card` vs `deployment_pricing()`, `max(pinned, reference)` budget cap) alongside `astrid/packs/cloud_tools/cli.py` and `docs/SKILL.md`.

**Seam rule to keep at dispatch.** One writer per function. If a future Plan 37 card does touch `placement.py` — e.g. G4's single `generate` and its `placement=` handling — sequence it ahead of `DP-2` (the recorded `37 → 146 DP-2` order) rather than in parallel. The F-008 guard holds either way: no engine class list moves into `placement.py`; Plan 146's ComfyUI `CORE_COMFY_CLASSES` provenance stays in VibeComfy with the host-side `node_approvals.py` refusal path.

## Verification

- `python3 scripts/astrid_dev.py check` passes at this revision (interpreter from the pinned otto env).
- Read-only: no product write, no machine, no spend; no plan status, scope decision or owner decision changed.

Signed: `generation-speed-orchestrator`
