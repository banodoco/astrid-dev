# Inputs — Open H3 control layer

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — promote the **attention broker**, the **typed reference list** and **multi-output lowerings**, and keep Astra's safety findings. Eight of ten real Banodoco Discord H3 packs become usable **in v1** on a public path (six composable packs and two clean host/model paths); `Spectrum` is a named post-v1 engine-speed gate and `SelfLift-Avatar` an explicit rejection. The project stays outside Release 18, which takes only its four already-dispatched fixes (owner, 22 Dec 2026, [owner mandate](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7963728185), rulings D1–D4 [below](#owner-decisions)).

**Prior art:** The evidence is a **204-query Banodoco Discord harvest yielding 3,135 unique results and 386 GitHub repos mentioned**, plus **all ten cloned repos read at pinned commits** (see [Source identities](#source-identities)). The contract of record is [Steerable Motion `6448b39b`](https://github.com/banodoco/Steerable-Motion/commit/6448b39b84244ffc8f8f779a469cf3e960bf8ee0): `provider.schema.json`, `contributions.py`, `h3/generation.py`, `h3/timing.py`. ComfyUI core is [Comfy-Org/ComfyUI `87b827bc`](https://github.com/Comfy-Org/ComfyUI/commit/87b827bc). Two schema copies diverge: the live files are **1,125 lines (`002d2fee`)** in Steerable-Motion and **1,068 lines (`e4248493`)** in astrid-agent, and the agent copy **lacks `occurrences`**.

**Approach:** Reuse the existing provider contract and the single H3 compiler rather than adding a graph engine. Promote only primitives that independent authors already collide on, keep the safety machinery (normalization domains, backend matrices, masks, ordering proofs, exception cleanup) strictly inside the host, and make the declarative YAML layer the default way in. Keep raw node lowering as the advanced escape hatch for genuinely new maths. The H3-specific terms live in the H3 adapter; the host-neutral resource vocabulary is owned by [Plan 149](../149-composable-signals-and-modulation/plan.md).

**Challenge:** Reviewed — Opus reversed three of our deferrals on the open-platform argument (independent authors already taking the same slot is sufficient justification) and Astra returned **HOLD** on the promoted primitives until their executable semantics are frozen: *"three of its promoted primitives are still descriptions of shared resources rather than executable composition contracts."* Astra accepts R18 independently and accepts `149-RS1` **conditionally**, provided attention mathematics, reference projections and temporal grouping stay in adapters and the invented-resource probe demonstrates **composition and conflict refusal**, not merely schema round-tripping. All four contracts are folded into [plan.md](plan.md#astras-four-executable-contracts-inside-the-host-invisible-to-tier-1-authors), and Astra's later cross-plan cohesion review ([owner mandate](https://github.com/banodoco/astrid-dev/issues/5476#issuecomment-7963728185); the twinned [Plan 149 PR #5674](https://github.com/banodoco/astrid-dev/pull/5674)) returned seven findings, all applied here: freeze order, `151-RS1` evidence timing, the weight-algebra owner, the enforcement mechanism, the duplicate writers, the authoring surface and the pack-coverage claims.

**Proof and limits:** The 22 December checks ran the real admission and timing code on synthetic manifests, cloned and read all ten repos, and read the cited source lines. **Nothing was rendered**, so there are no claims about image quality. Search results truncate long messages, so some links may be missing from the catalogue, and **eight workflow/resource queries timed out** — five were re-run, not the identical set. Astra and Opus executed no candidate code and rechecked no repository heads. A feasibility slice proves admission and honest refusal; it does not prove the model responds to a control. **The next evidence is real, not another audit:** Probe 1 runs `Dials + Turbo` on the deployed quantized loader (R18's stack), and Probe 2 runs one real H3 attention block at `12,287` and `12,288` tokens inside `151-RS1`; both probes' pass conditions and owners are recorded in [plan.md](plan.md), and no further paper deep dive is planned.

**Review rounds:** Agreed — one contract review (`RS1`, at most 1 round) before any format is persisted and one integrated review (`R`, at most 1 round) after live proof; total 2. The budget is already covered by the owner's go ([#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)) and merged lane brief `releases/19/briefs/open-h3.md` ([#5738](https://github.com/banodoco/astrid-dev/pull/5738), merged by `@peteromallet`, 23 Dec 2026), confirmed by the Release 19 Lead (24 Dec 2026; same precedent as `149-RS1` in [#5678#issuecomment-8010874144](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8010874144)).

**Run start:** Lane [open-h3](../../releases/19/briefs/open-h3.md): the brief records the owner's go, authority and limits. Owner go recorded 22 Dec 2026 ([#5140#issuecomment-7965178534](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-7965178534)): Release 19 `open-h3` lane on `i-0f147bffe8386d24d` (`release/19/plan-151`, strictly zero PRs/merges into `release/18/*`). **Check-ins:** Fast Pulse + 3 h fresh-Opus Deep Dive. Stop on pause or closure.

### Real-code probe findings

Each was produced by running the admission or timing code on a synthetic manifest (**[P]**) or by reading the cited lines (**[V]**).

| Finding | Evidence | Consequence |
| --- | --- | --- |
| RAMP's main write is undeclarable | `optimized_attention_override` has no place in `footprint.writes[].surface` **[P]** | The broker must own the override and RAMP must migrate onto it. |
| Dials + any LoRA refuse | The host declares LoRA `weights:*` in `chain`; Dials declares `additive`; *"LoRA and dials.rack have incompatible writes to weights:\* and weights:diffusion_model.condition_proj.bias"* **[P]** | `additive` + `chain` on weights is a proven stack, not a mode mismatch. |
| The bans are self-attestation | A pack that omits the keys and declares `writes: []` is admitted **[P]** | Enforcement must be observed, not claimed. |
| Overlap is a blind spot | `patch_replace:dit/double_block/*` with `…/double_block/3`, both `exclusive`, were admitted as non-overlapping **[P]** | Surfaces need structure; prefix string-equality is not enough. |
| Ordering is alphabetical | Without dependencies, providers apply alphabetically by ID **[V]** | Renaming a pack changes which wrapper sits outside; require explicit order. |
| Attention terms share one primitive | RAMP, TARA's bias, Prompt Relay and MMH3 Carry/Phrase all bias attention between spans of the packed sequence **[V]** | One broker, one composition rule, replaces an exclusive "pick one" slot. |
| Cost arrays are rigid | An 8-entry `cost` array is refused on a 6-step job **[P]** | Cost becomes a formula over steps and parameters, with savings allowed. |
| Two clock values silently raise | `reference_media_time` and `out_of_canvas_position` always raise in `convert_clock_parameter` **[P]** | Remove or implement; turn policy strings into enums. |
| Referenced-but-inert surfaces | `kept_policy`/`unsampled_policy` accept any string; `media` and `actions` are sockets with no lowering **[V]** | Values that cannot work must be rejected. |

**Counterexample for the broker (Astra).** Disjoint key spans can still compete for probability mass in the same softmax row, so a `share` operation targeting attention mass is **not** generally equivalent to adding a fixed logit bias — its result depends on the other terms. This is why the composition order is fixed (resolve → exclude → sum → redistribute → refuse) and why RAMP's actual `share` implementation must be characterized numerically before composition is claimed. **Decided since:** the composition rule is the four-sentence author model — *pulls add, one share per row, holds accumulate, references pack once* — the host fixes the order instead of exposing it, RAMP compiles its own `full_at` curve to a gain before calling the broker, and no token-length heuristic enters the contract; parity is measured on every qualified backend at `12,287` and `12,288` tokens (Probe 2) rather than inferred from RAMP's own numbers.

## Owner decisions

Ruled on 22 December 2026; the earlier defaults lapse.

- **D1 Delivery boundary:** Accepted — the post-R18 flagship promotes the attention broker, the typed reference list and multi-output lowerings, and makes eighty percent of the ten audited Discord packs usable **in v1**: six composable packs and two clean host/model paths, with `Spectrum` a named post-v1 engine-speed gate and one explicit rejection. Space, block depth and generated-time reference transitions stay future capabilities (owner, 22 Dec 2026).
- **D2 Placement:** Accepted — keep the project outside Release 18 on its own branch. R18 takes only its four already-dispatched fixes and receives no new card, field, gate or review round. This draft is sense-checked by GPT-6.3 Astra before the plan PR is opened on `banodoco/astrid-dev` (owner, 22 Dec 2026).
- **D3 Broker scope:** Accepted — the broker owns arbitration, not a universal kernel. It carries a **strict VRAM and latency budget set before implementation**, a backend capability matrix, compact span representations and **no silent backend downgrade**. If a shared kernel clearly costs quality or speed, the host still owns the slot and admits only proven combinations (owner, 22 Dec 2026).
- **D4 Contributor tiers:** Accepted — Tier 1 is genuinely declarative (~15 lines of YAML, zero Python) and Tier 2 is reviewed, isolated and observable. Our own packs get **no private APIs**: when a primitive replaces a raw path, we migrate our packs and delete the old path (owner, 22 Dec 2026).
- **D5 `OH3-3` ceilings & one shared `$50` Modal-only Probe 2 / `MOD-9a` (owner, 26 Dec 2026, [#5140#issuecomment-8095514537](https://github.com/banodoco/astrid-dev/issues/5140#issuecomment-8095514537), [#5678#issuecomment-8095506055](https://github.com/banodoco/astrid-dev/issues/5678#issuecomment-8095506055)):** Refuse dense `[B,H,Q,K]` attention bias at `>= 12,288` tokens; peak VRAM delta `<= +256 MiB` and step-time overhead `<= +5%` vs standalone RAMP; approve **Modal only, `$50 USD` total** (including setup, idle time, storage, execution and cleanup; RunPod retired, no fallback or extra run) for one Probe 2 shared by `151/OH3-3` and `149/MOD-9a`, sole holder `open-h3-orchestrator` on `#5678`, routed through the existing managed Modal L40S / `ck-attention` path, requiring verified R19 pins, approved stock fixture, durable exclusive single claim across duplicate wakes, provider reconciliation, enforceable all-in cost bound and cleanup before launch (stay `$0` if any gate is unresolved), and returning run ID, results, total cost and Modal teardown proof; no DIAL, Probe 1, paid retries, R18 resources or new permissions.


### Technical questions to resolve by experiment

| Question | Preferred starting point | Evidence that changes the choice |
| --- | --- | --- |
| How exactly does RAMP's `share` behave? | Characterize it numerically standalone, then against stock H3, at representative sequence lengths. | If `share` cannot be expressed as an ordering over resolve → exclude → sum → redistribute, drop the broker kernel and keep an exclusive slot with a clear refusal. |
| Can two redistributions coexist? | Refuse competing redistributions over intersecting softmax rows unless jointly defined. | A proven joint definition for `RAMP share` + `TARA redistribute` on overlapping rows would admit the pair; otherwise keep the refusal. |
| Does the broker push H3 off its fast kernel? | Build the backend capability matrix per operator combination; benchmark peak VRAM and step latency against stock and standalone RAMP. | Any measurable downgrade on a combination we admit sets the budget or moves that combination to refuse-before-sampling. |
| Does RAMP behave identically through the broker? | Test RAMP alone against its R18 behaviour before combining anything. | A parity gap means the broker is not finished; RAMP keeps its raw path until it is. |
| How do the three reference mechanisms unify? | One occurrence registry with typed projections; declare coordinate system, token cost and collision domain per projection. | If projections cannot share identity without collapsing unrelated domains or truncating references, keep them separate and refuse cross-domain merges. |
| When do weight patches commute? | Canonical base-relative additive reduction for proven operators on the same hashed checkpoint; explicit order otherwise. | A non-commuting patch with no provable order refuses rather than guesses; RefMod Step Curve moves to a separate conditioning-evaluation phase. |
| How much can the observer prove? | Stub *and* sampling runs reporting **declared / observed / unexercised**. | A clean observer run never raises trust by itself; promotion still needs review, conflict tests and evidence of influence. |
| When may a Tier 2 pack publish? | Local `draft` in an isolated worker, labelled unverified, cannot be published. | Promotion needs review and conflict tests; a primitive earns Tier 1 only when independent Tier 2 packs need the same resource. |

## Source identities

Inspection snapshot on 22 December 2026. Rebase the evidence at intake. No release branch has been selected for this project.

**Host and contract of record.**
- [Steerable Motion `6448b39b`](https://github.com/banodoco/Steerable-Motion/commit/6448b39b84244ffc8f8f779a469cf3e960bf8ee0) — the contract of record (`provider.schema.json`, `contributions.py`, `h3/generation.py`, `h3/timing.py`; schema 1,125 lines `002d2fee`).
- [astrid-agent](https://github.com/banodoco/astrid-agent) — the generated schema copy (1,068 lines `e4248493`, lacks `occurrences`), and the duplicate `astrid/packs/h3_av` admission path to retire.
- [Comfy-Org/ComfyUI `87b827bc`](https://github.com/Comfy-Org/ComfyUI/commit/87b827bc) — ComfyUI core.
- [seitanism/ComfyUI-H3-Motion-Context-MultiRef `361624fb`](https://github.com/seitanism/ComfyUI-H3-Motion-Context-MultiRef/commit/361624fb) — the fork the host already pins for mask support.

**The ten audited packs (cloned and read at these commits).**

| # | Repo @ commit | Discord share | Verdict |
| --- | --- | --- | --- |
| 1 | [matlowai/ComfyUI-MAINodes](https://github.com/matlowai/ComfyUI-MAINodes) @ `bc8fb6df` | RuneX, #minimax_h3_chatter | **BLOCKED BY SCHEMA** |
| 2 | [alisson-anjos/TARA-H3](https://github.com/alisson-anjos/TARA-H3) @ `d0548fd7` | Alisson, #minimax_h3_chatter | **FRICTION** (alignment); **DON'T SUPPORT** (JEPA guider, universal swap) |
| 3 | [Luisacaotica/ComfyUI-MiniMaxH3Mod](https://github.com/Luisacaotica/ComfyUI-MiniMaxH3Mod) @ `54f93eb6` | NebSH, #minimax_h3_gens | **BLOCKED BY SCHEMA** (one rule) |
| 4 | [NikoDemon80/ComfyUI-H3-Motion-Context](https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context) @ `a3dcceab` | pagan, #minimax_h3_chatter | **DON'T SUPPORT** as a provider; the host should own it |
| 5 | [yichengup/ComfyUI-YCNodes-MiniMax-H3](https://github.com/yichengup/ComfyUI-YCNodes-MiniMax-H3) @ `efbe83f6` | BNDC, #live_updates | **BLOCKED BY SCHEMA** (Prompt Relay); one node fits |
| 6 | [ethanfel/ComfyUI-MiniMaxH3-Timed-References](https://github.com/ethanfel/ComfyUI-MiniMaxH3-Timed-References) @ `da5a8859` | Lumifel, #minimax_h3_chatter | **BLOCKED BY SCHEMA** |
| 7 | [scottmudge/ComfyUI_MinimaxH3HybridLoader](https://github.com/scottmudge/ComfyUI_MinimaxH3HybridLoader) @ `a44c69b0` | Lumifel, #minimax_h3_chatter | **DON'T SUPPORT** as a node; support the result as a model |
| 8 | [xmarre/ComfyUI-Spectrum-MiniMax-H3](https://github.com/xmarre/ComfyUI-Spectrum-MiniMax-H3) @ `7df883bb` | Kajan, #minimax_h3_chatter | **FRICTION**; post-v1 engine gate, not delivered in v1 |
| 9 | [slmonker/selflift-Avatar](https://github.com/slmonker/selflift-Avatar) @ `460f8862` | madlyR, #minimax_h3_gens | **BLOCKED BY SCHEMA**; don't support yet |
| 10 | [ckinpdx/ComfyUI-MMH3Tools](https://github.com/ckinpdx/ComfyUI-MMH3Tools) @ `b37370ac` | roycho00087, #minimax_h3_gens | **BLOCKED** (looping sampler); **FRICTION** (attention nodes) |

**Catalogued but not deep-dived** (mechanisms from READMEs unless noted): attention and speed — [Zironic/H3-Optimizations](https://github.com/Zironic/H3-Optimizations), [ethanfel/ComfyUI-PlagueKind-Nodes-only-sparse](https://github.com/ethanfel/ComfyUI-PlagueKind-Nodes-only-sparse), [fblissjr/ComfyUI-h3-explorations](https://github.com/fblissjr/ComfyUI-h3-explorations), [alisson-anjos/ComfyUI-BFSNodes](https://github.com/alisson-anjos/ComfyUI-BFSNodes); long video — [ethanfel/ComfyUI-MiniMaxH3-Contex-Loop](https://github.com/ethanfel/ComfyUI-MiniMaxH3-Contex-Loop), [Jalen-Brunson/ComfyUI-HybridWindows](https://github.com/Jalen-Brunson/ComfyUI-HybridWindows), [roycho87/geiru_context_suite](https://github.com/roycho87/geiru_context_suite); audio — [Adudeguyman/ComfyUI-H3-AudioRefine](https://github.com/Adudeguyman/ComfyUI-H3-AudioRefine), [T8mars/comfyui-minimax-h3-audio-T8](https://github.com/T8mars/comfyui-minimax-h3-audio-T8); motion — [tazmannner/ComfyUI-H3-FastDerope](https://github.com/tazmannner/ComfyUI-H3-FastDerope). The schema/line contradictions in the earlier end-state doc are recorded under **Corrections** below.

## References

### Corrections to the earlier end-state doc

- It cites a **1,131-line** schema with sha `d2ab3e03`. The live files are **1,125 lines (`002d2fee`)** in Steerable-Motion and **1,068 lines (`e4248493`)** in astrid-agent; the agent copy **lacks `occurrences`**. **[V]**
- It says `weights:*` overlap is compared "by prefix". It is **exact string equality**, plus the literal `weights:*`. **[V]**
- The "one dynamic axis per binding" assumption is under strain: RefMod uses reference time × progress, and MAINodes' DyRoPE uses block × sigma. Block depth is **not v1**, but at least five of the ten expose a block range, nearly always as a fixed selector rather than an animated axis.
- The "every canvas frame has one sampled frame" assumption is broken on purpose by de-roping.

### Non-goals, even on an open platform

Two time-warps, chunk planners or sampler owners in one pass; forecasting a step while claiming a control ran on it; runtime core patches that outlive the job; checkpoint blending as a node, which changes what every LoRA and Dial was tuned on; all-in-one director suites, which are competing hosts rather than packs.

### Worked example

A proposed Tier 1 pack for discussion. It is **not frozen**: it is the candidate the `RS1` review evaluates before any format is persisted. It is complete at roughly fifteen lines, contains no Python, and never names a kernel, mask, normalization domain or backend.

```yaml
id: acme.phrase_pull@1
contributes:
  attention_term:
    query: video                        # query span, resolved from minimax_h3_layout
    key: {phrase: $phrase}              # key span
    op: logit_bias
    amount: $pull
    select: {blocks: [12, 40], progress: [0.0, 0.6]}
  signal_target:
    id: acme.phrase_pull.amount@1
    parameter: pull
    axis: clip_time
```

The host runs **collect → encode → pack once → freeze**: it resolves the spans *after* references are packed, sums the `pull` terms alongside RAMP's, applies at most one `share` per row, combines `mask_claim` holds by elementwise **`min`**, applies the backend choice, preserves any existing mask and cleans up after exceptions. The author never touches `optimized_attention_override`. A combination the host has not proven shows as `untested`; a genuine conflict refuses with a plain-language reason and a next step.

**`RS1.6` read the candidate as an outside author would (`E27`, 24 Dec 2026).** The vocabulary above is surface syntax and nothing more: it desugars onto the admitted footprint with **the contract's own verbs and no second dialect**, and the desugaring is the whole translation —

| Author writes | Admitted footprint | Translation |
| --- | --- | --- |
| `attention_term.op: logit_bias` | `footprint.writes[].mode: pull` | the contract's verb; pulls stack |
| `attention_term.op: gain` | `footprint.writes[].mode: share` | the contract's verb; at most one per row |
| `select.blocks: [12, 40]` | `patch_replace:dit/double_block/12`, `…/40` | the row-set surface the grammar already parses |
| `select:` naming no block | `optimized_attention_override` | every row, declared honestly |
| `mask_claim: {domain, hold}` | `mask_claims: [{stream, during, strength: 0}]` | a hold is a hard restriction; **`OH3-2` owns how holds combine** |
| `reference_entry: {asset, occurrence, …}` | an occurrence identity | **`OH3-2` owns the projections** |
| `signal_target: {id, parameter, axis}` | a Plan 149 binding target | unchanged field for field |
| `amount: $pull` | an inferred `parameters_schema` property | the host infers the type; an author never declares one |

**One screen is enforced, not described.** The fixture writes the pack above verbatim at eleven lines and the other three primitives at seven, four, five and five — zero Python — and the names `E27` bans are **rejected by name**, each with one remedy: `softmax`, the internal spelling of a mask (`attn_mask`, `noise_mask`, `mask_fn`, `mask_tensor`, `masked_fill`), a normalization domain, a backend matrix and a kernel. The four declared primitive names are author vocabulary, so the ban is on host internals: an author declares a **`hold`**, never a mask. The admitted rows go through the one admission module **unchanged** — no product edit was needed — and the four sentences hold on them: pulls add across two packs, one share composes with them on the same rows, a second share on intersecting rows refuses in **either declaration order** naming both controls and one remedy, and renaming or reordering a pack cannot move the compiled result. Proved by `astrid-agent` `tests/core/pack/test_tier1_one_screen_schema.py` (PR [banodoco/astrid-agent#1042](https://github.com/banodoco/astrid-agent/pull/1042)).

### Coverage of the cited sources

| Source | Where it is consumed | Limit recorded |
| --- | --- | --- |
| Steerable Motion `6448b39b` (`provider.schema.json`, `contributions.py`) | OH3-1, OH3-3 and every fixture | The schema is being merged and loosened; a late change redoes every consumer. `149-RS1` freezes the generic expression against disposable adapter fixtures, and `151-RS1` consumes that frozen revision — never the reverse — so the H3 adapter conforms rather than gating the generic freeze. |
| RAMP (`optimized_attention_override`, `ramp/nodes.py:207`) | OH3-3, the broker's first client | RAMP stands down whenever a mask is present; parity with its R18 behaviour must hold before composition is claimed. |
| Dials + Turbo (`weights:*` in `chain`) | OH3-2 owns the weight algebra | Same checkpoint hash is necessary, not sufficient; OH3-2 owns base-relative additive reduction, compatibility/order, multi-progress tensor checks, exception restoration and `RefMod Step Curve` conditioning evaluation, consuming R18's proven Turbo+Dials baseline. |
| RefMod (`54f93eb6`), Timed References (`da5a8859`) | OH3-2 occurrence registry | Three different mechanisms; identity unifies, representation does not. Never truncate references or collapse equal timestamps across unrelated domains. |
| MMH3Tools (`b37370ac`) Carry/Phrase | OH3-3 attention terms | The best-behaved attention code in the set, including correct chaining; its looping sampler still writes `noise_mask` and is refused. |
| TARA-H3 (`d0548fd7`), YCNodes (`efbe83f6`) | OH3-4 | Bias and Relay become terms; the JEPA guider, universal swap and tiled sampler are refused by name. |
| MAINodes (`bc8fb6df`) | Time-warp gate only | Replaces three core functions for the life of the process; refused as shipped. |
| Spectrum (`7df883bb`) | Post-v1 engine-speed gate | Any wrapper nested inside it is skipped on forecast steps; its benefit cannot be expressed as negative cost. Not delivered in v1. |
| SelfLift-Avatar (`460f8862`) | Refusal | A whole-sampler replacement; a host resolution plan only if demand is proven. |
