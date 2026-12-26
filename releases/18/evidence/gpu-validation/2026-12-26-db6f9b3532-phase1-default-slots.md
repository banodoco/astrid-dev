# GPU validation — 2026-12-26 — `db6f9b3532` (Phase-1 Modal L40 gate · default slots slice 2–3)

Requested by: release gate for Release 18 Phase-1 (`R352.2`, `#5722/8081024900`); owner-authorized `$50` Modal L40 Phase-1 reserve (`R343.1` / `R351.1`).
Qualifier: `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`).
Harnesses: `/tmp/r18-l40-gate/core3_r18_execute.py` (compiled from `VibeComfy@d9cdf4dd75` canonical `ready_templates`) · `/tmp/r18-l40-gate/audio3_r18_execute.py` (compiled from `VibeComfy@d9cdf4dd75` + `astrid-agent@db6f9b3532` `transcription/workflow.py` + `recipe.linux-cu130.json` patches).
Budget: `$50.00` hard cap · Phase-1 exact Modal `billing report --for today` (`2026-12-26`):
- `ap-KalVYLKNuInWdsd2dptELT` (`astrid-r18-h3av-qual`, slot 1): `$0.04548175`
- `ap-90vNyDgDoyhusZrRqWmXSp` (`astrid-r18-h3av-qual`, slot 2): `$0.04486826`
- `ap-B57kh3KjFqq9KSlkqlzPWo` (`astrid-r18-core3-qual`, CPU sync 7 files + L40S `image.t2i`/`image.edit`/`audio.music`): `$0.07150896`
- `ap-muop72Bth8r5pwcpmQPPQI` (`astrid-r18-audio3-qual`, image build fail on `--no-build-isolation`): `$0.00218554`
- `ap-eVIAJkeZ7i8Z88vbdtrs0t` (`astrid-r18-audio3-qual`, CPU sync 22 files + L40S startup crash on `protobuf==3.19.6`): `$0.01360089`
- **Phase-1 Modal subtotal:** **`$0.17764540`** (`$0.18 / $50.00` reserve; `$49.82` remaining)
- **Cumulative R18 GPU total:** `$0.1276` (Phase-0 `R316.1`) + `$0.17764540` (Phase-1) = **`$0.3052`** (`$69.69 / $70.00` remaining ceiling)

## Revisions
| Repo | SHA |
| --- | --- |
| astrid-agent | `db6f9b3532d120a35468609df3f115cf074de4bb` (frozen candidate) |
| astrid-app | `0e1c9370721f1e6af183d425b7bd72c14b44e0b8` (frozen candidate) |
| astrid-runtime | `ee56b544d1cee829fd08758c72971372826c29fa` |
| VibeComfy (served pin) | `d9cdf4dd753df61619ce420feb77793715e5018b` |
| ComfyUI engine | `6bfaacc67c2103481e5f0c84d75257cd0581d86a` |
| ComfyUI-H3-Motion-Context-MultiRef | `361624fb406b63eb6694442eac6c895fc1533a70` |
| ComfyUI-VideoHelperSuite | `4ee72c065db22c9d96c2427954dc69e7b908444b` |
| ComfyUI-HunyuanVideo_Foley | `b94f7aca877ff2be5bc264b057abee3dac682c1b` |
| ComfyUI-QwenTTS | `d8122a8ba835b65fd65c113d2b273b1ad1579293` (+ 3 `recipe.linux-cu130.json` patches) |
| ComfyUI-Whisper | `006a709848259ed3d69e2f9fcfd7a75f6c860ddd` (+ `apply_whisper.py` recipe patch) |
| runpod-lifecycle | n/a (Modal venue; paid RunPod disabled) |

## Default-slot inventory (read from frozen `astrid-agent@db6f9b3532`)
Derived directly from `astrid.core.generation.defaults.slots(pack_candidates(), {})` on `db6f9b3532` (9 slots):
`audio.music`, `audio.sfx`, `audio.transcribe`, `audio.tts`, `image.edit`, `image.t2i`, `video.i2v`, `video.v2v`, `video.video-edit`.

## Pods / Containers
| App id | GPU | Environment | Volume | Made by this run | Released |
| --- | --- | --- | --- | --- | --- |
| `ap-B57kh3KjFqq9KSlkqlzPWo` (`astrid-r18-core3-qual`) | NVIDIA L40S `46068 MiB`, driver `620.70.10`, CUDA `13.0`, `torch 2.10.0+cu130` | Modal `main` | `astrid-r18-h3av-weights` | yes | yes (`scaledown_window=60`, stopped) |
| `ap-eVIAJkeZ7i8Z88vbdtrs0t` (`astrid-r18-audio3-qual`) | CPU sync OK; L40S startup crash-looped on `protobuf==3.19.6` | Modal `main` | `astrid-r18-h3av-weights` | yes | yes (`omp-modal app stop -y`) |

Census before (`02:57Z`): **0** active containers.
Census after (`03:22Z`): **0** active containers (`omp-modal container list` empty).

## Volume sync (`astrid/packs/runpod/models.lock.json`)
- **Core-3 models (`ap-B57kh3KjFqq9KSlkqlzPWo`, CPU-only, `206.13 s`):** **7/7** locked files synced & SHA-256 + byte-size verified (`qwen_image_2.1_turbo_int8_convrot.safetensors`, `qwen3vl_8b_int8_convrot.safetensors`, `qwen_image_2.1_vae_bf16.safetensors`, `acestep_v1.5_turbo.safetensors`, `ace_1.5_vae.safetensors`, `qwen_0.6b_ace15.safetensors`, `qwen_4b_ace15.safetensors`).
- **Audio-3 models (`ap-eVIAJkeZ7i8Z88vbdtrs0t`, CPU-only, `81.32 s`):** **22/22** locked files synced & SHA-256 + byte-size verified (`hunyuan_foley/*` 8 files, `TTS/Qwen3-TTS/Qwen3-TTS-12Hz-0.6B-CustomVoice/*` 11 files, `stt/whisper/large-v3-turbo.pt` 1 file + configs). All 29 new locked files are warm on `astrid-r18-h3av-weights`; zero pre-existing files modified or removed.

## Step 1 & Step 2: Default-slot matrix on frozen `db6f9b3532` (Modal L40S)
| Slot | Default entry | Modal L40S (engine/canonical graph) | local | attached | Artifact / First failing line |
| --- | --- | --- | --- | --- | --- |
| `video.i2v` | `h3` (`h3_av`) | **PASS ×2** (Slots 1–2, [`2026-12-26-db6f9b3532-phase1-h3av.md`](2026-12-26-db6f9b3532-phase1-h3av.md)) | not run (no local GPU) | not run | `h3_smoke_00001-audio.mp4` `428,951 B`, sha256 `b4f5b81c3b44425be6b2a038bc5fe51e8c96e6dd8ffd8cdb901ca6eeb3b068be` (`h264 608×352 73f + aac`) |
| `video.v2v` | `h3` (`h3_av`) | **PASS ×2** (same `h3` entry / engine graph) | not run | not run | Covered by Slots 1–2 `h3_av` proof (`h3.yaml` maps `i2v`/`v2v`/`video-edit` to `h3`) |
| `video.video-edit` | `h3` (`h3_av`) | **PASS ×2** (same `h3` entry / engine graph) | not run | not run | Covered by Slots 1–2 `h3_av` proof |
| `image.t2i` | `qwen-image-2.1-turbo` | **PASS** (`15.15 s` cold; 13/13 nodes present) | not run | not run | `Qwen_image_2.1_00001_.png` `290,249 B`, `512×512 PNG`, sha256 `0440cf887ec4312a8354125732b9340900b48adc90647a6bb68cff91aa7e8878` |
| `image.edit` | `qwen-image-2.1-turbo-edit` | **PASS** (`3.02 s` warm on same container; 13/13 nodes present) | not run | not run | `Qwen_image_2.1_00002_.png` `319,618 B`, `512×512 PNG`, sha256 `02a87f28852a0a6e2501c04ab5d3ac1c5fac09cfbd687423f65d742a69d276f8`, `distinct_from_input=true` |
| `audio.music` | `audio/ace_step_1_5_t2a_song` | **PASS** (`15.34 s`; 10/10 nodes present) | not run | not run | `ace_step_song_00001.mp3` `318,954 B`, sha256 `40ee68ddec2bf3a5fa129c8941a636d8253c3bbad43fd1c4e79fe77b8e539fe2`, `ffprobe`: `mp3 48000 Hz 2ch 10.032 s 254 kbps` |
| `audio.tts` | `audio/qwen3_tts_custom_voice` | **BLOCKED (packaging)** | not run | not run | Container startup crash: `ImportError: cannot import name 'builder' from 'google.protobuf.internal'` (see Failures) |
| `audio.transcribe` | `transcription` | **BLOCKED (packaging)** | not run | not run | Same shared `audio3` image startup crash on `protobuf==3.19.6` |
| `audio.sfx` | `audio/hunyuan_video_foley` | **BLOCKED (packaging)** | not run | not run | Root cause: `ComfyUI-HunyuanVideo_Foley/requirements.txt` → `descript-audiotools==0.7.2` → `protobuf<3.20` (`3.19.6`) breaks Modal runtime |

Timings (`ap-B57kh3KjFqq9KSlkqlzPWo`): ComfyUI boot `15.15 s` · `image.t2i` cold `15.15 s` · `image.edit` warm `3.02 s` · `audio.music` `15.34 s` · total GPU wall `50.92 s` · warm container reused: `yes` (`image.t2i` → `image.edit` → `audio.music`) · queue reset between jobs: `yes` (`queue_empty_after_t2i=true`, `queue_empty_before_music=true`, `/free` called before model switch) · models re-downloaded on GPU: `none` (all 7 verified on volume before boot). Same-process repeat calls for `image.t2i` (`1.01 s`) and `audio.music` (`1.01 s`) hit ComfyUI's in-process `execution_cached` and are **not** claimed as independent fresh-container timing repeats.

## Failures (Attributed)
| Cell | First failing line | Attribution | Artifact to clear |
| --- | --- | --- | --- |
| `audio.sfx` (and co-packaged `audio.tts`, `audio.transcribe`) | `File "/pkg/modal_proto/api_pb2.py", line 5: ImportError: cannot import name 'builder' from 'google.protobuf.internal'` | **Packaging defect in `ComfyUI-HunyuanVideo_Foley@b94f7aca` / `astrid/packs/cloud_tools/modal_worker.py:298-306`:** `ComfyUI-HunyuanVideo_Foley/requirements.txt` pulls `descript-audiotools==0.7.2`, which downgrades `protobuf` to `3.19.6` (`protobuf<3.20,>=3.9.2`), breaking Modal's container bootstrap. Verified `astrid/packs/cloud_tools/` contains **0** `protobuf` pins/guards (`engine_commands` filters only `uuid`), so a direct `modal deploy astrid/packs/cloud_tools/modal_worker.py` against `recipe.linux-cu130.json` hits the same crash-loop. | (1) Next bounded tick (<3 min, all 22 locked models already warm on `astrid-r18-h3av-weights`): run `audio.tts` + `audio.transcribe` on clean image and run `audio.sfx` with `protobuf>=4.25` re-pinned after `descript-audiotools` (testing whether Foley runs under `protobuf>=4.25`). (2) Lead/Owner disposition on `modal_worker.py` `protobuf` guard (frozen repo → freeze-reopening vs R19 carry, noting `--placement modal` is fail-closed with `image_id=None` / `priced=false` on frozen `db6f9b3532`). |

## Limits
- **6 / 9 default slots passed** on real NVIDIA L40S; **3 / 9 (`audio.tts`, `audio.transcribe`, `audio.sfx`) remain open** (models synced & SHA-256 verified on volume; GPU execution blocked this tick by the `protobuf==3.19.6` crash-loop and the 25m tick budget).
- One region (Modal `main`), one GPU type (`L40S`); `local` / `attached` placements not run (no local GPU on `i-0b88ff94b46aa7da6`); paid RunPod disabled (`R343.1`/`R352.2`).
- Product CLI `--placement modal` is intentionally fail-closed on frozen `db6f9b3532` (`astrid/packs/cloud_tools/extensions/generation.machine/machine.py:76-88` ships `image_id: None` and all 4 price fields `None`).
- Plan 34 supplement cells A–G (`expected.json` not frozen by Lead; paid managed services F/G disabled) remain unrun.
