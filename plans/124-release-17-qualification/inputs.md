# Inputs — Release 17 qualification

[Plan](plan.md) · [Tasks](tasks.md) · [Checks](checks.md)

## Planning evidence

**Scope decision:** Accepted — owner, 2 Dec 2026, requested Release 17 achieve the actual 0.1 dependability milestone and agreed to restore generation reliability, bounded sweep and independent integrated qualification. [Release 17](../../releases/17.md) and [issue audit](../../releases/17/evidence/scoping/2026-12-02-shipping-issue-audit.md) record the scope.

**Prior art:** [Plan 115](../115-release-16-qualification/checks.md), [qualification workstream](../../agent/shared/workstreams/release-qualification.md) and [qualification template](../../templates/project/qualification/template.toml).

**Approach:** Reuse the installed proof and by-ID regression comparison; name supported OS/installation/engine routes before freeze, record failures and unqualified routes explicitly, require correct end-to-end output and recovery. No extra product lane, no parallel harness where an existing one works.

**Challenge:** Not needed — the owner-approved recommendation identified a gap in real generation qualification, whole-product proof and task recovery; individual current failure causes require reproduction on the installed base before edits. Independent Qualifier assesses the integrated candidate.

**Proof and limits:** No product proof has run for this plan; no final Release 16 baseline yet. Budget $0; no live GPU or paid runs. Use CPU, fixtures, code paths and prior recorded evidence; mark live-only proof unqualified-live, without blocking completion. Use the existing check/receipt format and separate owner decisions for support reductions.

**Review rounds:** Reuse existing qualification workstream; independent review for any new harness unit per the workstream, scoped before dispatch; no new product review budget granted.


**Run start:** Pending — no run authorized. Next: Lead records the exact source, accountable Qualifier session, board, route bindings, authority, check-ins and allowed proof venues at launch after Release 16 Final and owner go.

## Owner decisions

- **D1:** Release 17 is the intended 0.1 milestone. Retain six implementation projects in two product lanes and independent qualification; no new lane launch before Release 16 completion and owner go.
- **Support matrix — Lead decision under owner's delegation (owner, 2 Dec 2026, [Lead session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)):** “I don't know what it means by support matrix, but I trust your call”. Required means proof is required, not that proof has passed. No new capability is advertised; a support reduction still requires owner approval.

| Route | Status: qualified-required / existing-must-not-regress / unqualified-marked | Evidence source | Notes |
| --- | --- | --- | --- |
| Linux standard, Windows 11 direct, Apple Silicon macOS direct install; update, forced rollback, re-update, repair and removal | qualified-required | [09 plan](../09-install-and-update-confidence/plan.md); [124 checks Q3](checks.md) | Preserve lived-in state and refusal witnesses; native proof. Exact Linux distro and macOS version not established. |
| Linux CPU and existing compatible ComfyUI; default H3/NKD and existing generation workflows | qualified-required | [R16 qualification](../115-release-16-qualification/checks.md); [124 Q2/Q4](checks.md) | Prove actual output and no-usable-target/refusal; CPU does not prove GPU. |
| Windows/Linux NVIDIA RTX 20/30/40/50; existing Apple Silicon MPS | proof-only; unqualified-live | [R17 generation ruling](../../releases/17.md#rulings); [94 plan](../94-dependable-environment-setup-and-recovery/plan.md); [124 matrix](checks.md#claims-and-support-matrix) | Record all eight NVIDIA live cells NOT RUN; use code-path, CPU, fixture and prior recorded evidence; MPS is existing compatible environment, no managed Mac provisioning claim. |
| Existing ComfyUI Desktop, Portable, Git and Pinokio environments; managed Windows/Linux setup | qualified-required | [R16](../../releases/16.md); [94 plan](../94-dependable-environment-setup-and-recovery/plan.md); [124 matrix](checks.md#claims-and-support-matrix) | Prove applicable existing and no-target journeys; select one Windows managed route, not both. |
| Genuine Pinokio hosted/fully-local and other existing supported install/update routes | existing-must-not-regress | [R17 cut](../../releases/17.md#cut-line); [09 inputs](../09-install-and-update-confidence/inputs.md) | Verify existing behavior; full Pinokio and uncommon update qualification deferred. Mark any unproved path unqualified; no silent withdrawal. |
| RunPod and available paid routes | existing-must-not-regress | [124 Q9](checks.md); [R17 generation ruling](../../releases/17.md#rulings) | RunPod remains experimental; consent, cost, expiry and cleanup safety required; no-spend negatives and code-path proof only; no paid runs. |
| Other OS/versions, GPU vendors, hardware/workflow combinations and new OpenShell | unqualified-marked | [09 plan](../09-install-and-update-confidence/plan.md); [124 Q8](checks.md); [94 evidence](../94-dependable-environment-setup-and-recovery/evidence/release-16-scoping/SC-94.md) | No blanket VRAM floor is established; memory depends on workflow. Do not advertise unproved combinations or infer a support withdrawal. |

**Machines and budget:** Owner, 3 Dec 2026: $0; GPU machines and paid venues are not used. Use no-spend CPU, fixture, code-path and prior recorded evidence; live-GPU qualification is not done in Release 17 and is unqualified-live, without blocking completion. Other native machines require applicable authority. Support exclusions require owner agreement ([source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

- **D2 — Six-project cut (owner, 2 Dec 2026):** qualification remains independent; retain the six implementation projects only. No new OpenShell or extended in-place/command surface promised. The delegated matrix above does not silently withdraw existing support, and no broken advertised path ships without a disposition. Reuse the R16 publisher and prior journey witnesses; missing prerequisites are reported for a bounded owner decision.

## Source identities

At launch record Release 16 served manifest and exact repository SHAs, all candidate SHAs, previous-release by-ID baselines and machine details. No release branch has been cut by this scope change.

## References

[Release 17](../../releases/17.md) · [Plan 115](../115-release-16-qualification/plan.md) · [Plan 94](../94-dependable-environment-setup-and-recovery/plan.md) · [Plan 122](../122-release-17-friction-sweep/plan.md).
