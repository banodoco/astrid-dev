# Release 19 — plan readiness and the Plan 106 FI-6/7/8 disposition

**Verdict:** drafting only, 19 Dec 2026. This record settles the readiness questions the [scope-release procedure](../../../agent/shared/workstreams/scope-release.md) Steps 5–8 raise for Plans 24, 41 and 106 while [Release 19](../../19.md) stays `State: Draft` and every lane brief stays `prepared`. It grants no start, no lane launch, no product probe, no migration, machine or spend; every such decision stays with the owner.

**Why it exists.** The GPT-6.3 [Astra sense check](r19-three-lane-sense-check.md) returned HOLD with four blocking findings. Finding 2 makes the Plan 106 trim conditional on an *explicit FI-6/7/8 disposition* mapping each discarded obligation to landed evidence or a named successor acceptance gate, before any consumer starts. Finding 1 makes the editing contract the shared critical path and freezes it before downstream integration. This record answers both at the plan-page level, using the Gemini 4 Neon audit as non-blocking input. Sources read at astrid-dev `56c514c3`: [the release page](../../19.md), the three lane briefs, and the plan, tasks, inputs and investigation of Plans 86, 76, 24, 41 and 106 together with the successor-plan task tables cited below.

---

## 1. Plan 106 — explicit FI-1 … FI-10 disposition

Requirement (Astra Finding 2): *map each discarded obligation to landed evidence or a named successor acceptance gate before a consumer starts*. "Keep" rows remain in the trimmed [Plan 106](../../../plans/106-creative-foundation-investigation/plan.md); "Fold" rows leave the plan and are covered by the named owner and its gate. Plan 106 stays read-only and Dev-only throughout; the trimmed investigation runs **FI-1, FI-3, FI-4, FI-9, FI-10 and R ≈ 3–4 engineering days** (down from 8–12), re-estimated after FI-1.

| Row | Obligation | Disposition | Named owner / landed evidence | Successor acceptance gate |
| --- | --- | --- | --- | --- |
| FI-1 | Pin shipped/candidate sources; select trace journeys | **Keep in trimmed 106** | The trimmed investigation's own first step (`0.5–1 d`); produces the source tuple | The source/installed matrix Plan 100 NF-1 consumes |
| FI-2 | Trace resource/edit authority and domain semantics | **Fold — covered** | [Plan 100](../../../plans/100-language-independent-foundation/plan.md) NF-3 (versioned worker/lifecycle/timeline boundaries and the minimal cross-domain envelope); [Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) AOT-4/AOT-5 staged conversion; [Plan 136](../../../plans/136-shot-windows-and-sound/plan.md) carries the shared-shot boundary | Plan 100 NF-3 and its RS1 contract/ownership review |
| FI-3 | Audit public SDK, shell and view replaceability | **Keep in trimmed 106** | Feeds [Plan 24](../../../plans/24-liquid-workspace/plan.md) view replaceability and [Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) AOT-5c (App read and inspection) | Plan 24 LW-2 (component definition/instance contract) and LW-4 (view swap) |
| FI-4 | Trace contribution and operation discovery | **Keep in trimmed 106** | Feeds the [Plan 18](../../../plans/18-timeline-editing/plan.md) Phase A named commands (Plan 18 is deferred to Release 20) and Plan 41's operation vocabulary | Plan 18 Phase A (Release 20) and Plan 41 (41-1, 41-2, 41-6) |
| FI-5 | Audit state ownership, session targeting and recovery | **Fold — covered** | [Plan 35](../../../plans/35-one-home-for-user-state/plan.md) (one home for user state) plus [Plan 46](../../../plans/46-agent-workspace-operations/plan.md) (agent workspace operations); [Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) AOT-4/AOT-6c recovery and rollback | Plan 130 AOT-6c rehearsal and the release-qualification "Installed rollback and update" claim |
| FI-6 | Trace extension build, trust and activation | **Fold — covered** | [Plan 78](../../../plans/78-live-custom-element-editing/plan.md) RF.1/D2 as the trusted local authoring scope and [Plan 41](../../../plans/41-agent-managed-tools/plan.md) as its client; [Plan 15](../../../plans/15-openshell-safe-execution/plan.md) isolation/bridge; [Plan 47](../../../plans/47-pack-stress-tests/plan.md) demanding pack qualification | Plan 78 R (RF.1/D2) plus Plan 41 RS1 (author/test/update boundary and trust scope) plus the reviewed Plan 15 bridge |
| FI-7 | Audit media, rendering, clocks and performance | **Fold — covered** | [Plan 75](../../../plans/75-fast-saving/plan.md) executable performance baselines, representative corpus and regression thresholds; [Plan 130](../../../plans/130-adopt-open-timeline-format/plan.md) AOT-5a/AOT-5d renderer and parity; [Plan 86](../../../plans/86-the-timeline-feels-fast/plan.md) interactive timing; [Plan 132](../../../plans/132-faster-cloud-takes/plan.md)/[54](../../../plans/54-warm-latency/plan.md)/[55](../../../plans/55-local-speed/plan.md) generation timing | Plan 130 renderer/parity acceptance, Plan 86 TF-3/TF-4, and the generation-speed latency breakdown |
| FI-8 | Trace lifecycle, process, agent and deployment seams | **Fold — covered** | [Plan 101](../../../plans/101-native-astrid-application/plan.md) (one native Astrid application); [Plan 100](../../../plans/100-language-independent-foundation/plan.md) NF-4/NF-6; the provider boundary in Plans 132/54/55 | Plan 100 NF-5 (independent client/worker and parity handoff) and the Plan 132 custody chain |
| FI-9 | Design independent-tool and second-domain witness | **Keep in trimmed 106** | Consumes the folded rows' outputs (Plan 100 NF-2/NF-3, Plans 78/41, Plans 24/130) instead of 106's own lanes | Plan 100 NF-2/NF-3: the witness specification and negative corpus become Plan 100's inputs |
| FI-10 | Reconcile findings and prepare the decision pack | **Keep in trimmed 106** | `0.5–1 d`; the keep/reuse/remove ledger, alternatives and work-routing table | Plan 100 NF-1 (accept the investigation handoff and refresh drift) |
| R | Independent review round | **Keep in trimmed 106** (`one round; owner confirms`) | Reviewer challenges source, proposed removals, trust/authority and overlap per the run contract | Findings and owner dispositions recorded before Plan 100 NF-1 |

**Effect.** No obligation is silently dropped: FI-2, FI-5, FI-6, FI-7 and FI-8 each name a landed successor plan and the acceptance gate that must pass before a consumer (Plan 100 NF-1 onward, Plan 24/41, Plan 130 AOT-6) starts. FI-9's dependency is rewired from 106's own lanes to the successor plans, so the witness and negative corpus it designs are still produced. This satisfies Astra Finding 2.

---

## 2. Plan 24 — provisional effort, exact dependencies and LS-001 acceptance

Plan 24's `Estimate` and `Review rounds` are `TBD`; its four cards ([LW-1…LW-4](../../../plans/24-liquid-workspace/tasks.md)) are outcomes, not costed units. Provisional figures below are planning estimates, to be confirmed at LW-1 and by the owner; they reuse the App's real views and add no second state owner.

| Card | Outcome | Provisional effort | Exact dependencies | Acceptance (LS-001 closure evidence) |
| --- | --- | --- | --- | --- |
| LW-1 | Inspect actual layout, state, gesture and mounting constraints of the real views | 2 d | Pinned App source only: the real `TimelineEditor`, `PreviewPanel`, `PropertiesPanel` and the existing two-pane example; no product change | Reproduced constraint notes with pinned paths; no acceptance claim yet |
| LW-2 | Portable definition/instance contract and adaptive size protocol (min/compact/expanded, mount/unmount, stable identity), plus the persistent mounted portal/slot registry with per-player surface ownership | 4–6 d | LW-1; the App's real editor views (App UI over `PreviewPanel`, **no engine and no contract freeze** — Move C); compatible [Plan 04](../../../plans/04-concurrent-edits/plan.md)/[06](../../../plans/06-packs/plan.md) outputs (Plan 18 is deferred to Release 20); the chosen 2D layout library | Stable identities; the protocol runs on real views (definition ≠ instance); two or more live `<video>` players keep decoders and gestures across moves; a wrong size or a failed mount is refused, not silently accepted |
| LW-3 | Reversible move, resize, Full Screen (hide every sibling; restore only the siblings it hid) and saved layout, plus conversational agent layout operations driving the same operation vocabulary | 6–8 d | LW-2; Plans 04 and 06 compatible outputs; one writer per shared function | Rearranging, resizing and full-screening the real player, timeline and inspector keeps playback, edits, selection and project authority; the layout saves and restores |
| LW-4 | Second creative domain, side-by-side player audio/focus, mobile/compact sizing and recovery proof | 5–7 d | LW-3; the Plan 45 (connections) boundary; a chosen distinct-domain view | A genuinely different domain component hosts under the same contract **without modifying the main editor shell**, and side-by-side players auto-solo audio with keys routed to the focused player; invalid sizes and failed mounts recover without corrupted creative work |

**LS-001 acceptance criteria (verbatim, [the gap](../../../vision/gaps/LS-001-portable-components.md)).** *"Rearrange the real player, inspector and timeline; retain playback, editing, selection and recovery state; save/restore the layout. Then host a genuinely different domain component using the same contract, without modifying the main editor shell."* Mock UIs and a different mock shell do not evidence this.

**TBDs settled here:** (a) the exact dependency set is Plans 04/06 plus the App's existing layout/state seams — **Plan 24 is App UI over the real `PreviewPanel` and starts with no engine and no contract freeze (Move C)**; (b) the reviewed Plan 102 TE-1 boundary and the Plan 130 staging result are the **Release 20** engine seam behind the atomic `130 + 102` Rust+WASM cutover, and gate no Plan 24 card; (c) the 2D layout library choice is deferred to LW-1 and must reuse the App's existing layout/state seams, with no new global state owner, and is confirmed by the owner. No `TBD` in the plan page is left unresolved.

---

## 3. Plan 41 — provisional effort, scope-readiness audit and LS-005 acceptance

Plan 41's task table is a draft (`Estimate: TBD`; `Scope decision: Pending`). The audit below converts each card into a costed, dependency-bounded unit; cards start after Plan 24's component/slot definition — the post-`LW-1` engine freeze gate is removed, since Plan 41 is sequence-bound to Plan 24, not to the engine (Astra Finding 1, amended 19 Dec 2026).

| Card | Outcome | Provisional effort | Exact dependencies | Acceptance (LS-005 closure evidence) |
| --- | --- | --- | --- | --- |
| 41-1 | Identify missing agent-facing operations in current pack authoring, tests and updates | 2–3 d | Pinned Agent/App source and Plans 06/17/78/100; Plan 24's component/slot definition | A source-backed gap list with real success and negative cases |
| 41-2 | Implement narrow create/adapt/test/preview and proposed activation on existing extension interfaces | 5–7 d | 41-1; Plan 24's component/slot contract; Plan 78 trusted local authoring scope; Plan 100 resource/operation boundary | A tool authored, compiled and previewed through public seams; activation auto-swaps **inside existing grants** (disclosed, never silent), bounded by the owned **error boundaries + 1-click safe-mode revert** exit gate |
| 41-3 | Track dependency versions; propose tested repairs when upstream changes | 3–4 d | 41-2; [Plan 57](../../../plans/57-pack-database-extensions/plan.md) extension state and migration | A compatibility check and a tested repair proposal |
| 41-4 | Demonstrate creation, real creative use, a later breaking update, refusal and rollback | 3–4 d | 41-3 | The Plan 41 completion list, including refusal and rollback negative cases |
| 41-5 | Whole React tool and an alternate view of the same resource, modified live, returning to default, on the single trusted-local Plan 78 witness | 4–6 d | 41-4; Plan 100 resource contract (Plan 46 open/bind, hosted [Plan 101](../../../plans/101-native-astrid-application/plan.md)/[47](../../../plans/47-pack-stress-tests/plan.md) and Plan 15 execution-elevation are deferred to Release 20) | Same resource IDs, revisions and undo across views; a bad build or mount retains the last working version; denied grants and incompatible versions refuse |

**Scope-readiness audit.** Every card starts after Plan 24's component/slot definition and Plan 100's resource/operation boundary — the post-`LW-1` engine freeze gate is removed. The plan promises **no silent arbitrary execution or unchecked self-update**; it reuses Plan 06 installation and the reviewed Plan 15 isolation/bridge, and it must **not present Plan 78's trusted local authoring as a sandbox**. It adds no competing pack manager. `41-5` is the true gate on the R19 scope, exercised on the single trusted-local Plan 78 witness; hosted delivery (Plans 101/47) and Plan 15 execution-elevation are deferred to Release 20, so Plan 41 closes on cards 41-1…41-6 in R19.

**LS-005 acceptance criteria (verbatim, [the gap](../../../vision/gaps/LS-005-agent-managed-tools.md)).** *"For a real creative task, an agent creates or adapts a narrow tool, tests it, shows its source and permissions, and requests approval to activate it. On a later breaking dependency change, it proposes a tested repair and can revert safely. Broken, malicious and incompatible cases do not lose work or acquire execution rights."*

---

## 4. Astra cutover boundary (the meta rule this release inherits)

Astra's sense check states the release-boundary rule for the whole programme:

> **Make R19 migration-compatible, not migration-dependent — run on existing Astrid rails unless `T1` + `interoperable-packs` pass shadow qualification before R19 activation.**

Its consequence for this draft: Release 19 proves the experience on the **existing** rails. Plan 130 ships against the existing engine and Stage-AOT adapts readers and renderers in place; Plan 102 keeps only its reviewed TE-1 boundary and inherited performance gates, with its implementation staged to Release 20; Plans 24, 41, 78, 86 and 76 run on today's filenames, APIs and contracts. Any surface that would become *migration-dependent* is held behind the `T1` + `interoperable-packs` shadow qualification gate and is not activated by Release 19 preparation. This is the same boundary Astra Finding 4 records, kept here so later readers see the rule and its gate in one place.

---

## 5. Backlog blind spots (tracked follow-ups)

Gemini 4 Neon records two backlog blind spots. One is **now owned** (containment, resolved 19 Dec 2026); the other stays **unowned** and is routed to the owner for future scoping, naming the adjacent owners that already touch it.

1. **Audio UX and A/V preview craft** — waveforms, volume/fade envelopes, level meters and audio-synced scrubbing. Within Release 19 this is only touched indirectly by Plan 130 AOT-5d (audio parity comparisons in the renderer bridge); no plan owns the interactive audio-editing experience. Adjacent owners: Plan 130 (audio parity), Plan 86 (playback/scrub measurement, whose audio stand-ins may expose a gap). **Follow-up:** owner scoping decision; route to a future project, no number assigned.
2. **Molten failure containment and recovery UX — now owned by [Plan 41](../../../plans/41-agent-managed-tools/plan.md) (resolved 19 Dec 2026).** UI error boundaries, safe-mode rollback and one-click recovery when an agent-built component crashes an active session are an **owned Plan 41 exit gate** for the scoped-grant auto-swap: a failed extension is contained and never strands the creator ([liquid-software pillar](../../../vision/pillars/liquid-software.md#real-time-functionality)). Adjacent owners stay [Plan 15](../../../plans/15-openshell-safe-execution/plan.md) (isolation and the reviewed bridge) and [Plan 24](../../../plans/24-liquid-workspace/plan.md) (mount-failure refusal). The [molten-workspace brief](../briefs/molten-workspace.md) records the ruling. **No longer an unowned blind spot.**

---

## 6. What stays with the owner

- **Accept or send back** the fold of Plan 86 and the lane assignment of Plan 76 recorded on the [release page](../../19.md#rulings), and these Plan 24/41/106 readiness findings.
- **Confirm** the review-round counts each plan still holds provisional (`Plan 24`, `Plan 41`, `Plan 86` and `Plan 76` each name a recommended maximum; Plan 106 recommends one round).
- **The go.** Placing these plans in a lane authorizes no start. Release 19 stays `Draft`; all three lanes stay `prepared`; nothing runs until the owner records the go under the standing gates.
