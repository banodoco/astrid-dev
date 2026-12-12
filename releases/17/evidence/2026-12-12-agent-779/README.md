# Agent #779 · bounded landing evidence

[Automatic run 48949878740](https://github.com/banodoco/astrid-agent/actions/runs/48949878740/job/150554307856) tested preview `f02f65ea`, parents `5dc3c137` and `36dd3357`. The real tip and preview share tree `73db84afc8c5a6a569c08daba54b1f9f32db5625`. The current release and [complete baseline 48888293115](https://github.com/banodoco/astrid-agent/actions/runs/48888293115) at `296f8869` share tree `a4f4dc0894c813b54371b21222f258ff4a314dff`. Runtime `35a1cda7`, lifecycle `9f88ef76` and VibeComfy `9d176376` match. PR log SHA-256 `155a07c1d1c1243b57300ba352c4fbd3d17f6c727e6842398a9936bde8534891`.

The PR selected Ubuntu group 1 only. With the official `env/baseline-diff.py --strict`, all 6,019 results matched release group 1, including 5,929 passes and 90 inherited failures or errors. Exit 0. No extra or missing IDs. The 90 IDs match [the recorded group 1 list](https://github.com/banodoco/astrid-dev/blob/main/releases/17/evidence/2026-12-11-agent-122/preexisting.txt) byte for byte. All 90 also failed on [served 47052288252](https://github.com/banodoco/astrid-agent/actions/runs/47052288252). Against served group 1 alone, five fixes already exist on release. Of 70 absent served passes, 69 appear in release group 2. `tests/core/generation/test_comfy_portable_offer.py::test_shipped_pin_refuses` is one of 43 [prior gaps](https://github.com/banodoco/astrid-dev/blob/main/releases/17/evidence/2026-12-11-agent-122/served-only-absences.txt).

Comparing the PR to both complete eight-group baselines (36,708 release and 35,740 served results) returned zero regression, zero failures without a baseline, 90 inherited, zero fixed and 29,749 baseline passes without a PR result. Strict exit 1 measures partial selection. Darwin, native installer and release wheels did not run. Fast checks, boundary, landing reference, execution size, chat and both Windows task host journeys passed.

[Focused run 48943601023](https://github.com/banodoco/astrid-agent/actions/runs/48943601023/job/150534116869) passed 22/22 at real tip `36dd3357`. Seven worker checks also passed in the PR. The seven automatic conform cases including ICC and eight remote handoff cases ran in the focused proof only. No full candidate run is established here. Preserve the first full push comparison if landing this standalone issue fix on the selected proof.

## Initial Lead ruling on the partial selection

[The 90 inherited failures](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7649074155) do not block this fix. The seven worker cases overlap the selected shard. The other fifteen [focused passes](focused.tsv) do not establish the results of affected shards 4 and 5. The stock workflow has no shard selector. [Full CI 48957260067](https://github.com/banodoco/astrid-agent/actions/runs/48957260067) started on the same head. Hold the merge for the full comparison on that tree. See the [raw log hashes](checksums.txt) for the comparison above.

## Full comparison on 12 December

[Full CI](https://github.com/banodoco/astrid-agent/actions/runs/48957260067) ran once on `36dd3357644f87072638cae70fea60baaef268f6`. The current merge base is `5dc3c1370b476cb315b3246312cc77971297641c`. Its tree matches [the complete Release 17 baseline](https://github.com/banodoco/astrid-agent/actions/runs/48888293115). The [served reference](https://github.com/banodoco/astrid-agent/actions/runs/47052288252) is `d6e0ef63`. [Full job IDs and log hashes](full-jobs.tsv) cover all 27 input logs.

The Lead repeated the comparison with `python3 -I env/baseline-diff.py --strict` using each side's eight comma-separated Ubuntu logs, then separately its single Darwin log. Both commands returned 1. Against the release, every previously run ID remains present. No failing ID lacks a baseline.

| Tests | Release 17 | Candidate | Passed | Already failing | Newly failing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ubuntu 1 | 6,019 | 6,019 | 5,929 | 90 | 0 |
| Ubuntu 2 | 5,046 | 5,046 | 4,918 | 128 | 0 |
| Ubuntu 3 | 2,301 | 2,301 | 2,273 | 28 | 0 |
| Ubuntu 4 | 2,903 | 2,903 | 2,857 | 46 | 0 |
| Ubuntu 5 | 3,466 | 3,467 | 3,407 | 59 | 1 |
| Ubuntu 6 | 5,536 | 5,536 | 5,286 | 250 | 0 |
| Ubuntu 7 | 7,091 | 7,091 | 6,694 | 397 | 0 |
| Ubuntu 8 | 4,346 | 4,346 | 4,271 | 75 | 0 |
| Ubuntu total | 36,708 | 36,709 | 35,635 | 1,073 | 1 |
| Darwin | 62 | 62 | 48 | 13 | 1 |

All [22 targeted IDs](focused.tsv) passed in the full run. The only addition is `test_frozen_source_geometry_ignores_icc_side_data`. The provider conflict case ending in `[False-True-model_failure]` passed on both sides and moved from group 4 to 5. Fast checks, boundary, both release wheels and Windows passed. The aggregate reports the shard failures. The manual run skipped the pull request reference check.

The [1,073 Ubuntu failures](../2026-12-11-agent-122/full-unit-inherited.txt), [13 Darwin failures](../2026-12-11-agent-122/full-darwin-inherited.txt) and [43 absent served passes](../2026-12-11-agent-122/served-only-absences.txt) match the previous release-branch lists byte for byte. Against the served Ubuntu run alone, 1,071 failures recur, 18 are fixed, and two failed focused-proof selectors have no served result. Both already failed on the Release 17 base. The 43 missing passes predate this change. Preserve their existing obligations.

### Frame quality

[Ubuntu job 150578058731](https://github.com/banodoco/astrid-agent/actions/runs/48957260067/job/150578058731) failed `tests/packs/rendering/test_visualize_ffmpeg_frames.py::test_grab_matches_the_frame_of_a_full_ffmpeg_render` at 44.846123 dB against the 45 dB minimum. Both image sizes matched. The test's gradient seeds fix geometry while leaving colors random. Two local invocations with seed 5 produced different raw frames. With explicit red and blue the raw hashes matched. [Reusing the same three clips](https://github.com/banodoco/astrid-dev/issues/3900#issuecomment-7650361459) on both trees produced identical commands after path normalization, RGB hashes, MP4 bytes and 46.444622 dB. The intermediate JSON key order differed. The hosted input bytes are unavailable.

[Plan 87 F1](../../../../plans/87-render-works/tasks.md) records this exact intermittent ID and its [prior landing disposition](https://github.com/banodoco/astrid-dev/issues/2848#issuecomment-7468594383). The [deterministic fixture](https://github.com/banodoco/astrid-agent/commit/45355b2abeff89b2d15484a4b5611c816b3260e0) is present on Plan 87, outside this PR. It retains the quality threshold. Dependable owns bringing that proof through integration.

### Darwin audio

[Darwin job 150578058598](https://github.com/banodoco/astrid-agent/actions/runs/48957260067/job/150578058598) failed `tests/packs/test_audio_render.py::AudioRenderTest::test_rendered_mp4_contains_audio_stream` after 1.374148 s. Both official references passed. The [matched diagnostic](../2026-12-12-agent-779-darwin/README.md) expired in a process snapshot on both the base and head. A [bounded local check](https://github.com/banodoco/astrid-dev/issues/2686#issuecomment-7650376227) did not reproduce that outlier. The hosted measurement cannot distinguish collection, conversion, observer overhead and garbage collection. [Issue 1915](https://github.com/banodoco/astrid-dev/issues/1915) records this same ID and budget failure before this contribution. Plan 87 retains the native Mac obligation after Plan 38.

### Isolated comparison

[One comparison](https://github.com/banodoco/astrid-agent/actions/runs/48970154761) applies Green 3A step 6 with three fresh processes on each exact tree per ID in alternating order. The [diagnostic ref](https://github.com/banodoco/astrid-agent/commit/dc0482a40761337b27d10b0f3f72947d36ac674a) changes only the workflow. The original fixtures, deadlines and assertions run unmodified. Keep every failure, including the two original official observations.

The [Ubuntu job](https://github.com/banodoco/astrid-agent/actions/runs/48970154761/job/150618895460) used FFmpeg 8.0.1-3ubuntu2. The release base measured 48.567763, 45.758311 and 48.815260 dB. The PR measured 46.074660, 47.014710 and 47.606786 dB. All six passed. Those six alone cannot identify the original input colors.

My initial Darwin job [150619585771](https://github.com/banodoco/astrid-agent/actions/runs/48970154761/job/150619585771) omitted the stock Darwin marker expression. The repository's default marker filter deselected the audio case before any test ran. It exited 5 and supplies no outcome. The [Darwin-only correction](https://github.com/banodoco/astrid-agent/actions/runs/48970730602/job/150620711964) uses the stock marker expression for the six unexecuted observations. The Ubuntu job was not repeated.

### Comparison receipts

```text
ci compare: proof 48949878740 vs base 48888293115 (296f8869, given with --base): new 0, already failing 90, fixed 0, missing 0
ci compare: proof 48957260067 vs base 48888293115 (296f8869, given with --base): new 2, already failing 1086, fixed 0, missing 0
```

The first receipt covers only the pull request selection. The second covers the full set of supported jobs. The only product diff is in `_validate_frozen_source` in H3 preparation. It changes the reading of a video stream's width and height from positional CSV to named JSON integers. The other two diffs are the H3 worker command expectation and the new ICC regression test. The render fixture, frame extraction and encoding path, audio test, process census, custody code, runner workflow, Runtime locks and test thresholds are unchanged. The PR preview `f02f65ea` has the same tree as the tested head.

## Lead landing decision

[Agent #779](https://github.com/banodoco/astrid-agent/pull/779) landed for [#4069](https://github.com/banodoco/astrid-dev/issues/4069) on 12 December. The [integration ruling](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7651691574) supersedes the earlier holds for this change alone. The official comparison still has both failures. Neither the baseline nor a threshold changed.

The [corrected Darwin job](https://github.com/banodoco/astrid-agent/actions/runs/48970730602/job/150620711964) selected the original audio case once per fresh process in alternating base and head order. All six returned 0. The table shows pytest elapsed seconds, separate from the custody deadline.

| Revision | First | Second | Third |
| --- | ---: | ---: | ---: |
| Release 5dc3c137 | 181.44 | 118.88 | 139.25 |
| Candidate 36dd3357 | 142.02 | 144.97 | 108.82 |

[Outcome archive](https://github.com/banodoco/astrid-agent/actions/runs/48970730602/artifacts/16615408909) SHA-256 `06e3fef75ef3fc8724e030300223bcd8b31cf16cca598be7845643c1a50f2afa`. Log SHA-256 `267c595cc914f4bd82eac04ce48408789698625c8455560249c3c2b925664a5c`.

Under [Green 3A step 6](../../../../agent/shared/workstreams/green.md#3a-no-new-failures) neither isolated series had a head-only failure. The ruling also relies on the following independent evidence.

- The frame comparison already varied with the same code. Matched inputs yielded identical encoded bytes on the two trees. Plan 87 owns integrating 87-F1 and reproving the unchanged 45 dB minimum.
- The [ordered diagnostic](../2026-12-12-agent-779-darwin/README.md) reproduced the audio deadline on the exact base and head in the same unchanged process snapshot path. The earlier #1915 report covers the same ID. Plan 87 owns the supported Mac check after integrated 38.

Both rows still block the candidate. Keep the 1,086 shared results and prior served-only gaps in scope for the release. No claim about FFV1, installation or publication follows from this landing.

The [release merge](https://github.com/banodoco/astrid-agent/commit/f7efe996fec5c32a7d6be3f73211ed6a4362282d) has first parent `5dc3c1370b476cb315b3246312cc77971297641c` and second parent `36dd3357644f87072638cae70fea60baaef268f6`. The Lead verified the release ref and tree `73db84afc8c5a6a569c08daba54b1f9f32db5625` against the full proof and PR preview, then [confirmed cancellation](https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-7651717091) of the four redundant push jobs on that exact merge. The full tested tree remains the source of the comparison.
