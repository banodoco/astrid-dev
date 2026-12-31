# Tasks — Managed Render Recovery

[Plan](plan.md) · [Inputs](inputs.md) · [Scope review](evidence/scope-review.md) · B: [Plan 162 — Dependable Execution Across Astrid](../162-dependable-execution/plan.md) · C: [Plan 163 — Process Ownership Architecture](../163-process-ownership-architecture/plan.md)

Eight work cards, `RS1` and `R`, for scope **A** only: the default dependable managed macOS render, as the owner asked for it. Staged and `queued`, **Unassigned**, with no go, no priority, no release membership, no contribution request and no start. Nothing here authorizes execution, no card weakens a guarantee, and where A cannot be met without weakening one, the affected path stops and returns to the owner ([inputs.md](inputs.md#owner-decisions)). **B** and **C** now exist as their own records ([Plan 162 — Dependable Execution Across Astrid](../162-dependable-execution/plan.md), [Plan 163 — Process Ownership Architecture](../163-process-ownership-architecture/plan.md)), which changes nothing on this page: no card here waits on them, none may be satisfied by them, and neither record may edit a file or pin this plan owns. **The outcome is general.** Every card targets the default managed macOS render path and proves it on generated fixtures; the owner's original v10 project and its film are acceptance receipts (D5) given on their own machine, never this plan's fixture, and no fixture, check or code path may encode the owner's project, media, naming, paths or machine.

**Task ids:** RR-1 to RR-8, RS1, R. **Critical path:** RR-1, RR-3, RS1, RR-4, RR-5, RR-6, RR-7 (the v10 window, then the film, then the next job), RR-8, R. RR-2 is the bounded readiness, fence and logging repair — independent of the pin, the witness and RS1 for its fixtures and receipts, but its shared `services.py` write takes the accepted aligned Agent+Runtime pair; RR-1 and RR-3 are the only things RS1 reads. **Test inventory:** the existing files this plan touches are named per card below — in astrid-runtime `tests/test_darwin_scope_admission.py`, `test_darwin_service_launch.py`, `test_darwin_service_l9.py`, `test_service_stop.py`, `test_render_terminal_admission_retry.py`, `test_render_observer_binding.py`, and in astrid-agent `tests/core/execution/test_render_scope_launch.py`, `test_render_scope_cleanup.py`, `test_render_storage.py`, `test_remotion_host_session.py`, `test_direct_helper_parents.py`, `test_deferred_remotion_startup.py`, `tests/test_script_runner.py`, `tests/packs/rendering/test_render_facade.py`, `test_render_export_task_adapter.py`, `test_ffmpeg_window_support.py`, `test_ffmpeg_elements.py`, `test_ffmpeg_layers.py`, `test_ffmpeg_text.py`, `tests/core/rendering/test_artifacts.py`, `test_profile.py`, `tests/sdk/test_darwin_foreground_task_pair.py`. Every new file named here is a permanent fixture or record home, not scratch.

**Keep the table whole:** workflow tools read only the rows directly under the header, so give each row its own bare id (`RR-3`, not a link, and never an id used above), put no blank line, note, phase heading or status history inside the table (write those below it), and write no `|` in a cell, escaped or not (write `or`). The `task-table-integrity` check enforces this on changed task files.

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| RR-1 Pin the pair, own both pins, and establish the missing guarantee: collision inventory, the four 7a topologies as a portable CPU fixture, a generated Agent pair fixture wired into its own collected test module and run on both managed entries, the affected red, the observed joined comparison, and the reachable direct-helper inventory. Sole pin writer. | N | none for the inventory half; its own accepted landing for the joined half | astrid-dev inputs.md Source identities, astrid-agent runtime.lock.json, astrid-runtime tests/astrid-agent.pin; new astrid-runtime tests/test_darwin_ownership_portable.py, astrid-agent tests/helpers/foreground_pair.py and its new collected module tests/core/execution/test_foreground_pair_fixture.py; the existing tests/sdk/test_darwin_foreground_task_pair.py is run here and never authored, and the reachable helper repair is RR-4's | Fixture, helper-wiring, inventory and native commands with three stage-specific oracles, RR-1 below | [ ] |
| RR-2 Withdraw readiness before any blocking cleanup on both terminal refusal paths, fence late writers, and bound the pipe log reader so a descendant holding the write end cannot block close, join or the retirement that follows. Independent of the pin, the witness and RS1 for its fixtures and receipts. | X | RR-1 (its fixture home only), and the accepted Plan 38/87 aligned pair before its shared production edit | astrid-runtime runtime_protocol/services.py, tests/test_darwin_scope_admission.py, the portable fixture, new native tests/test_darwin_ownership_native.py, and the peer modes added to the existing native tests/test_darwin_service_launch.py | Runtime selectors, new cases in existing files, and two non-deferrable native receipts, RR-2 below | [ ] |
| RR-3 Prove the simplest enforceable lifecycle before anything is built on it: one render, no competing admissions or waits, cancel and drain before sealing, then the admission and acknowledgement order under a late spawn, a crossed exit or freeze, a lost acknowledgement and a live encoder, with a fresh supervisor and a fresh lease. Proof only, no production file. | S | RR-1 (inventory and fixtures for the pre-pin half; the accepted pair for the native witness); shares tests/test_darwin_scope_admission.py with RR-2, whose edit lands first, and is otherwise independent of RR-2 | new astrid-runtime tests/test_darwin_ownership_native_probes.py, additions to tests/test_darwin_scope_admission.py, new astrid-agent tests/sdk/test_scope_exchange_experiment.py, record evidence/lifecycle-record.md; production files read-only | Native witness, the admission cases, the agent exchange experiment, RR-3 below | [ ] |
| RS1 Review stop after RR-1 and RR-3 (at most 1 round). Reads the pin set, the affected red, the observed joined comparison and the native lifecycle proof together, before RR-4 or RR-5 changes a production file, because a late finding would redo both. The budget is not agreed yet (D2), so no round runs until the owner confirms. Findings become rows RS1.1 and later, directly below this row. | S | RR-1, RR-3, and the owner's D2 confirmation | read-only | The [review workstream](../../agent/roles/manager/review.md) on that integrated result, with the claims checked against the code rather than against a CPU stand-in | rounds used: 0 of 1 |
| RR-4 Reuse the existing operation rather than build one: both managed entries launch, register, clean up and wait through the existing acknowledged scope, with the target reserved before spawn, approval required before resume, one wait reported once after proven retirement, cleanup and its original reason kept, and a demonstrated reachable helper gap repaired through that same operation, not beside it. | X | RS1; RR-1's pins for the joined proof | astrid-agent custody_broker.py, task_scope.py, generic_host.py (both entries), host_bootstrap.py, domain_timelines.py, render task_adapter.py, remotion_host_session.py; new tests/core/execution/test_gated_launch_resume.py, test_wait_retirement_once.py, with the reachable helper repair in tests/core/execution/test_direct_helper_parents.py | Named selectors, the one integration case the lane mark drops, and the native pair rerun, RR-4 below | [ ] |
| RR-5 Order cancellation and shutdown and refuse unsafe replacement: cleanup notified and the seal acknowledged before the census closes stdin, whole-tree cleanup with no detached writer surviving, a second admission on the same launch succeeding, and ownership, evidence and accounting kept — with a fresh supervisor or a fresh lease refused until absence is proved, and the reachable survivor path left untouched until the Lead identifies the accountable custody contract holder, coordinating with Plans 38 and 54/55, before any retirement edit. No browser-lifetime change. | X | RS1; RR-2 (services.py); RR-4 (the order and the one wait) | astrid-runtime runtime_protocol/services.py, render_observer.py, tests/test_darwin_service_launch.py, tests/test_darwin_service_l9.py; astrid-agent generic_host.py cancel path, host_bootstrap.py, remotion_host_session.py and remotion_frame_owner.py (reachable refusal only); new tests/core/execution/test_render_cancel_live_encoder.py | Production-path replay of RR-3's scenarios, the reacquisition pair with an explicit empty lane mark, and a native receipt, RR-5 below | [ ] |
| RR-6 Prove the managed smoke on the real installed supervised pair: managed render, cancellation with no surviving writer, a next job on the same pack-host launch identity and a clean shutdown, with the agent commit, the Runtime the installation actually imports and the App build recorded. The receipt is required before RR-7's private legs and before RR-8. | N | RR-4, RR-5 | new astrid-agent tests/core/execution/test_managed_smoke_next_job.py with the render-scope and export-adapter files; astrid-runtime test_render_terminal_admission_retry.py, test_service_stop.py | Generated fixture check, the mandatory installed receipt and the native rerun, RR-6 below | [ ] |
| RR-7 Land the timing check and the three owner legs, separately and in order: the F55 timing gate consumes the separately owned verified fix on the real encode surface and repairs no guard and runs in parallel, but its green result is required before the window; then the original v10 window receipt, then the full 11,953-frame film (about 8:18), then a next job on the same pack-host launch identity — no fallback at any leg. | N | RR-6's installed receipt and D5 for the window, plus the timing gate's green result; the window receipt and D5 for the film; the film for the next job | astrid-agent ffmpeg renderers command.py (consumed, not authored); new tests/packs/rendering/test_flat_window_timing.py, test_guarded_window.py, tests/core/execution/test_full_export_structure.py; the ffmpeg and render-facade files | Two fixture checks runnable anywhere, plus three private legs that never enter CI, RR-7 below | [ ] |
| RR-8 Requalify on the frozen pinned result and audit it for elegance before R: rerun the permanent regression — native pair, both adapters, the portable topologies, the installed smoke — and record every leftover, dead or duplicated path and each conditional branch as applicable or not applicable. No new fixture set, no permanent check and no owner media removed; the only deletion is scratch its own authors added in a disposable workspace. | N | RR-1, RR-2, RR-3, RR-4, RR-5, RR-6, RR-7; D2 for R | no production file; the frozen result and the plan record | The narrow permanent selections rerun with their executed ids read back, then R, RR-8 below | [ ] |
| R Review rounds (at most 1 round, agreed with the owner; not agreed yet at D2). Independent final review after RR-8 of the frozen result and the three owner legs, before anything is published or closed. Findings become rows R1.1 and later, directly below this one. | S | RR-8 and D2 | read-only | Rounds per the [review workstream](../../agent/roles/manager/review.md), run by the plan's manager: a missing receipt, a CPU-only joined result or an unjoined adapter is a finding, not a pass | rounds used: 0 of 1 |

**Routes, and why.** `N` carries what is specified, mechanical or observed: RR-1's inventory, fixture homes and pin, RR-6's installed smoke, RR-7's consumed timing check and its receipts, RR-8's rerun and audit. `X` is used only where the reasoning is coupled and non-obvious — RR-2's readiness-withdrawn-before-the-blocking-sweep ordering and its late-writer fence, RR-4's one launch, registration, cleanup and waiter operation composed across both adapters, RR-5's cancel, shutdown and reacquisition order — and `S` only where an unresolved design choice *is* the work: RR-3's simplest enforceable lifecycle, and the two review rows, because a review is judgment rather than implementation. A card's route sets model and effort only; it never adds or removes a review, and reviews are the `RS` and `R` rows. Per the [run contract](../../agent/shared/run-contract.md#routing-and-bindings), an `X` or `S` lead delegates bounded research, reading, mechanical edits and running checks to `N` helpers and keeps the judgment and the final change itself, so an `X` card's routine half — fixture homes and cases, the collision inventory, running the named selections, recording receipts — is `N` work, with only the ordering, composition and refusal judgment staying with the lead. Routes are dynamic: an `N` card that misses the same acceptance check twice re-routes to `X` with its notes, escalation is one step at a time on a stated reason, and a card drops back down once the hard part has passed ([Assess task difficulty](../../agent/shared/workstreams/assess-task-difficulty.md)). This file names route labels only; the run's `run.yaml` resolves model and effort bindings at dispatch, and nothing here copies one. Scope is a forecast of files and shared contracts, not an exhaustive list. The worker explains unexpected supporting edits, and whoever accepts the work checks the actual diff against the outcome, the proof and the restrictions below.

## Generated fixture coverage on both managed adapters

The two managed adapters are the command entry `generic_host._run_command_definition` and the capability entry `invoke_capability`. Every mode below is proved on both, from input the fixture generates itself, in one home per mode — extended rather than duplicated, and never a second fixture set:

- **ordinary** — a plain video render launched, settled and read back: RR-1's paired control (exits 0 and 7), RR-4, RR-6.
- **draft** and **range** — the draft preset and a frame-window render, behaviour unchanged: RR-4.
- **audio-only** — the same path with the mix and no picture: RR-4.
- **agent initiated** — a render the agent starts through the gated launch rather than the UI: RR-4.
- **cancellation with a live encoder**, with a **hung** writer or encoder, and with a **descendant** renderer resisting inherited and detached children: RR-5, with the hung and descendant pipe cases bounded in RR-2 and the detached-tree case repeated on the installed pair at RR-6.
- **same-host next job** on the same pack-host launch identity: RR-6, and RR-7's closing leg.
- **host loss** with no unsafe replacement until retirement is proved: RR-5.
- **clean shutdown** of the supervised pair: RR-6.

Rules for all of them: generated input only, with no user-specific project, media, path, name or machine in a fixture, a check or a code path; and the Linux and Windows runs of the same generated fixture are **controls only** — they add no cross-platform feature claim and no performance claim, so a green control there never stands in for the managed macOS proof or for a receipt.

## RR-1 — pin the pair, own the red, compare what joined actually shows

**Inventory half, unpinned.** Read the cross-check's state, then reconcile the overlap.
```bash
gh pr view 1112 --repo banodoco/astrid-agent --json state,mergeStateStatus,headRefOid,baseRefName
git fetch origin release/19/main release/19/plan-38-land     # in the astrid-agent checkout
git merge-tree --write-tree --name-only origin/release/19/main origin/release/19/plan-38-land
```
Turn that into a collision inventory (path, producer, consumer, decision) — for the execution package shared with Plans 38, 87 and the render-route carve-out, and for `runtime_protocol/services.py` shared with 54 and 55 — and select the affected pair: reachable public pre-fix commits whose paired exposure is confirmed, or the transferred diagnostic fixture where no reachable commit exposes the pair. Cross-check state, branches and revisions are recorded once in [inputs.md](inputs.md#source-identities); this file cites no base of its own.

**Portable CPU fixture** (new, astrid-runtime, generated input, reusing `tests/process_groups.py` and the `owned_process_groups` fixture in `tests/conftest.py`):
```bash
bash scripts/worker-env/runtime-pytest.sh -q \
  tests/test_darwin_ownership_portable.py::test_ordinary_registration_keeps_the_owner \
  tests/test_darwin_ownership_portable.py::test_guarded_scope_settles_and_admits_again \
  tests/test_darwin_ownership_portable.py::test_live_child_at_the_outer_wait_is_refused \
  tests/test_darwin_ownership_portable.py::test_drained_control_stops_clean
```
The four 7a topologies: ordinary registration refused mid-run with the owner retained and `restart_count 0`; the same session-leader topology as a guarded scope that settles and admits again (exit 0 then 7); a live child at the outer wait recorded as a wait and refused by the census; and the drained control through to teardown. The same generated fixture is what the Linux and Windows runs consume; those runs are controls. The unpublished local probe branches are never fetched; the topologies come from the public evidence comment.

**Agent pair fixture.** RR-1 authors the new helper `tests/helpers/foreground_pair.py` **and** the new collected module `tests/core/execution/test_foreground_pair_fixture.py` that imports it, so the helper is wired into a test pytest collects rather than left unused beside a run-only file; that module's edits are scoped to the pair fixture and touch no production file. Both managed entries then run through the actual supervisor on the paired host — the command entry `generic_host._run_command_definition` and the capability entry `invoke_capability` — with ordinary exits 0 and 7 as green controls.
```bash
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_foreground_pair_fixture.py
bash scripts/worker-env/agent-pytest.sh -q -m darwin_native tests/core/execution/test_foreground_pair_fixture.py tests/sdk/test_darwin_foreground_task_pair.py
```
The existing `tests/sdk/test_darwin_foreground_task_pair.py` is run here and never authored or edited; it is read beside the new module, not instead of it.
The attribution record (birth identity, session, admission, acknowledgement, owner phase and exit per attempt, with the imported Runtime origin) is private and stays out of the repository; disposable workspace and generated media only; no production file is written.

**Three stage-specific oracles.** The affected-pair run is red and must reproduce the attributed failure; the pre-repair joined comparison is recorded as observed, against that pair's own identity, and is never required to pass; the green belongs to RR-6 on the installed pair and RR-8 on the frozen result. Another process failing first reopens attribution; a different first failing check escalates this card to X. Not the check itself: the merged base might already carry the guarantee, so if the joined base supplies it, prove it there rather than patch a second time.

**Reachable direct-helper inventory** (the MR-18 half that belongs to A): deferred Remotion validation, the source and worker Git helpers and the script probes, each classified by its actual parent, because an unadmitted helper running during a managed render trips the census. This card holds the inventory only: a demonstrated reachable gap is repaired at RR-4 through the operation it builds, and helpers unrelated to the managed render path are B.
```bash
bash scripts/worker-env/agent-pytest.sh -q \
  tests/core/execution/test_direct_helper_parents.py \
  tests/core/execution/test_deferred_remotion_startup.py \
  tests/test_script_runner.py
```
Worker grandchildren are never claimed as host children, browser startup stays lazy, and the script sandbox is unchanged.

**Rights and environment.** RR-1 alone writes `astrid-agent/runtime.lock.json`, `astrid-runtime/tests/astrid-agent.pin` and the pin set in [inputs.md](inputs.md#source-identities), each only after the producer revision it names has moved, and re-pins and replays the paired proofs when either producer moves; the pin moves as one atomic step, with no second writer, no competing pin edit and no partial split — one producer is never re-pinned while the other is unmoved. At dispatch it re-reads the actual accepted branch head and its imports rather than trusting anything named as proposed: proposed branches and bases live only in [inputs.md](inputs.md#source-identities), and this file cites none of its own. It is read-only everywhere else, and the joined-base diagnosis is read-only or disposable-workspace work, never a live-installation change. Both worker-env scripts build `<checkout>.env` on first use (`agent-setup.sh`, `runtime-setup.sh`) and exit 3 without it, and `agent-pytest.sh` runs under `env -i`, so no proof may depend on an opt-in variable.

## RR-2 — readiness first, late writers fenced, logging bounded

**Both terminal refusal paths.** A running event refused directly, which skips `_drain_darwin`, and the separate refusal inside `_drain_darwin` after a failed drain: failed health, marker withdrawal and the cause reported before any blocking step, the owner retained with no settlement and no replacement, the resumable timeout preserved, and no late writer publishing after the sweep. The two ordering oracles change only in that order — readiness withdrawn, then the sweep, then the rejection — and it is likely a small reorder, since `reject()` can block closing stdout before readiness is removed.

**Bounded reader.** A descendant holding the write end of the log pipe must not block close, join or the retirement that follows, and a closed or failing sink must still not prevent rejection or cleanup. Land the stdout-holder and the identical `DEVNULL` control — differing only in the pipe — as a real fixture home, and assert bounded return and withdrawal before the fixture cleanup kills the helper. This is not retirement proof.

```bash
bash scripts/worker-env/runtime-pytest.sh -q \
  tests/test_darwin_scope_admission.py::test_supervisor_reports_a_failed_drain_then_rejects_without_replacing \
  tests/test_darwin_scope_admission.py::test_a_failing_log_sink_cannot_prevent_rejection_or_cleanup \
  tests/test_darwin_scope_admission.py::test_a_late_marker_writer_cannot_publish_after_the_fence \
  tests/test_darwin_scope_admission.py::test_supervisor_timeout_is_reported_and_stays_resumable \
  tests/test_darwin_ownership_portable.py::test_a_live_output_writer_cannot_block_withdrawal
```
Native receipts, non-deferrable, and read at RR-5 rather than gating RS1. One is an existing public test, run and not authored; the other has no public id at the pinned base and is authored here — RR-2 owns `tests/test_darwin_ownership_native.py` (new, `pytestmark = pytest.mark.darwin_native`) and the two peer modes it drives in the existing harness, while `tests/test_darwin_service_l9.py` is read-only for this card:
```bash
bash scripts/worker-env/runtime-pytest.sh -q -m darwin_native \
  tests/test_darwin_ownership_native.py::test_a_host_lost_before_it_settles_is_refused_and_stays_owned \
  tests/test_darwin_service_l9.py::test_uncovered_descendant_is_killed_and_cannot_publish_the_marker
```
The receipt is the 7a reproducer: the helper holds the Runtime's stdout pipe, readiness outlives the refusal, and `stop()` only raises after its join deadline. Its two modes are re-authored from the [public 7a topology](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8257793501) into the existing public peer harness `tests/test_darwin_service_launch.py` — `lost`, a host gone after the seal acknowledgement with its helper orphaned, and the identical `lost-quiet` helper detached from that pipe — and no id or mode is copied from a local branch: the local probe branches are not fetched, and the two modes must differ only in the pipe. Re-check both ids against the code at dispatch, where a moved id is corrected rather than assumed. **Independent:** the pipe-holder red needs no render attribution, so this card waits on no pin, no witness and no review — only on RR-1 owning the portable fixture's home, and it adds cases rather than a second fixture set. That independence covers the pin, the witness and RS1; its `services.py` edit is nevertheless the plan's first shared production write, so it takes the accepted Plan 38/87 aligned Agent+Runtime pair — a base ruling, not the pin.

## RR-3 — the simplest enforceable lifecycle, proven natively

**The constraint, before any design.** One render at a time: no competing admission, no competing wait, and cancel and drain before the seal, because a live encoder otherwise fails the census. Prove that simple constraint first, with concurrent events included. Only if it cannot hold the guarantee does the owner get a C case, with the evidence recorded (D4); no card presupposes new ownership machinery.

**Then the order and acknowledgement protocol**, with both peers, independently of Chrome. Files: new astrid-runtime `tests/test_darwin_ownership_native_probes.py` (self-contained, carries its own peer harness, `pytestmark = pytest.mark.darwin_native`), additions to `tests/test_darwin_scope_admission.py` after RR-2's edit, and new astrid-agent `tests/sdk/test_scope_exchange_experiment.py`, which drives the real `astrid/sdk/host_bootstrap.py` seal, acknowledgement and drain path against a controlled Runtime peer. Production files are read-only probes here; the repair is RR-4 and RR-5. Record: `plans/161-managed-render-recovery/evidence/lifecycle-record.md` (new).

```bash
bash scripts/worker-env/runtime-pytest.sh -q \
  tests/test_darwin_scope_admission.py::test_overlapping_admission_and_wait_cannot_interleave \
  tests/test_darwin_scope_admission.py::test_lost_acknowledgement_cannot_replay_work \
  tests/test_darwin_scope_admission.py::test_a_wait_under_a_live_encoder_is_reported_once \
  tests/test_darwin_scope_admission.py::test_a_crossed_exit_and_freeze_cannot_deadlock_cleanup
bash scripts/worker-env/runtime-pytest.sh -q -m darwin_native tests/test_darwin_ownership_native_probes.py
bash scripts/worker-env/agent-pytest.sh -q tests/sdk/test_scope_exchange_experiment.py   # astrid-agent checkout
```
Expected: no acknowledgement for a refused or late frame or spawn; no seal acknowledged before the freeze; no deadlock when the exit and the freeze cross or an encoder is live; no work replayed after a lost acknowledgement; exactly one wait report after proven retirement — the original wait consumed once, after proven retirement, never replayed; one combined witness rather than three separate observations — a detached writer survives parent death, the original waiter disappears, and a fresh supervisor and a fresh lease both refuse independently until absence is proved; then a positive reuse control after proof. The observed live-or-drained topology is recorded before any shared behaviour is locked, and whole-tree cleanup is observed, not inferred.

**No witness means stop.** If no legal witness survives that guarantee, the path stops and the guarantee returns to the owner (C, D4). Never infer retirement from exit 0 or `complete`: `remotion_host_session.py` untracks an unconfirmed child and clears ownership, and `tests/core/execution/test_remotion_host_session.py:816–834` admits another lease over a survivor — that permissive assertion stays unchanged until RR-5's ruling arrives.

## RS1 — review stop after RR-1 and RR-3

One read of the integrated result: the pin set and origin check, the affected red with its per-pair attribution, the observed joined comparison, and the native lifecycle proof with its limits and its recorded topology. It runs before RR-4 and RR-5 change a production file. Findings become `RS1.1` and later rows directly below the RS1 row, each with route, scope, dependencies and proof. The round budget is not agreed (D2), so no round runs until the owner confirms, and nothing here counts as a round used.

## RR-4 — bounded guarded launch and settlement, both adapters

**One operation, reused.** Both managed entries take the scoped custody that already exists — `astrid/sdk/host_bootstrap.py::spawn_foreground_scope` already gates exec on the Runtime's acknowledgement, and `ProcessCustody` already tracks custody — through one operation beside `generic_host.py` that chooses launch, registration, cleanup and waiter together. Both render sites bypass it today, including at the cross-check ref's head. Do not build a second mechanism, and do not merely switch both sites to `spawn_task_scope`, whose cleanup only reports detached children.

**Bounded settlement.** The target is reserved before spawn and needs approval before resume; a missing or late approval executes no work; an ambiguous resume never replays it; the suspended target, the scope acknowledgement and the original handle are retained and released only after every error path. The original wait is consumed once and reported once after proven retirement: an unproved absence keeps ownership and blocks reuse instead of reporting an exit, and a lost wait or acknowledgement, or a crash between the report and its acknowledgement, neither settles synthetically nor replays the work.

```bash
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_gated_launch_resume.py
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_wait_retirement_once.py
bash scripts/worker-env/agent-pytest.sh -q \
  tests/core/execution/test_render_scope_launch.py::test_native_render_scope_collects_completed_child \
  tests/core/execution/test_render_scope_launch.py::test_native_render_scope_cancels_detached_renderer_tree \
  tests/core/execution/test_render_scope_launch.py::test_render_cleanup_failure_keeps_original_execution_reason \
  tests/core/execution/test_render_storage.py
```
**Both callers migrated** to that operation, with cancellation, refusal and cleanup parameterized over `entrypoint` so command and capability behave alike: the command entry (`domain_timelines.py::_configure_render`, `packs/rendering/actions/render/task_adapter.py`, `generic_host.py::_run_command_definition`) and the capability entry (`generic_host.py::invoke_capability`, `remotion_host_session.py`). Range, draft, audio-only, ordinary video and an agent-initiated request stay intact on both entries, an audio-only request takes the same path without a picture, cleanup and the original reason survive a failure, and detached-child cleanup is not weakened.
```bash
bash scripts/worker-env/agent-pytest.sh -q \
  tests/packs/rendering/test_render_facade.py::test_render_forwards_qualified_selectors \
  tests/packs/rendering/test_render_facade.py::test_render_passes_frame_window_to_shared_service \
  tests/packs/rendering/test_ffmpeg_window_support.py::test_a_windowed_render_is_exactly_the_requested_range \
  tests/packs/rendering/test_ffmpeg_window_support.py::test_the_audio_only_command_maps_the_mix_and_no_picture \
  tests/packs/rendering/test_ffmpeg_window_support.py::test_admission_keeps_a_video_render_unchanged \
  tests/packs/rendering/test_render_export_task_adapter.py::test_render_export_adapter_has_cooperative_cancel_and_progress_seam \
  tests/packs/rendering/test_render_export_task_adapter.py::test_owned_input_setup_failure_is_cleaned
bash scripts/worker-env/agent-pytest.sh -q -m integration \
  tests/packs/rendering/test_render_export_task_adapter.py::test_forced_caption_uses_server_owned_executable_routing_and_isolation
```
Native rerun, non-deferrable: `bash scripts/worker-env/agent-pytest.sh -q -m darwin_native tests/sdk/test_darwin_foreground_task_pair.py`, whose `cli` mode is the real service entry point. Every named id must be reported as executed, not deselected: the lane's default mark silently drops the isolation case.

**Reachable helper repair.** A helper demonstrated to run during a managed render and to trip the census is repaired through this same operation rather than beside it, with its parent named from observation; helpers unrelated to the managed render path stay in B.
```bash
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_direct_helper_parents.py
```

## RR-5 — ordered cancellation, shutdown and parent-loss refusal

**The order, in production.** Cleanup is notified and the seal acknowledged before the census that closes stdin; conflicting admissions and waits are serialized or independently verified; writes stop while an encoder is live; cleanup settles; verified media is preserved separately from unresolved cleanup; no detached writer survives and the whole tree is cleaned; a second admission on the same launch succeeds. Replay RR-3's record against the production path and write the comparison into `evidence/lifecycle-record.md`. Cancellation is proved three ways on both adapters: an encoder still live, an encoder or writer hung, and a detached descendant still holding a write end — each bounded and refused rather than waited on, with no writer surviving the cleanup. The split-off end-to-end caller proof belongs to RR-6 and RR-7.

```bash
bash scripts/worker-env/runtime-pytest.sh -q tests/test_render_terminal_admission_retry.py tests/test_render_observer_binding.py
bash scripts/worker-env/runtime-pytest.sh -q tests/test_darwin_ownership_portable.py::test_reacquisition_is_refused_until_retirement_is_proved
bash scripts/worker-env/runtime-pytest.sh -q -m '' tests/test_service_stop.py::test_service_stdin_eof_runs_handlers_and_cleans_process_group
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_render_cancel_live_encoder.py   # astrid-agent checkout
bash scripts/worker-env/runtime-pytest.sh -q -m darwin_native tests/test_darwin_service_l9.py
```
The explicit empty `-m` is required for the service-stop case: the runtime lane default deselects it and the guard fails only when nothing passed, so both ids are read back as executed.

**Recovery and reacquisition.** After a host loss or a failed cleanup the supervisor keeps ownership, evidence and accounting, refuses replacement over a live or unprovable prior attempt, survives a lost waiter or a lost acknowledgement, and reacquires only once retirement is proved, with a positive control that a proved retirement lets the same service be reused; `cleanup_failed` is reported, never retried blindly. No automatic restart, no fabricated success, and restart or replacement stays the operator's (D6).

**Parent loss stays in A.** A fresh supervisor checks only the old host PID and not its children, and renders skip the orphan journal, so a new supervisor or a fresh lease is refused until absence is proved. A child that escapes before observation stays unprovable: record that limit for the owner rather than papering over it, and treat it as the C trigger.

**Reachable lease-refusal safety, when reached.** If the managed render path reaches the permissive survivor path, refusing a fresh lease until absence is proved is mandatory inside A and cannot be deferred: ask the Lead to identify the accountable custody contract holder — coordinating with Plans 38 and 54/55, since `astrid/core/execution/*` is shared with 38/87 and `runtime_protocol/services.py` with 54/55 — and take that holder's ruling before any retirement edit, name the oracle (`remotion_host_session.py` untracking an unconfirmed child and clearing ownership, with `tests/core/execution/test_remotion_host_session.py:816–834` admitting another lease over a survivor), keep both unchanged until the ruling arrives, and record what it accepted or refused. Idle expiry, a failed release and an unprovable absence keep ownership, evidence and accounting. No browser-lifetime or warm-reuse change is in scope and browser startup stays lazy; if the path is not reached, record that as a not-applicable disposition for B (D3).

## RR-6 — the installed managed smoke

On the real installed supervised pair, not a CPU stand-in and not from the fixture result alone: an ordinary managed render, cancellation with the encoder live and with one hung — resisting an inherited and a detached renderer, with no surviving writer — a next job on the same pack-host launch identity (not merely the same host) and a clean shutdown, from generated input clear of the F55 clock fault, on both managed entries. Producer origins are bound and recorded with the run — the agent commit, the Runtime revision the installation actually imports (the `runtime.lock.json` pin agreeing with the installed tree) and the App build — and no pinned-looking revision is accepted unverified.

```bash
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/core/execution/test_managed_smoke_next_job.py \
  tests/core/execution/test_render_scope_launch.py \
  tests/core/execution/test_render_scope_cleanup.py \
  tests/packs/rendering/test_render_export_task_adapter.py
bash scripts/worker-env/runtime-pytest.sh -q -m '' tests/test_render_terminal_admission_retry.py tests/test_service_stop.py
bash scripts/worker-env/agent-pytest.sh -q -m darwin_native tests/sdk/test_darwin_foreground_task_pair.py   # hosted macOS lane
```
The explicit empty `-m` is required and verified by the executed ids: the agent mark drops the isolation case and the runtime mark drops all three service-stop cases, silently. The fixture check is runnable on its own, but the installed receipt is mandatory — it is the prerequisite for RR-7's private legs and for RR-8. Preconditions: both worker-env scripts exit 3 without their `<checkout>.env`, and `agent-pytest.sh` runs under `env -i`, so the smoke must not depend on a variable the passthrough does not carry.

## RR-7 — timing check, then the v10 window, then the film, then a next job

**Timing check, parallel and consumed.** F55 is owned outside this project (the [F55 handoff](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8248700602); no card here repairs it): consume its verified fix on the real encode surface (`packs/rendering/rendering/renderers/ffmpeg/command.py::build_filter_graph`, the terminal FPS stage of the re-encoded picture path) and repair no guard. `astrid/core/rendering/artifacts.py::_same_profile_value` and the canonical fps comparison in `astrid/core/rendering/service.py` stay read-only negative controls. The local-only candidate `fix/tester-preview-clock` (`db8a612bd1bd` on `23ad98ac3ffe`) is provenance for the fault shape, never a base: no branch is fetched or built on. This check is gated only on the consumed fix, and its green result — not its preparation — is what gates the window.
```bash
bash scripts/worker-env/agent-pytest.sh -q \
  tests/packs/rendering/test_flat_window_timing.py \
  tests/packs/rendering/test_ffmpeg_elements.py \
  tests/packs/rendering/test_ffmpeg_layers.py \
  tests/packs/rendering/test_ffmpeg_text.py \
  tests/core/rendering/test_artifacts.py \
  tests/core/rendering/test_profile.py
```
Expected red on the pre-repair surface and green on the consumed fix: the three-cut flat window (3 + 8 + 5 frames) reports the real frame rate at 24 and 30 fps with canonical time bases, the correct packet count, a last-frame duration and exact clocks, where the faulty surface reports a 128/5 average with 16 packets and no last-frame duration, while an exact-fraction comparison still refuses a mismatched time base and the copy and audio-only controls are unchanged. If the fix is not consumed at dispatch, record a disposition per affected claim — window frame rate, packet count and last-frame duration stay open — and never treat a local patch as closed.

**Window, then film, then a next job — separately, in order, with no fallback.** The window is the **original v10 project**, run on its own against the real managed pair, and it starts only once the consumed timing check is green and RR-6's installed receipt is in hand. Only then the full film, separately, and after the film a next job on the same pack-host launch identity: three legs, each read back on its own. The first two need D5, which is not given. There is no fallback path — a leg that cannot run (fix not consumed, receipt missing, operator unavailable, leg failed or overrun) stops and returns to the owner, and no fixture, smaller render, draft or RC render, local patch or the hand FFmpeg readback that finished the film stands in for a leg or its receipt.
```bash
bash scripts/worker-env/agent-pytest.sh -q tests/packs/rendering/test_guarded_window.py
bash scripts/worker-env/agent-pytest.sh -q tests/core/execution/test_full_export_structure.py
```
The two fixture checks run on generated media and stand alone. The private legs are owner receipts recorded outside the repository, on a fresh request and a fresh output, with revision, content and inputs matching v10 exactly and no overwrite:
- **window (original v10)** — the fresh claimed attempt on the v10 project, terminal success read back from the managed service, the full decode `[235,405)` at 1280x720 and 24 fps, 170 frames, cuts at output frames 20 and 166, synchronized audio;
- **film** — only once the window receipt exists, a fresh 11,953-frame export (about 8:18) to a separate output with the originals preserved, decode and audio duration verified;
- **next job** — only once the film receipt exists, one more managed render on the same pack-host launch identity with no restart, read back and recorded with the film receipt.

`tests/packs/rendering/test_render_export_task_adapter.py` holds one `integration` case the default mark deselects; where it is expected, name it and read the executed ids back. No owner media enters CI, and a fixture check never substitutes for a receipt.

## RR-8 — frozen regression and elegance audit, then R

On the final pinned candidate, rerun the permanent files this project touches — not the whole suite — and read the executed ids back:
```bash
bash scripts/worker-env/runtime-pytest.sh -q -m '' \
  tests/test_darwin_service_launch.py tests/test_darwin_service_l9.py \
  tests/test_darwin_scope_admission.py tests/test_darwin_ownership_portable.py tests/test_service_stop.py
bash scripts/worker-env/agent-pytest.sh -q -m '' \
  tests/core/execution/test_managed_smoke_next_job.py tests/core/execution/test_render_scope_launch.py \
  tests/core/execution/test_render_scope_cleanup.py tests/core/execution/test_gated_launch_resume.py \
  tests/core/execution/test_wait_retirement_once.py tests/core/execution/test_render_cancel_live_encoder.py
bash scripts/worker-env/agent-pytest.sh -q -m darwin_native tests/sdk/test_darwin_foreground_task_pair.py
```
Then audit the frozen result: leftovers, dead or duplicated paths, a second convention for the same job, unused helpers, and every conditional branch of this plan recorded as applicable or not applicable so no supported lifetime and no route is dropped silently. No new fixture set, no permanent check and no owner media removed, no live installation edited, no rsync, no git mutation and no publication; the only deletion is scratch this project's own authors added in a disposable workspace, which is the disposition the [scope review](evidence/scope-review.md) finding 8 records. Findings that change behaviour become rows below, at the route their own risk needs; then R runs once.

## Preparation after authorization

Preparation starts only once the owner authorizes this plan — read from the `Run start` record in [inputs.md](inputs.md), which is pending today — and it is the only thing that may run in parallel before the accepted pair exists. It is limited to the independent fixture and inventory investigations of RR-1, RR-2 and RR-3 — reading the cross-check state, building the named fixture homes and their cases, the collision inventory, the portable topologies and the native probes — together with RR-7's timing check on the consumed F55 fix, which repairs no guard and writes no shared file. It grants nothing beyond that — no production file, no pin, no shared file another plan owns, no review round, and no claim that a card has run. Where two of the three share a file they serialise in the order the table gives; a fixture written in preparation is red, green or absent evidence only, never an accepted result.

## One accepted pair before shared production edits

No shared production edit starts before an **accepted Agent+Runtime pair aligned with the accepted Plan 38 landing and the accepted Plan 87 coordination** exists and is recorded by RR-1's joined half — the execution package shared with Plans 38/87 and the render-route carve-out, and `runtime_protocol/services.py` shared with Plans 54/55 ([inputs.md](inputs.md#source-identities)). The base is [D7](inputs.md#owner-decisions), proposed and not assigned: no card cuts a product branch, adopts the live unverified `astrid-agent#1112` head or writes a pin from a proposal, and a coordinated stack is admitted only under a superseding Lead ruling with no competing pin. RR-2 is inside that rule: its fixture home, its cases and its native receipts are independent of RR-1's pin, the witness and RS1, but its `services.py` edit is the plan's first shared production write and takes the accepted pair. RR-1 re-reads the actual accepted branch and its imports at dispatch, not a branch named as proposed; proposed branches and bases live only in [inputs.md](inputs.md#source-identities).

## Shared writers and scheduling order

A card that needs a shared file waits for that file's writer, or asks its owner first. These are scheduling orders, recorded in the `Depends on` cells too.

- astrid-runtime `runtime_protocol/services.py`: RR-2, then RR-5.
- astrid-runtime `runtime_protocol/render_observer.py`: RR-5.
- astrid-runtime `tests/test_darwin_ownership_portable.py` (new): RR-1 authors it; RR-2, then RR-5, add cases.
- astrid-runtime `tests/test_darwin_scope_admission.py`: RR-2, then RR-3.
- astrid-runtime `tests/test_darwin_service_launch.py`: RR-2, then RR-5.
- astrid-runtime `tests/test_darwin_ownership_native.py` (new): RR-2 alone.
- astrid-agent `astrid/core/execution/generic_host.py`: RR-1 (inventory, read-only), RR-4, then RR-5.
- astrid-agent `tests/helpers/foreground_pair.py` and `tests/core/execution/test_foreground_pair_fixture.py` (both new, the second collected): RR-1 alone.
- astrid-agent `astrid/sdk/host_bootstrap.py`: RR-4, then RR-5.
- astrid-agent `astrid/core/execution/remotion_host_session.py`: RR-4, then RR-5 for the reachable refusal only.
- astrid-agent `astrid/core/execution/remotion_frame_owner.py`: RR-5, only if the path is reached.
- astrid-dev `plans/161-managed-render-recovery/inputs.md` Source identities, astrid-agent `runtime.lock.json`, astrid-runtime `tests/astrid-agent.pin`: RR-1 alone.
- `plans/161-managed-render-recovery/evidence/lifecycle-record.md` (new): RR-3, then RR-5 appends the production comparison.

## Dependencies and what waits

- **True waits.** RR-4 and RR-5 wait on RS1; RR-5 also waits on RR-2's `services.py` order and on RR-4's operation and single wait; RR-6 waits on RR-4 and RR-5; RR-7's legs run in order — the window on RR-6's installed receipt, the consumed timing check's green result and D5, the film on the window receipt and D5, the next job on the film — and none of the three falls back to a fixture, a smaller render or a local patch; RR-8 waits on RR-1 to RR-7; R waits on RR-8 and D2.
- **Eligible before the accepted pair.** RR-1's inventory half, RR-2's and RR-3's fixture investigations (see Preparation above), and RR-7's timing check on the consumed fix.
- **The one thing that can stop the program.** RR-3's witness: no legal witness means the guarantee returns to the owner rather than being inferred, and nothing is built on an unproved retirement.
- **Nothing closes early.** A clean cross-check, a clean `merge-tree`, or RR-1's red alone closes nothing; the joined comparison is required before a dependent production edit, and another process failing first reopens attribution.

## Owner decisions that gate cards

- **D1 scope:** **A** only — the default dependable managed macOS render, as the owner requested; **B** and **C** are expansion triggers that each need a reproduced failure and a separate owner decision, never a default commitment. Every row below is a decision inside A, numbered as [inputs.md](inputs.md#owner-decisions) records them.
- **D2 review budget:** RS1 and R at most one round each; not agreed, so neither round runs yet.
- **D3 browser lifetime:** no browser-lifetime work is committed; RR-5 keeps only the reachable lease-refusal, browser startup stays lazy, and no card presupposes a warm path.
- **D4 new machinery:** RR-3 must show the simplest enforceable constraint cannot hold the guarantee before any C case is made; no card presupposes C.
- **D5 private acceptance:** RR-7's window and film are operator receipts, after the safety checks and in that order; the closing next-job leg needs the film receipt.
- **D6 restart and replacement:** none automatic and none while ownership is uncertain; the operator holds it.
- **D7 execution base:** proposed and not assigned — no base, no product branch and no pin from a proposal; every shared production edit takes an accepted Agent+Runtime pair aligned with the accepted Plan 38 landing and the accepted Plan 87 coordination, and a coordinated stack is admitted only under a superseding Lead ruling with no competing pin ([inputs.md](inputs.md#owner-decisions)).

## Scope boundaries and closure

- **A** is the whole of this file. **B** — any other consumer, including warm reuse, the hosted-browser comparison, post-edit checks and task visibility, and MR-26 — needs a reproduced shared failure and its own scope decision; inventory alone does not open it, and its record existing ([Plan 162 — Dependable Execution Across Astrid](../162-dependable-execution/plan.md)) does not either. **C** ([Plan 163 — Process Ownership Architecture](../163-process-ownership-architecture/plan.md)) needs proof that the existing primitives and the simplest enforceable constraints are demonstrably insufficient, recorded, with an owner decision before expansion. The full MR-to-RR crosswalk is in [the scope review](evidence/scope-review.md).
- **Handoff, bounded.** Nothing here becomes a card in another plan by being written down, and neither record waits on A: qualifying is its own evidence ([inputs.md](inputs.md#planning-evidence)) plus an owner decision. What A **may** pass on when a trigger fires — RR-1's helper inventory and RR-5's not-applicable disposition to B; RR-3's record and the exact unprovable-absence limit to C — is optional supporting evidence, and an absent item delays nothing but that item. Neither may edit a pin or file here, and neither inherits this plan's estimate or approval. No proof in either may rest on a source a session cannot rebuild: no unpublished branch, no private repository, no owner media.
- **Priority.** None is claimed for this plan, B or C: no entry in [priority.md](../priority.md), no release membership, lane, contribution request or start, and no ordering promise here.
- **This project never closes the F54 worklist.** The original [#6795 worklist](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8255542500) is broader than A and stays open; the [routing](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8252425083) keeps F54 open for a post-land cross-check, and the [7a evidence](https://github.com/banodoco/astrid-dev/issues/6795#issuecomment-8257793501) is the proof A owes. No card edits or resolves that worklist.
- **Presentation:** `queued`, `Unassigned`, no priority, no release membership, no contribution request, no start — here and in Plan 162 and Plan 163. `plans/priority.md` is untouched, and no branch is named here as authorized — this file records no base of its own.

## Restrictions on how this runs

- No live-installation edit, no deletion of the owner's media, artifacts or any permanent check, no cleanup of an installed tree, no rsync, no git mutation and no publication; the only deletion is scratch this project's own authors add in a disposable workspace.
- Every card names its own `-m` selection and reads the executed ids back; nothing runs a broad suite. Both repositories prepend a lane `-m` in addopts and their guards fail only when nothing passed, so a proof that names a deselected test passes silently on a smaller set.
- No restart, no replacement while ownership is uncertain, no fabricated success, no exit 0 or `complete` read as retirement.
- Nothing here authorizes execution, a start, a lane, a priority, a release placement or a review round.

## Claims left to qualification

- **Native macOS joined run:** RR-1's affected red, RR-6's green on the installed pair and RR-8's frozen rerun, on the hosted macOS arm64 lane, because agent CI skips `darwin_native`.
- **The three owner legs** (v10 window, then film, then a next job on the same pack-host launch identity) with matching revision, content and inputs; a leg replays only on an exact match, no leg falls back to a fixture or a local patch, and none of it enters CI.
- **The Linux and Windows control runs** of the portable generated fixture: topology and control evidence only, never a cross-platform feature claim or a performance claim, and never a stand-in for the managed macOS proof.
- **The hosted browser comparison and warm-reuse measurement:** not in A; they need a named venue and a ruling (D3).
- **Every CPU stand-in here**, the portable fixture included, is topology evidence only: neither macOS-wide proof nor managed-render proof, and no browser behaviour may be inferred from it in either direction.
