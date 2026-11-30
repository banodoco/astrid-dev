# What's next — Release 16 friction sweep

[Plan](plan.md) · [Board](items.md) · [Inputs](inputs.md) · [Handoff](handoff.md)

**Status:** the owner put the run on hold on 30 November 2026, after I17b attempt 2: "lets hold off on any further work after this fix attempt … but do measure it and make plans for whats next". Nothing below is dispatched. Each part waits for the owner to resume it. Everything planned here sits on `release/16/plan-112`, or on its own task branch, and nothing has reached `release/16/main`.

## Wave 1 where it stands

| Item | State | Where |
| --- | --- | --- |
| I1–I16, I17a, I18a–c | verified | `release/16/plan-112`: agent `046b479c`, runtime `a19947e`, app `9b66ffab` |
| I17b, render overhead | attempt 2 kept on `task/112/I17b-a2` (`817871f0`), not merged | [record](attempts/I17b.md) |

**Measured on 30 November 2026,** on the real 2,500-frame film. Plain FFmpeg takes 8.8 s.

| | Wall time | Task time |
| --- | ---: | ---: |
| Remotion (before Plan 112) | 181 s | — |
| FFmpeg default (I17a) | 58.7 s | about 47 s |
| With I17b attempt 2 | 23.4–25.0 s | 15.6–17.1 s |
| With I17b attempts 3–4 (`c20c73da`) | 21.1–23.4 s warm, 27.8 s cold | 16–18 s |
| With I17b attempt 6 (`7746406f`) | **18.0–18.5 s warm**, 23.7 s cold | — |

Every run used `rendering.ffmpeg` and produced 2,500 frames at 51.78 dB PSNR.

## I17b: the remaining render overhead

The target is the whole command in at most 18 s. The command takes about 24 s; the task itself already meets the target.

| Cost | Seconds | Decision | Why |
| --- | ---: | --- | --- |
| Land attempt 2's fix | — | **now, when resumed** | Merge `task/112/I17b-a2` onto `release/16/plan-112`, after the trial merge against `release/16/plan-87` offered to the Lead |
| Pack discovery on the client, 5 passes | 5–6.5 | **its own plan** | The cost is spread across five passes, each of which fingerprints content so edits are detected. Fixing it means one discovery per command with reuse that still detects edits, and that touches every CLI command, not only render. Proposed plan below |
| `support()` and 39 ffprobes | 3.8 | **later**: an issue in Release 17 | Two support calls, and probes repeated across the nested renderer call. Check: a count test of probes per clip |
| First host attachment after a restart | 5.9 | **later**: an issue in Release 17 | One-off startup cost, not repeated warm work |
| AAC encode of the 104 s mix | about 6 of the 8 s | **later**: an issue in Release 17 | Reuse an encoded mix keyed by its digest, or copy an audio stream that already conforms. Check: a second render of an unchanged mix encodes no audio |

**Proposed plan: "One pack discovery per command".**
- **Model:** [Plan 54](../54-warm-latency/plan.md), with each repeated cost as a card proved by a count.
- **Outcome:** a warm `timelines render` of a media-only film in at most twice plain FFmpeg, end to end.
- **Stages:**
  1. Attribute the five discovery passes to their callers.
  2. Cache discovery for one command, keyed by the content fingerprints discovery already computes.
  3. Remove the duplicate passes.
- **Proof:** the number of discovery passes per command, plus an edit-detection test that a changed pack is still seen.
- **Overlap:** the plan touches pack discovery shared with every command, so it needs the Lead's placement. Release 17, hardening, is the likely home.

## Wave 2 and later: proposed from the triage

The source is the triage of 154 open issues against `release/16/main` on 29 November 2026. Each wave re-runs its red checks at dispatch, because the issues predate the branch.

On 30 November the owner chose to do every remaining small fix in Release 16. The board now holds them.

| Wave | Theme | Items | Route |
| --- | --- | --- | --- |
| Verify and close | already fixed | #614, #637, #785, #905, #926, #958, #964, #966, #973, #1477, and #1503 (fixed by I6) | N |
| 2 | messages and diagnostics | #1397 (three tracebacks), #1413 (timeout shown as an identity failure), #935 (generic workspace message), #1504 (storage formatting) | N |
| 3 | timeline SDK and CLI | #1394 (`show --json` paging), #1406 (deleting a parent clip refused), #1412 (imported video has no resolution), #1436 (dry-run crash) | N |
| 4 | the editor | #930 (preview data attribute), #1507 (bootstrap), #2269 (editor test), #1433 (App part) | N |
| 5 | generation and VibeComfy | #583 (`--inputs-json` drops `--edit`), #1396 (capability hint), #622 with #626 (Foley: one root), #836 | N |
| 6 | astrid-dev tooling | #603 (completion count), #615 (stale agent-test fixtures), #632 (`--base` required), #1234 (skill text) | N |
| 7 | harder | #607 (generate reaching provider-only entries), #1017 (non-daemon reconcile thread), #1238, #1253 (render) | X |
| 8 | test health | #621 (flaky Pinokio readiness), #636, #639, #1307, #1294 | N |
| 9 | remainder | #1408 (project-pack validate), #1657 (accept path), #1254 (credential message) | N, X |

Before wave 2, re-triage two clusters against work that has landed since:
- **The 64 MiB media cap** (#1235, #1237, #1261): Plan 79 LM-1 now streams imports, so these are probably Owned or verify-and-close.
- **The restart and environment cluster** (#759, #1503, #1728): I6, I10, I13 and I18 address much of it.

## Cause notes to file

One `idea` issue each, for discussion with the owner. A wave never fixes these.

| Cause | Symptoms | Parent idea |
| --- | --- | --- |
| Runtime reports one reason | #575, #582, #591 | A task can be blocked for several reasons, but the Runtime reports only the first; the read model should carry them all |
| Timeline edit scope | #1401, #1403–#1405, #1409, #1430–#1432 | Which edits a shot's own media allows is decided in several places |
| Preview against render | #1411, #1433, #1434, #1469 | The editor preview and the final render disagree. I17a gave renderer routing one rule; timing and layout still have several |
| Stuck recovery | #1472–#1476, #1501, #1502, #1514 | Partly settled by I18. Re-triage what remains |
| Installer identity | #815, #818, #825 | The install record and the launchd label come from HOME, not from `--root` |
| RunPod lease | #616–#618, #627, #628 | The lease table and the claim path each judge the same lease |

The two other candidate clusters, the 64 MiB cap and the render environment, are re-triaged first, as the waves section says.

## Later list dispositions (proposed for close-out, SW-2)

| Entry | Proposed disposition |
| --- | --- |
| Restart deadlock | Done: moved to I18 and verified |
| Storage estimate names the wrong renderer (`storage.py:632`) | An issue in Release 17, with its check: the estimate names the renderer the router chose |
| Vendored-client parity drift (Plan 79) | A comment on Plan 79's issue and board, with the failing test. It belongs to Plan 79 |
| I17b's later costs (probes, first attachment, AAC encode) | Three issues in Release 17, with the checks above |
| Pack discovery | The proposed plan above, with the owner and the Lead |

## Owner questions before resuming

1. **D3, the owner:** who runs the rest of the sweep?
2. **Resume:** land I17b attempt 2 now, after the Plan 87 trial merge, or hold it to the plan PR?
3. **Wave 2:** start, or close Plan 112 at wave 1 and move waves 2+ to Release 17's sweep? The freeze is 3 December at 09:00 Berlin.
4. **The pack-discovery plan:** propose it for Release 17?

## Visualize on the real film (measured 30 November 2026, on `c20c73da`)

Run against *Into the Minkhole*: 104 s of single media clips on one track, with no transitions and no text. Every frame meets WP4's FFmpeg frame-grab rule.

| Call | Frames | Wall | Queued | Capture | Engine |
| --- | ---: | ---: | ---: | ---: | --- |
| `--at 10 --mode composed`, first call | 1 | 89.2 s | 48.0 s | 30.7 s | Remotion |
| `--at 40 --mode composed` | 1 | 51.8 s | 11.7 s | 34.8 s | Remotion |
| `--at 10 --mode inputs` | — | 2.6 s | — | — | none (source frames) |
| `--view contact` | 11 | 54.9 s | 12.5 s | 37.0 s | Remotion |
| `--view filmstrip --range 20..30` | 20 | 52.0 s | 11.4 s | 34.6 s | Remotion |
| `--view motion --range 20..24` | 9 | 51.7 s | 10.9 s | 36.1 s | Remotion |

**Finding: WP4's FFmpeg frame grab never fires on a Runtime project.** The visualize registry holds managed media (`media_id: sha256:…`) with no `file` field. `plan_frame_grab` (`timeline_visualize/ffmpeg_frame_grab.py:51`) resolves the source through the FFmpeg backend's `_asset_path` (`ffmpeg/support.py:617`), which raises "has no local source file". Its `except` returns `None`, so every frame falls back to Remotion without saying why. Render does not hit this, because the host materializes inputs before the renderer runs. WP4's tests used fixture registries with local `file` paths.

Capture costs about 35 s whether it draws 1 frame or 20, so the cost is Remotion's fixed startup, not drawing. Queueing adds about 11 s when warm.

**Proposed item, I19: visualize grabs managed media with FFmpeg.** Route X.
- Resolve managed media in `plan_frame_grab` the way the host's materialization does, by `media_id` from the object store.
- Record a reason whenever a frame falls back to Remotion, instead of returning a silent `None`.
- Fixed-check: on a Runtime project whose media are managed, `--at` in composed mode reports `ffmpeg_frame_grabs.fresh ≥ 1` and no Remotion lease; it is red on `c20c73da`. The parity check is WP4's: at least 45 dB PSNR against the rendered frame.
- Expected result: a composed frame of this film in a few seconds instead of about 50.

The wider proposal still stands: route visualize windows by the render rule (`core/rendering/routing.py`), so that layered clips and overlays are also drawn by FFmpeg. That change builds on I19.

## Visualize: where the time goes, and the plan to make it small (30 November 2026)

Four Codex Luna hunters worked on this. V1 ran a live trace with full access, then restored the Runtime. V2, V3 and V4 read the code and timed pieces locally. Their reports are `/home/user/r16/sweep/w1/codex/viz-v{1,2,3,4}.out.txt`, and V1's trace is `/home/user/r16/sweep/w1/viz-trace/cli.jsonl`. The manager split V1's queue window from that trace.

**A warm composed frame of the real film (`--at 44`), traced live: 58.3 s.**

| Stage | Seconds | What runs | Needed for a frame FFmpeg can draw? |
| --- | ---: | --- | --- |
| CLI preflight | 3.2 | five pack-discovery passes before the request (`cli_visualize.py:1034`) | One pass at most |
| Admission, claim, materialization | about 1.4 | task submit, claim RPC (0.4 s), materializing 12 managed media (0.24 s) | Yes |
| Remotion lease and worker start | about 8.7 | the host takes a Remotion renderer lease for **every** `rendering.timeline_visualize` task before the worker launches (`generic_host.py:10626`), then starts the worker | **No.** Only frames sent to Remotion need it |
| Executor setup | 1.0 | `execute_filmstrip` before the pack build | Partly |
| Capture | 39.7 | one Remotion worker request for one frame. The frame grab planned nothing (I19) | **No** |
| Compose, output checks, fetch | about 1.9 | compose 0.86 s; validation; the client polls once a second | Mostly |

Inside the Remotion request, the bundle is rebuilt on every call: the worker deletes it and runs `remotion bundle --bundle-cache=false` (`remotion/src/astrid-frame-worker.mjs:208`, `323`). Two bundles timed locally took 13 s and 12 s. The browser is already kept warm (about 1 s to launch). `selectComposition` and `renderFrames` run once per call, and there is no fixed sleep. The remaining ~27 s inside the request is not split yet.

**A cache hit still takes 15.7 s** (0.46 s capture and 8.8 s queued). That is the fixed overhead the trace shows, with nothing to draw.

**The raw floor:** ffmpeg draws one 1280×720 frame from a film source in 0.53 s, and 11 or 20 frames in parallel in under 0.5 s (V4). `--mode inputs` takes 2.6 s end to end.

### The plan, in order

Each item has a fixed-check that fails today. Predicted times are for a warm composed frame of this film.

| Item | Change | Route | Saves | Fixed-check |
| --- | --- | --- | ---: | --- |
| **V-a (I19)** | `plan_frame_grab` resolves managed media through the host's materialized object map and root, which the host already passes to the worker (`generic_host.py:9148`). It checks the path is a regular file under that root, with its digest, and never reads the CAS directly. It returns a reason code for each fallback (no single clip, transition, structure, theme, missing asset, grab failed) instead of a silent `None` | X | ~39 s | `ffmpeg_frame_grabs.fresh ≥ 1` and zero Remotion requests on a managed-media project. PSNR ≥ 45 dB against the render |
| **V-b** | Take the Remotion lease only when the frame plan has Remotion misses. The host plans eligibility from the admitted snapshot before launch, or the worker asks for a lease on demand | X, maybe S (the lease is handed over as an fd at launch) | ~7 s | An all-FFmpeg visualize task acquires no renderer lease, and its queue is under 2 s |
| **V-c** | One pack discovery for the visualize command. Find why the gateway scope from `c20c73da` does not cover this path | N | ~2.5 s | One discovery pass per visualize command |
| **V-d** | The client follows the task by event or adaptive polling, not a fixed 1 s poll | N | ~0.5 s | Fetch starts within 100 ms of the task ending |
| **V-e** | For frames that still need Remotion: a bundle cached by a source digest that includes the generated registries and staged assets, then a split of the remaining ~27 s | X, then S | ~12 s, then more | A second Remotion visualize with an unchanged source runs no `remotion bundle` |
| **V-f** | Draw any timeline the FFmpeg backend accepts: overlays, text, a static two-track overlay. Use the backend's own filter graph (`resolve_render_command_inputs`, `_asset_input_argv`, `build_filter_graph` in `ffmpeg/command.py:176`), trimmed to the frame or window, with `-frames:v`. Route by `core/rendering/routing.py`, as render does | X | Remotion for most frames | Parity of at least 45 dB on fixtures with layers and text |

**Prediction:** V-a alone brings a warm composed frame from about 58 s to about 18 s. V-a with V-b and V-c bring it to about 5 s. With V-d it is about 4 s, against a floor of 2–3 s. A frame that truly needs Remotion drops from about 52 s to about 40 s with V-e's bundle cache, before the rest of that request is split.

**Not proposed:** reading the CAS directly from the client, or skipping Runtime admission. V4 found both would bypass the host's authorization, digest verification and attempt custody, and the provenance of the frame cache depends on them.

## The remaining render overhead against existing plans (30 November 2026)

This maps each cost from the attempt-6 trace (a 17.8 s warm render) to the plan that already owns it, where one does. A cost a plan owns is handed to that plan with this evidence; Plan 112 does not fix it. The routes are N, X and S.

| Cost (s) | Existing plan and task | State of that task | Home | Route |
| --- | --- | --- | --- | --- |
| Runtime launcher connection, 1.18 | Plan 81 US-3 (cheaper source proof); Plan 92 GS-1 (thin client and resident host) | US-3 done. Its record says the launcher connection is still 1.0–1.1 s afterwards. GS-1 queued | **General: Plan 92** | S |
| First client pack discovery, about 1.0 | Plan 82 RA-0b (shipped-pack caches across commands, predicted about 1.0 s); Plan 92 GS-3 (own and project packs) | RA-0b open; Plan 82 paused | **General: Plan 82** | X |
| Host claim wait 0.45, and the client polling until it sees the end 1.26 | Plan 55 LS-7 (the Runtime hand-off, so neither side polls) | First half merged on `release/14/plan-55` (Runtime #58, Agent #384), but it is **not in the Release 16 code**; Plan 55 is paused | **General: Plan 55**, a re-port to the current lines | X–S |
| Client work with no span, about 1.2, plus 36 Runtime calls (0.37) | Plan 81 US-6 (a timeline command reads each thing once) | Deferred by the owner; partly landed | **Here first:** add spans to see what it is (N), then hand it to Plan 81 or fix it here | N, then X |
| A Python process per stage: action 0.46, support 1.30, render 0.50 | Plan 55 LS-8 (resident sessions, a capability for packs) | Done | **Here:** run support inside the render child (X). Resident renderer work through LS-8 is its own plan later (S) | X |
| Render service setup, 0.96 | none | — | **Here:** a span, then a fix | N, then X |
| Audio encode, 6.5 | none | — | **Here, an owner choice:** encoder or setting | N |
| Visualize V-a, V-b, V-d to V-f | none | — | **Here** | V-a X; V-b X–S; V-d N; V-e X then S; V-f X |
| Visualize V-c (five discoveries in one command) | Plan 81 (once per command) | done for the render path in `c20c73da` | **Here**, if it is a missing command scope | N |

Already done elsewhere, and not to be repeated here: Plan 81 US-3 (source hashing), US-4 (entry and registries once per command), RA-1b (lazy imports) and LS-8 (resident sessions).

## Wave 2, verified live (30 November 2026)

Integrated on `task/112/wave2-integration` (`31a26229`): `7746406f` plus I19a, I19b, I19c and I17c, all pushed as task branches. The focused tests pass. Measured on the real film with the scratch Runtime pointed at the integration, then restored.

**Two bugs that only a live task showed**, both fixed by the manager on `task/112/I19a`, each with a test that is red on the earlier commit:
- `e2e23aad`: `plan_frame_grab` built a placeholder `RenderRequest` to check the theme canvas. Inside a real task, that constructor validates against the inherited verified source, raises "verified source prepared timeline path differs", and the frame silently fell back to Remotion. The theme canvas is now judged from the theme path alone, and unexpected planning errors are labelled `planning_error` instead of `structure`.
- `d30f654a`: a Runtime project's registry carries the digest only in `media_id: sha256:…`. I19a's resolver required a separate `sha256` field, which its test fixture had but real projects do not.

**Visualize now draws every frame of the film with FFmpeg:** zero Remotion requests and no fallbacks.

| Call | Before (Remotion) | After |
| --- | ---: | ---: |
| New composed frame, warm | 47–58 s | **10.4–11.5 s** |
| New composed frame, first call after a Runtime restart | 89–94 s | 39.4 s |
| Filmstrip, 20 frames | 49–53 s | 12.5 s |
| Motion, 9 frames | 49–52 s | 12.1 s |
| Contact sheet | 46–55 s | 10.5 s |
| Capture alone, 1 frame / 20 frames | 32–40 s | **0.28 s / 1.1 s** |

What remains of a warm call (11 s): about 6.1–7.2 s queued before the executor starts, about 2 s of CLI start before the request, 0.6–1.1 s compose, and the fetch.

**I19b (lazy lease, Sol, `5fa733dc`):** the lease is now taken only on the first Remotion miss. Its isolated saving is about 0.4 s; live, the queue went from 6.7–7.8 s to 6.1–7.2 s. **The ~6.5 s queue is mostly something other than the lease.** It needs a trace (next item, I19d, route N): host claim, `_child_environment`'s pre-launch `_validated_runtime` (`generic_host.py:10074`, flagged by Sol), worker start, and executor setup.

The first call after a restart still queues ~30 s. That is cold host attachment and the first worker; Plan 92's resident host and #2345 own it.


## I19d: the visualize queue, located (30 November 2026)

Three Codex Luna hunters worked on it. T1 traced live with full access and restored the Runtime; T2 mapped the host side and T3 the client side, read only. Their reports are `/home/user/r16/sweep/w1/codex/w3/T{1,2,3}.out.txt`, and the instrumentation is `instrumentation-v6.patch`. T1's warm call (9.0 s wall, one fresh FFmpeg frame, zero Remotion requests) sums to its wall time:

| Stage | Seconds | Home |
| --- | ---: | --- |
| Client pre-admission: discovery (5 passes, the first about 1.0 s) and a capability registry load (about 1.2 s) | 2.14 | four extra passes: **I19c2, now**; first pass: Plan 82 RA-0b; registry: located by I19g |
| Task creation and admission | 0.40 | necessary |
| Host claim (about three attempts), preparation, materialization | 1.02 | Plan 55 LS-7 |
| **`_validated_runtime`: Remotion readiness checked before launch, then unused** | **2.65** | **I19e, now** |
| Worker process start; the worker imports the whole host module | 0.44 | **I19f, now** (about 0.25 s); the rest #2345 |
| Executor setup before the build | 1.03 | **I19g, now**: spans, then a fix |
| Capture, compose, validation | 0.77 | necessary |
| Client noticing the end (1 s poll) | 0.53 | Plan 55 LS-7 |

Before the request, every command also spends 0.91–1.11 s on the launcher connection and 0.41–0.46 s on host attachment, both Plan 92 GS-1. Evidence notes were added to LS-7, US-6, RA-0b and GS-1, and a comment to #2345.

**Wave 3 dispatched:**
- I19e: Terra, route X;
- I19f: Luna, N;
- I19g: Luna, N, the live owner;
- I19c2: Luna, N.

All are cut from `31a26229`. Predicted, if all land: a warm new frame in about 4–5 s.

## Wave 3, verified (30 November 2026)

Integrated on `task/112/wave3-integration` (`64b484f4`), on top of wave 2 (`31a26229`). Every task branch is pushed.

| Item | Change | Worker | Result |
| --- | --- | --- | --- |
| I19e | The Remotion readiness check before launch is deferred to the first Remotion miss (`4d3db6db`) | Terra | Saves the 2.65 s per FFmpeg-only call |
| I19g | The materialized timeline is matched without validating it twice (`5aa2cf24`) | Luna; Codex was cut off by its usage limit, and the manager finished it | About 1 s of executor setup. The red check is in `test_timeline_visualize_saved_revision.py` |
| I19f | The worker imports only its admission helpers (`fe607c71`) | Luna, two attempts (the first was cut off by the usage limit) | Worker import time 723 ms → 82 ms |
| I16b | **Regression from wave 1:** the FFmpeg routing rule and the frame grab imported renderer internals, which `test_no_production_backend_imports_outside_allowlist` forbids. They now use the backends' public APIs, with two allowlist reasons (`8c529a48`) | Luna | The boundary test passes; 460 focused rendering tests pass |
| I17e | **Regression from I17b attempt 2** (`817871f0`): `record.adapter` read on a record without one, and the host-session test's fake skipped the new lease `prepare()` handshake (`35a8f6cf`) | Luna, after the manager's first guard | `test_two_public_command_workers_settle_task_leases_then_host_drains_original` passes on the branch and on `release/16/main` |
| I19c2 | Four extra discovery passes per visualize command | Luna, then Terra; both stopped without a change | **Routed to Plan 81 US-6** (Release 17). The passes may already be cache hits under a timing span; about 0.5 s is at stake |

**How the regressions were found.** The workers' comparisons used an earlier Plan 112 commit as their base, and the venv lacked the `dev` extras, including `runpod-lifecycle`, so 44 RunPod test files never loaded. The manager installed the extras, set CI's variables and compared the whole wave with `release/16/main`:
- `release/16/main`: 222 failed, 272 errors;
- wave 3: 199 failed, 270 errors.

Only the two regressions above failed on Plan 112 alone. The sweep workstream now says to judge regressions against the release branch, in CI's environment, with narrow tests per item and one wide comparison per wave.

**Narrow check on the final branch:** 576 passed. One failure, `test_no_production_render_run_references_outside_allowlist`, also fails on `release/16/main`.

**Visualize, live on the real film:**

| Call | Morning (Remotion) | Wave 2 | Wave 3 |
| --- | ---: | ---: | ---: |
| New single frame, warm | 47–58 s | 11.4–11.6 s | **8.7–9.5 s** |
| 5 frames | about 50 s | 11.8 s | **7.7 s** |
| Every 5 s across the film (21 frames) | about 50 s | 13.6 s | **9.6 s** |
| First call after a Runtime restart | 89–94 s | 39 s | **12.7 s** |

Each call's own timer reads 5.8–7.7 s; the rest is the launcher connection and the host attachment, which Plan 92 owns. A single frame draws in 0.25–0.35 s and 21 frames in 1.2 s.

**Not landed.** `task/112/wave3-integration` holds waves 2 and 3 and the I17b render work. It lands on `release/16/plan-112` once the owner decides how I17b lands.
