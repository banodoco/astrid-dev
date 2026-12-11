# Costs — Generation speed

**Standing task:** SP-21

[Plan](plan.md) · [Inputs](inputs.md) · [Tasks](tasks.md)

This board follows the [speed template](../../templates/project/speed/costs.md) and the [speed workstream](../../agent/roles/manager/speed.md#the-board). It was opened on 8 December 2026 to hold a proposed meter and its round 0 ([evidence](evidence/2026-12-08-h3-remote-round0/README.md), [issue #3637](https://github.com/banodoco/astrid-dev/issues/3637)). The plan header does not declare the speed template, and SP-21 (standing budgets and the live rounds) stands in as the round task: running Plan 54 as a speed plan, and adopting this meter, are the owner's decisions at run start. Authority stays in [plan.md](plan.md) and [inputs.md](inputs.md).

## Budget

**Proposed:** the meter's action takes no more than the model's own time plus 5 seconds, on a warm rented machine: the [plan's goal](plan.md) for Phase 1, with under 0.5 seconds of overhead after Phase 2. The model's time is the `run` phase (the ComfyUI prompt), so at round 0's 36 s median the budget is about 41 s. Warm only; cold is reported, not budgeted.

## Meter

**Proposed:** a warm 4-second H3 K take (three stills) on a claimed RunPod RTX 5090, with ComfyUI already running and the default `align` mode, through the installed command line.
- **Revisions:** the install version (`run-astrid --version`) and the machine id, recorded per round.
- **Trace tool:** [`prof.py`](evidence/2026-12-08-h3-remote-round0/prof.py) (`table`, `summary`, `requests`), which reads the Runtime's own task timing and the host's request log; SP-1 replaces or extends it with the shared meter.
- **Traces:** one dated folder per round under [evidence/](evidence/2026-12-08-h3-remote-round0/README.md), holding the rows, the task ids and the summary.
- **Output check:** frame count and audio length unchanged, and the take's bytes for a pure transport change.

Round 0 was not run on this exact meter: it is a batch of 45 takes of 3 to 5 s and mixed kinds. Later rounds on the meter compare against it as a reference, not as the same measurement.

## Floor

Only round 0's phases are measured; the minimum of each kept guarantee is not.

| Cost | Measured inherent minimum | Avoidable cost | Removal | Owner |
| --- | ---: | ---: | --- | --- |
| The model run | sampler about 19 s (8 steps at 2.5 s/it) | about 17 s moving models in and out of VRAM (not measured apart) | the angles on text encoders and launch settings in [inputs.md](inputs.md#angles-to-explore) | this plan, not yet a task |
| Collection | not measured | most of 94 s | SP-36, SP-4, SP-8 | this plan |
| Custody checks (digests of inputs and outputs) | not measured | the repeats: a `sha256sum` exec per upload, delivery verified twice | SP-4, SP-14 | this plan |
| The lossless master | not measured | none: H3 keeps kept frames bit-exact (Plan 66) | kept | Plan 66 |

Round 0: about 290 s against a floor not yet measured, and against a budget of about 41 s, about 7 times over.

## Rounds

| Round | Code | Warm | Cold | Trace | Stages named | Kept |
| --- | --- | ---: | ---: | --- | --- | --- |
| 0 (8 Dec 2026; 45 mixed takes, not the meter) | install `f948327b3f89` | 290 s (median, queue wait excluded) | about 1000 s | [round 0](evidence/2026-12-08-h3-remote-round0/README.md) | 10 phases summing to the wall; their insides are [not timed yet](evidence/2026-12-08-h3-remote-round0/README.md#what-is-not-timed-yet) | baseline; no fix |

## Costs

From round 0, warm medians. Every cost is this plan's; none is fixed.

| Cost | Stage | Seconds | Count | Verdict | Owner | Check | State |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| Every file in `out/` fetched, in sequential 1 MiB requests | collect | 94 | 109 requests, 69 files | fix now (selection); structural (one exchange, held channel) | SP-36, SP-4, SP-8 | SP-36's proof | named |
| A second copy of the take in `out/` | finalize, collect | not measured | 1 | fix now | SP-37 | SP-37's proof | named |
| One upload, PUT, verify, GET and `sha256sum` exec per input | handoff | 43 | 76 requests, about 12 files | structural | SP-4 | SP-4's proof | named |
| Stills reused across takes uploaded again | handoff | about 3 per still | 1 per reused still | structural (bound by the per-job reset) | SP-39 | SP-39's proof | named |
| Align, `generate list`, entry check and `engines status` at claim and after the job, on an unchanged machine | pod_start, align, prep, collect | about 35 | 4 processes and 2 status calls | structural (D2's attestation, unbuilt) | SP-22, SP-3, SP-18, SP-19, SP-27 | SP-22's proof | named |
| Regional mask check one pixel at a time in Python | finalize (masked edits) | 40 to 55 | 88 frames by 527k pixels | fix now | SP-38 | SP-38's proof | named |
| Delivery verified twice | finalize | 5 to 15 (inferred) | 2 | structural (a Runtime contract) | SP-14 | SP-14's proof | named |
| Five cold Python processes to declare logs | finalize | about 2 | 5 | structural | SP-3 | SP-3's proof | named |
| The caller waits for the reset | release | 13 | 1 | structural | SP-6, SP-2 | SP-6's proof | named |
| Three provider calls and the source digest at admit | admit | about 6 | 3 calls, 1 walk | fix now | SP-7, SP-40 | SP-7's and SP-40's proofs | named |
| Polling the pod job | the pod job | about 3 | about 150 requests | structural (a pod-agent change) | SP-4, SP-8 | SP-4's proof | named |
| The H3 build hook: workflow staged and loaded twice, `runtime_inspect`, `judge_declarations` | pod_prepare | 14 | not counted | not yet given: trace first | SP-1, then SP-33 | — | named |

### Attempts

None.

| Cost | Attempt | Route and model | Branch | Result | Kept | Learned |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Follow-ups

Costs routed outside this plan, by the [follow-up workstream](../../agent/shared/workstreams/follow-up.md).

| Cost | Evidence | Route | Where | Disposition at close |
| --- | --- | --- | --- | --- |
| A shared driver for measuring remote generation | [round 0](evidence/2026-12-08-h3-remote-round0/README.md#how-to-run-a-round): `prof.py` reads only what the Runtime records | proposed to an existing plan; not yet raised there | [Plan 85](../85-one-place-to-measure/plan.md) | open |
| The regional mask check is in Plan 66's H3 code | [round 0](evidence/2026-12-08-h3-remote-round0/README.md#ranked-changes-mapped-to-plan-54) | a row here (SP-38), agreed with Plan 66's owner at dispatch | [Plan 66](../66-h3-composable-core/plan.md) | open |
