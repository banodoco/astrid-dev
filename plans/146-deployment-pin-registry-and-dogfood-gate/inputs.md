# Inputs — Deployment Pin Registry, Core Class Provenance & Cold-Start Dogfood Gate

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Proposed split following [Opus 5.5 R1 sense-check](evidence/sense-check-opus-r1.md) and owner request (19 Dec 2026) to add folded rows to existing Release 18 plans and author the remaining unowned work as a new plan: [Plan 133 `M9`](../133-modal-execution/tasks.md) ([#5091](https://github.com/banodoco/astrid-dev/pull/5091)), [Plan 135 `I31`](../135-release-18-friction-sweep/items.md) ([#5092](https://github.com/banodoco/astrid-dev/pull/5092)), and [Plan 142 `PK-11`](../142-pack-relationships/tasks.md) ([#5093](https://github.com/banodoco/astrid-dev/pull/5093)). Remaining four unowned cards (`DP-1`..`DP-4`) live here for Release 19 placement.

**Challenge:** Independent Claude Opus 5.5 sense-check completed across 5 rounds: R1–R4 `HOLD` (`evidence/sense-check-opus-r{1..4}.md`) closed all blocking findings; **R5 `ACCEPT`** recorded in [evidence/sense-check-opus-r5.md](evidence/sense-check-opus-r5.md) (with non-blocking R5 #2, #4, #5, #6 cleanups applied).

**Owner decision still open (for Release 19 scoping):** Confirm placement of Plan 146 in [Release 19](../../releases/19.md) (Draft) alongside [Plan 37](../37-generate-time-destination/plan.md) when Release 19 is scoped, and check `astrid/core/generation/placement.py` reservation against Plan 37 before dispatch. This plan makes no edit to `releases/19.md`'s `## Included plans`.

## Verified Snapshot & Upstream Origin Provenance (Opus R2 #1 / R3 #1)

Inspected directly on 19 Dec 2026:

- **Snapshot file:** `banodoco/VibeComfy` `vibecomfy/porting/cache/object_info/comfy_core@cpu-runtime.json`
  - **SHA-256:** `db79f6bda81927f696aed8a941b81a4b243a52111d9605e5267099a112091ada` (959 total entries)
- **Pinned upstream ComfyUI commit:** [`Comfy-Org/ComfyUI@6bfaacc67c2103481e5f0c84d75257cd0581d86a`](https://github.com/Comfy-Org/ComfyUI/commit/6bfaacc67c2103481e5f0c84d75257cd0581d86a) (2026-09-19, `feat: Qwen-image 2.1 support (CORE-423) (#16400)`)
- **Class-level upstream verification command & output (full 40-hex SHA):**
  - `gh api "repos/Comfy-Org/ComfyUI/contents/comfy_extras/nodes_minimax_h3.py?ref=6bfaacc67c2103481e5f0c84d75257cd0581d86a" --jq '.content' | base64 -d | grep -n -E "MiniMaxH3FunControlNetApply|node_id"`
  - File: [`comfy_extras/nodes_minimax_h3.py`](https://github.com/Comfy-Org/ComfyUI/blob/6bfaacc67c2103481e5f0c84d75257cd0581d86a/comfy_extras/nodes_minimax_h3.py) · blob SHA `1baa33cb36d4502f3e35afcc7db02e5abae4bee1` · `30524` bytes.
  - Matches: line 573 `class MiniMaxH3FunControlNetApply(io.ComfyNode):`, line 577 `node_id="MiniMaxH3FunControlNetApply",`, line 626 `MiniMaxH3FunControlNetApply,` (exported).

| `python_module` prefix | Class count | Disposition in `DP-3` | Verified examples |
| --- | ---: | --- | --- |
| `nodes` | 65 | Admitted to `CORE_COMFY_CLASSES` (must resolve at class granularity in ComfyUI `6bfaacc67c2103481e5f0c84d75257cd0581d86a` tree) | `KSampler`, `LoadImage` |
| `comfy_extras.*` | 603 | Admitted to `CORE_COMFY_CLASSES` (must resolve at class granularity in ComfyUI `6bfaacc67c2103481e5f0c84d75257cd0581d86a` tree) | `MiniMaxH3FunControlNetApply` (`comfy_extras/nodes_minimax_h3.py` @ `1baa33cb`), `ModelPatchLoader` (`comfy_extras/nodes_model_patch.py`), `BasicGuider` (`comfy_extras/nodes_custom_sampler.py`) |
| `comfy_api_nodes.*` | 291 | **Excluded** from `CORE_COMFY_CLASSES`; emitted to `SPEND_BEARING_API_CLASSES` | Partner/remote API nodes; refused host-side before Modal dispatch |
| Anything else (including `custom_nodes.*`, empty, `.`) | 0 | **Hard generator failure** | Prevents custom-node laundering into core |
## Prior art

- **Plan 133 (`133-modal-execution`)** — Owns Modal worker packaging (`M7`, `M7a`), paid commitment / `PaidCallApproval` integration (`M3`), and build-time `/object_info` sealing + `object_info_sha256` binding into `paid_request_sha256` (`M9`, [#5091](https://github.com/banodoco/astrid-dev/pull/5091)). `DP-1` consumes `M9`'s binding without re-editing `M9`'s seam.
- **Plan 90 (`90-workflow-setup-exact-plan`)** — Owns `astrid generate requirements` and its `--apply DIGEST` flow. Reuse its exact-plan surface; `DP-4` adds no new `generate` verb (`F11`).
- **Plan 68 (`68-h3-guides-and-stills`, `Status: done`)** — Previously edited `vibecomfy/node_packs/_install.py` and `vibecomfy/porting/cache/object_info/provenance.json` (`comfy_core@cpu-runtime.json`, locked at ComfyUI `6bfaacc6`). Because Plan 68 is finished, `DP-3` owns the consent-safe generation follow-up directly.
- **Plan 25 (`25-cloud-assist-v1`)** — Owns host-owned attempt storage under `resolve_runtime_data_root()`. `DP-1` follows the same runtime-data-root layout (`resolve_runtime_data_root() / "deployments"`) while treating pinned prices as untrusted against `deployment_pricing()`.
- **Plan 37 (`37-generate-time-destination`)** — Scheduled in Draft Release 19; may also touch `astrid/core/generation/placement.py` alongside `DP-2`. Coordinate file reservation before Release 19 dispatch.
- **Plan 135 (`135-release-18-friction-sweep`) & Plan 142 (`142-pack-relationships`)** — Own Runtime `_legacy_collision` / `bootstrap.py` (`I3` + `I31`) and read-only pack/node discovery (`PK-1`/`PK-5` + `PK-11`) respectively. Excluded from Plan 146 to prevent parallel writers.

## Approach

- **Chosen:** Four-card focused plan (`DP-1`..`DP-4`, 4 engineering days) targeting Release 19, gated on Plan 133 `M7a` + `M9`, `astrid-agent#830`, and `VibeComfy#241`, with worker-side manifest/seal verification (`F5`), budget caps on `max(pinned, reference)` (`F9`), strict 668-class `nodes`/`comfy_extras.*` filtering + 291-class `SPEND_BEARING_API_CLASSES` refusal (`F6`), `RS1` covering `DP-1`+`DP-2`+`DP-3` (`F15`), and a pure `then_argv` contract test without an extra `generate plan` verb (`F11`).
- **Rejected alternative 1 (6-track monolithic Release 18 plan):** Rejected after R1 Opus sense-check (`F2`) because Plans 133 and 135 are actively merging PRs on `modal_worker.py` and `bootstrap.py`, risking merge conflicts and Release 18's cut.
- **Rejected alternative 2 (host-only pin check without worker self-assertion):** Rejected under `F5` because Modal dispatches by app/function name, leaving a concrete TOCTOU window if `cloud_tools deploy` runs concurrently.
- **Rejected alternative 3 (blindly exporting all 959 classes from `comfy_core@cpu-runtime.json`):** Rejected under `F6` because 291 `comfy_api_nodes.*` classes would bypass code consent and spend gating.

## Source identities

Verified on 19 Dec 2026:

| Repository | Branch / Ref | Notes |
| --- | --- | --- |
| `banodoco/astrid-dev` | `main` (`2eb83317`) | Includes `#5083` (`releases/18.md` contribution record); pending auto-merge PRs `#5091` (Plan 133 `M9`), `#5092` (Plan 135 `I31`), `#5093` (Plan 142 `PK-11`). |
| `banodoco/astrid-agent` | `release/18/plan-133` (`038cbf6a4`, post-M7a `#834`) & contribution PR `#830` | `astrid/packs/cloud_tools/extensions/generation.machine/machine.py` (`DEPLOYMENT` lines 67–82, `check_graph_image_id`, `paid_request_sha256`), `astrid/packs/cloud_tools/transport.py`, `astrid/packs/cloud_tools/modal_worker.py`, `astrid/core/generation/baked_preparation.py`, `astrid/core/generation/placement.py`. |
| `banodoco/VibeComfy` | `main` (`20a90665`) & contribution PR `#241` | `vibecomfy/node_packs/_install.py` (`CORE_COMFY_CLASSES` lines 48–129), `vibecomfy/porting/cache/object_info/comfy_core@cpu-runtime.json` (959 classes: 65 `nodes`, 603 `comfy_extras.*`, 291 `comfy_api_nodes.*`). |

## References

- Dogfooding evidence & contribution umbrella: [banodoco/astrid-dev#5082](https://github.com/banodoco/astrid-dev/issues/5082)
- Release 18 Lead board notice: [banodoco/astrid-dev#4341](https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7858389702)
- Folded Release 18 planning PRs: [#5091](https://github.com/banodoco/astrid-dev/pull/5091) (Plan 133 `M9`), [#5092](https://github.com/banodoco/astrid-dev/pull/5092) (Plan 135 `I31`), [#5093](https://github.com/banodoco/astrid-dev/pull/5093) (Plan 142 `PK-11`)
- Independent sense-check reports: [R1 (HOLD)](evidence/sense-check-opus-r1.md) · [R2 (HOLD)](evidence/sense-check-opus-r2.md) · [R3 (HOLD)](evidence/sense-check-opus-r3.md) · [R4 (HOLD)](evidence/sense-check-opus-r4.md) · [R5 (ACCEPT)](evidence/sense-check-opus-r5.md)
