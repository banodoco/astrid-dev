# `astrid-dev-sense-check` R2: Plan 146 (revised) + folded PRs #5091 / #5092 / #5093

## Verdict: **HOLD**

All four R1 blocking findings are structurally addressed. One new blocking contradiction remains: DP-3's proof may require the very laundering F6 forbids (finding 1). Fixing it is a one-line evidence change. Everything else is non-blocking cleanup.

---

## 1. R1 blocking findings

| R1 | Where closed | Status |
| --- | --- | --- |
| F3 | #5091 M9 | Closed, with a fixture caveat (finding 4) |
| F5 | DP-1 | Closed in design, with an unstated input (finding 2) |
| F6 | DP-3 | Closed in design, contradicted by its own proof (finding 1) |
| F8 | #5092 I31 | Closed |

### Findings

**1. DP-3's proof asserts `MiniMaxH3FunControlNetApply` is core.**
- **What:** DP-3's focused proof requires `CORE_COMFY_CLASSES` to include `MiniMaxH3FunControlNetApply`, next to `ModelPatchLoader` and `BasicGuider`. The name suggests a partner node (MiniMax) or an H3-specific node, possibly the hand-added kind Plan 68 introduced.
- **Impact:** If its `python_module` in `comfy_core@cpu-runtime.json` is not `nodes` or `comfy_extras.*`, there are only two outcomes:
  - the test fails, or
  - the implementer widens the filter, which reopens F6.
- **Fix:**
  - Cite the class's `python_module` from the pinned snapshot in `inputs.md`.
  - If it is not core, move it to the expected-*excluded* list.
  - Define "custom node" for the zero-custom-node assertion concretely (e.g. `python_module` prefixed `custom_nodes.`, or any module outside a declared allowlist).
- **Blocking: yes**

**2. F5: the source of the worker's "running `image_id`" is unspecified.**
- **What:** DP-1 compares the payload's `build_commitment` against three values: the manifest SHA, `object_info_sha256`, and the "running `image_id`." The baked manifest cannot contain its own `image_id`, because that would be circular.
- **Impact:** If the implementer reads `image_id` from the manifest or the payload, the `image_id` leg of the check is vacuous.
- **Fix:** Name the runtime source (a Modal-provided container env var, if available) or explicitly drop the `image_id` leg. Manifest SHA plus `object_info_sha256` (which includes `overlay_code_digest`) is sufficient identity on its own.
- **Also state honestly:** a refusal at worker entry still bills GPU container start time. "Zero silent execution" is the correct claim; "zero spend" is not.
- **Blocking: no**

**3. F8: residual TOCTOU after the re-check at `up`.**
- **What:** #5092 covers explicit flags for both roots, canonical disjointness (resolved paths, ancestor/descendant overlap, symlinks), and routing both `workspace create` and `init-dev` through `_legacy_collision`. A symlink swap after the `up` re-check is still possible.
- **Impact:** Low.
- **Fix:** Note it in I31's out-of-scope line.
- **Blocking: no**

**4. F3: the specific fixture is not confirmed.**
- **What:** The #5091 summary states the parity rule, `live == sealed + inventory`. It does not confirm the R1-requested fixture: live lists `wan2.2_fun_control.safetensors`, sealed lists `[]`.
- **Second gap:** Normalization must be schema-driven (folder-backed COMBO inputs), not a list of input names like `ckpt_name`/`lora_name`. Custom loaders use arbitrary input names. An un-normalized list fails closed, which is safe but would refuse valid graphs.
- **Fix:** Confirm both points in the M9 card.
- **Blocking: no**

## 2. Non-blocking R1 findings

**5. F1 reproduced: the review record is circular again.**
- **What:** `inputs.md` says "All 15 findings resolved in this revision; R2 sense-check recorded in evidence/sense-check-opus-r2.md." That records the outcome of this review before it exists. "Owner-directed split" also has no link to a recorded owner decision.
- **Fix:**
  - Set Challenge to "R2 pending."
  - Link the owner's D1 decision, or call it "proposed."
- **Blocking: no**

**6. F4 is owned twice, contradicting the plan's own Non-goals.**
- **What:** #5091 already seals `object_info_sha256` into `build_commitment` inside `paid_request_sha256`. DP-1 says it will "Bind `{image_id, object_info_sha256, build_identity}` into `build_commitment` (F4)." The Non-goals forbid re-editing M9 seams.
- **Fix:** Reword DP-1 to say it *consumes* M9's binding and *adds only* `image_id` and `build_identity`.
- **Blocking: no**

**7. F9: the verbatim display is weak against an agent-written price.**
- **What:**
  - Displaying the pinned `price_card` and `source` verbatim shows exactly what the agent wrote. `source` is the same agent-writable path, so the operator has nothing to compare against.
  - "Owner-only registry" is inaccurate, because the plan itself says the root is agent-writable.
- **Fix:**
  - Render the pinned price beside the `deployment_pricing()` reference, and flag any divergence.
  - Compute budget-cap checks on `max(pinned, reference)`.
  - Correct the "owner-only" wording.
- **Blocking: no**, because R1 accepted the display option. The stronger fix is still recommended.

**8. F15 is partial: DP-2 is on the spend boundary but outside RS1.**
- **What:** DP-2 is the F9 control (approval surface and price), yet it is Route N and RS1 does not cover it.
- **Fix:** Add DP-2 to RS1's scope and dependencies. Alternatively, make DP-2 Route X.
- **Blocking: no**

**9. F6 follow-through: the spend-bearing set has no consumer.**
- **What:** DP-3 classifies `comfy_api_nodes` as spend-bearing, but no card states what Astrid does with that set.
- **Fix:** State the behavior explicitly, e.g. "`check_job` refuses spend-bearing classes on Modal." Without this, the classification is inert, though it fails closed through the non-core path.
- **Blocking: no**

**10. F12 has a residual gate problem.**
- **What:**
  - `tasks.md` asks the manager to verify the base "includes #5082." #5082 is an issue and cannot be included. The real gates are astrid-agent#830 and VibeComfy#241 being merged.
  - DP-4 likely exercises core classification but does not depend on DP-3.
- **Fix:**
  - Name #830 and #241 as the gates.
  - Add DP-3 as a DP-4 dependency, or state why it is not needed.
- **Blocking: no**

**11. F2, F7, F10, F11, F13 and F14 are cleanly closed.**
- F2: the plan is folded down to 4 cards.
- F7: the engine revision is declared advisory, with M9 as the runtime authority.
- F10: #5093 labels "unverified remote digest" and refuses non-LFS SHA-1 entries.
- F11: `generate plan` is deleted, and Plan 90 stays the sole producer.
- F13: Completion is split into offline proof and release-qualification claims.
- F14: covered by both M9 and DP-4's negative fixture.
- No new custody or consent flaws were found in these, beyond findings 6–8.
- **Blocking: no**

## 3. Release placement

**12. Release 19 is the right placement, conditionally.**
- **Why it fits:**
  - DP-1 hard-depends on M7a and M9.
  - M9 is explicitly non-gating for R18 R, so keeping Plan 146 out of R18 avoids cut-line coupling.
  - Draft R19 alongside Plan 37 is reasonable.
- **Conditions:**
  - DP-2 edits `astrid/core/generation/placement.py`. Plan 37 (generate-time destination) plausibly touches the same placement path. Check Plan 37's file scope, and sequence or merge-coordinate them before dispatch.
  - If M9 slips out of R18, DP-1's gate should read "M9 landed on the R19 base," not `release/18/main`. `plan.md` and `tasks.md` currently disagree on this point.
- **Blocking: no**

---

**To reach ACCEPT:** fix finding 1. Findings 2, 6, 8 and 10 should be fixed in the same pass.
