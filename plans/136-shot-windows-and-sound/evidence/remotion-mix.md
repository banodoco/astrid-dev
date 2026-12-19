# SWN-8 — Does the Remotion path sum audio clips?

[Plan](../plan.md) · [Tasks](../tasks.md) · [Audio](audio.md)

Card SWN-8 (route X, records only). Lead ruling
https://github.com/banodoco/astrid-dev/issues/4341#issuecomment-7674481289,
issue https://github.com/banodoco/astrid-dev/issues/4612. SWN-7 found that the
ffmpeg renderer joins audio clips end to end (11.5 s of audio under 5.5 s of
picture). This note renders the same fixed V4 request through
`rendering.remotion` and reads where each clip lands in the mix.

**Answer.**

Remotion sums clips on the timeline: yes

This is a real render (Remotion 4.0.509 in headless Chromium), not code
reading. The full mix equals the sample-wise sum of the three one-clip stems
to within AAC coding noise (residual RMS 3.2 against a mix RMS of 514.8;
residual peak 17 of 16-bit full scale), and each clip sits at its timeline
position inside the mix.

## Results

Fixed V4 request at 24 fps, 48 kHz, 2,000 samples per video frame. Expected
timeline: u1 Tone A frames [0, 72), u2 Tone A [72, 132) after the cut, score
[0, 144). Audio is read as the left channel, s16le, 48 kHz, decoded with
ffmpeg; an edge is where |x| crosses a quarter of the clip's peak.

**Length.** The Remotion output is 144 video frames (6.000 s, ffprobe) with
288,768 audio samples (6.016 s: 282 AAC frames of 1,024, the tail padded).
The picture content ends at frame 131: frames 0, 71, 72 and 131 read luma 24,
95, 24 and 83 (the SWN-7 values), and frames 132, 137 and 143 read luma 8
(black). So the mix is 6.0 s long, not 11.5 s: no clip is appended after
another. Unlike the ffmpeg path (132 frames, 5.5 s), Remotion extends the
output to the end of the last clip, the score at frame 144, and shows black
picture under [132, 144) where the score plays alone. The one-clip stems
without the score are 132 frames (5.500 s) with 264,192 samples (5.504 s).

**Positions in the mix.** Each clip is located in the mix itself by
subtracting the other clips' stems from the mix (for example u2 in mix = mix
minus u1 stem minus score stem):

| Clip | Expected frames | In the mix: onset to end, samples | Frames | Own stem: onset to end, samples |
| --- | --- | --- | --- | --- |
| score, 110 Hz | [0, 144) | 18 to 287,983 | 0.009 to 143.99 | 18 to 287,983 |
| u1 tone, 220 Hz | [0, 72) | 9 to 143,992 | 0.0045 to 71.996 | 9 to 143,992 |
| u2 tone, 220 Hz | [72, 132) | 144,009 to 263,992 | 72.0045 to 131.996 | 144,009 to 263,992 |
| both tones (mix minus score stem) | [0, 132) | 9 to 263,992 | 0.0045 to 131.996 | not applicable |

Every edge is within 18 samples of its frame boundary (tolerance in SWN-7: 1,000).

**Overlap.** Goertzel amplitude in the mix, per frame (samples 200 to 1,800
of the frame): frames 0, 36, 71, 72, 131 hold both 110 Hz (about 570) and
220 Hz (about 472); frames 132, 138 and 143 hold 110 Hz (about 560) and
220 Hz only at leakage level (about 44). Per-frame RMS of the mix is about 520
on [0, 132), which is the incoherent sum of the tone (326) and the score (406):
sqrt(326² + 406²) = 521; it falls to 406 (score alone) on [132, 144). Levels
match SWN-7's: tone stem peak 466 (expected 4096 × 0.8 × 0.2 / √2 = 463),
score stem peak 582 (expected 4096 × 0.2 / √2 = 579).

**Decoded hashes (INFORMATIONAL, this environment only; not for comparison).**
SHA-256 of the left channel, s16le 48 kHz, decoded by ffmpeg 6.1.1-3ubuntu5:

- mix: `f7e439077128663774b6e09b098323640a5c43a787c3b6c2cf8aaacbb9cef15f`
- stem u1 (`occ-a:tone-a`): `949816487f813fe643e99e9116b3216b4f1286811bafee43466977ebf8a1850c`
- stem u2 (`occ-b:tone-a`): `2f2a087958b1e4c33b47913a69d3f0bc9211142ffaf3e894d95d481f93a2f8f1`
- stem score: `a3fb0352ea91890908d8a942ac83e97be5427c0872af64903b006f2b5af0c103`

**Supporting code reading (not a render).** In the installed
`@banodoco/timeline-composition` 0.0.19 (from
`remotion/artifacts/banodoco-timeline-composition-0.0.19.tgz`, SHA-256
`536f8a9133eb4b95324c25169e823db1472e5504a07738ae6b54c03709ace7e5`),
`dist/index.js:598-612` (`renderAudioTrack`) wraps each audio clip in a
Remotion `<Sequence from={Math.round(clip.at * fps)} durationInFrames=…>`,
and `dist/index.js:729-732` renders every audio track's sequences side by side
in the same composition; `dist/index.js:145-161` (`AudioTrack`) plays the clip
with `<Audio>` and the trim from `computeMediaTrim`. Remotion mixes
concurrently playing `<Audio>` elements, so summing follows by construction,
which the render confirms.

## Side result: the six Remotion-dependent tests

In the scratch checkout, with the package installed and Node 20.19.4 on
`PATH`, `python3 -m pytest -q tests/packs/rendering/test_managed_timeline_render.py -p no:cacheprovider`
gives `77 passed in 24.71s`. With `remotion/node_modules` moved aside the same
command gives `6 failed, 71 passed`; the six are
`test_exact_parent_head_projects_pinned_children_with_unique_local_ids[False]`
and `[True]`,
`test_route_matching_legacy_media_alias_is_refused_for_different_object[clips1-used by clip(s) clip-alias]`,
`test_snapshot_validation_rejects_missing_registry_asset`,
`test_managed_render_clock_requires_runtime_admitted_tail_identity` and
`test_snapshot_validation_accepts_music_bed_and_visible_title_tracks`. They do
not select a renderer: each fails with `CommandError: installed Remotion
package is missing: …/remotion/node_modules/@banodoco/timeline-composition/package.json`
raised from `astrid/sdk/timeline/_appearance.py:27`, so the package's
presence, not a render, is what they need.

## Build and versions

- Agent scratch checkout: detached at
  `1f30c185ad84495d93b16b9ff82f10fdc69481b5` (plan-136 head); no tracked file
  changed (`git status --short` empty after the run; the probe file was copied
  in, run and removed).
- Node 20.19.4 and npm 10.8.2 (the `remotion/package.json` engine pins;
  `remotion/.npmrc` sets `engine-strict=true`), from
  `https://nodejs.org/dist/v20.19.4/node-v20.19.4-linux-x64.tar.xz`, SHA-256
  `7a488a09e2fc02fbd1bc4ae084bea8a589314f741c182fc02c5f3f07c79a29d4`
  (matches the published SHASUMS256.txt). The machine's Node 22.23.5 / npm
  10.9.9 is refused by `npm ci` (`EBADENGINE`) and by the renderer ("trusted
  Node version v22.23.5 does not match project pin v20.19.4").
- `remotion`, `@remotion/renderer`, `@remotion/cli` 4.0.509;
  `@banodoco/timeline-composition` 0.0.19.
- Browser: Remotion's own `chrome-headless-shell`, Chromium 149.0.7790.0,
  downloaded by Remotion into `remotion/node_modules/.remotion/` on the first
  render (not `/opt/pw-browsers`).
- ffmpeg 6.1.1-3ubuntu5; Python 3.13.18.

## How to repeat

```sh
# 1. Node 20.19.4 (ships npm 10.8.2)
N=$SCRATCH/node/node-v20.19.4-linux-x64/bin
curl -sSfLO https://nodejs.org/dist/v20.19.4/node-v20.19.4-linux-x64.tar.xz
tar xJf node-v20.19.4-linux-x64.tar.xz -C $SCRATCH/node
export PATH=$N:$PATH
# 2. Install the Remotion project in the scratch Agent checkout
cd $AGENT/remotion && npm ci          # added 282 packages
cd $AGENT
python3 -m pytest -q tests/packs/rendering/test_managed_timeline_render.py -p no:cacheprovider
# 3. Render: copy the probe below to tests/packs/rendering/test_swn8_scratch_remotion_mix.py
export ASTRID_NODE_EXECUTABLE=$N/node SWN8_OUT=$SCRATCH/swn8-out
python3 -m pytest -q tests/packs/rendering/test_swn8_scratch_remotion_mix.py -p no:cacheprovider -m remotion
#    -> 1 passed in 161.53s; writes mix.mp4, stem-*.mp4, report.json to $SWN8_OUT
# 4. Analyse (stdlib and ffmpeg only)
python3 -I swn8_analyse.py $SWN8_OUT
```

`ASTRID_NODE_EXECUTABLE` must be set explicitly: the `remotion_runtime_environment`
fixture otherwise resolves `node` after prepending the Python interpreter's
directory (`/usr/local/bin`, where `node` is Node 22) to `PATH`. For the same
reason the probe's `report.json` field `node` reads `v22.23.5`: it records
`node` on `PATH`, not the renderer's Node, which the renderer checks is
v20.19.4 before it renders.

The probe reuses the SWN-7 helpers and path unchanged (generate media from
the receipt recipe, commit the V4 cut, save and load through `Checkout`,
publish, reload, project, assert the projected timing hash), then renders
through `rendering.remotion` by its protocol entry point
(`python -m astrid.packs.rendering.rendering.renderers.remotion.run render
--request … --result …`, as `tests/packs/rendering/test_remotion_r13_render.py`
does). It renders the full projection (the mix) and the projection with one
audio clip kept per stem, as SWN-7's `_swn7_stem` does. Three adaptations, none
touching placement: `output.file` is added (the Remotion timeline schema
requires it), each track gets `label` = its id (schema requires it), and
each video registry entry gets `resolution: 160x90` (the composition refuses
a clip without it); registry `file` names are dropped and the media are
passed as managed objects keyed by `media_id`.

Probe, SHA-256 `d39fc4b2c5cbef9e3518d330d8db32df9105dbb595f27cbf818bd71cf611f7dc`:

```python
"""SWN-8 scratch probe: render the fixed V4 request (SWN-7 fixture) through
rendering.remotion and record where each audio clip sits in the mix.

Copy into tests/packs/rendering/ of a scratch Agent checkout and run with
``-m remotion`` (see evidence/remotion-mix.md). Not product code."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from astrid.core import timeline
from astrid.core.rendering.contracts import SCHEMA_VERSION, RenderRequest
from tests.packs.rendering.test_managed_timeline_render import (
    _SWN7_FPS, _SWN7_H, _SWN7_RATE, _SWN7_SAMPLES_PER_FRAME, _SWN7_W,
    _swn7_clip, _swn7_document, _swn7_ffmpeg, _swn7_media, _swn7_pcm,
    _swn7_project, _swn7_receipt, _swn7_timing_summary,
)

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "astrid/packs/rendering/rendering/renderers/remotion/run.py"
OUT = Path(os.environ.get("SWN8_OUT", "/tmp/swn8-out"))


def _v4_projection(tmp_path: Path):
    """The SWN-7 path: commit the V4 cut, save/load through Checkout,
    publish and reload, then project (same calls as the SWN-7 test)."""
    from astrid.sdk.timeline._command_state import present
    from astrid.sdk.timeline.checkout import Checkout
    from astrid.sdk.timeline.commit import bundle_from_document, document_from_bundle
    from tests.editing_conformance.test_doc_patch_v2 import change, patch, submit
    from tests.sdk.test_timeline_commit_provider import DetachedRealm

    receipt = _swn7_receipt()
    media = _swn7_media(tmp_path, receipt)
    media_ids = {n: "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest() for n, p in media.items()}
    realm = DetachedRealm(_swn7_document(media_ids))
    result = submit(realm, patch(change(
        ["occurrences", "occurrence_id:occ-b", "duration_ms"], present(3000), 2500)), reads=[])
    assert result["data"]["status"] == "accepted"
    landed = realm.documents[realm.head["revision_id"]]
    checkout = Checkout(copy.deepcopy(bundle_from_document(landed)))
    assert checkout._sync_film_length() == []
    reloaded = Checkout.load(checkout.save(tmp_path / "draft.json", quiet=True))
    published = document_from_bundle(copy.deepcopy(reloaded.bundle))
    projected = _swn7_project(published)
    assert _swn7_timing_summary(projected.config) == receipt["hashes"]["projected_timing_sha256"]
    return projected, media, media_ids


def _render(tmp_path: Path, name: str, config: dict, registry: dict,
            objects: dict[str, str]) -> Path:
    work = tmp_path / name
    work.mkdir()
    timeline_path, assets_path = work / "timeline.json", work / "assets.json"
    config = copy.deepcopy(config)
    # The Remotion timeline schema requires output.file; the projection
    # carries fps and resolution only. No placement field is touched.
    config.setdefault("output", {}).setdefault("file", f"{name}.mp4")
    # ... and a label on every track (the projection emits id and kind).
    for track in config["tracks"]:
        track.setdefault("label", track["id"])
    timeline.save_timeline(config, timeline_path)
    timeline.save_registry(registry, assets_path)
    request = RenderRequest(
        schema_version=SCHEMA_VERSION, timeline_path=str(timeline_path),
        output_name=f"{name}.mp4", assets_registry_path=str(assets_path),
        materialized_root=str(tmp_path), materialized_objects=objects,
    )
    request_path, result_path = work / "request.json", work / "result.json"
    request_path.write_text(json.dumps(request.to_dict()), encoding="utf-8")
    done = subprocess.run(
        [sys.executable, "-m", "astrid.packs.rendering.rendering.renderers.remotion.run", "render", "--request", str(request_path),
         "--result", str(result_path)], cwd=ROOT, env=dict(os.environ),
        capture_output=True, text=True, timeout=900,
    )
    (OUT / f"{name}.log").write_text(done.stdout + done.stderr, encoding="utf-8")
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-3000:]
    payload = json.loads(result_path.read_text(encoding="utf-8"))
    assert "video" in payload, json.dumps(payload)[:3000]
    video = Path(payload["video"]["path"])
    video = video if video.is_absolute() else work / video
    if not video.is_file():
        video = tmp_path / payload["video"]["path"]
    target = OUT / f"{name}.mp4"
    target.write_bytes(video.read_bytes())
    return target


def _edges(pcm, threshold: float) -> list[tuple[int, int]]:
    """Runs of samples where a 2,000-sample window holds |x| > threshold."""
    runs, start, last = [], None, None
    loud = [i for i, v in enumerate(pcm) if abs(v) > threshold]
    for i in loud:
        if start is None:
            start = last = i
        elif i - last > 1000:  # gap longer than half a frame ends a run
            runs.append((start, last + 1))
            start = i
        last = i
    if start is not None:
        runs.append((start, last + 1))
    return runs


def _dominant_hz(segment) -> float:
    crossings = sum(1 for a, b in zip(segment, segment[1:]) if (a < 0) != (b < 0))
    return crossings * _SWN7_RATE / (2 * len(segment)) if segment else 0.0


def _probe(path: Path) -> dict:
    return json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=index,codec_type,codec_name,duration,nb_frames,sample_rate,channels:format=duration",
         "-of", "json", str(path)], check=True, capture_output=True, text=True).stdout)


@pytest.mark.remotion
@pytest.mark.timeout(3000)
def test_swn8_remotion_mix(tmp_path: Path, remotion_runtime_environment: None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    projected, media, media_ids = _v4_projection(tmp_path)
    config = copy.deepcopy(projected.config)
    registry = copy.deepcopy(projected.registry)
    # Managed objects: each registry media_id resolves to the generated file.
    by_id = {media_ids[n]: str(p) for n, p in media.items()}
    for entry in registry["assets"].values():
        entry.setdefault("content_sha256", entry["media_id"].removeprefix("sha256:"))
        entry.pop("file", None)
        if entry["type"] == "video":  # the composition needs the media resolution
            entry["resolution"] = f"{_SWN7_W}x{_SWN7_H}"
    objects = {entry["media_id"]: by_id[entry["media_id"]] for entry in registry["assets"].values()}
    (OUT / "projected-config.json").write_text(json.dumps(config, indent=2, sort_keys=True))
    (OUT / "projected-registry.json").write_text(json.dumps(registry, indent=2, sort_keys=True))

    audio_tracks = {t["id"] for t in config["tracks"] if t["kind"] == "audio"}
    renders = {"mix": _render(tmp_path, "mix", config, registry, objects)}
    for clip_id in ("occ-a:tone-a", "occ-b:tone-a", "score"):
        stem = copy.deepcopy(config)
        stem["clips"] = [c for c in stem["clips"] if c["track"] not in audio_tracks or c["id"] == clip_id]
        safe = "stem-" + clip_id.replace(":", "_")
        renders[clip_id] = _render(tmp_path, safe, stem, registry, objects)

    report: dict = {"node": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip(),
                    "ffmpeg": _swn7_ffmpeg("-version").splitlines()[0].decode(),
                    "python": sys.version.split()[0], "renders": {}}
    for name, path in renders.items():
        gray = _swn7_ffmpeg("-i", str(path), "-f", "rawvideo", "-pix_fmt", "gray", "-")
        frames = len(gray) // (_SWN7_W * _SWN7_H)
        pcm = _swn7_pcm(path, channels=2)
        entry = {
            "ffprobe": _probe(path), "picture_frames": frames,
            "picture_s": frames / _SWN7_FPS,
            "audio_samples": len(pcm), "audio_s": len(pcm) / _SWN7_RATE,
            "left_s16le_sha256": hashlib.sha256(pcm.tobytes()).hexdigest(),
            "luma": {f: gray[f * _SWN7_W * _SWN7_H] for f in (0, 71, 72, 131) if f < frames},
        }
        peak = max((abs(v) for v in pcm), default=0)
        entry["peak"] = peak
        runs = _edges(pcm, max(peak * 0.25, 1))
        entry["loud_runs_samples"] = runs
        entry["loud_runs_frames"] = [(a / _SWN7_SAMPLES_PER_FRAME, b / _SWN7_SAMPLES_PER_FRAME) for a, b in runs]
        # per-frame RMS and zero-crossing frequency, one value per video frame
        per_frame = []
        for f in range(0, len(pcm) // _SWN7_SAMPLES_PER_FRAME):
            seg = pcm[f * _SWN7_SAMPLES_PER_FRAME:(f + 1) * _SWN7_SAMPLES_PER_FRAME]
            rms = (sum(v * v for v in seg) / len(seg)) ** 0.5
            per_frame.append((f, round(rms, 1), round(_dominant_hz(seg), 1)))
        entry["per_frame_rms_hz"] = per_frame
        report["renders"][name] = entry
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True))
```

Analysis, SHA-256 `e432474d4c7d85e5c66052eeae9755164c32b0d3d027e0a3c092a718a9a0e628`:

```python
"""SWN-8 analysis of the Remotion renders (stdlib + ffmpeg only)."""
import array, hashlib, json, math, subprocess, sys
from pathlib import Path
OUT = Path(sys.argv[1]); RATE = 48000; SPF = 2000; W, H = 160, 90
def pcm(p):
    a = array.array("h", subprocess.run(["ffmpeg","-v","error","-i",str(p),"-map","0:a:0","-f","s16le","-ac","2","-ar","48000","-"],check=True,capture_output=True).stdout)
    return a[0::2]
def gray(p):
    return subprocess.run(["ffmpeg","-v","error","-i",str(p),"-f","rawvideo","-pix_fmt","gray","-"],check=True,capture_output=True).stdout
def goertzel(seg, f):
    k = 2*math.cos(2*math.pi*f/RATE); s1 = s2 = 0.0
    for x in seg: s1, s2 = x + k*s1 - s2, s1
    return 2*math.sqrt(max(s1*s1 + s2*s2 - k*s1*s2, 0))/len(seg)  # sine amplitude
def runs(x, thr, gap=1000):
    loud = [i for i, v in enumerate(x) if abs(v) > thr]; out = []
    for i in loud:
        if out and i - out[-1][1] <= gap: out[-1][1] = i + 1
        else: out.append([i, i + 1])
    return out
names = {"mix": "mix.mp4", "u1": "stem-occ-a_tone-a.mp4", "u2": "stem-occ-b_tone-a.mp4", "score": "stem-score.mp4"}
s = {k: pcm(OUT / v) for k, v in names.items()}
res = {"lengths": {k: [len(v), len(v)/RATE] for k, v in s.items()},
       "sha256_left_s16le": {k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in s.items()}}
g = gray(OUT / "mix.mp4"); n = len(g)//(W*H)
res["mix_picture"] = {"frames": n, "luma": {f: g[f*W*H] for f in (0, 71, 72, 131, 132, 137, 143) if f < n}}
L = len(s["mix"])
pad = lambda v: list(v) + [0]*(L - len(v))
u1, u2, sc, mx = pad(s["u1"]), pad(s["u2"]), pad(s["score"]), list(s["mix"])
summed = [a + b + c for a, b, c in zip(u1, u2, sc)]
resid = [m - t for m, t in zip(mx, summed)]
rms = lambda v: math.sqrt(sum(x*x for x in v)/len(v)) if v else 0.0
res["mix_rms"], res["sum_of_stems_rms"], res["residual_rms"] = rms(mx), rms(summed), rms(resid)
res["residual_peak"] = max(abs(x) for x in resid)
# Components located in the mix itself.
tone_part = [m - c for m, c in zip(mx, sc)]          # mix minus score stem: the tones
score_part = [m - a - b for m, a, b in zip(mx, u1, u2)]  # mix minus both tone stems: the score
u2_part = [m - a - c for m, a, c in zip(mx, u1, sc)]     # mix minus u1 and score: u2
u1_part = [m - b - c for m, b, c in zip(mx, u2, sc)]     # mix minus u2 and score: u1
for name, v, thr in (("tones_in_mix", tone_part, 466*0.25), ("score_in_mix", score_part, 582*0.25),
                     ("u1_in_mix", u1_part, 466*0.25), ("u2_in_mix", u2_part, 466*0.25)):
    r = runs(v, thr); res[name] = {"runs_samples": r, "runs_frames": [[a/SPF, b/SPF] for a, b in r]}
for k in ("u1", "u2", "score"):
    peak = max(abs(x) for x in s[k]); r = runs(s[k], peak*0.25)
    res[f"stem_{k}"] = {"peak": peak, "runs_samples": r, "runs_frames": [[a/SPF, b/SPF] for a, b in r]}
frames = {}
for f in (0, 36, 71, 72, 100, 131, 132, 138, 143):
    seg = mx[f*SPF+200:(f+1)*SPF-200]
    frames[f] = {"110Hz": round(goertzel(seg, 110), 1), "220Hz": round(goertzel(seg, 220), 1)}
res["mix_goertzel_per_frame"] = frames
print(json.dumps(res, indent=1))
```

## Not verified

- The installed build (TF-1): this is a source-checkout render.
- That the Remotion path is the one a user's export takes for this request;
  this note forces it.
- The Remotion path without the three adaptations above. The managed render
  flow may add `output.file`, track labels and media resolution itself; this
  probe did not exercise it.
- Hashes on another machine: the audio hashes are informational (ffmpeg and
  Chromium builds differ in generated and coded samples).
- Behaviour with gain automation or bus gain (V7 excluded, as in SWN-7).
