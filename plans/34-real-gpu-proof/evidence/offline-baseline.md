# Plan 34 · R18-0 offline baseline — pinned Dev base and prior GPU evidence reconciliation

Task R18-0 in [tasks](../tasks.md). This record pins the Dev baseline for the
Release 18 offline slice and reconciles the November 2026 GPU evidence against
its sources. It records no live result. Nothing here is a GPU pass, a release
qualification, or a product claim, and no cell below was run for this task.

Authority, in order: the [portable-generation lane brief](../../../releases/18/briefs/portable-generation.md)
(wins where it differs), then [inputs](../inputs.md), [plan](../plan.md) and
[tasks](../tasks.md) at the pinned base, then the historical records compared
under them. The standing gate remains the unchanged
[GPU validation workstream](../../../agent/shared/workstreams/gpu-validate.md);
the Release 18 supplement is [qualification](qualification.md).

Inspection was read-only in Dev on 12 December 2026: `git show` at the SHAs
below, `git ls-remote` ref listings, and local comparison of the fetched
evidence files. No GPU, provider, product or paid workload was run. Where a
source could not be observed in this checkout it is marked as such, not
inferred.

## 1. Pinned Dev baseline

| Item | Verified value |
| --- | --- |
| Task branch | `task/34/R18-0`, cut from the pinned base below |
| Pinned base (Dev `main` at dispatch) | `081f7734f665b773d9d7fc27b6aaef413cf50313` — "Activate all seven Release 18 portable generation projects with one dispatcher (#4095)", 2026-12-12 |
| `git rev-parse HEAD` at start | `081f7734f665b773d9d7fc27b6aaef413cf50313` (same as the pin) |
| `python3 scripts/astrid_dev.py check` at the pin | exit 0, no output |
| Historical planning reference | `373d248fbb6457a37170905d624946ec2943c866` — Dev tree the current plan, inputs and [sense-check](sense-check.md) were reviewed against. Historical only; not the working base |
| Dev plan branch `release/18/plan-34` | **Missing ref.** `git ls-remote origin refs/heads/release/18/plan-34` returned no ref on 12 Dec 2026, and `release/18/*` listed only `main` and `plan-71`. The branch is uncut; this task does not use it and does not treat it as a base |
| Agent plan branches (ref listing only) | `release/17/main`, `release/18/main` and `release/18/plan-32`, `plan-12`, `plan-133`, `plan-17`, `plan-47`, `plan-25` all point at `fc7f52217183ef595262af63df6bab43e8863234` (observed by `git ls-remote` on `banodoco/astrid-agent`). No Agent checkout was made and no Agent product file was inspected for this task; ref equality is not ancestry, build or replay proof |
| Agent `release/18/plan-34` | **Missing ref** (no ref returned). Plan 34 is a Dev-records plan per the lane brief table, so no Agent plan-34 branch is expected or used |

Changed during inspection, not re-pinned here: `origin/main` advanced past the
pin while this task ran. A fetch during inspection observed `origin/main` at
`76463e03e987071929501c96dc9c24ee6686cd21`, a descendant of the pin
(`git merge-base --is-ancestor` succeeded), and the only Plan 34 difference
between the pin and that tip was the R18-0 holder annotation in
[tasks](../tasks.md). The pinned base above remains this task's base. Whether
to re-pin is an orchestrator or Lead decision, not taken here.

## 2. Verified source IDs

| Source | Exact ID | How verified here | Status |
| --- | --- | --- | --- |
| Dev pinned base | `081f7734f665b773d9d7fc27b6aaef413cf50313` | `git rev-parse HEAD`, `git show -s` | Verified in this checkout |
| Dev historical reference | `373d248fbb6457a37170905d624946ec2943c866` | `git show` of its `plans/34-real-gpu-proof/{plan,inputs,tasks}.md` | Verified locally; retained original R12-P1 and G1–G5 rows are at this tree |
| [Handoff](../handoff.md) on pinned base | File at `081f7734` | Read in checkout | Verified. Reference-only for orders: its banner defers gate, budget and next-action text to the Release 12 pages, and its two link updates from the original handoff branch are the only differences from `93972218071ac88488f2cb0cc2f4c27bdbebd3a3` (`plan34/handoff-2026-11-10`, fetched and diffed) |
| PR #260 evidence branch head | `730e7865173737615dcec8d1cf2494ec918ee032` on `plan34/gpu-validation-2026-11-10` | `git ls-remote`, fetch, `git show`; also `refs/pull/260/head` at the same SHA | Verified ref. **Not an ancestor of the pinned base** (`git merge-base --is-ancestor` failed). Evidence lives only on this branch |
| PR #260 run record | `validation/gpu/2026-11-10-cc084ebd9.md` at `730e7865` (198 lines) | `git show 730e7865:validation/gpu/2026-11-10-cc084ebd9.md`, read in full | Verified text. Interim record: "Paused for handoff; image and music passed, audio SFX and TTS failed, and the remaining matrix is pending" |
| PR #260 SFX pin audit | `validation/gpu/2026-11-10-sfx-candidate.md` at `730e7865` (3 lines) | `git show`, read in full | Verified text |
| PR #260 synthetic fixtures | `validation/gpu/fixtures/plan34-synthetic/` at `730e7865` | `git ls-tree` listing | Verified present on the branch. Synthetic media only; not the Matrix excerpt |
| Earlier evidence push cited by the handoff | `1874afa21f7ad9b9a5777c55daa0224b797831e4` ("Record handoff results and package synthetic GPU fixtures", 2026-11-10) | `git show -s`; ancestor of `730e7865` | Verified as a superseded intermediate head, not the final PR #260 head |
| PR #260 closure | Closed unmerged, 16 Nov 2026, branch kept | Recorded in [inputs](../inputs.md) at `373d248f` ("Closed pull request #260" section). No GitHub API call was made here | **Recorded, not independently re-verified** in this inspection |
| [Plan 12 inputs](../../../plans/12-multiple-inference-routes/inputs.md) D1 and CT-3 prerequisite | File at `081f7734`; CT-3 plan-branch merge cited there as `f7b2a7df340bb84edeaa973c4fc0c027251d85c2` | Read in checkout; the CT-3 SHA itself was **not** fetched or replayed (no Agent checkout) | D1 disposition verified as text. CT-3 custody on any F3 base remains **unobserved** here |
| Plan 12 PR #276 | Closed unmerged, per Plan 12 inputs D1 | `refs/pull/276/head` observed at `0fbc0ed8fb37991ec6cf687ff2ce1db86599d3d5`; closure itself not API-verified | Ref verified; closure recorded only |
| November candidate pins in the run record | Agent launch `cc084ebd9cf8d90d417ff302865d747652902390`; Runtime `4f5477cb0f5b03d28bec991a1fe34edcd8fc309f`; VibeComfy `e65f4941d09b1cb4d1dd5aae6171c73e648706f4` (and SFX repair `af5cb429bb43b405ed8780e760760a645c7c3920`); runpod-lifecycle `f2948817eeb94af8dee76be21f6d673724f1606e` | Read in the run record table and SFX audit | **Text only.** None of these product revisions was fetched, built or replayed in this Dev-only task |
| GPU output artifacts | Paths and SHA-256 hashes recorded in the run record text (Section 3) | `git ls-tree` of `730e7865` | **Missing from the repository tree.** No `gpu/outputs/` directory exists on the evidence branch; hashes are recorded observations, not re-verifiable artifacts here |

## 3. Observation-by-observation comparison

Each row compares a cited observation in the [handoff](../handoff.md) or
current [inputs](../inputs.md) against the PR #260 run record at `730e7865`.
"Matches" means the run-record text says the same thing. It does not mean the
underlying live event was re-observed: the output binaries are not in the tree
(Section 2), so passes below are recorded observations from November, on
superseded candidates, not live proof for any current claim.

| # | Cited observation | Source comparison | Verdict |
| --- | --- | --- | --- |
| 1 | The first run is partial, not release qualification | Run record line 3: "Paused for handoff … remaining matrix is pending". Handoff and current plan say the same | **Matches** |
| 2 | `image.t2i` passed on real RunPod HTTPS | Run record: PASS, task `5d8bfbb2260e4b9490e29f19cc76d48e` on `26eeaff4f90fc5b91e25e0769477a9081deee5d3`; output recorded as 512×512 PNG, SHA-256 `f9e2cca6…c89` | **Matches as recorded text.** Artifact not in tree; candidate superseded |
| 3 | `image.edit` passed on real RunPod HTTPS | Run record: PASS, task `a9a0685e7fb642958504f451e3961b7b` on `26eeaff4…`; SHA-256 `c5f62afc…eed4`. The record also notes this output was later overwritten by a second edit run (task `3788fc7bd8c541ec894c65a76fa5d151`, SHA-256 `9c29b155…72ab`) | **Matches as recorded text**, with the overwrite caveat. Artifact not in tree |
| 4 | `audio.music` passed on real RunPod HTTPS | Run record: PASS, task `8e6c768a6e854571952a74566c64cfeb` on `e9cb9e6b9bd54882375fa6413987630c8dbfd38f`; MP3 recorded as passing ffprobe and full ffmpeg decoding | **Matches as recorded text.** Artifact not in tree; different candidate from rows 2–3 |
| 5 | TTS failed; exact rejected field unknown | Run record: FAIL on `69d8cbc552211e4065bd4047e3859dea2ca049cd`, task `931687dc97674bd6a494ef4a758a0bb6`, `category=input; code=input_rejected`; "the exact input remains unknown" | **Matches.** No TTS pass exists in the record |
| 6 | SFX failed twice | Run record: task `6af17a3c4a05413d997b3841c647c4f3` on `4367cc5e04776f354726696b20e000886909d27b` failed at managed alignment `doctor` (`workflow_validation_failed`); task `344c0535f96c435f98d8e779ef59b13b` on `69d8cbc5…` failed `category=integrity; code=integrity_failed`. SFX audit: install manifest pinned VibeComfy `af5cb429…` while the pod engine recipe still pinned `e65f4941…`; mismatch is "a likely cause … not a proved cause" | **Matches.** Pin mismatch verified as text in both files; causation explicitly unproved in both |
| 7 | Plan 40 T6 wait/claim was live-proven, then the SFX command failed at doctor | Run record agrees: one waiting SFX command acquired a pod after two creates, then failed at doctor with no SFX output | **Matches.** Proves that capacity path on that candidate only; not an SFX or joined-candidate pass |
| 8 | Video `i2v`, `v2v`, `video-edit` and `h3_av` (Matrix 80.886–83.305 s) not run | Run record Step 2 table: all "Not run" on every placement. Matrix source unavailable; synthetic fallback prepared but "has not run" | **Matches.** No video result exists |
| 9 | Local-managed and attached placements unproved for every slot | Run record Step 2 table: `local` and `attached` columns are "Not run" for all slots, including the three passes | **Matches.** The passes in rows 2–4 are RunPod placement only |
| 10 | G1 isolated direct-VibeComfy smoke was folded into G2 | Run record: orchestrator decision recorded; "direct isolated G1 remains unrun" and a combined pass "cannot independently isolate a model/node issue" | **Matches.** Recorded deviation, not a G1 pass |
| 11 | All 18 rented pods released; final census empty at 16:41:15 UTC, 10 Nov | Run record pod table lists 18 pods, each released; census narrative and the handoff pin-audit paragraph record the empty 16:41:15 UTC census | **Matches for that window.** See row 13: the run record continues after this timestamp |
| 12 | Balance fell from $105.6454141266 to $102.5117504166, a difference of $3.1336637100 | Arithmetic verified here: 105.6454141266 − 102.5117504166 = 3.1336637100. Both the run record and handoff carry the same figures, qualified by background storage ($0.019/hr non-pod) and billing lag | **Matches arithmetically.** Attribution to release spend is explicitly **not** established (row 13) |
| 13 | (Later run-record entries, after the handoff snapshot) | Read-only censuses stayed at zero pods (10 Nov ~22:40 UTC; 11 Nov ~02:05, 04:40, 05:44, 06:41, 07:46 UTC) with no rental. Owner-authorized `runpodctl` readings then reported $102.3173059726 (~02:33 UTC, 11 Nov), $102.2784170838, $102.2589726394 and $102.2395281950 (~06:41 UTC, the last balance reading; check-in 10 records no new balance). The record conservatively counts the full account decrease against the cap "without claiming every charge is release spend", and earlier marks spend reconciliation **blocked** because the pinned lifecycle has no balance operation | **Differs from any "final" reading of row 12.** Row 12 is a 10 Nov 16:41 snapshot inside an interim record, not the account's final state. Billing attribution remains unresolved |
| 14 | Warm same-pod reuse remains unproved | Handoff: "Same-pod warm reuse after its receipt repair is also not yet proved". Run record: the warm edit passes used fresh pods; a same-lease second job reproduced the retained-snapshot error, fixed on CPU only (`89d13876…`), with "real GPU rerun and successful warm reuse remain unproved" | **Matches.** The two edit passes must not be read as warm-reuse proof |
| 15 | G5 hardware-only checks not proved | Run record "Additional checks" table: fetch destination vs checked models root, second-pod volume reuse without fetch, poll immediately after start, and large-output HTTPS transport are each "Not run"; cold/warm timings, overhead, reset-between-jobs and re-download evidence are "not observed" | **Matches.** No G5 cell is recorded as passed |
| 16 | GPU-marked audio parity tests give no coverage | Run record: collect-only exited 5 with 13 deselected; "no GPU-marked cells". Handoff repeats this as a coverage gap, "not a pass" | **Matches.** Deselection is not evidence |
| 17 | 11 Nov TTS diagnosis preparation | Run record: `machines setup` failed before any claim; "no pod was rented", "not a TTS cell result or a GPU pass" | **Matches.** No later TTS result exists in the record |

Two cross-cutting mismatches follow from the rows above and are recorded here
so Q1 does not have to rediscover them. First, the three passes ran on three
different candidates (`26eeaff4…` for image and edit, `e9cb9e6b…` for music),
so there is no single-candidate pass anywhere in the record; the current plan
requires the controls and combination on one joined candidate. Second, the
run record's own `[373d248f]` summary in current inputs — "image and music
passed, audio sound effects and text-to-speech failed, and i2v, v2v and
video-edit were not run" — is accurate as a summary of rows 2–8, but its
"facts still missing" list (final census, final spend) was written before the
later check-in entries in row 13 existed on the same branch. Q1 owns the
claim-by-claim mapping; this baseline only fixes which text is authoritative
for which window.

## 4. Changed assumptions

Each assumption below was held by an earlier record and no longer holds at the
pinned base. The authority for the change is named; none was changed by this
task.

1. **Live-go assumption reversed.** At `373d248f`, inputs marked scope
   "Pending", the plan was `queued`, and the owner's go and budget were still
   awaited. At the pin, the owner accepted scope on 12 Dec 2026; R18-0 runs
   alone first, Q1 and Q2 follow, Q3 stays held for authorized receipts, and
   D2 in [inputs](../inputs.md) denies live authority until providers,
   regions, model, fixture, cost, time, storage, stop condition and cleanup
   owner are recorded and approved.
2. **Budget figures do not carry.** The records variously cite $25 (8 Nov),
   $24 first run with a $20 stop (9 Nov), a $25 aggregate cap with $1 reserve
   (11 Nov check-ins), and in the handoff a $3/$3/$6 static split. Current
   [tasks](../tasks.md) states plainly that no old command or budget carries
   into the R18 queue. Any future live cell needs its own approved envelope.
3. **First-run allowance retired.** The [373d248f] tasks treated the first run
   specially ($24, "fix every issue"). Owner decision D1 at the pin keeps the
   9 November repeatable-validation requirement and treats the historic
   first-run allowance as historical only; an incomplete earlier run is never
   a passing gate.
4. **R12-P1 is historical, not carried.** At `373d248f`, R12-P1 required a
   live `h3_av` run immediately after Release 12 publication on the exact
   `PUBLISHED` tuple. The current queue retires it to the standing protocol
   (footnote in [tasks](../tasks.md)); Q1 must still account for it claim by
   claim, but R18-0 does not execute or pass it.
5. **G1 isolation was assumed, then folded.** The standing workstream still
   prescribes a direct VibeComfy smoke per slot before the Astrid route. The
   November run folded G1 into G2 for lack of a prepare-only route, so no
   isolated model-versus-routing isolation exists. The fold is a recorded
   deviation, not a new assumption this baseline adopts.
6. **One candidate was assumed; the passes span three.** Launch, image-proof,
   music and TTS/SFX attempts each ran on different integrations (Section 3).
   The current supplement freezes one joined candidate before its control and
   composition cells and resets the comparison if code changes between them.
   November passes therefore cannot be composed into a joined-candidate claim.
7. **The handoff snapshot was taken as final; the run record kept moving.**
   Rows 11–13: the empty census and balance delta are true for 10 Nov
   16:41 UTC, but the same branch later recorded zero-pod censuses into
   11 Nov and further balance decreases from continuing storage. Treating the
   handoff figures as final account state is the specific error the
   sense-check finding 3 in [sense-check](sense-check.md) required the plan
   to separate, and Q1 is tasked with that separation.
8. **Spend attribution was assumed readable; it is not.** The pinned
   runpod-lifecycle (`f2948817…`) exposes no balance operation, its cost
   summary only projects current rates, and the owner-authorized `runpodctl`
   readings were explicitly a conservative count, not attribution.
   Until an authoritative current balance exists, no allocation can be
   computed from the November readings, which are also stale.
9. **SFX pin drift was assumed benign; it is the leading unproved suspect.**
   The install manifest and the engine recipe duplicated the VibeComfy pin
   and disagreed (`af5cb429…` vs `e65f4941…`). The audit records this as
   likely, not proved, cause; the routed follow-up is one derived pin or an
   install-time equality check, plus pod HEAD verification. Recorded here
   only; no fix is made by this task.
10. **Warm reuse was assumed from edit passes; same-lease reuse failed.**
    A snapshot-receipt defect blocked the second job on one lease. The CPU
    repair is recorded, but successful warm reuse on a GPU remains unproved
    (row 14). Warm timings, overhead and reset-between-jobs were never
    observed.
11. **GPU-marked coverage was assumed to exist; it collects nothing.** The
    audio/sfx and audio/tts selectors deselect (13 cases), and the
    GPU-only G5 cells were never run. CPU fixes for TTS prompt handling,
    failure diagnostics and the warm receipt are recorded as CPU-tested
    only; none is GPU proof, per the handoff's own warning.
12. **The Matrix excerpt was assumed available; it was not.** The requested
    80.886–83.305 s excerpt is absent from the assigned environment, and the
    synthetic fixture (real bytes on the PR #260 branch, Section 2) both
    never ran and could not substitute for the requested footage. The
    current plan keeps synthetic media labelled as flow validation only.
13. **Plan 12's prerequisite was varied for offline work only.** Plan 12 D1
    varies the 10 November ordering: E1 may proceed offline after reviewed,
    landed F3 and this documented review of the first GPU evidence. Full T8,
    completion and live proof stay open. At the observed Agent refs
    (Section 1) F3 has not landed — every Release 18 Agent branch still sits
    at `fc7f5221…` — so the varied prerequisite is not yet satisfied, and
    CT-3 custody remains to be checked on the actual F3 base before E1.
14. **Base discipline changed.** The handoff's next actions assume
    `int/32-one-generation-path` and its own budget text; the handoff banner
    now forbids following them. The lane brief instead pins Dev `main`, the
    Release 18 Agent base descended from Release 17, and forbids stacking on
    the raw Plan 132 or 128 branches or on the old Dev release ref. The Dev
    `release/18/plan-34` branch does not exist yet and must not be treated as
    cut (Section 1).

## 5. Gaps and what remains unproven

Explicitly unproven at the pinned base. "Unrun" and "missing" below mean no
recorded observation exists in the sources above; they are not failures of
cells that ran.

- **R12-P1:** no live `h3_av` result on a published tuple exists in any
  source inspected. Unrun.
- **G1:** isolated direct-VibeComfy smoke per slot — unrun (deviation, row 10).
- **G2:** TTS and SFX have failures only, on superseded candidates; video
  `i2v`/`v2v`/`video-edit` and `h3_av` — unrun; `local` and `attached`
  placements — unrun for every slot, including GPU-marked local voice
  coverage, which collects nothing.
- **G3:** repairs are CPU-tested and pushed; TTS root cause is unknown
  pending Plan 40 T9 diagnostics, and the SFX pin alignment has never been
  run on a GPU. In progress, not closed.
- **G4:** second pass on one fixed integrated candidate — not started.
- **G5:** models-root equality, second-pod volume reuse with zero fetch,
  poll immediately after start, and large-output HTTPS transport — all
  unrun. Bootstrap time against the paid deadline and reset on a real
  Runtime were exercised only incidentally on superseded candidates during
  November debugging; no G5 cell is recorded as passed, and Q1 must carry
  these two items explicitly rather than reading incidental resets as a
  G5 pass.
- **Release 18 supplement cells A–G** ([qualification](qualification.md)):
  none has run on a joined candidate. There are no Modal, native-Wan,
  installed-tool, managed-service or hybrid receipts. Keeping Q3 held is
  correct; nothing in November evidence discharges any cell.
- **Producer prerequisites:** F3, W4, M5, PG17-4, IP4 and MIX have not landed
  at the observed refs; CT-3 one-copy custody is unobserved on any F3 base.
  E1 and downstream consumers stay queued until the orchestrator verifies
  ancestry and replays the handoffs.
- **Billing:** current balance and after-census are stale (last readings
  11 Nov 2026); storage billing continued past them; attribution of the
  $3.13…$3.41 observed decreases between release spend, background storage
  and billing lag is unresolved; no supported lifecycle balance operation
  exists at the recorded pin.
- **Artifacts and defaults inventory:** pass outputs exist only as recorded
  hashes in interim text; the current default-slot inventory has not been
  derived here because it must come from an installed revision, which this
  Dev-only task does not build. Q1 owns that derivation and the
  claim-by-claim evidence map.

## 6. Focused proof for this card

Run in this Dev checkout at the pinned base, before writing this file:

- `git rev-parse HEAD` → `081f7734f665b773d9d7fc27b6aaef413cf50313`
- `python3 scripts/astrid_dev.py check` → exit 0, no output

And, after writing it, the same check was re-run on the edited tree; its
result is recorded on the task's Proof trailer and in the handoff for this
card, not asserted here. Every cited observation in Section 3 was compared
with its source text at the exact SHAs in Section 2: the handoff and Plan 12
inputs at the pin, the historical plan files at `373d248f…`, and the PR #260
run record and SFX audit at `730e7865…` on their own branch. Missing refs
(Dev `release/18/plan-34`, Agent product revisions, output artifacts) and
unobserved evidence (CT-3 custody, GitHub closure states, installed defaults)
are marked as such above. No live pass is inferred anywhere in this record,
and no uncut plan branch was used.
