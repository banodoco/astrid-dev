# Release 18 generation evidence — Q1 coverage map

Task Q1 in [Plan 34 tasks](../../../../plans/34-real-gpu-proof/tasks.md). This file inventories the existing GPU gate unchanged, maps every prior claim (R12-P1 and G1–G5) to its source, separates the interim November report from the handoff snapshot and the later check-ins on the same branch, and registers every missing receipt. It records no live result: no GPU, provider, product or paid workload was run for Q1, and no November observation below is proof for a current candidate.

Authority, in order: the [portable-generation lane brief](../../../../releases/18/briefs/portable-generation.md), then Plan 34 [inputs](../../../../plans/34-real-gpu-proof/inputs.md), [plan](../../../../plans/34-real-gpu-proof/plan.md) and [tasks](../../../../plans/34-real-gpu-proof/tasks.md), then the [R18-0 offline baseline](../../../../plans/34-real-gpu-proof/evidence/offline-baseline.md), which Q1 extends claim by claim and does not edit. Where Q1's chronology differs from an implication in that baseline, Q1 states the correction explicitly in Section 4 and leaves the baseline file unchanged.

## Source identities used

| Source | Exact ID | Status here |
| --- | --- | --- |
| Original dispatch base | `df6bbc2545eb3e45b7707bdb7fae8cb7b2a2a719` (`origin/main` at original dispatch) | Ancestor of the current base; not the branch base for this continuation |
| Current base for this continuation | `70272ef95b5c872b6084b1a1e592ec86ad57d18c` (`origin/main`; `HEAD` of branch `task/34/Q1` before this edit) | Verified by `git rev-parse HEAD` in this workspace; gate, supplement and handoff below read at this base |
| Historical R12-P1 and G1–G5 rows | Dev tree `373d248fbb6457a37170905d624946ec2943c866`, `plans/34-real-gpu-proof/tasks.md` lines 9–14 in that tree | Read directly by `git show` in this workspace; this tree is an ancestor of the current base (merged), and the original rows survive verbatim there |
| Standing gate | [GPU validation workstream](../../../../agent/shared/workstreams/gpu-validate.md) at the current base | Read directly in checkout; unchanged by Q1 |
| Release 18 supplement | [Qualification](../../../../plans/34-real-gpu-proof/evidence/qualification.md) at the current base | Read directly in checkout; unchanged by Q1 |
| Handoff | [Handoff](../../../../plans/34-real-gpu-proof/handoff.md) at the current base | Read directly in checkout; reference-only for orders per its banner |
| Interim run record | `validation/gpu/2026-11-10-cc084ebd9.md` at `730e7865173737615dcec8d1cf2494ec918ee032` on `plan34/gpu-validation-2026-11-10` (PR #260) | **Not re-read directly in this continuation:** the `730e7865` object is absent from this checkout and no fetch was performed. Q1 relies on the R18-0 offline baseline's recorded `git show` comparison (secondhand here). **Not** an ancestor of the current base. Interim text as recorded there: "Paused for handoff; image and music passed, audio SFX and TTS failed, and the remaining matrix is pending" |
| SFX pin audit | `validation/gpu/2026-11-10-sfx-candidate.md` at `730e7865` (3 lines) | Secondhand via the offline baseline in this continuation; recorded with the run record |
| Synthetic fixtures | `validation/gpu/fixtures/plan34-synthetic/` at `730e7865`: `README.md`, `manifest.json`, `i2v`/`v2v`/`video-edit` request and asset-map JSON, `synthetic-source.mp4`, `synthetic-reference.png` | Present on the PR #260 branch only as recorded by the offline baseline's `git ls-tree`; not re-listed here, never run (see Section 4) |
| Output artifacts | `gpu/outputs/...` paths and SHA-256 hashes in run-record text only | **Missing from the repository tree** as recorded by the offline baseline. No `gpu/outputs/` directory exists at `730e7865` on that record; hashes are recorded observations, not re-verifiable artifacts |
| PR #260 closure | Closed unmerged, 16 Nov 2026, branch kept | As recorded in [inputs](../../../../plans/34-real-gpu-proof/inputs.md) at `373d248f` and in the offline baseline, which marks closure recorded but not independently re-verified. No GitHub API check was made in this continuation; the historical baseline is that PR #260 remained unmerged |

## 1. The existing gate, inventoried unchanged

The standing gate is the [GPU validation workstream](../../../../agent/shared/workstreams/gpu-validate.md). Q1 does not amend it. Its parts:

- **When it runs.** On owner request ("run full GPU validation") or as a release gate for any release that touches generation. No schedule; without the owner's standing budget, stop and ask.
- **Budget.** Hard cap $20 per run (owner, 9 Nov 2026); the first run (Plan 34) had $24. Before: read the balance and write it in the record; if the balance is below the cap, stop and tell the owner (`gpu-validate.md` line 42). During: after each cell, add the pod's elapsed cost to the running spend; when the next cell's **worst-case** cost would pass the cap, stop, release every pod, record the cells not run as `not run (budget)`, and end (line 43). After: spend is the balance difference; if it disagrees with the running total by more than $1, say so in the record. No November figure carries into Release 18: current tasks state plainly that no old command or budget carries into the R18 queue, and D2 in [inputs](../../../../plans/34-real-gpu-proof/inputs.md) requires a fresh approved envelope per live cell.
- **Pod hygiene.** Every pod action goes through runpod-lifecycle at the pin in Agent `astrid/packs/runpod/pins.json`, or through Astrid's own `astrid machines` which uses it; never the raw RunPod SDK or API. Census (count and each pod id with status) before and after every run, written into the record. A pod in the before-census that this run did not make is left alone and reported. Release every pod this run made, whatever happened. Never store or print a credential.
- **Matrix.** Rows are every slot from `astrid generate defaults --json` on the Agent revision under test, read at run time (never a hard-coded list), plus `h3_av` on the Matrix clip (80.886–83.305 s). Columns are placements: `runpod` always; `local` (managed install) only where a local GPU exists, otherwise run on the pod as a local placement and say so; `attached` (a ComfyUI the run starts on the pod or local GPU). Each cell is one `(slot, placement)` pair with pass, fail or not run. Section 3 records how the inventory is derived and why the current one is still missing.
- **Step 1 — VibeComfy smoke.** One pod in the storage volume's datacenter; per slot, run that slot's workflow directly with VibeComfy's own commands (`prepare`, `fetch`, `run`), no Astrid routing, so a failure is a model or node failure, not a routing failure. Also fills the volume once; models must not be downloaded again later.
- **Step 2 — Astrid route.** Same volume; `astrid generate <entry> … --placement runpod` per slot, then `local` and `attached`, warm reuse and volume cache. Record cold timing, warm timings, per-job overhead (total minus ComfyUI execution), that the second job reused the warm pod (same pod id), that the pod was reset between jobs (no leftover outputs or queue), and that no model was downloaded again. A slot that failed in Step 1 is `blocked (step 1)` here, not re-run. Send each output to the owner.
- **GPU-only checks (G5).** Also check what CPU cannot prove: fetch destination against the checked models root, volume reuse across pods, poll-after-start, transport under large outputs. Record each in the evidence file.
- **Failures.** Each failing cell goes to bug fixing: reproduce on CPU where possible, fix as a repair on the owning plan, then re-run that cell live. Release the pod while the fix is made, unless the fix is minutes away and the budget allows (`gpu-validate.md` line 87). A run ends when every cell passes or the budget is spent.
- **Evidence record.** One dated file per run (`<YYYY-MM-DD>-<short-sha>.md`, short SHA is the tested Agent revision) staged with the owning plan or release once the MS-7/D5 cutover applies, committed to astrid-dev and linked from its plan or release. Fields: requester; budget and balances before/after with running total; revision table (astrid-agent, astrid-runtime, VibeComfy, runpod-lifecycle); pod table (id, GPU, datacenter, volume, made by this run, released); census before and after; Step 1 table (slot, workflow, result, first failing line); Step 2 table (slot × placements, first failing line); timings line (cold, warm, overhead, warm pod reused, reset between jobs, models re-downloaded); failures table (cell, first failing line, CPU repro, issue or repair task, re-run result); limits. A cell passes only on a real output from the inner command bound to the listed revisions; a prepared-only result, a wrapper's green status or an earlier run is not a pass.
- **Never.** Run without standing budget or past the cap; leave a pod running or touch a pod this run did not make; store, print or commit a credential; use the raw RunPod SDK instead of runpod-lifecycle; patch around a failure on the pod and call the cell passed.

The Release 18 supplement ([qualification](../../../../plans/34-real-gpu-proof/evidence/qualification.md)) adds cells A–G (existing path, provider control, engine control, composition, author, managed service, mixed placement) on one frozen joined candidate, with F and G separate from A–E. It states the gate above is retained in full, including G5 concerns. None of A–G has run; Q2 and Q3 own the offline checker and the candidate comparison, not Q1.

### Fixtures the gate and its tests pin to

| Fixture | Pinned where | State |
| --- | --- | --- |
| Matrix clip, 80.886–83.305 s, for `h3_av` | Gate matrix row; historical plan and P34 rows | **Missing receipt.** Unavailable in the November assigned environment; no `h3_av` run exists |
| Synthetic H3 fallback (`tests/fixtures/h3_cpu/request.v2.json` plus a generated 57-frame clip) | Run record Step 2 note | Prepared, **has not run**; labelled pipeline-flow only, never a Matrix substitute |
| `validation/gpu/fixtures/plan34-synthetic/` (request/asset maps, `synthetic-source.mp4`, `synthetic-reference.png`, manifest) | PR #260 branch `730e7865` only | Present on that branch; never run; cannot substitute for the Matrix excerpt |
| Local-managed voice requirement (historical naming) `test_runpod_slot_path_cpu.py::test_local_managed_voice` | Historical plan "Included" item 4 and completion rule at `373d248f`, which named this case as the then `gpu`-marked test needing real weights on a real GPU (VibeComfy verifies each model's sha256) | **Missing receipt** for that historical requirement; no pass recorded. **Current stand-in is different:** in the read-only Agent checkout inspected for this continuation (`.../portable-host/base/astrid-agent`), `test_local_managed_voice` at `tests/integrations/test_runpod_slot_path_cpu.py:686-695` is unmarked (module `pytestmark` is `integration` only) and runs against a CPU `SlotPod` stand-in with no real weights. The current stand-in must not be read as the historical GPU-marked case passing |
| November audio-parity selectors `tests/integrations/test_dry_run_equals_live_run.py -m gpu` (audio/sfx and audio/tts) | November run record "Additional checks" as recorded in the offline baseline; handoff test-coverage follow-up | **Missing receipt (November).** Collect-only then exited 5 with 13 deselected and no GPU-marked cells collected; deselection is a coverage gap, not a pass. The 13 deselections concern that November audio-parity coverage only. They are not evidence about the voice test above and not a claim about current collection: in the Agent checkout inspected above, that file's module mark is `integration` and its cells run against a CPU ComfyUI stand-in |

## 2. How the current default inventory is derived

Rule: [qualification](../../../../plans/34-real-gpu-proof/evidence/qualification.md) line 3 — "The default-slot inventory comes from the installed revision. Never infer support from source discovery." The gate says the same operationally: every slot from `astrid generate defaults --json` on the Agent revision under test, read at run time, never a hard-coded list. The handoff's per-cell shape repeats it: obtain slot and mode names from the exact installed `astrid generate defaults --json` and `--help`.

What was observed in November is historical only. The interim run record, as recorded in the offline baseline (secondhand here; the `730e7865` object was not re-fetched in this continuation), states that the isolated Runtime's `astrid generate defaults --json` at launch SHA `cc084ebd9cf8d90d417ff302865d747652902390` returned eight slots, and its Step 1 table lists them with default entries:

| Slot (November observation) | Default entry recorded then |
| --- | --- |
| `audio.music` | `audio/minimax_music_3` |
| `audio.sfx` | `audio/hunyuan_video_foley` |
| `audio.tts` | `audio/qwen3_tts_custom_voice` |
| `image.edit` | `qwen-image-2.1-turbo-edit` |
| `image.t2i` | `qwen-image-2.1-turbo` |
| `video.i2v` | `h3` |
| `video.v2v` | `h3` |
| `video.video-edit` | `h3` |

Plus `h3_av` on the Matrix clip as a separate matrix row, not a defaults slot.

**Current inventory: missing receipt, deliberately not derived here.** Q1 is Dev-only and builds no installed revision and uses no GPU, so there is no installed `astrid generate defaults --json` output to record. This continuation inspected the read-only Agent checkout named in Section 1 for one purpose only — the current `test_local_managed_voice` stand-in — and derived no defaults inventory from source discovery, per the rule above. The November list must not be copied forward as current: the three recorded passes ran on two different later candidates, and the supplement freezes one joined candidate whose installed inventory the Lead records in the immutable `expected.json` before any attempt (qualification, "Freeze before running"). Q3 compares the Qualifier's observed index against that inventory. Until then every "supported default slot" claim for Release 18 is unproven, including slots present in source.

## 3. Claim map — R12-P1 and G1–G5 against their sources

"Recorded pass" means the interim run record text, as compared in the R18-0 offline baseline, says the cell passed. Q1 did not re-fetch the PR #260 branch in this continuation (the `730e7865` object is absent from this checkout), so run-record details below are secondhand via that baseline unless a row cites the handoff, the historical rows at `373d248f`, or another source read directly. The output binaries are not in the tree (Section 1 source table), so a recorded pass is a November observation on a superseded candidate, not re-verifiable here and not live proof for any current claim. "Missing receipt" means no recorded observation exists in the sources Q1 inspected.

### R12-P1 — live `h3_av` qualification immediately after Release 12 publication

Claim at `373d248f`: install the exact published manifest, verify Agent/Runtime/VibeComfy/ComfyUI/lifecycle identities, exercise the supported `h3_av` path live, with exact tuple and manifest digest, input identity, task/output identity, provider/pod identity, consent and full spend, census before rental and after release, no owned pods left. Dependencies included a `PUBLISHED` exact tuple containing `h3_av`, reconciled census and spend, and consent plus budget covering the run.

Source comparison: no published tuple, no manifest digest, and no `h3_av` task or output appear in the run record, the handoff, or the [offline baseline](../../../../plans/34-real-gpu-proof/evidence/offline-baseline.md) Section 5, which marks R12-P1 "unrun."

| Disposition | Detail |
| --- | --- |
| Verdict | **Unrun. Missing receipts:** published tuple, manifest digest, `h3_av` input identity (Matrix excerpt itself missing), task/output identity, pod identity, consent record, reconciled spend |
| Current queue | Retired to the standing protocol by the footnote in current [tasks](../../../../plans/34-real-gpu-proof/tasks.md); accounted for here, discharged nowhere. No old budget carries into this queue |

### G1 — wipe and fill the storage volume; VibeComfy smoke per slot

Claim at `373d248f`: one pod in the volume's datacenter, VibeComfy's own `prepare`/`fetch`/`run` per slot workflow, each producing an output or a recorded real-hardware failure, volume holding the models.

Source comparison: the run record records an orchestrator decision to fold G1 into the first G2 cell because there is no product prepare-only entrypoint, and states a combined pass "cannot independently isolate a model/node issue." The handoff repeats the deviation. Pods in the run used ephemeral volumes; the existing network volume `2z2dlu1v8g` (`storage`, 200 GB, `EUR-NO-1`) was observed, not modified, so no wipe-and-fill of the storage volume is recorded either.

| Disposition | Detail |
| --- | --- |
| Verdict | **Deviation, isolated G1 unrun. Missing receipts:** per-slot direct-VibeComfy outputs or first failing lines, volume fill record. Combined G1/G2 passes (Section 3, G2) are not a G1 pass |
| Follow-up recorded | A product prepare-only/doctor entrypoint, or a durable scope decision; neither is in evidence |

### G2 — Astrid route on the Plan 32 candidate

Claim at `373d248f`: `astrid generate --placement runpod` for image, edit, voice, music and sfx, then `h3_av` on the Matrix clip; each output recorded and sent to the owner, models not re-downloaded, warm pod reused, census ending empty.

Source comparison, cell by cell (all passes are `runpod` placement only; `local` and `attached` are "Not run" for every slot):

| Slot | `runpod` recorded result | `local` | `attached` | Missing receipt |
| --- | --- | --- | --- | --- |
| `image.t2i` | PASS task `5d8bfbb2260e4b9490e29f19cc76d48e` on `26eeaff4f90fc5b91e25e0769477a9081deee5d3`; 512×512 PNG, SHA-256 `f9e2cca6…c89` | Not run | Not run | Output binary; owner-sent receipt not in sources |
| `image.edit` | PASS task `a9a0685e7fb642958504f451e3961b7b` on `26eeaff4…`; SHA-256 `c5f62afc…eed4`, later overwritten by a second edit run (task `3788fc7bd8c541ec894c65a76fa5d151`, SHA-256 `9c29b155…72ab`, fresh pod) | Not run | Not run | Output binary; warm-reuse reading explicitly disproved (see G5) |
| `audio.music` | PASS task `8e6c768a6e854571952a74566c64cfeb` on `e9cb9e6b9bd54882375fa6413987630c8dbfd38f`; MP3 recorded passing ffprobe and full ffmpeg decoding, SHA-256 `6f96c9fa…566a9` | Not run | Not run | Output binary |
| `audio.tts` | FAIL task `931687dc97674bd6a494ef4a758a0bb6` on `69d8cbc552211e4065bd4047e3859dea2ca049cd`, `category=input; code=input_rejected`, exact rejected field unknown (earlier task `07a72aa5386d45fbbe38f53a5954655f` also failed exit 2 with stage unknown) | Not run | Not run | Any TTS pass; exact rejected field; T9 diagnostic evidence |
| `audio.sfx` | FAIL twice: task `6af17a3c4a05413d997b3841c647c4f3` on `4367cc5e04776f354726696b20e000886909d27b` at managed alignment `doctor` (`workflow_validation_failed`); task `344c0535f96c435f98d8e779ef59b13b` on `69d8cbc5…` with `category=integrity; code=integrity_failed`. Pin audit: install manifest pinned VibeComfy `af5cb429…` while the pod engine recipe still pinned `e65f4941…`; "a likely cause … not a proved cause" | Not run | Not run | Any SFX pass; aligned-pin GPU rerun; pod HEAD verification |
| `video.i2v`, `video.v2v`, `video.video-edit` | Not run on every placement (synthetic input preparation reached at most a pre-pod CLI rejection) | Not run | Not run | Any video result; usable fixture run |
| `h3_av` (Matrix 80.886–83.305 s) | Not run | Not run | Not run | Matrix excerpt; any `h3_av` result |

Cross-cutting G2 facts the map must not lose: the three passes ran on **two** candidates (`26eeaff4…` for image/edit, `e9cb9e6b…` for music; TTS/SFX attempts on `4367cc5e…` and `69d8cbc5…`), so no single-candidate pass exists. Cold/warm timings, per-job overhead, warm-pod reuse, reset between jobs and model re-download evidence are recorded as "not observed." One sub-claim did pass live and is not a slot pass: the Plan 40 T6 wait/claim path (one waiting SFX command acquired a pod after two creates on `98x94crd6lf37k`), recorded on candidate `4367cc5e…` only.

### G3 — route failures to owning plans

Claim at `373d248f`: each failure becomes a row in its owning plan, fixed as a repair and re-run live.

Source comparison: repairs were pushed and CPU-tested (handoff recovery table; run-record failure entries), including the warm-receipt re-checkpoint (`89d13876…`), TTS prompt repair (`3f10f3b6…` via `37fb2000…`), safe failure diagnostics (`e0d95d7b…` via `69d8cbc5…`), and a long chain of image-path fixes (readiness timeout, GPU catalog id, reset diagnostics and credential, execution deadline, catalog capacity, pod installed origin, entry readiness, pod job CLI, canonical invocation, alignment and offer diagnostics, owned doctor schema). None of these is a GPU pass for the cell it repairs: the handoff warns that a CPU fix, a successful install or a capacity claim proves no inference pass, and the run record marks each live rerun separately.

| Disposition | Detail |
| --- | --- |
| Verdict | **In progress, not closed. Missing receipts:** TTS root cause (awaits Plan 40 T9 diagnostics; at the handoff T9 had "no accepted donor SHA yet," and the 11 Nov diagnosis preparation failed at `machines setup` before any claim, with "no pod was rented" and explicitly "not a TTS cell result or a GPU pass"); SFX GPU verification on aligned pins (`af5cb429…` in both install manifest and engine recipe, pod HEAD verified before generation); live rerun pass for every repaired image-path defect on one fixed candidate |
| Recorded likely cause, unproved | SFX pin duplication (`af5cb429…` vs `e65f4941…`) is "a likely cause … not a proved cause" in both the run record and the pin audit. Routed follow-up: derive one pin from the other or enforce equality at install, and include actual pod HEAD in qualification |

### G4 — second pass after Plan 32

Claim at `373d248f`: the same matrix on the one path, locally where hardware exists and on RunPod, as G2 plus local outputs.

Source comparison: handoff task state says "Not started: a complete second pass on a fixed integrated candidate remains due." No second-pass record exists in the run record; the later candidates were debugging integrations, not a fixed-candidate matrix pass, and `local`/`attached` remained unrun throughout.

| Disposition | Detail |
| --- | --- |
| Verdict | **Not started. Missing receipts:** complete matrix on one fixed integrated candidate; all local-placement outputs; a real local-managed voice output satisfying the historical requirement (Section 3, G5 detail; the current unmarked CPU stand-in does not satisfy it) |

### G5 — what CPU cannot prove

Claim at `373d248f` (Plan 32 review, 9 Nov, at `7209ffcc7…`): record a pass or fail for each of (1) `vibecomfy fetch` writes into the same models directory the engine checks (cited locations `comfyui_engine.py:69-73,178` checks the root, `:114-115` fetch ignores `rows`, nothing passes the models root to the VibeComfy subprocess); (2) the volume's models are reused by a second pod; (3) a poll straight after `job_start` does not read `missing` and kill the job (`machine_run.py:90-91`); (4) the HTTPS transport holds under large outputs. Also bootstrap time against the paid deadline and the reset on a real Runtime. The code locations are as cited in the historical task row; Q1 is Dev-only and did not re-inspect Agent source at those locations.

Source comparison: the run record "Additional checks" table marks all four numbered cells "Not run," and its Step 2 note records cold/warm timings, overhead, reuse, reset and re-download evidence as not observed. The sense-check finding 4 and the [offline baseline](../../../../plans/34-real-gpu-proof/evidence/offline-baseline.md) Section 5 require the three items below to be carried explicitly; incidental debugging contact is not a G5 pass for any of them.

| G5 item | Recorded evidence | Verdict and missing receipt |
| --- | --- | --- |
| (1) Fetch destination equals checked models root | "Not run" | **Unrun.** No fetch-destination vs checked-root equality observation |
| (2) Second pod reuses volume without fetch | "Not run"; pods used ephemeral volumes, the `storage` network volume was only observed | **Unrun.** No second-pod zero-fetch reuse |
| (3) Poll immediately after `job_start` | "Not run" | **Unrun.** No immediate-poll observation |
| (4) HTTPS transport under large outputs | "Not run" | **Unrun.** No large-output (hundreds of MB) transport observation |
| Local-managed voice (historical G5-adjacent requirement) | Historical plan at `373d248f` ("Included" item 4; completion rule): run voice through the managed local install with real weights, as the then `gpu`-marked `test_local_managed_voice` (VibeComfy verifies each model's sha256). Current Agent checkout inspected read-only: `tests/integrations/test_runpod_slot_path_cpu.py:686-695` defines `test_local_managed_voice` with no `gpu` mark (module mark `integration` only), driven by a CPU `SlotPod` stand-in | **Unrun — missing receipt.** No local-managed voice output on a real GPU is recorded, so the historical completion item "Local-managed voice has a real output, and Plan 33's `gpu`-marked case passes on it" has no recorded pass. The current unmarked stand-in is not that case and its pass would not discharge the requirement |
| November audio-parity GPU selectors (separate from voice) | November run record as recorded in the offline baseline: `test_dry_run_equals_live_run.py -m gpu` for audio/sfx and audio/tts then collected nothing (exit 5, 13 deselected, no GPU-marked cells) | **November coverage gap — missing receipt.** The 13 deselections concern November audio parity only, not the voice test and not current collection. Deselection is not evidence; no claim is made here about what current collection yields |
| Bootstrap deadline | Incidental only: readiness had an existing 900-second bound clipped to paid lifetime, with a later secret-free timeout-reason fix (`a010fa74…`, CPU-tested); an execution-deadline fix (`b0d5ae29…`) separates execution time from preparation capped by paid expiry (fake-clock CPU tests); one independent SFX attempt failed at paid admission with `deadline cannot cover the disclosed paid bounds` before any pod claim (driver allowed 60 s overhead, preflight took about 79 s) | **No G5 pass. Missing receipt:** a live bootstrap-time-against-paid-deadline observation on a real pod. The admission failure proves the guard fired once pre-claim; it does not prove bootstrap fits the deadline |
| Real Runtime reset | Incidental only: reset failed live several times (unknown substep, then fixed stage `runtime_ensure`); a fifth image task on candidate `9c1a03f1…` passed preparation and initial reset (`reset=taken`) before failing at the entry-readiness guard. Reset diagnostics, credential and origin fixes were CPU- and real-launcher-tested (`9ff8eb90…`, `301fe1c3…`, `54f94b4e…`) | **No G5 pass. Missing receipt:** a G5 reset-between-jobs cell on a real Runtime (pod reset, no leftover outputs or queue, bound to a passed cell). One incidental `reset=taken` during debugging, on a superseded candidate, with no following inference pass, must not be read as this cell passing |
| Warm same-pod reuse (related, handoff and baseline row 14) | Both edit passes used fresh pods; a same-lease second job reproduced the retained-snapshot error; CPU repair `89d13876…` recorded, "real GPU rerun and successful warm reuse remain unproved" | **Unproved. Missing receipt:** successful second job on the same lease/pod on a GPU |

## 4. Interim report versus handoff snapshot versus later check-ins

Three different texts are easily conflated. Q1 separates them because the sense-check finding 3 and the [offline baseline](../../../../plans/34-real-gpu-proof/evidence/offline-baseline.md) Section 3 rows 11–13 require it.

1. **The interim report** is PR #260's run record at `730e7865`, as recorded in the offline baseline (secondhand here). Its header says "Paused for handoff," its Step 1/Step 2 tables carry the cell results in Section 3, and its "Limits" section still says "No hardware proof yet" — text written before the dated entries appended after it. The record is add-only and interim: PR #260 was closed unmerged (16 Nov 2026, as recorded in inputs at `373d248f`; the offline baseline marks that closure recorded but not independently re-verified, and no GitHub check was made here) precisely because it cannot merge — Plan 34 was `queued` and the record is incomplete, with no completed-run file replacing it. A completed run needs its own dated record under the gate's evidence-record rule.
2. **The handoff snapshot** ([handoff](../../../../plans/34-real-gpu-proof/handoff.md)) freezes one moment inside that interim record: all 18 rented pods released, "Independent final census at 16:41:15 UTC was empty" on 10 Nov, and "Final independently verified GraphQL balance at 2026-11-10 16:41:15 UTC was $102.5117504166," an observed difference of $3.1336637100 from the original $105.6454141266, "including background storage and subject to billing lag," with pods `[]`. "Final" here means final **for that handoff packaging window**. It is not the account's final state, and the handoff itself forbids following its budget and next-action text.
3. **The later check-ins** are entries appended to the same interim run record after 16:41:15 UTC. They keep reporting zero pods but further balance decreases, so the snapshot figures stop being current the same evening:

| When | Census (pinned lifecycle) | Balance reading | Observed decrease from $105.6454141266 |
| --- | --- | --- | --- |
| 10 Nov 16:41:15 UTC (handoff snapshot) | Empty, 0 pods, $0/hr | $102.5117504166 | $3.1336637100 |
| 10 Nov ~22:40 UTC | Zero pods, read-only, no rental | No new balance recorded (no supported balance operation) | Still $3.1336637100 as last recorded |
| 11 Nov ~02:33 UTC (`runpodctl` v3.1.0, owner-authorized exception) | Zero pods ~02:34 UTC | $102.3173059726, rate $0.019/hr | $3.3281081540 |
| 11 Nov ~04:40 UTC | Zero pods | $102.2784170838 | $3.3669970428 |
| 11 Nov ~05:44 UTC | Zero pods | $102.2589726394 | $3.3864414872 |
| 11 Nov ~06:41 UTC | Zero pods | $102.2395281950 (last balance reading) | $3.4058859316 |
| 11 Nov ~07:46 UTC | Zero pods | None taken | — |

Arithmetic in the snapshot checks: 105.6454141266 − 102.5117504166 = 3.1336637100. The later decreases are also internally consistent (each reading is lower, at a $0.019/hr non-pod storage rate). One attribution datapoint exists for the first later interval only: hourly network-volume billing of $0.1944444515 for the requested interval matches the $0.1944444440 balance decrease after 16:41:15 within rounding, while two pod records totalling $0.3108287947 fall in the 16:00–17:00 bucket overlapping the snapshot and "that entire amount cannot be assigned after 16:41."

### Unresolved billing attribution

No allocation of any observed decrease to release spend exists, and none can be computed from these readings:

- The pinned runpod-lifecycle (`f2948817…`) exposes **no balance operation**; its cost summary only projects current hourly rates. Spend reconciliation was marked **blocked** in the record for exactly this reason. The runpodctl readings were an owner-authorized exception, explicitly conservative: "count the full observed account decrease against the release cap, without claiming every charge is release spend."
- Background storage at $0.019/hr continued after every reading; billing may lag; intervening top-ups or unrelated charges are unknown. The record names all four limits itself.
- Caps in the sources conflict ($24 first run with $20 stop; $25 aggregate with $1 reserve in the 11 Nov check-ins; $3/$3/$6 static split in the handoff) and **none carries** into Release 18.
- Every balance and census above is stale (last readings 11 Nov 2026) and predates any Release 18 candidate. Before any rental, a fresh census and an authoritative current balance through a supported lifecycle or Astrid capability are required; until then there is no usable allocation and no "final spend."
- Chronology correction: the inputs summary at `373d248f` is dated 16 Nov 2026 and itself cites PR #260 head `730e7865` — the same head that already contains the 10–11 Nov later check-ins in the table above. It therefore postdates those check-ins and was not written in ignorance of them, contrary to any reading of the offline baseline's closing timing remark. Its "facts still missing: the final pod census and final spend and balance reconciliation" is a completeness judgement about an interim record, not a claim that no later census exists: the later zero-pod censuses answer the census half for the 10–11 Nov windows they cover, but no completed-run final census exists, and the final-spend and balance-reconciliation half remains missing.

## 5. Missing-receipt register

Every receipt Q1 could not find, collected in one place for Q2/Q3. "Missing" means no recorded observation in the sources inspected; it is not a claim that an uninspected source lacks it.

1. Published Release 12 tuple and manifest digest for R12-P1; any live `h3_av` result.
2. Matrix excerpt fixture (80.886–83.305 s); any run of the synthetic fallbacks.
3. Isolated direct-VibeComfy G1 smoke per slot; storage-volume wipe-and-fill record.
4. Output binaries for the three recorded passes (hashes only); owner-sent receipts.
5. All `local` and `attached` placement results, including a real local-managed voice output satisfying the historical requirement formerly named by the then `gpu`-marked `test_local_managed_voice`. The current unmarked CPU stand-in at `test_runpod_slot_path_cpu.py:686-695` does not discharge this item.
6. Any TTS pass; the exact rejected TTS input field; Plan 40 T9 diagnostic evidence on a GPU.
7. Any SFX pass; aligned-pin (`af5cb429…` both sides) GPU rerun; pod VibeComfy HEAD verification.
8. Any video (`i2v`, `v2v`, `video-edit`) result on any placement.
9. G4 second pass: complete matrix on one fixed integrated candidate.
10. G5 cells (1)–(4); live bootstrap-against-paid-deadline observation; real-Runtime reset-between-jobs cell; cold/warm timings, per-job overhead, warm reuse, model re-download evidence.
11. Executable GPU-marked audio/sfx and audio/tts parity coverage. The 13 deselections are a November 2026 observation about that audio parity coverage only — not about voice, and not a statement of current collection, which Q1 did not run.
12. Current installed default-slot inventory from `astrid generate defaults --json` on a Release 18 installed revision (derivation in Section 2).
13. Authoritative current balance and a census fresh enough to reconcile against; any billing attribution splitting release spend, storage and lag.
14. Release 18 supplement cells A–G: all producer receipts (F3, W4, M5, PG17-4, IP4, MIX), Modal, native-Wan, installed-tool, managed-service and hybrid evidence. Q3 stays held until separately authorized installed receipts exist.
15. A completed (non-interim) dated evidence record for a full gate run on one candidate, with one publication and a clean resource census per the plan completion rule.

## 6. Focused proof for this card

Run in this Dev checkout on the edited tree, with no GPU:

- `python3 scripts/astrid_dev.py check` — result recorded on the task's Proof trailer and handoff, not asserted without running it here.

Sources read directly in this continuation: the historical R12-P1 and G1–G5 rows and the 16 Nov inputs summary at `373d248f…` by `git show`; the gate, supplement, handoff and offline baseline at the current base `70272ef…` in checkout; and, read-only in the Agent checkout, `test_local_managed_voice` at `tests/integrations/test_runpod_slot_path_cpu.py:686-695` (unmarked CPU stand-in) together with the module marks of `test_dry_run_equals_live_run.py`. Sources **not** re-read here: the interim run record and SFX audit at `730e7865…` (object absent from this checkout; no fetch performed) — every run-record detail above is secondhand via the offline baseline's recorded comparison, and PR #260's unmerged closure is recorded in that baseline and in inputs at `373d248f`, not independently re-verified here. No current defaults collection, GPU test collection or live workload was run. Missing receipts are marked as missing throughout; no live pass is inferred, and the November candidates remain superseded.
