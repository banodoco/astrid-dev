# What's next — Release 16 friction sweep

[Plan](plan.md) · [Board](items.md) · [Inputs](inputs.md)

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
