# Open H3 control layer

**Project:** Open H3 control layer

**Goal:** A community author can add or combine an H3 control mechanism in about fifteen lines of declarative YAML, with zero core edits and no knowledge of our internals, and every combination either composes predictably with Steerable Motion's own packs or refuses with a reason the author can act on.

**Status:** active

**Owner:** open-h3-orchestrator

**Estimate:** TBD

**Waiting on:** `151-RS1` is complete (`rounds used: 1 of 1`, verdict [#5817/8025608222](https://github.com/banodoco/astrid-dev/issues/5817#issuecomment-8025608222)) and Probe 2 met both frozen D5 ceilings (ruling `R19-OPENH3-PROBE2-FUSED-D5-CLEARED`); with the shared `$50` Modal window granted (D5 GO) `OH3-3`'s installed/GPU half is integrated on `release/19/plan-151` (`d994bcc99`), and `OH3-4`'s installed half and `OH3-6` wait on the owner's live-loader pins ([#5678/8201605824](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8201605824) §2, [#5140/8138796855](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8138796855)).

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

**Three engineering rules, and one author rulebook.** The feel to aim for is an Ableton rack: drop it in, turn the knob, stack another. The engineering underneath can be ferocious, but nobody making music should see it.

**The author's entire rulebook is four sentences:**

> Pulls add. One share per row. Holds accumulate. References pack once.

Everything below is the host work that keeps those four sentences true. **Authors get simple rules, and the host has to prove it followed them:** a valid manifest does not show that a control ran, so the host issues a **receipt** naming the real reader each control reached.

**After eleven real packs and seven graph combinations, the model got shorter, not longer** — ten were audited in depth and the rest read from their published mechanisms. That is the standard this project is judged by: roughly fifteen lines of one-screen YAML, zero Python, and no softmax, mask, normalization domain, backend matrix or kernel name ever reaching an author. Our own packs get **zero private APIs** — when a declarative primitive replaces a raw node path, the raw path is deleted, not parked beside it.

1. **Authors say what; the host works out how.** A Tier 1 pack names a target, an amount and when it applies. Softmax normalization domains, backend matrices, masks, ordering proofs and exception cleanup never appear in it — they stay strictly inside the host. If a normal pack will not fit on one screen, fix the primitive, not the docs.
2. **One composition model, one escape hatch — zero private APIs for our own packs.** Tier 2 nodes declare the same resources through the same admission as Tier 1; raw lowering is for new maths only. When a primitive replaces a raw path, we migrate our own packs and delete the old path. RAMP is **ported as a `share` operator, not wrapped**: its raw write and its block replacement are deleted, because **if RAMP can't use the public broker, the broker isn't finished** — and Dials carries the same **explicit public-path proof**, running on the public weight-algebra contract with no raw write.
3. **Few primitives, each earned, each with one rule.** No forty-primitive ComfyUI-2 bloat. Add one only when independent packs need it and its composition rule fits one of those four sentences; otherwise it stays exclusive, and the refusal names **both conflicting controls and one concrete remedy**, in plain English.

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

The other contributions are just as small: `reference_entry: {asset: $refmod, occurrence: subject-a, strength: $s}`, `reference_entry: {asset: $image, occurrence: pose-b, at_seconds: 3.2}` and `mask_claim: {domain: video, hold: $region_over_time}`. **Attention has two verbs and no more: `pull` terms stack, and at most one `share` owns each softmax row.** A pack that wants a share compiles its own curve to a gain before it calls the broker — RAMP turns its own `full_at` curve into a gain itself — so the broker never learns a pack's curve names or its length heuristic. **Holds accumulate:** claims combine with an elementwise **`min`**, so a hard zero stays zero, a partly covered tick rounds toward protection and no pack can un-hold another's region; video and audio are held separately, and a pack cannot bring its own second sampler — `AudioRefine` stays refused until the host owns a refinement pass that inherits those holds. The host runs **collect → encode → pack once → freeze**: timed edits land before encoding, the packed layout freezes there, and no late-rebuild machinery exists. The author never touches the override slot. **What we promise:** deterministic arbitration with RAMP, Dials, Turbo and other Tier 1 packs, or a named refusal. **What we don't promise:** that the result looks good. New combinations show as `untested`.

The author's spelling of those two verbs is `op: logit_bias` for a **`pull`** and `op: gain` for a **`share`**, and the candidate desugars onto the admitted footprint with no other translation — the block selection becomes the row-set surface the grammar already parses, and the host infers the typed `$parameters`. `RS1.6` read the candidate exactly as an outside author would: the pack above is eleven lines, zero Python, and the names `E27` bans are refused by name. The desugaring table and its proof are in [the worked example](inputs.md#worked-example).

**Tier 2 — bring a node.** For genuinely new maths. `pack from-node <repo>@<commit> <Class>` drafts ports, pins and parameters. The author declares stage, handles, outputs, resources and conflicts. A **diagnostic observer** runs stub *and* sampling steps and reports **declared / observed / unexercised**; a clean observer run never raises trust by itself. A **public conformance runner** gives authors selector-resolution previews, conflict explanations and numerical fixtures **without rendering**. The pack runs as a local `draft` in an isolated worker, labelled unverified, and cannot be published: **undeclared means exclusive over the whole model**, so an unreviewed node runs alone as a draft and only a reviewed footprint earns it the right to stack. Publishing needs review, conflict tests and evidence of influence. **Promotion path:** when independent Tier 2 packs need the same new resource, it becomes a candidate Tier 1 primitive, so the vocabulary grows from community work rather than our guesses.

### Astra's four executable contracts (inside the host, invisible to Tier 1 authors)

Opus has the right architecture, but three of its promoted primitives were descriptions of shared resources rather than executable composition contracts. These four freeze the executable semantics **before** the primitives are built. None of them may leak into an author's file: if a contributor must understand softmax to pull a phrase harder, we have failed.

1. **Attention Broker Algebra + VRAM Guard.** One canonical `attention` resource covers the override slot, block replacements, `attn.forward` and the host's own setter, with **two verbs: `pull` terms add, and at most one `share` owns a row.** Resolve packed-layout selectors → apply hard exclusions preserving existing masks → sum the pulls → apply the one share → normalize once. **Refuse a second `share` on intersecting softmax rows before loading, in either declaration order**, naming both controls and one remedy, and refuse competing redistributions (`RAMP share` / `TARA redistribute`) unless jointly defined. The host fixes the composition order and proves a pack's declaration order cannot change the compiled result, so there is **no pairwise order matrix** to maintain. RAMP compiles its own `full_at` curve to a gain before calling the broker, so **the broker contract carries no RAMP curve names and no token-length heuristic**: parity is tested on every backend we qualify, at `12,287` and `12,288` tokens, instead. First characterize RAMP's actual `share` numerically; require standalone parity, overlapping-span fixtures and analytical tiny-tensor tests before claiming composition. The broker owns arbitration, not a universal kernel: require a **backend capability matrix** per operator combination, compact span representations, and **no silent backend downgrade**. Benchmark peak VRAM and step latency against stock H3 and standalone RAMP at representative sequence lengths, with budgets set before implementation; unsupported combinations refuse **before sampling, not after an OOM**. A materialized `[B,H,Q,K]` bias must never silently replace the optimized attention path. A bias constant across a key span is equivalent to shifting that span's mass, so Carry, Phrase, Relay and RAMP might share one **span-mass kernel**; **that is a hypothesis, not a finding**, and `151-RS1` measures its numerical stability, speed and VRAM before we commit. Phrase's value scaling stays out of v1.
2. **Reference Occurrence Registry (unify identity, not representation).** The three reference mechanisms are genuinely different: RefMod appends latent conditioning payloads, Timed References edits tokenizer input before vision encoding, and Motion Context owns continuation state. Use an **occurrence registry with typed projections** into tokenizer, conditioning, packed layout and host continuation. Declare coordinate system, placement, ordering, token cost and **collision domain** per projection. Timed edits run **before encode**; the layout is then **packed once and frozen**, and nothing rebuilds it later. Prove all three together — including duplicate assets, removal, retry and temporal grouping — and never silently truncate references or collapse equal timestamps across unrelated domains.
3. **Weight Algebra vs. conditioning phase.** Same checkpoint hash is necessary, not sufficient: loader semantics, scaling, quantization, patch order and scheduled Dials determine effective weights. Define a **canonical base-relative additive reduction** for proven operators; explicitly order non-commuting transformations or refuse. Verify effective tensors at multiple progress points and restoration after exceptions. **RefMod Step Curve is not a weight delta** — it transforms marked conditioning payloads during evaluation, so it gets a separate conditioning-evaluation phase and is tested alongside scheduled Dials, including skipped evaluations.
4. **Trustworthy enforcement first.** The bans are currently self-attested: a pack that omits the keys and declares `writes: []` was admitted. Enforcement must be **observed, not self-attested**, and honest about what a diff can and cannot see: **reject undeclared mutating capabilities at admission**, **isolate raw nodes**, **instrument protected writes during execution**, and keep boundary **core-function identity checks** as a backstop. One **single admission module** (retiring the duplicate `astrid-agent/packs/h3_av` copy), **structured wildcard overlap** so `double_block/*` conflicts with `double_block/3`, **patch fire counters**, **host-fixed wrapper order by resource type** (never alphabetical by pack ID, where renaming a pack can change which wrapper sits outside), and `may_skip_inner` so a forecasting wrapper and a every-step consumer refuse instead of silently mis-composing. Test **both** a `mutate → restore` transient patch that exits clean **and** a persistent mutation: a before/after identity diff alone misses a restored transient, so the write instrumentation, not the diff, is what proves it.

**One writer per artifact (no duplicate machinery).** No schema, admission path or draft lifecycle has two writers. R18 owns **canonical schema generation**; `OH3-1` owns **consolidating the single admission module**; Plan 149's `MOD-5` **extends the canonical contract**; Plan 149's `MOD-2b` owns the **generic `draft` lifecycle**, while `OH3-5` supplies **H3-specific isolation and diagnostics only**.

**No authoring-language creep.** The Tier 1 vocabulary is surface syntax that **desugars directly into Plan 149 descriptors** — `signal_target` becomes a Plan 149 binding target and nothing new is invented — and the host **infers typed `$parameters` from the primitive signatures**, so an author never declares a type, a normalization domain or a backend. Our own packs keep **no private APIs**: **Dials must pass the same explicit public-path proof RAMP requires**, and every refusal **names both conflicting controls and one concrete remedy**.

### The two runtime probes that replace further deep dives

Paper review is finished: another audit would only produce better-worded unknowns. Two real probes decide what is left, and each names its owner and its pass condition.

- **Probe 1 — `Dials + Turbo` on the real loader (R18's stack, not this plan's).** Read the worker lock and installed `object_info` first, then run one real linear in the deployed quantized format with each loader alone and then stacked, at three sigmas; eject, then run a neutral job. **Pass:** the deltas match the expected sum and the neutral output matches the untouched baseline. On failure, fix the R18 stack — Plan 151 stays out of it.
- **Probe 2 — one real H3 attention block on GPU, executed in `151-RS1` before `OH3-3`/`OH3-4`.** Run pulls plus one `share` at **`12,287` and `12,288` tokens**, forcing every backend we qualify, and count which attention path actually ran; then unpatch. **Pass:** `share` matches across backends, there is **no silent multiplier fallback**, and the block restores cleanly. On failure, change the broker before anything is built on it.

**Do not dive again on:** more pack combinations, pairwise order matrices, NKD taxonomy, pass ledgers, retake orchestration or Relay theory. **Keep Astra for** the planned review stops, judging real diffs and probe output; bring it back early only if a probe contradicts the four rules, and then only with the failing trace.

### Flagship acceptance test — the Two-Strangers Elegance Test

Two independent outside contributors, working without talking to us, each ship a ~15-line Tier 1 YAML pack. **The first community proof is `RefMod` (with its Step Curve) + `Timed References`**, which needs neither the attention broker nor weight stacking, so it waits on no Dial asset and no broker; both then run in **one shot** with RAMP, Dials and Turbo once that base stack is proven.

- No core edits and no pair-specific code.
- Each control measurably changes the output, and setting it to zero changes the output back.
- The compiled result does not depend on the author's declaration order: the host fixes execution order and proves that renaming or reordering the Tier 1 packs cannot change it.
- A deliberately conflicting third pack gets a clear refusal naming what clashed and what to do next.
- The host issues a **receipt** showing that every control reached its real reader, not merely that the manifest validated.

**If they need our help, it isn't elegant yet.** If the test fails, we have built a better home for our own packs, not a community layer.

### The three-plan story

- **[Plan 149 — Composable signals and modulation](../149-composable-signals-and-modulation/plan.md)** is the host-neutral **Signal / Target / Binding** expression: one way to say what changes, what can be controlled and how one drives the other, with the compiler deriving the execution plan.
- **Plan 151 — this plan** is the four H3 resource rules behind that expression: attention, references, weights and enforcement, with one broker and one admission module.
- **[Plan 150 — Living pack workstreams](../150-living-pack-workstreams/plan.md)** is the fractal layer: version-pinned examples and field notes that keep a community author's pack runnable after it is published.

Read together they are one promise: an author learns three short documents and never our internals.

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

1. **Finish R18, then land the post-R18 foundation.** R18 waits for nothing here and takes only its four dispatched fixes. Then the **trustworthy foundation** lands: the single admission module, structured overlap, observed enforcement (admission-time rejection of undeclared mutating capabilities, raw-node isolation, instrumented protected writes and boundary identity checks), fire counters, host-fixed order and `may_skip_inner`, with the **disposable CPU contract fixtures**. The **RS1 review then freezes the contract before any primitive is installed**, so no wave builds a primitive a later wave forbids.
2. **`OH3-1` — admission.** Start from the `C7` failure reproduced **in both declaration orders**: today a pack that omits the keys and declares `writes: []` is admitted while the truthful slot name fails validation, and ordering cannot rescue a genuine collision. Operations are ordered by **resource type**, never alphabetically by pack ID.
3. **`OH3-2` — references, plus the `hold` rule.** Assets on any lowering, multiple declared outputs, the `clip` socket and the occurrence registry, with **timed edits run before encode and the layout packed once and frozen**. Prove it with **RefMod (with its Step Curve) + Timed References in one shot**. Context Smashing's separate A/B inputs stay off this critical path.
4. **A thin slice of `OH3-5`, then the community proof.** Ship just enough validation and conflict explanation for two outside authors to try it unaided, then run the Two-Strangers proof on `RefMod + Timed References`.
5. **`151-RS1` — broker spike, in parallel with steps 3–4.** Set the **VRAM and latency budget first**, then run **Probe 2** (one real attention block at `12,287` and `12,288` tokens across every qualified backend) and measure the span-mass kernel against the dense-bias kernel.
6. **`OH3-3` — broker.** **Port RAMP as a `share` operator and delete its raw path**, then add Carry and Phrase bias, testing RAMP alone against its R18 behaviour before combining anything.
7. **`OH3-4` — Relay and bias-only TARA.** Prompt Relay becomes an attention term instead of replacing `blocks.N.attn.forward`, and TARA's redistribution stays refused alongside RAMP share.
8. **Finish `OH3-5`/`OH3-6`.** The full `from-node` drafter, the observer and the remaining conformance work, then live GPU qualification.

Recording this plan does not authorize implementation, release placement or spend. [tasks.md](tasks.md) lists task scopes, routes, dependencies and focused proofs. `149-RS1` must clear before step 3 relies on its signal contract. **Broker fallback:** if a shared kernel clearly costs quality or speed, the host still owns the slot; it then admits only proven combinations and refuses the rest. The open question is how much the broker can sum, not whether the slot needs an owner.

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
