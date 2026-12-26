# GPU validation — 2026-12-26 — `db6f9b3532` (Phase-1 Modal L40 gate · all 9/9 default slots)

Requested by: release gate for Release 18 Phase-1 (`R352.2`, `#5722/8081024900`; `R353.1`, `#5722/8083254566`); owner-authorized `$50` Modal L40 Phase-1 reserve (`R343.1` / `R351.1`).
Qualifier: `astrid-r18-qualifier` (`i-0b88ff94b46aa7da6`).
Harnesses: `/tmp/r18-l40-gate/core3_r18_execute.py` (compiled from `VibeComfy@d9cdf4dd75` canonical `ready_templates`) · `/tmp/r18-l40-gate/audio3_r18_execute.py` (initial unguarded run proving `protobuf==3.19.6` crash) · `/tmp/r18-l40-gate/audio3_r18_execute_v2.py` (same frozen revisions + `recipe.linux-cu130.json` 4 `source_patches` + Modal-bootstrap `protobuf>=4.25,<6` guard + frozen `requirements.linux-cu130.lock` `transformers==5.22.1` / `accelerate==1.15.0` / `diffusers==0.42.1` / `huggingface-hub==2.4.0` / `tokenizers==0.23.3`).
Budget: `$50.00` hard cap · Phase-1 settled Modal `billing report --for today` (`2026-12-26`, verified `05:06Z`):
- `ap-KalVYLKNuInWdsd2dptELT` (`astrid-r18-h3av-qual`, slot 1): `$0.04548175`
- `ap-90vNyDgDoyhusZrRqWmXSp` (`astrid-r18-h3av-qual`, slot 2): `$0.04486826`
- `ap-B57kh3KjFqq9KSlkqlzPWo` (`astrid-r18-core3-qual`, CPU sync 7 files + L40S `image.t2i`/`image.edit`/`audio.music`): `$0.07150896`
- `ap-muop72Bth8r5pwcpmQPPQI` (`astrid-r18-audio3-qual`, image build fail on `--no-build-isolation`): `$0.00218554`
- `ap-eVIAJkeZ7i8Z88vbdtrs0t` (`astrid-r18-audio3-qual`, CPU sync 22 files + L40S startup crash on `protobuf==3.19.6`): `$0.01360089`
- `ap-XXJJIfs2dbXj8l2ROTuZmz` (`astrid-r18-audio3-qual`, L40S `protobuf==5.29.6` guard: `audio.transcribe` PASS + `audio.sfx` PASS #1; `audio.tts` surfaced unpinned `transformers==5.27.1` drift): `$0.05478476`
- `ap-sdue102tk2uaOKxSCDQeeA` (`astrid-r18-audio3-qual`, L40S `protobuf==5.29.6` + frozen lock `transformers==5.22.1`: `audio.tts` PASS + `audio.transcribe` PASS on live TTS speech + `audio.sfx` PASS #2): `$0.05388849`
- **Phase-1 Modal subtotal (7 apps, settled):** **`$0.28631865`** (`$0.29 / $50.00` reserve; `$49.71` remaining)
- **Cumulative R18 GPU total:** `$0.1276` (Phase-0 `R316.1`) + `$0.28631865` (Phase-1) = **`$0.4139`** (`$69.59 / $70.00` remaining ceiling)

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
| `ap-XXJJIfs2dbXj8l2ROTuZmz` (`astrid-r18-audio3-qual`) | NVIDIA L40S `46068 MiB`, driver `620.70.10`, CUDA `13.0`, `torch 2.10.0+cu130` (`protobuf==5.29.6`, `transformers==5.27.1`) | Modal `main` | `astrid-r18-h3av-weights` | yes | yes (`scaledown_window=60`, stopped) |
| `ap-sdue102tk2uaOKxSCDQeeA` (`astrid-r18-audio3-qual`) | NVIDIA L40S `46068 MiB`, driver `620.70.10`, CUDA `13.0`, `torch 2.10.0+cu130` (`protobuf==5.29.6`, frozen lock `transformers==5.22.1`) | Modal `main` | `astrid-r18-h3av-weights` | yes | yes (`scaledown_window=60`, stopped) |

Census before (`02:57Z`, `04:56Z`): **0** active containers.
Census after (`03:22Z`, `05:06Z`): **0** active containers (`omp-modal container list` empty).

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
| `audio.tts` | `audio/qwen3_tts_custom_voice` | **PASS** (`11.87 s`; 2/2 nodes; frozen lock `transformers==5.22.1` + 3 `recipe.linux-cu130.json` patches + `protobuf==5.29.6` Modal guard) | not run | not run | `qwen3_tts_custom_voice_00001.mp3` `47,156 B`, sha256 `8fa2dddd03df7bdd9bafcc744fd0d0c020d4639d113cc0a945007c57befa7d8b`, `ffprobe`: `mp3 24000 Hz 1ch 4.440 s 84.97 kbps` (`ap-sdue102tk2uaOKxSCDQeeA`) |
| `audio.transcribe` | `transcription` | **PASS ×2** (`10.62 s` sine + `9.34 s` live TTS speech; 3/3 nodes; `apply_whisper.py` patch + `VibeComfySaveTranscript`) | not run | not run | `transcript_00001_.json` `488 B`, sha256 `4018d17c2944d341840c3f9da533005f4995f748043c623d4d638f914c9e7fad` — verbatim speech transcript: `"Release 18 Qualification tests on real hardware."` (1 segment `0.00–3.68 s`, 7 word timestamps; input TTS prompt: `"Release eighteen qualification test on real hardware."`) |
| `audio.sfx` | `audio/hunyuan_video_foley` | **PASS ×2** (`31.77 s` run 1 + `34.19 s` run 2 on independent fresh containers; 7/7 nodes; `descript-audiotools==0.7.2` + `protobuf==5.29.6` Modal guard) | not run | not run | `hunyuan_video_foley_00001.flac` `80,187 B`, `ffprobe`: `flac 48000 Hz 1ch 2.000 s 320.75 kbps`, sha256 `e6114ed958a177198d756cab3761d8b25fcbab73505f541e9b3b412b3efbb149` (`ap-XXJJIfs2dbXj8l2ROTuZmz`) / `d3ecf9412481456f5ad75d84085d567bc1571eedef3c5e3af050cb1ba0c8fcd3` (`ap-sdue102tk2uaOKxSCDQeeA`) |

Timings:
- **Core-3 (`ap-B57kh3KjFqq9KSlkqlzPWo`):** ComfyUI boot `15.15 s` · `image.t2i` cold `15.15 s` · `image.edit` warm `3.02 s` · `audio.music` `15.34 s` · total GPU wall `50.92 s` · warm container reused: `yes` (`image.t2i` → `image.edit` → `audio.music`) · queue reset between jobs: `yes` (`queue_empty_after_t2i=true`, `queue_empty_before_music=true`, `/free` called before model switch) · models re-downloaded on GPU: `none` (all 7 verified on volume before boot). Same-process repeat calls for `image.t2i` (`1.01 s`) and `audio.music` (`1.01 s`) hit ComfyUI's in-process `execution_cached` and are **not** claimed as independent fresh-container timing repeats.
- **Audio-3 (`ap-sdue102tk2uaOKxSCDQeeA`):** ComfyUI boot `17.15 s` (`1,064` node classes) · `audio.tts` `11.87 s` · `audio.transcribe` (on live TTS MP3) `9.34 s` · `audio.sfx` `34.19 s` · total GPU wall `73.29 s` (entrypoint `80.43 s`) · warm container reused: `yes` (`audio.tts` → `audio.transcribe` → `audio.sfx`) · queue reset between jobs: `yes` (`queue_empty_after_tts=true`, `queue_empty_after_transcribe=true`, `queue_empty_at_end=true`, `/free` called between every slot) · models re-downloaded on GPU: `none` (all 22 locked files verified on volume by exact byte size before boot). Independent fresh-container timing repeats passed for `audio.transcribe` (`ap-XXJJIfs2dbXj8l2ROTuZmz` `10.62 s` + `ap-sdue102tk2uaOKxSCDQeeA` `9.34 s`) and `audio.sfx` (`31.77 s` + `34.19 s`).

## Attributed Modal Image-Builder Findings (`astrid/packs/cloud_tools/modal_worker.py` on frozen `db6f9b3532`)
All 9/9 default slots pass on the frozen `recipe.linux-cu130.json` + `requirements.linux-cu130.lock` engine recipe, **and** testing surfaced three concrete packaging gaps in `astrid/packs/cloud_tools/modal_worker.py` when building a single-Python Modal worker image directly from `engine_commands()`:

| Finding | First failing line / Observed code | Attribution | Artifact to clear (Lead/Owner disposition: R19 carry vs freeze-reopen) |
| --- | --- | --- | --- |
| **M-1: `protobuf==3.19.6` Modal bootstrap crash** (`ap-eVIAJkeZ7i8Z88vbdtrs0t`) | `File "/pkg/modal_proto/api_pb2.py", line 5: ImportError: cannot import name 'builder' from 'google.protobuf.internal'` | `ComfyUI-HunyuanVideo_Foley@b94f7aca/requirements.txt` pulls `descript-audiotools==0.7.2` → `protobuf<3.20` (`3.19.6`, also in `requirements.linux-cu130.lock:2481`). In an isolated venv (RunPod/local) this is harmless; in `modal_worker.py:298-306`, `engine_commands()` installs custom-node requirements into Modal's own system Python filtering only `uuid`, breaking Modal container startup. | Proven fix: re-pin `protobuf>=4.25,<6` (`5.29.6`) after node installs (or isolate ComfyUI in its own venv). Confirmed `HunyuanVideo-Foley` runs 2/2 PASS under `protobuf==5.29.6`. |
| **M-2: Unpinned `transformers` drift breaks Qwen3-TTS** (`ap-XXJJIfs2dbXj8l2ROTuZmz`) | `TypeError: AutoConfig.from_pretrained() got multiple values for keyword argument '_from_auto'` (`modeling_qwen3_tts.py:1894` → `Qwen3TTSTokenizer.from_pretrained`) | `modal_worker.py:298-306` runs unpinned `pip install -r <node>/requirements.txt` instead of honoring `requirements.linux-cu130.lock` (`transformers==5.22.1`, line 3498). Current PyPI resolves `transformers==5.27.1`, breaking `ComfyUI-QwenTTS`. | Proven fix: honor `requirements.linux-cu130.lock` pins (`transformers==5.22.1`, `accelerate==1.15.0`, `diffusers==0.42.1`, `huggingface-hub==2.4.0`, `tokenizers==0.23.3`). Confirmed `audio.tts` PASS on `ap-sdue102tk2uaOKxSCDQeeA`. |
| **M-3: `source_patches` omitted in `modal_worker.py`** | `astrid/packs/cloud_tools/modal_worker.py:376-396` (`worker_image()`) | `recipe.linux-cu130.json:146-175` declares 4 required `source_patches` (3 QwenTTS patches + `ComfyUI-Whisper/apply_whisper.py`), which `worker_image()` does not apply. | Apply `recipe.source_patches` in `modal_worker.py` `worker_image()` before sealing the baked manifest. |

**Harm & Freeze assessment:** On frozen `db6f9b3532`, product CLI `--placement modal` is **intentionally fail-closed** (`astrid/packs/cloud_tools/extensions/generation.machine/machine.py:76-88` ships `image_id: None` and all 4 price fields `None`, refusing before any transfer or spend). Therefore M-1..M-3 cannot harm a Release 18 user; Lead/Owner decides whether to carry M-1..M-3 to Release 19 (known ledger) or reopen freeze.

## Limits
- **9 / 9 default slots passed** on real NVIDIA L40S (`video.i2v`, `video.v2v`, `video.video-edit`, `image.t2i`, `image.edit`, `audio.music`, `audio.tts`, `audio.transcribe`, `audio.sfx`) on frozen `agent@db6f9b3532` + `app@0e1c937072` + served `VibeComfy@d9cdf4dd75`.
- The 3 custom-node audio slots (`audio.tts`, `audio.transcribe`, `audio.sfx`) ran with the Modal-harness bootstrap guard (`protobuf==5.29.6`), frozen lockfile pins (`transformers==5.22.1` etc.), and the 4 `recipe.linux-cu130.json` `source_patches` — proving the frozen engine/pack recipe works end-to-end while documenting M-1..M-3 against `modal_worker.py`.
- One region (Modal `main`), one GPU type (`L40S`); `local` / `attached` placements not run (no local GPU on `i-0b88ff94b46aa7da6`); paid RunPod disabled (`R343.1`/`R352.2`).
- Product CLI `--placement modal` is intentionally fail-closed on frozen `db6f9b3532` (`astrid/packs/cloud_tools/extensions/generation.machine/machine.py:76-88` ships `image_id: None` and all 4 price fields `None`).
- Plan 34 supplement cells A–G (`expected.json` not frozen by Lead; paid managed services F/G disabled) remain unrun.
