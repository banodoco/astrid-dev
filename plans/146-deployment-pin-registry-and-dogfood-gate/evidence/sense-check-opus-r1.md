# `astrid-dev-sense-check`: Plan 146 (draft)

## Verdict: **HOLD**

Four findings block this plan: F3, F5, F6 and F8. The direction is sound: dogfood friction is turned into first-class CLI surfaces. But two custody chains can be broken with concrete interleavings, and the plan duplicates seams already owned by Plans 133, 135, 68 and 90.

---

## 1. Necessity & Ownership

**D1 ruling: Option B, modified.** Plan 146 should shrink to the work no existing plan owns.

| Card | Ruling |
| --- | --- |
| DW-1 | Fold into Plan 133 as an M3/M7a row. Plan 54 SP-9 consumes it. |
| DW-2, DW-3 | Fold into Plan 135 I3. Its `release/17/service-data-root-guard` branch already edits the same `_legacy_collision` and bootstrap code. Two plans editing one guard means merge conflicts. |
| DW-4 | Becomes a VibeComfy issue under Plan 68 CC-4.1 follow-up, with a consent review (F6). |
| DW-7 | Fold into Plan 142 PK-1/PK-5, the read-only discovery work. |
| DW-8 orchestrator | Delete (F11). |
| DW-8 cold-start contract test | Keep in Plan 146. |
| DW-5, DW-6 | Keep in Plan 146. Add a worker-side identity assertion (F5). |

The result is a 3-card Plan 146 (registry, pin command, cold-start contract) that waits on Plan 133.

## 2–7. Findings

**F1 — D1's default hands the owner's decision to the reviewer, and claims a review that had not happened.**
- **What:** `inputs.md` D1 says: "Default if unchosen… follow Claude Opus 5.5's recommendation." The Challenge line is also marked "Reviewed" while citing this report.
- **Impact:** Owner authority is silently delegated to a reviewer. The record is circular.
- **Fix:**
  - Remove the default.
  - Set Challenge to "Pending" until the owner records D1.
  - Align the fold list: `inputs.md` names 133/135/68/90, while `plan.md` names 133/135/90.
- **Blocking: no**

**F2 — Ownership overlap with existing plans (see §1).**
- **What:** DW-1, DW-2, DW-3, DW-4, DW-7 and DW-8 duplicate owned seams. The repo's own `OverlapAndPriorArtScout` recommended against a mega-plan.
- **Impact:** Parallel edits to Plan 133 M3 and Plan 135 I3 code paths. Ownership becomes ambiguous.
- **Fix:** Apply the D1 ruling above.
- **Blocking: no.** This is a scope decision, but it should be resolved before the plan is marked ready.

**F3 — DW-1: the sealed `/object_info` is captured without models, so the parity test cannot pass, or the seal stops checking model names.**
- **What:** `/object_info` includes the model filenames available to loaders (e.g. `ckpt_name`, `lora_name`). At image-build time the Modal Volume is not mounted, so those lists are empty or stale. The plan says "keep dynamic Volume model inventory separate" but never says how.
- **Failure case:** Live preflight lists `wan2.2_fun_control.safetensors`; the sealed copy lists `[]`. Either:
  - sealed validation wrongly refuses the Mozart graph, or
  - model-name validation is quietly dropped, letting a paid GPU call start and then fail on a missing model.
- **Fix:**
  - Normalize all model-filename lists to a placeholder when sealing.
  - Have `check_job` validate model names separately against the CPU `sync_models` SHA-256 inventory.
  - Define parity as live equal to sealed plus inventory, and add a fixture for exactly this case.
- **Blocking: yes**

**F4 — DW-1: the seal is not bound into the paid commitment.**
- **What:** `object_info_sha256` lands in `baked-engine.json`. The draft never states that the paid commitment hash (`build_commitment`, inside `paid_request_sha256`) includes it.
- **Impact:** A rebuilt image with different custom-node imports could reuse an approval.
- **Fix:** In DW-1 or DW-5, require `object_info_sha256` inside the build identity and `build_commitment`. This is also the only real reason DW-5 depends on DW-1, so state it.
- **Blocking: no.** It folds into F5.

**F5 — DW-5: checking the pin before dispatch cannot guarantee which image Modal actually runs.**
- **What:** Modal is called by app/function name, not by `image_id`. Consider this sequence:
  1. Approval binds `image_id=A`.
  2. Revalidation passes.
  3. The operator or an agent runs `cloud_tools deploy`, which redeploys the same app name with image B.
  4. The call executes on image B.
- **Impact:** A paid GPU job runs on an unapproved image, with a mismatched seal and pricing.
- **Fix:**
  - The worker must refuse before any GPU work unless its own baked manifest SHA and `image_id` match the commitment passed in the payload.
  - Alternatively, dispatch must target an immutable deployment version.
  - Add an interleaving test for the redeploy race.
- **Blocking: yes**

**F6 — DW-4: expanding `CORE_COMFY_CLASSES` from ~90 to 959 widens which nodes skip code consent and spend checks.**
- **What:** Membership in `CORE_COMFY_CLASSES` skips code consent. The 959-class set is likely to include `comfy_api_nodes` (partner/paid API nodes). If the snapshot environment had any custom node installed, those classes would also be laundered into "core."
- **Impact:** Code from outside core ComfyUI could skip consent, and paid API nodes could bypass spend gating. That violates "diagnostics never become permission to spend."
- **Fix:**
  - Generate the set only from classes whose `python_module` is in `{nodes, comfy_extras.*}`.
  - Classify API nodes separately, as spend-bearing.
  - Assert the snapshot contains zero custom nodes.
  - Change the route to X and add DW-4 to RS1's scope.
- **Blocking: yes**

**F7 — DW-4: "no cross-repo coupling" has no engine authority behind it.**
- **What:** The 6bfaacc6 snapshot pin is said to match RunPod's `pins.json`. The Modal baked engine revision is never tied to it.
- **Impact:** VibeComfy's core set and the engine Modal actually runs can drift apart.
- **Fix:** The provenance contract must declare the engine revision. DW-1's sealed `/object_info` stays the runtime authority, and DW-4's set is advisory only.
- **Blocking: no**

**F8 — DW-2/DW-3: `workspace create` bypasses the legacy guard, so the narrowed exemption becomes an adoption path.**
- **What:** The scout notes that `workspace create` never calls `_legacy_collision`. DW-3 writes a source-profile pointing at arbitrary paths.
- **Failure case:**
  1. Isolated data-root and realm-root pass DW-2's disjointness check.
  2. `init-dev` writes a profile pointing at `~/Astrid/projects/foo`.
  3. `workspace create` and `up` then operate on legacy user data.
- **Additional gaps:**
  - The guard does not check symlinks created after the check passes.
  - It does not require both roots to be explicitly passed, as opposed to one defaulted.
- **Fix:**
  - Route `workspace create` and `init-dev` paths through `_legacy_collision`.
  - Require both roots to be explicit flags.
  - Re-check containment at `up`.
  - Add a DW-3→DW-2 dependency, since DW-3's proof (`workspace create` plus `up`) needs DW-2.
- **Blocking: yes**

**F9 — DW-5/DW-6: an "operator-only" pin is just another agent-runnable CLI.**
- **What:** The `deployments/` directory sits under a runtime data root the agent process can write. `cloud_tools pin` sets the price card.
- **Impact:** An agent can pin itself a lower price to fit under a budget cap. This contradicts the deferral of "agent-callable spend-approval commands."
- **Fix:** Either of these works:
  - Pin records start unapproved until confirmed through the same operator channel as `PaidCallApproval`.
  - The approval surface displays the pinned price and source verbatim. Test this.
- **Blocking: no,** provided the approval surface already shows the price. Otherwise yes.

**F10 — DW-7: the HF tree API is not SHA-256 verification.**
- **What:** The tree API returns an LFS `oid` (sha256) only for LFS files. Non-LFS files get a git blob SHA-1. Either way it is the remote's claim.
- **Impact:** "Exact SHA-256 verification" in the proof is false assurance.
- **Fix:** Label the output "unverified remote digest." Verification happens in `sync_models`. Refuse non-LFS entries.
- **Blocking: no**

**F11 — DW-8: `generate plan` is a fifth generate command that duplicates Plan 90.**
- **What:** Plan 90 owns the exact-plan producer behind `generate requirements` (the `--apply DIGEST` flow). The cold-start contract test is the valuable part of DW-8.
- **Impact:** Another command for weak agents to learn, overlapping Plan 90's surface.
- **Fix:**
  - Delete the orchestrator.
  - Make each existing command emit a correct next-step `then_argv`.
  - Keep the contract test, which walks those `then_argv` steps through to the quote stop.
- **Blocking: no**

**F12 — Sequencing contradictions.**
- **What:**
  - `plan.md` says Phase 2 (DW-7) gates on RS1, but the task table has DW-7 depending only on DW-4, and the critical-path line lists it as parallel.
  - Tracks 2 and 3 "wait on #5082," but DW-2/DW-3 (Runtime) do not depend on it.
  - "Waiting on Plan 32" has no stated reason.
  - Estimate 8 across three repos plus reviews looks under-sized.
- **Impact:** A manager cannot dispatch cards unambiguously.
- **Fix:** Pick one gate for DW-7, drop the false waits, justify or remove Plan 32, and re-estimate after the D1 shrink (about 3).
- **Blocking: no**

**F13 — Completion mixes offline proofs with live claims.**
- **What:** Completion items 1 (`<1s`) and 5 (agent reaches a priced quote) are listed as completion proofs. The task cards mark the same items as "claims left."
- **Impact:** Unclear what counts as done.
- **Fix:** Split Completion into "offline proof" and "release-qualification claims."
- **Blocking: no**

**F14 — Experience: weaker agents get no recovery path when a node fails its CPU import.**
- **What:** DW-1 refuses with `cpu_import_failed`, but there is no `fixes[].then_argv` and no remedy. Many video packs import CUDA at module load, so this will be common.
- **Impact:** DeepSeek-class agents dead-end on Mozart-style workflows.
- **Fix:**
  - Require a structured refusal naming the node and pack, the import error class, and a human-boundary `then_argv` (e.g. a GPU-import health check, or an operator override of `optional`).
  - Add this case to the cold-start contract test.
- **Blocking: no**

**F15 — Reviews are placed and scoped wrong.**
- **What:**
  - RS1 covers DW-1
