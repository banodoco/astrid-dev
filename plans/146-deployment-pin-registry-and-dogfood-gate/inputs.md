# Inputs — Deployment Pin Registry, Core Class Provenance & Cold-Start Dogfood Gate

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — Owner placed Plan 146 (`DP-1`..`DP-4`, split out from Release 18 folded rows Plan 133 `M9` [#5091](https://github.com/banodoco/astrid-dev/pull/5091), Plan 135 `I31` [#5092](https://github.com/banodoco/astrid-dev/pull/5092), and Plan 142 `PK-11` [#5093](https://github.com/banodoco/astrid-dev/pull/5093)) in [Release 19](../../releases/19.md) on 19 Dec 2026.

**Prior art:** Inspected [Plan 133](../133-modal-execution/plan.md) (`modal_worker.py`, `baked_preparation.py`, `M7a`/`M9`), [Plan 90](../90-workflow-setup-exact-plan/plan.md) (`generate requirements --apply DIGEST`), [Plan 68](../68-h3-guides-and-stills/plan.md) (`Status: done`, `vibecomfy/node_packs/_install.py`, `comfy_core@cpu-runtime.json`), [Plan 25](../25-cloud-assist-v1/plan.md) (`resolve_runtime_data_root()`), [Plan 37](../37-generate-time-destination/plan.md) (`placement.py` coordination in Release 19), [Plan 135](../135-release-18-friction-sweep/plan.md) (`I3`/`I31`), and [Plan 142](../142-pack-relationships/plan.md) (`PK-1`/`PK-11`). Reuse Plan 133's `object_info_sha256` binding, Plan 90's exact-plan verb, and Plan 25's runtime-data-root layout; do not build parallel schemes or touch folded Release 18 seams.

**Approach:** Four-card focused plan (`DP-1`..`DP-4`, 4 engineering days) targeting [Release 19](../../releases/19.md), gated on Plan 133 `M7a` + `M9`, [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830), and [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241). Rejected (1) a 6-track Release 18 mega-plan (collides with live Plan 133/135 writers), (2) host-only pin checking without worker-side manifest/seal/GPU self-assertion (`F5` TOCTOU race), and (3) blindly exporting all 959 snapshot classes into `CORE_COMFY_CLASSES` (would launder 291 `comfy_api_nodes.*` partner API nodes past consent/spend gates, `F6`).

**Challenge:** Reviewed — Independent Claude Opus 5.5 sense-check completed across 5 rounds: R1–R4 `HOLD` (`evidence/sense-check-opus-r{1..4}.md`) closed all blocking findings; **R5 `ACCEPT`** recorded in [evidence/sense-check-opus-r5.md](./evidence/sense-check-opus-r5.md) (with non-blocking R5 #2, #4, #5, #6 cleanups applied).

**Proof and limits:** Offline CPU proof is required for completion: (1) interleaving redeploy-race test proving worker-side refusal on manifest SHA, `object_info_sha256`, or runtime-detected GPU mismatch (honest limit: refusal stops silent execution; container startup time remains billable), (2) multi-overlay switching + `max(pinned, reference)` budget-cap enforcement + missing-reference fail-closed, (3) exact 668-class core / 291-class spend-bearing split verified against committed class-level upstream manifest at `Comfy-Org/ComfyUI@6bfaacc67c2103481e5f0c84d75257cd0581d86a` + host-side `node_approvals.py` pre-dispatch refusal, and (4) cold-start `then_argv` traversal including `cpu_import_failed` recovery. Live Modal GPU execution and live fresh-agent timing (`<1 s`) stay in Release 19 Qualification.

**Review rounds:** Two review stops: `RS1` (1 round, Route `S`) covering all three `X`-route spend/consent boundary cards (`DP-1`, `DP-2`, `DP-3`, including capture-script reproducibility), plus final `R` (1 round, Route `S`) after `DP-4`. Pending owner confirmation at Release 19 scoping.

**Run start:** Lane [generation-speed](../../releases/19/briefs/generation-speed.md): the brief records the owner's go, authority and limits. Owner go recorded 20 Dec 2026 (early-start parallel with Release 18); DP-1..3 wait on Plan 133's M9 on `release/19/main` and Plan 37's `placement.py` ownership. **Check-ins:** every 15 minutes with the shared parent. Stop on pause or closure.

**Readiness:** 2026-12-20 — [x] no Pending markers; [x] accepted scope and sourced prior art; [x] approach, challenge and completion evidence; [x] agreed review budget and zero-used review rows; [x] task inventory and focused proofs; [x] Run start or Accountable; sources sha256:452823f31be0fcedaf7af9304ff9f5d9a081c4ca8855f2ed34d4e5bbbb269f13
## Owner decisions

- **Release 19 placement (`D1`, owner, 19 Dec 2026):** Included in [Release 19](../../releases/19.md) alongside [Plan 37](../37-generate-time-destination/plan.md). Coordinate `astrid/core/generation/placement.py` file reservation between `DP-2` and Plan 37 before Release 19 dispatch.

## Verified Snapshot & Upstream Origin Provenance (Opus R2 #1 / R3 #1 / R4 #1)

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

## Referrals — Minkhole R18 battle-test (20 Dec 2026)

The R18 end-to-end battle-test filed [astrid-dev#5291](https://github.com/banodoco/astrid-dev/issues/5291) as **proposed scope** for Plan 146, from the [battle-test evidence](../../releases/18/evidence/minkhole-battle-test-2026-12-20.md). It adds four items on top of `DP-1`/`DP-2`: raw ComfyUI workflow metadata resolution (`F12/B4/B11` — resolve via trusted template metadata, or explicitly refuse as unresolved; **never** infer hashes from filenames), VibeComfy `modal_worker.py`↔`recipe.linux-cu130.json` pin parity with automatic re-pin (`F14/B7`), the `hunyuan_foley/` `MODEL_ROOTS` entry (`F15b/B6`), and the shared-recipe ComfyUI `>=0.49` engine lifecycle plus pre-spend `/object_info` gate (`F17/B5`). `F10` (the release-grade pin registry / `cloud_tools pin` verb) keeps its existing home here.

**Proposed scope, not yet authorized.** Intake requires triage/manager acceptance; the rows do not start until the owner's Release 19 go.

**One-way R18 → R19 forward join.** Plan 146 is gated behind an explicit **one-way** forward merge `release/18/main → release/19/main` that **records the consumed SHAs** before any dependent `146` row begins: (1) land Plan 133 `M7a`/`M9` on `release/18/main` once `R209(5)` clears; (2) verify [astrid-agent#830](https://github.com/banodoco/astrid-agent/pull/830) and [VibeComfy#241](https://github.com/banodoco/VibeComfy/pull/241) are included; (3) forward-merge and record the SHAs — no direct plan-branch pickup, no reverse merge. Plan 146 remains the **sole** owner of the deployment pin registry; R18 (`32`/`133`/`34`) provides only the common request/refusal path, the offline Modal integration and the authorized live H3 proof. Preserve the `37 → 146 DP-2` reservation on `placement.py` only.
