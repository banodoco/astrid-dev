# Does Tessera need a new kind of H3 pass?

15 December 2026 · Pre-decision evidence. See [Plan 144](../../144-composable-processing/plan.md) for the accepted scope and estimate.

Advisory scope review · **HOLD** widening Plan 107 to require third-party pass implementations or a Tessera release proof. Keep the existing de-rope proof. Try the finishing workflow independently.

The proposal was made in conversation. This review covers the idea of giving an independently installed extension its own graph inside a pass, allowing resolution changes between passes, and requiring Tessera as proof. It makes no release or scope change. The independent reader checked the Astrid baseline. The follow-up traced pinned Tessera code and exercised local CPU behavior.

## Decision for creators and authors

An artist should be able to choose a take, select **Upscale 2×**, compare a new draft and retry without regenerating the performance. A recipe could later run both jobs with one command. Preserve the intermediate even on failure. One command alone does not require a shared sampling graph.

Use a simple test for ownership. If the operation works equally well on an imported clip, start with a workflow taking media. If it needs live H3 state, exact in-job steering, or the next sampler consumes its intermediate representation, check the H3 sockets. Require a concrete reason to cross the boundary, such as a demonstrated quality loss or resource penalty from materializing media.

## Findings and disposition

1. **Blocking whole-pass registration · adopted.** [Plan 107 inputs, lines 15–18](../inputs.md#L15-L18) already reject opaque sampling and arbitrary graph fragments. [Plan 141, lines 52–68](../../141-steerable-motion-extraction/plan.md#L52-L68) assigns graph and shot semantics to Steerable Motion, with public provider declarations and a separate workflow path. The continuation [test](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/tests/packs/h3_av/test_socket_assembly.py#L375-L381) shows the existing loop replacing sampling on both decode paths. The loop alone cannot wire Tessera. [Its ports](https://github.com/banodoco/astrid-agent/blob/942cef2a0dd31aed680926fde219e3a4284698a9/astrid/packs/h3_av/shared/contributions.py#L157-L164) lack explicit VAE, model, text encoder and source images. It must return a latent for [host decoding](https://github.com/banodoco/astrid-agent/blob/942cef2a0dd31aed680926fde219e3a4284698a9/astrid/packs/h3_av/shared/generation.py#L2246-L2263). Tessera also supplies pixels, does its own tiled sampling and can stream decode. Keep its graph in a separately installed workflow. No second registry or unrestricted callback.
2. **Blocking arbitrary canvas changes · adopted.** [Composition](https://github.com/banodoco/astrid-agent/blob/942cef2a0dd31aed680926fde219e3a4284698a9/astrid/packs/h3_av/shared/compose.py#L1067) uses the source canvas on the source-backed path, scales segments at lines 1179–1191 and checks candidate size at line 2260. Regional preservation at line 800 requires matching dimensions. Preserve the verified source before finishing. A resized derivative has new pixels everywhere. Never carry a byte-exact picture guarantee across it. Require explicit permission to create a derivative when that matters. Refuse in-place resizing of protected content.
3. **Blocking a new release dependency · adopted.** [The parser](https://github.com/banodoco/astrid-agent/blob/942cef2a0dd31aed680926fde219e3a4284698a9/astrid/packs/h3_av/shared/request_v2.py#L554) has no authored passes field and [preparation](https://github.com/banodoco/astrid-agent/blob/942cef2a0dd31aed680926fde219e3a4284698a9/astrid/packs/h3_av/shared/prepare.py#L886-L887) creates one pass. Legacy ordered planning is a separate path. Keep [HP-1 through HP-9](../tasks.md#L15-L23) and the existing closing review. For HP-1 prove the actual second sampler consumes the first output. For HP-3/4 prove the clock handoff. For HP-5/6 check declared bounds and the actual output. HP-8 is already the de-rope integration. No Tessera dependency. The [lane handoff](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7734736389) preserved 107 separately. Reconcile ownership with Plan 141 before any shared implementation.
4. **Blocking a reliable finish · timing and audio · proposed.** [Quiet auto mode](https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/tessera/nodes.py#L3886-L3910) can trim 120 frames to 107. [Encode](https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/tessera/nodes.py#L4612-L4627) can also trim. Start with fixed 24 fps and no adaptive dilation. Pad 120 to 124 by repeating the last frame for internal processing, then select the original 120 positions exactly once. Use a frame-index fixture to prove the last four real frames survive. Use [the selected range](https://github.com/banodoco/astrid-agent/blob/3bff5f5358fdf89ee5a331245042e56c48838b4e/astrid/packs/h3_av/shared/take.py#L52-L75), including lead-in policy. Preserve source audio separately from any internal AV conditioning. Verify timestamps, decoded samples and silence or missing audio. Reject unsupported timing during preflight.
5. **Blocking release of the pack · failure and resource ownership · proposed.** [Pixel failure](https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/tessera/nodes.py#L3750-L3778) returns a correctly timed 16×16 placeholder. Reject before resizing or saving, verify again on the final file and prevent automatic approval. A rescue filename uses integer seconds. Two workers failing in the same second can collide in a shared output directory. [Scratch cleanup](https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/tessera/nodes.py#L1294-L1312) also scans shared fallback locations. Isolate output, temp and scratch or constrain the pinned implementation. Force two simultaneous failures, a worker crash before registration and a retry. Require no cross-job reuse, no spurious draft and one verified result on retry.
6. **Nonblocking for discovery · proposed.** [Example graph](https://github.com/hashu786/ComfyUI-Tessera/blob/1e35ce7726e79298384f494d32e4ae3902bc0fab/example_workflows/tessera_upscaler.json) uses the Ref2VA family, Taomate three-step and LMS LoRAs, custom sigmas, optional branches and UI wiring. Trace only reachable nodes in the exported API graph. Verify hashes, licences, engine support and exact bindings. Start without anchor, subject mask or automatic dilation. Compare against the upstream recipe before calling this equivalent. Tile Plan's diagram and estimate do not enforce a ceiling. Bound dimensions, frames including padding, worst-case tiles × windows × sampling work including fine steps, and scratch. Treat no skips as the upper case. Reject unbounded settings before dispatch. Measure peak usage on the pinned worker.

## Smallest useful contract

Use ordinary workflow inputs, job identity and verified draft outputs. The example below describes behavior, not a new schema.

| Caller supplies | Workflow owns | Astrid checks |
|---|---|---|
| Immutable source revision and selected range, 2× preset and seed | Required assets, conditioning, internal padding, sampling, decode and cleanup | Source identity, allowed cost, expected canvas, real timestamps and frame count, audio policy, output digest and attempt |
| 1024×576, 120 frames at 24 fps | 124 internal frames, 2048×1152, remove padding once | 120 frames, five seconds, same audio over the selected range, new draft, original unchanged |

Use a plan action to produce an auxiliary result such as a hold map. Use the media socket for a declared transformation such as selecting frames. Put H3 sampling that needs live state in a pass. A complete independently budgeted media workflow can finish the result. These choices turn on what the next consumer needs.

## Delivery estimate and stop conditions

Estimates are incremental person-days from task decomposition, without queue time, GPU spend, general UI, model downloads, extra platforms or changes to Plan 141. Existing workflow installation and draft registration are assumptions to test first.

| Work | Days | Exit evidence |
|---|---:|---|
| A. Pin and reduce the graph, inventory worker dependencies | 1–2 | Reachable graph compiles and missing nodes are explained |
| B. Independent synthetic media and failure fixtures | 1–2 | Exact selected range, audio and negative cases, no GPU |
| C. Join A+B on one worker | 1–2 | 2× quiet and moving clips, multiple tiles, compare source and upstream, inspect seams and timing, record cost |
| D. Package workflow, preflight, cost and scratch isolation | 2–4 | Clean installation, refusal and retry tests |
| E. Register verified draft and exercise recovery | 2–4 | Reopen, compare, preserve original, retry and remove pack |
| F. Optional one-command chaining | 2–4 | Second job uses the verified first output and can retry alone |

A and B can start together. C needs both and a separately authorized GPU run. A–C total 3–6 days. A–E total 7–14. F brings it to 9–18 if existing job orchestration suffices. Stop after C if quality or cost loses to ordinary resizing. Re-estimate if the worker requires changes or draft registration cannot consume an independent workflow. Plan 107's published 15–23 CPU days remain separate.

Only revisit native embedding if a second example needs the same in-job handoff and a separate workflow fails a measured requirement. First test a declared terminal image output after decode using the existing provider path, with no kept regions, fixed time, explicit canvas, host-owned final composition and bounded sampling. Require refusal of unsupported combinations. If this requires arbitrary code in discovery or bypassing budget enforcement, keep it external. Do not promise arbitrary middle passes, new clocks, mask remapping or shared model residency on this evidence.

## Evidence and limits

Local CPU checks on Agent 3bff5f5358fdf89ee5a331245042e56c48838b4e against Dev d58ac3ca4019020ba700b308473f9ada98b37dd2. Compared the cited surfaces at preserved Agent 942cef2a0dd31aed680926fde219e3a4284698a9 and task status at Dev 926312ed956cd0b7daf5290c13b01f45f72a649f. The local checkout and preserved branch differ.

- Called normalize_v2 with a five-second empty-media request. Default and 1024×576 accepted. An authored passes array and 960×540 refused. H3 dimensions must be multiples of 32. smallest_h3_run_at_least returned 39, 124 and 124 for 24, 120 and 124.
- Sent a one-second 24 fps FFV1 128×64 source with 48 kHz PCM and 256×128 generated test pattern through _compose_media using the full generated video interval and source audio. ffprobe measured 128×64. Separately muxing the larger video with source audio gave 256×128, 24 frames and the same decoded PCM SHA-256. This isolates the compositor behavior. It does not prove end-to-end job execution.
- No live Tessera run, model validation, job registration or performance measurement. No plan, branch, board or release change requested.
