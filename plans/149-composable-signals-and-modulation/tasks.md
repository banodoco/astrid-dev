# Tasks — Composable signals and modulation

[Plan](plan.md) · [Inputs](inputs.md)

**Task ids:** MOD-1 through MOD-11, RS1 and R. Revised 22 December 2026 against rulings D1–D3 and the two independent reviews. No card is dispatched; the five Wave 1 investigation lanes under [Execution waves](#execution-waves) are the only authorized work.

**Critical path:** MOD-1 → MOD-2 → MOD-3 and MOD-4 → RS1 → MOD-5 → MOD-6 and MOD-7 → MOD-9 → MOD-11 → R. MOD-8 can proceed alongside the model adapters. MOD-10 can start on the documented interface and joins before MOD-11. The installed Dials path may determine the finish.

**Test inventory:** Extend the Agent's `tests/core/pack/test_public_capabilities.py`, `tests/packs/h3_av/test_provider_snapshot_integration.py` and `tests/packs/rendering/test_audio_reactive_colour.py` where present, and add `tests/core/pack/test_signal_contract.py`. Reconcile the pack's `tests/packs/steerable_motion/test_reference_contract.py`, SM-17 delivery tests and HP-4 timing cases against the chosen bases. The new selectors below are proposed tests. Confirm their homes, client commands and exact authorized worker recipe before dispatch, and re-run the [counterexamples](inputs.md#counterexamples-to-keep) on the selected revisions first.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| MOD-1 Identify the missing connections and keep one ledger | N | Authorized planning baseline | Dev evidence. One dependency ledger: upstream artifact, exact revision, passing or failing case, writer and first consumer, and whether it is shipped, staged, missing or rejected. Recheck the disputed Release 19 and 20 links before they are trusted. Carry the composition and cost counterexamples here from MOD-9, so call order and worst case are settled before the contract is written | Reconcile the five [counterexamples](inputs.md#counterexamples-to-keep) with actual code and receipts; reproduce the nested-counting bound (T22) and the ordered two-mix case (T23). Record one outcome per dependency and remove tasks already covered upstream | [ ] not started; Wave 1 P1 to P4 seed the ledger |
| MOD-2 Specify the smallest transferable result and the authoring surface | X | MOD-1 | Agent pack contracts and examples. Compare binding envelopes with storage options side by side, using one reference, two Dials and one colour effect, before choosing either. Define events, scalar samples, exact units, outside-range rules, capability negotiation and an address per use. Ship the authoring SDK `astrid/sdk/signals.py` (`@signal(kind=..., quantity=...)`, host-filled digests, rational timebase, provenance, settings and UI parameter controls, uncertainty `unknown`). Accept pack-owned pure operators inside `shape` as `{use: mypack.op@1, with: {...}, inputs: {...}}`. Register pack-namespaced targets with lowering presets (`scalar_per_frame`, `scalar_per_h3_group`, `constant_only`) plus a custom-lowering escape hatch. Add the local `draft` tier and `pack check` | Agent `python -m pytest -q tests/core/pack/test_signal_contract.py` rejects cycles, incompatible units and duplicate writers; two instances of one provider stay independent; an operator declaring I/O or undeclared randomness is refused; a draft runs locally and reports "application unobserved"; `pack check` lists every promotion requirement | [ ] |
| MOD-3 Produce editable signals | N | MOD-2 | Optional `rhythm` pack, not `understanding`. Read authorized selections, derive events and an envelope, accept drawn overrides and freeze provenance. Keep output audio and conditioning independent. Report phase and tempo only where they are measured, because a kick list is not a beat grid | Pack `python -m pytest -q tests/test_signal_sources.py` selects the second use, and tests silent analysis, source replacement, cache reuse under the analysis key and an unmodified soundtrack | [ ] |
| MOD-4 Prove timing with two consumers | X | MOD-2 | Steerable Motion timing fixtures and the deterministic colour adapter. Name the time authority for each source, and limit v1 exact sync to decoded audio at constant positive speed, constant frame rate and a single H3 pass; refuse optical flow, MIDI, VFR and live OSC by name. Use the HP-4 map and the existing marker renderer. Keep projection rules with consumers. Resolve colour collisions by advancing state for every event and emitting the final colour for that frame | Pack `python -m pytest -q tests/test_signal_projection.py` covers the impulse sweep, 120 to 124 padding and repeated frames without a refired event; Agent `python -m pytest -q tests/packs/rendering/test_audio_reactive_colour.py` checks decoded transitions and the collision policy; the RAMP and Omni cases record their refusals instead of approximating them | [ ] |
| RS1 Review the Plan 149 contract, at most 1 round | S | MOD-3, MOD-4 | Read-only. Challenge state ownership, time bases, optional dependencies, capability negotiation and whether the examples require host exceptions. Approve or reject `astrid.signal/candidate-1` and `binding_version: 2`, including pack-owned operators inside `shape` and pack-namespaced targets with lowering presets, because a late change would redo every consumer. No persisted format before this passes | Reproduce an ambiguous placement, a missing consumer and a held beat; walk the [T01 to T26 evidence bar](#149-rs1-evidence-bar-t01t26); record findings as rows `RS1.<n>` before any format is persisted | [ ] rounds used: 0 of 1, pending the owner's review budget |
| MOD-5 Resolve one request and replay it | X | RS1 | Steerable Motion request schema, provider resolution, managed inputs and socket assembly. Join SM-5 and PK-5 through public preflight. Refuse a dynamic binding sent to a scalar-only operation before submission, and keep the five identities apart: analysis key, observation digest, projection key, execution identity with resolved seeds, and attempt identity. Retry uses the frozen resolution; regenerate resolves the current project and needs fresh approval; bindings follow the song unless explicitly pinned | Pack `python -m pytest -q tests/test_signal_bindings.py` checks duplicate media, changed source, withdrawn provider, stale preview, missing pin, parity when all controls are neutral, and retry versus regenerate after a parent change (T16, T17) | [ ] |
| MOD-6 Apply a projected motion LoRA | X | MOD-5 | Optional adapter and pinned worker node. Carry Kent's published envelope from [audio_lora.py](https://github.com/Kentskooking/ComfyUI-MiniMaxH3-Experiment/blob/e5d518a8c27c945ec2995fa76873b1f7055cfe99/sampling/audio_lora.py#L349-L400) to the selected Ref2VA route without reanalysing music. Test token layout, phase window, static double application and base compatibility | Pack `python -m pytest -q tests/test_motion_envelope.py` compares constant, pulse, disabled and incompatible layouts against the published FL2VA example, and records the first unsupported model combination | [ ] |
| MOD-7 Qualify one timed Dial | X | MOD-5, SM-17 evidence | Dials subpack. Reuse the approved loader and one rack, and return missing provisioning to its owner. Prove DIAL-1 asset, DIAL-2 loader, DIAL-3 multiplicity through two independently edited rows, DIAL-4 representation by comparing host values with what the node parses and samples from the rack string, and DIAL-5 observed application | Pack `python -m pytest -q tests/test_timed_dial.py` verifies the five proofs and exact refusal when unprovisioned. A refusal leaves live proof open | [ ] awaiting a real loader and approved asset |
| MOD-8 Edit and inspect from either client | N | MOD-5 | Agent and App shot inspector, with the timeline owner. Show requested cues, effective spans, cost and remedies, and the same resolved binding after reorder, undo and reopen. Retake ([Plan 143](../143-retake-workflow/plan.md)) uses the public entry and needs resolved-request identity only, with no signal knowledge | Agent `python -m pytest -q tests/core/pack/test_public_capabilities.py` plus App replay: edit, undo, reorder, reopen and change only one connection from the other client (T25) | [ ] |
| MOD-9 Bound work and record observation | X | MOD-6, MOD-7 | Provider accounting and worker receipts. Coordinate CS-13 and RS1.5. Compute worst-case calls through ordered wrappers, including overlapping windows and fast paths. Keep the composition and cost counterexamples in MOD-1 and MOD-2 and implement the bounds here. Count Audio-CFG rather than running it | Pack `python -m pytest -q tests/test_signal_cost.py` checks 1, 2, 3 against 2, 4, 6 calls (T22) with a counting executor, refusal before over-budget work, and a mismatched attempt | [ ] |
| MOD-10 Test independent authorship | N | MOD-5 | Installed author documentation and fixtures. An outside author builds all three scenarios from the published documentation alone with zero core edits: a custom signal source of about ten lines, a multi-input custom operator that survives a song swap, and a new pack-namespaced target that appears in both the UI and agent discovery | Install each using published documentation only, without touching host or core files. Swap sources without changing consumers. Remove each pack and reopen prior takes. Diff the candidate against the base to prove zero core edits | [ ] |
| MOD-11 Qualify a complete shot | N | MOD-8, MOD-9, MOD-10 | One agreed worker. Use identical prompt, seed set, base, size, schedule and audio, and record the resolved seeds in the attempt identity. Compare stock, constant mean, aligned and half-beat-shifted controls, separately and stacked, including irregular cues, and add a constant-mean arm | Record cue error, motion, coherence, identity, audio policy, resolved seeds, actual calls, memory, retry and prior-take recovery. Require timing evidence against the shifted control before claiming musical response | [ ] needs live pins and approved budget |
| R Integrated review, at most 1 round | S | MOD-11 | Read-only. Review the installed result, failure modes, proof limits and handoff, and check that each completion claim is supported | Compare the editable shot and observed receipts against the [completion criteria](plan.md#completion), including the zero-core-edit authoring proof. Route unresolved findings before closing | rounds used: 0 of 1, pending the owner's review budget |

### Execution waves

**Wave 1** (authorized 22 December 2026): five CPU investigation lanes run in parallel, one EC2 host and one `proto/149/<lane>` branch each, `--workspace home`, `--tools on`, new files only, no pull requests into `release/18/*` or `task/140/*`, and each experiment records its own bases rather than one shared pair of pins.

| Lane | Work | Done when |
| --- | --- | --- |
| P1 Timing | Placement, slip, speed, 44.1 kHz at `24000/1001` and the HP-4 maps | Every exact and lossy boundary is named |
| P2 Consumers | Real Dials, Kent, RAMP and Omni math | Sampling, precision loss and call counts are recorded |
| P3 Identity | Duplicate rows, library, loader and receipts | Each collapse or refusal is located |
| P4 Analysis and custody | Synthetic clicks, cache reuse and both storage options | Producer removal and retention are tested |
| V1 Slice | One private fixture through every consumer below | The table reproduces from one command |

**V1 fixture:** 48 kHz kicks at samples 3,000, 8,000 and 17,000. Colour changes decoded pixels at frames 3, 8 and 17. Dials land in H3 groups 1, 1 and 2, with host values compared against the values the node parses and samples from the rack string. RAMP constant strength works, its midpoint-window miss is recorded and beat-following is refused. Context Smashing constant mixes work, including eligible stills, and generated-time beat binding is refused. The slice proves timing and honest refusal, not that Dials are installed or that the model responds to music, and its private format is deleted afterwards.

**Wave 2** (after Wave 1): one `astra` contract owner publishes the candidate revision. The rhythm producer, the colour consumer, Dial and LoRA lowering, and an independent author then build against that revision in parallel. A change to the candidate updates its version and replays the consumers deliberately; private interpretations are not reconciled at the end.

**Wave 3 — RS1:** no persisted format before the RS1 row above accepts it, using the evidence bar below.

**Integration gate:** starts when the SM-5, SM-7a, SM-8, SM-16 and SM-17 evidence has landed or been accepted as a base, not when the calendar reaches a freeze date.

**GPU gate:** needs a real loader, an approved asset and a separate budget. If aligned and half-beat-shifted cues look the same, the music-driven motion claim is dropped.

### 149-RS1 evidence bar (T01–T26)

These extend the five counterexamples in [inputs.md](inputs.md#counterexamples-to-keep); the review requires each to be reproduced on the candidate revision before the format is frozen.

- **T01** Same WAV placed twice, selecting samples `[96000,144000)` on the second — exact second occurrence, never asset-only resolution.
- **T02** Same provider, same asset, two independent Dial rows — separate authored identities and effective applications.
- **T03** Two different assets through repeated lowering or port identities — no materialization collision.
- **T04** 48 kHz kicks at 3000, 8000, 17000 — colour frames 3, 8 and 17, with correct H3 group lineage.
- **T05** 44.1 kHz source at `24000/1001` fps with boundary-adjacent events — no intermediate millisecond rounding.
- **T06** Compressed audio with a known decoded start offset — matching decoded timeline or explicit unsupported status.
- **T07** VFR source with irregular presentation timestamps — timestamp-aware mapping or refusal.
- **T08** Slip without a duration change — reproject against the changed source region.
- **T09** Speed change and trim — correct transformed mapping and coverage-aware reuse.
- **T10** HP-4 `[0,1,1,2]` — repeated scalar with no duplicated event.
- **T11** 120 visible frames to 124 sampled, sweeping every visible impulse — exact native reduction and an explicit padding policy.
- **T12** Two events in one output frame — declared collision behaviour with preserved lineage.
- **T13** Constant scalar against an equivalent constant signal — same effective coefficient and equivalent supported execution.
- **T14** Dynamic binding sent to a scalar-only operation — refusal before submission.
- **T15** Parent song moved between preview and submit — stale resolution detected before execution.
- **T16** Retry after a parent source change — the original frozen resolution or an explicit refusal.
- **T17** Regenerate after a parent source change — a new effective resolution and appropriate approval.
- **T18** Producer removed after measurement — the retained observation stays inspectable.
- **T19** Consumer removed after a completed take — the prior take is retained and a new execution names the remedy.
- **T20** Correct preview with an ignored application — no applied receipt.
- **T21** Prior-attempt receipt replayed — refusal.
- **T22** Nested counting executor — correct 1, 2, 3 against 2, 4, 6 bounds.
- **T23** Two blend fields with an ordered A/B swap — one reducer, distinct identities and a correct report.
- **T24** Silent analysis-only song — no unintended guide, conditioning or soundtrack change.
- **T25** Agent and App edit, reorder, undo and reopen — identical resolved binding and unaffected unrelated controls.
- **T26** Missing model or loader, or mismatched node class — precise refusal before any live capability is claimed.

### Plan 140 cases dispatched

Six cases were sent to the Plan 140 owner on the [steerable-motion lane board #4869](https://github.com/banodoco/astrid-dev/issues/4869) as current scope: zero new cards, fields, gates or review rounds.

| Card | Case |
| --- | --- |
| SM-5, SM-7a | Strength refuses an object, a numeric string, a boolean, an out-of-range number and an unpermitted null. Never default or coerce. |
| SM-5 | The same media used twice stays two occurrences. |
| SM-9 | Unsupported saved rows are preserved, with an explicit reset. |
| RS1.5, SM-8 | Evidence matches request, attempt, provider and effective row, not just the number. |
| SM-16, SM-18 | Ordered A/B through one reducer, with exactly two public mixes. |
| SM-17 | Reconcile `h3_av.library` with `steerable_motion.library`, and report the real loader and asset status. |

Untouched by these cases: `provider.schema.json`, the timeline schemas, track kinds, `rack.yaml`, RAMP anchors, curve arguments, the default bundle and SM-11's GPU scope. Plan 149 does not delay a December 25 to 26 freeze, and cannot secure that date either.

### Changes while upstream work is moving

At MOD-1 and again before each join, update the single dependency ledger with the upstream artifact, exact revision, passing or failing case, owning card and consumer. Do not copy upstream tasks. A staged change that solves a case replaces local implementation with a regression test. A conflict goes to the existing writer with the failing input and proposed adjustment. Preserve accepted scope until that writer agrees.

For the HP-4 example `[0, 1, 1, 2]`, both held frames read the same curve value. Recovery chooses `[0, 1, 3]`. An event keeps its identity across the hold. Test that neither padding nor overlapping window context creates an extra beat. Until those routes qualify, keep the single-pass restriction visible at preflight.
