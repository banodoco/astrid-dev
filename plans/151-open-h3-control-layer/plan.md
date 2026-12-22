# Open H3 control layer

**Project:** Open H3 control layer

**Goal:** A community author can add or combine an H3 control mechanism in about fifteen lines of declarative YAML, with zero core edits and no knowledge of our internals, and every combination either composes predictably with Steerable Motion's own packs or refuses with a reason the author can act on.

**Status:** queued

**Owner:** Unassigned

**Estimate:** TBD

**Waiting on:** The owner's 22 December 2026 rulings D1–D4 in [the evidence](inputs.md#owner-decisions), and a sense-check of this draft by GPT-6.3 Astra before the plan PR is opened against `banodoco/astrid-dev`. Implementation waits on the post-R18 foundation landing, a real loader with an approved asset, a strict attention-broker VRAM and latency budget set before the broker is written, and a separate GPU budget.

**Start:** [Contributor guide](../../agent/start.md) · [Domain map](../../agent/shared/domains.md) · [Evidence and decisions](inputs.md) · [Tasks](tasks.md)

**Vision gaps:** [F-003 creative execution](../../vision/gaps/F-003-creative-execution.md) (primary) and [F-004 pack lifecycle](../../vision/gaps/F-004-pack-lifecycle.md) (supporting).

## Outcome and scope

Our old trigger was "broker it when two of *our* packs fight." On an open platform the trigger is different: **independent authors are already taking the same slot.** RAMP, TARA-H3, YCNodes Prompt Relay and MMH3Tools Carry/Phrase Attention all steer attention by claiming the single `optimized_attention_override` write, so today an exclusive slot means "pick one." Pairwise compatibility also grows with every pair of packs; shared resources need one rule each. Steerable Motion becomes the **general abstraction layer for the community to contribute and combine H3 control mechanisms**, and this project is the flagship that opens it.

**North star.** An outside author reads one page, writes one small YAML file, and their control composes with our packs in one shot — or refuses with a named reason. Eight of the ten real Banodoco Discord H3 packs become usable in v1 on that path — six composable packs and two clean host/model paths; one is a named post-v1 engine-speed gate, and one is refused outright.

| Pack (repo @ commit) | Path | Why |
| --- | --- | --- |
| RefMod ([Luisacaotica/ComfyUI-MiniMaxH3Mod](https://github.com/Luisacaotica/ComfyUI-MiniMaxH3Mod) @ `54f93eb6`) | **Tier 1 reference** | Asset-bound latent conditioning; one line of admission currently blocks it. |
| Timed References ([ethanfel/ComfyUI-MiniMaxH3-Timed-References](https://github.com/ethanfel/ComfyUI-MiniMaxH3-Timed-References) @ `da5a8859`) | **Tier 1 reference**, `clip` socket first | Tokenizer text edit before vision encoding; the safest of the ten and the schema cannot yet describe it. |
| MMH3Tools ([ckinpdx/ComfyUI-MMH3Tools](https://github.com/ckinpdx/ComfyUI-MMH3Tools) @ `b37370ac`) | **Carry/Phrase → attention terms**; looping → chunk plan | Best-behaved attention code in the set; its looping sampler is refused. |
| TARA-H3 ([alisson-anjos/TARA-H3](https://github.com/alisson-anjos/TARA-H3) @ `d0548fd7`) | **Bias → attention term**; alignment waits for time-warp; JEPA guider refused | Bias fits; the universal swap downloads at runtime and keeps global closed-loop state. |
| YCNodes ([yichengup/ComfyUI-YCNodes-MiniMax-H3](https://github.com/yichengup/ComfyUI-YCNodes-MiniMax-H3) @ `efbe83f6`) | **Prompt Relay → attention term**; Tiled Sampler refused | Relay replaces `blocks.N.attn.forward`; tiling deletes core conditioning cache entries. |
| MAINodes ([matlowai/ComfyUI-MAINodes](https://github.com/matlowai/ComfyUI-MAINodes) @ `bc8fb6df`) | **Contact Sheet usable (own acceptance fixture in `OH3-2`); Time-Warp deferred to its own gate** | It replaces three core functions for the life of the process; not as shipped. The Contact Sheet is counted only because it gets its own fixture, not on trust. |
| H3-Motion-Context ([NikoDemon80/ComfyUI-H3-Motion-Context](https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context) @ `a3dcceab`) | **Clean host path** | Host continuation, feeding references and mask claims. The host already pins the MultiRef fork. |
| HybridLoader ([scottmudge/ComfyUI_MinimaxH3HybridLoader](https://github.com/scottmudge/ComfyUI_MinimaxH3HybridLoader) @ `a44c69b0`) | **Clean model path** | Pinned, hashed model variant; not a node. |
| Spectrum ([xmarre/ComfyUI-Spectrum-MiniMax-H3](https://github.com/xmarre/ComfyUI-Spectrum-MiniMax-H3) @ `7df883bb`) | **Post-v1 engine-speed gate (not delivered in v1)** | Forecast-step skipping belongs in the engine, which knows what is stacked; it is a named post-v1 gate, not a v1 path. |
| SelfLift-Avatar ([slmonker/selflift-Avatar](https://github.com/slmonker/selflift-Avatar) @ `460f8862`) | **Refused** | A whole-sampler replacement that bypasses the guider, masks and every other pack's patches; a host resolution plan only if demand is proven. |

**Decided scope (D1, 22 December 2026).** Promote the three primitives Opus reversed — the **attention broker**, the **typed reference list** and **multi-output lowerings** — and keep Astra's safety findings. Eight of ten packs land **in v1** on the paths above — six composable packs and two clean host/model paths; `Spectrum` is a **named post-v1 engine-speed gate** and `SelfLift-Avatar` an explicit rejection — neither is a silent omission. Time-warp and the chunk plan stay named future capabilities behind their own decision gates.

**Three rules that keep it elegant.** The feel to aim for is an Ableton rack: drop it in, turn the knob, stack another. The engineering underneath can be ferocious, but nobody making music should see it.

1. **Authors say what; the host works out how.** A Tier 1 pack names a target, an amount and when it applies. Softmax normalization domains, backend matrices, masks, ordering proofs and exception cleanup never appear in it — they stay strictly inside the host. If a normal pack will not fit on one screen, fix the primitive, not the docs.
2. **One composition model, one escape hatch — zero private APIs for our own packs.** Tier 2 nodes declare the same resources through the same admission as Tier 1; raw lowering is for new maths only. When a primitive replaces a raw path, we migrate our own packs and delete the old path. RAMP migrates onto the public Attention Broker and deletes its raw write — **if RAMP can't use the public broker, the broker isn't finished** — and Dials carries the same **explicit public-path proof**, running on the public weight-algebra contract with no raw write.
3. **Few primitives, each earned, each with one rule.** No forty-primitive ComfyUI-2 bloat. Add one only when independent packs need it and its composition rule fits in a sentence; otherwise it stays exclusive. Every refusal names **both conflicting controls and one concrete remedy**, in plain English.

### Two contributor tiers

**Tier 1 — declare intent.** No ComfyUI code, no Python. A pack contributes one or more of four primitives: `attention_term`, `reference_entry`, `mask_claim` and `signal_target`. An illustrative pack, complete:

```yaml
id: acme.phrase_pull@1
contributes:
  attention_term:
    query: video
    key: {phrase: $phrase}
    op: logit_bias
    amount: $pull
    select: {blocks: [12, 40], progress: [0.0, 0.6]}
  signal_target:
    id: acme.phrase_pull.amount@1
    parameter: pull
    axis: clip_time
```

The other contributions are just as small: `reference_entry: {asset: $refmod, occurrence: subject-a, strength: $s}`, `reference_entry: {asset: $image, occurrence: pose-b, at_seconds: 3.2}` and `mask_claim: {domain: video, permit: $region_over_time}`. The host resolves spans *after* references are packed, applies the terms, and handles backend choice, masks and cleanup. The author never touches the override slot. **What we promise:** deterministic arbitration with RAMP, Dials, Turbo and other Tier 1 packs, or a named refusal. **What we don't promise:** that the result looks good. New combinations show as `untested`.

**Tier 2 — bring a node.** For genuinely new maths. `pack from-node <repo>@<commit> <Class>` drafts ports, pins and parameters. The author declares stage, handles, outputs, resources and conflicts. A **diagnostic observer** runs stub *and* sampling steps and reports **declared / observed / unexercised**; a clean observer run never raises trust by itself. A **public conformance runner** gives authors selector-resolution previews, conflict explanations and numerical fixtures **without rendering**. The pack runs as a local `draft` in an isolated worker, labelled unverified, and cannot be published. Publishing needs review, conflict tests and evidence of influence. **Promotion path:** when independent Tier 2 packs need the same new resource, it becomes a candidate Tier 1 primitive, so the vocabulary grows from community work rather than our guesses.

### Astra's four executable contracts (inside the host, invisible to Tier 1 authors)

Opus has the right architecture, but three of its promoted primitives were descriptions of shared resources rather than executable composition contracts. These four freeze the executable semantics **before** the primitives are built. None of them may leak into an author's file: if a contributor must understand softmax to pull a phrase harder, we have failed.

1. **Attention Broker Algebra + VRAM Guard.** Resolve packed-layout selectors → apply hard exclusions preserving existing masks → sum additive logit biases → apply supported redistribution operators with explicit normalization semantics (`RAMP share` / `TARA redistribute`). **Refuse competing redistributions over intersecting softmax rows unless jointly defined.** First characterize RAMP's actual `share` numerically; require standalone parity, overlapping-span fixtures and analytical tiny-tensor tests before claiming composition. The broker owns arbitration, not a universal kernel: require a **backend capability matrix** per operator combination, compact span representations, and **no silent backend downgrade**. Benchmark peak VRAM and step latency against stock H3 and standalone RAMP at representative sequence lengths, with budgets set before implementation; unsupported combinations refuse **before sampling, not after an OOM**. A materialized `[B,H,Q,K]` bias must never silently replace the optimized attention path.
2. **Reference Occurrence Registry (unify identity, not representation).** The three reference mechanisms are genuinely different: RefMod appends latent conditioning payloads, Timed References edits tokenizer input before vision encoding, and Motion Context owns continuation state. Use an **occurrence registry with typed projections** into tokenizer, conditioning, packed layout and host continuation. Declare coordinate system, placement, ordering, token cost and **collision domain** per projection. Prove all three together — including duplicate assets, removal, retry and temporal grouping — and never silently truncate references or collapse equal timestamps across unrelated domains.
3. **Weight Algebra vs. conditioning phase.** Same checkpoint hash is necessary, not sufficient: loader semantics, scaling, quantization, patch order and scheduled Dials determine effective weights. Define a **canonical base-relative additive reduction** for proven operators; explicitly order non-commuting transformations or refuse. Verify effective tensors at multiple progress points and restoration after exceptions. **RefMod Step Curve is not a weight delta** — it transforms marked conditioning payloads during evaluation, so it gets a separate conditioning-evaluation phase and is tested alongside scheduled Dials, including skipped evaluations.
4. **Trustworthy enforcement first.** The bans are currently self-attested: a pack that omits the keys and declares `writes: []` was admitted. Enforcement must be **observed, not self-attested**, and honest about what a diff can and cannot see: **reject undeclared mutating capabilities at admission**, **isolate raw nodes**, **instrument protected writes during execution**, and keep boundary **core-function identity checks** as a backstop. One **single admission module** (retiring the duplicate `astrid-agent/packs/h3_av` copy), **structured wildcard overlap** so `double_block/*` conflicts with `double_block/3`, **patch fire counters**, **explicit wrapper order** (killing alphabetical-by-id ordering, where renaming a pack can change which wrapper sits outside), and `may_skip_inner` so a forecasting wrapper and a every-step consumer refuse instead of silently mis-composing. Test **both** a `mutate → restore` transient patch that exits clean **and** a persistent mutation: a before/after identity diff alone misses a restored transient, so the write instrumentation, not the diff, is what proves it.

**One writer per artifact (no duplicate machinery).** No schema, admission path or draft lifecycle has two writers. R18 owns **canonical schema generation**; `OH3-1` owns **consolidating the single admission module**; Plan 149's `MOD-5` **extends the canonical contract**; Plan 149's `MOD-2b` owns the **generic `draft` lifecycle**, while `OH3-5` supplies **H3-specific isolation and diagnostics only**.

**No authoring-language creep.** The Tier 1 vocabulary is surface syntax that **desugars directly into Plan 149 descriptors** — `signal_target` becomes a Plan 149 binding target and nothing new is invented — and the host **infers typed `$parameters` from the primitive signatures**, so an author never declares a type, a normalization domain or a backend. Our own packs keep **no private APIs**: **Dials must pass the same explicit public-path proof RAMP requires**, and every refusal **names both conflicting controls and one concrete remedy**.

### Flagship acceptance test — the Two-Strangers Elegance Test

Two independent outside contributors, working without talking to us, each ship a ~15-line Tier 1 YAML pack. Both run in **one shot** alongside RAMP, Dials and Turbo, provided that base stack is proven:

- No core edits and no pair-specific code.
- Each control measurably changes the output, and setting it to zero changes the output back.
- Renaming or reordering the Tier 1 packs does not change the compiled result (order-invariance for commutative terms; ordered chains keep their explicit order).
- A deliberately conflicting third pack gets a clear refusal naming what clashed and what to do next.

**If they need our help, it isn't elegant yet.** If the test fails, we have built a better home for our own packs, not a community layer.

### Clean boundary with R18 and Plan 149

- **R18 takes zero delay.** R18 takes only its four targeted fixes, already dispatched: Turbo + Dials as one proven stack with explicit order and a numerical check; RAMP's declared exclusive attention surface with a pinned-runtime test; the canonical schema with a generated agent copy and identical fixtures through both admission paths; and `steerable_motion.library` everywhere. No broker dependency, no new card, field, gate or review round. Astra accepts R18 independently.
- **Plan 149 ([149-RS1](../149-composable-signals-and-modulation/tasks.md#149-rs1-evidence-bar-t01t34))** owns the **host-neutral** signal/resource expression: namespaced, versioned targets that resolve to plural footprints, an independently versioned resource vocabulary, stable occurrence IDs that survive reorder/retry/removal, one dynamic axis per binding, a host-supplied frame map and receipts that separate scheduled from fired. Plan 151 supplies the **H3 resource adapter and broker** behind that contract. Plan 149's `149-RS1` freezes the generic resource expression against **disposable adapter fixtures** and is **never gated by `151-RS1`**; `151-RS1` **consumes that frozen revision** and freezes H3 semantics only (attention algebra, reference projections, weight algebra, enforcement).
- **Time-warp and the chunk plan are explicit separate decision gates**, not silent omissions. Chunking joins Plan 107's windows; time-warp must first solve decode, retakes and repeated frames. Both are larger and touch retakes.

## Existing work and decision

Build on [the single H3 compiler](../66-h3-composable-core/plan.md), [H3 passes](../107-h3-passes/plan.md), [community steering](../67-h3-community-steering/tasks.md) and [reference controls](../140-h3-reference-controls/plan.md), and reuse the [composable signals](../149-composable-signals-and-modulation/plan.md) contract as the host-neutral sibling.

Ten real Discord packs were cloned and read at pinned commits, then probed against the live admission and timing code. The [technical findings](inputs.md#planning-evidence) support promoting three primitives and tightening admission before widening it, because the bans are self-attested and an empty footprint was admitted.

**What the probe found, in order of urgency.** RAMP's main write, `optimized_attention_override`, cannot be declared at all. Dials' declared writes are refused alongside any LoRA, including Turbo, because the host declares LoRA as `weights:*` in `chain` mode and Dials declares its bias as `additive` — *"LoRA and dials.rack have incompatible writes"*. Two surfaces admitted as non-overlapping actually overlap: `patch_replace:dit/double_block/*` with `…/double_block/3`. And without dependencies, providers apply **alphabetically by ID**, so renaming a pack changes which wrapper sits outside.

**Our own packs get no private APIs.** RAMP's raw write is deleted the moment the public broker carries it; Dials and Turbo become one proven weight stack; Kent's `audio_lora` and NKD stay weight deltas with signal targets.

## Sequence and readiness

1. **Trustworthy foundation first, not with the observer.** We should not widen the door on self-attested bans. Single admission module, structured overlap, observed enforcement (admission-time rejection of undeclared mutating capabilities, raw-node isolation, instrumented protected writes and boundary identity checks), fire counters, explicit ordering and `may_skip_inner` land first, with the **disposable CPU contract fixtures**. The **RS1 review then freezes the contract before any primitive is installed**, so no wave builds a primitive a later wave forbids.
2. **Flexible handles, `clip` and references.** Assets on any lowering, multiple declared outputs, the `clip` socket and the occurrence registry. Prove it with **RefMod + Timed References in one shot**.
3. **Attention broker.** RAMP and Carry Attention first, then TARA's bias and Prompt Relay. Test RAMP alone against its R18 behaviour before combining anything. Give the broker a **strict VRAM and latency budget before writing it**.
4. **Contributor kit.** The public conformance runner, the full diagnostic observer, `pack from-node` and the H3 isolation/diagnostics on top of Plan 149's generic `draft` lifecycle, plus three worked examples from this list (RefMod, Carry Attention, Timed References).
5. **Decision gate: time-warp and chunk plan.** Decide them separately, after the broker works.

Recording this plan does not authorize implementation, release placement or spend. [tasks.md](tasks.md) lists task scopes, routes, dependencies and focused proofs. **Broker fallback:** if a shared kernel clearly costs quality or speed, the host still owns the slot; it then admits only proven combinations and refuses the rest. The open question is how much the broker can sum, not whether the slot needs an owner.

## Interfaces and handoff

Before taking a dependency, record the exact upstream revision, its test or receipt and any missing behaviour. Where a contract is still being written, give its owner the smallest failing case. If the owner accepts a change, consume the resulting revision and remove the duplicate task here. [OH3-1](tasks.md) keeps the one dependency ledger.

| Workstream | Consume and return |
| --- | --- |
| [Release 18 Steerable Motion](../../releases/18/briefs/steerable-motion.md) | Consume the four already-dispatched fixes as the base. Return no new card, field, gate or review round; preserve the current constant-strength delivery. |
| [Plan 149 — Composable signals and modulation](../149-composable-signals-and-modulation/plan.md) | Consume `149-RS1`'s host-neutral resource identity, plural footprints, capability negotiation, arbitration dispatch and receipts. Return the **H3 resource adapter and broker**: attention algebra, reference projections, weight algebra and enforcement. |
| [H3 passes](../107-h3-passes/tasks.md) and [community steering](../67-h3-community-steering/tasks.md) | Share hold/padding cases and window offsets. Give nested-call and conflict cases. Keep one owner for sampling maps and one compiler; the chunk plan joins Plan 107's windows at its own gate. |
| [Plan 140 — H3 reference controls](../140-h3-reference-controls/plan.md) | Consume the installed Dials subpack, the registered rack and `steerable_motion.library`. Return the public broker RAMP migrates onto, and the weight-algebra ordering R18 proves. |
| Contributor commons | Return versioned worked examples (RefMod, Carry Attention, Timed References), the conformance runner and the observer, so a third party publishes against the documented contract without editing the host or learning another pack. |

Astra sense-checks this draft before the plan PR is opened on `banodoco/astrid-dev`. The [task outline](tasks.md) allows the foundation and reference work to proceed while the broker's VRAM budget is agreed. The project stays queued for design review outside Release 18 (D2).

## Completion

Two independent outside contributors each publish a roughly fifteen-line Tier 1 YAML pack from published documentation alone, with zero core edits and zero pair-specific code. Both run in one shot with RAMP, Dials and Turbo on a proven base stack: each control measurably changes the output, zeroing it changes the output back, renaming or reordering the packs does not change the compiled result, and a conflicting third pack gets a clear refusal. RAMP's raw attention write is deleted and RAMP runs on the public broker. RefMod and Timed References run together in one shot through the occurrence registry, including duplicate assets, removal and retry. Unsupported operator combinations refuse **before** sampling, with the peak VRAM and latency measured against both stock H3 and standalone RAMP.

Deliver the versioned examples, negative tests, installed revisions and an observed comparison of stock, RAMP-standalone and composed renders. Report peak VRAM, step latency, actual evaluation counts and the limits of each claim. An emitted graph alone proves neither live influence nor composition. **Held decisions must stay visible:** time-warp (decode, retakes, repeated frames) and the chunk plan (Plan 107 windows) are separate gates, and total compatibility is never claimed — only predictable composition, or an intelligible refusal.
