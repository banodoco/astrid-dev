# Inputs — Dependable environment setup and recovery

> **Draft reconciliation:** The dated Release 16 proposal below supersedes conflicting historical scope or dependency wording for review only. Existing statuses, decisions and delivery authority remain the historical record until the owner accepts a change.

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — the owner asked for this plan on 24 November 2026 and authorized its Release 16 run, CPU and Linux scope, on 28 November 2026 in the [planning session](https://claude.ai/code/session_011EzfW1gtAhRQwk8pgJMzhG); real-machine cells are Release 17 ([lane brief](../../releases/16/briefs/dependable.md#standing-rulings)).

**CPU-only (owner, 26 November 2026):** real-hardware work moves to the Later section of tasks.md, done separately later.

**Prior art:** the tester report [#1848](https://github.com/banodoco/astrid-dev/issues/1848) and its [frozen handoff](https://github.com/banodoco/astrid-dev/blob/501e34de4503994b75c602ede6108a8e69a1c4e0/releases/15/tester-run/exploratory-build-a09ea669.md), 24 November: Windows 11, RTX 5070 Ti Laptop.
- **Install:** the candidate installed in 622.5 s, including 219 s of silence.
- **Desktop:** its registration was stale.
- **GPU:** the system PyTorch listed the GPU but failed a real CUDA calculation.
- **The image:** isolated official Portable succeeded. An outside downloader fetched 17.28 GB, which Astrid verified. Astrid's own transfer and resume were skipped, not failed.
- **Other findings:** receipts recorded zero duration, and the published editor refused the new schema and recommended an impossible update.
- **Limits:** the App SHA in that tuple supplied only the installer and manifest, and no matching editor was tested.

At Agent `b934555c`:
- `astrid/core/generation/engine_runner.py:336`: the runner refuses Windows;
- `astrid/core/generation/engine_local_endpoint.py:94`: the endpoint root is POSIX-only;
- `astrid/core/generation/gpu_environment.py:174-224,272-297`: the candidate provisioner needs admitted source checkouts, checks availability and versions rather than a computation, and refuses any existing destination;
- `astrid/core/generation/asset_gaps.py:415-428,461-475` and `asset_alignment.py:191-200`: planning writes temporary hard-link probes before the space check, which budgets model bytes plus a margin;
- VibeComfy `vibecomfy/fetch.py:635-641` at `2e1b603f`: the staging file can coexist with the resume file.

[Plan 20](../20-zero-to-first-image/plan.md#phase-4-local-first) shipped the setup flow, [Plan 32](../32-generation-placement-targets/plan.md) placement and [Plan 34](../34-real-gpu-proof/plan.md) the GPU evidence format.

**Approach:** extend Plan 93's readiness ladder with one branch, an install offered as the next action when nothing usable is left, plus the `computes` rung and Astrid's own download as a resumable task. The route is chosen once at ER-0 (D3).

Rejected:
- **Docs only:** they can't install or recover.
- **Two routes:** that doubles the work for one outcome.
- **A new engine manager or installer:** it duplicates what exists.
- **Re-qualifying Desktop here:** Plan 93 owns it.
- **A Runtime download task now:** D5.

**Challenge:** Reviewed — an independent Astra review with three Luna helpers checked the draft against the code ([critique](./evidence/critique.md)). Accepted:
- **No greenlight as written;** the plan is narrowed to one isolated fallback, one supported combination, and recovery after interruption.
- **"Interrupted setup resumes" overstated the proof,** because ER-3 interrupted only a model download. ER-2 now covers an install interrupted after its files are written, and fixes the provisioner's blanket refusal.
- **The "disk shortage before writing" claim** is now ER-4's: count the peak space and check before the probes.
- **Desktop requalification is removed** from the live loop; Plan 94 consumes Plan 93's disposition.
- **ER-0 recommends the route.** ER-1 has a pinned matching build, an approved host and a resettable fixture.
- **The setup-skill change has its own card** (ER-5).
- **Test paths are corrected** to `tests/core/generation/`.
- **Routes:** ER-2 is `S` for its new write and consent boundary, the repeatable checks are `N`, and RS1 and R are the high-judgment role's.
- **Each round has two cold journeys,** each followed by a warm image.
- **The tester's other findings** go to their owners, off the critical path.

The critique estimated only the inventory and baseline (1–2 days); the rest is estimated after ER-1.

**Proof and limits:** plan.md's [Completion](plan.md#completion): the focused CPU tests, which prove classification, refusal and resume logic. The live Windows NVIDIA rounds are later work. Wall-time differences in #1848 are unattributed and aren't a performance finding.

**Review rounds:** RS1 and R are one review, 94-K, at most 1 round, on the install's write and consent boundary. Decided 28 November 2026 by the Release 16 Lead on D5 and D6's recorded recommendations ([dependable brief](../../releases/16/briefs/dependable.md#standing-rulings)). Owner confirmed the declared limits on 3 Dec 2026 and pre-approved one additional round for this plan including 94-K; the Lead may approve further rounds ([source](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)).

**Run start:** Lane [core](../../releases/17/briefs/core.md): the brief records the owner's go, authority and limits.

## Release 17 proof ruling — 3 Dec 2026

Owner: “we shouldn’t spend anything” ([session](https://claude.ai/code/session_011EzfVzwqZJRctZ5jAQnQc9)). No live GPU or paid runs; budget $0. Prove 94-I/J/P with no-spend negatives, fixtures and code paths; record live-hardware proof deferred / not live-tested (unqualified-live), which does not block completion.

## Owner decisions

D1 was decided by the owner. D2–D6 were decided on 3 December 2026 by the Release 16 Lead, under the owner's explicit delegation ("make those plan 94 decisions"). They adopt the recorded recommendations, and D6 is re-based for the Release 17 carry.

| # | Decision | Recommendation |
| --- | --- | --- |
| D1 | Release | **Decided (owner, 24 November 2026):** Release 16. This is release intent, not a go to implement. |
| D2 | The end state and the split | **Decided (Release 16 Lead under owner delegation, 3 December 2026):** Plan 93 owns the ladder and existing installs, including Desktop's witness. This plan owns the install offered when nothing usable is left, the `computes` rung, and Astrid's own download as a resumable task. The ten statements in plan.md hold for the declared combination only. |
| D3 | The install route | **Decided (Release 17 Lead under owner delegation; owner confirmed 5 December 2026, #2696/7446629123; confirmed by Lead #2696/7447190205):** Use official ComfyUI Portable into an isolated destination, started the supported way. One route only. |
| D4 | The support matrix and limits | **Decided (Release 16 Lead under owner delegation, 3 December 2026):** Qualify the tested Windows 11 / RTX 5070 Ti Laptop combination first, labelling everything else unqualified. A tester through [user test request #1952](https://github.com/banodoco/astrid-dev/issues/1952), with its proposed destination, disk reserve (40 GB), download (25 GB) and time (about 3 hours per round) limits, and zero paid spend, as the owner confirms. (Later: the tester round is not part of Release 16.) |
| D5 | A Runtime download task | **Decided (Release 16 Lead under owner delegation, 3 December 2026):** Not now. Use the existing verified, resumable download, and decide from the live loop's evidence, keeping #722's and Plan 90's ownership. |
| D6 | Reviews and the base | **Decided (Release 16 Lead under owner delegation, 3 December 2026):** RS1 at most 1 round and R at most 1 round (94-K, unchanged from 28 Nov). Base: `release/17/plan-94`, cut from the Release 16 handoff head of `release/16/main` once the train hands off, with the SHA recorded here. Until then, independent readiness, venue preparation and ER-0 (the D3 route comparison) may proceed on task branches with focused proofs only, no release-main CI and no paid spend, per releases/17.md. The carry rows 94-C/D/I/J/P are not dispatched before the Release 16 handoff. |
| D7 | Paid RunPod rental safety | **Decided by the owner, 12 December 2026.** “lets move to 18 then!” in response to the [94-P proposal](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7605834375). [Decision](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7642804562) moves only 94-P (ER-P1) to Release 18. Keep paid rental disabled and unadvertised in Release 17. Local setup and recovery stay in scope. Prior evidence remains partial. No spending, credentials, support expansion or qualification is authorized. |

The Core orchestrator retains management and coordination until the Release 18 Lead assigns a successor. Resume from [the preserved Agent revision](https://github.com/banodoco/astrid-agent/commit/6d621e407b2753069035ccb264871198fa24d32d) on `task/94/94-P` after the Plan 36 design, Plan 35 and 38 interfaces, and owner-selected support limits are resolved. Recheck the focused evidence on the joined branch. A paid witness requires separate explicit permission and bounds.

## Source identities

- **Planning reads:** astrid-dev `main` `80a55701`; Agent `release/15/main` `b934555c`; VibeComfy `2e1b603f`.
- **The tester's tuple:** Agent `a09ea669a35a104451e48679e242aeb390a4df58`, App `d53685f3adfc4ed725936b4a9d7ebc435dedbcc0`, Runtime `24e2c9291d5bcaface78324696286f2dc896debc` and VibeComfy `c0e910caab9734a551fb2c1a455fff72c3a1b1cb`. These are historical, not bases.
- **Destination:** `release/17/plan-94` (D6; replaces `release/16/plan-94`) in astrid-agent, and in astrid-app only if ER-5 needs it. On 4 December 2026, the Agent branch was cut from `release/16/main` at `6d621e407b2753069035ccb264871198fa24d32d` (verified on the remote); it is the unchanged base for the first 94-P no-spend source trace.
- **Release 17 overlap check for 94-P (4 December 2026):** this first unit is read-only against the pinned Release 16 source and changes no Agent/Runtime function, contract, fixture, or producer pin. On Agent, the only existing Release 17 plan branches among 09, 29, 30, 38, 56, 90 and 93 were 09 (`1839ec9b`, changed journey-update files and fixtures) and 90 (`f5b62b6f`, changed requirements-preview tests/fixture); comparisons from the common `release/16/main` base `6d621e40` show neither touches the RunPod seam or no-spend safety paths. The other five had no Agent Release 17 branch at this check. Disposition: disjoint for this read-only 94-P unit; do not treat any of those branch heads as merged prerequisites or as current Release 16 behavior. Producer pins changed: none. The separately stated Plan 36, Plan 38, Runtime, paid-account, and owner-limit gates remain open for paid-lifecycle completion.

## References

- [#1848](https://github.com/banodoco/astrid-dev/issues/1848): the tester report.
- [#722](https://github.com/banodoco/astrid-dev/issues/722), [#721](https://github.com/banodoco/astrid-dev/issues/721), [#1213](https://github.com/banodoco/astrid-dev/issues/1213): verified download.
- [#727](https://github.com/banodoco/astrid-dev/issues/727), [#580](https://github.com/banodoco/astrid-dev/issues/580): design rules.
- [#816](https://github.com/banodoco/astrid-dev/issues/816), [#1729](https://github.com/banodoco/astrid-dev/issues/1729), [#683](https://github.com/banodoco/astrid-dev/issues/683): readiness and diagnostics.
- [#1206](https://github.com/banodoco/astrid-dev/issues/1206): compatibility.
- [Release 16](../../releases/16.md); [Release 17](../../releases/17.md); [Plan 20](../20-zero-to-first-image/plan.md); [Plan 32](../32-generation-placement-targets/plan.md); [Plan 34](../34-real-gpu-proof/plan.md); [Plan 56](../56-workflow-setup/plan.md); [Plan 90](../90-workflow-setup-exact-plan/plan.md).

## Proposed Release 16 reconciliation — 25 November 2026

Draft pending independent review and owner scope agreement; preserve existing task progress and accepted decisions. Source: [SYN-01 original](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md).

ER-0/D3 compares Windows Portable and recipe by actual work/provenance/custody/rollback; select one. D4 proposes the [SYN support matrix](https://github.com/banodoco/astrid-dev/blob/4259785be40565ba940ecb076ca8c9889742d7cf/releases/16/evidence/scoping/SYN-01.md#7-exact-support-negative-and-preservation-matrix): eight small physical Windows/Linux × RTX 20/30/40/50 compute cells, and the separately identified full existing/managed route journeys. The [release acceptance record](../../releases/16.md#proposed-support-and-negative-acceptance) maps each to owners, task receipts and release joins; final support limits remain pending owner agreement. D5 defaults to existing foreground resumable operation, not a new Runtime scheduler absent evidence. Require per-volume peak additional bytes including archive/extraction/wheels/model partial+stage coexistence, previous working version, concurrent reservations and cleanup reserve. Unknown peak cannot be represented as a safe exact cap. A revised plan that increases source/root/cost/write scope requires renewed approval.
