# CR-9: the text-only change re-renders no element window (9 December 2026)

[Plan](../../plan.md) · [Inputs](../../inputs.md) · [Tasks](../../tasks.md)

**Source:** the card [CR-9](../../tasks.md) in Plan 128, measured on hosted Linux CI. Card row: [Plan 128 board](https://github.com/banodoco/astrid-dev/issues/3345), worker STATUS [7565361024](https://github.com/banodoco/astrid-dev/issues/3345#issuecomment-7565361024) and READY-PROOF [7565361755](https://github.com/banodoco/astrid-dev/issues/3345#issuecomment-7565361755).

## Setup

- Astrid-agent `task/128/CR-9` at `998173e99203e11ecf3b01be1ec716cf43ed7ca4`, a child of the plan head `d7fce4e35ece5bbc618c51fbf279a8f984b1157a`.
- The test `tests/packs/rendering/test_cr9_joined_proof.py::test_text_only_change_rerenders_no_element_window`, run by the Lanes workflow, run [48405096599](https://github.com/banodoco/astrid-agent/actions/runs/48405096599), integration shard 3 of 4. On GitHub the run is red overall: its other failures are the inherited set, which the Lead compared as 0 new against base run 48308575395 ([DECISION 7561178410](https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-7561178410)).
- Two renders of one timeline: a cold render, then an edited render with a text-only change. Both resolved to `rendering.ffmpeg`. Frame 15 was compared, channel order RGB.
- The fixture installs its element pack in a disposable source harness, so the real renderer process sees the element. An earlier fixture patched discovery only in the test's own process, and the renderer refused the element as not in its registry.

## Result

**A text-only change re-renders in 7.7 s what took 34.0 s cold, and reuses both element windows byte for byte.** The test passed on hosted CI.

| Measure | Value |
| --- | ---: |
| Cold render | 34.006 s |
| Edited render, with both windows cached | 7.728 s |
| Cache after either render | 399,331 bytes in 2 files |

The cached render is 23 per cent of the cold one. Its two windows were cache hits with the same cache keys as the cold render's misses.

| Window | SHA-256 | Bytes |
| --- | --- | ---: |
| `world-1` | `6c4beaa6b10b4942f60f27184bb866cccadfef66a16efe05d7634c03b7b6bcc2` | 334,603 |
| `square-1` | `06e1e4b83b7e9cdbc20a8f854b3ee376112964f2a4f574b12f7b894bd038e3bb` | 64,728 |

Each file's hash, size and modification time were read before the edited render and again after it, and were identical. So no element window was written again.

## The pixels

The final film is encoded once per render with H.264 at CRF 20, so two encodes of the same frames can differ by a few levels. The comparison was therefore bounded, not exact:

| Region | Pixels that differ | Largest difference per channel | Mean difference per channel |
| --- | ---: | --- | --- |
| Rows 0 to 40, above the title: only reused windows | 470 of 12,800 (3.7 per cent) | 6, 1, 8 | 0.049, 0.003, 0.073 |
| Rows 90 to 150, the title: changed by the edit | 7,203 of 19,200 (37.5 per cent) | 255, 255, 255 | 8.07, 29.56, 33.28 |

The title's alpha covers the box 0, 70, 320, 116 in both renders and nothing in rows 0 to 40. The test requires exact cache snapshots and the same cache keys, then at most 10 levels and a mean of 0.1 per channel above the title. A window rendered again would differ on the scale of the title rows and fail.

## What this does not show

- **The first command group of the card, the joined editor journey.** It runs the app's `RendererPack.integration.test.ts` and needs an App checkout. No hosted job runs it: the repository declares that lane manual with no CI job. A bounded workflow for it is written on the card's branch and is not yet dispatched ([BLOCKED 7568842025](https://github.com/banodoco/astrid-dev/issues/3345#issuecomment-7568842025)). The card stays open until it passes.
- **Render times on a machine other than this runner.** These are one run's numbers for one fixture.
- **The theme-background colour check as a number.** It is asserted inside the parity test of CR-4p and passes there; the value is not printed.

## Files

The measured values are also in the card's evidence record, `tests/fixtures/renderer_packs/cr9-evidence.json` on `task/128/CR-9`, once the worker completes it from the same run.
