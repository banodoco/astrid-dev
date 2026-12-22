# Tasks — Open H3 control layer

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** OH3-1 through OH3-6, plus RS1 and R. Revised 22 December 2026 against rulings D1–D4 and the four executable contracts. Draft queued for post-Release 18 placement; no card is dispatched or authorized yet, and this draft is sense-checked by GPT-6.3 Astra before the plan PR is opened.

**Critical path:** OH3-1 → RS1 → OH3-2 → OH3-3 → OH3-4 → OH3-5 → OH3-6 → R. RS1 freezes the contract after OH3-1's foundation and disposable fixtures and **before any primitive is installed**, so no wave builds a primitive a later wave forbids. OH3-5 can start on the frozen RS1 contract and joins before OH3-6. The broker's VRAM and latency budget is agreed before OH3-3 is written and may determine the finish.

**Depends on is local only.** Each `Depends on` cell names local task ids (OH3-*, RS1, R). External conditions — a real loader with an approved asset, the merged schema, a separate GPU budget, the Time-Warp and Chunk Plan gates — live in **Scope**, **Progress** and the [sequence section](#sequence-and-gates), never in `Depends on`.

**Test inventory:** Extend the Agent's admission, pack-manifest, provider-snapshot and capability tests under `tests/core/pack/` and `tests/packs/h3_av/`, and add `tests/core/pack/test_admission_enforcement.py`, `tests/core/pack/test_reference_occurrence_registry.py`, `tests/packs/h3_av/test_attention_broker.py`, `tests/core/pack/test_weight_algebra.py` and `tests/core/pack/test_conformance_runner.py`. Reconcile `Steerable-Motion`'s `provider.schema.json`, RAMP subpack tests, the registered rack and the MMH3/TARA fixtures against the chosen bases. The new selectors below are proposed tests. Confirm their homes, client commands and exact authorized worker recipe before dispatch, and re-run the [probe findings](inputs.md#real-code-probe-findings) on the selected revisions first.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| OH3-1 One admission module and observed enforcement | X | — | Dev evidence and the shared admission path. Own **admission consolidation**: retire the duplicate `astrid-agent/packs/h3_av` admission copy into one module, consuming R18's **canonical generated schema** (R18 owns canonical schema generation), with identical fixtures through both paths. Make the bans observed, not claimed: **reject undeclared mutating capabilities at admission**, **isolate raw nodes**, **instrument protected writes during execution**, and retain boundary **core-function identity checks** as a backstop; **structured wildcard overlap** so `double_block/*` conflicts with `double_block/3` and `blocks.3.attn` with `blocks.3.attn.forward`; **patch fire counters**; **explicit wrapper order** replacing alphabetical-by-ID; and `may_skip_inner` so a forecasting wrapper and an every-step consumer refuse. Keep one dependency ledger | `tests/core/pack/test_admission_enforcement.py` shows an empty-footprint self-attestation is caught, **both** a `mutate → restore` transient patch and a persistent mutation are caught, the two wildcard pairs refuse, a rename does not move wrapper order, and a fire counter reports a patch that installed but never ran | [ ] not started; waits on the merged canonical schema |
| OH3-2 Flexible handles, `clip` socket and the reference occurrence registry | X | RS1 | Provider contract and pack fixtures. Admit any host handle valid at that stage and return **several declared slots**, all-or-nothing, with no arbitrary latent outputs. Add `CLIP`, `VAE` and `VIDEO` as read-only sources. Build the **occurrence registry with typed projections** into tokenizer, conditioning, packed layout and host continuation, declaring coordinate system, placement, ordering, token cost and **collision domain** per projection. Prove it with **RefMod + Timed References in one shot**. Then own the **weight algebra**: base-relative additive reduction, compatibility/order, multi-progress effective-tensor checks, exception restoration and `RefMod Step Curve` conditioning evaluation beside scheduled/skipped Dials, consuming R18's proven Turbo+Dials baseline. Add a small **MAINodes Contact Sheet** acceptance fixture. | `tests/core/pack/test_reference_occurrence_registry.py` runs RefMod, Timed References and pinned Motion Context together, then duplicate assets, removal, retry and temporal grouping; asserts nothing is silently truncated and equal timestamps in unrelated domains are not collapsed; and that a multi-output lowering is admitted all-or-nothing; the weight cases `E21`–`E22` and the MAINodes Contact Sheet fixture pass | [ ] |
| RS1 Review the Plan 151 resource contract, at most 1 round | S | OH3-1 | Read-only. Challenge the promoted primitives and their four executable contracts before anything is built on them: broker algebra and its fixed composition order, the VRAM guard and refusal-before-sampling rule, reference identity vs representation, weight algebra vs the conditioning phase, and observed enforcement. Approve or reject the candidate admission surface and the Tier 1 vocabulary, because a late change redoes every consumer and leaks into [149-RS1](../149-composable-signals-and-modulation/tasks.md). **It consumes Plan 149's frozen generic revision and freezes H3 semantics only; it never gates `149-RS1`.** | Walk the [evidence bar](#rs1-evidence-bar) on the candidate revision; record findings as rows `RS1.<n>` before any format is persisted | [ ] rounds used: 0 of 1, pending the owner's review budget |
| OH3-3 Attention broker algebra, VRAM matrix and RAMP migration | X | RS1 | Host broker, backend matrix and RAMP subpack. Fix the composition order — resolve packed-layout selectors, apply hard exclusions preserving masks, sum additive logit biases, apply supported redistributions, refuse competing redistributions on intersecting softmax rows unless jointly defined. Build a **backend capability matrix** per operator combination with compact span representations and **no silent backend downgrade**. Benchmark peak VRAM and step latency against stock H3 and standalone RAMP at representative lengths, with budgets set first; the `E04`–`E07` cases (refuse-before-sampling, no silent downgrade, parity and mask behaviour) run here **at implementation, post-RS1**. Migrate **RAMP onto the public broker and delete its raw `optimized_attention_override` write**, then admit **MMH3 Carry/Phrase Attention** | `tests/packs/h3_av/test_attention_broker.py`: RAMP-standalone parity, overlapping-span fixtures, analytical tiny-tensor tests, a refused competing redistribution, and a combination that refuses **before sampling**; peak VRAM and latency recorded against stock, with the raw RAMP path proven deleted | [ ] needs the VRAM/latency budget and a GPU budget |
| OH3-4 TARA bias and YCNodes Prompt Relay as attention terms | X | OH3-3 | H3 adapter and pack fixtures. Add **TARA-H3's bounded time bias** as an attention term and **YCNodes Prompt Relay** as an attention term that no longer replaces `blocks.N.attn.forward`. Handle TARA's redistribution explicitly; refuse its JEPA guider and universal swap by name, and refuse the tiled sampler. Keep mask-present behaviour explicit, because RAMP stands down whenever a mask is present | `tests/packs/h3_av/test_attention_terms.py` composes TARA's bias and Prompt Relay with RAMP and Carry in one shot, checks order-invariance for the commutative terms, keeps explicit order for the ordered chain, and returns a plain-language refusal for each refused node | [ ] |
| OH3-5 H3 conformance runner, diagnostic observer and `pack from-node` | N | RS1, OH3-4 | Contributor kit and host tooling. Ship the **public conformance runner** with selector-resolution previews, conflict explanations and numerical fixtures **without rendering**; the **diagnostic observer** running stub *and* sampling steps and reporting **declared / observed / unexercised**; **`pack from-node <repo>@<commit> <Class>`** drafting ports, pins and parameters; and the **H3-specific isolation and diagnostics** layered on the **generic `draft` lifecycle owned by Plan 149's `MOD-2b`** — this task ships no second draft mechanism. Every refusal names both conflicting controls and one remedy | `tests/core/pack/test_conformance_runner.py` previews selector resolution and conflicts with no render, shows an observer report naming an unexercised declaration, drafts a manifest from a sample `INPUT_TYPES`, and proves the H3 isolation/diagnostics never promote a generic `draft`; a clean observer run fails to raise trust on its own | [ ] |
| OH3-6 Two-Strangers elegance proof and live GPU qualification | X | OH3-5 | Installed build plus an agreed worker. Two independent outside contributors each write a ~15-line Tier 1 YAML pack without talking to us, and both run in **one shot** with RAMP, Dials and Turbo on a proven base stack. Record zero core edits, no pair-specific code, each control measurably changing the output and zeroing it changing the output back, rename/reorder invariance, and a clear refusal from a deliberately conflicting third pack. Own **live qualification** on the GPU, the only task that does | Evidence bundle links each author's YAML, a base-vs-composed diff proving zero core edits, the measured control deltas, the rename/reorder invariance run, the conflicting-pack refusal, and live receipts showing peak VRAM, step latency and actual evaluation counts against stock and RAMP-standalone | [ ] needs live pins and an approved GPU budget |
| R Integrated review, at most 1 round | S | OH3-6 | Read-only. Review the installed result, failure modes, proof limits and handoff, and check each completion claim against [plan.md](plan.md#completion), including the zero-core-edit Two-Strangers proof and the deletion of RAMP's raw write | Compare the composed shot and observed receipts against the completion criteria; route unresolved findings as `R1.<n>` before closing | rounds used: 0 of 1, pending the owner's review budget |

### Route rationale

Per [assess-task-difficulty](../../agent/shared/workstreams/assess-task-difficulty.md) and the [run contract](../../agent/shared/run-contract.md#routing-and-bindings):

- **N (default):** OH3-5 — mostly plumbing against the frozen RS1 contract: runner, observer, `from-node` manifest drafting and the isolated `draft` tier.
- **X (coupled / subtle interactions):** OH3-1 (observed enforcement and structured overlap), OH3-2 (identity vs representation across three mechanisms), OH3-3 (the genuinely hard broker and VRAM guard), OH3-4 (redistribution semantics and dropping a core-patch mechanism), and OH3-6 (cross-repo end-to-end proof on an installed build).
- **S (independent review):** RS1 and R only.

### Sequence and gates

**Wave 0 — sense-check.** GPT-6.3 Astra reviews this draft before the plan PR is opened on `banodoco/astrid-dev`. Only after that ruling is the manifest locked in.

**Wave 1 — trustworthy foundation (pre-RS1).** OH3-1 lands first, because the bans are currently self-attested and an empty footprint was admitted. It ships the single admission module, observed enforcement and the **disposable CPU contract fixtures** that carry the attention-algebra and reference-projection contract; nothing installed is built here.

**Wave 2 — RS1.** The RS1 row freezes the contract, consuming Plan 149's frozen generic revision. No primitive is installed before it accepts, and the pre-RS1 fixtures are disposable, so **no wave builds a primitive a later wave forbids**.

**Wave 3 — installed primitives (post-RS1).** OH3-2 installs the projections and the weight algebra, then OH3-3 admits RAMP and Carry through the broker (`E04`–`E07` runtime/parity/deletion), then OH3-4 adds TARA's bias and Prompt Relay. Test RAMP alone against its R18 behaviour before combining anything.

**Wave 4 — contributor kit.** OH3-5 ships the H3 conformance runner, the observer, `pack from-node` and the H3 isolation/diagnostics (`E23`).

**Wave 5 — proof.** OH3-6 runs the Two-Strangers elegance proof and live GPU qualification.

**Broker fallback.** If a shared kernel clearly costs quality or speed, the host still owns the slot; it then admits only proven combinations and refuses the rest. The open question is how much the broker can sum, not whether the slot needs an owner.

### Post-v1 decision gates

These are **explicit separate decisions**, not silent omissions, and each is decided only after the broker works:

| Gate | Joins | Must first solve |
| --- | --- | --- |
| **Chunk plan** | [Plan 107 windows](../107-h3-passes/tasks.md) | One plan per shot, pack-supplied per-chunk values, computed `length` and `time_map`, and host-owned overlap and carry. |
| **Time-warp** | MAINodes Time-Warp and TARA's shared clock | Decode, retakes and repeated frames, plus an inverse map for decode; one warp per pass, exclusive, composing as functions. |
| **Resolution plan** | SelfLift-Avatar | Only if demand is proven; a whole-sampler replacement stays refused until then. |
| **Engine speed** | Spectrum | An engine setting that knows what is stacked, rather than a steering pack that skips steps other packs rely on. |

### RS1 evidence bar

The review requires each case to be reproduced **on the candidate revision** before the admission surface and Tier 1 vocabulary are frozen. They extend the [probe findings](inputs.md#real-code-probe-findings) and stay consistent with [149-RS1](../149-composable-signals-and-modulation/tasks.md).

**Evidence class — timing matters.** **Before the wire freeze** (disposable CPU contract fixtures, no installed primitives): the enforcement and contract cases `E01`–`E03` and `E12`–`E20`. **At implementation** (installed path, post-RS1): `E04`–`E07` runtime/parity/deletion (`OH3-3`), `E08`–`E11` installed projections (`OH3-2`), `E21`–`E22` installed weight proofs (`OH3-2`) and `E23` tooling (`OH3-5`). **`OH3-6` owns live qualification.** `E24` (a made-up third-party resource) is not repeated here: `149-RS1`'s invented-resource probe already proves generic composition and conflict refusal, so it is carried there, not duplicated.

- **E01** Two Tier 1 packs declaring the same attention span — deterministic arbitration, no silent last-writer-wins.
- **E02** `RAMP share` and a third-party additive term on overlapping spans — composition order fixed, result matches the analytical tiny-tensor case.
- **E03** `RAMP share` and `TARA redistribute` on intersecting softmax rows — joint definition or a named refusal.
- **E04** A combination that would need a dense `[B,H,Q,K]` bias — refuse before sampling, with the peak VRAM stated.
- **E05** Backend selection for a proven combination — no silent downgrade off the optimized path.
- **E06** RAMP alone through the broker versus its R18 behaviour — parity, and its raw write deleted.
- **E07** RAMP with a mask present — explicit behaviour, since RAMP stands down when a mask exists.
- **E08** RefMod + Timed References + pinned Motion Context in one shot — three projections, one identity.
- **E09** The same asset declared twice as separate occurrences — two identities, no collapse.
- **E10** Duplicate assets, removal and retry — nothing silently truncated, prior takes retained.
- **E11** Equal timestamps in unrelated domains — not collapsed.
- **E12** A multi-output lowering — admitted all-or-nothing.
- **E13** An asset bound to a non-`model` lowering — admitted.
- **E14** An empty-footprint self-attestation — caught by observed enforcement, with **both** a `mutate → restore` transient patch and a persistent mutation caught (the write instrumentation, not the identity diff alone).
- **E15** `double_block/*` with `double_block/3` — structured refusal.
- **E16** `blocks.3.attn` with `blocks.3.attn.forward` — structured refusal.
- **E17** A pack renamed — wrapper order unchanged.
- **E18** Two packs wrapping the same call without an explicit order — refusal.
- **E19** A forecasting wrapper beside an every-step consumer — `may_skip_inner` refusal or reorder.
- **E20** A patch that installed but never ran — the fire counter reports zero.
- **E21** LoRA + Dials with an explicit order and a numerical effective-weight check — the proven stack, restored after an exception.
- **E22** RefMod Step Curve beside scheduled Dials, including skipped evaluations — separate conditioning phase.
- **E23** `pack from-node` on a sample `INPUT_TYPES` — a manifest with correct ports and pins.

### Changes while upstream work is moving

At OH3-1 and again before RS1 and R, update the single dependency ledger with the upstream artifact, exact revision, passing or failing case, owning card and consumer. Do not copy upstream tasks. A staged change that solves a case replaces local implementation with a regression test. A conflict goes to the existing writer with the failing input and proposed adjustment. Preserve accepted scope until that writer agrees. Extending two diverging schema copies would double the work, so the schema merge precedes any loosening.
